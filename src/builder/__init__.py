"""
Builder package for Dart Documentation PDF & EPUB generator.
"""

from .assembler import build_combined_markdown, collect_markdown_files
from .constants import (
    DEFAULT_SECTIONS,
    METADATA_DEFAULTS,
    NON_EMOJI_UNICODE_MAP,
    STATUS_MAP,
    URL_MAP,
)
from .links import resolve_link_target, rewrite_links
from .pandoc import build_pandoc_command, run_pandoc
from .preprocessor import (
    adjust_image_paths,
    clean_code_fences,
    convert_callout_containers,
    convert_web_components,
    expand_channel_loops,
    expand_liquid_includes,
    extract_frontmatter,
    preprocess_liquid_and_frontmatter,
    replace_liquid_tags,
)
from .repo import clone_or_update_repo, sync_assets, sync_includes
from .routes import build_route_maps, get_file_route, route_to_anchor_id
from .tui import (
    MultiSpinner,
    Spinner,
    print_banner,
    print_error,
    print_step,
    print_success,
)

__all__ = [
    "DEFAULT_SECTIONS",
    "METADATA_DEFAULTS",
    "NON_EMOJI_UNICODE_MAP",
    "STATUS_MAP",
    "URL_MAP",
    "MultiSpinner",
    "Spinner",
    "adjust_image_paths",
    "build_combined_markdown",
    "build_pandoc_command",
    "build_route_maps",
    "clean_code_fences",
    "clone_or_update_repo",
    "collect_markdown_files",
    "convert_callout_containers",
    "convert_web_components",
    "expand_channel_loops",
    "expand_liquid_includes",
    "extract_frontmatter",
    "get_file_route",
    "preprocess_liquid_and_frontmatter",
    "print_banner",
    "print_error",
    "print_step",
    "print_success",
    "replace_liquid_tags",
    "resolve_link_target",
    "rewrite_links",
    "route_to_anchor_id",
    "run_pandoc",
    "sync_assets",
    "sync_includes",
]
