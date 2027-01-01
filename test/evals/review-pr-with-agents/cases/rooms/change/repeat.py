"""The days of a repeated booking."""

from calendar import monthrange


def add_months(moment, months):
    """The same day and time some months later, or the last day of a month that is too short."""
    index = moment.year * 12 + moment.month - 1 + months
    year, month = divmod(index, 12)
    return moment.replace(year=year, month=month + 1, day=min(moment.day, monthrange(year, month + 1)[1]))


def monthly(start, times):
    """The starts of a booking made once a month."""
    starts = [start]
    while len(starts) < times:
        starts.append(add_months(starts[-1], 1))
    return starts
