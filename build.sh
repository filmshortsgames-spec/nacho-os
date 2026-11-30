#!/bin/bash
# Compila la ISO de Nacho OS.
#
#   ./build.sh                 # usa Docker (funciona en cualquier Linux con Docker)
#   ./build.sh --nativo        # en un Debian 13 (trixie) real, como root
#
# Variables opcionales:
#   NACHO_KERNEL=xanmod  (por defecto) kernel XanMod x86-64-v3
#   NACHO_KERNEL=debian  kernel oficial de Debian (más conservador)
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
export NACHO_KERNEL="${NACHO_KERNEL:-xanmod}"
VERSION=$(cat paquete/VERSION)

preparar_kernel() {
	if [ "$NACHO_KERNEL" = "xanmod" ]; then
		echo "==> Descargando la llave del repositorio XanMod"
		curl -fsSL https://dl.xanmod.org/archive.key -o config/archives/xanmod.key.chroot
		cp config/archives/xanmod.key.chroot config/archives/xanmod.key.binary
		rm -f config/archives/backports-kernel.pref.chroot
	else
		echo "==> Usando el kernel de Debian (desde backports si hay uno más nuevo)"
		rm -f config/archives/xanmod.list.* config/archives/xanmod.key.*
		printf 'Package: src:linux src:linux-signed-amd64\nPin: release n=trixie-backports\nPin-Priority: 990\n' \
			> config/archives/backports-kernel.pref.chroot
	fi
}

preparar_paquete() {
	echo "==> Construyendo el paquete nacho-os $VERSION"
	[ -s config/archives/xanmod.key.chroot ] && cp config/archives/xanmod.key.chroot paquete/llaves/xanmod.asc
	find config/packages.chroot \( -name 'nacho-os_*.deb' -o -name 'chibi-letters_*.deb' \) -delete
	DEB=$(./tools/make-deb.sh)
	cp "$DEB" config/packages.chroot/
	DEB=$(./tools/make-deb-chibi.sh)
	cp "$DEB" config/packages.chroot/
}

compilar() {
	[ "$(id -u)" = 0 ] || { echo "Hay que ejecutarlo como root (sudo)."; exit 1; }
	command -v lb >/dev/null || { apt-get update && apt-get install -y live-build; }
	preparar_kernel
	preparar_paquete
	lb clean || true   # conserva la caché de paquetes descargados
	lb config
	lb build
	ISO=$(ls -1 nacho-os*.iso 2>/dev/null | head -n1 || true)
	[ -n "$ISO" ] || { echo "No se generó la ISO; revisa build.log"; exit 1; }
	mkdir -p salida
	mv "$ISO" "salida/nacho-os-${VERSION}-amd64.iso"
	(cd salida && sha256sum nacho-os-${VERSION}-amd64.iso > nacho-os-${VERSION}-amd64.iso.sha256)
	echo "==> Listo: salida/nacho-os-${VERSION}-amd64.iso"
}

case "${1:-}" in
	--nativo|--inside)
		compilar
		[ -n "${HOST_UID:-}" ] && chown -R "$HOST_UID:$HOST_GID" salida build.log 2>/dev/null || true
		;;
	*)
		command -v docker >/dev/null || { echo "Instala Docker o usa ./build.sh --nativo en Debian 13."; exit 1; }
		docker run --rm --privileged \
			-v "$PWD":/nacho -w /nacho \
			-e NACHO_KERNEL -e HOST_UID="$(id -u)" -e HOST_GID="$(id -g)" \
			debian:trixie bash -c '
				apt-get update &&
				apt-get install -y live-build curl ca-certificates gnupg xorriso dpkg-dev apt-utils &&
				./build.sh --inside'
		;;
esac
