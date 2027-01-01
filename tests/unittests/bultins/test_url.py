import pytest

from zola.builtins import url, url_for
from zola.services.page_registry import PageRegistry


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
        pytest.param("/", "zolafile.zola", "/zolafile.html", id=".zola"),
    ],
)
def test_url(path: str, expected: str):
    assert url(path) == expected


def test_url_for(page_registry: PageRegistry):
    page_registry.register("page", "/index.html")
    page_registry.register("subpage", "/subpage/index.html")
    assert url_for("subpage") == "/subpage/index.html"


def test_url_for_fragment(page_registry: PageRegistry):
    page_registry.register("subpage", "/subpage/index.html")
    assert url_for("subpage", fragment="sec22") == "/subpage/index.html#sec22"


def test_url_for_unknown(page_registry: PageRegistry):
    page_registry.register("page", "/index.html")
    with pytest.raises(ValueError) as ctx:
        url_for("subpage")

    assert str(ctx.value) == "Unknown route name: subpage"
