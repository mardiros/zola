import posixpath
from typing import TYPE_CHECKING, Any
from urllib.parse import quote

if TYPE_CHECKING:
    from zola.registry import Settings


class PageRegistry:
    def __init__(self, settings: "Settings") -> None:
        self._pages: dict[str, str] = {}
        self._settings = settings

    def register(self, name: str, url: str) -> None:
        if name in self._pages:
            raise ValueError(
                f"Duplicate route name: {name} ({self._pages[name]} and {url})"
            )

        self._pages[name] = self.base_url(url)

    def base_url(self, path: str) -> str:
        path = posixpath.normpath(
            f"{self._settings.base_path.rstrip('/')}/{path.lstrip('/')}"
        )
        return path

    def url_for(self, name: str, **kwargs: Any) -> str:
        try:
            pattern = self._pages[name]
        except KeyError:
            raise ValueError(f"Unknown route name: {name}") from None

        params = {key: quote(str(value), safe="") for key, value in kwargs.items()}

        return pattern.format(**params)

    def reset(self) -> None:
        """Remove all registered routes for the development server."""
        self._pages.clear()
