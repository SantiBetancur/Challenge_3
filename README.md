# Challenge 3 — Inteligencia Geo-Temporal y de Redes

**Optimización de Activos Críticos: TechLogistics S.A.**

Análisis multicapa (series de tiempo, procesamiento de señales, grafos y geoespacial) sobre las
redes de telemetría agrícola y energética de TechLogistics S.A., siguiendo la metodología
CRISP-DM.

Maestría en Ciencia de los Datos — Universidad EAFIT — Periodo 2026-1
Curso: Análisis de Datos Avanzado / Series de Tiempo · Docente: Jorge Iván Padilla-Buriticá

**Autores:** Santiago Betancur · Santiago Acevedo Urrego · Jerónimo Acosta Acevedo

---

## Contexto del problema

TechLogistics S.A. opera dos redes georreferenciadas cuyos datos estaban desconectados entre sí.
La junta directiva necesita entender tres cosas: cómo se propaga el ruido en la red de sensores
(**grafos**), dónde se localizan los puntos críticos (**geoespacial**) y cuál es el pronóstico de
carga (**series de tiempo**). El análisis integra las tres dimensiones sobre 4.000 registros
(2.000 por dataset) en sus versiones limpia y contaminada con ruido AWGN.

## Entregables

| Archivo | Descripción |
| --- | --- |
| [`geoReference.ipynb`](geoReference.ipynb) | Notebook con el análisis completo, documentado celda a celda y ejecutado de principio a fin. |
| [`Informe_Tecnico_Challenge3.pdf`](Informe_Tecnico_Challenge3.pdf) | Informe ejecutivo (10 pág.) que responde las tres preguntas de negocio con evidencia gráfica. |
| [`informe/`](informe/) | Scripts que generan el PDF y las figuras a partir del notebook. |

## Estructura del repositorio

```
Challenge_3/
├── geoReference.ipynb              # Análisis completo (Fases 1 a 4)
├── Informe_Tecnico_Challenge3.pdf  # Informe técnico ejecutivo
├── requirements.txt                # Dependencias
├── data/
│   ├── agro_clean.csv              # Sensores agrícolas (Oriente Antioqueño)
│   ├── agro_noise.csv              # Versión contaminada con AWGN + jitter GPS
│   ├── ener_clean.csv              # Red eléctrica nacional
│   └── ener_noise.csv              # Versión contaminada
├── guidelines/                     # Enunciado, checklist y diccionario de datos
└── informe/
    ├── exportar_figuras.py         # Exporta las figuras Plotly del notebook a PNG
    ├── generar_informe.py          # Construye el PDF con ReportLab
    ├── generar_informe_extenso.py  # Variante extendida (cubre las 5 tareas y la auto-evaluación)
    └── figuras/                    # Figuras exportadas (15 PNG)
```

## Contenido del análisis

### Fase 1 — Data Understanding y geo-visualización

- **Tarea 1 · Exploración geo-temporal.** Mapa `scatter_mapbox` de los sensores con el NDVI
  (`Agro_5`) codificado en color y la Humedad (`Agro_1`) en tamaño, más una segmentación por
  K-Means para contrastar zonas.
- **Tarea 2 · Estacionariedad y windowing.** Test ADF sobre las diez series de energía, media y
  varianza móviles con ventana de 50 registros, y diagnóstico de *drift* contra *random walk*
  para el Costo del Gas (`Ener_5`).

### Fase 2 — Procesamiento de señales y filtrado

- **Tarea 3 · Análisis espectral.** Densidad espectral de potencia por el método de Welch y
  espectrogramas STFT de `Ener_4` (generación eólica), comparando *clean* contra *noise* para
  localizar la banda del ruido inyectado.
- **Tarea 4 · Filtrado y reconstrucción.** Filtro Butterworth de paso bajo (orden 4, fase cero
  con `filtfilt`) sobre `Agro_3_noise`, evaluado por RMSE y por su efecto en la capacidad
  predictiva de un modelo con rezago.

### Fase 3 — Análisis de grafos y topología

- **Tarea 5 · Red de sensores y subestaciones.** Grafo dirigido ponderado en NetworkX a partir de
  `Source_Node` y `Target_Node`, centralidades de grado e intermediación, visualizaciones con
  *spring layout* y bipartita, e identificación del nodo cuello de botella.

### Fase 4 — Modelado y toma de decisiones

- **P1 · Causalidad y redes.** Test de causalidad de Granger entre el Factor de Potencia
  (`Ener_10`) y el Voltaje (`Ener_9`), e implicaciones de un fallo en el nodo más central.
- **P2 · Optimización geo-agrónoma.** Filtrado diferenciado por variable según su espectro y
  contraste de la hipótesis NDVI contra pendiente, con la recomendación de inversión hídrica.
- **P3 · Analítica predictiva.** Modelo ARIMAX para la Demanda (`Ener_1`) con la Temperatura y la
  centralidad del nodo como variables exógenas, comparando AIC y BIC.

## Resultados principales

- **El riesgo de red es sistémico.** El nodo **119** concentra la mayor centralidad de salida de
  la red energética (0,71; 120 lecturas). Dado que el Factor de Potencia Granger-causa al Voltaje
  con un rezago de 4 a 5 pasos (p = 0,019), un fallo allí se propagaría a la mayoría de
  subestaciones aguas abajo, sin rutas redundantes que lo absorban.
- **La hipótesis agronómica del briefing no se sostiene.** No hay relación entre el NDVI bajo y la
  varianza del viento usada como proxy de pendiente (r = 0,027; p = 0,926), y el resultado se
  confirma contra los datos limpios de referencia (r = 0,047; p = 0,873).
- **La centralidad no predice la demanda.** Añadirla al ARIMAX mejora el AIC en apenas 0,50
  puntos (8.565,30 → 8.564,79), por debajo del umbral convencional de 2 unidades para considerar
  preferible un modelo; el BIC empeora en 5,10 y el coeficiente no es significativo (p = 0,118).
  El resultado solo es fiable forzando la convergencia del optimizador: con el `maxiter` por
  defecto de `statsmodels` los ajustes no convergen y el AIC aparenta empeorar en 5,23.
- **El filtrado sí mejora la predicción.** En `Agro_3` el RMSE cayó un 72,5% y el R² de prueba
  subió de 0,889 a 0,990.
- **`Ener_5` es un random walk con drift** (incremento medio 0,01056; t = 4,66), por lo que un
  modelo sin término de drift subestimaría sistemáticamente el costo futuro del gas.

### Nota metodológica sobre la *betweenness centrality*

Ambas redes resultaron ser **bipartitas de un solo salto**: toda arista va directamente de un
emisor a un receptor, sin nodos de tránsito. En esa topología la *betweenness centrality* de todo
nodo es matemáticamente **cero**, no porque los nodos sean irrelevantes, sino porque no existen
caminos entre terceros que puedan atravesarlos. Reportar "el nodo de mayor intermediación" sería
aquí un sinsentido estadístico, por lo que se sustituyó por la **centralidad y fuerza de salida**,
que sí discrimina en grafos de un solo salto y mide directamente el volumen de telemetría
concentrado. El criterio se documenta explícitamente en el notebook y en el informe.

## Reproducción

Requiere Python 3.11 o superior.

```bash
python -m venv .venv
```

```bash
pip install -r requirements.txt
```

Ejecutar el análisis completo:

```bash
jupyter nbconvert --execute --inplace geoReference.ipynb
```

Regenerar el informe técnico (requiere el notebook ya ejecutado):

```bash
python informe/exportar_figuras.py && python informe/generar_informe.py
```

Las figuras del informe se exportan directamente de los outputs guardados del notebook, de modo
que no puede haber divergencia entre el código y la evidencia presentada.

## Stack técnico

`pandas` · `numpy` · `scipy` — manipulación y procesamiento de señales
`statsmodels` — ADF, causalidad de Granger, ARIMA/ARIMAX
`scikit-learn` — K-Means y modelos de regresión de referencia
`networkx` — construcción del grafo y métricas de centralidad
`plotly` — visualización interactiva y mapas

