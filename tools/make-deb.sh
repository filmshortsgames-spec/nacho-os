#!/bin/sh
# Construye salida/nacho-os_<versión>_all.deb a partir de paquete/.
# Variables opcionales:
#   NACHO_REPO_URL   URL del repositorio apt de Nacho OS (ej. https://usuario.github.io/nacho-os)
set -e
cd "$(dirname "$0")/.."
VERSION=$(cat paquete/VERSION)
URL=${NACHO_REPO_URL:-$(cat paquete/REPO_URL 2>/dev/null || true)}
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
R="$TMP/nacho-os"
cp -a paquete/nacho-os "$R"

# Llave de XanMod (pública). Se usa la guardada en paquete/llaves o se descarga.
KEY=paquete/llaves/xanmod.asc
mkdir -p paquete/llaves
if [ ! -s "$KEY" ]; then
	curl -fsSL -A "Mozilla/5.0" https://dl.xanmod.org/archive.key -o "$KEY" \
	|| curl -fsSL "https://keyserver.ubuntu.com/pks/lookup?op=get&options=mr&search=0x86F7D09EE734E623" -o "$KEY" \
	|| rm -f "$KEY"
	# Comprobar que de verdad es la llave de XanMod
	if [ -s "$KEY" ] && ! gpg --show-keys "$KEY" 2>/dev/null | grep -qi xanmod; then
		echo "AVISO: la llave descargada no es de XanMod; se descarta." >&2
		rm -f "$KEY"
	fi
fi
if [ -s "$KEY" ]; then
	install -D -m 0644 "$KEY" "$R/etc/apt/trusted.gpg.d/nacho-os-xanmod.asc"
	echo "deb http://deb.xanmod.org trixie main" > "$R/etc/apt/sources.list.d/nacho-os-xanmod.list"
else
	echo "AVISO: sin llave de XanMod; el paquete no incluirá ese repositorio." >&2
fi

# Repositorio de Nacho OS (se publica sin firma por HTTPS; ver README)
if [ -n "$URL" ]; then
	echo "deb [trusted=yes] $URL ./" > "$R/etc/apt/sources.list.d/nacho-os.list"
fi

sed "s/@VERSION@/$VERSION/" paquete/control.in > "$R/DEBIAN/control"
install -D -m 0644 paquete/CHANGELOG.md "$R/usr/share/doc/nacho-os/changelog.md"
(cd "$R" && find etc -type f | sed 's#^#/#' | sort) > "$R/DEBIAN/conffiles"
(cd "$R" && find . -path ./DEBIAN -prune -o -type f -print | sed 's#^\./##' | sort | xargs md5sum) > "$R/DEBIAN/md5sums"
find "$R" -type d -exec chmod 755 {} +
find "$R" -type f ! -path '*/DEBIAN/*' -exec chmod 644 {} +
chmod 755 "$R"/usr/bin/* "$R"/usr/sbin/* "$R"/usr/lib/systemd/system-sleep/* "$R"/DEBIAN/postinst "$R"/DEBIAN/postrm "$R"/DEBIAN/prerm
mkdir -p salida
OUT="salida/nacho-os_${VERSION}_all.deb"
dpkg-deb --root-owner-group -Zxz --build "$R" "$OUT" >/dev/null
echo "$OUT"
