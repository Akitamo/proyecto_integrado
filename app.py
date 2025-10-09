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
menu_option = st.sidebar.radio(
    "",
    options=["1 · Priorizacion", "2 · Visualizacion"],
    index=0,
    label_visibility="collapsed",
)

if menu_option == "2 · Visualizacion":
    try:
        st.switch_page("pages/2_Visualizacion.py")
    except Exception:
        st.session_state["_pending_visualizacion"] = True

st.title("Priorizacion de diagnosticos")
st.caption(
    "Fase 1 del flujo: aplica filtros, prioriza diagnosticos y prepara la lista para el analisis detallado."
)

st.session_state.setdefault("diagnosticos_priorizados", [])

resultado_seleccion = render_bloque_seleccion(
    data_path=DATA_DIR / "Dx_consolidadov3.xlsx",
    state_key="diagnosticos_priorizados",
)

priorizados_actuales = resultado_seleccion.get("seleccion_activa", [])

st.markdown("---")
confirmar = st.button(
    "Analizar Diagnosticos Priorizados",
    type="primary",
    disabled=len(priorizados_actuales) == 0,
)

if confirmar:
    st.session_state["diagnosticos_priorizados"] = priorizados_actuales
    st.session_state.pop("filtros_visualizacion", None)
    st.session_state.pop("_pending_visualizacion", None)
    st.success(
        f"Se guardo la priorizacion de {len(priorizados_actuales)} diagnosticos. Abriendo la fase 2..."
    )
    try:
        st.switch_page("pages/2_Visualizacion.py")
    except Exception:
        st.session_state["_pending_visualizacion"] = True
        st.info("No se pudo cambiar automaticamente de pagina. Selecciona '2 · Visualizacion' en el menu lateral.")
elif priorizados_actuales:
    st.info(
        'Pulsa "Analizar Diagnosticos Priorizados" para guardar la seleccion y pasar a la visualizacion.'
    )
else:
    st.caption("Selecciona uno o mas diagnosticos para habilitar la fase de visualizacion.")

if st.session_state.get("_pending_visualizacion") and menu_option == "2 · Visualizacion":
    st.session_state.pop("_pending_visualizacion", None)
    st.switch_page("pages/2_Visualizacion.py")
