#!/usr/bin/env python3
"""Tres propuestas de diagramación para rehacer el atlas (solo PNG, sobre la lámina 04).

P1: crema y una tinta verde gris, como los referentes que mandó Bastián (título serif centrado).
P2: crema claro, línea negra fina y su rojo #D0281E como única mancha (su identidad visual aprobada).
P3: la misma lámina en vertical 4:5 nativo para Instagram, con la paleta de P2.
Reglas comunes: fondo del color de los recuadros, recuadros laterales con línea segmentada y sin relleno,
margen graduado y retícula segmentada de fondo.
"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle, Patch
from matplotlib.lines import Line2D
from matplotlib.text import Text

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import componentes as C
import vertical as V
import diagramas as D
PW_ = 108.0
from matplotlib.patches import Rectangle as R_

A, LJ, fs = C.A, C.LJ, C.LJ.fs
OUT = os.path.join(sys.argv[1], "propuestas_diagramacion")

PAL = {
    "P1": dict(bg="#ECE4CC", ink="#2E4741", sub="#5E7069", acc="#2E4741", mono=True, serif=True),
    "P2": dict(bg="#F2EEE3", ink="#1d1d1b", sub="#6b675e", acc="#D0281E", mono=False, serif=False),
}
REF = {"tinta": to_rgba("#1a1a1a"), "gris": to_rgba("#6b6b6b"), "rojo": to_rgba("#c8302c"), "panel": to_rgba("#f6f5f2")}


def cerca(a, b, tol=0.04):
    return a is not None and len(a) >= 3 and all(abs(a[i] - b[i]) < tol for i in range(3))


def mapear(c, p, rol="linea"):
    if c is None:
        return c
    if isinstance(c, str) and c == "none":
        return c
    r = to_rgba(c)
    if r[3] == 0:
        return r
    bg, ink, sub, acc = (to_rgba(p[k]) for k in ("bg", "ink", "sub", "acc"))
    if all(v > 0.965 for v in r[:3]):                       # blanco -> fondo
        return (*bg[:3], r[3]) if rol != "texto" else r
    if all(v < 0.2 for v in r[:3]) or cerca(r, REF["tinta"], 0.08):
        return (*ink[:3], r[3])
    if cerca(r, REF["gris"], 0.06):
        return (*sub[:3], r[3])
    if cerca(r, REF["rojo"], 0.08):
        return (*acc[:3], r[3])
    L = 0.299 * r[0] + 0.587 * r[1] + 0.114 * r[2]
    if p["mono"]:                                           # todo a una tinta: mezcla tinta-fondo por luminancia
        m = [bg[i] * L + ink[i] * (1 - L) for i in range(3)]
    else:                                                   # colores suaves, empujados hacia el fondo
        m = [r[i] * 0.65 + bg[i] * 0.35 for i in range(3)]
    return (*m, r[3])


def reestilar(fig, ax, p, ancho, alto, indices=True):
    fig.set_facecolor(p["bg"]); ax.set_facecolor(p["bg"])
    for a in list(ax.get_children()):
        if isinstance(a, Text):
            a.set_color(mapear(a.get_color(), p, "texto"))
            if p["serif"]:
                a.set_fontfamily("Liberation Serif")
        elif isinstance(a, Line2D):
            a.set_color(mapear(a.get_color(), p))
        elif isinstance(a, PolyCollection):
            fc = a.get_facecolors(); ec = a.get_edgecolors()
            if len(fc):
                a.set_facecolors([mapear(tuple(c), p, "relleno") for c in fc])
            if len(ec):
                a.set_edgecolors([mapear(tuple(c), p) for c in ec])
        elif isinstance(a, Patch):
            fc = a.get_facecolor(); ec = a.get_edgecolor()
            if cerca(fc, REF["panel"], 0.01):                # recuadro lateral: sin relleno, línea segmentada
                a.set_facecolor("none"); a.set_linestyle((0, (9, 6))); a.set_edgecolor(p["ink"]); a.set_linewidth(0.5)
                continue
            if fc[3] > 0:
                a.set_facecolor(mapear(fc, p, "relleno"))
            if ec[3] > 0:
                a.set_edgecolor(mapear(ec, p))
    if indices:   # filas del índice segmentadas
        for a in ax.lines:
            x, y = a.get_data()
            if len(x) == 2 and ((x[0] in (12, 759) and x[1] in (82, 829)) or (x[0] in (29, 776) and x[0] == x[1])):
                a.set_linestyle((0, (9, 6))); a.set_linewidth(0.35)
    # margen graduado y retícula segmentada
    f = 1.0 if ancho > 300 else 0.45
    for k in np.arange(0, ancho + 0.1, 5):
        lt = (3.0 if k % 50 == 0 else 1.6) * f
        for (y0, d) in ((2.0 * f, 1), (alto - 2.0 * f, -1)):
            ax.plot([k, k], [y0, y0 + d * lt], lw=0.25, color=p["ink"], zorder=0.6)
    for k in np.arange(0, alto + 0.1, 5):
        lt = (3.0 if k % 50 == 0 else 1.6) * f
        for (x0, d) in ((2.0 * f, 1), (ancho - 2.0 * f, -1)):
            ax.plot([x0, x0 + d * lt], [k, k], lw=0.25, color=p["ink"], zorder=0.6)
    paso = 50 if ancho > 300 else 18
    for x in np.arange(paso, ancho, paso):
        ax.plot([x, x], [6, alto - 6], lw=0.25, color=p["ink"], alpha=0.22, ls=(0, (9, 6)), zorder=0.5)
    for y in np.arange(paso, alto, paso):
        ax.plot([6, ancho - 6], [y, y], lw=0.25, color=p["ink"], alpha=0.22, ls=(0, (9, 6)), zorder=0.5)


def titulo_centrado(ax, p, ancho, y, titulo, sub):
    """P1: título como en los referentes, serif en versalitas espaciadas y centrado, con filete."""
    ax.text(ancho / 2, y, "  ".join(titulo.upper()), fontsize=fs(4.0), ha="center", va="top", color=p["ink"],
            fontfamily="Liberation Serif", weight="bold")
    ax.plot([ancho / 2 - 70, ancho / 2 + 70], [y - 8.5, y - 8.5], lw=0.5, color=p["ink"])
    ax.text(ancho / 2, y - 10.5, sub, fontsize=fs(2.1), ha="center", va="top", color=p["sub"], style="italic", fontfamily="Liberation Serif")


def p1():
    """Diagramación como los referentes: título centrado, dibujo al centro, notas a la izquierda,
    módulos a la derecha, índice en franja abajo y cajetín centrado."""
    p = PAL["P1"]
    fig = plt.figure(figsize=(841 / 25.4, 594 / 25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 841); ax.set_ylim(0, 594); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(R_((8, 8), 825, 578, fc="none", ec=C.TINTA, lw=1.0))
    titulo_centrado(ax, p, 841, 578, "Engorda en mar", "atlas de la salmonicultura en Chile · componente 4")
    LJ.bloque_texto(ax, 300, 552, 150, ["El smolt pasa hasta dos años en jaulas de red en canales y fiordos. El centro se separa en cuatro capas: lo que flota, "
                                       "las redes, el fondeo que lo ancla y el fondo marino. Módulo de 2 × 6 jaulas de 30 × 30 m; distancias y fondo (40 m) [I]."],
                    h=1.8, color=C.GRIS)
    D.recuadro(ax, 18, 118, 92, 410, "Cuatro capas")
    D.axo_capas(ax, (125, 125, 420, 400), 24, col_w=30, sep=78)
    D.recuadro(ax, 560, 452, 263, 76, "El ciclo en el mar"); D.ciclo(ax, 566, 520, 250)
    D.recuadro(ax, 560, 320, 263, 126, "Una jaula"); D.jaula(ax, 566, 432, 250, 105)
    D.recuadro(ax, 560, 250, 263, 64, "Cifras"); D.cifras(ax, 566, 302, 255)
    D.recuadro(ax, 560, 118, 263, 126, "Problemas e impactos"); D.problemas(ax, 566, 232, 70)
    D.tira_indice(ax, 18, 22, 630, 88, resaltar=("MO.01", "JA.01", "JA.02", "FD.01", "PO.01", "PO.02"))
    D.recuadro(ax, 656, 22, 167, 88)
    ax.text(739.5, 100, "LÁMINA 04", fontsize=fs(3.0), weight="bold", ha="center", va="top", fontfamily="Liberation Serif")
    for i, t in enumerate(("Engorda en mar · un centro de cultivo por capas", "Bastián Pinto Gallardo", "diciembre 2026 · escalas indicadas · A1",
                           "medidas con fuente en el README · [I] interpretado")):
        ax.text(739.5, 86 - i * 9, t, fontsize=fs(1.8), ha="center", va="top", color=C.GRIS if i > 1 else C.TINTA)
    reestilar(fig, ax, p, 841, 594, indices=False)
    return fig, p


def p2():
    """Retícula: índice lateral segmentado, dibujo grande a la izquierda y módulos numerados en columna."""
    p = PAL["P2"]
    fig, ax = A.hoja(4, "ENGORDA EN MAR", "Componente 4 · El centro de cultivo: superficie, redes, fondeo y fondo marino",
                     resaltar=("MO.01", "JA.01", "JA.02", "FD.01", "PO.01", "PO.02"))
    C.titulo_lamina(ax, "ENGORDA EN MAR · UN CENTRO DE CULTIVO POR CAPAS",
                    "El smolt pasa hasta dos años en jaulas de red en canales y fiordos. El centro se separa en cuatro capas: lo que flota, las redes, "
                    "el fondeo y el fondo marino. Módulo de 2 × 6 jaulas de 30 × 30 m; distancias y fondo (40 m) [I].")
    for x in (C.X0, 488):
        pass
    D.axo_capas(ax, (150, 75, 330, 465), C.X0, col_w=32, sep=80)
    RX, RW = 490, 265
    D.recuadro(ax, RX, 468, RW, 86, "El ciclo en el mar", n=1); D.ciclo(ax, RX + 6, 546, RW - 12)
    D.recuadro(ax, RX, 330, RW, 132, "Una jaula", n=2); D.jaula(ax, RX + 6, 448, RW - 12, 110)
    D.recuadro(ax, RX, 258, RW, 66, "Cifras", n=3); D.cifras(ax, RX + 6, 312, RW - 10)
    D.recuadro(ax, RX, 175, RW, 77, "Problemas e impactos", n=4); D.problemas(ax, RX + 6, 240, 72)
    reestilar(fig, ax, p, 841, 594)
    return fig, p


RES4 = ("MO.01", "JA.01", "JA.02", "FD.01", "PO.01", "PO.02")
INTRO4 = ("El smolt pasa hasta dos años en jaulas de red en canales y fiordos. El centro se separa en cuatro capas: lo que flota, "
          "las redes, el fondeo que lo ancla y el fondo marino. Módulo de 2 × 6 jaulas de 30 × 30 m; distancias y fondo (40 m) [I].")


def base_a1():
    fig = plt.figure(figsize=(841 / 25.4, 594 / 25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 841); ax.set_ylim(0, 594); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(R_((8, 8), 825, 578, fc="none", ec=C.TINTA, lw=1.0))
    return fig, ax


def cajetin(ax, x, y, w, h, centro=True):
    D.recuadro(ax, x, y, w, h)
    cx = x + w / 2 if centro else x + 5; ha = "center" if centro else "left"
    ax.text(cx, y + h - 6, "LÁMINA 04", fontsize=fs(3.6), weight="bold", ha=ha, va="top", fontfamily="Liberation Serif")
    for i, t in enumerate(("Atlas de la salmonicultura en Chile", "Bastián Pinto Gallardo · diciembre 2026", "escalas indicadas · A1 · [I] interpretado")):
        ax.text(cx, y + h - 19 - i * 8.5, t, fontsize=fs(2.4), ha=ha, va="top", color=C.TINTA if i < 2 else C.GRIS)


def titulo_izq(ax, x, y, lineas, sub, h=6.0):
    for i, l in enumerate(lineas):
        ax.text(x, y - i * h * 1.35, " ".join(l.upper()), fontsize=fs(h), weight="bold", va="top", fontfamily="Liberation Serif")
    yy = y - len(lineas) * h * 1.35 - 1
    ax.plot([x, x + 120], [yy, yy], lw=0.5, color=C.TINTA)
    ax.text(x, yy - 2.5, sub, fontsize=fs(2.1), style="italic", va="top", fontfamily="Liberation Serif", color=C.GRIS)
    return yy - 9


def d1():
    """Eje central: título centrado, índice liviano bajo el título, dibujo al centro entre dos columnas
    simétricas y una franja inferior con cifras, problemas y cajetín."""
    p = PAL["P1"]; fig, ax = base_a1()
    titulo_centrado(ax, p, 841, 578, "Engorda en mar", "atlas de la salmonicultura en Chile · componente 4")
    D.recuadro(ax, 18, 540, 805, 14); D.etiquetas_indice(ax, 24, 547, 793, RES4)
    D.recuadro(ax, 18, 112, 150, 420, "Cuatro capas")
    LJ.bloque_texto(ax, 24, 518, 44, [INTRO4], h=1.7, color=C.GRIS)
    D.axo_capas(ax, (185, 118, 470, 410), 24, col_w=40, sep=82)
    D.recuadro(ax, 673, 432, 150, 100, "El ciclo en el mar"); D.ciclo(ax, 679, 514, 140)
    D.recuadro(ax, 673, 112, 150, 314, "Una jaula")
    jc, jv = A.geo("JA.01"); A.iso_linea(ax, jc, jv, caja=(680, 250, 136, 160), az=215, el=24, z=5)
    LJ.bloque_texto(ax, 679, 240, 46, ["30 × 30 m y 20 m de red: si fuera un prisma, ≈ 18.000 m³. A 20 kg/m³ serían ≈ 360 t de peces "
                                       "en una jaula; el cono del fondo lo reduce [cálculo, I].", "Un módulo de 12 jaulas: del orden de 4.000 t [cálculo, I]."], h=1.7)
    D.recuadro(ax, 18, 22, 330, 82, "Cifras")
    for k, (v, t, fu) in enumerate((("704.832 t", "cosecha neta de salmónidos en 2024", "RPL / Aquabench"),
                                     ("> 1.300", "centros de engorda en el mar", "CIPER / Terram 2024"),
                                     ("310,6 / 286,4", "miles de t en Los Lagos y Aysén (2024)", "Subpesca 2025"))):
        C.cifra(ax, 24 + k * 108, 88, v, t, fu, w=32)
    D.recuadro(ax, 356, 22, 309, 82, "Problemas e impactos"); D.problemas(ax, 362, 90, 88)
    cajetin(ax, 673, 22, 150, 82)
    reestilar(fig, ax, p, 841, 594, indices=False)
    return fig, p


def d2():
    """Tres bandas, lectura en Z: arriba título y cifras grandes, al medio el dibujo a todo el ancho
    con las capas a su izquierda, abajo cuatro módulos iguales."""
    p = PAL["P1"]; fig, ax = base_a1()
    yy = titulo_izq(ax, 22, 578, ["Engorda", "en mar"], "atlas de la salmonicultura en Chile · componente 4", h=7.0)
    LJ.bloque_texto(ax, 22, yy, 70, [INTRO4], h=1.7, color=C.GRIS)
    for k, (v, t, fu) in enumerate((("704.832 t", "cosecha neta de salmónidos en 2024", "RPL / Aquabench"),
                                     ("> 1.300", "centros de engorda en el mar", "CIPER / Terram 2024"),
                                     ("310,6 / 286,4", "miles de t en Los Lagos y Aysén (2024)", "Subpesca 2025"))):
        C.cifra(ax, 330 + k * 165, 574, v, t, fu, w=40)
    ax.plot([18, 823], [518, 518], lw=0.4, color=C.TINTA, ls=D.SEG)
    D.axo_capas(ax, (250, 188, 520, 322), 24, col_w=48, sep=74)
    ax.plot([18, 823], [178, 178], lw=0.4, color=C.TINTA, ls=D.SEG)
    W = (805 - 24) / 4
    xs = [18 + k * (W + 8) for k in range(4)]
    D.recuadro(ax, xs[0], 22, W, 148, "El ciclo en el mar"); D.ciclo(ax, xs[0] + 6, 140, W - 12)
    D.recuadro(ax, xs[1], 22, W, 148, "Una jaula")
    jc, jv = A.geo("JA.01"); A.iso_linea(ax, jc, jv, caja=(xs[1] + 6, 75, W - 12, 75), az=215, el=24, z=5)
    LJ.bloque_texto(ax, xs[1] + 6, 70, 58, ["30 × 30 m y 20 m de red: ≈ 18.000 m³ si fuera un prisma; a 20 kg/m³, ≈ 360 t [cálculo, I]."], h=1.7)
    D.recuadro(ax, xs[2], 22, W, 148, "Problemas e impactos"); D.problemas(ax, xs[2] + 6, 154, 56)
    D.recuadro(ax, xs[3], 22, W, 148, "Índice del atlas")
    D.tira_indice(ax, xs[3] + 4, 66, W - 8, 90, resaltar=RES4, filas=5)
    cajetin(ax, xs[3] + 4, 26, W - 8, 36, centro=False)
    reestilar(fig, ax, p, 841, 594, indices=False)
    return fig, p


def d3():
    """Póster asimétrico: el dibujo ocupa dos tercios a la izquierda, de alto completo; a la derecha una
    sola columna se lee de arriba abajo como una ficha, y termina en el índice y el cajetín."""
    p = PAL["P1"]; fig, ax = base_a1()
    D.axo_capas(ax, (70, 30, 470, 530), 22, col_w=30, sep=110)
    ax.plot([566, 566], [18, 576], lw=0.4, color=C.TINTA, ls=D.SEG)
    RX, RW = 578, 245
    yy = titulo_izq(ax, RX, 578, ["Engorda", "en mar"], "atlas de la salmonicultura en Chile · componente 4", h=6.5)
    yy = LJ.bloque_texto(ax, RX, yy, 78, [INTRO4], h=1.7, color=C.GRIS) - 4
    for k, (v, t, fu) in enumerate((("704.832 t", "cosecha 2024", "RPL / Aquabench"), ("> 1.300", "centros en el mar", "CIPER / Terram"),
                                     ("310,6 / 286,4", "miles de t, Los Lagos y Aysén", "Subpesca 2025"))):
        C.cifra(ax, RX + k * 82, yy, v, t, fu, w=24)
    D.recuadro(ax, RX - 4, 425, RW + 4, 75, "El ciclo en el mar"); D.ciclo(ax, RX + 2, 490, RW - 10)
    D.recuadro(ax, RX - 4, 305, RW + 4, 114, "Una jaula"); D.jaula(ax, RX + 2, 405, RW - 8, 92)
    D.recuadro(ax, RX - 4, 210, RW + 4, 89, "Problemas e impactos"); D.problemas(ax, RX + 2, 285, 76)
    D.tira_indice(ax, RX - 4, 106, RW + 4, 98, resaltar=RES4, filas=3)
    cajetin(ax, RX - 4, 22, RW + 4, 78)
    reestilar(fig, ax, p, 841, 594, indices=False)
    return fig, p


def propuesta(nombre):
    if nombre in ("P1", "P2", "D1", "D2", "D3"):
        fig, p = {"P1": p1, "P2": p2, "D1": d1, "D2": d2, "D3": d3}[nombre]()
        fig.savefig(os.path.join(OUT, f"{nombre}.png"), dpi=150, facecolor=p["bg"])
    else:
        p = PAL["P2"]
        fig, _ = V.v1(); ax = fig.axes[0]
        top = max(t.get_position()[1] for t in ax.texts if t.get_text() in ("SUPERFICIE",)) + 3.5
        ax.add_patch(R_((3.6, 31.0), 31.5, top - 31.0, fc="none", ec=C.TINTA, lw=0.4, ls=D.SEG, zorder=3))
        ax.add_patch(R_((3.6, 11.5), PW_ - 7.2, 17.0, fc="none", ec=C.TINTA, lw=0.4, ls=D.SEG, zorder=3))
        reestilar(fig, ax, p, V.PW, V.PH, indices=False)
        fig.savefig(os.path.join(OUT, f"{nombre}.png"), dpi=1080 / (V.PW / 25.4), facecolor=p["bg"])
    plt.close(fig); print(nombre, "lista", flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in (sys.argv[2:] or ["P1", "P2", "P3"]):
        propuesta(n)
