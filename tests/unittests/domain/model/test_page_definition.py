import textwrap
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest

from zola.datasource import MarkdownDatasource
from zola.domain.model import PageDefinition, ZolaComponent
from zola.domain.typing import DataSourceRecord


@pytest.fixture
def context() -> Mapping[str, Any]:
    return {}


@pytest.fixture
def dummy_component(context) -> ZolaComponent:

    def fn(datasource: DataSourceRecord):
        return str(datasource["markup"])

    return ZolaComponent(fn=fn, context=context)


def test_build_path(dummy_component: ZolaComponent):
    pdef = PageDefinition(
        component=dummy_component,
        route_pattern="/{slug}",
    )
    ret = pdef.build_path(DataSourceRecord({"slug": "one-two"}))
    assert ret == "/one-two"


def test_render_pages_datasource(source_dir: Path, dummy_component: ZolaComponent):
    pdef = PageDefinition(
        component=dummy_component,
        route_pattern="/{slug}",
        datasource=MarkdownDatasource("datasource/blog/*.md"),
    )
    ret = pdef.render_pages(source_dir)

    assert sorted(ret) == [
        (
            "/cutty-cats",
            textwrap.dedent(
                """\
                <h1>I love cats</h1>
                <p>the whole internet is in love with kitten, right?</p>
                """,
            ),
        ),
        (
            "/my-first-post",
            textwrap.dedent(
                """\
                <h1>frontmatter</h1>
                <p>welcome to my blog</p>
                """,
            ),
        ),
    ]
