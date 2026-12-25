import ast
import textwrap
from ast import ImportFrom
from pathlib import Path

import pytest

from zola.services.parser import Parser, split_codefence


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


@pytest.mark.parametrize(
    "template,expected_frontmatter,expected_body",
    [
        pytest.param(
            textwrap.dedent(
                """
                ---
                1
                ---
                2
                """
            ),
            "1\n",
            "2",
            id="eazy",
        ),
        pytest.param(
            textwrap.dedent(
                """
                ---
                ---
                """
            ),
            "",
            "",
            id="empty",
        ),
        pytest.param(
            textwrap.dedent(
                """
                ---
                x: str = "---"
                ---
                2
                """
            ),
            'x: str = "---"\n',
            "2",
            id="--- in frontmatter",
        ),
        pytest.param(
            textwrap.dedent(
                """
                ---
                x: str
                ---
                ---
                """
            ),
            "x: str\n",
            "---",
            id="--- in template body",
        ),
        pytest.param(
            textwrap.dedent(
                """
                ---
                x: str = "---"
                ---
                ---
                """
            ),
            'x: str = "---"\n',
            "---",
            id="--- in both parts",
        ),
    ],
)
def test_split(template: str, expected_frontmatter: str, expected_body: str):
    frontmatter, body = split_codefence(template)
    assert frontmatter == expected_frontmatter
    assert body == expected_body


@pytest.mark.parametrize(
    "template",
    [
        pytest.param(
            textwrap.dedent(
                """
                """
            ),
            id="empty file",
        ),
        pytest.param(
            textwrap.dedent(
                """
                ---
                """
            ),
            id="once splitter",
        ),
    ],
)
def test_split_error(template: str):
    with pytest.raises(SyntaxError):
        split_codefence(template)


def test_parse_component():
    parser = Parser()
    component = parser.parse_component(
        textwrap.dedent("""
        ---
        from ..components import HtmlHead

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
                level=2,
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


def test_parse_component_file(source_dir: Path):
    parser = Parser()
    component = parser.parse_component_file(source_dir / "components" / "Layout.zola")
    assert (
        component.template
        == textwrap.dedent(
            """
            <!DOCTYPE html>
            <html>
                <HtmlHead title={title}/>
                <body>
                    {children}
                </body>
            </html>
            """
        ).strip()
    )


@pytest.mark.parametrize(
    "broken_file, error",
    [
        pytest.param(
            "broken_var_assign.zola",
            "Expected a simple variable assignment",
            id="invalid assign",
        ),
        pytest.param(
            "broken_var_anassign.zola",
            "Expected a simple variable declaration",
            id="invalid annotation",
        ),
    ],
)
def test_parse_error(broken_dir: Path, broken_file: str, error: str):
    parser = Parser()
    with pytest.raises(SyntaxError) as ctx:
        parser.parse_component_file(broken_dir / broken_file)

    assert error in str(ctx.value)
