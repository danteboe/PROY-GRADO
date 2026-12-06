# Sistema de analítica y visualización de la participación estudiantil en internacionalización

Proyecto de grado — Ingeniería de Sistemas y Computación, Universidad de los Andes.
Autor: Juan David Torres Albarracín.

Este repositorio contiene el desarrollo de una herramienta de analítica de datos
para la Oficina de Internacionalización, siguiendo la metodología **CRISP-DM**
combinada con prácticas iterativas de desarrollo de software. El artículo estudia
la movilidad internacional registrada entre 1998 y el primer semestre de 2026,
con énfasis en pregrado. El corte del tablero es del 11 de noviembre de 2026.

## Trabajo de grado

- [Artículo en PDF](latex/informe_proyecto.pdf) y [fuente LaTeX](latex/informe_proyecto.tex)
- [Presentación de resultados](presentation/Internacionalizacion_FINAL.pptx.pdf)

Para compilar desde la raíz del repositorio, ejecutar
`tectonic latex/informe_proyecto.tex`. Las figuras vectoriales están incluidas.
La compilación no requiere los archivos institucionales. Tectonic puede necesitar
conexión la primera vez para descargar los paquetes de LaTeX.

Para comprobar los resultados del artículo con el cubo versionado, ejecutar
`node latex/verificar_resultados.mjs` con Node.js 18 o posterior. Esta prueba
usa las funciones del Explorador y contrasta las 350 celdas de tasas anuales
con el bloque histórico. Para regenerar los cuatro gráficos, ejecutar
`python latex/figuras_articulo.py` con ReportLab instalado. El avance previo
a la primera movilidad procede de las diapositivas 18 y 19 y no se puede
reconstruir con el cubo agregado.

## Estructura del repositorio

```
PROY-GRADO/
├── data/                  # Fuentes anonimizadas (NO versionadas — ver .gitignore)
├── data_processed/        # Datasets analíticos generados por el pipeline (NO versionados)
├── src/                   # Código fuente reproducible del pipeline
│   ├── config.py          # Rutas, constantes y catálogos
│   ├── utils.py           # Utilidades (encoding, perfilamiento, E/S)
│   ├── internationalization.py  # Definición de la señal de internacionalización
│   └── build_dataset.py   # Pipeline de integración y construcción del dataset analítico
├── notebooks/             # Notebooks ejecutados y documentados (una etapa por notebook)
│   ├── 01_inventario_fuentes.ipynb        # Semana 5
│   ├── 02_calidad_datos.ipynb             # Semana 6
│   ├── 03_preparacion_dataset.ipynb       # Semanas 7-8
│   ├── 04_eda_univariado_bivariado.ipynb  # Semana 8
│   ├── 05_eda_internacionalizacion.ipynb  # Semana 9
│   ├── 06_comparativo_inferencial.ipynb   # Diferencias entre grupos
│   ├── 07_historico_evolucion.ipynb       # Composición y tasas de inicio
│   └── 08_clustering_participantes.ipynb  # Perfiles de participantes
├── reports/
│   ├── figures/           # Figuras generadas (PNG) usadas en los notebooks y el informe
│   └── tables/            # Tablas intermedias (CSV)
├── docs/                  # Documentos de etapa (requerimientos, diccionario, calidad)
├── dashboard/             # Dashboard web interactivo (React + Vite + Recharts)
│   ├── public/data.json   # Cubo agregado generado por src/export_dashboard.py
│   └── src/               # Código de la aplicación (componentes, lógica de filtros)
├── latex/                 # Artículo, PDF, figuras y verificación de resultados
├── presentation/          # Presentación de resultados
└── requirements.txt
```

## Dashboard interactivo

El producto principal es un dashboard descriptivo y exploratorio que permite
filtrar la participación por diez dimensiones categóricas y siete numéricas.
El Explorador responde a la selección. La pestaña Insights conserva los
universos originales de los análisis comparativos, temporales y de perfiles.

```bash
# 1. Generar el cubo de datos agregado (desde el dataset analítico)
python -m src.export_dashboard

# 2. Instalar dependencias y ejecutar en modo desarrollo
cd dashboard
npm install
npm run dev          # servidor local de desarrollo

# 3. Construir la versión estática desplegable
npm run build        # genera dashboard/dist/
```

El dashboard es **sin servidor**: todo el filtrado y la agregación ocurren en el
navegador sobre un cubo de conteos. Las secciones 3 a 5 del artículo describen
el diseño, la implementación y la validación.

## Reproducibilidad

1. Instalar dependencias:

   ```bash
   pip install -r requirements.txt
   ```

2. Colocar las fuentes `.parquet` en `data/` (no se versionan por privacidad y tamaño).

3. Ejecutar el pipeline de construcción del dataset analítico:

   ```bash
   python -m src.build_dataset
   ```

   Esto genera `data_processed/dataset_analitico_estudiante.parquet` y
   artefactos intermedios.

4. Ejecutar los notebooks en orden (01 → 08). Cada notebook es autocontenido:
   reconstruye o carga los artefactos que necesita a partir del pipeline.

## Trazabilidad de decisiones

Todas las decisiones metodológicas relevantes (definición de la señal de
internacionalización, tratamiento de valores faltantes, variables descartadas,
prevención de *data leakage*, etc.) quedan registradas en los notebooks y,
de forma consolidada, en el informe LaTeX (`latex/informe_proyecto.tex`),
que es el documento principal del proyecto.

## Privacidad

Las fuentes institucionales y los archivos Parquet derivados **no se versionan**.
El cubo del tablero omite identificadores directos, pero contiene combinaciones
de atributos con una sola persona. Antes de ampliar el acceso se deben revisar
los permisos y el tratamiento de celdas pequeñas (sección 7.2 del artículo).
