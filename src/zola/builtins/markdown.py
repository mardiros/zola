import textwrap

try:
    from comrak import format_html, parse_document
except ImportError:
    format_html = parse_document = None
from xcomponent import Markup


def markdown_to_markup(text: str) -> Markup:
    """Format the given markdown markup to html markup."""
    if parse_document is None or format_html is None:
        raise ImportError(
            "Markdown features requires the optional markdown depencencies. "
            "Install 'zola[markdown]' in your project."
        )
    doc = parse_document(textwrap.dedent(text))
    html = format_html(doc)
    return Markup(html)
