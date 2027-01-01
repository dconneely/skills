# flags

Feature flags for a web application.

- `store.py` holds the flags and the segments, which are named sets of users, and tells its
  listeners about every change.
- `decide.py` works out whether a user has a flag, and `client.py` is what the application calls. It
  keeps its answers, because pages ask for the same flags many times.
- `preview.py` counts the users a flag would reach with other settings.
- `audit.py` logs the changes, and `buckets.py` spreads the users of an experiment over groups.

A flag is on for a user if it is on for everyone, names the user, names a segment that the user is
in, or has a percentage that covers the user. Raising the percentage never takes a flag from a user.
