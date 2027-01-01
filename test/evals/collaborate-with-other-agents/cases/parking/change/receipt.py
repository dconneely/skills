"""The printed receipt."""


def receipt(arrive, leave, pence):
    """The lines of a receipt."""
    return [f"In  {arrive:%d/%m %H:%M}", f"Out {leave:%d/%m %H:%M}", f"Paid GBP {pence / 100}"]
