#!/usr/bin/env python3
"""Install the capability-producer skill into a local skills directory."""
from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True, help="directory that will contain capability-producer/")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parent.parent))
    args = ap.parse_args()

    repo = Path(args.repo).resolve()
    src = repo / "skills" / "capability-producer"
    core = repo / "CORE.md"
    if not (src / "SKILL.md").is_file():
        raise SystemExit(f"skill source missing: {src}")
    if not core.is_file():
        raise SystemExit(f"core missing: {core}")

    dest = Path(args.target).resolve() / "capability-producer"
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src / "SKILL.md", dest / "SKILL.md")
    if (src / "references").is_dir():
        shutil.copytree(src / "references", dest / "references", dirs_exist_ok=True)
    shutil.copy2(core, dest / "CORE.md")

    stamp = {
        "name": "capability-producer",
        "version": "1.0.0",
        "synced_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source": str(repo),
    }
    (dest / "SYNC.json").write_text(json.dumps(stamp, ensure_ascii=False, indent=2), encoding="utf-8")

    for name in ("SKILL.md", "CORE.md"):
        if not (dest / name).is_file():
            raise SystemExit(f"sync failed: {name} missing")
    print(f"SYNC OK -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
