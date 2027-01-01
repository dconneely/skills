"""Read the files of Swift: parcel,status,time,place, with times in UTC such as 2026-05-01T08:30:00Z."""

import codes
from store import Event

STATUS = {"COLLECTED": codes.TAKEN, "HUB": codes.DEPOT, "ON VAN": codes.OUT, "NO ANSWER": codes.FAILED,
          "DELIVERED": codes.DONE}


def parse(line):
    parcel, status, time, place = line.strip().split(",")
    return Event(parcel, STATUS[status], time.replace("Z", "+00:00"), place)
