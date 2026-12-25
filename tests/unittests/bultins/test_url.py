import pytest

from zola.builtins import url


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
