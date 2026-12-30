#!/usr/bin/env python3
"""Atlas de la salmonicultura · versión vertical 4:5 para Instagram.

Cada lámina A1 se vuelve un carrusel: portada (título, texto y dibujo principal), acercamientos con un título
legible y, al final, la lámina completa. Los recortes se dibujan de nuevo desde el código (no se amplía el PNG),
así que mantienen la línea. Salida por lámina en <carpeta>/instagram/:
  cNN/NN_k.png   1080 × 1350 px (Instagram)
  atlas_cNN_vertical.pdf   páginas de 216 × 270 mm a 200 ppp (impresión proporcional)
Uso: python instagram.py <carpeta salmoneras> 01 02 ...   (sin números: todas)
"""
import io, os, sys, textwrap
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.transforms import Bbox
from matplotlib.patches import Rectangle
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import componentes as C

A, LJ = C.A, C.LJ
fs, TINTA, GRIS, ROJO = LJ.fs, C.TINTA, C.GRIS, C.ROJO
PW, PH = 216.0, 270.0           # página 4:5 en mm
IG_DPI = 1080 / (PW / 25.4)      # 1080 × 1350 px
PR_DPI = 200                     # impresión
CX0, CX1 = 10.0, 206.0           # zona de dibujo

# (x0, y0, x1, y1) en mm de la lámina A1, y título del acercamiento. El primero es la portada.
RECORTES = {
    "00": [((86, 95, 755, 560), "17 láminas: componentes, síntesis, catálogo y sistemas")],
    "01": [((86, 285, 420, 545), "Sala de incubación: gabinetes, cabecera y desinfección"),
           ((430, 320, 700, 560), "Gabinete vertical de 8 bandejas, en despiece"),
           ((86, 140, 440, 240), "De la ova al alevín: etapas y tamaños"),
           ((520, 150, 755, 275), "Sala de alevinaje")],
    "02": [((86, 335, 455, 545), "Nave post-smolt: estanques en recirculación"),
           ((455, 340, 755, 545), "El lazo de tratamiento RAS, equipo por equipo"),
           ((86, 115, 420, 285), "La otra vía: smolt en jaulas de lago"),
           ((330, 165, 755, 240), "Qué dice la fuente e impactos en agua dulce", 488)],
    "03": [((86, 295, 520, 545), "Planta de alimento: de la materia prima al pellet"),
           ((520, 330, 755, 545), "Pontón de alimentación con los silos levantados"),
           ((225, 105, 500, 225), "La ruta del alimento: barcaza, pontón y jaula"),
           ((86, 95, 225, 225), "Dónde se hace el alimento")],
    "04": [((86, 140, 470, 410), "Un centro de cultivo por capas"),
           ((440, 330, 700, 458), "Una jaula de 30 × 30 m"),
           ((440, 470, 755, 560), "El ciclo en el mar", 600),
           ((440, 205, 755, 320), "Cifras y problemas del centro")],
    "05": [((86, 265, 500, 545), "Wellboat en despiece: bodegas, vacío y acomodación"),
           ((510, 300, 690, 545), "La flota a una escala común"),
           ((86, 150, 755, 265), "Dos wellboats chilenos, cifras e impactos", 485)],
    "06": [((86, 260, 460, 545), "Planta de proceso con los volúmenes levantados"),
           ((500, 370, 700, 545), "La línea de proceso, paso a paso"),
           ((86, 140, 360, 262), "Productos: qué sale de cada salmón"),
           ((360, 150, 755, 262), "Cifras e impactos")],
    "07": [((86, 285, 420, 545), "Contenedor refrigerado en despiece y camión"),
           ((420, 390, 755, 545), "Dos cadenas de frío: congelado y fresco"),
           ((86, 95, 440, 240), "Adónde va el salmón: exportaciones 2024"),
           ((440, 120, 755, 240), "Cifras y riesgos")],
    "08": [((86, 255, 440, 545), "De la jaula al ensilaje: la mortalidad"),
           ((440, 400, 755, 545), "Ensilaje masivo de mortalidad"),
           ((440, 265, 755, 400), "El ciclo de las redes"),
           ((86, 140, 520, 245), "Cifras e impactos")],
    "09": [((86, 140, 460, 545), "Las capas que ordenan el mar"),
           ((460, 395, 755, 545), "La vida de una concesión y quién decide"),
           ((460, 265, 755, 395), "Concesiones por región y un barrio real")],
    "10": [((86, 205, 755, 545), "Seis formas de criar un salmón"),
           ((86, 392, 308, 545), "1 · Jaula abierta en red"),
           ((308, 392, 530, 545), "2 · IMTA, multitrófica"),
           ((530, 392, 755, 545), "3 · Semicerrado en mar"),
           ((86, 200, 308, 372), "4 · Offshore expuesto"),
           ((308, 200, 530, 372), "5 · RAS en tierra, ciclo completo"),
           ((530, 200, 755, 372), "6 · Híbrido: post-smolt en RAS y mar"),
           ((86, 95, 540, 198), "Lectura rápida de los seis sistemas", 310)],
    "11": [((200, 95, 660, 420), "Todos los componentes en un fiordo"),
           ((86, 445, 420, 550), "Las piezas sobre el fiordo (1)"),
           ((420, 445, 755, 550), "Las piezas sobre el fiordo (2)"),
           ((86, 95, 200, 410), "El ciclo, lámina por lámina"),
           ((640, 240, 755, 410), "Fuera del fiordo")],
    "12": [((86, 390, 755, 560), "Catálogo de piezas a 1:750", 420),
           ((86, 250, 420, 400), "Piezas a la misma escala (1)"),
           ((420, 250, 755, 400), "Piezas a la misma escala (2)")],
    "13": [((86, 120, 560, 380), "Una granja de ciclo completo en tierra"),
           ((86, 395, 420, 560), "Flujo abierto y reúso parcial"),
           ((420, 395, 755, 560), "RAS intensivo y flujo híbrido"),
           ((565, 220, 755, 380), "Cifras, pros y contras")],
    "14": [((86, 240, 470, 545), "Canal flotante cerrado, cubierta levantada"),
           ((460, 330, 755, 545), "Dónde toma el agua cada sistema"),
           ((86, 100, 440, 240), "Tres tipologías: bolsa, tanque y canal"),
           ((560, 165, 700, 240), "Cifras")],
    "15": [((86, 250, 440, 545), "Ocean Farm 1, cubierta levantada"),
           ((440, 400, 755, 545), "Havfarm 1"),
           ((440, 320, 700, 398), "En planta a la misma escala, 1:5000"),
           ((86, 195, 560, 246), "Cifras, pros, contras y Chile", 320)],
    "16": [((86, 100, 470, 530), "IMTA por capas: algas, choritos, salmón y fondo"),
           ((460, 295, 755, 552), "Nutrientes por tonelada, alga necesaria y Chile")],
    "17": [((86, 120, 560, 450), "Planta de post-smolt junto al mar"),
           ((86, 455, 755, 560), "El ciclo según el tamaño al salir al mar", 500),
           ((570, 262, 755, 450), "Los Arrayanes y si conviene")],
}
COMPLETA = (8, 8, 833, 586)


def textos(ax, n):
    tit, intro = "", []
    for t in ax.texts:
        s = t.get_text(); x, y = t.get_position()
        if s.startswith(f"LÁMINA {n} ·"):
            tit = s.split("·", 1)[1].strip()
        elif abs(x - C.X0) < 0.5 and 550 < y < 577 and t.get_color() == GRIS:
            intro.append((-y, s))
    return tit, " ".join(s for _, s in sorted(intro))


def recorte(fig, caja, dpi):
    x0, y0, x1, y1 = caja
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, facecolor="white",
                bbox_inches=Bbox([[x0 / 25.4, y0 / 25.4], [x1 / 25.4, y1 / 25.4]]), pad_inches=0)
    buf.seek(0)
    return np.asarray(Image.open(buf).convert("RGB"))


def pagina(n, tit, k, m, subt, img, caja_mm, intro=None):
    f = plt.figure(figsize=(PW / 25.4, PH / 25.4))
    ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, PW); ax.set_ylim(0, PH); ax.axis("off")
    ax.text(CX0, 261, "ATLAS DE LA SALMONICULTURA EN CHILE", fontsize=fs(2.6), color=GRIS, va="top")
    ax.text(CX1, 261, f"{k} / {m}", fontsize=fs(2.6), color=GRIS, va="top", ha="right")
    if intro is not None:
        ax.text(CX0, 254, n, fontsize=fs(11), weight="bold", color=ROJO, va="top")
        ax.text(CX0 + 26, 254, tit, fontsize=fs(5.2), weight="bold", va="top", wrap=False)
        lin = textwrap.wrap(intro, 92)
        for i, l in enumerate(lin):
            ax.text(CX0 + 26, 245 - i * 4.6, l, fontsize=fs(2.35), va="top")
        top = min(232, 245 - len(lin) * 4.6 - 5)
    else:
        ax.text(CX0, 254, f"{n} · {tit}", fontsize=fs(3.0), weight="bold", va="top")
        ax.text(CX0, 246, subt, fontsize=fs(4.4), weight="bold", va="top")
        top = 234
    ax.plot([CX0, CX1], [top + 2, top + 2], lw=0.6, color=TINTA)
    # dibujo a escala dentro de la zona
    bot = 24.0
    cw, ch = caja_mm
    esc = min((CX1 - CX0) / cw, (top - bot) / ch)
    w, h = cw * esc, ch * esc
    x = (CX0 + CX1 - w) / 2; y = bot + (top - bot - h) / 2
    im = ax.imshow(img, extent=(x, x + w, y, y + h), interpolation="antialiased", zorder=1)
    ax.set_xlim(0, PW); ax.set_ylim(0, PH)
    if intro is None and subt.startswith("Lámina completa"):
        ax.add_patch(Rectangle((x, y), w, h, fc="none", ec=TINTA, lw=0.3))
    ax.plot([CX0, CX1], [19, 19], lw=0.6, color=TINTA)
    ax.text(CX0, 16, "Bastián Pinto Gallardo · diciembre 2026", fontsize=fs(2.3), va="top")
    ax.text(CX1, 16, "Cifras con fuente en el README · [I] = interpretado", fontsize=fs(2.1), color=GRIS, va="top", ha="right")
    return f


def hacer(n, base):
    fn, nom = C.LAMINAS[n]
    fig = fn(); ax = fig.axes[0]
    tit, intro = textos(ax, n)
    cajas = RECORTES[n] + [(COMPLETA, "Lámina completa · A1, 841 × 594 mm")]
    m = len(cajas)
    carpeta = os.path.join(base, "instagram", f"c{n}"); os.makedirs(carpeta, exist_ok=True)
    pags = []
    for k, item in enumerate(cajas, 1):
        caja, subt = item[0], item[1]
        xs = item[2] if len(item) > 2 else None
        top = 190 if k == 1 else 234
        if xs:   # franja muy ancha: dos mitades apiladas
            partes = [(caja[0], caja[1], xs, caja[3]), (xs, caja[1], caja[2], caja[3])]
            cw = max(p[2] - p[0] for p in partes); gap = 10; ch = 2 * (caja[3] - caja[1]) + gap
        else:
            partes = [caja]; cw, ch = caja[2] - caja[0], caja[3] - caja[1]; gap = 0
        esc = min((CX1 - CX0) / cw, (top - 24) / ch)
        dpi = max(60, min(700, PR_DPI * esc))
        ims = [recorte(fig, p, dpi) for p in partes]
        if len(ims) == 1:
            img = ims[0]
        else:
            W = max(i.shape[1] for i in ims); g = int(gap / 25.4 * dpi)
            img = np.full((ims[0].shape[0] + ims[1].shape[0] + g, W, 3), 255, np.uint8)
            img[:ims[0].shape[0], :ims[0].shape[1]] = ims[0]
            img[ims[0].shape[0] + g:, :ims[1].shape[1]] = ims[1]
        f = pagina(n, tit, k, m, subt, img, (cw, ch), intro=intro if k == 1 else None)
        f.savefig(os.path.join(carpeta, f"{n}_{k}.png"), dpi=IG_DPI, facecolor="white")
        buf = io.BytesIO(); f.savefig(buf, format="png", dpi=PR_DPI, facecolor="white"); plt.close(f)
        buf.seek(0); pags.append(Image.open(buf).convert("RGB"))
    plt.close(fig)
    pags[0].save(os.path.join(base, "instagram", f"atlas_c{n}_vertical.pdf"), save_all=True, append_images=pags[1:],
                 resolution=PR_DPI, quality=85)
    print("lámina", n, "vertical lista:", m, "páginas", flush=True)


if __name__ == "__main__":
    base = sys.argv[1]
    nums = sys.argv[2:] or sorted(RECORTES)
    for n in nums:
        hacer(n, base)
