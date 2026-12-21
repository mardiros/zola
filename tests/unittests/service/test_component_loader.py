from typing import Any

from src.zola.services.parser import Parser
from zola.services.component_loader import ComponentLoader


def test_component_loader(source_dir, html_equals: Any):
    parser = Parser()
    loader = ComponentLoader(parser, source_dir)
    page = loader.load(source_dir / "pages" / "hello_world.zola")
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


def test_component_loader_traverse_path(source_dir, html_equals: Any):
    parser = Parser()
    loader = ComponentLoader(parser, source_dir)
    page = loader.load(source_dir / "pages" / "subpage" / "index.zola")
    assert html_equals(
        page(),
        """
        <!DOCTYPE html>
        <html>
            <head>
                <title>Hello Zola</title>
                <meta name="description" content=""/>
            </head>
            <body><p>Welcome from subpage</p></body>
        </html>
        """,
    )
