# Diccionario de la edición pública

explorer.json: version=1, step=0,01 grados, dimensions en orden fijo, labels diccionario categórico, groups matriz compacta. Cada grupo: [longitud*100, latitud*100, recuento, índices de ocho atributos, alerta booleana]. Atributos: region, comuna, ciiu4, rubro, tratamient, eliminacio, ler, region_tra. No contiene IDs originales ni cantidades.

acsRegions: pares región/recuento de códigos centro en fuente privada. series: aquaculture, salmon, isa, con year y value; vacíos conservados null, organic y nutrients son estimaciones originales no mediciones.

laminas.json: nat/south/ays son agregados espaciales; southView/aysView son recortes de visualización; pol centros representativos provisionales, no centroides certificados; chacabuco anillos originales autorizados con surface de unidad pendiente; chl contexto Natural Earth; ser series; meta controles y agregados.

authorization.json: alcance, fecha, restricciones y hashes SHA-256 de los únicos datasets permitidos. build verifica hashes, campos prohibidos y ausencia de data/local.
