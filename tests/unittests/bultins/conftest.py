from collections.abc import Iterator

import pytest

from zola.registry import Settings


@pytest.fixture(autouse=True)
def base_path() -> str:
    return "/"


@pytest.fixture(autouse=True)
def upsettings(base_path: str, settings: Settings) -> Iterator[None]:
    old, settings.base_path = settings.base_path, base_path
    yield
    settings.base_path = old
