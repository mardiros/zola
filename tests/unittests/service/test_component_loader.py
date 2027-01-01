from pathlib import Path
from typing import Any

import pytest

from src.zola.services.parser import Parser
from zola.builtins import url, url_for
from zola.services.component_loader import ComponentLoader
from zola.services.page_registry import PageRegistry


@pytest.fixture
def component_loader(source_dir: Path, page_registry: PageRegistry):
    parser = Parser()
    loader = ComponentLoader(parser, source_dir, page_registry)
    return loader


def test_component_loader(
    source_dir: Path,
    component_loader: ComponentLoader,
    html_equals: Any,
):
    page = component_loader.load(source_dir / "pages" / "hello_world.zola")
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


def test_component_loader_traverse_path(
    source_dir, page_registry: PageRegistry, html_equals: Any
):
    parser = Parser()
    loader = ComponentLoader(parser, source_dir, page_registry)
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
            <body><a href="/">Home</a><p>Welcome from subpage</p></body>
        </html>
        """,
    )


def test_component_import_error(
    broken_dir, page_registry: PageRegistry, html_equals: Any
):
    parser = Parser()
    loader = ComponentLoader(parser, broken_dir, page_registry)
    with pytest.raises(ImportError) as ctx:
        loader.load(broken_dir / "broken_import.zola")

    assert (
        str(ctx.value)
        == f"Cannot resolve import 'foo.bar.baz' from '{broken_dir / 'broken_import.zola'}'"
    )


def test_component_circular_import(
    broken_dir, page_registry: PageRegistry, html_equals: Any
):
    parser = Parser()
    loader = ComponentLoader(parser, broken_dir, page_registry)
    with pytest.raises(ImportError) as ctx:
        loader.load(broken_dir / "circular_import.zola")

    assert (
        str(ctx.value)
        == f"Circular dependency: {broken_dir}/circular_import2.zola and {broken_dir}/circular_import.zola"
        or str(ctx.value)
        == f"Circular dependency: {broken_dir}/circular_import.zola and {broken_dir}/circular_import2.zola"
    )


def test_load_python(
    page_registry: PageRegistry,
    component_loader: ComponentLoader,
):
    page_registry.register("index", "/index.html")
    component_loader.load_python("url_for", url_for, "builtins")
    assert component_loader.catalog.render("<>{url_for('index')}</>") == "/index.html"
    # reload
    component_loader.load_python("url_for", url_for, "builtins")
    assert component_loader.catalog.render("<>{url_for('index')}</>") == "/index.html"


def test_load_python_runtimeerror(
    page_registry: PageRegistry,
    component_loader: ComponentLoader,
):
    page_registry.register("index", "/index.html")
    component_loader.load_python("url_for", url_for, "builtins")
    assert component_loader.catalog.render("<>{url_for('index')}</>") == "/index.html"
    with pytest.raises(RuntimeError) as ctx:
        component_loader.load_python("url_for", url, "builtins")

    assert str(ctx.value) == f"builtins.url_for has been altered ({url})"
