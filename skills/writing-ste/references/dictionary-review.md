---
ownership: authored
adaptedFrom: https://github.com/nuelcyoung/asd-ste100/tree/3fe2ccb51b1a98fb8d40aa88ec448575b8439ddb
license: MIT
copyright: "2026 Nuel Young Chukwunalu"
modified: "Rewritten from the source's dictionary-backed review workflow, requiring a legitimately obtained official source and explicit evidence status rather than assumed lexical compliance. Full terms in ../LICENCE."
---

# Dictionary-backed review

## Establish the evidence

Use the user's legitimately obtained official specification for the requested issue. The upstream
skill targeted Issue 9, dated January 2025. Do not infer the current issue from an older skill
snapshot. Use [ASD's official site](https://www.asd-ste100.org/) to confirm the issue when
necessary.

If the official source is missing, continue with structural and meaning review. State that lexical
verification is outstanding. Model recollection, third-party substitutions and bare word lists are
not authoritative evidence of approval.

Read the supplied source locally. Search individual entries as needed. Do not fetch unofficial
mirrors, bulk-extract the dictionary, bundle it with the skill or send documents to external
checking services. Do not reproduce dictionary tables in deliverables.

## Dictionary distribution and provenance

No dictionary is bundled. The [official site's copyright notice](https://www.asd-ste100.org/)
reserves ASD's rights. Its [downloads page](https://www.asd-ste100.org/STE_downloads.html) provides
the official acquisition route; availability without a fee is not an open redistribution licence.

The third-party
[`biz-dfch-asdste100vocab` package](https://pypi.org/project/biz-dfch-asdste100vocab/) advertises
Issue 9 vocabulary and declares `AGPL-3.0-or-later` in its version 0.8.1 package metadata. Its
[repository](https://github.com/dfch/biz.dfch.AsdSte100Vocab) also acknowledges ASD's copyright.
These notices do not establish a grant from ASD permitting this repository to redistribute the
dictionary data. Do not infer such permission from a software licence alone.

To add a distributable dictionary, first establish the data's source, applicable issue, exact data
licence and permission covering any third-party material. Preserve attribution and notices, assess
licence obligations, pin the version and verify entries against the intended standard. Without that
evidence, keep the dictionary external. The skill's MIT licence covers its adaptation and scripts,
not ASD's dictionary. `cspell.json` is a spelling aid, not an STE dictionary.

## Use a local official copy

Obtain the specification through ASD's official downloads page and keep it outside the checkout and
skill discovery directories. Supply its path and issue in the review request. Do not write a
machine-specific path into the skill or copy the PDF or extracted data into this repository.

Use available local document tools to search individual entries and record entry locations in the
review output. If the document is unreadable or the required tool is unavailable, report that
lexical verification is blocked. Continue only with clearly labelled structural and meaning review.
Do not download a substitute dictionary or install a document reader automatically.

## Review occurrences, not spellings

1. Classify the passage as procedural or descriptive.
2. Establish project terminology and its evidence before claiming a technical-term exception.
3. For each relevant word occurrence, identify its part of speech and meaning in that sentence.
4. Check the word form and its use against the actual entry and applicable writing rules. An
   approved base verb does not automatically approve every derived noun or adjective.
5. Record the source issue and entry location for an official ruling. Cite rule numbers only after
   checking them against the applicable specification.
6. Apply substitution safety. If the replacement changes the meaning, reject it even if its word
   form is approved. Restructure or keep the original wording as an unresolved departure.

Pay particular attention to imperatives, participles used as adjectives, technical verbs, nouns
derived from verbs, modals and words with restricted meanings. Do not infer a ruling solely from a
word's usual English part of speech.

## Report the status accurately

Use these evidence classes:

- **Officially checked:** the identified official entry was examined for this occurrence's form,
  part of speech and meaning.
- **Fallback-only:** a named secondary reference or model-based concern suggests an issue, but the
  official entry has not been checked.
- **Unresolved:** the applicable entry, interpretation or technical-term approval is missing.

For an unresolved item, identify the wording, context, reason and required evidence. Do not attach a
numerical compliance score or call a document compliant because a checker reports no findings. A
completed dictionary review is still not a complete review of all applicable writing rules.

UK English is the default for this installation. Preserve an applicable organisational spelling
directive. If the requested standard's spelling requirement and that directive conflict, report the
conflict rather than silently changing the user's spelling or asserting full conformity.
