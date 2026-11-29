#!/bin/sh
# Arma un repositorio apt plano en <destino> con todos los .deb de salida/.
# Uso: tools/make-repo.sh <destino>
set -e
cd "$(dirname "$0")/.."
DEST=${1:-repo}
mkdir -p "$DEST"
cp salida/*.deb "$DEST"/
cd "$DEST"
dpkg-scanpackages --multiversion . /dev/null > Packages
gzip -9kf Packages
apt-ftparchive -o APT::FTPArchive::Release::Origin="Nacho OS" \
	-o APT::FTPArchive::Release::Label="Nacho OS" \
	-o APT::FTPArchive::Release::Suite="stable" release . > Release
echo "Repositorio listo en $DEST"
