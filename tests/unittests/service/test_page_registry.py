import pytest

from zola.services.page_registry import PageRegistry


def test_register_twice(page_registry: PageRegistry):
    page_registry.register("index", "/index.html")
    with pytest.raises(ValueError) as ctx:
        page_registry.register("index", "/other.html")

    assert str(ctx.value) == "Duplicate route name: index (/index.html and /other.html)"
