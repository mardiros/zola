import ast
from pathlib import Path

from zola.domain.model import ComponentDefinition


def split_codefence(source: str) -> tuple[str, str]:
    parts = source.split("---\n", maxsplit=2)
    if len(parts) != 3:
        raise SyntaxError("Missing code fence.")

    return parts[1], parts[2].strip()


class Parser:
    def parse_component(self, source: str, filename="<zola>") -> ComponentDefinition:
        source, template = split_codefence(source)
        tree = ast.parse(source)

        imports = []
        parameters = {}
        values = {}

        for node in tree.body:
            line = ast.get_source_segment(source, node)

            if isinstance(node, ast.ImportFrom):
                imports.append(node)

            elif isinstance(node, ast.AnnAssign):
                if not isinstance(node.target, ast.Name):
                    raise SyntaxError(
                        "Expected a simple variable declaration",
                        (
                            filename,
                            node.lineno,
                            node.col_offset + 1,
                            line,
                        ),
                    )

                name = node.target.id

                parameters[name] = node.annotation

                if node.value is not None:
                    values[name] = node.value

            elif isinstance(node, ast.Assign):
                if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
                    raise SyntaxError(
                        "Expected a simple variable assignment",
                        (
                            filename,
                            node.lineno,
                            node.col_offset + 1,
                            line,
                        ),
                    )

                name = node.targets[0].id
                parameters[name] = ast.Name(id="Any", ctx=ast.Load())
                values[name] = node.value
            else:
                raise NotImplementedError(node)

        return ComponentDefinition(
            imports=imports,
            parameters=parameters,
            values=values,
            template=template,
        )

    def parse_component_file(self, path: Path) -> ComponentDefinition:
        return self.parse_component(path.read_text(), str(path))
