#!/usr/bin/env python3
"""Compare a GitHub repository's settings with this skill's baseline.

Only reads: every request is a GET through the GitHub CLI (gh), which must be
signed in as an administrator of the repository. The baseline and the meaning
of each status are in references/github-settings.md.
"""

import argparse
import json
import re
import subprocess
import sys
from collections import namedtuple
from urllib.parse import urlsplit

OUTCOMES = ("public", "private", "public-archive", "private-archive")
OK, DIFFERS, CHOICE, NOT_OFFERED, UNKNOWN = "ok", "differs", "choice", "n/a", "unknown"
RETENTION_DAYS = 30

Result = namedtuple("Result", "status area detail")
Response = namedtuple("Response", "status body")


class AccessError(Exception):
    """The repository or gh itself cannot be used."""


def gh_get(path):
    """GET an API path, returning the HTTP status and the decoded body."""
    try:
        done = subprocess.run(
            ["gh", "api", "--method", "GET", path],
            check=False,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
        )
    except FileNotFoundError:
        raise AccessError("gh is not installed") from None
    except subprocess.TimeoutExpired:
        return Response(0, {"message": "timed out"})
    try:
        body = json.loads(done.stdout) if done.stdout.strip() else None
    except ValueError:
        body = None
    if done.returncode == 0:
        return Response(200, body)
    # gh prints an error's JSON body, whose status is a string
    if isinstance(body, dict) and str(body.get("status", "")).isdigit():
        return Response(int(body["status"]), body)
    match = re.search(r"HTTP (\d{3})", done.stderr)
    message = done.stderr.strip() or "gh failed"
    return Response(int(match.group(1)) if match else 0, {"message": message})


def reason(response):
    body = response.body if isinstance(response.body, dict) else {}
    return "HTTP {}: {}".format(response.status, body.get("message", "no message"))


class Checker:
    def __init__(self, repo, outcome, get):
        self.base = "repos/" + repo
        self.owner = repo.split("/")[0]
        self.public = outcome.startswith("public")
        self.archive = outcome.endswith("archive")
        self.get = get
        self.results = []

    def add(self, status, area, detail):
        self.results.append(Result(status, area, detail))

    def expect(self, area, name, actual, wanted):
        if actual is None:
            self.add(UNKNOWN, area, name + " was not returned; is gh signed in as an administrator?")
        elif actual == wanted:
            self.add(OK, area, f"{name} is {show(actual)}")
        else:
            self.add(DIFFERS, area, f"{name} is {show(actual)}, not {show(wanted)}")

    def fetch(self, area, path, not_offered=()):
        """The body of a successful response, or None once the failure is recorded."""
        response = self.get(self.base + path)
        if response.status == 200 and response.body is not None:
            return response.body
        message = reason(response)
        plan = response.status == 403 and "Upgrade to GitHub" in message
        if plan or response.status in not_offered:
            self.add(NOT_OFFERED, area, message)
        else:
            self.add(UNKNOWN, area, message)
        return None

    def run(self):
        response = self.get(self.base)
        if response.status != 200 or not isinstance(response.body, dict):
            raise AccessError("cannot read the repository: " + reason(response))
        repo = response.body
        self.features(repo)
        actions_on = self.actions()
        self.token()
        self.pages()
        self.access()
        if self.archive:
            return self.results
        self.dependabot()
        self.immutable_releases()
        self.runners()
        if self.public:
            self.secret_scanning(repo)
            self.outside_contributors(actions_on)
            self.vulnerability_reporting()
            self.code_scanning(actions_on)
        self.rulesets()
        return self.results

    def features(self, repo):
        self.expect("visibility", "visibility", repo.get("visibility"),
                    "public" if self.public else "private")
        self.expect("visibility", "archived", repo.get("archived"), self.archive)
        if (repo.get("description") or "").strip():
            self.add(OK, "features", "description is set")
        else:
            self.add(DIFFERS, "features", "description is empty")
        for name in ("has_wiki", "has_projects", "has_discussions"):
            self.expect("features", name, repo.get(name), False)
        if self.archive:
            self.expect("features", "has_issues", repo.get("has_issues"), False)
        else:
            self.add(CHOICE, "features", "has_issues is " + show(repo.get("has_issues")))
            for name, wanted in (
                ("allow_squash_merge", True),
                ("allow_rebase_merge", True),
                ("allow_merge_commit", False),
                ("delete_branch_on_merge", True),
                ("allow_update_branch", True),
            ):
                self.expect("merging", name, repo.get(name), wanted)
            self.auto_merge(repo.get("allow_auto_merge"))
        if self.public:
            licence = repo.get("license") or {}
            self.add(CHOICE, "features",
                     "licence is " + (licence.get("spdx_id") or "not detected"))

    def auto_merge(self, allowed):
        if allowed is False and not self.public:
            # GitHub returns false both when it is off and when the plan lacks it
            self.add(NOT_OFFERED, "merging",
                     "allow_auto_merge is false; a private repository needs a paid plan for it")
        else:
            self.expect("merging", "allow_auto_merge", allowed, True)

    def has_workflows(self):
        response = self.get(self.base + "/contents/.github/workflows")
        if response.status == 200 and isinstance(response.body, list):
            return any(str(item.get("name", "")).endswith((".yml", ".yaml"))
                       for item in response.body)
        # 404 is no such folder, or an empty repository
        return False if response.status == 404 else None

    def actions(self):
        body = self.fetch("actions", "/actions/permissions")
        if body is None:
            return None
        enabled = body.get("enabled")
        if not enabled:
            if self.archive or not self.has_workflows():
                self.add(OK, "actions", "Actions is off")
            else:
                self.add(CHOICE, "actions", "Actions is off, but the repository has workflows")
            return False
        if self.archive:
            self.add(DIFFERS, "actions", "Actions is on, not off")
            return True
        workflows = self.has_workflows()
        if workflows is False:
            self.add(DIFFERS, "actions", "Actions is on, but there are no workflows")
        elif workflows is None:
            self.add(UNKNOWN, "actions", "could not list the workflows")
        self.expect("actions", "allowed_actions", body.get("allowed_actions"), "selected")
        self.expect("actions", "sha_pinning_required", body.get("sha_pinning_required"), True)
        if body.get("allowed_actions") == "selected":
            selected = self.fetch("actions", "/actions/permissions/selected-actions")
            if selected is not None:
                self.expect("actions", "github_owned_allowed",
                            selected.get("github_owned_allowed"), True)
                patterns = selected.get("patterns_allowed") or []
                self.add(CHOICE, "actions", "verified creators allowed: {}; also allowed: {}".format(
                    show(selected.get("verified_allowed")), ", ".join(patterns) or "none"))
        self.retention()
        return True

    def retention(self):
        body = self.fetch("actions", "/actions/permissions/artifact-and-log-retention")
        if body is None:
            return
        days = body.get("days")
        if isinstance(days, int) and days <= RETENTION_DAYS:
            self.add(OK, "actions", f"artefacts and logs are kept for {days} days")
        else:
            self.expect("actions", "artefact and log retention in days", days, RETENTION_DAYS)

    def token(self):
        body = self.fetch("actions", "/actions/permissions/workflow")
        if body is not None:
            self.expect("actions", "default_workflow_permissions",
                        body.get("default_workflow_permissions"), "read")
            self.expect("actions", "can_approve_pull_request_reviews",
                        body.get("can_approve_pull_request_reviews"), False)

    def pages(self):
        # An archived repository's site stays up, so this applies to every outcome
        response = self.get(self.base + "/pages")
        if response.status == 404:
            self.add(OK, "pages", "no Pages site")
            return
        if response.status != 200 or not isinstance(response.body, dict):
            self.add(UNKNOWN, "pages", reason(response))
            return
        self.expect("pages", "https_enforced", response.body.get("https_enforced"), True)
        domain = response.body.get("cname")
        if domain:
            state = response.body.get("protected_domain_state")
            if state == "verified":
                self.add(OK, "pages", f"the domain {domain} is verified")
            else:
                self.add(DIFFERS, "pages",
                         f"the domain {domain} is not verified (state: {show(state)})")

    def runners(self):
        body = self.fetch("actions", "/actions/runners?per_page=100")
        if body is None:
            return
        count = body.get("total_count")
        if self.public or not count:
            self.expect("actions", "number of self-hosted runners", count, 0)
        else:
            names = ", ".join(str(item.get("name")) for item in body.get("runners") or [])
            self.add(CHOICE, "actions", f"{count} self-hosted runners: {names}")

    def access(self):
        """One line on who and what else can reach the repository."""
        area, found, complete = "access", [], True
        for title, path, key, describe in (
            ("collaborators", "/collaborators", None, self.person),
            ("invitations", "/invitations", None, invitation),
            ("deploy keys", "/keys", None, deploy_key),
            ("webhooks", "/hooks", None, webhook),
            ("Actions secrets", "/actions/secrets", "secrets", secret),
            ("Dependabot secrets", "/dependabot/secrets", "secrets", secret),
        ):
            body = self.fetch(area, path + "?per_page=100")
            if body is None:
                complete = False
                continue
            items = body.get(key) or [] if key else body
            names = [name for name in map(describe, items) if name]
            if names:
                more = " and perhaps more" if len(items) == 100 else ""
                found.append("{}: {}{}".format(title, ", ".join(names), more))
        if found:
            self.add(CHOICE, area, "; ".join(found))
        elif complete:
            self.add(CHOICE, area, "only the owner; no invitations, keys, webhooks or secrets")

    def person(self, item):
        if str(item.get("login")).lower() == self.owner.lower():
            return None
        return "{} ({})".format(item.get("login"), item.get("role_name"))

    def dependabot(self):
        # 204 when on, which gh reports as success with no body; 404 when off
        response = self.get(self.base + "/vulnerability-alerts")
        if response.status == 200:
            self.add(OK, "dependabot", "alerts are on")
        elif response.status == 404:
            self.add(DIFFERS, "dependabot", "alerts are off, not on")
        else:
            self.add(UNKNOWN, "dependabot", reason(response))
        response = self.get(self.base + "/automated-security-fixes")
        if response.status == 200 and isinstance(response.body, dict):
            self.expect("dependabot", "security updates", response.body.get("enabled"), True)
            if response.body.get("paused"):
                self.add(DIFFERS, "dependabot", "security updates are paused")
        elif response.status == 404:
            self.add(DIFFERS, "dependabot", "security updates are off, not on")
        else:
            self.add(UNKNOWN, "dependabot", reason(response))

    def immutable_releases(self):
        body = self.fetch("releases", "/immutable-releases")
        if body is not None:
            self.expect("releases", "immutable releases", body.get("enabled"), False)

    def secret_scanning(self, repo):
        analysis = repo.get("security_and_analysis") or {}
        for name in ("secret_scanning", "secret_scanning_push_protection"):
            self.expect("security", name, (analysis.get(name) or {}).get("status"), "enabled")

    def outside_contributors(self, actions_on):
        area = "actions"
        body = self.fetch(area, "/actions/permissions/fork-pr-contributor-approval",
                          not_offered=(422,))
        if body is None:
            return
        policy = body.get("approval_policy")
        if actions_on is False and policy != "all_external_contributors":
            self.add(CHOICE, area, f"approval_policy is {policy}, unused while Actions is off")
        else:
            self.expect(area, "approval_policy", policy, "all_external_contributors")

    def vulnerability_reporting(self):
        body = self.fetch("security", "/private-vulnerability-reporting", not_offered=(422,))
        if body is not None:
            self.expect("security", "private vulnerability reporting", body.get("enabled"), True)

    def code_scanning(self, actions_on):
        if actions_on is False:
            self.add(NOT_OFFERED, "code scanning", "CodeQL default setup needs Actions, which is off")
            return
        body = self.fetch("code scanning", "/code-scanning/default-setup")
        if body is not None:
            self.expect("code scanning", "CodeQL default setup", body.get("state"), "configured")

    def rulesets(self):
        area = "rulesets"
        listed = self.fetch(area, "/rulesets?per_page=100")
        if listed is None:
            return
        branch, tag = set(), set()
        for item in listed:
            target = item.get("target")
            if item.get("enforcement") != "active" or target not in ("branch", "tag"):
                continue
            body = self.fetch(area, "/rulesets/{}".format(item["id"]))
            if body is None:
                continue
            self.bypass(area, body)
            names = (body.get("conditions") or {}).get("ref_name") or {}
            include = names.get("include") or []
            rules = {rule.get("type") for rule in body.get("rules") or []}
            # A branch named in full needs the default branch's name to judge
            if target == "branch" and ("~DEFAULT_BRANCH" in include or "~ALL" in include):
                branch.update(rules)
            elif (target == "tag" and not names.get("exclude")
                  and ("refs/tags/v*" in include or "~ALL" in include)):
                tag.update(rules)
        deletion, force = ("deletion", "deletion"), ("non_fast_forward", "force-pushes")
        for subject, found, wanted in (
            ("the default branch", branch, (deletion, force)),
            ("v* tags", tag, (deletion, ("update", "being moved"), force)),
        ):
            for rule, meaning in wanted:
                if rule in found:
                    self.add(OK, area, f"{subject}: protected from {meaning}")
                else:
                    self.add(DIFFERS, area,
                             f"{subject}: no active ruleset protects against {meaning}")

    def bypass(self, area, ruleset):
        name = ruleset.get("name")
        actors = ruleset.get("bypass_actors")
        if actors is None:
            # GitHub leaves the list out for anyone who cannot edit the ruleset
            self.add(UNKNOWN, area, f"{name}: bypass_actors was not returned")
        elif actors:
            who = ", ".join(sorted({str(actor.get("actor_type")) for actor in actors}))
            self.add(DIFFERS, area, f"{name}: can be bypassed by {who}")
        else:
            self.add(OK, area, f"{name}: nobody can bypass it")


def invitation(item):
    who = (item.get("invitee") or {}).get("login") or "someone without an account"
    return "{} ({})".format(who, item.get("permissions"))


def deploy_key(item):
    return "{} ({})".format(item.get("title"), "read" if item.get("read_only") else "write")


def webhook(item):
    # The rest of the address can hold a token
    return urlsplit((item.get("config") or {}).get("url") or "").hostname or "unknown address"


def secret(item):
    return item.get("name")


def show(value):
    return json.dumps(value) if not isinstance(value, str) else value


def compare(repo, outcome, get=gh_get):
    return Checker(repo, outcome, get).run()


def main(argv=None, get=gh_get):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo", metavar="OWNER/REPO")
    parser.add_argument("--outcome", choices=OUTCOMES, required=True)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9._-]+", args.repo):
        parser.error("the repository must be OWNER/REPO")
    try:
        results = compare(args.repo, args.outcome, get)
    except AccessError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps([result._asdict() for result in results], indent=2))
    else:
        for result in results:
            print(f"{result.status:8} {result.area}: {result.detail}")
    return 1 if any(result.status in (DIFFERS, UNKNOWN) for result in results) else 0


if __name__ == "__main__":
    sys.exit(main())
