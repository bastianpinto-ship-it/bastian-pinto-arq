#!/usr/bin/env python3
"""Láminas 03 y 04: componentes de la industria salmonera en Chile.

Uso: python industria.py <carpeta salmoneras>   (después de salmoneras.py y lamina_jaula30.py)
- Lámina 03 · Embarcaciones y artefactos flotantes: elevación, planta y corte a 1:250 con componentes numerados.
- Lámina 04 · Cadena productiva con cifras e instalaciones en tierra (RAS, planta de proceso, taller de redes).
- .3dm: capas 20_industria_embarcaciones, 21_industria_instalaciones, 22_industria_textos (metros, desde y = 420).
Cada dato lleva su fuente; lo interpretado va marcado [I]. Detalle de fuentes en README.md.
"""
import math, os, sys, textwrap
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from matplotlib.backends.backend_pdf import PdfPages
import rhino3dm as r3

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lamina_jaula30 as LJ

BASE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..")
TINTA, GRIS, ACENTO = LJ.TINTA, LJ.GRIS, LJ.ACENTO
fs, num = LJ.fs, LJ.num
F_CASCO, F_SUP, F_CUB, F_HORM, F_AGUA = "#d27a54", "#f4f4f1", "#e9e3da", "#c9c9c4", "#cfe0ea"

# ======================================================================= 3D
OBJS = []
EMB, INS, TXT = "20_industria_embarcaciones", "21_industria_instalaciones", "22_industria_textos"
C_CASCO, C_CUB, C_SUP, C_ACC = (0.80, 0.42, 0.29), (0.86, 0.84, 0.80), (0.95, 0.95, 0.93), (0.35, 0.37, 0.40)
C_HORM, C_GALP, C_TECHO, C_AGUA, C_PASTO = (0.78, 0.78, 0.76), (0.90, 0.89, 0.86), (0.62, 0.64, 0.67), (0.40, 0.58, 0.68), (0.84, 0.87, 0.80)


def add(capa, nombre, V, F, col):
    OBJS.append((capa, nombre, np.asarray(V, float), F, col))


def box(capa, nombre, x0, y0, z0, x1, y1, z1, col):
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    add(capa, nombre, V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], col)


def cil(capa, nombre, cx, cy, z0, z1, r, col, n=24):
    V = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for z in (z0, z1) for i in range(n)]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    add(capa, nombre, V, F, col)


def barra(capa, nombre, p0, p1, r, col):
    """Barra de sección cuadrada entre dos puntos (pluma de grúa, ducto, mástil)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); a = p1 - p0; a /= np.linalg.norm(a)
    t = np.array([0, 0, 1.0]) if abs(a[2]) < 0.9 else np.array([1.0, 0, 0])
    e1 = np.cross(a, t); e1 /= np.linalg.norm(e1); e2 = np.cross(a, e1)
    q = [r * (s1 * e1 + s2 * e2) for (s1, s2) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    V = [p0 + v for v in q] + [p1 + v for v in q]
    add(capa, nombre, V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], col)


def loft2(capa, nombre, abajo, arriba, col):
    n = len(abajo); V = list(abajo) + list(arriba)
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    add(capa, nombre, V, F, col)


def contorno(L, B, lp, x0, y0, z, f=1.0, n=8, roma=0.0):
    """Planta del casco: popa recta, proa curva (roma = media manga que queda en la proa)."""
    b = B * f / 2; pts = [(x0, y0 - b, z), (x0 + L - lp, y0 - b, z)]
    for i in range(1, n):
        t = i / n; pts.append((x0 + L - lp + lp * t, y0 - (roma + (b - roma) * math.cos(t * math.pi / 2)), z))
    pts += [(x0 + L, y0 - roma, z)] + ([(x0 + L, y0 + roma, z)] if roma > 0 else [])
    for i in range(n - 1, 0, -1):
        t = i / n; pts.append((x0 + L - lp + lp * t, y0 + (roma + (b - roma) * math.cos(t * math.pi / 2)), z))
    pts += [(x0 + L - lp, y0 + b, z), (x0, y0 + b, z)]
    return pts


# ---- embarcaciones (x a lo largo de la eslora desde popa; y = 0 en crujía; z = 0 nivel del mar)
def wellboat(x, y):
    L, B, T, D = 79.8, 17.2, 6.5, 9.0                      # L, B, T [Baird, Patagon XI]; puntal [I]
    zc = D - T
    loft2(EMB, "wellboat casco", contorno(L - 6, B * 0.92, 14, x + 3, y, -T), contorno(L, B, 18, x, y, zc), C_CASCO)
    box(EMB, "wellboat castillo de proa", x + 62, y - B / 2 + 0.4, zc, x + 76, y + B / 2 - 0.4, zc + 2.5, C_CASCO)
    box(EMB, "wellboat acomodación 18 tripulantes", x + 58, y - 6.5, zc + 2.5, x + 72, y + 6.5, zc + 8.0, C_SUP)
    box(EMB, "wellboat puente de mando", x + 60, y - 7.8, zc + 8.0, x + 69, y + 7.8, zc + 11.0, C_SUP)
    box(EMB, "wellboat ventanas puente", x + 68.95, y - 7.0, zc + 9.0, x + 69.05, y + 7.0, zc + 10.4, C_ACC)
    barra(EMB, "wellboat mástil", (x + 64, y, zc + 11), (x + 64, y, zc + 17), 0.25, C_ACC)
    for (a, b) in ((15, 34), (37, 56)):
        box(EMB, "wellboat escotilla de bodega", x + a + 3, y - 4.0, zc, x + b - 3, y + 4.0, zc + 0.9, C_CUB)
    box(EMB, "wellboat caseta de vacío, filtros y UV", x + 2, y - 6.5, zc, x + 12, y + 6.5, zc + 4.0, C_SUP)
    cil(EMB, "wellboat pedestal de grúa", x + 35.5, y + 6.0, zc, zc + 4.0, 0.7, C_ACC, 14)
    barra(EMB, "wellboat pluma de grúa", (x + 35.5, y + 6.0, zc + 4.0), (x + 46, y + 2.0, zc + 10.5), 0.35, C_ACC)
    for u in (4, 72):
        cil(EMB, "wellboat túnel de propulsor transversal", x + u, y, -4.8, -4.7, 0.9, C_ACC, 12)
    return dict(L=L, B=B, T=T)


def barcaza(x, y):
    L, B, T, D = 70.0, 16.0, 2.2, 4.0
    zc = D - T
    loft2(EMB, "barcaza casco", contorno(L - 5, B, 6, x + 1, y, -T, 0.98, 6, roma=5.0), contorno(L, B, 6, x, y, zc, 1.0, 6, roma=6.0), C_CASCO)
    box(EMB, "barcaza caseta", x + 1, y - 4.5, zc, x + 9, y + 4.5, zc + 5.5, C_SUP)
    box(EMB, "barcaza puente", x + 2, y - 3.5, zc + 5.5, x + 8, y + 3.5, zc + 8.0, C_SUP)
    box(EMB, "barcaza rampa de proa (levantada)", x + L - 0.8, y - 5.0, zc, x + L, y + 5.0, zc + 6.5, C_CUB)
    for i in range(3):
        box(EMB, "barcaza semirremolque", x + 14 + i * 14, y - 6.8, zc, x + 26.5 + i * 14, y - 4.3, zc + 4.0, C_GALP)
        box(EMB, "barcaza maxisacos de alimento", x + 14 + i * 14, y - 2.0, zc, x + 26.5 + i * 14, y + 2.0, zc + 2.6, C_HORM)
        box(EMB, "barcaza redes y estructuras", x + 14 + i * 14, y + 4.3, zc, x + 26.5 + i * 14, y + 6.8, zc + 1.8, C_ACC)
    cil(EMB, "barcaza estanque de combustible", x + 58, y, zc, zc + 2.5, 2.0, C_GALP, 18)
    return dict(L=L, B=B, T=T)


def ponton(x, y):
    E, M, P, fb = 23.8, 14.0, 3.65, 1.5
    box(EMB, "pontón casco de hormigón", x, y - M / 2, fb - P, x + E, y + M / 2, fb, C_HORM)
    box(EMB, "pontón habitabilidad 166 m²", x, y - M / 2, fb, x + 12, y + M / 2, fb + 3.0, C_SUP)
    box(EMB, "pontón sala de control", x + 2, y - M / 2 + 3, fb + 3, x + 9, y + M / 2 - 3, fb + 5.6, C_SUP)
    for (sx, sy) in ((15.5, -3.4), (15.5, 3.4), (20.5, -3.4), (20.5, 3.4)):
        cil(EMB, "pontón silo de alimento", x + sx, y + sy, fb, fb + 9.0, 2.0, C_GALP, 18)
        cil(EMB, "pontón cono de silo", x + sx, y + sy, fb + 9.0, fb + 9.6, 0.7, C_GALP, 12)
    barra(EMB, "pontón antena", (x + 5.5, y, fb + 5.6), (x + 5.5, y, fb + 10), 0.08, C_ACC)
    return dict(L=E, B=M, T=P - fb)


def catamaran(x, y):
    L, B, T = 23.9, 9.0, 1.7
    for s in (-1, 1):
        cy = y + s * 3.2
        loft2(EMB, "catamarán casco", contorno(L - 1.5, 2.0, 5, x + 1, cy, -T, 1.0, 5), contorno(L, 2.6, 6, x, cy, 1.0, 1.0, 5), C_CASCO)
    box(EMB, "catamarán cubierta", x, y - B / 2, 1.0, x + L - 3, y + B / 2, 1.6, C_CUB)
    box(EMB, "catamarán caseta", x + 13.5, y - 3.2, 1.6, x + 20.5, y + 3.2, 4.6, C_SUP)
    box(EMB, "catamarán puente", x + 15, y - 2.6, 4.6, x + 19.5, y + 2.6, 6.6, C_SUP)
    cil(EMB, "catamarán pedestal de grúa", x + 11.0, y + 3.0, 1.6, 4.0, 0.35, C_ACC, 12)
    barra(EMB, "catamarán pluma de grúa", (x + 11.0, y + 3.0, 4.0), (x + 4.0, y + 1.0, 6.0), 0.18, C_ACC)
    return dict(L=L, B=B, T=T)


def lancha(x, y):
    L, B, T = 17.0, 6.0, 1.8
    loft2(EMB, "lancha casco", contorno(L - 2, B * 0.6, 5, x + 1.5, y, -T, 1.0, 6), contorno(L, B, 6, x, y, 1.6, 1.0, 6), C_CASCO)
    box(EMB, "lancha caseta", x + 9, y - 2.0, 1.6, x + 14, y + 2.0, 4.6, C_SUP)
    cil(EMB, "lancha winche", x + 4, y, 1.6, 2.4, 0.5, C_ACC, 12)
    return dict(L=L, B=B, T=T)


def plataforma(x, y):
    box(EMB, "plataforma de mortalidad 9,8 × 6,5", x, y - 3.25, -0.6, x + 9.8, y + 3.25, 0.55, C_HORM)
    cil(EMB, "plataforma estanque de ensilaje 30 m³", x + 3, y, 0.55, 3.25, 1.9, C_GALP, 18)
    for i in range(7):
        for j in range(2):
            box(EMB, "plataforma bin de mortalidad", x + 5.4 + i * 0.6, y - 1.3 + j * 1.4, 0.55, x + 5.9 + i * 0.6, y - 0.1 + j * 1.4, 1.3, C_ACC)
    return dict(L=9.8, B=6.5, T=0.6)


# ---- instalaciones
def ras(x, y):
    """RAS tipo Los Arrayanes: 3 unidades, estanques de salinidad 1.250 m³, 5 etapas de tratamiento,
    ducto, muelle y plataforma de carga a wellboat [funciones F]; geometría [I]."""
    box(INS, "RAS terreno", x - 5, y - 5, -0.3, x + 140, y + 75, 0, C_PASTO)
    box(INS, "RAS losa nave", x, y, 0, x + 95, y + 50, 0.2, C_HORM)
    for (a0, b0, a1, b1) in ((0, 0, 95, 0.4), (0, 49.6, 95, 50), (0, 0, 0.4, 50), (94.6, 0, 95, 50), (31.5, 0, 32, 50), (63, 0, 63.5, 50)):
        box(INS, "RAS muro (cortado a 4 m)", x + a0, y + b0, 0, x + a1, y + b1, 4.0, C_GALP)
    for (u0, r, nom) in ((0, 5.5, "invierno"), (32, 5.5, "verano"), (63.5, 6.5, "post-smolt")):
        for i in range(2):
            for j in range(2):
                cil(INS, f"RAS estanque unidad {nom}", x + u0 + 8.5 + i * 15, y + 13 + j * 24, 0.2, 3.7, r, C_AGUA, 28)
    box(INS, "RAS sala de tratamiento de agua", x + 95, y + 5, 0, x + 125, y + 45, 9, C_GALP)
    box(INS, "RAS techo sala de tratamiento", x + 95, y + 5, 9, x + 125, y + 45, 9.4, C_TECHO)
    for i in range(5):
        box(INS, "RAS módulo de tratamiento (filtro, biofiltro, desgasificador, UV, oxígeno)", x + 98 + i * 5.2, y + 47, 0, x + 102 + i * 5.2, y + 52, 4.0, C_ACC)
    for i in range(2):
        box(INS, "RAS estanque de salinidad (1.250 m³ en total)", x + 100 + i * 17, y + 56, 0, x + 115 + i * 17, y + 66, 4.2, C_AGUA)
    barra(INS, "RAS ducto de traslado de peces", (x + 125, y + 25, 0.6), (x + 160, y + 25, 0.6), 0.4, C_ACC)
    box(INS, "RAS muelle y plataforma de carga", x + 160, y + 18, 0, x + 175, y + 32, 1.5, C_HORM)


def planta(x, y):
    """Planta tipo Salmones Aysén (Puerto Montt): predio 14.000 m² [F], 12 túneles [F]; geometría [I]."""
    box(INS, "planta predio 14.000 m² (140 × 100, forma I)", x, y, -0.25, x + 140, y + 100, 0, C_PASTO)
    box(INS, "planta recepción de materia prima", x + 10, y + 30, 0, x + 28, y + 70, 8, C_SUP)
    box(INS, "planta nave de proceso", x + 28, y + 25, 0, x + 88, y + 75, 10, C_GALP)
    box(INS, "planta techo nave", x + 28, y + 25, 10, x + 88, y + 75, 10.5, C_TECHO)
    for i in range(12):
        box(INS, "planta túnel de congelado", x + 88, y + 25 + i * 3.4, 0, x + 100, y + 28 + i * 3.4, 6, C_SUP)
    box(INS, "planta cámara −20 °C", x + 100, y + 25, 0, x + 118, y + 50, 12, C_SUP)
    box(INS, "planta frigorífico", x + 100, y + 50, 0, x + 118, y + 75, 12, C_SUP)
    box(INS, "planta cámara 0 °C", x + 70, y + 75, 0, x + 88, y + 88, 6, C_SUP)
    box(INS, "planta generadora de hielo y flow ice", x + 58, y + 75, 0, x + 70, y + 85, 7, C_GALP)
    box(INS, "planta sala de máquinas", x + 28, y + 75, 0, x + 50, y + 88, 7, C_GALP)
    box(INS, "planta andén de despacho", x + 118, y + 30, 0, x + 126, y + 70, 1.2, C_HORM)
    for i in range(2):
        box(INS, "planta piscina de RILes 90 m³", x + 30 + i * 9, y + 8, -0.5, x + 37 + i * 9, y + 15, 2.0, C_AGUA)
    box(INS, "planta pretratamiento RILes (filtro rotatorio)", x + 50, y + 6, 0, x + 60, y + 16, 4, C_GALP)
    box(INS, "planta casino y oficinas", x + 10, y + 78, 0, x + 26, y + 95, 6, C_SUP)
    box(INS, "planta estacionamientos", x + 128, y + 5, 0, x + 138, y + 95, 0.1, C_HORM)


def taller(x, y):
    a, b = 46.0, 55.0
    box(INS, "taller losa recepción redes sucias 2.530 m²", x, y, -0.25, x + a, y + b, 0, C_HORM)
    for (a0, b0, a1, b1) in ((0, 0, a, 0.3), (0, b - 0.3, a, b), (0, 0, 0.3, b), (a - 0.3, 0, a, b)):
        box(INS, "taller pretil 1,50 m", x + a0, y + b0, 0, x + a1, y + b1, 1.5, C_HORM)
    for i in range(3):
        for j in range(3):
            h = 12.0 if (i + j) % 2 == 0 else 7.0
            box(INS, "taller pila de redes", x + 3 + i * 14, y + 3 + j * 17, 0, x + 13 + i * 14, y + 17 + j * 17, h, C_ACC)
    box(INS, "taller galpón de lavado a presión", x + a + 6, y + 33, 0, x + a + 30, y + 53, 9, C_GALP)
    box(INS, "taller secado y reparación (bodega techada 15 × 25)", x + a + 6, y + 4, 0, x + a + 21, y + 29, 8, C_GALP)
    box(INS, "taller techo bodega", x + a + 6, y + 4, 8, x + a + 21, y + 29, 8.4, C_TECHO)
    box(INS, "taller galpón de pintura antifouling", x + a + 24, y + 4, 0, x + a + 38, y + 29, 8, C_GALP)
    for i in range(5):
        cil(INS, "taller estanque de ecualización 100 m³", x + a + 44, y + 6 + i * 9.5, 0, 3.6, 3.0, C_AGUA, 18)
    box(INS, "taller filtro prensa y coagulación", x + a + 50, y + 18, 0, x + a + 58, y + 30, 5, C_GALP)


Y0 = 420.0
POS = {}
x = 0.0
for nom, fn, ancho in (("wellboat", wellboat, 80), ("barcaza", barcaza, 70), ("pontón", ponton, 24), ("catamarán", catamaran, 24),
                       ("lancha", lancha, 17), ("plataforma", plataforma, 10)):
    POS[nom] = (x, Y0); fn(x, Y0); x += ancho + 25
for nom, fn, x0 in (("ras", ras, 0.0), ("planta", planta, 200.0), ("taller", taller, 380.0)):
    POS[nom] = (x0, Y0 + 60); fn(x0, Y0 + 60)


def objs_de(prefijo):
    return [o for o in OBJS if o[1].startswith(prefijo)]


# ======================================================================= iso dentro de la lámina (vectorial)
def clave(ax, q, n, r=2.2, z=9):
    ax.add_patch(Circle(q, r, fc=TINTA, ec="white", lw=0.6, zorder=z))
    ax.text(q[0], q[1] - 0.1, str(n), fontsize=fs(2.1 if len(str(n)) == 1 else 1.8), ha="center", va="center", color="white",
            weight="bold", zorder=z + 1)


def iso_en(ax, objs, caja, az=215, el=30, claves=(), agua=None, borde=0.25):
    a, e = math.radians(az), math.radians(el)
    cam = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])
    d = -cam; right = np.cross(d, [0, 0, 1]); right /= np.linalg.norm(right); up = np.cross(right, d)
    luz = np.array([math.cos(a + 0.9), math.sin(a + 0.9), 0.9]); luz /= np.linalg.norm(luz)
    caras = []
    for (_, _, V, F, col) in objs:
        for f in F:
            P = V[list(f)]; c = P.mean(axis=0)
            n = np.cross(P[1] - P[0], P[2] - P[0]); nn = np.linalg.norm(n)
            k = 0.70 + 0.30 * abs(n @ luz) / nn if nn > 1e-9 else 0.85
            cc = np.clip(np.array(col) * k, 0, 1)
            if c[2] < -0.05:
                cc = cc * 0.5 + np.array([0.62, 0.74, 0.80]) * 0.5
            caras.append((c @ d, np.c_[P @ right, P @ up], (*cc, 1.0), c[2] < -0.05))
    allp = np.vstack([c[1] for c in caras])
    mn, mx = allp.min(axis=0), allp.max(axis=0)
    x0, y0, w, h = caja; s = min(w / (mx[0] - mn[0]), h / (mx[1] - mn[1]))
    off = np.array([x0 + (w - (mx[0] - mn[0]) * s) / 2, y0 + (h - (mx[1] - mn[1]) * s) / 2])
    T = lambda q: (q - mn) * s + off
    for grupo, z in (([c for c in caras if c[3]], 3), ([c for c in caras if not c[3]], 5)):
        grupo.sort(key=lambda t: -t[0])
        if grupo:
            ax.add_collection(PolyCollection([T(c[1]) for c in grupo], facecolors=[c[2] for c in grupo],
                                             edgecolors=(0.15, 0.15, 0.15, 0.85), linewidths=borde, zorder=z))
    if agua:
        q = np.array([(agua[0], agua[1], 0), (agua[2], agua[1], 0), (agua[2], agua[3], 0), (agua[0], agua[3], 0)])
        ax.add_collection(PolyCollection([T(np.c_[q @ right, q @ up])], facecolors=[(0.62, 0.74, 0.80, 0.35)],
                                          edgecolors=[(0.5, 0.6, 0.66, 0.6)], linewidths=0.4, zorder=4))
    for (n, p) in claves:
        p = np.asarray(p, float)
        clave(ax, T(np.array([p @ right, p @ up])), n)


def lista_claves(ax, x, y, items, ancho=95, h=2.05):
    for (n, t, fu) in items:
        clave(ax, (x + 2.2, y - 1.6), n)
        lns = textwrap.wrap(t, ancho)
        for i, ln in enumerate(lns):
            ax.text(x + 6.5, y - i * h * 1.45, ln, fontsize=fs(h), va="top")
        yy = y - len(lns) * h * 1.45
        ax.text(x + 6.5, yy, fu, fontsize=fs(1.8), va="top", color=ACENTO if "[I]" in fu else GRIS, style="italic")
        y = yy - 1.8 * 1.45 - 1.6
    return y


# ======================================================================= vistas 2D de embarcaciones
def poli(V, pts, kind):
    est = {"casco": ("fino", F_CASCO), "sup": ("fino", F_SUP), "cub": ("fino", F_CUB), "horm": ("fino", F_HORM),
           "oculto": ("oculta", "none"), "acc": ("fino", "#5a5d62"), "agua": ("fino", F_AGUA)}[kind]
    V.poli(pts, fc=est[1], est=est[0])


def R(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def circ(c, r, n=24):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def planta_casco(L, B, lp, roma=0.0):
    return [(p[0], p[1]) for p in contorno(L, B, lp, 0, 0, 0, 1.0, 10, roma)]


def dibujar_emb(ax, ox, oy_e, oy_p, esc, elev, plan, claves_e, claves_p, L, B, T):
    Ve = LJ.Vista("elev", esc, (ox, oy_e), lambda u, v: (u, 0, v), TXT)
    Vp = LJ.Vista("planta", esc, (ox, oy_p), lambda u, v: (u, v, 0), TXT)
    Ve.linea([(-3, 0), (L + 4, 0)], "agua")
    for (pts, k) in elev:
        poli(Ve, pts, k)
    for (pts, k) in plan:
        poli(Vp, pts, k)
    Ve.cota((0, -T), (L, -T), -5)
    Ve.cota((L, 0), (L, -T), 5, txt=num(T))
    Vp.cota((0, -B / 2), (0, B / 2), 5, txt=num(B))
    LJ.dibujar(ax, Ve); LJ.dibujar(ax, Vp)
    for (n, p) in claves_e:
        clave(ax, Ve.P(p), n)
    for (n, p) in claves_p:
        clave(ax, Vp.P(p), n)


def lamina3():
    fig, ax = LJ.hoja("LÁMINA 03 · EMBARCACIONES Y ARTEFACTOS FLOTANTES", 3)
    for t in ax.texts:
        if t.get_text().startswith("Balsa-jaula cuadrada"):
            t.set_text("Elevación, planta y corte a 1:250 · componentes numerados con su fuente")
        if t.get_text().endswith("/ 02"):
            t.set_text("03 / 04")
    # ------------------------------------------------ 1 wellboat
    LJ.titulo_vista(ax, 18, 574, "1", "WELLBOAT · ELEVACIÓN, PLANTA Y CORTE B-B", 250)
    zc = 2.5
    elev = [([(0, zc), (0, -3.5), (5, -6.5), (66, -6.5), (76, -3.0), (79.8, 2.0), (79.8, zc + 2.5), (62, zc + 2.5), (62, zc)], "casco"),
            (R(15, -5.0, 34, zc), "oculto"), (R(37, -5.0, 56, zc), "oculto"), (R(2, -6.0, 13, 1.0), "oculto"),
            (circ((4, -4.8), 0.9, 12), "oculto"), (circ((72, -4.8), 0.9, 12), "oculto"),
            (R(2, zc, 12, zc + 4), "sup"), (R(58, zc + 2.5, 72, zc + 8), "sup"), (R(60, zc + 8, 69, zc + 11), "sup"),
            (R(68.6, zc + 9, 69, zc + 10.4), "acc"), (R(63.8, zc + 11, 64.2, zc + 17), "acc"),
            (R(18, zc, 31, zc + 0.9), "cub"), (R(40, zc, 53, zc + 0.9), "cub"),
            (R(35, zc, 36, zc + 4), "acc"), ([(35.5, zc + 4), (46, zc + 10.5), (46.3, zc + 10.0), (35.9, zc + 3.6)], "acc")]
    plan = [(planta_casco(79.8, 17.2, 18), "cub"), (R(15, -5.5, 34, 5.5), "oculto"), (R(37, -5.5, 56, 5.5), "oculto"),
            (R(18, -4, 31, 4), "cub"), (R(40, -4, 53, 4), "cub"), (R(2, -6.5, 12, 6.5), "sup"), (R(58, -6.5, 72, 6.5), "sup"),
            (R(60, -7.8, 69, 7.8), "sup"), (circ((35.5, 6.0), 0.7, 14), "acc"), (R(3.1, -8.6, 4.9, 8.6), "oculto"),
            (R(71.1, -7.5, 72.9, 7.5), "oculto")]
    ce = [(1, (24.5, -1.5)), (5, (7.5, -2.5)), (6, (4, -4.8)), (6, (72, -4.8)), (2, (7, zc + 2)), (8, (65, zc + 5.2)),
          (9, (64.5, zc + 9.5)), (7, (42, zc + 8.5))]
    cp = [(3, (7, 0)), (4, (9.5, -4.5)), (1, (46.5, 0))]
    dibujar_emb(ax, 30, 500, 432, 250, elev, plan, ce, cp, 79.8, 17.2, 6.5)
    # corte B-B por la bodega A
    Vc = LJ.Vista("corte", 250, (392, 500), lambda u, v: (u, 0, v), TXT)
    hb = 17.2 / 2
    casco = [(-hb, zc), (-hb, -4.5), (-hb + 0.6, -5.9), (-hb + 2.0, -6.5), (hb - 2.0, -6.5), (hb - 0.6, -5.9), (hb, -4.5), (hb, zc)]
    Vc.poli(casco, fc=F_CASCO, est="fino")
    Vc.poli(R(-5.5, -5.0, 5.5, zc - 0.2), fc=F_AGUA, est="fino")
    Vc.poli(R(-hb + 0.4, -6.1, hb - 0.4, -5.3), fc="none", est="oculta")
    Vc.poli(R(-4, zc, 4, zc + 0.9), fc=F_CUB, est="fino")
    Vc.linea([(-hb - 3, 0), (hb + 3, 0)], "agua")
    Vc.cota((-5.5, zc + 1.5), (5.5, zc + 1.5), 4, txt="≈ 11,00 [I]")
    Vc.cota((hb, -6.5), (hb, zc), 6, txt="9,00 [I]")
    Vc.cota((-hb, -6.5), (hb, -6.5), -5)
    Vc.texto((0, -2.0), "bodega A", h=1.8, ha="center", color="#2f5d62")
    Vc.lider((-hb + 1.5, -5.7), (-12, -10), "doble fondo:\nlastre / RSW [I]")
    LJ.dibujar(ax, Vc)
    ax.text(392, 470, "CORTE B-B", fontsize=fs(2.4), weight="bold", ha="center")
    pb = np.array([30 + 24.5 * 4, 432])
    for s in (-1, 1):
        ax.plot([pb[0], pb[0]], [pb[1] + s * 35, pb[1] + s * 38], lw=1.4, color=TINTA)
        ax.text(pb[0] + 2, pb[1] + s * 37, "B", fontsize=fs(2.6), weight="bold", va="center")
    x0, y = 470, 584
    ax.text(x0, y, "COMPONENTES DEL WELLBOAT", fontsize=fs(3.0), weight="bold", va="top")
    ax.text(x0, y - 6, "Dibujo con las medidas del Patagon XI; la ubicación de cada componente es [I] salvo indicación.",
            fontsize=fs(1.9), color=GRIS, va="top")
    WB = [(1, "Bodegas de peces vivos: 2, en total 3.000 m³; hasta 400 t de salmón vivo. Tamaño de cada una [I].", "Baird Maritime, Patagon XI"),
          (2, "Carga y descarga por vacío y presión, sin bombas de peces.", "Baird Maritime, Orca Yka"),
          (3, "Filtros autolimpiantes y reactores UV en el agua que entra y sale.", "Baird Maritime, Patagon XI y Orca Yka"),
          (4, "Filtrado de piojos de mar del agua durante el transporte abierto.", "Baird Maritime, Orca Yka"),
          (5, "Sala de máquinas. Orca Yka: motor principal Yanmar de 2.999 kW y 2 auxiliares.", "Baird Maritime, Orca Yka · ubicación [I]"),
          (6, "Propulsores transversales Schottel: 2.", "Baird Maritime, Patagon XI · ubicación [I]"),
          (7, "Grúa hidráulica (1 en Orca Yka). Capacidad no publicada.", "Baird Maritime, Orca Yka · forma [I]"),
          (8, "Acomodación hasta 18 tripulantes.", "Baird Maritime, Patagon XI · forma [I]"),
          (9, "Puente de mando.", "[I]")]
    lista_claves(ax, x0, y - 13, WB[:5], ancho=82)
    lista_claves(ax, x0 + 180, 571, WB[5:], ancho=72)
    tx, ty = 650, 515
    filas = [("", "Patagon XI", "Orca Yka"), ("Eslora", "79,8 m", "79,27 m"), ("Manga", "17,2 m", "15,0 m"), ("Calado", "6,5 m", "s/d"),
             ("Transporte", "3.000 m³", "2.800 m³"), ("Peces vivos", "400 t", "400 t"), ("Tripulación", "18", "14"),
             ("Velocidad", "≈ 12 nudos", "s/d"), ("Astillero", "Asenav, Chile", "Larsnes, Noruega")]
    ax.text(tx, ty + 6, "DOS WELLBOATS QUE OPERAN EN CHILE", fontsize=fs(2.3), weight="bold", va="center")
    for i, f in enumerate(filas):
        yy = ty - i * 5.2
        for j, c in enumerate(f):
            ax.text(tx + [0, 45, 100][j], yy, c, fontsize=fs(2.0), va="center", weight="bold" if i == 0 or j == 0 else "normal")
        ax.plot([tx, 826], [yy - 2.6, yy - 2.6], lw=0.3, color="#aaaaaa")
    ax.text(tx, ty - 9 * 5.2 - 1, "Fuente: Baird Maritime, reseñas de cada buque. s/d = sin dato.", fontsize=fs(1.8), color=GRIS, va="top")
    # ------------------------------------------------ 2 barcaza y 3 pontón
    LJ.titulo_vista(ax, 18, 380, "2", "BARCAZA MULTIPROPÓSITO", 250)
    zc = 1.8
    elev = [([(0, zc), (0, -2.2), (64, -2.2), (70, 0.5), (70, zc)], "casco"), (R(1, zc, 9, zc + 5.5), "sup"), (R(2, zc + 5.5, 8, zc + 8), "sup"),
            (R(69.2, zc, 70, zc + 6.5), "cub")] + \
           [(R(14 + i * 14, zc, 26.5 + i * 14, zc + 4.0), "sup") for i in range(3)] + [(R(56, zc, 60, zc + 2.5), "sup")]
    plan = [(planta_casco(70, 16, 6, roma=6.0), "cub"), (R(1, -4.5, 9, 4.5), "sup"), (R(69.2, -5, 70, 5), "acc")] + \
           [(R(14 + i * 14, -6.8, 26.5 + i * 14, -4.3), "sup") for i in range(3)] + \
           [(R(14 + i * 14, -2, 26.5 + i * 14, 2), "horm") for i in range(3)] + \
           [(R(14 + i * 14, 4.3, 26.5 + i * 14, 6.8), "acc") for i in range(3)] + [(circ((58, 0), 2.0), "sup")]
    dibujar_emb(ax, 30, 330, 278, 250, elev, plan, [(1, (69.6, zc + 3)), (3, (5, zc + 3.5))],
                [(2, (20, -5.5)), (2, (20, 0)), (2, (20, 5.5)), (4, (58, 0))], 70, 16, 2.2)
    LJ.titulo_vista(ax, 330, 392, "3", "PONTÓN DE ALIMENTACIÓN", 250)
    fb = 1.5
    elev = [(R(0, fb - 3.65, 23.8, fb), "horm"), (R(12, -1.9, 23.6, 1.2), "oculto"), (R(0.3, -1.9, 6, 1.2), "oculto"),
            (R(6.2, -1.9, 11.8, 1.2), "oculto"), (R(0, fb, 12, fb + 3), "sup"), (R(2, fb + 3, 9, fb + 5.6), "sup")] + \
           [(R(sx - 2, fb, sx + 2, fb + 9), "sup") for sx in (15.5, 20.5)] + [(R(5.4, fb + 5.6, 5.6, fb + 10), "acc")]
    plan = [(R(0, -7, 23.8, 7), "horm"), (R(0, -7, 12, 7), "sup"), (R(2, -4, 9, 4), "sup")] + \
           [(circ((sx, sy), 2.0), "sup") for sx in (15.5, 20.5) for sy in (-3.4, 3.4)]
    dibujar_emb(ax, 340, 330, 278, 250, elev, plan,
                [(1, (1.0, -1.7)), (6, (3, -0.5)), (7, (9, -0.5)), (5, (18, -0.5)), (2, (6, fb + 1.5)), (3, (5.5, fb + 4.3)), (4, (15.5, fb + 6))],
                [(4, (20.5, 3.4)), (8, (23.8, -5))], 23.8, 14, 2.15)
    x0 = 470
    ax.text(x0, 398, "COMPONENTES DE LA BARCAZA Y EL PONTÓN", fontsize=fs(3.0), weight="bold", va="top")
    BZ = [(1, "Barcaza: rampa de proa para camiones y semirremolques.", "MundoMarítimo, Griega · rampa [I]"),
          (2, "Barcaza: carga en cubierta: alimento, redes, estructuras, maquinaria, ensilaje y combustible.", "MundoMarítimo, Griega · disposición [I]"),
          (3, "Barcaza: caseta y puente.", "[I]"),
          (4, "Barcaza: estanque de combustible en cubierta.", "[I]")]
    PT = [(1, "Pontón: casco de hormigón 23,8 × 14 × 3,65 m.", "SMA, Isla Melchor"),
          (2, "Pontón: habitabilidad 166 m², 10 personas.", "SEA, Isla Italia"),
          (3, "Pontón: sala de control de la alimentación.", "[I]"),
          (4, "Pontón: 4 silos, 240 t de alimento en total.", "SEA, Isla Italia · tamaño [I]"),
          (5, "Pontón: bodega de 140 m² en el casco.", "SEA, Isla Italia"),
          (6, "Pontón: generadores de ≈ 250 y 120 kVA.", "SEA, Estero Palvitad · ubicación [I]"),
          (7, "Pontón: planta de tratamiento de aguas servidas.", "SEA, Estero Palvitad · ubicación [I]"),
          (8, "Pontón: salida de mangueras de alimento a las jaulas.", "[I]")]
    lista_claves(ax, x0, 390, BZ, ancho=80)
    lista_claves(ax, x0 + 180, 390, PT, ancho=72)
    # ------------------------------------------------ 4 catamarán, 5 lancha, 6 plataforma
    LJ.titulo_vista(ax, 18, 232, "4", "CATAMARÁN DE SERVICIO", 250)
    elev = [([(0, 1.0), (0, -1.2), (3, -1.7), (20, -1.7), (23.9, 0.2), (23.9, 1.6), (0, 1.6)], "casco"), (R(13.5, 1.6, 20.5, 4.6), "sup"),
            (R(15, 4.6, 19.5, 6.6), "sup"), (R(10.8, 1.6, 11.2, 4.0), "acc"), ([(11, 4), (4, 6), (4.2, 6.3), (11.2, 4.3)], "acc"), (R(1, 1.6, 9.5, 1.9), "cub")]
    plan = [(planta_casco(21, 9, 4), "cub"), (R(13.5, -3.2, 20.5, 3.2), "sup"), (R(1, -3.25, 9.5, 3.25), "horm"),
            ([(p[0], p[1] - 3.2) for p in planta_casco(23.9, 2.6, 6)], "oculto"), ([(p[0], p[1] + 3.2) for p in planta_casco(23.9, 2.6, 6)], "oculto"),
            (circ((11, 3.0), 0.4, 10), "acc")]
    dibujar_emb(ax, 30, 175, 135, 250, elev, plan, [(2, (17, 3.0)), (3, (8, 5.6))], [(1, (5, 0)), (4, (22, -3.2))], 23.9, 9.0, 1.7)
    LJ.titulo_vista(ax, 150, 232, "5", "LANCHA DE SERVICIO", 250)
    elev = [([(0, 1.6), (0, -1.0), (2, -1.8), (13, -1.8), (17, 0.6), (17, 2.2), (14, 1.6)], "casco"), (R(9, 1.6, 14, 4.6), "sup"), (R(3.5, 1.6, 4.5, 2.4), "acc")]
    plan = [(planta_casco(17, 6, 6), "cub"), (R(9, -2, 14, 2), "sup"), (circ((4, 0), 0.5, 10), "acc")]
    dibujar_emb(ax, 160, 175, 135, 250, elev, plan, [(2, (11.5, 3.1))], [(1, (4, -1.8))], 17, 6, 1.8)
    LJ.titulo_vista(ax, 255, 232, "6", "PLATAFORMA DE MORTALIDAD", 250)
    elev = [(R(0, -0.6, 9.8, 0.55), "horm"), (R(1.1, 0.55, 4.9, 3.25), "sup"), (R(5.4, 0.55, 9.6, 1.3), "acc")]
    plan = [(R(0, -3.25, 9.8, 3.25), "horm"), (circ((3, 0), 1.9), "sup")] + \
           [(R(5.4 + i * 0.6, -1.3 + j * 1.4, 5.9 + i * 0.6, -0.1 + j * 1.4), "acc") for i in range(7) for j in range(2)]
    dibujar_emb(ax, 290, 175, 135, 250, elev, plan, [(1, (3, 1.9))], [(2, (7.5, 2.4))], 9.8, 6.5, 0.6)
    x0 = 470
    ax.text(x0, 232, "CATAMARÁN, LANCHA Y PLATAFORMA", fontsize=fs(3.0), weight="bold", va="top")
    CT = [(1, "Catamarán: cubierta de trabajo de ≈ 55 m²; 23,9 × 9,0 m, calado 1,7 m, 13 nudos.", "Damen 2409, ficha del fabricante · forma [I]"),
          (2, "Catamarán: caseta y puente.", "[I]"), (3, "Catamarán: grúa de cubierta.", "[I]"),
          (4, "Catamarán: dos cascos unidos por la cubierta; más estable y con más cubierta que un monocasco del mismo largo.", "[I] explicación")]
    LN = [(1, "Lancha: 17 × 6 m, 49 TRG; fondeo, manejo de redes, remolque y apoyo a centros.", "MundoMarítimo, Laura Victoria · winche [I]"),
          (2, "Lancha: caseta.", "[I]"),
          (1, "Plataforma: estanque de ensilaje de 30 m³ para la mortalidad.", "SEA, Isla Italia"),
          (2, "Plataforma: 9,8 × 6,5 m, puntal 1,15 m, 54 m² de cubierta, 15 t, ≈ 14 bins.", "SMA, Isla Melchor")]
    lista_claves(ax, x0, 224, CT, ancho=80)
    lista_claves(ax, x0 + 180, 224, LN, ancho=72)
    ax.text(470, 90, "Nota: el catamarán es una ficha de fabricante; no verifiqué que ese modelo opere en Chile.", fontsize=fs(1.9), color=GRIS)
    emb = [o for o in OBJS if o[0] == EMB]
    iso_en(ax, emb, (20, 60, 420, 52), az=215, el=24, agua=(-10, Y0 - 20, 350, Y0 + 20), borde=0.15)
    ax.text(18, 108, "Flota a escala común (axonometría del .3dm)", fontsize=fs(2.0), color=GRIS)
    return fig


# ======================================================================= lámina 04
def caja_flujo(ax, x, y, w, pasos, fuente, alto=7.5, gap=3.2):
    for i, p in enumerate(pasos):
        yy = y - i * (alto + gap)
        ax.add_patch(FancyBboxPatch((x, yy - alto), w, alto, boxstyle="round,pad=0,rounding_size=1.2", fc="white", ec=TINTA, lw=0.6, zorder=5))
        ax.text(x + w / 2, yy - alto / 2, p, fontsize=fs(1.95), ha="center", va="center", zorder=6)
        if i < len(pasos) - 1:
            ax.add_patch(FancyArrowPatch((x + w / 2, yy - alto), (x + w / 2, yy - alto - gap), arrowstyle="-|>", mutation_scale=6, lw=0.6,
                                         color=TINTA, zorder=6))
    yf = y - len(pasos) * (alto + gap)
    ax.text(x, yf, fuente, fontsize=fs(1.8), color=GRIS, style="italic", va="top")
    return yf - 4


def planta_techos(ax, objs, x0, y0, claves, esc=1000):
    """Planta de techos automática desde los volúmenes 3D (huella de cada objeto, ordenada por altura)."""
    k = 1000.0 / esc
    allv = np.vstack([o[2] for o in objs]); mn = allv.min(axis=0); mx = allv.max(axis=0)
    T = lambda p: (x0 + (p[0] - mn[0]) * k, y0 + (p[1] - mn[1]) * k)
    huellas = []
    for (_, nom, V, F, col) in objs:
        P = V[:, :2]
        c = P.mean(axis=0); ang = np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0])
        orden = np.argsort(ang); Q = P[orden]
        # casco convexo simple (los volúmenes son cajas, cilindros o barras)
        from matplotlib.path import Path
        huellas.append((V[:, 2].max(), [T(p) for p in Q], col))
    huellas.sort(key=lambda h: h[0])
    for (zt, pts, col) in huellas:
        ax.add_patch(matplotlib.patches.Polygon(pts, closed=True, fc=col, ec=TINTA, lw=0.3, zorder=4))
    for (n, p) in claves:
        clave(ax, T(p), n, r=1.9)
    L, B = mx[0] - mn[0], mx[1] - mn[1]
    ax.text(x0, y0 + B * k + 3, f"PLANTA DE TECHOS · ESC. 1:{esc}  ·  {num(L, 0)} × {num(B, 0)} m en total", fontsize=fs(2.0),
            weight="bold", va="bottom")
    for i in range(5):
        ax.add_patch(matplotlib.patches.Rectangle((x0 + 150 + i * 10 * k, y0 + B * k + 3), 10 * k, 1.4, fc=TINTA if i % 2 == 0 else "white",
                                                  ec=TINTA, lw=0.3))
    ax.text(x0 + 150 + 50 * k + 2, y0 + B * k + 3.7, "50 m", fontsize=fs(1.6), color=GRIS, va="center")


def lamina4():
    fig, ax = LJ.hoja("LÁMINA 04 · CADENA PRODUCTIVA E INSTALACIONES EN TIERRA", 4)
    for t in ax.texts:
        if t.get_text().startswith("Balsa-jaula cuadrada"):
            t.set_text("Cifras de 2024 por eslabón · piscicultura RAS, planta de proceso y taller de redes")
        if t.get_text().endswith("/ 02"):
            t.set_text("04 / 04")
    ax.text(18, 584, "1  CADENA PRODUCTIVA CON CIFRAS", fontsize=fs(3.6), weight="bold", va="top")
    ax.text(18, 577, "Relaciones entre eslabones: esquema [I]. Cifras con fuente en cada caja.", fontsize=fs(2.0), color=GRIS, va="top")
    eslabones = [
        ("AGUA DULCE", "Piscicultura RAS", ["272,9 millones de smolts sembrados", "en 2024: salar 163,3 · coho 80,9 ·", "trucha 17,3. Los Arrayanes: 99,5 %", "del agua recirculada"], "RPL/Aquabench 2024 · SeafoodSource"),
        ("TRASLADO", "Wellboat", ["Hasta 400 t de peces vivos", "por viaje; 2.800–3.000 m³", "de bodegas; UV y filtros", "en el agua"], "Baird Maritime"),
        ("ENGORDA EN MAR", "Centro de cultivo", ["Más de 1.300 centros de", "engorda en el mar. Jaulas,", "pontón y plataforma:", "ver láminas 01 y 02"], "Columna de CIPER con datos de Terram"),
        ("COSECHA", "Wellboat a planta", ["704.832 t cosechadas en 2024:", "salar 468.999", "coho 202.098", "trucha 33.709"], "RPL/Aquabench 2024"),
        ("PROCESO", "Planta de proceso", ["Recepción 200 t/día", "Producción 4.800 t/mes", "749 trabajadores", "en 3 turnos"], "DIA Salmones Aysén, Puerto Montt"),
        ("MERCADO", "Exportación", ["USD 6.392 millones", "exportados en 2024", "salar 9,94 USD/kg", "coho 6,97 USD/kg"], "RPL/Aquabench 2024")]
    w, gx = 125, 9.5
    for i, (et, sub, lns, fu) in enumerate(eslabones):
        xb = 18 + i * (w + gx); yb = 492
        ax.add_patch(FancyBboxPatch((xb, yb), w, 72, boxstyle="round,pad=0,rounding_size=2", fc="#f3ece6" if i == 2 else "white", ec=TINTA, lw=0.9))
        ax.text(xb + 5, yb + 65, et, fontsize=fs(2.7), weight="bold", va="center")
        ax.text(xb + 5, yb + 58, sub, fontsize=fs(2.1), color=GRIS, va="center")
        for j, l in enumerate(lns):
            ax.text(xb + 5, yb + 47 - j * 8, l, fontsize=fs(2.15), va="center")
        ax.text(xb + 5, yb + 6, fu, fontsize=fs(1.75), color=GRIS, style="italic", va="center")
        if i < 5:
            ax.add_patch(FancyArrowPatch((xb + w + 0.5, yb + 36), (xb + w + gx - 0.5, yb + 36), arrowstyle="-|>", mutation_scale=9, lw=1.0, color=TINTA))
    ax.text(18 + 2 * (w + gx), 487, "Apoyo diario al centro: barcaza (alimento, redes, ensilaje, combustible), lancha y catamarán; "
            "las redes van y vuelven del taller.", fontsize=fs(1.95), color=GRIS, va="top")
    cols = [(18, "2", "PISCICULTURA RAS (SMOLT)", "ras"), (293, "3", "PLANTA DE PROCESO", "planta"), (568, "4", "TALLER DE REDES", "taller")]
    yr = Y0 + 60
    claves_iso = {
        "ras": [(1, (8.5, yr + 13, 3.7)), (2, (40.5, yr + 13, 3.7)), (3, (72, yr + 13, 3.7)),
                (4, (110, yr + 25, 9.4)), (5, (115, yr + 61, 4.2)), (6, (167, yr + 25, 1.5))],
        "planta": [(1, (219, yr + 50, 8)), (2, (258, yr + 50, 10.5)), (3, (294, yr + 45, 6)),
                   (4, (309, yr + 62, 12)), (5, (264, yr + 80, 7)), (6, (245, yr + 11, 4))],
        "taller": [(1, (403, yr + 27, 12)), (2, (444, yr + 43, 9)), (3, (439.5, yr + 16, 8.4)),
                   (4, (457, yr + 16, 8)), (5, (470, yr + 25, 3.6)), (6, (480, yr + 24, 5))]}
    textos = {
        "ras": ([(1, "Unidad de invierno.", "SeafoodSource, Los Arrayanes · estanques [I]"),
                 (2, "Unidad de verano.", "SeafoodSource · estanques [I]"),
                 (3, "Unidad de post-smolt: de 30 g a 300–500 g.", "SeafoodSource · estanques [I]"),
                 (4, "Tratamiento de agua en 5 etapas.", "SeafoodSource · volumen [I]"),
                 (5, "Estanques de salinidad, 1.250 m³: el post-smolt crece más y pasa 2 meses menos en el mar.", "SeafoodSource · forma [I]"),
                 (6, "Ducto de traslado de peces, muelle y plataforma de carga a wellboat.", "SeafoodSource · forma [I]")],
                ["estanques de cultivo", "filtro mecánico", "biofiltro (bacterias)", "desgasificador", "desinfección UV", "inyección de oxígeno",
                 "vuelve a los estanques (99,5 %)"], "Flujo del agua · SeafoodSource, Los Arrayanes",
                "Otra RAS: MultiSea (Pargua) produce 2.000 t/año = 6,5 millones de smolts de 170 a 500 g. [SeafoodSource]"),
        "planta": ([(1, "Recepción de materia prima fresca: 200 t/día.", "DIA Salmones Aysén · volumen [I]"),
                    (2, "Nave de proceso.", "DIA Salmones Aysén · tamaño [I]"),
                    (3, "12 túneles de congelado.", "DIA Salmones Aysén · tamaño [I]"),
                    (4, "Cámara a −20 °C y frigorífico; cámara a 0 °C aparte.", "DIA Salmones Aysén · tamaño [I]"),
                    (5, "Hielo 10 t/día y flow ice 200 m³/día.", "DIA Salmones Aysén · ubicación [I]"),
                    (6, "RILes: filtro rotatorio y 2 piscinas de 90 m³, luego al alcantarillado.", "DIA Salmones Aysén · forma [I]")],
                   ["recepción, lavado y pesaje", "corte de cabeza y eviscerado", "clasificación y calibración", "fileteado, despinado, despielado",
                    "sellado al vacío, detector de metales", "enfriado o congelado", "glaseo y empaque", "frío y despacho"],
                   "Flujo de proceso · DIA Salmones Aysén (pasos resumidos)",
                   "Predio 14.000 m² (forma del dibujo [I]); 4.800 t/mes; 749 trabajadores. Otra planta: Antártica, Chonchi, 40.000 t/año. [DIA]"),
        "taller": ([(1, "Losa de recepción de redes sucias, 2.530 m², pretil de 1,5 m; pilas de más de 12 m.", "SMA, fiscalización 2020"),
                    (2, "Lavado a presión.", "SMA · galpón [I]"),
                    (3, "Secado y reparación; bodega techada 15 × 25 m.", "SMA"),
                    (4, "Impregnación con antifouling en galpón de pintura.", "SMA · tamaño [I]"),
                    (5, "Estanques de ecualización de 100 m³ (5 observados).", "SMA · forma [I]"),
                    (6, "Coagulante, polímero y filtro prensa; descarga autorizada 0–30 m³/día.", "SMA · edificio [I]")],
                   ["llegan redes sucias del centro", "lavado a presión", "secado", "reparación", "impregnación antifouling", "despacho al centro"],
                   "Flujo de redes · SMA, B & B Nets, Cisnes",
                   "Capacidad: 1.000 redes por temporada (RCA 2001) y 700.000 m² al mes (RCA 2009). En 2020 había unas 4.000 bolsas de lodo guardadas en el patio. [SMA]")}
    pref = {"ras": "RAS", "planta": "planta", "taller": "taller"}
    for (x0, n, tit, k) in cols:
        LJ.titulo_vista(ax, x0, 472, n, tit, None)
        iso_en(ax, objs_de(pref[k]), (x0, 318, 255, 142), az=215, el=33, claves=claves_iso[k])
        lista_claves(ax, x0, 310, textos[k][0], ancho=78, h=1.95)
        caja_flujo(ax, x0 + 168, 310, 87, textos[k][1], textos[k][2], alto=6.8, gap=2.6)
        planta_techos(ax, objs_de(pref[k]), x0, 100, claves_iso[k])
        LJ.bloque_texto(ax, x0, 90, 140, [textos[k][3]], h=1.95, color=TINTA)
    ax.text(18, 72, "Volúmenes de edificios esquemáticos [I]: las fuentes dan superficies, capacidades y equipos, no planos. "
            "Los números en cada axonometría corresponden a la lista de abajo.", fontsize=fs(1.95), color=GRIS)
    return fig


if __name__ == "__main__":
    f3, f4 = lamina3(), lamina4()
    f3.savefig(os.path.join(BASE, "lamina_industria_03_embarcaciones.png"), dpi=200, facecolor="white")
    f4.savefig(os.path.join(BASE, "lamina_industria_04_cadena_instalaciones.png"), dpi=200, facecolor="white")
    with PdfPages(os.path.join(BASE, "lamina_industria_03-04.pdf")) as pdf:
        pdf.savefig(f3); pdf.savefig(f4)
    plt.close("all")


    # ======================================================================= .3dm
    def agregar(ruta):
        m = r3.File3dm.Read(ruta)
        capas = {EMB: (200, 110, 80), INS: (150, 150, 150), TXT: (0, 0, 0)}
        if any(m.Layers[o.Attributes.LayerIndex].Name in capas for o in m.Objects):
            sys.exit("El .3dm ya tiene capas de industria: corre salmoneras.py, lamina_jaula30.py y luego este script.")
        idx = {}
        for n, c in capas.items():
            ly = r3.Layer(); ly.Name = n; ly.Color = (*c, 255); m.Layers.Add(ly); idx[n] = len(m.Layers) - 1
        for (capa, nombre, V, F, col) in OBJS:
            me = r3.Mesh()
            for v in V:
                me.Vertices.Add(float(v[0]), float(v[1]), float(v[2]))
            for f in F:
                if len(f) == 4:
                    me.Faces.AddFace(*map(int, f))
                else:
                    for i in range(1, len(f) - 1):
                        me.Faces.AddFace(int(f[0]), int(f[i]), int(f[i + 1]))
            me.Normals.ComputeNormals(); me.Compact()
            at = r3.ObjectAttributes(); at.LayerIndex = idx[capa]; at.Name = nombre
            m.Objects.AddMesh(me, at)
        et = {"wellboat": "Wellboat 79,8 × 17,2 m (Patagon XI)", "barcaza": "Barcaza multipropósito 70 × 16 m", "pontón": "Pontón 23,8 × 14 m",
              "catamarán": "Catamarán de servicio 23,9 × 9 m", "lancha": "Lancha de servicio 17 × 6 m", "plataforma": "Plataforma de mortalidad 9,8 × 6,5 m",
              "ras": "Piscicultura RAS (volúmenes I)", "planta": "Planta de proceso (volúmenes I)", "taller": "Taller de redes (volúmenes I)"}
        for k, (x0, y0) in POS.items():
            at = r3.ObjectAttributes(); at.LayerIndex = idx[TXT]
            m.Objects.AddTextDot(et[k], r3.Point3d(x0, y0 - 14, 0), at)
        m.Write(ruta, 7)
        return len(OBJS)


    print("mallas de industria:", agregar(os.path.join(BASE, "balsas_jaula_chile.3dm")))
