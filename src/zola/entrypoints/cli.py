import argparse
import sys
from pathlib import Path

from zola.infrastructure.http.dev_server import run_dev
from zola.services.renderer import Renderer


def build(args: argparse.Namespace) -> int:
    source_dir = Path(args.source).resolve()
    output_dir = Path(args.out_dir).resolve()
    public_dir = Path(args.public_dir).resolve()
    base_path = args.base_path

    if not source_dir.is_dir():
        print(f"Error: source directory does not exist: {source_dir}", file=sys.stderr)
        return 1

    try:
        Renderer(source_dir, output_dir, public_dir, base_path).render_dir()
    except Exception as exc:  # noqa
        print(f"Build failed: {exc}", file=sys.stderr)
        return 1

    print(f"Build completed: {output_dir}")
    return 0


def dev_command(args: argparse.Namespace) -> int:
    try:
        run_dev(
            source_dir=args.source,
            output_dir=args.out_dir,
            public_dir=args.public_dir,
            base_path=args.base_path,
            host=args.host,
            port=args.port,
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

    build_parser.add_argument(
        "source",
        nargs="?",
        default="src",
        help="Source directory (default: src)",
    )

    build_parser.add_argument(
        "--public-dir",
        default="public",
        help="Directory containing static assets (default: public)",
    )

    build_parser.add_argument(
        "--base-path",
        default="/",
        help="Path of the base url (default: /)",
    )

    build_parser.add_argument(
        "--out-dir",
        default="dist",
        help="Output directory (default: dist)",
    )

    build_parser.set_defaults(func=build)

    dev_parser = subparsers.add_parser(
        "dev",
        help="Start development server",
    )

    dev_parser.add_argument(
        "source",
        nargs="?",
        default="src",
        help="Source directory (default: src)",
    )

    dev_parser.add_argument(
        "--public-dir",
        default="public",
        help="Directory containing static assets (default: public)",
    )

    dev_parser.add_argument(
        "--out-dir",
        default="dist",
        help="Output directory (default: dist)",
    )

    dev_parser.add_argument(
        "--base-path",
        default="/",
        help="Path of the base url (default: /)",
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

    dev_parser.set_defaults(func=dev_command)

    return parser


def main() -> int:
    parser = create_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
