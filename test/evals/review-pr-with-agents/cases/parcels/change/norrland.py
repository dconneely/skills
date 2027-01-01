"""Read the files of Norrland: time;parcel;event;place, with local times and their offset from UTC,
such as 2026-05-01T10:30:00+02:00. Lines that start with # are comments."""

from datetime import datetime

import codes
from store import Event

EVENT = {"10": codes.TAKEN, "20": codes.DEPOT, "21": codes.DEPOT, "30": codes.OUT, "35": codes.FAILED,
         "40": codes.DONE}


def parse(line):
    """The event on a line, or None for a comment."""
    if line.startswith("#"):
        return None
    time, parcel, event, place = line.strip().split(";")
    return Event(parcel, EVENT[event], datetime.fromisoformat(time).isoformat(), place.title())
