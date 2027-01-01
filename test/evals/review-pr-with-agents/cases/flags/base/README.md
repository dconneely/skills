# flags

Feature flags for a web application.

- `store.py` holds the flags and tells its listeners about every change.
- `decide.py` works out whether a user has a flag, and `client.py` is what the application calls. It
  keeps its answers, because pages ask for the same flags many times.
- `audit.py` logs the changes, and `buckets.py` spreads the users of an experiment over groups.
