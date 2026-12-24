#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


PATTERNS: list[tuple[str, str, re.Pattern[str]]] = [
    (
        "raw_id",
        "Possible raw internal ID or config key on a reader page",
        re.compile(r"(?i)\b(?:item_id|effect_id|buff_id|status_id|config_id|param\d+|sub_type|type_id)\b"),
    ),
    (
        "raw_asset_name",
        "Possible asset, blueprint, table, or extraction family name on a reader page",
        re.compile(
            r"(?i)\b(?:BP_[A-Za-z0-9_]+|DT_[A-Za-z0-9_]+|DA_[A-Za-z0-9_]+|DataTable|GameplaySettings|ItemTable|StringTable)\b"
        ),
    ),
    (
        "file_path",
        "Possible install path or raw file path on a reader page",
        re.compile(r"(?i)(?:[A-Z]:\\|/Content/|/Assets/|\.uasset\b|\.umap\b|\.pak\b|\.json\b|\.csv\b|\.xml\b)"),
    ),
    (
        "source_bucket",
        "Possible source-bucket section left on a reader page",
        re.compile(
            r"(?i)(?:local source|official source|community source|\u672c\u5730\u8d44\u6599|\u5b98\u65b9\u8d44\u6599|\u793e\u533a\u8d44\u6599)"
        ),
    ),
    (
        "coaching_heading",
        "Possible coaching-style heading left on a reader page",
        re.compile(
            r"(?i)(?:what to read first|why this matters|what to focus on while reading this page|\u8bfb\u8fd9\u9875\u6700\u503c\u5f97\u770b\u4ec0\u4e48|\u4e00\u53e5\u8bdd\u5224\u65ad)"
        ),
    ),
    (
        "placeholder",
        "Possible unresolved placeholder on a reader page",
        re.compile(
            r"(?i)(?:\bTODO\b|\bTBD\b|\{cite:[^}]+\}|(?<![A-Za-z0-9_-])placeholder(?!\s*=)|\u5f85\u786e\u8ba4|\u672a\u786e\u8ba4)"
        ),
    ),
    (
        "backstage_page",
        "Possible backstage surface leaking into the frontstage",
        re.compile(
            r"(?i)(?:evidence(?:\s+and\s+version)?|database(?:\s+search)?|raw fact search|extraction report|internal key|all-library search|\u8bc1\u636e(?:\u4e0e\u7248\u672c)?|\u5168\u5e93\u641c\u7d22|\u62c6\u89e3\u62a5\u544a|\u5185\u90e8\u952e)"
        ),
    ),
    (
        "extraction_stack",
        "Possible extraction-stack wording exposed on a reader page",
        re.compile(
            r"(?i)\b(?:Addressables|IL2CPP|MonoBehaviour|typetree|global-metadata|GameAssembly|StreamingAssets|Version\.txt|metadata v\d+)\b"
        ),
    ),
]

SCAN_EXTENSIONS = {".md", ".mdx", ".html"}


def strip_frontmatter(text: str) -> str:
    if not text.startswith("---"):
        return text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return text
    return parts[2]


def read_body(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix.lower() in {".md", ".mdx"}:
        return strip_frontmatter(text)
    return text


def scan_file(path: Path) -> list[dict[str, object]]:
    body = read_body(path)
    issues: list[dict[str, object]] = []
    for line_no, line in enumerate(body.splitlines(), start=1):
        if not line.strip():
            continue
        for code, message, pattern in PATTERNS:
            if pattern.search(line):
                issues.append(
                    {
                        "file": str(path),
                        "line": line_no,
                        "code": code,
                        "message": message,
                        "text": line.strip()[:220],
                    }
                )
    return issues


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python audit_frontstage.py <frontstage-root>")
        return 1

    root = Path(sys.argv[1]).resolve()
    if not root.exists():
        print(json.dumps({"error": f"Path not found: {root}"}, ensure_ascii=False))
        return 1

    files = sorted(path for path in root.rglob("*") if path.is_file() and path.suffix.lower() in SCAN_EXTENSIONS)
    issues: list[dict[str, object]] = []
    for path in files:
        issues.extend(scan_file(path))

    counts = Counter(issue["code"] for issue in issues)
    by_file: dict[str, int] = defaultdict(int)
    for issue in issues:
        by_file[str(issue["file"])] += 1

    payload = {
        "root": str(root),
        "files_scanned": len(files),
        "issue_count": len(issues),
        "pass": len(issues) == 0,
        "counts": dict(sorted(counts.items())),
        "top_files": sorted(
            [{"file": file, "issue_count": count} for file, count in by_file.items()],
            key=lambda item: (-item["issue_count"], item["file"]),
        )[:20],
        "sample_issues": issues[:50],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
