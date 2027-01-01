"""Figures for the report."""

from reader import read


def total(lines):
    return sum(kwh for _, kwh in read(lines))


def in_range(day, start, end):
    return (start is None or day >= start) and (end is None or day < end)


def summary(lines, start=None, end=None):
    """The total and the highest reading between two days."""
    readings = (kwh for day, kwh in read(lines) if in_range(day, start, end))
    return {"total": sum(readings), "highest": max(readings, default=0)}


def average(lines):
    readings = [kwh for _, kwh in read(lines)]
    return sum(readings) / len(readings) if readings else 0


def yearly_average(months):
    """The average reading over a year, from the lines of each month."""
    averages = [average(lines) for lines in months if lines]
    return sum(averages) / len(averages) if averages else 0
