from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import streamlit as st

from logic.visualizacion import (
    DEFAULT_DATA_PATH,
    PercentileVisualizationManager,
    calcular_metricas,
    cargar_datos_visualizacion,
    filtrar_datos_visualizacion,
)

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "PERCENTILES Y RIESGOS FINAL.xlsx"

st.title("Visualizacion de percentiles y duraciones")
st.caption("Analiza los percentiles y las comparativas INSS para los diagnosticos priorizados.")

priorizados = st.session_state.get("diagnosticos_priorizados", [])
if not priorizados:
    st.info("Por favor, realice primero una seleccion en la pagina '1 Priorizacion'.")
    st.stop()

filtro_state = st.session_state.setdefault("filtros_visualizacion", {})

data_path = DATA_PATH if DATA_PATH.exists() else DEFAULT_DATA_PATH

df_base = cargar_datos_visualizacion(data_path)
df_disponible = df_base[df_base["codigo"].isin([str(c) for c in priorizados])]

codigos_con_datos = sorted(df_disponible["codigo"].unique().tolist())
codigos_sin_datos = sorted(set(str(c) for c in priorizados) - set(codigos_con_datos))
if codigos_sin_datos:
    st.warning(
        f"{len(codigos_sin_datos)} codigos priorizados no tienen datos disponibles: {', '.join(codigos_sin_datos)}"
    )

if not codigos_con_datos:
    st.info("No hay datos disponibles para los codigos priorizados. Sustituye los ficheros en 'data/'.")
    st.stop()

st.sidebar.header("Filtros")

codigos_default = filtro_state.get("codigos", codigos_con_datos)
if not isinstance(codigos_default, list):
    codigos_default = codigos_con_datos
codigos_default = [codigo for codigo in codigos_default if codigo in codigos_con_datos] or codigos_con_datos
selected_codigos = st.sidebar.multiselect(
    "Diagnosticos a visualizar",
    options=codigos_con_datos,
    default=codigos_default,
)
filtro_state["codigos"] = selected_codigos

if "genero" in df_disponible.columns and not df_disponible["genero"].dropna().empty:
    genero_options = ["Todos"] + sorted(df_disponible["genero"].dropna().unique().tolist())
else:
    genero_options = ["Todos"]

default_genero = filtro_state.get("genero", genero_options[0])
if default_genero not in genero_options:
    default_genero = genero_options[0]
selected_genero = st.sidebar.selectbox("Genero", genero_options, index=genero_options.index(default_genero))
filtro_state["genero"] = selected_genero

if "edad_rango" in df_disponible.columns and not df_disponible["edad_rango"].dropna().empty:
    edad_options = ["Todos"] + sorted(df_disponible["edad_rango"].dropna().unique().tolist())
else:
    edad_options = ["Todos"]

default_edad = filtro_state.get("edad", edad_options[0])
if default_edad not in edad_options:
    default_edad = edad_options[0]
selected_edad = st.sidebar.selectbox("Edad (rangos)", edad_options, index=edad_options.index(default_edad))
filtro_state["edad"] = selected_edad

if "ocupacion" in df_disponible.columns and not df_disponible["ocupacion"].dropna().empty:
    ocupacion_options = ["Todos"] + sorted(df_disponible["ocupacion"].dropna().unique().tolist())
else:
    ocupacion_options = ["Todos"]

default_ocupacion = filtro_state.get("ocupacion", ocupacion_options[0])
if default_ocupacion not in ocupacion_options:
    default_ocupacion = ocupacion_options[0]
selected_ocupacion = st.sidebar.selectbox(
    "Ocupacion",
    ocupacion_options,
    index=ocupacion_options.index(default_ocupacion),
)
filtro_state["ocupacion"] = selected_ocupacion

mostrar = st.sidebar.button("Aplicar Filtros y Visualizar", type="primary")

if not mostrar:
    st.info("Selecciona la combinacion de filtros en la barra lateral y pulsa 'Aplicar Filtros y Visualizar'.")
    st.stop()

if not selected_codigos:
    st.warning("Selecciona al menos un diagnostico en el filtro de la barra lateral.")
    st.stop()

df_filtrado = filtrar_datos_visualizacion(
    df_base,
    selected_codigos,
    genero=selected_genero,
    edad=selected_edad,
    ocupacion=selected_ocupacion,
)

if df_filtrado.empty:
    st.warning("No hay datos para los filtros actuales.")
    st.stop()

st.caption(
    "Filtros activos – Diagnosticos: {diag} | Genero: {genero} | Edad: {edad} | Ocupacion: {ocup}".format(
        diag=", ".join(selected_codigos),
        genero=selected_genero,
        edad=selected_edad,
        ocup=selected_ocupacion,
    )
)

viz_manager = PercentileVisualizationManager()
fig = viz_manager.create_chart(df_filtrado)
if fig is not None:
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)
else:
    st.warning("No se pudo generar la visualizacion grafica.")

metricas_df = calcular_metricas(df_filtrado)
if metricas_df.empty:
    st.warning("No hay datos agregados para mostrar la tabla de percentiles.")
    st.stop()

st.markdown("#### Tabla de percentiles y duraciones (agregada)")
tabla = metricas_df.copy()
for col in ["p50", "p75", "p90", "dur_optima", "dur_estandar", "gap_optima", "gap_estandar"]:
    if col in tabla.columns:
        tabla[col] = tabla[col].round(1)

st.dataframe(
    tabla,
    use_container_width=True,
    hide_index=True,
    column_config={
        "codigo": st.column_config.Column("Codigo", disabled=True),
        "p50": st.column_config.NumberColumn("p50", format="%.1f"),
        "p75": st.column_config.NumberColumn("p75", format="%.1f"),
        "p90": st.column_config.NumberColumn("p90", format="%.1f"),
        "dur_optima": st.column_config.NumberColumn("Duracion optima", format="%.1f"),
        "dur_estandar": st.column_config.NumberColumn("Duracion estandar", format="%.1f"),
        "gap_optima": st.column_config.NumberColumn("Gap vs optima", format="%.1f"),
        "gap_estandar": st.column_config.NumberColumn("Gap vs estandar", format="%.1f"),
        "muestras": st.column_config.NumberColumn("Muestras", format="%.0f"),
    },
)

csv_metricas = tabla.to_csv(index=False).encode("utf-8")
st.download_button(
    "Exportar resumen CSV",
    data=csv_metricas,
    file_name="visualizacion_percentiles_resumen.csv",
    mime="text/csv",
)

csv_detalle = df_filtrado.to_csv(index=False).encode("utf-8")
st.download_button(
    "Exportar detalle filtrado CSV",
    data=csv_detalle,
    file_name="visualizacion_percentiles_detalle.csv",
    mime="text/csv",
)
