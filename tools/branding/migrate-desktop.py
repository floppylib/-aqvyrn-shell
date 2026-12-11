#!/usr/bin/env python3
"""One-shot, idempotent source migration for the desktop shell namespace.

Only desktop-facing components are moved. Distribution installer, boot and
package-manager code outside these components is not rewritten. Historical
changelogs and third-party/legal attribution are retained.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OLD_ROOT = ROOT / "ryoku"
NEW_ROOT = ROOT / "vyrn"
COMPONENTS = ("shell", "hub", "ui", "hyprland", "niri", "wm")
SKIP_DIRS = {
    ".git", "vendor", "node_modules", "third_party", "third-party",
    "external", "submodules", "__pycache__",
}
SKIP_NAMES = {
    "LICENSE", "NOTICE", "COPYING", "COPYING.LESSER", "UPSTREAM.md",
}
SKIP_SUFFIXES = {
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".qsb", ".ttf",
    ".otf", ".woff", ".woff2", ".mp3", ".wav", ".oga", ".mp4", ".webm",
    ".zip", ".gz", ".xz", ".zst", ".pdf", ".bin", ".so", ".a", ".o",
}

def run(*args: str) -> None:
    subprocess.run(args, cwd=ROOT, check=True)

def move_component(name: str) -> None:
    src = OLD_ROOT / name
    dst = NEW_ROOT / name
    if dst.exists():
        if src.exists():
            raise SystemExit(f"Both source and destination exist: {src} / {dst}")
        return
    if not src.exists():
        raise SystemExit(f"Expected desktop component is missing: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    run("git", "mv", str(src.relative_to(ROOT)), str(dst.relative_to(ROOT)))

def excluded(path: Path) -> bool:
    if any(part in SKIP_DIRS for part in path.parts):
        return True
    if path.name in SKIP_NAMES or path.name.upper().startswith("CHANGELOG"):
        return True
    if path.suffix.lower() in SKIP_SUFFIXES:
        return True
    return False

def replace_brand(text: str) -> str:
    out = []
    for line in text.splitlines(keepends=True):
        # Keep exact upstream URLs and legal attribution intact.
        if ("https://" in line or "http://" in line or
                "SPDX-License-Identifier" in line or
                "Copyright" in line or "copyright" in line):
            out.append(line)
            continue
        line = line.replace("RYOKU_", "VYRN_")
        line = line.replace("Ryoku", "VYRN")
        line = line.replace("RYOKU", "VYRN")
        line = line.replace("ryoku", "vyrn")
        out.append(line)
    return "".join(out)

def rewrite_file(path: Path) -> bool:
    if excluded(path) or not path.is_file():
        return False
    try:
        raw = path.read_bytes()
        if b"\x00" in raw or len(raw) > 4 * 1024 * 1024:
            return False
        original = raw.decode("utf-8")
    except (UnicodeDecodeError, OSError):
        return False
    changed = replace_brand(original)
    # This helper package remains separate from the migrated desktop source.
    if path.as_posix().endswith("vyrn/hub/backend/go.mod"):
        changed = changed.replace(
            "replace ryostore => ../../apps/ryostore/backend",
            "replace ryostore => ../../../vyrn/apps/ryostore/backend",
        )
    if changed != original:
        path.write_text(changed, encoding="utf-8", newline="")
        return True
    return False

def rename_paths(root: Path) -> int:
    renamed = 0
    paths = sorted(root.rglob("*"), key=lambda p: len(p.parts), reverse=True)
    for path in paths:
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        new_name = (path.name.replace("RYOKU", "VYRN")
                    .replace("Ryoku", "VYRN").replace("ryoku", "vyrn"))
        if new_name == path.name:
            continue
        target = path.with_name(new_name)
        if target.exists():
            raise SystemExit(f"Refusing to overwrite renamed path: {target}")
        path.rename(target)
        renamed += 1
    return renamed

def update_external_path_references() -> int:
    replacements = (
        ("ryoku/shell/", "vyrn/shell/"),
        ("ryoku/hub/", "vyrn/hub/"),
        ("ryoku/ui/", "vyrn/ui/"),
        ("ryoku/hyprland/", "vyrn/hyprland/"),
        ("ryoku/niri/", "vyrn/niri/"),
        ("ryoku/wm/", "vyrn/wm/"),
    )
    changed_count = 0
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z"], cwd=ROOT
    ).decode("utf-8", "surrogateescape").split("\0")
    for item in tracked:
        if not item:
            continue
        path = ROOT / item
        if not path.is_file() or excluded(path):
            continue
        try:
            raw = path.read_bytes()
            if b"\x00" in raw or len(raw) > 4 * 1024 * 1024:
                continue
            original = raw.decode("utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        rewritten_lines = []
        for line in original.splitlines(keepends=True):
            if ("https://" in line or "http://" in line or
                    "SPDX-License-Identifier" in line or
                    "Copyright" in line or "copyright" in line):
                rewritten_lines.append(line)
                continue
            for old, new in replacements:
                line = line.replace(old, new)
            rewritten_lines.append(line)
        changed = "".join(rewritten_lines)
        if changed != original:
            path.write_text(changed, encoding="utf-8", newline="")
            changed_count += 1
    return changed_count

def install_config_migrator() -> None:
    scripts = NEW_ROOT / "shell" / "scripts"
    scripts.mkdir(parents=True, exist_ok=True)
    target = scripts / "vyrn-config-migrate"
    target.write_text(r'''#!/usr/bin/env bash
set -euo pipefail

home="$HOME"
migrate_tree() {
    old="$1"
    new="$2"
    [[ -d "$old" && ! -L "$old" ]] || return 0
    mkdir -p "$(dirname "$new")"
    if [[ -d "$new" ]]; then
        # Merge missing files only: never overwrite newer VYRN settings.
        cp -a -n "$old/." "$new/"
        backup="$old.legacy-backup"
        if [[ -e "$backup" ]]; then
            backup="$old.legacy-backup-$(date +%Y%m%d%H%M%S)"
        fi
        mv "$old" "$backup"
        ln -s "$new" "$old"
    else
        mv "$old" "$new"
        ln -s "$new" "$old"
    fi
}

config="$XDG_CONFIG_HOME"
if [[ -z "$config" ]]; then config="$home/.config"; fi
cache="$XDG_CACHE_HOME"
if [[ -z "$cache" ]]; then cache="$home/.cache"; fi
state="$XDG_STATE_HOME"
if [[ -z "$state" ]]; then state="$home/.local/state"; fi
data="$XDG_DATA_HOME"
if [[ -z "$data" ]]; then data="$home/.local/share"; fi

migrate_tree "$config/ryoku" "$config/vyrn"
migrate_tree "$cache/ryoku" "$cache/vyrn"
migrate_tree "$state/ryoku" "$state/vyrn"
migrate_tree "$data/ryoku" "$data/vyrn"
''', encoding="utf-8")
    target.chmod(0o755)

def install_legacy_command_bridge() -> None:
    compat = NEW_ROOT / "shell" / "compat"
    compat.mkdir(parents=True, exist_ok=True)
    target = compat / "install-legacy-command-bridge"
    target.write_text(r'''#!/usr/bin/env bash
# Bridge old host integration executables to their new VYRN command names.
set -euo pipefail
dest="$HOME/.local/bin"
if [[ "$#" -gt 0 && -n "$1" ]]; then dest="$1"; fi
mkdir -p "$dest"

for old_dir in /usr/bin /usr/local/bin; do
    [[ -d "$old_dir" ]] || continue
    for old in "$old_dir"/ryoku-*; do
        [[ -x "$old" && ! -d "$old" ]] || continue
        base="$(basename "$old")"
        new="$(printf '%s' "$base" | sed 's/^ryoku-/vyrn-/')"
        [[ -e "$dest/$new" ]] || ln -s "$old" "$dest/$new"
    done
done

for old in ryoku ryoku-host; do
    old_path="$(command -v "$old" 2>/dev/null || true)"
    [[ -n "$old_path" && -x "$old_path" ]] || continue
    new="$(printf '%s' "$old" | sed 's/^ryoku/vyrn/')"
    [[ -e "$dest/$new" ]] || ln -s "$old_path" "$dest/$new"
done
''', encoding="utf-8")
    target.chmod(0o755)

def hook_deploy() -> None:
    deploy = NEW_ROOT / "shell" / "deploy.sh"
    if not deploy.exists():
        return
    original = deploy.read_text(encoding="utf-8")
    anchor = 'mkdir -p "$bindir"'
    if "vyrn-config-migrate" in original:
        return
    if anchor not in original:
        raise SystemExit("Could not locate deploy.sh bindir setup for safe migration hook")
    insertion = (
        anchor + '\n'
        '"$here/scripts/vyrn-config-migrate"\n'
        '"$here/compat/install-legacy-command-bridge" "$bindir"'
    )
    deploy.write_text(original.replace(anchor, insertion, 1),
                      encoding="utf-8", newline="")

def install_desktop_readme() -> None:
    readme = NEW_ROOT / "README.md"
    readme.write_text("""# AQVYRN Desktop

The AQVYRN desktop is composed of three independent layers:

- **VYRN Shell** — the Quickshell/QML desktop shell and its Go IPC service.
- **VYRN Hub** — the graphical settings center for the shell and compositor.
- **VYRN UI** — shared QML components, tokens and visual primitives.

Hyprland is the first compositor development target. The Niri source
integration is the next validation target; feature parity should not be claimed
until it passes a real session smoke test. An i3/X11 provider can be considered
later without changing the shell's shared UI contract.

The desktop components live in the vyrn source tree. Configuration is stored
under ~/.config/vyrn, with a one-time, non-destructive migration from the
previous configuration directory. Legacy host commands are bridged until
native AQVYRN host services are available.
""", encoding="utf-8")

def main() -> int:
    marker = ROOT / ".aqvyrn-desktop-branding-migrated"
    if marker.exists():
        print("Desktop branding migration already applied.")
        return 0

    for component in COMPONENTS:
        move_component(component)

    rewritten = 0
    for component in COMPONENTS:
        for path in (NEW_ROOT / component).rglob("*"):
            if path.is_file():
                rewritten += int(rewrite_file(path))

    renamed_paths = 0
    for component in COMPONENTS:
        renamed_paths += rename_paths(NEW_ROOT / component)

    # A second pass catches references in files whose names were just changed.
    for component in COMPONENTS:
        for path in (NEW_ROOT / component).rglob("*"):
            if path.is_file():
                rewritten += int(rewrite_file(path))

    external = update_external_path_references()
    install_config_migrator()
    install_legacy_command_bridge()
    hook_deploy()
    install_desktop_readme()
    marker.write_text(
        "VYRN desktop namespace migration applied. See tools/branding/migrate-desktop.py.\n",
        encoding="utf-8",
    )
    print(
        f"Moved {len(COMPONENTS)} desktop components; renamed {renamed_paths} "
        f"paths; rewrote {rewritten} component files and {external} external "
        "path-reference files."
    )
    print("Legacy config is preserved and bridged; legal/upstream attribution is untouched.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
