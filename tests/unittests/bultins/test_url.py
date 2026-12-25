import pytest

from zola.builtins import url
from zola.registry import settings


@pytest.fixture(autouse=True)
def upsettings(base_path: str):
    old, settings.base_path = settings.base_path, base_path
    yield
    settings.base_path = old


@pytest.mark.parametrize(
    "base_path,path,expected",
    [
        pytest.param("", "/foo/bar", "/foo/bar", id="default"),
        pytest.param("", "foo/bar", "/foo/bar", id="no-explicit-absolute-path"),
        pytest.param("/", "/foo/bar", "/foo/bar", id="both-explicit"),
        pytest.param("/foo", "/bar", "/foo/bar", id="prefixed"),
        pytest.param("/foo/", "/bar", "/foo/bar", id="prefixed/"),
        pytest.param("/foo/", "../bar", "/bar", id="prefixed/"),
        pytest.param("", "https://foo/", "https://foo/", id="https"),
        pytest.param("", "http://foo/", "http://foo/", id="http"),
        pytest.param("", "mailto://", "mailto://", id="mail"),
    ],
)
def test_url(path: str, expected: str):
    assert url(path) == expected
