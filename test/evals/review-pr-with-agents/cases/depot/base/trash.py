"""Delete shared files."""


def delete(files, user, name):
    """Delete a file. A guest may not."""
    if user.role == "guest":
        raise PermissionError(f"{user.name} may not delete")
    files.path(name).unlink()
