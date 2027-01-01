# Index on save?

- Today the index is only built by `croft build`. With `croft watch`, a search misses whatever was
  written since the last build. Two people have asked about this.
- Rebuilding it takes 3.1 s on the 2,000-note sample (measured on the build machine, five runs).
- Juno thinks updating only the changed note would take well under a second. Nobody has tried it.
- Option: rebuild the whole index on every save. Simple. Saves then take seconds to show up.
- Option: update the index for the changed note only. The index file has no way to remove one note,
  so its format would have to change.
- Option: leave it, and say on the search page when the index was built.
- We don't know how big people's collections are.
