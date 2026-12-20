from pathlib import Path

from zola.services.renderer import Renderer


def test_render_file(source_dir, tmp_path: Path):
    renderer = Renderer()
    renderer.render_dir(source_dir, output_dir=tmp_path)

    assert (tmp_path / "hello_world.html").is_file()
    assert (tmp_path / "subpage" / "index.html").is_file()
    assert not (tmp_path / "components" / "Layout.html").exists()
    assert not (tmp_path / "components" / "HtmlHead.html").exists()
