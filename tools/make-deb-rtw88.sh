#!/bin/sh
# Construye salida/nacho-rtw88_<versión>_all.deb a partir de apps/nacho-rtw88/:
# el código del driver (src/ + patches/) va a /usr/src para que lo compile DKMS.
set -e
cd "$(dirname "$0")/.."
A=apps/nacho-rtw88
VERSION=$(cat "$A/VERSION")
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
R="$TMP/nacho-rtw88"
S="$R/usr/src/nacho-rtw88-$VERSION"

install -d "$R/DEBIAN" "$S"
cp "$A"/src/* "$S/"
for p in "$A"/patches/*.patch; do
	patch -s -d "$S" -p1 < "$p"
done
sed "s/@VERSION@/$VERSION/" "$A/dkms.conf.in" > "$S/dkms.conf"
# La versión del kernel no tiene número de versión: que DKMS no se niegue a reemplazarla
install -d "$R/usr/share/dkms/modules_to_force_install"
echo "nacho-rtw88_version-override" > "$R/usr/share/dkms/modules_to_force_install/nacho-rtw88"
install -D -m 0644 "$A/CHANGELOG.md" "$R/usr/share/doc/nacho-rtw88/changelog.md"
install -m 0644 "$A/UPSTREAM" "$R/usr/share/doc/nacho-rtw88/UPSTREAM"
install -m 0644 "$A"/patches/*.patch "$R/usr/share/doc/nacho-rtw88/"

sed "s/@VERSION@/$VERSION/" "$A/control.in" > "$R/DEBIAN/control"
echo "Installed-Size: $(du -sk --exclude=DEBIAN "$R" | cut -f1)" >> "$R/DEBIAN/control"
for s in postinst prerm postrm; do
	sed "s/@VERSION@/$VERSION/" "$A/DEBIAN/$s" > "$R/DEBIAN/$s"
	chmod 755 "$R/DEBIAN/$s"
done
(cd "$R" && find . -path ./DEBIAN -prune -o -type f -print | sed 's#^\./##' | sort | xargs md5sum) > "$R/DEBIAN/md5sums"
find "$R" -type d -exec chmod 755 {} +
find "$R" -type f ! -path '*/DEBIAN/*' -exec chmod 644 {} +
mkdir -p salida
OUT="salida/nacho-rtw88_${VERSION}_all.deb"
dpkg-deb --root-owner-group -Zxz --build "$R" "$OUT" >/dev/null
echo "$OUT"
