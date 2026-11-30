/*
    Nacho Kawaii: una ventanita transparente que KWin dibuja encima de todo.
    No recibe clicks (outputOnly) ni foco, y sólo existe mientras dura la
    animación: al terminar se oculta y KWin la deja de componer.

    Toda la animación sale de un único número (p, de 0 a 1): cada elemento
    calcula su posición, tamaño y opacidad a partir de él.
*/
import QtQuick
import QtQuick.Window

Window {
    id: escena

    // Para KWin: los clicks atraviesan esta ventana (InternalWindow::hitTest).
    property bool outputOnly: true

    property bool ocupada: false
    property string tipo: "abrir"          // abrir | minimizar | clic
    property url personaje
    property bool conPersonaje: true
    property real tam: 110                 // alto del personaje en píxeles
    property real p: 0                     // progreso de la animación
    property real duracion: 1000
    readonly property real t: p * duracion // milisegundos transcurridos
    property real semilla: 0               // para variar los efectos de cada vez
    property var efectos: []               // urls de corazón, estrella, brillo, pata

    title: "nacho-kawaii"
    flags: Qt.BypassWindowManagerHint | Qt.FramelessWindowHint | Qt.WindowTransparentForInput
           | Qt.WindowDoesNotAcceptFocus | Qt.WindowStaysOnTopHint
    color: "transparent"
    visible: false

    // ---------- utilidades de easing ----------
    function lim(v) { return Math.max(0, Math.min(1, v)); }
    function tramo(desde, hasta) { return lim((t - desde) / (hasta - desde)); }
    function outBack(x) { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); }
    function outCubic(x) { return 1 - Math.pow(1 - x, 3); }

    /* Lanza una animación.
       cx, cy: punto de referencia en coordenadas globales.
       zona: rectángulo de la pantalla (para no salirse). */
    function lanzar(nuevoTipo, cx, cy, url, zona, tamano, efectosUrls, mostrarPersonaje) {
        tipo = nuevoTipo;
        tam = tamano;
        personaje = url;
        efectos = efectosUrls;
        conPersonaje = mostrarPersonaje;
        semilla = Math.random() * Math.PI * 2;
        let w, h, x0, y0;
        if (tipo === "abrir") {
            duracion = 1500;
            w = tam * 2.4; h = tam * 2.2;
            x0 = cx - w / 2; y0 = cy - h + tam * 0.25;
        } else if (tipo === "minimizar") {
            duracion = 1400;
            w = tam * 2.2; h = tam * 3.4;
            x0 = cx - w / 2; y0 = cy - tam * 1.2;
        } else {
            duracion = conPersonaje ? 950 : 650;
            w = tam * 1.8; h = tam * 1.8;
            x0 = cx - w / 2; y0 = cy - h / 2;
        }
        if (zona) {
            x0 = Math.max(zona.x, Math.min(x0, zona.x + zona.width - w));
            y0 = Math.max(zona.y, Math.min(y0, zona.y + zona.height - h));
        }
        width = Math.round(w); height = Math.round(h);
        x = Math.round(x0); y = Math.round(y0);
        // Punto de origen dentro de la ventana (por si se movió para no salirse)
        origenX = cx - x;
        origenY = cy - y;
        ocupada = true;
        p = 0;
        visible = true;
        animacion.restart();
    }
    property real origenX: width / 2
    property real origenY: height / 2

    NumberAnimation {
        id: animacion
        target: escena
        property: "p"
        from: 0; to: 1
        duration: escena.duracion
        onFinished: {
            escena.visible = false;
            escena.ocupada = false;
            escena.personaje = "";
        }
    }

    // ---------- partículas (corazones, estrellas, brillos) ----------
    Repeater {
        model: escena.tipo === "clic" ? 6 : (escena.tipo === "abrir" ? 5 : 3)
        delegate: Image {
            required property int index
            readonly property real ang: escena.semilla + index * (Math.PI * 2 / (escena.tipo === "clic" ? 6 : 5))
            readonly property real s: escena.tipo === "clic" ? escena.outCubic(escena.p * escena.duracion / 650 > 1 ? 1 : escena.p * escena.duracion / 650)
                                     : escena.tipo === "abrir" ? escena.outCubic(escena.tramo(120, 900))
                                     : escena.tramo(250 + index * 120, 1100 + index * 120)
            readonly property real lado: escena.tipo === "clic" ? escena.tam * 0.32 : escena.tam * 0.28
            source: escena.efectos.length ? escena.efectos[(index + Math.floor(escena.semilla * 10)) % escena.efectos.length] : ""
            sourceSize.width: lado
            sourceSize.height: lado
            width: lado; height: lado
            smooth: true
            visible: s > 0 && s < 1
            opacity: 1 - s * s
            scale: 0.4 + 0.8 * s
            rotation: (index % 2 ? 1 : -1) * 40 * s
            x: {
                if (escena.tipo === "minimizar")
                    return escena.width / 2 + (index - 1) * escena.tam * 0.45 + Math.sin(s * 6 + index) * 10 - lado / 2;
                const r = (escena.tipo === "clic" ? escena.tam * 0.62 : escena.tam * 0.95) * s;
                const cx = escena.tipo === "clic" ? escena.origenX : escena.origenX;
                return cx + Math.cos(ang) * r - lado / 2;
            }
            y: {
                if (escena.tipo === "minimizar")
                    return escena.tam * 1.1 - s * escena.tam * 1.0 - lado / 2;
                const r = (escena.tipo === "clic" ? escena.tam * 0.62 : escena.tam * 0.75) * s;
                const cy = escena.tipo === "clic" ? escena.origenY : escena.height - escena.tam * 0.6;
                return cy + Math.sin(ang) * r - lado / 2;
            }
        }
    }

    // ---------- el personaje ----------
    Item {
        id: chibi
        visible: escena.conPersonaje && escena.ocupada
        readonly property real alto: escena.tipo === "clic" ? escena.tam * 0.6 : escena.tam
        width: alto * 0.84
        height: alto
        transformOrigin: Item.Bottom

        x: {
            if (escena.tipo === "clic")
                return escena.origenX - width / 2 + escena.tam * 0.35;
            return escena.origenX - width / 2;
        }
        y: {
            const t = escena.t;
            if (escena.tipo === "abrir") {
                const salto = (t > 350 && t < 700) ? Math.sin(Math.PI * (t - 350) / 350) * escena.tam * 0.18 : 0;
                return escena.height - height - escena.tam * 0.05 - salto;
            }
            if (escena.tipo === "minimizar") {
                const base = escena.tam * 0.25;
                const caida = escena.tramo(750, 1400);
                const salto = (t > 600 && t < 900) ? Math.sin(Math.PI * (t - 600) / 300) * escena.tam * 0.2 : 0;
                return base - salto + caida * caida * (escena.height - escena.tam * 0.6);
            }
            return escena.origenY - height * 1.05;
        }
        scale: {
            const t = escena.t;
            if (escena.tipo === "abrir") {
                if (t < 350) return escena.outBack(t / 350);
                if (t > 1200) return 1 - 0.5 * escena.tramo(1200, 1500);
                return 1;
            }
            if (escena.tipo === "minimizar") {
                if (t < 280) return escena.outBack(t / 280);
                return 1 - 0.6 * escena.tramo(750, 1400);
            }
            if (t < 220) return escena.outBack(t / 220);
            return 1;
        }
        opacity: {
            if (escena.tipo === "abrir") return 1 - escena.tramo(1200, 1500);
            if (escena.tipo === "minimizar") return 1 - escena.tramo(1000, 1400);
            return 1 - escena.tramo(650, 950);
        }
        rotation: {
            const t = escena.t;
            // saludo: se balancea de un lado a otro y se calma
            if (escena.tipo === "abrir" && t > 350 && t < 1150) {
                const x = (t - 350) / 800;
                return 9 * Math.sin(x * Math.PI * 4) * (1 - x);
            }
            if (escena.tipo === "minimizar" && t > 280 && t < 750) {
                const x = (t - 280) / 470;
                return 12 * Math.sin(x * Math.PI * 3) * (1 - x);
            }
            if (escena.tipo === "minimizar" && t >= 750)
                return -25 * escena.tramo(750, 1400);
            return 0;
        }

        Loader {
            anchors.fill: parent
            active: chibi.visible
            sourceComponent: String(escena.personaje).toLowerCase().endsWith(".gif") ? gif : imagen
        }
        Component {
            id: imagen
            Image {
                source: escena.personaje
                sourceSize.height: chibi.alto
                fillMode: Image.PreserveAspectFit
                smooth: true
                asynchronous: false
            }
        }
        Component {
            id: gif
            AnimatedImage {
                source: escena.personaje
                fillMode: Image.PreserveAspectFit
                playing: true
            }
        }
    }
}
