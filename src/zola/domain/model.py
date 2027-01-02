import ast
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from zola.domain.typing import DataSourceRecord


class DataSource(Protocol):
    def load(self, source_dir: Path) -> Iterator[DataSourceRecord]: ...


@dataclass
class ComponentDefinition:
    imports: list[ast.ImportFrom]
    parameters: dict[str, ast.expr]
    values: dict[str, ast.expr]
    template: str


@dataclass
class ZolaComponent:
    fn: Callable[..., str]
    context: dict[str, Any]

    @property
    def route_name(self) -> str | None:
        return self.context.get("route_name")

    def __call__(self, record: DataSourceRecord | None = None) -> str:
        """
        Generate webpage content.

        the call failed if the component is not the page, i.e, if the context is not
        complete and the components needs parameter not
        in the context.
        """
        if record is not None:
            kwargs = {**self.context, "datasource": record}
            return self.fn(**kwargs)
        return self.fn(**self.context)


@dataclass
class PageDefinition:
    """Define webpage."""

    component: ZolaComponent
    route_pattern: str
    datasource: DataSource | None = None

    def render_pages(self, source_dir: Path) -> Iterator[tuple[str, str]]:
        """Render pages, return path and content."""
        if self.datasource is None:
            yield self.route_pattern, self.render_content()
        else:
            for record in self.datasource.load(source_dir):
                yield self.build_path(record["metadata"]), self.render_content(record)

    def render_content(self, record: DataSourceRecord | None = None) -> str:
        """Generate webpage."""
        return self.component(record)

    def build_path(self, params: DataSourceRecord) -> str:
        """Generage webpage final path."""
        return self.route_pattern.format(**params)
