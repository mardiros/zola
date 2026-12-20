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

    @property
    def is_component(self) -> bool:
        return any(name not in self.values for name in self.parameters)


@dataclass
class ZolaComponent:
    fn: Callable[..., str]
    context: dict[str, Any]

    def __call__(self) -> str:
        """
        Generate webpage

        the call failed if the component is not the page, i.e, if the context is not
        complete and the components needs parameter not in the context.
        """
        return self.fn(**self.context)
