# -*- coding: utf-8 -*-
"""Genera el Informe Técnico (PDF) del Challenge 3.

Informe breve centrado en las tres preguntas de negocio de la Fase 4, con
diseño sobrio: sin cuadros de color ni líneas separadoras decorativas.

Uso (desde la raíz del repositorio):
    python informe/exportar_figuras.py     # 1) exporta las figuras del notebook
    python informe/generar_informe.py      # 2) construye el PDF

Salida: Informe_Tecnico_Challenge3.pdf (raíz del repositorio)

Nota: se evitan los caracteres Unicode que las fuentes Type1 estándar de
ReportLab no incluyen (flechas, aproximado, letras griegas); se usan
equivalentes ASCII o marcado XML (<super>, <sub>).
"""
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
    PageTemplate, Paragraph, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "informe" / "figuras"
PDF_PATH = ROOT / "Informe_Tecnico_Challenge3.pdf"

INK = colors.HexColor("#111111")
SOFT = colors.HexColor("#5F5F5F")
HAIRLINE = colors.HexColor("#BFBFBF")

PAGE_W, PAGE_H = A4
MARGIN = 2.4 * cm
CONTENT_W = PAGE_W - 2 * MARGIN

# --------------------------------------------------------------------------
# Estilos: jerarquía por tamaño y peso, sin color
# --------------------------------------------------------------------------
ss = getSampleStyleSheet()

st_title = ParagraphStyle("TitleBig", parent=ss["Title"], fontName="Helvetica-Bold",
                          fontSize=22, leading=27, textColor=INK, spaceAfter=8)
st_subtitle = ParagraphStyle("SubTitle", parent=ss["Title"], fontName="Helvetica",
                             fontSize=13, leading=18, textColor=SOFT, spaceAfter=2)
st_cover = ParagraphStyle("Cover", parent=ss["Normal"], fontName="Times-Roman",
                          fontSize=10.5, leading=16, alignment=TA_CENTER, textColor=SOFT)
st_h1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold",
                       fontSize=13.5, leading=17, textColor=INK,
                       spaceBefore=18, spaceAfter=7)
st_h2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold",
                       fontSize=10.3, leading=13.5, textColor=INK,
                       spaceBefore=12, spaceAfter=4)
st_body = ParagraphStyle("Body", parent=ss["Normal"], fontName="Times-Roman",
                         fontSize=10.3, leading=14.6, alignment=TA_JUSTIFY,
                         spaceAfter=7, textColor=INK)
st_quest = ParagraphStyle("Quest", parent=st_body, fontName="Times-Italic",
                          textColor=SOFT, leftIndent=12, spaceAfter=9)
st_bullet = ParagraphStyle("Bullet", parent=st_body, leftIndent=15, bulletIndent=4,
                           spaceAfter=4)
st_caption = ParagraphStyle("Caption", parent=ss["Normal"], fontName="Times-Italic",
                            fontSize=8.5, leading=11.5, alignment=TA_CENTER,
                            textColor=SOFT, spaceBefore=4, spaceAfter=12)
st_tbl = ParagraphStyle("Tbl", parent=ss["Normal"], fontName="Times-Roman",
                        fontSize=8.8, leading=11.6, textColor=INK)
st_tbl_h = ParagraphStyle("TblH", parent=st_tbl, fontName="Helvetica-Bold", fontSize=8.3)

story = []


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def h1(text):
    story.append(Paragraph(text, st_h1))


def h2(text):
    story.append(Paragraph(text, st_h2))


def p(text):
    story.append(Paragraph(text, st_body))


def question(text):
    story.append(Paragraph(text, st_quest))


def bullets(items):
    for it in items:
        story.append(Paragraph(it, st_bullet, bulletText="–"))
    story.append(Spacer(1, 5))


def gap(h=8):
    story.append(Spacer(1, h))


def figure(slug, caption, max_h=8.6 * cm):
    """Inserta una figura escalada para caber en la página, con su leyenda."""
    path = FIGS / f"{slug}.png"
    if not path.exists():
        p(f"<i>[Figura faltante: {slug}.png -- ejecute informe/exportar_figuras.py]</i>")
        return
    iw, ih = PILImage.open(path).size
    target_w = CONTENT_W
    target_h = target_w * ih / iw
    if target_h > max_h:
        target_h = max_h
        target_w = target_h * iw / ih
    img = Image(str(path), width=target_w, height=target_h)
    img.hAlign = "CENTER"
    story.append(KeepTogether([img, Paragraph(caption, st_caption)]))


def table(header, rows, col_widths=None):
    """Tabla sobria: sin relleno, con dos hairlines de estructura."""
    data = [[Paragraph(c, st_tbl_h) for c in header]]
    for r in rows:
        data.append([Paragraph(str(c), st_tbl) for c in r])
    t = Table(data, colWidths=col_widths, hAlign="CENTER", repeatRows=1)
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, INK),
        ("LINEBELOW", (0, -1), (-1, -1), 0.4, HAIRLINE),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.append(t)
    gap(11)


# --------------------------------------------------------------------------
# PORTADA
# --------------------------------------------------------------------------
story.append(Spacer(1, 6.2 * cm))
story.append(Paragraph("Informe Técnico", st_title))
story.append(Paragraph("Inteligencia Geo-Temporal y de Redes", st_subtitle))
gap(4)
story.append(Paragraph("Optimización de Activos Críticos: TechLogistics S.A.", st_cover))
gap(46)
story.append(Paragraph(
    "Challenge 3 — Análisis de Datos Avanzado / Series de Tiempo<br/>"
    "Maestría en Ciencia de los Datos, Universidad EAFIT<br/>"
    "Periodo 2026-1", st_cover))
gap(30)
story.append(Paragraph(
    "Santiago Betancur &nbsp;&nbsp; Santiago Acevedo Urrego &nbsp;&nbsp; Jerónimo Acosta Acevedo",
    st_cover))
gap(14)
story.append(Paragraph("Docente: Jorge Iván Padilla-Buriticá", st_cover))

story.append(PageBreak())

# --------------------------------------------------------------------------
# ALCANCE
# --------------------------------------------------------------------------
h1("Alcance y base de evidencia")
p("Este informe responde las tres preguntas de negocio de la Fase 4 del taller. Todo el "
  "análisis y las figuras proceden de <font face='Courier' size='9'>geoReference.ipynb</font>, "
  "ejecutado de principio a fin sin errores; las gráficas se exportan directamente de los "
  "resultados guardados del notebook, de modo que no puede existir divergencia entre el código "
  "y la evidencia aquí presentada.")
p("La base son cuatro archivos de 2.000 filas y 14 columnas, sin valores nulos: la malla de "
  "sensores agrícolas del Oriente Antioqueño y la red eléctrica nacional, cada una en versión "
  "limpia y contaminada con ruido blanco gaussiano aditivo. Los pares limpio/contaminado están "
  "alineados fila a fila, lo que permite recuperar el ruido inyectado por diferencia directa y "
  "disponer así de un <i>ground truth</i> exacto para validar el filtrado. Como los datasets no "
  "incluyen marca temporal, se asume frecuencia de muestreo unitaria y todas las frecuencias se "
  "expresan en ciclos por muestra (Nyquist = 0,5).")

h2("Resultados en una línea")
bullets([
    "<b>P1.</b> Existe causalidad de Granger unidireccional del Factor de Potencia hacia el "
    "Voltaje con rezago de 4 a 5 pasos (p = 0,019). El nodo 119 concentra la mayor exposición "
    "de la red y su fallo tendría alcance sistémico.",
    "<b>P2.</b> La hipótesis de que el NDVI bajo se asocia a alta pendiente no se sostiene "
    "(r = 0,027; p = 0,926), y se confirma contra los datos limpios de referencia. Se recomienda "
    "no comprometer capital hídrico bajo ese supuesto.",
    "<b>P3.</b> El AIC mejora en apenas 0,50 puntos al incluir la centralidad, por debajo del "
    "umbral de relevancia práctica; el BIC empeora y el coeficiente no es significativo. La "
    "respuesta es negativa en términos prácticos.",
])

# --------------------------------------------------------------------------
# P1
# --------------------------------------------------------------------------
h1("1. Causalidad y redes")
question("Ejecute un test de Causalidad de Granger entre el Factor de Potencia (Ener_10) y el "
         "Voltaje (Ener_9). Si existe causalidad, ¿cómo afectaría un fallo en el nodo con mayor "
         "Betweenness Centrality a la estabilidad del resto de la red?")

h2("1.1 Test de causalidad")
p("El test de Granger exige series estacionarias. Ambas lo son según el test ADF aplicado en la "
  "Fase 1: Ener_9 arroja un estadístico de -45,358 y Ener_10 de -43,715, con p-valores por "
  "debajo de 0,001 en ambos casos. Se evaluaron las dos direcciones hasta cinco rezagos mediante "
  "el test F sobre la suma de cuadrados de los residuos.")

table(
    ["Rezago", "Ener_10 causa Ener_9", "Ener_9 causa Ener_10", "Lectura (alfa = 0,05)"],
    [
        ["1", "0,3025", "0,8414", "Sin causalidad en ninguna dirección"],
        ["2", "0,3423", "0,8685", "Sin causalidad en ninguna dirección"],
        ["3", "0,4305", "0,8266", "Sin causalidad en ninguna dirección"],
        ["4", "<b>0,0193</b>", "0,1636", "Causalidad unidireccional"],
        ["5", "<b>0,0195</b>", "0,1381", "Causalidad unidireccional"],
    ],
    col_widths=[1.7 * cm, 3.5 * cm, 3.5 * cm, 7.5 * cm])

p("Existe causalidad de Granger <b>unidireccional y retardada</b>: el Factor de Potencia precede "
  "y ayuda a predecir el Voltaje a partir del cuarto rezago, mientras que la dirección inversa no "
  "resulta significativa en ningún rezago (p entre 0,138 y 0,868). La ausencia de efecto en los "
  "rezagos cortos es informativa por sí misma: el acoplamiento entre ambas magnitudes no es "
  "instantáneo, sino que se manifiesta tras varios ciclos de medición.")

h2("1.2 Precisión necesaria sobre la Betweenness Centrality")
p("La pregunta asume que existe un nodo de máxima intermediación. El análisis de la Fase 3 "
  "muestra que no es así, y conviene explicarlo antes de responder. La red energética resultó ser "
  "<b>bipartita de un solo salto</b>: 70 nodos y 865 aristas donde todo enlace va directamente de "
  "un emisor a un receptor, sin nodos de tránsito, y el grafo no es fuertemente conexo.")

figure("t5_grafo_bipartito_ener",
       "Figura 1. Estructura bipartita de la red energética: emisores a la izquierda, receptores "
       "a la derecha. No existen nodos intermedios.", max_h=8.2 * cm)

p("En esa topología la <i>betweenness centrality</i> de todo nodo es <b>exactamente cero</b>, y "
  "no por irrelevancia de los nodos sino por construcción: la intermediación cuenta los caminos "
  "más cortos entre pares de terceros que atraviesan un nodo, y cuando todo camino tiene longitud "
  "uno no hay ninguno que atravesar. Identificar un máximo entre valores todos nulos sería "
  "arbitrario. Se sustituyó por la <b>centralidad y fuerza de salida</b>, que sí discrimina en "
  "grafos de un solo salto y mide directamente el volumen de telemetría que cada nodo concentra.")

figure("t5_centralidades_ener",
       "Figura 2. Centralidades de la red energética. La intermediación es nula en todos los "
       "nodos; el grado de salida sí ordena a los emisores.", max_h=6.6 * cm)

p("Bajo ese criterio el nodo crítico es el <b>119</b>, con una centralidad de salida de 0,71 y "
  "120 lecturas emitidas: alimenta cerca del 71% de los nodos de carga de la red.")

h2("1.3 Efecto de un fallo en el nodo crítico")
p("Combinando ambos resultados, el impacto de una degradación en el nodo 119 no sería local. La "
  "causalidad establecida implica que una alteración sostenida de su Factor de Potencia se "
  "trasladaría, con cuatro a cinco periodos de retardo, a las lecturas de Voltaje de todos los "
  "nodos de carga que dependen de él. Como la red no es fuertemente conexa y su topología de un "
  "solo salto carece de rutas alternativas, no existe mecanismo de absorción ni de "
  "reencaminamiento: la caída del concentrador implica pérdida simultánea de estabilidad de "
  "tensión en una fracción mayoritaria de las subestaciones aguas abajo.")
p("Conviene señalar el matiz que introduce la topología. Al no haber nodos puente, no existe "
  "riesgo de fragmentación en cascada, lo cual es una fortaleza. La contrapartida es que "
  "<b>cada enlace es un punto único de fallo para su propio par</b>: sin caminos alternativos, la "
  "caída de un emisor elimina de forma definitiva la telemetría de los receptores que dependían "
  "exclusivamente de él.")
p("<b>Recomendación.</b> El rezago de cuatro a cinco pasos constituye una ventana de alerta "
  "temprana explotable. Monitorear el Factor de Potencia del nodo 119 como indicador adelantado "
  "permite anticipar la inestabilidad de voltaje antes de que se materialice, y justifica "
  "priorizar la redundancia de enlace sobre este nodo por encima de cualquier otro de la red.")

story.append(PageBreak())

# --------------------------------------------------------------------------
# P2
# --------------------------------------------------------------------------
h1("2. Optimización geo-agrónoma")
question("Al filtrar el ruido de las coordenadas GPS en agro_noise, usted descubre que los "
         "sensores con menor NDVI están localizados en una zona de alta pendiente (asuma una "
         "relación con la varianza del viento, Agro_10). ¿Cuál es su recomendación de inversión "
         "en infraestructura hídrica?")

h2("2.1 Filtrado diferenciado por variable")
p("El primer paso fue determinar qué variables admiten realmente un filtrado de paso bajo. "
  "Aplicar el mismo filtro de forma indiscriminada habría sido un error metodológico, de modo que "
  "se examinó el espectro de cada variable antes de intervenirla.")

figure("p2_psd_geo_vars",
       "Figura 3. Densidad espectral de potencia (Welch) de Latitude, Agro_5 (NDVI) y Agro_10 "
       "(viento), en versiones limpia y contaminada.", max_h=6.4 * cm)

p("Solo el NDVI presenta una banda de baja frecuencia claramente separable del piso de ruido, "
  "coherente con su naturaleza I(1). La latitud y la varianza del viento muestran espectros "
  "prácticamente indistinguibles entre ambas versiones: no hay banda que aislar, y aplicarles un "
  "paso bajo habría destruido señal legítima en lugar de ruido. El tratamiento se diferenció en "
  "consecuencia.")

table(
    ["Variable", "Tratamiento", "Justificación", "Reducción de RMSE"],
    [
        ["Agro_5 (NDVI)", "Butterworth paso bajo, orden 4, corte 0,035",
         "Banda de baja frecuencia separable del piso de ruido.", "71,6%"],
        ["Latitude / Longitude", "Promedio de las lecturas de cada nodo",
         "El ruido es AWGN de media cero: el promedio es el estimador de mínima varianza de la "
         "posición nominal.", "92,5%"],
        ["Agro_10 (viento)", "Se emplea sin filtrar",
         "Ya es ruido blanco de media constante en la propia versión limpia; no hay señal de baja "
         "frecuencia que recuperar.", "No aplica"],
    ],
    col_widths=[3.1 * cm, 3.9 * cm, 6.3 * cm, 2.9 * cm])

h2("2.2 Contraste de la hipótesis")
p("Con las posiciones reconstruidas y el NDVI filtrado se calculó el perfil de los 14 nodos de la "
  "malla y se contrastó la relación que plantea el enunciado.")

figure("p2_ndvi_vs_viento",
       "Figura 4. NDVI medio frente a varianza del viento por nodo. La nube no exhibe estructura.",
       max_h=6.4 * cm)

figure("p2_mapa_denoised",
       "Figura 5. Posición nominal reconstruida de cada nodo; el color codifica el NDVI medio y el "
       "tamaño la varianza del viento. No se observa co-localización entre ambas magnitudes.",
       max_h=7.2 * cm)

table(
    ["Prueba", "Estadístico", "p-valor", "Conclusión"],
    [
        ["Correlación de Pearson (datos filtrados)", "r = 0,027", "0,926", "Sin relación"],
        ["Correlación de Pearson (datos limpios, referencia)", "r = 0,047", "0,873", "Sin relación"],
        ["Contraste de medias: nodos de NDVI bajo frente al resto", "t = -0,070", "0,948", "Sin diferencia"],
    ],
    col_widths=[7.0 * cm, 2.6 * cm, 2.1 * cm, 4.5 * cm])

p("<b>La premisa del enunciado no se verifica en los datos.</b> Los nodos del cuartil inferior de "
  "NDVI registran una varianza de viento media de 2,494 frente a 2,519 en el resto: una "
  "diferencia inferior al 1% y sin significancia estadística. El contraste se repitió contra los "
  "datos limpios para descartar que el resultado fuera un artefacto del filtrado, y se mantiene, "
  "de modo que no es atribuible al ruido ni al procesamiento aplicado.")

h2("2.3 Recomendación de inversión")
p("Dado que el proxy propuesto no resiste el contraste empírico, la recomendación responsable no "
  "es asignar capital según ese criterio, sino corregir la base sobre la que se decidiría:")
bullets([
    "<b>No focalizar la inversión hídrica</b> en los nodos de mayor varianza de viento asumiendo "
    "que corresponden a zonas de alta pendiente. La evidencia no respalda esa equivalencia y "
    "hacerlo dirigiría el gasto a ubicaciones elegidas esencialmente al azar.",
    "<b>Encargar un levantamiento topográfico real</b> (modelo digital de elevación o LiDAR) antes "
    "de comprometer capital bajo el supuesto de pendiente. La varianza del viento ha demostrado "
    "ser un sustituto inválido de la pendiente en este terreno.",
    "<b>Redirigir la inversión hacia los impulsores hídricos directos.</b> El diccionario de datos "
    "señala a Agro_1 a Agro_3 (Humedad, Evapotranspiración y Humedad Relativa) como variables de "
    "alta correlación, y son las que gobiernan de forma directa el vigor vegetal que mide el NDVI.",
    "<b>Validar la relación pendiente-NDVI en un piloto acotado</b> antes de escalarla, tratándola "
    "como hipótesis pendiente de confirmación y nunca como base de una asignación de capital "
    "a gran escala.",
])
p("El valor de este resultado negativo es considerable en términos de negocio: evita comprometer "
  "presupuesto de infraestructura sobre una correlación que no existe.")

story.append(PageBreak())

# --------------------------------------------------------------------------
# P3
# --------------------------------------------------------------------------
h1("3. Analítica predictiva")
question("Ajuste un modelo ARIMAX para la Demanda (Ener_1), usando como variables exógenas la "
         "Temperatura y la Centralidad del Nodo de origen. ¿Mejora el AIC del modelo al incluir "
         "la importancia del nodo en el grafo?")

h2("3.1 Especificación")
p("Se toma Ener_1 como Demanda y Ener_3 como Temperatura, según el orden del diccionario de "
  "datos. La Demanda resultó no estacionaria en el test ADF (estadístico -1,867; p = 0,348), por "
  "lo que el modelo se integra con d = 1, cumpliendo el requisito de diferenciar las series I(1) "
  "antes de ajustar un ARIMA. Como medida de importancia del nodo se emplea la centralidad de "
  "salida, por la razón expuesta en la sección 1.2. El orden se seleccionó por búsqueda en malla "
  "minimizando el AIC, resultando (2, 1, 2).")
p("<b>Nota sobre la convergencia.</b> El número máximo de iteraciones por defecto de "
  "<font face='Courier' size='9'>statsmodels</font> resulta insuficiente para estos modelos y "
  "devuelve estimaciones no convergidas cuya comparación de AIC es engañosa: con ese ajuste el "
  "modelo extendido aparenta empeorar en 5,23 puntos, cuando una vez alcanzada la convergencia "
  "mejora en 0,50. Los resultados que siguen se obtuvieron forzando la convergencia y "
  "verificándola de forma explícita en cada ajuste.")

h2("3.2 Comparación de modelos")

table(
    ["Modelo", "AIC", "BIC", "Log-verosimilitud"],
    [
        ["ARIMAX(2,1,2) con Temperatura", "8.565,30", "8.598,89", "-4.276,65"],
        ["ARIMAX(2,1,2) con Temperatura y Centralidad", "8.564,79", "8.603,99", "-4.275,40"],
        ["<b>Efecto de incluir la centralidad</b>", "<b>-0,50</b>", "<b>+5,10</b>", "+1,25"],
    ],
    col_widths=[7.6 * cm, 2.7 * cm, 2.7 * cm, 3.2 * cm])

p("<b>El AIC mejora, pero de forma irrelevante.</b> La ganancia es de 0,50 puntos, muy por debajo "
  "del umbral convencional de 2 unidades a partir del cual se considera que existe evidencia de "
  "que un modelo sea preferible a otro. En términos prácticos, ambos modelos son "
  "estadísticamente indistinguibles.")
p("Los demás indicadores apuntan en contra de la variable. El <b>BIC empeora en 5,10 puntos</b>, "
  "ya que penaliza con mayor severidad el parámetro adicional, y el coeficiente estimado para la "
  "centralidad <b>no alcanza significancia estadística</b> (coeficiente 1,907; error estándar "
  "1,219; p = 0,118), es decir, no se distingue de cero con la confianza habitual.")

figure("p3_arimax_ajuste",
       "Figura 6. Demanda observada frente al ajuste de ambos modelos y diferencia entre sus "
       "valores ajustados. Las curvas se superponen.", max_h=8.4 * cm)

p("La figura confirma visualmente el diagnóstico: las series ajustadas por ambos modelos se "
  "superponen a lo largo de toda la ventana, y su diferencia oscila en una banda de "
  "aproximadamente 0,15 unidades. La diferencia absoluta media entre ambos ajustes es de 0,059, "
  "equivalente al <b>0,41% de la desviación estándar de la Demanda</b> (14,44). El aporte de la "
  "centralidad es, en la práctica, indistinguible de cero.")

h2("3.3 Respuesta e interpretación")
p("<b>No: incluir la importancia del nodo en el grafo no mejora el modelo en ningún sentido "
  "práctico.</b> La mejora nominal del AIC queda por debajo del umbral de relevancia, el BIC se "
  "deteriora y el coeficiente no es significativo.")
p("El resultado es coherente con la topología descrita en la sección 1.2. En una red bipartita de "
  "un solo salto, la importancia de un emisor es un <b>atributo estático</b> —cuántos nodos de "
  "carga alimenta— y no un proceso dinámico capaz de modular la demanda agregada del sistema. La "
  "Demanda responde a fundamentales de mercado como el precio y la temperatura, no a qué tan "
  "conectado esté el nodo que reportó cada lectura.")
p("Esto no invalida la centralidad como métrica. En la pregunta 1 resultó decisiva para razonar "
  "sobre la propagación de fallos. La conclusión es más precisa: <b>la topología de red es un "
  "instrumento de gestión de riesgo operacional, no una variable predictiva de carga.</b> "
  "Confundir ambos usos habría añadido complejidad al modelo sin ganancia alguna.")

# --------------------------------------------------------------------------
# SÍNTESIS
# --------------------------------------------------------------------------
story.append(PageBreak())
h1("4. Síntesis para la junta directiva")

table(
    ["Prioridad", "Acción recomendada", "Sustento cuantitativo"],
    [
        ["Alta",
         "Instrumentar el nodo 119 con monitoreo del Factor de Potencia como indicador adelantado "
         "y dotarlo de redundancia de enlace.",
         "Centralidad de salida 0,71 (120 lecturas) y causalidad de Granger hacia el Voltaje con "
         "rezago de 4 a 5 pasos (p = 0,019)."],
        ["Alta",
         "Suspender toda asignación de capital hídrico basada en el supuesto de pendiente hasta "
         "disponer de un levantamiento topográfico real.",
         "Correlación nula entre NDVI y varianza del viento (r = 0,027; p = 0,926), confirmada "
         "contra los datos limpios de referencia."],
        ["Media",
         "Excluir la centralidad de nodo de los modelos de pronóstico de demanda y reservarla para "
         "el análisis de riesgo de red.",
         "Ganancia de AIC de solo 0,50 puntos, BIC deteriorado en 5,10 y coeficiente no "
         "significativo (p = 0,118)."],
    ],
    col_widths=[1.9 * cm, 6.6 * cm, 7.7 * cm])

p("El hilo conductor del análisis es que las conexiones y el territorio importan, pero no siempre "
  "de la forma que anticipaba el planteamiento inicial. La topología de red resultó decisiva para "
  "comprender la propagación de fallos y, simultáneamente, irrelevante para el pronóstico de "
  "carga. La dimensión geoespacial no arrojó los agrupamientos esperados, y ese resultado "
  "negativo tiene valor propio: evita comprometer inversión sobre una hipótesis que los datos no "
  "respaldan.")


# --------------------------------------------------------------------------
# Plantillas de página: sin reglas ni adornos, solo folio
# --------------------------------------------------------------------------
def draw_cover(canvas, doc):
    pass


def draw_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 8.5)
    canvas.setFillColor(SOFT)
    canvas.drawCentredString(PAGE_W / 2.0, MARGIN - 1.05 * cm, str(doc.page))
    canvas.restoreState()


frame_cover = Frame(MARGIN, MARGIN, CONTENT_W, PAGE_H - 2 * MARGIN, id="cover")
frame_body = Frame(MARGIN, MARGIN, CONTENT_W, PAGE_H - 2 * MARGIN, id="body")

doc = BaseDocTemplate(
    str(PDF_PATH), pagesize=A4,
    leftMargin=MARGIN, rightMargin=MARGIN, topMargin=MARGIN, bottomMargin=MARGIN,
    title="Informe Técnico - Challenge 3: Inteligencia Geo-Temporal y de Redes",
    author="Santiago Betancur, Santiago Acevedo Urrego, Jeronimo Acosta Acevedo",
    subject="Optimización de Activos Críticos: TechLogistics S.A.",
)
doc.addPageTemplates([
    PageTemplate(id="cover", frames=[frame_cover], onPage=draw_cover),
    PageTemplate(id="body", frames=[frame_body], onPage=draw_page),
])

story.insert(0, NextPageTemplate("body"))
doc.build(story)
print(f"PDF generado: {PDF_PATH}  ({PDF_PATH.stat().st_size / 1024:.0f} KB)")
