"""Decide who has a flag."""

from buckets import bucket


def decide(flag, user, segments):
    """Whether a user has a flag, given the users of every segment."""
    if flag.on or user in flag.users:
        return True
    if any(user in segments[name] for name in flag.segments):
        return True
    return bucket(flag.name, user) < flag.percent
