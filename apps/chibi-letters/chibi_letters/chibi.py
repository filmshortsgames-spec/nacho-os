"""Personajes chibi armados por piezas.

Un personaje es un diccionario (ver DEFECTO) que se convierte en SVG con
svg_personaje(). El estilo es el mismo de los personajes de Nacho Kawaii
(Nacho OS): cabeza grande, ojos brillantes, cuerpo chiquito. Todas las piezas
son dibujos propios.
"""
import colorsys
import copy
import math
import random

LINEA = "#3b2a3a"
FW, FH = 240, 300          # tamaño del lienzo de cada personaje
MX = (FW - 200) // 2
SUELO = 292
DY = SUELO - 232

# --------------------------------------------------------------------------
# Opciones de cada pieza: (id, nombre que ve la persona)
# --------------------------------------------------------------------------
TIPOS = [("persona", "Persona"), ("gatito", "Gatito")]
PEINADOS = [("corto", "Corto"), ("coletas", "Coletas redondas"), ("melena", "Melena"),
            ("puntas", "Puntas"), ("lacio", "Largo lacio"), ("rodete", "Rodete"),
            ("trenzas", "Trenzas"), ("ninguno", "Sin pelo")]
OJOS = [("grandes", "Grandes"), ("feliz", "Felices"), ("guino", "Guiño"),
        ("estrella", "Estrellas"), ("corazon", "Corazones"), ("dormidos", "Dormidos"),
        ("puntitos", "Puntitos")]
BOCAS = [("gato", "Gatuna"), ("sonrisa", "Sonrisa"), ("abierta", "Contenta"),
         ("lengua", "Lengüita"), ("o", "Sorpresa"), ("seria", "Seria")]
GORROS = [("ninguno", "Nada"), ("bufon", "Gorro de bufón"), ("conejo", "Orejas de conejo"),
          ("boina", "Boina"), ("auriculares", "Auriculares"), ("mago", "Sombrero de brujita"),
          ("mono", "Moño"), ("corona", "Corona"), ("gorrito", "Gorrito de lana"),
          ("flor", "Flor")]
ANTEOJOS = [("ninguno", "Sin anteojos"), ("redondos", "Redondos"), ("sol", "De sol")]
ROPAS = [("bufon", "Traje de bufón"), ("vestido", "Vestido con moño"), ("buzo", "Buzo con pines"),
         ("campera", "Campera"), ("tunica", "Túnica"), ("remera", "Remera"),
         ("overol", "Overol")]
OBJETOS = [("ninguno", "Nada"), ("carta", "Una carta"), ("corazon", "Un corazón"),
           ("flor", "Una flor"), ("lapiz", "Un lápiz"), ("estrella", "Una estrella"),
           ("globo", "Un globo")]
POSES = [("saludo", "Saluda"), ("festejo", "Festeja"), ("quieto", "Quieto"),
         ("salto", "Salta"), ("abrazo", "Brazos abiertos")]

# Brazos (ángulos, 0 = abajo, 180 = arriba), salto, inclinación y aplastado
POSE = {
    "saludo": dict(bd=165, bi=20, y=0, rot=-4, sq=0),
    "festejo": dict(bd=170, bi=150, y=0, rot=-3, sq=0),
    "quieto": dict(bd=15, bi=15, y=0, rot=0, sq=0),
    "salto": dict(bd=170, bi=170, y=-40, rot=0, sq=-0.04),
    "abrazo": dict(bd=95, bi=95, y=0, rot=0, sq=0),
}

PIELES = ["#ffe4d4", "#ffd7b8", "#f1c27d", "#d9a066", "#a86b45", "#6e4a33", "#ffe9f2", "#e3f4ff"]
PALETA = ["#3b2a3a", "#6b3f2a", "#c98a4b", "#f5d36b", "#ffb3cf", "#e04f8e", "#e2445c", "#ff8a3d",
          "#5fd6c0", "#3fb7a5", "#8fd3ff", "#2a6fb5", "#9b7fe0", "#7b3fe4", "#4b3a8c", "#2c3570",
          "#2d3250", "#ffffff", "#bfbfbf", "#ffab5c"]

DEFECTO = {
    "nombre": "Nuevo personaje",
    "tipo": "persona",
    "piel": "#ffe4d4",
    "peinado": "corto",
    "color_pelo": "#6b3f2a",
    "ojos": "grandes",
    "color_ojos": "#b76bff",
    "boca": "gato",
    "mejillas": True,
    "anteojos": "ninguno",
    "gorro": "ninguno",
    "color_gorro": "#7b3fe4",
    "color_gorro2": "#f5c542",
    "ropa": "remera",
    "color_ropa": "#3fb7a5",
    "color_ropa2": "#2a8c7e",
    "objeto": "ninguno",
    "pose": "saludo",
}

# Los seis personajes que vienen con el programa (los mismos de Nacho Kawaii)
PREDEFINIDOS = [
    dict(DEFECTO, nombre="Comodín", peinado="corto", color_pelo="#6b3f2a", color_ojos="#b76bff",
         gorro="bufon", color_gorro="#7b3fe4", color_gorro2="#f5c542",
         ropa="bufon", color_ropa="#7b3fe4", color_ropa2="#f5c542", objeto="carta"),
    dict(DEFECTO, nombre="Mochi", peinado="coletas", color_pelo="#ffb3cf", color_ojos="#ff9ec7",
         gorro="conejo", color_gorro="#ffffff", color_gorro2="#ffc6db",
         ropa="vestido", color_ropa="#fff3f8", color_ropa2="#ffb3cf", pose="festejo"),
    dict(DEFECTO, nombre="Pixel", peinado="melena", color_pelo="#9b7fe0", color_ojos="#8fd3ff",
         anteojos="redondos", gorro="boina", color_gorro="#e2445c", color_gorro2="#b82e44",
         ropa="buzo", color_ropa="#3fb7a5", color_ropa2="#2a8c7e", objeto="lapiz"),
    dict(DEFECTO, nombre="Sora", peinado="puntas", color_pelo="#5fd6c0", color_ojos="#7ff0c8",
         gorro="auriculares", color_gorro="#2d3250", color_gorro2="#ff8a3d",
         ropa="campera", color_ropa="#2d3250", color_ropa2="#ff8a3d", ojos="guino", boca="abierta"),
    dict(DEFECTO, nombre="Luna", peinado="lacio", color_pelo="#2c3570", color_ojos="#ffd37a",
         gorro="mago", color_gorro="#4b3a8c", color_gorro2="#ffd37a",
         ropa="tunica", color_ropa="#4b3a8c", color_ropa2="#2c2560", objeto="estrella", boca="sonrisa"),
    dict(DEFECTO, nombre="Michi", tipo="gatito", color_pelo="#ffab5c", color_ojos="#9ff07a",
         color_gorro="#e04f8e", color_gorro2="#ffd84a", objeto="corazon"),
]


def normalizar(p):
    """Completa un personaje con los valores por defecto y descarta lo desconocido."""
    r = copy.deepcopy(DEFECTO)
    for k, v in (p or {}).items():
        if k in r and isinstance(v, type(r[k])):
            r[k] = v
    validos = {"tipo": TIPOS, "peinado": PEINADOS, "ojos": OJOS, "boca": BOCAS, "gorro": GORROS,
               "anteojos": ANTEOJOS, "ropa": ROPAS, "objeto": OBJETOS, "pose": POSES}
    for k, opciones in validos.items():
        if r[k] not in [o[0] for o in opciones]:
            r[k] = DEFECTO[k]
    for k in ("piel", "color_pelo", "color_ojos", "color_gorro", "color_gorro2", "color_ropa", "color_ropa2"):
        if not _es_color(r[k]):
            r[k] = DEFECTO[k]
    r["nombre"] = r["nombre"][:40] or DEFECTO["nombre"]
    return r


def _es_color(c):
    return isinstance(c, str) and len(c) == 7 and c[0] == "#" and all(x in "0123456789abcdefABCDEF" for x in c[1:])


def tono(c, luz=0.0, sat=1.0):
    """Aclara (luz > 0) u oscurece (luz < 0) un color #rrggbb."""
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    l = max(0.0, min(1.0, l + luz))
    s = max(0.0, min(1.0, s * sat))
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def al_azar(rng=None):
    rng = rng or random.Random()
    pick = lambda ops: rng.choice(ops)[0]
    pelo = rng.choice(PALETA[:16])
    p = dict(DEFECTO,
             nombre=rng.choice(["Pochi", "Kiki", "Bombón", "Tito", "Nube", "Chispa", "Lulú", "Mate", "Coco", "Pepa"]),
             tipo="gatito" if rng.random() < 0.15 else "persona",
             piel=rng.choice(PIELES[:6]), peinado=pick(PEINADOS[:7]), color_pelo=pelo,
             ojos=rng.choice(["grandes", "grandes", "feliz", "guino", "estrella", "corazon"]),
             color_ojos=rng.choice(PALETA[4:16]), boca=pick(BOCAS[:5]),
             anteojos=rng.choice(["ninguno"] * 5 + ["redondos", "sol"]),
             gorro=pick(GORROS), color_gorro=rng.choice(PALETA), color_gorro2=rng.choice(PALETA),
             ropa=pick(ROPAS), objeto=pick(OBJETOS), pose=pick(POSES))
    p["color_ropa"] = rng.choice(PALETA[4:17])
    p["color_ropa2"] = tono(p["color_ropa"], -0.15)
    if p["tipo"] == "gatito":
        p["color_pelo"] = rng.choice(["#ffab5c", "#bfbfbf", "#3b3b46", "#ffffff", "#c98a4b", "#f5d36b"])
    return p


# --------------------------------------------------------------------------
# Cara
# --------------------------------------------------------------------------
def _ojo(cx, forma, cy=114):
    if forma == "feliz":
        return f'<path d="M{cx-13} {cy+2} q13 -16 26 0" fill="none" stroke="{LINEA}" stroke-width="5" stroke-linecap="round"/>'
    if forma == "dormidos":
        return f'<path d="M{cx-13} {cy} q13 9 26 0" fill="none" stroke="{LINEA}" stroke-width="5" stroke-linecap="round"/>'
    if forma == "puntitos":
        return (f'<ellipse cx="{cx}" cy="{cy+2}" rx="7" ry="9" fill="{LINEA}"/>'
                f'<circle cx="{cx-2.5}" cy="{cy-1.5}" r="2.6" fill="#fff"/>')
    if forma == "corazon":
        return (f'<path d="M{cx} {cy+16} C{cx-20} {cy+2} {cx-16} {cy-16} {cx} {cy-6} C{cx+16} {cy-16} {cx+20} {cy+2} {cx} {cy+16}Z" '
                f'fill="url(#iris)" stroke="{LINEA}" stroke-width="3.5" stroke-linejoin="round"/>'
                f'<ellipse cx="{cx-6}" cy="{cy-3}" rx="4" ry="3" fill="#fff" opacity=".9"/>')
    s = (f'<ellipse cx="{cx}" cy="{cy}" rx="14" ry="18" fill="{LINEA}"/>'
         f'<ellipse cx="{cx}" cy="{cy+3}" rx="11" ry="14" fill="url(#iris)"/>'
         f'<ellipse cx="{cx}" cy="{cy+7}" rx="6" ry="7" fill="{LINEA}" opacity=".55"/>'
         f'<ellipse cx="{cx - 5}" cy="{cy-7}" rx="5.5" ry="6.5" fill="#fff"/>'
         f'<circle cx="{cx + 5}" cy="{cy+10}" r="2.6" fill="#fff"/>')
    if forma == "estrella":
        s += f'<path d="M{cx} {cy-8} l3 7 7 .8-5.3 4.7 1.6 7-6.3-3.7-6.3 3.7 1.6-7-5.3-4.7 7-.8z" fill="#fff6a8"/>'
    return s


def ojos(forma):
    if forma == "guino":
        return _ojo(75, "grandes") + _ojo(125, "feliz")
    return _ojo(75, forma) + _ojo(125, forma)


BOCA = {
    "gato": f'<path d="M92 138 q4 5 8 0 q4 5 8 0" fill="none" stroke="{LINEA}" stroke-width="2.6" stroke-linecap="round"/>',
    "abierta": f'<path d="M91 135 q9 14 18 0 z" fill="#c2455a" stroke="{LINEA}" stroke-width="2.4" stroke-linejoin="round"/><path d="M95 141 q5 3 10 0" fill="#ff8fa3"/>',
    "sonrisa": f'<path d="M93 137 q7 7 14 0" fill="none" stroke="{LINEA}" stroke-width="2.6" stroke-linecap="round"/>',
    "lengua": f'<path d="M92 137 q8 6 16 0" fill="none" stroke="{LINEA}" stroke-width="2.6" stroke-linecap="round"/><path d="M98 140 q4 9 8 0z" fill="#ff7a9a" stroke="{LINEA}" stroke-width="1.8"/>',
    "o": f'<ellipse cx="100" cy="140" rx="5" ry="6.5" fill="#c2455a" stroke="{LINEA}" stroke-width="2.4"/>',
    "seria": f'<path d="M94 139 h12" fill="none" stroke="{LINEA}" stroke-width="2.6" stroke-linecap="round"/>',
}


def cara(p):
    s = f'<ellipse cx="100" cy="108" rx="66" ry="58" fill="{p["piel"]}"/>'
    if p["mejillas"]:
        s += ('<ellipse cx="62" cy="134" rx="11" ry="6.5" fill="#ff8fab" opacity=".55"/>'
              '<ellipse cx="138" cy="134" rx="11" ry="6.5" fill="#ff8fab" opacity=".55"/>')
    return s + ojos(p["ojos"]) + BOCA[p["boca"]]


# --------------------------------------------------------------------------
# Pelo: (atrás del cuerpo, atrás de la cara, flequillo)
# --------------------------------------------------------------------------
def pelo(p):
    c = p["color_pelo"]
    c2 = tono(c, -0.08)
    estilo = p["peinado"]
    if estilo == "ninguno":
        return "", "", ""
    if estilo == "corto":
        return ("",
                f'<path d="M36 102 q4 -50 64 -52 q60 2 64 52 q-14 -18 -30 -20 q-34 -6 -68 0 q-16 2 -30 20z" fill="{c}"/>',
                f'<path d="M40 96 q10 -30 60 -34 q50 4 60 34 q-18 -10 -26 -6 l-6 -10 -8 12 -20 -12 -20 12 -8 -12 -6 10 q-8 -4 -26 6z" fill="{c}"/>')
    if estilo == "coletas":
        return ("",
                f'<circle cx="38" cy="70" r="24" fill="{c2}"/><circle cx="162" cy="70" r="24" fill="{c2}"/>'
                f'<path d="M34 120 q-6 -76 66 -78 q72 2 66 78 q-6 -30 -20 -40 q-46 -14 -92 0 q-14 10 -20 40z" fill="{c}"/>',
                f'<path d="M36 104 q6 -50 64 -52 q58 2 64 52 q-14 -16 -22 -16 l-10 -14 -6 16 -26 -18 -26 18 -6 -16 -10 14 q-8 0 -22 16z" fill="{c}"/>')
    if estilo == "melena":
        return ("",
                f'<path d="M30 150 q-8 -100 70 -104 q78 4 70 104 q-8 4 -16 0 q2 -50 -54 -58 q-56 8 -54 58 q-8 4 -16 0z" fill="{c}"/>',
                f'<path d="M36 108 q4 -56 64 -58 q60 2 64 58 q-30 -10 -40 -30 q-14 18 -48 18 q-10 -6 -10 -14 q-12 20 -30 26z" fill="{c}"/>')
    if estilo == "puntas":
        return ("",
                f'<path d="M34 112 q-4 -70 66 -72 q70 2 66 72 q-10 -24 -20 -30 q-46 -16 -92 0 q-10 6 -20 30z" fill="{c}"/>',
                f'<path d="M36 100 q8 -52 64 -54 q56 2 64 54 q-10 -12 -18 -12 q4 -12 -6 -18 q-6 12 -16 12 '
                f'q0 -14 -10 -18 q-6 14 -14 18 q-4 -12 -14 -14 q-2 12 -12 16 q-6 -10 -14 -6 q2 10 -4 16 q-10 -2 -20 6z" fill="{c}"/>'
                f'<path d="M112 46 q14 -16 24 -10 q-12 2 -14 14z" fill="{c}"/>')
    if estilo == "lacio":
        return (f'<path d="M34 120 q-10 70 6 104 q14 6 20 -10 l0 -70z" fill="{c}"/>'
                f'<path d="M166 120 q10 70 -6 104 q-14 6 -20 -10 l0 -70z" fill="{c}"/>',
                f'<path d="M34 124 q-6 -78 66 -80 q72 2 66 80 q-10 -28 -22 -36 q-44 -12 -88 0 q-12 8 -22 36z" fill="{c}"/>',
                f'<path d="M36 106 q6 -54 64 -56 q58 2 64 56 q-18 -20 -30 -18 q-6 -10 -16 -10 q-10 10 -18 10 q-8 0 -18 -10 q-10 0 -16 10 q-12 -2 -30 18z" fill="{c}"/>')
    if estilo == "rodete":
        return ("",
                f'<circle cx="100" cy="40" r="26" fill="{c2}"/><path d="M84 30 q16 -10 32 0" stroke="{tono(c, -0.2)}" stroke-width="3" fill="none"/>'
                f'<path d="M36 102 q4 -50 64 -52 q60 2 64 52 q-14 -18 -30 -20 q-34 -6 -68 0 q-16 2 -30 20z" fill="{c}"/>',
                f'<path d="M38 100 q8 -44 62 -48 q54 4 62 48 q-24 -22 -62 -24 q-38 2 -62 24z" fill="{c}"/>'
                f'<path d="M60 70 q40 -16 80 0" stroke="{tono(c, 0.12)}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    if estilo == "trenzas":
        t = "".join(f'<ellipse cx="{x}" cy="{y}" rx="12" ry="10" fill="{c2}"/>'
                    for x in (30, 170) for y in (140, 160, 180))
        lazos = f'<circle cx="30" cy="196" r="6" fill="{p["color_ropa"]}"/><circle cx="170" cy="196" r="6" fill="{p["color_ropa"]}"/>'
        return (t + lazos,
                f'<path d="M34 128 q-6 -82 66 -84 q72 2 66 84 q-10 -30 -22 -38 q-44 -12 -88 0 q-12 8 -22 38z" fill="{c}"/>',
                f'<path d="M38 102 q6 -50 62 -52 q56 2 62 52 q-30 -26 -62 -28 q-32 2 -62 28z" fill="{c}"/>'
                f'<path d="M100 50 v24" stroke="{tono(c, -0.15)}" stroke-width="3"/>')
    return "", "", ""


# --------------------------------------------------------------------------
# Gorros y accesorios de cabeza (se dibujan arriba de todo)
# --------------------------------------------------------------------------
def gorro(p):
    g, g2 = p["color_gorro"], p["color_gorro2"]
    tipo = p["gorro"]
    if tipo == "bufon":
        g3 = "#e04f8e" if g.lower() != "#e04f8e" else "#7b3fe4"
        return (f'<path d="M34 84 q66 -24 132 0 q-8 -14 -20 -20 L100 8 54 64 q-12 6 -20 20z" fill="{g}"/>'
                f'<path d="M54 64 Q30 30 8 40 q20 14 30 36z" fill="{g2}"/>'
                f'<path d="M146 64 Q170 30 192 40 q-20 14 -30 36z" fill="{g3}"/>'
                f'<path d="M100 8 L82 62 q18 -4 36 0z" fill="{g3}" opacity=".9"/>'
                '<circle cx="8" cy="40" r="8" fill="#ffd84a" stroke="#c99a12" stroke-width="2"/>'
                '<circle cx="192" cy="40" r="8" fill="#ffd84a" stroke="#c99a12" stroke-width="2"/>'
                '<circle cx="100" cy="8" r="8" fill="#ffd84a" stroke="#c99a12" stroke-width="2"/>'
                f'<path d="M34 84 q66 -24 132 0 l-2 10 q-64 -22 -128 0z" fill="{g2}"/>'
                f'<path d="M96 78 l4 -8 4 8 -4 8z" fill="{g3}"/>')
    if tipo == "conejo":
        inc = -8 if p["ojos"] in ("feliz", "guino") else 0
        return (f'<g transform="rotate({inc} 72 60)"><path d="M66 60 q-22 -60 4 -58 q20 6 14 58z" fill="{g}"/><path d="M70 56 q-14 -44 2 -46 q12 6 6 46z" fill="{g2}"/></g>'
                f'<g transform="rotate({-inc} 128 60)"><path d="M134 60 q22 -60 -4 -58 q-20 6 -14 58z" fill="{g}"/><path d="M130 56 q14 -44 -2 -46 q-12 6 -6 46z" fill="{g2}"/></g>'
                '<path d="M150 58 l6 -7 6 7 -6 7z" fill="#fff" opacity=".9"/>')
    if tipo == "boina":
        return (f'<ellipse cx="88" cy="54" rx="56" ry="20" fill="{g}" transform="rotate(-12 88 54)"/>'
                f'<rect x="84" y="28" width="6" height="10" rx="3" fill="{g2}" transform="rotate(-12 88 54)"/>')
    if tipo == "auriculares":
        return (f'<path d="M30 112 q-2 -86 70 -88 q72 2 70 88" fill="none" stroke="{g}" stroke-width="9" stroke-linecap="round"/>'
                f'<rect x="18" y="96" width="24" height="40" rx="12" fill="{g}"/><rect x="158" y="96" width="24" height="40" rx="12" fill="{g}"/>'
                f'<circle cx="30" cy="116" r="7" fill="{g2}"/><circle cx="170" cy="116" r="7" fill="{g2}"/>')
    if tipo == "mago":
        return (f'<path d="M44 66 q56 -20 112 0 q-8 -10 -22 -14 q-6 -30 -10 -46 q-14 -2 -24 10 q-16 18 -26 36 q-18 4 -30 14z" fill="{g}"/>'
                f'<path d="M50 64 q50 -18 100 0 l-2 8 q-48 -16 -96 0z" fill="{g2}"/>'
                f'<path d="M128 26 a10 10 0 1 0 6 16 a8 8 0 1 1 -6 -16z" fill="{g2}"/>'
                '<path d="M98 40 l2 4 4 .5-3 2.6 1 4-4-2.2-4 2.2 1-4-3-2.6 4-.5z" fill="#fff6c2"/>')
    if tipo == "mono":
        return (f'<path d="M140 52 l-26 -18 q-6 18 4 32z" fill="{g}" stroke="{tono(g, -0.2)}" stroke-width="2"/>'
                f'<path d="M140 52 l28 -12 q4 18 -8 30z" fill="{g}" stroke="{tono(g, -0.2)}" stroke-width="2"/>'
                f'<circle cx="140" cy="54" r="8" fill="{g2}" stroke="{tono(g, -0.2)}" stroke-width="2"/>')
    if tipo == "corona":
        return ('<path d="M58 62 l-4 -34 22 18 24 -30 24 30 22 -18 -4 34 q-42 -12 -84 0z" fill="#ffd84a" stroke="#c99a12" stroke-width="3" stroke-linejoin="round"/>'
                f'<circle cx="100" cy="46" r="6" fill="{g}"/><circle cx="72" cy="52" r="4.5" fill="{g2}"/><circle cx="128" cy="52" r="4.5" fill="{g2}"/>')
    if tipo == "gorrito":
        rayas = "".join(f'<path d="M{x} 74 v-26" stroke="{tono(g, -0.1)}" stroke-width="5" stroke-linecap="round"/>' for x in range(60, 145, 14))
        return (f'<path d="M36 84 q2 -62 64 -64 q62 2 64 64z" fill="{g}"/>' + rayas +
                f'<rect x="32" y="72" width="136" height="20" rx="10" fill="{g2}"/>'
                f'<circle cx="100" cy="20" r="14" fill="{g2}"/>')
    if tipo == "flor":
        pet = "".join(f'<ellipse cx="{150 + 11 * math.cos(math.radians(a)):.1f}" cy="{56 + 11 * math.sin(math.radians(a)):.1f}" rx="9" ry="9" fill="{g}"/>'
                      for a in range(0, 360, 72))
        return pet + f'<circle cx="150" cy="56" r="7" fill="{g2}"/>'
    return ""


def anteojos(p):
    t = p["anteojos"]
    if t == "redondos":
        m = "#5a3d8a"
        return (f'<circle cx="75" cy="116" r="22" fill="#fff" fill-opacity=".12" stroke="{m}" stroke-width="4"/>'
                f'<circle cx="125" cy="116" r="22" fill="#fff" fill-opacity=".12" stroke="{m}" stroke-width="4"/>'
                f'<path d="M97 114 q3 -4 6 0" fill="none" stroke="{m}" stroke-width="4"/>')
    if t == "sol":
        return ('<path d="M50 102 h48 q0 30 -24 30 q-24 0 -24 -30z" fill="#2b2b3a" stroke="#111" stroke-width="3"/>'
                '<path d="M102 102 h48 q0 30 -24 30 q-24 0 -24 -30z" fill="#2b2b3a" stroke="#111" stroke-width="3"/>'
                '<path d="M98 106 h4" stroke="#111" stroke-width="4"/>'
                '<path d="M58 108 l10 -2 M110 108 l10 -2" stroke="#fff" stroke-width="3" opacity=".6" stroke-linecap="round"/>')
    return ""


# --------------------------------------------------------------------------
# Cuerpo
# --------------------------------------------------------------------------
def torso(r1, r2, pies=LINEA):
    return (f'<ellipse cx="80" cy="226" rx="15" ry="8" fill="{pies}"/>'
            f'<ellipse cx="120" cy="226" rx="15" ry="8" fill="{pies}"/>'
            f'<path d="M66 168 q34 -12 68 0 l8 50 q-42 12 -84 0 z" fill="{r1}"/>'
            f'<path d="M70 200 q30 8 60 0 l3 18 q-33 9 -66 0 z" fill="{r2}"/>')


def ropa(p):
    r1, r2 = p["color_ropa"], p["color_ropa2"]
    t = p["ropa"]
    if t == "bufon":
        return (torso(r1, r2) +
                f'<path d="M62 168 l14 14 12-12 12 12 12-12 12 12 14-14 q-38 -14 -76 0z" fill="{r2}"/>'
                '<circle cx="76" cy="182" r="4" fill="#e04f8e"/><circle cx="100" cy="182" r="4" fill="#e04f8e"/><circle cx="124" cy="182" r="4" fill="#e04f8e"/>')
    if t == "vestido":
        return (f'<ellipse cx="80" cy="226" rx="15" ry="8" fill="{LINEA}"/><ellipse cx="120" cy="226" rx="15" ry="8" fill="{LINEA}"/>'
                f'<path d="M68 168 q32 -12 64 0 l14 50 q-46 14 -92 0 z" fill="{r1}"/>'
                f'<path d="M58 210 q42 12 84 0 l3 9 q-45 13 -90 0z" fill="{r2}"/>'
                f'<path d="M90 172 l10 8 10-8 -10 -4z" fill="{tono(r2, -0.12)}"/>')
    if t == "buzo":
        return torso(r1, r2) + '<circle cx="86" cy="196" r="5" fill="#ffcc4d"/><circle cx="112" cy="190" r="4" fill="#ff7a9a"/>'
    if t == "campera":
        return (torso(r1, r1) + f'<path d="M84 172 q16 10 32 0 l-4 14 q-12 6 -24 0z" fill="{r2}"/>'
                f'<path d="M100 186 v34" stroke="{r2}" stroke-width="3"/>'
                f'<path d="M70 200 q30 8 60 0" stroke="{r2}" stroke-width="3" fill="none"/>')
    if t == "tunica":
        return torso(r1, r2) + f'<path d="M60 168 q40 -10 80 0 l-6 10 q-34 -8 -68 0z" fill="{tono(p["color_gorro2"], 0)}"/>'
    if t == "overol":
        return (torso("#ffffff", r1) +
                f'<path d="M74 186 h52 l4 30 q-30 8 -60 0z" fill="{r1}"/>'
                f'<path d="M76 186 l-6 -16 M124 186 l6 -16" stroke="{r1}" stroke-width="6" stroke-linecap="round"/>'
                f'<circle cx="80" cy="190" r="3" fill="{r2}"/><circle cx="120" cy="190" r="3" fill="{r2}"/>'
                f'<rect x="90" y="196" width="20" height="12" rx="3" fill="{r2}"/>')
    # remera
    return torso(r1, r2) + f'<path d="M86 168 q14 8 28 0" stroke="{tono(r1, -0.15)}" stroke-width="3" fill="none"/>'


def mano(lado, angulo):
    hx, hy = (134, 176) if lado > 0 else (66, 176)
    a = math.radians(angulo)
    return hx + lado * 32 * math.sin(a), hy + 32 * math.cos(a), hx, hy


def brazo(lado, angulo, color, piel):
    mx, my, hx, hy = mano(lado, angulo)
    cx, cy = (hx + mx) / 2 + lado * 6, (hy + my) / 2 + 4
    return (f'<path d="M{hx} {hy} Q{cx:.1f} {cy:.1f} {mx:.1f} {my:.1f}" fill="none" stroke="{color}" stroke-width="13" stroke-linecap="round"/>'
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="8" fill="{piel}"/>')


def objeto(p, x, y, angulo):
    """Algo en la mano derecha. Se dibuja después del brazo."""
    t = p["objeto"]
    rot = 180 - angulo
    if t == "lapiz":
        return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})">'
                '<rect x="-5" y="-4" width="10" height="34" rx="2" fill="#ffcc4d"/>'
                '<path d="M-5 30 l5 11 5 -11z" fill="#f2d0a4"/><path d="M-1.5 37 l1.5 4 1.5 -4z" fill="#333"/>'
                '<rect x="-5" y="-8" width="10" height="6" fill="#ff7a9a"/></g>')
    if t == "carta":
        return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({-8 if angulo > 90 else 8})">'
                '<rect x="-4" y="-28" width="40" height="28" rx="3" fill="#fffaf0" stroke="#c9a27a" stroke-width="2"/>'
                '<path d="M-4 -28 l20 15 20 -15" fill="none" stroke="#c9a27a" stroke-width="2"/>'
                '<path d="M16 -14 C10 -20 8 -12 16 -7 C24 -12 22 -20 16 -14Z" fill="#e2445c"/></g>')
    if t == "corazon":
        return (f'<g transform="translate({x:.1f} {y - 14:.1f})">'
                '<path d="M0 16 C-22 2 -18 -16 0 -6 C18 -16 22 2 0 16Z" fill="#ff6f9f" stroke="#fff" stroke-width="3"/>'
                '<ellipse cx="-7" cy="-4" rx="4" ry="2.5" fill="#fff" opacity=".8" transform="rotate(-30 -7 -4)"/></g>')
    if t == "flor":
        pet = "".join(f'<ellipse cx="{7 * math.cos(math.radians(a)):.1f}" cy="{-34 + 7 * math.sin(math.radians(a)):.1f}" rx="6.5" ry="6.5" fill="#ff8fc0"/>'
                      for a in range(0, 360, 72))
        return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({0 if angulo > 90 else 20})">'
                '<path d="M0 0 q-3 -14 0 -30" stroke="#4caf6a" stroke-width="3.5" fill="none"/>'
                '<path d="M-1 -12 q-12 -4 -12 -12 q10 0 12 10z" fill="#5fc47a"/>'
                + pet + '<circle cx="0" cy="-34" r="5" fill="#ffd84a"/></g>')
    if t == "estrella":
        return (f'<g transform="translate({x:.1f} {y - 6:.1f})">'
                '<path d="M0 -24 l6 13 14 1.5 -10.5 9.5 3 14 -12.5 -7.5 -12.5 7.5 3 -14 -10.5 -9.5 14 -1.5z" fill="#ffd84a" stroke="#fff" stroke-width="2.5" stroke-linejoin="round"/>'
                f'<circle cx="-4" cy="-4" r="1.8" fill="{LINEA}"/><circle cx="4" cy="-4" r="1.8" fill="{LINEA}"/></g>')
    if t == "globo":
        return (f'<path d="M{x:.1f} {y:.1f} q10 -30 -2 -70" stroke="#888" stroke-width="1.5" fill="none"/>'
                f'<ellipse cx="{x - 2:.1f}" cy="{y - 94:.1f}" rx="20" ry="24" fill="{p["color_gorro"]}"/>'
                f'<path d="M{x - 6:.1f} {y - 69:.1f} l4 -2 4 2z" fill="{p["color_gorro"]}"/>'
                f'<ellipse cx="{x - 9:.1f}" cy="{y - 102:.1f}" rx="5" ry="7" fill="#fff" opacity=".5"/>')
    return ""


def persona(p, pose):
    atras, pelo_atras, flequillo = pelo(p)
    bd, bi = pose["bd"], pose["bi"]
    der = brazo(+1, bd, p["color_ropa"], p["piel"])
    mx, my, _, _ = mano(+1, bd)
    obj = objeto(p, mx, my, bd)
    if p["objeto"] in ("carta", "corazon", "estrella", "flor", "lapiz"):
        der += obj + f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="8" fill="{p["piel"]}"/>'
        obj = ""
    izq = brazo(-1, bi, p["color_ropa"], p["piel"])
    return (obj + atras + ropa(p) + izq + der + pelo_atras + cara(p) + flequillo
            + anteojos(p) + gorro(p))


def gatito(p, pose):
    """El gatito: cola levantada, patita que saluda según la pose."""
    naranja = p["color_pelo"]
    claro = tono(naranja, 0.22)
    raya = tono(naranja, -0.14)
    cola = {"saludo": 12, "festejo": -14, "salto": -10, "abrazo": 6}.get(p["pose"], 0)
    pata = min(1.0, max(0.0, (pose["bd"] - 60) / 100))
    px, py = 128 + 22 * pata, 214 - 70 * pata
    pata2 = 1.0 if p["pose"] in ("festejo", "salto") else 0.0
    qx, qy = 72 - 22 * pata2, 214 - 70 * pata2
    collar = p["color_gorro"]
    s = (
        f'<g transform="rotate({cola:.1f} 150 206)">'
        f'<path d="M150 210 q44 -6 34 -50 q-4 -14 -14 -10 q8 22 -4 38 q-10 10 -24 8z" fill="{naranja}"/>'
        f'<path d="M178 168 q6 4 6 10" stroke="{raya}" stroke-width="5" fill="none" stroke-linecap="round"/></g>'
        f'<ellipse cx="100" cy="196" rx="52" ry="38" fill="{naranja}"/>'
        f'<ellipse cx="100" cy="204" rx="30" ry="26" fill="{claro}"/>'
        f'<ellipse cx="{qx:.1f}" cy="{qy + 14:.1f}" rx="15" ry="9" fill="{claro}" transform="rotate({40 * pata2:.1f} {qx:.1f} {qy + 14:.1f})"/>'
        f'<ellipse cx="{px:.1f}" cy="{py + 14:.1f}" rx="15" ry="9" fill="{claro}" transform="rotate({-40 * pata:.1f} {px:.1f} {py + 14:.1f})"/>'
        f'<path d="M42 86 L40 22 L92 56z" fill="{naranja}"/><path d="M50 74 L48 38 L80 58z" fill="#ffb7c5"/>'
        f'<path d="M158 86 L160 22 L108 56z" fill="{naranja}"/><path d="M150 74 L152 38 L120 58z" fill="#ffb7c5"/>'
        f'<ellipse cx="100" cy="108" rx="70" ry="60" fill="{naranja}"/>'
        f'<path d="M86 50 q4 14 0 22 M100 48 v26 M114 50 q-4 14 0 22" stroke="{raya}" stroke-width="6" fill="none" stroke-linecap="round"/>'
        f'<path d="M32 104 h14 M30 118 h14 M154 104 h14 M156 118 h14" stroke="{raya}" stroke-width="6" stroke-linecap="round"/>'
        f'<ellipse cx="100" cy="138" rx="34" ry="22" fill="{claro}"/>'
    )
    if p["mejillas"]:
        s += ('<ellipse cx="62" cy="136" rx="11" ry="6.5" fill="#ff8fab" opacity=".6"/>'
              '<ellipse cx="138" cy="136" rx="11" ry="6.5" fill="#ff8fab" opacity=".6"/>')
    s += (ojos(p["ojos"]) + '<path d="M95 128 h10 l-5 6z" fill="#ff7a9a"/>' + BOCA[p["boca"]] +
          '<path d="M66 132 l-26 -4 M66 140 l-26 4 M134 132 l26 -4 M134 140 l26 4" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".9"/>'
          f'<path d="M62 160 q38 14 76 0" stroke="{collar}" stroke-width="7" fill="none" stroke-linecap="round"/>'
          f'<circle cx="100" cy="170" r="8" fill="{p["color_gorro2"]}" stroke="{tono(p["color_gorro2"], -0.25)}" stroke-width="2"/>')
    s += anteojos(p)
    if p["gorro"] not in ("ninguno", "conejo", "auriculares"):
        s += gorro(p)
    if p["objeto"] != "ninguno":
        s += objeto(p, px, py + 8, 150 if pata > 0.5 else 30)
    return s


def svg_personaje(p, sombra=True):
    """SVG de 240x300 con el personaje parado sobre una sombrita."""
    p = normalizar(p)
    pose = POSE[p["pose"]]
    iris1 = tono(p["color_ojos"], 0.08)
    iris2 = tono(p["color_ojos"], -0.28)
    dibujo = gatito(p, pose) if p["tipo"] == "gatito" else persona(p, pose)
    sx, sy = 1 + pose["sq"], 1 - pose["sq"]
    cuerpo = (f'<g transform="translate({MX} {DY + pose["y"]})">'
              f'<g transform="rotate({pose["rot"]} 100 232)">'
              f'<g transform="translate(100 232) scale({sx:.3f} {sy:.3f}) translate(-100 -232)">{dibujo}</g></g></g>')
    som = ""
    if sombra:
        k = max(0.45, 1 + pose["y"] / 90)
        som = f'<ellipse cx="{100 + MX}" cy="{SUELO + 1}" rx="{48 * k:.1f}" ry="{6 * k:.1f}" fill="#000" opacity="{0.18 * k:.2f}"/>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{FW}" height="{FH}" viewBox="0 0 {FW} {FH}">'
            f'<defs><linearGradient id="iris" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{iris1}"/><stop offset="1" stop-color="{iris2}"/></linearGradient></defs>'
            + som + cuerpo + "</svg>")


# Recorte de la cabeza (para la estampilla), en coordenadas del lienzo
def caja_cabeza(p):
    y = POSE[normalizar(p)["pose"]]["y"]
    return (MX + 10, DY + 12 + y, 180, 180)
