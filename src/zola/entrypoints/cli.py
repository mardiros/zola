"""Command line interface."""

import argparse
import sys
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path
from typing import Any

from zola.infrastructure.http.dev_server import run_dev
from zola.services.renderer import Renderer


def set_builder_settings(parser: argparse.ArgumentParser):
    parser.add_argument(
        "--public-dir",
        default="public",
        help="Directory containing static assets (default: public)",
    )
    parser.add_argument(
        "--base-path",
        default="/",
        help="Path of the base url (default: /)",
    )
    parser.add_argument(
        "--out-dir",
        default="dist",
        help="Output directory (default: dist)",
    )
    parser.add_argument(
        "source",
        nargs="?",
        default="src",
        help="Source directory (default: src)",
    )


def build(*, source: str, out_dir: str, public_dir: str, base_path: str) -> int:
    source_path = Path(source).resolve()
    output_path = Path(out_dir).resolve()
    public_path = Path(public_dir).resolve()
    if source_path.is_file():
        print(f"Error: source must be a directory: {source}", file=sys.stderr)
        return 1

    if not source_path.is_dir():
        print(f"Error: source directory does not exist: {source}", file=sys.stderr)
        return 1

    try:
        Renderer(source_path, output_path, public_path, base_path).render_dir()
    except Exception as exc:  # noqa  # coverage: ignore
        print(f"Build failed: {exc}", file=sys.stderr)  # coverage: ignore
        return 1  # coverage: ignore

    print(f"Build completed: {out_dir}")
    return 0


def dev_command(
    *, source: str, out_dir: str, public_dir: str, base_path: str, host: str, port: int
) -> int:
    try:
        run_dev(
            source_dir=source,
            output_dir=out_dir,
            public_dir=public_dir,
            base_path=base_path,
            host=host,
            port=port,
        )
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="zola",
        description="Zola static site generator",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    build_parser = subparsers.add_parser(
        "build",
        help="Build the website",
    )
    set_builder_settings(build_parser)
    build_parser.set_defaults(func=build)

    dev_parser = subparsers.add_parser(
        "dev",
        help="Start development server",
    )
    dev_parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Development server host",
    )
    dev_parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Development server port",
    )
    set_builder_settings(dev_parser)
    dev_parser.set_defaults(func=dev_command)

    return parser


def parse_args(sys_args: Iterable[str]) -> tuple[Callable[..., int], Mapping[str, Any]]:
    parser = create_parser()
    args = parser.parse_args(sys_args)
    kwargs = vars(args)
    kwargs.pop("command")
    return kwargs.pop("func"), kwargs


def main(sys_args: Iterable[str] | None = None) -> int:
    func, kwargs = parse_args(sys_args or sys.argv[1:])
    return func(**kwargs)
