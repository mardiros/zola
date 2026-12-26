import ast
import importlib.util
from collections.abc import Iterator
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from types import FunctionType
from typing import Any

from xcomponent import Catalog, Markup, XNode

from zola.domain.model import ComponentDefinition, ZolaComponent
from zola.services.page_registry import PageRegistry
from zola.services.parser import Parser


class ImportType(Enum):
    ZOLA = "zola"
    PYTHON = "python"


@dataclass
class ImportDefinition:
    type: ImportType
    name: str
    path: Path | None = None
    obj: Any = None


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
    def __init__(self, parser: Parser, source_dir: Path, page_registry: PageRegistry):
        self.source_dir = source_dir
        self.parser = parser
        self.catalog = Catalog()
        self.loading: set[Path] = set()
        self.loaded: dict[Path, ZolaComponent] = {}
        self.page_registry = page_registry

    def resolve_import(
        self,
        path: Path,
        imported: ast.ImportFrom,
    ) -> Iterator[ImportDefinition]:
        for alias in imported.names:
            if imported.module:
                base_path = (
                    path.parents[imported.level - 1]
                    if imported.level
                    else self.source_dir
                )
                zolafile = (
                    base_path / imported.module.replace(".", "/") / f"{alias.name}.zola"
                )
            else:
                zolafile = path.parent / f"{alias.name}.zola"

            if zolafile.is_file():
                yield ImportDefinition(
                    type=ImportType.ZOLA,
                    name=alias.name,
                    path=zolafile,
                )
                continue

            module = None
            zolafile = None
            if imported.module:
                try:
                    spec = importlib.util.find_spec(imported.module)
                    if spec and spec.loader:
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        obj = getattr(module, alias.name)
                except (ImportError, ModuleNotFoundError, ValueError):
                    spec = None
                    obj = None
                except AttributeError:
                    spec = None
                    obj = None
                    if module and module.__file__:
                        # we can load zola component from python package.
                        zolafile = Path(module.__file__).parent / f"{alias.name}.zola"
                        if zolafile.is_file():
                            yield ImportDefinition(
                                type=ImportType.ZOLA,
                                name=alias.name,
                                path=zolafile,
                            )
                            continue

            if spec is not None:
                yield ImportDefinition(
                    type=ImportType.PYTHON,
                    name=alias.name,
                    obj=obj,
                )
                continue

            module_name = (
                f"{imported.module}.{alias.name}" if imported.module else alias.name
            )
            raise ImportError(f"Cannot resolve import '{module_name}' from '{path}'")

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

    def load_python(self, name: str, obj: Any):
        if callable(obj):
            self.catalog.function(name)(obj)
        else:
            raise NotImplementedError

    def load(self, path: Path) -> ZolaComponent:
        path = path.resolve()

        if path in self.loaded:
            return self.loaded[path]

        if path in self.loading:
            pathlist = list(map(str, self.loading))
            pathlast = pathlist.pop()
            paths = ", ".join(pathlist)
            raise ImportError(f"Circular dependency: {paths} and {pathlast}")

        self.loading.add(path)

        definition = self.parser.parse_component_file(path)

        for imported in definition.imports:
            dependencies = self.resolve_import(path, imported)
            for dep in dependencies:
                match dep.type:
                    case ImportType.PYTHON:
                        self.load_python(dep.name, dep.obj)
                    case ImportType.ZOLA:
                        assert dep.path
                        self.load(dep.path)

        component = self.register(path, definition)
        if component.route_name:
            relative_path = path.relative_to(self.source_dir / "pages")
            urlpath = "/" + relative_path.with_suffix(".html").as_posix()

            self.page_registry.register(component.route_name, urlpath)

        self.loading.remove(path)
        self.loaded[path] = component
        return component
