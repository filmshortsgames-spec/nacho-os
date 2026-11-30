/*
    Nacho Kawaii: una ventanita transparente que KWin dibuja encima de todo,
    al lado del puntero. No recibe clicks (outputOnly) ni foco, y sólo existe
    mientras dura la animación: al terminar se oculta y KWin deja de componerla.

    Los personajes de Nacho OS son hojas de sprites (8 frames x 3 filas):
      fila 0 "hola", fila 1 "chau", fila 2 "salto".
    La hoja se sube una sola vez a la GPU y cada frame es sólo un recorte.
    Toda la animación sale de un único número, p (0 → 1).
*/
import QtQuick
import QtQuick.Window

Window {
    id: escena

    // Para KWin: los clicks atraviesan esta ventana (InternalWindow::hitTest).
    property bool outputOnly: true

    property bool ocupada: false
    property string tipo: "abrir"          // abrir | minimizar | clic
    property var personaje: null           // { url, sprite }
    property bool conPersonaje: true
    property real tam: 120                 // alto del personaje en píxeles
    property real p: 0
    property real duracion: 1000
    readonly property real t: p * duracion // milisegundos transcurridos
    property real semilla: 0
    property var efectos: []
    property bool espejo: false            // mira hacia la izquierda
    property real anclaX: 0                // dónde está el puntero dentro de la ventana
    property real anclaY: 0

    // hojas de sprites de Nacho OS
    readonly property int frameW: 240
    readonly property int frameH: 300
    readonly property int frames: 8
    readonly property int fps: 12

    title: "nacho-kawaii"
    flags: Qt.BypassWindowManagerHint | Qt.FramelessWindowHint | Qt.WindowTransparentForInput
           | Qt.WindowDoesNotAcceptFocus | Qt.WindowStaysOnTopHint
    color: "transparent"
    visible: false

    function lim(v) { return Math.max(0, Math.min(1, v)); }
    function tramo(desde, hasta) { return lim((t - desde) / (hasta - desde)); }
    function outBack(x) { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); }
    function outCubic(x) { return 1 - Math.pow(1 - x, 3); }

    /* cx, cy: posición del puntero (global). zona: pantalla donde está. */
    function lanzar(nuevoTipo, cx, cy, quien, zona, tamano, efectosUrls, mostrarPersonaje) {
        tipo = nuevoTipo;
        personaje = quien;
        efectos = efectosUrls;
        conPersonaje = mostrarPersonaje && quien !== null;
        semilla = Math.random() * Math.PI * 2;
        tam = tipo === "clic" ? tamano * 0.6 : tamano;
        duracion = tipo === "abrir" ? 1400 : (tipo === "minimizar" ? 1250 : (conPersonaje ? 900 : 650));

        // La ventana cubre el personaje + espacio para las partículas.
        const w = Math.round(tam * 2.3), h = Math.round(tam * 2.1);
        width = w; height = h;
        // El personaje se para abajo a la derecha del puntero, sin taparlo.
        // Si no entra en la pantalla, pasa al otro lado.
        const sep = 18;
        espejo = cx + sep + tam * 0.9 > zona.x + zona.width;
        const abajo = cy + tam * 0.75 < zona.y + zona.height;
        const pieX = espejo ? cx - sep - tam * 0.4 : cx + sep + tam * 0.4;   // centro del personaje
        const pieY = abajo ? cy + tam * 0.75 : cy - 12;                       // dónde apoya los pies
        let x0 = pieX - w / 2, y0 = pieY - h + tam * 0.25;
        if (tipo === "clic") {         // en el click, la explosión va centrada en el puntero
            x0 = cx - w / 2; y0 = cy - h / 2;
        }
        x0 = Math.max(zona.x, Math.min(x0, zona.x + zona.width - w));
        y0 = Math.max(zona.y, Math.min(y0, zona.y + zona.height - h));
        x = Math.round(x0); y = Math.round(y0);
        anclaX = cx - x; anclaY = cy - y;
        pieLocalX = pieX - x; pieLocalY = pieY - y;
        if (tipo === "clic") {
            pieLocalX = anclaX + (espejo ? -1 : 1) * tam * 0.75;
            pieLocalY = anclaY + tam * 0.55;
        }

        ocupada = true;
        p = 0;
        visible = true;
        animacion.restart();
    }
    property real pieLocalX: width / 2
    property real pieLocalY: height

    NumberAnimation {
        id: animacion
        target: escena
        property: "p"
        from: 0; to: 1
        duration: escena.duracion
        onFinished: {
            escena.visible = false;
            escena.ocupada = false;
            escena.personaje = null;
        }
    }

    // ---------- partículas ----------
    Repeater {
        model: escena.tipo === "clic" ? 7 : 5
        delegate: Image {
            required property int index
            readonly property int n: escena.tipo === "clic" ? 7 : 5
            readonly property real ang: escena.semilla + index * (Math.PI * 2 / n)
            readonly property real s: escena.tipo === "clic" ? escena.outCubic(escena.tramo(0, 600))
                                     : escena.tipo === "abrir" ? escena.outCubic(escena.tramo(80 + index * 40, 900 + index * 40))
                                     : escena.tramo(200 + index * 110, 1050 + index * 40)
            readonly property real lado: escena.tipo === "clic" ? escena.tam * 0.42 : escena.tam * 0.24
            source: escena.efectos.length ? escena.efectos[(index + Math.floor(escena.semilla * 10)) % escena.efectos.length] : ""
            sourceSize.width: 64
            sourceSize.height: 64
            width: lado; height: lado
            smooth: true
            visible: s > 0 && s < 1
            opacity: 1 - s * s
            scale: 0.35 + 0.85 * s
            rotation: (index % 2 ? 1 : -1) * 50 * s
            x: {
                if (escena.tipo === "minimizar")   // corazones que suben
                    return escena.pieLocalX + (index - 2) * escena.tam * 0.25 + Math.sin(s * 7 + index) * 8 - lado / 2;
                const cx = escena.tipo === "clic" ? escena.anclaX : escena.pieLocalX;
                const r = (escena.tipo === "clic" ? escena.tam * 1.0 : escena.tam * 0.75) * s;
                return cx + Math.cos(ang) * r - lado / 2;
            }
            y: {
                if (escena.tipo === "minimizar")
                    return escena.pieLocalY - escena.tam * 0.6 - s * escena.tam * 0.9 - lado / 2;
                const cy = escena.tipo === "clic" ? escena.anclaY : escena.pieLocalY - escena.tam * 0.55;
                const r = (escena.tipo === "clic" ? escena.tam * 1.0 : escena.tam * 0.6) * s;
                return cy + Math.sin(ang) * r - lado / 2;
            }
        }
    }

    // ---------- el personaje ----------
    Item {
        id: chibi
        visible: escena.conPersonaje && escena.ocupada
        readonly property bool esSprite: escena.personaje !== null && escena.personaje.sprite === true
        readonly property int fila: escena.tipo === "abrir" ? 0 : (escena.tipo === "minimizar" ? 1 : 2)
        // frame actual: la animación se reproduce una vez y se queda en el último
        readonly property int frame: Math.min(escena.frames - 1, Math.floor(escena.t * escena.fps * (escena.tipo === "clic" ? 1.4 : 1) / 1000))
        readonly property real k: escena.tam / escena.frameH

        width: escena.frameW * k
        height: escena.tam
        x: escena.pieLocalX - width / 2
        y: {
            let y0 = escena.pieLocalY - height;
            if (escena.tipo === "minimizar")   // al final se hunde mientras se despide
                y0 += escena.tramo(800, 1250) * escena.tam * 0.35;
            if (!esSprite && escena.tipo !== "clic") {   // imágenes propias: un saltito
                const tt = escena.t;
                if (tt > 250 && tt < 650) y0 -= Math.sin(Math.PI * (tt - 250) / 400) * escena.tam * 0.18;
            }
            return y0;
        }
        transformOrigin: Item.Bottom
        scale: {
            const tt = escena.t;
            if (tt < 200) return escena.outBack(tt / 200);
            if (escena.tipo === "minimizar") return 1 - 0.5 * escena.tramo(800, 1250);
            return 1;
        }
        opacity: {
            if (escena.tipo === "abrir") return 1 - escena.tramo(1100, 1400);
            if (escena.tipo === "minimizar") return 1 - escena.tramo(950, 1250);
            return 1 - escena.tramo(650, 900);
        }
        rotation: {
            if (esSprite) return 0;
            // imágenes propias (sin frames): se balancean
            const tt = escena.t;
            if (tt > 200 && tt < 1000) {
                const x = (tt - 200) / 800;
                return 10 * Math.sin(x * Math.PI * 4) * (1 - x);
            }
            return 0;
        }
        // mirar hacia el puntero
        transform: Scale { origin.x: chibi.width / 2; xScale: (chibi.esSprite && !escena.espejo) ? -1 : 1 }

        // hoja de sprites: recorte de un frame
        Item {
            anchors.fill: parent
            clip: true
            visible: chibi.esSprite
            Image {
                source: chibi.esSprite ? escena.personaje.url : ""
                width: escena.frameW * escena.frames * chibi.k
                height: escena.frameH * 3 * chibi.k
                x: -chibi.frame * escena.frameW * chibi.k
                y: -chibi.fila * escena.frameH * chibi.k
                smooth: true
                mipmap: true
            }
        }

        // imágenes propias (PNG, SVG, WebP o GIF animado)
        Loader {
            anchors.fill: parent
            active: chibi.visible && !chibi.esSprite
            sourceComponent: escena.personaje && String(escena.personaje.url).toLowerCase().endsWith(".gif") ? gif : imagen
        }
        Component {
            id: imagen
            Image {
                source: escena.personaje ? escena.personaje.url : ""
                sourceSize.height: escena.tam * 2
                fillMode: Image.PreserveAspectFit
                verticalAlignment: Image.AlignBottom
                smooth: true
            }
        }
        Component {
            id: gif
            AnimatedImage {
                source: escena.personaje ? escena.personaje.url : ""
                fillMode: Image.PreserveAspectFit
                verticalAlignment: Image.AlignBottom
                playing: true
            }
        }
    }
}
