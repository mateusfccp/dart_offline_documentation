"""
Document collection and combined markdown assembly functions.
"""

import os
import re
from pathlib import Path

from .preprocessor import preprocess_liquid_and_frontmatter
from .routes import build_route_maps, get_file_route, route_to_anchor_id


def collect_markdown_files(
    content_root: Path, selected_sections: list[str]
) -> list[Path]:
    """Collect markdown files ordered according to site-www navigation."""
    content_root = content_root.resolve()
    sidenav_dir = content_root.parent / "data/sidenav"

    ordered_permalinks = []
    for fname in ["getStarted.yml", "default.yml"]:
        yfile = sidenav_dir / fname
        if yfile.exists():
            try:
                text = yfile.read_text(encoding="utf-8")
                for line in text.splitlines():
                    if "permalink:" in line:
                        p = line.split("permalink:", 1)[1].strip().strip('"').strip("'")
                        if p and p not in ordered_permalinks:
                            ordered_permalinks.append(p)
            except (OSError, ValueError):
                pass

    seen_files = set()
    ordered_files = []

    def permalink_to_file(plink: str) -> Path | None:
        clean = plink.strip("/")
        candidates = [
            content_root / f"{clean}.md",
            content_root / clean / "index.md",
            content_root / f"{clean}.html",
        ]
        for c in candidates:
            if c.exists() and c.is_file():
                return c.resolve()
        return None

    for p in ordered_permalinks:
        f = permalink_to_file(p)
        if f and f not in seen_files:
            seen_files.add(f)
            ordered_files.append(f)

    selected_files = []
    for sec in selected_sections:
        sec_path = content_root / sec
        if sec_path.is_file() and sec_path.suffix == ".md":
            selected_files.append(sec_path.resolve())
        elif sec_path.is_dir():
            for root, _, files in os.walk(sec_path):
                for fname in files:
                    if fname.endswith(".md"):
                        selected_files.append((Path(root) / fname).resolve())

    selected_set = set(selected_files)
    final_list = [f for f in ordered_files if f in selected_set]
    remainder = sorted(selected_set - set(final_list), key=lambda x: str(x))
    final_list.extend(remainder)

    return final_list


def build_combined_markdown(
    files: list[Path],
    content_root: Path,
    output_file: Path,
    is_multi_module: bool = False,
):
    """Combine all processed markdown files into a single document."""
    content_root = content_root.resolve()
    output_file.parent.mkdir(parents=True, exist_ok=True)

    compiled_routes, compiled_modules = build_route_maps(files, content_root)
    current_module = None

    with open(output_file, "w", encoding="utf-8") as out:
        out.write("% Dart Documentation\n")
        out.write("% Dart Team\n")
        out.write("\n\\newpage\n\n")

        for file_path in files:
            route = get_file_route(file_path, content_root)
            anchor_id = route_to_anchor_id(route)

            if is_multi_module:
                try:
                    rel = file_path.relative_to(content_root)
                    module_name = rel.parts[0] if len(rel.parts) > 1 else None
                except ValueError:
                    module_name = None

                if module_name and module_name != current_module:
                    current_module = module_name
                    mod_title = (
                        module_name.replace("-", " ").replace(".md", "").strip().title()
                    )
                    out.write(f"\n# {mod_title} {{#doc-module-{module_name}}}\n\n")

            try:
                raw_text = file_path.read_text(encoding="utf-8")
            except OSError as e:
                print(f"Error reading {file_path}: {e}")
                continue

            processed, fm = preprocess_liquid_and_frontmatter(
                raw_text,
                file_path,
                content_root,
                is_multi_module=is_multi_module,
                compiled_routes=compiled_routes,
                compiled_modules=compiled_modules,
            )

            title = fm.get("title") or fm.get("short-title")
            if title:
                if re.match(r"^\s*#+\s+", processed):
                    processed = re.sub(
                        r"^(#+\s+.*?)(\s*\{#[^}]+\})?\s*$",
                        rf"\1 {{#{anchor_id}}}",
                        processed,
                        count=1,
                        flags=re.MULTILINE,
                    )
                else:
                    h_prefix = "##" if is_multi_module else "#"
                    out.write(f"\n{h_prefix} {title} {{#{anchor_id}}}\n\n")

            out.write(processed)
            out.write("\n\n---\n\n")
