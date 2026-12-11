#!/usr/bin/env python3
"""Static integrity checks for the migrated VYRN desktop source tree."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESKTOP_ROOTS = (
    ROOT / "vyrn/shell",
    ROOT / "vyrn/hub",
    ROOT / "vyrn/host",
    ROOT / "vyrn/ui",
    ROOT / "vyrn/hyprland",
    ROOT / "vyrn/niri",
    ROOT / "vyrn/wm",
)
ALLOWED_LEGACY_FILES = {
    "vyrn/shell/scripts/vyrn-config-migrate",
    "vyrn/shell/compat/install-legacy-command-bridge",
}
SKIP_DIRS = {"vendor", "node_modules", ".git", "third_party", "third-party"}
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico",
                 ".qsb", ".ttf", ".otf", ".mp3", ".wav", ".oga",
                 ".mp4", ".webm", ".zip", ".gz", ".xz", ".zst",
                 ".pdf", ".bin", ".so", ".a", ".o"}

errors: list[str] = []

def require(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)

def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")

def check_legacy_references() -> None:
    for root in DESKTOP_ROOTS:
        require(root.is_dir(), "missing source directory: " + str(root.relative_to(ROOT)))
        if not root.is_dir():
            continue
        for path in root.rglob("*"):
            if (not path.is_file() or path.suffix.lower() in SKIP_SUFFIXES
                    or path.name == "NOTICE"
                    or path.name.upper().startswith("CHANGELOG")):
                # Historical changelogs and upstream/legal notices preserve
                # factual attribution and are intentionally not rewritten.
                continue
            if any(part in SKIP_DIRS for part in path.parts):
                # The first-party WM vendoring is checked separately by module path.
                continue
            rel = path.relative_to(ROOT).as_posix()
            try:
                content = read(path)
            except (UnicodeDecodeError, OSError):
                continue
            if rel in ALLOWED_LEGACY_FILES:
                continue
            for number, line in enumerate(content.splitlines(), 1):
                if ("https://" in line or "http://" in line or
                        "SPDX-License-Identifier" in line or
                        "Copyright" in line or "copyright" in line):
                    continue
                if re.search(r"ryoku", line, re.IGNORECASE):
                    errors.append(f"legacy identifier in {rel}:{number}: {line.strip()[:160]}")

def check_qml_modules() -> None:
    ui_qmldir = ROOT / "vyrn/ui/qmldir"
    bars_qmldir = ROOT / "vyrn/shell/framebars/qmldir"
    plugin_cmake = ROOT / "vyrn/shell/plugin/CMakeLists.txt"
    require(ui_qmldir.is_file() and "module VYRN.Ui" in read(ui_qmldir),
            "VYRN.Ui module declaration is missing")
    require(bars_qmldir.is_file() and "module VYRN.FrameBars" in read(bars_qmldir),
            "VYRN.FrameBars module declaration is missing")
    if plugin_cmake.is_file():
        cmake = read(plugin_cmake)
        require("URI VYRN.Blobs" in cmake, "VYRN.Blobs QML URI is missing")
        require("URI VYRN.Spatial3D" in cmake, "VYRN.Spatial3D QML URI is missing")
    else:
        errors.append("missing VYRN native QML plugin CMakeLists.txt")

    for root in (ROOT / "vyrn/shell", ROOT / "vyrn/hub", ROOT / "vyrn/ui"):
        if not root.exists():
            continue
        for path in root.rglob("*.qml"):
            content = read(path)
            if re.search(r"^\s*import\s+Ryoku\.", content, re.MULTILINE):
                errors.append("old QML URI in " + str(path.relative_to(ROOT)))

def check_go_modules() -> None:
    modules = {
        "vyrn/shell/ipc/go.mod": "vyrn-shell",
        "vyrn/hub/backend/go.mod": "vyrn-hub",
        "vyrn/wm/go.mod": "vyrn-wm",
        "vyrn/host/go.mod": "github.com/floppylib/vyrn-host-api",
    }
    for rel, module in modules.items():
        path = ROOT / rel
        require(path.is_file(), "missing Go module: " + rel)
        if path.is_file():
            require(re.search(r"(?m)^module\s+" + re.escape(module) + r"\s*$", read(path)) is not None,
                    f"{rel} does not declare module {module}")

    hub_mod = read(ROOT / "vyrn/hub/backend/go.mod")
    host_replace = re.search(
        r"(?m)^replace\s+github\.com/floppylib/vyrn-host-api\s*=>\s*(\S+)\s*$",
        hub_mod,
    )
    require(host_replace is not None, "Hub's local VYRN Host API replacement is missing")
    if host_replace:
        target = (ROOT / "vyrn/hub/backend" / host_replace.group(1)).resolve()
        require(target.is_dir(), "Hub's local VYRN Host API replacement does not resolve: " + str(target))

    host_sources = ROOT / "vyrn/host"
    host_vendor = ROOT / "vyrn/hub/backend/vendor/github.com/floppylib/vyrn-host-api"
    for name in ("capabilities.go", "detect.go", "lookpath.go", "catalog.go"):
        source = host_sources / name
        vendored = host_vendor / name
        require(source.is_file(), "missing VYRN Host API source: " + name)
        require(vendored.is_file(), "missing vendored VYRN Host API file: " + name)
        if source.is_file() and vendored.is_file():
            require(read(source) == read(vendored),
                    "vendored VYRN Host API is stale: " + name)
    modules_manifest = ROOT / "vyrn/hub/backend/vendor/modules.txt"
    require(
        modules_manifest.is_file()
        and "github.com/floppylib/vyrn-host-api" in read(modules_manifest),
        "Hub vendor manifest does not reference VYRN Host API",
    )
    if modules_manifest.is_file():
        manifest = read(modules_manifest)
        require(
            "# ryostore => ../../apps/ryostore/backend" in manifest,
            "Hub vendor manifest does not mark the local RyoStore replacement",
        )
        require(
            "# github.com/floppylib/vyrn-host-api => ../../host" in manifest,
            "Hub vendor manifest does not mark the local Host API replacement",
        )

    store_replace = re.search(r"(?m)^replace\s+ryostore\s*=>\s*(\S+)\s*$", hub_mod)
    require(store_replace is not None, "Hub's local RyoStore replacement is missing")
    if store_replace:
        target = (ROOT / "vyrn/hub/backend" / store_replace.group(1)).resolve()
        require(target.is_dir(), "Hub's local store replacement does not resolve: " + str(target))

    wm_module = ROOT / "vyrn/wm"
    for rel in (
        "vyrn/shell/ipc/vendor/vyrn-wm",
        "vyrn/hub/backend/vendor/vyrn-wm",
        "vyrn/shell/ryogami/daemon/vendor/vyrn-wm",
    ):
        require((ROOT / rel).is_dir(), "missing first-party vendored module: " + rel)

    for rel in (
        "vyrn/shell/ipc/vendor/modules.txt",
        "vyrn/hub/backend/vendor/modules.txt",
        "vyrn/shell/ryogami/daemon/vendor/modules.txt",
    ):
        path = ROOT / rel
        require(path.is_file() and "vyrn-wm" in read(path),
                "vendoring manifest does not reference vyrn-wm: " + rel)

def check_runtime_contract() -> None:
    host_backend = ROOT / "vyrn/hub/backend/hostapi.go"
    require(host_backend.is_file(), "Hub's VYRN Host API command is missing")
    if host_backend.is_file():
        require('args[0] != "capabilities"' in read(host_backend),
                "Hub host API does not restrict requests to capabilities")
    desktop = ROOT / "vyrn/hub/ryoku-hub.desktop"
    desktop_new = ROOT / "vyrn/hub/vyrn-hub.desktop"
    require(desktop_new.is_file(), "VYRN Hub desktop entry is missing")
    if desktop_new.is_file():
        content = read(desktop_new)
        require("Name=VYRN Hub" in content, "desktop entry does not identify VYRN Hub")
        require("Exec=vyrn-shell hub open" in content, "desktop entry does not call the VYRN shell CLI")

    service = ROOT / "vyrn/shell/systemd/user/vyrn-shell.service"
    require(service.is_file(), "VYRN Shell systemd unit is missing")
    if service.is_file():
        content = read(service)
        require("/usr/bin/vyrn-shell daemon" in content, "systemd unit does not start vyrn-shell")

    for rel in (
        "vyrn/shell/scripts/vyrn-config-migrate",
        "vyrn/shell/compat/install-legacy-command-bridge",
    ):
        require((ROOT / rel).is_file(), "missing runtime compatibility helper: " + rel)

def check_migration_scripts() -> None:
    migration = ROOT / "tools/branding/migrate-desktop.py"
    dependencies = ROOT / "tools/branding/migrate-desktop-dependencies.py"
    require(migration.is_file(), "desktop migration script is missing")
    require(dependencies.is_file(), "desktop dependency migration script is missing")
    if migration.is_file():
        source = read(migration)
        for component in ("shell", "hub", "ui", "hyprland", "niri", "wm"):
            mapping = f'("ryoku/{component}/", "vyrn/{component}/")'
            require(mapping in source,
                    "desktop path migration is missing mapping: " + mapping)
    if dependencies.is_file():
        source = read(dependencies)
        require('git_mv(base + "/ryoku-wm", base + "/vyrn-wm")' in source,
                "first-party WM vendor directory is not renamed")
        require('("ryoku/apps/ryostore/", "vyrn/apps/ryostore/")' in source,
                "local store path migration is missing")
        require('("ryoku-wm", "vyrn-wm")' in source,
                "first-party WM module migration is missing")


def main() -> int:
    check_legacy_references()
    check_qml_modules()
    check_go_modules()
    check_runtime_contract()
    check_migration_scripts()
    if errors:
        print("VYRN desktop validation failed:")
        for item in errors:
            print(" - " + item)
        return 1
    print("VYRN desktop validation passed: module names, Go replacements, runtime helpers and source branding are consistent.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
