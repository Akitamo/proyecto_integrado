from __future__ import annotations

from pathlib import Path

import streamlit as st

from logic.seleccion import render_bloque_seleccion

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

st.set_page_config(
    page_title="Seleccion",
    page_icon="📊",
    layout="wide",
)

st.title("Priorizacion de diagnosticos")

resultado = render_bloque_seleccion(
    data_path=DATA_DIR / "Dx_consolidadov3.xlsx",
    state_key="diagnosticos_priorizados",
)

codigos_actuales = resultado.get("codigos_cuadrante", [])
previos = st.session_state.get("diagnosticos_priorizados")
if previos != codigos_actuales:
    st.session_state["diagnosticos_priorizados"] = codigos_actuales
    st.session_state.pop("filtros_visualizacion", None)

st.markdown("---")
