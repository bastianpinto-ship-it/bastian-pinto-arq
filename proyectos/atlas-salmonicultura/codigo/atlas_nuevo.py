#!/usr/bin/env python3
"""Atlas de la salmonicultura · diagramación D1 (eje central), estilo P1 (crema y tinta verde gris).

Cada lámina se dibuja con su función original y luego sus bloques se trasladan (y escalan) a la diagramación
nueva: el dibujo principal ocupa dos tercios a la izquierda; a la derecha, una columna se lee como ficha
(título, texto, módulos, índice y cajetín). Todo sigue vectorial.
Salida: <carpeta>/atlas_d3/atlas_cNN_nombre.png y .pdf
Uso: python atlas_d3.py <carpeta salmoneras> 04 11 ...  (sin números: todas)
"""
import os, sys, textwrap
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.transforms import Affine2D
from matplotlib.collections import Collection
from matplotlib.patches import Patch, Rectangle, FancyArrowPatch
from matplotlib.lines import Line2D
from matplotlib.text import Text
from matplotlib.image import AxesImage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import componentes as C
import instagram as G
import propuestas as P
import diagramas as D

A, LJ, fs = C.A, C.LJ, C.LJ.fs
PAL = P.PAL["P1"]
LX0, LX1, LY0, LY1 = 18.0, 560.0, 22.0, 576.0          # zona del dibujo principal
RX, RW = 578.0, 245.0                                 # columna ficha
RESALTAR = {}


def ancla(a, ax):
    """Punto en mm de la lámina que decide a qué bloque pertenece el artista."""
    try:
        if isinstance(a, Text):
            return np.array(a.get_position(), float)
        if isinstance(a, Line2D):
            x, y = a.get_data(); return np.array([np.mean(x), np.mean(y)])
        if isinstance(a, AxesImage):
            e = a.get_extent(); return np.array([(e[0] + e[1]) / 2, (e[2] + e[3]) / 2])
        if isinstance(a, FancyArrowPatch):
            p = a._posA_posB if getattr(a, "_posA_posB", None) else None
            if p: return (np.array(p[0]) + np.array(p[1])) / 2
        if isinstance(a, Patch):
            v = a.get_patch_transform().transform(a.get_path().vertices)
            return v.mean(axis=0)
        if isinstance(a, Collection):
            ps = [p.vertices for p in a.get_paths() if len(p.vertices)]
            if ps:
                v = np.vstack(ps)
                if a.get_offsets() is not None and len(a.get_offsets()) and not np.allclose(a.get_offsets(), 0):
                    v = np.asarray(a.get_offsets())
                return v.mean(axis=0)
    except Exception:
        pass
    return None


def extension(a):
    """Caja (x0, y0, x1, y1) en mm de lo que dibuja el artista."""
    try:
        if isinstance(a, Text):
            x, y = a.get_position(); t = a.get_text()
            w = len(t) * a.get_fontsize() * 0.3528 * 0.52; h = a.get_fontsize() * 0.3528
            ha = a.get_ha(); x0 = x - w / 2 if ha == "center" else x - w if ha == "right" else x
            return (x0, y - h, x0 + w, y + h * 0.3)
        if isinstance(a, Line2D):
            x, y = a.get_data(); return (min(x), min(y), max(x), max(y))
        if isinstance(a, AxesImage):
            e = a.get_extent(); return (e[0], e[2], e[1], e[3])
        if isinstance(a, FancyArrowPatch) and getattr(a, "_posA_posB", None):
            (x0, y0), (x1, y1) = a._posA_posB; return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        if isinstance(a, Patch):
            v = a.get_patch_transform().transform(a.get_path().vertices); return (*v.min(axis=0), *v.max(axis=0))
        if isinstance(a, Collection):
            ps = [p.vertices for p in a.get_paths() if len(p.vertices)]
            if ps:
                v = np.vstack(ps); return (*v.min(axis=0), *v.max(axis=0))
    except Exception:
        pass
    return None


def union(cajas):
    cajas = [k for k in cajas if k is not None and np.all(np.isfinite(k))]
    if not cajas:
        return None
    a = np.array(cajas); return (a[:, 0].min(), a[:, 1].min(), a[:, 2].max(), a[:, 3].max())


def escalar(a, s):
    if abs(s - 1) < 1e-3:
        return
    if isinstance(a, Text):
        a.set_fontsize(a.get_fontsize() * s)
    elif isinstance(a, Line2D):
        a.set_linewidth(a.get_linewidth() * s); a.set_markersize(a.get_markersize() * s)
    elif isinstance(a, FancyArrowPatch):
        a.set_linewidth(a.get_linewidth() * s); a.set_mutation_scale(a.get_mutation_scale() * s)
    elif isinstance(a, Patch):
        a.set_linewidth(a.get_linewidth() * s)
    elif isinstance(a, Collection):
        a.set_linewidths(np.asarray(a.get_linewidths()) * s)


def mover(ax, a, caja, dest, s):
    """Traslada el artista del bloque caja (x0,y0,x1,y1) a dest (x,y esquina inferior izquierda) con escala s."""
    T = Affine2D().translate(-caja[0], -caja[1]).scale(s).translate(dest[0], dest[1])
    if isinstance(a, Text):
        x, y = a.get_position(); q = T.transform((x, y)); a.set_position(q)
    elif isinstance(a, FancyArrowPatch) and getattr(a, "_posA_posB", None):
        p0, p1 = a._posA_posB; a.set_positions(T.transform(p0), T.transform(p1))
    elif isinstance(a, AxesImage):
        e = a.get_extent(); p0 = T.transform((e[0], e[2])); p1 = T.transform((e[1], e[3])); a.set_extent((p0[0], p1[0], p0[1], p1[1]))
    else:
        a.set_transform(T + ax.transData)
    escalar(a, s)


def dentro(p, caja):
    return p is not None and caja[0] <= p[0] <= caja[2] and caja[1] <= p[1] <= caja[3]


REG = {  # bloques propios de la diagramación nueva, donde los del carrusel no sirven (mm de la lámina A1)
    "01": ((86, 280, 430, 548), [(430, 280, 755, 560), (86, 140, 440, 270), (520, 150, 755, 275), (86, 95, 345, 140)]),
    "02": ((86, 335, 392, 548), [(392, 325, 760, 562), (86, 282, 755, 334), (86, 112, 330, 282), (330, 160, 755, 240)]),
    "03": ((86, 290, 520, 548), [(520, 330, 755, 545), (86, 232, 755, 280), (520, 175, 755, 232), (225, 100, 500, 228), (86, 95, 225, 228)]),
    "11": ((86, 92, 645, 560), [(86, 95, 200, 410), (645, 240, 755, 410)]),
    "12": ((86, 235, 755, 560), [(86, 70, 320, 110)]),
    "14": ((86, 240, 455, 548), [(455, 330, 755, 562), (86, 92, 470, 238), (560, 165, 700, 240)]),
}


def regiones(n):
    if n in REG:
        return REG[n]
    """Bloque principal y módulos, desde los recortes del carrusel; se quitan los que caen dentro del principal."""
    rec = [r[0] for r in G.RECORTES[n]]
    hero = rec[0]; mods = []
    for c in rec[1:]:
        ix = max(0, min(c[2], hero[2]) - max(c[0], hero[0])) * max(0, min(c[3], hero[3]) - max(c[1], hero[1]))
        if ix > 0.5 * (c[2] - c[0]) * (c[3] - c[1]):
            continue
        mods.append(c)
    return hero, mods


def colocar(mods, x, w, tope, piso, sep=8):
    """Apila módulos en una columna de ancho w; devuelve (caja, destino, escala, recuadro) y los que no caben."""
    ss = [min(1.6, (w - 8) / (c[2] - c[0])) for c in mods]
    alto = sum((c[3] - c[1]) * s + sep for c, s in zip(mods, ss))
    if alto > tope - piso:
        f = max(0.6, (tope - piso) / alto); ss = [s * f for s in ss]
    out, resto, y = [], [], tope
    for c, s in zip(mods, ss):
        h = (c[3] - c[1]) * s
        if y - h - sep < piso - 0.5:
            resto.append(c); continue
        y -= h + sep
        out.append((c, (x + 4, y + 3), s, (x, y, w, h + 6)))
    return out, resto


def hacer(n, base):
    """Diagramación D1 (eje central), la que eligió Bastián el 29 dic."""
    fn, nom = C.LAMINAS[n]
    fig = fn(); ax = fig.axes[0]
    tit, intro = G.textos(ax, n)
    hero, mods = regiones(n)
    res = {t.get_text() for t in ax.texts if t.get_text() in A.CODIGOS and t.get_color() in (C.ROJO, A.ROJO)}
    MX0, MX1, MY0, MY1 = 18.0, 562.0, 112.0, 532.0       # dibujo principal
    CX, CW = 570.0, 253.0                                  # columna derecha
    artistas = list(ax.texts) + list(ax.lines) + list(ax.patches) + list(ax.collections) + list(ax.images)
    asign = {}
    for a in artistas:
        p = ancla(a, ax); k = None
        for i, cj in enumerate(mods):
            if dentro(p, cj):
                k = i; break
        if k is None and dentro(p, hero):
            k = "h"
        e = extension(a)
        if e is not None and (e[2] - e[0] > 600 or e[3] - e[1] > 480):     # marcos de la lámina original
            k = None; asign[id(a)] = None; continue
        if k is None and p is not None and 86 < p[0] < 755 and p[1] > 62:   # cerca de un bloque: se suma al más próximo
            todas = [("h", hero)] + list(enumerate(mods))
            def dist(cj):
                dx = max(cj[0] - p[0], 0, p[0] - cj[2]); dy = max(cj[1] - p[1], 0, p[1] - cj[3]); return np.hypot(dx, dy)
            kk, cj = min(todas, key=lambda t: dist(t[1]))
            if dist(cj) < 45:
                k = kk
        asign[id(a)] = k
    ext = {k: union([extension(a) for a in artistas if asign[id(a)] == k]) for k in ["h"] + list(range(len(mods)))}
    hero_e = ext["h"] or hero
    mods_e = [ext[i] or mods[i] for i in range(len(mods))]
    hw, hh = hero_e[2] - hero_e[0], hero_e[3] - hero_e[1]
    sh = min((MX1 - MX0) / hw, (MY1 - MY0) / hh, 2.2)
    dest_h = (MX0 + (MX1 - MX0 - hw * sh) / 2, MY0 + (MY1 - MY0 - hh * sh) / 2)
    destinos, resto = colocar(mods_e, CX, CW, MY1, MY0)
    # los que no caben van a la franja de abajo, al centro
    for k, c in enumerate(resto[:1]):
        w, h = c[2] - c[0], c[3] - c[1]
        s = min(1.0, 290 / w, 74 / h)
        destinos.append((c, (318 + (290 - w * s) / 2, 26 + (74 - h * s) / 2), s, (310, 22, 298, 82)))
    quitados = []
    dmap = {tuple(cj): (d, s) for (cj, d, s, _) in destinos}
    for a in artistas:
        k = asign[id(a)]; hecho = False
        if k == "h":
            mover(ax, a, hero_e, dest_h, sh); hecho = True
        elif k is not None and tuple(mods_e[k]) in dmap:
            d, s = dmap[tuple(mods_e[k])]; mover(ax, a, mods_e[k], d, s); hecho = True
        if not hecho:
            if isinstance(a, Text) and a.get_text().strip() and 86 < a.get_position()[0] < 755 and a.get_position()[1] > 62:
                quitados.append(a.get_text()[:40])
            a.remove()
    ax.add_patch(Rectangle((8, 8), 825, 578, fc="none", ec=C.TINTA, lw=1.0))
    P.titulo_centrado(ax, PAL, 841, 578, tit.lower(), f"atlas de la salmonicultura en Chile · lámina {n}")
    D.recuadro(ax, 18, 540, 805, 14); D.etiquetas_indice(ax, 24, 547, 793, tuple(res))
    for (_, _, _, box) in destinos:
        D.recuadro(ax, *box)
    if not destinos or all(b[3][0] != 310 for b in destinos):
        pass
    D.recuadro(ax, 18, 22, 284, 82)
    LJ.bloque_texto(ax, 25, 96, 96, [intro], h=2.75, color=C.TINTA, interlinea=1.4)
    if not any(b[3][0] == 310 for b in destinos):
        D.recuadro(ax, 310, 22, 298, 82)
        LJ.bloque_texto(ax, 317, 96, 102, ["Cada pieza lleva un código (franja de arriba) que la liga a su ficha en el catálogo (lámina 12). "
                                           "Medidas y cifras con fuente en cada recuadro y en el README; lo interpretado se marca [I]. "
                                           "Las escalas numéricas son las de la lámina A1 original; en esta diagramación valen las barras gráficas."], h=2.5, color=C.GRIS, interlinea=1.4)
    P.cajetin(ax, 616, 22, 207, 82)
    for t in ax.texts:
        if t.get_text() == "LÁMINA 04" and t.get_position()[1] > 90 and t.get_position()[0] > 600:
            t.set_text(f"LÁMINA {n}")
    P.reestilar(fig, ax, PAL, 841, 594, indices=False)
    out = os.path.join(base, "atlas_nuevo"); os.makedirs(out, exist_ok=True)
    fig.savefig(os.path.join(out, f"atlas_c{n}_{nom}.png"), dpi=200, facecolor=PAL["bg"])
    fig.savefig(os.path.join(out, f"atlas_c{n}_{nom}.pdf"), facecolor=PAL["bg"])
    plt.close(fig)
    print("escala dibujo", round(sh, 2), "relleno", round(hw * sh / (MX1 - MX0), 2), round(hh * sh / (MY1 - MY0), 2))
    print("lámina", n, "lista · textos de contenido sin bloque:", len(quitados), quitados[:15], "· módulos sin lugar:", max(0, len(resto) - 1), flush=True)


def portada(base):
    """Lámina 00: el fiordo de la síntesis como isométrica protagonista y el índice de láminas legible a la derecha."""
    fig, ax = P.base_a1()
    P.titulo_centrado(ax, PAL, 841, 578, "atlas de la salmonicultura en Chile", "la industria del salmón dibujada por componente · 17 láminas A1")
    D.recuadro(ax, 18, 540, 805, 14); D.etiquetas_indice(ax, 24, 547, 793, ())
    Tr, lug = A.bloque(ax, (24, 118, 532, 410))
    for (nom, p) in (("piscicultura RAS", lug["ras"]), ("wellboat", lug["wellboat"]), ("centro de cultivo", lug["centro"]),
                     ("pontón", lug["ponton"]), ("planta de proceso", lug["planta"])):
        q = Tr(np.array(p, float))[0]
        A.leader(ax, (q[0] + 14, q[1] + 26), q, color=C.TINTA, lw=0.35)
        ax.text(q[0] + 15, q[1] + 27, nom, fontsize=fs(2.6), va="bottom", fontfamily="Liberation Serif", style="italic", zorder=12)
    grupos = [("Componentes", [f"{i:02d}" for i in range(1, 11)]), ("Síntesis y catálogo", ["11", "12"]),
              ("Sistemas en detalle", ["13", "14", "15", "16", "17"])]
    y = 528
    for (g, nums) in grupos:
        h = 12 + len(nums) * 11.5
        D.recuadro(ax, 570, y - h, 253, h)
        ax.text(576, y - 4, g.upper(), fontsize=fs(2.6), weight="bold", va="top", fontfamily="Liberation Serif")
        for k, n in enumerate(nums):
            yy = y - 14 - k * 11.5
            ax.text(578, yy, n, fontsize=fs(3.4), weight="bold", va="top", fontfamily="Liberation Serif")
            ax.text(596, yy - 0.4, LJ_TIT[n], fontsize=fs(2.9), va="top", fontfamily="Liberation Serif")
        y -= h + 8
    D.recuadro(ax, 18, 22, 544, 82)
    LJ.bloque_texto(ax, 25, 96, 190, ["Desde la ova hasta el contenedor refrigerado: cada componente de la industria en su lámina, la síntesis en un fiordo, "
                                      "el catálogo a escala común y cinco sistemas de producción comparados. Cada pieza lleva un código (franja de arriba) "
                                      "y cada cifra su fuente; lo interpretado se marca [I]. Fiordo genérico [I]."], h=2.75, interlinea=1.4)
    P.cajetin(ax, 570, 22, 253, 82)
    for t in ax.texts:
        if t.get_text() == "LÁMINA 04":
            t.set_text("LÁMINA 00")
    P.reestilar(fig, ax, PAL, 841, 594, indices=False)
    out = os.path.join(base, "atlas_nuevo")
    fig.savefig(os.path.join(out, "atlas_c00_portada_indice.png"), dpi=200, facecolor=PAL["bg"])
    fig.savefig(os.path.join(out, "atlas_c00_portada_indice.pdf"), facecolor=PAL["bg"])
    plt.close(fig); print("lámina 00 lista", flush=True)


LJ_TIT = {"01": "Ovas y alevines", "02": "Agua dulce y RAS", "03": "Alimento", "04": "Engorda en mar", "05": "Embarcaciones",
          "06": "Cosecha y proceso", "07": "Logística y exportación", "08": "Servicios y mortalidad", "09": "Regulación y territorio",
          "10": "Sistemas de producción", "11": "Síntesis", "12": "Catálogo de piezas", "13": "RAS y sistemas en tierra",
          "14": "Semicerrado en mar", "15": "Offshore", "16": "IMTA", "17": "Híbrido post-smolt"}


if __name__ == "__main__":
    base = sys.argv[1]
    for n in (sys.argv[2:] or [f"{i:02d}" for i in range(1, 18)] + ["00"]):
        portada(base) if n == "00" else hacer(n, base)
