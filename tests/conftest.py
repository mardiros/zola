from pathlib import Path

import bs4
import pytest


@pytest.fixture()
def root():
    return Path(__file__).parents[1]


@pytest.fixture
def source_dir(root) -> Path:
    return root / "tests" / "fixtures" / "src"


@pytest.fixture
def broken_dir(root) -> Path:
    return root / "tests" / "fixtures" / "broken_example"


@pytest.fixture
def public_dir(root) -> Path:
    return root / "tests" / "fixtures" / "public"


@pytest.fixture()
def soup():
    def bsoup(html: str):
        return bs4.BeautifulSoup(html.strip(), "html.parser")

    return bsoup


def normalize(node):
    if isinstance(node, bs4.NavigableString):
        return str(node).strip()

    if isinstance(node, bs4.Tag):
        return (
            node.name,
            tuple(sorted(node.attrs.items())),
            tuple(
                normalized
                for child in node.children
                if (normalized := normalize(child)) not in ("", None)
            ),
        )

    return None


@pytest.fixture()
def html_equals(soup):
    def html_equals(html: str, other: str):
        return normalize(soup(html)) == normalize(soup(other))

    return html_equals
