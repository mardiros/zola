import ast
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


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

    def __call__(self) -> str:
        return self.fn(**self.context)
