#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


BUCKETS = {
    "overview": [r"\boverview\b", r"总览", r"showcase_preview"],
    "references": [r"\breferences?\b", r"\bsource", r"参考", r"citation"],
    "systems": [r"\bsystem", r"\bgameplay", r"玩法", r"系统", r"mechanic"],
    "index": [r"\bindex\b", r"\bcatalog\b", r"\bdirectory\b", r"\broster\b", r"\bmaster\b", r"目录", r"总表", r"索引"],
    "world_progression": [r"\bworld\b", r"\bprogression\b", r"\bregion\b", r"\bmap\b", r"\bbiome\b", r"\bisland\b", r"世界", r"地图", r"区域", r"流程", r"推进"],
    "resources": [r"\bresource", r"\bmaterial", r"\bharvest", r"\bloot", r"资源", r"材料", r"采集", r"掉落"],
    "crafting": [r"\bcraft", r"\brecipe", r"\bproduction", r"\bcooking", r"制作", r"配方", r"生产", r"烹饪"],
    "buildings": [r"\bbuild", r"\bbuilding", r"\bbase\b", r"\bstructure", r"建筑", r"基地", r"结构"],
    "equipment": [r"\bweapon", r"\barmor", r"\btool\b", r"\bequipment", r"\bvehicle", r"武器", r"护甲", r"工具", r"装备", r"载具"],
    "creatures": [r"\bcreature", r"\benemy", r"\bmonster", r"\banimal", r"\bnpc\b", r"\bboss", r"生物", r"敌人", r"怪物", r"动物", r"首领"],
    "chapter_order": [r"\bchapter", r"\bepisode", r"\bact\b", r"章节", r"篇章"],
    "world_level": [r"\bworld\b", r"\blevel\b", r"\bstage\b", r"\bsublevel\b", r"关卡", r"世界", r"舞台"],
    "tools_abilities": [r"\bability", r"\btool\b", r"\bmechanic", r"\bcharacter", r"能力", r"工具", r"机制", r"角色"],
    "flow_segments": [r"\bcheckpoint", r"\bflow\b", r"\broute\b", r"\bsegment\b", r"\bchallenge", r"\bpuzzle", r"检查点", r"流程", r"路线", r"挑战", r"谜题"],
    "story_dialogue": [r"\bstory\b", r"\bdialogue", r"\bcutscene", r"\bconversation", r"\bnarrative", r"剧情", r"对白", r"对话", r"过场"],
}


REQUIRED_BY_MODE = {
    "generic": ["overview", "references", "systems", "index"],
    "soc": ["overview", "references", "world_progression", "resources", "crafting", "buildings", "equipment", "creatures"],
    "chapter": ["overview", "references", "chapter_order", "world_level", "tools_abilities", "flow_segments", "story_dialogue"],
    "table": ["overview", "references", "systems", "index"],
}


def read_title(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    match = re.search(r"^#\s+(.+)$", text, flags=re.MULTILINE)
    return match.group(1).strip() if match else ""


def matches_bucket(stem: str, title: str, patterns: list[str]) -> bool:
    haystack = f"{stem} {title}"
    return any(re.search(pattern, haystack, flags=re.IGNORECASE) for pattern in patterns)


def main() -> int:
    parser = argparse.ArgumentParser(description="Heuristic completion gate for game wiki builds.")
    parser.add_argument("game_wiki_dir", help="Directory that contains one game's wiki markdown pages.")
    parser.add_argument("--mode", choices=sorted(REQUIRED_BY_MODE.keys()), default="generic")
    args = parser.parse_args()

    root = Path(args.game_wiki_dir).resolve()
    files = sorted(root.rglob("*.md")) if root.exists() else []

    bucket_hits: dict[str, list[str]] = {bucket: [] for bucket in BUCKETS}
    detail_candidates: list[str] = []

    for path in files:
        stem = path.stem.lower()
        title = read_title(path)
        matched_any = False
        for bucket, patterns in BUCKETS.items():
            if matches_bucket(stem, title, patterns):
                bucket_hits[bucket].append(path.name)
                matched_any = True
        if not matched_any:
            detail_candidates.append(path.name)

    required = REQUIRED_BY_MODE[args.mode]
    missing = [bucket for bucket in required if not bucket_hits[bucket]]
    payload = {
        "root": str(root),
        "mode": args.mode,
        "page_count": len(files),
        "detail_candidate_count": len(detail_candidates),
        "required_buckets": required,
        "missing_required_buckets": missing,
        "present_required_buckets": [bucket for bucket in required if bucket_hits[bucket]],
        "bucket_examples": {bucket: hits[:6] for bucket, hits in bucket_hits.items() if hits},
        "pass": not missing and len(files) > 0,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
