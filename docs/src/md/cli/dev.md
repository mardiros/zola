---
cmd: "dev"
title: "zola dev"
description: "Start a local development server with automatic rebuilds."
---

# zola dev

The `zola dev` command starts a local development server for your Zola website.

It builds your website, serves the generated files over HTTP and watches your
source directory for changes.
Whenever a file is modified, Zola automatically rebuilds the website.

## Basic usage

Start the development server from your project directory:

```
zola dev
```

By default, Zola uses `src/` as the source directory, `dist/` as the output directory
and starts the server at `http://127.0.0.1:8000`.

## Options

Source directory

Pass a directory as the first argument to specify where your source files are located.

```
zola dev website/
```

Output directory

Use `--out-dir` to change the build output directory.

```
zola dev --out-dir public/
```

Host

Use `--host` to specify the network interface on which the development server listens.

```
zola dev --host 0.0.0.0
```

Binding to `0.0.0.0` makes the server accessible from other devices on your local network.

Port

Use `--port` to select a different HTTP port.

```
zola dev --port 3000
```

## Automatic rebuilds

The development server monitors your source directory for file changes.

When a change is detected, Zola automatically:

- Detects the filesystem change.
- Rebuilds the website.
- Updates the generated files in the output directory.

The server continues running, so you can refresh your browser to see the latest changes.

## Stopping the server

Press `Ctrl+C` in your terminal to stop the development server.

## Examples

Use a custom source directory and port:

```
zola dev --port 3000 website/
```

Expose the server to your local network:

```
zola dev --host 0.0.0.0 --port 3000
```

## Production builds

The development server is intended for local development.
To generate a website for deployment, use
[`zola build`](url_for("zola-cli",cmd="build")) instead.
