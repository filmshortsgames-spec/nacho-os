#!/usr/bin/env python3
"""Genera los SVG originales de Nacho OS (logo del bufón/comodín y fondo)."""
import os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "branding/src"
os.makedirs(OUT, exist_ok=True)

INK = "#1a0b2e"; CREAM = "#f7f1e3"; GOLD = "#f5c542"
PURPLE = "#6a1b9a"; RED = "#c2185b"; TEAL = "#00a596"; FACE = "#fffaf0"

def collar():
    parts = []
    x0, x1, top, tip = 150, 362, 376, 436
    n = 8; w = (x1 - x0) / n
    cols = [PURPLE, RED, TEAL]
    for i in range(n):
        a = x0 + i * w
        parts.append(f'<path d="M{a:.1f} {top} L{a + w/2:.1f} {tip} L{a + w:.1f} {top} Z" fill="{cols[i % 3]}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
        parts.append(f'<circle cx="{a + w/2:.1f}" cy="{tip + 5}" r="6" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>')
    return "\n    ".join(parts)

def diamond(cx, cy, rx, ry, fill, stroke=INK, sw=3):
    return (f'<path d="M{cx} {cy-ry} L{cx+rx} {cy} L{cx} {cy+ry} L{cx-rx} {cy} Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')

def bell(cx, cy):
    return (f'<g><circle cx="{cx}" cy="{cy}" r="14" fill="{GOLD}" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M{cx-7} {cy+3} Q{cx} {cy+9} {cx+7} {cy+3}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
            f'<circle cx="{cx-4}" cy="{cy-5}" r="3.5" fill="#fff6c8"/></g>')

def jester():
    """Cabeza de bufón centrada en un lienzo de 512x512 (sin carta)."""
    return f'''
  <g id="hat-sides">
    <path d="M182 252 C150 205 118 170 120 122 C160 140 205 185 232 244 Z" fill="{PURPLE}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M330 252 C362 205 394 170 392 122 C352 140 307 185 280 244 Z" fill="{TEAL}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>
    <path d="M150 168 C172 186 192 208 206 232" fill="none" stroke="#ffffff" stroke-opacity=".25" stroke-width="6" stroke-linecap="round"/>
    <path d="M362 168 C340 186 320 208 306 232" fill="none" stroke="#ffffff" stroke-opacity=".25" stroke-width="6" stroke-linecap="round"/>
  </g>
  <path d="M214 248 C218 190 236 140 256 96 C276 140 294 190 298 248 Z" fill="{RED}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>
  <path d="M248 130 C242 160 238 195 236 232" fill="none" stroke="#ffffff" stroke-opacity=".25" stroke-width="6" stroke-linecap="round"/>
  {bell(118, 118)}
  {bell(256, 90)}
  {bell(394, 118)}
  <g id="collar">
    {collar()}
  </g>
  <rect x="168" y="236" width="176" height="28" rx="14" fill="{GOLD}" stroke="{INK}" stroke-width="6"/>
  {diamond(204, 250, 9, 9, RED, INK, 2.5)}
  {diamond(256, 250, 9, 9, PURPLE, INK, 2.5)}
  {diamond(308, 250, 9, 9, TEAL, INK, 2.5)}
  <path d="M188 268 C184 330 206 384 256 392 C306 384 328 330 324 268 Z" fill="{FACE}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>
  <g id="eyes">
    {diamond(226, 304, 20, 28, PURPLE, INK, 3)}
    {diamond(286, 304, 20, 28, TEAL, INK, 3)}
    <path d="M212 306 Q226 294 240 306 Q226 314 212 306 Z" fill="{FACE}" stroke="{INK}" stroke-width="3"/>
    <path d="M272 306 Q286 294 300 306 Q286 314 272 306 Z" fill="{FACE}" stroke="{INK}" stroke-width="3"/>
    <circle cx="229" cy="305" r="4.5" fill="{INK}"/>
    <circle cx="289" cy="305" r="4.5" fill="{INK}"/>
    <path d="M206 280 Q222 270 240 282" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
    <path d="M272 282 Q290 270 306 280" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>
  </g>
  <circle cx="203" cy="338" r="9" fill="{RED}" fill-opacity=".35"/>
  <circle cx="309" cy="338" r="9" fill="{RED}" fill-opacity=".35"/>
  <path d="M252 318 Q256 330 262 326" fill="none" stroke="{INK}" stroke-width="3.5" stroke-linecap="round"/>
  <path d="M214 342 Q256 388 298 342 Q256 360 214 342 Z" fill="{INK}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
  <path d="M226 348 Q256 360 286 348 L282 356 Q256 364 230 356 Z" fill="#ffffff"/>
  <path d="M214 342 Q206 338 204 330" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>
  <path d="M298 342 Q306 338 308 330" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>
'''

def corner(x, y, rot=0):
    t = f' transform="rotate(180 {x} {y})"' if rot else ""
    return (f'<g{t}><text x="{x}" y="{y}" text-anchor="middle" font-family="DejaVu Serif, serif" '
            f'font-weight="bold" font-size="46" fill="{RED}">N</text>'
            f'{diamond(x, y + 26, 11, 15, RED, RED, 1)}</g>')

def card_logo():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
  <title>Nacho OS</title>
  <rect x="86" y="14" width="340" height="484" rx="30" fill="{CREAM}" stroke="{INK}" stroke-width="10"/>
  <rect x="106" y="34" width="300" height="444" rx="18" fill="none" stroke="{GOLD}" stroke-width="4"/>
  {corner(132, 84)}
  {corner(380, 428, 1)}
  <g transform="translate(256 262) scale(0.78) translate(-256 -262)">
  {jester()}
  </g>
</svg>
'''

def head_icon():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="96 70 320 380" width="320" height="380">
  <title>Nacho OS</title>
  {jester()}
</svg>
'''

def wallpaper(w=1920, h=1080):
    s = h / 1080
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <radialGradient id="bg" cx="70%" cy="45%" r="85%">
      <stop offset="0" stop-color="#3a1460"/><stop offset=".55" stop-color="#1a0b2e"/><stop offset="1" stop-color="#07030d"/>
    </radialGradient>
    <pattern id="harl" width="120" height="160" patternUnits="userSpaceOnUse">
      <path d="M60 0 L120 80 L60 160 L0 80 Z" fill="#ffffff" fill-opacity=".025"/>
    </pattern>
  </defs>
  <rect width="{w}" height="{h}" fill="url(#bg)"/>
  <rect width="{w}" height="{h}" fill="url(#harl)"/>
  <g transform="translate({w*0.70:.0f} {h*0.47:.0f}) rotate(8) scale({1.35*s:.3f}) translate(-256 -256)">
    <rect x="96" y="30" width="340" height="484" rx="30" fill="#000" fill-opacity=".35"/>
  </g>
  <g transform="translate({w*0.69:.0f} {h*0.46:.0f}) rotate(8) scale({1.35*s:.3f}) translate(-256 -256)">
    {card_logo().split('<title>Nacho OS</title>')[1].rsplit('</svg>',1)[0]}
  </g>
  <text x="{w*0.08:.0f}" y="{h*0.48:.0f}" font-family="DejaVu Sans, sans-serif" font-weight="bold" font-size="{120*s:.0f}" fill="{CREAM}" letter-spacing="6">NACHO OS</text>
  <rect x="{w*0.08+4:.0f}" y="{h*0.48+30*s:.0f}" width="{140*s:.0f}" height="{8*s:.0f}" rx="4" fill="{GOLD}"/>
  <text x="{w*0.08:.0f}" y="{h*0.48+100*s:.0f}" font-family="DejaVu Sans, sans-serif" font-size="{44*s:.0f}" fill="{CREAM}" fill-opacity=".75">Juega. Crea. Sin reglas.</text>
</svg>
'''

files = {"nacho-logo.svg": card_logo(), "nacho-icon.svg": head_icon(),
         "nacho-wallpaper.svg": wallpaper()}
for name, data in files.items():
    with open(os.path.join(OUT, name), "w") as f:
        f.write(data)
print("ok", list(files))
