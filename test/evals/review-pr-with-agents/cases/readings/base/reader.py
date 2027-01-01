"""Read meter readings."""

from datetime import date


def read(lines):
    """Yield the day and the kWh of each line that is not empty."""
    for line in lines:
        if line.strip():
            day, kwh = line.split(",")
            yield date.fromisoformat(day.strip()), float(kwh)
