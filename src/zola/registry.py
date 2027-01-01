"""
Used to store all the rendering options, we can override using cli command,
maybe a configuration file later.
"""

from dataclasses import dataclass, field

from zola.services.page_registry import PageRegistry


@dataclass
class Settings:
    base_path: str = field(default="")
    """path of the base url."""


settings = Settings()
"""Settings singleton."""


page_registry = PageRegistry(settings)
"""Registry of pages."""
