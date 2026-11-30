#!/usr/bin/env python3
"""Genera los personajes de Nacho Kawaii (diseños originales de Nacho OS).

Uso: python3 tools/gen_kawaii.py      (necesita rsvg-convert: paquete librsvg2-bin)

Cada personaje se dibuja por partes (cabeza, torso, brazos) y se arma frame a
frame: el brazo saluda, los ojos parpadean, el cuerpo se aplasta y se estira
al saltar. El resultado es una hoja de sprites PNG por personaje:

    paquete/nacho-os/usr/share/nacho-kawaii/sprites/<nombre>.png
    8 columnas x 3 filas, cada frame de 240x300 px
      fila 0: hola    (aparece, saluda y guiña)
      fila 1: chau    (ojos felices, se despide con los dos brazos)
      fila 2: salto   (se agacha, salta, cae)

Además deja los efectos (corazón, estrella, brillo, patita) en efectos/.
"""
import math
import os
import shutil
import subprocess
import tempfile

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "paquete", "nacho-os", "usr", "share", "nacho-kawaii")
PIEL = "#ffe4d4"
LINEA = "#3b2a3a"
FW, FH = 240, 300          # tamaño de cada frame
MX = (FW - 200) // 2       # margen a los costados (gorros y colas)
SUELO = 292                # los pies apoyan acá (y dentro del frame)
DY = SUELO - 232           # el dibujo base tiene los pies en y=232
COLUMNAS = 8

# ---------------------------------------------------------------------------
# Guiones de cada animación: un diccionario por frame.
#   sq: aplastar(+)/estirar(-)  y: salto en px (negativo = arriba)  rot: inclinación
#   bd/bi: ángulo del brazo derecho/izquierdo (0 = abajo, 180 = arriba)
#   ojos: n | parpadeo | feliz | estrella   boca: gato | abierta | sonrisa
# ---------------------------------------------------------------------------
HOLA = [
    dict(sq=0.10, y=0, rot=0, bd=15, bi=15, ojos="n", boca="gato"),
    dict(sq=-0.07, y=-14, rot=0, bd=60, bi=20, ojos="n", boca="abierta"),
    dict(sq=0, y=0, rot=-3, bd=140, bi=20, ojos="n", boca="abierta"),
    dict(sq=0, y=0, rot=-4, bd=165, bi=20, ojos="n", boca="abierta"),
    dict(sq=0, y=0, rot=-3, bd=125, bi=20, ojos="n", boca="abierta"),
    dict(sq=0, y=0, rot=-4, bd=165, bi=20, ojos="parpadeo", boca="sonrisa"),
    dict(sq=0, y=0, rot=-3, bd=125, bi=20, ojos="n", boca="abierta"),
    dict(sq=0.04, y=0, rot=0, bd=40, bi=15, ojos="feliz", boca="sonrisa"),
]
CHAU = [
    dict(sq=0.03, y=0, rot=3, bd=150, bi=30, ojos="feliz", boca="abierta"),
    dict(sq=0, y=0, rot=5, bd=170, bi=30, ojos="feliz", boca="abierta"),
    dict(sq=0, y=0, rot=3, bd=135, bi=30, ojos="feliz", boca="abierta"),
    dict(sq=0, y=0, rot=-3, bd=170, bi=150, ojos="feliz", boca="sonrisa"),
    dict(sq=0, y=0, rot=-5, bd=140, bi=170, ojos="n", boca="sonrisa"),
    dict(sq=0, y=0, rot=-3, bd=170, bi=135, ojos="parpadeo", boca="gato"),
    dict(sq=0, y=0, rot=0, bd=150, bi=165, ojos="feliz", boca="abierta"),
    dict(sq=0.05, y=0, rot=0, bd=120, bi=120, ojos="feliz", boca="sonrisa"),
]
SALTO = [
    dict(sq=0.14, y=0, rot=0, bd=25, bi=25, ojos="n", boca="gato"),
    dict(sq=-0.10, y=-18, rot=0, bd=110, bi=110, ojos="n", boca="abierta"),
    dict(sq=-0.05, y=-42, rot=-4, bd=160, bi=160, ojos="estrella", boca="abierta"),
    dict(sq=0, y=-54, rot=0, bd=170, bi=170, ojos="feliz", boca="abierta"),
    dict(sq=0, y=-46, rot=4, bd=150, bi=150, ojos="feliz", boca="abierta"),
    dict(sq=-0.05, y=-22, rot=0, bd=90, bi=90, ojos="n", boca="abierta"),
    dict(sq=0.13, y=0, rot=0, bd=40, bi=40, ojos="feliz", boca="sonrisa"),
    dict(sq=0, y=0, rot=0, bd=20, bi=20, ojos="n", boca="gato"),
]
FILAS = [HOLA, CHAU, SALTO]


# ------------------------------- cara ---------------------------------------
def ojos(iris, forma):
    if forma == "feliz":
        return "".join(f'<path d="M{cx-13} 116 q13 -16 26 0" fill="none" stroke="{LINEA}" stroke-width="5" stroke-linecap="round"/>' for cx in (75, 125))
    if forma == "parpadeo":
        return "".join(f'<path d="M{cx-13} 114 q13 9 26 0" fill="none" stroke="{LINEA}" stroke-width="5" stroke-linecap="round"/>' for cx in (75, 125))
    s = ""
    for cx in (75, 125):
        s += (f'<ellipse cx="{cx}" cy="114" rx="14" ry="18" fill="{LINEA}"/>'
              f'<ellipse cx="{cx}" cy="117" rx="11" ry="14" fill="url(#iris)"/>'
              f'<ellipse cx="{cx}" cy="121" rx="6" ry="7" fill="{LINEA}" opacity=".55"/>'
              f'<ellipse cx="{cx - 5}" cy="107" rx="5.5" ry="6.5" fill="#fff"/>'
              f'<circle cx="{cx + 5}" cy="124" r="2.6" fill="#fff"/>')
        if forma == "estrella":
            s += f'<path d="M{cx} 106 l3 7 7 .8-5.3 4.7 1.6 7-6.3-3.7-6.3 3.7 1.6-7-5.3-4.7 7-.8z" fill="#fff6a8"/>'
    return s


BOCAS = {
    "gato": f'<path d="M92 138 q4 5 8 0 q4 5 8 0" fill="none" stroke="{LINEA}" stroke-width="2.6" stroke-linecap="round"/>',
    "abierta": f'<path d="M91 135 q9 14 18 0 z" fill="#c2455a" stroke="{LINEA}" stroke-width="2.4" stroke-linejoin="round"/><path d="M95 141 q5 3 10 0" fill="#ff8fa3"/>',
    "sonrisa": f'<path d="M93 137 q7 7 14 0" fill="none" stroke="{LINEA}" stroke-width="2.6" stroke-linecap="round"/>',
}


def cara(estado, piel=PIEL):
    return (f'<ellipse cx="100" cy="108" rx="66" ry="58" fill="{piel}"/>'
            '<ellipse cx="62" cy="134" rx="11" ry="6.5" fill="#ff8fab" opacity=".55"/>'
            '<ellipse cx="138" cy="134" rx="11" ry="6.5" fill="#ff8fab" opacity=".55"/>'
            + ojos(estado["iris"], estado["ojos"]) + BOCAS[estado["boca"]])


def torso(ropa, ropa2):
    return (f'<ellipse cx="80" cy="226" rx="15" ry="8" fill="{LINEA}"/>'
            f'<ellipse cx="120" cy="226" rx="15" ry="8" fill="{LINEA}"/>'
            f'<path d="M66 168 q34 -12 68 0 l8 50 q-42 12 -84 0 z" fill="{ropa}"/>'
            f'<path d="M70 200 q30 8 60 0 l3 18 q-33 9 -66 0 z" fill="{ropa2}"/>')


def mano(lado, angulo):
    """Posición de la mano: hombro + 32 px en la dirección del ángulo."""
    hx, hy = (134, 176) if lado > 0 else (66, 176)
    a = math.radians(angulo)
    return hx + lado * 32 * math.sin(a), hy + 32 * math.cos(a), hx, hy


def brazo(lado, angulo, ropa, extra=""):
    mx, my, hx, hy = mano(lado, angulo)
    cx, cy = (hx + mx) / 2 + lado * 6, (hy + my) / 2 + 4
    return (f'<path d="M{hx} {hy} Q{cx:.1f} {cy:.1f} {mx:.1f} {my:.1f}" fill="none" stroke="{ropa}" stroke-width="13" stroke-linecap="round"/>'
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="8" fill="{PIEL}"/>' + extra)


# ----------------------------- personajes -----------------------------------
# Cada uno define: iris, ropa (brazos), atras(), cuerpo(), cabeza(estado), y
# opcionalmente mano_derecha(x, y, angulo) para algo que sostenga.

class Comodin:
    iris = ("#b76bff", "#5b1ea8")
    ropa = "#7b3fe4"

    def atras(self): return ""

    def cuerpo(self):
        return (torso("#7b3fe4", "#f5c542") +
                '<path d="M62 168 l14 14 12-12 12 12 12-12 12 12 14-14 q-38 -14 -76 0z" fill="#f5c542"/>'
                '<circle cx="76" cy="182" r="4" fill="#e04f8e"/><circle cx="100" cy="182" r="4" fill="#e04f8e"/><circle cx="124" cy="182" r="4" fill="#e04f8e"/>')

    def cabeza(self, e):
        pelo = "#6b3f2a"
        return (f'<path d="M36 102 q4 -50 64 -52 q60 2 64 52 q-14 -18 -30 -20 q-34 -6 -68 0 q-16 2 -30 20z" fill="{pelo}"/>'
                + cara(e) +
                f'<path d="M40 96 q10 -30 60 -34 q50 4 60 34 q-18 -10 -26 -6 l-6 -10 -8 12 -20 -12 -20 12 -8 -12 -6 10 q-8 -4 -26 6z" fill="{pelo}"/>'
                '<path d="M34 84 q66 -24 132 0 q-8 -14 -20 -20 L100 8 54 64 q-12 6 -20 20z" fill="#7b3fe4"/>'
                '<path d="M54 64 Q30 30 8 40 q20 14 30 36z" fill="#f5c542"/>'
                '<path d="M146 64 Q170 30 192 40 q-20 14 -30 36z" fill="#e04f8e"/>'
                '<path d="M100 8 L82 62 q18 -4 36 0z" fill="#e04f8e" opacity=".9"/>'
                '<circle cx="8" cy="40" r="8" fill="#ffd84a" stroke="#c99a12" stroke-width="2"/>'
                '<circle cx="192" cy="40" r="8" fill="#ffd84a" stroke="#c99a12" stroke-width="2"/>'
                '<circle cx="100" cy="8" r="8" fill="#ffd84a" stroke="#c99a12" stroke-width="2"/>'
                '<path d="M34 84 q66 -24 132 0 l-2 10 q-64 -22 -128 0z" fill="#f5c542"/>'
                '<path d="M96 78 l4 -8 4 8 -4 8z" fill="#e04f8e"/>')


class Mochi:
    iris = ("#ff9ec7", "#c4387a")
    ropa = "#fff3f8"

    def atras(self): return ""

    def cuerpo(self):
        return torso("#fff3f8", "#ffb3cf") + '<path d="M90 172 l10 8 10-8 -10 -4z" fill="#ff6f9f"/>'

    def cabeza(self, e):
        pelo, pelo2 = "#ffb3cf", "#f58bb6"
        # las orejas de conejo se inclinan con el ánimo del frame
        inc = -8 if e["ojos"] == "feliz" else 0
        return (f'<g transform="rotate({inc} 72 60)"><path d="M66 60 q-22 -60 4 -58 q20 6 14 58z" fill="#fff"/><path d="M70 56 q-14 -44 2 -46 q12 6 6 46z" fill="#ffc6db"/></g>'
                f'<g transform="rotate({-inc} 128 60)"><path d="M134 60 q22 -60 -4 -58 q-20 6 -14 58z" fill="#fff"/><path d="M130 56 q14 -44 -2 -46 q-12 6 -6 46z" fill="#ffc6db"/></g>'
                f'<circle cx="38" cy="70" r="24" fill="{pelo2}"/><circle cx="162" cy="70" r="24" fill="{pelo2}"/>'
                f'<path d="M34 120 q-6 -76 66 -78 q72 2 66 78 q-6 -30 -20 -40 q-46 -14 -92 0 q-14 10 -20 40z" fill="{pelo}"/>'
                + cara(e) +
                f'<path d="M36 104 q6 -50 64 -52 q58 2 64 52 q-14 -16 -22 -16 l-10 -14 -6 16 -26 -18 -26 18 -6 -16 -10 14 q-8 0 -22 16z" fill="{pelo}"/>'
                '<path d="M150 58 l6 -7 6 7 -6 7z" fill="#fff" opacity=".9"/>')


class Pixel:
    iris = ("#8fd3ff", "#2a6fb5")
    ropa = "#3fb7a5"

    def atras(self): return ""

    def cuerpo(self):
        return torso("#3fb7a5", "#2a8c7e") + '<circle cx="86" cy="196" r="5" fill="#ffcc4d"/><circle cx="112" cy="190" r="4" fill="#ff7a9a"/>'

    def cabeza(self, e):
        pelo = "#9b7fe0"
        return (f'<path d="M30 150 q-8 -100 70 -104 q78 4 70 104 q-8 4 -16 0 q2 -50 -54 -58 q-56 8 -54 58 q-8 4 -16 0z" fill="{pelo}"/>'
                + cara(e) +
                f'<path d="M36 108 q4 -56 64 -58 q60 2 64 58 q-30 -10 -40 -30 q-14 18 -48 18 q-10 -6 -10 -14 q-12 20 -30 26z" fill="{pelo}"/>'
                '<circle cx="75" cy="116" r="22" fill="#fff" fill-opacity=".12" stroke="#5a3d8a" stroke-width="4"/>'
                '<circle cx="125" cy="116" r="22" fill="#fff" fill-opacity=".12" stroke="#5a3d8a" stroke-width="4"/>'
                '<path d="M97 114 q3 -4 6 0" fill="none" stroke="#5a3d8a" stroke-width="4"/>'
                '<ellipse cx="88" cy="54" rx="56" ry="20" fill="#e2445c" transform="rotate(-12 88 54)"/>'
                '<rect x="84" y="28" width="6" height="10" rx="3" fill="#b82e44" transform="rotate(-12 88 54)"/>')

    def mano_derecha(self, x, y, angulo):
        # un lápiz en la mano: apunta hacia afuera del brazo
        return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({180 - angulo:.1f})">'
                '<rect x="-5" y="-4" width="10" height="34" rx="2" fill="#ffcc4d"/>'
                '<path d="M-5 30 l5 11 5 -11z" fill="#f2d0a4"/><path d="M-1.5 37 l1.5 4 1.5 -4z" fill="#333"/>'
                '<rect x="-5" y="-8" width="10" height="6" fill="#ff7a9a"/></g>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{PIEL}"/>')


class Sora:
    iris = ("#7ff0c8", "#1c8a6a")
    ropa = "#2d3250"

    def atras(self): return ""

    def cuerpo(self):
        return torso("#2d3250", "#ff8a3d") + '<path d="M84 172 q16 10 32 0 l-4 14 q-12 6 -24 0z" fill="#ff8a3d"/>'

    def cabeza(self, e):
        pelo = "#5fd6c0"
        return (f'<path d="M34 112 q-4 -70 66 -72 q70 2 66 72 q-10 -24 -20 -30 q-46 -16 -92 0 q-10 6 -20 30z" fill="{pelo}"/>'
                + cara(e) +
                f'<path d="M36 100 q8 -52 64 -54 q56 2 64 54 q-10 -12 -18 -12 q4 -12 -6 -18 q-6 12 -16 12 '
                f'q0 -14 -10 -18 q-6 14 -14 18 q-4 -12 -14 -14 q-2 12 -12 16 q-6 -10 -14 -6 q2 10 -4 16 q-10 -2 -20 6z" fill="{pelo}"/>'
                f'<path d="M112 46 q14 -16 24 -10 q-12 2 -14 14z" fill="{pelo}"/>'
                '<path d="M30 112 q-2 -86 70 -88 q72 2 70 88" fill="none" stroke="#2d3250" stroke-width="9" stroke-linecap="round"/>'
                '<rect x="18" y="96" width="24" height="40" rx="12" fill="#2d3250"/><rect x="158" y="96" width="24" height="40" rx="12" fill="#2d3250"/>'
                '<circle cx="30" cy="116" r="7" fill="#ff8a3d"/><circle cx="170" cy="116" r="7" fill="#ff8a3d"/>')


class Luna:
    iris = ("#ffd37a", "#c77a12")
    ropa = "#4b3a8c"

    def atras(self):
        pelo = "#2c3570"
        return (f'<path d="M34 120 q-10 70 6 104 q14 6 20 -10 l0 -70z" fill="{pelo}"/>'
                f'<path d="M166 120 q10 70 -6 104 q-14 6 -20 -10 l0 -70z" fill="{pelo}"/>')

    def cuerpo(self):
        return torso("#4b3a8c", "#2c2560") + '<path d="M60 168 q40 -10 80 0 l-6 10 q-34 -8 -68 0z" fill="#ffd37a"/>'

    def cabeza(self, e):
        pelo = "#2c3570"
        return (f'<path d="M34 124 q-6 -78 66 -80 q72 2 66 80 q-10 -28 -22 -36 q-44 -12 -88 0 q-12 8 -22 36z" fill="{pelo}"/>'
                + cara(e) +
                f'<path d="M36 106 q6 -54 64 -56 q58 2 64 56 q-18 -20 -30 -18 q-6 -10 -16 -10 q-10 10 -18 10 q-8 0 -18 -10 q-10 0 -16 10 q-12 -2 -30 18z" fill="{pelo}"/>'
                '<path d="M44 66 q56 -20 112 0 q-8 -10 -22 -14 q-6 -30 -10 -46 q-14 -2 -24 10 q-16 18 -26 36 q-18 4 -30 14z" fill="#4b3a8c"/>'
                '<path d="M50 64 q50 -18 100 0 l-2 8 q-48 -16 -96 0z" fill="#ffd37a"/>'
                '<path d="M128 26 a10 10 0 1 0 6 16 a8 8 0 1 1 -6 -16z" fill="#ffd37a"/>'
                '<path d="M98 40 l2 4 4 .5-3 2.6 1 4-4-2.2-4 2.2 1-4-3-2.6 4-.5z" fill="#fff6c2"/>')


def humano(p, f):
    """Arma un frame de un personaje con cuerpo humano."""
    e = dict(f, iris=p.iris)
    bd, bi = f["bd"], f["bi"]
    der = brazo(+1, bd, p.ropa)
    if hasattr(p, "mano_derecha"):
        mx, my, _, _ = mano(+1, bd)
        der = brazo(+1, bd, p.ropa) + p.mano_derecha(mx, my, bd)
    izq = brazo(-1, bi, p.ropa)
    # brazos levantados van detrás de la cabeza sólo si suben mucho; si no, delante del torso
    return p.atras() + p.cuerpo() + izq + der + p.cabeza(e)


def michi(f):
    """El gatito: la cola se mueve, levanta la patita para saludar."""
    naranja, claro, raya = "#ffab5c", "#ffe2bf", "#e07b2a"
    e = dict(f, iris=("#9ff07a", "#3d8f1f"))
    cola = 18 * math.sin(f["bd"] / 25.0)
    pata = min(1.0, max(0.0, (f["bd"] - 60) / 100))  # 0 abajo, 1 arriba
    px, py = 128 + 22 * pata, 214 - 70 * pata
    return (
        f'<g transform="rotate({cola:.1f} 150 206)">'
        f'<path d="M150 210 q44 -6 34 -50 q-4 -14 -14 -10 q8 22 -4 38 q-10 10 -24 8z" fill="{naranja}"/>'
        f'<path d="M178 168 q6 4 6 10" stroke="{raya}" stroke-width="5" fill="none" stroke-linecap="round"/></g>'
        f'<ellipse cx="100" cy="196" rx="52" ry="38" fill="{naranja}"/>'
        f'<ellipse cx="100" cy="204" rx="30" ry="26" fill="{claro}"/>'
        f'<ellipse cx="74" cy="228" rx="15" ry="9" fill="{claro}"/>'
        '<path d="M68 230 v-5 M74 231 v-6 M80 230 v-5" stroke="#d99a6a" stroke-width="2" stroke-linecap="round"/>'
        f'<ellipse cx="{px:.1f}" cy="{py + 14:.1f}" rx="15" ry="9" fill="{claro}" transform="rotate({-40 * pata:.1f} {px:.1f} {py + 14:.1f})"/>'
        f'<path d="M42 86 L40 22 L92 56z" fill="{naranja}"/><path d="M50 74 L48 38 L80 58z" fill="#ffb7c5"/>'
        f'<path d="M158 86 L160 22 L108 56z" fill="{naranja}"/><path d="M150 74 L152 38 L120 58z" fill="#ffb7c5"/>'
        f'<ellipse cx="100" cy="108" rx="70" ry="60" fill="{naranja}"/>'
        f'<path d="M86 50 q4 14 0 22 M100 48 v26 M114 50 q-4 14 0 22" stroke="{raya}" stroke-width="6" fill="none" stroke-linecap="round"/>'
        f'<path d="M32 104 h14 M30 118 h14 M154 104 h14 M156 118 h14" stroke="{raya}" stroke-width="6" stroke-linecap="round"/>'
        f'<ellipse cx="100" cy="138" rx="34" ry="22" fill="{claro}"/>'
        '<ellipse cx="62" cy="136" rx="11" ry="6.5" fill="#ff8fab" opacity=".6"/>'
        '<ellipse cx="138" cy="136" rx="11" ry="6.5" fill="#ff8fab" opacity=".6"/>'
        + ojos(e["iris"], e["ojos"]) +
        '<path d="M95 128 h10 l-5 6z" fill="#ff7a9a"/>' + BOCAS[e["boca"]] +
        '<path d="M66 132 l-26 -4 M66 140 l-26 4 M134 132 l26 -4 M134 140 l26 4" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".9"/>'
        '<path d="M62 160 q38 14 76 0" stroke="#e04f8e" stroke-width="7" fill="none" stroke-linecap="round"/>'
        '<circle cx="100" cy="170" r="8" fill="#ffd84a" stroke="#c99a12" stroke-width="2"/>'
    )


def frame(dibujo, f):
    """Aplica aplastar/estirar, salto e inclinación alrededor de los pies."""
    sx, sy = 1 + f["sq"], 1 - f["sq"]
    return (f'<g transform="translate({MX} {DY + f["y"]}) rotate({f["rot"]} 100 232) '
            f'translate(100 232) scale({sx:.3f} {sy:.3f}) translate(-100 -232)">{dibujo}</g>')


def sombra(f):
    k = max(0.45, 1 + f["y"] / 90)
    return f'<ellipse cx="{100 + MX}" cy="{SUELO + 1}" rx="{48 * k:.1f}" ry="{6 * k:.1f}" fill="#000" opacity="{0.18 * k:.2f}"/>'


def hoja(nombre, dibujar, iris):
    defs = (f'<defs><linearGradient id="iris" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{iris[0]}"/><stop offset="1" stop-color="{iris[1]}"/></linearGradient></defs>')
    partes = []
    for fila, guion in enumerate(FILAS):
        for col, f in enumerate(guion):
            partes.append(f'<svg x="{col * FW}" y="{fila * FH}" width="{FW}" height="{FH}" viewBox="0 0 {FW} {FH}" overflow="hidden">'
                          + sombra(f) + frame(dibujar(f), f) + '</svg>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{FW * COLUMNAS}" height="{FH * len(FILAS)}">'
            + defs + "".join(partes) + "</svg>\n")


def efectos():
    return {
        "corazon": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
                    '<path d="M32 56 C8 40 4 28 8 18 C12 8 26 6 32 18 C38 6 52 8 56 18 C60 28 56 40 32 56Z" fill="#ff6f9f" stroke="#fff" stroke-width="3"/>'
                    '<ellipse cx="20" cy="22" rx="5" ry="3.5" fill="#fff" opacity=".8" transform="rotate(-30 20 22)"/></svg>\n'),
        "estrella": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
                     '<path d="M32 4 l8 18 19 2 -14 13 4 19 -17 -10 -17 10 4 -19 -14 -13 19 -2z" fill="#ffd84a" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>'
                     '<circle cx="26" cy="30" r="2.5" fill="#3b2a3a"/><circle cx="38" cy="30" r="2.5" fill="#3b2a3a"/>'
                     '<path d="M29 36 q3 3 6 0" stroke="#3b2a3a" stroke-width="2" fill="none" stroke-linecap="round"/></svg>\n'),
        "brillo": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
                   '<path d="M32 2 q4 26 30 30 q-26 4 -30 30 q-4 -26 -30 -30 q26 -4 30 -30z" fill="#b8f3ff" stroke="#fff" stroke-width="2"/></svg>\n'),
        "pata": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
                 '<ellipse cx="32" cy="40" rx="15" ry="13" fill="#ffab5c" stroke="#fff" stroke-width="3"/>'
                 '<circle cx="14" cy="24" r="7" fill="#ffab5c" stroke="#fff" stroke-width="3"/><circle cx="26" cy="14" r="7" fill="#ffab5c" stroke="#fff" stroke-width="3"/>'
                 '<circle cx="40" cy="14" r="7" fill="#ffab5c" stroke="#fff" stroke-width="3"/><circle cx="52" cy="24" r="7" fill="#ffab5c" stroke="#fff" stroke-width="3"/>'
                 '<ellipse cx="32" cy="42" rx="8" ry="6" fill="#ffb7c5"/></svg>\n'),
    }


def achicar(png):
    """Paleta de 256 colores con transparencia: ~3 veces menos peso, misma pinta."""
    try:
        from PIL import Image
    except ImportError:
        return
    im = Image.open(png).convert("RGBA")
    im.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(png, optimize=True)


def main():
    if not shutil.which("rsvg-convert"):
        raise SystemExit("Falta rsvg-convert (sudo apt install librsvg2-bin)")
    personajes = {
        "comodin": (lambda f, p=Comodin(): humano(p, f), Comodin.iris),
        "mochi": (lambda f, p=Mochi(): humano(p, f), Mochi.iris),
        "pixel": (lambda f, p=Pixel(): humano(p, f), Pixel.iris),
        "sora": (lambda f, p=Sora(): humano(p, f), Sora.iris),
        "luna": (lambda f, p=Luna(): humano(p, f), Luna.iris),
        "michi": (michi, ("#9ff07a", "#3d8f1f")),
    }
    for sub in ("sprites", "efectos"):
        os.makedirs(os.path.join(RAIZ, sub), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for nombre, (dibujar, iris) in personajes.items():
            svg = os.path.join(tmp, nombre + ".svg")
            with open(svg, "w") as fh:
                fh.write(hoja(nombre, dibujar, iris))
            png = os.path.join(RAIZ, "sprites", nombre + ".png")
            subprocess.run(["rsvg-convert", svg, "-o", png], check=True)
            achicar(png)
    for nombre, contenido in efectos().items():
        with open(os.path.join(RAIZ, "efectos", nombre + ".svg"), "w") as fh:
            fh.write(contenido)
    print("listo:", os.path.normpath(RAIZ))


if __name__ == "__main__":
    main()
