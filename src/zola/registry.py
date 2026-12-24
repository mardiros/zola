from dataclasses import dataclass, field


@dataclass
class _Settings:
    base_path: str = field(default="/")
    """path of the base url."""


settings = _Settings()
