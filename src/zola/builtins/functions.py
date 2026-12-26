from zola.registry import page_registry


def url(path: str) -> str:
    """Normalize the given path using the base_path."""
    if path.startswith(("http://", "https://", "mailto:", "#")):
        return path

    path = page_registry.base_url(path)

    if path.endswith(".zola"):
        path = f"{path[:-5]}.html"

    return path


def url_for(route_name: str) -> str:
    """Return the url of the given page by its route_name."""
    return page_registry.url_for(route_name)
