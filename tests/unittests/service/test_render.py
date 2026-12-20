from typing import Any

from zola.services.renderer import Renderer


def test_render_file(root, html_equals: Any):
    renderer = Renderer()
    page = renderer.render_file(root / "fixtures" / "hello_world.zola")
    assert html_equals(
        page,
        """
        <!DOCTYPE html>
        <html>
            <head>
                <title>Hello Zola</title>
                <meta content="" name="description"/>
            </head>
            <body>
                <p>Welcome to Zola</p>
            </body>
        </html>
        """,
    )
