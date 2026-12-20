from typing import Any

from zola.services.renderer import Renderer


def test_render_source(root, html_equals: Any):
    renderer = Renderer()
    page = renderer.render_source((root / "unittests" / "hello_world.zola").read_text())

    assert html_equals(
        page,
        """
        <!DOCTYPE html>
        <html>
            <head>
                <title>Hello Zola</title>
            </head>
            <body>
                <p>Welcome to Zola</p>
            </body>
        </html>
        """,
    )


def test_render_file(root, html_equals: Any):
    renderer = Renderer()
    page = renderer.render_file(root / "unittests" / "hello_world.zola")
    assert html_equals(
        page,
        """
        <!DOCTYPE html>
        <html>
            <head>
                <title>Hello Zola</title>
            </head>
            <body>
                <p>Welcome to Zola</p>
            </body>
        </html>
        """,
    )
