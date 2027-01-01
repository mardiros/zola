from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any
from unittest import mock

import pytest

import zola.registry
from zola.entrypoints.cli import build, dev_command, main, parse_args
from zola.services.page_registry import PageRegistry


@pytest.fixture(autouse=True)
def page_registry() -> Iterator[PageRegistry]:
    yield zola.registry.page_registry
    zola.registry.page_registry.reset()


@pytest.fixture
def build_args():
    return {
        "source": "src",
        "out_dir": "dist",
        "public_dir": "public",
        "base_path": "/zola/",
    }


@pytest.fixture
def dev_args(build_args: Mapping[str, Any]):
    return {
        **build_args,
        "host": "127.0.0.1",
        "port": 8000,
    }


@pytest.mark.parametrize(
    "args,expected_fn,expected_args",
    [
        pytest.param(
            ["build"],
            build,
            {
                "public_dir": "public",
                "base_path": "/",
                "out_dir": "dist",
                "source": "src",
            },
            id="build",
        ),
        pytest.param(
            ["build", "docs/src"],
            build,
            {
                "public_dir": "public",
                "base_path": "/",
                "out_dir": "dist",
                "source": "docs/src",
            },
            id="build [source]",
        ),
        pytest.param(
            ["build", "--base-path", "/zola/"],
            build,
            {
                "public_dir": "public",
                "base_path": "/zola/",
                "out_dir": "dist",
                "source": "src",
            },
            id="build --base-path [path]",
        ),
        pytest.param(
            [
                "build",
                "--base-path=/zola/",
                "--public-dir=docs/public",
                "--out-dir=_build",
                "docs/src",
            ],
            build,
            {
                "public_dir": "docs/public",
                "base_path": "/zola/",
                "out_dir": "_build",
                "source": "docs/src",
            },
            id="build all-args",
        ),
        pytest.param(
            ["dev"],
            dev_command,
            {
                "host": "127.0.0.1",
                "port": 8000,
                "public_dir": "public",
                "base_path": "/",
                "out_dir": "dist",
                "source": "src",
            },
            id="dev",
        ),
        pytest.param(
            [
                "dev",
                "--host=0.0.0.0",
                "--port=8888",
                "--base-path=/zola/",
                "--public-dir=docs/public",
                "--out-dir=_build",
                "docs/src",
            ],
            dev_command,
            {
                "host": "0.0.0.0",
                "port": 8888,
                "public_dir": "docs/public",
                "base_path": "/zola/",
                "out_dir": "_build",
                "source": "docs/src",
            },
            id="dev all args",
        ),
    ],
)
def test_parse_args(
    args,
    expected_fn,
    expected_args,
):
    func, kwargs = parse_args(args)
    assert func == expected_fn
    assert kwargs == expected_args


def test_build_source_is_invalid(
    source_dir: Path,
    public_dir: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
):
    built_signal = build(
        source=str(source_dir / "w00t"),
        out_dir=str(tmp_path),
        public_dir=str(public_dir),
        base_path="",
    )
    assert built_signal == 1
    assert not (tmp_path / "style.css").is_file()
    captured = capsys.readouterr()
    assert (
        captured.err
        == f"Error: source directory does not exist: {source_dir / 'w00t'}\n"
    )


def test_build_source_is_file(
    source_dir: Path,
    public_dir: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
):
    built_signal = build(
        source=str(source_dir / "pages" / "hello_world.zola"),
        out_dir=str(tmp_path),
        public_dir=str(public_dir),
        base_path="",
    )
    assert built_signal == 1
    assert not (tmp_path / "style.css").is_file()
    captured = capsys.readouterr()
    assert (
        captured.err
        == f"Error: source must be a directory: {source_dir / 'pages' / 'hello_world.zola'}\n"
    )


def test_build(
    source_dir: Path,
    public_dir: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
):
    built_signal = build(
        source=str(source_dir),
        out_dir=str(tmp_path),
        public_dir=str(public_dir),
        base_path="",
    )

    assert built_signal == 0
    assert (tmp_path / "style.css").is_file()
    assert (tmp_path / "hello_world.html").is_file()
    assert (tmp_path / "subpage" / "index.html").is_file()
    assert not (tmp_path / "components" / "Layout.html").exists()
    assert not (tmp_path / "components" / "HtmlHead.html").exists()

    captured = capsys.readouterr()
    assert captured.out == f"Build completed: {tmp_path}\n"


def test_main(
    source_dir: Path,
    public_dir: Path,
    tmp_path: Path,
):
    ret_sig = main(
        [
            "build",
            f"--public-dir={public_dir}",
            f"--out-dir={tmp_path}",
            str(source_dir),
        ]
    )
    assert ret_sig == 0
    assert (tmp_path / "hello_world.html").is_file()


@pytest.mark.parametrize(
    "exception",
    [
        OSError("Permission denied"),
        ValueError("Invalid configuration"),
    ],
)
@mock.patch("zola.entrypoints.cli.Renderer")
def test_build_command_error(
    mock_run_dev: mock.Mock,
    capsys: pytest.CaptureFixture[str],
    build_args: Mapping[str, Any],
    exception: Exception,
):
    mock_run_dev.side_effect = exception

    result = build(**build_args)

    assert result == 1
    mock_run_dev.assert_called_once()

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == f"Build failed: {exception}\n"


@mock.patch("zola.entrypoints.cli.run_dev")
def test_dev_command_success(mock_run_dev: mock.Mock, dev_args: Mapping[str, Any]):
    result = dev_command(**dev_args)

    assert result == 0
    mock_run_dev.assert_called_once_with(
        source_dir="src",
        output_dir="dist",
        public_dir="public",
        base_path="/zola/",
        host="127.0.0.1",
        port=8000,
    )


@pytest.mark.parametrize(
    "exception",
    [
        OSError("Permission denied"),
        ValueError("Invalid configuration"),
    ],
)
@mock.patch("zola.entrypoints.cli.run_dev")
def test_dev_command_error(
    mock_run_dev: mock.Mock,
    capsys: pytest.CaptureFixture[str],
    dev_args: Mapping[str, Any],
    exception: Exception,
):
    mock_run_dev.side_effect = exception

    result = dev_command(**dev_args)

    assert result == 1
    mock_run_dev.assert_called_once()

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == f"Error: {exception}\n"
