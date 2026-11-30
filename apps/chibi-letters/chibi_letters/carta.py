"""Dibuja la carta completa (fondo, hoja, texto, personaje y stickers) en un QImage."""
import math
import random

from .qt import QtCore, QtGui, QtSvg, QT6
from . import chibi

QColor, QPainter, QFont, QPen, QImage = QtGui.QColor, QtGui.QPainter, QtGui.QFont, QtGui.QPen, QtGui.QImage
QRectF, QPointF, Qt = QtCore.QRectF, QtCore.QPointF, QtCore.Qt

FORMATOS = [("horizontal", "Horizontal (1600×1100)", 1600, 1100),
            ("vertical", "Vertical (1080×1440)", 1080, 1440),
            ("cuadrado", "Cuadrado (1200×1200)", 1200, 1200)]

# fondo, motivo, color del motivo, hoja, renglones, cinta, acento (títulos), texto
PAPELES = {
    "rosa": dict(nombre="Rosa con corazones", fondo=("#ffd6e7", "#ffc2da"), motivo="corazon", c_motivo="#ff8fb8",
                 hoja="#fffafc", renglon="#ffd0e2", cinta="#ff9ec7", acento="#e04f8e", texto="#4a2b3d"),
    "cielo": dict(nombre="Cielo con estrellitas", fondo=("#cfe9ff", "#b4dcff"), motivo="estrella", c_motivo="#ffffff",
                  hoja="#ffffff", renglon="#d6ebff", cinta="#8fd3ff", acento="#2a6fb5", texto="#24324a"),
    "menta": dict(nombre="Menta con lunares", fondo=("#d4f5e9", "#bdeedd"), motivo="punto", c_motivo="#8fe0c4",
                  hoja="#fbfffd", renglon="#cdeee2", cinta="#5fd6c0", acento="#1c8a6a", texto="#21423a"),
    "lavanda": dict(nombre="Lavanda a cuadros", fondo=("#e6dcff", "#d8c9ff"), motivo="cuadros", c_motivo="#cdb8ff",
                    hoja="#fdfbff", renglon="#e5dbff", cinta="#b39bff", acento="#6b3fd4", texto="#33264f"),
    "comodin": dict(nombre="Comodín (rombos)", fondo=("#7b3fe4", "#6a32cc"), motivo="rombo", c_motivo="#f5c542",
                    hoja="#fffaf0", renglon="#f3e3c0", cinta="#f5c542", acento="#7b3fe4", texto="#3b2a3a"),
    "kraft": dict(nombre="Papel madera", fondo=("#d9b98c", "#cfae7f"), motivo="pata", c_motivo="#c49a68",
                  hoja="#fff7e6", renglon="#efdcbc", cinta="#f2a86b", acento="#a0522d", texto="#4a3424"),
    "noche": dict(nombre="Noche de luna", fondo=("#2c2560", "#1d1945"), motivo="estrella", c_motivo="#ffd37a",
                  hoja="#fffaf0", renglon="#ece4ff", cinta="#ffd37a", acento="#4b3a8c", texto="#2c2560"),
    "limon": dict(nombre="Limonada", fondo=("#fff3b0", "#ffe98a"), motivo="flor", c_motivo="#ffffff",
                  hoja="#ffffff", renglon="#fff0b8", cinta="#ffb347", acento="#e07b2a", texto="#4a3a1a"),
}

STICKERS = [("mezcla", "De todo un poco"), ("corazon", "Corazones"), ("estrella", "Estrellas"),
            ("brillo", "Brillitos"), ("pata", "Patitas"), ("ninguno", "Sin stickers")]

SVG_STICKER = {
    "corazon": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
                '<path d="M32 56 C8 40 4 28 8 18 C12 8 26 6 32 18 C38 6 52 8 56 18 C60 28 56 40 32 56Z" fill="#ff6f9f" stroke="#fff" stroke-width="3"/>'
                '<ellipse cx="20" cy="22" rx="5" ry="3.5" fill="#fff" opacity=".8" transform="rotate(-30 20 22)"/></svg>'),
    "estrella": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
                 '<path d="M32 4 l8 18 19 2 -14 13 4 19 -17 -10 -17 10 4 -19 -14 -13 19 -2z" fill="#ffd84a" stroke="#fff" stroke-width="3" stroke-linejoin="round"/>'
                 '<circle cx="26" cy="30" r="2.5" fill="#3b2a3a"/><circle cx="38" cy="30" r="2.5" fill="#3b2a3a"/>'
                 '<path d="M29 36 q3 3 6 0" stroke="#3b2a3a" stroke-width="2" fill="none" stroke-linecap="round"/></svg>'),
    "brillo": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
               '<path d="M32 2 q4 26 30 30 q-26 4 -30 30 q-4 -26 -30 -30 q26 -4 30 -30z" fill="#b8f3ff" stroke="#fff" stroke-width="2"/></svg>'),
    "pata": ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">'
             '<ellipse cx="32" cy="40" rx="15" ry="13" fill="#ffab5c" stroke="#fff" stroke-width="3"/>'
             '<circle cx="14" cy="24" r="7" fill="#ffab5c" stroke="#fff" stroke-width="3"/><circle cx="26" cy="14" r="7" fill="#ffab5c" stroke="#fff" stroke-width="3"/>'
             '<circle cx="40" cy="14" r="7" fill="#ffab5c" stroke="#fff" stroke-width="3"/><circle cx="52" cy="24" r="7" fill="#ffab5c" stroke="#fff" stroke-width="3"/>'
             '<ellipse cx="32" cy="42" rx="8" ry="6" fill="#ffb7c5"/></svg>'),
}

FUENTES_PREFERIDAS = ["Comic Neue", "Comic Relief", "Comic Sans MS", "Fredoka", "Fredoka One", "Baloo 2",
                      "Nunito", "Quicksand", "Varela Round", "Ubuntu", "Noto Sans", "DejaVu Sans"]

CARTA_DEFECTO = {
    "encabezado": "¡Hola, Luna!",
    "mensaje": "Te escribo esta cartita para decirte que sos una persona increíble. "
               "Gracias por estar siempre. ¡Que tengas un día hermoso!",
    "firma": "Con cariño, Nacho",
    "globo": "¡Holi!",
    "papel": "rosa",
    "formato": "horizontal",
    "fuente": "",
    "renglones": True,
    "estampilla": True,
    "stickers": "mezcla",
    "semilla": 7,
    "lado": "derecha",
    "tamano": 100,
}

_svg_cache = {}


def _i(flag):
    """Valor entero de un flag de Qt (PyQt6 usa enums, PyQt5 enteros)."""
    return int(getattr(flag, "value", flag))


def renderer(svg):
    r = _svg_cache.get(svg)
    if r is None:
        if len(_svg_cache) > 64:
            _svg_cache.clear()
        r = QtSvg.QSvgRenderer(QtCore.QByteArray(svg.encode("utf-8")))
        _svg_cache[svg] = r
    return r


def fuente_por_defecto():
    familias = set(QtGui.QFontDatabase.families() if QT6 else QtGui.QFontDatabase().families())
    for f in FUENTES_PREFERIDAS:
        if f in familias:
            return f
    return QtGui.QFontDatabase.systemFont(QtGui.QFontDatabase.SystemFont.GeneralFont).family()


# --------------------------------------------------------------------------
# Motivos del fondo
# --------------------------------------------------------------------------
def _corazon(path, x, y, s):
    path.moveTo(x, y + s * 0.9)
    path.cubicTo(x - s * 1.2, y + s * 0.1, x - s * 0.9, y - s * 0.9, x, y - s * 0.3)
    path.cubicTo(x + s * 0.9, y - s * 0.9, x + s * 1.2, y + s * 0.1, x, y + s * 0.9)


def _estrella(path, x, y, s, puntas=5):
    for i in range(puntas * 2):
        r = s if i % 2 == 0 else s * 0.45
        a = -math.pi / 2 + i * math.pi / puntas
        pt = QPointF(x + r * math.cos(a), y + r * math.sin(a))
        path.moveTo(pt) if i == 0 else path.lineTo(pt)
    path.closeSubpath()


def dibujar_fondo(p, w, h, papel):
    g = QtGui.QLinearGradient(0, 0, w, h)
    g.setColorAt(0, QColor(papel["fondo"][0]))
    g.setColorAt(1, QColor(papel["fondo"][1]))
    p.fillRect(QRectF(0, 0, w, h), g)
    c = QColor(papel["c_motivo"])
    motivo = papel["motivo"]
    paso = max(w, h) / 14
    if motivo == "cuadros":
        c.setAlpha(110)
        p.setPen(QPen(c, paso * 0.22))
        y = 0.0
        while y < h + paso:
            p.drawLine(QPointF(0, y), QPointF(w, y))
            y += paso
        x = 0.0
        while x < w + paso:
            p.drawLine(QPointF(x, 0), QPointF(x, h))
            x += paso
        return
    c.setAlpha(150 if motivo in ("estrella", "rombo") else 120)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(c)
    path = QtGui.QPainterPath()
    fila = 0
    y = paso * 0.5
    while y < h + paso:
        x = paso * (0.5 if fila % 2 == 0 else 1.0)
        while x < w + paso:
            s = paso * 0.18
            if motivo == "corazon":
                _corazon(path, x, y, s)
            elif motivo == "estrella":
                _estrella(path, x, y, s * (1.0 if (int(x / paso) + fila) % 3 else 0.6))
            elif motivo == "punto":
                path.addEllipse(QPointF(x, y), s * 0.8, s * 0.8)
            elif motivo == "rombo":
                path.moveTo(x, y - s * 1.3); path.lineTo(x + s * 0.8, y); path.lineTo(x, y + s * 1.3); path.lineTo(x - s * 0.8, y); path.closeSubpath()
            elif motivo == "pata":
                path.addEllipse(QPointF(x, y + s * 0.3), s * 0.7, s * 0.6)
                for dx, dy in ((-0.8, -0.5), (-0.3, -0.95), (0.3, -0.95), (0.8, -0.5)):
                    path.addEllipse(QPointF(x + dx * s, y + dy * s), s * 0.28, s * 0.28)
            elif motivo == "flor":
                for k in range(5):
                    a = k * 2 * math.pi / 5
                    path.addEllipse(QPointF(x + s * 0.55 * math.cos(a), y + s * 0.55 * math.sin(a)), s * 0.42, s * 0.42)
            x += paso
        y += paso * 0.866
        fila += 1
    p.drawPath(path)


# --------------------------------------------------------------------------
# La carta
# --------------------------------------------------------------------------
def _ajustar_texto(texto, familia, rect, maximo, minimo, negrita=False):
    """Busca el tamaño de letra más grande con el que el texto entra en rect."""
    flags = _i(Qt.TextFlag.TextWordWrap) | _i(Qt.AlignmentFlag.AlignLeft) | _i(Qt.AlignmentFlag.AlignTop)
    tam = maximo
    while True:
        f = QFont(familia)
        f.setPixelSize(int(tam))
        f.setBold(negrita)
        m = QtGui.QFontMetricsF(f)
        caja = m.boundingRect(QRectF(0, 0, rect.width(), 100000), flags, texto)
        if caja.height() <= rect.height() or tam <= minimo:
            return f, flags
        tam *= 0.93


def dibujar_estampilla(p, rect, personaje, papel):
    p.save()
    # bordecito dentado
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor("#ffffff"))
    p.drawRect(rect)
    agujero = QColor(papel["hoja"])
    p.setBrush(agujero)
    r = rect.width() / 22
    n = 9
    for i in range(n + 1):
        t = i / n
        for pt in (QPointF(rect.left() + t * rect.width(), rect.top()), QPointF(rect.left() + t * rect.width(), rect.bottom()),
                   QPointF(rect.left(), rect.top() + t * rect.height()), QPointF(rect.right(), rect.top() + t * rect.height())):
            p.drawEllipse(pt, r, r)
    dentro = rect.adjusted(rect.width() * 0.1, rect.height() * 0.1, -rect.width() * 0.1, -rect.height() * 0.1)
    p.setBrush(QColor(papel["fondo"][0]))
    p.drawRect(dentro)
    if personaje:
        svg = chibi.svg_personaje(dict(personaje, pose="quieto", objeto="ninguno"), sombra=False)
        rd = renderer(svg)
        x, y, w, h = chibi.caja_cabeza(personaje)
        rd.setViewBox(QRectF(x, y - 0, w, h))
        p.setClipRect(dentro)
        rd.render(p, dentro)
        rd.setViewBox(QRectF(0, 0, chibi.FW, chibi.FH))
    else:
        path = QtGui.QPainterPath()
        _corazon(path, dentro.center().x(), dentro.center().y(), dentro.width() * 0.3)
        p.fillPath(path, QColor(papel["acento"]))
    p.restore()


def dibujar_globo(p, texto, punta, ancho, familia, papel, hacia, w, h):
    """Globito de diálogo cuya colita apunta a 'punta' (la cabeza del personaje).
    hacia: 'arriba-izq', 'arriba-der', 'izq' o 'der': dónde queda el globo."""
    f = QFont(familia)
    f.setBold(True)
    f.setPixelSize(int(max(ancho * 0.13, min(w, h) * 0.035)))
    m = QtGui.QFontMetricsF(f)
    tw = min(m.horizontalAdvance(texto), w * 0.45)
    bw, bh = tw + m.height() * 1.1, m.height() * 1.9
    sep = m.height() * 0.9
    if hacia == "izq":
        bx, by = punta.x() - sep - bw, punta.y() - bh * 1.1
    elif hacia == "der":
        bx, by = punta.x() + sep, punta.y() - bh * 1.1
    elif hacia == "arriba-izq":
        bx, by = punta.x() - bw * 0.8, punta.y() - bh - sep
    else:
        bx, by = punta.x() - bw * 0.2, punta.y() - bh - sep
    bx = max(w * 0.01, min(bx, w * 0.99 - bw))
    by = max(h * 0.01, min(by, h * 0.99 - bh))
    caja = QRectF(bx, by, bw, bh)
    path = QtGui.QPainterPath()
    path.addRoundedRect(caja, bh * 0.45, bh * 0.45)
    cola = QtGui.QPainterPath()
    # la colita sale del punto del globo más cercano a la cabeza
    base = QPointF(min(max(punta.x(), caja.left() + bh * 0.6), caja.right() - bh * 0.6),
                   min(max(punta.y(), caja.top() + bh * 0.5), caja.bottom() - bh * 0.3))
    dx, dy = punta.x() - base.x(), punta.y() - base.y()
    largo = math.hypot(dx, dy) or 1
    nx, ny = -dy / largo * bh * 0.16, dx / largo * bh * 0.16
    cola.moveTo(base.x() + nx, base.y() + ny)
    cola.lineTo(punta)
    cola.lineTo(base.x() - nx, base.y() - ny)
    cola.closeSubpath()
    path = path.united(cola)
    p.save()
    p.translate(4, 6)
    p.fillPath(path, QColor(0, 0, 0, 40))
    p.restore()
    p.setPen(QPen(QColor(papel["texto"]), max(3.0, min(w, h) * 0.004)))
    p.setBrush(QColor("#ffffff"))
    p.drawPath(path)
    p.setFont(f)
    p.setPen(QColor(papel["acento"]))
    p.drawText(caja, _i(Qt.AlignmentFlag.AlignCenter), m.elidedText(texto, Qt.TextElideMode.ElideRight, tw + 2))


def dibujar_cinta(p, centro, largo, angulo, color):
    p.save()
    p.translate(centro)
    p.rotate(angulo)
    c = QColor(color)
    c.setAlpha(190)
    alto = largo * 0.32
    path = QtGui.QPainterPath()
    # bordes en zigzag como cinta cortada a mano
    path.moveTo(-largo / 2, -alto / 2)
    path.lineTo(largo / 2, -alto / 2)
    for i in range(1, 5):
        path.lineTo(largo / 2 + (4 if i % 2 else 0), -alto / 2 + alto * i / 4)
    path.lineTo(-largo / 2, alto / 2)
    for i in range(1, 5):
        path.lineTo(-largo / 2 - (4 if i % 2 else 0), alto / 2 - alto * i / 4)
    path.closeSubpath()
    p.fillPath(path, c)
    p.restore()


def dibujar(carta, personaje):
    """Devuelve un QImage con la carta terminada."""
    carta = dict(CARTA_DEFECTO, **(carta or {}))
    w, h = next(((f[2], f[3]) for f in FORMATOS if f[0] == carta["formato"]), (1600, 1100))
    papel = PAPELES.get(carta["papel"], PAPELES["rosa"])
    familia = carta["fuente"] or fuente_por_defecto()
    rng = random.Random(carta["semilla"])

    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    p = QPainter(img)
    p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing | QPainter.RenderHint.SmoothPixmapTransform)
    dibujar_fondo(p, w, h, papel)

    hay_pj = personaje is not None
    izquierda = carta["lado"] == "izquierda"
    vertical = h > w * 1.1
    margen = min(w, h) * 0.07
    escala = max(0.5, min(1.4, carta["tamano"] / 100))

    # zona del personaje
    if hay_pj:
        if vertical:
            pj_h = h * 0.42 * escala
        else:
            pj_h = h * 0.72 * escala
        pj_w = pj_h * chibi.FW / chibi.FH
        tope = w * (0.36 if not vertical else 0.5) * escala
        if pj_w > tope:
            pj_w, pj_h = tope, tope * chibi.FH / chibi.FW
    else:
        pj_w = pj_h = 0

    # la hoja
    if vertical:
        hoja = QRectF(margen, margen, w - 2 * margen, h - 2 * margen - (pj_h * 0.55 if hay_pj else 0))
    else:
        ancho = w - 2 * margen - (pj_w * 0.62 if hay_pj else 0)
        hoja = QRectF(margen + (pj_w * 0.62 if hay_pj and izquierda else 0), margen, ancho, h - 2 * margen)
    giro = rng.uniform(-1.6, 1.6)

    p.save()
    p.translate(hoja.center())
    p.rotate(giro)
    local = QRectF(-hoja.width() / 2, -hoja.height() / 2, hoja.width(), hoja.height())
    radio = min(w, h) * 0.025
    sombra = local.translated(min(w, h) * 0.008, min(w, h) * 0.014)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(0, 0, 0, 45))
    p.drawRoundedRect(sombra, radio, radio)
    p.setBrush(QColor(papel["hoja"]))
    p.drawRoundedRect(local, radio, radio)

    pad = min(w, h) * 0.055
    area = local.adjusted(pad, pad, -pad, -pad)
    if vertical and hay_pj:
        pass
    # estampilla arriba a la derecha
    if carta["estampilla"]:
        lado = min(w, h) * 0.13
        sello = QRectF(area.right() - lado, area.top(), lado, lado * 1.2)
        p.save()
        p.translate(sello.center())
        p.rotate(4)
        dibujar_estampilla(p, QRectF(-lado / 2, -lado * 0.6, lado, lado * 1.2), personaje, papel)
        p.restore()
        ancho_titulo = area.width() - lado * 1.15
    else:
        ancho_titulo = area.width()

    # texto: encabezado, mensaje, firma
    p.setPen(QColor(papel["acento"]))
    alto_tit = min(w, h) * 0.085
    f_tit, flags = _ajustar_texto(carta["encabezado"], familia, QRectF(0, 0, ancho_titulo, alto_tit * 1.3), alto_tit, alto_tit * 0.45, True)
    p.setFont(f_tit)
    rt = QRectF(area.left(), area.top(), ancho_titulo, alto_tit * 1.3)
    p.drawText(rt, flags, carta["encabezado"])
    alto_fila_tit = QtGui.QFontMetricsF(f_tit).boundingRect(rt, flags, carta["encabezado"]).height()

    top_msj = area.top() + max(alto_fila_tit, min(w, h) * 0.04) + pad * 0.5
    if carta["estampilla"]:
        top_msj = max(top_msj, area.top() + min(w, h) * 0.13 * 1.2 + pad * 0.25)
    alto_firma = min(w, h) * 0.06
    zona_msj = QRectF(area.left(), top_msj, area.width(), area.bottom() - top_msj - alto_firma * 1.4)
    # si el personaje pisa la hoja, el texto le deja lugar
    if hay_pj and not vertical:
        invade = pj_w * 0.38
        if izquierda:
            zona_msj.setLeft(zona_msj.left() + invade * 0.5)
        else:
            zona_msj.setRight(zona_msj.right() - invade * 0.5)
    f_msj, flags = _ajustar_texto(carta["mensaje"], familia, zona_msj, min(w, h) * 0.055, min(w, h) * 0.018)
    m = QtGui.QFontMetricsF(f_msj)
    if carta["renglones"]:
        c = QColor(papel["renglon"])
        p.setPen(QPen(c, max(2.0, min(w, h) * 0.0025)))
        y = zona_msj.top() + m.ascent() + m.descent() * 0.9
        while y < local.bottom() - pad * 0.5:
            p.drawLine(QPointF(local.left() + pad * 0.6, y), QPointF(local.right() - pad * 0.6, y))
            y += m.lineSpacing()
        # margen rojo de cuaderno
        mc = QColor(papel["acento"])
        mc.setAlpha(70)
        p.setPen(QPen(mc, max(2.0, min(w, h) * 0.002)))
        x = local.left() + pad * 0.55
        p.drawLine(QPointF(x, local.top() + pad * 0.4), QPointF(x, local.bottom() - pad * 0.4))
    p.setFont(f_msj)
    p.setPen(QColor(papel["texto"]))
    p.drawText(zona_msj, flags, carta["mensaje"])

    f_firma, _ = _ajustar_texto(carta["firma"], familia, QRectF(0, 0, area.width() * 0.6, alto_firma), alto_firma * 0.85, alto_firma * 0.4, True)
    p.setFont(f_firma)
    p.setPen(QColor(papel["acento"]))
    rf = QRectF(area.left(), area.bottom() - alto_firma, area.width(), alto_firma)
    if hay_pj and not izquierda:
        rf.setRight(rf.right() - pj_w * 0.25)
    alinear = Qt.AlignmentFlag.AlignLeft if (hay_pj and not izquierda) else Qt.AlignmentFlag.AlignRight
    p.drawText(rf, _i(alinear) | _i(Qt.AlignmentFlag.AlignVCenter), carta["firma"])

    # cintas en las esquinas de arriba
    cinta = min(w, h) * 0.16
    dibujar_cinta(p, local.topLeft() + QPointF(cinta * 0.25, 0), cinta, -35, papel["cinta"])
    dibujar_cinta(p, local.topRight() + QPointF(-cinta * 0.25, 0), cinta, 35, papel["cinta"])
    p.restore()

    # stickers alrededor
    if carta["stickers"] != "ninguno":
        tipos = list(SVG_STICKER) if carta["stickers"] == "mezcla" else [carta["stickers"]]
        s = min(w, h) * 0.07
        puntos = [(0.03, 0.06), (0.95, 0.04), (0.02, 0.55), (0.04, 0.94), (0.5, 0.97), (0.97, 0.5), (0.5, 0.02)]
        rng.shuffle(puntos)
        for fx, fy in puntos[:5]:
            tam = s * rng.uniform(0.75, 1.25)
            cx, cy = fx * w, fy * h
            p.save()
            p.translate(cx, cy)
            p.rotate(rng.uniform(-25, 25))
            renderer(SVG_STICKER[rng.choice(tipos)]).render(p, QRectF(-tam / 2, -tam / 2, tam, tam))
            p.restore()

    # personaje
    if hay_pj:
        if vertical:
            x = (w - pj_w - margen * 0.4) if not izquierda else margen * 0.4
            y = h - pj_h - margen * 0.15
        else:
            x = (w - pj_w - margen * 0.1) if not izquierda else margen * 0.1
            y = h - pj_h - margen * 0.15
        svg = chibi.svg_personaje(personaje)
        if izquierda:
            # mirando hacia la carta
            p.save()
            p.translate(x + pj_w, y)
            p.scale(-1, 1)
            renderer(svg).render(p, QRectF(0, 0, pj_w, pj_h))
            p.restore()
        else:
            renderer(svg).render(p, QRectF(x, y, pj_w, pj_h))
        if carta["globo"].strip():
            sube = chibi.POSE[chibi.normalizar(personaje)["pose"]]["y"] + chibi.DY
            if vertical:
                # al costado de la cabeza, sobre la hoja
                punta = QPointF(x + pj_w * (0.88 if izquierda else 0.12), y + pj_h * (sube + 90) / chibi.FH)
                hacia = "der" if izquierda else "izq"
            else:
                punta = QPointF(x + pj_w * (0.62 if izquierda else 0.38), y + pj_h * (sube + 6) / chibi.FH)
                hacia = "arriba-izq" if izquierda else "arriba-der"
            dibujar_globo(p, carta["globo"].strip(), punta, pj_w, familia, papel, hacia, w, h)

    p.end()
    return img
