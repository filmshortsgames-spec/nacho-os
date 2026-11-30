/*
    Nacho Kawaii (script de KWin)

    Personajes chibi al abrir y minimizar ventanas y al hacer click.
    Viene apagado: se prende y apaga con `nacho-kawaii on|off`.
    Apagado, KWin ni siquiera carga este archivo (costo cero).

    Ajustes en ~/.config/kwinrc, grupo [Script-nacho-kawaii]
    (los escribe el comando nacho-kawaii):
      Ventanas=true|false    al abrir ventanas
      Minimizar=true|false   al minimizar
      Clicks=true|false      al hacer click (lo avisa nacho-kawaii-clicks)
      Tamano=120             alto del personaje en píxeles
      ProbClic=40            % de clicks en los que salta un personaje
      Pack=mezcla|nacho|propio
      Carpeta=/home/usuario/.local/share/nacho-kawaii
      EnJuegos=false         también sobre ventanas a pantalla completa
*/
import QtQuick
import QtQml.Models
import Qt.labs.folderlistmodel
import org.kde.kwin

Item {
    id: raiz

    readonly property bool conVentanas: leerBool("Ventanas", true)
    readonly property bool conMinimizar: leerBool("Minimizar", true)
    readonly property bool conClicks: leerBool("Clicks", true)
    readonly property bool enJuegos: leerBool("EnJuegos", false)
    readonly property real tam: Math.max(48, Math.min(400, Number(KWin.readConfig("Tamano", 120))))
    readonly property real probClic: Math.max(0, Math.min(100, Number(KWin.readConfig("ProbClic", 40)))) / 100
    readonly property string pack: String(KWin.readConfig("Pack", "mezcla"))
    readonly property string carpeta: String(KWin.readConfig("Carpeta", ""))
    readonly property string base: "/usr/share/nacho-kawaii"

    property real ultimoClic: 0

    function leerBool(clave, porDefecto) {
        const v = KWin.readConfig(clave, porDefecto);
        return v === true || v === "true" || v === 1 || v === "1";
    }

    // ---------- imágenes ----------
    FolderListModel {
        id: personajesNacho
        folder: "file://" + raiz.base + "/sprites"
        nameFilters: ["*.png"]
        showDirs: false
    }
    FolderListModel {
        id: personajesPropios
        folder: raiz.carpeta !== "" ? "file://" + raiz.carpeta : ""
        nameFilters: ["*.svg", "*.png", "*.gif", "*.webp", "*.SVG", "*.PNG", "*.GIF", "*.WEBP"]
        showDirs: false
    }
    FolderListModel {
        id: efectosNacho
        folder: "file://" + raiz.base + "/efectos"
        nameFilters: ["*.svg"]
        showDirs: false
    }

    function urls(modelo) {
        const r = [];
        for (let i = 0; i < modelo.count; i++)
            r.push(modelo.get(i, "fileUrl"));
        return r;
    }

    // { url, sprite }: sprite = hoja de frames de Nacho OS; si no, imagen suelta tuya
    function personajeAlAzar() {
        const nacho = urls(personajesNacho).map(u => ({ url: u, sprite: true }));
        const propios = urls(personajesPropios).map(u => ({ url: u, sprite: false }));
        let lista = [];
        if (pack !== "propio")
            lista = lista.concat(nacho);
        if (pack !== "nacho")
            lista = lista.concat(propios);
        if (lista.length === 0)
            lista = nacho;
        return lista.length ? lista[Math.floor(Math.random() * lista.length)] : null;
    }

    // ---------- ventanitas de animación (se reutilizan) ----------
    Instantiator {
        id: escenas
        model: 4
        delegate: Escena {}
    }

    function escenaLibre() {
        for (let i = 0; i < escenas.count; i++) {
            const e = escenas.objectAt(i);
            if (e && !e.ocupada)
                return e;
        }
        return null; // todas ocupadas: se salta esta animación
    }

    function juegoEnPantalla() {
        const a = Workspace.activeWindow;
        return !enJuegos && a && a.fullScreen;
    }

    function esVentanaDeUsuario(w) {
        if (!w || w.deleted || w.caption === "nacho-kawaii")
            return false;
        if (w.popupWindow || w.specialWindow || w.skipTaskbar)
            return false;
        return w.normalWindow || w.dialog;
    }

    // La pantalla donde está el puntero
    function zonaDelPuntero() {
        const c = Workspace.cursorPos;
        const pantallas = Workspace.screens;
        for (let i = 0; i < pantallas.length; i++) {
            const g = pantallas[i].geometry;
            if (c.x >= g.x && c.x < g.x + g.width && c.y >= g.y && c.y < g.y + g.height)
                return g;
        }
        return Qt.rect(0, 0, Workspace.virtualScreenSize.width, Workspace.virtualScreenSize.height);
    }

    // Todas las animaciones salen al lado del puntero
    function lanzar(tipo, conPersonaje) {
        const e = escenaLibre();
        if (!e)
            return;
        const c = Workspace.cursorPos;
        const quien = conPersonaje ? personajeAlAzar() : null;
        e.lanzar(tipo, c.x, c.y, quien, zonaDelPuntero(), tam, urls(efectosNacho), conPersonaje);
    }

    // ---------- eventos ----------
    function vigilar(w) {
        if (!esVentanaDeUsuario(w))
            return;
        const fn = function () {
            if (!raiz.conMinimizar || !w.minimized || raiz.juegoEnPantalla())
                return;
            raiz.lanzar("minimizar", true);
        };
        w.minimizedChanged.connect(fn);
        vigiladas.push([w, fn]);
    }
    property var vigiladas: []

    Connections {
        target: Workspace
        function onWindowRemoved(w) {
            raiz.vigiladas = raiz.vigiladas.filter(par => par[0] !== w);
        }
    }

    Connections {
        target: Workspace
        function onWindowAdded(w) {
            raiz.vigilar(w);
            if (!raiz.conVentanas || !raiz.esVentanaDeUsuario(w) || w.fullScreen || raiz.juegoEnPantalla())
                return;
            raiz.lanzar("abrir", true);
        }
    }

    // nacho-kawaii-clicks "toca" este atajo (sin teclas asignadas) en cada click
    ShortcutHandler {
        name: "NachoKawaiiClic"
        text: "Nacho Kawaii: animación de click"
        onActivated: {
            if (!raiz.conClicks || raiz.juegoEnPantalla())
                return;
            const ahora = Date.now();
            if (ahora - raiz.ultimoClic < 120)
                return;
            raiz.ultimoClic = ahora;
            // En parte de los clicks salta un personaje chiquito junto al puntero
            raiz.lanzar("clic", Math.random() < raiz.probClic);
        }
    }

    // Al apagar (nacho-kawaii off) se sueltan todas las conexiones
    Component.onDestruction: {
        for (const par of vigiladas) {
            try { par[0].minimizedChanged.disconnect(par[1]); } catch (e) {}
        }
        vigiladas = [];
    }

    Component.onCompleted: {
        const ws = Workspace.stackingOrder;
        for (let i = 0; i < ws.length; i++)
            vigilar(ws[i]);
    }
}
