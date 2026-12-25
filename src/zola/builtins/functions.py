import posixpath

from zola.registry import settings


def url(path: str) -> str:
    """Normalize the given path using the base_path."""
    if path.startswith(("http://", "https://", "mailto:", "#")):
        return path

    path = posixpath.normpath(f"{settings.base_path.rstrip('/')}/{path.lstrip('/')}")

    if path.endswith(".zola"):
        path = f"{path[:-5]}.html"

    return path
