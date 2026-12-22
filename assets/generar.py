"""Dibuja los SVG animados del perfil:  pip install fonttools && python assets/generar.py

El texto va convertido a trazos (GitHub no deja cargar fuentes) y el movimiento es un resorte
calculado aquí, como los de Framer Motion. Cada pieza sale en versión clara y oscura.
"""
import math
import random
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent
ROJO, NEGRO = "#ff4a1c", "#120d0b"
TEMAS = {"claro": ("#120d0b", "#6b625d", "#cfc8c3"), "oscuro": ("#f6f1ee", "#a39a95", "#4a423e")}


def resorte(rigidez=170, freno=17, puntos=36):
    """Curva linear() de un resorte de masa 1, hasta que se queda quieto."""
    w, z = math.sqrt(rigidez), freno / (2 * math.sqrt(rigidez))
    wd = w * math.sqrt(1 - z * z)
    fin = 5.5 / (z * w)
    f = lambda t: 1 - math.exp(-z * w * t) * (math.cos(wd * t) + z * w / wd * math.sin(wd * t))
    return "linear(" + ",".join(f"{f(fin * i / puntos):.3f}" for i in range(puntos)) + ",1)", fin


MUELLE, DUR = resorte()
SUAVE = resorte(120, 19)[0]
BASE = f""".r{{animation-timing-function:cubic-bezier(.2,1.3,.4,1);animation-timing-function:{MUELLE}}}
.s{{animation-timing-function:cubic-bezier(.2,.8,.2,1);animation-timing-function:{SUAVE}}}
.c{{transform-box:fill-box;transform-origin:center}}.b{{transform-box:fill-box;transform-origin:bottom}}.i{{transform-box:fill-box;transform-origin:left}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.no{{display:none}}}}"""


class Fuente:
    def __init__(self, archivo):
        f = TTFont(OUT / "fuentes" / archivo)
        self.g, self.m, self.w, self.u = f.getGlyphSet(), f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm

    def ancho(self, s, t):
        return sum(self.w[self.m[ord(c)]][0] for c in s) * t / self.u

    def letras(self, s, t, x, y):
        k = t / self.u
        for c in s:
            n = self.m[ord(c)]
            p = SVGPathPen(self.g, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
            self.g[n].draw(TransformPen(p, (k, 0, 0, -k, x, y)))
            if p.getCommands():
                yield p.getCommands()
            x += self.w[n][0] * k

    def __call__(self, s, t, x, y, color, extra="", fin=False):
        if fin:
            x -= self.ancho(s, t)
        return f'<path d="{"".join(self.letras(s, t, x, y))}" fill="{color}" {extra}/>'


TITULO, TEXTO = Fuente("titulo.ttf"), Fuente("texto.ttf")


def guardar(nombre, w, h, titulo, css, cuerpo):
    (OUT / f"{nombre}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(titulo)}">'
        f"<title>{escape(titulo)}</title><style>{BASE}{css}</style>{cuerpo}</svg>\n", encoding="utf-8")


def portada():
    w, h = 846, 340
    css = """.l{animation:l 1.1s both}@keyframes l{from{transform:translateY(190px)}}
.w{animation:w 12s infinite both}@keyframes w{0%{transform:translateY(64px)}6%,25%{transform:none}31%,to{transform:translateY(-64px)}}
.w1{animation-name:w1}@keyframes w1{0%{transform:none}19%,25%{transform:none}31%,94%{transform:translateY(-64px)}94.01%{transform:translateY(64px)}to{transform:none}}"""
    cuerpo = f'<clipPath id="a"><path d="M0 0H{w}V226H0Z"/></clipPath><clipPath id="b"><path d="M0 244H{w}V306H0Z"/></clipPath><path d="M0 0H{w}V{h}H0Z" fill="{ROJO}"/>'
    nombre = "Abraham Olaya"
    t = 790 / TITULO.ancho(nombre, 1)
    letras = "".join(f'<path class="l r" style="animation-delay:{i * .045:.3f}s" d="{d}" fill="{NEGRO}"/>'
                     for i, d in enumerate(TITULO.letras(nombre, t, 28, 178)))
    fija = "Estudio Estadística y hago"
    x = 30 + TITULO.ancho(fija + " ", 42)
    cosas = ["backtests", "modelos de valoración", "mapas de contratos", "programas de video"]
    ruedas = "".join(TITULO(c, 42, x, 288, "#fff", f'class="w s{" w1" if i == 0 else " no"}" style="animation-delay:{i * 3}s"') for i, c in enumerate(cosas))
    cuerpo += f'<g clip-path="url(#a)">{letras}</g>{TITULO(fija, 42, 30, 288, NEGRO)}<g clip-path="url(#b)">{ruedas}</g>'
    guardar("portada", w, h, f"{nombre}. {fija} {', '.join(cosas)}.", css, cuerpo)


def ordenes(tema):
    """Datos reales: src/validation/resultados_regimen.json, política sin_filtro, total de la muestra."""
    tinta, suave, linea = TEMAS[tema]
    total, llenas = 3601, 1208
    n, k, filas, paso = round(total / 10), round(llenas / 10), 8, 18.2
    css = """.p{animation:p 14s infinite both}
@keyframes p{0%,30%{transform:translate(var(--x),var(--y))}42%,92%{transform:none}to{transform:translate(var(--x),var(--y))}}
.f{animation:p 14s infinite both,f 14s infinite both}@keyframes f{0%,8%{fill:var(--g)}14%,96%{fill:#ff4a1c}to{fill:var(--g)}}
.t0{opacity:0;animation:t0 14s infinite both}@keyframes t0{0%,28%{opacity:1;transform:none}33%,93%{opacity:0;transform:translateY(-16px)}to{opacity:1;transform:none}}
.t1{animation:t1 14s infinite both}@keyframes t1{0%,36%{opacity:0;transform:translateY(16px)}44%,90%{opacity:1;transform:none}95%,to{opacity:0;transform:translateY(16px)}}"""
    mezcla = list(range(n))
    random.Random(7).shuffle(mezcla)
    inicio = lambda j: (8 + (j // filas) * (830 / 44), 104 + (j % filas) * paso)
    puntos = []
    for i, j in enumerate(mezcla):
        llena = i < k
        q = i if llena else i - k
        x = (8 if llena else 346) + q // filas * (paso if llena else 16.6)
        y, (x0, y0) = 104 + q % filas * paso, inicio(j)
        d = (x0 - 8) / 830 * .7
        puntos.append(f'<circle class="{"f" if llena else "p"} s" style="--x:{x0 - x:.1f}px;--y:{y0 - y:.1f}px;--g:{linea};animation-delay:{d:.2f}s" '
                      f'cx="{x:.1f}" cy="{y:.1f}" r="6.2" fill="{ROJO if llena else linea}"/>')
    rot = (f'<g class="t0 s">{TITULO("3.601 órdenes límite", 56, 0, 52, tinta)}{TEXTO("simuladas en 32 acciones durante 10 años", 19, 2, 80, suave)}</g>'
           f'<g class="t1 s">{TITULO("1.208", 56, 0, 52, ROJO)}{TEXTO("llegaron a comprarse", 19, 2, 80, suave)}'
           f'{TITULO("2.393", 56, 338, 52, tinta)}{TEXTO("esperaron un precio que no llegó a tiempo", 19, 340, 80, suave)}</g>')
    guardar(f"ordenes-{tema}", 846, 246, "De 3.601 órdenes límite simuladas, 1.208 se ejecutaron y 2.393 no. Cada punto son 10 órdenes.", css, rot + "".join(puntos))


def fila(nombre, tema, titulo, css, escena, raya=True):
    tinta, _s, linea = TEMAS[tema]
    guardar(f"{nombre}-{tema}", 846, 132, titulo, css,
            (f'<path d="M0 1H846" stroke="{linea}" stroke-width="2"/>' if raya else "")
            + TITULO(titulo, min(60, 440 / TITULO.ancho(titulo, 1)), 0, 88, tinta) + escena)


def serie(n, semilla, y, deriva, vol):
    rnd, out = random.Random(semilla), []
    for _ in range(n):
        out.append(y)
        y += deriva + rnd.gauss(0, vol)
    return out


def linea_de(ys, x0, dx):
    return "M" + "L".join(f"{x0 + i * dx:.1f} {v:.1f}" for i, v in enumerate(ys))


def contratos(tema):
    tinta, _s, linea = TEMAS[tema]
    rnd = random.Random(12)
    css = ".v{animation:v 7s infinite both}@keyframes v{0%,8%{transform:scaleY(var(--k))}24%,86%{transform:none}to{transform:scaleY(var(--k))}}"
    esc = ""
    for i in range(20):  # una barra por localidad: la raya es lo planeado y la barra, lo contratado
        plan = 34 + 18 * math.sin(i * .9) + rnd.uniform(-6, 6)
        real = plan * (1.75 if i in (4, 13) else rnd.uniform(.8, 1.15))
        x = 488 + i * 18
        esc += (f'<path class="v b s" style="--k:{plan / real:.2f};animation-delay:{i * .05:.2f}s" d="M{x} 118h11v{-real:.1f}h-11z" fill="{ROJO if i in (4, 13) else linea}"/>'
                f'<path d="M{x - 2} {118 - plan:.1f}h15" stroke="{tinta}" stroke-width="2.5"/>')
    fila("contratos", tema, "Contratos de Bogotá", css, esc, raya=False)


def lstm(tema):
    tinta, _s, linea = TEMAS[tema]
    ys = serie(46, 5, 92, -1.0, 4.2)
    css = """.v{animation:v 8s infinite both}@keyframes v{0%{transform:none}70%,88%{transform:translateX(198px)}to{transform:none}}
.q{animation:q 8s infinite both}@keyframes q{0%{opacity:0;transform:scale(0)}4%,90%{opacity:1;transform:none}96%,to{opacity:0;transform:scale(0)}}"""
    x0, dx = 488, 7.7
    esc = f'<path d="{linea_de(ys, x0, dx)}" fill="none" stroke="{tinta}" stroke-width="2.5" stroke-linejoin="round"/>'
    esc = f'<path class="v" style="animation-timing-function:linear" d="M488 14h116v106h-116z" fill="{linea}" fill-opacity=".55" transform="translate(0 0)"/>' + esc
    rnd = random.Random(3)
    for i in range(16, 46, 3):  # la ventana ve el pasado y propone el siguiente punto
        esc += f'<circle class="q c r" style="animation-delay:{max(0, (x0 + i * dx - 604) / 198 * 5.6):.2f}s" cx="{x0 + i * dx:.1f}" cy="{ys[i] + rnd.uniform(-9, 9):.1f}" r="5" fill="{ROJO}"/>'
    fila("lstm", tema, "Predicción con LSTM", css, esc)


def simulacion(tema):
    tinta, _s, linea = TEMAS[tema]
    css = ".v{stroke-dasharray:1;animation:v 7s infinite both}@keyframes v{0%{stroke-dashoffset:1}40%,88%{stroke-dashoffset:0;opacity:1}96%{stroke-dashoffset:0;opacity:0}to{stroke-dashoffset:1;opacity:0}}"
    esc = ""
    for s in range(18):
        ys = [max(8, min(126, v)) for v in serie(60, 40 + s, 68, (s - 8.5) * .1, 3.4)]
        uno = s == 6
        esc += f'<path class="v s" pathLength="1" style="animation-delay:{s * .05:.2f}s" d="{linea_de(ys, 488, 6)}" fill="none" stroke="{ROJO if uno else linea}" stroke-width="{3.5 if uno else 2}"/>'
    fila("simulacion", tema, "Acciones y cripto", css, esc + f'<circle cx="488" cy="68" r="5" fill="{tinta}"/>')


def precios(tema):
    tinta, suave, linea = TEMAS[tema]
    # (tienda, largo de la barra, puesto al llegar, puesto ya ordenado)
    datos = [("A", 226, 0, 1), ("B", 160, 1, 0), ("C", 278, 2, 2)]
    css = """.v{animation:v 6s infinite both}@keyframes v{0%,24%{transform:translateY(var(--y))}40%,88%{transform:none}to{transform:translateY(var(--y))}}
.h{animation:h 6s infinite both}@keyframes h{0%,36%{fill:var(--g)}42%,88%{fill:#ff4a1c}to{fill:var(--g)}}"""
    esc = ""
    for n, ancho, a, b in datos:
        y = 18 + b * 35
        esc += (f'<g class="v r" style="--y:{(a - b) * 35}px">{TEXTO("Tienda " + n, 17, 488, y + 20, suave)}'
                f'<path {"class=h" if b == 0 else ""} style="--g:{linea}" d="M568 {y}h{ancho}v27h{-ancho}z" fill="{ROJO if b == 0 else linea}"/></g>'.replace("class=h", 'class="h"'))
    fila("precios", tema, "Comparador de precios", css, esc)


def broll(tema):
    tinta, suave, linea = TEMAS[tema]
    css = """.v{animation:v 6s infinite both}@keyframes v{0%{transform:scale(0) rotate(-14deg)}12%,86%{transform:none}94%,to{transform:scale(0)}}
.h{animation:h 6s infinite both}@keyframes h{0%{opacity:.25}4%,90%{opacity:1}to{opacity:.25}}
.k{animation:k 6s linear infinite both}@keyframes k{0%{transform:none}70%,90%{transform:translateX(346px)}to{transform:none}}"""
    x, esc = 488, ""
    dibujos = [
        lambda a: f'<path d="M{a + 10} 58l22-27 13 15 9-9 17 21z" fill="{TEMAS["claro"][0]}"/><circle cx="{a + 62}" cy="26" r="6" fill="#fff"/>',
        lambda a: f'<circle cx="{a + 41}" cy="40" r="20" fill="{ROJO}"/><path d="M{a + 31} 45q10 10 20 0M{a + 34} 33v4M{a + 48} 33v4" stroke="#120d0b" stroke-width="3" fill="none" stroke-linecap="round"/>',
        lambda a: f'<path d="M{a + 32} 25l24 15-24 15z" fill="#fff"/>',
        lambda a: f'<path d="M{a + 12} 60V42h12v18zM{a + 30} 60V32h12v28zM{a + 48} 60V22h12v38z" fill="{ROJO}"/>']
    fondos = [ROJO, linea, NEGRO if tema == "claro" else "#6b625d", linea]
    for i, (pal, dib, fondo) in enumerate(zip(["Sube", "la gente", "el video", "y crece"], dibujos, fondos)):
        t = .15 + i * 1.02
        a = x + i * 89
        esc += (f'<g class="v c r" style="animation-delay:{t:.2f}s"><path d="M{a} 12h81v58h-81z" fill="{fondo}"/>{dib(a)}</g>'
                + TEXTO(pal, 17, a, 98, tinta, f'class="h" style="animation-delay:{t:.2f}s"'))
    esc += f'<path d="M488 116h352" stroke="{linea}" stroke-width="4"/><circle class="k" cx="490" cy="116" r="7" fill="{ROJO}"/>'
    fila("broll", tema, "auto-broll", css, esc)


def lafe(tema):
    tinta, suave, linea = TEMAS[tema]
    css = """.v{animation:v 5s infinite both}@keyframes v{0%{transform:translateY(20px) scale(.6);opacity:0}9%,88%{transform:none;opacity:1}95%,to{transform:translateY(-12px);opacity:0}}
.o{animation:o .46s ease-in-out infinite alternate}@keyframes o{from{transform:scaleY(.18)}}"""
    # un muñeco que habla y los subtítulos que salen palabra por palabra
    esc = (f'<path d="M488 124v-52a46 46 0 0 1 92 0v52z" fill="{ROJO}"/><circle cx="518" cy="66" r="6" fill="{NEGRO}"/><circle cx="550" cy="66" r="6" fill="{NEGRO}"/>'
           f'<ellipse class="o c" cx="534" cy="92" rx="15" ry="11" fill="{NEGRO}"/>')
    x = 598
    for i, (pal, col) in enumerate((("CADA", tinta), ("PALABRA", ROJO), ("A SU", tinta), ("TIEMPO", tinta))):
        px, py = (x if i % 2 == 0 else x + TITULO.ancho(("CADA ", "", "A SU ")[i - 1], 42)), 62 + i // 2 * 46
        esc += TITULO(pal, 42, px, py, col, f'class="v c r" style="animation-delay:{.2 + i * .42:.2f}s"')
    fila("lafe", tema, "LaFe Tool", css, esc)


if __name__ == "__main__":
    portada()
    for t in TEMAS:
        for dibujar in (ordenes, contratos, lstm, simulacion, precios, broll, lafe):
            dibujar(t)
