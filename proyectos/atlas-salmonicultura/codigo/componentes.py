#!/usr/bin/env python3
"""Atlas de la salmonicultura · láminas por componente (A1).

Cada lámina: pieza central explotada, partes alrededor con flechas, personas a escala, cifras con fuente
e índice de códigos a los costados (resaltando los de la lámina).

Uso: python componentes.py <carpeta salmoneras> 01 02 ...
Depende de atlas.py (índice, dibujo de línea), industria.py y salmoneras.py. [I] = interpretado.
"""
import math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle, Rectangle, Ellipse, Polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atlas as A

I, S, LJ = A.I, A.S, A.LJ
TINTA, GRIS, ROJO = A.TINTA, A.GRIS, A.ROJO
AZUL = "#2f6f9f"
fs = LJ.fs
num = LJ.num
BASE = A.BASE
X0, X1 = 86, 755          # zona útil entre las barras del índice
K = "x"                   # capa temporal de industria.py


# ======================================================================= utilidades
def capturar(fn):
    """Ejecuta fn() (que usa I.box/I.cil/I.barra) y devuelve [(tipo, V, F)]."""
    n0 = len(I.OBJS); fn(); nuevos = I.OBJS[n0:]; del I.OBJS[n0:]
    out = []
    for (capa, nom, V, F, col) in nuevos:
        t = "agua" if col == I.C_AGUA else "terreno" if col == I.C_PASTO else "oscuro" if col == I.C_ACC else "solido"
        out.append((t, V, F))
    return out


def flecha(ax, p0, p1, rad=0.25, color=AZUL, lw=0.8, z=10, ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>,head_length=2.2,head_width=1.1",
                                 color=color, lw=lw, zorder=z, linestyle=ls, shrinkA=0, shrinkB=0))


def numero(ax, x, y, n, color=TINTA):
    ax.add_patch(Circle((x, y), 2.4, fc=color, ec="none", zorder=12))
    ax.text(x, y, str(n), fontsize=fs(1.9), color="white", weight="bold", ha="center", va="center", zorder=13)


def rotulo(ax, x, y, n, titulo, lineas, fuente, w=58, color=TINTA):
    numero(ax, x + 2.4, y - 2.4, n, color)
    ax.text(x + 6.5, y - 2.4, titulo, fontsize=fs(2.0), weight="bold", va="center", zorder=12)
    yf = LJ.bloque_texto(ax, x + 6.5, y - 6.2, w, lineas, h=1.6, zorder=12)
    ax.text(x + 6.5, yf - 0.6, fuente, fontsize=fs(1.35), color=ROJO if "[I]" in fuente else GRIS, style="italic", va="top", zorder=12)


def cifra(ax, x, y, valor, texto, fuente, w=70):
    ax.text(x, y, valor, fontsize=fs(6.0), weight="bold", va="top", zorder=12)
    yf = LJ.bloque_texto(ax, x, y - 10, w, [texto], h=1.7, zorder=12)
    ax.text(x, yf - 0.8, fuente, fontsize=fs(1.35), color=ROJO if "[I]" in fuente else GRIS, style="italic", va="top", zorder=12)


def guias_explosion(ax, tr, pts, dz, lw=0.3):
    """Líneas punteadas verticales entre una pieza y su copia levantada dz."""
    for p in pts:
        a = tr(np.array(p, float)); b = tr(np.array(p, float) + np.array([0, 0, dz]))
        ax.plot([a[0], b[0]], [a[1], b[1]], lw=lw, color=TINTA, ls=(0, (2, 1.5)), zorder=6)


def subir(caras, dz):
    return [(t, np.asarray(V, float) + np.array([0, 0, dz]), F) for (t, V, F) in caras]


def iso_centrada(ax, caras, caja, escala, az=215, el=28, z=5, piso_atras=False):
    """Axonometría a escala fija (mm/m), centrada en la caja."""
    r, u, d = A.camara(az, el)
    P = np.vstack([np.asarray(V, float) for (_, V, _) in caras])
    q = np.c_[P @ r, P @ u]; mn, mx = q.min(axis=0), q.max(axis=0)
    x0, y0, w, h = caja
    org = np.array([x0 + w / 2, y0 + h / 2]) - (mn + mx) / 2 * escala
    return A.iso_linea(ax, caras, escala=escala, origen=org, az=az, el=el, z=z, devolver=True, piso_atras=piso_atras)


def titulo_lamina(ax, titulo, texto):
    ax.text(X0, 582, titulo, fontsize=fs(4.2), weight="bold", va="top")
    LJ.bloque_texto(ax, X0, 574, 165, [texto], h=2.0, color=GRIS)


# ======================================================================= geometría: ovas y alevines
# Incubadora vertical de 8 bandejas (MariSource): 32,25 × 23,75 × 25 (pulgadas, ≈ 0,82 × 0,60 × 0,64 m), 10.000 ovas por bandeja.
INC_H, INC_W, INC_D = 0.82, 0.60, 0.64


def incubadora(x, y, z0=0.0, sep=0.0, marco=True):
    """Gabinete de 8 bandejas; sep separa las bandejas en vertical para la vista explotada."""
    hb = INC_H / 8
    for i in range(8):
        z = z0 + i * (hb + sep)
        I.box(K, "bandeja", x, y, z + 0.005, x + INC_W, y + INC_D, z + hb * 0.78, I.C_SUP)
        I.box(K, "canastillo de ovas", x + 0.05, y + 0.05, z + hb * 0.78, x + INC_W - 0.05, y + INC_D - 0.12, z + hb * 0.80, I.C_AGUA)
    if marco:
        for (a, b) in ((0, 0), (INC_W, 0), (0, INC_D), (INC_W, INC_D)):
            I.barra(K, "marco de aluminio", (x + a, y + b, z0), (x + a, y + b, z0 + 8 * (hb + sep)), 0.012, I.C_ACC)


def sala_incubacion(techo=True, dz_techo=0.0):
    """Sala de incubación genérica [I]: 18 × 10 m, 3 filas de 10 gabinetes (30 × 80.000 = 2,4 millones de ovas)."""
    L, B = 18.0, 10.0
    I.box(K, "losa", 0, 0, -0.2, L, B, 0, I.C_HORM)
    for (a0, b0, a1, b1) in ((0, 0, L, 0.2), (0, B - 0.2, L, B), (0, 0, 0.2, B), (L - 0.2, 0, L, B)):
        I.box(K, "muro cortado a 2,4 m", a0, b0, 0, a1, b1, 2.4, I.C_GALP)
    for f in range(3):
        y = 1.6 + f * 2.9
        I.box(K, "banco", 1.2, y - 0.05, 0, 1.2 + 10 * 0.68, y + INC_D + 0.05, 0.25, I.C_HORM)
        for i in range(10):
            incubadora(1.2 + i * 0.68, y, 0.25, marco=False)
        I.barra(K, "matriz de agua", (1.2, y + 0.3, 1.25), (1.2 + 10 * 0.68, y + 0.3, 1.25), 0.03, I.C_ACC)
    I.box(K, "estanque de cabecera", 10.2, 7.2, 2.0, 12.2, 8.7, 2.9, I.C_AGUA)
    I.box(K, "enfriador / filtro UV de entrada", 13.5, 1.0, 0, 16.5, 3.0, 1.6, I.C_ACC)
    I.box(K, "estanque de desinfección de ovas", 13.5, 4.5, 0, 15.5, 5.7, 0.9, I.C_AGUA)
    if techo:
        I.box(K, "techo", -0.3, -0.3, 3.2 + dz_techo, L + 0.3, B + 0.3, 3.4 + dz_techo, I.C_TECHO)


def sala_alevinaje():
    """Sala de primera alimentación genérica [I]: 24 × 14 m, 2 × 5 estanques de 3 × 3 × 1 m."""
    L, B = 24.0, 14.0
    I.box(K, "losa", 0, 0, -0.2, L, B, 0, I.C_HORM)
    for (a0, b0, a1, b1) in ((0, 0, L, 0.2), (0, B - 0.2, L, B), (0, 0, 0.2, B), (L - 0.2, 0, L, B)):
        I.box(K, "muro cortado a 2,4 m", a0, b0, 0, a1, b1, 2.4, I.C_GALP)
    for f in range(2):
        for i in range(5):
            x, y = 1.5 + i * 4.3, 1.8 + f * 6.4
            for (a0, b0, a1, b1) in ((0, 0, 3, 0.06), (0, 2.94, 3, 3), (0, 0, 0.06, 3), (2.94, 0, 3, 3)):
                I.box(K, "estanque de fibra", x + a0, y + b0, 0, x + a1, y + b1, 1.0, I.C_SUP)
            I.box(K, "agua", x + 0.06, y + 0.06, 0, x + 2.94, y + 2.94, 0.8, I.C_AGUA)
            I.box(K, "alimentador", x + 2.4, y + 2.4, 1.0, x + 2.8, y + 2.8, 1.4, I.C_ACC)
        I.barra(K, "canal de descarga", (1.2, 1.8 + f * 6.4 + 3.5, 0.15), (22.5, 1.8 + f * 6.4 + 3.5, 0.15), 0.12, I.C_ACC)
    I.box(K, "pasillo", 0.2, 5.4, 0, L - 0.2, 7.4, 0.05, I.C_HORM)
    I.box(K, "bodega de alimento", 21.8, 9.0, 0, 23.8, 13.8, 2.2, I.C_GALP)


def personas(*pos):
    c = []
    for p in pos:
        c += A.persona(*p)
    return c


# registro de códigos nuevos y orden del índice (agua dulce primero, luego mar, apoyo e industria)
A.reg("AD.01", "Sala de incubación", "Gabinetes verticales de 8 bandejas, 10.000 ovas por bandeja; agua fría y oscuridad.",
      "MariSource · FAO · sala [I]", lambda: (capturar(lambda: sala_incubacion(techo=False)), []))
A.reg("AD.02", "Sala de alevinaje", "Estanques de fibra para la primera alimentación, antes del RAS de smolt.",
      "sala y estanques [I]", lambda: (capturar(sala_alevinaje), []))
A.CODIGOS[:] = ["AD.01", "AD.02", "PI.01", "JA.01", "JA.02", "MO.01", "FD.01", "PO.01",
                "PO.02", "EM.01", "EM.02", "EM.03", "EM.04", "PP.01", "TR.01"]


# ======================================================================= dibujos 2D: ova, alevín, pez
def ova(ax, x, y, r, ojos=False):
    ax.add_patch(Circle((x, y), r, fc="#f3d2b8", ec=TINTA, lw=0.4, zorder=11))
    ax.add_patch(Circle((x + r * 0.25, y + r * 0.2), r * 0.18, fc="#f8e6d8", ec="none", zorder=12))
    if ojos:
        ax.add_patch(Circle((x - r * 0.3, y + r * 0.15), r * 0.14, fc=TINTA, ec="none", zorder=12))
        ax.plot([x - r * 0.3, x + r * 0.5], [y - r * 0.1, y - r * 0.45], lw=0.4, color=TINTA, zorder=12)


def pez(ax, x, y, L, saco=False, parr=False, plateado=False):
    """Silueta esquemática de línea [I]: cuerpo, cola, ojo; saco vitelino o marcas parr."""
    h = L * (0.17 if not saco else 0.13)
    cuerpo = Ellipse((x, y), L * 0.82, h, fc="white" if not plateado else "#e9eef1", ec=TINTA, lw=0.45, zorder=11)
    ax.add_patch(cuerpo)
    ax.add_patch(Polygon([(x + L * 0.38, y), (x + L * 0.52, y + h * 0.62), (x + L * 0.5, y), (x + L * 0.52, y - h * 0.62)],
                         closed=True, fc="white", ec=TINTA, lw=0.45, zorder=10))
    ax.add_patch(Circle((x - L * 0.33, y + h * 0.12), h * 0.11, fc=TINTA, ec="none", zorder=12))
    if saco:
        ax.add_patch(Ellipse((x - L * 0.08, y - h * 0.55), L * 0.34, h * 0.95, fc="#f3b98f", ec=TINTA, lw=0.4, zorder=12))
    if parr:
        for i in range(7):
            ax.add_patch(Ellipse((x - L * 0.22 + i * L * 0.075, y), L * 0.04, h * 0.45, fc="#9aa3a8", ec="none", zorder=12))
    ax.plot([x - L * 0.05, x + L * 0.05], [y + h * 0.5, y + h * 0.7], lw=0.4, color=TINTA, zorder=12)


# ======================================================================= LÁMINA 01 · OVAS Y ALEVINES
def lamina01():
    fig, ax = A.hoja(1, "OVAS Y ALEVINES", "Componente 1 · Incubación de ovas y primera alimentación en agua dulce", resaltar=("AD.01", "AD.02"))
    titulo_lamina(ax, "OVAS Y ALEVINES · LA PRIMERA ETAPA EN AGUA DULCE",
                  "La ova se incuba en agua fría y oscura dentro de gabinetes de bandejas. Al eclosionar, el alevín vive de su saco vitelino y luego "
                  "pasa a estanques de primera alimentación. Desde ahí sigue al RAS de smolt (lámina 02). La sala y sus medidas son un esquema [I]; "
                  "el gabinete y las cifras tienen fuente.")

    # --- pieza central: sala de incubación con techo levantado
    DZ = 7.5
    base = capturar(lambda: sala_incubacion(techo=False))
    techo = capturar(lambda: I.box(K, "techo", -0.3, -0.3, 3.2 + DZ, 18.3, 10.3, 3.4 + DZ, I.C_TECHO))
    gente = personas((16.5, 7.2, 0), (5.0, 4.0, 0))
    tr, s, _ = A.iso_linea(ax, base + gente, caja=(X0 + 62, 255, 290, 280), az=215, el=34, z=5, devolver=True, piso_atras=True)
    ax.text(X0, 556, "AD.01 · SALA DE INCUBACIÓN", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(X0, 550, "sin techo, muros cortados a 2,4 m · 3 filas de 10 gabinetes = 2,4 millones de ovas [I]", fontsize=fs(1.8), color=GRIS, va="top")

    # numerales en la sala
    marcas = [((10.0, 7.95, 2.9), 1, "Estanque de cabecera", ["Entrega agua a las filas por gravedad."], "[I]"),
              ((4.6, 7.4, 1.07), 2, "Gabinetes de 8 bandejas", ["Ver despiece a la derecha."], "MariSource"),
              ((15.0, 2.0, 1.6), 3, "Enfriado y desinfección UV", ["Incubación bajo 10 °C."], "FAO · equipo [I]"),
              ((14.5, 5.1, 0.9), 4, "Baño de ovas", ["Desinfección al ingresar las ovas."], "[I]"),
              ((2.0, 1.6, 1.25), 5, "Matriz de agua", ["Alimenta cada gabinete por arriba."], "[I]")]
    pos_rot = [(X0, 520), (X0, 330), (X0 + 250, 300), (X0, 425), (X0, 380)]
    for (p, n, tit, lns, fu), (rx, ry) in zip(marcas, pos_rot):
        q = tr(np.array(p))
        A.leader(ax, (rx + 2.4, ry - 4.8), q, color=TINTA, lw=0.35)
        rotulo(ax, rx, ry, n, tit, lns, fu, w=50)

    # --- despiece del gabinete (derecha arriba)
    gx, gy, gw, gh = 450, 330, 140, 225
    gab = capturar(lambda: incubadora(0, 0, 0, sep=0.22))
    hombre = A.persona(-0.55, 0.25, 0)
    trg, sg, _ = A.iso_linea(ax, gab + hombre, caja=(gx, gy, gw, gh), az=215, el=24, z=5, devolver=True)
    ax.text(gx, 562, "GABINETE VERTICAL DE 8 BANDEJAS · DESPIECE", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(gx, 556, "≈ 0,82 × 0,60 × 0,64 m · persona de 1,75 m al lado", fontsize=fs(1.8), color=GRIS, va="top")
    hb = INC_H / 8
    # flujo de agua: entra arriba, baja bandeja por bandeja
    top = trg(np.array([INC_W * 0.5, INC_D * 0.5, 8 * (hb + 0.22) + 0.15]))
    flecha(ax, (top[0] + 30, top[1] + 4), top, rad=0.3)
    ax.text(top[0] + 31, top[1] + 4, "agua fría entra arriba", fontsize=fs(1.7), color=AZUL, va="center")
    for i in range(7, 0, -1):
        a = trg(np.array([INC_W, INC_D * 0.3, i * (hb + 0.22) + 0.03]))
        b = trg(np.array([INC_W, INC_D * 0.3, (i - 1) * (hb + 0.22) + hb * 0.7]))
        flecha(ax, a, b, rad=-0.6, lw=0.6)
    bot = trg(np.array([INC_W, INC_D * 0.5, 0.02]))
    flecha(ax, bot, (bot[0] + 14, bot[1] - 8), rad=0.2)
    ax.text(bot[0] + 15, bot[1] - 9, "sale abajo, a descarga\no recirculación [I]", fontsize=fs(1.7), color=AZUL, va="top")
    # partes del gabinete
    partes = [((0.0, INC_D, 8 * (hb + 0.22)), "Marco de aluminio soldado", "MariSource", (600, 520)),
              ((INC_W * 0.5, INC_D * 0.4, 5 * (hb + 0.22) + hb * 0.8), "Canastillo: hasta 10.000 ovas por bandeja", "MariSource", (600, 470)),
              ((INC_W, INC_D * 0.5, 3 * (hb + 0.22) + hb * 0.4), "Bandeja de plástico moldeado (8 por gabinete)", "MariSource", (600, 420)),
              ((0.0, 0.0, 0.0), "80.000 ovas por gabinete", "MariSource", (600, 370))]
    for (p, txt, fu, (lx, ly)) in partes:
        q = trg(np.array(p))
        A.leader(ax, (lx - 1, ly - 1), q, color=ROJO, lw=0.4)
        LJ.bloque_texto(ax, lx, ly + 1, 55, [txt], h=1.75)
        ax.text(lx, ly - 6, fu, fontsize=fs(1.35), color=GRIS, style="italic", va="top")

    # --- cifras
    cy = 318
    cifra(ax, 450, cy, "603 M", "ovas en 2024; 71 % de salmón del Atlántico", "Subpesca, Informe Sectorial 2025", w=48)
    cifra(ax, 530, cy, "< 10 °C", "temperatura de incubación del salmón del Atlántico", "FAO, ficha Salmo salar", w=48)
    cifra(ax, 610, cy, "≈ 250", "grados-día hasta la ova con ojos, y unos 250 más hasta eclosionar (referencia silvestre)", "FAO, ficha Salmo salar", w=60)
    cifra(ax, 690, cy, "2,4 M", "ovas que caben en la sala dibujada (30 gabinetes × 80.000)", "cálculo sobre esquema [I]", w=55)

    # --- franja del ciclo (abajo)
    ax.plot([X0, X1], [240, 240], lw=0.4, color=TINTA)
    ax.text(X0, 236, "DE LA OVA AL ALEVÍN · esquema de etapas, tamaños no a escala entre sí [I]", fontsize=fs(2.4), weight="bold", va="top")
    etapas = [(X0 + 25, "Ova verde", "recién fecundada; frágil a golpes", "[I]"),
              (X0 + 95, "Ova con ojos", "≈ 250 grados-día; se puede mover", "FAO"),
              (X0 + 170, "Alevín con saco", "eclosiona tras ≈ 250 grados-día más; vive del saco vitelino", "FAO"),
              (X0 + 255, "Alevín de primera alimentación", "pasa a estanques de fibra (AD.02)", "[I]"),
              (X0 + 345, "Hacia el smolt", "fase dulce total de 8 a 16 meses; smolt de 70 a 300 g", "Terram, 2010")]
    yy = 185
    for i, (x, tit, txt, fu) in enumerate(etapas):
        if i == 0:
            ova(ax, x, yy, 6)
        elif i == 1:
            ova(ax, x, yy, 6, ojos=True)
        elif i == 2:
            pez(ax, x, yy, 30, saco=True)
        elif i == 3:
            pez(ax, x, yy, 36)
        else:
            pez(ax, x, yy, 46, parr=True)
        ax.text(x - 22, yy - 20, tit, fontsize=fs(2.0), weight="bold", va="top")
        LJ.bloque_texto(ax, x - 22, yy - 25, 30, [txt], h=1.6)
        ax.text(x - 22, yy - 41, fu, fontsize=fs(1.35), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top")
        if i < len(etapas) - 1:
            flecha(ax, (x + 22, yy + 14), (etapas[i + 1][0] - 22, yy + 14), rad=-0.25, color=TINTA, lw=0.6)
    # sala de alevinaje
    alev = capturar(sala_alevinaje) + personas((22.5, 6.2, 0))
    A.iso_linea(ax, alev, caja=(545, 120, 205, 105), az=215, el=30, z=5, piso_atras=True)
    ax.text(545, 232, "AD.02 · SALA DE ALEVINAJE", fontsize=fs(2.4), weight="bold", va="top")
    LJ.bloque_texto(ax, 545, 116, 70, ["2 × 5 estanques de 3 × 3 × 1 m con alimentador; canal de descarga [I]."], h=1.6)
    # impactos (nota)
    ax.add_patch(Rectangle((X0, 70), 255, 22, fc="white", ec=ROJO, lw=0.5, zorder=11))
    ax.text(X0 + 3, 89, "IMPACTO EN ESTA ETAPA", fontsize=fs(1.9), weight="bold", color=ROJO, va="top", zorder=12)
    LJ.bloque_texto(ax, X0 + 3, 84, 150, zorder=12, lineas=["Usa agua dulce y la devuelve a ríos o lagos; el efecto mayor está en la etapa de smolt (lámina 02). "
                                          "Las ovas son un insumo sanitario clave: entran desinfectadas a la sala [I]."], h=1.6)
    return fig


# ======================================================================= geometría: RAS de smolt
def cil_x(nom, x, y, z, L, r, col, n=20):
    """Cilindro horizontal a lo largo de x (tambor, lámpara UV)."""
    V = [(x + t, y + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for t in (0, L) for i in range(n)]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    I.add(K, nom, V, F, col)


def anillo(cx, cy, z, r, n=20):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]


def nave_ras():
    """Unidad post-smolt tipo Los Arrayanes [funciones F]: 31,5 × 50 m, 4 estanques circulares Ø 13 m × 3,7 m [I]."""
    L, B = 31.5, 50.0
    I.box(K, "losa", 0, 0, -0.2, L, B, 0, I.C_HORM)
    for (a0, b0, a1, b1) in ((0, 0, L, 0.4), (0, B - 0.4, L, B), (0, 0, 0.4, B), (L - 0.4, 0, L, B)):
        I.box(K, "muro cortado a 4 m", a0, b0, 0, a1, b1, 4.0, I.C_GALP)
    for i in range(2):
        for j in range(2):
            cx, cy = 8.5 + i * 15, 13 + j * 24
            I.cil(K, "estanque circular", cx, cy, 0, 3.9, 6.5, I.C_SUP, 32)
            I.cil(K, "agua", cx, cy, 3.9, 3.92, 6.25, I.C_AGUA, 32)
            I.cil(K, "desagüe central", cx, cy, 3.92, 4.4, 0.5, I.C_ACC, 12)
    I.box(K, "pasarela", 15.0, 2.0, 3.9, 17.0, 48.0, 4.0, I.C_HORM)
    I.barra(K, "colector de salida", (1.0, 25, 0.4), (30.5, 25, 0.4), 0.35, I.C_ACC)


def tambor():
    I.box(K, "cajón del filtro", 0, 0, 0, 3.0, 2.0, 1.1, I.C_SUP)
    cil_x("tambor de malla", 0.2, 1.0, 1.1, 2.6, 0.8, I.C_GALP)
    I.barra(K, "entrada", (-1.2, 1.0, 0.7), (0, 1.0, 0.7), 0.2, I.C_ACC)


def sumidero():
    I.box(K, "sumidero", 0, 0, 0, 4.0, 2.5, 1.6, I.C_SUP)
    for i in range(2):
        I.cil(K, "bomba", 1.0 + i * 2.0, 1.25, 1.6, 2.3, 0.35, I.C_ACC, 14)
        I.box(K, "motor", 0.8 + i * 2.0, 1.05, 2.3, 1.2 + i * 2.0, 1.45, 2.8, I.C_GALP)


def biofiltro():
    I.box(K, "biofiltro de lecho móvil", 0, 0, 0, 5.0, 3.0, 3.5, I.C_SUP)
    I.box(K, "agua", 0.1, 0.1, 3.3, 4.9, 2.9, 3.32, I.C_AGUA)


def desgasificador():
    for (a, b) in ((0, 0), (2.2, 0), (0, 2.2), (2.2, 2.2)):
        I.barra(K, "pata", (a, b, 0), (a, b, 1.2), 0.06, I.C_ACC)
    I.box(K, "torre con relleno plástico", 0, 0, 1.2, 2.2, 2.2, 6.0, I.C_SUP)
    I.cil(K, "ventilador", 1.1, 1.1, 6.0, 6.4, 0.6, I.C_GALP, 16)


def cono_oxigeno():
    for k in range(3):
        a = 2 * math.pi * k / 3
        I.barra(K, "pata", (0.6 * math.cos(a), 0.6 * math.sin(a), 0), (0.25 * math.cos(a), 0.25 * math.sin(a), 0.9), 0.04, I.C_ACC)
    I.loft2(K, "cono", anillo(0, 0, 0.5, 0.15), anillo(0, 0, 2.6, 0.75), I.C_SUP)
    I.cil(K, "tapa", 0, 0, 2.6, 2.9, 0.75, I.C_SUP, 20)
    I.barra(K, "inyección de O2", (0, 0, 2.9), (0, 0, 3.4), 0.04, I.C_ACC)


def uv():
    for t in (0.3, 1.9):
        I.box(K, "soporte", t, -0.2, 0, t + 0.15, 0.2, 0.55, I.C_ACC)
    cil_x("cámara UV", 0, 0, 0.85, 2.4, 0.3, I.C_SUP)
    I.box(K, "tablero de lámparas", 0.6, 0.5, 0, 1.6, 0.8, 1.4, I.C_GALP)


A.reg("AD.03", "Jaulas en lago", "Producción de smolt en balsas-jaula de lagos; 51 concesiones lacustres en 2006.",
      "WWF 2007 · medidas [I]", lambda: A.pieza_S(S.modulo, 0, 0, L=15.0, nx=4, ny=2, w_main=1.5, w_cross=1.5, prof=10.0, h_paj=3.0, fondeo=False))
A.CODIGOS.insert(2, "AD.03")


# ======================================================================= LÁMINA 02 · AGUA DULCE Y RAS
def lamina02():
    fig, ax = A.hoja(2, "AGUA DULCE Y RAS · SMOLT", "Componente 2 · Del alevín al smolt: recirculación en tierra y jaulas en lagos",
                     resaltar=("PI.01", "AD.03"))
    titulo_lamina(ax, "AGUA DULCE Y RAS · CÓMO SE HACE UN SMOLT",
                  "El alevín crece en agua dulce hasta volverse smolt, listo para el mar. Hoy se hace en pisciculturas de recirculación (RAS), que limpian "
                  "y reusan casi toda el agua; antes buena parte se hacía en jaulas en lagos. La nave y los equipos son un esquema [I]; "
                  "las funciones y cifras tienen fuente.")
    # --- nave central
    nave = capturar(nave_ras) + personas((16.0, 20.0, 4.0), (29.0, 2.0, 0))
    tr, s, _ = A.iso_linea(ax, nave, caja=(X0, 268, 290, 268), az=215, el=32, z=5, devolver=True, piso_atras=True)
    ax.text(X0, 556, "PI.01 · NAVE POST-SMOLT", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(X0, 550, "sin techo, muros cortados a 4 m · 4 estanques Ø 13 m [I]", fontsize=fs(1.8), color=GRIS, va="top")
    # --- lazo de tratamiento
    equipos = [(tambor, 1, "Filtro de tambor", ["Saca las fecas y el alimento sobrante antes de bombear."], "Eurofish"),
               (sumidero, 2, "Sumidero y bombas", ["Bombas de baja presión: la elevación suele ser menor a 2 m."], "Eurofish"),
               (biofiltro, 3, "Biofiltro", ["Bacterias pasan el amonio a nitrato; el pH se corrige con base."], "Eurofish"),
               (desgasificador, 4, "Desgasificador de CO2", ["Torre que rocía el agua sobre relleno plástico."], "Eurofish"),
               (cono_oxigeno, 5, "Cono de oxígeno", ["El agua sale del estanque a ≈ 70 % de saturación; con oxígeno puro llega a 200–300 %."], "Eurofish"),
               (uv, 6, "Desinfección UV", ["Bacterias y virus: 2.000–10.000 µWs/cm² para eliminar el 90 %."], "Eurofish")]
    cajas = [(400, 470, 100, 72), (518, 470, 100, 72), (636, 470, 100, 72),
             (636, 345, 100, 72), (518, 345, 100, 72), (400, 345, 100, 72)]
    centros = []
    for (fn, n, tit, lns, fu), (bx, by, bw, bh) in zip(equipos, cajas):
        geo = capturar(fn)
        Pv = np.vstack([np.asarray(V, float) for (_, V, _) in geo])
        geo += A.persona(Pv[:, 0].max() + 0.9, Pv[:, 1].min() - 0.3, 0)
        iso_centrada(ax, geo, (bx, by, bw, bh), 12.5)
        rotulo(ax, bx, by - 2, n, tit, lns, fu, w=44)
        centros.append((bx + bw / 2, by + bh / 2))
    ax.text(400, 562, "LAZO DE TRATAMIENTO · el agua vuelve al estanque", fontsize=fs(2.6), weight="bold", va="top", color=AZUL)
    ax.text(400, 556, "≈ 99,5 % del agua recircula (Los Arrayanes) · equipos a escala común ≈ 1:80, persona de 1,75 m en cada uno [I]", fontsize=fs(1.8), color=GRIS, va="top")
    for i in range(5):
        (ax0, ay0), (bx0, by0) = centros[i], centros[i + 1]
        if i == 2:
            flecha(ax, (ax0 + 40, ay0 - 25), (bx0 + 40, by0 + 40), rad=-0.4)
        elif i < 2:
            flecha(ax, (ax0 + 35, ay0 + 30), (bx0 - 35, by0 + 30), rad=-0.3)
        else:
            flecha(ax, (ax0 - 35, ay0 + 30), (bx0 + 35, by0 + 30), rad=0.3)
    t_sal = tr(np.array([30.5, 25.0, 0.4])); t_ent = tr(np.array([23.5, 37.0, 3.9]))
    flecha(ax, t_sal, (cajas[0][0] + 5, cajas[0][1] + 40), rad=-0.25)
    ax.text(t_sal[0] + 6, t_sal[1] + 22, "agua sucia", fontsize=fs(1.7), color=AZUL)
    flecha(ax, (cajas[5][0] + 5, cajas[5][1] + 30), t_ent, rad=-0.35)
    ax.text(cajas[5][0] - 28, cajas[5][1] + 18, "agua limpia y oxigenada", fontsize=fs(1.7), color=AZUL)

    # --- cifras
    cy = 290
    cifra(ax, X0, cy, "272,9 M", "smolts sembrados en el mar en 2024", "RPL / Aquabench, Indicadores 2024", w=44)
    cifra(ax, X0 + 95, cy, "99,5 %", "del agua recirculada en el RAS Los Arrayanes (Cochamó); smolt de 30 a 300–500 g", "SeafoodSource", w=48)
    cifra(ax, X0 + 195, cy, "6,5 M", "smolts de 170–500 g al año (2.000 t) en el RAS MultiSea, Pargua", "SeafoodSource", w=48)
    cifra(ax, X0 + 295, cy, "111 M", "smolts producidos en lagos en 2005", "WWF, León-Muñoz 2007", w=44)
    cifra(ax, X0 + 395, cy, "8–16", "meses de fase en agua dulce; smolt de 70 a 300 g", "Terram, 2010", w=44)
    cifra(ax, X0 + 495, cy, "1,4 bar", "presión de trabajo típica de un cono de oxígeno", "Eurofish, guía RAS", w=44)

    # --- jaulas en lago (abajo)
    ax.plot([X0, X1], [240, 240], lw=0.4, color=TINTA)
    ax.text(X0, 236, "AD.03 · LA OTRA VÍA: SMOLT EN JAULAS DE LAGO", fontsize=fs(2.4), weight="bold", va="top")
    caras, curvas = A.geo("AD.03")
    A.iso_linea(ax, caras + A.persona(-3, -3, 0), curvas, caja=(X0, 100, 230, 125), az=215, el=30, z=5)
    LJ.bloque_texto(ax, X0, 98, 110, ["Módulo esquemático de 2 × 4 jaulas de 15 × 15 m con red de 10 m [I]. Las medidas reales de las jaulas lacustres no tienen fuente aquí."], h=1.6, color=GRIS)
    datos = ["51 concesiones en lagos, ≈ 676 ha, otorgadas entre 1984 y 1991; 15 de ellas en el lago Llanquihue.",
             "Entre 1998 y 2005 el agua dulce aportó ≈ 60 % de los smolts del país (46 % desde lagos).",
             "Los lagos no pasaban por evaluación ambiental; los estudios de capacidad de carga eran de mediados de los 90."]
    yy = 225
    ax.text(330, yy, "QUÉ DICE LA FUENTE", fontsize=fs(2.0), weight="bold", va="top")
    yy = LJ.bloque_texto(ax, 330, yy - 5, 60, datos, h=1.9)
    ax.text(330, yy - 1, "WWF, Salmonicultura en los lagos del sur de Chile (León-Muñoz y otros, 2007)", fontsize=fs(1.35), color=GRIS, style="italic", va="top")
    # impactos
    ax.text(503, 222, "IMPACTOS EN AGUA DULCE", fontsize=fs(2.0), weight="bold", color=ROJO, va="top", zorder=12)
    imp = ["Lagos: el cultivo es, junto a las aguas servidas, la principal fuente puntual de nutrientes; eutrofización cerca de los centros.",
           "20 % de las concesiones lacustres en operación con sedimento anóxico bajo las jaulas (datos oficiales 2003–2005).",
           "Escapes de salmónidos, antibióticos y químicos, y traspaso de enfermedades.",
           "Alternativa citada: unas 6 plantas RAS (≈ US$ 43 millones, estimación de 2006) podrían reemplazar todo el smolt de lagos."]
    yy = LJ.bloque_texto(ax, 503, 215, 72, imp, h=2.3, zorder=12)
    ax.text(503, yy - 1, "WWF, León-Muñoz y otros 2007 · cifras de esa fecha", fontsize=fs(1.35), color=GRIS, style="italic", va="top", zorder=12)
    ax.add_patch(Rectangle((500, yy - 6), 255, 226 - (yy - 6), fc="white", ec=ROJO, lw=0.5, zorder=11))
    return fig

# ======================================================================= geometría: alimento
def capturar_n(fn):
    n0 = len(I.OBJS); fn(); nuevos = I.OBJS[n0:]; del I.OBJS[n0:]
    return [(nom, ("agua" if col == I.C_AGUA else "oscuro" if col == I.C_ACC else "solido"), V, F) for (capa, nom, V, F, col) in nuevos]


ESTACIONES = {}   # número: punto 3D para el marcador


def planta_alimento():
    """Línea de extrusión genérica [I] a lo largo de x; pasos y rangos de proceso según Draganovic (WUR, 2013)."""
    I.box(K, "losa", -4, -10, -0.2, 118, 14, 0, I.C_HORM)
    for i in range(3):
        for j in range(2):
            I.cil(K, "silo de materia prima", 3 + i * 6.5, -4 + j * 7, 0, 18, 3.0, I.C_GALP, 20)
            I.cil(K, "cono", 3 + i * 6.5, -4 + j * 7, 18, 19.2, 1.0, I.C_GALP, 12)
    ESTACIONES[1] = (9.5, -7.0, 19)
    I.barra(K, "transportador", (9.5, 3, 19), (27, 1, 9), 0.25, I.C_ACC)
    I.box(K, "molino de martillos", 26, -1, 0, 30, 3, 3, I.C_SUP); I.cil(K, "ciclón", 28, 1, 3, 6, 1.0, I.C_SUP, 14)
    ESTACIONES[2] = (28, 1, 6)
    for t in (34, 38):
        I.box(K, "soporte", t, 0.2, 0, t + 0.3, 1.8, 2.0, I.C_ACC)
    cil_x("mezcladora de cintas", 33, 1, 3.0, 7, 1.2, I.C_SUP)
    ESTACIONES[3] = (36.5, 1, 4.2)
    I.box(K, "bancada", 44, -0.6, 0, 60, 2.6, 1.0, I.C_HORM)
    cil_x("precondicionador", 44.5, 1, 2.2, 4.0, 0.9, I.C_SUP)
    cil_x("extrusora", 48.5, 1, 1.6, 9.0, 0.5, I.C_GALP)
    I.box(K, "motor de la extrusora", 57.5, 0, 1.0, 60, 2, 2.6, I.C_ACC)
    ESTACIONES[4] = (52, 1, 2.2)
    I.box(K, "secador", 64, -1.5, 0, 69, 3.5, 9.0, I.C_SUP)
    ESTACIONES[5] = (66.5, 1, 9)
    I.loft2(K, "recubridora al vacío", anillo(75, 1, 1.0, 0.5), anillo(75, 1, 2.8, 1.6), I.C_SUP)
    I.cil(K, "recubridora al vacío", 75, 1, 2.8, 5.0, 1.6, I.C_SUP, 20)
    I.cil(K, "estanque de aceite", 75, 6.5, 0, 3.0, 1.3, I.C_AGUA, 16)
    ESTACIONES[6] = (75, 1, 5)
    I.box(K, "enfriador", 80, -1.5, 0, 84, 3.5, 7.0, I.C_SUP)
    ESTACIONES[7] = (82, 1, 7)
    for i in range(4):
        I.cil(K, "silo de producto terminado", 90 + (i % 2) * 5, -2 + (i // 2) * 5, 3, 14, 2.0, I.C_GALP, 18)
        I.cil(K, "cono", 90 + (i % 2) * 5, -2 + (i // 2) * 5, 1.5, 3, 0.5, I.C_GALP, 10)
    ESTACIONES[8] = (92.5, 0.5, 14)
    I.box(K, "bodega de maxisacos", 101, -8, 0, 117, 12, 0.15, I.C_HORM)
    for i in range(4):
        for j in range(5):
            I.box(K, "maxisaco", 102 + i * 3.8, -7 + j * 3.8, 0.15, 104.8 + i * 3.8, -4.2 + j * 3.8, 1.6, I.C_SUP)
    ESTACIONES[9] = (110, 2, 1.6)
    for a, b in ((19, 26), (30, 33), (40, 44.5), (60, 64), (69, 73.4), (76.6, 80), (84, 88)):
        I.barra(K, "transporte neumático", (a, 1, 7.5), (b, 1, 7.5), 0.18, I.C_ACC)


def ponton_explotado(dz=9.0):
    caras = []
    for (nom, t, V, F) in capturar_n(lambda: I.ponton(0, 0)):
        if "antena" in nom:
            continue
        dzz = dz if ("silo" in nom) else 0.0
        caras.append((t, np.asarray(V, float) + np.array([0, 0, dzz]), F))
    extra = capturar(lambda: [I.box(K, "dosificador y soplador", 14.0 + i * 1.8, -6.2, 1.5, 15.2 + i * 1.8, -4.8, 2.7, I.C_ACC) for i in range(4)])
    return caras + extra


A.reg("AL.01", "Planta de alimento", "Extrusión de pellets: molienda, mezcla, extrusión, secado, aceite al vacío y enfriado.",
      "Draganovic 2013 · planta [I]", lambda: (capturar(planta_alimento), []))
A.CODIGOS.insert(A.CODIGOS.index("PP.01"), "AL.01")


# ======================================================================= LÁMINA 03 · ALIMENTO
def lamina03():
    fig, ax = A.hoja(3, "ALIMENTO", "Componente 3 · Del ingrediente al pellet y del pellet a la jaula", resaltar=("AL.01", "PO.01", "EM.02"))
    titulo_lamina(ax, "ALIMENTO · DE LA PLANTA A LA JAULA",
                  "El alimento es la mitad del costo de producir un salmón. Se fabrica en plantas de extrusión cerca de Puerto Montt y Chiloé, "
                  "viaja en barcaza y se guarda en los silos del pontón, que lo sopla por tubos a cada jaula. La planta dibujada es un esquema [I]; "
                  "los pasos y rangos de proceso tienen fuente.")
    # --- planta (pieza central)
    ESTACIONES.clear()
    pl = capturar(planta_alimento) + personas((24, -6, 0), (62, 5, 0), (99, 10, 0))
    tr, s, _ = A.iso_linea(ax, pl, caja=(X0, 345, 425, 195), az=210, el=30, z=5, devolver=True, piso_atras=True)
    ax.text(X0, 556, "AL.01 · LÍNEA DE EXTRUSIÓN", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(X0, 550, "sin edificio · ≈ 120 m de largo · tres personas a escala [I]", fontsize=fs(1.8), color=GRIS, va="top")
    for n, p in ESTACIONES.items():
        q = tr(np.array(p)); numero(ax, q[0], q[1] + 5, n)
    pasos = [(1, "Silos de materias primas", ["Harinas, aceites y vegetales por separado."], "[I]"),
             (2, "Molienda", ["Molino de martillos con harnero de 1,0 mm."], "Draganovic 2013"),
             (3, "Mezcla", ["Mezcladora de cintas, ≈ 7 min."], "Draganovic 2013"),
             (4, "Precondicionado y extrusión", ["70–90 °C con agua y vapor; extrusora a 80–130 °C y 20–30 bar."], "Draganovic 2013"),
             (5, "Secado", ["Aire a 80–140 °C por 20–50 min; humedad final bajo 10 %."], "Draganovic 2013"),
             (6, "Recubrimiento al vacío", ["El pellet poroso absorbe hasta 40 % de aceite."], "Draganovic 2013"),
             (7, "Enfriado", ["Antes de ensacar o despachar a granel."], "Draganovic 2013"),
             (8, "Silos de producto", ["Pellet listo por calibre."], "[I]"),
             (9, "Maxisacos y despacho", ["A camión y barcaza (ver abajo)."], "[I]")]
    for k, (n, tit, lns, fu) in enumerate(pasos):
        rx = X0 + (k % 5) * 86; ry = 333 if k < 5 else 303
        rotulo(ax, rx, ry, n, tit, lns, fu, w=40)

    # --- pontón explotado (derecha)
    DZ = 9.0
    po = ponton_explotado(DZ) + personas((1.0, -8.5, 1.5), (13.0, -8.0, 1.5))
    trp, sp, _ = A.iso_linea(ax, po, caja=(530, 352, 220, 180), az=215, el=26, z=5, devolver=True)
    guias_explosion(ax, trp, [(15.5 - 2, -3.4, 1.5), (20.5 + 2, 3.4, 1.5), (20.5 + 2, -3.4, 1.5)], DZ)
    ax.text(530, 556, "PO.01 · PONTÓN DE ALIMENTACIÓN · SILOS LEVANTADOS", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(530, 550, "23,8 × 14 m, casco de hormigón · 4 silos, 240 t (SMA · SEA)", fontsize=fs(1.8), color=GRIS, va="top")
    d0 = trp(np.array([16.0, -6.2, 2.0]))
    for k in range(3):
        flecha(ax, d0, (d0[0] + 40 + k * 8, d0[1] - 22 - k * 6), rad=0.15 + k * 0.08, color=TINTA, lw=0.6)
    ax.text(d0[0] + 42, d0[1] - 46, "tubos de aire, uno por jaula [I]", fontsize=fs(1.7), va="top", zorder=12)
    q = trp(np.array([20.5, 3.4, 1.5 + DZ + 9.6]))
    A.leader(ax, (q[0] + 30, q[1] + 6), q, color=ROJO, lw=0.4)
    ax.text(q[0] + 31, q[1] + 6, "silos: 4 × ≈ 60 t", fontsize=fs(1.8), va="center", zorder=12)
    q = trp(np.array([14.6, -6.2, 2.7]))
    A.leader(ax, (q[0] - 30, q[1] - 14), q, color=ROJO, lw=0.4)
    ax.text(q[0] - 31, q[1] - 14, "dosificadores y sopladores [I]", fontsize=fs(1.8), va="center", ha="right", zorder=12,
            bbox=dict(fc="white", ec="none", pad=0.5))

    # --- cifras
    cy = 262
    cifra(ax, X0, cy, "50 %", "del costo de producción del salmón es alimento", "FNE vía DF 2019 · Embajada de Noruega 2023", w=46)
    cifra(ax, X0 + 110, cy, "95 %", "de la demanda la cubren 4 proveedores (de 6 en total)", "FNE vía DF, 2019", w=46)
    cifra(ax, X0 + 220, cy, "≈ 1,5 Mt", "de capacidad de producción de alimento en Chile", "GRAINTEC vía SalmonBusiness, 2019", w=46)
    cifra(ax, X0 + 330, cy, "250.000 t", "al año en la planta Salmofood de Castro tras sumar una cuarta línea", "SalmonBusiness, 2019", w=46)
    cifra(ax, X0 + 440, cy, "1,04", "kg de alimento por kg de pez (FCR biológico) en los 10 mejores centros de salar", "Skretting vía Aquafeed, 2023", w=50)
    cifra(ax, X0 + 560, cy, "≈ 700.000 t", "de alimento demandadas en 2003 (dato histórico)", "Fundación Chile vía ODEPA, 2003", w=44)

    # --- abajo: mapa de plantas, ruta, impactos
    ax.plot([X0, X1], [222, 222], lw=0.4, color=TINTA)
    ax.text(X0, 218, "DÓNDE SE HACE", fontsize=fs(2.2), weight="bold", va="top")
    lat0, lat1, lon0, lon1 = -43.2, -40.0, -74.6, -72.2
    caja = (X0, 74, 70, 132)
    A.mapa(ax, caja, lat0=lat0, lat1=lat1, lon0=lon0, lon1=lon1, resaltar={"Los Lagos": "#ecebe6"})
    cc = math.cos(math.radians(46)); x0m, y0m, wm, hm = caja
    sm = min(wm / ((lon1 - lon0) * cc), hm / (lat1 - lat0))
    P = lambda lon, lat: (x0m + (lon - lon0) * cc * sm, y0m + (lat - lat0) * sm)
    plantas = [("Osorno", -40.57, -73.13, "Skretting"), ("Pargua", -41.80, -73.43, "BioMar (2) · Skretting"),
               ("Castro", -42.48, -73.76, "Salmofood · BioMar hasta 2025")]
    for (nom, la, lo, quien) in plantas:
        p = P(lo, la)
        ax.add_patch(Circle(p, 1.6, fc=TINTA, ec="white", lw=0.4, zorder=6))
        ax.text(p[0] + 3, p[1] + 1, nom, fontsize=fs(1.8), weight="bold", va="bottom", zorder=7)
        ax.text(p[0] + 3, p[1] - 0.5, quien, fontsize=fs(1.45), va="top", zorder=7)
    ax.text(X0, 72, "Skretting ASC 2023 · Aquafeed 2024 · SalmonBusiness 2019", fontsize=fs(1.35), color=GRIS, style="italic", va="top")

    ax.text(X0 + 150, 218, "RUTA DEL ALIMENTO", fontsize=fs(2.2), weight="bold", va="top")
    bc, _ = A.geo("EM.02")
    A.iso_linea(ax, bc, caja=(X0 + 150, 120, 130, 80), az=215, el=26, z=5)
    pc, _ = A.geo("PO.01")
    A.iso_linea(ax, pc, caja=(X0 + 300, 120, 80, 80), az=215, el=26, z=5)
    jc, jv = A.geo("JA.01")
    A.iso_linea(ax, jc, jv, caja=(X0 + 395, 120, 70, 80), az=215, el=26, z=5)
    for (a, b) in (((X0 + 280, 165), (X0 + 300, 165)), ((X0 + 380, 165), (X0 + 395, 165))):
        flecha(ax, a, b, rad=-0.4, color=TINTA, lw=0.7)
    for (x, tit, txt, fu) in ((X0 + 150, "EM.02 Barcaza", "Lleva maxisacos de alimento, redes y combustible a los centros.", "MundoMarítimo"),
                              (X0 + 300, "PO.01 Pontón", "Guarda el alimento en 4 silos y lo distribuye.", "SMA · SEA"),
                              (X0 + 395, "JA.01 Jaula", "Recibe el pellet por su tubo.", "[I]")):
        ax.text(x, 115, tit, fontsize=fs(2.0), weight="bold", va="top")
        LJ.bloque_texto(ax, x, 110, 40, [txt], h=1.6)
        ax.text(x, 98, fu, fontsize=fs(1.35), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top")
    ax.text(X0 + 150, 206, "planta → camión → muelle → barcaza → pontón → jaula", fontsize=fs(1.8), color=GRIS, va="top")

    imp = ["Costo: la mitad del costo del salmón; la FNE acusó colusión entre los 4 grandes proveedores al menos entre 2003 y 2015.",
           "Ingredientes marinos: harina y aceite de pescado tienen una oferta mundial que ya llegó a su máximo aparente.",
           "Ingredientes vegetales: reemplazarlos pide tierra; en 2003 se proyectaban ≈ 70.000 ha de raps para 2013.",
           "El alimento no comido y las fecas caen al fondo bajo las jaulas (ver lámina de engorda)."]
    yy = LJ.bloque_texto(ax, 553, 210, 66, imp, h=1.9, zorder=12)
    ax.text(553, 215, "IMPACTOS DEL ALIMENTO", fontsize=fs(2.0), weight="bold", color=ROJO, va="top", zorder=12)
    ax.text(553, yy - 1, "FNE vía DF 2019 · ODEPA 2003 · último punto [I]", fontsize=fs(1.35), color=GRIS, style="italic", va="top", zorder=12)
    ax.add_patch(Rectangle((550, yy - 6), 205, 220 - (yy - 6), fc="white", ec=ROJO, lw=0.5, zorder=11))
    return fig

# ======================================================================= LÁMINA 04 · ENGORDA EN MAR
def capas_S(fn, *a, **k):
    n0 = len(S.OBJS); fn(*a, **k); nuevos = S.OBJS[n0:]; del S.OBJS[n0:]
    caras, curvas = [], []
    for o in nuevos:
        if o["kind"] == "mesh":
            caras.append((o["capa"], A.TIPO_S.get(o["capa"], "solido"), np.asarray(o["V"], float), o["F"]))
        elif o["kind"] == "curve":
            curvas.append((o["capa"], np.asarray(o["P"], float)))
    return caras, curvas


SUPERFICIE = {"01_estructura", "02_flotacion", "03_pasillos", "04_barandas_ejes", "07_red_pajarera", "09_ponton"}


def lamina04():
    fig, ax = A.hoja(4, "ENGORDA EN MAR", "Componente 4 · El centro de cultivo: superficie, redes, fondeo y fondo marino",
                     resaltar=("MO.01", "JA.01", "JA.02", "FD.01", "PO.01", "PO.02"))
    titulo_lamina(ax, "ENGORDA EN MAR · UN CENTRO DE CULTIVO POR CAPAS",
                  "El smolt pasa hasta dos años en jaulas de red en canales y fiordos, hasta la cosecha. El centro se separa en cuatro capas: "
                  "lo que flota, las redes, el fondeo que lo ancla y el fondo marino donde cae lo que sobra. Módulo de 2 × 6 jaulas de 30 × 30 m; "
                  "disposición, distancias del fondeo y profundidad del fondo (40 m) son interpretadas [I].")
    caras, curvas = capas_S(S.modulo, 0, 0, fondeo=True, prof_fondo=40.0)
    DZS, DZF = 110.0, -95.0
    sup, red, fon = [], [], []
    for (capa, t, V, F) in caras:
        if capa in SUPERFICIE:
            sup.append((t, V + np.array([0, 0, DZS]), F))
        elif capa == "08_fondeo":
            fon.append((t, V, F))
        else:
            red.append((t, V, F))
    cur = []
    for (capa, P) in curvas:
        cur.append(P + np.array([0, 0, DZS]) if capa in SUPERFICIE else P)
    LX, LY = 195.0, 67.5
    extra = (capturar(lambda: (I.ponton(LX + 25, LY / 2), I.plataforma(LX + 25, LY / 2 - 22))))
    sup += subir(extra, DZS)
    # fondo marino y huella de sedimento
    zf = -40.0 + DZF
    fondo = [("terreno", np.array([(-150, -150, zf), (LX + 150, -150, zf), (LX + 150, LY + 150, zf), (-150, LY + 150, zf)]), [(0, 1, 2, 3)])]
    ang = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    hue = np.c_[LX / 2 + (LX / 2 + 25) * np.cos(ang), LY / 2 + (LY / 2 + 25) * np.sin(ang), np.full(40, zf + 0.01)]
    fondo.append(("sedimento", hue + np.array([0, 0, 2.0]), [tuple(range(40))]))
    gente = subir(personas((40.0, 1.2, 0.6), (LX + 30, LY / 2 + 3, 1.5)), DZS)
    tr, s, _ = A.iso_linea(ax, fondo + fon + red + sup + gente, cur, caja=(X0 + 50, 75, 330, 480), az=215, el=30, z=5, devolver=True)
    # guías verticales en esquinas del módulo
    for (x, y) in ((0, 0), (LX, 0), (LX, LY), (0, LY)):
        a = tr(np.array([x, y, DZS])); b = tr(np.array([x, y, 0.0])); c0 = tr(np.array([x, y, -25.0])); d0 = tr(np.array([x, y, zf]))
        ax.plot([a[0], b[0]], [a[1], b[1]], lw=0.3, color=TINTA, ls=(0, (2, 1.5)), zorder=6)
        ax.plot([c0[0], d0[0]], [c0[1], d0[1]], lw=0.3, color=TINTA, ls=(0, (2, 1.5)), zorder=6)
    capas_txt = [(DZS, "A", "SUPERFICIE", ["Pasillos y flotadores de acero, cerco antilobos de 2,5 m, pajareras, pontón (PO.01) y plataforma de mortalidad (PO.02)."], "SEA · SMA · AKVA"),
                 (-5, "B", "REDES", ["Pecera de 30 × 30 m y 20 m de profundidad total con fondo cónico; lobera envolvente de 25 m."], "SEA Isla Italia · SMA Isla Melchor"),
                 (-40, "C", "FONDEO", ["Cabos a boyas de 1.500–2.000 L y cadenas a muertos de hormigón de 8–12 t; en planta se abre mucho más que el módulo."], "SMA Isla Melchor · distancias [I]"),
                 (zf, "D", "FONDO MARINO", ["Bajo las jaulas cae alimento no comido y fecas; en sitios sin corriente el sedimento pierde oxígeno."], "CIPER / Terram 2024 · huella [I]")]
    ys_usadas = []
    for (z, letra, tit, lns, fu) in capas_txt:
        q = tr(np.array([0.0, 0.0, z]))
        y = q[1] if not ys_usadas else min(q[1], ys_usadas[-1] - 32)
        ys_usadas.append(y)
        A.leader(ax, (X0 + 45, y + 1.5), q, color=TINTA, lw=0.3)
        ax.add_patch(Rectangle((X0, y - 1.5), 6, 6, fc=TINTA, ec="none", zorder=12))
        ax.text(X0 + 3, y + 1.5, letra, fontsize=fs(2.2), color="white", weight="bold", ha="center", va="center", zorder=13)
        ax.text(X0 + 8, y + 1.5, tit, fontsize=fs(2.1), weight="bold", va="center", zorder=12)
        yy = LJ.bloque_texto(ax, X0, y - 3, 34, lns, h=1.55, zorder=12)
        ax.text(X0, yy - 0.5, fu, fontsize=fs(1.3), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top", zorder=12)

    # --- ciclo en mar (derecha arriba)
    RX = 470
    ax.text(RX, 556, "EL CICLO EN EL MAR", fontsize=fs(2.6), weight="bold", va="top")
    ax.plot([RX, X1 - 5], [505, 505], lw=0.8, color=TINTA)
    hitos = [(RX, "Siembra", "smolt de 70–300 g", "Terram 2010", 18),
             (RX + 95, "Engorda", "hasta 2 años; 6–16 °C; hasta 20 kg/m³", "FAO", 34),
             (RX + 190, "Cosecha", "desde 2 kg; ayuno de hasta 3 días antes", "FAO", 48),
             (X1 - 20, "Descanso", "al menos 6 semanas sin peces en el sitio", "FAO", 0)]
    for (x, tit, txt, fu, L) in hitos:
        ax.plot([x, x], [503, 508], lw=0.8, color=TINTA)
        if L:
            pez(ax, x + L * 0.1, 520, L, plateado=True)
        ax.text(x, 499, tit, fontsize=fs(2.0), weight="bold", va="top")
        LJ.bloque_texto(ax, x, 494, 28, [txt], h=1.55)
        ax.text(x, 484, fu, fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    ax.text(RX, 474, "Peso de cosecha en los 10 mejores centros de salar: 5,7 kg en promedio (Skretting vía Aquafeed, 2023).",
            fontsize=fs(1.6), color=GRIS, va="top")
    # jaula en corte simple con cifra de volumen
    jc, jv = A.geo("JA.01")
    A.iso_linea(ax, jc + A.persona(-18, -18, 0), jv, caja=(RX, 330, 120, 130), az=215, el=24, z=5)
    ax.text(RX + 125, 455, "UNA JAULA", fontsize=fs(2.2), weight="bold", va="top")
    LJ.bloque_texto(ax, RX + 125, 448, 52, ["30 × 30 m y 20 m de red: si fuera un prisma, ≈ 18.000 m³. Con la densidad máxima de 20 kg/m³ "
                                            "serían ≈ 360 t de peces en una sola jaula; el cono del fondo lo reduce [cálculo, I].",
                                            "Un módulo de 12 jaulas: del orden de 4.000 t [cálculo, I]."], h=1.7)

    # --- cifras
    cy = 318
    cifra(ax, RX, cy, "704.832 t", "cosecha neta de salmónidos en 2024", "RPL / Aquabench", w=40)
    cifra(ax, RX + 95, cy, "> 1.300", "centros de engorda en el mar", "CIPER / Terram, columna 2024", w=40)
    cifra(ax, RX + 190, cy, "310,6 / 286,4", "miles de t de salmón cosechadas en Los Lagos y Aysén (2024)", "Subpesca, Informe Sectorial 2025", w=40)

    # --- problemas e impactos
    imp = ["Escapes: ≈ 42.000 coho por una rotura de red en Calbuco (2025); se recapturó el 3 %.",
           "Lobos marinos: 26 lobos y 8.562 salmones muertos en interacciones reportadas.",
           "Temporales: en 2020 un viento dañó 16 de 18 jaulas del centro Caicura (Hualaihué).",
           "Fouling: algas, ascidias y bivalvos en la red; controlarlo cuesta 5–10 % del costo.",
           "Fondo: 403 de 1.302 informes ambientales (31 %) en áreas protegidas, anaeróbicos (2012–2023)."]
    yy = LJ.bloque_texto(ax, RX + 3, 268, 70, imp, h=1.85, zorder=12)
    ax.text(RX + 3, 273, "PROBLEMAS E IMPACTOS", fontsize=fs(2.0), weight="bold", color=ROJO, va="top", zorder=12)
    ax.text(RX + 3, yy - 1, "BioBioChile 2025 y 2020 · Subpesca FIPA · IFOP 2013 · CIPER / Terram 2024 (fuentes en el README)",
            fontsize=fs(1.3), color=GRIS, style="italic", va="top", zorder=12)
    ax.add_patch(Rectangle((RX, yy - 6), X1 - RX, 278 - (yy - 6), fc="white", ec=ROJO, lw=0.5, zorder=11))
    return fig

# ======================================================================= LÁMINA 05 · EMBARCACIONES
def wellboat_explotado():
    zc = 9.0 - 6.5
    sube = {"acomodación": 16, "puente": 16, "ventanas": 16, "mástil": 16, "caseta de vacío": 10, "grúa": 12, "escotilla": 7}
    out = []
    for (nom, t, V, F) in capturar_n(lambda: I.wellboat(0, 0)):
        dz = next((v for k, v in sube.items() if k in nom), 0)
        out.append((t, np.asarray(V, float) + np.array([0, 0, dz]), F))
    bod = capturar(lambda: [I.box(K, "bodega", a + 0.5, -6.5, -4.5, b - 0.5, 6.5, zc - 0.5, I.C_AGUA) for (a, b) in ((15, 34), (37, 56))])
    return out + subir(bod, -16), zc


def lamina05():
    fig, ax = A.hoja(5, "EMBARCACIONES", "Componente 5 · La flota que mueve peces, alimento, redes y personas",
                     resaltar=("EM.01", "EM.02", "EM.03", "EM.04"))
    titulo_lamina(ax, "EMBARCACIONES · LA FLOTA DEL CENTRO",
                  "Los centros están en canales sin camino: todo llega por mar. El wellboat lleva peces vivos (smolt al centro y salmón a la planta), "
                  "la barcaza lleva carga pesada y las lanchas y catamaranes hacen el trabajo diario. Medidas del Patagon XI y del Orca Yka; "
                  "puntal, bodegas y volúmenes interiores [I].")
    wb, zc = wellboat_explotado()
    wb += personas((20, 9.5, zc), (60, -9.5, zc))
    tr, s, _ = A.iso_linea(ax, wb, caja=(X0 + 20, 275, 390, 265), az=215, el=24, z=5, devolver=True)
    ax.text(X0, 556, "EM.01 · WELLBOAT EN DESPIECE", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(X0, 550, "79,8 × 17,2 m, calado 6,5 m (Patagon XI) · bodegas bajadas, cubierta y puente levantados", fontsize=fs(1.8), color=GRIS, va="top")
    guias_explosion(ax, tr, [(60, -6.5, zc + 2.5), (72, 6.5, zc + 2.5), (58, -6.5, zc + 2.5)], 16)
    guias_explosion(ax, tr, [(15.5, -6.5, -20.5), (55.5, 6.5, -20.5), (15.5, 6.5, -20.5)], 18)
    notas = [((66, 0, zc + 27), (X0 + 330, 520), "Puente y acomodación: 18 tripulantes; ≈ 12 nudos", "Baird Maritime"),
             ((7, -6.5, zc + 14), (X0, 500), "Caseta de vacío, filtros autolimpiantes y UV: trata el agua que entra y sale", "Baird Maritime"),
             ((40, 3.5, zc + 22), (X0 + 150, 525), "Grúa para mangueras y equipos", "Baird · ubicación [I]"),
             ((25, 0, -10), (X0, 330), "Dos bodegas: 3.000 m³ en total; hasta 400 t de salmón vivo", "Baird Maritime · forma [I]"),
             ((4, 0, -4.8), (X0 + 120, 292), "Propulsores transversales en proa y popa para atracar a la jaula", "Baird Maritime"),
             ((45, 0, zc + 7.9), (X0 + 300, 300), "Escotillas sobre las bodegas", "[I]")]
    for (p, (lx, ly), txt, fu) in notas:
        q = tr(np.array(p)); A.leader(ax, (lx + 1, ly - 1), q, color=ROJO, lw=0.4)
        LJ.bloque_texto(ax, lx + 2, ly + 1.5, 42, [txt], h=1.7, zorder=12)
        ax.text(lx + 2, ly - 7.5, fu, fontsize=fs(1.3), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top", zorder=12)

    # --- flota a escala común 1:1000
    RX = 520
    ax.text(RX, 556, "LA FLOTA A ESCALA COMÚN · 1:1000", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(RX, 550, "misma escala para comparar; persona de 1,75 m junto a cada una", fontsize=fs(1.8), color=GRIS, va="top")
    flota = [("EM.01", "Wellboat", "Peces vivos: smolt a la jaula y salmón a la planta.", "Baird Maritime"),
             ("EM.02", "Barcaza multipropósito", "70 × 16 m: alimento, redes, estructuras, ensilaje y combustible.", "MundoMarítimo"),
             ("PO.01", "Pontón (fijo en el centro)", "23,8 × 14 m: silos de alimento y habitabilidad.", "SMA · SEA"),
             ("EM.03", "Catamarán de servicio", "23,9 × 9 m: cubierta de trabajo de ≈ 55 m².", "Damen"),
             ("EM.04", "Lancha de servicio", "17 × 6 m: fondeo, redes y remolque.", "MundoMarítimo")]
    y = 520
    for (cod, nom, txt, fu) in flota:
        caras, _ = A.geo(cod)
        Pv = np.vstack([np.asarray(V, float) for (_, V, _) in caras])
        pers = A.persona(Pv[:, 0].min() - 3, Pv[:, 1].min() - 3, 0)
        tr2, _, (mn, mx) = iso_centrada(ax, caras + pers, (RX, y - 40, 110, 40), 1.0, az=215, el=26)
        ax.add_patch(Rectangle((RX + 115, y - 7.5), 13, 4.4, fc=TINTA, ec="none", zorder=7))
        ax.text(RX + 121.5, y - 5.3, cod, fontsize=fs(1.9), color="white", weight="bold", ha="center", va="center", zorder=8)
        ax.text(RX + 131, y - 5.3, nom, fontsize=fs(2.0), weight="bold", va="center")
        LJ.bloque_texto(ax, RX + 115, y - 11, 48, [txt], h=1.65)
        ax.text(RX + 115, y - 22, fu, fontsize=fs(1.3), color=GRIS, style="italic", va="top")
        y -= 47
    for i in range(5):
        ax.add_patch(Rectangle((RX + i * 10, 250), 10, 1.3, fc=TINTA if i % 2 == 0 else "white", ec=TINTA, lw=0.4))
    ax.text(RX, 253, "0", fontsize=fs(1.5), color=GRIS); ax.text(RX + 50, 253, "50 m", fontsize=fs(1.5), color=GRIS)

    # --- tabla comparativa de wellboats
    ax.plot([X0, X1], [240, 240], lw=0.4, color=TINTA)
    ax.text(X0, 236, "DOS WELLBOATS CHILENOS", fontsize=fs(2.4), weight="bold", va="top")
    filas = [("", "Patagon XI", "Orca Yka (Naviera Orca)"),
             ("Eslora × manga", "79,8 × 17,2 m", "79,27 × 15 m"),
             ("Capacidad", "3.000 m³ en 2 bodegas", "2.800 m³"),
             ("Peces vivos", "400 t", "400 t"),
             ("Tripulación", "18", "14"),
             ("Carga de peces", "vacío", "vacío y presión, sin bombas"),
             ("Tratamiento del agua", "filtros autolimpiantes y UV", "filtrado de piojos, UV y RSW"),
             ("Propulsión", "2 propulsores transversales Schottel", "motor Yanmar de 2.999 kW")]
    for i, (a, b, c2) in enumerate(filas):
        yy = 226 - i * 8.5
        w = "bold" if i == 0 else "normal"
        ax.text(X0, yy, a, fontsize=fs(1.9), weight="bold", va="top")
        ax.text(X0 + 55, yy, b, fontsize=fs(1.9), weight=w, va="top")
        ax.text(X0 + 150, yy, c2, fontsize=fs(1.9), weight=w, va="top")
        ax.plot([X0, X0 + 260], [yy - 5.5, yy - 5.5], lw=0.25, color=GRIS)
    ax.text(X0, 152, "Baird Maritime, reseñas de ambos buques · carga por vacío del Patagon XI [I]", fontsize=fs(1.35), color=ROJO, style="italic", va="top")

    # --- cifras e impactos
    cifra(ax, X0 + 290, 226, "400 t", "de salmón vivo por viaje en un wellboat grande", "Baird Maritime", w=40)
    cifra(ax, X0 + 290, 186, "3.000 m³", "de agua de mar en bodegas", "Baird Maritime", w=40)
    imp = ["Bioseguridad: el wellboat se mueve entre centros y plantas con peces vivos; por eso los nuevos filtran piojos y tratan el agua con UV.",
           "Todo depende del mar: sin caminos a los centros, un temporal detiene alimento, cosecha y personal.",
           "Las rutas de la flota cruzan canales que comparten pesca artesanal, turismo y áreas protegidas."]
    yy = LJ.bloque_texto(ax, 553, 226, 66, imp, h=1.9, zorder=12)
    ax.text(553, 231, "IMPACTOS Y RIESGOS", fontsize=fs(2.0), weight="bold", color=ROJO, va="top", zorder=12)
    ax.text(553, yy - 1, "1.er punto: Baird Maritime · 2.º y 3.º [I]", fontsize=fs(1.35), color=GRIS, style="italic", va="top", zorder=12)
    ax.add_patch(Rectangle((550, yy - 6), 205, 236 - (yy - 6), fc="white", ec=ROJO, lw=0.5, zorder=11))
    return fig

# ======================================================================= LÁMINA 06 · COSECHA Y PROCESO
ESTACIONES_PP = [  # (n, x, y, nombre)
    (1, 19, 50, "Recepción"), (2, 34, 62, "Lavado con hielo clorado"), (3, 42, 62, "Pesaje y corte de cabeza"),
    (4, 50, 62, "Eviscerado"), (5, 58, 62, "Clasificación y calibrado"), (6, 66, 62, "Enfriado con flow ice"),
    (7, 74, 45, "Fileteado y despinado"), (8, 62, 38, "Detección de metales y moldeo"), (9, 50, 38, "Empaque y sellado al vacío"),
    (10, 94, 45, "Glaseo y congelado (12 túneles)"), (11, 109, 50, "Cámaras −20 °C y 0 °C"), (12, 122, 50, "Despacho")]


def planta_explotada(dz=32.0):
    fijo = ("predio", "estacionamientos", "andén", "piscina", "pretratamiento")
    sube, base = [], []
    for (nom, t, V, F) in capturar_n(lambda: I.planta(0, 0)):
        V = np.asarray(V, float)
        if any(k in nom for k in fijo):
            base.append((t, V, F))
        else:
            sube.append((t, V + np.array([0, 0, dz]), F))
            mn, mx = V.min(axis=0), V.max(axis=0)
            if mx[2] > 1.0:
                P = np.array([(mn[0], mn[1], 0.02), (mx[0], mn[1], 0.02), (mx[0], mx[1], 0.02), (mn[0], mx[1], 0.02)])
                base.append(("corte", P, [(0, 1, 2, 3)]))
    def equipos():
        for (n, x, y, nom) in ESTACIONES_PP:
            if n in (10, 11, 12):
                continue
            I.box(K, "línea", x - 3, y - 1.2, 0.02, x + 3, y + 1.2, 1.0, I.C_SUP)
        for i in range(12):
            I.box(K, "túnel", 89, 25.5 + i * 3.4, 0.02, 99, 27.8 + i * 3.4, 2.5, I.C_GALP)
    base += capturar(equipos)
    return base, sube


def lamina06():
    fig, ax = A.hoja(6, "COSECHA Y PROCESO", "Componente 6 · La planta que convierte el pez en producto", resaltar=("PP.01", "EM.01"))
    titulo_lamina(ax, "COSECHA Y PROCESO · LA PLANTA POR DENTRO",
                  "El salmón llega vivo en wellboat o en bins y en un día sale como pieza entera, filete o porción, fresco o congelado. "
                  "Planta tipo Salmones Aysén (Puerto Montt), según su declaración de impacto ambiental: capacidades y pasos con fuente; "
                  "volúmenes y posición de cada línea [I].")
    DZ = 75.0
    base, sube = planta_explotada(DZ)
    gente = personas((30, 58, 0), (46, 58, 0), (70, 41, 0), (55, 34, 0))
    tr, s, _ = A.iso_linea(ax, base + sube + gente, caja=(X0, 250, 420, 290), az=215, el=32, z=5, devolver=True, piso_atras=True)
    guias_explosion(ax, tr, [(28, 25, 0), (88, 25, 0), (118, 25, 0), (10, 30, 0)], DZ)
    ax.text(X0, 556, "PP.01 · PLANTA DE PROCESO, VOLÚMENES LEVANTADOS", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(X0, 550, "predio de 14.000 m² · abajo la planta de piso con la línea de proceso", fontsize=fs(1.8), color=GRIS, va="top")
    pts = [tr(np.array([x, y, 1.2])) for (n, x, y, _) in ESTACIONES_PP]
    for i in range(len(pts) - 1):
        flecha(ax, pts[i], pts[i + 1], rad=0.15, color=ROJO, lw=0.7)
    for (n, x, y, nom), q in zip(ESTACIONES_PP, pts):
        numero(ax, q[0], q[1] + 4, n, ROJO)
    # lista de pasos
    LX0 = 520
    ax.text(LX0, 556, "LA LÍNEA, PASO A PASO", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(LX0, 550, "orden reconstruido de la lista de la DIA", fontsize=fs(1.8), color=GRIS, va="top")
    detalle = {1: "hasta 200 t/día de salar, coho y trucha", 2: "hielo con 0,2–2 ppm de cloro", 4: "vísceras por vacío a una tolva de 20 m³",
               6: "200 m³/día de flow ice a −1,4 / −3,5 °C", 7: "manual o automático; descamado, despielado",
               9: "al vacío; embolsado opcional", 10: "12 túneles", 11: "frigorífico y cámara de 0 °C",
               12: "congelado ≤ −18 °C en camión isotérmico; fresco ≤ 2 °C"}
    y = 540
    for (n, x, yy, nom) in ESTACIONES_PP:
        numero(ax, LX0 + 2.4, y - 2, n, ROJO)
        ax.text(LX0 + 7, y - 2, nom, fontsize=fs(1.95), weight="bold", va="center")
        if n in detalle:
            ax.text(LX0 + 7, y - 6.2, detalle[n], fontsize=fs(1.65), va="center", color=TINTA)
        y -= 11.5
    ax.text(LX0, y - 1, "SEA, DIA Planta Salmones Aysén · posiciones [I]", fontsize=fs(1.35), color=GRIS, style="italic", va="top")

    # --- productos: cortes sobre un salmón
    ax.plot([X0, X1], [240, 240], lw=0.4, color=TINTA)
    ax.text(X0, 236, "PRODUCTOS", fontsize=fs(2.4), weight="bold", va="top")
    px, py, L = X0 + 95, 175, 150
    pez(ax, px, py, L, plateado=True)
    for (fx, et) in ((-0.30, "corte de cabeza (HG)"), (0.36, "cola (HGT: tronco)")):
        x = px + fx * L
        ax.plot([x, x], [py - 18, py + 18], lw=0.6, color=ROJO, ls=(0, (3, 1.5)), zorder=13)
        ax.text(x, py + 20, et, fontsize=fs(1.7), color=ROJO, ha="center", va="bottom")
    ax.plot([px - 0.30 * L, px + 0.36 * L], [py, py], lw=0.5, color=ROJO, ls=(0, (3, 1.5)), zorder=13)
    ax.text(px + 0.03 * L, py - 3, "filete", fontsize=fs(1.7), color=ROJO, ha="center", va="top", zorder=13)
    for k in range(5):
        x = px - 0.2 * L + k * 0.1 * L
        ax.plot([x, x], [py + 2, py + 11], lw=0.4, color=ROJO, zorder=13)
    ax.text(px - 0.05 * L, py + 12, "porciones, lomos, steak", fontsize=fs(1.6), color=ROJO, ha="center", va="bottom", zorder=13)
    prods = ["Enteros: eviscerado con cabeza (HON), sin cabeza (HG) y tronco (HGT).",
             "Valor agregado: filete, rodajas o steak, harami, kirimi, porciones, lomos, bits & pieces y harasu.",
             "Subproductos: ovas, collares, cabezas, pulpa, corazón, hígado y aletas."]
    yy = LJ.bloque_texto(ax, X0, 140, 95, prods, h=1.8)
    ax.text(X0, yy - 1, "SEA, DIA Planta Salmones Aysén · cortes dibujados [I]", fontsize=fs(1.35), color=GRIS, style="italic", va="top")

    # --- cifras
    cifra(ax, X0 + 290, 226, "4.800 t", "de producto al mes", "DIA Salmones Aysén", w=34)
    cifra(ax, X0 + 290, 186, "749", "trabajadores en 3 turnos (296 · 193 · 260)", "DIA Salmones Aysén", w=34)
    cifra(ax, X0 + 375, 226, "14.400 t", "al año de sólidos orgánicos, retirados a diario como subproducto", "DIA Salmones Aysén", w=34)
    cifra(ax, X0 + 375, 186, "18,5 L/s", "de derechos de agua en dos pozos (3 y 15,5 L/s)", "DIA Salmones Aysén", w=34)
    imp = ["RILes: filtro rotatorio y dos piscinas de 90 m³; después al alcantarillado de la sanitaria local, por contrato.",
           "Lodos del pretratamiento en bins herméticos, a una planta de reducción autorizada.",
           "Agua: dos pozos profundos; el de 15,5 L/s estaba en regularización.",
           "Empleo: es la etapa con más gente; una sola planta llega a 749 personas."]
    yy = LJ.bloque_texto(ax, 553, 226, 66, imp, h=1.9, zorder=12)
    ax.text(553, 231, "IMPACTOS Y EFECTOS", fontsize=fs(2.0), weight="bold", color=ROJO, va="top", zorder=12)
    ax.text(553, yy - 1, "SEA, DIA Planta Salmones Aysén", fontsize=fs(1.35), color=GRIS, style="italic", va="top", zorder=12)
    ax.add_patch(Rectangle((550, yy - 6), 205, 236 - (yy - 6), fc="white", ec=ROJO, lw=0.5, zorder=11))
    return fig

# ======================================================================= LÁMINA 07 · LOGÍSTICA Y EXPORTACIÓN
RF_L, RF_B, RF_H = 12.19, 2.44, 2.90   # contenedor 40' high cube (medida ISO)


def reefer(dz_techo=0.0, dy_muro=0.0, carga=True, z0=0.0):
    t = 0.06
    I.box(K, "piso", 0, 0, z0, RF_L, RF_B, z0 + 0.15, I.C_SUP)
    I.box(K, "muro lateral", 0, -dy_muro, z0, RF_L, t - dy_muro, z0 + RF_H, I.C_SUP)
    I.box(K, "muro lateral", 0, RF_B - t, z0, RF_L, RF_B, z0 + RF_H, I.C_SUP)
    I.box(K, "techo", 0, 0, z0 + RF_H + dz_techo, RF_L, RF_B, z0 + RF_H + 0.08 + dz_techo, I.C_SUP)
    I.box(K, "equipo de frío", -0.35, 0.1, z0 + 0.2, 0.0, RF_B - 0.1, z0 + RF_H - 0.2, I.C_ACC)
    if carga:
        for i in range(10):
            for j in range(2):
                x, y = 0.3 + i * 1.18, 0.12 + j * 1.12
                I.box(K, "pallet", x, y, z0 + 0.15, x + 1.1, y + 1.0, z0 + 0.3, I.C_HORM)
                for k in range(5):
                    I.box(K, "cajas", x + 0.02, y + 0.02, z0 + 0.3 + k * 0.42, x + 1.08, y + 0.98, z0 + 0.3 + (k + 1) * 0.42 - 0.02, I.C_SUP)


def camion():
    I.box(K, "chasis", -1.0, 0.2, 0.9, RF_L + 4.0, RF_B - 0.2, 1.3, I.C_ACC)
    I.box(K, "cabina", RF_L + 0.8, 0.0, 1.3, RF_L + 4.0, RF_B, 3.9, I.C_SUP)
    for x in (0.5, 1.8, 3.1, RF_L + 1.5, RF_L + 3.3):
        for y in (-0.05, RF_B - 0.25):
            V = [(x + 0.5 * math.cos(2 * math.pi * i / 14), y, 0.5 + 0.5 * math.sin(2 * math.pi * i / 14)) for i in range(14)]
            V += [(vx, vy + 0.3, vz) for (vx, vy, vz) in V]
            F = [(i, (i + 1) % 14, 14 + (i + 1) % 14, 14 + i) for i in range(14)] + [tuple(range(13, -1, -1)), tuple(range(14, 28))]
            I.add(K, "rueda", V, F, I.C_ACC)
    reefer(carga=False, z0=1.3)


A.reg("LG.01", "Contenedor refrigerado", "40 pies high cube (12,19 × 2,44 × 2,90 m); congelado a ≤ −18 °C por mar.",
      "medida ISO · DIA · carga [I]", lambda: (capturar(lambda: reefer()), []))
A.CODIGOS.insert(A.CODIGOS.index("TR.01"), "LG.01")


def lamina07():
    fig, ax = A.hoja(7, "LOGÍSTICA Y EXPORTACIÓN", "Componente 7 · Cómo sale el salmón de Chile y adónde llega", resaltar=("LG.01", "PP.01"))
    titulo_lamina(ax, "LOGÍSTICA Y EXPORTACIÓN · DEL SUR AL MUNDO",
                  "Casi 8 de cada 10 kilos cosechados se exportan. El congelado viaja en contenedores refrigerados por mar; el fresco viaja en avión "
                  "y necesita llegar en días. Contenedor con medida ISO; carga en pallets y camión son un esquema [I].")
    # --- contenedor explotado
    pieza = capturar(lambda: reefer(dz_techo=3.5, dy_muro=3.2)) + personas((RF_L + 1.2, 0.8, 0))
    tr, s, _ = A.iso_linea(ax, pieza, caja=(X0 + 10, 330, 290, 200), az=215, el=28, z=5, devolver=True)
    guias_explosion(ax, tr, [(0, 0, RF_H), (RF_L, 0, RF_H), (RF_L, RF_B, RF_H)], 3.5)
    ax.text(X0, 556, "LG.01 · CONTENEDOR REFRIGERADO EN DESPIECE", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(X0, 550, "techo levantado y muro lateral corrido · 20 pallets de cajas [I]", fontsize=fs(1.8), color=GRIS, va="top")
    notas = [((-0.2, RF_B / 2, 2.0), (X0, 470), "Equipo de frío: mantiene ≤ −18 °C para congelado", "DIA Salmones Aysén"),
             ((6.0, 1.2, 2.4), (X0 + 210, 520), "Cajas en pallets; carga y cantidad dibujadas", "[I]"),
             ((RF_L, RF_B, RF_H + 3.5), (X0 + 250, 470), "12,19 × 2,44 × 2,90 m (40 pies high cube)", "medida ISO")]
    for (p, (lx, ly), txt, fu) in notas:
        q = tr(np.array(p)); A.leader(ax, (lx + 1, ly - 1), q, color=ROJO, lw=0.4)
        LJ.bloque_texto(ax, lx + 2, ly + 1.5, 36, [txt], h=1.7, zorder=12)
        ax.text(lx + 2, ly - 7.5, fu, fontsize=fs(1.3), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top", zorder=12)
    # camión
    cam = capturar(camion) + personas((RF_L + 5, -1.5, 0))
    A.iso_linea(ax, cam, caja=(X0 + 10, 262, 180, 62), az=215, el=24, z=5)
    ax.text(X0 + 195, 300, "Camión con contenedor refrigerado: de la planta al puerto o al aeropuerto [I]", fontsize=fs(1.8), va="top")
    # --- cadena
    RX = 430
    ax.text(RX, 556, "DOS CADENAS DE FRÍO", fontsize=fs(2.6), weight="bold", va="top")
    cad = [("CONGELADO", ["planta", "camión", "puerto", "buque", "mercado"], "≤ −18 °C, en contenedor refrigerado", "DIA · ruta [I]"),
           ("FRESCO", ["planta", "camión", "aeropuerto", "avión", "mercado"], "≤ 2 °C, con hielo; días, no semanas", "DIA · ruta [I]")]
    for k, (tit, pasos, txt, fu) in enumerate(cad):
        y = 530 - k * 42
        ax.text(RX, y, tit, fontsize=fs(2.1), weight="bold", va="top", color=AZUL if k == 0 else ROJO)
        for i, p in enumerate(pasos):
            x = RX + i * 62
            ax.add_patch(Rectangle((x, y - 16), 50, 8, fc="white", ec=TINTA, lw=0.5, zorder=6))
            ax.text(x + 25, y - 12, p, fontsize=fs(1.9), ha="center", va="center", zorder=7)
            if i < len(pasos) - 1:
                flecha(ax, (x + 50, y - 12), (x + 62, y - 12), rad=0, color=AZUL if k == 0 else ROJO, lw=0.7)
        ax.text(RX, y - 20, txt, fontsize=fs(1.8), va="top")
        ax.text(RX, y - 25, fu, fontsize=fs(1.3), color=ROJO, style="italic", va="top")
    casos = ["AquaChile despachó un avión de carga completo con salmón a Miami (SeafoodSource).",
             "Blumar exporta filete fresco en avión desde Concepción (Carriel Sur) a Brasil (MundoMarítimo).",
             "Maersk amplía su centro de almacenaje en frío de Puerto Montt (Maersk, 2024).",
             "Cuello de botella: el aeropuerto de Santiago invierte en pasajeros, no en carga; Puerto Natales y Punta Arenas no dan abasto (Salmonexpert vía CPI, 2025)."]
    ax.text(RX, 440, "CASOS", fontsize=fs(2.1), weight="bold", va="top")
    LJ.bloque_texto(ax, RX, 433, 78, casos, h=2.15, interlinea=1.6)

    # --- flujo de exportación 2024 por mercado
    ax.plot([X0, X1], [240, 240], lw=0.4, color=TINTA)
    ax.text(X0, 236, "ADÓNDE VA · EXPORTACIONES 2024 POR MERCADO (USD)", fontsize=fs(2.4), weight="bold", va="top")
    total = 6370.0
    merc = [("Estados Unidos", 2580, "235.934 t"), ("Japón", 1080, "157.444 t"), ("Latinoamérica", 915, "146.597 t"),
            ("Asia", 270, "41.536 t"), ("Rusia", 224, "32.684 t"), ("Otros", total - 2580 - 1080 - 915 - 270 - 224, "")]
    x0, y0, H = X0, 90, 120
    ax.add_patch(Rectangle((x0, y0), 14, H, fc=TINTA, ec="none"))
    ax.text(x0 + 7, y0 + H + 3, "Chile", fontsize=fs(2.0), weight="bold", ha="center", va="bottom")
    ax.text(x0 + 17, y0 + H / 2, "USD 6.370 M\n782.076 t", fontsize=fs(1.9), va="center")
    yi, yd = y0 + H, y0 + H + 5
    for (nom, v, t) in merc:
        h = H * v / total
        hd = h
        xs = np.linspace(0, 1, 30); xa, xb = x0 + 14, x0 + 260
        top = yi - (yi - yd) * (3 * xs ** 2 - 2 * xs ** 3)
        bot = (yi - h) - ((yi - h) - (yd - hd)) * (3 * xs ** 2 - 2 * xs ** 3)
        X = xa + (xb - xa) * xs
        ax.fill_between(X, bot, top, color=ROJO if nom == "Estados Unidos" else "#d9d6cf", lw=0, alpha=0.85 if nom == "Estados Unidos" else 1, zorder=3)
        ax.add_patch(Rectangle((xb, yd - hd), 6, hd, fc=TINTA, ec="none", zorder=4))
        ax.text(xb + 9, yd - hd / 2, f"{nom} · {v:,.0f}".replace(",", ".") + f" M ({v / total * 100:.0f} %)" + (f" · {t}" if t else ""), fontsize=fs(1.8), va="center", zorder=5)
        yi -= h; yd -= hd + 2.2
    ax.text(X0, 84, "Servicio Nacional de Aduanas vía SeafoodSource (2025); Latinoamérica y Asia son totales regionales; porcentajes y 'otros' calculados [cálculo].",
            fontsize=fs(1.35), color=GRIS, style="italic", va="top")
    # cifras e impactos
    cifra(ax, X0 + 370, 226, "78 %", "de la cosecha 2024 se exportó (65 % en 2012)", "Terram con datos de Aduanas", w=34)
    cifra(ax, X0 + 370, 186, "US$ 8,15", "por kilo, precio medio de exportación 2024", "Terram con datos de Aduanas", w=34)
    cifra(ax, X0 + 370, 146, "5,5 %", "de las exportaciones totales de Chile", "SeafoodSource, 2025", w=34)
    imp = ["Dependencia: Estados Unidos y Japón suman más de la mitad del valor.",
           "Carga aérea: el fresco depende de vuelos de carga desde aeropuertos con poca capacidad.",
           "Emisiones: el transporte aéreo se discute por su CO2 y por combustibles alternativos (LATAM Cargo, 2025).",
           "Rusia cayó 31 % en volumen en 2024: un mercado puede cerrarse de un año a otro."]
    yy = LJ.bloque_texto(ax, 553, 226, 66, imp, h=1.9, zorder=12)
    ax.text(553, 231, "RIESGOS E IMPACTOS", fontsize=fs(2.0), weight="bold", color=ROJO, va="top", zorder=12)
    ax.text(553, yy - 1, "SeafoodSource 2025 · CPI 2025 · cálculo propio", fontsize=fs(1.35), color=GRIS, style="italic", va="top", zorder=12)
    ax.add_patch(Rectangle((550, yy - 6), 205, 236 - (yy - 6), fc="white", ec=ROJO, lw=0.5, zorder=11))
    return fig

# ======================================================================= LÁMINA 08 · SERVICIOS Y MORTALIDAD
def ensilaje_masivo():
    """Plataforma de ensilaje masivo tipo Cholgo (DIA Glaciares Dos): 242 m², 4 contenedores de 94 m³, triturador 15 t/h; forma [I]."""
    L, B = 22.0, 11.0
    I.box(K, "plataforma flotante 242 m²", 0, 0, -1.2, L, B, 0.4, I.C_HORM)
    for i in range(4):
        I.cil(K, "contenedor de ensilaje 94 m³", 3.2 + i * 5.2, 7.8, 0.4, 4.9, 2.6, I.C_GALP, 20)
    I.box(K, "triturador inoxidable 15 t/h", 2, 1.2, 0.4, 5, 3.6, 2.6, I.C_SUP)
    I.box(K, "estrujador / drenador", 5.6, 1.6, 0.4, 7.6, 3.2, 1.6, I.C_SUP)
    for i in range(4):
        I.box(K, "IBC ácido fórmico 1.000 L", 10 + i * 1.4, 1.0, 0.55, 11.2 + i * 1.4, 2.0, 1.7, I.C_AGUA)
    I.box(K, "pretil de contención", 9.7, 0.7, 0.4, 15.9, 2.3, 0.55, I.C_HORM)
    I.box(K, "generador diésel", 17, 1.0, 0.4, 20.5, 3.4, 2.4, I.C_ACC)
    I.barra(K, "manguera del lift-up", (-6, 2.4, 0.6), (2, 2.4, 2.0), 0.15, I.C_ACC)


A.reg("MT.01", "Ensilaje masivo", "Plataforma de 242 m²: triturador de 15 t/h y 4 contenedores de 94 m³ con ácido fórmico.",
      "DIA Glaciares Dos (Cholgo) · forma [I]", lambda: (capturar(ensilaje_masivo), []))
A.CODIGOS.insert(A.CODIGOS.index("PO.02") + 1, "MT.01")


def lamina08():
    fig, ax = A.hoja(8, "SERVICIOS Y MORTALIDAD", "Componente 8 · Lo que mantiene el centro: mortalidad, redes, buzos y residuos",
                     resaltar=("PO.02", "MT.01", "TR.01"))
    titulo_lamina(ax, "SERVICIOS DE APOYO Y MORTALIDAD · LO QUE NO SE VE",
                  "Cada día se sacan los peces muertos, se muelen y se guardan en ácido hasta que un barco los lleva a una planta de harina. "
                  "Cada seis meses se cambian las redes y van a un taller en tierra. Datos de declaraciones ambientales de centros reales (SEA, SMA); "
                  "formas y posiciones [I].")
    # --- cadena de mortalidad: jaula + lift-up + plataforma
    jc, jv = A.geo("JA.01")
    pl = capturar(lambda: I.plataforma(24, -8))
    extra = capturar(lambda: (I.barra(K, "manguera", (0, 0, -19.5), (0, -6, -2.0), 0.18, I.C_ACC),
                              I.barra(K, "manguera", (0, -6, -2.0), (24.5, -8, 0.6), 0.18, I.C_ACC),
                              I.loft2(K, "cono de extracción", anillo(0, 0, -20.6, 0.4), anillo(0, 0, -19.4, 1.6), I.C_ACC),
                              I.box(K, "triturador 2.000 kg/h", 26.0, -10.8, 0.55, 27.6, -9.2, 1.8, I.C_SUP),
                              I.box(K, "IBC ácido fórmico", 26.0, -6.0, 0.55, 27.2, -5.0, 1.7, I.C_AGUA)))
    gente = personas((30.5, -10.8, 0.55), (13, -16.5, 0.3))
    tr, s, _ = A.iso_linea(ax, jc + pl + extra + gente, jv, caja=(X0, 275, 265, 255), az=215, el=26, z=5, devolver=True)
    ax.text(X0, 556, "DE LA JAULA AL ENSILAJE", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(X0, 550, "jaula de 30 × 30 m con extracción por cono (lift-up) y plataforma de mortalidad PO.02", fontsize=fs(1.8), color=GRIS, va="top")
    pasos = [((0, 0, -20), (X0, 330), "Cono de extracción en el fondo de la red: succiona los muertos sin romper la red (lift-up).", "DIA Glaciares Dos"),
             ((0, 0, -20), (X0, 300), "Alternativa: buzos recogen a diario, jaula por jaula, de las sanas a las enfermas.", "DIA Isla Italia"),
             ((26.8, -10, 1.8), (X0 + 285, 520), "Triturador de 2.000 kg/h: el día peak (1.943 kg) toma ≈ 58 min.", "DIA Isla Italia"),
             ((26.6, -5.5, 1.7), (X0 + 285, 470), "Ácido fórmico con bomba dosificadora hasta pH ≤ 4.", "DIA Isla Italia"),
             ((27, -8, 3.2), (X0 + 285, 420), "Estanque sellado de 30 m³: se retira al 60 % (18 m³), cada ≈ 9 días en el peak.", "DIA Isla Italia")]
    for k, (p, (lx, ly), txt, fu) in enumerate(pasos):
        q = tr(np.array(p)); A.leader(ax, (lx + 1, ly - 1), q, color=ROJO, lw=0.4)
        numero(ax, lx + 3, ly - 4, k + 1, ROJO)
        LJ.bloque_texto(ax, lx + 7, ly - 1.5, 30 if lx > X0 + 200 else 38, [txt], h=1.7, zorder=12)
        ax.text(lx + 7, ly - 13, fu, fontsize=fs(1.3), color=GRIS, style="italic", va="top", zorder=12)

    # --- ensilaje masivo
    RX = 450
    em = capturar(ensilaje_masivo) + personas((21, 9.5, 0.4), (8.5, 1.2, 0.4))
    tr2, _, _ = A.iso_linea(ax, em, caja=(RX + 10, 420, 200, 110), az=215, el=28, z=5, devolver=True)
    ax.text(RX, 556, "MT.01 · ENSILAJE MASIVO PARA MORTALIDAD", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(RX, 550, "para eventos de mortalidad masiva · Cholgo, Hualaihué", fontsize=fs(1.8), color=GRIS, va="top")
    notas = [((3.2, 7.8, 4.9), (RX + 215, 530), "4 contenedores de 94 m³: hasta 375 t"),
             ((3.5, 2.4, 2.6), (RX + 215, 505), "triturador de 15 t/h; trozos de menos de 1 cm"),
             ((12, 1.5, 1.7), (RX + 215, 480), "4 IBC de ácido fórmico al 3 %; pH 3–3,8"),
             ((-6, 2.4, 0.6), (RX + 215, 455), "llega por manguera desde el cono de la jaula")]
    for (p, (lx, ly), txt) in notas:
        q = tr2(np.array(p)); A.leader(ax, (lx - 1, ly - 1), q, color=ROJO, lw=0.4)
        ax.text(lx, ly, txt, fontsize=fs(1.75), va="center", zorder=12)
    ax.text(RX + 215, 440, "Retiro al 75–80 % del último silo, en barco, a una planta de harina y aceite.", fontsize=fs(1.75), va="center")
    ax.text(RX + 215, 434, "DIA Glaciares Dos, Sistema de Ensilaje Masivo (SEA) · forma [I]", fontsize=fs(1.3), color=GRIS, style="italic", va="top")

    # --- redes
    ax.text(RX, 405, "TR.01 · EL CICLO DE LAS REDES", fontsize=fs(2.6), weight="bold", va="top")
    tc, _ = A.geo("TR.01")
    A.iso_linea(ax, tc, caja=(RX, 280, 130, 105), az=215, el=28, z=5, piso_atras=True)
    red = ["Red pecera: se cambia cada 6 meses; lobera, cada año, según el fouling.",
           "Cambio con buzos desde barcazas equipadas.",
           "Con antifouling: al taller para lavar, reparar y reimpregnar.",
           "Sin antifouling: se lava en el mismo centro.",
           "Siempre en contenedores sellados; nunca se guardan en el centro."]
    yy = LJ.bloque_texto(ax, RX + 140, 395, 52, red, h=1.75)
    ax.text(RX + 140, yy - 1, "DIA Isla Italia (SEA)", fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    LJ.bloque_texto(ax, RX + 140, yy - 7, 52, ["Un taller (B & B Nets, Cisnes): 1.000 redes por temporada, 700.000 m² al mes, "
                                                 "≈ 4.000 bolsas de lodo en 2020."], h=1.75)
    ax.text(RX + 140, yy - 20, "SMA, fiscalización 2020", fontsize=fs(1.3), color=GRIS, style="italic", va="top")

    # --- cifras
    ax.plot([X0, X1], [240, 240], lw=0.4, color=TINTA)
    cy = 232
    cifra(ax, X0, cy, "≈ 10 %", "de la producción del ciclo se estima como mortalidad (490 t de 4.900 t)", "DIA Isla Italia, proyección", w=42)
    cifra(ax, X0 + 100, cy, "58 t", "de mortalidad en el mes peak proyectado", "DIA Isla Italia", w=40)
    cifra(ax, X0 + 190, cy, "199 t", "de mortalidad en un ciclo (2023–2024) del centro Sotomo", "SMA, fiscalización 2025", w=40)
    cifra(ax, X0 + 280, cy, "10", "personas como máximo en operación en un centro, alojadas en una embarcación", "DIA Isla Italia", w=40)
    cifra(ax, X0 + 370, cy, "375 t", "de capacidad de una plataforma de ensilaje masivo", "DIA Glaciares Dos", w=40)
    imp = ["Mortalidades masivas: Invermar perdió 283 t de salmones por bajas de oxígeno en Chiloé (titular de DF).",
           "Residuos peligrosos (envases de fármacos, químicos) van a bodegas y destinos autorizados.",
           "El lavado de redes con antifouling deja lodos con pintura; el taller los filtra y ensaca.",
           "Limpieza de playas al menos una vez al mes, con registro para Sernapesca y la Armada."]
    yy = LJ.bloque_texto(ax, X0 + 3, 162, 110, imp, h=1.9, zorder=12)
    ax.text(X0 + 3, 168, "IMPACTOS Y RESIDUOS", fontsize=fs(2.0), weight="bold", color=ROJO, va="top", zorder=12)
    ax.text(X0 + 3, yy - 1, "DF · DIA Isla Italia · SMA B & B Nets 2020", fontsize=fs(1.35), color=GRIS, style="italic", va="top", zorder=12)
    ax.add_patch(Rectangle((X0, yy - 6), 400, 173 - (yy - 6), fc="white", ec=ROJO, lw=0.5, zorder=11))
    return fig

# ======================================================================= LÁMINA 09 · REGULACIÓN Y TERRITORIO
def lamina09():
    fig, ax = A.hoja(9, "REGULACIÓN Y TERRITORIO", "Componente 9 · Quién decide dónde y cuánto se cultiva", resaltar=("MO.01",))
    titulo_lamina(ax, "REGULACIÓN Y TERRITORIO · LAS CAPAS QUE ORDENAN EL MAR",
                  "Un centro solo puede existir dentro de un área apropiada para la acuicultura (AAA), con una concesión otorgada, agrupado con sus vecinos "
                  "en un barrio (ACS) que descansa y siembra en conjunto, y a veces dentro o al lado de un área protegida. Fiordo y polígonos esquemáticos [I]; "
                  "reglas y cifras con fuente.")
    bajo, sobre, lados, agua, yc = A.terreno_fiordo()
    caras = [("lecho", P, [(0, 1, 2, 3)]) for P in bajo] + [("corte", P, [(0, 1, 2, 3)]) for P in lados] + [("costa", P, [(0, 1, 2, 3)]) for P in sobre]
    Lx, Ly = 1500.0, 900.0
    niveles = {"AAA": 330.0, "CON": 640.0, "PRO": 950.0}
    def plano(z):
        return ("plano", np.array([(0, 0, z), (Lx, 0, z), (Lx, Ly, z), (0, Ly, z)]), [(0, 1, 2, 3)])
    xs = np.linspace(0, Lx, 40)
    banda = lambda z, d: np.array([(x, yc(x) - d, z + 1) for x in xs] + [(x, yc(x) + d, z + 1) for x in xs[::-1]])
    capas = [plano(niveles["AAA"]), ("aaa", banda(niveles["AAA"], 230), [tuple(range(80))])]
    conc = [(180, -90), (420, 40), (640, -60), (880, 70), (1100, -40), (1320, 60)]
    capas.append(plano(niveles["CON"]))
    curvas = []
    for (x, dy) in conc:
        y = yc(x) + dy; z = niveles["CON"] + 1
        capas.append(("negro", np.array([(x - 85, y - 60, z), (x + 85, y - 60, z), (x + 85, y + 60, z), (x - 85, y + 60, z)]), [(0, 1, 2, 3)]))
    for grupo in ((0, 1, 2), (3, 4, 5)):
        xa, xb = conc[grupo[0]][0] - 200, conc[grupo[-1]][0] + 200
        z = niveles["CON"] + 2
        pts = [(x, yc(x) - 175, z) for x in np.linspace(xa, xb, 12)] + [(x, yc(x) + 175, z) for x in np.linspace(xb, xa, 12)]
        curvas.append(np.array(pts + [pts[0]]))
    capas.append(plano(niveles["PRO"]))
    zp = niveles["PRO"] + 1
    prot = [(760, 0, zp), (Lx, 0, zp), (Lx, Ly, zp), (980, Ly, zp), (860, 520, zp)]
    capas.append(("protegida", np.array(prot), [tuple(range(5))]))
    # proyección común: se calcula con todo y luego se dibuja capa por capa, de abajo hacia arriba
    todo = caras + capas
    r_, u_, d_ = A.camara(215, 30)
    Pall = np.vstack([np.asarray(V, float) for (_, V, _) in todo])
    q = np.c_[Pall @ r_, Pall @ u_]; mn, mx = q.min(axis=0), q.max(axis=0)
    cx0, cy0, cw, ch = (X0 + 45, 80, 330, 465)
    esc = min(cw / (mx[0] - mn[0]), ch / (mx[1] - mn[1]))
    org = np.array([cx0 + (cw - (mx[0] - mn[0]) * esc) / 2, cy0 + (ch - (mx[1] - mn[1]) * esc) / 2]) - mn * esc
    tr, s, _ = A.iso_linea(ax, caras, escala=esc, origen=org, az=215, el=30, z=5, devolver=True)
    zord = 6
    for nivel in ("AAA", "CON", "PRO"):
        zn = niveles[nivel]
        grupo = [cc for cc in capas if abs(np.asarray(cc[1], float)[:, 2].min() - zn) < 3]
        A.iso_linea(ax, grupo, [], escala=esc, origen=org, az=215, el=30, z=zord)
        for cv in curvas:
            if abs(cv[0, 2] - zn) < 3:
                qq = np.array([tr(p) for p in cv])
                ax.plot(qq[:, 0], qq[:, 1], lw=0.8, color=ROJO, ls=(0, (3, 1.5)), zorder=zord + 0.5)
        zord += 1
    for z in niveles.values():
        for (x, y) in ((0, 0), (Lx, 0), (0, Ly)):
            a = tr(np.array([x, y, 8.0 if (x, y) != (0, Ly) else 110.0])); b = tr(np.array([x, y, z]))
            ax.plot([a[0], b[0]], [a[1], b[1]], lw=0.3, color=TINTA, ls=(0, (2, 1.5)), zorder=4)
    rot = [(niveles["PRO"], "4", "ÁREA PROTEGIDA", ["Parques y reservas con su parte marina; en el PN Alberto de Agostini siguen otorgadas 19 concesiones."], "Terram 2026 · polígono [I]"),
           (niveles["CON"], "3", "CONCESIONES Y BARRIOS (ACS)", ["Cada concesión es un polígono de mar; las vecinas forman un barrio (línea roja) que descansa 3 meses a la vez, cada 2–3 años."], "Terram 2026 · CIPER 2026 · polígonos [I]"),
           (niveles["AAA"], "2", "ÁREA APROPIADA (AAA)", ["Solo dentro de ellas se puede pedir concesión; hoy están cerradas a solicitudes nuevas de salmón, salvo relocalizaciones."], "Terram 2026 · banda [I]"),
           (0.0, "1", "FIORDO", ["Canal de ≈ 500 m de ancho y 40 m de profundidad entre laderas."], "esquema [I]")]
    yprev = None
    for (z, n, tit, lns, fu) in rot:
        q = tr(np.array([0.0, Ly, z + (110 if z == 0 else 0)])); y = q[1] if yprev is None else min(q[1], yprev - 34)
        yprev = y
        A.leader(ax, (X0 + 42, y + 1.5), q, color=TINTA, lw=0.3)
        ax.add_patch(Rectangle((X0, y - 1.5), 6, 6, fc=TINTA, ec="none", zorder=12))
        ax.text(X0 + 3, y + 1.5, n, fontsize=fs(2.2), color="white", weight="bold", ha="center", va="center", zorder=13)
        ax.text(X0 + 8, y + 1.5, tit, fontsize=fs(2.0), weight="bold", va="center", zorder=12)
        yy = LJ.bloque_texto(ax, X0, y - 3, 30, lns, h=1.55, zorder=12)
        ax.text(X0, yy - 0.5, fu, fontsize=fs(1.3), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top", zorder=12)

    # --- vida de una concesión e instituciones
    RX = 470
    ax.text(RX, 556, "LA VIDA DE UNA CONCESIÓN Y QUIÉN DECIDE", fontsize=fs(2.6), weight="bold", va="top")
    etapas = [("Solicitud", "Sernapesca inicia; Subpesca revisa", "dentro de un AAA, con caracterización del sitio (CPS)"),
              ("Evaluación ambiental", "SEA", "casi siempre por DIA, sin participación ciudadana obligatoria; solo 7 EIA, todos en Aysén"),
              ("Otorgamiento", "Subsecretaría para las FF.AA.", "25 años si es posterior a abril de 2010; debe operar dentro de 1 año"),
              ("Operación", "Subpesca · Sernapesca · SMA · Directemar", "INFA anual del fondo; densidad semestral por barrio; descanso coordinado de 3 meses"),
              ("Renovación o caducidad", "Subpesca", "se renueva solo si menos de la mitad de sus INFA fueron negativas (anaeróbicas)")]
    y = 540
    for i, (tit, quien, txt) in enumerate(etapas):
        ax.add_patch(Rectangle((RX, y - 22), 280, 22, fc="white", ec=TINTA, lw=0.5, zorder=6))
        ax.add_patch(Rectangle((RX, y - 22), 4, 22, fc=ROJO if i == 3 else TINTA, ec="none", zorder=7))
        ax.text(RX + 7, y - 3, tit, fontsize=fs(2.0), weight="bold", va="top", zorder=8)
        ax.text(RX + 95, y - 3, quien, fontsize=fs(1.8), color=AZUL, va="top", zorder=8)
        LJ.bloque_texto(ax, RX + 7, y - 9.5, 120, [txt], h=1.7, zorder=8)
        if i < len(etapas) - 1:
            flecha(ax, (RX + 140, y - 22), (RX + 140, y - 27), rad=0, color=TINTA, lw=0.6)
        y -= 27
    ax.text(RX, y + 2, "Fundación Terram, Cartilla de régimen jurídico ambiental de la salmonicultura (ago. 2026)", fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    # concesiones por región (barras)
    ax.text(RX, 392, "CONCESIONES DE SALMÓNIDOS OTORGADAS (JUNIO 2026)", fontsize=fs(2.2), weight="bold", va="top")
    regs = [("Los Lagos", 488), ("Aysén", 689), ("Magallanes", 129)]
    for i, (r_, v) in enumerate(regs):
        yb = 375 - i * 13
        ax.add_patch(Rectangle((RX + 45, yb - 4), v * 0.3, 7, fc=TINTA if r_ != "Aysén" else ROJO, ec="none"))
        ax.text(RX, yb, r_, fontsize=fs(1.9), va="center")
        ax.text(RX + 48 + v * 0.3, yb, f"{v}", fontsize=fs(1.9), weight="bold", va="center")
    ax.text(RX, 334, "Terram con visor de Subpesca; el documento da 1.307 en total y las regiones suman 1.306.", fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    # ejemplo de barrio
    ax.text(RX, 320, "UN BARRIO REAL: ACS 49A", fontsize=fs(2.2), weight="bold", va="top")
    LJ.bloque_texto(ax, RX, 313, 120, ["8 centros de 3 empresas; descansos coordinados dic 2020–feb 2021 y dic 2023–feb 2024. Con bioseguridad "
                                        "evaluada 'baja', la densidad permitida es 4 kg/m³ para salar y 3 kg/m³ para trucha y coho: muy por debajo "
                                        "de los 20 kg/m³ técnicos. Siembra planificada: 3,88 millones de peces (+11 %)."], h=1.8)
    ax.text(RX, 286, "Subpesca, Informe Técnico D.Ac. N.º 121, 2024 · FAO", fontsize=fs(1.3), color=GRIS, style="italic", va="top")

    # --- controversias
    imp = ["Subdivisión de barrios en Magallanes (2026): 6 ACS pasaron a 16; afecta 55 centros, 39 dentro de la Reserva Nacional Kawésqar. "
           "Según la columna, acorta el tiempo entre descansos y permite más ciclos (opinión de Fundación Terram; Subpesca dice que fue técnico).",
           "Evaluación por DIA: sin participación ciudadana obligatoria ni evaluación de impactos acumulados, salvo casos ordenados por tribunales.",
           "Moratoria: terminó en abril de 2020; las tres regiones siguen cerradas a solicitudes nuevas por resolución, salvo relocalizaciones."]
    yy = LJ.bloque_texto(ax, RX + 3, 268, 82, imp, h=1.8, zorder=12)
    ax.text(RX + 3, 273, "CONTROVERSIAS", fontsize=fs(2.0), weight="bold", color=ROJO, va="top", zorder=12)
    ax.text(RX + 3, yy - 1, "CIPER / Terram, columna 2026 · Terram, cartilla 2026", fontsize=fs(1.3), color=GRIS, style="italic", va="top", zorder=12)
    ax.add_patch(Rectangle((RX, yy - 6), X1 - RX, 278 - (yy - 6), fc="white", ec=ROJO, lw=0.5, zorder=11))
    return fig

# ======================================================================= LÁMINA 10 · SISTEMAS DE PRODUCCIÓN
def imta_extras():
    cur = []
    for k, y in enumerate((-30.0, -38.0, 38.0, 46.0)):
        cur.append(np.array([(-30, y, 0.3), (60, y, 0.3)]))
        for x in np.arange(-28, 60, 6):
            cur.append(np.array([(x, y, 0.3), (x, y, -6.0 if k < 2 else -3.0)]))
    caras = capturar(lambda: [I.box(K, "boya", x - 0.6, y - 0.6, 0, x + 0.6, y + 0.6, 0.9, I.C_SUP)
                              for x in (-30, 60) for y in (-30.0, -38.0, 38.0, 46.0)])
    caras += capturar(lambda: [I.box(K, "cultivo de fondo", x, y, -24, x + 3, y + 3, -22.5, I.C_ACC) for x in (-10, 5, 20) for y in (-24, 18)])
    return caras, cur


def cerrado_mar():
    I.cil(K, "flotador", 0, 0, -0.3, 0.6, 21, I.C_SUP, 32)
    I.cil(K, "bolsa cerrada", 0, 0, -18, -0.3, 20, I.C_AGUA, 32)
    I.loft2(K, "cono de lodos", anillo(0, 0, -23, 1.2, 24), anillo(0, 0, -18, 20, 24), I.C_AGUA)
    I.barra(K, "toma de agua profunda", (22, 0, 0.3), (22, 0, -30), 0.5, I.C_ACC)
    I.box(K, "bomba", 21, -1.5, 0.3, 25, 1.5, 2.3, I.C_ACC)
    I.barra(K, "salida de lodos", (0, 0, -23), (-24, 0, 0.3), 0.4, I.C_ACC)
    I.box(K, "barcaza de lodos", -30, -4, -0.5, -22, 4, 1.5, I.C_GALP)


def offshore():
    R, H = 55.0, 67.0   # altura ≈ 220 pies (Bloomberg); radio [I]
    for i in range(8):
        a = 2 * math.pi * i / 8
        x, y = R * math.cos(a), R * math.sin(a)
        I.cil(K, "columna", x, y, -40, H - 40, 1.6, I.C_SUP, 12)
        a2 = 2 * math.pi * (i + 1) / 8
        for z in (-40, H - 40):
            I.barra(K, "anillo", (x, y, z), (R * math.cos(a2), R * math.sin(a2), z), 0.9, I.C_SUP)
        I.barra(K, "riostra", (x, y, H - 40), (0, 0, H - 40), 0.5, I.C_SUP)
    I.cil(K, "columna central", 0, 0, -40, H - 40, 4.0, I.C_SUP, 16)
    I.box(K, "módulo de servicio", -8, -8, H - 40, 8, 8, H - 34, I.C_GALP)


def ras_tierra():
    nave_ras()
    I.box(K, "sala de tratamiento", 31.5, 5, 0, 45, 45, 8, I.C_GALP)


SISTEMAS = [
    ("1", "JAULA ABIERTA EN RED", "OPERATIVO EN CHILE", ROJO,
     ["Agua: pasa libre por la red.", "Residuos: fecas y alimento caen al fondo.", "Piojos y escapes: intercambio libre con el entorno; roturas.",
      "Escala: el método de menor costo y el más común.", "En Chile: 1.307 concesiones otorgadas (2026)."],
     "Nofima · Terram 2026"),
    ("2", "IMTA (MULTITRÓFICA)", "PILOTO / NORMA NUEVA", "#c98a2b",
     ["Agua: abierta, pero con especies que la limpian.", "Residuos: algas toman N y P disueltos; choritos, erizos y pepinos, las partículas.",
      "Límite: un centro de ≈ 2.000 t necesita mucha alga para compensar.", "En Chile: desde 2026 se pueden sumar macroalgas a una concesión de salmón con trámite simple.",
      "Caso académico: pontón mitigador IMTA para Aysén (tesis del autor, USACH)."],
     "Chopin vía AQUA 2016 · SeafoodSource 2026"),
    ("3", "SEMICERRADO EN MAR", "PILOTO (NORUEGA)", "#c98a2b",
     ["Agua: se bombea desde lo profundo, lejos de los piojos de superficie.", "Residuos: se pueden recoger por el fondo; varía según el diseño.",
      "Piojos y escapes: una barrera física los reduce.", "Escala: sobre todo post-smolt; hay sistemas de tamaño cosecha.", "En Chile: no encontré proyectos con fuente."],
     "Nofima (CtrlAQUA 2015–23) · forma [I]"),
    ("4", "OFFSHORE EXPUESTO", "PILOTO (NORUEGA)", "#c98a2b",
     ["Ejemplo: Ocean Farm 1 (SalMar), semisumergible, ≈ 67 m de alto, 1,5 millones de salmones.", "Agua: mar abierto, con oleaje y corrientes fuertes.",
      "Piojos y escapes: lejos del salmón silvestre puede reducirlos.", "Desafío: viento, olas y distancia a la costa.",
      "En Chile: sin reglas específicas encontradas; se discute (2024)."],
     "Bloomberg 2018 · Nofima · Salmonexpert 2024 · radio [I]"),
    ("5", "RAS EN TIERRA, CICLO COMPLETO", "NO EN CHILE (A ESCALA)", GRIS,
     ["Agua: se trata y reusa hasta 99,9 %.", "Residuos: se pueden recuperar los nutrientes.", "Piojos y escapes: no hay piojos ni fugas al mar.",
      "Contra: inversión alta y sistemas complejos.", "En Chile: un ex gerente de Cermaq Chile no ve grandes ventajas hoy (2024)."],
     "Nofima · Salmonexpert 2024"),
    ("6", "HÍBRIDO: POST-SMOLT EN RAS + MAR", "OPERATIVO EN CHILE", ROJO,
     ["Idea: crecer más en tierra y acortar el tiempo en el mar.", "Los Arrayanes (Salmones Austral, Cochamó): US$ 35 millones; 2 meses de post-smolt.",
      "Agua: 99,5 % recirculada; estanques de 1.250 m³ con salinidad creciente.", "Dicen: menos antibióticos y menos exposición a SRS y floraciones de algas.",
      "Peces por ducto al wellboat, sin camiones."],
     "Fish Farming Expert 2023 · SeafoodSource"),
]


def lamina10():
    fig, ax = A.hoja(10, "SISTEMAS DE PRODUCCIÓN", "Comparación · cómo se puede criar un salmón y qué existe en Chile", resaltar=("JA.01", "PI.01"))
    titulo_lamina(ax, "SISTEMAS DE PRODUCCIÓN · SEIS FORMAS DE CRIAR UN SALMÓN",
                  "Del sistema actual (jaula abierta) a los que buscan cerrar el ciclo del agua y los residuos. Para cada uno: cómo maneja agua, residuos, "
                  "piojos y escapes, un caso real y su estado en Chile solo con fuente. Modelos esquemáticos a escala propia [I].")
    jc, jv = A.geo("JA.01")
    ic, icur = imta_extras()
    mods = [(jc + A.persona(-18, -18, 0), jv), (jc + ic, list(jv) + icur), (capturar(cerrado_mar), []), (capturar(offshore), []),
            (capturar(ras_tierra), []), (capturar(nave_ras) + subir(capturar(lambda: None), 0), [])]
    hib_j = [(t, np.asarray(V, float) + np.array([95, 10, 0]), F) for (t, V, F) in jc]
    mods[5] = (mods[5][0] + hib_j, [P + np.array([95, 10, 0]) for P in jv])
    W = (X1 - X0) / 3
    for k, ((n, tit, est, col, lns, fu), (caras, cur)) in enumerate(zip(SISTEMAS, mods)):
        cx = X0 + (k % 3) * W; top = 560 if k < 3 else 368
        ax.add_patch(Rectangle((cx + 1, top - 186), W - 6, 186, fc="white", ec=TINTA, lw=0.5, zorder=1))
        ax.add_patch(Rectangle((cx + 1, top - 8), 8, 8, fc=TINTA, ec="none", zorder=6))
        ax.text(cx + 5, top - 4, n, fontsize=fs(2.4), color="white", weight="bold", ha="center", va="center", zorder=7)
        ax.text(cx + 12, top - 4, tit, fontsize=fs(2.2), weight="bold", va="center", zorder=7)
        ax.add_patch(Rectangle((cx + W - 66, top - 7), 58, 6, fc=col, ec="none", zorder=6))
        ax.text(cx + W - 37, top - 4, est, fontsize=fs(1.6), color="white", weight="bold", ha="center", va="center", zorder=7)
        tr_, _, _ = A.iso_linea(ax, caras, cur, caja=(cx + 6, top - 124, W - 18, 112), az=215, el=26, z=5, devolver=True, piso_atras=(k >= 4))
        yy = LJ.bloque_texto(ax, cx + 5, top - 130, 48, lns, h=2.2, zorder=6, interlinea=1.45)
        ax.text(cx + 5, yy - 0.5, fu, fontsize=fs(1.3), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top", zorder=6)
    # flechas de flujo en algunos esquemas (agua y residuos)
    ax.text(X0, 176, "LECTURA RÁPIDA", fontsize=fs(2.4), weight="bold", va="top")
    filas = [("", "agua", "residuos", "piojos y escapes", "costo", "en Chile"),
             ("1 Jaula abierta", "abierta", "al fondo", "expuesta", "bajo", "operativo"),
             ("2 IMTA", "abierta", "parte absorbida", "expuesta", "bajo a medio [I]", "norma 2026; pilotos chicos"),
             ("3 Semicerrado", "bombeada", "se recogen", "barrera", "alto [I]", "sin proyectos encontrados"),
             ("4 Offshore", "abierta", "dispersa [I]", "lejos de costa", "alto [I]", "sin reglas encontradas"),
             ("5 RAS completo", "reusada 99,9 %", "se recuperan", "sin contacto", "muy alto", "no a escala"),
             ("6 Híbrido", "reusada + abierta", "menos tiempo en mar", "menos tiempo expuesto", "medio [I]", "operativo")]
    cols = [X0, X0 + 75, X0 + 145, X0 + 225, X0 + 305, X0 + 370]
    for i, f in enumerate(filas):
        y = 168 - i * 12
        for j, t in enumerate(f):
            ax.text(cols[j], y, t, fontsize=fs(1.85), weight="bold" if i == 0 or j == 0 else "normal",
                    color=ROJO if "[I]" in t else TINTA, va="top")
        ax.plot([X0, X0 + 455], [y - 6.5, y - 6.5], lw=0.25, color=GRIS)
    ax.text(X0, 80, "Síntesis de las fichas de arriba; las celdas con [I] son mi lectura, no un dato.", fontsize=fs(1.35), color=GRIS, style="italic", va="top")
    return fig

# ======================================================================= LÁMINA 11 · SÍNTESIS
def lamina11():
    fig, ax = A.hoja(11, "SÍNTESIS", "Síntesis · todos los componentes en un fiordo, ligados a sus láminas", resaltar=tuple(A.CODIGOS))
    titulo_lamina(ax, "SÍNTESIS · LA SALMONICULTURA EN UN FIORDO",
                  "Un fiordo genérico [I] con la piscicultura y la planta en la costa y el centro de cultivo al medio; en rojo, la ruta del wellboat. "
                  "Arriba, las piezas explotadas con su ficha y la lámina donde se desarrollan. Las medidas de cada pieza tienen fuente en su lámina.")
    Tr, lug = A.bloque(ax, (X0 + 125, 72, 450, 300))
    cx_m, cy_m, _ = lug["centro"]
    sitios = {"AD.01": lug["ras"], "PI.01": lug["ras"], "EM.01": lug["wellboat"], "MO.01": lug["centro"], "PO.01": lug["ponton"],
              "MT.01": (cx_m + 110, cy_m - 20, 0), "PP.01": lug["planta"]}
    fichas = [("AD.01", ["ovas en gabinetes de 8 bandejas", "603 M ovas (2024)"], "lámina 01"),
              ("PI.01", ["smolt en RAS, 99,5 % recirculado", "272,9 M smolts sembrados"], "lámina 02"),
              ("EM.01", ["peces vivos: 400 t por viaje", "3.000 m³ en 2 bodegas"], "lámina 05"),
              ("MO.01", ["2 × 6 jaulas de 30 × 30 m", "hasta 2 años en el mar"], "lámina 04"),
              ("PO.01", ["4 silos, 240 t de alimento", "tubos a cada jaula"], "lámina 03"),
              ("MT.01", ["mortalidad molida en ácido", "hasta 375 t"], "lámina 08"),
              ("PP.01", ["200 t/día de pescado", "749 trabajadores"], "lámina 06")]
    W = (X1 - X0) / 7
    for k, (cod, lns, lam) in enumerate(fichas):
        bx = X0 + k * W
        caras, curvas = A.geo(cod)
        A.iso_linea(ax, caras, curvas, caja=(bx + 2, 470, W - 6, 72), z=6, piso_atras=True)
        alto = A.ficha(ax, bx + 1, 466, W - 5, cod, lns, lam)
        p = Tr(np.array(sitios[cod], float))[0]
        A.leader(ax, (bx + W / 2, 466 - alto), p)
    # columna izquierda: el ciclo y cifras
    ax.text(X0, 405, "EL CICLO, LÁMINA POR LÁMINA", fontsize=fs(2.3), weight="bold", va="top")
    ciclo = ["01 Ovas y alevines", "02 Agua dulce y RAS", "03 Alimento", "04 Engorda en mar", "05 Embarcaciones", "06 Cosecha y proceso",
             "07 Logística y exportación", "08 Servicios y mortalidad", "09 Regulación y territorio", "10 Sistemas de producción"]
    for i, t in enumerate(ciclo):
        y = 396 - i * 7.2
        ax.text(X0, y, t[:2], fontsize=fs(2.0), weight="bold", color=ROJO, va="top")
        ax.text(X0 + 8, y, t[3:], fontsize=fs(2.0), va="top")
    cifras = [("704.832 t", "cosecha 2024", "RPL / Aquabench"), ("USD 6.370 M", "exportado en 2024", "Aduanas vía SeafoodSource"),
              ("1.307", "concesiones otorgadas (2026)", "Terram con Subpesca")]
    for i, (v, t, fu) in enumerate(cifras):
        y = 315 - i * 27
        ax.text(X0, y, v, fontsize=fs(4.2), weight="bold", va="top")
        ax.text(X0, y - 8.5, t, fontsize=fs(1.8), va="top")
        ax.text(X0, y - 12.5, fu, fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    A.mapa(ax, (X0, 82, 44, 150))
    LJ.bloque_texto(ax, X0 + 47, 230, 26, ["Cosecha acuícola 2024: Los Lagos 65,6 %, Aysén 26,3 %, Magallanes 7,5 % (incluye choritos)."], h=1.65)
    ax.text(X0 + 47, 205, "Subpesca, Informe Sectorial 2025", fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    # columna derecha: fuera del fiordo
    RX = X1 - 95
    ax.text(RX, 405, "FUERA DEL FIORDO", fontsize=fs(2.3), weight="bold", va="top")
    for k, (cod, txt, lam, sitio) in enumerate((("AL.01", "El alimento llega desde plantas en Osorno, Pargua y Castro, en barcaza.", "lámina 03", lug["ponton"]),
                                                ("LG.01", "El producto sale de la planta en contenedor refrigerado o en avión.", "lámina 07", lug["planta"]))):
        y = 395 - k * 85
        caras, _ = A.geo(cod)
        A.iso_linea(ax, caras, caja=(RX, y - 45, 92, 42), z=6, piso_atras=True)
        ax.add_patch(Rectangle((RX, y - 52), 16, 5, fc=TINTA, ec="none", zorder=7))
        ax.text(RX + 8, y - 49.5, cod, fontsize=fs(1.9), color="white", weight="bold", ha="center", va="center", zorder=8)
        ax.text(RX + 18, y - 49.5, A.CAT[cod]["nombre"], fontsize=fs(1.9), weight="bold", va="center")
        LJ.bloque_texto(ax, RX, y - 55, 36, [txt], h=1.6)
        ax.text(RX, y - 68, lam, fontsize=fs(1.4), color=ROJO, va="top")
        p = Tr(np.array(sitio, float))[0]
        ax.plot([RX - 2, p[0]], [y - 30, p[1]], lw=0.5, color=TINTA, ls=(0, (2, 2)), zorder=9)
    ax.text(X0 + 125, 70, "Bloque sin escala exacta; las piezas de arriba no comparten escala entre sí (ver catálogo).", fontsize=fs(1.5), color=GRIS, va="top")
    return fig


# ======================================================================= LÁMINA 12 · CATÁLOGO (todos los códigos)
def lamina12():
    fig, ax = A.hoja(12, "CATÁLOGO DE PIEZAS", "Todas las piezas modeladas, a escala común 1:750 en la axonometría, con su código")
    ax.text(X0, 582, "CATÁLOGO DE PIEZAS · ESC. 1:750 (en la axonometría)", fontsize=fs(4.0), weight="bold", va="top")
    ax.text(X0, 574, "Mismas proporciones entre piezas para comparar tamaños; persona de 1,75 m junto a cada una.", fontsize=fs(2.0), color=GRIS, va="top")
    esc = 1000 / 750
    r_, u_, _ = A.camara(215, 30)
    items = []
    for cod in A.CODIGOS:
        caras, curvas = A.geo(cod)
        P = np.vstack([np.asarray(V, float) for (_, V, _) in caras])
        pers = A.persona(P[:, 0].min() - 2.5, P[:, 1].min() - 2.5, 0)
        Q = np.vstack([P] + [np.asarray(c_, float) for c_ in curvas]) if curvas else P
        q = np.c_[Q @ r_, Q @ u_] * esc
        items.append((cod, caras + pers, curvas, q.min(axis=0), q.max(axis=0)))
    items.sort(key=lambda t: -(t[4][1] - t[3][1]))
    x, y, fila_h, gap = X0, 565, 0, 10
    for (cod, caras, curvas, mn, mx) in items:
        w, h = mx[0] - mn[0], mx[1] - mn[1]
        if x + w > X1:
            x = X0; y -= fila_h + gap + 8; fila_h = 0
        org = np.array([x, y - h]) - mn
        A.iso_linea(ax, caras, curvas, escala=esc, origen=org, z=5, piso_atras=True)
        ax.add_patch(Rectangle((x, y - h - 7), 13, 4.4, fc=TINTA, ec="none", zorder=7))
        ax.text(x + 6.5, y - h - 4.8, cod, fontsize=fs(1.9), color="white", weight="bold", ha="center", va="center", zorder=8)
        ax.text(x + 15, y - h - 4.8, A.CAT[cod]["nombre"], fontsize=fs(1.6), va="center", zorder=8)
        x += max(w, 60) + gap; fila_h = max(fila_h, h)
    x0, y0 = X0, 72
    for i in range(5):
        ax.add_patch(Rectangle((x0 + i * 20 * esc, y0), 20 * esc, 1.5, fc=TINTA if i % 2 == 0 else "white", ec=TINTA, lw=0.4))
    ax.text(x0, y0 + 3, "0", fontsize=fs(1.6), color=GRIS); ax.text(x0 + 100 * esc, y0 + 3, "100 m (en dirección de los ejes)", fontsize=fs(1.6), color=GRIS)
    return fig

# ======================================================================= LÁMINA 13 · RAS Y SISTEMAS EN TIERRA
def estanque(cx, cy, r, h):
    I.cil(K, "estanque", cx, cy, 0, h, r, I.C_SUP, 28)
    I.cil(K, "agua", cx, cy, h, h + 0.02, r * 0.96, I.C_AGUA, 28)


def nave(x0, y0, L, B, hm=3.0):
    I.box(K, "losa", x0, y0, -0.2, x0 + L, y0 + B, 0, I.C_HORM)
    for (a0, b0, a1, b1) in ((0, 0, L, 0.3), (0, B - 0.3, L, B), (0, 0, 0.3, B), (L - 0.3, 0, L, B)):
        I.box(K, "muro cortado", x0 + a0, y0 + b0, 0, x0 + a1, y0 + b1, hm, I.C_GALP)


MODULOS_TIERRA = [  # (nombre, x0, ancho, radio, n_x, n_y, alto)
    ("Smolt", 0, 30, 3.5, 3, 2, 2.5), ("Post-smolt", 36, 36, 6.0, 2, 2, 3.5), ("Engorda", 78, 70, 10.0, 3, 2, 5.0),
    ("Purga", 154, 24, 4.0, 2, 2, 3.0)]


def planta_tierra():
    """Granja de ciclo completo en tierra, genérica [I]: módulos en serie, sala de tratamiento y lodos."""
    B = 48.0
    for (nom, x0, L, r, nx, ny, h) in MODULOS_TIERRA:
        nave(x0, 0, L, B, 3.0)
        for i in range(nx):
            for j in range(ny):
                estanque(x0 + L * (i + 0.5) / nx, B * (j + 0.5) / ny, r, h)
    I.box(K, "sala de tratamiento de agua", 0, B + 6, 0, 178, B + 22, 7.0, I.C_GALP)
    for i in range(10):
        I.box(K, "módulo de tratamiento", 6 + i * 17, B + 23, 0, 14 + i * 17, B + 29, 4.0, I.C_ACC)
    for i in range(2):
        I.cil(K, "silo de lodos", 186 + i * 9, B + 14, 0, 9, 3.5, I.C_GALP, 18)
    I.box(K, "sala de cosecha", 184, 6, 0, 204, 40, 8.0, I.C_SUP)
    I.box(K, "toma de agua", -14, 20, 0, -6, 28, 3.0, I.C_ACC)


def lamina13():
    fig, ax = A.hoja(13, "RAS Y SISTEMAS EN TIERRA", "Sistemas · cuánta agua se recircula y cómo sería una granja completa en tierra", resaltar=("PI.01", "AD.01"))
    titulo_lamina(ax, "RAS Y SISTEMAS EN TIERRA · CUATRO GRADOS DE RECIRCULACIÓN",
                  "En tierra el salmón puede criarse con agua que pasa una vez, que se reusa en parte, que se recircula casi entera (RAS) o con un "
                  "híbrido que bombea agua de mar y reusa una parte (HFTS). Abajo, una granja de ciclo completo en tierra: esquema [I] con cifras de fuente.")
    # --- cuatro esquemas de agua
    W = (X1 - X0) / 4
    sist = [("FLUJO ABIERTO", "el agua entra del río, pasa una vez y vuelve al río", "≈ 30 m³", "por kg de pez (truchas en Dinamarca)", "Eurofish 2017", 0),
            ("REÚSO PARCIAL", "parte del agua vuelve a los estanques tras filtrarse", "≈ 3 m³", "por kg (granjas exteriores rehechas)", "Eurofish 2017", 1),
            ("RAS INTENSIVO", "el agua se trata y vuelve; solo se repone lo que se pierde", "≈ 0,2 m³", "por kg (edificio cerrado); reúso hasta 99,9 %", "Eurofish 2017 · Nofima", 2),
            ("FLUJO HÍBRIDO (HFTS)", "bombea agua de mar de 8–14 °C y reusa una parte", "sin cifra", "de agua por kg en las fuentes leídas", "The Fish Site (Rabobank)", 3)]
    for k, (tit, txt, val, sub, fu, n) in enumerate(sist):
        bx = X0 + k * W
        ax.add_patch(Rectangle((bx + 1, 395), W - 6, 160, fc="white", ec=TINTA, lw=0.5, zorder=1))
        ax.text(bx + 5, 551, tit, fontsize=fs(2.2), weight="bold", va="top")
        # diagrama: fuente → estanque → salida, con lazo según el caso
        y0 = 505
        ax.add_patch(Rectangle((bx + 55, y0 - 12), 46, 24, fc=(0.86, 0.91, 0.93), ec=TINTA, lw=0.5, zorder=4))
        ax.text(bx + 78, y0, "estanques", fontsize=fs(1.7), ha="center", va="center", zorder=5)
        grosor = (3.2, 2.0, 0.7, 2.6)[n]
        flecha(ax, (bx + 10, y0), (bx + 55, y0), rad=0, color=AZUL, lw=grosor)
        flecha(ax, (bx + 101, y0), (bx + 150, y0), rad=0, color=AZUL, lw=grosor)
        ax.text(bx + 8, y0 + 5, "mar" if n == 3 else "río o pozo", fontsize=fs(1.6), color=AZUL)
        ax.text(bx + 120, y0 + 5, "descarga", fontsize=fs(1.6), color=AZUL)
        if n in (1, 2, 3):
            ax.add_patch(Rectangle((bx + 62, y0 - 40), 32, 12, fc="white", ec=TINTA, lw=0.5, zorder=4))
            ax.text(bx + 78, y0 - 34, "tratamiento", fontsize=fs(1.6), ha="center", va="center", zorder=5)
            flecha(ax, (bx + 98, y0 - 12), (bx + 94, y0 - 32), rad=-0.5, color=AZUL, lw=(1.4, 2.8, 1.6)[n - 1])
            flecha(ax, (bx + 62, y0 - 32), (bx + 58, y0 - 12), rad=-0.5, color=AZUL, lw=(1.4, 2.8, 1.6)[n - 1])
        ax.text(bx + 5, 455, val, fontsize=fs(5.0), weight="bold", va="top")
        ax.text(bx + 5, 446, "de agua nueva " + sub if val != "sin cifra" else sub, fontsize=fs(1.75), va="top")
        LJ.bloque_texto(ax, bx + 5, 436, 50, [txt], h=1.8)
        ax.text(bx + 5, 402, fu, fontsize=fs(1.35), color=GRIS, style="italic", va="top")
    ax.text(X0, 392, "El grosor de las flechas azules indica, sin escala, cuánta agua nueva entra [I].", fontsize=fs(1.5), color=GRIS, va="top")
    # --- granja de ciclo completo
    ax.text(X0, 380, "UNA GRANJA DE CICLO COMPLETO EN TIERRA (ESQUEMA)", fontsize=fs(2.6), weight="bold", va="top")
    pt = capturar(planta_tierra) + personas((70, -3, 0), (150, -3, 0))
    tr, s, _ = A.iso_linea(ax, pt, caja=(X0, 120, 470, 250), az=215, el=30, z=5, devolver=True, piso_atras=True)
    for k, (nom, x0, L, r, nx, ny, h) in enumerate(MODULOS_TIERRA):
        q = tr(np.array([x0 + L / 2, -2, 0.0]))
        numero(ax, q[0], q[1] - 6, k + 1, ROJO)
        ax.text(q[0] + 4, q[1] - 6, nom, fontsize=fs(1.9), weight="bold", va="center")
    pts = [tr(np.array([x0 + L / 2, 24, 6.0])) for (_, x0, L, *_r) in MODULOS_TIERRA] + [tr(np.array([194, 23, 8.0]))]
    for i in range(len(pts) - 1):
        flecha(ax, pts[i], pts[i + 1], rad=-0.35, color=ROJO, lw=0.8)
    q = tr(np.array([194, 23, 8.0])); ax.text(q[0] + 3, q[1] + 3, "cosecha", fontsize=fs(1.8), color=ROJO)
    q = tr(np.array([90, 71, 7.0])); A.leader(ax, (q[0] + 40, q[1] + 22), q, color=TINTA, lw=0.35)
    ax.text(q[0] + 41, q[1] + 22, "sala de tratamiento: filtros, biofiltros, CO2, oxígeno, UV", fontsize=fs(1.75), va="center", zorder=12, bbox=dict(fc="white", ec="none", pad=0.6))
    q = tr(np.array([190, 62, 9.0])); A.leader(ax, (q[0] + 25, q[1] + 10), q, color=TINTA, lw=0.35)
    ax.text(q[0] + 26, q[1] + 10, "silos de lodos (fecas y alimento)", fontsize=fs(1.75), va="center", zorder=12, bbox=dict(fc="white", ec="none", pad=0.6))
    ax.text(X0, 116, "Cuatro módulos en serie; estanques cada vez más grandes. Tamaños y disposición [I]; equipos de tratamiento como en la lámina 02.",
            fontsize=fs(1.6), color=GRIS, va="top")
    # --- columna derecha: cifras y estado
    RX = 575
    cifra(ax, RX, 375, "99,9 %", "del agua puede reusarse en un RAS de tierra", "Nofima", w=40)
    cifra(ax, RX, 330, "150.000 t", "de salmón en flujo híbrido proyectadas al 2030, frente a 3 Mt de salmón de cultivo", "Rabobank vía The Fish Site", w=40)
    cifra(ax, RX, 282, "> 20", "proyectos de flujo híbrido conocidos; Chile citado como posible, sin confirmar", "Rabobank vía The Fish Site", w=40)
    cifra(ax, RX + 92, 375, "680 t", "cosechadas en un trimestre por Salmon Evolution (Noruega)", "The Fish Site", w=38)
    imp = ["RAS: alto costo y producción inestable, sobre todo por fallas del biofiltro; se ve como estándar para juveniles.",
           "Flujo híbrido: bombear agua de mar es uno de sus mayores costos; a cambio, menos tratamientos y buena conversión.",
           "Todo en tierra: sin piojos ni escapes al mar, pero con lodos que tratar y mucha energía."]
    yy = LJ.bloque_texto(ax, RX + 3, 232, 46, imp, h=1.85, zorder=12)
    ax.text(RX + 3, 237, "PROS Y CONTRAS", fontsize=fs(2.0), weight="bold", color=ROJO, va="top", zorder=12)
    ax.text(RX + 3, yy - 1, "The Fish Site (Rabobank) · Nofima · último punto [I]", fontsize=fs(1.3), color=GRIS, style="italic", va="top", zorder=12)
    ax.add_patch(Rectangle((RX, yy - 6), X1 - RX, 242 - (yy - 6), fc="white", ec=ROJO, lw=0.5, zorder=11))
    ax.text(X0, 90, "EN CHILE: el RAS se usa para smolt y post-smolt (lámina 02); no se encontró engorda completa en tierra a escala (lámina 10).",
            fontsize=fs(1.9), weight="bold", va="top")
    return fig

# ======================================================================= LÁMINA 14 · SEMICERRADO EN MAR
def canal_preline(dz_cubierta=0.0):
    """Canal flotante de 50 m con sección elíptica, 2.000 m³, toma a 30 m (Preline, The Fish Site 2022); semiejes y equipos [I]."""
    a, b, n, L = 4.0, 3.2, 28, 50.0
    sec = lambda x: [(x, a * math.cos(2 * math.pi * i / n), -1.4 + b * math.sin(2 * math.pi * i / n)) for i in range(n)]
    I.loft2(K, "canal de sección elíptica", sec(0.0), sec(L), I.C_SUP)
    I.box(K, "cubierta y pasillo", -1, -4.6, 1.9 + dz_cubierta, L + 1, 4.6, 2.2 + dz_cubierta, I.C_HORM)
    for x in (8, 20, 32, 44):
        I.box(K, "escotilla", x - 1.5, -1.5, 2.2 + dz_cubierta, x + 1.5, 1.5, 2.5 + dz_cubierta, I.C_ACC)
    I.box(K, "sala de bombas", -7, -3, -0.5, -1, 3, 3.5, I.C_GALP)
    I.barra(K, "toma de agua a 30 m", (-4, 0, -0.5), (-4, 0, -30), 0.6, I.C_ACC)
    I.cil(K, "rejilla de toma", -4, 0, -31, -30, 1.4, I.C_ACC, 14)
    I.loft2(K, "colector de lodos", anillo(L + 3, 0, -6, 0.4, 16), anillo(L + 3, 0, -1.5, 2.2, 16), I.C_GALP)
    I.barra(K, "salida de agua", (L, 0, -1.4), (L + 3, 0, -1.6), 0.5, I.C_ACC)


def bolsa_flexible():
    I.cil(K, "anillo flotante", 0, 0, -0.3, 0.6, 20, I.C_SUP, 32)
    I.loft2(K, "bolsa impermeable", anillo(0, 0, -16, 6, 28), anillo(0, 0, -0.3, 19.5, 28), I.C_AGUA)
    I.barra(K, "toma profunda", (21, 0, 0.6), (21, 0, -25), 0.4, I.C_ACC)
    I.box(K, "bomba", 20, -1.5, 0.6, 24, 1.5, 2.4, I.C_ACC)


def tanque_rigido():
    I.cil(K, "tanque rígido flotante", 0, 0, -18, 2.0, 15, I.C_SUP, 28)
    I.cil(K, "techo", 0, 0, 2.0, 2.4, 15.5, I.C_TECHO, 28)
    I.box(K, "sala técnica", 9, -3, 2.4, 15, 3, 5.4, I.C_GALP)
    I.barra(K, "toma profunda", (16, 0, 0), (16, 0, -30), 0.4, I.C_ACC)


def lamina14():
    fig, ax = A.hoja(14, "SEMICERRADO EN MAR", "Sistemas · peces en el mar, pero separados del agua de superficie por una barrera", resaltar=("JA.01",))
    titulo_lamina(ax, "SEMICERRADO EN MAR · UNA BARRERA ENTRE EL PEZ Y EL FIORDO",
                  "El pez sigue en el mar, pero dentro de una bolsa, un tanque o un canal impermeable. El agua se bombea desde lo profundo, "
                  "bajo la franja donde viven los piojos, y los lodos se pueden juntar. Hoy se usa sobre todo para post-smolt y está en piloto. "
                  "Formas y equipos [I]; medidas y resultados con fuente.")
    # --- canal tipo Preline en despiece
    DZ = 7.0
    cp = capturar(lambda: canal_preline(DZ)) + personas((10, -4.2, 2.2 + DZ), (30, 3.5, 2.2 + DZ))
    tr, s, _ = A.iso_linea(ax, cp, caja=(X0 + 10, 255, 360, 285), az=215, el=24, z=5, devolver=True)
    guias_explosion(ax, tr, [(-1, -4.6, 1.9), (51, -4.6, 1.9), (51, 4.6, 1.9)], DZ)
    ax.text(X0, 556, "CANAL FLOTANTE CERRADO (TIPO PRELINE) · CUBIERTA LEVANTADA", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(X0, 550, "50 m de largo · sección elíptica · 2.000 m³ de cultivo", fontsize=fs(1.8), color=GRIS, va="top")
    notas = [((-4, 0, -30), (X0, 300), "Toma de agua a 30 m de profundidad, «bajo el cinturón de piojos».", "The Fish Site 2022"),
             ((25, -4, -1.4), (X0 + 190, 300), "Canal de 50 m con sección elíptica: 2.000 m³ de agua para post-smolt.", "The Fish Site 2022 · semiejes [I]"),
             ((-4, 0, 3.5), (X0, 460), "Sala de bombas: el agua entra por un extremo y corre a lo largo del canal.", "[I]"),
             ((53, 0, -3), (X0 + 280, 430), "Colector de lodos a la salida.", "[I]")]
    for (p, (lx, ly), txt, fu) in notas:
        q = tr(np.array(p)); A.leader(ax, (lx + 1, ly - 1), q, color=ROJO, lw=0.4)
        LJ.bloque_texto(ax, lx + 2, ly + 1.5, 40, [txt], h=1.75, zorder=12)
        ax.text(lx + 2, ly - 8, fu, fontsize=fs(1.3), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top", zorder=12)

    # --- corte comparativo de la columna de agua (2D)
    RX, top, esc = 470, 540, 5.0     # 5 mm por m de profundidad
    ax.text(RX, 556, "CORTE · DÓNDE TOMA EL AGUA CADA SISTEMA", fontsize=fs(2.6), weight="bold", va="top")
    ax.add_patch(Rectangle((RX, top - 40 * esc), X1 - RX, 40 * esc, fc=(0.86, 0.91, 0.93, 0.5), ec="none", zorder=1))
    ax.add_patch(Rectangle((RX, top - 10 * esc), X1 - RX, 10 * esc, fc="none", ec=ROJO, lw=0.4, hatch="////", zorder=2))
    ax.text(X1 - 3, top - 5 * esc, "franja con piojos [I, profundidad esquemática]", fontsize=fs(1.6), color=ROJO, ha="right", va="center", zorder=3,
            bbox=dict(fc="white", ec="none", pad=0.5))
    ax.plot([RX, X1], [top, top], lw=0.8, color=AZUL)
    for d in range(0, 41, 10):
        ax.plot([RX, RX + 3], [top - d * esc] * 2, lw=0.5, color=TINTA)
        ax.text(RX - 1, top - d * esc, f"{d} m", fontsize=fs(1.5), ha="right", va="center")
    # jaula abierta: red cónica de 20 m
    jx = RX + 40
    ax.add_patch(Polygon([(jx - 22, top), (jx + 22, top), (jx + 22, top - 14 * esc), (jx, top - 20 * esc), (jx - 22, top - 14 * esc)],
                         closed=True, fc="none", ec=TINTA, lw=0.6, ls=(0, (2, 1)), zorder=4))
    ax.text(jx, top - 23 * esc, "jaula abierta\nred de 20 m:\nagua de superficie", fontsize=fs(1.7), ha="center", va="top")
    flecha(ax, (jx - 34, top - 6 * esc), (jx - 22, top - 6 * esc), rad=0, color=AZUL, lw=1.2)
    flecha(ax, (jx + 22, top - 6 * esc), (jx + 34, top - 6 * esc), rad=0, color=AZUL, lw=1.2)
    # semicerrado: bolsa y toma a 30 m
    sx = RX + 175
    ax.add_patch(Polygon([(sx - 25, top + 1), (sx + 25, top + 1), (sx + 25, top - 12 * esc), (sx, top - 16 * esc), (sx - 25, top - 12 * esc)],
                         closed=True, fc="white", ec=TINTA, lw=0.8, zorder=4))
    ax.plot([sx + 32, sx + 32], [top + 2, top - 30 * esc], lw=1.6, color=TINTA, zorder=5)
    flecha(ax, (sx + 32, top - 30 * esc), (sx + 32, top - 26 * esc), rad=0, color=AZUL, lw=1.2)
    flecha(ax, (sx + 32, top + 2), (sx + 25, top - 2), rad=-0.4, color=AZUL, lw=1.0)
    ax.text(sx + 35, top - 30 * esc, "toma a 30 m", fontsize=fs(1.7), color=AZUL, va="center")
    ax.plot([sx, sx], [top - 16 * esc, top - 22 * esc], lw=1.0, color="#8a7b66", zorder=5)
    ax.text(sx, top - 23 * esc, "semicerrado\nbarrera impermeable;\nlodos al fondo del cono", fontsize=fs(1.7), ha="center", va="top")
    ax.text(RX, top - 40 * esc - 3, "Corte esquemático a 1:200 en vertical; jaula de 20 m (lámina 04) y toma de 30 m (Preline). Franja de piojos [I].",
            fontsize=fs(1.35), color=GRIS, style="italic", va="top")

    # --- tres tipologías
    ax.plot([X0, X1], [240, 240], lw=0.4, color=TINTA)
    W = (X1 - X0) / 4
    tipos = [(bolsa_flexible, "BOLSA FLEXIBLE", ["Anillo flotante con una bolsa de lona en vez de red.",
                                                "Ej.: FiiZK Certus; dice llevar post-smolt a 5 kg; una prueba de Cermaq en Canadá terminó antes por fallas."], "Wild Fish 2022 · forma [I]"),
             (tanque_rigido, "TANQUE RÍGIDO", ["Cilindro flotante de pared rígida, con techo y sala técnica.",
                                               "Ej.: Ecomerden R, usado desde 2015 por Sulefisk para smolt de 150 a 800 g."], "Wild Fish 2022 · forma [I]"),
             (lambda: canal_preline(0.0), "CANAL FLOTANTE", ["Canal largo cerrado; el agua corre de un extremo al otro.",
                                                            "Ej.: Preline con Lerøy: post-smolt hasta ≈ 800 g en 4–6 meses; menos piojos que el grupo de control."], "The Fish Site 2022")]
    for k, (fn, tit, lns, fu) in enumerate(tipos):
        bx = X0 + k * W
        A.iso_linea(ax, capturar(fn), caja=(bx + 2, 170, W - 12, 60), az=215, el=24, z=5)
        ax.text(bx + 2, 165, tit, fontsize=fs(2.1), weight="bold", va="top")
        yy = LJ.bloque_texto(ax, bx + 2, 158, 42, lns, h=1.7)
        ax.text(bx + 2, yy - 0.5, fu, fontsize=fs(1.3), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top")
    # cifras y pros/contras en la cuarta columna
    bx = X0 + 3 * W
    cifra(ax, bx + 2, 232, "1/3", "de la electricidad del filtrado de un RAS (lo que dice Ecomerden)", "Wild Fish 2022", w=40)
    cifra(ax, bx + 2, 192, "9 %", "de los ingresos se pierden en promedio por piojos en jaula abierta", "Wild Fish 2022", w=40)
    LJ.bloque_texto(ax, bx + 2, 152, 42, ["Contra: si la barrera se daña, igual hay escapes; bombear cuesta energía.",
                                           "En Chile: no encontré proyectos con fuente (lámina 10)."], h=1.7)
    ax.text(X0, 78, "Wild Fish es una organización que promueve los sistemas cerrados; sus cifras de empresas son lo que ellas dicen.",
            fontsize=fs(1.4), color=GRIS, style="italic", va="top")
    return fig

# ======================================================================= LÁMINA 15 · OFFSHORE
def red_cil(cx, cy, z0, z1, r, n=32, pisos=6):
    V, F = [], []
    zs = np.linspace(z1, z0, pisos + 1)
    for z in zs:
        V += [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for k in range(pisos):
        for i in range(n):
            F.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
    return ("red", np.array(V), F)


def ocean_farm(dz_cubierta=0.0):
    """Ocean Farm 1: Ø 110 m, 69 m de alto, 250.000 m³ (DNV); 8 columnas, anillos y red con reparto [I]."""
    R, H, zb = 55.0, 69.0, -45.0
    zt = zb + H
    for i in range(8):
        a = 2 * math.pi * i / 8; a2 = 2 * math.pi * (i + 1) / 8
        x, y = R * math.cos(a), R * math.sin(a)
        I.cil(K, "columna", x, y, zb, zt - 6, 1.8, I.C_SUP, 12)
        I.barra(K, "anillo inferior (pontón)", (x, y, zb), (R * math.cos(a2), R * math.sin(a2), zb), 1.4, I.C_SUP)
        I.barra(K, "anillo superior", (x, y, zt - 6 + dz_cubierta), (R * math.cos(a2), R * math.sin(a2), zt - 6 + dz_cubierta), 1.0, I.C_SUP)
        I.barra(K, "riostra radial", (x, y, zt - 6 + dz_cubierta), (0, 0, zt - 6 + dz_cubierta), 0.6, I.C_SUP)
    I.cil(K, "columna central", 0, 0, zb - 4, zt - 6, 4.5, I.C_SUP, 16)
    I.box(K, "módulo de servicio y alimentación", -9, -9, zt - 6 + dz_cubierta, 9, 9, zt + dz_cubierta, I.C_GALP)


def havfarm():
    """Havfarm 1: 385 m de largo, 6 redes, torreta con 11 líneas (Baird 2020); manga, alturas y profundidad de red [I]."""
    L, B = 385.0, 60.0
    for y in (0.0, B):
        I.box(K, "pontón lateral", 0, y - 3, -8, L, y + 3, 0, I.C_SUP)
        I.box(K, "viga superior", 0, y - 1.5, 14, L, y + 1.5, 17, I.C_SUP)
    for k in range(7):
        x = 20 + k * 57.5
        I.box(K, "marco transversal", x - 1.5, 0, 14, x + 1.5, B, 17, I.C_SUP)
        for y in (0.0, B):
            I.box(K, "columna", x - 1.5, y - 1.5, 0, x + 1.5, y + 1.5, 14, I.C_SUP)
    I.box(K, "proa y casco de servicio", -40, -6, -8, 0, B + 6, 8, I.C_SUP)
    I.cil(K, "torreta de fondeo", -25, B / 2, 8, 16, 6, I.C_ACC, 16)
    I.box(K, "superestructura", -38, 8, 8, -10, B - 8, 18, I.C_GALP)


def lamina15():
    fig, ax = A.hoja(15, "OFFSHORE", "Sistemas · granjas para mar expuesto, lejos de la costa", resaltar=("JA.01", "MO.01"))
    titulo_lamina(ax, "OFFSHORE · ESTRUCTURAS PARA MAR ABIERTO",
                  "Para ganar espacio lejos de la costa, Noruega prueba estructuras semisumergibles que se parecen más a plataformas o buques "
                  "que a jaulas. Dos casos reales: Ocean Farm 1 (SalMar) y Havfarm 1 (Nordlaks). Medidas principales con fuente; reparto interior [I].")
    DZ = 22.0
    of = capturar(lambda: ocean_farm(DZ))
    of += [red_cil(0, 0, -40, 18, 52)] + personas((48, -12, 18 + DZ))
    tr, s, _ = A.iso_linea(ax, of, caja=(X0, 250, 330, 290), az=215, el=22, z=5, devolver=True)
    guias_explosion(ax, tr, [(55, 0, 18), (0, -55, 18), (-55, 0, 18)], DZ)
    ax.text(X0, 556, "OCEAN FARM 1 (SALMAR) · CUBIERTA LEVANTADA", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(X0, 550, "Ø 110 m · 69 m de alto · 250.000 m³ · entregada en 2017", fontsize=fs(1.8), color=GRIS, va="top")
    notas = [((0, 0, 24 + DZ), (X0 + 230, 535), "Módulo de servicio y alimentación sobre la columna central", "[I]"),
             ((55, 0, -10), (X0 + 280, 400), "8 columnas y anillos de acero: semisumergible", "The Fish Site · número [I]"),
             ((0, -52, -10), (X0, 330), "Red de 250.000 m³: ≈ 1,5 millones de salmones", "DNV · Bloomberg"),
             ((0, 0, -49), (X0 + 200, 280), "Columna central y anillo inferior lastrado", "[I]")]
    for (p, (lx, ly), txt, fu) in notas:
        q = tr(np.array(p)); A.leader(ax, (lx + 1, ly - 1), q, color=ROJO, lw=0.4)
        LJ.bloque_texto(ax, lx + 2, ly + 1.5, 34, [txt], h=1.75, zorder=12)
        ax.text(lx + 2, ly - 8, fu, fontsize=fs(1.3), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top", zorder=12)
    # --- Havfarm 1
    RX = 450
    hv = capturar(havfarm)
    for k in range(6):
        x = 20 + k * 57.5 + 28.75
        hv.append(("red", np.array([(x - 26, 3, -30), (x + 26, 3, -30), (x + 26, 57, -30), (x - 26, 57, -30)]), [(0, 1, 2, 3)]))
    A.iso_linea(ax, hv, caja=(RX, 410, X1 - RX, 120), az=215, el=26, z=5)
    ax.text(RX, 556, "HAVFARM 1 (NORDLAKS)", fontsize=fs(2.6), weight="bold", va="top")
    LJ.bloque_texto(ax, RX, 548, 110, ["385 m de largo, 6 redes con 54 winches, fondeada por una torreta con 11 líneas en Hadsel; hasta 10.000 t de salmón "
                                        "a la vez; la alimentación se maneja casi toda desde tierra. Diseño NSK Ship Design, construida en Yantai (China)."], h=1.75)
    ax.text(RX, 406, "Baird Maritime, 2020 · manga, alturas y profundidad de red [I]", fontsize=fs(1.3), color=ROJO, style="italic", va="top")
    # --- escala comparada (planta, 1:5000)
    ax.text(RX, 392, "EN PLANTA A LA MISMA ESCALA · 1:5000", fontsize=fs(2.3), weight="bold", va="top")
    e = 0.2; y0 = 330
    formas = [("Jaula 30 × 30 m", lambda x: ax.add_patch(Rectangle((x, y0), 30 * e, 30 * e, fc="none", ec=TINTA, lw=0.6)), 30),
              ("Módulo 2 × 6", lambda x: ax.add_patch(Rectangle((x, y0), 195 * e, 67.5 * e, fc="none", ec=TINTA, lw=0.6)), 195),
              ("Ocean Farm 1", lambda x: ax.add_patch(Circle((x + 55 * e, y0 + 55 * e), 55 * e, fc="none", ec=ROJO, lw=0.8)), 110),
              ("Havfarm 1 (manga [I])", lambda x: ax.add_patch(Rectangle((x, y0), 385 * e, 60 * e, fc="none", ec=ROJO, lw=0.8)), 385)]
    x = RX
    for (nom, dib, L) in formas:
        if x + L * e > X1:
            break
        dib(x); ax.text(x, y0 - 3 - (6 if nom.startswith("Módulo") else 0), nom, fontsize=fs(1.7), va="top")
        x += L * e + 10
    ax.text(RX, 312, "Jaula y módulo de la lámina 04; Ocean Farm 1 (DNV); Havfarm 1 (Baird)", fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    # --- cifras y estado
    ax.plot([X0, X1], [240, 240], lw=0.4, color=TINTA)
    cy = 232
    cifra(ax, X0, cy, "≈ 14 ×", "el volumen de una jaula de 30 × 30 × 20 m (250.000 contra ≈ 18.000 m³)", "cálculo con DNV y lámina 04", w=42)
    cifra(ax, X0 + 110, cy, "10.000 t", "de salmón a la vez en Havfarm 1", "Baird Maritime, 2020", w=40)
    cifra(ax, X0 + 210, cy, "3", "áreas de mar abierto habilitadas por Noruega para cultivo", "The Fish Site", w=40)
    imp = ["A favor: más espacio, y lejos del salmón silvestre puede haber menos piojos, escapes y cruce genético.",
           "En contra: viento, olas y corrientes fuertes que se alternan; más distancia a la costa; faltan soluciones técnicas y operativas.",
           "En Chile: no encontré reglas específicas para offshore; un ex gerente de Cermaq Chile dijo en 2024 que los cambios de norma podrían ordenar esa capacidad."]
    yy = LJ.bloque_texto(ax, 440, 226, 74, imp, h=1.85, zorder=12)
    ax.text(440, 231, "A FAVOR, EN CONTRA Y EN CHILE", fontsize=fs(2.0), weight="bold", color=ROJO, va="top", zorder=12)
    ax.text(440, yy - 1, "Nofima · Salmonexpert 2024", fontsize=fs(1.3), color=GRIS, style="italic", va="top", zorder=12)
    ax.add_patch(Rectangle((437, yy - 6), X1 - 437, 236 - (yy - 6), fc="white", ec=ROJO, lw=0.5, zorder=11))
    return fig

# ======================================================================= LÁMINA 16 · IMTA
def lineas_cultivo(z, prof, filas, x0, x1, ys, paso, tipo):
    cur, caras = [], []
    for y in ys:
        cur.append(np.array([(x0, y, z), (x1, y, z)]))
        for x in np.arange(x0 + paso / 2, x1, paso):
            cur.append(np.array([(x, y, z), (x, y, z - prof)]))
        caras += capturar(lambda: [I.box(K, "boya", xx - 0.8, y - 0.8, z, xx + 0.8, y + 0.8, z + 1.2, I.C_SUP) for xx in (x0, x1)])
    return caras, cur


def lamina16():
    fig, ax = A.hoja(16, "IMTA", "Sistemas · acuicultura multitrófica integrada: especies que aprovechan los residuos del salmón", resaltar=("JA.01", "MO.01"))
    titulo_lamina(ax, "IMTA · EL SALMÓN Y LAS ESPECIES QUE LIMPIAN",
                  "La acuicultura multitrófica integrada (IMTA) junta una especie que se alimenta (salmón) con especies extractivas: algas que toman "
                  "los nutrientes disueltos y choritos, erizos o pepinos que comen las partículas. Abajo, por capas; disposición y distancias [I], "
                  "cifras con fuente.")
    LV = {"ALG": 70.0, "CHO": 35.0, "SAL": 0.0, "FON": -70.0}
    jc, jv = A.geo("JA.01")
    capas = []; curvas = []
    ca, cu = lineas_cultivo(LV["ALG"], 4, 6, -60, 90, [-40, -30, -20, 50, 60, 70], 6, "alga"); capas += ca; curvas += cu
    ca, cu = lineas_cultivo(LV["CHO"], 8, 4, -60, 90, [-35, -25, 55, 65], 5, "chorito"); capas += ca; curvas += cu
    capas += [(t, V, F) for (t, V, F) in jc]; curvas += list(jv)
    zf = LV["FON"] - 30
    capas.append(("terreno", np.array([(-70, -50, zf), (100, -50, zf), (100, 80, zf), (-70, 80, zf)]), [(0, 1, 2, 3)]))
    ang = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    capas.append(("sedimento", np.c_[15 + 30 * np.cos(ang), 15 + 26 * np.sin(ang), np.full(32, zf + 1.0)], [tuple(range(32))]))
    capas += capturar(lambda: [I.box(K, "jaula de fondo (erizos o pepinos)", x, y, zf + 1, x + 5, y + 5, zf + 3, I.C_ACC)
                               for x in (-10, 8, 26) for y in (-5, 22)])
    tr, s, _ = A.iso_linea(ax, capas, curvas, caja=(X0 + 55, 90, 330, 455), az=215, el=26, z=5, devolver=True)
    for (x, y) in ((-60, -40), (90, -40), (90, 70)):
        a = tr(np.array([x, y, LV["ALG"]])); b = tr(np.array([x, y, zf]))
        ax.plot([a[0], b[0]], [a[1], b[1]], lw=0.3, color=TINTA, ls=(0, (2, 1.5)), zorder=4)
    rot = [(LV["ALG"], "A", "ALGAS", ["Toman nitrógeno y fósforo disueltos; no se alimentan."], "Chopin vía AQUA 2016"),
           (LV["CHO"], "B", "CHORITOS", ["Filtran partículas finas: alimento y fecas en suspensión."], "Chopin vía AQUA 2016"),
           (LV["SAL"], "C", "SALMÓN", ["La especie que se alimenta y genera los residuos."], "lámina 04"),
           (zf, "D", "FONDO", ["Erizos y pepinos de mar aprovechan lo que cae."], "Chopin vía AQUA 2016 · jaulas [I]")]
    yprev = None
    for (z, l, tit, lns, fu) in rot:
        q = tr(np.array([-60.0, -40.0, z])); y = q[1] if yprev is None else min(q[1], yprev - 30); yprev = y
        A.leader(ax, (X0 + 48, y + 1.5), q, color=TINTA, lw=0.3)
        ax.add_patch(Rectangle((X0, y - 1.5), 6, 6, fc=TINTA, ec="none", zorder=12))
        ax.text(X0 + 3, y + 1.5, l, fontsize=fs(2.2), color="white", weight="bold", ha="center", va="center", zorder=13)
        ax.text(X0 + 8, y + 1.5, tit, fontsize=fs(2.0), weight="bold", va="center", zorder=12)
        yy = LJ.bloque_texto(ax, X0, y - 3, 30, lns, h=1.6, zorder=12)
        ax.text(X0, yy - 0.5, fu, fontsize=fs(1.3), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top", zorder=12)
    # flechas de nutrientes
    s0 = tr(np.array([15, 15, -10.0]))
    flecha(ax, s0, tr(np.array([60, 60, LV["ALG"]])), rad=-0.3, color=AZUL, lw=1.0)
    flecha(ax, s0, tr(np.array([60, 55, LV["CHO"]])), rad=-0.2, color="#8a7b66", lw=1.0)
    flecha(ax, tr(np.array([15, 15, -22.0])), tr(np.array([15, 15, zf + 3])), rad=0.1, color="#8a7b66", lw=1.0)
    ax.text(X0 + 300, 520, "azul: nutrientes disueltos\ncafé: partículas", fontsize=fs(1.7), va="top")
    # --- balance de nutrientes por tonelada
    RX = 470
    ax.text(RX, 556, "QUÉ DEJA UNA TONELADA DE SALMÓN", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(RX, 550, "liberado al agua por tonelada producida (Noruega, 2009)", fontsize=fs(1.8), color=GRIS, va="top")
    barras = [("Carbono", 396, "#9a9a9a"), ("Nitrógeno", 50, AZUL), ("Fósforo", 9.2, "#8a7b66")]
    for i, (n_, v, col) in enumerate(barras):
        y = 532 - i * 14
        ax.add_patch(Rectangle((RX + 40, y - 4), v * 0.55, 8, fc=col, ec="none"))
        ax.text(RX, y, n_, fontsize=fs(2.0), va="center")
        ax.text(RX + 43 + v * 0.55, y, f"≈ {str(v).replace('.', ',')} kg", fontsize=fs(2.0), weight="bold", va="center")
    LJ.bloque_texto(ax, RX, 486, 110, ["Se libera el 62 % del nitrógeno y el 70 % del fósforo del alimento. Del nitrógeno del alimento, el 45 % sale disuelto "
                                        "(para las algas); del fósforo, el 44 % sale en partículas (para choritos y fondo)."], h=1.8)
    ax.text(RX, 466, "Wang y otros 2012 (Aquaculture Environment Interactions); por tonelada, cálculo propio con sus totales", fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    # --- escala del problema en planta
    ax.text(RX, 450, "CUÁNTA ALGA HACE FALTA · EN PLANTA A 1:20.000", fontsize=fs(2.3), weight="bold", va="top")
    e = 0.05; y0 = 360
    ax.add_patch(Rectangle((RX, y0), 1483 * e, 1483 * e, fc=(0.86, 0.91, 0.93), ec=AZUL, lw=0.6))
    ax.add_patch(Rectangle((RX, y0), 500 * e, 500 * e, fc="white", ec=AZUL, lw=0.6))
    ax.add_patch(Rectangle((RX + 2, y0 + 2), 195 * e, 67.5 * e, fc=TINTA, ec="none"))
    LJ.bloque_texto(ax, RX + 80, 440, 70, ["Un centro de ≈ 3.000 t de biomasa en Noruega.",
                                            "25 ha de huiro (cuadro blanco) captaron 1,6 t de nitrógeno en febrero–junio: ≈ 12 % de lo liberado.",
                                            "Para equilibrar todo el nitrógeno harían falta ≈ 220 ha (cuadro celeste).",
                                            "En negro, el módulo de 2 × 6 jaulas de la lámina 04 (≈ 1,3 ha), a la misma escala."], h=1.8)
    ax.text(RX + 80, 382, "Fossberg y otros 2018 (Frontiers in Marine Science) · módulo [I]", fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    # --- Chile
    ax.plot([RX, X1], [345, 345], lw=0.4, color=TINTA)
    ax.text(RX, 340, "EN CHILE", fontsize=fs(2.3), weight="bold", va="top")
    chile = ["Norma: desde mayo de 2026 una concesión de salmón puede sumar macroalgas con un trámite simple, sin modificar la concesión (Subpesca).",
             "Escala: un centro de ≈ 2.000 t necesitaría mucha alga para compensar sus nutrientes; el cultivo chico de algas no alcanza (A. Buschmann).",
             "Logística: los centros dependen de servicios externos, lo que dificulta ubicar choritos y algas cerca (M. Ávila).",
             "Caso académico: «Infraestructura regenerativa para la salmonicultura de Aysén mediante un pontón mitigador IMTA» (tesis del autor, USACH)."]
    yy = LJ.bloque_texto(ax, RX, 332, 82, chile, h=1.85)
    ax.text(RX, yy - 1, "SeafoodSource 2026 · revista AQUA 2016", fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    return fig

# ======================================================================= LÁMINA 17 · HÍBRIDO POST-SMOLT
def planta_postsmolt():
    """Planta de post-smolt a orilla de estuario, esquema [I]: estanques de 1.250 m³ (Ø 20 × 4 m), tratamiento, ducto, muelle."""
    nave(0, 0, 78, 52, 3.0)
    for i in range(3):
        for j in range(2):
            estanque(13 + i * 26, 13 + j * 26, 10.0, 4.0)
    I.box(K, "sala de tratamiento", 0, 58, 0, 78, 74, 7.0, I.C_GALP)
    for i in range(6):
        I.box(K, "módulo de tratamiento", 4 + i * 12.5, 75, 0, 12 + i * 12.5, 81, 4.0, I.C_ACC)
    I.box(K, "toma y bombeo de agua de mar", 96, 62, 0, 104, 70, 3.0, I.C_ACC)
    I.box(K, "muelle", 100, 20, 0, 162, 26, 1.6, I.C_HORM)
    I.barra(K, "ducto de traspaso", (78, 26, 2.0), (100, 23, 2.0), 0.5, I.C_ACC)
    I.barra(K, "ducto de traspaso", (100, 23, 2.0), (150, 23, 2.0), 0.5, I.C_ACC)


def lamina17():
    fig, ax = A.hoja(17, "HÍBRIDO POST-SMOLT", "Sistemas · más tiempo en tierra con RAS, menos tiempo en el mar", resaltar=("PI.01", "EM.01"))
    titulo_lamina(ax, "HÍBRIDO POST-SMOLT · MÁS TIERRA, MENOS MAR",
                  "El sistema híbrido alarga la etapa en tierra: el pez crece en RAS hasta un post-smolt grande y recién entonces va a la balsa-jaula. "
                  "Arriba, cómo cambia el ciclo; abajo, una planta de post-smolt junto al mar. Esquemas [I], cifras con fuente.")
    # --- ciclo: barras tierra / mar
    ax.text(X0, 556, "EL CICLO, SEGÚN EL TAMAÑO AL SALIR AL MAR", fontsize=fs(2.6), weight="bold", va="top")
    ax.text(X0, 550, "ensayo CtrlAQUA (Nofima): mismos peces de 30 g, cosecha a ≈ 4,5 kg a fines de noviembre del año siguiente", fontsize=fs(1.8), color=GRIS, va="top")
    filas = [("Smolt 100 g", "agosto", 15), ("Post-smolt 200 g", "octubre", 14), ("Post-smolt 600 g", "diciembre", 11.5)]
    mx = 2.0 * 12 / 18  # mm por mes, se ajusta abajo
    x_ini = X0 + 70; ancho = 330; mes = ancho / 18.0
    for k in range(19):
        x = x_ini + k * mes
        ax.plot([x, x], [470, 538], lw=0.2, color=GRIS, zorder=1)
        if k % 3 == 0:
            ax.text(x, 466, f"{k}", fontsize=fs(1.5), color=GRIS, ha="center", va="top")
    ax.text(x_ini + ancho, 461, "meses desde la salida al mar del smolt de 100 g", fontsize=fs(1.5), color=GRIS, ha="right", va="top")
    for i, (nom, mes_tx, meses_mar) in enumerate(filas):
        y = 528 - i * 22
        tierra = 15 - meses_mar
        ax.text(X0, y, nom, fontsize=fs(2.0), weight="bold", va="center")
        ax.text(X0, y - 5, "al mar en " + mes_tx, fontsize=fs(1.6), color=GRIS, va="center")
        if tierra > 0:
            ax.add_patch(Rectangle((x_ini, y - 4), tierra * mes, 8, fc="white", ec=TINTA, lw=0.5, hatch="////"))
        ax.add_patch(Rectangle((x_ini + tierra * mes, y - 4), meses_mar * mes, 8, fc=(0.86, 0.91, 0.93), ec=AZUL, lw=0.6))
        ax.text(x_ini + 15 * mes + 3, y, f"≈ {str(meses_mar).replace('.', ',')} meses en el mar", fontsize=fs(1.9), va="center")
    ax.add_patch(Rectangle((X0 + 420, 525), 8, 5, fc="white", ec=TINTA, lw=0.5, hatch="////"))
    ax.text(X0 + 431, 527.5, "tierra (RAS) además de los 30 g iniciales", fontsize=fs(1.6), va="center")
    ax.add_patch(Rectangle((X0 + 420, 515), 8, 5, fc=(0.86, 0.91, 0.93), ec=AZUL, lw=0.6))
    ax.text(X0 + 431, 517.5, "mar (balsa-jaula)", fontsize=fs(1.6), va="center")
    LJ.bloque_texto(ax, X0 + 420, 505, 95, [
        "Sobrevivencia en el mar: 93 % en los tres grupos, sin diferencias.",
        "El de 100 g creció mejor; el de 600 g comió poco las primeras tres semanas y sus machos tendieron a madurar.",
        "Menos meses en el mar significan menos exposición a piojos y escapes."], h=1.8)
    ax.text(X0 + 420, 468, "Nofima 2018 (CtrlAQUA) · meses en el mar: cálculo propio con sus fechas", fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    ax.plot([X0, X1], [452, 452], lw=0.4, color=TINTA)
    # --- planta post-smolt junto al mar
    ax.text(X0, 446, "UNA PLANTA DE POST-SMOLT JUNTO AL MAR (ESQUEMA)", fontsize=fs(2.6), weight="bold", va="top")
    tierra_p = [("terreno", np.array([(-12, -12, 0), (105, -12, 0), (105, 92, 0), (-12, 92, 0)]), [(0, 1, 2, 3)])]
    mar = [("agua", np.array([(105, -12, 0), (250, -12, 0), (250, 92, 0), (105, 92, 0)]), [(0, 1, 2, 3)])]
    caras = tierra_p + mar + capturar(planta_postsmolt) + capturar(lambda: I.wellboat(150, 37)) + personas((90, 15, 0), (150, 28, 1.6))
    tr, s, _ = A.iso_linea(ax, caras, caja=(X0, 120, 470, 300), az=215, el=30, z=5, devolver=True, piso_atras=True)
    notas = [((52, 26, 4.0), (70, -45), "1", "Estanques de alta salinidad", "1.250 m³ cada uno; aquí 6 de Ø 20 × 4 m", "FFE 2023 · número y medidas [I]"),
             ((39, 74, 7.0), (-45, 22), "2", "Tratamiento del agua", "recircula el 99,5 %: filtros, biofiltros, CO2, oxígeno, UV (lámina 02)", "FFE 2023 · equipos [I]"),
             ((100, 66, 3.0), (10, 40), "3", "Toma de agua de mar", "repone la salinidad y lo que se pierde", "[I]"),
             ((125, 23, 2.0), (30, -26), "4", "Ducto al wellboat", "los peces pasan por tubería directo al barco: sin camión ni grúa", "FFE 2023"),
             ((190, 37, 8.0), (45, 35), "5", "Wellboat", "lleva los post-smolt a la concesión (lámina 05)", "lámina 05")]
    for (p, (dx, dy), n, tit, txt, fu) in notas:
        q = tr(np.array(p, float)); t = (q[0] + dx, q[1] + dy)
        A.leader(ax, t, q, color=TINTA, lw=0.35)
        numero(ax, t[0] + 2.4, t[1], n, ROJO)
        ax.text(t[0] + 6, t[1], tit, fontsize=fs(1.9), weight="bold", va="center", zorder=12, bbox=dict(fc="white", ec="none", pad=0.6))
        yy = LJ.bloque_texto(ax, t[0] + 6, t[1] - 4, 34, [txt], h=1.6, zorder=12)
        ax.text(t[0] + 6, yy - 0.5, fu, fontsize=fs(1.3), color=ROJO if "[I]" in fu else GRIS, style="italic", va="top", zorder=12)
    ax.text(X0, 116, "Disposición, tamaños y número de estanques [I]; el wellboat es el de la lámina 05 a la misma escala.", fontsize=fs(1.6), color=GRIS, va="top")
    # --- columna derecha: caso Chile y economía
    RX = 575
    ax.text(RX, 440, "CASO EN CHILE · LOS ARRAYANES", fontsize=fs(2.3), weight="bold", va="top")
    ax.text(RX, 434, "Salmones Austral · Llaguepe, Cochamó, estuario de Reloncaví", fontsize=fs(1.7), color=GRIS, va="top")
    cifra(ax, RX, 424, "US$ 35 M", "de inversión; inaugurada en marzo de 2023, tras 16 meses operando", "FFE 2023", w=40)
    cifra(ax, RX + 92, 424, "99,5 %", "del agua recirculada", "FFE 2023", w=38)
    cifra(ax, RX, 382, "2 meses", "de post-smolt en tierra antes de ir a la concesión", "FFE 2023", w=40)
    cifra(ax, RX + 92, 382, "7.º lote", "en curso al inaugurarse", "FFE 2023", w=38)
    LJ.bloque_texto(ax, RX, 338, 82, ["Según la empresa: el pez se adapta más rápido al agua de mar, con menos antibióticos y menos exposición al SRS y a "
                                        "floraciones de algas nocivas; espera acortar el ciclo en el mar. Sin cifras de sobrevivencia publicadas."], h=1.8)
    ax.text(RX, 320, "dichos de la empresa, vía FFE 2023", fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    ax.plot([RX, X1], [312, 312], lw=0.4, color=TINTA)
    ax.text(RX, 306, "¿CONVIENE?", fontsize=fs(2.3), weight="bold", va="top")
    yy = LJ.bloque_texto(ax, RX, 298, 82, [
        "Sin piojos en la cuenta, engordar en el mar un smolt de 100–150 g es lo más barato.",
        "Al sumar el costo de los piojos, criar post-smolt en tierra (hasta 1.000 g) resulta rentable.",
        "A cambio: más inversión en tierra, energía y lodos que tratar, y riesgos propios del RAS (lámina 13)."], h=1.85)
    ax.text(RX, yy - 1, "estudio noruego en Aquaculture Economics & Management, vía The Fish Site 2020 · último punto [I]", fontsize=fs(1.3), color=GRIS, style="italic", va="top")
    return fig

# ======================================================================= LÁMINA 00 · PORTADA E ÍNDICE
INDICE_LAMINAS = [
    ("COMPONENTES", [("01", "ovas_alevines", "Ovas y alevines"), ("02", "agua_dulce_ras", "Agua dulce y RAS · smolt"),
                     ("03", "alimento", "Alimento"), ("04", "engorda_mar", "Engorda en mar"), ("05", "embarcaciones", "Embarcaciones"),
                     ("06", "cosecha_proceso", "Cosecha y proceso"), ("07", "logistica_exportacion", "Logística y exportación"),
                     ("08", "servicios_mortalidad", "Servicios y mortalidad"), ("09", "regulacion_territorio", "Regulación y territorio"),
                     ("10", "sistemas_produccion", "Sistemas de producción")]),
    ("SÍNTESIS Y CATÁLOGO", [("11", "sintesis", "Síntesis"), ("12", "catalogo", "Catálogo de piezas")]),
    ("SISTEMAS EN DETALLE", [("13", "ras_tierra", "RAS y sistemas en tierra"), ("14", "semicerrado_mar", "Semicerrado en mar"),
                             ("15", "offshore", "Offshore"), ("16", "imta", "IMTA"), ("17", "hibrido_postsmolt", "Híbrido post-smolt")])]


def lamina00():
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    fig, ax = A.hoja(0, "PORTADA E ÍNDICE", "Índice · 17 láminas A1: componentes de la industria, síntesis, catálogo y sistemas de producción")
    titulo_lamina(ax, "ATLAS DE LA SALMONICULTURA EN CHILE",
                  "La industria del salmón dibujada por componente, desde la ova hasta el contenedor refrigerado, y comparada con los sistemas que "
                  "existen o se prueban. Cada pieza lleva un código (barras laterales) y cada cifra su fuente; lo interpretado se marca [I].")
    cols, wcel = 6, (X1 - X0) / 6
    wt = wcel - 8; ht = wt * 594 / 841
    y = 548
    for (grupo, items) in INDICE_LAMINAS:
        ax.text(X0, y, grupo, fontsize=fs(2.4), weight="bold", color=ROJO, va="top")
        ax.plot([X0, X1], [y - 5, y - 5], lw=0.4, color=TINTA)
        y -= 9
        for k, (n, nom, tit) in enumerate(items):
            i, j = k % cols, k // cols
            x = X0 + i * wcel; yt = y - j * (ht + 15)
            im = Image.open(os.path.join(BASE, f"atlas_c{n}_{nom}.png")).convert("RGB"); im.thumbnail((900, 900))
            ax.imshow(np.asarray(im), extent=(x, x + wt, yt - ht, yt), zorder=3, interpolation="antialiased")
            ax.add_patch(Rectangle((x, yt - ht), wt, ht, fc="none", ec=TINTA, lw=0.4, zorder=4))
            ax.text(x, yt - ht - 2, n, fontsize=fs(2.6), weight="bold", va="top")
            ax.text(x + 9, yt - ht - 2.6, tit, fontsize=fs(1.9), va="top")
        filas = (len(items) + cols - 1) // cols
        y -= filas * (ht + 15) + 6
    ax.set_xlim(0, 841); ax.set_ylim(0, 594)
    ax.text(X0, 90, "Modelo 3D en Rhino (.3dm, metros, por capas), código Python y fuentes con enlace en el README del proyecto.",
            fontsize=fs(1.8), color=GRIS, va="top")
    return fig


LAMINAS = {"00": (lamina00, "portada_indice"), "17": (lamina17, "hibrido_postsmolt"), "16": (lamina16, "imta"), "15": (lamina15, "offshore"), "14": (lamina14, "semicerrado_mar"), "13": (lamina13, "ras_tierra"), "11": (lamina11, "sintesis"), "12": (lamina12, "catalogo"), "10": (lamina10, "sistemas_produccion"), "09": (lamina09, "regulacion_territorio"), "08": (lamina08, "servicios_mortalidad"), "07": (lamina07, "logistica_exportacion"), "06": (lamina06, "cosecha_proceso"), "05": (lamina05, "embarcaciones"), "04": (lamina04, "engorda_mar"), "03": (lamina03, "alimento"), "01": (lamina01, "ovas_alevines"), "02": (lamina02, "agua_dulce_ras")}

if __name__ == "__main__":
    for n in sys.argv[2:]:
        fn, nombre = LAMINAS[n]
        fig = fn()
        for ext in ("png", "pdf"):
            fig.savefig(os.path.join(BASE, f"atlas_c{n}_{nombre}.{ext}"), dpi=200 if ext == "png" else None, facecolor="white")
        plt.close(fig)
        print("lámina", n, "lista")
