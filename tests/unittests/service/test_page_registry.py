import pytest

from zola.services.page_registry import PageRegistry


def test_register_twice(page_registry: PageRegistry):
    page_registry.register("index", "/index.html")
    with pytest.raises(ValueError) as ctx:
        page_registry.register("index", "/other.html")

    assert str(ctx.value) == "Duplicate route name: index (/index.html and /other.html)"


def test_url_for(page_registry: PageRegistry):
    page_registry.register("blog-post", "/blog/{slug}.html")

    assert (
        page_registry.url_for("blog-post", slug="ärticle") == "/blog/%C3%A4rticle.html"
    )
