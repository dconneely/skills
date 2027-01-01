"""Decide who has a flag."""


def decide(flag, user):
    return flag.on or user in flag.users
