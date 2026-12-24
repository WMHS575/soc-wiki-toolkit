#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


DETAIL_HINTS = [
    r"\bitem[_-]",
    r"\bweapon[_-]",
    r"\bbuilding[_-]",
    r"\barmor[_-]",
    r"\btool[_-]",
    r"\bvehicle[_-]",
    r"\bcreature[_-]",
    r"\benemy[_-]",
    r"\bfood[_-]",
    r"\bresource[_-]",
    r"\brecipe[_-]",
    r"\bskill[_-]",
    r"\bquest[_-]",
    r"\bmission[_-]",
]

MODE_THRESHOLDS = {
    "generic": {"min_dense_detail_pages": 5, "min_ratio": 0.2},
    "soc": {"min_dense_detail_pages": 12, "min_ratio": 0.35},
    "chapter": {"min_dense_detail_pages": 6, "min_ratio": 0.18},
    "table": {"min_dense_detail_pages": 12, "min_ratio": 0.45},
}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def is_detail_page(path: Path) -> bool:
    stem = path.stem.lower()
    return any(re.search(pattern, stem, flags=re.IGNORECASE) for pattern in DETAIL_HINTS)


def is_dense_detail(text: str) -> bool:
    has_table = "|" in text and re.search(r"^\|.+\|\s*$", text, flags=re.MULTILINE) is not None
    list_items = len(re.findall(r"^\s*[-*]\s+", text, flags=re.MULTILINE))
    numbered_items = len(re.findall(r"^\s*\d+\.\s+", text, flags=re.MULTILINE))
    has_numbers = bool(re.search(r"\b\d+(?:\.\d+)?\b", text))
    return has_table or ((list_items + numbered_items) >= 4 and has_numbers)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check whether detail pages are too summary-heavy.")
    parser.add_argument("game_wiki_dir")
    parser.add_argument("--mode", choices=sorted(MODE_THRESHOLDS.keys()), default="generic")
    args = parser.parse_args()

    root = Path(args.game_wiki_dir).resolve()
    files = sorted(root.rglob("*.md")) if root.exists() else []
    detail_pages = [path for path in files if is_detail_page(path)]
    dense_pages = [path.name for path in detail_pages if is_dense_detail(read_text(path))]
    sparse_pages = [path.name for path in detail_pages if path.name not in dense_pages]

    thresholds = MODE_THRESHOLDS[args.mode]
    ratio = (len(dense_pages) / len(detail_pages)) if detail_pages else 0.0
    passed = len(dense_pages) >= thresholds["min_dense_detail_pages"] and ratio >= thresholds["min_ratio"]

    payload = {
        "root": str(root),
        "mode": args.mode,
        "detail_page_count": len(detail_pages),
        "dense_detail_page_count": len(dense_pages),
        "dense_detail_ratio": round(ratio, 4),
        "threshold": thresholds,
        "pass": passed,
        "sample_dense_pages": dense_pages[:12],
        "sample_sparse_pages": sparse_pages[:12],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
