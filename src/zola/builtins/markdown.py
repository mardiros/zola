import ast
import textwrap

from zola.builtins import url, url_for

try:
    import comrak
except ImportError:
    comrak = None
from xcomponent import Markup


def url_rewrite(inurl: str) -> str:
    if inurl.startswith("url_for"):
        try:
            expr = ast.parse(inurl, mode="eval")
        except SyntaxError:
            expr = None
        if (
            expr is not None
            and isinstance(expr.body, ast.Call)
            and isinstance(expr.body.func, ast.Name)
            and expr.body.func.id == "url_for"
        ):
            call = expr.body
            args = [ast.literal_eval(arg) for arg in call.args]
            kwargs = {kw.arg or "": ast.literal_eval(kw.value) for kw in call.keywords}
            return url_for(*args, **kwargs)

    outurl = url(inurl)
    if outurl.endswith(".md"):
        outurl = f"{outurl[:-3]}.html"
    return outurl


def markdown_to_markup(text: str) -> Markup:
    """Format the given markdown markup to html markup."""
    if comrak is None:
        raise ImportError(
            "Markdown features requires the optional markdown depencencies. "
            "Install 'zola[markdown]' in your project."
        )
    text = textwrap.dedent(text)
    opts = comrak.ExtensionOptions()
    opts.link_url_rewriter = url_rewrite
    html = comrak.render_markdown(text, opts)
    return Markup(html)
