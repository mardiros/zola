package := 'zola'
default_test_suite := 'tests/unittests'

install:
    uv sync --group dev

update:
    uv sync --group dev

upgrade:
    uv sync --group dev --upgrade

doc:
    cd docs && uv run zola dev --out-dir=_build --base-path=/ src

builddoc:
    uv run zola build \
        --public-dir=docs/public \
        --out-dir docs/_build \
        --base-path=/zola/ \
        docs/src

test: lint typecheck unittest

lf:
    uv run pytest -sxvvv --lf

unittest test_suite=default_test_suite:
    uv run pytest -sxv {{test_suite}}

lint:
    uv run ruff check .

typecheck:
    uv run ty check src/ tests/

fmt:
    uv run ruff check --fix .
    uv run ruff format src tests
    uv run ty check --fix src/ tests/

cov test_suite=default_test_suite:
    rm -f .coverage
    rm -rf htmlcov
    uv run pytest --cov-report=html --cov={{package}} {{test_suite}}
    xdg-open htmlcov/index.html

release major_minor_patch: test && changelog
    uv version --bump {{major_minor_patch}}

changelog:
    uv run python scripts/write_changelog.py
    cat CHANGELOG.md >> CHANGELOG.md.new
    rm CHANGELOG.md
    mv CHANGELOG.md.new CHANGELOG.md
    $EDITOR CHANGELOG.md

publish:
    git commit -am "Release $(uv version --short --no-color)"
    git tag "v$(uv version --short --no-color)"
    git push origin "v$(uv version --short --no-color)"
    git push origin main
