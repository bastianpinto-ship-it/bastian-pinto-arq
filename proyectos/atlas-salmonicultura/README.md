# Atlas de la salmonicultura en Chile

La industria del salmón en Chile dibujada por componente, desde la ova hasta el contenedor refrigerado, y comparada con los sistemas de producción que existen o se prueban. 17 láminas A1 y una portada, en dibujo técnico de línea.

![Portada e índice](img/portada_indice.jpg)

**Autor:** Bastián Pinto Gallardo, arquitecto, Magíster Integrado en Diseño Arquitectónico (USACH). El atlas amplía mi tesis sobre un pontón mitigador IMTA en Aysén mediante dibujos y modelos de la infraestructura productiva.

**Dossier completo (PDF, 18 láminas):** [atlas_salmonicultura_chile_liviano.pdf](pdf/atlas_salmonicultura_chile_liviano.pdf)

![Engorda en mar: un centro de cultivo por capas](img/engorda_mar.jpg)

## Índice

| N.º | Lámina | Qué muestra |
|---|---|---|
| 00 | [Portada e índice](img/laminas/atlas_c00_portada_indice.jpg) | El fiordo como síntesis y el índice de láminas |
| 01 | [Ovas y alevines](img/laminas/atlas_c01_ovas_alevines.jpg) | Sala de incubación, gabinete de 8 bandejas, de la ova al alevín |
| 02 | [Agua dulce y RAS · smolt](img/laminas/atlas_c02_agua_dulce_ras.jpg) | Nave post-smolt, lazo de tratamiento RAS y jaulas en lago |
| 03 | [Alimento](img/laminas/atlas_c03_alimento.jpg) | Planta de alimento, pontón de alimentación y ruta del pellet |
| 04 | [Engorda en mar](img/laminas/atlas_c04_engorda_mar.jpg) | Un centro de cultivo por capas: superficie, redes, fondeo y fondo |
| 05 | [Embarcaciones](img/laminas/atlas_c05_embarcaciones.jpg) | Wellboat en despiece y la flota a escala común |
| 06 | [Cosecha y proceso](img/laminas/atlas_c06_cosecha_proceso.jpg) | Planta de proceso y la línea paso a paso |
| 07 | [Logística y exportación](img/laminas/atlas_c07_logistica_exportacion.jpg) | Contenedor refrigerado, cadenas de frío y mercados |
| 08 | [Servicios y mortalidad](img/laminas/atlas_c08_servicios_mortalidad.jpg) | Extracción de mortalidad, ensilaje y ciclo de las redes |
| 09 | [Regulación y territorio](img/laminas/atlas_c09_regulacion_territorio.jpg) | Las capas que ordenan el mar y la vida de una concesión |
| 10 | [Sistemas de producción](img/laminas/atlas_c10_sistemas_produccion.jpg) | Seis formas de criar un salmón, comparadas |
| 11 | [Síntesis](img/laminas/atlas_c11_sintesis.jpg) | Todos los componentes en un fiordo, ligados a sus láminas |
| 12 | [Catálogo de piezas](img/laminas/atlas_c12_catalogo.jpg) | Las 19 piezas a una escala común |
| 13 | [RAS y sistemas en tierra](img/laminas/atlas_c13_ras_tierra.jpg) | Cuatro grados de recirculación y una granja en tierra |
| 14 | [Semicerrado en mar](img/laminas/atlas_c14_semicerrado_mar.jpg) | Canal flotante cerrado y dónde toma el agua cada sistema |
| 15 | [Offshore](img/laminas/atlas_c15_offshore.jpg) | Ocean Farm 1 y Havfarm 1, comparados en planta |
| 16 | [IMTA](img/laminas/atlas_c16_imta.jpg) | Especies que aprovechan los residuos del salmón |
| 17 | [Híbrido post-smolt](img/laminas/atlas_c17_hibrido_postsmolt.jpg) | Más tiempo en tierra, menos en el mar |

![Síntesis: la salmonicultura en un fiordo](img/sintesis.jpg)

![RAS y sistemas en tierra](img/ras_tierra.jpg)

![IMTA](img/imta.jpg)

## Método

- Modelo 3D en metros, por capas (`modelo/balsas_jaula_chile.3dm`, Rhino), y láminas generadas con código propio en Python (`codigo/`): un dibujante axonométrico de línea, con fichas, cifras y un índice de códigos (AD.01, JA.01, EM.01…) que liga cada pieza a su ficha.
- Cada cifra lleva su fuente en la lámina y en [FUENTES.md](FUENTES.md). Lo que no tiene fuente directa se marca **[I]** (interpretado): disposiciones, distancias y medidas que se dedujeron de las fuentes.
- Las escalas numéricas escritas en las láminas corresponden a la lámina A1 original; en esta diagramación valen las barras gráficas.
- El fiordo de la síntesis es genérico [I]. El mapa de regiones usa Natural Earth (dominio público).

## Regenerar

Requiere Python 3 con `numpy`, `matplotlib`, `pillow` y `rhino3dm`, y la fuente Inter.

```
python codigo/atlas_nuevo.py .
```

Las láminas salen en `atlas_nuevo/`. El modelo .3dm se rehace con `salmoneras.py`, `lamina_jaula30.py`, `industria.py` y `atlas_3dm.py`, en ese orden.

## Licencia

El autor aún no ha definido una licencia de reutilización.

