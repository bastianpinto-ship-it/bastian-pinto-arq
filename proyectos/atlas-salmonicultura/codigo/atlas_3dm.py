#!/usr/bin/env python3
"""Agrega al .3dm las piezas nuevas del atlas (capa 30_atlas_componentes).

Uso: python atlas_3dm.py <carpeta salmoneras>
Orden: salmoneras.py -> lamina_jaula30.py -> industria.py -> atlas_3dm.py
Piezas: AD.01 sala de incubación, AD.02 sala de alevinaje, AL.01 planta de alimento,
MT.01 ensilaje masivo, LG.01 contenedor refrigerado; en una fila en y = -600 m. [I] formas.
"""
import os, sys
import numpy as np
import rhino3dm as r3

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import componentes as C

BASE = sys.argv[1]
RUTA = os.path.join(BASE, "balsas_jaula_chile.3dm")
CAPA, CAPA_TXT = "30_atlas_componentes", "31_atlas_textos"

PIEZAS = [("AD.01 Sala de incubación (esquema)", lambda: C.sala_incubacion(techo=False)),
          ("AD.02 Sala de alevinaje (esquema)", C.sala_alevinaje),
          ("AL.01 Planta de alimento, línea de extrusión (esquema)", C.planta_alimento),
          ("MT.01 Plataforma de ensilaje masivo (esquema)", C.ensilaje_masivo),
          ("LG.01 Contenedor refrigerado 40' HC con carga", lambda: C.reefer())]

m = r3.File3dm.Read(RUTA)
nombres = [m.Layers[i].Name for i in range(len(m.Layers))]
if CAPA in nombres:
    sys.exit("El .3dm ya tiene la capa del atlas: regenera desde salmoneras.py antes de correr este script.")
idx = {}
for (n, col) in ((CAPA, (120, 120, 120)), (CAPA_TXT, (0, 0, 0))):
    ly = r3.Layer(); ly.Name = n; ly.Color = (*col, 255); m.Layers.Add(ly); idx[n] = len(m.Layers) - 1

x0, n_mallas = 0.0, 0
for (nombre, fn) in PIEZAS:
    n0 = len(C.I.OBJS); fn(); nuevos = C.I.OBJS[n0:]; del C.I.OBJS[n0:]
    P = np.vstack([np.asarray(o[2], float) for o in nuevos]); mn, mx = P.min(axis=0), P.max(axis=0)
    off = np.array([x0 - mn[0], -600.0 - mn[1], 0.0])
    for (_, nom, V, F, col) in nuevos:
        me = r3.Mesh()
        for v in np.asarray(V, float) + off:
            me.Vertices.Add(float(v[0]), float(v[1]), float(v[2]))
        for f in F:
            if len(f) == 4:
                me.Faces.AddFace(*map(int, f))
            else:
                for i in range(1, len(f) - 1):
                    me.Faces.AddFace(int(f[0]), int(f[i]), int(f[i + 1]))
        me.Normals.ComputeNormals(); me.Compact()
        at = r3.ObjectAttributes(); at.LayerIndex = idx[CAPA]; at.Name = f"{nombre.split()[0]} · {nom}"
        m.Objects.AddMesh(me, at); n_mallas += 1
    at = r3.ObjectAttributes(); at.LayerIndex = idx[CAPA_TXT]
    m.Objects.AddTextDot(nombre, r3.Point3d(x0, -600.0 - 12.0, 0.0), at)
    x0 += (mx[0] - mn[0]) + 40.0

m.Write(RUTA, 7)
print("mallas del atlas:", n_mallas)
