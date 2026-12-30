"""Piezas de la lámina 04 con posición libre, para probar diagramaciones (propuestas P1 y P2)."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import componentes as C

A, I, S, LJ = C.A, C.I, C.S, C.LJ
fs, TINTA, GRIS, ROJO = LJ.fs, C.TINTA, C.GRIS, C.ROJO
SEG = (0, (9, 6))


def recuadro(ax, x, y, w, h, titulo=None, n=None, serif=False):
    """Recuadro de línea segmentada, sin relleno; título en la esquina."""
    ax.add_patch(Rectangle((x, y), w, h, fc="none", ec=TINTA, lw=0.5, ls=SEG, zorder=3))
    if titulo:
        tx = x + 3
        if n is not None:
            C.numero(ax, x + 5, y + h - 5, n, ROJO); tx = x + 9.5
        ax.text(tx, y + h - 5, titulo.upper(), fontsize=fs(2.3), weight="bold", va="center", zorder=12,
                fontfamily="Liberation Serif" if serif else None)
    return x + 3, y + h - 11


CAPAS_TXT = [("A", "SUPERFICIE", "Pasillos y flotadores de acero, cerco antilobos de 2,5 m, pajareras, pontón (PO.01) y plataforma de mortalidad (PO.02).", "SEA · SMA · AKVA"),
             ("B", "REDES", "Pecera de 30 × 30 m y 20 m de profundidad total con fondo cónico; lobera envolvente de 25 m.", "SEA Isla Italia · SMA Isla Melchor"),
             ("C", "FONDEO", "Cabos a boyas de 1.500–2.000 L y cadenas a muertos de hormigón de 8–12 t; en planta se abre mucho más que el módulo.", "SMA Isla Melchor · distancias [I]"),
             ("D", "FONDO MARINO", "Bajo las jaulas cae alimento no comido y fecas; en sitios sin corriente el sedimento pierde oxígeno.", "CIPER / Terram 2024 · huella [I]")]


def axo_capas(ax, caja, col_x, col_w=34, sep=34):
    caras, curvas = C.capas_S(S.modulo, 0, 0, fondeo=True, prof_fondo=40.0)
    DZS, DZF = 110.0, -95.0
    sup, red, fon = [], [], []
    for (capa, t, V, F) in caras:
        if capa in C.SUPERFICIE:
            sup.append((t, V + np.array([0, 0, DZS]), F))
        elif capa == "08_fondeo":
            fon.append((t, V, F))
        else:
            red.append((t, V, F))
    cur = [P + np.array([0, 0, DZS]) if capa in C.SUPERFICIE else P for (capa, P) in curvas]
    LX, LY = 195.0, 67.5
    sup += C.subir(C.capturar(lambda: (I.ponton(LX + 25, LY / 2), I.plataforma(LX + 25, LY / 2 - 22))), DZS)
    zf = -40.0 + DZF
    fondo = [("terreno", np.array([(-150, -150, zf), (LX + 150, -150, zf), (LX + 150, LY + 150, zf), (-150, LY + 150, zf)]), [(0, 1, 2, 3)])]
    ang = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    fondo.append(("sedimento", np.c_[LX / 2 + (LX / 2 + 25) * np.cos(ang), LY / 2 + (LY / 2 + 25) * np.sin(ang), np.full(40, zf + 2.0)], [tuple(range(40))]))
    tr, s, _ = A.iso_linea(ax, fondo + fon + red + sup, cur, caja=caja, az=215, el=30, z=5, devolver=True)
    for (x, y) in ((0, 0), (LX, 0), (LX, LY), (0, LY)):
        for (z0, z1) in ((DZS, 0.0), (-25.0, zf)):
            a, b = tr(np.array([x, y, z0])), tr(np.array([x, y, z1]))
            ax.plot([a[0], b[0]], [a[1], b[1]], lw=0.3, color=TINTA, ls=(0, (2, 1.5)), zorder=6)
    ys = []
    for (z, (l, t, txt, fu)) in zip((DZS, -5, -40, zf), CAPAS_TXT):
        q = tr(np.array([0.0, 0.0, z])); y = q[1] if not ys else min(q[1], ys[-1] - sep); ys.append(y)
        A.leader(ax, (col_x + col_w * 1.33 + 2, y + 1.5), q, color=TINTA, lw=0.3)
        ax.add_patch(Rectangle((col_x, y - 1.5), 6, 6, fc=TINTA, ec="none", zorder=12))
        ax.text(col_x + 3, y + 1.5, l, fontsize=fs(2.2), color="white", weight="bold", ha="center", va="center", zorder=13)
        ax.text(col_x + 8, y + 1.5, t, fontsize=fs(2.1), weight="bold", va="center", zorder=12)
        yy = LJ.bloque_texto(ax, col_x, y - 3, col_w, [txt], h=1.55, zorder=12)
        ax.text(col_x, yy - 0.5, fu, fontsize=fs(1.3), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top", zorder=12)
    return tr


def ciclo(ax, x, y, w):
    ax.plot([x, x + w], [y - 30, y - 30], lw=0.8, color=TINTA)
    paso = w / 3.4
    hitos = [("Siembra", "smolt de 70–300 g", "Terram 2010", 18), ("Engorda", "hasta 2 años; 6–16 °C; hasta 20 kg/m³", "FAO", 34),
             ("Cosecha", "desde 2 kg; ayuno de hasta 3 días antes", "FAO", 48), ("Descanso", "al menos 6 semanas sin peces", "FAO", 0)]
    for k, (tit, txt, fu, L) in enumerate(hitos):
        xx = x + k * paso
        ax.plot([xx, xx], [y - 32, y - 27], lw=0.8, color=TINTA)
        if L:
            C.pez(ax, xx + L * 0.1, y - 15, L * 0.8, plateado=True)
        ax.text(xx, y - 36, tit, fontsize=fs(2.0), weight="bold", va="top")
        LJ.bloque_texto(ax, xx, y - 41, 24, [txt], h=1.5)
        ax.text(xx, y - 53, fu, fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    ax.text(x, y - 60, "Peso de cosecha en los 10 mejores centros: 5,7 kg en promedio (Skretting vía Aquafeed, 2023).", fontsize=fs(1.5), color=GRIS, va="top")


def jaula(ax, x, y, w, h):
    jc, jv = A.geo("JA.01")
    A.iso_linea(ax, jc + A.persona(-18, -18, 0), jv, caja=(x, y - h, w * 0.5, h), az=215, el=24, z=5)
    LJ.bloque_texto(ax, x + w * 0.53, y - 2, 44, ["30 × 30 m y 20 m de red: si fuera un prisma, ≈ 18.000 m³. Con la densidad máxima de 20 kg/m³ "
                                                 "serían ≈ 360 t de peces en una jaula; el cono del fondo lo reduce [cálculo, I].",
                                                 "Un módulo de 12 jaulas: del orden de 4.000 t [cálculo, I]."], h=1.7)


def cifras(ax, x, y, w):
    for k, (v, t, fu) in enumerate((("704.832 t", "cosecha neta de salmónidos en 2024", "RPL / Aquabench"),
                                     ("> 1.300", "centros de engorda en el mar", "CIPER / Terram, columna 2024"),
                                     ("310,6 / 286,4", "miles de t en Los Lagos y Aysén (2024)", "Subpesca, Informe Sectorial 2025"))):
        C.cifra(ax, x + k * w / 3, y, v, t, fu, w=30)


IMP = ["Escapes: ≈ 42.000 coho por una rotura de red en Calbuco (2025); se recapturó el 3 %.",
       "Lobos marinos: 26 lobos y 8.562 salmones muertos en interacciones reportadas.",
       "Temporales: en 2020 un viento dañó 16 de 18 jaulas del centro Caicura (Hualaihué).",
       "Fouling: algas, ascidias y bivalvos en la red; controlarlo cuesta 5–10 % del costo.",
       "Fondo: 403 de 1.302 informes ambientales (31 %) en áreas protegidas, anaeróbicos (2012–2023)."]


def problemas(ax, x, y, ancho):
    yy = LJ.bloque_texto(ax, x, y, ancho, IMP, h=1.8, zorder=12)
    ax.text(x, yy - 1, "BioBioChile 2025 y 2020 · Subpesca FIPA · IFOP 2013 · CIPER / Terram 2024", fontsize=fs(1.3), color=GRIS, style="italic", va="top")


def tira_indice(ax, x, y, w, h, resaltar=(), filas=2):
    """Índice de códigos en una franja: celdas segmentadas con huella, código y nombre."""
    cods = list(A.CODIGOS); n = len(cods); cols = (n + filas - 1) // filas; cw = w / cols; ch = h / filas
    for i, c in enumerate(cods):
        cx = x + (i % cols) * cw; cy = y + h - (i // cols + 1) * ch
        if c in resaltar:
            ax.add_patch(Rectangle((cx + 0.8, cy + 0.8), cw - 1.6, ch - 1.6, fc="none", ec=TINTA, lw=0.9, zorder=3))
        ax.add_patch(Rectangle((cx, cy), cw, ch, fc="none", ec=TINTA, lw=0.35, ls=SEG, zorder=3))
        caras, curvas = A.geo(c)
        A.huella(ax, caras, (cx + 2, cy + 2.5, cw * 0.3, ch - 9))
        ax.text(cx + 2, cy + ch - 2, c, fontsize=fs(1.9), weight="bold", va="top", color=ROJO if c in resaltar else TINTA)
        LJ.bloque_texto(ax, cx + cw * 0.36, cy + ch - 7, 14, [A.CAT[c]["nombre"]], h=1.4)


def etiquetas_indice(ax, x, y, w, resaltar=(), serif=True):
    """Índice liviano: los 19 códigos en una línea, los de la lámina en negrita y enmarcados."""
    cods = list(A.CODIGOS); paso = w / len(cods)
    for i, c in enumerate(cods):
        cx = x + i * paso + paso / 2
        on = c in resaltar
        ax.text(cx, y, c, fontsize=fs(2.4), ha="center", va="center", weight="bold" if on else "normal",
                fontfamily="Liberation Serif" if serif else None, zorder=12)
        if on:
            ax.add_patch(Rectangle((cx - paso / 2 + 1, y - 3.2), paso - 2, 6.4, fc="none", ec=TINTA, lw=0.5, zorder=3))
