# Carbono orgánico del suelo (COS) en la cuenca del Aguaytía, 2013–2025

Código de la tesis **"Estimación del almacén del carbono orgánico del suelo y su relación con el cambio de uso en la cuenca Aguaytía"**, Diego Alberto Pérez Mosquera, Universidad Nacional Agraria La Molina (UNALM).

El stock de COS de 0 a 100 cm se modela con **Random Forest** en Google Earth Engine (GEE), con predictores de Landsat 8/9, índices espectrales y topografía (12 variables). El modelo se valida con validación cruzada dejando uno fuera (LOOCV). Luego se generan mapas anuales de 2013 a 2025 y se relacionan con la cobertura de **MapBiomas Perú (Colección 4)**.

## Contenido

| Archivo | Descripción |
|---|---|
| `notebooks/COS_Aguaytia_modelo_final.ipynb` | Flujo completo en Google Colab: datos, predictores, LOOCV y modelo nulo, ajuste de hiperparámetros, intervalos de predicción al 90 %, comparación Bosque vs Área agropecuaria, modelo final, serie anual 2013–2025 sobre el área común, incertidumbre y exportación de mapas. |
| `rothc/rothc_armonizar_2013.py` | Armonización temporal del COS (0–30 cm) al año 2013 con el modelo RothC. Lee `ROTHLISTO-1.csv` (suelos y aportes de C) y `ROTHLISTO-2.csv` (clima mensual), que no se publican, y genera `COS_armonizado_2013.csv`. |
| `gee/extraer_mapbiomas_perfiles.js` | Script para el Code Editor de GEE que extrae la clase de MapBiomas en los perfiles de suelo. |
| `exploratorio/salidas_proxy_colab.txt` | Salidas de la fase exploratoria (modelos alternativos no adoptados: 13 variables con LAI, modelos espectrales, Gradient Boosting y SVR). Sus valores no coinciden con los del modelo final. |
| `datos/perfiles_PLANTILLA.csv` | Estructura (solo encabezados) del archivo de perfiles que usa el código. |

## Datos

Los 40 perfiles de suelo provienen de estudios de terceros, por lo que **no se publican en este repositorio**. Se pueden solicitar al autor. El archivo `perfiles.csv` debe tener estas columnas:

| Columna | Descripción |
|---|---|
| `id`, `fuente`, `anio_muestreo` | Identificador del perfil, estudio de origen y año de muestreo |
| `lon`, `lat` | Coordenadas geográficas (WGS84) |
| `S030_med`, `S100_med` | Stock medido de COS de 0–30 y 0–100 cm (Mg C ha⁻¹) |
| `S030_h`, `S100_h` | Stock armonizado a 2013 con RothC (Mg C ha⁻¹) |
| `mb2021_tesis` | Clase MapBiomas 2021 asignada en la tesis |

Las imágenes Landsat, el SRTM y MapBiomas se leen directamente desde los catálogos públicos de GEE. El límite de la cuenca se carga desde un asset de GEE (`projects/irazola/assets/CUENCAAGUAYTIA`). Para reproducir el flujo, reemplace esa ruta por un asset propio con el límite de la cuenca del Aguaytía.

## Cómo ejecutarlo

1. Abra el notebook en [Google Colab](https://colab.research.google.com/) y cambie el proyecto de GEE en la celda 1 (`ee.Initialize(project=...)`).
2. Ejecute todas las celdas. En la celda 2 se pedirá subir `perfiles.csv`.
3. Las tablas se guardan en `salidas/`, y los mapas GeoTIFF se exportan a Google Drive (revise la pestaña *Tasks* de GEE).

Requisitos: cuenta de Google Earth Engine; en Colab también `earthengine-api`, `scikit-learn`, `pandas`, `numpy`, `scipy`, `matplotlib` y `quantile-forest`.

## Cómo citar

Pérez Mosquera, D. A. (2026). *COS-Aguaytia: código para la estimación del carbono orgánico del suelo en la cuenca del Aguaytía mediante Random Forest* (Versión 1.0) [Software]. Zenodo. https://doi.org/10.5281/zenodo.XXXXXXX

## Licencia

Código bajo licencia MIT (ver `LICENSE`).
