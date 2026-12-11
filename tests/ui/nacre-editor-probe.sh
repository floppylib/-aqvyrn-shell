#!/usr/bin/env bash
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
repo="$here/../.."
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

mkdir -p "$work/Ryoku" "$work/ryoku/hub"
ln -s "$repo/ryoku/ui" "$work/Ryoku/Ui"
ln -s "$repo/vyrn/shell/framebars" "$work/Ryoku/FrameBars"
cp -a "$repo/vyrn/hub/quickshell" "$work/vyrn/hub/"
cp "$here/nacre-editor-probe.qml" "$work/ryoku/probe.qml"

QML2_IMPORT_PATH="$work:${QML2_IMPORT_PATH:-$HOME/.local/lib/qt6/qml}" \
    timeout 20 qs -p "$work/ryoku/probe.qml" >"$work/log" 2>&1 || true
grep -q NACRE-EDITOR-PROBE-PASS "$work/log" || { sed -n '1,100p' "$work/log"; exit 1; }
grep -Eq ' ERROR|TypeError|ReferenceError' "$work/log" && { sed -n '1,100p' "$work/log"; exit 1; }
echo "nacre-editor-probe: layout and appearance stage"
