import os
import re
from pathlib import Path

from xcomponent import Catalog, XNode


def parse(source: str) -> tuple[str, str]:
    match = re.match(
        r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*\r?\n(.*)\Z",
        source,
        re.DOTALL,
    )

    if not match:
        raise ValueError("Invalid Zola file: missing Python block")

    return match.group(1), match.group(2)


class Renderer:
    def __init__(self, source_dir: Path | str | None = None) -> None:
        self.catalog = Catalog()
        if not isinstance(source_dir, Path):
            source_dir = Path(source_dir or os.getcwd())
        self.source_dir = source_dir

    def render_source(self, source: str) -> str:
        python_code, template = parse(source)

        context = {"catalog": self.catalog, "Catalog": Catalog, "XNode": XNode}

        exec(python_code, context)  # noqa

        return self.catalog.render(template.strip(), **context)

    def render_file(self, path: Path | str) -> str:
        if not isinstance(path, Path):
            path = Path(path)
        return self.render_source(path.read_text())
