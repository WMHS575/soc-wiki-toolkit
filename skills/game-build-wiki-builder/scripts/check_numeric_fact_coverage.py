#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


NUMERIC_HINTS = [
    r"\b\d+(?:\.\d+)?\s*(?:s|sec|seconds|ms|rpm|dps|hp|kg|m|%)\b",
    r"\b(?:damage|reload|reload time|durability|stack size|weight|capacity|cost|price|ammo|food|water|health|stamina|sanity)\b",
    r"(?:伤害|耐久|堆叠|重量|容量|消耗|装弹|换弹|食物|饮水|生命|体力|价格|成本|射速|秒)",
]

DETAIL_SLUG_HINTS = [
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
]

MIN_BY_MODE = {
    "generic": {"numeric_pages": 3, "ratio": 0.15},
    "soc": {"numeric_pages": 8, "ratio": 0.22},
    "chapter": {"numeric_pages": 2, "ratio": 0.08},
    "table": {"numeric_pages": 8, "ratio": 0.3},
}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def is_detail_candidate(stem: str) -> bool:
    return any(re.search(pattern, stem, flags=re.IGNORECASE) for pattern in DETAIL_SLUG_HINTS)


def has_numeric_signal(text: str) -> bool:
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in NUMERIC_HINTS)


def has_table_signal(text: str) -> bool:
    return "|" in text and re.search(r"^\|.+\|\s*$", text, flags=re.MULTILINE) is not None


def main() -> int:
    parser = argparse.ArgumentParser(description="Check whether numeric/detail coverage is too shallow.")
    parser.add_argument("game_wiki_dir")
    parser.add_argument("--mode", choices=sorted(MIN_BY_MODE.keys()), default="generic")
    args = parser.parse_args()

    root = Path(args.game_wiki_dir).resolve()
    files = sorted(root.rglob("*.md")) if root.exists() else []
    numeric_pages: list[str] = []
    table_pages: list[str] = []
    detail_pages: list[str] = []
    numeric_detail_pages: list[str] = []

    for path in files:
        stem = path.stem.lower()
        text = read_text(path)
        numeric = has_numeric_signal(text)
        table = has_table_signal(text)
        detail = is_detail_candidate(stem)

        if numeric:
            numeric_pages.append(path.name)
        if table:
            table_pages.append(path.name)
        if detail:
            detail_pages.append(path.name)
        if detail and numeric:
            numeric_detail_pages.append(path.name)

    total = len(files)
    numeric_ratio = (len(numeric_pages) / total) if total else 0.0
    detail_numeric_ratio = (len(numeric_detail_pages) / len(detail_pages)) if detail_pages else 0.0
    minimum = MIN_BY_MODE[args.mode]
    passed = len(numeric_pages) >= minimum["numeric_pages"] and numeric_ratio >= minimum["ratio"]

    payload = {
        "root": str(root),
        "mode": args.mode,
        "page_count": total,
        "numeric_page_count": len(numeric_pages),
        "table_page_count": len(table_pages),
        "detail_page_count": len(detail_pages),
        "numeric_detail_page_count": len(numeric_detail_pages),
        "numeric_ratio": round(numeric_ratio, 4),
        "numeric_detail_ratio": round(detail_numeric_ratio, 4),
        "threshold": minimum,
        "pass": passed,
        "sample_numeric_pages": numeric_pages[:12],
        "sample_numeric_detail_pages": numeric_detail_pages[:12],
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
