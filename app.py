from __future__ import annotations

from pathlib import Path

import streamlit as st

from logic.seleccion import render_bloque_seleccion
from logic.visualizacion import render_bloque_visualizacion

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

st.set_page_config(
    page_title="Seleccion y Visualizacion de Diagnosticos (Piloto)",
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


def main() -> None:
    st.title("Seleccion y Visualizacion de Diagnosticos (Piloto)")
    st.caption(
        "Piloto integrado que combina el modulo de seleccion original y una visualizacion focalizada en los diagnosticos priorizados."
    )

    st.session_state.setdefault("diagnosticos_priorizados", [])
    st.session_state.setdefault("filtros_visualizacion", {})

    st.markdown("## Bloque 1 - Seleccion y Priorizacion de Diagnosticos")
    _ = render_bloque_seleccion(
        data_path=DATA_DIR / "Dx_consolidadov3.xlsx",
        state_key="diagnosticos_priorizados",
    )

    st.markdown("## Bloque 2 - Visualizacion de percentiles y duraciones")
    render_bloque_visualizacion(
        codigos_priorizados=st.session_state["diagnosticos_priorizados"],
        data_path=DATA_DIR / "PERCENTILES Y RIESGOS FINAL.xlsx",
        state_key="filtros_visualizacion",
    )

    st.markdown("---")
    st.caption("Este piloto usa datos de ejemplo; sustituye los archivos en `data/` por tus fuentes reales para analizar tus diagnosticos.")


if __name__ == "__main__":
    main()

