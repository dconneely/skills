# What published documentation skills offer

**Confidence:** medium - each candidate's main file was read at the pinned revision, but whether a
rule changes an agent's output is judged, not measured.

## Finding

As of 2026-11-21, no published skill does the job of
[`formatting-markdown`](../../skills/formatting-markdown/SKILL.md) or
[`writing-ste`](../../skills/writing-ste/SKILL.md) better.
[`writing-documentation`](../../skills/writing-documentation/SKILL.md) gained most from published
skills: verifying examples against the source, a mechanical prose check, and rules against filler
and compressed jargon. The table under Evidence says what each candidate contributed; read the
skills for their current guidance.

- `formatting-markdown`: published Markdown skills run `markdownlint-cli2 --fix` over a whole tree;
  none handles hook discovery, running Prettier before markdownlint, matching the two widths, or a
  run that processes no files.
- `writing-ste`: other STE skills are translations or forks, or apply STE to all output by default.
  Its upstream had not changed since its pinned revision.
- `writing-documentation`: before the survey it partly restated the owner's global agent
  instructions (tone, UK English, ASCII, heading case) and model defaults (read first, lead with the
  result, short paragraphs), and lacked rules to verify examples against the source, a guard against
  unneeded qualifiers, and a checker.

## Evidence

Candidates came from Anthropic's skills repository, the skills.sh leaderboard, Awesome Copilot, the
awesome lists named by agentskillsmarketplace.dev (VoltAgent, BehiSecc, hesreallyhim, sickn33), and
GitHub code searches for `SKILL.md` files about technical writing, documentation, Diataxis, Markdown
and AI-tone removal. Each candidate's main file was read at source; listings and marketplace
descriptions were used only to find candidates.

One test decided each rule: does it change what an agent does, or does it restate what a current
model or the owner's global agent instructions already make it do? The same test removed
`debugging-complex-failures` and `eliciting-implementation-decisions`.

The marketplaces checked (skills.sh, Anthropic's and OpenAI's catalogues, Awesome Copilot, SkillsMP,
Skills Directory, Tessl, Agensi, ClawHub) index the same GitHub sources and have no documentation
category, so they added candidates only through the lists above.

| Candidate                                                 | Licence                       | What it does                                                                            | Taken                                                                                                       |
| --------------------------------------------------------- | ----------------------------- | --------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| [developer-docs][developer-docs] and [readme-rewrite][rr] | CC0, MIT-0                    | Rules kept only where two of seven documentation sets practise them; blind-graded evals | Ideas: verify every example and fact; no placeholders; qualify only a named unverified fact                 |
| [humanizer][humanizer]                                    | MIT                           | Catalogue of AI-writing patterns, ranked, with before/after pairs                       | Eleven example pairs copied into `references/prose-patterns.md`; pattern families for `prose_check.py`      |
| [docs-sync-audit][docs-sync]                              | MIT                           | Read-only audit of documentation drift against code, with a script                      | Idea: the relative-link check in `prose_check.py`                                                           |
| [docs-guard][docs-guard]                                  | MIT                           | Checks every claim in documentation against the source                                  | Idea: search all documentation for a renamed or removed name in the same change                             |
| [Waza write][waza]                                        | MIT                           | Prose editing that cuts AI tone                                                         | Ideas: do not over-edit; name the material for each section before drafting                                 |
| [avoid-ai-writing][avoid]                                 | MIT                           | AI-pattern audit with a replacement table and a Vale package                            | Idea: one term per concept; recap transitions in the checker                                                |
| [claude-style-patch][style-patch]                         | CC0                           | A `CLAUDE.md` section constraining prose style                                          | Idea: compressed prose (nominalisations, metaphors, adjacency)                                              |
| [Vercel writing guidelines][vercel]                       | MIT                           | Documentation review rules                                                              | Ideas: vague quantities and pressure words; metaphor verbs; software given intentions; cold-open paragraphs |
| [document-release][document-release]                      | MIT                           | Updates documentation after a release, with a coverage map                              | Idea: link each new document from an index                                                                  |
| [Markdown accessibility instructions][accessibility]      | MIT                           | Review checklist for link text, alt text and headings                                   | Ideas, in `formatting-markdown`: the checks markdownlint cannot make                                        |
| [doc-coauthoring][doc-coauthoring]                        | not stated                    | Three-stage co-writing: interview, section-by-section drafting, reader test             | Nothing; see below                                                                                          |
| [writing-clearly-and-concisely][strunk]                   | MIT                           | Strunk's rules plus a short AI-word list                                                | Nothing; see below                                                                                          |
| [technical-writer][technical-writer]                      | MIT                           | Document types, facts from source, `[VERIFY]` markers                                   | Nothing new; its `[VERIFY]` markers conflict with the no-placeholders rule                                  |
| [documentation-diataxis][diataxis]                        | Apache-2.0                    | Classifies pages by Diataxis type                                                       | Nothing new; `references/document-purposes.md` covers it                                                    |
| [cw-mom][cw-mom]                                          | not stated                    | Reads a draft as a non-specialist and lists lost terms                                  | Nothing new; the optional reader test covers it                                                             |
| [simplified-technical-english][ste-alt]                   | MIT, ASD's word list excepted | STE applied to all technical output, with the ASD word list                             | Nothing; see below                                                                                          |

## Dead ends

- Marketplace and directory pages, including agentskillsmarketplace.dev, are vendor pages; their
  rankings and descriptions are not evidence of what a skill says. Only the source files were used.
- GitHub reports no licence for claude-style-patch, but its `LICENSE` file is CC0. Read a
  repository's licence file, not the API's summary.

Candidates rejected, and why:

- **doc-coauthoring.** Its interview and curation stages repeat what plan mode and the question tool
  already do, the reason `eliciting-implementation-decisions` was removed. Its reader test is
  already an option in `references/document-purposes.md`.
- **writing-clearly-and-concisely.** Strunk's rules are a current model's default, and its
  references cost up to about 25,000 tokens.
- **Vercel's writing-guidelines skill.** It fetches its rules from a branch each time it runs, so
  its behaviour changes without review, and much of it is Vercel house style (contractions,
  title-case navigation, TypeScript by default). Its ideas were taken from the rules file instead.
- **simplified-technical-english.** It applies STE by default rather than on request, and bundles
  the ASD-STE100 word list, which ASD owns. `writing-ste` is opt-in and bundles no dictionary.
- **Generic technical-writing skills** ([seb1n][seb1n], [a Microsoft Manual of Style skill][mmos])
  restate audience analysis, active voice and runnable examples, or suit only a team bound to one
  style guide.
- **Installing developer-docs unchanged.** It uses US spelling and resolves an unverifiable fact in
  favour of the least claim without asking. Its measured rules were adopted as ideas instead.
- **Vale.** Mature and used by several candidates, but another optional tool to install, and its
  stock rule sets are noisy. `prose_check.py` is standard-library Python.

## Open questions

No evals measure whether `writing-documentation`'s rules change output. developer-docs' evals (87%
of assertions passed with the skill, 56% for a skill the model wrote from memory, 46% with none)
show the method; the plan entry "Test writing-documentation" holds the work.

[developer-docs]:
  https://github.com/Kerrick/technical-writing-agent-skills/blob/04dff7b1a0ea1f96a1a072188de58dab3b0c1d79/skills/developer-docs/SKILL.md
[rr]:
  https://github.com/Kerrick/technical-writing-agent-skills/tree/04dff7b1a0ea1f96a1a072188de58dab3b0c1d79/skills/readme-rewrite
[humanizer]:
  https://github.com/blader/humanizer/blob/a32f24407364c74c812b43c15926d638bee1e072/SKILL.md
[docs-sync]:
  https://github.com/github/awesome-copilot/blob/f10fdb8b2660ce85c98f220b2f1ca24653768a5c/skills/docs-sync-audit/SKILL.md
[docs-guard]:
  https://github.com/amElnagdy/guard-skills/blob/ffa26036b7b5e77b20b5d679304a703b6fd1a43d/skills/docs-guard/SKILL.md
[waza]:
  https://github.com/tw93/Waza/blob/b944ba7b815f0c6fec21049e42e7d16efb2da565/skills/write/SKILL.md
[avoid]:
  https://github.com/conorbronsdon/avoid-ai-writing/blob/a5d6bae7c0d762dbcff74ca86c17a7ac9fee4151/SKILL.md
[style-patch]:
  https://github.com/andrewroxby/claude-style-patch/blob/c67476d0d8cba9a8f6fd968f2afddae0e04684f8/STYLE.md
[vercel]:
  https://github.com/vercel-labs/writing-guidelines/blob/83e2316b034cf572400513538e4e4da01c4cc742/command.md
[document-release]:
  https://github.com/garrytan/gstack/blob/f71e785e4e75ade984efddfd9e8692b206b1951d/document-release/SKILL.md
[accessibility]:
  https://github.com/github/awesome-copilot/blob/f10fdb8b2660ce85c98f220b2f1ca24653768a5c/instructions/markdown-accessibility.instructions.md
[doc-coauthoring]:
  https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/doc-coauthoring/SKILL.md
[strunk]:
  https://github.com/softaworks/agent-toolkit/blob/3027f20f3181758385a1bb8c022d4041dfb4de84/skills/writing-clearly-and-concisely/SKILL.md
[technical-writer]:
  https://github.com/OneWave-AI/claude-skills/blob/b2267d9171af4f56848d82992381b20b89b44056/technical-writer/SKILL.md
[diataxis]:
  https://github.com/canonical/copilot-collections/blob/481cc93be04a30c2918537a0087e9f81d4e0f0bf/skills/documentation-diataxis/SKILL.md
[cw-mom]:
  https://github.com/EveryInc/compound-writing/blob/90f043ca8c1b7dc86974babc0305cbc64b320e4f/skills/cw-mom/SKILL.md
[ste-alt]:
  https://github.com/0xpili/simplified-technical-english/blob/1e148d670cba46685ad2b4c3f2354a637a7fdbbe/SKILL.md
[seb1n]:
  https://github.com/seb1n/awesome-ai-agent-skills/blob/75865a5d037a4cdaa7f409a4ec14ab9b0292920b/writing-and-content/technical-writing/SKILL.md
[mmos]:
  https://github.com/pavithramailbox/Claude-ai-technical-writing-skill/tree/a15ea3a039715865e688712daa2a24c91d6deca8
