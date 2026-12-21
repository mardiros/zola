# Zola

A Python static site generator with reusable components, layouts, and Python-powered templates.

Zola helps you build static websites using a simple file structure and reusable UI components.

## Features

- **Python-powered** — Use Python in your page frontmatter.
- **Components** — Build reusable components with XComponent.
- **Layouts** — Share page structures across your website.
- **Static assets** — Copy images, CSS, JavaScript, and other files from `public/`.
- **Development server** — Preview your website locally with automatic rebuilds.

## Project structure

```text
my-site/
├── src/
│   ├── pages/
│   │   ├── index.zola
│   │   └── about.zola
│   ├── components/
│   └── layouts/
├── public/
│   ├── images/
│   └── styles.css
└── zola.toml
```

- `src/pages/` contains pages that are rendered into HTML.
- `src/components/` contains reusable components.
- `src/layouts/` contains shared page layouts.
- `public/` contains static assets copied to the build output.

## Getting started

Create a page at `src/pages/index.zola`:

```python
---
title = "Hello Zola"
description = "My first Zola page"
---

<Layout title={title} description={description}>
    <h1>{title}</h1>
    <p>Welcome to my website.</p>
</Layout>
```

## Commands

Build your website:

```bash
zola build
```

Start the development server:

```bash
zola dev
```

Build with custom directories:

```bash
zola build src --out-dir dist --public-dir public
```

## Status
A Python static site generator with reusable components, layouts, and
Python-powered templates.

Zola is currently under development. Its API and features may change.

## License

MIT License
