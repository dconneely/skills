---
ownership: authored
---

# Research and design decisions

Checked on 9 December 2026. These are public sources and original design decisions; no source prompt
or implementation is copied into this skill.

## Hosted Review Architecture

GitHub's [30 November engineering article][ensemble] describes independent discovery followed by
aggregation. Its then-current Balanced configuration has three GPT-6.1 Sol reviewers and a separate
GPT-6 Astra aggregator; Max has eight reviewers across model families and an aggregator. The article
reports diminishing returns after roughly three same-model runs and additional coverage from
complementary models. Every tier uses the same review prompt and tools.

The [product documentation][product] describes review effort as affecting analysis depth and says
the service uses a tuned mix of models, prompts and system behaviour. The effort, model routing and
the built-in prompt are not interchangeable with this skill's local runtime settings. The published
Balanced configuration is a dated product snapshot, not a guarantee of current or future routing.

The [enterprise-cloud documentation][enterprise] says hosted review can use head-branch repository
instructions, relevant skills and configured MCP servers. It excludes some file types, including
certain lockfiles, logs and SVGs. Dependency scanning is a preview option, off by default; human
validation remains necessary. This local procedure does not assume those hosted settings or scans.
Its full local inventory can be broader than the hosted reviewer's.

## Published Review Workflow

GitHub's [July engineering article][workflow] describes how it tuned the hosted reviewer's tool
instructions. The published summary says to start from the diff, form specific review questions,
narrow with path discovery and search, batch cheap discovery, then read focused ranges and batch
those reads. It also recommends simplifying a failed search once and discovering an uncertain path
instead of guessing. The article calls this an oversimplified account of the encoded behaviour; it
does not publish the complete instructions.

This skill applies that posture in the shared reviewer request: investigate a concrete question from
the diff, gather the smallest relevant evidence, and verify the trigger and consequence. This does
not prohibit reading unchanged code. Callers, guards and tests outside the diff can confirm or
refute a candidate, but a finding's relationship to the change must be stated separately.

The [Superpower Daily summary][secondary] describes the same GitHub article. It adds no hosted
prompt disclosure; the engineering article is the primary architecture source. Documentation
referring to GitHub CLI does not establish that GitHub Copilot CLI shares hosted prompts or review
tiers.

The article's example detection percentages assume a hypothetical per-bug probability and
independent draws. They are not measured probabilities for a local skill. Fresh conversations reduce
shared deliberation but do not remove shared model biases.

The default ensemble in this skill now follows the published Balanced topology: three discovery
sessions receive the same request and a separate fresh task aggregates their reports. The local
runtime may not support GitHub's model routing, and the hosted prompt is not public; this is a
topology match, not a reproduction of the service. The single-agent option remains a distinct local
procedure. Neither approach has a measured catch rate. Read
[reviewer evidence](reviewer-evidence.md) for the motivating PR and documented hosted-review
behaviour.

## Public Prompt and Session Evidence

The [Visual Studio Code (VS Code) legacy feedback prompt][legacy] is public, but is IDE-specific.
The [hosted-review client][client] packages base/head files and custom instructions into a service
request; its public source does not contain the hosted reviewer's system prompt. GitHub's
[review-code example][example] is another public artefact for Copilot Chat, not the hosted service
prompt.

The [code review instructions][review-instructions] explain which repository context can affect a
hosted run: repository-wide Copilot instructions, matching path-specific instructions, root agent
guidance and relevant skills. For hosted reviews, repository skills live under `.github/skills`;
this collection's `skills/review-pr-with-agents` path is not automatically loaded by that feature.
Relevant skills and MCP context are selected based on signals such as a review-focused skill name,
explicit instruction references and identifiers in the PR description. The GitHub and Playwright MCP
servers are enabled by default, subject to repository configuration.

For a specific review, GitHub documents comment-level attribution for skills, MCP servers and custom
instructions, and a link to the review session from the PR timeline. The [session
documentation][sessions] says logs expose reasoning and tool use. This can establish some of the
context and tools used in that run; it does not promise to reveal the service-wide system prompt.

GitHub's [custom-instruction tutorial][custom-instructions] recommends concise, specific rules and
documents unsupported requests, including changing comment formatting or the overview, blocking
merges, following external links, and vague demands such as "be more accurate." It also warns that
instruction following is non-deterministic and long files may be overlooked. Custom instructions can
shape review analysis, but are not a way to replace the product's output contract or guarantee
behaviour.

## Finding Quality and Evaluation

[ReviewBench][benchmark] publishes 219 PRs with golden findings, a 25-PR test set, its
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

## Open-source Panel and Recovery Pattern

The public [block/review orchestration][panel] runs panellists, a coordinator and, when there are
dropped candidates, a recovery judge. It records failed passes as degraded, retains original
candidates and records reasons for drops. Its [coordinator and judge prompts][prompts] distinguish
candidate discovery from verification and challenge unsupported rejection.

This informed explicit candidate accounting, evidence-backed rejection and the optional drop audit.
The local design differs: both discovery reviewers cover the whole change, no numerical confidence
threshold determines retention, and an unverified claim stays unresolved rather than becoming a
confirmed finding merely because it was not disproved.

The panel implementation uses Goose and provider APIs. This skill does not install or invoke it.
Native delegation avoids requiring another CLI or provider credential.

## Local Smoke Check and Portability

Two native code-review agents completed a bounded smoke check of an earlier Copilot-specific version
of this procedure in Copilot CLI 1.0.120 on macOS. There was no earlier-snapshot or single-agent
comparator; this result does not measure whether the procedure would have caught historical hosted
findings. The final portable protocol and its other execution transports have not had behavioural
evaluation. Original reports and the consolidated result remain outside the installed skill.

One report mistyped the head identifier. Its successful inspection command and output established
that it had read the correct target. The original report was preserved and the coordinator recorded
a separate evidence-backed correction. This informed exact snapshot matching and trace-based
correction rather than silently rewriting reports.

Initial wrong-directory Git failures recovered with explicit repository-rooted commands. One
reviewer searched parent directories for instruction-file metadata; the inspected source-read trace
showed no off-target source-file reads. This remains a scope warning and informed the explicit
parent/sibling search restriction. Native review roles were instruction-level, not
filesystem-enforced read-only permissions; fingerprints and available tool traces supplied the
checks.

For Copilot-specific invocation, completion behaviour and fallback limits, use
[the Copilot CLI adapter](copilot-cli.md). Other agents use their own native interfaces or an
explicitly approved external-process transport. The shared protocol does not require Copilot CLI.

[ensemble]:
  https://github.blog/ai-and-ml/github-copilot/more-agents-fewer-blind-spots-inside-github-copilot-code-review/
[enterprise]:
  https://docs.github.com/en/enterprise-cloud@latest/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/code-review
[product]:
  https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/code-review
[workflow]:
  https://github.blog/ai-and-ml/github-copilot/better-tools-made-copilot-code-review-worse-heres-how-we-actually-improved-it/
[review-instructions]: https://docs.github.com/en/copilot/how-tos/use-copilot-agents/use-code-review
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
