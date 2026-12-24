#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


BACKSTAGE_STEMS = {
    "evidence",
    "database",
    "facts",
    "fact-search",
    "sources",
    "strings",
    "tables",
    "extraction",
    "report",
}

FLAT_SECTION_STEMS = {
    "heroes",
    "hero",
    "items",
    "item",
    "systems",
    "system",
    "stages",
    "stage",
    "enemies",
    "enemy",
    "characters",
    "character",
    "skills",
    "skill",
}

EXPECTED_SHELL_MARKERS = [
    "detail-page-layout",
    "wiki-article-nav",
    "wiki-article-content",
    "search-page-header",
    "game-card-grid",
    "hero-panel",
    "homeView",
    "detailView",
]

INTERNAL_KEY_PATTERNS = [
    re.compile(r"(?i)\binternal key\b"),
    re.compile(r"(?i)\binternal id\b"),
    re.compile(r"\u5185\u90e8\u952e"),
    re.compile(r"(?i)\b(?:ItemName|ItemDescription|SkillName|SkillDescription|StageName|EnemyName|StringTable|ItemTable)_[0-9]{3,}\b"),
]

EXTRACTION_STACK_PATTERNS = [
    re.compile(r"(?i)\b(?:Addressables|IL2CPP|MonoBehaviour|typetree|global-metadata|GameAssembly|StreamingAssets|Version\.txt|metadata v\d+)\b"),
    re.compile(r"(?i)\b(?:ItemTable|StringTable|DataTable)\b"),
]

DARK_STYLE_PATTERNS = [
    re.compile(r"(?i)background\s*:\s*#(?:0[0-9a-f]{2}|1[0-9a-f]{2}|2[0-9a-f]{2})"),
    re.compile(r"(?i)background\s*:\s*linear-gradient\([^)]*#(?:1|2)[0-9a-f]{2}"),
    re.compile(r"(?i)color\s*:\s*#(?:e[0-9a-f]{2}|f[0-9a-f]{2})"),
]

RAW_DATASET_NAMES = {"facts.json", "strings.json", "tables.json", "rows.json", "raw.json"}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python check_frontstage_surface.py <frontstage-root>")
        return 1

    root = Path(sys.argv[1]).resolve()
    if not root.exists():
        print(json.dumps({"error": f"Path not found: {root}"}, ensure_ascii=False))
        return 1

    html_files = sorted(root.rglob("*.html"))
    css_files = sorted(root.rglob("*.css"))
    js_files = sorted(root.rglob("*.js"))
    top_level_html = sorted(root.glob("*.html"))
    top_level_stems = [path.stem.lower() for path in top_level_html]

    aggregate_text = "\n".join(read_text(path) for path in (html_files + css_files + js_files))
    css_text = "\n".join(read_text(path) for path in css_files)

    shell_markers_found = [marker for marker in EXPECTED_SHELL_MARKERS if marker in aggregate_text]
    shell_similarity_score = round(len(shell_markers_found) / len(EXPECTED_SHELL_MARKERS), 4) if EXPECTED_SHELL_MARKERS else 0.0

    flat_section_pages = [stem for stem in top_level_stems if stem in FLAT_SECTION_STEMS]
    backstage_pages = [path.name for path in html_files if path.stem.lower() in BACKSTAGE_STEMS]
    raw_dataset_assets = [str(path.relative_to(root)) for path in root.rglob("*.json") if path.name.lower() in RAW_DATASET_NAMES]

    internal_key_pages = []
    extraction_stack_pages = []
    backstage_nav_pages = []
    for path in html_files:
        text = read_text(path)
        if any(pattern.search(text) for pattern in INTERNAL_KEY_PATTERNS):
            internal_key_pages.append(path.name)
        if any(pattern.search(text) for pattern in EXTRACTION_STACK_PATTERNS):
            extraction_stack_pages.append(path.name)
        if re.search(r'(?i)href="[^"]*(?:evidence|database|facts|sources|strings|tables|extraction)[^"]*"', text):
            backstage_nav_pages.append(path.name)

    dark_style_hits = sum(1 for pattern in DARK_STYLE_PATTERNS if pattern.search(css_text))
    local_shell_palette_present = "--bg: #f8f9fa" in css_text.lower() and "--panel: #ffffff" in css_text.lower()
    dark_style_detected = dark_style_hits >= 2 and not local_shell_palette_present

    flat_section_site_shape = len(flat_section_pages) >= 4 and shell_similarity_score < 0.35

    passed = (
        not flat_section_site_shape
        and not backstage_pages
        and not backstage_nav_pages
        and not internal_key_pages
        and not extraction_stack_pages
        and shell_similarity_score >= 0.35
    )

    payload = {
        "root": str(root),
        "html_file_count": len(html_files),
        "css_file_count": len(css_files),
        "js_file_count": len(js_files),
        "top_level_html_count": len(top_level_html),
        "top_level_section_pages": flat_section_pages,
        "backstage_pages": backstage_pages,
        "backstage_nav_pages": backstage_nav_pages,
        "internal_key_pages": internal_key_pages,
        "extraction_stack_pages": extraction_stack_pages,
        "raw_dataset_assets": raw_dataset_assets,
        "shell_markers_found": shell_markers_found,
        "shell_similarity_score": shell_similarity_score,
        "dark_style_detected": dark_style_detected,
        "flat_section_site_shape": flat_section_site_shape,
        "pass": passed,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
