import textwrap
from unittest import mock

import pytest

from zola.builtins.markdown import markdown_to_markup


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
