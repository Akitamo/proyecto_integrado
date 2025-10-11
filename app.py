from __future__ import annotations

from pathlib import Path

import streamlit as st

from logic.seleccion import render_bloque_seleccion

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

st.set_page_config(
    page_title="Diagnosticos - Priorizacion",
    layout="wide",
)

CHIP_STYLE = """
<style>
.chips-container {
    display: flex;
    flex-wrap: wrap;
    gap: 0.25rem;
    margin-bottom: 0.5rem;
}
.chip {
    background-color: #e9f2ff;
    color: #1f4aa3;
    padding: 0.2rem 0.5rem;
    border-radius: 999px;
    font-size: 0.85rem;
    border: 1px solid #c2d9ff;
}
</style>
"""
st.markdown(CHIP_STYLE, unsafe_allow_html=True)

st.sidebar.markdown("### Navegacion")
try:
    st.sidebar.link_button("Ir a Visualizacion", "./2_Visualizacion")
except AttributeError:
    st.sidebar.markdown("[Ir a Visualizacion](./2_Visualizacion)")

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
