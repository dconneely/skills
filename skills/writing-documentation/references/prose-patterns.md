---
ownership: authored
adaptedFrom: https://github.com/blader/humanizer/blob/a32f24407364c74c812b43c15926d638bee1e072/SKILL.md
license: MIT
copyright: "2025 Siqi Chen"
modified: "Selected eleven technical before/after examples from humanizer's catalogue, unchanged, under new grouping and explanations; added locally written jargon, plain-word and abbreviation examples. Full terms in ../LICENCE."
---

# Prose Patterns

Examples of the filler and jargon that `scripts/prose_check.py` flags, with a fix for each. The
script's pattern families follow this file; keep the two in step. The examples in the first two
groups are humanizer's, kept in its US spelling.

## Contents

- Filler: contrasts, closers, openers, rejected options, writing about the document
- Formatting and hedging: bold labels, stacked qualifiers, missing actor
- Jargon: inflated words, unfamiliar terms, abbreviations, vague quantities, compressed sentences,
  varied terms
- Sources of the local examples

## Filler

### Contrast with a claim nobody made

State the point directly. Keep a contrast only when the reader actually holds the belief it
corrects.

Before:

> This does not mean every choice is equal. It means there is no external system that confirms which
> choice is right.

After:

> The choices differ, but no outside system will tell you which one is right.

Before:

> The options come from the selected item, no guessing.

After:

> The options come from the selected item, so the user does not have to guess.

### Closers that restate

Cut a closing line that repeats the paragraph. Keep one that adds a fact.

Before:

```text
Caching cuts repeat work.

That is the real win.

Retries hide brief outages.

That is the real win.
```

After:

```text
Caching cuts repeat work.

Retries hide brief outages.
```

### Openers that announce

Remove the run-up and make the point.

Before:

> Let's dive into how caching works in Next.js. Here's what you need to know.

After:

> Next.js caches data at multiple layers, including request memoization, the data cache, and the
> router cache.

A first sentence that restates its heading is the same pattern.

Before:

```markdown
## Performance

Speed matters.

When users hit a slow page, they leave.
```

After:

```markdown
## Performance

When users hit a slow page, they leave.
```

### Rejecting an option nobody proposed

Before:

> Session tokens are rotated every 24 hours. A tempting approach would be to rotate them by
> restarting the auth service on a cron job, but that would drop every active session. Rotation
> happens in place, and clients refresh transparently.

After:

> Session tokens rotate in place every 24 hours, and clients refresh transparently.

### Writing about the document instead of its subject

Before:

> This function was added to replace the previous approach of iterating through all items, which
> caused O(n²) performance.

After:

> This function uses a hash map for O(1) lookups, avoiding the O(n²) cost of iterating through every
> item.

Before:

> The figures below are drawn from each vendor's published pricing; anything we could not confirm is
> flagged rather than guessed.

After:

> Prices are each vendor's published rate. Two vendors publish nothing; call them.

## Formatting and hedging

### Bold labels on every item

Turn a labelled list into prose when the labels carry no information of their own.

Before:

> - **User Experience:** The user experience has been significantly improved with a new interface.
> - **Performance:** Performance has been enhanced through optimized algorithms.
> - **Security:** Security has been strengthened with end-to-end encryption.

After:

> The update adds a new interface, faster algorithms, and end-to-end encryption.

### Stacked qualifiers

Before:

> It could potentially possibly be argued that the policy might have some effect on outcomes.

After:

> The policy may affect outcomes.

### Missing actor

Before:

> No configuration file needed. The results are preserved automatically.

After:

> You do not need a configuration file. The system preserves the results automatically.

## Jargon

### Inflated words

Use the plain word. The script lists the common ones with a replacement.

Before:

> The installer leverages a manifest in order to facilitate idempotent provisioning.

After:

> The installer reads a manifest, so running it twice changes nothing.

### Terms the reader does not use daily

Name the reader first. Define a term that reader would not use every day, or replace it.

Before:

> Reconcile the drift between the desired and observed state.

After:

> Make the live configuration match the file again.

### Unexpanded abbreviations and noun stacks

Expand an abbreviation on its first use, unless every intended reader knows it. Break a stack of
three or more nouns into a phrase with verbs or prepositions.

Before:

> Record it in an ADR. The skill trigger evaluation harness reports a regression.

After:

> Record it in an architecture decision record (ADR). The harness that tests when the skill loads
> reports that it now loads less often.

### Vague quantities and pressure words

Give the figure, or say what the task takes.

Before:

> Caching significantly reduces start-up time, and setup is easy.

After:

> Caching cuts start-up from 4 s to 1 s. Setup is one command.

### Compressed sentences

Put the action in a verb, explain or drop the metaphor, and name what acts.

Before:

> Performing the migration of the configuration unlocks drift-free deploys, and the lock file
> decides which version wins.

After:

> Move the settings into the new file, and each deploy then uses the same settings. The installer
> reads the lock file to choose a version.

### Varied terms for one concept

Keep one term. A second word reads as a second thing.

Before:

> Add the profile to the manifest. The installer reads the config file at start-up.

After:

> Add the profile to the manifest. The installer reads the manifest at start-up.

## Sources of the local examples

The jargon examples are written for this skill. Their rules draw on the ideas of
[avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing/blob/a5d6bae7c0d762dbcff74ca86c17a7ac9fee4151/SKILL.md)
(synonym cycling),
[claude-style-patch](https://github.com/andrewroxby/claude-style-patch/blob/c67476d0d8cba9a8f6fd968f2afddae0e04684f8/STYLE.md)
(stacked compression) and
[Vercel's writing guidelines](https://github.com/vercel-labs/writing-guidelines/blob/83e2316b034cf572400513538e4e4da01c4cc742/command.md)
(vague quantities, metaphor verbs, personified artefacts). No text is copied from them.
