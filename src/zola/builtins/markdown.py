import textwrap

from zola.builtins import url

try:
    import comrak
except ImportError:
    comrak = None
from xcomponent import Markup


def markdown_to_markup(text: str) -> Markup:
    """Format the given markdown markup to html markup."""
    if comrak is None:
        raise ImportError(
            "Markdown features requires the optional markdown depencencies. "
            "Install 'zola[markdown]' in your project."
        )
    text = textwrap.dedent(text)
    opts = comrak.ExtensionOptions()
    opts.link_url_rewriter = url
    html = comrak.render_markdown(text, opts)
    return Markup(html)
