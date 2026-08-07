# -*- coding: utf-8 -*-
"""Genera el Informe Técnico (PDF) del Challenge 3 a partir de las figuras
exportadas del notebook.

Uso (desde la raíz del repositorio):
    python informe/exportar_figuras.py     # 1) exporta las figuras del notebook
    python informe/generar_informe.py      # 2) construye el PDF

Salida: Informe_Tecnico_Challenge3.pdf (raíz del repositorio)

Nota: se evitan deliberadamente los caracteres Unicode que las fuentes Type1
estándar de ReportLab no incluyen (flechas, aproximado, letras griegas); se usan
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
PDF_PATH = ROOT / "Informe_Tecnico_Challenge3_extenso.pdf"

NAVY = colors.HexColor("#1F3864")
ACCENT = colors.HexColor("#C55A11")
LIGHT = colors.HexColor("#EEF2F8")
GREY = colors.HexColor("#5A5A5A")

PAGE_W, PAGE_H = A4
MARGIN = 2.0 * cm
CONTENT_W = PAGE_W - 2 * MARGIN

# --------------------------------------------------------------------------
# Estilos
# --------------------------------------------------------------------------
ss = getSampleStyleSheet()

st_title = ParagraphStyle("TitleBig", parent=ss["Title"], fontName="Helvetica-Bold",
                          fontSize=25, leading=30, textColor=NAVY, spaceAfter=6)
st_subtitle = ParagraphStyle("SubTitle", parent=ss["Title"], fontName="Helvetica",
                             fontSize=14.5, leading=19, textColor=ACCENT, spaceAfter=4)
st_cover_meta = ParagraphStyle("CoverMeta", parent=ss["Normal"], fontName="Helvetica",
                               fontSize=11, leading=17, alignment=TA_CENTER, textColor=GREY)
st_h1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName="Helvetica-Bold",
                       fontSize=15.5, leading=19, textColor=NAVY,
                       spaceBefore=16, spaceAfter=8)
st_h2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName="Helvetica-Bold",
                       fontSize=12, leading=15, textColor=ACCENT,
                       spaceBefore=11, spaceAfter=5)
st_body = ParagraphStyle("Body", parent=ss["Normal"], fontName="Helvetica",
                         fontSize=9.7, leading=14.2, alignment=TA_JUSTIFY,
                         spaceAfter=6, textColor=colors.HexColor("#1A1A1A"))
st_bullet = ParagraphStyle("Bullet", parent=st_body, leftIndent=14, bulletIndent=4,
                           spaceAfter=3.5)
st_caption = ParagraphStyle("Caption", parent=ss["Normal"], fontName="Helvetica-Oblique",
                            fontSize=8.3, leading=11, alignment=TA_CENTER,
                            textColor=GREY, spaceBefore=3, spaceAfter=10)
st_box = ParagraphStyle("Box", parent=st_body, fontSize=9.5, leading=13.6, spaceAfter=0)
st_tbl = ParagraphStyle("Tbl", parent=ss["Normal"], fontName="Helvetica",
                        fontSize=8.4, leading=11)
st_tbl_h = ParagraphStyle("TblH", parent=st_tbl, fontName="Helvetica-Bold",
                          textColor=colors.white)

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


def bullets(items):
    for it in items:
        story.append(Paragraph(it, st_bullet, bulletText="•"))
    story.append(Spacer(1, 5))


def gap(h=8):
    story.append(Spacer(1, h))


def figure(slug, caption, max_w_ratio=1.0, max_h=10.5 * cm):
    """Inserta una figura escalada para caber en la página, con su leyenda."""
    path = FIGS / f"{slug}.png"
    if not path.exists():
        p(f"<i>[Figura faltante: {slug}.png -- ejecute informe/exportar_figuras.py]</i>")
        return
    iw, ih = PILImage.open(path).size
    target_w = CONTENT_W * max_w_ratio
    target_h = target_w * ih / iw
    if target_h > max_h:
        target_h = max_h
        target_w = target_h * iw / ih
    img = Image(str(path), width=target_w, height=target_h)
    img.hAlign = "CENTER"
    story.append(KeepTogether([img, Paragraph(caption, st_caption)]))


def table(header, rows, col_widths=None, align_right_from=1):
    """Tabla con cabecera azul y filas alternadas."""
    data = [[Paragraph(c, st_tbl_h) for c in header]]
    for r in rows:
        data.append([Paragraph(str(c), st_tbl) for c in r])
    t = Table(data, colWidths=col_widths, hAlign="CENTER", repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B8C4D9")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(style))
    story.append(t)
    gap(9)


def callout(title, text, color=ACCENT):
    """Caja destacada para hallazgos clave."""
    inner = [
        [Paragraph(f"<b><font color='#{color.hexval()[2:]}'>{title}</font></b>", st_box)],
        [Paragraph(text, st_box)],
    ]
    t = Table(inner, colWidths=[CONTENT_W - 0.6 * cm], hAlign="CENTER")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
        ("BOX", (0, 0), (-1, -1), 0.9, color),
        ("LINEBEFORE", (0, 0), (0, -1), 3.2, color),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.append(t)
    gap(10)


# --------------------------------------------------------------------------
# PORTADA
# --------------------------------------------------------------------------
story.append(Spacer(1, 3.4 * cm))
story.append(Paragraph("Informe Técnico", st_title))
story.append(Paragraph("Inteligencia Geo-Temporal y de Redes", st_subtitle))
story.append(Paragraph("Optimización de Activos Críticos: TechLogistics S.A.", st_cover_meta))
gap(20)

rule = Table([[""]], colWidths=[CONTENT_W * 0.45], rowHeights=[2.2])
rule.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ACCENT)]))
rule.hAlign = "CENTER"
story.append(rule)
gap(22)

story.append(Paragraph(
    "<b>Challenge 3</b> — Análisis de Datos Avanzado / Series de Tiempo<br/>"
    "Maestría en Ciencia de los Datos — Universidad EAFIT<br/>"
    "Periodo 2026-1", st_cover_meta))
gap(24)
story.append(Paragraph("<b>Autores</b>", st_cover_meta))
story.append(Paragraph(
    "Santiago Betancur &nbsp;&nbsp;|&nbsp;&nbsp; Santiago Acevedo Urrego "
    "&nbsp;&nbsp;|&nbsp;&nbsp; Jerónimo Acosta Acevedo", st_cover_meta))
gap(18)
story.append(Paragraph("Docente: Jorge Iván Padilla-Buriticá", st_cover_meta))
gap(30)
story.append(Paragraph(
    "Metodología CRISP-DM / Análisis Multicapa<br/>"
    "Evidencia gráfica generada en <font face='Courier'>geoReference.ipynb</font>",
    st_cover_meta))

story.append(PageBreak())

# --------------------------------------------------------------------------
# 1. RESUMEN EJECUTIVO
# --------------------------------------------------------------------------
h1("1. Resumen ejecutivo")
p("TechLogistics S.A. opera dos redes de telemetría georreferenciadas que hasta ahora se "
  "analizaban por separado: una malla de sensores agrícolas en el Oriente Antioqueño y una "
  "red de subestaciones eléctricas de cobertura nacional. Este informe integra las tres "
  "dimensiones solicitadas por la junta directiva — propagación de ruido en la red de "
  "sensores (grafos), localización de puntos críticos (geoespacial) y pronóstico de carga "
  "(series de tiempo) — sobre 4.000 registros (2.000 por dataset, sin valores nulos) en sus "
  "versiones limpia y contaminada con ruido.")

callout("Hallazgo 1 — El riesgo de red es sistémico, no local",
        "El nodo <b>119</b> concentra la mayor centralidad de salida de la red energética "
        "(0,71; 120 lecturas emitidas). Dado que el Factor de Potencia Granger-causa al "
        "Voltaje con un rezago de 4 a 5 pasos (p = 0,019), una degradación en este nodo se "
        "propagaría con retardo a la mayoría de subestaciones aguas abajo. La red no es "
        "fuertemente conexa y no ofrece rutas redundantes: no existe absorción del fallo.")

callout("Hallazgo 2 — La hipótesis agronómica del briefing no se sostiene",
        "No existe relación entre el NDVI bajo y la varianza del viento usada como proxy de "
        "pendiente (r = 0,027; p = 0,926). El resultado se confirma contra los datos limpios "
        "de referencia (r = 0,047; p = 0,873), por lo que no es un artefacto del ruido ni del "
        "filtrado. <b>Se recomienda no comprometer capital en infraestructura hídrica bajo "
        "ese supuesto</b> sin un levantamiento topográfico real.")

callout("Hallazgo 3 — La centralidad de grafo no predice la demanda",
        "Incorporar la centralidad del nodo como variable exógena en el modelo ARIMAX de "
        "Demanda empeora el AIC (8.565,3 a 8.570,5) y el BIC (8.598,9 a 8.609,7), con un "
        "coeficiente no significativo (p = 0,551). La topología es una herramienta de gestión "
        "de riesgo, no de pronóstico de carga.")

p("En el plano técnico, el filtrado Butterworth de paso bajo demostró recuperar señal de "
  "forma sustancial: el RMSE de la Humedad Relativa cayó un 72,5% y la capacidad predictiva "
  "de un modelo de regresión con rezago pasó de R<super>2</super> = 0,889 a 0,990. Esto valida "
  "la inversión en preprocesamiento de señal antes de cualquier capa de modelado.")

story.append(PageBreak())

# --------------------------------------------------------------------------
# 2. DATOS Y METODOLOGÍA
# --------------------------------------------------------------------------
h1("2. Datos y metodología")

h2("2.1 Activos de información")
p("Se emplearon cuatro archivos, cada uno con 2.000 filas y 14 columnas, sin valores nulos. "
  "Los pares <i>clean</i> / <i>noise</i> están alineados fila a fila (mismo "
  "<font face='Courier'>Source_Node</font> en el mismo orden), lo que se verificó "
  "explícitamente y permite recuperar el ruido inyectado por diferencia directa — una ventaja "
  "metodológica clave, pues da acceso a un <i>ground truth</i> exacto para evaluar el filtrado.")

table(
    ["Dataset", "Contenido", "Naturaleza de las series"],
    [
        ["agro_clean / agro_noise",
         "Malla de sensores mesh en cultivos de exportación, Oriente Antioqueño (~22 x 22 km).",
         "Agro_1-3 hídricas I(0); Agro_4 cíclica; Agro_5-7 índices bióticos I(1); Agro_8-10 ruido blanco."],
        ["ener_clean / ener_noise",
         "Red eléctrica nacional (Colombia): despacho e interconexión regional.",
         "Ener_1-3 mercado spot; Ener_4 generación eólica cíclica; Ener_5-7 macro I(1); Ener_8-10 calidad de potencia I(0)."],
    ],
    col_widths=[3.6 * cm, 5.6 * cm, 7.6 * cm])

p("La contaminación corresponde a ruido blanco gaussiano aditivo (AWGN) con un SNR objetivo "
  "en el rango [5, 12] dB, más <i>jitter</i> geoespacial en las coordenadas. Se verificó que "
  "el ruido inyectado en Ener_4 tiene media 0,018 (compatible con media cero) y desviación "
  "estándar 5,297.")

h2("2.2 Enfoque analítico")
bullets([
    "<b>Estacionariedad:</b> test Augmented Dickey-Fuller (alfa = 0,05) sobre las diez series "
    "de energía; ventana móvil de 50 registros para media y varianza móviles en las series no "
    "estacionarias; diferenciación I(1) previa a cualquier ajuste ARIMA.",
    "<b>Procesamiento de señales:</b> densidad espectral de potencia por el método de Welch "
    "(promediado de periodogramas por segmentos, más estable que una FFT única sobre toda la "
    "serie) y espectrogramas STFT para comparar <i>clean</i> contra <i>noise</i>.",
    "<b>Filtrado:</b> Butterworth de paso bajo de orden 4 aplicado con "
    "<font face='Courier'>filtfilt</font> (filtrado de fase cero, sin desfase temporal), con "
    "frecuencia de corte justificada a partir del PSD observado.",
    "<b>Grafos:</b> grafo dirigido ponderado en NetworkX con el peso de cada arista igual al "
    "número de lecturas entre el par origen-destino; centralidades de grado y de intermediación.",
    "<b>Modelado:</b> causalidad de Granger y ARIMAX (SARIMAX) con selección de orden por AIC.",
])

p("Todas las frecuencias se expresan en ciclos por muestra: los datasets no incluyen columna "
  "de marca temporal, por lo que se asume una frecuencia de muestreo unitaria y la frecuencia "
  "de Nyquist queda en 0,5.")

story.append(PageBreak())

# --------------------------------------------------------------------------
# 3. HALLAZGOS TÉCNICOS
# --------------------------------------------------------------------------
h1("3. Hallazgos técnicos por fase")

h2("3.1 Exploración geo-temporal (Fase 1)")
p("Antes de mapear se verificó si <font face='Courier'>Source_Node</font> corresponde a una "
  "ubicación fija. No es el caso: cada nodo reporta coordenadas distintas en prácticamente "
  "cada lectura, es decir, la posición viaja con la muestra. Por ello se grafica cada lectura "
  "individualmente, sin agregar por nodo, para no perder resolución espacial. Esta "
  "particularidad del diseño de los datos tiene consecuencias que se retoman en la sección 5.4.")

figure("t1_mapa_ndvi_humedad",
       "Figura 1. Lecturas de sensores agrícolas en el Oriente Antioqueño. El color codifica el "
       "NDVI (Agro_5) y el tamaño la Humedad (Agro_1).")

p("Una lectura visual apresurada sugiere una concentración de NDVI bajo en el perímetro de la "
  "malla. <b>Ese patrón es un artefacto de sobreploteo</b>, no una señal: con 2.000 marcadores "
  "semitransparentes, el interior denso queda dominado por los puntos superpuestos de mayor "
  "tamaño, mientras que en el borde disperso los valores bajos quedan visibles. La prueba "
  "cuantitativa lo descarta: la correlación entre el NDVI y la distancia al centro de la malla "
  "es nula (r = -0,012; p = 0,583) y el NDVI medio es plano a lo largo de los diez deciles de "
  "distancia (rango 1,12 a 1,19).")

figure("t1_kmeans_zonas",
       "Figura 2. Segmentación geoespacial por K-Means (k = 4). Las cuatro zonas presentan "
       "medias y dispersiones de NDVI prácticamente indistinguibles.")

p("La segmentación por K-Means confirma la conclusión: las cuatro zonas registran un NDVI "
  "medio entre 1,140 y 1,182 con desviaciones estándar entre 0,368 y 0,392, sobre tamaños de "
  "muestra comparables (467 a 534 lecturas). <b>No existe agrupamiento espacial donde la "
  "biomasa sea consistentemente baja:</b> una muestra tomada en cualquier región de la malla "
  "arroja la misma mezcla de vigor vegetal.")

h2("3.2 Estacionariedad y ventanas móviles (Fase 1)")
p("El test ADF separa nítidamente las series de energía en dos grupos, en total coherencia con "
  "lo que anticipa el diccionario de datos.")

table(
    ["Serie", "Estadístico ADF", "p-valor", "Conclusión (alfa = 0,05)"],
    [
        ["Ener_1 (Demanda)", "-1,867", "0,348", "No estacionaria — I(1)"],
        ["Ener_2 (Precio Spot)", "-1,479", "0,544", "No estacionaria — I(1)"],
        ["Ener_3 (Temperatura)", "-1,928", "0,319", "No estacionaria — I(1)"],
        ["Ener_4 (Gen. Eólica)", "muy negativo", "0,000", "Estacionaria"],
        ["Ener_5 (Costo del Gas)", "-0,348", "0,918", "No estacionaria — I(1)"],
        ["Ener_6 (Emisiones CO2)", "+0,953", "0,994", "No estacionaria — I(1)"],
        ["Ener_7 (Macro)", "-0,424", "0,906", "No estacionaria — I(1)"],
        ["Ener_8 (Frecuencia)", "-46,036", "0,000", "Estacionaria"],
        ["Ener_9 (Voltaje)", "-45,358", "0,000", "Estacionaria"],
        ["Ener_10 (Factor de Potencia)", "-43,715", "0,000", "Estacionaria"],
    ],
    col_widths=[5.4 * cm, 3.4 * cm, 2.4 * cm, 5.6 * cm])

p("Las seis series no estacionarias se analizaron con ventana móvil de 50 registros. El caso "
  "del Costo del Gas (Ener_5) es el más relevante para el negocio.")

figure("t2_rolling_ener5",
       "Figura 3. Media y varianza móviles (ventana = 50) de Ener_5. La media móvil deriva de "
       "forma sostenida, señal de no estacionariedad en nivel.", max_h=7.4 * cm)

figure("t2_drift_ener5",
       "Figura 4. Ener_5 en nivel contra la tendencia lineal esperada bajo drift.", max_h=7.2 * cm)

p("El diagnóstico es concluyente: la serie en nivel no rechaza la hipótesis de raíz unitaria "
  "(p = 0,918), mientras que su primera diferencia sí lo hace de forma contundente (p < 0,001), "
  "confirmando un proceso I(1). La media de los incrementos es 0,01056 con error estándar "
  "0,00226, lo que arroja un estadístico t de 4,66: significativamente distinta de cero.")

callout("Ener_5 es un Random Walk con drift",
        "Un modelo que asuma paseo aleatorio puro (sin término constante) <b>subestimará "
        "sistemáticamente</b> el costo futuro del gas. El pronóstico debe incluir el término de "
        "drift, o equivalentemente diferenciar y ajustar un ARIMA con constante.",
        color=NAVY)

story.append(PageBreak())

h2("3.3 Análisis espectral: dónde vive el ruido (Fase 2)")
p("Se analizó Ener_4 (Generación Eólica) comparando la densidad espectral de potencia de las "
  "versiones limpia y contaminada.")

figure("t3_psd_ener4",
       "Figura 5. PSD por el método de Welch para Ener_4: clean contra noise (escala "
       "logarítmica).", max_h=7.2 * cm)

figure("t3_espectrograma_ener4",
       "Figura 6. Espectrogramas comparados. La versión limpia concentra su energía en la banda "
       "baja; la contaminada muestra un piso de ruido uniforme en todo el eje de frecuencias y "
       "estable a lo largo del tiempo.", max_h=7.6 * cm)

p("El espectrograma responde la pregunta de forma directa. La señal limpia concentra su "
  "potencia por debajo de 0,012 ciclos por muestra; a partir de ahí su potencia cae por debajo "
  "del 1% del pico. El ruido inyectado, en cambio, ocupa <b>todo el rango [0,012 , 0,500]</b> "
  "con potencia uniforme y constante en el tiempo — la firma inconfundible del ruido blanco "
  "estacionario, coherente con la especificación AWGN del diccionario de datos.")

figure("t3_psd_ruido_inyectado",
       "Figura 7. PSD de la señal limpia frente al PSD del ruido puro recuperado por diferencia "
       "(noise menos clean).", max_h=7.2 * cm)

p("El SNR empírico calculado con la definición del diccionario resulta de <b>8,53 dB</b>, "
  "dentro del rango declarado de [5, 12] dB, lo que valida tanto la generación de los datos "
  "como el procedimiento de medición. Esta separación espectral limpia es precisamente lo que "
  "hace viable el filtrado de paso bajo de la sección siguiente.")

h2("3.4 Filtrado y reconstrucción (Fase 2)")
p("Sobre la Humedad Relativa (Agro_3) se aplicó un Butterworth de paso bajo de orden 4 con "
  "corte normalizado en 0,03 respecto a Nyquist, elegido a partir del PSD: la energía de la "
  "señal limpia se concentra por debajo de 0,02 ciclos por muestra, mientras la versión "
  "contaminada se mantiene plana por encima de ese umbral.")

figure("t4_psd_agro3",
       "Figura 8. PSD de Agro_3: la separación entre señal y piso de ruido justifica la "
       "frecuencia de corte seleccionada.", max_h=7.0 * cm)

figure("t4_reconstruccion_agro3",
       "Figura 9. Reconstrucción de Agro_3: serie cruda contaminada, serie filtrada y "
       "referencia limpia.", max_h=7.0 * cm)

table(
    ["Métrica (contra la serie limpia)", "Serie cruda", "Serie filtrada", "Mejora"],
    [
        ["RMSE de reconstrucción", "3,3414", "0,9198", "-72,5%"],
        ["RMSE del predictor con rezago 1", "3,3912", "1,0436", "-69,2%"],
        ["R<super>2</super> del predictor con rezago 1", "0,8887", "0,9895", "+11,3%"],
    ],
    col_widths=[7.2 * cm, 3.2 * cm, 3.2 * cm, 3.2 * cm])

callout("El filtrado sí mejora la capacidad predictiva",
        "No se trata solo de una señal visualmente más suave: al entrenar un regresor lineal "
        "con partición temporal, la serie filtrada eleva el R<super>2</super> de prueba de 0,889 "
        "a 0,990 y reduce el RMSE de predicción en un 69%. El preprocesamiento de señal es, en "
        "este caso, una palanca de desempeño mayor que la elección del modelo.",
        color=NAVY)

story.append(PageBreak())

h2("3.5 Topología de la red de telemetría (Fase 3)")
p("Se construyeron grafos dirigidos ponderados para ambas redes, agrupando por el par "
  "(<font face='Courier'>Source_Node</font>, <font face='Courier'>Target_Node</font>).")

table(
    ["Red", "Nodos", "Aristas", "Fuertemente conexa", "Nodo emisor crítico", "Nodo receptor crítico"],
    [
        ["Energética", "70", "865", "No", "119 (120 lecturas)", "233 (54 lecturas)"],
        ["Agro", "29", "210", "No", "10 (172 lecturas)", "25 (162 lecturas)"],
    ],
    col_widths=[2.6 * cm, 1.7 * cm, 1.9 * cm, 3.2 * cm, 3.7 * cm, 3.7 * cm])

figure("t5_centralidades_ener",
       "Figura 10. Centralidades de la red energética: grado de entrada, grado de salida e "
       "intermediación para los diez nodos principales.", max_h=7.0 * cm)

figure("t5_grafo_bipartito_ener",
       "Figura 11. Estructura bipartita de la red energética: emisores a la izquierda, "
       "receptores a la derecha. No existen nodos intermedios.", max_h=9.0 * cm)

callout("Advertencia metodológica: la intermediación es degenerada en esta topología",
        "Ambas redes resultaron ser <b>bipartitas de un solo salto</b>: toda arista va "
        "directamente de un emisor a un receptor, sin nodos de tránsito. En una topología así, "
        "la <i>betweenness centrality</i> de todo nodo es matemáticamente cero — no porque los "
        "nodos sean irrelevantes, sino porque no existen caminos entre terceros que puedan "
        "atravesarlos. Reportar 'el nodo de mayor intermediación' sería aquí un sinsentido "
        "estadístico. Se sustituyó la métrica por la <b>centralidad y fuerza de salida</b>, que "
        "sí discrimina en grafos de un solo salto y mide directamente el volumen de telemetría "
        "concentrado.")

p("Con ese criterio, el cuello de botella de la red energética es el <b>nodo 119</b> "
  "(centralidad de salida 0,71; 120 lecturas emitidas) y el de la red agro es el <b>nodo 10</b> "
  "(172 lecturas). Son los puntos por los que se inyecta el mayor volumen de información de "
  "telemetría al sistema.")

story.append(PageBreak())

# --------------------------------------------------------------------------
# 4. PREGUNTAS DE NEGOCIO
# --------------------------------------------------------------------------
h1("4. Preguntas de negocio (Fase 4)")

h2("P1. Causalidad y redes")
p("<i>Test de Causalidad de Granger entre el Factor de Potencia (Ener_10) y el Voltaje "
  "(Ener_9). Si existe causalidad, ¿cómo afectaría un fallo en el nodo más central a la "
  "estabilidad del resto de la red?</i>")

p("Ambas series son estacionarias según el ADF (sección 3.2), condición necesaria para la "
  "validez del test. Se evaluaron las dos direcciones hasta cinco rezagos.")

table(
    ["Rezago", "Ener_10 causa Ener_9 (p-valor)", "Ener_9 causa Ener_10 (p-valor)", "Lectura"],
    [
        ["1", "0,3025", "0,8414", "Sin causalidad"],
        ["2", "0,3423", "0,8685", "Sin causalidad"],
        ["3", "0,4305", "0,8266", "Sin causalidad"],
        ["4", "<b>0,0193</b>", "0,1636", "Causalidad unidireccional"],
        ["5", "<b>0,0195</b>", "0,1381", "Causalidad unidireccional"],
    ],
    col_widths=[2.0 * cm, 4.6 * cm, 4.6 * cm, 5.6 * cm])

p("Existe causalidad de Granger <b>unidireccional y retardada</b>: el Factor de Potencia "
  "precede y ayuda a predecir el Voltaje con un rezago de cuatro a cinco pasos, mientras que "
  "la dirección inversa nunca resulta significativa (p entre 0,138 y 0,868). La ausencia de "
  "efecto en los rezagos cortos es informativa por sí misma: el acoplamiento no es "
  "instantáneo, sino que se manifiesta tras varios ciclos de medición.")

callout("Implicación operativa para la junta directiva",
        "El nodo <b>119</b> concentra la mayor centralidad de salida de la red. Combinando ambos "
        "resultados: una degradación sostenida del Factor de Potencia en ese nodo no permanecería "
        "aislada, sino que se trasladaría — con cuatro a cinco periodos de retardo — a las "
        "lecturas de Voltaje de la mayoría de nodos de carga que dependen de él. Como la red no "
        "es fuertemente conexa y su topología de un solo salto carece de rutas alternativas, no "
        "hay mecanismo de absorción: el fallo de este concentrador implica pérdida simultánea de "
        "estabilidad de tensión en una fracción mayoritaria de las subestaciones aguas abajo.<br/><br/>"
        "<b>Recomendación:</b> el rezago de cuatro a cinco pasos constituye una ventana de alerta "
        "temprana explotable. Monitorear el Factor de Potencia del nodo 119 como indicador "
        "adelantado permite anticipar inestabilidad de voltaje antes de que se materialice, y "
        "justifica priorizar la redundancia de enlace sobre este nodo por encima de cualquier otro "
        "de la red.")

story.append(PageBreak())

h2("P2. Optimización geo-agrónoma")
p("<i>Al filtrar el ruido de las coordenadas GPS en agro_noise, ¿los sensores con menor NDVI se "
  "localizan en zonas de alta pendiente (asumiendo relación con la varianza del viento, "
  "Agro_10)? ¿Cuál es la recomendación de inversión en infraestructura hídrica?</i>")

p("El primer paso fue determinar qué variables admiten realmente un filtrado de paso bajo. "
  "Aplicar el mismo filtro indiscriminadamente habría sido un error metodológico.")

figure("p2_psd_geo_vars",
       "Figura 12. PSD comparado de Latitude, Agro_5 (NDVI) y Agro_10 (viento). Solo el NDVI "
       "presenta una banda de baja frecuencia separable del piso de ruido.", max_h=6.6 * cm)

p("Únicamente el NDVI exhibe la estructura de tendencia I(1) que permite separar señal de ruido "
  "en frecuencia. La latitud y la varianza del viento presentan espectros prácticamente "
  "indistinguibles entre las versiones limpia y contaminada: no hay banda que aislar, y "
  "aplicarles un paso bajo habría destruido señal legítima en lugar de ruido. El tratamiento se "
  "diferenció en consecuencia.")

table(
    ["Variable", "Técnica aplicada", "Justificación", "Reducción de RMSE"],
    [
        ["Agro_5 (NDVI)", "Butterworth paso bajo, orden 4, corte 0,035",
         "Banda de baja frecuencia claramente separable.", "71,6%"],
        ["Latitude / Longitude", "Promedio de las ~140 lecturas por nodo",
         "El ruido es AWGN de media cero: el promedio es el estimador de mínima varianza de la "
         "posición nominal.", "92,5%"],
        ["Agro_10 (viento)", "Se usa cruda",
         "Ya es ruido blanco de media constante en la propia versión limpia; no hay señal de "
         "baja frecuencia que recuperar.", "No aplica"],
    ],
    col_widths=[3.3 * cm, 4.2 * cm, 6.4 * cm, 3.0 * cm])

figure("p2_ndvi_vs_viento",
       "Figura 13. NDVI medio contra varianza del viento por nodo. La nube no exhibe estructura "
       "alguna.", max_h=6.8 * cm)

figure("p2_mapa_denoised",
       "Figura 14. Posición nominal reconstruida de cada nodo. El color codifica el NDVI medio y "
       "el tamaño la varianza del viento; no se observa co-localización entre ambos.", max_h=7.6 * cm)

p("La hipótesis planteada en el briefing <b>no se sostiene con los datos</b>. La correlación "
  "entre el NDVI medio por nodo y la varianza del viento es estadísticamente nula, y la prueba "
  "se repitió contra los datos limpios de referencia para descartar que el resultado fuera un "
  "artefacto del proceso de filtrado.")

table(
    ["Prueba", "Estadístico", "p-valor", "Conclusión"],
    [
        ["Correlación de Pearson (datos filtrados)", "r = 0,027", "0,926", "Sin relación"],
        ["Correlación de Pearson (datos limpios, referencia)", "r = 0,047", "0,873", "Sin relación"],
        ["Contraste de medias: nodos de NDVI bajo contra el resto", "t = -0,070", "0,948", "Sin diferencia"],
    ],
    col_widths=[7.4 * cm, 2.8 * cm, 2.2 * cm, 4.5 * cm])

p("Los nodos del cuartil inferior de NDVI presentan una varianza de viento media de 2,494 "
  "frente a 2,519 en el resto: una diferencia inferior al 1% y sin significancia estadística. "
  "Cabe subrayar que el hallazgo se sostiene incluso con el <i>ground truth</i>, de modo que no "
  "es atribuible al ruido ni al procesamiento.")

callout("Recomendación de inversión en infraestructura hídrica",
        "<b>No concentrar la inversión</b> en los nodos de mayor varianza de viento asumiendo que "
        "corresponden a zonas de alta pendiente: la evidencia no respalda ese proxy. Se propone:<br/>"
        "<b>1.</b> Encargar un levantamiento topográfico real (DEM o LiDAR) antes de comprometer "
        "capital bajo el supuesto de pendiente, dado que la varianza del viento ha demostrado ser "
        "un sustituto inválido.<br/>"
        "<b>2.</b> Redirigir la inversión hídrica hacia las variables que el propio diccionario de "
        "datos señala como altamente correlacionadas y que son los impulsores directos del vigor "
        "vegetal: Agro_1 a Agro_3 (Humedad, Evapotranspiración y Humedad Relativa).<br/>"
        "<b>3.</b> Tratar la relación pendiente-NDVI como una hipótesis a validar en un piloto "
        "acotado, nunca como base para una asignación de capital a gran escala.")

story.append(PageBreak())

h2("P3. Analítica predictiva")
p("<i>Ajuste un modelo ARIMAX para la Demanda (Ener_1) usando como variables exógenas la "
  "Temperatura y la Centralidad del Nodo de origen. ¿Mejora el AIC al incluir la importancia "
  "del nodo en el grafo?</i>")

p("Dado que Ener_1 resultó no estacionaria en el ADF, el modelo se integra con d = 1, en línea "
  "con el requisito de diferenciar las series I(1) antes de ajustar un ARIMA. El orden se "
  "seleccionó por búsqueda en malla minimizando el AIC, resultando (2, 1, 2). Como la "
  "intermediación es degenerada en esta topología (sección 3.5), se empleó la centralidad de "
  "salida como medida de importancia del nodo.")

table(
    ["Modelo", "AIC", "BIC", "Log-verosimilitud"],
    [
        ["ARIMAX(2,1,2) con Temperatura", "<b>8.565,30</b>", "<b>8.598,89</b>", "-4.276,65"],
        ["ARIMAX(2,1,2) con Temperatura + Centralidad", "8.570,53", "8.609,72", "-4.278,27"],
        ["Efecto de añadir la centralidad", "+5,23 (peor)", "+10,83 (peor)", "-1,62"],
    ],
    col_widths=[7.6 * cm, 3.0 * cm, 3.0 * cm, 3.3 * cm])

p("La respuesta es <b>no</b>: incorporar la centralidad del nodo <b>empeora</b> el modelo en "
  "ambos criterios de información. El AIC aumenta 5,23 puntos y el BIC — que penaliza con mayor "
  "severidad la complejidad — se deteriora en 10,83. El coeficiente estimado para la centralidad "
  "tampoco alcanza significancia estadística (p = 0,551), es decir, no se distingue de cero.")

callout("Interpretación: la topología informa el riesgo, no el pronóstico",
        "El resultado es coherente con la estructura hallada en la Fase 3. En una red bipartita "
        "de un solo salto, la importancia de un emisor es un <b>atributo estático</b> — cuántos "
        "nodos de carga alimenta — y no un proceso dinámico que module la demanda agregada del "
        "sistema. La Demanda responde a fundamentales de mercado (precio y temperatura), no a qué "
        "tan conectado esté el nodo que reportó la lectura.<br/><br/>"
        "Esto no invalida la centralidad como métrica: en P1 demostró ser decisiva para razonar "
        "sobre propagación de fallos. La conclusión es más precisa: <b>la topología de red es un "
        "instrumento de gestión de riesgo operacional, no una variable predictiva de carga.</b> "
        "Confundir ambos usos habría añadido complejidad al modelo sin ganancia alguna.",
        color=NAVY)

story.append(PageBreak())

# --------------------------------------------------------------------------
# 5. PREGUNTAS DE VALIDACIÓN
# --------------------------------------------------------------------------
h1("5. Preguntas de validación (auto-evaluación)")

h2("5.1 Sobre la estacionariedad")
p("<i>¿Por qué no es válido aplicar correlación de Pearson directamente sobre una serie con "
  "tendencia?</i>")
p("Porque la correlación resultante mide la coincidencia de las tendencias, no una relación "
  "genuina entre las variables: es el fenómeno de la <b>regresión espuria</b>. Dos series I(1) "
  "independientes pero ambas crecientes producirán un coeficiente de Pearson alto y un p-valor "
  "diminuto sin que exista vínculo real alguno. El problema de fondo es que Pearson presupone "
  "observaciones idénticamente distribuidas con media y varianza constantes; una serie con "
  "tendencia viola ambos supuestos, y el estadístico t asociado deja de seguir su distribución "
  "nominal, lo que invalida la inferencia.")
p("En este trabajo el riesgo aplica directamente a Ener_1, Ener_2, Ener_3, Ener_5, Ener_6 y "
  "Ener_7, todas I(1) confirmadas. El tratamiento correcto es diferenciar antes de correlacionar "
  "— como se hizo en el ARIMAX de P3 — o recurrir a técnicas diseñadas para el caso, como la "
  "cointegración o la causalidad de Granger sobre series ya estacionarias, que fue exactamente "
  "el procedimiento seguido en P1.")
p("Conviene precisar un matiz: la correlación reportada en P2 (NDVI contra varianza del viento) "
  "<b>no</b> incurre en este problema, pues es una correlación transversal entre 14 nodos, con "
  "un único valor agregado por nodo, y no una correlación entre series temporales.")

h2("5.2 Sobre el SNR")
p("<i>¿Qué impacto tuvo el ruido de 5 dB en la estimación de los coeficientes del modelo ARMA "
  "frente a la versión limpia?</i>")
p("El impacto es el <b>sesgo de atenuación</b>: el ruido blanco aditivo infla la varianza total "
  "de la serie sin aportar autocorrelación, de modo que la autocorrelación medida se diluye y "
  "los coeficientes autorregresivos se contraen hacia cero. Para cuantificarlo se ajustó un "
  "ARMA(1,1) sobre las versiones limpia y contaminada de dos series estacionarias con distinto "
  "SNR empírico.")

table(
    ["Serie", "SNR empírico", "ar.L1 (clean)", "ar.L1 (noise)", "Atenuación", "sigma<super>2</super> (clean a noise)"],
    [
        ["Ener_10 (Factor de Potencia)", "6,15 dB", "-0,9941", "-0,8388", "<b>15,6%</b>", "prácticamente igual"],
        ["Ener_9 (Voltaje)", "10,91 dB", "-0,8884", "-0,8736", "1,7%", "0,249 a 0,272"],
    ],
    col_widths=[4.6 * cm, 2.4 * cm, 2.5 * cm, 2.5 * cm, 2.2 * cm, 2.7 * cm])

p("El contraste es nítido y confirma la teoría: con un SNR de 6,15 dB — el caso más cercano al "
  "escenario de 5 dB planteado — el coeficiente autorregresivo se atenúa un <b>15,6%</b>, "
  "mientras que a 10,91 dB la distorsión cae a apenas un 1,7%. La degradación no es lineal en el "
  "SNR: se acelera notablemente en el extremo ruidoso.")
p("La consecuencia práctica es importante. Un analista que ajustara el modelo sobre la serie "
  "contaminada concluiría que el proceso tiene <b>menos memoria de la que realmente posee</b>, "
  "subestimando la persistencia del sistema y produciendo pronósticos que revierten a la media "
  "con excesiva rapidez. Este es el argumento cuantitativo que justifica la etapa de filtrado de "
  "la Fase 2: en Agro_3 esa corrección elevó el R<super>2</super> de prueba de 0,889 a 0,990.")

h2("5.3 Sobre la topología")
p("<i>¿Cómo cambia la interpretación de un fallo en un sensor si este es un 'bridge' en el grafo "
  "de la red?</i>")
p("Cambia de forma radical: deja de ser una pérdida de datos para convertirse en una "
  "<b>fragmentación de la red</b>. Un nodo puente es el único punto de conexión entre dos "
  "componentes; su caída no resta un sensor, sino que desconecta subredes enteras y las vuelve "
  "inobservables. La pérdida de información escala con el tamaño del componente aislado, no con "
  "el número de nodos caídos.")
p("En las redes analizadas <b>no existen nodos puente</b>, y la razón es estructural: al ser "
  "grafos bipartitos de un solo salto, todo camino tiene longitud uno y ningún nodo actúa como "
  "intermediario — de ahí que la intermediación sea cero en todos los casos (sección 3.5). Esto "
  "constituye a la vez una fortaleza y una debilidad. La fortaleza es que no hay riesgo de "
  "fragmentación en cascada. La debilidad es que <b>cada enlace es un punto único de fallo para "
  "su propio par</b>: sin rutas alternativas, la caída de un emisor elimina de forma definitiva "
  "toda la telemetría de los receptores que dependían exclusivamente de él. Por eso la métrica "
  "de riesgo pertinente aquí no es la intermediación sino la fuerza de salida, que es la que "
  "cuantifica el volumen de información en juego — y por eso el nodo 119 concentra la mayor "
  "exposición de la red energética.")

h2("5.4 Sobre la geo-inteligencia")
p("<i>¿Cómo influye la posición geográfica en la varianza de la señal capturada?</i>")
p("En estos datos, <b>no se detecta influencia alguna</b>, y la explicación es tan relevante "
  "como el resultado. La varianza por nodo no correlaciona significativamente con la latitud ni "
  "con la longitud para ninguna de las variables evaluadas, y la dispersión entre nodos es "
  "estrecha: la razón entre la varianza máxima y la mínima es de 1,42 para el NDVI y 1,69 para "
  "el viento.")

table(
    ["Variable (varianza por nodo)", "contra Latitud", "contra Longitud", "Conclusión"],
    [
        ["NDVI (Agro_5)", "r = -0,316; p = 0,272", "r = +0,214; p = 0,463", "Sin relación significativa"],
        ["Humedad (Agro_1)", "r = +0,074; p = 0,802", "r = +0,137; p = 0,640", "Sin relación significativa"],
        ["Viento (Agro_10)", "r = -0,221; p = 0,448", "r = +0,031; p = 0,915", "Sin relación significativa"],
    ],
    col_widths=[4.6 * cm, 3.6 * cm, 3.6 * cm, 4.7 * cm])

p("Dos factores explican esta ausencia de señal. El primero es de <b>escala espacial</b>: la "
  "malla agro cubre apenas unos 22 por 22 kilómetros, una extensión sobre la cual el "
  "microclima es esencialmente homogéneo y no cabe esperar gradientes marcados. La red "
  "energética, en cambio, se extiende sobre más de seis grados de latitud a escala nacional, "
  "donde sí sería razonable anticipar efectos geográficos sustanciales.")
p("El segundo factor es de <b>diseño de los datos</b> y resulta más determinante: como se "
  "verificó en la Fase 1, las coordenadas viajan con cada lectura en lugar de estar fijas por "
  "sensor — en la red energética cada nodo reporta del orden de 100 coordenadas distintas a lo "
  "largo de sus 100 lecturas. La posición queda así efectivamente aleatorizada respecto al "
  "nodo, lo que <b>desacopla por construcción</b> la geografía de la señal e impide detectar "
  "cualquier efecto espacial aunque exista físicamente.")

callout("Advertencia metodológica",
        "La ausencia de efecto geográfico observada es una <b>limitación del diseño de los "
        "datos</b>, no evidencia de que la posición sea irrelevante para la varianza de la señal. "
        "Cualquier conclusión de negocio que dependa de gradientes espaciales requiere primero "
        "una fuente de datos donde cada sensor tenga coordenadas fijas y verificadas. Esta "
        "salvedad refuerza la recomendación de la pregunta P2 sobre encargar un levantamiento "
        "topográfico antes de asignar capital sobre supuestos geográficos.")

story.append(PageBreak())

# --------------------------------------------------------------------------
# 6. CONCLUSIONES
# --------------------------------------------------------------------------
h1("6. Conclusiones y recomendaciones para la junta directiva")

table(
    ["Prioridad", "Recomendación", "Sustento"],
    [
        ["Alta",
         "Instrumentar el nodo 119 con monitoreo del Factor de Potencia como indicador "
         "adelantado y dotarlo de redundancia de enlace.",
         "Mayor centralidad de salida de la red (0,71; 120 lecturas) y causalidad de Granger "
         "hacia el Voltaje con rezago de 4 a 5 pasos (p = 0,019)."],
        ["Alta",
         "Suspender cualquier asignación de capital hídrico basada en el supuesto de pendiente "
         "hasta contar con un levantamiento topográfico real.",
         "Correlación nula entre NDVI y varianza del viento (r = 0,027; p = 0,926), confirmada "
         "contra los datos limpios de referencia."],
        ["Media",
         "Incorporar el filtrado Butterworth como etapa estándar del pipeline antes de todo "
         "modelado predictivo.",
         "Reducción del RMSE del 72,5% y aumento del R<super>2</super> de prueba de 0,889 a 0,990 "
         "en Agro_3."],
        ["Media",
         "Modelar el Costo del Gas con un término de drift explícito, nunca como paseo aleatorio "
         "puro.",
         "Incremento medio de 0,01056 con estadístico t = 4,66; serie I(1) confirmada por ADF."],
        ["Media",
         "Excluir la centralidad de nodo de los modelos de pronóstico de demanda y reservarla "
         "para el análisis de riesgo de red.",
         "Deterioro del AIC (+5,23) y del BIC (+10,83); coeficiente no significativo (p = 0,551)."],
        ["Baja",
         "Rediseñar la captura de coordenadas para que cada sensor reporte una posición fija y "
         "verificada.",
         "La posición viaja con cada lectura, lo que desacopla la geografía de la señal e "
         "imposibilita todo análisis espacial riguroso."],
    ],
    col_widths=[1.9 * cm, 7.0 * cm, 7.6 * cm])

p("El hilo conductor de este análisis es que <b>las conexiones y el territorio importan, pero no "
  "siempre de la forma que el briefing anticipaba</b>. La topología de red resultó decisiva para "
  "entender la propagación de fallos y, al mismo tiempo, irrelevante para el pronóstico de "
  "carga. La dimensión geoespacial, por su parte, no arrojó los agrupamientos esperados — y el "
  "valor de ese resultado negativo es considerable: evita comprometer inversión sobre una "
  "hipótesis que los datos no respaldan.")

h2("Anexo. Reproducibilidad")
p("Todo el análisis reside en <font face='Courier'>geoReference.ipynb</font>, ejecutable de "
  "principio a fin sin errores. Las figuras de este informe se exportan directamente de los "
  "resultados del notebook, de modo que no existe posibilidad de divergencia entre el código y "
  "la evidencia presentada:")
p("<font face='Courier' size='8.5'>pip install -r requirements.txt<br/>"
  "jupyter nbconvert --execute --inplace geoReference.ipynb<br/>"
  "python informe/exportar_figuras.py<br/>"
  "python informe/generar_informe.py</font>")


# --------------------------------------------------------------------------
# Plantillas de página (encabezado y pie)
# --------------------------------------------------------------------------
def draw_cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, PAGE_H - 1.15 * cm, PAGE_W, 1.15 * cm, stroke=0, fill=1)
    canvas.setFillColor(ACCENT)
    canvas.rect(0, 0, PAGE_W, 0.55 * cm, stroke=0, fill=1)
    canvas.restoreState()


def draw_page(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(NAVY)
    canvas.setLineWidth(0.8)
    canvas.line(MARGIN, PAGE_H - MARGIN + 0.42 * cm, PAGE_W - MARGIN, PAGE_H - MARGIN + 0.42 * cm)
    canvas.setFont("Helvetica", 7.6)
    canvas.setFillColor(GREY)
    canvas.drawString(MARGIN, PAGE_H - MARGIN + 0.62 * cm,
                      "Informe Técnico — Challenge 3: Inteligencia Geo-Temporal y de Redes")
    canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - MARGIN + 0.62 * cm,
                           "TechLogistics S.A. | EAFIT 2026-1")
    canvas.line(MARGIN, MARGIN - 0.45 * cm, PAGE_W - MARGIN, MARGIN - 0.45 * cm)
    canvas.drawCentredString(PAGE_W / 2.0, MARGIN - 0.95 * cm, f"{doc.page}")
    canvas.restoreState()


frame_cover = Frame(MARGIN, MARGIN, CONTENT_W, PAGE_H - 2 * MARGIN, id="cover")
frame_body = Frame(MARGIN, MARGIN, CONTENT_W, PAGE_H - 2 * MARGIN - 0.5 * cm, id="body")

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
