from zola.registry import settings


def url(path: str) -> str:
    if path.startswith(("http://", "https://", "mailto:", "#")):
        return path

    return f"{settings.base_path.rstrip('/')}/{path.lstrip('/')}"
