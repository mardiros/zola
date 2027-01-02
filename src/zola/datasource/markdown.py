from collections.abc import Iterator
from pathlib import Path

from zola.builtins.markdown import markdown_to_markup
from zola.domain.typing import DataSourceRecord

try:
    import frontmatter
except ImportError:
    frontmatter = None


class MarkdownDatasource:
    def __init__(self, pattern: str):
        self.pattern = f"./{pattern.lstrip('/')}"

    def load(self, source_dir: Path) -> Iterator[DataSourceRecord]:
        if frontmatter is None:
            raise ImportError(
                "Markdown features requires the optional markdown depencencies. "
                "Install 'zola[markdown]' in your project."
            )

        for pth in source_dir.glob(self.pattern):
            with pth.open() as f:
                post = frontmatter.load(f)
                markup = markdown_to_markup(post.content)

            yield DataSourceRecord({"metadata": post.metadata, "markup": markup})
