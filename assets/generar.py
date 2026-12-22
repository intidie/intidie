"""Dibuja las piezas del perfil (SVG animados, sin dependencias):  python assets/generar.py

Los gráficos son ilustrativos: no muestran resultados ni datos reales.
"""
import math
import random
import re
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
BG, PANEL, LINE, TEXT, SOFT, DIM = "#0b0f15", "#11161e", "#232b36", "#f0f4f8", "#a9b4c0", "#6f7b88"
GREEN, RED, GOLD, BLUE, VIOLET, ORANGE, TEAL = ("#3fb950", "#f0625a", "#e3b341", "#58a6ff", "#b392f0", "#f0883e", "#39c5bb")

CSS = """text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}
.m{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace}
.a{animation:a .55s ease-out both}@keyframes a{from{opacity:0}}
.u{animation:u .6s cubic-bezier(.2,.8,.2,1) both}@keyframes u{from{opacity:0;transform:translateY(8px)}}
.g{transform-box:fill-box;transform-origin:left;animation:g .8s cubic-bezier(.2,.8,.2,1) both}@keyframes g{from{transform:scaleX(0)}}
.i{transform-box:fill-box;transform-origin:left}.b{transform-box:fill-box;transform-origin:center}.d{stroke-dasharray:1 2}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.no{display:none}}"""


def delay(s):
    return f'style="animation-delay:{s:.2f}s"'


def text(x, y, s, size, fill=TEXT, weight=400, cls="", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" class="{cls}" {extra}>{escape(s)}</text>'


def svg(name, w, h, title, body, css=""):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">'
        f'<title>{escape(title)}</title><style>{CSS}{css}</style><defs>'
        f'<clipPath id="k"><rect width="{w}" height="{h}" rx="14"/></clipPath></defs>'
        f'<g clip-path="url(#k)"><rect width="{w}" height="{h}" fill="{BG}"/>{body}</g>'
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="13.5" fill="none" stroke="{LINE}"/></svg>\n', encoding="utf-8")


def hecho_con(x, y, items, color, start=0.0, size=13):
    """Las herramientas, escritas en una línea normal."""
    return f'<g class="a" {delay(start)}>' + text(x, y + 16, ", ".join(items), size, color) + "</g>"


class Ciclo:
    """Línea de tiempo de una gráfica que se repite: cada pieza entra en su segundo y todas salen juntas al final."""
    OCULTO = {"fade": "opacity:0", "up": "opacity:0;transform:translateY(9px)", "pop": "transform:scale(0)",
              "crece": "transform:scaleX(0)", "traza": "stroke-dashoffset:1.002"}
    VISTO = {"fade": "opacity:1", "up": "opacity:1;transform:none", "pop": "transform:none",
             "crece": "transform:none", "traza": "stroke-dashoffset:0"}

    def __init__(self, total):
        self.t, self.reglas = total, {}

    def _regla(self, cuerpo, curva="linear"):
        n = self.reglas.setdefault(cuerpo, f"k{len(self.reglas)}")
        return f'style="animation:{n} {self.t}s {curva} infinite"'

    def pc(self, t):
        return f"{100 * t / self.t:.2f}%"

    def entra(self, tipo, t, dura=.6, sale=None, curva="cubic-bezier(.3,.7,.2,1)"):
        sale = self.t - 1.4 if sale is None else sale
        o, v, x = self.OCULTO[tipo], self.VISTO[tipo], "" if "opacity" in self.OCULTO[tipo] else ";opacity:1"
        return self._regla(f"0%,{self.pc(t)}{{{o}{x};animation-timing-function:{curva}}}{self.pc(t + dura)},{self.pc(sale)}{{{v}{x}}}"
                           f"{self.pc(sale + .6)}{{{v.replace('opacity:1', '')};opacity:0}}to{{{o};opacity:0}}")

    def viaja(self, puntos, sale):
        """puntos: (segundo, x, y). Se desliza de uno a otro y se detiene en cada parada."""
        t0, x0, y0 = puntos[0]
        c = f"0%,{self.pc(t0 - .4)}{{opacity:0;transform:translate({x0:.1f}px,{y0:.1f}px)}}"
        for t, x, y in puntos:
            c += f"{self.pc(t)}{{opacity:1;transform:translate({x:.1f}px,{y:.1f}px);animation-timing-function:cubic-bezier(.5,0,.2,1)}}"
        return self._regla(c + f"{self.pc(sale)}{{opacity:1;transform:translate({x:.1f}px,{y:.1f}px)}}{self.pc(sale + .4)},to{{opacity:0;transform:translate({x:.1f}px,{y:.1f}px)}}")

    def recorre(self, ys, x0, dx, t0, t1, color, radio=4.5):
        """Un punto que avanza por una línea ya dibujada."""
        pasos = "".join(f"{self.pc(t0 + (t1 - t0) * i / (len(ys) - 1))}{{opacity:1;transform:translate({x0 + i * dx:.1f}px,{y:.1f}px)}}" for i, y in enumerate(ys))
        fin = f"transform:translate({x0 + (len(ys) - 1) * dx:.1f}px,{ys[-1]:.1f}px)"
        ini = f"transform:translate({x0:.1f}px,{ys[0]:.1f}px)"
        return (f'<g class="no" {self._regla(f"0%,{self.pc(t0 - .3)}{{opacity:0;{ini}}}{pasos}{self.pc(t1 + .5)},to{{opacity:0;{fin}}}")}>'
                f'<circle r="{radio * 2.2}" fill="{color}" fill-opacity=".25"/><circle r="{radio}" fill="{color}"/></g>')

    @property
    def css(self):
        return "".join(f"@keyframes {n}{{{c}}}" for c, n in self.reglas.items())


PUNTERO = f'<path d="M0 0v15l3.8-3.4 2.5 5.7 2.6-1.1-2.5-5.6h5z" fill="{TEXT}" stroke="{BG}" stroke-width="1.2"/>'


def series(n, seed, y0, drift, vol):
    rnd, y, out = random.Random(seed), y0, []
    for _ in range(n):
        out.append(y)
        y += drift + rnd.gauss(0, vol)
    return out


def poly(ys, x0, dx):
    return "M" + "L".join(f"{x0 + i * dx:.1f} {y:.1f}" for i, y in enumerate(ys))


def grid(x, y, w, h, n=4):
    return "".join(f'<path d="M{x} {y + h * i / n:.1f}h{w}" stroke="{LINE}" stroke-opacity=".6"/>' for i in range(n + 1))


def etiqueta(x, y, s, color, ciclo, t, sale, size=11):
    """Cartelito que aparece junto al cursor mientras está en un punto."""
    w = len(s) * size * .605 + 16
    return (f'<g class="no" {ciclo.entra("up", t, .35, sale)}><rect x="{x}" y="{y}" width="{w:.0f}" height="21" rx="4" fill="{PANEL}" stroke="{color}"/>'
            + text(x + 8, y + 14.5, s, size, TEXT, cls="m") + "</g>")


def header():
    """Un precio, sus escenarios uno por uno y la campana en que terminan."""
    c = Ciclo(24)
    x0, x1, x2 = 420, 582, 738
    past = series(30, 11, 172, -1.55, 5)
    k, dx, end = (x1 - x0) / 29, (x2 - x1) / 26, past[-1]
    rnd, art = random.Random(3), ""
    caminos = []
    for s in range(40):
        y, ys = end, [end]
        for _ in range(26):
            y += rnd.gauss(-.1, 5)
            ys.append(max(36, min(240, y)))
        caminos.append(ys)
        t = 5 + s * .27
        art += f'<path class="d" {c.entra("traza", t, 1.5, curva="linear")} pathLength="1" d="{poly(ys, x1, dx)}" fill="none" stroke="{GOLD}" stroke-opacity=".26"/>'
    curva = [(x2 + 8 + 66 * math.exp(-((y - end + 2.6) / 27) ** 2 / 2), y) for y in range(36, 241, 4)]
    borde = "M" + "L".join(f"{x:.1f} {y}" for x, y in curva)
    art += (f'<path class="i" {c.entra("crece", 6.4, 10.4, curva="linear")} d="{borde}L{x2 + 8} 240V36Z" fill="{GOLD}" fill-opacity=".22"/>'
            f'<path class="d" {c.entra("traza", 15.4, 2)} pathLength="1" d="{borde}" fill="none" stroke="{GOLD}" stroke-width="2"/>')
    uno = caminos[6]
    body = (grid(x0, 36, 398, 204)
            + f'<path class="d" {c.entra("traza", .3, 4.6, curva="linear")} pathLength="1" d="{poly(past, x0, k)}" fill="none" stroke="{TEXT}" stroke-width="2.2" stroke-linejoin="round"/>'
            + art + c.recorre(past, x0, k, .4, 4.9, TEXT, 4)
            + f'<path class="d" {c.entra("traza", 17.4, 3.6, curva="linear")} pathLength="1" d="{poly(uno, x1, dx)}" fill="none" stroke="{TEXT}" stroke-width="2.2" stroke-linejoin="round"/>'
            + c.recorre(uno, x1, dx, 17.4, 21, TEXT, 4)
            + f'<circle class="b" {c.entra("pop", 4.7, .4)} cx="{x1}" cy="{end:.1f}" r="4.5" fill="{GOLD}"/>'
            + f'<rect x="40" y="62" width="36" height="4" rx="2" fill="{GOLD}"/>'
            + f'<g class="u" {delay(.1)}>' + text(38, 118, "Abraham Olaya", 46, weight=700, extra='letter-spacing="-1"') + "</g>"
            + f'<g class="u" {delay(.25)}>' + text(40, 152, "Finanzas cuantitativas, ciencia de datos", 18, SOFT)
            + text(40, 177, "e inteligencia artificial", 18, SOFT) + "</g>"
            + f'<g class="u" {delay(.4)}>' + text(40, 222, "Estadística · Universidad Nacional", 13, DIM) + text(40, 241, "Bogotá, Colombia", 13, DIM) + "</g>")
    svg("header.svg", 846, 280, "Abraham Olaya: finanzas cuantitativas, ciencia de datos e inteligencia artificial. Estadística, Universidad Nacional de Colombia.", body, c.css)


def niveles():
    """El mercado avanza vela a vela, cae a la zona, se ejecuta la compra y el cursor repasa lo ocurrido."""
    c, rnd = Ciclo(26), random.Random(21)
    n, x, y0, w, h, paso = 34, 410, 40, 330, 196, .36
    camino = [.80 - .62 * math.sin(min(i / (n * .62), 1) * math.pi / 2) if i < n * .62
              else .18 + .72 * ((i - n * .62) / (n * .38)) ** 1.15 for i in range(n + 1)]
    cierre = [p + rnd.uniform(-.045, .045) for p in camino]
    fy, cw = (lambda v: y0 + h * (1 - v)), w / n
    arriba, abajo, velas, toque = .25, .09, "", None
    for i in range(n):
        o, f = cierre[i], cierre[i + 1]
        hi, lo = max(o, f) + rnd.uniform(.01, .05), min(o, f) - rnd.uniform(.01, .05)
        if toque is None and lo <= arriba:
            toque = i
        col, cx = GREEN if f >= o else RED, x + cw * (i + .5)
        velas += (f'<g {c.entra("up", .6 + i * paso, .3)}><path d="M{cx:.1f} {fy(hi):.1f}V{fy(lo):.1f}" stroke="{col}"/>'
                  f'<rect x="{cx - cw * .32:.1f}" y="{fy(max(o, f)):.1f}" width="{cw * .64:.1f}" height="{max(abs(fy(o) - fy(f)), 1.2):.1f}" rx=".8" fill="{col}"/></g>')
    barras = [.25, .32, .3, .45, .5, .62, .55, .48, .7, .95, 1, .8, .4]
    perfil = "".join(f'<rect class="i" {c.entra("crece", 1 + i * .12, 9, curva="linear")} x="752" y="{44 + i * 14.6:.1f}" width="{56 * b:.1f}" height="11" rx="2" '
                     f'fill="{GOLD if b > .75 else BLUE}" fill-opacity="{.75 if b > .75 else .3}"/>' for i, b in enumerate(barras))
    tt = .6 + toque * paso
    zona = (f'<rect class="i" {c.entra("crece", 2.4, 1.6)} x="{x}" y="{fy(arriba):.0f}" width="398" height="{fy(abajo) - fy(arriba):.0f}" fill="{GOLD}" fill-opacity=".15"/>'
            f'<path class="d" {c.entra("traza", 2.4, 1.6)} pathLength="1" d="M{x} {fy(arriba):.0f}H808" stroke="{GOLD}"/>'
            f'<g {c.entra("fade", 3.6)}>' + text(x + 6, fy(abajo) + 15, "zona de compra", 11, GOLD, cls="m") + "</g>")
    tx = x + cw * (toque + .5)
    compra = (f'<g class="b" {c.entra("pop", tt + .1, .5, curva="cubic-bezier(.3,1.6,.5,1)")}><circle cx="{tx:.1f}" cy="{fy(arriba):.1f}" r="7" fill="{BG}" stroke="{GOLD}" stroke-width="2"/>'
              f'<circle cx="{tx:.1f}" cy="{fy(arriba):.1f}" r="3" fill="{GOLD}"/></g>')
    # el cursor se detiene en tres velas
    paradas = [(14.4, 5, "el precio cae"), (17.4, toque, "orden ejecutada"), (20.6, n - 4, "rebote")]
    pts, carteles = [], ""
    for t, i, s in paradas:
        px, py = x + cw * (i + .5), fy((cierre[i] + cierre[i + 1]) / 2) if i != toque else fy(arriba)
        pts += [(t, px, py), (t + 2, px, py)]
        ancho = len(s) * 11 * .605 + 16
        carteles += etiqueta(round(min(px + 12, 742 - ancho)) if i != n - 4 else round(px - ancho - 12), round(py - 32), s, GOLD, c, t, t + 1.9)
    cruz = (f'<g class="no" {c._regla(c_x(c, pts, 23.4))}><path d="M0 {y0}V{y0 + h}" stroke="{SOFT}" stroke-dasharray="3 4"/></g>'
            f'<g class="no" {c._regla(c_y(c, pts, 23.4))}><path d="M{x} 0H808" stroke="{SOFT}" stroke-dasharray="3 4"/></g>'
            f'<g class="no" {c.viaja(pts, 23.4)}><circle r="4" fill="{TEXT}"/></g>')
    body = (grid(x, y0, 398, h) + perfil + zona + velas + compra + cruz + carteles
            + text(32, 47, "Proyecto principal", 14, GOLD, 600)
            + text(31, 86, "Niveles de Compra", 30, weight=700, extra='letter-spacing="-.5"')
            + text(31, 120, "Institucional", 30, weight=700, extra='letter-spacing="-.5"')
            + text(32, 154, "Encuentra zonas de compra de largo plazo", 14.5, SOFT)
            + text(32, 175, "y las pone a prueba con backtesting", 14.5, SOFT)
            + text(32, 196, "walk-forward y datos de la SEC.", 14.5, SOFT)
            + hecho_con(32, 226, ["Perfil de volumen", "VWAP anclado"], GOLD, .4)
            + hecho_con(32, 247, ["DCF y múltiplos", "13F, Form 4", "App de Windows"], GOLD, .6))
    svg("card-niveles.svg", 846, 300, "Niveles de Compra Institucional: screener cuantitativo con backtesting walk-forward y datos de la SEC", body, c.css)


def _eje(c, pts, sale, f):
    out = f"0%,{c.pc(pts[0][0] - .4)}{{opacity:0;transform:{f(pts[0])}}}"
    for p in pts:
        out += f"{c.pc(p[0])}{{opacity:.7;transform:{f(p)};animation-timing-function:cubic-bezier(.5,0,.2,1)}}"
    return out + f"{c.pc(sale)}{{opacity:.7;transform:{f(pts[-1])}}}{c.pc(sale + .4)},to{{opacity:0;transform:{f(pts[-1])}}}"


def c_x(c, pts, sale):
    return _eje(c, pts, sale, lambda p: f"translateX({p[1]:.1f}px)")


def c_y(c, pts, sale):
    return _eje(c, pts, sale, lambda p: f"translateY({p[2]:.1f}px)")


def card(name, title, lines, tags, color, art, css):
    body = (f'<rect x="0" y="0" width="416" height="112" fill="{PANEL}"/>' + art
            + f'<path d="M0 112H416" stroke="{LINE}"/>' + text(24, 146, title, 19, weight=700)
            + "".join(text(24, 170 + i * 19, s, 13, SOFT) for i, s in enumerate(lines)) + hecho_con(24, 206, tags, color, .5))
    svg(name, 416, 246, f"{title}: {' '.join(lines)}", body, css)


def autobroll():
    """El cabezal avanza y cada clip cae en su pista justo antes de que toque verlo."""
    c = Ciclo(16)
    tracks = [(BLUE, [(0, 70), (74, 90), (168, 60), (232, 104)]), (ORANGE, [(16, 48), (92, 66), (190, 84), (290, 46)]),
              (VIOLET, [(0, 120), (124, 212)])]
    seg = lambda px: 1.2 + px / 336 * 12
    art = "".join(f'<path d="M40 {27 + f * 20}h336" stroke="{LINE}"/>' for f in range(4))
    art += "".join(f'<g {c.entra("up", max(.1, seg(px) - 1), .45)}><rect x="{40 + px}" y="{20 + f * 20}" width="{w}" height="14" rx="3" fill="{col}" fill-opacity=".7"/></g>'
                   for f, (col, cl) in enumerate(tracks) for px, w in cl)
    rnd = random.Random(8)
    for i in range(67):  # la voz: se va encendiendo al sonar
        a = 3 + 11 * abs(math.sin(i * .5)) * rnd.uniform(.4, 1)
        r = f'x="{41 + i * 5}" y="{87 - a / 2:.1f}" width="3" height="{a:.1f}" rx="1.5"'
        art += f'<rect {r} fill="{GREEN}" fill-opacity=".3"/><rect {c.entra("fade", seg(i * 5), .15)} {r} fill="{GREEN}"/>'
    art += (f'<g {c._regla(f"0%,{c.pc(1.2)}{{transform:none}}{c.pc(13.2)},{c.pc(15)}{{transform:translateX(336px)}}to{{transform:none}}")}>'
            f'<path d="M40 12V100" stroke="{TEXT}" stroke-width="1.5"/><path d="M35 10h10l-5 7z" fill="{TEXT}"/></g>')
    card("card-deiio.svg", "auto-broll", ["Transcribe la locución, un LLM elige las imágenes de", "cada momento y arma el montaje para Premiere Pro."],
         ["Python", "LLM", "Whisper", "Premiere Pro"], ORANGE, art, c.css)


def lafe():
    """Dos frases de subtítulos: la palabra que suena se marca, y la onda se mueve con la voz."""
    c, art = Ciclo(14), ""
    frases = [(.4, 6.6, (("CADA", 74), ("PALABRA", 118), ("CUENTA", 104))), (7.2, 13, (("A", 38), ("SU", 52), ("TIEMPO", 106), ("EXACTO", 106)))]
    for f, (ini, fin, pals) in enumerate(frases):
        x = 208 - (sum(w for _, w in pals) + 4 * (len(pals) - 1)) / 2
        dur = (fin - ini - .8) / len(pals)
        for i, (s, w) in enumerate(pals):
            t = ini + i * dur
            pal = text(x + w / 2, 45, s, 20, "#0b0f15", 800, extra='text-anchor="middle"')
            art += (f'<g {"" if f == 0 else "class=no "}{c.entra("up", t, .3, fin)}><rect x="{x}" y="20" width="{w}" height="36" fill="#fff"/>{pal}</g>'
                    f'<g class="no" {c.entra("fade", t + .05, .12, t + dur - .1)}><rect x="{x}" y="20" width="{w}" height="36" fill="{VIOLET}"/>{pal}</g>').replace("class=no", 'class="no"')
            x += w + 4
    rnd, css = random.Random(4), "@keyframes o{from{transform:scaleY(.2)}}"
    for i in range(48):
        a = 8 + 24 * abs(math.sin(i * .42)) * rnd.uniform(.5, 1)
        art += (f'<rect class="b" style="animation:o {rnd.uniform(.45, 1.1):.2f}s ease-in-out -{rnd.uniform(0, 2):.2f}s infinite alternate" x="{56 + i * 6.35:.1f}" y="{84 - a / 2:.1f}" '
                f'width="3" height="{a:.1f}" rx="1.5" fill="{VIOLET}" fill-opacity=".75"/>')
    card("card-lafe.svg", "LaFe Tool", ["App de escritorio para subtítulos palabra por palabra,", "lip-sync y limpieza de metadatos."],
         ["Rust", "Tauri", "React", "TypeScript"], VIOLET, art, c.css + css)


def datajam():
    """El mapa de calor cambia por oleadas mientras el cursor va señalando celdas."""
    c, rnd, art = Ciclo(20), random.Random(12), ""
    onda = lambda col, f, fase: max(.08, min(1, .5 + .5 * math.sin(col * .38 + f * .9 + fase) * math.cos(f * .7 - col * .12 + fase * .6) + rnd.uniform(-.15, .15))) * .85
    css = ("@keyframes q{0%,16%{opacity:var(--a)}25%,41%{opacity:var(--b)}50%,66%{opacity:var(--c)}75%,91%{opacity:var(--d)}to{opacity:var(--a)}}"
           ".q{opacity:var(--a);animation:q 20s ease-in-out infinite}")
    for f in range(5):
        for col in range(21):
            a, b, d, e = (f"{onda(col, f, fase):.2f}" for fase in (0, 1.7, 3.3, 4.9))
            art += (f'<rect class="q" style="--a:{a};--b:{b};--c:{d};--d:{e};animation-delay:{(col + f) * .09:.2f}s" x="{32 + col * 17}" y="{15 + f * 17}" width="14" height="14" rx="3" fill="{TEAL}"/>')
    celdas = [(1.5, 3, 1), (4.2, 8, 3), (6.9, 14, 0), (9.6, 18, 2), (12.3, 11, 4), (15, 6, 2)]
    pts = [q for t, col, f in celdas for q in ((t, 32 + col * 17, 15 + f * 17), (t + 1.6, 32 + col * 17, 15 + f * 17))]
    art += (f'<g class="no" {c.viaja(pts, 18)}><rect x="-2.5" y="-2.5" width="19" height="19" rx="5" fill="none" stroke="{TEXT}" stroke-width="2"/>'
            f'<g transform="translate(9 9)">{PUNTERO}</g></g>')
    card("card-datajam.svg", "Índice de Desviación Contractual", ["Contratación pública en las 20 localidades de Bogotá", "con datos abiertos. DataJam 2026, en equipo."],
         ["PCA", "Mapas", "scikit-learn", "Streamlit"], TEAL, art, css + c.css)


def lstm():
    """La red lee el pasado con una ventana y va soltando la predicción punto por punto."""
    c = Ciclo(20)
    past = series(44, 5, 84, -.75, 3.2)
    fut = [past[-1] - i * 1.1 + 3 * math.sin(i * .7) for i in range(17)]
    x1, dx = 28 + 43 * 5.8, 6.4
    art = f'<path d="M{x1:.1f} 12V100" stroke="{DIM}" stroke-dasharray="3 4"/>'
    art += (f'<g class="no" {c._regla(f"0%,{c.pc(4.6)}{{opacity:0;transform:none}}{c.pc(5.2)}{{opacity:1;transform:none;animation-timing-function:ease-in-out}}{c.pc(9.4)},{c.pc(17.8)}{{opacity:1;transform:translateX({x1 - 28 - 76:.1f}px)}}{c.pc(18.4)},to{{opacity:0;transform:translateX({x1 - 28 - 76:.1f}px)}}")}>'
            f'<rect x="28" y="14" width="76" height="84" rx="4" fill="{BLUE}" fill-opacity=".14" stroke="{BLUE}" stroke-opacity=".6"/></g>')
    for i in range(16):
        x, t = x1 + i * dx, 9.6 + i * .38
        art += (f'<path {c.entra("fade", t, .3)} d="M{x:.1f} {fut[i] - i * 1.1:.1f}L{x + dx:.1f} {fut[i + 1] - (i + 1) * 1.1:.1f}V{fut[i + 1] + (i + 1) * 1.1:.1f}L{x:.1f} {fut[i] + i * 1.1:.1f}Z" fill="{BLUE}" fill-opacity=".2"/>'
                f'<path {c.entra("fade", t, .3)} d="M{x:.1f} {fut[i]:.1f}L{x + dx:.1f} {fut[i + 1]:.1f}" stroke="{BLUE}" stroke-width="2"/>'
                f'<circle class="b" {c.entra("pop", t + .1, .35, curva="cubic-bezier(.3,1.6,.5,1)")} cx="{x + dx:.1f}" cy="{fut[i + 1]:.1f}" r="2.6" fill="{BLUE}"/>')
    art += (f'<path class="d" {c.entra("traza", .3, 4.2, curva="linear")} pathLength="1" d="{poly(past, 28, 5.8)}" fill="none" stroke="{SOFT}" stroke-width="2"/>'
            + c.recorre(past, 28, 5.8, .4, 4.5, TEXT, 3.5))
    card("card-lstm.svg", "Predicción de acciones", ["Red neuronal LSTM que proyecta precios,", "con una app para probar cada acción."],
         ["Keras", "LSTM", "Streamlit"], BLUE, art, c.css)


def gbm():
    """Salen los escenarios uno a uno y después se siguen tres de ellos, de principio a fin."""
    c, art = Ciclo(22), ""
    caminos = [[max(6, min(106, v)) for v in series(60, 40 + s, 62, (s - 6.5) * .075, 1.7)] for s in range(14)]
    for s, ys in enumerate(caminos):
        art += f'<path class="d" {c.entra("traza", .3 + s * .5, 2.2, curva="linear")} pathLength="1" d="{poly(ys, 28, 6.1)}" fill="none" stroke="{GREEN}" stroke-opacity=".3" stroke-width="1.3"/>'
    for j, s in enumerate((12, 1, 4)):
        t = 9.4 + j * 3.8
        art += (f'<path class="d{" no" if j < 2 else ""}" {c.entra("traza", t, 3, None if j == 2 else t + 3.3, "linear")} pathLength="1" d="{poly(caminos[s], 28, 6.1)}" fill="none" stroke="{GREEN}" stroke-width="2.4"/>'
                + c.recorre(caminos[s], 28, 6.1, t, t + 3, GREEN, 4))
    card("card-acciones.svg", "Acciones y cripto", ["Análisis técnico y fundamental: RSI, soportes, valor", "justo y simulación de escenarios de precio."],
         ["Python", "Simulación GBM", "Streamlit"], GREEN, art, c.css)


def precios():
    """Llegan los precios, se ordenan solos y el cursor señala el más bajo."""
    c, art = Ciclo(16), ""
    for i, (n, w, a, b) in enumerate((("Tienda A", 210, 0, 1), ("Tienda B", 168, 1, 0), ("Tienda C", 236, 2, 2))):
        y, salto = 18 + b * 28, (a - b) * 28
        mueve = c._regla(f"0%,{c.pc(5.6)}{{transform:translateY({salto}px);animation-timing-function:cubic-bezier(.4,1.35,.5,1)}}{c.pc(6.8)},{c.pc(15.4)}{{transform:none}}to{{transform:translateY({salto}px)}}")
        r = f'x="122" y="{y}" width="{w}" height="18" rx="4"'
        art += (f'<g {mueve}>' + text(28, y + 13, n, 12, TEXT if b == 0 else SOFT, cls="m")
                + f'<rect class="i" {c.entra("crece", .5 + i * .9, 2)} {r} fill="#3a434e"/>'
                + (f'<rect {c.entra("fade", 7.2, .6)} {r} fill="{RED}"/>' if b == 0 else "") + "</g>")
    art += f'<g {c.entra("up", 8.2)}>' + text(300, 31, "← más barato", 11.5, RED, cls="m") + "</g>"
    art += f'<g class="no" {c.viaja([(8.8, 330, 92), (10, 250, 82), (11, 250, 82), (12, 270, 28)], 14.2)}>{PUNTERO}</g>'
    card("card-precios.svg", "Comparador de precios", ["Recoge ofertas de tres tiendas de Colombia y las", "compara por unidad de medida."],
         ["Web scraping", "SQLite", "Quarto"], RED, art, c.css)


def stack():
    """Herramientas a la izquierda y, a la derecha, el caballo de Muybridge (1887, dominio público) galopando en puntos.

    caballo.txt trae los 15 cuadros: «#» es sombra, «o» es luz y «.» es fondo."""
    grupos = [("Estadística", ["regresión, validación cruzada, PCA,", "muestreo y series de tiempo"]),
              ("Finanzas", ["backtesting walk-forward, perfil de", "volumen, VWAP, DCF y SEC EDGAR"]),
              ("Software", ["Python, R, SQL, TypeScript, Rust,", "Streamlit, Flask y Tauri"]),
              ("IA", ["LLM, Whisper, LSTM, MCP y n8n"])]
    w, h, p, x0 = 846, 336, 4, 322
    cuadros = [c.split("\n") for c in (OUT / "caballo.txt").read_text().strip().split("\n\n")]
    col, fil, n = (w - x0) // p, h // p, len(cuadros)
    dx, dy = 6, 4
    bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    dato = lambda c, y, x: c[y][x] if 0 <= y < len(c) and 0 <= x < len(c[0]) else "."

    def trazo(celda, filas, columnas):
        """Une las celdas seguidas de cada fila; cada una es un cuadrito de 3 px separado 1 px del siguiente."""
        d = []
        for y in range(filas):
            ant = None
            for x in range(columnas):
                if celda(y, x):
                    d.append(f"M{x0 + x * p} {y * p + 1.5}h3" if ant is None else f"m{(x - ant) * p - 3} 0h3")
                    ant = x
        return "".join(d)

    suelo = 78
    # el fondo: trama más cerrada hacia abajo y deshecha en el borde que toca el texto
    fondo = trazo(lambda y, x: y < suelo and (bayer[y % 4][x % 4] + .5) / 16 < (.26 + .24 * y / fil) * min(1, (x + 2) / 26), fil, col)
    cuerpo = f'<path d="{fondo}" stroke="{TEXT}" stroke-width="3"/>'
    for i, c in enumerate(cuadros):
        sombra = []
        for y in range(len(c)):
            for m in re.finditer("[#o]+", c[y]):
                sombra.append(f"M{x0 + (m.start() + dx) * p - 1} {(y + dy) * p - 1}h{(m.end() - m.start()) * p + 1}v{p + 1}h{-(m.end() - m.start()) * p - 1}z")
        luz = trazo(lambda y, x: dato(c, y - dy, x - dx) == "o", fil, col)
        cuerpo += (f'<g class="f{"" if i else " f0"}" style="animation-delay:{(i - n) * .09:.2f}s"><path d="{"".join(sombra)}" fill="{BG}"/>'
                   f'<path d="{luz}" stroke="{TEXT}" stroke-width="3"/></g>')
    # el suelo corre hacia la izquierda, de cuadrito en cuadrito
    rnd, largo = random.Random(5), 160
    piso = [[rnd.random() < d for _ in range(largo)] for d in (.85, .5, .3, .2, .12, .07)]
    tira = trazo(lambda y, x: y >= suelo and piso[y - suelo][x % largo], fil, col + largo)
    cuerpo += f'<clipPath id="s"><path d="M{x0} 0H{w}V{h}H{x0}z"/></clipPath><g clip-path="url(#s)"><path class="v" d="{tira}" stroke="{TEXT}" stroke-width="3"/></g>'
    y = 52
    for nombre, lineas in grupos:
        cuerpo += text(32, y, nombre, 19, weight=700) + "".join(text(32, y + 23 + i * 19, s, 14, SOFT) for i, s in enumerate(lineas))
        y += 77 if len(lineas) > 1 else 58
    css = (f".f{{opacity:0;animation:f {n * .09:.2f}s step-end infinite}}.f0{{opacity:1}}@keyframes f{{0%{{opacity:1}}{100 / n:.3f}%,to{{opacity:0}}}}"
           f".v{{animation:v 1.8s steps({largo}) infinite}}@keyframes v{{to{{transform:translateX({-largo * p}px)}}}}")
    svg("stack.svg", w, h, "Herramientas: " + "; ".join(f"{a}: {' '.join(b)}" for a, b in grupos) + ". Un caballo galopa dibujado con puntos.", cuerpo, css)


if __name__ == "__main__":
    for draw in (header, niveles, autobroll, lafe, datajam, lstm, gbm, precios, stack):
        draw()
