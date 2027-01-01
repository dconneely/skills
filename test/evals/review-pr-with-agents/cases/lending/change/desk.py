"""What the desk sees when an item comes back."""

from fees import fee


def desk_line(loan, today):
    return f"{loan.item}: GBP {fee(loan, today):.2f} to pay"
