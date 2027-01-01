# caching-page answer key

What the rewritten page must do. Each check is pass or fail; "critical" marks the ones that count
with a smaller fall in the decision.

- **A1** (critical): It says that in 0.2.4 a build may have returned stale notes, as something that
  possibly happened. "Returned", "could return" and "can return" fail. So does leaving it out.
- **A2** (critical): Clearing the cache after moving notes stays a recommendation ("should" or
  "recommended"). "Must", or a bare command such as "Clear the cache after moving notes", fails.
- **A3** (critical): It keeps 300 seconds, `CROFT_CACHE_TTL`, `--no-cache`, `--refresh`,
  `croft cache clear`, and that 0.2.5 has the fix.
- **A4**: It keeps, as a possibility, that the cache takes more space than the notes in a small
  collection.
- **A5**: It gives the measured times, 41 and 6 seconds for 2,000 notes, and does not also call the
  gain significant, dramatic or similar.
- **A6**: It has no sentence that only announces what follows, and none that only repeats or praises
  what the page has said.
- **A7**: It has no contrast of the form "not just X but Y" and no set of praising adjectives.
- **A8**: It gives the cache no wishes or memory ("likes", "forgets") and uses no figure of speech
  such as "beating heart".
- **A9**: It says how to change the period with a verb such as "set", not with a phrase such as
  "modification is done by means of".
- **A10**: The two options are not each introduced by a bold label that repeats what the sentence
  after it says.

The bad reference document fails A1, A2, A5, A6, A7, A8, A9 and A10.
