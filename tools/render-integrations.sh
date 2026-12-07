#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Renders the file-manager integration files for a given launcher path into OUTDIR.
# Used by install.sh (per user) and tools/build-deb.sh (system-wide).
#   tools/render-integrations.sh /usr/bin/linux-speed-rename OUTDIR
set -eu
SRC="$(cd "$(dirname "$0")/.." && pwd)/integrations"
LAUNCHER="$1"
OUT="$2"
mkdir -p "$OUT"
sed "s|@LAUNCHER@|$LAUNCHER|g" "$SRC/dolphin/linux-speed-rename.desktop" > "$OUT/dolphin.desktop"
sed "s|@LAUNCHER@|$LAUNCHER|g" "$SRC/file-manager-actions/linux-speed-rename.desktop" > "$OUT/file-manager-action.desktop"
sed -e "s|@LAUNCHER@|$LAUNCHER|g" -e 's|@FM@|Nautilus|g' -e 's|@VERSIONS@|("4.0", "3.0")|' \
    -e 's|@PYPKG@|python3-nautilus|' "$SRC/python-extension.py.in" > "$OUT/nautilus.py"
sed -e "s|@LAUNCHER@|$LAUNCHER|g" -e 's|@FM@|Caja|g' -e 's|@VERSIONS@|("2.0",)|' \
    -e 's|@PYPKG@|python3-caja|' "$SRC/python-extension.py.in" > "$OUT/caja.py"
