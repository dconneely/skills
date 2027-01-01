"""The text on the pay machine."""

GREETING = "Welcome. Please take your ticket."
THANKS = "Thank you. You have 15 minutes to leave."


def prompt(pence):
    return f"Please pay {pence // 100}.{pence % 100:02d}" if pence else THANKS
