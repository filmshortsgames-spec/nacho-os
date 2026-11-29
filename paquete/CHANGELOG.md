# Historial de Nacho OS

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
