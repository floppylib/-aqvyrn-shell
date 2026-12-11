#!/usr/bin/env python3
"""Finish VYRN's first-party vendored module and Hub store dependency migration."""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def git_mv(old: str, new: str) -> None:
    src = ROOT / old
    dst = ROOT / new
    if dst.exists():
        if src.exists():
            raise SystemExit("Both paths exist: " + old + " and " + new)
        return
    if not src.exists():
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "mv", old, new], cwd=ROOT, check=True)

def rewrite(path: Path) -> bool:
    if not path.is_file():
        return False
    try:
        raw = path.read_bytes()
        if b"\x00" in raw or len(raw) > 4 * 1024 * 1024:
            return False
        original = raw.decode("utf-8")
    except (UnicodeDecodeError, OSError):
        return False
    out = []
    for line in original.splitlines(keepends=True):
        if ("https://" in line or "http://" in line or
                "SPDX-License-Identifier" in line or
                "Copyright" in line or "copyright" in line):
            out.append(line)
            continue
        line = line.replace("RYOKU_", "VYRN_")
        line = line.replace("Ryoku", "VYRN")
        line = line.replace("RYOKU", "VYRN")
        line = line.replace("ryoku-wm", "vyrn-wm")
        line = line.replace("ryoku", "vyrn")
        out.append(line)
    changed = "".join(out)
    if changed != original:
        path.write_text(changed, encoding="utf-8", newline="")
        return True
    return False

def main() -> int:
    marker = ROOT / ".aqvyrn-desktop-deps-migrated"
    if marker.exists():
        print("Desktop dependency migration already applied.")
        return 0

    # The Hub imports this local app backend; move it with the desktop sources
    # so the relative Go replace directive resolves in the new source tree.
    git_mv("ryoku/apps/ryostore", "vyrn/apps/ryostore")

    # These are first-party copies of the shared WM module, not upstream
    # third-party dependencies. Their import path must match the new go.mod.
    vendor_dirs = (
        "vyrn/hub/backend/vendor",
        "vyrn/shell/ipc/vendor",
        "vyrn/shell/ryogami/daemon/vendor",
    )
    for base in vendor_dirs:
        git_mv(base + "/ryoku-wm", base + "/vyrn-wm")

    changed = 0
    for base in vendor_dirs:
        root = ROOT / base / "vyrn-wm"
        if root.exists():
            for path in root.rglob("*"):
                changed += int(rewrite(path))
        modules = ROOT / base / "modules.txt"
        if modules.exists():
            changed += int(rewrite(modules))

    # Update any source/build references to the moved local store component.
    replacements = (
        ("ryoku/apps/ryostore/", "vyrn/apps/ryostore/"),
        ("ryoku-wm", "vyrn-wm"),
    )
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z"], cwd=ROOT
    ).decode("utf-8", "surrogateescape").split("\0")
    external = 0
    for item in tracked:
        if not item:
            continue
        path = ROOT / item
        # The Go vendor trees are handled above; all other vendored dependencies
        # remain byte-for-byte unchanged.
        if not path.is_file() or "vendor" in path.parts:
            continue
        try:
            raw = path.read_bytes()
            if b"\x00" in raw or len(raw) > 4 * 1024 * 1024:
                continue
            original = raw.decode("utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        updated = original
        for old, new in replacements:
            updated = updated.replace(old, new)
        if updated != original:
            path.write_text(updated, encoding="utf-8", newline="")
            external += 1

    marker.write_text(
        "First-party VYRN WM vendor copies and local Hub store dependency migrated.\n",
        encoding="utf-8",
    )
    print(
        "Moved the local store dependency; renamed first-party vendor modules; "
        f"rewrote {changed} vendored files and {external} other references."
    )
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
