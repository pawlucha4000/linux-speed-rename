#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Builds dist/linux-speed-rename_<version>_all.deb (needs only dpkg-deb, no root).
# Install the result with:  sudo apt install ./dist/linux-speed-rename_<version>_all.deb
set -eu
cd "$(dirname "$0")/.."
ROOT="$(pwd)"
PKG=linux-speed-rename
VERSION="$(python3 -c 'import linux_speed_rename as m; print(m.__version__)')"
DATE="$(python3 -c 'import linux_speed_rename as m; print(m.RELEASE_DATE)')"
BUILD="$(mktemp -d)"
trap 'rm -rf "$BUILD"' EXIT
D="$BUILD/$PKG"

# Programme files
mkdir -p "$D/usr/share/$PKG" "$D/usr/bin" "$D/usr/share/applications" "$D/usr/share/nemo/actions" \
         "$D/usr/share/glib-2.0/schemas" "$D/usr/share/doc/$PKG" "$D/DEBIAN"
cp -r linux_speed_rename "$D/usr/share/$PKG/"
find "$D/usr/share/$PKG" -name __pycache__ -type d -prune -exec rm -rf {} +

cat > "$D/usr/bin/$PKG" <<'EOF'
#!/bin/sh
PYTHONPATH="/usr/share/linux-speed-rename${PYTHONPATH:+:$PYTHONPATH}" exec python3 -m linux_speed_rename "$@"
EOF

sed "s|@LAUNCHER@|$PKG|g" desktop/$PKG.desktop > "$D/usr/share/applications/$PKG.desktop"
sed "s|@LAUNCHER@|/usr/bin/$PKG|g" nemo/$PKG.nemo_action > "$D/usr/share/nemo/actions/$PKG.nemo_action"
cp packaging/debian/zz-$PKG.gschema.override "$D/usr/share/glib-2.0/schemas/"

# Other file managers: right-click entries
tools/render-integrations.sh "/usr/bin/$PKG" "$BUILD/fm"
mkdir -p "$D/usr/share/kio/servicemenus" "$D/usr/share/file-manager/actions" \
         "$D/usr/share/nautilus-python/extensions" "$D/usr/share/caja-python/extensions"
cp "$BUILD/fm/dolphin.desktop" "$D/usr/share/kio/servicemenus/$PKG.desktop"
cp "$BUILD/fm/file-manager-action.desktop" "$D/usr/share/file-manager/actions/$PKG.desktop"
cp "$BUILD/fm/nautilus.py" "$D/usr/share/nautilus-python/extensions/linux_speed_rename.py"
cp "$BUILD/fm/caja.py" "$D/usr/share/caja-python/extensions/linux_speed_rename.py"

# Documentation
cp packaging/debian/copyright "$D/usr/share/doc/$PKG/copyright"
cp README.md "$D/usr/share/doc/$PKG/README.md"
cp README.de.md "$D/usr/share/doc/$PKG/README.de.md"
cat > "$D/usr/share/doc/$PKG/changelog" <<EOF
$PKG ($VERSION) unstable; urgency=low

  * Release $VERSION of $DATE.
    See https://github.com/pawlucha4000/linux-speed-rename for details.

 -- Paul Bittner <pawlucha4000@users.noreply.github.com>  $(date -R -d "$DATE")
EOF
gzip -9n "$D/usr/share/doc/$PKG/changelog"

# Permissions as dpkg expects them
find "$D" -type d -exec chmod 755 {} +
find "$D" -type f -exec chmod 644 {} +
chmod 755 "$D/usr/bin/$PKG"
chmod 755 "$D/usr/share/kio/servicemenus/$PKG.desktop"

SIZE="$(du -sk --exclude=DEBIAN "$D" | cut -f1)"
sed -e "s|@VERSION@|$VERSION|" -e "s|@SIZE@|$SIZE|" packaging/debian/control > "$D/DEBIAN/control"
( cd "$D" && find usr -type f -exec md5sum {} + | sort -k2 > DEBIAN/md5sums )
chmod 644 "$D/DEBIAN/control" "$D/DEBIAN/md5sums"

mkdir -p dist
OUT="dist/${PKG}_${VERSION}_all.deb"
dpkg-deb --root-owner-group --build "$D" "$OUT" >/dev/null
echo "$ROOT/$OUT"
