import textwrap
from unittest import mock

import pytest

from zola.builtins.markdown import markdown_to_markup, url_rewrite
from zola.services.page_registry import PageRegistry


def test_url_rewrite_url_for(page_registry: PageRegistry):
    page_registry.register("subpage", "/subpage/index.html")
    assert url_rewrite("url_for('subpage')") == "/subpage/index.html"
    assert url_rewrite('url_for("subpage")') == "/subpage/index.html"
    assert (
        url_rewrite("url_for('subpage', fragment='sec22')")
        == "/subpage/index.html#sec22"
    )


@pytest.mark.parametrize("base_path", [pytest.param("/zola")])
def test_url_rewrite_not_a_call():
    assert url_rewrite("url_for") == "/zola/url_for"
    assert url_rewrite("url_forx('subpage')") == "/zola/url_forx('subpage')"
    assert url_rewrite("./doc.md") == "/zola/doc.html"


@pytest.mark.parametrize("base_path", [pytest.param("/zola")])
def test_url_rewrite_syntax_error():
    assert url_rewrite("url_for('subpage'") == "/zola/url_for('subpage'"


def test_markdown():
    text = textwrap.dedent(
        """
        # hello world!
        """
    )
    html = markdown_to_markup(text)
    assert str(html) == "<h1>hello world!</h1>\n"


@mock.patch("zola.builtins.markdown.comrak", None)
def test_importerror():
    with pytest.raises(ImportError) as ctx:
        markdown_to_markup("")
    assert str(ctx.value) == (
        "Markdown features requires the optional markdown depencencies. "
        "Install 'zola[markdown]' in your project."
    )


@pytest.mark.parametrize("base_path", [pytest.param("/zola")])
def test_link_rerewrite():
    text = textwrap.dedent(
        """
        [doc](./doc.md)
        """
    )
    html = markdown_to_markup(text)
    assert str(html) == """<p><a href="/zola/doc.html">doc</a></p>\n"""
