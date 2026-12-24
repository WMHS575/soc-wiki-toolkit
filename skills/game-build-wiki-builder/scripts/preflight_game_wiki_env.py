#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path


WORKSPACE_CLUES = [
    "site/wiki",
    "site/wiki_app",
    "site/builder",
    "scripts",
    "output",
]

GAME_PACKAGING_CLUES = [
    "Content/Paks",
    "Paks",
    "StreamingAssets",
    "Data",
    "Binaries",
]


def existing_paths(root: Path, candidates: list[str]) -> list[str]:
    return [candidate for candidate in candidates if (root / candidate).exists()]


def summarize_game_path(game_path: Path) -> dict[str, object]:
    if not game_path.exists():
        return {"exists": False, "readable": False, "packaging_clues": [], "sample_files": []}

    sample_files: list[str] = []
    try:
        for path in game_path.rglob("*"):
            if path.is_file():
                sample_files.append(str(path.relative_to(game_path)).replace("\\", "/"))
            if len(sample_files) >= 12:
                break
    except OSError:
        return {"exists": True, "readable": False, "packaging_clues": [], "sample_files": []}

    return {
        "exists": True,
        "readable": True,
        "packaging_clues": existing_paths(game_path, GAME_PACKAGING_CLUES),
        "sample_files": sample_files,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight checks for game-wiki builds on unfamiliar machines.")
    parser.add_argument("workspace_root", help="Workspace root that should contain the wiki repo.")
    parser.add_argument("--game-path", dest="game_path", help="Optional local game install path to validate.")
    args = parser.parse_args()

    workspace_root = Path(args.workspace_root).resolve()
    game_path = Path(args.game_path).resolve() if args.game_path else None

    warnings: list[str] = []
    checks: dict[str, object] = {
        "python_version": ".".join(str(part) for part in sys.version_info[:3]),
        "python_ok": sys.version_info >= (3, 10),
        "rg_available": bool(shutil.which("rg")),
        "workspace_exists": workspace_root.exists(),
        "workspace_wiki_clues": existing_paths(workspace_root, WORKSPACE_CLUES) if workspace_root.exists() else [],
        "output_dir_writable": False,
    }

    if not checks["python_ok"]:
        warnings.append("Python version is below 3.10; some helper scripts may fail.")
    if not checks["rg_available"]:
        warnings.append("`rg` was not found; searches may be slower.")
    if not checks["workspace_exists"]:
        warnings.append("Workspace root does not exist.")

    if workspace_root.exists():
        try:
            output_dir = workspace_root / "output"
            output_dir.mkdir(parents=True, exist_ok=True)
            probe = output_dir / ".preflight_write_test"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink()
            checks["output_dir_writable"] = True
        except OSError:
            warnings.append("Output directory is not writable.")

    if game_path is not None:
        checks["game_path"] = str(game_path)
        checks["game_summary"] = summarize_game_path(game_path)
        game_summary = checks["game_summary"]
        if not game_summary["exists"]:
            warnings.append("Game path does not exist.")
        elif not game_summary["readable"]:
            warnings.append("Game path exists but could not be read.")
        elif not game_summary["packaging_clues"]:
            warnings.append("Game path is readable but no strong packaging clues were detected.")

    continue_recommended = bool(checks["workspace_exists"]) and (
        bool(checks["output_dir_writable"]) or bool(checks["workspace_wiki_clues"])
    )

    payload = {
        "workspace_root": str(workspace_root),
        "checks": checks,
        "warnings": warnings,
        "continue_recommended": continue_recommended,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
