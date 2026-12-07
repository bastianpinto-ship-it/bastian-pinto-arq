# Chile Environmental Atlas — edición pública

Autor: Bastián Pinto Gallardo. Derivado de la tesis «Infraestructura regenerativa: Pontón mitigador como solución basada en el sistema multitrófico para la salmonicultura de Aysén».

Node 26.13.1/npm 11.20 probados. Ejecutar npm ci, npm run dev. Abrir la URL de Vite. La edición pública y sus datasets están incluidos; no requiere Excel ni Python. npm run typecheck, npm test, npm run lint, npm run build. La compilación auditada queda en dist-public/. Para actualizar el sitio, copiar su contenido a ../atlas/ y revisar nuevamente privacidad y navegador.

.env.public activa el explorador agregado. El código privado se conserva en la instalación original y nunca se carga en el build público. La versión pública no tiene fichas identificables ni recuentos únicos de establecimientos por filtro, porque requerirían códigos no autorizados.

Ver docs/METHODOLOGY.md y docs/DATA_DICTIONARY.md. No atribuir licencia abierta a los datos de terceros.
