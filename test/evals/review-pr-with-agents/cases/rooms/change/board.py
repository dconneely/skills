"""The sheet on the door of each room."""


def sheet(store, room, day):
    lines = [f"{room} on {day:%d %B}"]
    for booking in store.on(room, day):
        if booking.status != "cancelled":
            mark = "?" if booking.status == "held" else ""
            lines.append(f"{booking.start:%H:%M}-{booking.end:%H:%M} {booking.club}{mark}")
    return "\n".join(lines)
