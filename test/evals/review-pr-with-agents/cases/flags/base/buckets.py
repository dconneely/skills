"""Spread users evenly and repeatably."""

from hashlib import sha256


def bucket(name, user):
    """The bucket of a user, from 1 to 100. It is the same on every call, and differs between names."""
    return int(sha256(f"{name}/{user}".encode()).hexdigest(), 16) % 100 + 1


def group(experiment, user):
    """The half of an experiment that a user is in."""
    return "a" if bucket(experiment, user) <= 50 else "b"
