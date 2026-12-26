import shutil
from pathlib import Path

from zola.domain.model import ZolaComponent
from zola.registry import page_registry, settings
from zola.services.component_loader import ComponentLoader
from zola.services.parser import Parser


class Renderer:
    def __init__(
        self,
        source_dir: Path | str = "src",
        output_dir: Path | str = "dist",
        public_dir: Path | str = "public",
        base_path: str = "/",
    ) -> None:
        self.source_dir = Path(source_dir).resolve()
        self.output_dir = Path(output_dir).resolve()
        self.public_dir = Path(public_dir).resolve()
        self.parser = Parser()
        self.loader = ComponentLoader(self.parser, self.source_dir, page_registry)
        settings.base_path = base_path
        self.pages: dict[Path, ZolaComponent] = {}

    def load(self, path: Path) -> ZolaComponent:
        """Render a zola page."""
        self.pages[path] = self.loader.load(path)
        return self.pages[path]

    def reset(self) -> None:
        page_registry.reset()
        self.loader = ComponentLoader(self.parser, self.source_dir, page_registry)

    def render_dir(
        self,
    ) -> None:

        pages_dir = self.source_dir / "pages"

        if not pages_dir.is_dir():
            raise NotADirectoryError(pages_dir)

        if (
            self.output_dir == self.source_dir
            or self.source_dir in self.output_dir.parents
        ):
            raise ValueError("Output directory cannot be inside source directory")

        if (
            self.public_dir == self.source_dir
            or self.source_dir in self.public_dir.parents
        ):
            raise ValueError("Public directory cannot be inside source directory")
        if self.public_dir in self.source_dir.parents:
            raise ValueError("Source directory cannot be inside public directory")

        if (
            self.output_dir == self.public_dir
            or self.public_dir in self.output_dir.parents
        ):
            raise ValueError("Output directory cannot be inside public directory")

        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)

        self.output_dir.mkdir(parents=True)

        # Load pages/components
        for file in sorted(pages_dir.rglob("*.zola")):
            self.load(file)

        # Render pages
        for file, page in self.pages.items():
            relative_path = file.relative_to(pages_dir)
            output_path = (self.output_dir / relative_path).with_suffix(".html")

            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(page(), encoding="utf-8")

        # Copy public assets
        if self.public_dir.is_dir():
            for file in self.public_dir.rglob("*"):
                if not file.is_file():
                    continue

                relative_path = file.relative_to(self.public_dir)
                output_path = self.output_dir / relative_path

                output_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(file, output_path)
