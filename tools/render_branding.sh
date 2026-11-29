#!/bin/sh
# Regenera los PNG de branding a partir de los SVG (requiere python3 y rsvg-convert).
set -e
cd "$(dirname "$0")/.."
python3 tools/gen_branding.py branding/src
INC=config/includes.chroot
S=branding/src
mkdir -p $INC/usr/share/nacho-os $INC/usr/share/wallpapers/NachoOS/contents/images \
	$INC/usr/share/icons/hicolor/scalable/apps $INC/usr/share/pixmaps
for sz in 64 128 256 512; do
	mkdir -p $INC/usr/share/icons/hicolor/${sz}x${sz}/apps
	rsvg-convert -w $sz $S/nacho-logo.svg -o $INC/usr/share/icons/hicolor/${sz}x${sz}/apps/nacho-os.png
done
cp $S/nacho-logo.svg $INC/usr/share/icons/hicolor/scalable/apps/nacho-os.svg
cp $S/nacho-logo.svg $INC/usr/share/nacho-os/nacho-logo.svg
rsvg-convert -w 256 $S/nacho-logo.svg -o $INC/usr/share/pixmaps/nacho-os.png
rsvg-convert -w 256 $S/nacho-logo.svg -o $INC/usr/share/nacho-os/logo-256.png
rsvg-convert -w 200 $S/nacho-logo.svg -o $INC/usr/share/plymouth/themes/nacho/logo.png
for r in 1920x1080 2560x1440 3840x2160; do
	rsvg-convert -w "${r%x*}" -h "${r#*x}" $S/nacho-wallpaper.svg -o $INC/usr/share/wallpapers/NachoOS/contents/images/$r.png
done
cp $INC/usr/share/wallpapers/NachoOS/contents/images/1920x1080.png $INC/usr/share/nacho-os/grub-fondo.png
rsvg-convert -w 400 $S/nacho-wallpaper.svg -o $INC/usr/share/wallpapers/NachoOS/contents/screenshot.png
# Barra de progreso de Plymouth (1x1 px que el script escala)
printf '%s' '<svg xmlns="http://www.w3.org/2000/svg" width="4" height="4"><rect width="4" height="4" fill="#3d2a55"/></svg>' | rsvg-convert -o $INC/usr/share/plymouth/themes/nacho/track.png
printf '%s' '<svg xmlns="http://www.w3.org/2000/svg" width="4" height="4"><rect width="4" height="4" fill="#f5c542"/></svg>' | rsvg-convert -o $INC/usr/share/plymouth/themes/nacho/fill.png
cat > $INC/usr/share/wallpapers/NachoOS/metadata.json <<'JSON'
{
    "KPlugin": {
        "Authors": [ { "Name": "Nacho OS" } ],
        "Id": "NachoOS",
        "License": "CC-BY-SA-4.0",
        "Name": "Nacho OS"
    }
}
JSON
echo "Branding generado."
