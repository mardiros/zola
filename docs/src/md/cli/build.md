---
cmd: "build"
title: "zola build"
description: "Build your Zola website into static HTML files."
---

# Build

The `zola build` command generates your website.
It processes all page files, resolves their components and
produces a static website ready to be deployed.

## Basic usage

Run the build command from your project directory:

```
zola build
```

By default, Zola reads files from `src/` and writes
the generated website to `dist/`.

## Options

### Source directory

You can specify a custom source directory by passing it
as a positional argument.

```
zola build website/
```

### Output directory

Use `--out-dir` to change where generated files
are written.

```
zola build --out-dir public/
```

You can combine both options:

```
zola build --out-dir public/ website/
```

## What happens during a build?

Zola processes your source directory and performs several steps:

- Scans the source directory for files.
- Identifies pages and reusable components.
- Resolves component dependencies.
- Evaluates page frontmatter.
- Renders pages into static HTML.
- Copies static assets without modification.






## Output structure

The generated directory preserves the source directory
structure. Page extensions are changed from
`.zola` to `.html`.

```
    {
        """
        src/
        ├── index.zola
        ├── about.zola
        ├── components/
        │   └── Layout.zola
        └── assets/
            └── logo.svg

        dist/
        ├── index.html
        ├── about.html
        └── assets/
            └── logo.svg
        """
    }
```

## Build output

When the build succeeds, Zola reports that the website
has been generated in the output directory.


```
Building...
Build completed: dist/
```

If an error occurs during parsing, component loading or
rendering, Zola reports the error and exits with a non-zero
status code.

## Next steps

Once your website has been generated, you can preview it
locally using the development server:

[`zola dev`](url_for("zola-cli",cmd="dev"))
