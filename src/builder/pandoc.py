"""
Pandoc command execution and parallel output generation runner.
"""

import concurrent.futures
import shutil
import subprocess
import sys
from pathlib import Path

from .tui import MultiSpinner, print_error


def build_pandoc_command(
    fmt: str, input_md: Path, output_dir: Path, title: str, script_dir: Path
) -> list[str]:
    """Construct command list for Pandoc invocation."""
    project_root = Path(__file__).resolve().parent.parent.parent
    src_dir = project_root / "src"
    epub_css = src_dir / "epub.css"
    typst_template = src_dir / "template.typ"
    typst_filter = src_dir / "filters" / "typst.lua"
    epub_filter = src_dir / "filters" / "epub.lua"

    if fmt == "pdf-letter":
        target = output_dir / "dart-docs-letter.pdf"
        cmd = [
            "pandoc",
            str(input_md),
            "-f",
            "markdown-tex_math_dollars",
            "-o",
            str(target),
            "--toc",
            "--toc-depth=5",
            "-V",
            "papersize=us-letter",
            "-V",
            f"title={title}",
            "--pdf-engine=typst",
            "--pdf-engine-opt=--root=.",
        ]
        if typst_template.exists():
            cmd.extend(["--template", str(typst_template)])
        if typst_filter.exists():
            cmd.extend(["--lua-filter", str(typst_filter)])
        return cmd

    elif fmt == "pdf-a4":
        target = output_dir / "dart-docs-a4.pdf"
        cmd = [
            "pandoc",
            str(input_md),
            "-f",
            "markdown-tex_math_dollars",
            "-o",
            str(target),
            "--toc",
            "--toc-depth=5",
            "-V",
            "papersize=a4",
            "-V",
            f"title={title}",
            "--pdf-engine=typst",
            "--pdf-engine-opt=--root=.",
        ]
        if typst_template.exists():
            cmd.extend(["--template", str(typst_template)])
        if typst_filter.exists():
            cmd.extend(["--lua-filter", str(typst_filter)])
        return cmd

    elif fmt == "epub":
        target = output_dir / "dart-docs.epub"
        cmd = [
            "pandoc",
            str(input_md),
            "-f",
            "markdown-tex_math_dollars",
            "-o",
            str(target),
            "--toc",
            "--toc-depth=3",
            "--metadata",
            f"title={title}",
        ]
        if epub_css.exists():
            cmd.extend(["--css", str(epub_css)])
        if epub_filter.exists():
            cmd.extend(["--lua-filter", str(epub_filter)])
        return cmd

    return []


def run_pandoc_format(
    fmt: str,
    input_md: Path,
    output_dir: Path,
    title: str,
    script_dir: Path,
    multi_spinner: MultiSpinner,
) -> tuple[str, bool, str]:
    """Worker function to execute pandoc for a single format with live status updates."""
    multi_spinner.update(fmt, "running...", finished=False)
    cmd = build_pandoc_command(fmt, input_md, output_dir, title, script_dir)
    if not cmd:
        multi_spinner.update(fmt, "unknown format", finished=True, success=False)
        return fmt, False, f"Unknown format '{fmt}'"

    target_path = Path(cmd[cmd.index("-o") + 1])
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        msg = f"Successfully generated {target_path.name}"
        multi_spinner.update(fmt, msg, finished=True, success=True)
        return fmt, True, msg
    except (subprocess.CalledProcessError, OSError) as e:
        multi_spinner.update(fmt, "failed", finished=True, success=False)
        err_text = e.stderr if isinstance(e, subprocess.CalledProcessError) else str(e)
        return fmt, False, err_text


def run_pandoc(input_md: Path, output_dir: Path, formats: list[str], title: str):
    """Invoke Pandoc in parallel for requested formats with live per-task progress updates."""
    output_dir.mkdir(parents=True, exist_ok=True)

    if not shutil.which("pandoc"):
        print_error("'pandoc' executable not found. Please install Pandoc.")
        sys.exit(1)

    script_dir = Path(__file__).parent.parent.resolve()

    with (
        MultiSpinner(formats) as spinner,
        concurrent.futures.ThreadPoolExecutor(
            max_workers=min(len(formats), 4)
        ) as executor,
    ):
        future_to_fmt = {
            executor.submit(
                run_pandoc_format,
                fmt,
                input_md,
                output_dir,
                title,
                script_dir,
                spinner,
            ): fmt
            for fmt in formats
        }
        results = []
        for future in concurrent.futures.as_completed(future_to_fmt):
            results.append(future.result())

    # Check for any failures and print errors if present
    has_failures = False
    for fmt, success, msg in sorted(results, key=lambda x: x[0]):
        if not success:
            has_failures = True
            print_error(f"{fmt} failed:\n{msg}")

    if has_failures:
        raise RuntimeError("One or more documentation build targets failed.")
