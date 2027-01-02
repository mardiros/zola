from pathlib import Path
from unittest import mock

import pytest

from zola.datasource import MarkdownDatasource


@mock.patch("zola.datasource.markdown.frontmatter", None)
def test_importerror(source_dir: Path):
    mds = MarkdownDatasource("")
    with pytest.raises(ImportError) as ctx:
        next(mds.load(source_dir))
    assert str(ctx.value) == (
        "Markdown features requires the optional markdown depencencies. "
        "Install 'zola[markdown]' in your project."
    )
