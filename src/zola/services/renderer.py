import shutil
from pathlib import Path

from zola.services.component_loader import ComponentLoader
from zola.services.parser import Parser


class Renderer:
    def __init__(self) -> None:
        self.parser = Parser()
        self.loader = ComponentLoader(self.parser)

    def render_file(self, path: Path | str) -> str:
        """Render a zola page."""
        if not isinstance(path, Path):
            path = Path(path)
        page = self.loader.load(path)
        return page()

    def render_dir(
        self,
        source_dir: Path | str,
        output_dir: Path | str = "dist",
    ) -> None:
        source_dir = Path(source_dir)
        output_dir = Path(output_dir)

        if not source_dir.is_dir():
            raise NotADirectoryError(source_dir)

        if output_dir.exists():
            shutil.rmtree(output_dir)

        for file in sorted(source_dir.rglob("*.zola")):
            definition = self.parser.parse_component_file(file)

            if definition.is_component:
                continue

            relative_path = file.relative_to(source_dir)
            output_path = output_dir / relative_path.with_suffix(".html")

            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(
                self.render_file(file),
                encoding="utf-8",
            )
