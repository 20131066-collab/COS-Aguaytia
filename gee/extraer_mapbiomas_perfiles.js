// Extrae la clase MapBiomas Peru (Coleccion 4) en los 40 perfiles de la tesis.
// Pegar en https://code.earthengine.google.com y pulsar Run; luego, en la pestana Tasks, ejecutar la exportacion.
// Los 40 perfiles NO se publican (datos de terceros; disponibles a solicitud del autor).
// Suba perfiles.csv como asset de tabla en GEE (columnas lon/lat como coordenadas) y
// reemplace la ruta siguiente por la de su asset.
var perfiles = ee.FeatureCollection('projects/TU_PROYECTO/assets/perfiles_cos');

var mb = ee.Image('projects/mapbiomas-public/assets/peru/collection4/mapbiomas_peru_collection4_coverage_v1');
var bandas = ['classification_2009','classification_2013','classification_2014',
              'classification_2016','classification_2021','classification_2025'];
var muestras = mb.select(bandas).sampleRegions({
  collection: perfiles, scale: 30, geometries: false, tileScale: 4
});

print('Perfiles muestreados (deben ser 40):', muestras.size());
print('Clases 2013:', muestras.aggregate_histogram('classification_2013'));
print(muestras.limit(5));

Export.table.toDrive({
  collection: muestras,
  description: 'mapbiomas_perfiles_2013',
  fileFormat: 'CSV',
  selectors: ['id','fuente','anio_muestreo','mb2021_tesis'].concat(bandas)
});
