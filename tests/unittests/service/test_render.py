from pathlib import Path

from zola.services.renderer import Renderer


def test_render_dir(root, source_dir: Path, tmp_path: Path):
    renderer = Renderer(
        source_dir,
        output_dir=tmp_path,
        public_dir=root / "tests" / "fixtures" / "public",
    )
    renderer.render_dir()

    assert (tmp_path / "style.css").is_file()
    assert (tmp_path / "hello_world.html").is_file()
    assert (tmp_path / "subpage" / "index.html").is_file()
    assert not (tmp_path / "components" / "Layout.html").exists()
    assert not (tmp_path / "components" / "HtmlHead.html").exists()
