"""Who may do what."""

from dataclasses import dataclass

ROLES = ("owner", "editor", "viewer", "guest")


@dataclass
class User:
    name: str
    role: str

    def __post_init__(self):
        if self.role not in ROLES:
            raise ValueError(f"unknown role {self.role}")


def can_write(user):
    return user.role in ("owner", "editor")
