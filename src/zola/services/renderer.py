from pathlib import Path

from xcomponent import Catalog

from zola.services.component_loader import ComponentLoader
from zola.services.parser import Parser


class Renderer:
    def __init__(self) -> None:
        self.parser = Parser()
        self.catalog = Catalog()
        self.loader = ComponentLoader(self.parser, self.catalog)

    def render_file(self, path: Path | str) -> str:
        if not isinstance(path, Path):
            path = Path(path)
        page = self.loader.load(path)
        return page()
