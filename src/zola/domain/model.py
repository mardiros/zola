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

    def __call__(self) -> str:
        """
        Generate webpage

        the call failed if the component is not the page, i.e, if the context is not
        complete and the components needs parameter not in the context.
        """
        return self.fn(**self.context)
