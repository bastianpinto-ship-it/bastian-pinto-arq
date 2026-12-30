#!/usr/bin/env python3
"""Catálogo 3D de balsas-jaula salmoneras de Chile (rhino3dm) + isométricas de prueba.

Uso: python salmoneras.py [carpeta_salida]
Genera: balsas_jaula_chile.3dm, resumen.json y PNG en <carpeta_salida>/iso/.
Unidades: metros. z = 0 es el nivel del mar. Medidas y fuentes en ../README.md.
Las barandas, postes y líneas de fondeo van como curvas con su radio en el nombre
(p. ej. "pipe r=0.03"): en Rhino, seleccionarlas y correr Pipe con ese radio.
"""
import json, math, os, sys
import numpy as np
import rhino3dm as r3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

SALIDA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..")

# ---------------------------------------------------------------- capas
CAPAS = {  # nombre: color RGB (también se usa para la isométrica)
    "01_estructura": (150, 152, 156),
    "02_flotacion": (236, 236, 232),
    "03_pasillos": (196, 190, 178),
    "04_barandas_ejes": (40, 40, 40),
    "05_red_pecera": (60, 70, 72),
    "06_red_lobera": (50, 50, 50),
    "07_red_pajarera": (35, 38, 40),
    "08_fondeo": (120, 112, 100),
    "09_ponton": (214, 112, 72),
    "10_textos": (0, 0, 0),
}
REDES = {"05_red_pecera", "06_red_lobera", "07_red_pajarera"}

OBJS = []          # dicts: kind mesh/curve/dot
GRUPO = [None]     # tipología actual


def add_mesh(capa, V, F, nombre=""):
    OBJS.append(dict(kind="mesh", capa=capa, V=np.asarray(V, float), F=F, nombre=nombre, grupo=GRUPO[0]))


def add_curve(capa, pts, nombre=""):
    OBJS.append(dict(kind="curve", capa=capa, P=np.asarray(pts, float), nombre=nombre, grupo=GRUPO[0]))


def add_dot(texto, p, arriba=False):
    OBJS.append(dict(kind="dot", capa="10_textos", texto=texto, p=p, grupo=GRUPO[0], arriba=arriba))


# ---------------------------------------------------------------- primitivas
def box(capa, x0, y0, z0, x1, y1, z1, nombre=""):
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    add_mesh(capa, V, F, nombre)


def obox(capa, c, u, ancho, alto, largo, nombre=""):
    """Caja orientada: centro c, eje largo en dirección horizontal u."""
    u = np.asarray(u, float); u = u / np.linalg.norm(u)
    v = np.array([-u[1], u[0], 0.0]); w = np.array([0, 0, 1.0])
    c = np.asarray(c, float)
    V = [c + sx * u * largo / 2 + sy * v * ancho / 2 + sz * w * alto / 2
         for sz in (-1, 1) for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    add_mesh(capa, V, F, nombre)


def cilindro(capa, p0, p1, r, n=12, nombre=""):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    a = p1 - p0; a /= np.linalg.norm(a)
    t = np.array([1, 0, 0.0]) if abs(a[0]) < 0.9 else np.array([0, 1, 0.0])
    e1 = np.cross(a, t); e1 /= np.linalg.norm(e1); e2 = np.cross(a, e1)
    ang = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ring = [r * (math.cos(t) * e1 + math.sin(t) * e2) for t in ang]
    V = [p0 + q for q in ring] + [p1 + q for q in ring]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    F.append(tuple(range(n - 1, -1, -1))); F.append(tuple(range(n, 2 * n)))
    add_mesh(capa, V, F, nombre)


def toro(capa, cx, cy, z, R, r, nseg=120, nside=8, nombre=""):
    V, F = [], []
    for i in range(nseg):
        t = 2 * math.pi * i / nseg
        for j in range(nside):
            s = 2 * math.pi * j / nside
            rr = R + r * math.cos(s)
            V.append((cx + rr * math.cos(t), cy + rr * math.sin(t), z + r * math.sin(s)))
    for i in range(nseg):
        for j in range(nside):
            a = i * nside + j; b = i * nside + (j + 1) % nside
            c = ((i + 1) % nseg) * nside + (j + 1) % nside; d = ((i + 1) % nseg) * nside + j
            F.append((a, d, c, b))
    add_mesh(capa, V, F, nombre)


def loft(capa, anillos, cerrado=True, tapa_final=False, nombre=""):
    """Malla entre anillos (listas de puntos de igual largo). Sirve para paños de red."""
    n = len(anillos[0]); V = [p for an in anillos for p in an]; F = []
    m = n if cerrado else n - 1
    for k in range(len(anillos) - 1):
        for i in range(m):
            a = k * n + i; b = k * n + (i + 1) % n
            F.append((a, b, b + n, a + n))
    if tapa_final:
        base = (len(anillos) - 1) * n
        F.append(tuple(base + i for i in range(n)))
    add_mesh(capa, V, F, nombre)


def anillo_cuadrado(cx, cy, z, lado, paso):
    k = max(1, round(lado / paso)); h = lado / 2; pts = []
    for (x0, y0, x1, y1) in ((-h, -h, h, -h), (h, -h, h, h), (h, h, -h, h), (-h, h, -h, -h)):
        for i in range(k):
            t = i / k; pts.append((cx + x0 + (x1 - x0) * t, cy + y0 + (y1 - y0) * t, z))
    return pts


def anillo_rect(cx, cy, z, lx, ly, paso):
    kx, ky = max(1, round(lx / paso)), max(1, round(ly / paso)); hx, hy = lx / 2, ly / 2; pts = []
    for (x0, y0, x1, y1, k) in ((-hx, -hy, hx, -hy, kx), (hx, -hy, hx, hy, ky), (hx, hy, -hx, hy, kx), (-hx, hy, -hx, -hy, ky)):
        for i in range(k):
            t = i / k; pts.append((cx + x0 + (x1 - x0) * t, cy + y0 + (y1 - y0) * t, z))
    return pts


def anillo_circ(cx, cy, z, r, n):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]


def escalar(anillo, cx, cy, f, z):
    return [(cx + (x - cx) * f, cy + (y - cy) * f, z) for (x, y, _) in anillo]


def polilinea_cerrada(capa, pts, nombre=""):
    pts = list(pts); add_curve(capa, pts + [pts[0]], nombre)


# ---------------------------------------------------------------- redes
PASO = 2.5          # tamaño de la grilla de los paños (m): red simplificada, no hilo por hilo


def red_pecera(anillo_fn, cx, cy, prof, z_top=1.0, pend=30):
    """Paños verticales hasta 'prof' + fondo cónico/piramidal con pendiente 'pend' grados."""
    top = anillo_fn(z_top)
    # 'prof' = profundidad total de la red, incluido el fondo cónico [I]; así la lobera (prof + 5) queda bajo el vértice
    semi = min(math.hypot(x - cx, y - cy) for (x, y, _) in top)
    h = semi * math.tan(math.radians(pend)); nf = max(2, round(semi / PASO))
    zw = -(prof - h)
    zs = list(np.arange(z_top, zw, -PASO)) + [zw]
    walls = [[(x, y, z) for (x, y, _) in top] for z in zs]
    fondo = [escalar(top, cx, cy, 1 - k / nf * 0.97, zw - h * k / nf) for k in range(1, nf + 1)]
    loft("05_red_pecera", walls + fondo, tapa_final=True, nombre=f"red pecera prof. total {prof} m, fondo cónico {pend}°")


def red_pajarera(anillo_fn, cx, cy, z_borde, z_apice):
    """Red antipájaros: carpa desde la baranda hasta un poste central."""
    base = anillo_fn(z_borde); n = 6
    an = [escalar(base, cx, cy, 1 - k / n * 0.98, z_borde + (z_apice - z_borde) * (1 - (1 - k / n) ** 1.6)) for k in range(n + 1)]
    loft("07_red_pajarera", an, tapa_final=True, nombre="red pajarera")
    cilindro("07_red_pajarera", (cx, cy, -0.4), (cx, cy, 0.4), 0.7, 10, "flotador poste pajarero")
    add_curve("04_barandas_ejes", [(cx, cy, 0.4), (cx, cy, z_apice)], "pipe r=0.08 poste pajarero")


def red_lobera(anillo_top_fn, prof, cerco=2.5, z_pasillo=0.6, fondo=True):
    """Red lobera colgando del borde exterior hasta 'prof', cerrada abajo, + cerco sobre el pasillo."""
    zs = list(np.arange(0.0, -prof, -PASO * 2)) + [-prof]
    top = anillo_top_fn(0.0)
    loft("06_red_lobera", [[(x, y, z) for (x, y, _) in top] for z in zs], tapa_final=False, nombre=f"red lobera {prof} m")
    if fondo:
        xs = [p[0] for p in top]; ys = [p[1] for p in top]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        nf = 4
        loft("06_red_lobera", [escalar(top, cx, cy, 1 - k / nf * 0.98, -prof) for k in range(nf + 1)], tapa_final=True, nombre="fondo lobera")
    if cerco:
        loft("06_red_lobera", [[(x, y, z) for (x, y, _) in top] for z in (z_pasillo, z_pasillo + cerco)], nombre=f"cerco lobero {cerco} m")


# ---------------------------------------------------------------- jaula cuadrada de acero
Z_PASILLO = 0.6     # cubierta del pasillo sobre el mar (interpretado)
BARANDA = 1.0       # AKVA Wavemaster: baranda 1000 mm


def pasillo(x0, y0, x1, y1, eje_x):
    """Tramo de pasillo de acero: parrilla + 2 vigas + flotadores PE transversales."""
    box("03_pasillos", x0, y0, Z_PASILLO - 0.08, x1, y1, Z_PASILLO, "parrilla pasillo")
    if eje_x:
        box("01_estructura", x0, y0, 0.0, x1, y0 + 0.25, Z_PASILLO - 0.08, "viga")
        box("01_estructura", x0, y1 - 0.25, 0.0, x1, y1, Z_PASILLO - 0.08, "viga")
        L, a, b = x1 - x0, x0, x1
    else:
        box("01_estructura", x0, y0, 0.0, x0 + 0.25, y1, Z_PASILLO - 0.08, "viga")
        box("01_estructura", x1 - 0.25, y0, 0.0, x1, y1, Z_PASILLO - 0.08, "viga")
        L, a, b = y1 - y0, y0, y1
    n = max(1, int(L // 4.0))
    for i in range(n):
        t = a + (i + 0.5) * (b - a) / n
        if eje_x:
            cilindro("02_flotacion", (t, y0 + 0.1, -0.05), (t, y1 - 0.1, -0.05), 0.5, 10, "flotador PE")
        else:
            cilindro("02_flotacion", (x0 + 0.1, t, -0.05), (x1 - 0.1, t, -0.05), 0.5, 10, "flotador PE")


def baranda_rect(cx, cy, lx, ly, paso=3.0):
    z = Z_PASILLO + BARANDA
    pts = anillo_rect(cx, cy, z, lx, ly, paso)
    polilinea_cerrada("04_barandas_ejes", pts, "pipe r=0.03 baranda")
    for (x, y, _) in pts:
        add_curve("04_barandas_ejes", [(x, y, Z_PASILLO), (x, y, z)], "pipe r=0.025 poste baranda")


def postes_red(cx, cy, L, paso=3.0):
    """Postes de red en el borde interior del pasillo (AKVA: postes para red lobera, pajarera e izado) [altura I]."""
    for (x, y, _) in anillo_cuadrado(cx, cy, 0, L, paso):
        add_curve("04_barandas_ejes", [(x, y, Z_PASILLO), (x, y, Z_PASILLO + BARANDA)], "pipe r=0.03 poste de red")


def jaula_cuadrada(cx, cy, L, w, prof, h_pajarera, nombre):
    GRUPO[0] = nombre
    h = L / 2
    pasillo(cx - h - w, cy - h - w, cx + h + w, cy - h, True)
    pasillo(cx - h - w, cy + h, cx + h + w, cy + h + w, True)
    pasillo(cx - h - w, cy - h, cx - h, cy + h, False)
    pasillo(cx + h, cy - h, cx + h + w, cy + h, False)
    baranda_rect(cx, cy, L + 2 * w - 0.1, L + 2 * w - 0.1)
    postes_red(cx, cy, L)
    red_pecera(lambda z: anillo_cuadrado(cx, cy, z, L, PASO), cx, cy, prof, Z_PASILLO + BARANDA)
    red_pajarera(lambda z: anillo_cuadrado(cx, cy, z, L, PASO), cx, cy, Z_PASILLO + BARANDA, h_pajarera)
    red_lobera(lambda z: anillo_cuadrado(cx, cy, z, L + 2 * w, PASO * 2), prof + 5)
    add_dot(nombre, (cx - h - w - 5, cy - h - w - 5, 0))
    return (cx - h - w, cy - h - w, cx + h + w, cy + h + w)


# ---------------------------------------------------------------- jaula circular HDPE
def jaula_circular(cx, cy, circ, tubo_mm, cc_cm, prof, h_pajarera, nombre):
    GRUPO[0] = nombre
    R = circ / (2 * math.pi); r = tubo_mm / 2000; cc = cc_cm / 100
    Rin, Rout = R, R + cc
    zc = 0.1                                      # eje del tubo casi a flor de agua (interpretado)
    toro("02_flotacion", cx, cy, zc, Rin, r, nombre=f"tubo flotador HDPE Ø{tubo_mm} mm")
    toro("02_flotacion", cx, cy, zc, Rout, r, nombre=f"tubo flotador HDPE Ø{tubo_mm} mm")
    zd = zc + r + 0.04
    n = max(48, int(circ / 1.0))
    loft("03_pasillos", [anillo_circ(cx, cy, zd, Rin - r * 0.6, n), anillo_circ(cx, cy, zd, Rout + r * 0.6, n)], nombre="pasarela")
    nb = int(circ / 2.5)                          # abrazaderas cada ~2,5 m (interpretado)
    zt = zd + BARANDA
    for i in range(nb):
        t = 2 * math.pi * i / nb; u = (math.cos(t), math.sin(t), 0)
        rm = (Rin + Rout) / 2
        obox("01_estructura", (cx + rm * u[0], cy + rm * u[1], zc), u, 0.18, 2 * r + 0.1, cc + 2 * r + 0.3, "abrazadera")
        add_curve("04_barandas_ejes", [(cx + Rin * u[0], cy + Rin * u[1], zd), (cx + Rin * u[0], cy + Rin * u[1], zt)], "pipe r=0.07 parante baranda")
    polilinea_cerrada("04_barandas_ejes", anillo_circ(cx, cy, zt, Rin, nb), "pipe r=0.06 baranda HDPE")
    red_pecera(lambda z: anillo_circ(cx, cy, z, Rin - 0.1, max(24, int(circ / PASO))), cx, cy, prof, zt)
    red_pajarera(lambda z: anillo_circ(cx, cy, z, Rin - 0.1, max(24, int(circ / PASO))), cx, cy, zt, h_pajarera)
    red_lobera(lambda z: anillo_circ(cx, cy, z, Rout + 2.5, max(24, int(circ / 5))), prof + 5, cerco=0)
    add_dot(nombre, (cx - Rout * 0.75 - 6, cy - Rout * 0.75 - 6, 0))
    return (cx - Rout - 2.5, cy - Rout - 2.5, cx + Rout + 2.5, cy + Rout + 2.5)


# ---------------------------------------------------------------- pontón
def ponton(x0, y0, nombre="Pontón de alimentación y habitabilidad"):
    GRUPO[0] = nombre
    E, M, P, fb = 23.8, 14.0, 3.65, 1.5          # eslora, manga, puntal (Isla Melchor / Isla Italia); francobordo interpretado
    z0, z1 = fb - P, fb
    box("09_ponton", x0, y0, z0, x0 + E, y0 + M, z1, "casco hormigón 23,8x14x3,65")
    # casa: 12 x 14 = 168 m² (≈ 166 m² de habitabilidad declarados); 2.º nivel interpretado
    box("09_ponton", x0, y0, z1, x0 + 12, y0 + M, z1 + 3.0, "habitabilidad nivel 1")
    box("09_ponton", x0 + 2, y0 + 3, z1 + 3.0, x0 + 9, y0 + M - 3, z1 + 5.6, "sala de control nivel 2")
    for k in range(4):                           # ventanas como bandas oscuras
        box("01_estructura", x0 + 1 + k * 2.6, y0 - 0.05, z1 + 1.1, x0 + 2.6 + k * 2.6, y0, z1 + 2.1, "ventana")
    box("01_estructura", x0 + 2.5, y0 + 2.95, z1 + 4.0, x0 + 8.5, y0 + 3.0, z1 + 5.0, "ventana control")
    # 4 silos (240 t en 4 unidades, Isla Italia); diámetro y alto interpretados
    for i, (sx, sy) in enumerate([(15.5, 3.6), (15.5, 10.4), (20.5, 3.6), (20.5, 10.4)]):
        cilindro("09_ponton", (x0 + sx, y0 + sy, z1), (x0 + sx, y0 + sy, z1 + 9.0), 2.0, 16, "silo de alimento")
        cilindro("09_ponton", (x0 + sx, y0 + sy, z1 + 9.0), (x0 + sx, y0 + sy, z1 + 9.6), 0.6, 10, "tapa silo")
    add_curve("04_barandas_ejes", [(x0 + 5.5, y0 + 7, z1 + 5.6), (x0 + 5.5, y0 + 7, z1 + 10)], "pipe r=0.08 mástil")
    polilinea_cerrada("04_barandas_ejes", anillo_rect(x0 + E / 2, y0 + M / 2, z1 + 1.0, E - 0.2, M - 0.2, 2.0), "pipe r=0.03 baranda pontón")
    add_dot(nombre, (x0 + E + 4, y0 + M + 4, 12), arriba=True)
    return (x0, y0, x0 + E, y0 + M)


def plataforma_mortalidad(x0, y0):
    GRUPO[0] = "Plataforma de ensilaje de mortalidad"
    box("09_ponton", x0, y0, -0.6, x0 + 9.8, y0 + 6.5, 0.55, "plataforma mortalidad 9,8x6,5")
    cilindro("09_ponton", (x0 + 3, y0 + 3.25, 0.55), (x0 + 3, y0 + 3.25, 3.2), 1.9, 16, "estanque ensilaje 30 m³")
    add_dot("Plataforma de mortalidad", (x0 + 13, y0 + 10, 4), arriba=True)


# ---------------------------------------------------------------- módulo tipo foto
def modulo(x0, y0, L=30.0, nx=6, ny=2, w_main=2.5, w_cross=2.0, prof=20.0, h_paj=6.0, fondeo=True, prof_fondo=40.0):
    GRUPO[0] = f"Módulo {ny}x{nx} jaulas {L:g}x{L:g}"
    LX = 2 * w_main + nx * L + (nx - 1) * w_cross
    LY = 2 * w_main + ny * L + (ny - 1) * w_main
    ylines = [y0, y0 + w_main + L, y0 + LY - w_main]          # pasillos longitudinales (perímetro + central)
    for yl in ylines:
        pasillo(x0, yl, x0 + LX, yl + w_main, True)
    xcross = [x0] + [x0 + w_main + (i + 1) * L + i * w_cross for i in range(nx - 1)] + [x0 + LX - w_main]
    for i, xc in enumerate(xcross):
        ww = w_main if i in (0, len(xcross) - 1) else w_cross
        for j in range(ny):
            ya = y0 + w_main + j * (L + w_main)
            pasillo(xc, ya, xc + ww, ya + L, False)
    baranda_rect(x0 + LX / 2, y0 + LY / 2, LX - 0.1, LY - 0.1)
    centros = []
    for j in range(ny):
        for i in range(nx):
            cx = x0 + w_main + i * (L + w_cross) + L / 2
            cy = y0 + w_main + j * (L + w_main) + L / 2
            centros.append((cx, cy))
            postes_red(cx, cy, L)
            red_pecera(lambda z, cx=cx, cy=cy: anillo_cuadrado(cx, cy, z, L, PASO), cx, cy, prof, Z_PASILLO + BARANDA)
            red_pajarera(lambda z, cx=cx, cy=cy: anillo_cuadrado(cx, cy, z, L, PASO), cx, cy, Z_PASILLO + BARANDA, h_paj)
    # lobera envolvente + separadores cada 4 jaulas (2x2), Estero Palvitad / Isla Melchor
    red_lobera(lambda z: anillo_rect(x0 + LX / 2, y0 + LY / 2, z, LX, LY, PASO * 2), prof + 5)
    for i in (2, 4):
        xs = xcross[i] + w_cross / 2
        zs = list(np.arange(0.0, -(prof + 5), -PASO * 2)) + [-(prof + 5)]
        an = [[(xs, y0 + LY * t / 8, z) for t in range(9)] for z in zs]
        loft("06_red_lobera", an, cerrado=False, nombre="separador lobera cada 4 jaulas")
    cx_m, cy_m = x0 + LX / 2, y0 + LY / 2
    if fondeo:
        GRUPO[0] = "Fondeo del módulo"
        nodos = []
        for xc in xcross:                               # laterales: en cada cruce, ambos lados largos
            xm = xc + (w_main if xc in (xcross[0], xcross[-1]) else w_cross) / 2
            nodos += [((xm, y0, 0), (0, -1), "lateral"), ((xm, y0 + LY, 0), (0, 1), "lateral")]
        for yl in ylines:                               # cabeceras: en cada pasillo longitudinal
            ym = yl + w_main / 2
            nodos += [((x0, ym, 0), (-1, 0), "cabecera"), ((x0 + LX, ym, 0), (1, 0), "cabecera")]
        for (p, d, tipo) in nodos:
            boya_d = 20.0; anc_d = 3 * prof_fondo        # interpretado: boya a 20 m, ancla a 3x la profundidad
            b = (p[0] + d[0] * boya_d, p[1] + d[1] * boya_d, 0.0)
            a = (b[0] + d[0] * anc_d, b[1] + d[1] * anc_d, -prof_fondo)
            add_curve("08_fondeo", [p, b], "pipe r=0.03 cabo PP 1 1/4\"")
            seg = [tuple(np.array(b) + (np.array(a) - np.array(b)) * t / 12) for t in range(13)]
            add_curve("08_fondeo", seg, "pipe r=0.02 cadena 32 mm / cable acero")
            if tipo == "cabecera":                      # boya 2000 L, muerto doble 12 t
                cilindro("02_flotacion", (b[0], b[1], -0.7), (b[0], b[1], 0.8), 0.65, 14, "boya 2000 L")
                for k in (-1, 1):
                    s = 1.71
                    box("08_fondeo", a[0] - s / 2 + k * d[1] * 1.0, a[1] - s / 2 + k * d[0] * 1.0, -prof_fondo,
                        a[0] + s / 2 + k * d[1] * 1.0, a[1] + s / 2 + k * d[0] * 1.0, -prof_fondo + s, "muerto hormigón 12 t")
            else:                                       # boya 1500 L, muerto 8 t
                cilindro("02_flotacion", (b[0], b[1], -0.6), (b[0], b[1], 0.7), 0.6, 14, "boya 1500 L")
                s = 1.49
                box("08_fondeo", a[0] - s / 2, a[1] - s / 2, -prof_fondo, a[0] + s / 2, a[1] + s / 2, -prof_fondo + s, "muerto hormigón 8 t")
    # pontón frente al pasillo norte, con mangueras de alimentación (interpretado)
    px0, py0 = cx_m - 23.8 / 2, y0 + LY + 12
    ponton(px0, py0)
    GRUPO[0] = "Mangueras de alimentación"
    for (cx, cy) in centros:   # por el pasillo norte (fila norte) o por el central (fila sur), hasta el centro
        yp = ylines[2] + w_main / 2 if cy > cy_m else ylines[1] + w_main / 2
        ruta = [(cx_m, py0, Z_PASILLO + 0.2), (cx_m, ylines[2] + w_main / 2, Z_PASILLO + 0.2)]
        if cy < cy_m:
            ruta.append((cx_m + (L / 2 + w_cross / 2), ylines[2] + w_main / 2, Z_PASILLO + 0.2))
            ruta.append((cx_m + (L / 2 + w_cross / 2), yp, Z_PASILLO + 0.2))
        ruta += [(cx, yp, Z_PASILLO + 0.2), (cx, cy, 0.3)]
        add_curve("09_ponton", ruta, "pipe r=0.06 manguera alimento")
    plataforma_mortalidad(x0 + LX + 14, y0 + LY / 2 - 3.25)
    return (x0, y0, x0 + LX + 14 + 9.8, py0 + 14.0)


if __name__ == "__main__":
    # ================================================================ CATÁLOGO
    CUADRADAS = [  # (lado, pasillo, prof red, alto pajarera, etiqueta)
        (10, 1.5, 10, 3.0, "Cuadrada acero 10x10 m"),
        (15, 1.5, 12, 3.75, "Cuadrada acero 15x15 m"),
        (20, 2.0, 20, 4.5, "Cuadrada acero 20x20 m"),
        (30, 2.5, 20, 6.0, "Cuadrada acero 30x30 m"),
        (40, 2.5, 20, 7.5, "Cuadrada acero 40x40 m"),
    ]
    CIRCULARES = [  # (circunferencia, tubo mm, separación cm, prof red, alto pajarera, etiqueta)
        (69.1, 315, 66, 18, 5.0, "Circular HDPE Ø22 m (69 m)"),
        (90.0, 400, 85, 20, 5.5, "Circular HDPE 90 m (Ø28,6 m)"),
        (125.7, 450, 100, 20, 7.0, "Circular HDPE Ø40 m (126 m)"),
    ]
    fichas = {}
    x = 0.0
    for (L, w, p, hp, et) in CUADRADAS:
        tot = L + 2 * w
        bb = jaula_cuadrada(x + tot / 2, 0.0, L, w, p, hp, et)
        fichas[et] = bb; x += tot + 22
    x = 0.0
    for (c, t, cc, p, hp, et) in CIRCULARES:
        D = c / math.pi + 2 * cc / 100 + 5
        bb = jaula_circular(x + D / 2, -85.0, c, t, cc, p, hp, et)
        fichas[et] = bb; x += D + 30
    MOD_Y = -420.0
    bb_mod = modulo(0.0, MOD_Y)
    fichas["Módulo 2x6 jaulas 30x30 m"] = bb_mod


    # ================================================================ escribir .3dm
    def escribir_3dm(ruta):
        m = r3.File3dm()
        m.Settings.ModelUnitSystem = r3.UnitSystem.Meters
        idx = {}
        for nombre, col in CAPAS.items():
            ly = r3.Layer(); ly.Name = nombre; ly.Color = (col[0], col[1], col[2], 255)
            m.Layers.Add(ly); idx[nombre] = len(m.Layers) - 1
        gidx = {}
        for o in OBJS:
            g = o.get("grupo")
            if g and g not in gidx:
                m.AllGroups.AddGroup(); gi = m.AllGroups.Count - 1; gidx[g] = gi
                try:
                    m.AllGroups.FindIndex(gi).Name = g
                except Exception:
                    pass
        for o in OBJS:
            at = r3.ObjectAttributes(); at.LayerIndex = idx[o["capa"]]
            if o.get("grupo"):
                at.AddToGroup(gidx[o["grupo"]]); at.SetUserString("tipologia", o["grupo"])
            if o["kind"] == "mesh":
                me = r3.Mesh()
                for v in o["V"]:
                    me.Vertices.Add(float(v[0]), float(v[1]), float(v[2]))
                for f in o["F"]:
                    if len(f) == 3:
                        me.Faces.AddFace(*map(int, f))
                    elif len(f) == 4:
                        me.Faces.AddFace(*map(int, f))
                    else:  # tapa n-gonal -> abanico de triángulos
                        for i in range(1, len(f) - 1):
                            me.Faces.AddFace(int(f[0]), int(f[i]), int(f[i + 1]))
                me.Normals.ComputeNormals(); me.Compact()
                at.Name = o["nombre"]; m.Objects.AddMesh(me, at)
            elif o["kind"] == "curve":
                pl = r3.Polyline([r3.Point3d(*map(float, p)) for p in o["P"]])
                at.Name = o["nombre"]; m.Objects.AddPolyline(pl, at)
            else:
                m.Objects.AddTextDot(o["texto"], r3.Point3d(*map(float, o["p"])), at)
        m.Write(ruta, 7)
        return m


    os.makedirs(os.path.join(SALIDA, "iso"), exist_ok=True)
    ruta3dm = os.path.join(SALIDA, "balsas_jaula_chile.3dm")
    escribir_3dm(ruta3dm)


    # ================================================================ isométricas
    def render(ruta, recorte=None, grupos_off=(), azimut=225, elev=32, titulo="", capas_off=(), etiquetas=True, ancho=16, dpi=220, agua=True):
        az, el = math.radians(azimut), math.radians(elev)
        cam = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])
        d = -cam; right = np.cross(d, [0, 0, 1]); right /= np.linalg.norm(right); up = np.cross(right, d)
        luz = np.array([math.cos(az + 0.9), math.sin(az + 0.9), 0.9]); luz /= np.linalg.norm(luz)
        agua_c = np.array([0.62, 0.74, 0.80])

        def dentro(o):
            if recorte is None:
                return True
            P = o["V"] if o["kind"] == "mesh" else (o["P"] if o["kind"] == "curve" else np.array([o["p"]]))
            lo, hi = P.min(axis=0), P.max(axis=0)
            return not (hi[0] < recorte[0] or lo[0] > recorte[2] or hi[1] < recorte[1] or lo[1] > recorte[3])

        capas = [[], [], []]   # 0 bajo agua, 2 sobre agua
        textos = []
        for o in OBJS:
            if o["capa"] in capas_off or o.get("grupo") in grupos_off or not dentro(o):
                continue
            col = np.array(CAPAS[o["capa"]]) / 255
            red = o["capa"] in REDES
            if o["kind"] == "dot":
                textos.append(o); continue
            if o["kind"] == "curve":
                P = o["P"]
                for i in range(len(P) - 1):
                    a, b = P[i], P[i + 1]
                    zc = (a[2] + b[2]) / 2
                    lw = 0.35 if o["capa"] != "08_fondeo" else 0.3
                    ec = (*col, 0.9) if zc >= -0.05 else (*(col * 0.4 + agua_c * 0.6), 0.8)
                    capas[0 if zc < -0.05 else 2].append(((a + b) / 2 @ d, [a, b], (0, 0, 0, 0), ec, lw))
                continue
            V = o["V"]
            for f in o["F"]:
                pts = V[list(f)]
                c = pts.mean(axis=0)
                bajo = c[2] < -0.05
                if red:
                    fc = (*col, 0.05 if not bajo else 0.035)
                    ec = (*col, 0.55) if not bajo else (*(col * 0.5 + agua_c * 0.5), 0.35)
                    lw = 0.18
                else:
                    n = np.cross(pts[1] - pts[0], pts[2] - pts[0]) if len(pts) >= 3 else np.zeros(3)
                    nn = np.linalg.norm(n)
                    k = 0.72 + 0.28 * abs(n @ luz) / nn if nn > 1e-9 else 0.85
                    cc = np.clip(col * k, 0, 1)
                    if bajo:
                        cc = cc * 0.45 + agua_c * 0.55
                    fc = (*cc, 1.0); ec = (0.16, 0.16, 0.16, 0.85 if not bajo else 0.3); lw = 0.15
                capas[0 if bajo else 2].append((c @ d, pts, fc, ec, lw))

        fig, ax = plt.subplots(figsize=(ancho, ancho * 0.66))
        ax.set_aspect("equal"); ax.axis("off"); fig.patch.set_facecolor("white")

        def dibuja(lista, z):
            if not lista:
                return
            lista.sort(key=lambda t: -t[0])
            polys = [np.c_[np.asarray(p) @ right, np.asarray(p) @ up] for (_, p, _, _, _) in lista]
            pc = PolyCollection(polys, facecolors=[t[2] for t in lista], edgecolors=[t[3] for t in lista],
                                linewidths=[t[4] for t in lista], zorder=z)
            ax.add_collection(pc)
            return polys

        pols = dibuja(capas[0], 1) or []
        if agua:   # una lámina de agua translúcida por tipología
            cajas = [fichas[k] for k in fichas]
            for (x0, y0, x1, y1) in cajas:
                m_ = 8
                if recorte and not (recorte[0] <= (x0 + x1) / 2 <= recorte[2] and recorte[1] <= (y0 + y1) / 2 <= recorte[3]):
                    continue
                q = np.array([(x0 - m_, y0 - m_, 0), (x1 + m_, y0 - m_, 0), (x1 + m_, y1 + m_, 0), (x0 - m_, y1 + m_, 0)])
                ax.add_collection(PolyCollection([np.c_[q @ right, q @ up]], facecolors=[(*agua_c, 0.32)],
                                                  edgecolors=[(*agua_c * 0.8, 0.6)], linewidths=0.4, zorder=2))
        pols += dibuja(capas[2], 3) or []
        todos = np.vstack(pols)
        ax.set_xlim(todos[:, 0].min() - 5, todos[:, 0].max() + 5)
        ax.set_ylim(todos[:, 1].min() - 12, todos[:, 1].max() + 8)
        if etiquetas:
            for t in textos:
                p = np.asarray(t["p"], float)
                ax.text(p @ right, p @ up, t["texto"], fontsize=7, ha="center", va="bottom" if t.get("arriba") else "top",
                        color="#222", zorder=5,
                        family="DejaVu Sans")
        if titulo:
            ax.text(0.01, 0.01, titulo, transform=ax.transAxes, fontsize=8, color="#333", va="bottom")
        fig.savefig(ruta, dpi=dpi, bbox_inches="tight", pad_inches=0.15, facecolor="white")
        plt.close(fig)


    ISO = os.path.join(SALIDA, "iso")
    render(os.path.join(ISO, "01_catalogo_tipologias.png"), recorte=(-20, -200, 400, 60),
           titulo="Balsas-jaula salmoneras en Chile · catálogo de tipologías · escala común · red bajo el agua en tono atenuado")
    render(os.path.join(ISO, "02_modulo_completo_con_fondeo.png"), recorte=(-200, MOD_Y - 200, 450, MOD_Y + 300),
           titulo="Módulo tipo 2x6 jaulas de 30x30 m con pontón, plataforma de mortalidad y fondeo (profundidad 40 m, interpretada)")
    render(os.path.join(ISO, "03_modulo_cerca.png"), recorte=(-5, MOD_Y - 5, 230, MOD_Y + 100), grupos_off=("Fondeo del módulo",),
           azimut=215, elev=28, titulo="Detalle: pontón, pasillos, redes pajareras en carpa y redes bajo el agua")
    render(os.path.join(ISO, "04_detalle_30x30_sin_agua.png"), recorte=(115, -30, 165, 30), azimut=220, elev=22, agua=False, etiquetas=False,
           titulo="Jaula cuadrada 30x30 m: red pecera 20 m con fondo cónico, red lobera 25 m, cerco 2,5 m y red pajarera")

    render(os.path.join(ISO, "05_detalle_circular_90m_sin_agua.png"), recorte=(56, -105, 96, -65), azimut=220, elev=22, agua=False, etiquetas=False,
           titulo="Jaula circular HDPE de 90 m de circunferencia: 2 tubos Ø400 mm, red pecera 20 m, red lobera 25 m y red pajarera")

    render(os.path.join(ISO, "06_jaula_30x30_para_lamina.png"), recorte=(115, -30, 165, 30), azimut=220, elev=24,
           etiquetas=False, titulo="", ancho=12)

    res = {"objetos": len(OBJS), "mallas": sum(o["kind"] == "mesh" for o in OBJS),
           "curvas": sum(o["kind"] == "curve" for o in OBJS),
           "caras": int(sum(len(o["F"]) for o in OBJS if o["kind"] == "mesh")),
           "tipologias": {k: [round(v, 1) for v in bb] for k, bb in fichas.items()}}
    json.dump(res, open(os.path.join(SALIDA, "resumen.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False))
