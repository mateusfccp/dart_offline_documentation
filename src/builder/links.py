"""
Link rewriting and resolution functions.
"""

import re


def resolve_link_target(
    url: str, compiled_routes: dict[str, str], compiled_modules: set[str]
) -> str:
    """Resolve single link target to internal anchor or external URL."""
    url = url.strip()
    if not url:
        return url

    if url.startswith(("file://", "/Users/", "/var/", "/private/")):
        return url
    if any(
        url.split("?")[0].lower().endswith(ext)
        for ext in [".png", ".jpg", ".jpeg", ".svg", ".gif", ".webp"]
    ):
        return url

    if "#" in url:
        base_url, fragment = url.split("#", 1)
    else:
        base_url, fragment = url, None

    base_url = base_url.strip()

    is_internal = False
    rel_path = ""

    if base_url.startswith(
        ("https://dart.dev", "http://dart.dev", "https://www.dart.dev")
    ):
        is_internal = True
        rel_path = re.sub(r"^https?://(www\.)?dart\.dev", "", base_url)
    elif base_url.startswith("/") or (
        base_url
        and not base_url.startswith("http://")
        and not base_url.startswith("https://")
        and not base_url.startswith("mailto:")
        and not base_url.startswith("#")
    ):
        is_internal = True
        rel_path = base_url
    elif base_url == "" and fragment:
        return f"#{fragment}"

    if not is_internal:
        return url  # External link (github, pub.dev, etc.) - keep unchanged

    clean_path = rel_path.split("?")[0].rstrip("/")
    clean_path = clean_path.removesuffix(".html")
    if clean_path.endswith("/index"):
        clean_path = clean_path.rsplit("/index", 1)[0]
    if not clean_path:
        clean_path = "/index"

    if clean_path in compiled_routes:
        anchor = compiled_routes[clean_path]
        return f"#{anchor}"

    ext_url = f"https://dart.dev{clean_path}"
    if fragment:
        ext_url += f"#{fragment}"
    return ext_url


def rewrite_links(
    content: str, compiled_routes: dict[str, str], compiled_modules: set[str]
) -> str:
    """Rewrite internal vs external documentation links according to compilation targets."""

    def replace_inline_link(match):
        text = match.group(1)
        raw_target = match.group(2).strip()

        title_part = ""
        if " " in raw_target:
            parts = raw_target.split(" ", 1)
            url_part = parts[0]
            title_part = " " + parts[1]
        else:
            url_part = raw_target

        new_url = resolve_link_target(url_part, compiled_routes, compiled_modules)
        if not new_url or new_url == "#":
            return text
        return f"[{text}]({new_url}{title_part})"

    content = re.sub(r"(?<!\!)\[([^\]]+)\]\(([^)]+)\)", replace_inline_link, content)

    def replace_ref_link(match):
        prefix = match.group(1)
        url_part = match.group(2).strip()
        rest = match.group(3) or ""
        new_url = resolve_link_target(url_part, compiled_routes, compiled_modules)
        return f"{prefix}{new_url}{rest}"

    content = re.sub(
        r"^([ \t]*\[[^\]]+\]:\s*)([^\s]+)(.*)$",
        replace_ref_link,
        content,
        flags=re.MULTILINE,
    )

    return content
