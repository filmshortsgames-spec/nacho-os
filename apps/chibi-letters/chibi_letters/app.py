"""Ventana principal de Chibi Letters Generator."""
import argparse
import json
import os
import random
import re
import sys

from .qt import QtCore, QtGui, QtWidgets, QAction, QT6
from . import chibi, carta, __version__

Qt = QtCore.Qt
APP_ID = "io.github.filmshortsgames_spec.ChibiLetters"


def _exec(obj):
    return obj.exec() if hasattr(obj, "exec") else obj.exec_()


# --------------------------------------------------------------------------
# Datos guardados
# --------------------------------------------------------------------------
def dir_datos():
    base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return os.path.join(base, "chibi-letters")


def dir_config():
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "chibi-letters")


def leer_json(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return defecto


def escribir_json(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(datos, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, ruta)


def archivo_personaje(nombre):
    limpio = re.sub(r"[^\w-]+", "-", nombre.lower()).strip("-") or "personaje"
    return os.path.join(dir_datos(), "personajes", limpio + ".chibi")


def mis_personajes():
    carpeta = os.path.join(dir_datos(), "personajes")
    res = []
    try:
        nombres = sorted(os.listdir(carpeta))
    except OSError:
        return res
    for n in nombres:
        if n.endswith(".chibi"):
            d = leer_json(os.path.join(carpeta, n), None)
            if isinstance(d, dict):
                res.append(chibi.normalizar(d))
    return res


def imagen_personaje(p, alto=120):
    """QPixmap chico del personaje para listas y botones."""
    r = carta.renderer(chibi.svg_personaje(p))
    ancho = int(alto * chibi.FW / chibi.FH)
    img = QtGui.QImage(ancho, alto, QtGui.QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    pt = QtGui.QPainter(img)
    pt.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
    r.render(pt, QtCore.QRectF(0, 0, ancho, alto))
    pt.end()
    return QtGui.QPixmap.fromImage(img)


# --------------------------------------------------------------------------
# Widgets
# --------------------------------------------------------------------------
class BotonColor(QtWidgets.QToolButton):
    """Muestra un color; al tocarlo ofrece una paleta y 'Otro color…'."""
    cambiado = QtCore.pyqtSignal(str)

    def __init__(self, paleta, parent=None):
        super().__init__(parent)
        self._color = "#000000"
        self.setPopupMode(QtWidgets.QToolButton.ToolButtonPopupMode.InstantPopup)
        self.setMinimumWidth(64)
        menu = QtWidgets.QMenu(self)
        grilla = QtWidgets.QWidget(menu)
        lay = QtWidgets.QGridLayout(grilla)
        lay.setSpacing(4)
        for i, c in enumerate(paleta):
            b = QtWidgets.QToolButton(grilla)
            b.setFixedSize(26, 26)
            b.setStyleSheet(f"QToolButton{{background:{c};border:1px solid rgba(0,0,0,60);border-radius:13px}}"
                            "QToolButton:hover{border:2px solid palette(highlight)}")
            b.setToolTip(c)
            b.clicked.connect(lambda _=False, c=c: (menu.close(), self.poner(c, True)))
            lay.addWidget(b, i // 6, i % 6)
        accion = QtWidgets.QWidgetAction(menu)
        accion.setDefaultWidget(grilla)
        menu.addAction(accion)
        menu.addSeparator()
        menu.addAction(QtGui.QIcon.fromTheme("color-picker"), "Otro color…", self._elegir)
        self.setMenu(menu)

    def _elegir(self):
        c = QtWidgets.QColorDialog.getColor(QtGui.QColor(self._color), self, "Elegí un color")
        if c.isValid():
            self.poner(c.name(), True)

    def poner(self, c, avisar=False):
        self._color = c
        pm = QtGui.QPixmap(36, 18)
        pm.fill(Qt.GlobalColor.transparent)
        pt = QtGui.QPainter(pm)
        pt.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        pt.setPen(QtGui.QColor(0, 0, 0, 80))
        pt.setBrush(QtGui.QColor(c))
        pt.drawRoundedRect(QtCore.QRectF(0.5, 0.5, 35, 17), 8, 8)
        pt.end()
        self.setIcon(QtGui.QIcon(pm))
        self.setIconSize(pm.size())
        if avisar:
            self.cambiado.emit(c)

    def color(self):
        return self._color


class VistaPrevia(QtWidgets.QLabel):
    def __init__(self):
        super().__init__()
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumSize(320, 240)
        self.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Expanding)
        self._img = None

    def poner(self, img):
        self._img = img
        self._escalar()

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self._escalar()

    def _escalar(self):
        if self._img is None:
            return
        dpr = self.devicePixelRatioF()
        tam = self.size() * dpr
        pm = QtGui.QPixmap.fromImage(self._img.scaled(tam, Qt.AspectRatioMode.KeepAspectRatio,
                                                      Qt.TransformationMode.SmoothTransformation))
        pm.setDevicePixelRatio(dpr)
        self.setPixmap(pm)


def combo(opciones):
    c = QtWidgets.QComboBox()
    c.setSizeAdjustPolicy(QtWidgets.QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
    c.setMinimumContentsLength(8)
    for clave, texto in opciones:
        c.addItem(texto, clave)
    return c


# --------------------------------------------------------------------------
# Ventana
# --------------------------------------------------------------------------
class Ventana(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Chibi Letters Generator")
        self.setWindowIcon(QtGui.QIcon.fromTheme("chibi-letters", QtGui.QIcon(icono_local())))
        self._cargando = False
        self._ruta_estado = os.path.join(dir_config(), "estado.json")
        estado = leer_json(self._ruta_estado, {})
        self.carta = dict(carta.CARTA_DEFECTO, **{k: v for k, v in estado.get("carta", {}).items() if k in carta.CARTA_DEFECTO})
        self.personaje = chibi.normalizar(estado.get("personaje") or chibi.PREDEFINIDOS[0])
        self.con_personaje = estado.get("con_personaje", True)
        self.imagen = None

        self.timer = QtCore.QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.setInterval(90)
        self.timer.timeout.connect(self.redibujar)

        self.vista = VistaPrevia()
        tabs = QtWidgets.QTabWidget()
        tabs.addTab(self._tab_carta(), QtGui.QIcon.fromTheme("mail-message-new"), "Carta")
        tabs.addTab(self._tab_personaje(), QtGui.QIcon.fromTheme("user-identity"), "Personaje")
        tabs.setMinimumWidth(470)

        div = QtWidgets.QSplitter()
        div.addWidget(tabs)
        div.addWidget(self.vista)
        div.setStretchFactor(1, 1)
        div.setSizes([490, 790])
        self.setCentralWidget(div)
        self._barra()
        self.resize(1320, 800)
        self.cargar_en_formularios()
        self.redibujar()

    # ---------------- barra de herramientas ----------------
    def _barra(self):
        tb = self.addToolBar("Principal")
        tb.setObjectName("principal")
        tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        tb.setMovable(False)

        def acc(icono, texto, atajo, fn):
            a = QAction(QtGui.QIcon.fromTheme(icono), texto, self)
            if atajo:
                a.setShortcut(QtGui.QKeySequence(atajo))
            a.triggered.connect(fn)
            tb.addAction(a)
            return a

        acc("document-save-as", "Guardar imagen…", "Ctrl+S", self.guardar_imagen)
        acc("edit-copy", "Copiar imagen", "Ctrl+Shift+C", self.copiar_imagen)
        tb.addSeparator()
        acc("roll", "Mezclar stickers", "Ctrl+M", self.mezclar)
        acc("games-highscores", "Personaje al azar", "Ctrl+R", self.personaje_al_azar)
        vacio = QtWidgets.QWidget()
        vacio.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Preferred)
        tb.addWidget(vacio)
        acc("help-about", "Acerca de", None, self.acerca)
        QtGui.QShortcut(QtGui.QKeySequence("Ctrl+Q"), self, self.close) if QT6 else \
            QtWidgets.QShortcut(QtGui.QKeySequence("Ctrl+Q"), self, self.close)

    # ---------------- pestaña Carta ----------------
    def _tab_carta(self):
        w = QtWidgets.QWidget()
        f = QtWidgets.QFormLayout(w)
        self.e_encabezado = QtWidgets.QLineEdit()
        self.e_encabezado.setPlaceholderText("¡Hola, …!")
        self.e_mensaje = QtWidgets.QPlainTextEdit()
        self.e_mensaje.setPlaceholderText("Escribí tu mensaje acá")
        self.e_mensaje.setMinimumHeight(130)
        self.e_firma = QtWidgets.QLineEdit()
        self.e_globo = QtWidgets.QLineEdit()
        self.e_globo.setPlaceholderText("Vacío = sin globito")
        self.e_papel = combo([(k, v["nombre"]) for k, v in carta.PAPELES.items()])
        self.e_formato = combo([(f_[0], f_[1]) for f_ in carta.FORMATOS])
        self.e_fuente = QtWidgets.QFontComboBox()
        self.e_fuente.setSizeAdjustPolicy(QtWidgets.QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.e_fuente.setMinimumContentsLength(10)
        self.e_stickers = combo(carta.STICKERS)
        self.e_renglones = QtWidgets.QCheckBox("Hoja con renglones")
        self.e_estampilla = QtWidgets.QCheckBox("Estampilla con la cara del personaje")
        self.e_con_pj = QtWidgets.QCheckBox("Mostrar personaje")
        self.e_lado = combo([("derecha", "A la derecha"), ("izquierda", "A la izquierda")])
        self.e_tamano = QtWidgets.QSlider(Qt.Orientation.Horizontal)
        self.e_tamano.setRange(60, 130)

        f.addRow("Encabezado", self.e_encabezado)
        f.addRow("Mensaje", self.e_mensaje)
        f.addRow("Firma", self.e_firma)
        f.addRow(self._titulo("Diseño"))
        f.addRow("Papel", self.e_papel)
        f.addRow("Formato", self.e_formato)
        f.addRow("Letra", self.e_fuente)
        f.addRow("Stickers", self.e_stickers)
        f.addRow("", self.e_renglones)
        f.addRow("", self.e_estampilla)
        f.addRow(self._titulo("Personaje"))
        f.addRow("", self.e_con_pj)
        f.addRow("Dice", self.e_globo)
        f.addRow("Ubicación", self.e_lado)
        f.addRow("Tamaño", self.e_tamano)

        for e in (self.e_encabezado, self.e_firma, self.e_globo):
            e.textChanged.connect(self.desde_formularios)
        self.e_mensaje.textChanged.connect(self.desde_formularios)
        for e in (self.e_papel, self.e_formato, self.e_stickers, self.e_lado):
            e.currentIndexChanged.connect(self.desde_formularios)
        self.e_fuente.currentFontChanged.connect(self.desde_formularios)
        for e in (self.e_renglones, self.e_estampilla, self.e_con_pj):
            e.toggled.connect(self.desde_formularios)
        self.e_tamano.valueChanged.connect(self.desde_formularios)
        return self._con_scroll(w)

    def _titulo(self, texto):
        l = QtWidgets.QLabel(texto)
        fnt = l.font()
        fnt.setBold(True)
        l.setFont(fnt)
        l.setContentsMargins(0, 10, 0, 0)
        return l

    def _con_scroll(self, w):
        s = QtWidgets.QScrollArea()
        s.setWidgetResizable(True)
        s.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        s.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        s.setWidget(w)
        return s

    # ---------------- pestaña Personaje ----------------
    def _tab_personaje(self):
        w = QtWidgets.QWidget()
        v = QtWidgets.QVBoxLayout(w)
        self.lista = QtWidgets.QListWidget()
        self.lista.setViewMode(QtWidgets.QListView.ViewMode.IconMode)
        self.lista.setIconSize(QtCore.QSize(64, 80))
        self.lista.setGridSize(QtCore.QSize(92, 112))
        self.lista.setMovement(QtWidgets.QListView.Movement.Static)
        self.lista.setResizeMode(QtWidgets.QListView.ResizeMode.Adjust)
        self.lista.setFixedHeight(240)
        self.lista.setWordWrap(True)
        self.lista.itemClicked.connect(self.elegir_de_lista)
        ayuda = QtWidgets.QLabel("Tocá un personaje para usarlo y cambiarle lo que quieras:")
        ayuda.setWordWrap(True)
        v.addWidget(ayuda)
        v.addWidget(self.lista)

        botones = QtWidgets.QHBoxLayout()
        b_guardar = QtWidgets.QPushButton(QtGui.QIcon.fromTheme("document-save"), "Guardar en mis personajes")
        b_guardar.clicked.connect(self.guardar_personaje)
        self.b_borrar = QtWidgets.QPushButton(QtGui.QIcon.fromTheme("edit-delete"), "Borrar")
        self.b_borrar.clicked.connect(self.borrar_personaje)
        mas = QtWidgets.QToolButton()
        mas.setIcon(QtGui.QIcon.fromTheme("application-menu", QtGui.QIcon.fromTheme("open-menu")))
        mas.setText("Más")
        mas.setPopupMode(QtWidgets.QToolButton.ToolButtonPopupMode.InstantPopup)
        menu = QtWidgets.QMenu(mas)
        menu.addAction(QtGui.QIcon.fromTheme("document-import"), "Importar personaje…", self.importar_personaje)
        menu.addAction(QtGui.QIcon.fromTheme("document-export"), "Exportar personaje…", self.exportar_personaje)
        menu.addAction(QtGui.QIcon.fromTheme("image-x-generic"), "Guardar personaje como PNG…", self.png_personaje)
        mas.setMenu(menu)
        botones.addWidget(b_guardar)
        botones.addWidget(self.b_borrar)
        botones.addStretch()
        botones.addWidget(mas)
        v.addLayout(botones)

        editor = QtWidgets.QWidget()
        h = QtWidgets.QHBoxLayout(editor)
        h.setContentsMargins(0, 0, 0, 0)
        self.retrato = QtWidgets.QLabel()
        self.retrato.setFixedSize(130, 165)
        self.retrato.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        f = QtWidgets.QFormLayout()
        self.filas = {}

        def fila(clave, etiqueta, widget):
            lab = QtWidgets.QLabel(etiqueta)
            f.addRow(lab, widget)
            self.filas[clave] = (lab, widget)
            return widget

        self.p_nombre = fila("nombre", "Nombre", QtWidgets.QLineEdit())
        self.p_tipo = fila("tipo", "Tipo", combo(chibi.TIPOS))
        self.p_piel = fila("piel", "Piel", BotonColor(chibi.PIELES))
        self.p_peinado = fila("peinado", "Peinado", combo(chibi.PEINADOS))
        self.p_color_pelo = fila("color_pelo", "Color de pelo", BotonColor(chibi.PALETA))
        self.p_ojos = fila("ojos", "Ojos", combo(chibi.OJOS))
        self.p_color_ojos = fila("color_ojos", "Color de ojos", BotonColor(chibi.PALETA))
        self.p_boca = fila("boca", "Boca", combo(chibi.BOCAS))
        self.p_mejillas = fila("mejillas", "", QtWidgets.QCheckBox("Cachetes rosados"))
        self.p_anteojos = fila("anteojos", "Anteojos", combo(chibi.ANTEOJOS))
        self.p_gorro = fila("gorro", "En la cabeza", combo(chibi.GORROS))
        colores_g = QtWidgets.QWidget()
        hg = QtWidgets.QHBoxLayout(colores_g)
        hg.setContentsMargins(0, 0, 0, 0)
        self.p_color_gorro = BotonColor(chibi.PALETA)
        self.p_color_gorro2 = BotonColor(chibi.PALETA)
        hg.addWidget(self.p_color_gorro)
        hg.addWidget(self.p_color_gorro2)
        hg.addStretch()
        fila("colores_gorro", "Sus colores", colores_g)
        self.p_ropa = fila("ropa", "Ropa", combo(chibi.ROPAS))
        colores_r = QtWidgets.QWidget()
        hr = QtWidgets.QHBoxLayout(colores_r)
        hr.setContentsMargins(0, 0, 0, 0)
        self.p_color_ropa = BotonColor(chibi.PALETA)
        self.p_color_ropa2 = BotonColor(chibi.PALETA)
        hr.addWidget(self.p_color_ropa)
        hr.addWidget(self.p_color_ropa2)
        hr.addStretch()
        fila("colores_ropa", "Colores de ropa", colores_r)
        self.p_objeto = fila("objeto", "En la mano", combo(chibi.OBJETOS))
        self.p_pose = fila("pose", "Pose", combo(chibi.POSES))
        b_azar = QtWidgets.QPushButton(QtGui.QIcon.fromTheme("roll"), "Sorprendeme")
        b_azar.clicked.connect(self.personaje_al_azar)
        f.addRow("", b_azar)

        h.addWidget(self.retrato, 0, Qt.AlignmentFlag.AlignTop)
        h.addLayout(f, 1)
        v.addWidget(editor)
        v.addStretch()

        self.p_nombre.textChanged.connect(self.desde_editor)
        for c in (self.p_tipo, self.p_peinado, self.p_ojos, self.p_boca, self.p_anteojos,
                  self.p_gorro, self.p_ropa, self.p_objeto, self.p_pose):
            c.currentIndexChanged.connect(self.desde_editor)
        for b in (self.p_piel, self.p_color_pelo, self.p_color_ojos, self.p_color_gorro,
                  self.p_color_gorro2, self.p_color_ropa, self.p_color_ropa2):
            b.cambiado.connect(self.desde_editor)
        self.p_mejillas.toggled.connect(self.desde_editor)
        self.llenar_lista()
        return self._con_scroll(w)

    # ---------------- sincronizar formularios ----------------
    @staticmethod
    def _poner_combo(c, clave):
        i = c.findData(clave)
        c.setCurrentIndex(max(0, i))

    def cargar_en_formularios(self):
        self._cargando = True
        c = self.carta
        self.e_encabezado.setText(c["encabezado"])
        self.e_mensaje.setPlainText(c["mensaje"])
        self.e_firma.setText(c["firma"])
        self.e_globo.setText(c["globo"])
        self._poner_combo(self.e_papel, c["papel"])
        self._poner_combo(self.e_formato, c["formato"])
        self._poner_combo(self.e_stickers, c["stickers"])
        self._poner_combo(self.e_lado, c["lado"])
        self.e_fuente.setCurrentFont(QtGui.QFont(c["fuente"] or carta.fuente_por_defecto()))
        self.e_renglones.setChecked(c["renglones"])
        self.e_estampilla.setChecked(c["estampilla"])
        self.e_con_pj.setChecked(self.con_personaje)
        self.e_tamano.setValue(int(c["tamano"]))
        self._cargando = False
        self.cargar_personaje_en_editor()

    def cargar_personaje_en_editor(self):
        self._cargando = True
        p = self.personaje
        self.p_nombre.setText(p["nombre"])
        for clave in ("tipo", "peinado", "ojos", "boca", "anteojos", "gorro", "ropa", "objeto", "pose"):
            self._poner_combo(getattr(self, "p_" + clave), p[clave])
        for clave in ("piel", "color_pelo", "color_ojos", "color_gorro", "color_gorro2", "color_ropa", "color_ropa2"):
            getattr(self, "p_" + clave).poner(p[clave])
        self.p_mejillas.setChecked(p["mejillas"])
        self._cargando = False
        self._ajustar_editor()

    def _ajustar_editor(self):
        gato = self.personaje["tipo"] == "gatito"
        for clave in ("piel", "peinado", "colores_ropa", "ropa"):
            lab, wid = self.filas[clave]
            lab.setVisible(not gato)
            wid.setVisible(not gato)
        self.filas["color_pelo"][0].setText("Color del pelaje" if gato else "Color de pelo")
        self.filas["colores_gorro"][0].setText("Collar y gorro" if gato else "Sus colores")
        self.retrato.setPixmap(imagen_personaje(self.personaje, 165))
        self.b_borrar.setEnabled(os.path.exists(archivo_personaje(self.personaje["nombre"])))

    def desde_formularios(self, *_):
        if self._cargando:
            return
        self.carta.update(
            encabezado=self.e_encabezado.text(), mensaje=self.e_mensaje.toPlainText(),
            firma=self.e_firma.text(), globo=self.e_globo.text(),
            papel=self.e_papel.currentData(), formato=self.e_formato.currentData(),
            stickers=self.e_stickers.currentData(), lado=self.e_lado.currentData(),
            fuente=self.e_fuente.currentFont().family(), renglones=self.e_renglones.isChecked(),
            estampilla=self.e_estampilla.isChecked(), tamano=self.e_tamano.value())
        self.con_personaje = self.e_con_pj.isChecked()
        self.timer.start()

    def desde_editor(self, *_):
        if self._cargando:
            return
        p = dict(self.personaje)
        p["nombre"] = self.p_nombre.text().strip() or "Sin nombre"
        for clave in ("tipo", "peinado", "ojos", "boca", "anteojos", "gorro", "ropa", "objeto", "pose"):
            p[clave] = getattr(self, "p_" + clave).currentData()
        for clave in ("piel", "color_pelo", "color_ojos", "color_gorro", "color_gorro2", "color_ropa", "color_ropa2"):
            p[clave] = getattr(self, "p_" + clave).color()
        p["mejillas"] = self.p_mejillas.isChecked()
        self.personaje = chibi.normalizar(p)
        if not self.con_personaje:
            self.e_con_pj.setChecked(True)
        self._ajustar_editor()
        self.timer.start()

    # ---------------- lista de personajes ----------------
    def llenar_lista(self):
        self.lista.clear()
        for p in chibi.PREDEFINIDOS:
            it = QtWidgets.QListWidgetItem(QtGui.QIcon(imagen_personaje(p, 80)), p["nombre"])
            it.setData(Qt.ItemDataRole.UserRole, p)
            it.setToolTip("Viene con el programa")
            self.lista.addItem(it)
        for p in mis_personajes():
            it = QtWidgets.QListWidgetItem(QtGui.QIcon(imagen_personaje(p, 80)), "★ " + p["nombre"])
            it.setData(Qt.ItemDataRole.UserRole, p)
            it.setToolTip("Uno de tus personajes")
            self.lista.addItem(it)

    def elegir_de_lista(self, it):
        self.personaje = chibi.normalizar(it.data(Qt.ItemDataRole.UserRole))
        self.e_con_pj.setChecked(True)
        self.cargar_personaje_en_editor()
        self.timer.start()

    def guardar_personaje(self):
        p = dict(self.personaje)
        if p["nombre"] in [x["nombre"] for x in chibi.PREDEFINIDOS]:
            nombre, ok = QtWidgets.QInputDialog.getText(
                self, "Guardar personaje", "Ese nombre es de un personaje que viene con el programa.\nElegí otro nombre:",
                text=p["nombre"] + " (mío)")
            if not ok or not nombre.strip():
                return
            p["nombre"] = nombre.strip()[:40]
            self.personaje = chibi.normalizar(p)
            self.cargar_personaje_en_editor()
        escribir_json(archivo_personaje(p["nombre"]), p)
        self.llenar_lista()
        self._ajustar_editor()
        self.statusBar().showMessage(f"«{p['nombre']}» quedó guardado en tus personajes.", 4000)

    def borrar_personaje(self):
        ruta = archivo_personaje(self.personaje["nombre"])
        if not os.path.exists(ruta):
            return
        r = QtWidgets.QMessageBox.question(self, "Borrar personaje", f"¿Borrar a «{self.personaje['nombre']}» de tus personajes?")
        if r == QtWidgets.QMessageBox.StandardButton.Yes:
            os.remove(ruta)
            self.llenar_lista()
            self._ajustar_editor()

    def importar_personaje(self):
        ruta, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Importar personaje", os.path.expanduser("~"),
                                                        "Personajes chibi (*.chibi *.json)")
        if not ruta:
            return
        d = leer_json(ruta, None)
        if not isinstance(d, dict):
            QtWidgets.QMessageBox.warning(self, "Importar personaje", "Ese archivo no es un personaje de Chibi Letters.")
            return
        self.personaje = chibi.normalizar(d)
        self.cargar_personaje_en_editor()
        self.guardar_personaje()
        self.timer.start()

    def exportar_personaje(self):
        sugerido = os.path.join(os.path.expanduser("~"), os.path.basename(archivo_personaje(self.personaje["nombre"])))
        ruta, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Exportar personaje", sugerido, "Personajes chibi (*.chibi)")
        if ruta:
            if not ruta.endswith(".chibi"):
                ruta += ".chibi"
            escribir_json(ruta, self.personaje)

    def png_personaje(self):
        sugerido = os.path.join(carpeta_imagenes(), self.personaje["nombre"] + ".png")
        ruta, _ = QtWidgets.QFileDialog.getSaveFileName(self, "Guardar personaje como PNG", sugerido, "Imagen PNG (*.png)")
        if ruta:
            imagen_personaje(self.personaje, 900).save(ruta if ruta.lower().endswith(".png") else ruta + ".png")

    def personaje_al_azar(self):
        self.personaje = chibi.normalizar(chibi.al_azar())
        self.e_con_pj.setChecked(True)
        self.cargar_personaje_en_editor()
        self.timer.start()

    def mezclar(self):
        self.carta["semilla"] = random.randint(1, 10 ** 6)
        self.timer.start()

    # ---------------- imagen ----------------
    def redibujar(self):
        self.imagen = carta.dibujar(self.carta, self.personaje if self.con_personaje else None)
        self.vista.poner(self.imagen)

    def guardar_imagen(self):
        nombre = re.sub(r"[^\w -]+", "", self.carta["encabezado"]).strip() or "carta"
        sugerido = os.path.join(carpeta_imagenes(), f"Carta - {nombre}.png")
        ruta, filtro = QtWidgets.QFileDialog.getSaveFileName(self, "Guardar la carta", sugerido,
                                                             "Imagen PNG (*.png);;Imagen JPEG (*.jpg)")
        if not ruta:
            return
        if not os.path.splitext(ruta)[1]:
            ruta += ".jpg" if "jpg" in filtro else ".png"
        img = self.imagen
        if ruta.lower().endswith((".jpg", ".jpeg")):
            img = img.convertToFormat(QtGui.QImage.Format.Format_RGB32)
        if img.save(ruta, quality=95):
            self.statusBar().showMessage(f"Guardada en {ruta}", 6000)
        else:
            QtWidgets.QMessageBox.warning(self, "No se pudo guardar", f"No pude escribir {ruta}.")

    def copiar_imagen(self):
        QtWidgets.QApplication.clipboard().setImage(self.imagen)
        self.statusBar().showMessage("Carta copiada: pegala en el chat o la app que quieras.", 4000)

    def acerca(self):
        QtWidgets.QMessageBox.about(
            self, "Acerca de Chibi Letters Generator",
            f"<h3>Chibi Letters Generator {__version__}</h3>"
            "<p>Cartitas estilo cartoon con personajes chibi.</p>"
            "<p>Hecho para Nacho OS. Los personajes y dibujos son originales.</p>"
            "<p>Licencia GPL-3.0 o posterior.</p>")

    def closeEvent(self, ev):
        try:
            escribir_json(self._ruta_estado, {"carta": self.carta, "personaje": self.personaje,
                                              "con_personaje": self.con_personaje})
        except OSError:
            pass
        super().closeEvent(ev)


def carpeta_imagenes():
    ruta = QtCore.QStandardPaths.writableLocation(QtCore.QStandardPaths.StandardLocation.PicturesLocation)
    return ruta if ruta and os.path.isdir(ruta) else os.path.expanduser("~")


def icono_local():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "chibi-letters.svg")


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    ap = argparse.ArgumentParser(prog="chibi-letters", description="Cartitas estilo cartoon con personajes chibi.")
    ap.add_argument("--version", action="version", version=__version__)
    ap.add_argument("--exportar", metavar="ARCHIVO.png", help="guarda la última carta en una imagen, sin abrir la ventana")
    ap.add_argument("--personaje", metavar="NOMBRE", help="con --exportar: usar este personaje")
    args, resto = ap.parse_known_args(argv[1:])

    if args.exportar:
        if not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"):
            os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        app = QtGui.QGuiApplication([argv[0]] + resto)
        estado = leer_json(os.path.join(dir_config(), "estado.json"), {})
        pj = chibi.normalizar(estado.get("personaje") or chibi.PREDEFINIDOS[0])
        if args.personaje:
            todos = chibi.PREDEFINIDOS + mis_personajes()
            pj = next((p for p in todos if p["nombre"].lower() == args.personaje.lower()), None)
            if pj is None:
                sys.exit(f"No encuentro el personaje «{args.personaje}». Hay: " + ", ".join(p["nombre"] for p in todos))
        img = carta.dibujar(estado.get("carta"), pj if estado.get("con_personaje", True) or args.personaje else None)
        if not img.save(args.exportar):
            sys.exit(f"No pude guardar {args.exportar}")
        return 0

    app = QtWidgets.QApplication([argv[0]] + resto)
    app.setApplicationName("chibi-letters")
    app.setApplicationDisplayName("Chibi Letters Generator")
    app.setApplicationVersion(__version__)
    app.setOrganizationDomain("filmshortsgames-spec.github.io")
    if hasattr(app, "setDesktopFileName"):
        app.setDesktopFileName(APP_ID)
    v = Ventana()
    v.show()
    return _exec(app)
