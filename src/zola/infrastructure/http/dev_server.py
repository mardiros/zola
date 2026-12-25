from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from time import sleep

from zola.services.renderer import Renderer


def snapshot(source_dir: Path, public_dir: Path) -> dict[Path, tuple[int, int]]:
    return {
        **{
            file: (file.stat().st_mtime_ns, file.stat().st_size)
            for file in source_dir.rglob("*")
            if file.is_file()
        },
        **{
            file: (file.stat().st_mtime_ns, file.stat().st_size)
            for file in public_dir.rglob("*")
            if file.is_file()
        },
    }


def run_dev(
    source_dir: Path | str = "src",
    output_dir: Path | str = "dist",
    public_dir: Path | str = "dist",
    base_path: str = "/",
    host: str = "127.0.0.1",
    port: int = 8000,
) -> None:
    source_dir = Path(source_dir).resolve()
    output_dir = Path(output_dir).resolve()
    public_dir = Path(public_dir).resolve()

    if not source_dir.is_dir():
        raise NotADirectoryError(source_dir)

    renderer = Renderer(source_dir, output_dir, public_dir, base_path)

    def build() -> None:
        print("\nBuilding...")
        try:
            renderer.reset()
            renderer.render_dir()
            print("Build completed.")
        except NotADirectoryError as exc:
            print(f"Build failed: not a directory {exc}")
        except Exception as exc:  # noqa
            print(f"Build failed: {exc}")

    # Initial build
    build()

    # Start development server
    handler = partial(
        SimpleHTTPRequestHandler,
        directory=str(output_dir),
    )

    server = ThreadingHTTPServer((host, port), handler)
    server_thread = Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    print(f"Development server running at http://{host}:{port}")
    print("Watching for file changes...")

    previous_snapshot = snapshot(source_dir, public_dir)

    try:
        while True:
            sleep(0.5)

            current_snapshot = snapshot(source_dir, public_dir)

            if current_snapshot != previous_snapshot:
                previous_snapshot = current_snapshot
                build()

    except KeyboardInterrupt:
        print("\nStopping development server...")

    finally:
        print("\nShutting down")
        server.shutdown()
        server.server_close()
        server_thread.join()
        print("\nDone")
