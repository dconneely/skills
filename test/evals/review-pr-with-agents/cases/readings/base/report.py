"""Figures for the report."""

from reader import read


def total(lines):
    return sum(kwh for _, kwh in read(lines))
