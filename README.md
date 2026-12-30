# Bastián Pinto ARQ

Portafolio de **Bastián Pinto Gallardo**: arquitectura, investigación territorial y visualización de datos.

[![Mar concesionado · Maqueta 02](proyectos/mar-concesionado/portada.jpg)](proyectos/mar-concesionado/Mar_concesionado_02_libro.pdf)

**[Mar concesionado · Abrir libro en PDF](proyectos/mar-concesionado/Mar_concesionado_02_libro.pdf)** · Los Lagos, Aysén y Magallanes · 33 páginas · Santiago, 2026.

[![Síntesis del atlas de la salmonicultura](proyectos/atlas-salmonicultura/img/sintesis.jpg)](proyectos/atlas-salmonicultura/)

- **[Atlas de la salmonicultura en Chile](proyectos/atlas-salmonicultura/)** · 18 láminas, modelo Rhino, fuentes y código Python.
- **Chile Environmental Atlas**: atlas interactivo con seis láminas, mapas, filtros, series e hipótesis IMTA, derivado de la tesis «Infraestructura regenerativa: Pontón mitigador como solución basada en el sistema multitrófico para la salmonicultura de Aysén».
- **Cerrillos · Space Syntax**: [cuatro láminas de investigación urbana](proyectos/cerrillos-space-syntax/), en español e inglés, con PNG y PDF descargables.
- **Manual de Space Syntax — Cerrillos**: enlace al repositorio académico existente. Aplicación del caso en construcción.

Sitio: https://bastianpinto-ship-it.github.io/bastian-pinto-arq/

## [Investigación escrita](https://bastianpinto-ship-it.github.io/bastian-pinto-arq/investigacion/) · EN DESARROLLO

- [La desigualdad suspendida en el aire](https://bastianpinto-ship-it.github.io/bastian-pinto-arq/investigacion/textos/desigualdad.html) · Espacio público · Santiago · **EN DESARROLLO**
- [Santiago traducido](https://bastianpinto-ship-it.github.io/bastian-pinto-arq/investigacion/textos/lastarria.html) · Historia urbana · Lastarria · **EN DESARROLLO**
- [Villa Frei para armar](https://bastianpinto-ship-it.github.io/bastian-pinto-arq/investigacion/textos/villa-frei.html) · Vivienda colectiva · CORVI · **EN DESARROLLO**
- [Del mapa a la fachada](https://bastianpinto-ship-it.github.io/bastian-pinto-arq/investigacion/textos/campus.html) · Space Syntax · Estación Central · **EN DESARROLLO**
- [Entre la pasarela y el cultivo](https://bastianpinto-ship-it.github.io/bastian-pinto-arq/investigacion/textos/ponton.html) · Arquitectura acuícola · IMTA · **EN DESARROLLO**

## Capturas

![Los canales de Aysén](assets/atlas-aysen.png)
![Tiempo productivo](assets/atlas-tiempo.png)
![Imaginar la regeneración](assets/atlas-imta.png)

## Desarrollo local

La portada es HTML/CSS sin dependencias de ejecución. Servir la raíz con un servidor estático, por ejemplo `python -m http.server 5180 --bind 127.0.0.1`. Abrir http://127.0.0.1:5180/.

La aplicación React está compilada en atlas/. Código y preparación pública reproducible en atlas-src/; consultar su README. El sitio usa rutas relativas y navegación hash en el atlas para funcionar en GitHub Pages bajo /bastian-pinto-arq/.

## Límites y privacidad

La publicación fue autorizada por el autor el 7 de diciembre de 2026 para agregados geográficos a 0,01° y polígonos de Chacabuco. No incluye originales, RUT, titulares ni identificadores fuente. El redondeo no garantiza anonimato estadístico. La exportación está limitada a los agregados públicos.

23.971 declaraciones de 2020 no equivalen a empresas, contaminación, emisiones ni infracciones. Cantidades industriales sin validar; CRS inferidos. Las concesiones ACS no tienen coordenadas individuales ni cruce validado con VU. Series históricas y factores IMTA pendientes de validación independiente. La lámina 05 está pendiente del pontón real. Programa y universidad exactos pendientes de confirmación.

No se asigna una licencia abierta a la tesis ni a los datos de terceros. Natural Earth es dominio público; fuentes IBM Plex bajo SIL OFL, licencias conservadas en assets/licenses/ y atlas-src/docs/licenses/.

## Estructura

- index.html, style.css: portada editorial adaptable.
- proyectos/chile-environmental-atlas/: caso de estudio.
- atlas/: compilación pública auditada; nunca sustituirla por el build privado.
- atlas-src/: código React y los únicos datasets autorizados.

## English summary

Research portfolio by Bastián Pinto Gallardo, connecting architecture, territorial analysis and information design. The Chile Environmental Atlas derives from a master's thesis on regenerative infrastructure and an IMTA mitigation pontoon for salmon aquaculture in Aysén, Chile. The public edition contains authorized spatial aggregates, with explicit scientific limitations and no original identifiers or source workbooks.

## Cerrillos · láminas v3

Publicación de los ocho PNG y dos PDF finales autorizada por el autor el 8 de diciembre de 2026. Datos GIS, originales y archivos de trabajo privados excluidos. Investigación preliminar con efecto borde; atribución de cuatro avenidas del ranking pendiente de revisión. [Alcance y descargas](proyectos/cerrillos-space-syntax/README.md).
