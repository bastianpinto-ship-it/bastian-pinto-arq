#!/usr/bin/env python3
"""Láminas técnicas A1 de la balsa-jaula cuadrada de acero 30x30 m (detalle tipo zoom).

Uso: python lamina_jaula30.py <carpeta salmoneras>
Lee  iso/06_jaula_30x30_para_lamina.png y balsas_jaula_chile.3dm (de salmoneras.py).
Genera lamina_jaula_30x30_01_general.png, ..._02_detalles.png, lamina_jaula_30x30.pdf
y agrega al .3dm las capas 11-14 con el dibujo 2D a escala real (metros).
Fuentes y marca [I] (interpretado): ver README.md.
"""
import math, os, sys, textwrap
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle
from matplotlib.backends.backend_pdf import PdfPages
import rhino3dm as r3

BASE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..")
A1 = (841, 594)
plt.rcParams.update({"font.family": "Inter", "hatch.linewidth": 0.3})
ACENTO = "#c8452c"
TINTA = "#1a1a1a"
GRIS = "#6b6b6b"

EST = {  # nombre: (grosor pt, color, tipo de línea)
    "acero": (1.3, TINTA, "-"),
    "fino": (0.55, TINTA, "-"),
    "muy_fino": (0.3, "#555555", "-"),
    "oculta": (0.5, "#555555", (0, (4, 2))),
    "eje": (0.35, "#555555", (0, (10, 2, 2, 2))),
    "agua": (0.8, "#3a7ca5", "-"),
    "pecera": (1.0, "#2f5d62", (0, (6, 1.6))),
    "lobera": (1.0, "#8a3b2a", (0, (9, 2, 1.6, 2))),
    "pajarera": (0.9, "#4a4a4a", (0, (1.4, 1.4))),
    "fondeo": (0.8, "#6b5b3e", "-"),
    "cota": (0.35, "#333333", "-"),
    "corte": (1.5, "#000000", (0, (14, 3, 2, 3))),
    "problema": (0.6, ACENTO, "-"),
}
AGUA_FILL = "#dfeaf0"
ACERO_FILL = "#bfc3c7"
PASILLO_FILL = "#ddd8cc"
FLOT_FILL = "#f4f4f0"
SED_FILL = "#b9a98c"


def num(v, d=2):
    return f"{v:.{d}f}".replace(".", ",")


# ======================================================================= vistas
class Vista:
    def __init__(s, titulo, escala, origen, plano, capa):
        s.titulo, s.escala, s.o = titulo, escala, np.array(origen, float)
        s.k = 1000.0 / escala          # mm de lámina por metro
        s.plano, s.capa, s.prims = plano, capa, []

    def P(s, pts):
        return s.o + np.asarray(pts, float) * s.k

    def linea(s, pts, est="fino"):
        s.prims.append(("linea", np.asarray(pts, float), est))

    def poli(s, pts, fc="none", est="fino", hatch=None, alpha=1.0):
        s.prims.append(("poli", np.asarray(pts, float), est, fc, hatch, alpha))

    def rect(s, u0, v0, u1, v1, **kw):
        s.poli([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], **kw)

    def circ(s, c, r, n=40, **kw):
        s.poli([(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)], **kw)

    def texto(s, p, txt, h=2.0, ha="left", va="center", rot=0, color=TINTA, peso="normal", dmm=(0, 0)):
        s.prims.append(("texto", np.asarray(p, float), txt, h, ha, va, rot, color, peso, np.asarray(dmm, float)))

    def cota(s, p1, p2, off, txt=None, h=1.9):
        s.prims.append(("cota", np.asarray(p1, float), np.asarray(p2, float), off, txt, h))

    def liderA(s, p, xy, txt, h=1.9, color=TINTA):
        s.lider(p, np.asarray(xy, float) - s.P(p), txt, h, color)

    def lider(s, p, dmm, txt, h=1.9, color=TINTA):
        s.prims.append(("lider", np.asarray(p, float), np.asarray(dmm, float), txt, h, color))

    def marca(s, p, n, dmm=(0, 0)):
        s.prims.append(("marca", np.asarray(p, float), str(n), np.asarray(dmm, float)))


def fs(h):           # alto de texto en mm -> tamaño de letra en pt
    return h / 0.3528 / 0.72


def dibujar(ax, V):
    for pr in V.prims:
        k = pr[0]
        if k == "linea":
            q = V.P(pr[1]); lw, c, ls = EST[pr[2]]
            ax.plot(q[:, 0], q[:, 1], lw=lw, color=c, ls=ls, solid_capstyle="butt", zorder=4)
        elif k == "poli":
            q = V.P(pr[1]); est, fc, hatch, alpha = pr[2], pr[3], pr[4], pr[5]
            if est:
                lw, c, ls = EST[est]
            else:
                lw, c, ls = 0, "none", "-"
            ax.add_patch(Polygon(q, closed=True, fc=fc, ec=c, lw=lw, ls=ls, hatch=hatch, alpha=alpha,
                                 zorder=3 if fc != "none" else 4))
        elif k == "texto":
            _, p, txt, h, ha, va, rot, color, peso, d = pr
            q = V.P(p) + d
            ax.text(q[0], q[1], txt, fontsize=fs(h), ha=ha, va=va, rotation=rot, color=color, weight=peso,
                    zorder=6, linespacing=1.25)
        elif k == "cota":
            _, p1, p2, off, txt, h = pr
            a, b = V.P(p1), V.P(p2); d = b - a; L = np.linalg.norm(d); d = d / L
            n = np.array([-d[1], d[0]])
            a2, b2 = a + n * off, b + n * off
            lw, c, ls = EST["cota"]
            for (p, q) in ((a + n * math.copysign(1.0, off), a2 + n * math.copysign(1.5, off)),
                           (b + n * math.copysign(1.0, off), b2 + n * math.copysign(1.5, off))):
                ax.plot([p[0], q[0]], [p[1], q[1]], lw=lw, color=c, zorder=5)
            ax.plot([a2[0] - d[0] * 1.5, b2[0] + d[0] * 1.5], [a2[1] - d[1] * 1.5, b2[1] + d[1] * 1.5], lw=lw, color=c, zorder=5)
            t = (d + n) / math.sqrt(2) * 1.1
            for q in (a2, b2):
                ax.plot([q[0] - t[0], q[0] + t[0]], [q[1] - t[1], q[1] + t[1]], lw=0.9, color=c, zorder=5)
            if txt is None:
                txt = num(np.linalg.norm(np.asarray(p2) - np.asarray(p1)))
            ang = math.degrees(math.atan2(d[1], d[0]))
            if ang > 90.1 or ang < -89.9:
                ang += 180
            m = (a2 + b2) / 2 + n * math.copysign(1.0, off) * (h * 0.75 + 0.4)
            ax.text(m[0], m[1], txt, fontsize=fs(h), ha="center", va="center", rotation=ang, color=c, zorder=6,
                    bbox=dict(fc="white", ec="none", pad=0.4))
        elif k == "lider":
            _, p, dmm, txt, h, color = pr
            a = V.P(p); b = a + dmm; sgn = 1 if dmm[0] >= 0 else -1
            c2 = b + np.array([2.0 * sgn, 0])
            ax.plot([a[0], b[0], c2[0]], [a[1], b[1], c2[1]], lw=0.35, color="#333333", zorder=5)
            ax.add_patch(Circle(a, 0.45, fc="#333333", ec="none", zorder=5))
            ax.text(c2[0] + 0.8 * sgn, c2[1], txt, fontsize=fs(h), ha="left" if sgn > 0 else "right", va="center",
                    color=color, zorder=6, linespacing=1.25)
        elif k == "marca":
            _, p, n, dmm = pr
            a = V.P(p); c = a + dmm
            if np.linalg.norm(dmm) > 0:
                ax.plot([a[0], c[0]], [a[1], c[1]], lw=0.6, color=ACENTO, zorder=7)
                ax.add_patch(Circle(a, 0.6, fc=ACENTO, ec="none", zorder=7))
            ax.add_patch(Circle(c, 2.6, fc=ACENTO, ec="white", lw=0.8, zorder=8))
            ax.text(c[0], c[1] - 0.1, n, fontsize=fs(2.6), ha="center", va="center", color="white", weight="bold", zorder=9)


def titulo_vista(ax, x, y, n, titulo, escala):
    ax.add_patch(Circle((x + 4.5, y), 4.5, fc=TINTA, ec="none", zorder=6))
    ax.text(x + 4.5, y - 0.2, n, fontsize=fs(3.6 if len(n) <= 2 else 2.6), ha="center", va="center", color="white", weight="bold", zorder=7)
    ax.text(x + 12, y + 1.6, titulo, fontsize=fs(3.6), ha="left", va="center", weight="bold", color=TINTA)
    if escala:
        ax.text(x + 12, y - 3.4, f"ESC. 1:{escala}", fontsize=fs(2.2), ha="left", va="center", color=GRIS)
        k = 1000 / escala
        cands = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100]
        L = min(cands, key=lambda c: abs(c * k - 40))
        x0 = x + 40; y0 = y - 4.6
        for i in range(5):
            ax.add_patch(Rectangle((x0 + i * L * k / 5, y0), L * k / 5, 1.6, fc=TINTA if i % 2 == 0 else "white",
                                   ec=TINTA, lw=0.4, zorder=6))
        ax.text(x0, y0 + 3.2, "0", fontsize=fs(1.7), ha="center", color=GRIS)
        ax.text(x0 + L * k, y0 + 3.2, f"{num(L, 0 if L >= 1 else 1)} m", fontsize=fs(1.7), ha="center", color=GRIS)
    else:
        ax.text(x + 12, y - 3.4, "SIN ESCALA", fontsize=fs(2.2), ha="left", va="center", color=GRIS)


def hoja(titulo_lamina, n_lam):
    fig = plt.figure(figsize=(A1[0] / 25.4, A1[1] / 25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, A1[0]); ax.set_ylim(0, A1[1]); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((8, 8), A1[0] - 16, A1[1] - 16, fc="none", ec=TINTA, lw=1.4))
    ax.add_patch(Rectangle((10, 10), A1[0] - 20, A1[1] - 20, fc="none", ec=TINTA, lw=0.4))
    # rótulo
    x0, y0, w, h = 560, 12, 269, 48
    ax.add_patch(Rectangle((x0, y0), w, h, fc="white", ec=TINTA, lw=0.8, zorder=5))
    for yy in (y0 + 30, y0 + 15):
        ax.plot([x0, x0 + w], [yy, yy], lw=0.4, color=TINTA, zorder=6)
    for xx in (x0 + 95, x0 + 170, x0 + 220):
        ax.plot([xx, xx], [y0, y0 + 15], lw=0.4, color=TINTA, zorder=6)
    tz = dict(zorder=8)
    ax.text(x0 + 3, y0 + 42, "CATÁLOGO DE BALSAS-JAULA SALMONERAS DE CHILE", fontsize=fs(2.4), color=GRIS, va="center", **tz)
    ax.text(x0 + 3, y0 + 35, titulo_lamina, fontsize=fs(3.4), weight="bold", va="center", **tz)
    ax.text(x0 + 3, y0 + 25.5, "Balsa-jaula cuadrada de acero galvanizado 30 × 30 m, en módulo", fontsize=fs(2.3), va="center", **tz)
    ax.text(x0 + 3, y0 + 19.5, "Medidas con fuente en la ficha y el README · [I] = interpretado, sin fuente directa", fontsize=fs(2.0),
            va="center", color=GRIS, **tz)
    cel = [("AUTOR", "Bastián Pinto Gallardo"), ("FECHA", "diciembre 2026"), ("ESCALAS", "indicadas · A1"),
           ("LÁMINA", f"{n_lam:02d} / 02")]
    xs = [x0, x0 + 95, x0 + 170, x0 + 220]
    for (et, val), xx in zip(cel, xs):
        ax.text(xx + 2.5, y0 + 11, et, fontsize=fs(1.6), color=GRIS, va="center", **tz)
        ax.text(xx + 2.5, y0 + 5, val, fontsize=fs(2.3), weight="bold" if et == "LÁMINA" else "normal", va="center", **tz)
    return fig, ax


def leyenda(ax, x, y):
    ax.text(x, y + 40, "LEYENDA", fontsize=fs(2.6), weight="bold", va="center")
    items = [("acero", "estructura de acero (corte)"), ("pecera", "red pecera"), ("lobera", "red lobera y cerco lobero"),
             ("pajarera", "red pajarera"), ("fondeo", "fondeo: cabo, cadena"), ("agua", "nivel del mar ±0,00"),
             ("oculta", "elemento oculto"), ("corte", "línea de corte")]
    for i, (est, txt) in enumerate(items):
        cx = x + (i // 4) * 120; cy = y + 31 - (i % 4) * 7.5
        lw, c, ls = EST[est]
        ax.plot([cx, cx + 14], [cy, cy], lw=lw, color=c, ls=ls)
        ax.text(cx + 17, cy, txt, fontsize=fs(2.0), va="center")
    cx = x + 240; cy = y + 31
    ax.add_patch(Circle((cx + 3, cy), 2.6, fc=ACENTO, ec="white", lw=0.8))
    ax.text(cx + 3, cy - 0.1, "1", fontsize=fs(2.6), ha="center", va="center", color="white", weight="bold")
    ax.text(cx + 8, cy, "problema actual (ver lista)", fontsize=fs(2.0), va="center")
    ax.add_patch(Circle((cx + 3, cy - 7.5), 1.3, fc="white", ec=TINTA, lw=0.6))
    ax.plot([cx + 1.7, cx + 4.3], [cy - 7.5, cy - 7.5], lw=0.6, color=TINTA)
    ax.text(cx + 8, cy - 7.5, "unión articulada (bisagra)", fontsize=fs(2.0), va="center")
    ax.add_patch(Rectangle((cx, cy - 17), 6, 4, fc=FLOT_FILL, ec=TINTA, lw=0.5, hatch="...."))
    ax.text(cx + 8, cy - 15, "flotador PE con relleno EPS", fontsize=fs(2.0), va="center")
    ax.add_patch(Rectangle((cx, cy - 24.5), 6, 4, fc=SED_FILL, ec=TINTA, lw=0.5, hatch="xx"))
    ax.text(cx + 8, cy - 22.5, "sedimento orgánico acumulado", fontsize=fs(2.0), va="center")


def bloque_texto(ax, x, y, ancho_car, lineas, h=2.0, color=TINTA, peso="normal", interlinea=1.45, zorder=3):
    """Escribe párrafos con ajuste de línea; devuelve la y final."""
    for par in lineas:
        for ln in textwrap.wrap(par, ancho_car) or [""]:
            ax.text(x, y, ln, fontsize=fs(h), va="top", color=color, weight=peso, zorder=zorder)
            y -= h * interlinea
    return y


# ======================================================================= geometría base (m)
L, W = 30.0, 2.5                    # red y pasillo [I ancho]
Hh = L / 2                           # semilado
ZP, BAR, CER = 0.6, 1.0, 2.5         # cubierta [I], baranda [AKVA], cerco [SEA-P]
PROF, PEND = 20.0, 30.0              # prof. total red [vLex] (incl. fondo [I]), pendiente fondo [SMA-M]
HC = Hh * math.tan(math.radians(PEND))   # alto del cono
ZW = -(PROF - HC)                    # fin de paños verticales
LOB = PROF + 5                       # lobera [SEA-I]
HPAJ = 6.0                           # alto poste pajarero [I]
FONDO = 40.0                         # profundidad [I]
ZTOP = ZP + BAR


def carpa(u_borde, z_borde, z_apice, n=12):
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((u_borde * (1 - t), z_borde + (z_apice - z_borde) * (1 - (1 - t) ** 1.6)))
    return pts


# --------------------------------------------------------------- planos para el .3dm (dibujo a escala real)
def plano_xy(X0, Y0):
    return lambda u, v: (X0 + u, Y0 + v, 0.0)


def plano_xz(X0, Y0, Z0=0.0):
    return lambda u, v: (X0 + u, Y0, Z0 + v)


# ======================================================================= LÁMINA 1
def vista_planta():
    V = Vista("PLANTA", 250, (142, 458), plano_xy(320, 120), "11_lamina_planta")
    V.rect(-24, -24, 24, 24, fc=AGUA_FILL, est=None, alpha=0.6)
    V.rect(-Hh - W, -Hh - W, Hh + W, Hh + W, fc=PASILLO_FILL, est="acero")
    V.rect(-Hh, -Hh, Hh, Hh, fc="#eef4f7", est="acero")
    # flotadores ocultos bajo los pasillos (misma lógica que salmoneras.py)
    def flot(x0, y0, x1, y1, eje_x):
        Lg = (x1 - x0) if eje_x else (y1 - y0); n = max(1, int(Lg // 4.0))
        for i in range(n):
            t = (x0 if eje_x else y0) + (i + 0.5) * Lg / n
            if eje_x:
                V.rect(t - 0.5, y0 + 0.1, t + 0.5, y1 - 0.1, est="oculta")
            else:
                V.rect(x0 + 0.1, t - 0.5, x1 - 0.1, t + 0.5, est="oculta")
    flot(-Hh - W, -Hh - W, Hh + W, -Hh, True); flot(-Hh - W, Hh, Hh + W, Hh + W, True)
    flot(-Hh - W, -Hh, -Hh, Hh, False); flot(Hh, -Hh, Hh + W, Hh, False)
    # postes del cerco (exterior) y postes de red (interior) c/3 m [I]
    for i in range(12):
        t = -Hh - W + i * (L + 2 * W) / 12
        for (u, v) in ((t, -Hh - W), (Hh + W, t), (-t, Hh + W), (-Hh - W, -t)):
            V.circ((u, v), 0.22, n=10, fc=TINTA, est=None)
    for i in range(10):
        t = -Hh + i * L / 10
        for (u, v) in ((t, -Hh), (Hh, t), (-t, Hh), (-Hh, -t)):
            V.circ((u, v), 0.18, n=10, fc="white", est="muy_fino")
    # red pajarera: pliegues de la carpa y anillos
    for (a, b) in ((-Hh, -Hh), (Hh, -Hh), (Hh, Hh), (-Hh, Hh)):
        V.linea([(a, b), (0, 0)], "pajarera")
    for f in (0.66, 0.33):
        V.rect(-Hh * f, -Hh * f, Hh * f, Hh * f, est="pajarera")
    V.circ((0, 0), 0.7, fc="white", est="fino"); V.circ((0, 0), 0.12, fc=TINTA, est=None)
    # bisagras en los nudos
    for su in (-1, 1):
        for sv in (-1, 1):
            for uu in (Hh, Hh + W - 0.07):
                c = (su * uu, sv * Hh)
                V.circ(c, 0.38, n=16, fc="white", est="fino"); V.linea([(c[0] - 0.38, c[1]), (c[0] + 0.38, c[1])], "fino")
    # fondeo: salidas desde las esquinas [I disposición]
    for su in (-1, 1):
        for sv in (-1, 1):
            V.linea([(su * (Hh + W), sv * (Hh + 1.25)), (su * (Hh + W + 5.5), sv * (Hh + 1.25))], "fondeo")
            V.linea([(su * (Hh + 1.25), sv * (Hh + W)), (su * (Hh + 1.25), sv * (Hh + W + 5.5))], "fondeo")
    # línea de corte A-A
    V.linea([(-23, 0), (-19, 0)], "corte"); V.linea([(19, 0), (23, 0)], "corte")
    for su in (-1, 1):
        V.linea([(su * 21, 0), (su * 21, 2.2)], "acero")
        V.poli([(su * 21 - 0.55, 2.0), (su * 21 + 0.55, 2.0), (su * 21, 3.1)], fc=TINTA, est=None)
        V.texto((su * 22.6, 2.4), "A", h=3.2, ha="center", peso="bold")
    # cotas
    V.cota((-Hh - W, Hh + W), (Hh + W, Hh + W), 14)
    V.cota((-Hh, Hh + W), (Hh, Hh + W), 7)
    V.cota((Hh + W, -Hh), (Hh + W, -Hh - W), 6)
    V.cota((Hh + W, Hh - 12), (Hh + W, Hh), 6, txt="≈ 4,00 [I]")
    # rótulos
    V.lider((0, -Hh - W / 2), (14, -16), "pasillo perimetral 2,50 [I]\nparrilla de acero (ver D1)")
    V.lider((-Hh - W / 2, -7.75), (-10, -22), "flotadores PE bajo el pasillo\n(ocultos, c/ ≈ 4 m [I])")
    V.lider((Hh, -Hh), (14, -10), "unión articulada en el nudo\n(bisagra, ver D2)")
    V.lider((0, 0), (25, -24), "poste y flotador central\nde la red pajarera [I]")
    V.lider((-7, 7), (-28, 33), "red pajarera: pliegues de la carpa")
    V.lider((-Hh - W, 8), (-10, 2), "cerco lobero:\npostes c/ 3 m [I]")
    V.lider((Hh + W + 5.5, -Hh - 1.25), (6, -9), "al fondeo (ver D4)")
    V.texto((0, 4), "RED PECERA 30 × 30", h=2.2, ha="center", color=GRIS)
    return V


def vista_corte():
    V = Vista("CORTE A-A", 250, (205, 250), plano_xz(320, 200), "12_lamina_corte")
    U = 38
    V.rect(-U, -FONDO, U, 0, fc=AGUA_FILL, est=None, alpha=0.55)
    V.rect(-U, -FONDO - 3, U, -FONDO, fc="#e6dfd2", est=None, hatch="////")
    V.linea([(-U, -FONDO), (U, -FONDO)], "fino")
    # sedimento acumulado (espesor exagerado x3) [I forma]
    sed = [(u, -FONDO + 1.4 * (1 - (u / 24) ** 2)) for u in np.linspace(-24, 24, 41)]
    V.poli(sed + [(24, -FONDO), (-24, -FONDO)], fc=SED_FILL, est="fino", hatch="xx")
    V.linea([(-U, 0), (U, 0)], "agua")
    V.poli([(-30, 0), (-29.2, 1.1), (-30.8, 1.1)], fc="#3a7ca5", est=None)
    V.texto((-30, 1.7), "NMM ±0,00", h=1.8, ha="center", va="bottom", color="#3a7ca5")
    for s in (-1, 1):
        ui, uo = s * Hh, s * (Hh + W)
        V.rect(min(ui, uo), ZP - 0.04, max(ui, uo), ZP, fc=TINTA, est=None)               # parrilla
        V.rect(min(ui, uo) + 0.1, -0.64, max(ui, uo) - 0.1, 0.36, fc=FLOT_FILL, est="fino", hatch="....")  # flotador
        V.linea([(uo, ZP), (uo, ZP + CER)], "acero")                                     # poste cerco
        V.linea([(uo, ZP), (uo, ZP + CER)], "lobera")
        V.linea([(ui, ZP), (ui, ZTOP)], "acero")                                         # poste de red
        V.linea([(uo, 0), (uo, -LOB), (0, -LOB)], "lobera")
        V.linea([(ui, ZTOP), (ui, ZW), (0, -PROF)], "pecera")
        V.linea(carpa(ui, ZTOP, HPAJ), "pajarera")
        # fondeo hasta el corte de la vista
        V.linea([(uo, 0.0), (s * 34.5, 0.0)], "fondeo")
        V.linea([(s * 34.5, -0.9), (s * 35.1, 0.4), (s * 35.5, -0.4), (s * 36.1, 0.9)], "fino")
    V.rect(-0.7, -0.4, 0.7, 0.4, fc=FLOT_FILL, est="fino", hatch="....")
    V.linea([(0, 0.4), (0, HPAJ)], "acero")
    V.linea([(0, 8.5), (0, -FONDO - 1)], "eje")
    # lastre [I]
    for s in (-1, 1):
        V.rect(s * Hh - 0.4, ZW - 0.9, s * Hh + 0.4, ZW - 0.1, fc=TINTA, est=None)
    V.rect(-0.45, -PROF - 1.0, 0.45, -PROF - 0.1, fc=TINTA, est=None)
    # cotas
    V.cota((-Hh, ZP + CER), (Hh, ZP + CER), 16)
    V.cota((-Hh - W, ZP + CER), (Hh + W, ZP + CER), 24)
    V.cota((-Hh - W, 0), (-Hh - W, -LOB), -30, txt=f"{num(LOB)} red lobera")
    V.cota((-Hh, 0), (-Hh, -PROF), -16, txt=f"{num(PROF)} red pecera (total)")
    V.cota((-Hh, 0), (-Hh, ZW), -6, txt=num(-ZW))
    V.cota((-U + 2, 0), (-U + 2, -FONDO), -6, txt=f"{num(FONDO)} [I]")
    V.cota((Hh + W, 0), (Hh + W, ZP + CER), 12, txt=num(ZP + CER))
    V.cota((Hh + W, 0), (Hh + W, ZP), 5, txt=num(ZP))
    V.cota((4, 0), (4, HPAJ), 10, txt=f"{num(HPAJ)} [I]")
    # rótulos
    V.lider((Hh * 0.5, (ZTOP + HPAJ) / 2 + 1.1), (20, 18), "red pajarera, malla 2,5\"–4\"")
    V.lider((Hh + W, ZP + 2.0), (22, 6), "cerco lobero 2,50 sobre el pasillo")
    V.lider((Hh + 1.25, 0.0), (22, -3), "flotador PE bajo el pasillo (ver D1)")
    V.lider((Hh, -9), (30, 0), "red pecera, malla 1\"–2\"")
    V.lider((7.5, -PROF + HC / 2), (40, -6), f"fondo cónico > {int(PEND)}°")
    V.lider((Hh + W, -18), (22, -4), "red lobera, malla 10\",\ncerrada abajo")
    V.lider((Hh, ZW - 0.5), (40, -12), "lastre en esquinas y vértice [I]")
    V.lider((0, 3.5), (-26, 8), "poste pajarero sobre flotador [I]")
    V.lider((-14, -FONDO + 1.1), (-6, 14), "acumulación de alimento no consumido\ny fecas (espesor exagerado)")
    V.texto((36.5, 0.0), "a boya y muerto\n(ver D4)", h=1.7, ha="left", va="center", color=GRIS)
    V.texto((-36.5, 0.0), "", h=1.7)
    # problemas
    V.marca((Hh, -5.5), 1, (7, 0))
    V.marca((-Hh - W, -14), 2, (-7, 0))
    V.marca((30, 0), 3, (0, 7))
    V.marca((-Hh, -3), 4, (7, 0))
    V.marca((-9, -FONDO + 0.6), 5, (0, 9))
    V.marca((8, -FONDO + 1.0), 6, (0, 9))
    return V


FICHA = [
    ("Tipo", "Balsa-jaula cuadrada de acero, unida en módulo con otras jaulas", "FAO"),
    ("Red pecera", "30 × 30 m; profundidad total 20 m (15–20 m en proyectos chilenos)", "vLex · SEA-P · SMA-M"),
    ("Fondo de red", "Cónico, pendiente mayor a 30°", "SMA-M"),
    ("Volumen", "18.000 m³ declarado (30×30×20); ≈ 12.800 m³ con el fondo cónico del modelo", "vLex · [I]"),
    ("Malla pecera", "1\" a 2\" según la talla del pez", "SEA-P · SMA-M"),
    ("Pasillo", "2,50 m (el fabricante ofrece 1,1 a 3,0 m)", "[I] · AKVA"),
    ("Parrilla", "Dentada 25×5 a 38×5 mm, o plancha estampada de 2–3 mm", "AKVA"),
    ("Vigas", "Perfil canal 100×50×5 a 200×70×6 mm", "AKVA"),
    ("Acero", "A36 / A572 galvanizado en caliente; vida útil > 10 años", "AKVA · FAO"),
    ("Uniones", "Bisagras de goma moldeada o nylon, Ø 35–50 mm", "AKVA"),
    ("Flotadores", "PE rotomoldeado o soplado, relleno EPS; Ø 1,0 m c/ ≈ 4 m", "AKVA · [I]"),
    ("Baranda", "1,00 m, con gancho para la red", "AKVA"),
    ("Red lobera", "Malla 10\"; 5 m más profunda que la pecera; separadores c/ 4 jaulas", "SEA-I · SEA-P · FIPA"),
    ("Cerco lobero", "2,50 m sobre el pasillo perimetral", "SEA-P"),
    ("Red pajarera", "Malla 2,5\" a 4\"; carpa con poste central de 6 m", "SEA-I · SEA-P · [I]"),
    ("Fondeo", "Boyas 1.500 / 2.000 L, cadena 32 mm, muertos 8 t / 2 × 12 t", "SMA-M"),
    ("Profundidad", "40 m en el dibujo", "[I]"),
]

PROBLEMAS = [
    ("Escape por rotura de la red pecera",
     "Una rotura en la red deja salir los peces. Calbuco, 2025: unos 42.000 salmones coho escaparon de dos jaulas "
     "de Marine Farm por una rotura en la red; la fiscalía investiga si la causaron terceros. Se recapturó el 3 %.",
     "BioBioChile, 7 oct 2025"),
    ("Lobos marinos en la red lobera",
     "El lobo marino común entra por puntos flojos o rotos de la red antidepredadores. Por eso la lobera se tensa "
     "con tensores y se revisa a diario, y el cerco impide que suba al pasillo. La industria reportó 26 lobos y "
     "8.562 salmones muertos en interacciones.",
     "Subpesca, informe FIPA sobre lobo marino"),
    ("Falla del fondeo en temporales",
     "Un viento de alta intensidad dañó el sistema de soporte de las balsas-jaula y las hundió: Blumar, centro "
     "Caicura (Hualaihué), junio 2020, 16 de 18 jaulas afectadas, con 875.144 salmones en el centro.",
     "BioBioChile, 28 jun 2020"),
    ("Fouling: incrustaciones en la red",
     "Ascidias, poliquetos, algas, bivalvos e hidrozoos cierran la malla: baja el flujo de agua y el oxígeno, "
     "suma peso, quita flotabilidad y cambia las cargas de fondeo. Controlarlo cuesta 5–10 % del costo de producción.",
     "IFOP para Subpesca, 2013"),
    ("Cobre de las pinturas antifouling",
     "Cerca del 85 % de las pinturas antifouling usadas en Chile llevan óxido cuproso. Bajo las jaulas el sedimento "
     "llegó a 1.100 µg/g de cobre (zona impactada: sobre 108 µg/g); el modelo estima dispersión hasta ≈ 300 m.",
     "IFOP para Subpesca, 2013"),
    ("Sedimento orgánico y fondo sin oxígeno",
     "El alimento no consumido y las fecas se acumulan bajo la jaula y consumen oxígeno. 403 de 1.302 muestreos "
     "INFA (31 %) en áreas protegidas de la Patagonia dieron condición anaeróbica entre 2012 y julio 2023; el "
     "centro no puede volver a producir hasta recuperarse.",
     "Fundación Terram, en columna de CIPER, 24 dic 2024"),
]

CODIGOS = ("AKVA = fabricante, sistema Wavemaster · FAO = FAO 2008, capítulo Chile · SEA-P = proyecto Estero Palvitad "
           "· SEA-I = proyecto Isla Italia · SMA-M = proyecto Isla Melchor (SNIFA) · vLex = DIA ampliación de centro "
           "· FIPA = Subpesca, lobo marino · [I] = interpretado")


def lamina1(vistas3dm):
    fig, ax = hoja("LÁMINA 01 · GENERAL Y PROBLEMAS ACTUALES", 1)
    Vp = vista_planta(); dibujar(ax, Vp); titulo_vista(ax, 18, 352, "1", "PLANTA", 250)
    Vc = vista_corte(); dibujar(ax, Vc); titulo_vista(ax, 18, 70, "2", "CORTE A-A", 250)
    vistas3dm += [Vp, Vc]
    # axonometría (imagen del .3dm)
    img = plt.imread(os.path.join(BASE, "iso", "06_jaula_30x30_para_lamina.png"))
    h_px, w_px = img.shape[:2]
    bx0, by0, bw, bh = 292, 345, 252, 232
    esc = min(bw / w_px, bh / h_px); iw, ih = w_px * esc, h_px * esc
    ax.imshow(img, extent=(bx0 + (bw - iw) / 2, bx0 + (bw + iw) / 2, by0 + (bh - ih) / 2, by0 + (bh + ih) / 2), zorder=2)
    titulo_vista(ax, 292, 352, "3", "AXONOMETRÍA", None)
    # ficha técnica
    x0, ytop = 556, 578
    ax.text(x0, ytop, "FICHA TÉCNICA", fontsize=fs(3.6), weight="bold", va="top")
    ax.text(x0 + 70, ytop - 0.6, "medida · fuente", fontsize=fs(2.2), color=GRIS, va="top")
    y = ytop - 9
    ax.plot([x0, 826], [y + 1.5, y + 1.5], lw=0.8, color=TINTA)
    for (el, esp, fu) in FICHA:
        lns = textwrap.wrap(esp, 78)
        ax.text(x0, y - 1.2, el, fontsize=fs(2.35), weight="bold", va="top")
        for i, ln in enumerate(lns):
            ax.text(x0 + 36, y - 1.2 - i * 3.6, ln, fontsize=fs(2.35), va="top")
        ax.text(826, y - 1.2, fu, fontsize=fs(2.0), va="top", ha="right", color=ACENTO if "[I]" in fu else GRIS)
        y -= 3.6 * len(lns) + 5.2
        ax.plot([x0, 826], [y + 1.5, y + 1.5], lw=0.3, color="#999999")
    bloque_texto(ax, x0, y - 1.5, 160, [CODIGOS], h=1.9, color=GRIS)
    # problemas
    xp, yp = 432, 330
    ax.text(xp, yp, "PRINCIPALES PROBLEMAS ACTUALES", fontsize=fs(3.6), weight="bold", va="top")
    ax.text(xp, yp - 7, "Ubicados en el corte con su número. Datos de casos chilenos, con su fuente.", fontsize=fs(2.1),
            color=GRIS, va="top")
    for i, (tit, txt, fu) in enumerate(PROBLEMAS):
        cx = xp + (i // 3) * 200; cy = yp - 17 - (i % 3) * 70
        ax.add_patch(Circle((cx + 3, cy - 1.5), 2.8, fc=ACENTO, ec="white", lw=0.8))
        ax.text(cx + 3, cy - 1.6, str(i + 1), fontsize=fs(2.6), ha="center", va="center", color="white", weight="bold")
        ax.text(cx + 8.5, cy, tit, fontsize=fs(2.7), weight="bold", va="top")
        yy = bloque_texto(ax, cx + 8.5, cy - 5.5, 80, [txt], h=2.3)
        ax.text(cx + 8.5, yy - 0.6, "Fuente: " + fu, fontsize=fs(2.0), color=GRIS, va="top", style="italic")
    leyenda(ax, 20, 14)
    return fig


# ======================================================================= LÁMINA 2
def vista_D1():
    """Sección transversal del pasillo perimetral. u = 0 borde interior (lado red), u = 2,5 borde exterior."""
    V = Vista("D1", 20, (140, 362), plano_xz(320, 260), "13_lamina_detalles")
    V.rect(-0.85, -1.3, 3.4, 0, fc=AGUA_FILL, est=None, alpha=0.55)
    V.linea([(-0.85, 0), (3.4, 0)], "agua")
    V.poli([(3.15, 0), (3.1, 0.07), (3.2, 0.07)], fc="#3a7ca5", est=None)
    V.texto((3.15, 0.1), "±0,00", h=1.7, ha="center", va="bottom", color="#3a7ca5")
    # parrilla 38 mm
    V.rect(0, ZP - 0.038, W, ZP, fc="#8f8f8f", est="fino", hatch="||||")
    # vigas canal 200x70x6 (abiertas hacia adentro)
    def canal(u0, sgn):
        a, b, e = 0.07, 0.20, 0.006
        z0 = ZP - 0.038 - b
        pts = [(u0, z0), (u0 + sgn * a, z0), (u0 + sgn * a, z0 + e), (u0 + sgn * e, z0 + e), (u0 + sgn * e, z0 + b - e),
               (u0 + sgn * a, z0 + b - e), (u0 + sgn * a, z0 + b), (u0, z0 + b)]
        V.poli(pts, fc=TINTA, est="fino")
    canal(0.0, 1); canal(W, -1)
    zb = ZP - 0.038 - 0.20
    # travesaño en vista (más allá del corte) [I]
    V.rect(0.07, zb + 0.03, W - 0.07, zb + 0.15, fc="none", est="oculta")
    # flotador PE con EPS, Ø1,0 [I], tocando las vigas
    zf1 = zb; zf0 = zf1 - 1.0
    r = 0.5
    arco = [(0.1 + r - r * math.cos(t), (zf0 + zf1) / 2 + r * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 12)]
    pts = [(0.1 + r, zf0)] + [(W - 0.1 - r, zf0)] + \
          [(W - 0.1 - r + r * math.cos(t), (zf0 + zf1) / 2 + r * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 12)] + \
          [(0.1 + r, zf1)] + [(0.1 + r - r * math.cos(t), (zf0 + zf1) / 2 - r * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 12)]
    V.poli(pts, fc=FLOT_FILL, est="fino", hatch="....")
    # zunchos [I]
    for uz in (0.55, W - 0.6):
        V.rect(uz, zf0 - 0.012, uz + 0.05, zf1, fc="none", est="fino")
    # poste exterior (cerco + baranda) y poste interior de red
    V.rect(W - 0.06, ZP, W, ZP + CER, fc=ACERO_FILL, est="fino")
    V.rect(0, ZP, 0.05, ZTOP, fc=ACERO_FILL, est="fino")
    for zz in (ZP + 0.5, ZTOP):     # barandas Ø48 [I] en sección
        V.circ((W - 0.03 - 0.06, zz), 0.024, n=16, fc=ACERO_FILL, est="fino")
    V.linea([(W - 0.06, ZP + 0.5), (W - 0.115, ZP + 0.5)], "fino")
    V.linea([(W - 0.06, ZTOP), (W - 0.115, ZTOP)], "fino")
    # gancho de red [AKVA] en poste interior
    gancho = [(0.0, ZTOP - 0.05)] + [(-0.04 + 0.04 * math.cos(t), ZTOP - 0.05 + 0.04 * math.sin(t)) for t in np.linspace(0, -math.pi, 10)]
    V.linea(gancho, "acero")
    # redes
    V.linea([(-0.08, ZTOP - 0.07), (-0.08, -1.3)], "pecera")
    V.linea([(0.0, ZTOP), (-0.85, ZTOP + 0.55)], "pajarera")
    V.linea([(W + 0.03, ZP), (W + 0.03, ZP + CER)], "lobera")
    V.linea([(W + 0.03, zb), (W + 0.03, -1.3)], "lobera")
    # cotas
    V.cota((0, ZP + CER), (W, ZP + CER), 10, txt="2,50 [I]")
    V.cota((W + 0.03, 0), (W + 0.03, ZP), 12)
    V.cota((W + 0.03, ZP), (W + 0.03, ZTOP), 12)
    V.cota((W + 0.03, ZP), (W + 0.03, ZP + CER), 22)
    V.cota((0.1, zf0), (W - 0.1, zf0), -8, txt="2,30 [I]")
    V.cota((1.25, zf0), (1.25, zf1), 0.01, txt="Ø 1,00 [I]")
    # rótulos
    XL, XR = 82, 332
    R = [((-0.5, ZTOP + 0.32), (XL, 478), "red pajarera\nmalla 2,5\"–4\""),
         ((-0.04, ZTOP - 0.09), (XL, 455), "gancho de red\nen poste interior"),
         ((0.035, zb + 0.1), (XL, 410), "viga canal 200×70×6 mm\n(rango 100×50×5\na 200×70×6)"),
         ((0.6, zf0 + 0.25), (XL, 372), "flotador PE rotomoldeado\nrelleno EPS sellado"),
         ((0.575, zf0 + 0.05), (XL, 340), "zuncho de amarre\nflotador–viga [I]"),
         ((-0.08, -1.0), (XL, 306), "red pecera\nmalla 1\"–2\""),
         ((W + 0.03, ZP + 2.0), (XR, 505), "cerco lobero 2,50 m,\nmalla 10\""),
         ((W - 0.09, ZTOP), (XR, 478), "baranda 1,00 m, tubos\nØ 48 mm [I diámetro]"),
         ((1.3, zb + 0.09), (XR, 430), "travesaño entre vigas\n(en vista) [I]"),
         ((W * 0.62, ZP - 0.02), (XR, 405), "parrilla dentada\n25×5 a 38×5 mm"),
         ((W + 0.03, -1.0), (XR, 312), "red lobera malla 10\"\n(continúa hasta −25,00)")]
    for (p, xy, t) in R:
        V.liderA(p, xy, t, h=2.0)
    V.marca((-0.08, -0.35), 4, (-7, 9))
    V.marca((W + 0.03, -0.3), 2, (10, 4))
    return V


def vista_D2():
    """Planta de la unión articulada entre dos tramos de pasillo."""
    V = Vista("D2", 20, (458, 392), plano_xy(360, 120), "13_lamina_detalles")
    g = 0.075
    for s in (-1, 1):
        u0, u1 = (s * g, s * 0.75)
        V.rect(min(u0, u1), 0, max(u0, u1), W, fc=PASILLO_FILL, est="fino", hatch="|||" if s < 0 else "|||")
        for (v0, v1) in ((0, 0.07), (W - 0.07, W)):
            V.rect(min(u0, u1), v0, max(u0, u1), v1, fc=TINTA, est=None)
        V.rect(s * g - (0.012 if s > 0 else 0), 0, s * g + (0.012 if s < 0 else 0), W, fc=ACERO_FILL, est="fino")
        V.linea([(s * 0.75, -0.08), (s * 0.82, 0.04), (s * 0.68, 0.2), (s * 0.75, 0.3)], "muy_fino")
    for vc in (0.035, W - 0.035):
        V.rect(-g - 0.02, vc - 0.07, g + 0.02, vc + 0.07, fc="#5a5a5a", est="fino")
        V.linea([(-g - 0.06, vc), (g + 0.06, vc)], "eje")
        V.linea([(0, vc - 0.11), (0, vc + 0.11)], "acero")
    V.cota((-g, W), (g, W), 7, txt="0,15 [I]")
    V.cota((0.75, 0), (0.75, W), -9, txt="2,50 [I]")
    V.lider((-0.4, W * 0.55), (-22, 26), "tramo A")
    V.lider((0.4, W * 0.55), (24, 26), "tramo B")
    V.lider((0.0, W - 0.035), (30, 10), "bisagra de goma moldeada\no nylon, eje Ø 35–50 mm")
    V.lider((g, 1.2), (30, -6), "placa de extremo\nsoldada [I]")
    V.lider((-0.3, 0.035), (-22, -12), "viga canal")
    V.texto((0, -0.28), "eje de giro transversal: los tramos\nacompañan la ola en vez de\nresistirla rígidos [I]", h=1.8,
            ha="center", va="top", color=GRIS)
    return V


def vista_D2a():
    """Elevación de la bisagra (1:5)."""
    V = Vista("D2a", 5, (478, 335), plano_xz(360, 160), "13_lamina_detalles")
    g = 0.075; hb = 0.20
    for s in (-1, 1):
        V.rect(min(s * g, s * 0.16), -hb / 2, max(s * g, s * 0.16), hb / 2, fc="none", est="fino")
        V.rect(s * g - (0.012 if s > 0 else 0), -hb / 2 - 0.01, s * g + (0.012 if s < 0 else 0), hb / 2 + 0.01, fc=ACERO_FILL, est="fino")
        V.poli([(s * g, -0.045), (s * 0.03, -0.045), (s * 0.03, 0.045), (s * g, 0.045)], fc=ACERO_FILL, est="fino")
    V.circ((0, 0), 0.045, fc="#5a5a5a", est="fino")
    V.circ((0, 0), 0.025, fc="white", est="fino")
    V.linea([(-0.05, 0), (0.05, 0)], "eje"); V.linea([(0, -0.05), (0, 0.05)], "eje")
    V.cota((-0.025, -0.06), (0.025, -0.06), -5, txt="Ø 50")
    V.lider((0.03, 0.035), (16, 10), "buje de goma\no nylon")
    V.lider((-0.12, 0.06), (-14, 10), "viga canal 200")
    return V


def vista_D3():
    """Medio corte de la red: escape, lobos, fouling, lastre y separación pecera–lobera."""
    V = Vista("D3", 200, (648, 450), plano_xz(420, 260), "13_lamina_detalles")
    V.rect(0, -27, 20, 0, fc=AGUA_FILL, est=None, alpha=0.55)
    V.linea([(0, 0), (20, 0)], "agua")
    V.linea([(0, 8), (0, -27)], "eje")
    V.rect(Hh, ZP - 0.25, Hh + W, ZP, fc=TINTA, est=None)
    V.rect(Hh + 0.1, -0.64, Hh + W - 0.1, 0.36, fc=FLOT_FILL, est="fino")
    V.linea([(Hh + W, ZP), (Hh + W, ZP + CER)], "lobera")
    V.linea(carpa(Hh, ZTOP, HPAJ), "pajarera")
    V.linea([(0, 0.4), (0, HPAJ)], "acero")
    # fouling en la parte alta de la red [I extensión]
    V.poli([(Hh - 0.45, 0), (Hh, 0), (Hh, -7.5), (Hh - 0.3, -7.5)], fc="#7c9a5a", est=None, alpha=0.55, hatch="oo")
    # red pecera con rotura
    V.linea([(Hh, ZTOP), (Hh, -3.6)], "pecera")
    V.linea([(Hh, -5.4), (Hh, ZW), (0, -PROF)], "pecera")
    V.linea([(Hh - 0.5, -3.6), (Hh + 0.4, -4.1), (Hh - 0.4, -4.7), (Hh + 0.5, -5.4)], "problema")
    # red lobera con punto flojo
    V.linea([(Hh + W, 0), (Hh + W, -12.5)], "lobera")
    V.linea([(Hh + W, -12.5), (Hh + W + 0.9, -14.0), (Hh + W, -15.5)], "problema")
    V.linea([(Hh + W, -15.5), (Hh + W, -LOB), (0, -LOB)], "lobera")
    # lastre [I]
    V.rect(Hh - 0.45, ZW - 1.1, Hh + 0.45, ZW - 0.1, fc=TINTA, est=None)
    V.rect(-0.5, -PROF - 1.2, 0.5, -PROF - 0.1, fc=TINTA, est=None)
    # cotas
    V.cota((0, ZP + CER), (Hh, ZP + CER), 12, txt="15,00")
    V.cota((Hh, -9.5), (Hh + W, -9.5), -6, txt="2,50")
    V.cota((3.5, -PROF), (3.5, -LOB), -9, txt="5,00")
    V.cota((Hh + W, 0), (Hh + W, -LOB), 16, txt="25,00")
    V.cota((Hh + W, 0), (Hh + W, -PROF), 8, txt="20,00")
    V.cota((Hh, ZW), (Hh, -PROF), -15, txt=num(HC))
    V.texto((Hh - 3.2, ZW - 1.0), "30°", h=2.0, ha="center", va="center")
    V.lider((Hh - 0.2, -2.5), (-22, 22), "fouling en la malla: ascidias,\npoliquetos, algas, bivalvos\ne hidrozoos (extensión [I])")
    V.lider((Hh, -4.5), (-20, -4), "rotura de la red pecera")
    V.lider((Hh + W + 0.6, -14), (14, -10), "punto flojo o roto\nde la red lobera")
    V.lider((Hh, ZW - 0.6), (-30, -6), "lastre en esquina [I]")
    V.lider((0.3, -PROF - 0.6), (-8, -30), "lastre en el vértice [I]")
    V.lider((Hh + W, -22), (14, -4), "red lobera\ncerrada abajo")
    V.marca((Hh, -4.5), 1, (8, 5))
    V.marca((Hh + W + 0.6, -14), 2, (9, 3))
    V.marca((Hh - 0.2, -6.5), 4, (-8, -12))
    return V


def vista_D4():
    """Línea de fondeo en elevación: pasillo → cabo → boya → cadena → muerto."""
    V = Vista("D4", 500, (62, 205), plano_xz(320, 300), "13_lamina_detalles")
    V.rect(-20, -FONDO, 146, 0, fc=AGUA_FILL, est=None, alpha=0.55)
    V.rect(-20, -FONDO - 4, 146, -FONDO, fc="#e6dfd2", est=None, hatch="////")
    V.linea([(-20, -FONDO), (146, -FONDO)], "fino")
    V.linea([(-20, 0), (146, 0)], "agua")
    # borde de la jaula
    V.rect(-W, ZP - 0.3, 0, ZP, fc=TINTA, est=None)
    V.linea([(-W, ZTOP), (-W, ZW), (-20, ZW - 5 * math.tan(math.radians(30)) * 0 - 0)], "pecera")
    V.linea([(0, 0), (0, -LOB), (-20, -LOB)], "lobera")
    xb, xa = 20.0, 140.0
    V.linea([(0, 0), (xb, 0)], "fondeo")
    V.circ((xb, 0.1), 0.65, fc="#e8c547", est="fino")
    cad = [(xb + (xa - xb) * t, -FONDO * t - 3.0 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 30)]
    V.linea(cad, "fondeo")
    V.rect(xa - 0.85, -FONDO, xa + 0.85, -FONDO + 1.7, fc="#9a9a9a", est="fino")
    V.cota((0, 0), (xb, 0), 14, txt="20,00 [I]")
    V.cota((xb, 0), (xa, 0), 14, txt="120,00 [I] (≈ 3 × profundidad)")
    V.cota((143, 0), (143, -FONDO), 6, txt="40,00 [I]")
    V.lider((10, 0), (8, 22), "cabo de polipropileno 1¼\" a la boya")
    V.lider((xb, 0.6), (30, 12), "boya 1.500 L (laterales) / 2.000 L (cabeceras)")
    V.lider((80, -21.5), (34, 8), "cadena 32 mm y cable de acero 1\";\ntensores al sistema de anclaje")
    V.lider((xa, -FONDO + 1.7), (-34, 20), "muerto de hormigón: 8 t en laterales,\ndoble de 12 t en cabeceras")
    V.texto((-19, -FONDO - 5.5), "Boya y muerto dibujados a escala real; la curva de la cadena es indicativa [I].", h=1.8,
            ha="left", va="top", color=GRIS)
    V.marca((60, -14.5), 3, (0, -10))
    V.lider((-W, -6), (-6, 26), "borde de la jaula\n(ver corte A-A)")
    return V


COMO = [
    ("Flota", "Flotadores de polietileno bajo los pasillos sostienen un marco de vigas canal de acero galvanizado. "
              "El pasillo es la superficie de trabajo y la baranda mide 1 m (AKVA)."),
    ("Se mueve", "Los tramos se unen con bisagras de goma o nylon (AKVA). Así el módulo se dobla con la ola en "
                 "lugar de resistirla rígido (explicación [I])."),
    ("Contiene", "La red pecera cuelga de ganchos en la baranda y los postes interiores, baja hasta 20 m y cierra con "
                 "fondo cónico (vLex, SMA-M). El lastre que la mantiene abierta es [I]."),
    ("Protege", "La red lobera envuelve el tren de jaulas, 5 m más profunda, cerrada abajo y tensada para que el lobo "
                "no encuentre paños sueltos; el cerco de 2,5 m impide que suba al pasillo; la red pajarera cubre "
                "la superficie (SEA-P, SEA-I, FIPA)."),
    ("Se fija", "Cada salida del marco va a una boya y, por cadena, a un muerto de hormigón en el fondo (SMA-M). "
                "Las distancias del dibujo son [I]."),
]


def lamina2(vistas3dm):
    fig, ax = hoja("LÁMINA 02 · DETALLES CONSTRUCTIVOS", 2)
    D1 = vista_D1(); dibujar(ax, D1); titulo_vista(ax, 18, 572, "D1", "SECCIÓN DEL PASILLO PERIMETRAL", 20)
    D2 = vista_D2(); dibujar(ax, D2); titulo_vista(ax, 380, 572, "D2", "UNIÓN ARTICULADA ENTRE TRAMOS (PLANTA)", 20)
    D2a = vista_D2a(); dibujar(ax, D2a); titulo_vista(ax, 430, 305, "D2a", "BISAGRA EN ELEVACIÓN", 5)
    D3 = vista_D3(); dibujar(ax, D3); titulo_vista(ax, 598, 572, "D3", "MEDIO CORTE DE LAS REDES Y PROBLEMAS", 200)
    D4 = vista_D4(); dibujar(ax, D4); titulo_vista(ax, 18, 268, "D4", "LÍNEA DE FONDEO", 500)
    vistas3dm += [D1, D2, D2a, D3, D4]
    x0, y = 432, 262
    ax.text(x0, y, "CÓMO FUNCIONA", fontsize=fs(3.6), weight="bold", va="top")
    y -= 9
    for i, (t, txt) in enumerate(COMO):
        ax.text(x0, y, f"{i + 1}. {t}", fontsize=fs(2.6), weight="bold", va="top")
        y = bloque_texto(ax, x0 + 26, y, 118, [txt], h=2.35) - 3.0
    y -= 1
    ax.text(x0, y, "Problemas marcados en D1, D3 y D4: 1 escape · 2 lobos marinos · 3 fondeo · 4 fouling "
                   "(lista completa con fuentes en la lámina 01).", fontsize=fs(1.9), color=GRIS, va="top")
    bloque_texto(ax, x0, y - 6, 165, [CODIGOS], h=1.8, color=GRIS)
    # datos clave
    dat = [("30 × 30 m", "red pecera"), ("20 m", "profundidad total de red"), ("18.000 m³", "volumen declarado"),
           ("10\"", "malla de la red lobera")]
    for i, (v, t) in enumerate(dat):
        xx = 432 + i * 99
        ax.plot([xx, xx], [112, 140], lw=0.8, color=ACENTO)
        ax.text(xx + 4, 133, v, fontsize=fs(6.0), weight="bold", va="center")
        ax.text(xx + 4, 118, t, fontsize=fs(2.3), color=GRIS, va="center")
    leyenda(ax, 20, 14)
    return fig


# ======================================================================= salida
if __name__ == "__main__":
    vistas = []
    f1 = lamina1(vistas)
    f2 = lamina2(vistas)
    for f, nom in ((f1, "lamina_jaula_30x30_01_general.png"), (f2, "lamina_jaula_30x30_02_detalles.png")):
        f.savefig(os.path.join(BASE, nom), dpi=200, facecolor="white")
    with PdfPages(os.path.join(BASE, "lamina_jaula_30x30.pdf")) as pdf:
        pdf.savefig(f1); pdf.savefig(f2)
    plt.close("all")


    # ---------------------------------------------------------------- capas de detalle en el .3dm
    def agregar_al_3dm(ruta):
        m = r3.File3dm.Read(ruta)
        capas_det = {"11_lamina_planta": (40, 40, 40), "12_lamina_corte": (40, 40, 40),
                     "13_lamina_detalles": (40, 40, 40), "14_lamina_problemas": (200, 69, 44)}
        existentes = {ly.Name: i for i, ly in enumerate(m.Layers)}
        # el .3dm debe venir recién generado por salmoneras.py (rhino3dm no borra objetos de forma confiable)
        if any(m.Layers[o.Attributes.LayerIndex].Name in capas_det for o in m.Objects):
            sys.exit("El .3dm ya tiene las capas de lámina: corre primero salmoneras.py y luego este script.")
        idx = {}
        for n, c in capas_det.items():
            if n in existentes:
                idx[n] = existentes[n]
            else:
                ly = r3.Layer(); ly.Name = n; ly.Color = (*c, 255); m.Layers.Add(ly); idx[n] = len(m.Layers) - 1

        def at(capa, nombre):
            a = r3.ObjectAttributes(); a.LayerIndex = idx[capa]; a.Name = nombre
            a.SetUserString("lamina", "jaula 30x30"); return a

        def pl(V, pts, capa, nombre, cerrar=False):
            q = [r3.Point3d(*V.plano(float(u), float(v))) for (u, v) in pts]
            if cerrar:
                q.append(q[0])
            if len(q) >= 2:
                m.Objects.AddPolyline(r3.Polyline(q), at(capa, nombre))

        def dot(V, p, txt, capa):
            if txt.strip():
                m.Objects.AddTextDot(txt, r3.Point3d(*V.plano(float(p[0]), float(p[1]))), at(capa, "texto"))

        n = 0
        for V in vistas:
            dot(V, V.P((0, 0)) * 0 + np.array([0, 0]), f"{V.titulo} 1:{V.escala}", V.capa)
            for pr in V.prims:
                k = pr[0]
                if k == "linea":
                    pl(V, pr[1], V.capa, pr[2])
                elif k == "poli":
                    pl(V, pr[1], V.capa, pr[2] or "relleno", cerrar=True)
                elif k == "texto":
                    dot(V, pr[1] + pr[9] / V.k, pr[2], V.capa)
                elif k == "cota":
                    p1, p2, off = pr[1], pr[2], pr[3]
                    d = (p2 - p1) / np.linalg.norm(p2 - p1); nn = np.array([-d[1], d[0]]) * off / V.k
                    pl(V, [p1, p1 + nn, p2 + nn, p2], V.capa, "cota")
                    dot(V, (p1 + p2) / 2 + nn, pr[4] or num(np.linalg.norm(p2 - p1)), V.capa)
                elif k == "lider":
                    b = pr[1] + pr[2] / V.k
                    pl(V, [pr[1], b], V.capa, "rótulo"); dot(V, b, pr[3].replace("\n", " "), V.capa)
                elif k == "marca":
                    c = pr[1] + pr[3] / V.k
                    pl(V, [pr[1], c], "14_lamina_problemas", "problema")
                    dot(V, c, f"P{pr[2]}", "14_lamina_problemas")
                n += 1
        m.Write(ruta, 7)
        return n


    n = agregar_al_3dm(os.path.join(BASE, "balsas_jaula_chile.3dm"))
    print("primitivas exportadas al .3dm:", n)
