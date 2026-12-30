#!/usr/bin/env python3
"""Regression tests for check_github_settings.py, with no network access.

Named *_tests.py, not test_*.py, which pytest and unittest discovery would
collect when run over any directory that contains the skill.
"""

import copy
import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

import check_github_settings as script
from check_github_settings import Response, compare, main

REPO = "example-owner/example-repo"
BASE = "repos/" + REPO

GOOD = {
    "": {
        "visibility": "public",
        "archived": False,
        "description": "An example",
        "license": {"spdx_id": "MIT"},
        "has_issues": False,
        "has_wiki": False,
        "has_projects": False,
        "has_discussions": False,
        "allow_squash_merge": True,
        "allow_rebase_merge": True,
        "allow_merge_commit": False,
        "allow_auto_merge": True,
        "delete_branch_on_merge": True,
        "allow_update_branch": True,
        "security_and_analysis": {
            "secret_scanning": {"status": "enabled"},
            "secret_scanning_push_protection": {"status": "enabled"},
        },
    },
    "/contents/.github/workflows": [{"name": "ci.yml"}],
    "/actions/permissions": {
        "enabled": True,
        "allowed_actions": "selected",
        "sha_pinning_required": True,
    },
    "/actions/permissions/selected-actions": {
        "github_owned_allowed": True,
        "verified_allowed": True,
        "patterns_allowed": [],
    },
    "/actions/permissions/workflow": {
        "default_workflow_permissions": "read",
        "can_approve_pull_request_reviews": False,
    },
    "/actions/permissions/artifact-and-log-retention": {"days": 30, "maximum_allowed_days": 90},
    "/actions/permissions/fork-pr-contributor-approval": {
        "approval_policy": "all_external_contributors"
    },
    "/pages": {"https_enforced": True, "cname": "docs.example",
               "protected_domain_state": "verified"},
    "/actions/runners?per_page=100": {"total_count": 0, "runners": []},
    "/collaborators?per_page=100": [{"login": "Example-Owner", "role_name": "admin"}],
    "/invitations?per_page=100": [],
    "/keys?per_page=100": [],
    "/hooks?per_page=100": [],
    "/actions/secrets?per_page=100": {"total_count": 0, "secrets": []},
    "/dependabot/secrets?per_page=100": {"total_count": 0, "secrets": []},
    "/vulnerability-alerts": None,
    "/automated-security-fixes": {"enabled": True, "paused": False},
    "/immutable-releases": {"enabled": False},
    "/private-vulnerability-reporting": {"enabled": True},
    "/code-scanning/default-setup": {"state": "configured"},
    "/rulesets?per_page=100": [
        {"id": 1, "target": "branch", "enforcement": "active"},
        {"id": 2, "target": "tag", "enforcement": "active"},
    ],
    "/rulesets/1": {
        "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"]}},
        "rules": [{"type": "deletion"}, {"type": "non_fast_forward"}],
        "name": "Protect main",
        "bypass_actors": [],
    },
    "/rulesets/2": {
        "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
        "rules": [{"type": "deletion"}, {"type": "update"}, {"type": "non_fast_forward"}],
        "name": "Protect release tags",
        "bypass_actors": [],
    },
}


def fake(changes=None, repo=None):
    """A getter over GOOD; a Response in changes replaces a path's answer."""
    answers = copy.deepcopy(GOOD)
    answers[""].update(repo or {})
    answers.update(changes or {})

    def get(path):
        assert path.startswith(BASE), path
        answer = answers.get(path[len(BASE):], Response(404, {"message": "Not Found"}))
        return answer if isinstance(answer, Response) else Response(200, answer)

    return get


def failing(results):
    return [r.detail for r in results if r.status in (script.DIFFERS, script.UNKNOWN)]


class PublicTest(unittest.TestCase):
    def test_baseline_passes(self):
        self.assertEqual([], failing(compare(REPO, "public", fake())))

    def test_each_repository_setting_is_checked(self):
        for name, value in (
            ("visibility", "private"),
            ("archived", True),
            ("has_wiki", True),
            ("has_projects", True),
            ("has_discussions", True),
            ("allow_squash_merge", False),
            ("allow_rebase_merge", False),
            ("allow_merge_commit", True),
            ("allow_auto_merge", False),
            ("delete_branch_on_merge", False),
            ("allow_update_branch", False),
            ("description", None),
        ):
            with self.subTest(name):
                found = failing(compare(REPO, "public", fake(repo={name: value})))
                self.assertEqual(1, len(found), found)
                self.assertIn(name, found[0])

    def test_each_endpoint_is_checked(self):
        for path, value, expected in (
            ("/actions/permissions/workflow",
             {"default_workflow_permissions": "write", "can_approve_pull_request_reviews": False},
             "default_workflow_permissions"),
            ("/actions/permissions/fork-pr-contributor-approval",
             {"approval_policy": "first_time_contributors"}, "approval_policy"),
            ("/actions/permissions/artifact-and-log-retention", {"days": 90}, "retention"),
            ("/pages", dict(GOOD["/pages"], https_enforced=False), "https_enforced"),
            ("/pages", dict(GOOD["/pages"], protected_domain_state="unverified"), "docs.example"),
            ("/pages", dict(GOOD["/pages"], protected_domain_state=None), "docs.example"),
            ("/pages", Response(500, {"message": "broken"}), "HTTP 500"),
            ("/actions/runners?per_page=100",
             {"total_count": 1, "runners": [{"name": "box"}]}, "self-hosted runners"),
            ("/hooks?per_page=100", Response(403, {"message": "Forbidden"}), "HTTP 403"),
            ("/automated-security-fixes", {"enabled": False, "paused": False}, "security updates"),
            ("/automated-security-fixes", {"enabled": True, "paused": True}, "paused"),
            ("/vulnerability-alerts", Response(404, {"message": "Not Found"}), "alerts are off"),
            ("/immutable-releases", {"enabled": True}, "immutable"),
            ("/private-vulnerability-reporting", {"enabled": False}, "vulnerability reporting"),
            ("/code-scanning/default-setup", {"state": "not-configured"}, "CodeQL"),
        ):
            with self.subTest(expected):
                found = failing(compare(REPO, "public", fake({path: value})))
                self.assertEqual(1, len(found), found)
                self.assertIn(expected, found[0])

    def test_unrestricted_actions(self):
        permissions = {"enabled": True, "allowed_actions": "all", "sha_pinning_required": False}
        found = failing(compare(REPO, "public", fake({"/actions/permissions": permissions})))
        self.assertEqual(2, len(found), found)

    def test_actions_off_without_workflows(self):
        changes = {
            "/actions/permissions": {"enabled": False},
            "/contents/.github/workflows": Response(404, {"message": "Not Found"}),
            "/code-scanning/default-setup": {"state": "not-configured"},
        }
        self.assertEqual([], failing(compare(REPO, "public", fake(changes))))

    def test_actions_on_without_workflows(self):
        changes = {"/contents/.github/workflows": Response(404, {"message": "Not Found"})}
        found = failing(compare(REPO, "public", fake(changes)))
        self.assertEqual(["Actions is on, but there are no workflows"], found)

    def test_rulesets_that_do_not_protect(self):
        branch, tag = GOOD["/rulesets?per_page=100"]
        for name, changes, expected in (
            ("none", {"/rulesets?per_page=100": []}, 5),
            ("branch only", {"/rulesets?per_page=100": [branch]}, 3),
            ("tags only", {"/rulesets?per_page=100": [tag]}, 2),
            ("disabled", {"/rulesets?per_page=100": [
                dict(branch, enforcement="disabled"), dict(tag, enforcement="disabled")]}, 5),
            ("another branch", {"/rulesets/1": dict(
                GOOD["/rulesets/1"],
                conditions={"ref_name": {"include": ["refs/heads/other"]}})}, 2),
            ("other tags", {"/rulesets/2": dict(
                GOOD["/rulesets/2"],
                conditions={"ref_name": {"include": ["refs/tags/beta*"]}})}, 3),
            ("a tag exempted", {"/rulesets/2": dict(
                GOOD["/rulesets/2"], conditions={"ref_name": {
                    "include": ["refs/tags/v*"], "exclude": ["refs/tags/v1"]}})}, 3),
            ("tags can move", {"/rulesets/2": dict(
                GOOD["/rulesets/2"],
                rules=[{"type": "deletion"}, {"type": "non_fast_forward"}])}, 1),
        ):
            with self.subTest(name):
                found = failing(compare(REPO, "public", fake(changes)))
                self.assertEqual(expected, len(found), found)

    def test_ruleset_bypass(self):
        actors = [{"actor_type": "RepositoryRole", "bypass_mode": "always"}]
        for path in ("/rulesets/1", "/rulesets/2"):
            for value, expected in ((actors, "bypassed by RepositoryRole"),
                                    (None, "bypass_actors was not returned")):
                with self.subTest(path, value=value):
                    found = failing(compare(REPO, "public", fake(
                        {path: dict(GOOD[path], bypass_actors=value)})))
                    self.assertEqual(1, len(found), found)
                    self.assertIn(expected, found[0])

    def test_shorter_retention_passes(self):
        changes = {"/actions/permissions/artifact-and-log-retention": {"days": 7}}
        self.assertEqual([], failing(compare(REPO, "public", fake(changes))))

    def test_pages_without_a_site_or_a_domain(self):
        for name, value in (("no site", Response(404, {"message": "Not Found"})),
                            ("no domain", {"https_enforced": True, "cname": None})):
            with self.subTest(name):
                self.assertEqual([], failing(compare(REPO, "public", fake({"/pages": value}))))

    def access(self, changes=None):
        results = compare(REPO, "public", fake(changes))
        self.assertEqual([], failing(results))
        return [r.detail for r in results if r.area == "access"]

    def test_access_by_the_owner_alone(self):
        self.assertEqual(["only the owner; no invitations, keys, webhooks or secrets"],
                         self.access())

    def test_access_is_one_line_without_secrets(self):
        lines = self.access({
            "/collaborators?per_page=100": [{"login": "helper", "role_name": "write"}],
            "/invitations?per_page=100": [
                {"invitee": {"login": "guest"}, "permissions": "read"},
                {"invitee": None, "permissions": "write"}],
            "/keys?per_page=100": [{"title": "deploy", "read_only": False}],
            "/hooks?per_page=100": [{"config": {"url": "https://hooks.example/in?token=abc"}}],
            "/actions/secrets?per_page=100": {"total_count": 1, "secrets": [{"name": "NPM"}]},
        })
        self.assertEqual([(
            "collaborators: helper (write); "
            "invitations: guest (read), someone without an account (write); "
            "deploy keys: deploy (write); webhooks: hooks.example; Actions secrets: NPM")], lines)

    def test_access_that_cannot_all_be_read(self):
        results = compare(REPO, "public", fake(
            {"/keys?per_page=100": Response(403, {"message": "Forbidden"})}))
        self.assertEqual([script.UNKNOWN], [r.status for r in results if r.area == "access"])

    def test_missing_value_is_unknown_not_ok(self):
        results = compare(REPO, "public", fake(repo={"security_and_analysis": None}))
        self.assertEqual(2, sum(r.status == script.UNKNOWN for r in results))

    def test_server_error_is_unknown(self):
        changes = {"/immutable-releases": Response(500, {"message": "broken"})}
        results = compare(REPO, "public", fake(changes))
        self.assertIn("HTTP 500: broken", [r.detail for r in results if r.status == script.UNKNOWN])


class OtherOutcomesTest(unittest.TestCase):
    def test_private_on_a_free_plan(self):
        upgrade = Response(403, {"message": "Upgrade to GitHub Pro or make this repository public"})
        results = compare(REPO, "private", fake(
            {"/rulesets?per_page=100": upgrade},
            {"visibility": "private", "security_and_analysis": None, "allow_auto_merge": False}))
        self.assertEqual([], failing(results))
        self.assertEqual(["merging", "rulesets"],
                         [r.area for r in results if r.status == script.NOT_OFFERED])

    def test_private_runners_are_listed(self):
        results = compare(REPO, "private", fake(
            {"/actions/runners?per_page=100": {"total_count": 1, "runners": [{"name": "box"}]}},
            {"visibility": "private"}))
        self.assertEqual([], failing(results))
        self.assertIn("1 self-hosted runners: box",
                      [r.detail for r in results if r.status == script.CHOICE])

    def test_private_merging(self):
        for name, value, expected in (
            ("allow_auto_merge", True, []),
            ("allow_auto_merge", None, ["allow_auto_merge"]),
            ("allow_update_branch", False, ["allow_update_branch"]),
        ):
            with self.subTest(name, value=value):
                found = failing(compare(REPO, "private", fake(
                    repo={"visibility": "private", name: value})))
                self.assertEqual(expected, [detail.split()[0] for detail in found])

    def test_archive(self):
        changes = {"/actions/permissions": {"enabled": False}}
        repo = {"archived": True}
        self.assertEqual([], failing(compare(REPO, "public-archive", fake(changes, repo))))
        found = failing(compare(REPO, "public-archive", fake(None, dict(repo, has_issues=True))))
        self.assertEqual(2, len(found), found)


class MainTest(unittest.TestCase):
    def run_main(self, *argv, get=None):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(list(argv), get or fake())
        return code, out.getvalue(), err.getvalue()

    def test_exit_codes(self):
        self.assertEqual(0, self.run_main(REPO, "--outcome", "public")[0])
        self.assertEqual(1, self.run_main(REPO, "--outcome", "private")[0])
        code, _, err = self.run_main(
            REPO, "--outcome", "public", get=lambda path: Response(404, {"message": "Not Found"}))
        self.assertEqual(2, code)
        self.assertIn("cannot read the repository", err)

    def test_rejects_a_bad_name(self):
        for name in ("example-repo", "a/b/c", "a/b?x=1", "--help/x"):
            with self.subTest(name), self.assertRaises(SystemExit):
                self.run_main(name, "--outcome", "public")

    def test_json(self):
        _, out, _ = self.run_main(REPO, "--outcome", "public", "--format", "json")
        self.assertEqual({"status", "area", "detail"}, set(json.loads(out)[0]))


class GhTest(unittest.TestCase):
    def call(self, code, stdout, stderr=""):
        done = mock.Mock(returncode=code, stdout=stdout, stderr=stderr)
        with mock.patch.object(script.subprocess, "run", return_value=done) as run:
            response = script.gh_get("repos/a/b")
        self.assertIn("GET", run.call_args[0][0])
        return response

    def test_responses(self):
        self.assertEqual(Response(200, {"a": 1}), self.call(0, '{"a": 1}'))
        self.assertEqual(Response(200, None), self.call(0, ""))
        self.assertEqual(404, self.call(1, '{"message": "Not Found", "status": "404"}').status)
        self.assertEqual(403, self.call(1, "", "gh: Forbidden (HTTP 403)").status)
        self.assertEqual(0, self.call(4, "", "To get started, run gh auth login").status)

    def test_missing_gh(self):
        missing = mock.patch.object(script.subprocess, "run", side_effect=FileNotFoundError)
        with missing, self.assertRaises(script.AccessError):
            script.gh_get("repos/a/b")


if __name__ == "__main__":
    unittest.main()
