#!/usr/bin/env python3
"""Atlas de la salmonicultura en Chile · láminas 05 en adelante (A1).

Lenguaje gráfico: axonometrías de línea (caras blancas, arista negra), índice de componentes con código
en barras laterales que se repite en cada lámina, bloque territorial con piezas explotadas ligadas a fichas.

Uso: python atlas.py <carpeta salmoneras> 05 06 ...
Geometría: reutiliza salmoneras.py (jaulas, redes, módulo) e industria.py (flota e instalaciones).
Fuentes en README.md; [I] = interpretado.
"""
import json, math, os, sys, textwrap
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, Polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BASE = sys.argv[1]
import lamina_jaula30 as LJ
import salmoneras as S
import industria as I

TINTA, GRIS, ROJO = LJ.TINTA, LJ.GRIS, "#c8302c"
fs, num = LJ.fs, LJ.num

# ======================================================================= piezas
TIPO_S = {"05_red_pecera": "red", "06_red_lobera": "red", "07_red_pajarera": "red"}


def pieza_S(fn, *a, **k):
    """Construye con salmoneras.py y devuelve [(tipo, V, F)] y curvas [(pts)]."""
    n0 = len(S.OBJS); fn(*a, **k); nuevos = S.OBJS[n0:]; del S.OBJS[n0:]
    caras, curvas = [], []
    for o in nuevos:
        if o["kind"] == "mesh":
            caras.append((TIPO_S.get(o["capa"], "solido"), o["V"], o["F"]))
        elif o["kind"] == "curve":
            curvas.append(o["P"])
    return caras, curvas


def pieza_I(fn, *a):
    n0 = len(I.OBJS); fn(*a); nuevos = I.OBJS[n0:]; del I.OBJS[n0:]
    caras = []
    for (capa, nom, V, F, col) in nuevos:
        t = "agua" if col == I.C_AGUA else "terreno" if col == I.C_PASTO else "oscuro" if col == I.C_ACC else "solido"
        caras.append((t, V, F))
    return caras, []


def persona(x, y, z=0.0):
    """Figura humana de 1,75 m para escala (volúmenes simples)."""
    c = []
    for (x0, y0, z0, x1, y1, z1) in ((x - 0.12, y - 0.1, z, x - 0.02, y + 0.1, z + 0.85), (x + 0.02, y - 0.1, z, x + 0.12, y + 0.1, z + 0.85),
                                     (x - 0.2, y - 0.12, z + 0.85, x + 0.2, y + 0.12, z + 1.48), (x - 0.11, y - 0.11, z + 1.52, x + 0.11, y + 0.11, z + 1.75)):
        V = np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], float)
        c.append(("solido", V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))
    return c


def fondeo_linea():
    """Una línea de fondeo tipo: cabo a boya y cadena a muerto (datos SMA Isla Melchor; distancias [I])."""
    caras = []
    I.cil("x", "boya", 20, 0, -0.6, 0.7, 0.6, I.C_GALP, 16); I.box("x", "muerto", 138.5, -0.75, -40, 140, 0.75, -38.5, I.C_HORM)
    caras = [("solido", o[2], o[3]) for o in I.OBJS[-2:]]; del I.OBJS[-2:]
    cad = [(20 + 120 * t, 0, -40 * t - 3 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 24)]
    return caras, [np.array([(0, 0, 0.6), (20, 0, 0.6)]), np.array(cad)]


CAT = {}   # código: dict(nombre, desc, fuente, constructor)


def reg(cod, nombre, desc, fuente, fn):
    CAT[cod] = dict(nombre=nombre, desc=desc, fuente=fuente, fn=fn, geo=None)


reg("JA.01", "Jaula cuadrada de acero", "30 × 30 m, red de 20 m, en módulos; pasillo, flotadores, redes pecera, lobera y pajarera.",
    "SEA · SMA · vLex · AKVA", lambda: pieza_S(S.jaula_cuadrada, 0, 0, 30, 2.5, 20, 6.0, "JA.01"))
reg("JA.02", "Jaula circular HDPE", "90 m de perímetro (Ø 28,6 m), 2 tubos flotantes, red de 20 m.", "FAO · AKVA",
    lambda: pieza_S(S.jaula_circular, 0, 0, 90.0, 400, 85, 20, 5.5, "JA.02"))
reg("MO.01", "Módulo de jaulas", "2 × 6 jaulas de 30 × 30 m con lobera envolvente y separadores cada 4 jaulas.", "SEA Palvitad · [I] disposición",
    lambda: pieza_S(S.modulo, 0, 0, fondeo=False))
reg("FD.01", "Línea de fondeo", "Cabo a boya de 1.500–2.000 L y cadena de 32 mm a muerto de hormigón de 8–12 t.", "SMA Isla Melchor · distancias [I]",
    fondeo_linea)
reg("PO.01", "Pontón de alimentación", "Casco de hormigón 23,8 × 14 m; 4 silos (240 t), habitabilidad para 10 personas.", "SMA · SEA",
    lambda: pieza_I(I.ponton, 0, 0))
reg("PO.02", "Plataforma de mortalidad", "9,8 × 6,5 m; estanque de ensilaje de 30 m³, 15 t de capacidad.", "SMA · SEA",
    lambda: pieza_I(I.plataforma, 0, 0))
reg("EM.01", "Wellboat", "79,8 × 17,2 m; 3.000 m³ en 2 bodegas; traslada hasta 400 t de peces vivos.", "Baird Maritime",
    lambda: pieza_I(I.wellboat, 0, 0))
reg("EM.02", "Barcaza multipropósito", "70 × 16 m; alimento, redes, estructuras, ensilaje y combustible.", "MundoMarítimo",
    lambda: pieza_I(I.barcaza, 0, 0))
reg("EM.03", "Catamarán de servicio", "23,9 × 9 m; cubierta de trabajo de ≈ 55 m².", "Damen (fabricante)",
    lambda: pieza_I(I.catamaran, 0, 0))
reg("EM.04", "Lancha de servicio", "17 × 6 m; fondeo, redes y remolque.", "MundoMarítimo",
    lambda: pieza_I(I.lancha, 0, 0))
reg("PI.01", "Piscicultura RAS", "Agua dulce recirculada al 99,5 %; smolt de 300–500 g; muelle de carga a wellboat.", "SeafoodSource · volumen [I]",
    lambda: pieza_I(I.ras, 0, 0))
reg("PP.01", "Planta de proceso", "Predio de 14.000 m²; recibe 200 t/día; 12 túneles de congelado.", "DIA Salmones Aysén · volumen [I]",
    lambda: pieza_I(I.planta, 0, 0))
reg("TR.01", "Taller de redes", "Lavado, secado, reparación e impregnación; losa de 2.530 m².", "SMA B & B Nets · volumen [I]",
    lambda: pieza_I(I.taller, 0, 0))
CODIGOS = list(CAT)


def geo(cod):
    if CAT[cod]["geo"] is None:
        CAT[cod]["geo"] = CAT[cod]["fn"]()
    return CAT[cod]["geo"]


# ======================================================================= dibujo de línea
def camara(az=215, el=30):
    a, e = math.radians(az), math.radians(el)
    cam = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])
    d = -cam; r = np.cross(d, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, d)
    return r, u, d


ESTILO = {  # tipo: (relleno, borde, grosor, alfa_relleno)
    "solido": ("white", TINTA, 0.22), "oscuro": ("#3b3d40", TINTA, 0.22), "agua": ("#dde9ef", TINTA, 0.2),
    "terreno": ("#f4f3ef", "#9a9a9a", 0.12), "red": ("none", "#8a8a8a", 0.1), "corte": ("#d8d4cc", TINTA, 0.3),
    "mar": ("#cfe0ea", "#9fb6c3", 0.12), "negro": (TINTA, TINTA, 0.2),
    "sedimento": ("#b9ab95", "#8a7b66", 0.2),
    "aaa": ((0.86, 0.91, 0.93, 0.75), "#6f93a6", 0.3), "protegida": ((0.96, 0.82, 0.79, 0.6), ROJO, 0.4), "plano": ((1, 1, 1, 0.35), "#8a8a8a", 0.25),
    "lecho": ("#e9e6df", "#b5b0a6", 0.12), "costa": ("#f7f6f2", "#a8a8a8", 0.12)}


def iso_linea(ax, caras, curvas=(), caja=None, escala=None, origen=None, az=215, el=30, z=5, sin_agua=False, devolver=False, piso_atras=False):
    """Axonometría de línea por pintor. caja = (x, y, w, h) para ajustar, o escala (mm/m) + origen (x, y en lámina del punto 0,0,0)."""
    r, u, d = camara(az, el)
    items = []
    for (t, V, F) in caras:
        V = np.asarray(V, float)
        for f in F:
            P = V[list(f)]
            k = (P.mean(axis=0)) @ d
            if piso_atras and np.ptp(P[:, 2]) < 1e-6 and P[0, 2] <= 1e-3:
                k = 1e9   # losas y pisos a nivel 0: siempre al fondo
            items.append((k, P, t))
    for P in curvas:
        P = np.asarray(P, float)
        for i in range(len(P) - 1):
            items.append(((P[i] + P[i + 1]) / 2 @ d, P[i:i + 2], "linea"))
    if not items:
        return None
    allp = np.vstack([np.c_[it[1] @ r, it[1] @ u] for it in items])
    mn, mx = allp.min(axis=0), allp.max(axis=0)
    if caja:
        x0, y0, w, h = caja
        s = min(w / max(mx[0] - mn[0], 1e-6), h / max(mx[1] - mn[1], 1e-6))
        off = np.array([x0 + (w - (mx[0] - mn[0]) * s) / 2, y0 + (h - (mx[1] - mn[1]) * s) / 2]) - mn * s
    else:
        s = escala; off = np.asarray(origen, float)
    Tr = lambda P3: np.c_[P3 @ r, P3 @ u] * s + off
    items.sort(key=lambda t: -t[0])
    polys, fcs, ecs, lws = [], [], [], []
    for (_, P, t) in items:
        polys.append(Tr(P))
        if t == "linea":
            fcs.append("none"); ecs.append(TINTA); lws.append(0.25)
        else:
            fc, ec, lw = ESTILO[t]; fcs.append(fc); ecs.append(ec); lws.append(lw)
    ax.add_collection(PolyCollection(polys, facecolors=fcs, edgecolors=ecs, linewidths=lws, zorder=z, joinstyle="round"))
    if devolver:
        return lambda p: Tr(np.atleast_2d(np.asarray(p, float)))[0], s, (mn, mx)
    return None


def huella(ax, caras, caja):
    """Silueta negra en planta (vista superior) ajustada a la caja."""
    polys = []
    for (t, V, F) in caras:
        if t in ("red", "terreno"):
            continue
        V = np.asarray(V, float)
        for f in F:
            P = V[list(f)][:, :2]
            if len(P) >= 3 and abs((P[1, 0] - P[0, 0]) * (P[2, 1] - P[0, 1]) - (P[1, 1] - P[0, 1]) * (P[2, 0] - P[0, 0])) > 1e-6:
                polys.append(P)
    if not polys:
        return
    allp = np.vstack(polys); mn, mx = allp.min(axis=0), allp.max(axis=0)
    x0, y0, w, h = caja; s = min(w / max(mx[0] - mn[0], 1e-6), h / max(mx[1] - mn[1], 1e-6))
    off = np.array([x0 + (w - (mx[0] - mn[0]) * s) / 2, y0 + (h - (mx[1] - mn[1]) * s) / 2])
    ax.add_collection(PolyCollection([(P - mn) * s + off for P in polys], facecolors=TINTA, edgecolors=TINTA, linewidths=0.05, zorder=5))


# ======================================================================= hoja del atlas e índice lateral
def hoja(n, titulo, sub, resaltar=()):
    fig, ax = LJ.hoja(f"LÁMINA {n:02d} · {titulo}", n)
    for t in ax.texts:
        if t.get_text().startswith("Balsa-jaula cuadrada"):
            t.set_text(sub)
        if t.get_text().startswith("CATÁLOGO DE BALSAS"):
            t.set_text("ATLAS DE LA SALMONICULTURA EN CHILE")
        if t.get_text().endswith("/ 02"):
            t.set_text(f"{n:02d}")
    k = (len(CODIGOS) + 1) // 2
    indice(ax, 12, 66, 70, 518, CODIGOS[:k], resaltar)
    indice(ax, 759, 66, 70, 518, CODIGOS[k:], resaltar)
    return fig, ax


def indice(ax, x, y, w, h, cods, resaltar=()):
    filas = len(cods); hf = h / filas
    ax.add_patch(Rectangle((x, y), w, h, fc="#f6f5f2", ec=TINTA, lw=0.5, zorder=2))
    for i, c in enumerate(cods):
        yt = y + h - i * hf
        if c in resaltar:
            ax.add_patch(Rectangle((x, yt - hf), w, hf, fc="white", ec="none", zorder=2.5))
            ax.add_patch(Rectangle((x, yt - hf), 1.2, hf, fc=ROJO, ec="none", zorder=3))
        ax.plot([x, x + w], [yt, yt], lw=0.4, color=TINTA, zorder=3)
        ax.plot([x + 17, x + 17], [yt, yt - hf], lw=0.3, color=TINTA, zorder=3)
        ax.text(x + 1.5, yt - 2, c, fontsize=fs(2.4), weight="bold", va="top", zorder=4,
                color=ROJO if c in resaltar else TINTA)
        caras, curvas = geo(c)
        huella(ax, caras, (x + 1.5, yt - hf + 6, 14, hf * 0.42))
        ax.text(x + 19, yt - 2, CAT[c]["nombre"], fontsize=fs(1.85), weight="bold", va="top", zorder=4)
        iso_linea(ax, caras, curvas, caja=(x + 19, yt - hf * 0.58, w - 21, hf * 0.42 - 5), z=4, piso_atras=True)
        LJ.bloque_texto(ax, x + 19, yt - hf * 0.6, 40, [CAT[c]["desc"]], h=1.45)
        ax.text(x + 19, yt - hf + 2.2, CAT[c]["fuente"], fontsize=fs(1.3), color=ROJO if "[I]" in CAT[c]["fuente"] else GRIS,
                style="italic", va="bottom", zorder=4)
    ax.plot([x, x + w], [y, y], lw=0.4, color=TINTA, zorder=3)


def ficha(ax, x, y, w, cod, lineas, fuente, h=None):
    """Recuadro de ficha ligado a una pieza explotada."""
    alto = 9 + len(lineas) * 3.0 + 4
    ax.add_patch(Rectangle((x, y - alto), w, alto, fc="white", ec=TINTA, lw=0.5, zorder=6))
    ax.add_patch(Rectangle((x, y - 6), 16, 6, fc=TINTA, ec=TINTA, lw=0.5, zorder=7))
    ax.text(x + 8, y - 3, cod, fontsize=fs(2.1), color="white", weight="bold", ha="center", va="center", zorder=8)
    ax.text(x + 18, y - 3, CAT[cod]["nombre"].upper(), fontsize=fs(2.0), weight="bold", va="center", zorder=8)
    for i, l in enumerate(lineas):
        ax.text(x + 2, y - 9 - i * 3.0, l, fontsize=fs(1.75), va="top", zorder=8)
    ax.text(x + 2, y - alto + 1.2, fuente, fontsize=fs(1.4), color=ROJO if "[I]" in fuente else GRIS, style="italic", va="bottom", zorder=8)
    return alto


def leader(ax, p0, p1, color=ROJO, lw=0.5):
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], lw=lw, color=color, zorder=9)
    ax.add_patch(Circle(p1, 0.7, fc=color, ec="none", zorder=9))


# ======================================================================= bloque territorial (fiordo genérico [I])
def terreno_fiordo(Lx=1500.0, Ly=900.0, paso=30.0, prof=40.0, base=-70.0):
    """Fiordo genérico: canal central de ≈ 520 m de ancho, laderas de hasta ≈ 110 m, dos terrazas planas para edificios [I]."""
    nx, ny = int(Lx / paso), int(Ly / paso)
    xs, ys = np.linspace(0, Lx, nx + 1), np.linspace(0, Ly, ny + 1)
    yc = lambda x: Ly / 2 + 60 * math.sin(x / Lx * math.pi * 1.4)
    def zf(x, y):
        dd = abs(y - yc(x)) - 260
        if dd < 0:
            return -prof * min(1.0, -dd / 120) ** 0.7
        z = 110 * (1 - math.exp(-dd / 160)) + 8 * math.sin(x / 90) * math.cos(y / 70)
        for (cx, cy, rx, ry) in TERRAZAS:
            if abs(x - cx) < rx and abs(y - cy) < ry:
                return 6.0
        return z
    Z = np.array([[zf(x, y) for x in xs] for y in ys])
    caras_bajo, caras_sobre = [], []
    for j in range(ny):
        for i in range(nx):
            P = np.array([(xs[i], ys[j], Z[j, i]), (xs[i + 1], ys[j], Z[j, i + 1]), (xs[i + 1], ys[j + 1], Z[j + 1, i + 1]), (xs[i], ys[j + 1], Z[j + 1, i])])
            (caras_bajo if P[:, 2].mean() < 0 else caras_sobre).append(P)
    lados = []
    for (fila, eje) in ((0, "y0"), (ny, "y1")):
        zz = Z[fila]; yv = ys[fila]
        for i in range(nx):
            lados.append(np.array([(xs[i], yv, base), (xs[i + 1], yv, base), (xs[i + 1], yv, zz[i + 1]), (xs[i], yv, zz[i])]))
    for (col, eje) in ((0, "x0"), (nx, "x1")):
        zz = Z[:, col]; xv = xs[col]
        for j in range(ny):
            lados.append(np.array([(xv, ys[j], base), (xv, ys[j + 1], base), (xv, ys[j + 1], zz[j + 1]), (xv, ys[j], zz[j])]))
    agua = []
    for j in range(ny):
        for i in range(nx):
            if min(Z[j, i], Z[j, i + 1], Z[j + 1, i], Z[j + 1, i + 1]) < 0:
                agua.append(np.array([(xs[i], ys[j], 0), (xs[i + 1], ys[j], 0), (xs[i + 1], ys[j + 1], 0), (xs[i], ys[j + 1], 0)]))
    return caras_bajo, caras_sobre, lados, agua, yc


TERRAZAS = [(330, 820, 140, 70), (1180, 90, 120, 80)]   # piscicultura (norte) y planta (sur) [I]


def bloque(ax, caja, az=215, el=32):
    """Bloque territorial con centro de cultivo, piscicultura, planta y ruta del wellboat. Devuelve proyección para ligar fichas."""
    bajo, sobre, lados, agua, yc = terreno_fiordo()
    r, u, d = camara(az, el)
    items = []
    for P in bajo:
        items.append((P.mean(axis=0) @ d, P, ("#e9e6df", "#b5b0a6", 0.12), 1))
    for P in lados:
        items.append((P.mean(axis=0) @ d, P, ("#d8d4cc", "#555555", 0.3), 1))
    for P in sobre:
        items.append((P.mean(axis=0) @ d, P, ("#f7f6f2", "#a8a8a8", 0.12), 3))
    # piezas en el territorio
    cx_m, cy_m = 640, yc(640) - 34
    piezas = []
    cm, cv = geo("MO.01"); piezas.append((cm, cv, (cx_m - 97, cy_m - 34, 0)))
    cr, _ = geo("PI.01"); piezas.append((cr, [], (330 - 85, 820 - 40, 6)))
    cp, _ = geo("PP.01"); piezas.append((cp, [], (1180 - 70, 90 - 50, 6)))
    cw, _ = geo("EM.01"); piezas.append((cw, [], (900, yc(900) + 90, 0)))
    for (caras, curvas, off) in piezas:
        off = np.array(off, float)
        for (t, V, F) in caras:
            if t == "red":
                continue
            V = np.asarray(V, float) + off
            for f in F:
                P = V[list(f)]
                fc, ec, lw = ESTILO["solido" if t != "terreno" else "terreno"]
                items.append((P.mean(axis=0) @ d, P, (fc, ec, lw), 3 if P[:, 2].mean() >= -0.05 else 1))
    allp = np.vstack([np.c_[it[1] @ r, it[1] @ u] for it in items])
    mn, mx = allp.min(axis=0), allp.max(axis=0)
    x0, y0, w, h = caja; s = min(w / (mx[0] - mn[0]), h / (mx[1] - mn[1]))
    off2 = np.array([x0 + (w - (mx[0] - mn[0]) * s) / 2, y0 + (h - (mx[1] - mn[1]) * s) / 2]) - mn * s
    Tr = lambda P3: np.c_[np.atleast_2d(P3) @ r, np.atleast_2d(P3) @ u] * s + off2
    for capa in (1, 3):
        sel = sorted([it for it in items if it[3] == capa], key=lambda t: -t[0])
        ax.add_collection(PolyCollection([Tr(it[1]) for it in sel], facecolors=[it[2][0] for it in sel], edgecolors=[it[2][1] for it in sel],
                                         linewidths=[it[2][2] for it in sel], zorder=3 if capa == 1 else 5))
        if capa == 1:
            ax.add_collection(PolyCollection([Tr(P) for P in agua], facecolors=(0.75, 0.84, 0.89, 0.55), edgecolors="none", zorder=4))
    # ruta del wellboat [I]: muelle piscicultura → centro → muelle planta
    ruta = [(330 + 90, 820 - 15, 0.5), (520, yc(520) + 140, 0.5), (cx_m, cy_m + 60, 0.5), (900, yc(900) + 100, 0.5),
            (1100, yc(1100) - 120, 0.5), (1180, 90 + 85, 0.5)]
    xs = np.array([p[0] for p in ruta]); ys = np.array([p[1] for p in ruta])
    t = np.linspace(0, 1, len(ruta)); tt = np.linspace(0, 1, 80)
    curva = np.c_[np.interp(tt, t, xs), np.interp(tt, t, ys), np.full(80, 0.5)]
    q = Tr(curva); ax.plot(q[:, 0], q[:, 1], lw=0.9, color=ROJO, ls=(0, (4, 2)), zorder=6)
    return Tr, dict(centro=(cx_m, cy_m, 0), ras=(330, 820, 10), planta=(1180, 90, 12), wellboat=(940, yc(900) + 90, 8),
                    ponton=(cx_m, cy_m + 52, 8), fondeo=(cx_m - 180, cy_m, 0))


# ======================================================================= LÁMINA 05 · SÍNTESIS
def lamina05():
    fig, ax = hoja(5, "SÍNTESIS TERRITORIAL", "Un fiordo genérico con sus componentes explotados y ligados a fichas · índice de códigos a los costados")
    X0, X1 = 86, 755
    ax.text(X0, 582, "LA SALMONICULTURA EN UN FIORDO", fontsize=fs(4.2), weight="bold", va="top")
    LJ.bloque_texto(ax, X0, 574, 150, ["Bloque territorial esquemático [I]: un canal de ≈ 500 m de ancho y 40 m de profundidad con el centro de "
                                       "cultivo al medio, la piscicultura y la planta en la costa, y la ruta del wellboat en rojo. No representa un lugar real; "
                                       "las piezas tienen sus medidas de fuente."], h=2.0, color=GRIS)
    Tr, lug = bloque(ax, (X0 + 60, 70, X1 - X0 - 60, 250))
    # piezas explotadas arriba
    expl = [("PI.01", lug["ras"], (X0, 452, 120, 90), ["Agua dulce recirculada al 99,5 %", "smolt de 30 g a 300–500 g", "muelle y ducto a wellboat"], "SeafoodSource · volumen [I]"),
            ("EM.01", lug["wellboat"], (X0 + 135, 452, 120, 70), ["79,8 × 17,2 m · calado 6,5 m", "3.000 m³ en 2 bodegas", "hasta 400 t de peces vivos"], "Baird Maritime"),
            ("JA.01", lug["centro"], (X0 + 270, 452, 125, 95), ["30 × 30 m · red de 20 m", "lobera 25 m · cerco 2,5 m", "pajarera en carpa"], "SEA · SMA · vLex"),
            ("PO.01", lug["ponton"], (X0 + 410, 452, 95, 70), ["23,8 × 14 × 3,65 m, hormigón", "4 silos, 240 t de alimento", "10 personas"], "SMA · SEA"),
            ("PP.01", lug["planta"], (X0 + 520, 452, 130, 95), ["recepción 200 t/día", "4.800 t/mes · 749 trabajadores", "12 túneles de congelado"], "DIA Salmones Aysén · volumen [I]")]
    for (cod, lugar, (bx, by, bw, bh), lns, fu) in expl:
        caras, curvas = geo(cod)
        pers = persona(*(np.asarray(caras[0][1], float).min(axis=0)[:2] - np.array([3, 3])), 0) if cod in ("JA.01", "PO.01") else []
        res = iso_linea(ax, caras + pers, curvas, caja=(bx, by, bw, bh), z=6, devolver=True)
        alto = ficha(ax, bx, by - 3, min(bw, 118), cod, lns, fu)
        p_sitio = Tr(np.array(lugar))[0]
        leader(ax, (bx + bw / 2, by - 3 - alto), p_sitio)
    # mapa y cifras al costado del bloque
    ax.text(X0, 330, "DÓNDE OCURRE EN CHILE", fontsize=fs(2.4), weight="bold", va="top")
    mapa(ax, (X0, 120, 56, 205))
    LJ.bloque_texto(ax, X0, 116, 32, ["Cosecha acuícola 2024: Los Lagos 65,6 %, Aysén 26,3 %, Magallanes 7,5 % (incluye choritos)."], h=1.7)
    ax.text(X0, 92, "Subpesca, Informe Sectorial 2025", fontsize=fs(1.45), color=GRIS, style="italic", va="top")
    # escala aproximada del bloque
    ax.text(X1, 72, "Bloque sin escala exacta: axonometría ajustada a la lámina; las piezas comparten la proporción del bloque.",
            fontsize=fs(1.6), color=GRIS, ha="right")
    return fig


# ======================================================================= mapa simplificado
REG = json.load(open(os.path.join(BASE, "datos", "regiones_chl_arg_naturalearth.geojson")))


def mapa(ax, caja, lat0=-56.0, lat1=-38.5, lon0=-76.0, lon1=-66.5, resaltar=None):
    if resaltar is None:
        resaltar = {"Los Lagos": ROJO, "Aisén del General Carlos Ibáñez del Campo": "#e08a7d", "Magallanes y Antártica Chilena": "#f0c4bb"}
    x0, y0, w, h = caja; c = math.cos(math.radians(46))
    s = min(w / ((lon1 - lon0) * c), h / (lat1 - lat0))
    P = lambda lon, lat: (x0 + (lon - lon0) * c * s, y0 + (lat - lat0) * s)
    clip = Rectangle((x0, y0), (lon1 - lon0) * c * s, (lat1 - lat0) * s, transform=ax.transData)
    ax.add_patch(Rectangle((x0, y0), (lon1 - lon0) * c * s, (lat1 - lat0) * s, fc="white", ec=TINTA, lw=0.4, zorder=1))
    for f in REG["features"]:
        g = f["geometry"]; nom = f["properties"]["nombre"]; pais = f["properties"]["pais"]
        if pais != "CHL":
            continue
        for pg in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            ring = [(min(max(lon, lon0), lon1), min(max(lat, lat0), lat1)) for lon, lat in pg[0]]
            if all(lat >= lat1 for _, lat in ring) or all(lat <= lat0 for _, lat in ring):
                continue
            ax.add_patch(Polygon([P(lon, lat) for lon, lat in ring], closed=True, fc=resaltar.get(nom, "white"), ec=TINTA, lw=0.2, zorder=2))


# ======================================================================= LÁMINA 06 · CATÁLOGO
def lamina06():
    fig, ax = hoja(6, "CATÁLOGO DE PIEZAS", "Todas las piezas modeladas en axonometría de línea, a escala común 1:750, con su código")
    esc = 1000 / 750
    ax.text(86, 582, "CATÁLOGO DE PIEZAS · ESC. 1:750 (en la axonometría)", fontsize=fs(4.0), weight="bold", va="top")
    ax.text(86, 574, "Mismas proporciones entre piezas para comparar tamaños. Persona de 1,75 m junto a cada pieza.", fontsize=fs(2.0), color=GRIS, va="top")
    # posiciones (x, y de la lámina en mm) del origen local de cada pieza [composición libre]
    pos = {"MO.01": (300, 410), "EM.01": (110, 315), "EM.02": (300, 262), "PO.01": (575, 380), "PO.02": (660, 390),
           "JA.01": (115, 440), "JA.02": (205, 455), "FD.01": (520, 515), "EM.03": (450, 300), "EM.04": (530, 310),
           "PI.01": (130, 110), "PP.01": (390, 90), "TR.01": (620, 165)}
    for cod, (x, y) in pos.items():
        caras, curvas = geo(cod)
        allv = np.vstack([np.asarray(V, float) for (_, V, _) in caras])
        mn = allv.min(axis=0)
        pers = persona(mn[0] - 2.5, mn[1] - 2.5, 0.0 if cod not in ("PI.01", "PP.01", "TR.01") else 0.0)
        res = iso_linea(ax, caras + pers, curvas, escala=esc, origen=(x, y), z=5, devolver=True)
        tr = res[0]
        q = tr(mn + np.array([0, 0, 0]))
        ax.add_patch(Rectangle((q[0] - 15, q[1] - 7.5), 13, 4.4, fc=TINTA, ec="none", zorder=7))
        ax.text(q[0] - 8.5, q[1] - 5.3, cod, fontsize=fs(1.9), color="white", weight="bold", ha="center", va="center", zorder=8)
    # escala gráfica para la axonometría
    x0, y0 = 600, 80
    for i in range(5):
        ax.add_patch(Rectangle((x0 + i * 10 * esc, y0), 10 * esc, 1.5, fc=TINTA if i % 2 == 0 else "white", ec=TINTA, lw=0.4))
    ax.text(x0, y0 + 3, "0", fontsize=fs(1.6), color=GRIS); ax.text(x0 + 50 * esc, y0 + 3, "50 m (medida en dirección de los ejes)", fontsize=fs(1.6), color=GRIS)
    return fig


LAMINAS = {"05": lamina05, "06": lamina06}

if __name__ == "__main__":
    for n in sys.argv[2:]:
        fig = LAMINAS[n]()
        fig.savefig(os.path.join(BASE, f"atlas_lamina_{n}.png"), dpi=200, facecolor="white")
        fig.savefig(os.path.join(BASE, f"atlas_lamina_{n}.pdf"), facecolor="white")
        plt.close(fig)
        print("lámina", n, "lista")
