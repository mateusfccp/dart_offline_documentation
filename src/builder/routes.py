"""
Route path and anchor ID resolution functions.
"""

from pathlib import Path


def get_file_route(file_path: Path, content_root: Path) -> str:
    """Return relative route path for a markdown file, e.g. '/language/variables'."""
    content_root = content_root.resolve()
    file_path = file_path.resolve()
    try:
        rel = file_path.relative_to(content_root)
    except ValueError:
        return ""

    parts = list(rel.parts)
    if not parts:
        return ""

    last = parts[-1]
    if last.endswith(".md"):
        last = last[:-3]
    elif last.endswith(".html"):
        last = last[:-5]
    parts[-1] = last

    if parts[-1] == "index":
        parts.pop()

    route = "/" + "/".join(parts)
    return route if route != "/" else "/index"


def route_to_anchor_id(route: str) -> str:
    """Convert route path to valid anchor ID, e.g. '/language/variables' -> 'doc-language-variables'."""
    clean = route.strip("/").replace("/", "-").replace("_", "-").lower()
    if not clean:
        clean = "index"
    return f"doc-{clean}"


def build_route_maps(
    files: list[Path], content_root: Path
) -> tuple[dict[str, str], set[str]]:
    """Build route-to-anchor dictionary and compiled top-level modules set."""
    compiled_routes = {}
    compiled_modules = set()

    for f in files:
        route = get_file_route(f, content_root)
        anchor = route_to_anchor_id(route)
        compiled_routes[route] = anchor
        compiled_routes[route + "/"] = anchor
        compiled_routes[route + ".html"] = anchor

        try:
            rel = f.relative_to(content_root)
            top_mod = (
                rel.parts[0]
                if len(rel.parts) > 1
                else (rel.parts[0].rsplit(".", 1)[0] if rel.parts else "index")
            )
            compiled_modules.add(top_mod)
        except (ValueError, IndexError):
            pass

    return compiled_routes, compiled_modules
