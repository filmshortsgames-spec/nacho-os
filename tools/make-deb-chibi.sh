#!/bin/sh
# Construye salida/chibi-letters_<versión>_all.deb a partir de apps/chibi-letters/.
# Es un paquete aparte: no depende de nacho-os y se instala en cualquier
# sistema basado en Debian (Debian 11+, Ubuntu 22.04+, Mint, etc.).
set -e
cd "$(dirname "$0")/.."
A=apps/chibi-letters
VERSION=$(cat "$A/VERSION")
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
R="$TMP/chibi-letters"
ID=io.github.filmshortsgames_spec.ChibiLetters

install -d "$R/DEBIAN" "$R/usr/share/chibi-letters/chibi_letters"
install -D -m 0755 "$A/chibi-letters" "$R/usr/bin/chibi-letters"
for f in "$A"/chibi_letters/*.py; do
	install -m 0644 "$f" "$R/usr/share/chibi-letters/chibi_letters/"
done
echo "__version__ = \"$VERSION\"" > "$R/usr/share/chibi-letters/chibi_letters/__init__.py"
install -m 0644 "$A/chibi-letters.svg" "$R/usr/share/chibi-letters/chibi-letters.svg"
install -D -m 0644 "$A/chibi-letters.svg" "$R/usr/share/icons/hicolor/scalable/apps/chibi-letters.svg"
install -D -m 0644 "$A/$ID.desktop" "$R/usr/share/applications/$ID.desktop"
install -D -m 0644 "$A/$ID.metainfo.xml" "$R/usr/share/metainfo/$ID.metainfo.xml"
install -D -m 0644 "$A/CHANGELOG.md" "$R/usr/share/doc/chibi-letters/changelog.md"
cat > "$R/usr/share/doc/chibi-letters/copyright" <<'COPY'
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: chibi-letters
Source: https://github.com/filmshortsgames-spec/nacho-os

Files: *
Copyright: 2026 Nacho OS
License: GPL-3.0-or-later
 On Debian systems, the full text is in /usr/share/common-licenses/GPL-3.
COPY

sed "s/@VERSION@/$VERSION/" "$A/control.in" > "$R/DEBIAN/control"
echo "Installed-Size: $(du -sk --exclude=DEBIAN "$R" | cut -f1)" >> "$R/DEBIAN/control"
(cd "$R" && find . -path ./DEBIAN -prune -o -type f -print | sed 's#^\./##' | sort | xargs md5sum) > "$R/DEBIAN/md5sums"
find "$R" -type d -exec chmod 755 {} +
mkdir -p salida
OUT="salida/chibi-letters_${VERSION}_all.deb"
dpkg-deb --root-owner-group -Zxz --build "$R" "$OUT" >/dev/null
echo "$OUT"
