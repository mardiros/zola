import ast
from collections.abc import Iterator
from pathlib import Path
from types import FunctionType
from typing import Any

from xcomponent import Catalog, Markup, XNode

from zola.domain.model import ComponentDefinition, ZolaComponent
from zola.services.parser import Parser


def compile_component(
    name: str, definition: ComponentDefinition, namespace: dict[str, Any]
) -> FunctionType:
    arguments = []

    for parameter, annotation in definition.parameters.items():
        arguments.append(
            ast.arg(
                arg=parameter,
                annotation=annotation,
            )
        )

    defaults = [
        definition.values[name]
        for name in definition.parameters
        if name in definition.values
    ]

    function = ast.FunctionDef(
        name=name,
        args=ast.arguments(
            posonlyargs=[],
            args=arguments,
            kwonlyargs=[],
            kw_defaults=[],
            defaults=defaults,
        ),
        body=[ast.Return(value=ast.Constant(value=f"<>{definition.template}</>"))],
        decorator_list=[],
    )

    module = ast.Module(
        body=[function],
        type_ignores=[],
    )

    module = ast.fix_missing_locations(module)

    code = compile(module, filename="<zola>", mode="exec")

    exec(code, namespace)  # noqa

    return namespace[name]


def evaluate_values(
    definition: ComponentDefinition,
    namespace: dict,
) -> dict[str, Any]:
    context = {}

    for name, expression in definition.values.items():
        code = compile(
            ast.Expression(body=expression),
            filename="<zola>",
            mode="eval",
        )

        context[name] = eval(code, namespace | context)

    return context


class ComponentLoader:
    def __init__(
        self,
        parser: Parser,
        source_dir: Path,
    ):
        self.source_dir = source_dir
        self.parser = parser
        self.catalog = Catalog()
        self.loading: set[Path] = set()
        self.loaded: dict[Path, ZolaComponent] = {}

    def resolve_import(self, path: Path, imported: ast.ImportFrom) -> Iterator[Path]:
        for alias in imported.names:
            if imported.module:
                zolafile = (
                    (
                        path.parents[imported.level - 1]
                        if imported.level
                        else self.source_dir
                    )
                    / imported.module
                    / (alias.name + ".zola")
                )
            else:
                zolafile = path.parent / (alias.name + ".zola")

            yield zolafile

    def register(self, path: Path, definition: ComponentDefinition) -> ZolaComponent:
        component_name = path.name.rstrip(".zola")
        namespace = {
            "Any": Any,
            "Markup": Markup,
            "XNode": XNode,
        }

        fn = compile_component(component_name, definition, namespace)
        xcomponent = self.catalog.component(component_name)(fn)
        return ZolaComponent(
            fn=xcomponent,
            context=evaluate_values(definition, namespace),
        )

    def load(self, path: Path) -> ZolaComponent:
        path = path.resolve()

        if path in self.loaded:
            return self.loaded[path]

        if path in self.loading:
            raise ImportError(f"Circular dependency: {path}")

        self.loading.add(path)

        definition = self.parser.parse_component_file(path)

        for imported in definition.imports:
            dependencies = self.resolve_import(path, imported)
            for dep in dependencies:
                self.load(dep)

        component = self.register(path, definition)

        self.loading.remove(path)
        self.loaded[path] = component
        return component
