#!/usr/bin/env python3
"""
Dart Documentation PDF & EPUB Builder

Builds Dart documentation from dart-lang/site-www markdown files into
PDF (Letter and A4) and EPUB formats using Pandoc and Typst.
"""

import os
from pathlib import Path
from typing import Annotated

import typer

from src.builder import (
    DEFAULT_SECTIONS,
    Spinner,
    build_combined_markdown,
    clone_or_update_repo,
    collect_markdown_files,
    print_banner,
    print_error,
    print_step,
    print_success,
    run_pandoc,
    sync_assets,
    sync_includes,
)

app = typer.Typer(
    name="dart-docs-builder",
    help="Build Dart Documentation in PDF (Letter/A4) and EPUB formats.",
    add_completion=False,
)


@app.command()
def build(
    source_dir: Annotated[
        Path,
        typer.Option(
            "--source-dir",
            help="Path to src/content of site-www repo.",
        ),
    ] = Path(".cache/site-www/src/content"),
    sections: Annotated[
        str | None,
        typer.Option(
            "--sections",
            help="Comma-separated sections/directories to include. Default: all except blog.",
        ),
    ] = None,
    formats: Annotated[
        str,
        typer.Option(
            "--formats",
            help="Comma-separated output formats: pdf-letter, pdf-a4, epub.",
        ),
    ] = "pdf-letter,pdf-a4,epub",
    output_dir: Annotated[
        Path,
        typer.Option(
            "--output-dir",
            help="Directory to save generated artifacts.",
        ),
    ] = Path("output"),
    title: Annotated[
        str,
        typer.Option(
            "--title",
            help="Title of the output document.",
        ),
    ] = "Dart Documentation",
    keep_intermediate: Annotated[
        bool,
        typer.Option(
            "--keep-intermediate",
            help="Keep the combined intermediate markdown file.",
        ),
    ] = False,
):
    print_banner(title)

    content_root = source_dir.resolve()
    repo_dir = content_root.parent.parent

    if not content_root.exists():
        with Spinner("Cloning / updating documentation repository..."):
            clone_or_update_repo(repo_dir)

    if not content_root.exists():
        print_error(f"Content root directory not found at {content_root}")
        raise typer.Exit(code=1)

    script_dir = Path(__file__).parent.resolve()
    sync_includes(repo_dir, script_dir)
    sync_assets(repo_dir, script_dir)

    if sections:
        selected_sections = [s.strip() for s in sections.split(",") if s.strip()]
    else:
        selected_sections = []
        for item in os.listdir(content_root):
            if item != "blog" and not item.startswith("."):
                selected_sections.append(item)
        selected_sections.sort(
            key=lambda x: DEFAULT_SECTIONS.index(x) if x in DEFAULT_SECTIONS else 99
        )

    print_step("📂", f"Selected sections: {', '.join(selected_sections)}")

    with Spinner("Collecting Markdown files..."):
        md_files = collect_markdown_files(content_root, selected_sections)

    print_step("📦", f"Collected {len(md_files)} markdown files")

    combined_md = output_dir / "combined_docs.md"
    is_multi_module = len(selected_sections) > 1

    with Spinner("Preprocessing and assembling combined document..."):
        build_combined_markdown(
            md_files, content_root, combined_md, is_multi_module=is_multi_module
        )

    print_step("📄", "Intermediate Markdown combined successfully")

    requested_formats = [f.strip() for f in formats.split(",") if f.strip()]
    try:
        run_pandoc(combined_md, output_dir, requested_formats, title)
    except RuntimeError as e:
        print_error(str(e))
        raise typer.Exit(code=1)

    if not keep_intermediate and combined_md.exists():
        combined_md.unlink()

    print_success("All documentation targets built successfully! 🎉\n")


if __name__ == "__main__":
    app()
