# -*- coding: utf-8 -*-
"""Exporta a PNG las figuras Plotly embebidas en los outputs de geoReference.ipynb.

Uso (desde la raíz del repositorio):
    python informe/exportar_figuras.py

Requiere que el notebook haya sido ejecutado previamente (las figuras se leen de
los outputs guardados, no se recalculan).
"""
from pathlib import Path

import nbformat as nbf
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parent.parent
NB = ROOT / "geoReference.ipynb"
OUT = ROOT / "informe" / "figuras"
OUT.mkdir(parents=True, exist_ok=True)

# (índice de celda, índice de output, nombre de archivo, ancho, alto)
SELECTED = [
    (13, 0, "t1_mapa_ndvi_humedad", 1000, 620),
    (16, 0, "t1_kmeans_zonas", 1000, 620),
    (25, 3, "t2_rolling_ener5", 1000, 460),
    (28, 0, "t2_drift_ener5", 1000, 440),
    (28, 1, "t2_diff_ener5", 1000, 400),
    (37, 0, "t3_psd_ener4", 1000, 440),
    (39, 0, "t3_espectrograma_ener4", 1100, 460),
    (41, 1, "t3_psd_ruido_inyectado", 1000, 440),
    (44, 0, "t4_psd_agro3", 1000, 440),
    (46, 0, "t4_reconstruccion_agro3", 1000, 440),
    (59, 0, "t5_centralidades_ener", 1100, 440),
    (67, 0, "t5_grafo_bipartito_ener", 1000, 620),
    (78, 0, "p2_psd_geo_vars", 1100, 420),
    (83, 0, "p2_ndvi_vs_viento", 1000, 460),
    (83, 1, "p2_mapa_denoised", 1000, 560),
    (91, 0, "p3_arimax_ajuste", 1050, 560),
]


def main() -> None:
    nb = nbf.read(NB, as_version=4)
    for cell_idx, out_idx, slug, w, h in SELECTED:
        spec = nb.cells[cell_idx]["outputs"][out_idx]["data"]["application/vnd.plotly.v1+json"]
        fig = go.Figure(data=spec.get("data", []), layout=spec.get("layout", {}))
        fig.update_layout(
            template="plotly_white", width=w, height=h,
            margin=dict(l=60, r=30, t=70, b=55),
        )
        target = OUT / f"{slug}.png"
        fig.write_image(str(target), width=w, height=h, scale=2)
        print(f"OK  {slug:32s} {target.stat().st_size / 1024:8.1f} KB")


if __name__ == "__main__":
    main()
