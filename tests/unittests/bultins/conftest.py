import pytest

from zola.registry import settings


@pytest.fixture(autouse=True)
def base_path():
    return "/"


@pytest.fixture(autouse=True)
def upsettings(base_path: str):
    old, settings.base_path = settings.base_path, base_path
    yield
    settings.base_path = old
