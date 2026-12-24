# Nacho OS "Comodín"

Distribución personal basada en **Debian 13 (trixie)**, hecha a medida para:

| Componente | Modelo |
|---|---|
| CPU/GPU | AMD Ryzen 5 5600GT (Zen 3, 6c/12t) con Radeon Vega 7 integrada |
| RAM | 16 GB DDR4-2400 doble canal (2×8) |
| Placa | Biostar A320MH |
| Disco | HDD SATA 1 TB |

![logo](branding/src/nacho-logo.svg)

## Qué trae y por qué

**Escritorio: KDE Plasma 6 en Wayland (versión mínima, sin `kde-full`).**
Lo elegí por sobre Xfce/MATE/Budgie porque para *esta* máquina rinde más donde importa:
- Wayland + KWin dan FreeSync/VRR, menos latencia de entrada y juegos a pantalla completa sin tearing; Xfce sigue en X11.
- El compositor usa la GPU (el Vega 7 lo mueve sin esfuerzo) y libera CPU.
- Kdenlive y Krita son apps KDE: comparten bibliotecas (menos RAM, arranque más rápido) y se integran perfecto.
- Con 16 GB, Plasma 6 en reposo usa ~1 GB, casi lo mismo que Xfce. Le apagué el indexador Baloo, que es lo que más castiga a un disco duro, y las animaciones van al doble de velocidad.

**Kernel: XanMod x64v3.** Compilado para la familia de instrucciones de tu Ryzen (AVX2/FMA), con planificador orientado a baja latencia, más nuevo que el de Debian. Opción de volver al kernel de Debian si algo falla (`NACHO_KERNEL=debian`).

**Drivers:** Mesa (RADV para Vulkan, radeonsi para OpenGL, VA-API para codificar/decodificar video por hardware), libdrm, firmware y PipeWire salen de **trixie-backports** cuando hay versiones más nuevas. Microcódigo AMD y firmware Realtek (la placa de red de la A320MH).

**Juegos:** Steam (con Proton) y librerías de 32 bits, GameMode, MangoHud, Wine, Winetricks, Lutris, Gamescope, vkBasalt, GOverlay, CoreCtrl (control del iGPU). Con `nacho-extras`: Heroic (Epic/GOG), ProtonUp-Qt (Proton-GE) y Bottles.

**Creativo:**
- Video: Kdenlive, OBS Studio, HandBrake
- Imagen/diseño: Krita, Inkscape, GIMP, Darktable, RawTherapee, Scribus, FontForge, MyPaint, digiKam
- 3D/animación: Blender, Synfig, Pencil2D, OpenToonz
- Audio: Audacity, **REAPER** (descargado de reaper.fm), Ardour, LMMS, Hydrogen, MuseScore, Carla, qpwgraph y plugins (Calf, LSP, x42, ZynAddSubFX, Guitarix)

**Oficina/uso diario:** Firefox ESR, LibreOffice, VLC, mpv, Dolphin, Konsole, Kate, Okular, Gwenview, Spectacle.

> Los paquetes marcados como opcionales (`config/includes.chroot/usr/share/nacho-os/paquetes-opcionales.txt`) se instalan sólo si existen en el repositorio al compilar. Si alguno falta, la ISO se arma igual y queda anotado en `/usr/share/nacho-os/opcionales-faltantes.txt`.

## Optimización (dónde se gana rendimiento)

| Área | Ajuste | Archivo |
|---|---|---|
| CPU | `amd_pstate=active` + governor `performance` siempre; GameMode sube además el iGPU a nivel `high` al jugar | `etc/default/grub.d/50-nacho-os.cfg`, `usr/local/sbin/nacho-tune`, `etc/gamemode.ini` |
| CPU | `mitigations=off` (ver aviso abajo), sin watchdogs | `50-nacho-os.cfg` |
| RAM | zram de 8 GB con zstd como swap (nunca se usa el HDD para swap), swappiness 150, THP en `madvise` | `etc/systemd/zram-generator.conf`, `etc/sysctl.d/99-nacho-os.conf` |
| Disco duro | Planificador BFQ (el sistema sigue respondiendo mientras copia), lectura anticipada de 2 MB, escrituras agrupadas, `noatime,commit=60`, sin APM que estacione el cabezal, sin indexador, journal limitado, `preload` para abrir apps más rápido | `etc/udev/rules.d/60-nacho-ioscheduler.rules`, `nacho-firstboot`, `nacho-tune` |
| Juegos | `vm.max_map_count` alto, sin split-lock, límites de archivos para esync | `99-nacho-os.conf`, `etc/security/limits.d/95-nacho-audio.conf` |
| Audio | PipeWire a 256 muestras/48 kHz (~5 ms), tiempo real para el grupo `audio`, `threadirqs` | `etc/pipewire/pipewire.conf.d/10-nacho-latencia.conf` |
| Red | TCP BBR + fq (descargas de Steam) | `99-nacho-os.conf` |
| Arranque | Sin `NetworkManager-wait-online`, compresión zstd del sistema live | `0600-servicios.hook.chroot`, `auto/config` |

**Aviso sobre `mitigations=off`:** quita los parches contra fallas tipo Spectre. En Zen 3 se gana poco (1 a 5 % en algunas cargas) a cambio de algo de seguridad. Para volver atrás: borra `mitigations=off` de `/etc/default/grub.d/50-nacho-os.cfg` y ejecuta `sudo update-grub`.

**Modo ahorro:** `sudo touch /etc/nacho-os/ahorro` y reiniciar cambia el CPU a `balance_performance`.

## Ajustes en la BIOS de la Biostar A320MH (importante)

El sistema no puede cambiar esto por ti, y es donde está la mayor ganancia para un APU:

1. **Actualiza la BIOS** a la última versión de la página de Biostar (soporte completo para Ryzen 5000G).
2. **Memoria:** el gráfico integrado usa la RAM como VRAM, así que su velocidad manda. Entra al perfil XMP o sube la RAM a la mayor frecuencia estable que soporten tus módulos. Si algún día cambias la RAM, un kit 2×8 GB **DDR4-3200 CL16** da entre 20 y 30 % más FPS con este APU; es la mejora más rentable.
3. **UMA Frame Buffer Size** (en *Chipset* o *AMD CBS → NBIO → GFX Configuration*): ponlo en **2G**.
4. **CPPC** y **CPPC Preferred Cores**: *Enabled* (para que funcione `amd_pstate`).
5. **Secure Boot**: desactivado (el kernel XanMod no está firmado).
6. Modo de arranque **UEFI** (no Legacy/CSM).

Para comprobar después de instalar: `cat /sys/devices/system/cpu/amd_pstate/status` debe decir `active`.

## Cómo compilar la ISO

Necesitas una PC con Linux y unos 25 GB libres. La compilación descarga ~4 GB y tarda de 30 a 90 minutos.

**Opción A, con Docker (cualquier distro):**
```bash
git clone <este-repo> nacho-os   # o copia la carpeta
cd nacho-os
./build.sh
```

**Opción B, en un Debian 13 instalado:**
```bash
sudo ./build.sh --nativo
```

La ISO queda en `salida/nacho-os-<versión>-amd64.iso` junto con su suma SHA-256.
Con el kernel de Debian en lugar de XanMod: `NACHO_KERNEL=debian ./build.sh`.

Si quieres cambiar el logo o el fondo, edita `tools/gen_branding.py` y ejecuta `tools/render_branding.sh` (necesita `python3` y `rsvg-convert`).

## Cómo instalarla

1. Graba la ISO en un pendrive de 8 GB o más con **Ventoy**, **balenaEtcher** o `sudo dd if=salida/nacho-os-1.1.0-amd64.iso of=/dev/sdX bs=4M status=progress oflag=sync` (cuidado con elegir el dispositivo correcto).
2. Arranca desde el pendrive (en Biostar, la tecla **F9** abre el menú de arranque).
3. Entras al escritorio live como usuario `nacho` (contraseña `live`). Doble clic en **Instalar Nacho OS**.
4. En el particionado elige **ext4** (es lo mejor para un disco mecánico; btrfs se fragmenta en HDD) y **sin swap** (ya hay zram).
5. Reinicia. En el primer arranque se aplican `noatime`/`commit=60` al disco; en el segundo ya está todo activo.

## Después de instalar

```bash
nacho-extras           # Heroic, ProtonUp-Qt y Bottles desde Flathub
sudo sensors-detect    # sensores de temperatura (para MangoHud y CoreCtrl)
```

En Steam, opciones de lanzamiento de cada juego: `gamemoderun mangohud %command%`.
Para Proton en todos los juegos: *Steam → Configuración → Compatibilidad → Activar Steam Play para todos los títulos*.

Blender: en *Preferencias → Sistema*, el Vega 7 no tiene soporte HIP, así que Cycles usa la CPU (los 12 hilos); para vista previa usa EEVEE, que va por la GPU.

REAPER funciona 60 días en modo evaluación; después pide una licencia (reaper.fm).

## Nacho Kawaii (personajes chibi, opcional)

Viene **apagado**. Cuando está prendido, al lado del puntero aparece un personaje chibi animado frame a frame: saluda y guiña cuando abres una ventana, se despide con ojos felices cuando minimizas, y en los clicks salen corazones y estrellitas (a veces con un personaje chiquito que salta).

```bash
nacho-kawaii on          # prender
nacho-kawaii off         # apagar del todo
nacho-kawaii estado      # ver la configuración
nacho-kawaii ayuda       # todas las opciones (ventanas, minimizar, clicks, tamano, personaje-clic, pack, juegos)
```

Personajes incluidos, todos diseños propios de Nacho OS, cada uno con 24 frames (hola, chau y salto): **Comodín** (bufón), **Mochi** (conejita), **Pixel** (artista), **Sora** (gamer), **Luna** (brujita) y **Michi** (gatito).

**Tus propios personajes:** copia imágenes con fondo transparente (PNG, GIF animado, SVG o WebP) en `~/.local/share/nacho-kawaii/` (`nacho-kawaii carpeta` la abre). Se mezclan con los de Nacho OS; con `nacho-kawaii pack propio` salen sólo los tuyos. Esas imágenes quedan en tu PC: el paquete no trae ni sube nada de eso.

**Rendimiento:**
- Apagado, KWin no carga el script y no queda ningún proceso corriendo.
- Prendido, cada animación es una ventanita transparente que existe sólo durante ~1 segundo y no recibe clicks. Cada personaje es una sola imagen que se sube una vez a la GPU; cambiar de frame es sólo mover un recorte. No aparece sobre juegos ni videos a pantalla completa (salvo `nacho-kawaii juegos on`).
- Los clicks los detecta `nacho-kawaii-clicks`, que le pide al kernel recibir **sólo** los botones del mouse: el movimiento no lo despierta, así que en reposo usa 0 % de CPU. Corre con prioridad `idle`. Necesita que tu usuario esté en el grupo `input` (Nacho OS ya lo hace). Los toques del touchpad sin botón físico no cuentan como click.

Archivos: `/usr/share/kwin/scripts/nacho-kawaii/` (script de KWin), `/usr/share/nacho-kawaii/` (hojas de sprites y efectos, generados con `tools/gen_kawaii.py`), `/usr/bin/nacho-kawaii*`, `/usr/lib/systemd/user/nacho-kawaii-clicks.service`. Los ajustes quedan en `~/.config/kwinrc`, grupo `[Script-nacho-kawaii]`.

## Chibi Letters Generator (cartitas con personajes chibi)

![Chibi Letters Generator](apps/chibi-letters/captura.png)

App para armar una imagen de una carta estilo cartoon: escribís el encabezado, el mensaje y la firma, elegís papel (8 estilos), formato (horizontal, vertical o cuadrado), letra y stickers, y le sumás un personaje chibi con un globito de diálogo y una estampilla con su cara. Se guarda en PNG/JPEG o se copia al portapapeles (`Ctrl+Shift+C`) para pegarla en un chat.

- **Personajes incluidos:** los seis de Nacho Kawaii (Comodín, Mochi, Pixel, Sora, Luna y Michi).
- **Editor de personajes propio**, por piezas: persona o gatito, piel, 8 peinados, color de pelo, 7 tipos de ojos y su color, 6 bocas, cachetes, anteojos, 10 cosas para la cabeza (gorro de bufón, orejas de conejo, boina, auriculares, sombrero de brujita, moño, corona…), 7 ropas con dos colores, algo en la mano y 5 poses. El botón *Sorprendeme* arma uno al azar. Todos los dibujos son originales.
- Tus personajes se guardan en `~/.local/share/chibi-letters/personajes/` y se pueden exportar/importar como archivos `.chibi` para compartirlos.
- Desde la terminal: `chibi-letters --exportar carta.png [--personaje Mochi]` guarda la última carta sin abrir la ventana.

Es un paquete aparte (`chibi-letters`) que **no depende de Nacho OS**: funciona en Debian 11+, Ubuntu 22.04+, Mint y derivadas, con Qt 6 o Qt 5. En Nacho OS llega con `apt upgrade` (lo trae `nacho-os` 1.4.0). En otra distro:

```bash
echo "deb [trusted=yes] https://filmshortsgames-spec.github.io/nacho-os ./" | sudo tee /etc/apt/sources.list.d/chibi-letters.list
sudo apt update && sudo apt install chibi-letters
```

Código en `apps/chibi-letters/` (Python + PyQt, el dibujo de los personajes en `chibi_letters/chibi.py`); el paquete se arma con `./tools/make-deb-chibi.sh`.

## Wi-Fi USB RTL8812BU/8822BU con reposo (`nacho-rtw88`, opcional)

El driver rtw88 de Linux para los adaptadores USB con chip RTL8812BU/RTL8822BU (TP-Link Archer T4U Plus, T3U, T3U Plus...) no sabe suspenderse: al entrar en reposo el núcleo USB lo desvincula y al despertar el adaptador reaparece como uno nuevo, lo que deja a NetworkManager/iwd sin conexión. El paquete `nacho-rtw88` instala una versión del driver (base [lwfinger/rtw88](https://github.com/lwfinger/rtw88)) con suspender, despertar y `reset_resume`, compilada con DKMS para cada kernel (también los XanMod, que usan Clang).

```bash
sudo apt install nacho-rtw88      # usar el driver con reposo
sudo apt remove nacho-rtw88       # volver al driver original del kernel
```

Si no compila para algún kernel, ese kernel sigue con el driver original. Código en `apps/nacho-rtw88/` (`src/` sin cambios, los cambios propios en `patches/`); el paquete se arma con `./tools/make-deb-rtw88.sh`.

## Versiones y actualizaciones

Todo lo propio de Nacho OS (ajustes de rendimiento, logo, fondo, tema de arranque, scripts `nacho-*`, servicios y repositorios) vive en un paquete Debian llamado **`nacho-os`**. Una versión nueva de Nacho OS es una versión nueva de ese paquete, así que **no hace falta reinstalar**:

```bash
sudo apt update && sudo apt upgrade
```

- La versión está en `paquete/VERSION` y los cambios en `paquete/CHANGELOG.md`.
- Al subir un cambio en `paquete/` a GitHub, la acción `.github/workflows/repo-apt.yml` construye el `.deb` y lo publica en GitHub Pages, que funciona como repositorio apt.
- Para ver qué versión tienes: `grep NACHO_OS_VERSION /etc/os-release`.
- **Salto de Debian (13 → 14):** cuando salga Debian 14 y esté probado, una versión mayor de `nacho-os` (2.0) cambiará los repositorios de `trixie` a la nueva versión y después se hace `sudo apt full-upgrade`.

El repositorio de Nacho OS se publica sin firma GPG (`trusted=yes`) y se descarga por HTTPS desde github.io. Para un sistema personal alcanza, porque solo puede publicar quien controla la cuenta de GitHub.

### Construir el paquete a mano

```bash
./tools/make-deb.sh                # crea salida/nacho-os_<versión>_all.deb
sudo apt install ./salida/nacho-os_*_all.deb
```

## Estructura

```
paquete/nacho-os/              archivos del paquete nacho-os (ajustes, branding, scripts, servicios)
paquete/nacho-os/DEBIAN/       scripts de instalación (postinst: os-release, grupos, servicios, migración desde 1.0)
paquete/VERSION, CHANGELOG.md  versión actual e historial
tools/make-deb.sh              construye el .deb
tools/make-repo.sh             arma el repositorio apt
.github/workflows/repo-apt.yml publica el repositorio en GitHub Pages
auto/config                    opciones de live-build (Debian trixie, kernel, arranque)
build.sh                       compila la ISO (incluye el paquete nacho-os)
config/package-lists/          paquetes por categoría
config/archives/               backports + XanMod (sólo para compilar)
config/hooks/normal/           Steam i386, opcionales, REAPER, Wi-Fi, Flathub, instalador
branding/src/, tools/          logo, ícono y fondo en SVG y su generador
apps/chibi-letters/            app Chibi Letters Generator (paquete chibi-letters, tools/make-deb-chibi.sh)
tools/gen_kawaii.py            dibuja los personajes de Nacho Kawaii frame a frame (hojas de sprites PNG)
```
