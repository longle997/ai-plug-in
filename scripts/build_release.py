#!/usr/bin/env python3
"""Build a secret-free Agent Plugins ZIP with runtime files at archive root."""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"

INCLUDE_ROOT = ("plugin.json", "mcp.json", "README.md", "CHANGELOG.md", "LICENSE")
INCLUDE_DIRS = ("assets", "skills")


def version() -> str:
    plugin = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    return str(plugin["version"])


def files() -> list[Path]:
    out: list[Path] = []
    for name in INCLUDE_ROOT:
        path = ROOT / name
        if path.is_file():
            out.append(path)
    for folder in INCLUDE_DIRS:
        base = ROOT / folder
        for path in sorted(base.rglob("*")):
            if path.is_file() and path.name != ".DS_Store":
                out.append(path)
    return out


def main() -> int:
    ver = version()
    DIST.mkdir(exist_ok=True)
    zip_path = DIST / f"go-mates-{ver}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in files():
            zf.write(path, path.relative_to(ROOT).as_posix())
    listing = zipfile.ZipFile(zip_path).namelist()
    print(f"Wrote {zip_path} ({len(listing)} files)")
    for name in listing:
        print(f"  {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
