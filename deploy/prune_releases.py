#!/usr/bin/env python3
"""Bounded retention for reproducible, published Voloshcha static site builds."""
from __future__ import annotations
import argparse
from pathlib import Path
import re
import shutil

REVISION = re.compile(r"[0-9a-f]{7,40}\Z")
REQUIRED = ("index.html", "data.json", "coverage.json")

def candidates(web: Path, keep: int = 10) -> list[Path]:
    if keep < 2:
        raise ValueError("Keep at least two releases for rollback")
    if web.is_symlink():
        raise ValueError("Web root must not be a symlink")
    web = web.resolve(strict=True)
    releases = web / "releases"
    current = web / "current"
    if releases.is_symlink() or not releases.is_dir() or not current.is_symlink():
        raise ValueError("Expected a real releases directory and current symlink")
    active = current.resolve(strict=True)
    if active.parent != releases or not REVISION.fullmatch(active.name):
        raise ValueError("Current target is not an Atlas revision")
    builds = []
    for p in releases.iterdir():
        if p.is_symlink() or not p.is_dir() or not REVISION.fullmatch(p.name):
            continue
        if all((p / f).is_file() and not (p / f).is_symlink() for f in REQUIRED):
            builds.append(p)
    if active not in builds:
        raise ValueError("Current target lacks complete static build markers")
    builds.sort(key=lambda p: (p.stat().st_mtime_ns, p.name), reverse=True)
    protected = set(builds[:keep]) | {active}
    return [p for p in builds if p not in protected]

def prune(web: Path, keep: int = 10, limit: int = 40, apply: bool = False) -> list[str]:
    if limit < 1:
        raise ValueError("Deletion limit must be positive")
    web = web.expanduser()
    plan = candidates(web, keep)[:limit]
    removed = []
    for p in plan:
        # Recompute protected revisions before each deletion to tolerate a current
        # symlink swap or a new build; never recurse via a symlink.
        if p not in candidates(web, keep):
            continue
        print(f"{'Pruning' if apply else 'Would prune'} {p.name}",flush=True)
        if apply:
            shutil.rmtree(p)
        removed.append(p.name)
    return removed

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--web-root", type=Path, required=True)
    ap.add_argument("--keep", type=int, default=10)
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    prune(args.web_root, args.keep, args.limit, args.apply)
    print(f"Free bytes: {shutil.disk_usage(args.web_root.expanduser()).free}")

if __name__ == "__main__":
    main()
