from pathlib import Path

import pytest
from xcomponent import Markup

from zola.domain.typing import DataSourceRecord
from zola.services.renderer import Renderer


@pytest.fixture
def renderer(source_dir: Path, public_dir: Path, tmp_path: Path):
    ret = Renderer(
        source_dir,
        output_dir=tmp_path,
        public_dir=public_dir,
    )
    yield ret
    ret.reset()


def test_reset(renderer: Renderer):
    loader = renderer.loader
    renderer.reset()
    assert loader != renderer.loader


def test_render_dir(renderer: Renderer, tmp_path: Path):
    renderer.render_dir()

    assert (tmp_path / "style.css").is_file()
    assert (tmp_path / "scripts" / "dummy.js").is_file()
    assert (tmp_path / "hello_world.html").is_file()
    assert (tmp_path / "subpage" / "index.html").is_file()
    assert not (tmp_path / "components" / "Layout.html").exists()
    assert not (tmp_path / "components" / "HtmlHead.html").exists()


def test_render_dir_no_page(broken_dir: Path, public_dir: Path, tmp_path: Path):
    renderer = Renderer(
        broken_dir,
        output_dir=tmp_path,
        public_dir=public_dir,
    )
    with pytest.raises(NotADirectoryError) as ctx:
        renderer.render_dir()

    assert str(ctx.value) == str(broken_dir / "pages")


def test_render_out_in_source(source_dir: Path, public_dir: Path):
    renderer = Renderer(
        source_dir,
        output_dir=source_dir / "out",
        public_dir=public_dir,
    )
    with pytest.raises(ValueError) as ctx:
        renderer.render_dir()
    assert str(ctx.value) == "Output directory cannot be inside source directory"


def test_render_public_in_source(source_dir: Path, tmp_path: Path):
    renderer = Renderer(
        source_dir,
        output_dir=tmp_path,
        public_dir=source_dir / "public",
    )
    with pytest.raises(ValueError) as ctx:
        renderer.render_dir()
    assert str(ctx.value) == "Public directory cannot be inside source directory"


def test_render_source_in_public(public_dir: Path, tmp_path: Path):
    renderer = Renderer(
        public_dir / "source",
        output_dir=tmp_path,
        public_dir=public_dir,
    )
    with pytest.raises(ValueError) as ctx:
        renderer.render_dir()
    assert str(ctx.value) == "Source directory cannot be inside public directory"


def test_render_out_in_public(source_dir: Path, public_dir: Path):
    renderer = Renderer(
        source_dir,
        output_dir=public_dir / "out",
        public_dir=public_dir,
    )
    with pytest.raises(ValueError) as ctx:
        renderer.render_dir()
    assert str(ctx.value) == "Output directory cannot be inside public directory"


@pytest.mark.parametrize(
    "template,expected", [pytest.param("markdown.zola", "<h1>Hello world !</h1>\n")]
)
def test_render_markdown(
    renderer: Renderer, template: str, expected: str, source_dir: Path
):
    output = renderer.load(source_dir / "pages" / template).render_content()
    assert output == expected


@pytest.mark.parametrize(
    "template,expected",
    [
        pytest.param(
            "blog/[slug].zola",
            "<html><title>one</title><body><div>YOLO</div></body></html>",
        )
    ],
)
def test_render_markdown_datasource(
    renderer: Renderer, template: str, expected: str, source_dir: Path
):
    output = renderer.load(source_dir / "pages" / template).render_content(
        DataSourceRecord(
            {
                "metadata": {"title": "one", "slug": "the-one"},
                "markup": Markup("<div>YOLO</div>"),
            }
        )
    )
    assert output == expected
