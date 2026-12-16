# What public evidence shows for reviewing pull requests with agents

**Confidence:** medium - GitHub's articles and documentation, the public source and one pull request
were read directly, but the hosted reviewer's prompt and model routing are not public, and
`review-pr-with-agents` has no measured catch rate.

Checked on 2026-12-09. Scope: how GitHub Copilot's hosted code review works, as far as it is public,
and open-source review panels, as the basis for the `review-pr-with-agents` skill. Method: read each
source, compare it with the reviews of one pull request, and run one smoke check. No source prompt
or implementation is copied into the skill.

## Finding

Public sources describe the hosted reviewer's structure and working method, but not its prompt. A
local skill can follow the structure. It cannot reproduce the service, and nothing here shows how
many of the hosted reviewer's findings it would catch.

| Idea                                                                | Adopted in `review-pr-with-agents`                                                        |
| ------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Three reviewers given the same request, then a separate aggregator  | The default ensemble in `SKILL.md`                                                        |
| Start from the diff, ask specific questions, read focused ranges    | `references/review-checklist.md`, "Diff-First Investigation and Finding Quality"          |
| Findings must be true, relevant, non-trivial and actionable         | The same section, and the aggregator's rules in `templates/consolidation-request.md`      |
| Account for every candidate, with evidence for each rejection       | The candidate ledger in `templates/consolidation-request.md`                              |
| A recovery judge for dropped candidates                             | The optional `audit=true` task                                                            |
| Exact snapshot matching, and corrections kept apart from the report | "Discover Independently" in `SKILL.md`, after a reviewer mistyped a commit                |
| No searches of parent or sibling directories                        | "Prepare One Review Target" in `SKILL.md`, after a reviewer searched outside the checkout |

Not adopted:

- GitHub's model routing, which the local runtime may not support. The skill keeps the user's
  configured models.
- A numerical confidence threshold. An unverified claim stays unresolved, rather than becoming a
  confirmed finding because it was not disproved.
- block/review's implementation, which uses Goose and provider APIs. Native delegation needs no
  other command-line tool or provider credential.

The single-agent passes are a separate local procedure, not based on the hosted design.

## Evidence

### Hosted review architecture

GitHub's [30 November engineering article][ensemble] describes independent discovery followed by
aggregation. Its then-current Balanced configuration has three GPT-6.1 Sol reviewers and a separate
GPT-6 Astra aggregator; Max has eight reviewers across model families and an aggregator. The article
reports diminishing returns after roughly three same-model runs and additional coverage from
complementary models. Every tier uses the same review prompt and tools.

The article's example detection percentages assume a hypothetical per-bug probability and
independent draws. They are not measured probabilities for a local skill. Fresh conversations reduce
shared deliberation but do not remove shared model biases.

The [product documentation][product] describes review effort as affecting analysis depth and says
the service uses a tuned mix of models, prompts and system behaviour. It describes project context
gathering, and notes that agentic capabilities can fall back to a more limited review when the
necessary environment is unavailable. The published Balanced configuration is a dated product
snapshot, not a guarantee of current or future routing.

The [enterprise-cloud documentation][enterprise] says hosted review can use head-branch repository
instructions, relevant skills and configured MCP servers. It excludes some file types, including
certain lockfiles, logs and SVGs, so the skill's full local inventory can be broader than the hosted
reviewer's. Dependency scanning is a preview option, off by default; human validation remains
necessary. The skill does not assume those hosted settings or scans.

### Hosted review workflow

GitHub's [July engineering article][workflow] describes how it tuned the hosted reviewer's tool
instructions. The published summary says to start from the diff, form specific review questions,
narrow with path discovery and search, batch cheap discovery, then read focused ranges and batch
those reads. It also recommends simplifying a failed search once and discovering an uncertain path
instead of guessing. The article calls this an oversimplified account of the encoded behaviour; it
does not publish the complete instructions.

The skill does not prohibit reading unchanged code. Callers, guards and tests outside the diff can
confirm or refute a candidate, but a finding's relationship to the change must be stated separately.

### Using the hosted reviewer

The [usage documentation][usage] describes:

- Lite, Balanced and Max review effort, with Adaptive selection also available in public preview.
  Max uses multiple high-reasoning models; repeated local runs are not equivalent to that service.
- Head-branch repository and path-specific custom instructions, root agent instructions and relevant
  repository skills under `.github/skills`. This collection's `skills/review-pr-with-agents` path is
  not loaded by that feature; sharing a review skill that way is a separate, user-authorised change.
- Skills and MCP context selected by signals such as a review-focused skill name, explicit
  instruction references and identifiers in the pull request's description. The GitHub and
  Playwright MCP servers are enabled by default, subject to repository configuration.
- Skill, MCP server and custom instruction attributions on comments, and a link from the pull
  request's timeline to the review session. The REST API exposes review effort and comment severity
  and sources.
- Re-reviews that can repeat resolved or downvoted comments. Replies to review comments are not
  visible to Copilot, and Copilot does not reply to them.

The [session documentation][sessions] says logs expose reasoning and tool use. This can establish
some of the context and tools used in that run; it does not promise to reveal the service-wide
system prompt.

GitHub's [custom-instruction tutorial][custom-instructions] recommends concise, specific rules and
documents unsupported requests, including changing comment formatting or the overview, blocking
merges, following external links, and vague demands such as "be more accurate." It also warns that
instruction following is non-deterministic and long files may be overlooked. Custom instructions can
shape review analysis, but are not a way to replace the product's output contract or guarantee
behaviour.

### Public prompts

The public material checked did not expose the hosted reviewer's system prompt or a built-in
reviewer skill:

- The [Visual Studio Code legacy feedback prompt][legacy] is public, but is specific to the editor.
- The [hosted-review client][client] packages base and head files and custom instructions into a
  service request. Its public source does not contain the hosted reviewer's system prompt.
- GitHub's [review-code example][example] is for Copilot Chat, and is not identified as the prompt
  used by the hosted reviewer.

### What one pull request showed

One pull request, which changed code, packaging, tests and release workflows, had four hosted
reviews at Balanced effort. They produced two inline findings, both in the first review: tests that
covered only one of the published architectures, and a shared hook that also handled a protocol
outside the scope its diagnostics claimed. Later reviews raised further concerns only in their
overviews, including an error that might be misclassified and a release-only path that had not been
validated. The pull request is not identified here, so a reader cannot check this account.

These checks in the skill come from that pull request. They are inferred from one case, not a
measured prediction model:

- Trace documented exclusions through shared callers, including both success and failure callbacks.
- Trace the tested artefact and architecture through promotion, rather than counting green jobs.
- Challenge error classification with nearby failure categories and nested exceptions.
- Recheck integration evidence after option or default changes.
- Read overview concerns as well as inline findings, separating defects from unexecuted validation
  and human-review questions.

### Finding quality and benchmarks

[ReviewBench][benchmark] publishes 219 pull requests with golden findings, a 25-PR test set, its
[method][methodology] and the [classifier prompt][classifier]. The classifier judges findings; it is
not Copilot's review-generation prompt. Its published quality bar is useful for evaluation: findings
must be true, relevant, non-trivial and actionable; generic advice and unsupported preferences count
as false positives; security claims need a specific vulnerable flow and impact. Scope is recorded
separately, so a pre-existing issue is not rejected solely because it is outside the changed lines.

The corpus includes findings from multiple producers, including Copilot code review; Copilot
accounts for about 44% of the full set's true-positive findings. It can test a local reviewer's
precision and recall against the published labels, but cannot establish parity with current Balanced
output, recover the hosted prompt or prove an online catch rate. The method records limitations from
incomplete ground truth, classifier and matcher errors, producer bias and different review
preferences. Its repeated leaderboard runs are averaged measurements, not three reviews whose
findings are automatically combined.

### An open-source review panel

The public [block/review orchestration][panel] runs panellists, a coordinator and, when there are
dropped candidates, a recovery judge. It records failed passes as degraded, retains original
candidates and records reasons for drops. Its [coordinator and judge prompts][prompts] distinguish
candidate discovery from verification and challenge unsupported rejection.

### Smoke check

Two native code-review agents completed a bounded smoke check of an earlier Copilot-specific version
of the procedure in Copilot CLI 1.0.120 on macOS. It had no comparison with an earlier snapshot or
the single-agent procedure, so it does not measure whether the procedure would have caught
historical hosted findings.

One report mistyped the head identifier. Its successful inspection command and output established
that it had read the correct target. The original report was preserved and the coordinator recorded
a separate evidence-backed correction.

Initial Git commands run from the wrong directory failed, and recovered with explicit
repository-rooted commands. One reviewer searched parent directories for instruction-file metadata;
the inspected source-read trace showed no off-target source-file reads. Native review roles were
instructions, not filesystem-enforced read-only permissions; fingerprints and available tool traces
supplied the checks.

### Explicit-only loading

The commit that added this skill reports 12 Copilot CLI sessions on macOS, recorded only in its
message. Skills marked explicit-only loaded in 0 of 4 test runs, and controls without the
restriction in 4 of 4. The message does not say what the other four sessions were, which requests or
Copilot CLI versions the runs used, or which skills they loaded, and the session logs are not kept
in this repository. Four runs per arm show that the restriction can stop a load, not how reliably it
does.

### A mixed-roster ensemble review

On 2026-12-14 another session ran the three-reviewer procedure, with the step that proposes the
roster, on a pre-publication privacy and secrets review of a small Kotlin Android repository (about
45 commits, reviewed as a whole branch from the root). It reported the run to this session; its logs
are not kept here.

- The session proposed a roster mixing vendors, models and harnesses, following the user's recorded
  preference, and asked once, with whether to fix known problems first as a second question. The
  user accepted both recommendations in one reply.
- Reviewer A was a native Claude Opus subagent; B was Antigravity CLI 1.5.30 with
  `gemini-4-neon-high`; C was OpenCode with `deepseek/deepseek-flash`; the aggregator was a fresh
  native Opus task. The models are those each runtime reported.
- A completed with 6 candidates. B completed in 795 s with 99 tool calls, none failed.
- C's first attempt was degraded: its deny rules refused every Git command, because OpenCode's
  `bash` patterns match case-insensitively. The report was kept and marked partial. A disclosed
  retry with allow rules naming the exact repository path completed in 214 s, with 27 Git commands,
  for USD 0.069.
- The aggregator gave each of 16 candidates exactly one disposition. All three reviewers found one
  root cause (exception messages written to the app's log). One reviewer alone found a real gap (the
  secret-scanning commit hook checked only staged changes, not history). Three candidates were left
  to the owner and six were rejected with evidence.
- Fingerprints of the read-only clones were unchanged before and after.

After the review, the owner found a leak no reviewer reported: the order of the commits showed what
the later, generalised code hides, because features were first written for one setup and generalised
afterwards. The owner squashed the history to one commit.

## Dead ends

- The [Superpower Daily summary][secondary] describes the same GitHub article as the 30 November
  source and adds no disclosure of the hosted prompt.
- Documentation referring to GitHub CLI does not establish that GitHub Copilot CLI shares hosted
  prompts or review tiers.

## Open questions

- What share of real defects, or of the hosted reviewer's findings, either mode catches. A run
  against ReviewBench would measure precision and recall against its labels.
- How the three-reviewer procedure behaves in Copilot CLI, and how often across other transports.
  Copilot CLI has run only an earlier version with two reviewers, and a mixed roster has run once.

[ensemble]:
  https://github.blog/ai-and-ml/github-copilot/more-agents-fewer-blind-spots-inside-github-copilot-code-review/
[enterprise]:
  https://docs.github.com/en/enterprise-cloud@latest/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/code-review
[product]:
  https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/code-review
[workflow]:
  https://github.blog/ai-and-ml/github-copilot/better-tools-made-copilot-code-review-worse-heres-how-we-actually-improved-it/
[usage]: https://docs.github.com/en/copilot/how-tos/use-copilot-agents/use-code-review
[sessions]:
  https://docs.github.com/en/copilot/how-tos/copilot-on-github/use-copilot-agents/manage-and-track-agents
[custom-instructions]: https://docs.github.com/en/copilot/tutorials/customize-code-review
[secondary]:
  https://superpowerdaily.com/posts/github-explains-how-eight-ai-reviewers-power-copilot-s-deepest-code-checks
[legacy]:
  https://github.com/microsoft/vscode/blob/857560b3576c70758f05412c2b8b2a10ae506d4e/extensions/copilot/src/extension/prompts/node/feedback/provideFeedback.tsx
[client]:
  https://github.com/microsoft/vscode/blob/857560b3576c70758f05412c2b8b2a10ae506d4e/extensions/copilot/src/extension/review/node/githubReviewAgent.ts#L557-L600
[example]:
  https://docs.github.com/en/copilot/tutorials/customization-library/prompt-files/review-code
[panel]:
  https://github.com/block/review/blob/0c13293f6f2dff3ee859bca29dd9b815da4314bf/review/review.go
[prompts]:
  https://github.com/block/review/tree/0c13293f6f2dff3ee859bca29dd9b815da4314bf/review/prompts
[benchmark]:
  https://github.com/review-bench/ReviewBench/tree/4055596a2bfa9e933a086e5311116f8b1c2b118a
[methodology]:
  https://github.com/review-bench/ReviewBench/blob/4055596a2bfa9e933a086e5311116f8b1c2b118a/docs/METHODOLOGY.md
[classifier]:
  https://github.com/review-bench/ReviewBench/blob/4055596a2bfa9e933a086e5311116f8b1c2b118a/scripts/classifier/prompts.ts
