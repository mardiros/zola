"""
Used to store all the rendering options, we can override using cli command,
maybe a configuration file later.
"""

from dataclasses import dataclass, field


@dataclass
class _Settings:
    base_path: str = field(default="")
    """path of the base url."""


settings = _Settings()
"""Settings singleton."""
