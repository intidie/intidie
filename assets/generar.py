"""Dibuja las piezas del perfil (SVG animados, sin dependencias):  python assets/generar.py

Los gráficos son ilustrativos: no muestran resultados ni datos reales.
"""
import math
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
BG, PANEL, LINE, TEXT, SOFT, DIM = "#0b0f15", "#11161e", "#232b36", "#f0f4f8", "#a9b4c0", "#6f7b88"
GREEN, RED, GOLD, BLUE, VIOLET, ORANGE, TEAL = ("#3fb950", "#f0625a", "#e3b341", "#58a6ff", "#b392f0", "#f0883e", "#39c5bb")

CSS = """text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}
.m{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace}
.a{animation:a .55s ease-out both}@keyframes a{from{opacity:0}}
.u{animation:u .6s cubic-bezier(.2,.8,.2,1) both}@keyframes u{from{opacity:0;transform:translateY(8px)}}
.d{stroke-dasharray:1;animation:d 1.8s cubic-bezier(.6,0,.3,1) both}@keyframes d{from{stroke-dashoffset:1}}
.g{transform-box:fill-box;transform-origin:left;animation:g .8s cubic-bezier(.2,.8,.2,1) both}@keyframes g{from{transform:scaleX(0)}}
.p{animation:p 3s ease-in-out infinite}@keyframes p{50%{opacity:.45}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}"""


def delay(s):
    return f'style="animation-delay:{s:.2f}s"'


def text(x, y, s, size, fill=TEXT, weight=400, cls="", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" class="{cls}" {extra}>{escape(s)}</text>'


def svg(name, w, h, title, body, accent, defs=""):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">'
        f'<title>{escape(title)}</title><style>{CSS}</style><defs>'
        f'<radialGradient id="glow" cx="1" cy="0" r="1"><stop offset="0" stop-color="{accent}" stop-opacity=".20"/>'
        f'<stop offset="1" stop-color="{accent}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="k"><rect width="{w}" height="{h}" rx="14"/></clipPath>{defs}</defs>'
        f'<g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{h}" fill="url(#glow)"/>{body}</g>'
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="13.5" fill="none" stroke="{LINE}"/></svg>\n', encoding="utf-8")


def chips(x, y, items, color, start=0.0, size=11.5):
    out = []
    for i, s in enumerate(items):
        w = round(sum(.30 if c in "iljtfrI ·-." else .82 if c in "mwMW" else .66 if c.isupper() else .55 for c in s) * size + 22)
        out.append(f'<g class="a" {delay(start + i * .08)}><rect x="{x}" y="{y}" width="{w}" height="24" rx="12" fill="{color}" '
                   f'fill-opacity=".10" stroke="{color}" stroke-opacity=".35"/>'
                   + text(x + w / 2, y + 16, s, size, TEXT, extra='text-anchor="middle"') + "</g>")
        x += w + 8
    return "".join(out)


def candles(x, y, w, h, n, seed, start=.2, step=.03):
    """Velas que caen hasta una zona de compra, la tocan y rebotan. Devuelve (dibujo, función precio->y)."""
    rnd = random.Random(seed)
    path = [0.80 - .62 * math.sin(min(i / (n * .62), 1) * math.pi / 2) if i < n * .62
            else .18 + .72 * ((i - n * .62) / (n * .38)) ** 1.15 for i in range(n + 1)]
    close = [p + rnd.uniform(-.045, .045) for p in path]
    fy = lambda v: y + h * (1 - v)
    cw, out = w / n, []
    for i in range(n):
        o, c = close[i], close[i + 1]
        hi, lo = max(o, c) + rnd.uniform(.01, .05), min(o, c) - rnd.uniform(.01, .05)
        col, cx = GREEN if c >= o else RED, x + cw * (i + .5)
        out.append(f'<g class="a" {delay(start + i * step)}><path d="M{cx:.1f} {fy(hi):.1f}V{fy(lo):.1f}" stroke="{col}"/>'
                   f'<rect x="{cx - cw * .32:.1f}" y="{fy(max(o, c)):.1f}" width="{cw * .64:.1f}" height="{max(abs(fy(o) - fy(c)), 1.2):.1f}" rx=".8" fill="{col}"/></g>')
    return "".join(out), fy


def grid(x, y, w, h, n=4):
    return "".join(f'<path d="M{x} {y + h * i / n:.1f}h{w}" stroke="{LINE}" stroke-opacity=".6"/>' for i in range(n + 1))


def header():
    """Un precio, sus escenarios posibles y la distribución en que terminan."""
    x0, x1, x2 = 420, 590, 742
    past = series(30, 11, 172, -1.55, 5)
    k = (x1 - x0) / 29
    end, art = past[-1], ""
    rnd = random.Random(3)
    for s in range(26):
        y, ys = end, [end]
        for _ in range(26):
            y += rnd.gauss(-.25, 5.2)
            ys.append(max(34, min(238, y)))
        art += f'<path class="d" {delay(1.3 + s * .03)} pathLength="1" d="{poly(ys, x1, (x2 - x1) / 26)}" fill="none" stroke="{GOLD}" stroke-opacity=".22"/>'
    bell = [(x2 + 8 + 64 * math.exp(-((y - end + 6) / 34) ** 2 / 2), y) for y in range(34, 239, 4)]
    dens = f"M{x2 + 8} 34" + "".join(f"L{x:.1f} {y}" for x, y in bell) + f"L{x2 + 8} 238Z"
    line = poly(past, x0, k)
    body = (f'<g mask="url(#m)">{grid(x0, 40, 400, 200)}'
            f'<path class="a" {delay(.8)} d="{line}L{x1} 240L{x0} 240Z" fill="url(#ar)"/>'
            f'<path class="d" pathLength="1" d="{line}" fill="none" stroke="{TEXT}" stroke-width="2.2" stroke-linejoin="round"/></g>' + art
            + f'<g class="a" {delay(2.3)}><path d="{dens}" fill="{GOLD}" fill-opacity=".22" stroke="{GOLD}"/></g>'
            + f'<circle cx="{x1}" cy="{end:.1f}" r="4.5" fill="{GOLD}"/><circle class="p" cx="{x1}" cy="{end:.1f}" r="10" fill="{GOLD}" fill-opacity=".25"/>'
            + f'<rect class="g" x="40" y="62" width="36" height="4" rx="2" fill="{GOLD}"/>'
            + f'<g class="u" {delay(.1)}>' + text(38, 118, "Abraham Olaya", 46, weight=700, extra='letter-spacing="-1"') + "</g>"
            + f'<g class="u" {delay(.25)}>' + text(40, 152, "Finanzas cuantitativas, ciencia de datos", 18, SOFT)
            + text(40, 177, "e inteligencia artificial", 18, SOFT) + "</g>"
            + f'<g class="u" {delay(.4)}>' + text(40, 222, "Estadística · Universidad Nacional", 13, DIM) + text(40, 241, "Bogotá, Colombia", 13, DIM) + "</g>")
    svg("header.svg", 846, 280, "Abraham Olaya: finanzas cuantitativas, ciencia de datos e inteligencia artificial. Estadística, Universidad Nacional de Colombia.", body, GOLD,
        f'<linearGradient id="mg"><stop offset="0" stop-color="#000"/><stop offset=".22" stop-color="#fff"/></linearGradient><mask id="m" maskUnits="userSpaceOnUse" x="{x0}" y="0" width="{x2 - x0 + 90}" height="280"><rect x="{x0}" width="{x2 - x0 + 90}" height="280" fill="url(#mg)"/></mask>'
        f'<linearGradient id="ar" x2="0" y2="1"><stop offset="0" stop-color="{TEXT}" stop-opacity=".16"/><stop offset="1" stop-color="{TEXT}" stop-opacity="0"/></linearGradient>')


def niveles():
    art, fy = candles(410, 40, 330, 196, 34, 21)
    bars = [.25, .32, .3, .45, .5, .62, .55, .48, .7, .95, 1, .8, .4]
    prof = "".join(f'<rect class="g" {delay(1 + i * .05)} x="752" y="{44 + i * 14.6:.1f}" width="{56 * b:.1f}" height="11" rx="2" '
                   f'fill="{GOLD if b > .75 else BLUE}" fill-opacity="{.75 if b > .75 else .3}"/>' for i, b in enumerate(bars))
    zone = (f'<rect class="g" {delay(1.2)} x="410" y="{fy(.25):.0f}" width="398" height="{fy(.09) - fy(.25):.0f}" fill="{GOLD}" fill-opacity=".15"/>'
            f'<path class="d" {delay(1.2)} pathLength="1" d="M410 {fy(.25):.0f}H808" stroke="{GOLD}"/>'
            f'<g class="a" {delay(2)}>' + text(416, fy(.09) + 15, "zona de compra", 11, GOLD, cls="m") + "</g>")
    body = (grid(410, 40, 398, 196) + prof + zone + art
            + text(32, 46, "PROYECTO PRINCIPAL", 11, GOLD, 700, "m", 'letter-spacing="1.5"')
            + text(31, 86, "Niveles de Compra", 30, weight=700, extra='letter-spacing="-.5"')
            + text(31, 120, "Institucional", 30, weight=700, extra='letter-spacing="-.5"')
            + text(32, 154, "Encuentra zonas de compra de largo plazo", 14.5, SOFT)
            + text(32, 175, "y las pone a prueba con backtesting", 14.5, SOFT)
            + text(32, 196, "walk-forward y datos de la SEC.", 14.5, SOFT)
            + chips(32, 222, ["Perfil de volumen", "VWAP anclado"], GOLD, .4)
            + chips(32, 254, ["DCF y múltiplos", "13F · Form 4", "App de Windows"], GOLD, .6))
    svg("card-niveles.svg", 846, 300, "Niveles de Compra Institucional: screener cuantitativo con backtesting walk-forward y datos de la SEC", body, GOLD)


def card(name, title, lines, tags, color, art):
    body = (f'<rect x="0" y="0" width="416" height="112" fill="{PANEL}" fill-opacity=".55"/>' + art
            + f'<path d="M0 112H416" stroke="{LINE}"/>' + text(24, 146, title, 19, weight=700)
            + "".join(text(24, 170 + i * 19, s, 13, SOFT) for i, s in enumerate(lines)) + chips(24, 206, tags, color, .5, 11))
    svg(name, 416, 246, f"{title}: {' '.join(lines)}", body, color)


def autobroll():
    tracks = [(BLUE, [(0, 70), (74, 90), (168, 60), (232, 104)]), (ORANGE, [(16, 48), (92, 66), (190, 84), (290, 46)]),
              (VIOLET, [(0, 120), (124, 212)]), (GREEN, [(0, 336)])]
    art = "".join(f'<rect class="g" {delay(.2 + r * .18 + i * .1)} x="{40 + x}" y="{20 + r * 20}" width="{w}" height="14" rx="3" fill="{c}" fill-opacity=".62"/>'
                  for r, (c, cl) in enumerate(tracks) for i, (x, w) in enumerate(cl))
    art += (f'<g><path d="M40 12V100" stroke="{TEXT}" stroke-width="1.5"/><path d="M35 10h10l-5 7z" fill="{TEXT}"/>'
            '<animateTransform attributeName="transform" type="translate" values="0 0;336 0" dur="9s" repeatCount="indefinite"/></g>')
    card("card-deiio.svg", "auto-broll", ["Transcribe la locución, un LLM elige las imágenes de", "cada momento y arma el montaje para Premiere Pro."],
         ["Python", "LLM", "Whisper", "Premiere Pro"], ORANGE, art)


def lafe():
    art, x = "", 62
    for i, (s, w) in enumerate((("CADA", 74), ("PALABRA", 118), ("CUENTA", 104))):
        art += (f'<g class="u" {delay(.3 + i * .35)}><rect x="{x}" y="28" width="{w}" height="36" fill="{"#fff" if i != 1 else VIOLET}"/>'
                + text(x + w / 2, 53, s, 20, "#0b0f15", 800, extra='text-anchor="middle"') + "</g>")
        x += w + 4
    rnd = random.Random(4)
    for i in range(48):
        h = 4 + 20 * abs(math.sin(i * .42)) * rnd.uniform(.5, 1)
        art += f'<rect class="a" {delay(.4 + i * .02)} x="{62 + i * 6.35:.1f}" y="{88 - h / 2:.1f}" width="3" height="{h:.1f}" rx="1.5" fill="{VIOLET}" fill-opacity=".6"/>'
    card("card-lafe.svg", "LaFe Tool", ["App de escritorio para subtítulos palabra por palabra,", "lip-sync y limpieza de metadatos."],
         ["Rust", "Tauri", "React", "TypeScript"], VIOLET, art)


def datajam():
    rnd, art = random.Random(12), ""
    for r in range(5):
        for c in range(21):
            v = max(.08, min(1, .5 + .5 * math.sin(c * .38 + r * .9) * math.cos(r * .7 - c * .12) + rnd.uniform(-.15, .15)))
            art += f'<rect class="a" {delay(.1 + (c + r) * .035)} x="{32 + c * 17}" y="{15 + r * 17}" width="14" height="14" rx="3" fill="{TEAL}" fill-opacity="{v * .85:.2f}"/>'
    card("card-datajam.svg", "Índice de Desviación Contractual", ["Contratación pública en las 20 localidades de Bogotá", "con datos abiertos. DataJam 2026, en equipo."],
         ["PCA", "Mapas", "scikit-learn", "Streamlit"], TEAL, art)


def series(n, seed, y0, drift, vol):
    rnd, y, out = random.Random(seed), y0, []
    for _ in range(n):
        out.append(y)
        y += drift + rnd.gauss(0, vol)
    return out


def poly(ys, x0, dx):
    return "M" + "L".join(f"{x0 + i * dx:.1f} {y:.1f}" for i, y in enumerate(ys))


def lstm():
    past = series(44, 5, 84, -.75, 3.2)
    fut = [past[-1] - i * 1.1 + 3 * math.sin(i * .7) for i in range(17)]
    x1 = 28 + 43 * 5.8
    band = f"M{x1:.1f} {past[-1]:.1f}" + "".join(f"L{x1 + i * 6.4:.1f} {y - i * 1.1:.1f}" for i, y in enumerate(fut)) + "".join(
        f"L{x1 + i * 6.4:.1f} {fut[i] + i * 1.1:.1f}" for i in range(16, -1, -1)) + "Z"
    art = (f'<path d="M{x1:.1f} 12V100" stroke="{DIM}" stroke-dasharray="3 4"/>'
           f'<path class="a" {delay(1.7)} d="{band}" fill="{BLUE}" fill-opacity=".18"/>'
           f'<path class="d" pathLength="1" d="{poly(past, 28, 5.8)}" fill="none" stroke="{SOFT}" stroke-width="2"/>'
           f'<path class="a" {delay(1.7)} d="{poly(fut, x1, 6.4)}" fill="none" stroke="{BLUE}" stroke-width="2.2" stroke-dasharray="5 4"/>')
    card("card-lstm.svg", "Predicción de acciones", ["Red neuronal LSTM que proyecta precios,", "con una app para probar cada acción."],
         ["Keras", "LSTM", "Streamlit"], BLUE, art)


def gbm():
    art = ""
    for s in range(14):
        ys = [max(6, min(106, v)) for v in series(60, 40 + s, 62, (s - 6.5) * .075, 1.7)]
        art += f'<path class="d" {delay(s * .06)} pathLength="1" d="{poly(ys, 28, 6.1)}" fill="none" stroke="{GREEN}" stroke-opacity="{.25 if s != 4 else 1}" stroke-width="{1.2 if s != 4 else 2.2}"/>'
    card("card-acciones.svg", "Acciones y cripto", ["Análisis técnico y fundamental: RSI, soportes, valor", "justo y simulación de escenarios de precio."],
         ["Python", "Simulación GBM", "Streamlit"], GREEN, art)


def precios():
    art = ""
    for r, (n, w) in enumerate((("Tienda A", 210), ("Tienda B", 168), ("Tienda C", 236))):
        y, best = 20 + r * 28, r == 1
        art += (text(28, y + 13, n, 12, TEXT if best else SOFT, cls="m")
                + f'<rect class="g" {delay(.2 + r * .2)} x="122" y="{y}" width="{w}" height="18" rx="4" fill="{RED if best else SOFT}" fill-opacity="{.85 if best else .22}"/>')
    art += f'<g class="a" {delay(1.2)}>' + text(300, 61, "← más barato", 11.5, RED, cls="m") + "</g>"
    card("card-precios.svg", "Comparador de precios", ["Recoge ofertas de tres tiendas de Colombia y las", "compara por unidad de medida."],
         ["Web scraping", "SQLite", "Quarto"], RED, art)


def stack():
    rows = [("Estadística", BLUE, ["Regresión", "Validación cruzada", "PCA", "Muestreo", "Series de tiempo"]),
            ("Quant", GOLD, ["Backtesting walk-forward", "Perfil de volumen", "VWAP", "DCF", "SEC EDGAR"]),
            ("Software", GREEN, ["Python", "R", "SQL", "TypeScript", "Rust", "Streamlit", "Flask", "Tauri"]),
            ("IA", VIOLET, ["LLM", "Whisper", "LSTM", "MCP", "n8n"])]
    body = ""
    for i, (name, c, items) in enumerate(rows):
        y = 24 + i * 40
        body += f'<circle cx="34" cy="{y + 12}" r="4" fill="{c}"/>' + text(48, y + 17, name, 14, weight=600) + chips(156, y, items, c, .1 + i * .15, 12)
    svg("stack.svg", 846, 188, "Métodos y herramientas: " + "; ".join(f"{n}: {', '.join(t)}" for n, _c, t in rows), body, BLUE)


if __name__ == "__main__":
    for draw in (header, niveles, autobroll, lafe, datajam, lstm, gbm, precios, stack):
        draw()
