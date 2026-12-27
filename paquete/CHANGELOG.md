# Historial de Nacho OS

## 1.5.2
- iwd prefiere la banda de 5 GHz cuando la red emite en 2.4 y 5 GHz con el mismo nombre (`BandModifier5GHz=2.0`): la de 2.4 GHz, saturada por los vecinos, daba mucha menos velocidad.

## 1.5.1
- Arreglo de raíz de los cortes al volver de reposo con iwd: el adaptador USB se reinicia al despertar y aparece como dispositivo nuevo; iwd lo borraba y recreaba mientras udev le cambiaba el nombre, y NetworkManager lo perdía y cancelaba la conexión. Ahora iwd conserva la interfaz de los Wi-Fi USB Realtek (`/etc/iwd/main.conf`).
- El vigía del Wi-Fi también detecta cuando queda desconectado sin volver a conectarse a la red guardada, y reinicia iwd y NetworkManager solo (lo que antes había que hacer a mano).

## 1.5.0
- Ya no se descarga el driver del Wi-Fi al entrar en reposo (se quita el ajuste de 1.4.1/1.4.2): el Wi-Fi queda como lo maneja el sistema normalmente.
- Vigía del Wi-Fi USB Realtek (`nacho-wifi-vigia`): si el Wi-Fi queda conectado pero internet deja de responder (problema conocido del driver rtw88 con el TP-Link Archer T4U Plus y similares), reinicia el adaptador solo, como si lo desenchufaras y lo volvieras a enchufar. Revisa cada minuto y reinicia como mucho una vez cada 10 minutos. Se apaga con `sudo systemctl disable --now nacho-wifi-vigia.timer`.
- `sudo nacho-wifi-iwd on|off`: cambia el manejo del Wi-Fi a iwd (o de vuelta a wpa_supplicant). Con algunos adaptadores rtw88 iwd evita que la conexión quede colgada. Deja a NetworkManager arrancando siempre después de iwd, para que el Wi-Fi no quede "no disponible".

## 1.4.2
- Los arreglos de Wi-Fi de 1.4.1 ahora también cubren los adaptadores USB Realtek que usan el driver rtw88 (RTL8812BU/8822BU y familia, como el TP-Link Archer T4U Plus): se descargan antes del reposo y se recargan al despertar, y no se suspenden por ahorro de energía USB.
- rtw88: se apaga su ahorro de energía profundo (`disable_lps_deep`), causa conocida de cortes.

## 1.4.1
- Wi-Fi USB Realtek (rtl8xxxu) más estable con el reposo: el driver no sabe suspenderse, así que se descarga antes de dormir y se vuelve a cargar al despertar, en vez de dejar que el adaptador quede colgado.
- Ese Wi-Fi ya no se suspende por ahorro de energía USB (causaba cortes). El ahorro de energía Wi-Fi de NetworkManager sigue apagado.
- Se quita la opción `ht40_2g` del driver, que los kernels actuales ya no tienen.

## 1.4.0
- Nueva app: **Chibi Letters Generator** (`chibi-letters`), para hacer cartitas estilo cartoon con un personaje chibi (los de Nacho Kawaii o uno propio armado en su editor). Llega con `apt upgrade`; si no aparece, `sudo apt install chibi-letters`.

## 1.3.0
- Nacho Kawaii con animaciones de verdad: cada personaje tiene 24 frames dibujados (saluda y guiña al abrir una ventana, se despide con ojos felices al minimizar, salta en los clicks).
- Las animaciones aparecen al lado del puntero, mirando hacia él, sin taparlo y sin salirse de la pantalla.
- `nacho-kawaii personaje-clic <0-100>`: qué tan seguido salta un personaje al hacer click (viene en 40 %).
- `nacho-kawaii` responde en español o en inglés según el idioma del sistema (y acepta órdenes en inglés: status, size, games...).
- Arreglo: instalar el paquete sobre Nacho OS 1.0 fallaba en sistemas que no están en inglés ("entra en conflicto con desviación local de /usr/lib/os-release"). Los scripts de instalación ya no dependen del idioma.

## 1.2.0
- Nacho Kawaii (apagado de fábrica): personajes chibi originales que se asoman al abrir una ventana, saludan y se despiden al minimizar, y corazones/estrellas al hacer click.
- Se maneja por terminal: `nacho-kawaii on`, `nacho-kawaii off`, `nacho-kawaii estado` (ver `nacho-kawaii ayuda`).
- Seis personajes propios: Comodín (bufón), Mochi (conejita), Pixel (artista), Sora (gamer con auriculares), Luna (brujita) y Michi (gatito).
- Tus propias imágenes (PNG, GIF animado, SVG o WebP) en `~/.local/share/nacho-kawaii/` se suman a las animaciones.
- Apagado no corre nada. Prendido: no se muestra sobre juegos a pantalla completa y el detector de clicks sólo se despierta con los botones del mouse.

## 1.1.1
- Primera versión publicada en el repositorio de GitHub Pages: desde aquí, `apt upgrade` trae las nuevas versiones.

## 1.1.0
- Todo lo propio de Nacho OS pasa a un paquete `nacho-os`: se actualiza con `apt upgrade`, sin reinstalar.
- Repositorio propio de Nacho OS, más XanMod y trixie-backports configurados en el sistema instalado (en 1.0 se perdían al instalar).
- Mesa, Wayland y PipeWire de backports también en 32 bits (Steam).
- Wi-Fi rtl8xxxu: canales de 40 MHz, agregación USB, región UY y sin ahorro de energía.
- Arreglo del menú UEFI del pendrive (no encontraba el kernel).
- Se crea el initrd aunque el kernel XanMod se instale antes que initramfs-tools.
- `nacho-extras` suma Carla, MuseScore, Synfig y OpenToonz desde Flathub.

## 1.0.0 "Comodín"
- Primera versión: Debian 13, kernel XanMod x64v3, KDE Plasma 6, ajustes para Ryzen 5 5600GT + HDD.
