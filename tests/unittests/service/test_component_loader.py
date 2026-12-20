from typing import Any

from xcomponent import Catalog

from src.zola.services.parser import Parser
from zola.services.component_loader import ComponentLoader


def test_component_loader(root, html_equals: Any):
    parser = Parser()
    catalog = Catalog()
    loader = ComponentLoader(parser, catalog)
    page = loader.load(root / "fixtures" / "hello_world.zola")
    assert html_equals(
        page(),
        """
        <!DOCTYPE html>
        <html>
            <head>
                <title>Hello Zola</title>
                <meta name="description" content=""/>
            </head>
            <body><p>Welcome to Zola</p></body>
        </html>
        """,
    )
