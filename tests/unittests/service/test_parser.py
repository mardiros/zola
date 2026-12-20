import ast
import textwrap
from ast import ImportFrom
from pathlib import Path

from zola.services.parser import Parser


def ast_equals(left: ast.AST, right: ast.AST):
    return ast.dump(left, include_attributes=False) == ast.dump(
        right,
        include_attributes=False,
    )


def ast_list_equals(left: list[ast.AST], right: list[ast.AST]) -> bool:
    return len(left) == len(right) and all(
        ast.dump(a, include_attributes=False) == ast.dump(b, include_attributes=False)
        for a, b in zip(left, right)
    )


def ast_dict_equals(
    left: dict[str, ast.AST],
    right: dict[str, ast.AST],
) -> bool:
    return left.keys() == right.keys() and all(
        ast.dump(left[key], include_attributes=False)
        == ast.dump(right[key], include_attributes=False)
        for key in left
    )


def test_parse_component():
    parser = Parser()
    component = parser.parse_component(
        textwrap.dedent("""
        ---
        from .components import HtmlHead

        title: str = "hello"
        children: XNode
        ---
        <html/>
        """)
    )
    assert ast_list_equals(
        component.imports,  # type: ignore
        [
            ImportFrom(
                module="components",
                names=[ast.alias(name="HtmlHead", asname=None)],
                level=1,
                is_lazy=0,
            )
        ],
    )
    assert ast_dict_equals(
        component.parameters,  # type: ignore
        {
            "title": ast.Name(id="str", ctx=ast.Load()),
            "children": ast.Name(id="XNode", ctx=ast.Load()),
        },
    )
    assert ast_dict_equals(
        component.values,  # type: ignore
        {
            "title": ast.Constant(value="hello", kind=None),
        },
    )

    assert component.template == "<html/>"


def test_parse_component_file(root: Path):
    parser = Parser()
    component = parser.parse_component_file(
        root / "fixtures" / "components" / "Layout.zola"
    )
    assert (
        component.template
        == textwrap.dedent(
            """
            <>
                <!DOCTYPE html>
                <html>
                    <HtmlHead title={title}/>
                    <body>
                        {children}
                    </body>
                </html>
            </>
            """
        ).strip()
    )
