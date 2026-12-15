"""
Markdown and Liquid preprocessing transformation functions.
"""

import re
from pathlib import Path

import frontmatter

from .constants import (
    METADATA_DEFAULTS,
    NON_EMOJI_UNICODE_MAP,
    STATUS_MAP,
    URL_MAP,
)
from .links import rewrite_links


def extract_frontmatter(content: str) -> tuple[str, dict]:
    """Parse YAML frontmatter, remove it, and extract metadata dictionary."""
    try:
        post = frontmatter.loads(content)
        metadata = dict(post.metadata) if isinstance(post.metadata, dict) else {}
        return post.content, metadata
    except (TypeError, ValueError, KeyError, AttributeError):
        return content, {}


def expand_liquid_includes(content: str, includes_dir: Path) -> str:
    """Recursively expand Liquid includes and renders."""

    def replace_include(match):
        rel_path = match.group(1)
        args_str = match.group(2) or ""

        inc_file = (includes_dir / rel_path).resolve()
        if not inc_file.exists():
            return ""

        try:
            inc_text = inc_file.read_text(encoding="utf-8")
        except OSError:
            return ""

        inc_text = re.sub(r"^---\s*\n.*?\n---\s*\n", "", inc_text, flags=re.DOTALL)

        rules_match = re.search(r"rules:\s*['\"]([^'\"]+)['\"]", args_str)
        if rules_match:
            raw_rules = rules_match.group(1)
            rule_list = [r.strip() for r in raw_rules.split(",") if r.strip()]
            links = [f"[`{r}`](/tools/linter-rules/{r})" for r in rule_list]
            label = "Linter rule" if len(rule_list) == 1 else "Linter rules"
            return f"{label}: {', '.join(links)}"

        return inc_text

    for _ in range(5):
        new_content = re.sub(
            r"\{%\s*(?:render|include)\s+['\"]([^'\"]+)['\"](?:\s*,\s*(.*?))?\s*%\}",
            replace_include,
            content,
        )
        if new_content == content:
            break
        content = new_content
    return content


def expand_channel_loops(content: str) -> str:
    """Expand Liquid channel loops for stable, beta, and dev channels."""

    def replace_loop(match):
        loop_body = match.group(1)
        channels = ["stable", "beta", "dev"]
        expanded_out = []
        for channel in channels:
            chnl = channel
            if chnl == "stable":
                verstring = "`x.y.z`"
                examples = "`1.24.3` and `2.1.0`"
                schedule = "every three months"
                version_use = "building and deploying production apps"
                verdesc = ""
                current = "[latest stable release]"
            elif chnl == "beta":
                verstring = "`x.y.z-a.b.beta`"
                examples = "`2.8.0-20.11.beta` and `3.3.0-205.1.beta`"
                schedule = "once a month"
                version_use = (
                    "testing your app's compatibility with future stable versions"
                )
                verdesc = "pre-release"
                current = "[latest beta release]"
            else:
                verstring = "`x.y.z-a.b.dev`"
                examples = "`2.8.0-20.11.dev` and `3.2.12-15.33.dev`"
                schedule = "twice a week"
                version_use = "testing recent fixes and experimental features"
                verdesc = "development"
                current = "[latest dev release]"

            block = loop_body
            block = re.sub(r"\{%\s*case\s+.*?endcase\s*%\}", "", block, flags=re.DOTALL)
            block = block.replace("{{channel}}", channel.capitalize())
            block = block.replace("{{chnl}}", chnl)
            block = block.replace("{{current}}", current)
            block = block.replace("{{verstring}}", verstring)
            block = block.replace("{{examples}}", examples)
            block = block.replace("{{schedule}}", schedule)
            block = block.replace("{{version-use}}", version_use)
            block = block.replace("{{verdesc}}", verdesc)

            if chnl == "stable":
                block = re.sub(
                    r"\{%-?\s*if chnl != 'stable'\s*%-?\}.*?\{%-?\s*else\s*%-?\}(.*?)\{%-?\s*endif\s*%-?\}",
                    r"\1",
                    block,
                    flags=re.DOTALL,
                )
                block = re.sub(
                    r"\{%-?\s*if chnl != 'stable'\s*%-?\}.*?\{%-?\s*endif\s*%-?\}",
                    "",
                    block,
                    flags=re.DOTALL,
                )
            else:
                block = re.sub(
                    r"\{%-?\s*if chnl != 'stable'\s*%-?\}(.*?)\{%-?\s*else\s*%-?\}.*?\{%-?\s*endif\s*%-?\}",
                    r"\1",
                    block,
                    flags=re.DOTALL,
                )
                block = re.sub(
                    r"\{%-?\s*if chnl != 'stable'\s*%-?\}(.*?)\{%-?\s*endif\s*%-?\}",
                    r"\1",
                    block,
                    flags=re.DOTALL,
                )

            expanded_out.append(block)
        return "\n\n".join(expanded_out)

    return re.sub(
        r"\{%\s*for channel in page\.channelList\s*%\}(.*?)\{%\s*endfor\s*-?%\}",
        replace_loop,
        content,
        flags=re.DOTALL,
    )


def replace_liquid_tags(content: str, frontmatter: dict) -> str:
    """Replace Liquid tags and metadata variables."""

    def replace_tag(match):
        raw_tag = match.group(1).strip()
        if raw_tag in URL_MAP:
            return URL_MAP[raw_tag]
        if raw_tag in STATUS_MAP:
            return STATUS_MAP[raw_tag]
        if raw_tag in NON_EMOJI_UNICODE_MAP:
            return NON_EMOJI_UNICODE_MAP[raw_tag]
        if raw_tag.startswith("page."):
            prop = raw_tag[5:]
            return str(frontmatter.get(prop, ""))
        if raw_tag in METADATA_DEFAULTS:
            return METADATA_DEFAULTS[raw_tag]
        return ""

    content = re.sub(r"\{\{\s*([^\}]+)\s*\}\}", replace_tag, content)
    content = re.sub(
        r"\{%\s*comment\s*%\}.*?\{%\s*endcomment\s*%\}", "", content, flags=re.DOTALL
    )
    content = re.sub(r"\{%[^\%\n]+%\}", "", content)
    content = re.sub(r"<\?code-excerpt.*?\?>", "", content, flags=re.DOTALL)
    return content


def clean_code_fences(content: str) -> str:
    """Normalize code fence language tags, preserve list indentation, and convert attributes to Pandoc format."""

    def replace_fence(match):
        full_line = match.group(0)
        m = re.match(r"^([ \t]*)```(?:([a-zA-Z0-9_-]+))?(?:\s+([^\n`]+))?", full_line)
        if not m:
            return full_line
        indent = m.group(1) or ""
        lang_raw = (m.group(2) or "").strip().lower()
        rest = (m.group(3) or "").strip()

        lang_map = {
            "dartpad": "dart",
            "flutter": "dart",
            "yaml-mode": "yaml",
            "powershell": "ps",
            "shell": "sh",
            "console": "sh",
        }
        lang = lang_map.get(lang_raw, lang_raw) if lang_raw else ""

        if not rest:
            return f"{indent}```{lang}" if lang else f"{indent}```"

        if rest.startswith("{") and rest.endswith("}"):
            return f"{indent}```{lang} {rest}"

        attr_pairs = []
        for attr_m in re.finditer(
            r'([a-zA-Z0-9_-]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s]+))', rest
        ):
            k = attr_m.group(1)
            v = attr_m.group(2) or attr_m.group(3) or attr_m.group(4) or ""
            attr_pairs.append(f'{k}="{v}"')

        attrs_str = " ".join(attr_pairs)
        if lang and attrs_str:
            return f"{indent}```{{.{lang} {attrs_str}}}"
        elif attrs_str:
            return f"{indent}```{{{attrs_str}}}"
        elif lang:
            return f"{indent}```{lang}"
        else:
            return f"{indent}```"

    content = re.sub(r"^[ \t]*```[^\n`]*$", replace_fence, content, flags=re.MULTILINE)
    content = re.sub(r"(```[^\n]*\n)(?:[ \t]*\n)+", r"\1", content)
    return content


def convert_callout_containers(content: str) -> str:
    """Convert :::note / :::warning containers into Pandoc callout divs."""
    content = re.sub(r"^[ \t]*:::[ \t]*$", "\n\n:::\n\n", content, flags=re.MULTILINE)

    def replace_opening_fenced_div(match):
        raw_kind = match.group(1).strip().lower()
        title_raw = (match.group(2) or "").strip()

        kind_map = {
            "flutter-note": "note",
            "version-note": "note",
            "experimental": "warning",
            "recommend": "tip",
            "secondary": "note",
        }
        kind = kind_map.get(raw_kind, raw_kind)

        default_titles = {
            "tip": "Tip",
            "recommend": "Recommended",
            "note": "Note",
            "flutter-note": "Flutter Note",
            "version-note": "Version Note",
            "warning": "Warning",
            "experimental": "Experimental",
            "important": "Important",
            "caution": "Caution",
            "secondary": "Note",
        }

        header_title = None
        same_line_body = ""

        if title_raw:
            words = title_raw.split()
            if len(words) <= 4 and not title_raw.endswith((".", "!", "?")):
                header_title = title_raw
            else:
                header_title = default_titles.get(raw_kind, raw_kind.capitalize())
                same_line_body = title_raw
        else:
            header_title = default_titles.get(raw_kind, raw_kind.capitalize())

        header_title = (header_title or "").rstrip(":")

        out = f"\n\n::: {{.callout .callout-{kind}}}\n"
        if header_title:
            out += f"**{header_title}**\n\n"
        if same_line_body:
            out += f"{same_line_body}\n\n"
        return out

    return re.sub(
        r"^[ \t]*:::([a-zA-Z0-9_-]+)(?:[ \t]+([^\n]*))?$",
        replace_opening_fenced_div,
        content,
        flags=re.MULTILINE,
    )


def convert_html_anchors(content: str) -> str:
    """Convert raw HTML <a> tags into standard Markdown links."""

    def replace_a_tag(match):
        attrs = match.group(1)
        text = match.group(2).strip()
        href_m = re.search(r'href=["\']([^"\']+)["\']', attrs, re.IGNORECASE)
        if href_m and text:
            href = href_m.group(1).strip()
            return f" [{text}]({href}) "
        elif text:
            return text
        return ""

    return re.sub(
        r"<a\s+([^>]*?)>(.*?)</a>",
        replace_a_tag,
        content,
        flags=re.IGNORECASE | re.DOTALL,
    )


def convert_html_images(content: str) -> str:
    """Convert raw HTML <img> tags into standard Markdown images, removing dark-mode duplicates."""
    content = re.sub(
        r'<img\s+[^>]*class=["\'][^"\']*dark-mode-visible[^"\']*["\'][^>]*>',
        "",
        content,
        flags=re.IGNORECASE | re.DOTALL,
    )

    def replace_img(match):
        img_tag = match.group(0)
        src_m = re.search(r'src=["\']([^"\']+)["\']', img_tag, re.IGNORECASE)
        alt_m = re.search(r'alt=["\']([^"\']+)["\']', img_tag, re.IGNORECASE)
        src = src_m.group(1).strip() if src_m else ""
        alt = alt_m.group(1).strip() if alt_m else ""
        if src:
            return f"\n\n![{alt}]({src})\n\n"
        return ""

    return re.sub(
        r"<img\s+[^>]*?>", replace_img, content, flags=re.IGNORECASE | re.DOTALL
    )


def convert_web_components(content: str) -> str:
    """Convert web component tags (<Tabs>, <Tab>, <DashImage>, <Card>) to standard markdown."""

    def transform_prose(text):
        text = re.sub(
            r"^[ \t]*\+([ \t]*|(?=[a-zA-Z0-9]))", r"- ", text, flags=re.MULTILINE
        )
        text = re.sub(r"([^\n])\n([ \t]*[\*\-\+]|\d+\.)[ \t]+", r"\1\n\n\2 ", text)
        text = re.sub(
            r"^([ \t]*[\*\-\+]\s+)\/([a-zA-Z0-9_\-\.\/]*)(?=[ \t\n]|$)",
            r"\1`/\2`",
            text,
            flags=re.MULTILINE,
        )

        text = re.sub(r"<\/?Tabs[^>]*>", "\n", text, flags=re.IGNORECASE)

        def replace_tab_tag(match):
            name = match.group(1) or match.group(2) or "Tab"
            return f"\n\n#### {name}\n\n"

        text = re.sub(
            r'<Tab\s+(?:name|title)=["\']([^"\']+)["\'][^>]*>',
            replace_tab_tag,
            text,
            flags=re.IGNORECASE,
        )
        text = re.sub(r"<\/?Tab[^>]*>", "\n", text, flags=re.IGNORECASE)

        def replace_dash_image(match):
            attrs = match.group(1)
            src_m = re.search(r'src=["\']([^"\']+)["\']', attrs)
            alt_m = re.search(r'alt=["\']([^"\']+)["\']', attrs)
            cap_m = re.search(r'caption=["\']([^"\']+)["\']', attrs)

            src = src_m.group(1) if src_m else ""
            alt = alt_m.group(1) if alt_m else "Image"
            caption = f"\n\n*{cap_m.group(1)}*\n\n" if cap_m else ""
            return f"\n\n![{alt}]({src}){caption}\n\n"

        text = re.sub(
            r"<DashImage\s+([^>]*?)/?>", replace_dash_image, text, flags=re.IGNORECASE
        )

        def replace_summary_card(match):
            import yaml

            body = match.group(1)
            try:
                data = yaml.safe_load(body)
                if not isinstance(data, dict):
                    return ""

                title = data.get("title", "")
                subtitle = data.get("subtitle", "")
                items = data.get("items", [])

                lines = []
                if title:
                    lines.append(f"**{title}**\n")
                if subtitle:
                    lines.append(f"{subtitle}\n")

                for item in items:
                    item_title = item.get("title", "")
                    details = item.get("details", "")
                    if details:
                        lines.append(f"- **{item_title}**: {details}")
                    else:
                        lines.append(f"- {item_title}")
                return "\n\n" + "\n".join(lines) + "\n\n"
            except (yaml.YAMLError, TypeError, ValueError, KeyError, AttributeError):
                return ""

        text = re.sub(
            r"<SummaryCard>(.*?)</SummaryCard>",
            replace_summary_card,
            text,
            flags=re.IGNORECASE | re.DOTALL,
        )

        def replace_card(match):
            attrs = match.group(1) or match.group(3) or ""
            body = match.group(2) if len(match.groups()) >= 2 and match.group(2) else ""
            title_m = re.search(r'title=["\']([^"\']+)["\']', attrs)
            link_m = re.search(r'link=["\']([^"\']+)["\']', attrs)
            title = title_m.group(1) if title_m else body.strip()
            link = link_m.group(1) if link_m else ""
            if title and link:
                title = title.replace("@", "\\@")
                return f"\n\n- **[{title}]({link})**\n"
            elif title:
                return f"\n\n- **{title}**\n"
            elif link:
                return f"\n\n- **[{link}]({link})**\n"
            return "\n"

        text = re.sub(
            r"<Card\s+([^>]*?)>(.*?)</Card>|<Card\s+([^>]*?)/?>",
            replace_card,
            text,
            flags=re.IGNORECASE | re.DOTALL,
        )
        text = re.sub(r"<\/?([A-Z][a-zA-Z0-9_-]+)[^>]*>", "\n", text)
        return text

    parts = content.split("```")
    for i in range(0, len(parts), 2):
        parts[i] = transform_prose(parts[i])
    return "```".join(parts)


def adjust_image_paths(content: str, file_path: Path, content_root: Path) -> str:
    """Adjust relative image paths so Pandoc can locate local assets."""
    file_dir = file_path.parent

    def adjust_img(match):
        alt = match.group(1)
        src = match.group(2)
        if src.startswith(("http://", "https://")):
            return f"*{alt}*" if alt else ""

        if src.startswith("/assets/"):
            project_root = Path(__file__).resolve().parent.parent.parent
            clean_src = src.replace("/assets/", "/").lstrip("/")
            local_asset = project_root / ".cache" / "src_assets" / clean_src
            if local_asset.exists() and local_asset.is_file():
                resolved_path = local_asset.resolve()
            else:
                resolved_path = (
                    content_root.parent.parent / "site/web/assets" / clean_src
                ).resolve()
        elif src.startswith("/"):
            resolved_path = (content_root.parent / src.lstrip("/")).resolve()
        else:
            resolved_path = (file_dir / src).resolve()

        if resolved_path.exists() and resolved_path.is_file():
            project_root = Path(__file__).resolve().parent.parent.parent
            try:
                rel_path = str(resolved_path.relative_to(project_root))
            except ValueError:
                rel_path = str(resolved_path)

            assets_dir = project_root / "output" / "assets"
            assets_dir.mkdir(parents=True, exist_ok=True)
            target_asset = assets_dir / resolved_path.name
            try:
                if not target_asset.exists():
                    import shutil

                    shutil.copy2(resolved_path, target_asset)
                return f"![{alt}](output/assets/{target_asset.name})"
            except (OSError, ValueError):
                return f"![{alt}]({rel_path})"
        return f"*{alt}*" if alt else ""

    content = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", adjust_img, content)

    def adjust_html_img(match):
        prefix = match.group(1)
        src = match.group(2)
        suffix = match.group(3)
        if src.startswith(("http://", "https://")):
            return ""

        if src.startswith("/assets/"):
            project_root = Path(__file__).resolve().parent.parent.parent
            clean_src = src.replace("/assets/", "/").lstrip("/")
            local_asset = project_root / ".cache" / "src_assets" / clean_src
            if local_asset.exists() and local_asset.is_file():
                resolved_path = local_asset.resolve()
            else:
                resolved_path = (
                    content_root.parent.parent / "site/web/assets" / clean_src
                ).resolve()
        elif src.startswith("/"):
            resolved_path = (content_root.parent / src.lstrip("/")).resolve()
        else:
            resolved_path = (file_dir / src).resolve()

        if resolved_path.exists() and resolved_path.is_file():
            project_root = Path(__file__).resolve().parent.parent.parent
            try:
                rel_path = str(resolved_path.relative_to(project_root))
            except ValueError:
                rel_path = str(resolved_path)

            assets_dir = project_root / "output" / "assets"
            assets_dir.mkdir(parents=True, exist_ok=True)
            target_asset = assets_dir / resolved_path.name
            try:
                if not target_asset.exists():
                    import shutil

                    shutil.copy2(resolved_path, target_asset)
                return f"{prefix}output/assets/{target_asset.name}{suffix}"
            except (OSError, ValueError):
                return f"{prefix}{rel_path}{suffix}"
        return ""

    content = re.sub(
        r'(<img\s+[^>]*?src=["\'])([^"\']+)(["\'][^>]*>)', adjust_html_img, content
    )
    return content


def preprocess_liquid_and_frontmatter(
    content: str,
    file_path: Path,
    content_root: Path,
    is_multi_module: bool = False,
    compiled_routes: dict[str, str] | None = None,
    compiled_modules: set[str] | None = None,
) -> tuple[str, dict]:
    """Preprocess single Markdown document completely."""
    content, frontmatter = extract_frontmatter(content)

    script_dir = Path(__file__).parent.parent.resolve()
    includes_dir = script_dir / ".cache" / "src_includes"
    if not includes_dir.exists():
        includes_dir = content_root.parent / "_includes"

    content = expand_liquid_includes(content, includes_dir)
    content = expand_channel_loops(content)
    content = replace_liquid_tags(content, frontmatter)
    content = clean_code_fences(content)

    content = re.sub(r"\{:#([a-zA-Z0-9_-]+)\}", r"{#\1}", content)
    content = re.sub(r"\{:\s*[^}]+\}", "", content)

    content = convert_callout_containers(content)
    content = convert_web_components(content)
    content = convert_html_anchors(content)
    content = convert_html_images(content)
    content = adjust_image_paths(content, file_path, content_root)

    if is_multi_module:
        content = re.sub(r"^(#{1,5})\s+", r"#\1 ", content, flags=re.MULTILINE)
        if file_path.name == "index.md":
            content = re.sub(r"^(#{3,5})\s+", r"#\1 ", content, flags=re.MULTILINE)

    content = re.sub(r"<br\s*/?>", "<br />", content, flags=re.IGNORECASE)
    content = re.sub(r"<hr\s*/?>", "<hr />", content, flags=re.IGNORECASE)
    content = re.sub(r"(<img\s+[^>]*?)(?<!/)>", r"\1 />", content, flags=re.IGNORECASE)

    content = re.sub(r"\[([^\]]+)\]\(\s*\"\"\s*\)", r"\1", content)
    content = re.sub(r"\[([^\]]+)\]\(\s*\)", r"\1", content)

    if compiled_routes is not None and compiled_modules is not None:
        content = rewrite_links(content, compiled_routes, compiled_modules)

    return content, frontmatter
