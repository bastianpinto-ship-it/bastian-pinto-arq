#!/usr/bin/env python3
"""Atlas de la salmonicultura · láminas verticales nativas 4:5 para abrir en Instagram.

Página de 108 × 135 mm: a 1080 × 1350 px el texto se lee en un celular. Reusa la geometría y el dibujo de línea
del atlas (componentes.py / atlas.py). Salida en <carpeta>/instagram/vertical/: Vnn_nombre.png y .pdf (vectorial).
Uso: python vertical.py <carpeta salmoneras> [1 2 3]
"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import componentes as C

A, I, S, LJ = C.A, C.I, C.S, C.LJ
fs, TINTA, GRIS, ROJO, AZUL = LJ.fs, C.TINTA, C.GRIS, C.ROJO, C.AZUL
PW, PH, M = 108.0, 135.0, 6.0


def pagina(k, titulo, intro):
    fig = plt.figure(figsize=(PW / 25.4, PH / 25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, PW); ax.set_ylim(0, PH); ax.set_aspect("equal"); ax.axis("off")
    ax.text(M, PH - 5, "ATLAS DE LA SALMONICULTURA EN CHILE", fontsize=fs(1.6), color=GRIS, va="top")
    ax.text(PW - M, PH - 5, f"{k} / 3", fontsize=fs(1.6), color=GRIS, va="top", ha="right")
    y = PH - 10.5
    for ln in titulo:
        ax.text(M, y, ln, fontsize=fs(4.0), weight="bold", va="top"); y -= 6.2
    y = LJ.bloque_texto(ax, M, y - 1, 66, [intro], h=1.85, color=GRIS, interlinea=1.5)
    ax.plot([M, PW - M], [y - 0.5, y - 0.5], lw=0.5, color=TINTA)
    return fig, ax, y - 2


def pie(ax, fuentes):
    ax.plot([M, PW - M], [10.5, 10.5], lw=0.5, color=TINTA)
    ax.text(M, 8.8, "Bastián Pinto Gallardo · diciembre 2026", fontsize=fs(1.55), va="top")
    ax.text(PW - M, 8.8, "[I] = interpretado", fontsize=fs(1.45), color=GRIS, va="top", ha="right")
    ax.text(M, 5.6, fuentes, fontsize=fs(1.3), color=GRIS, style="italic", va="top")


def etiqueta(ax, x, y, letra, tit, txt, q, ancho=25):
    A.leader(ax, (x + 30, y - 0.8), q, color=TINTA, lw=0.35)
    ax.add_patch(Rectangle((x, y - 3.3), 4.2, 4.2, fc=TINTA, ec="none", zorder=12))
    ax.text(x + 2.1, y - 1.2, letra, fontsize=fs(2.0), color="white", weight="bold", ha="center", va="center", zorder=13)
    ax.text(x + 5.6, y - 1.2, tit, fontsize=fs(2.0), weight="bold", va="center", zorder=12)
    return LJ.bloque_texto(ax, x, y - 5.2, ancho, [txt], h=1.6, interlinea=1.45, zorder=12)


def cifra(ax, x, y, v, t, w=27):
    ax.text(x, y, v, fontsize=fs(3.2), weight="bold", va="top")
    LJ.bloque_texto(ax, x, y - 5.2, w, [t], h=1.5, interlinea=1.4)


def columna(ax, top, base, rot, tr, ancla):
    """Etiquetas repartidas a alturas fijas en la columna izquierda, con guía al punto del dibujo."""
    paso = (top - base) / len(rot)
    for i, (z, l, t, txt) in enumerate(rot):
        y = top - 2 - i * paso
        etiqueta(ax, M, y, l, t, txt, tr(np.array([ancla[0], ancla[1], z])))


# ---------------------------------------------------------------- V1 · balsa-jaula y centro por capas
def v1():
    fig, ax, top = pagina(1, ["UN CENTRO DE SALMONES,", "POR CAPAS"],
                          "Un módulo de 12 jaulas de 30 × 30 m en un fiordo, separado en lo que flota, las redes, "
                          "el fondeo que lo ancla y el fondo donde cae lo que sobra.")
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
    tr, s, _ = A.iso_linea(ax, fondo + fon + red + sup, cur, caja=(36, 33, PW - 36 - M, top - 35), az=215, el=30, z=5, devolver=True)
    for (x, y) in ((0, 0), (LX, 0), (LX, LY), (0, LY)):
        for (z0, z1) in ((DZS, 0.0), (-25.0, zf)):
            a, b = tr(np.array([x, y, z0])), tr(np.array([x, y, z1]))
            ax.plot([a[0], b[0]], [a[1], b[1]], lw=0.3, color=TINTA, ls=(0, (2, 1.5)), zorder=6)
    capas = [(DZS, "A", "SUPERFICIE", "Pasillos y flotadores de acero, cerco antilobos, pontón y plataforma de mortalidad."),
             (-5, "B", "REDES", "Pecera de 30 × 30 m y 20 m de fondo; lobera envolvente."),
             (-40, "C", "FONDEO", "Cabos, boyas y cadenas a muertos de hormigón de 8–12 t."),
             (zf, "D", "FONDO", "Cae alimento y fecas; sin corriente, el sedimento pierde oxígeno.")]
    columna(ax, top, 33, capas, tr, (0.0, 0.0))
    ax.plot([M, PW - M], [29, 29], lw=0.3, color=GRIS)
    cifra(ax, M, 27, "704.832 t", "de salmónidos cosechados en Chile en 2024")
    cifra(ax, M + 33, 27, "> 1.300", "centros de engorda en el mar")
    cifra(ax, M + 66, 27, "≈ 360 t", "cabrían en una jaula a 20 kg/m³ [cálculo, I]")
    pie(ax, "SEA · SMA · AKVA · RPL/Aquabench · CIPER/Terram 2024 · distancias y fondo (40 m) [I]")
    return fig, "V01_centro_por_capas"


# ---------------------------------------------------------------- V2 · IMTA
def v2():
    fig, ax, top = pagina(2, ["IMTA: EL SALMÓN Y LAS", "ESPECIES QUE LIMPIAN"],
                          "Algas que toman los nutrientes disueltos y choritos, erizos y pepinos de mar que comen las "
                          "partículas que deja la jaula.")
    LV = {"ALG": 70.0, "CHO": 35.0, "FON": -100.0}
    jc, jv = A.geo("JA.01")
    capas, curvas = [], []
    ca, cu = C.lineas_cultivo(LV["ALG"], 4, 6, -60, 90, [-40, -30, -20, 50, 60, 70], 6, "alga"); capas += ca; curvas += cu
    ca, cu = C.lineas_cultivo(LV["CHO"], 8, 4, -60, 90, [-35, -25, 55, 65], 5, "chorito"); capas += ca; curvas += cu
    capas += list(jc); curvas += list(jv)
    zf = LV["FON"]
    capas.append(("terreno", np.array([(-70, -50, zf), (100, -50, zf), (100, 80, zf), (-70, 80, zf)]), [(0, 1, 2, 3)]))
    ang = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    capas.append(("sedimento", np.c_[15 + 30 * np.cos(ang), 15 + 26 * np.sin(ang), np.full(32, zf + 1.0)], [tuple(range(32))]))
    capas += C.capturar(lambda: [I.box(C.K, "jaula de fondo", x, y, zf + 1, x + 5, y + 5, zf + 3, I.C_ACC) for x in (-10, 8, 26) for y in (-5, 22)])
    tr, s, _ = A.iso_linea(ax, capas, curvas, caja=(36, 35, PW - 36 - M, top - 37), az=215, el=26, z=5, devolver=True)
    s0 = tr(np.array([15, 15, -10.0]))
    C.flecha(ax, s0, tr(np.array([60, 60, LV["ALG"]])), rad=-0.3, color=AZUL, lw=1.0)
    C.flecha(ax, s0, tr(np.array([60, 55, LV["CHO"]])), rad=-0.2, color="#8a7b66", lw=1.0)
    C.flecha(ax, tr(np.array([15, 15, -22.0])), tr(np.array([15, 15, zf + 3])), rad=0.1, color="#8a7b66", lw=1.0)
    rot = [(LV["ALG"], "A", "ALGAS", "Toman nitrógeno y fósforo disueltos (azul)."),
           (LV["CHO"], "B", "CHORITOS", "Filtran partículas finas: alimento y fecas (café)."),
           (0.0, "C", "SALMÓN", "La especie que se alimenta y deja los residuos."),
           (zf, "D", "FONDO", "Erizos y pepinos de mar aprovechan lo que cae.")]
    columna(ax, top, 35, rot, tr, (-60.0, -40.0))
    ax.plot([M, PW - M], [31, 31], lw=0.3, color=GRIS)
    cifra(ax, M, 29, "≈ 50 kg", "de nitrógeno quedan en el agua por tonelada de salmón [cálculo]")
    cifra(ax, M + 33, 29, "≈ 9 kg", "de fósforo por tonelada, casi la mitad en partículas [cálculo]")
    cifra(ax, M + 66, 29, "≈ 220 ha", "de huiro para equilibrar el nitrógeno de un centro de ≈ 3.000 t")
    pie(ax, "Wang y otros 2012 · Fossberg y otros 2018 · Chopin vía AQUA 2016 · disposición [I]")
    return fig, "V02_imta"


# ---------------------------------------------------------------- V3 · síntesis en un fiordo
def v3():
    fig, ax, top = pagina(3, ["LA SALMONICULTURA", "EN UN FIORDO"],
                          "Del huevo al contenedor: la piscicultura y la planta en la costa, el centro de cultivo al medio "
                          "y, en rojo, la ruta del wellboat. Fiordo genérico [I].")
    Tr, lug = A.bloque(ax, (M, 50, PW - 2 * M, top - 54))
    cx, cy, _ = lug["centro"]
    items = [("1", "Piscicultura RAS", "smolt con 99,5 % del agua recirculada", lug["ras"], (0, 7)),
             ("2", "Wellboat", "lleva 400 t de peces vivos por viaje", lug["wellboat"], (-3, 10)),
             ("3", "Centro de cultivo", "12 jaulas de 30 × 30 m, hasta 2 años", lug["centro"], (3, -9)),
             ("4", "Pontón", "4 silos, 240 t de alimento", lug["ponton"], (-10, 6)),
             ("5", "Ensilaje", "mortalidad molida en ácido", (cx + 110, cy - 20, 0), (9, 7)),
             ("6", "Planta de proceso", "200 t de pescado al día", lug["planta"], (0, 7))]
    for (n, nom, txt, p, (dx, dy)) in items:
        q = Tr(np.array(p, float))[0]
        C.numero(ax, q[0] + dx, q[1] + dy, n, ROJO)
        ax.plot([q[0], q[0] + dx], [q[1], q[1] + dy], lw=0.4, color=ROJO, zorder=11)
        ax.add_patch(plt.Circle(q, 0.6, fc=ROJO, ec="none", zorder=11))
    y = 46
    for k, (n, nom, txt, _, _d) in enumerate(items):
        x = M + (k % 2) * 49; yy = y - (k // 2) * 9
        C.numero(ax, x + 2.4, yy - 1.6, n, ROJO)
        ax.text(x + 6, yy - 1.6, nom, fontsize=fs(1.9), weight="bold", va="center")
        ax.text(x + 6, yy - 5.2, txt, fontsize=fs(1.55), va="center")
    ax.plot([M, PW - M], [20, 20], lw=0.3, color=GRIS)
    ax.text(M, 18.5, "704.832 t", fontsize=fs(3.2), weight="bold", va="top")
    ax.text(M, 13.6, "cosechadas en 2024", fontsize=fs(1.6), va="top")
    ax.text(M + 52, 18.5, "USD 6.370 M", fontsize=fs(3.2), weight="bold", va="top")
    ax.text(M + 52, 13.6, "exportados en 2024", fontsize=fs(1.6), va="top")
    pie(ax, "Cifras con fuente en cada lámina del atlas · RPL/Aquabench · Aduanas vía SeafoodSource")
    return fig, "V03_fiordo"


if __name__ == "__main__":
    base = os.path.join(sys.argv[1], "instagram", "vertical"); os.makedirs(base, exist_ok=True)
    fns = {"1": v1, "2": v2, "3": v3}
    for k in (sys.argv[2:] or ["1", "2", "3"]):
        fig, nom = fns[k]()
        fig.savefig(os.path.join(base, nom + ".png"), dpi=1080 / (PW / 25.4), facecolor="white")
        fig.savefig(os.path.join(base, nom + ".pdf"), facecolor="white")
        plt.close(fig); print(nom, "listo", flush=True)
