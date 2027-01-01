"""See what a change to a flag would do before it is made."""

from dataclasses import replace

from decide import decide


def reach(store, name, users, percent=None, without=()):
    """How many of some users would have a flag with another percentage, or without some segments."""
    flag = store.flag(name)
    trial = replace(flag, percent=flag.percent if percent is None else percent)
    trial.segments.difference_update(without)
    return sum(decide(trial, user, store.segments) for user in users)


def compare(store, name, users, percents):
    """The reach at each percentage, as lines for the owner."""
    return [f"{percent}%: {reach(store, name, users, percent)} of {len(users)}" for percent in percents]
