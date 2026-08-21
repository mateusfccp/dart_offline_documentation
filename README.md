# Dart Documentation PDF & EPUB Generator

Automated tool and GitHub Actions
workflow to build the official
[Dart Documentation](https://github.com/dart-lang/site-www) into **PDF (Letter
and A4 formats)** and **EPUB**.

## Features

- **Automated Nightly Releases**: Monitors `dart-lang/site-www` and
  automatically generates a GitHub Release with updated PDF/EPUB artifacts
  whenever changes are detected.
- **Hugo/Liquid Shortcode Preprocessing**: Strips web-only layouts and converts
  custom tags (e.g. `{{site.dart-api}}`, status badges like `{{experimental}}`,
  and table checkmarks `{{y}}`) into clean Markdown/Unicode.
- **Granular Local Builds**: Support for local building with section filtering
  (e.g., build only `language` or `libraries`).

## Prerequisites

Before running locally, ensure you have the following installed:

1. **[uv](https://github.com/astral-sh/uv)** (Python package manager).
2. **Pandoc**.
3. **Typst** (required for PDF rendering).

## Usage

### 1. Build All Documentation (Default)

To fetch `dart-lang/site-www` automatically and build all three formats (PDF
Letter, PDF A4, and EPUB):

```bash
uv run python build.py
```

Generated artifacts will be placed in the `./output` directory:

- `output/dart-docs-letter.pdf`
- `output/dart-docs-a4.pdf`
- `output/dart-docs.epub`

### 2. Build Specific Sections

You can pass a comma-separated list of top-level directories from `src/content`:

```bash
uv run python build.py --sections=language,libraries
```

### 3. Build Specific Formats

```bash
uv run python build.py --formats=epub,pdf-letter
```

### 4. Command-line Options

```bash
uv run python build.py --help
```

- `--source-dir`: Path to local `src/content` if you already cloned
  `dart-lang/site-www`.
- `--sections`: Comma-separated sections to compile.
- `--formats`: Formats to generate (`pdf-letter`, `pdf-a4`, `epub`).
- `--output-dir`: Custom output folder (default: `output/`).
- `--keep-intermediate`: Keep the combined raw markdown file
  (`output/combined_docs.md`).

## GitHub Actions Workflow

The included `.github/workflows/nightly-build.yml` runs every midnight UTC:

1. Fetches the latest commit SHA of `dart-lang/site-www`.
2. Compares it against the last built commit SHA cached in the repo.
3. If new changes exist, it triggers `build.py` and creates a GitHub Release
   tagged `nightly-YYYY-MM-DD`.
4. If no changes exist, the build step is skipped automatically.
