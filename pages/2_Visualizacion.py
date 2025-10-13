from __future__ import annotations

from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

from logic.visualizacion import (
    DEFAULT_DATA_PATH,
    PercentileVisualizationManager,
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

if not codigos_con_datos:
    st.info("No hay datos disponibles para los codigos priorizados. Sustituye los ficheros en 'data/'.")
    st.stop()

st.sidebar.header("Filtros")

# Sistema de seleccion con checkboxes
st.sidebar.markdown("**Diagnosticos a visualizar**")

# Toggle para mostrar solo diagnosticos con datos
mostrar_solo_con_datos = st.sidebar.checkbox(
    "Mostrar solo diagnósticos con datos",
    value=True,
    key="toggle_solo_con_datos"
)

# Campo de busqueda
busqueda = st.sidebar.text_input("🔍 Buscar codigo", key="busqueda_codigo", placeholder="Ej: 300, 724...")

# Filtrar codigos segun busqueda y disponibilidad
todos_codigos = sorted([str(c) for c in priorizados])

# Aplicar filtro de disponibilidad de datos
if mostrar_solo_con_datos:
    codigos_disponibles = [c for c in todos_codigos if c in codigos_con_datos]
else:
    codigos_disponibles = todos_codigos

# Aplicar filtro de busqueda
if busqueda.strip():
    codigos_filtrados = [c for c in codigos_disponibles if busqueda.strip() in str(c)]
else:
    codigos_filtrados = codigos_disponibles

# Estado de seleccion - inicializar con contador de resets
if "codigos_seleccionados" not in filtro_state:
    filtro_state["codigos_seleccionados"] = set(codigos_con_datos)
if "checkbox_reset_counter" not in filtro_state:
    filtro_state["checkbox_reset_counter"] = 0

# Boton seleccionar/deseleccionar todos
col_btn1, col_btn2 = st.sidebar.columns(2)
with col_btn1:
    if st.button("✓ Todos", key="sel_todos", use_container_width=True):
        # Seleccionar solo los que tienen datos
        filtro_state["codigos_seleccionados"] = set(codigos_con_datos)
        # Incrementar contador para forzar recreacion de checkboxes
        filtro_state["checkbox_reset_counter"] += 1
with col_btn2:
    if st.button("✗ Ninguno", key="desel_todos", use_container_width=True):
        filtro_state["codigos_seleccionados"] = set()
        # Incrementar contador para forzar recreacion de checkboxes
        filtro_state["checkbox_reset_counter"] += 1

# Mostrar checkboxes con indicadores
st.sidebar.markdown(f"---")
st.sidebar.caption(f"Mostrando {len(codigos_filtrados)} de {len(todos_codigos)} diagnosticos")

# Contenedor scrollable para los checkboxes
# Usar el contador de reset en las keys para forzar recreacion
reset_counter = filtro_state["checkbox_reset_counter"]

with st.sidebar.container():
    for codigo in codigos_filtrados:
        codigo_str = str(codigo)
        tiene_datos = codigo_str in codigos_con_datos
        icono = "✅" if tiene_datos else "⚠️"
        etiqueta = f"{icono} {codigo_str}"

        esta_seleccionado = codigo_str in filtro_state["codigos_seleccionados"]

        # Key unica que cambia cuando se presiona seleccionar/deseleccionar todos
        checkbox_key = f"check_{codigo_str}_{reset_counter}"

        nuevo_estado = st.checkbox(
            etiqueta,
            value=esta_seleccionado,
            key=checkbox_key,
            disabled=not tiene_datos,
            help="Sin datos disponibles" if not tiene_datos else None
        )

        # Actualizar estado
        if nuevo_estado:
            filtro_state["codigos_seleccionados"].add(codigo_str)
        else:
            filtro_state["codigos_seleccionados"].discard(codigo_str)

# Mostrar informacion sobre diagnosticos sin datos
if codigos_sin_datos:
    with st.sidebar.expander(f"💡 {len(codigos_sin_datos)} diagnosticos sin datos"):
        st.caption(", ".join(codigos_sin_datos))

st.sidebar.markdown("---")

# Obtener seleccion final
selected_codigos = [c for c in filtro_state["codigos_seleccionados"] if c in codigos_con_datos]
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
    edad_options = sorted(df_disponible["edad_rango"].dropna().unique().tolist())
else:
    edad_options = []

default_edad = filtro_state.get("edad", [])
if not isinstance(default_edad, list):
    default_edad = []
# Filtrar defaults que ya no existen en las opciones
default_edad = [e for e in default_edad if e in edad_options]

selected_edad = st.sidebar.multiselect(
    "Edad (rangos)",
    options=edad_options,
    default=default_edad,
    help="Selecciona uno o más rangos. Vacío = todos los rangos"
)
filtro_state["edad"] = selected_edad

if "ocupacion" in df_disponible.columns and not df_disponible["ocupacion"].dropna().empty:
    ocupacion_options = sorted(df_disponible["ocupacion"].dropna().unique().tolist())
else:
    ocupacion_options = []

default_ocupacion = filtro_state.get("ocupacion", [])
if not isinstance(default_ocupacion, list):
    default_ocupacion = []
# Filtrar defaults que ya no existen en las opciones
default_ocupacion = [o for o in default_ocupacion if o in ocupacion_options]

selected_ocupacion = st.sidebar.multiselect(
    "Ocupacion",
    options=ocupacion_options,
    default=default_ocupacion,
    help="Selecciona una o más ocupaciones. Vacío = todas las ocupaciones"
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

# Formatear filtros para display
edad_display = ", ".join(selected_edad) if selected_edad else "Todos"
ocupacion_display = ", ".join(selected_ocupacion) if selected_ocupacion else "Todos"

st.caption(
    "Filtros activos – Diagnosticos: {diag} | Genero: {genero} | Edad: {edad} | Ocupacion: {ocup}".format(
        diag=", ".join(selected_codigos),
        genero=selected_genero,
        edad=edad_display,
        ocup=ocupacion_display,
    )
)

viz_manager = PercentileVisualizationManager()
fig = viz_manager.create_chart(df_filtrado)
if fig is not None:
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)
else:
    st.warning("No se pudo generar la visualizacion grafica.")

percentil_columns = ["Min", "P20", "P40", "P60", "P80", "P99", "Max"]
detalle_columns = [
    "codigo",
    "genero",
    "edad_rango",
    "ocupacion",
    "perfil",
    "muestras",
    *percentil_columns,
    "dur_optima",
    "dur_estandar",
]
present_columns = [col for col in detalle_columns if col in df_filtrado.columns]

tabla_detalle = df_filtrado[present_columns].copy()
if "muestras" in tabla_detalle.columns:
    tabla_detalle = tabla_detalle.rename(columns={"muestras": "N"})

for col in percentil_columns + ["dur_optima", "dur_estandar"]:
    if col in tabla_detalle.columns:
        tabla_detalle[col] = pd.to_numeric(tabla_detalle[col], errors="coerce").round(1)

with st.expander("Tabla de percentiles por perfil (detallada)", expanded=False):
    st.dataframe(
        tabla_detalle,
        use_container_width=True,
        hide_index=True,
        column_config={
            "codigo": st.column_config.Column("Codigo", disabled=True),
            "genero": st.column_config.Column("Genero"),
            "edad_rango": st.column_config.Column("Edad"),
            "ocupacion": st.column_config.Column("Ocupacion"),
            "perfil": st.column_config.Column("Perfil"),
            "N": st.column_config.NumberColumn("N", format="%.0f"),
            "Min": st.column_config.NumberColumn("Min", format="%.1f"),
            "P20": st.column_config.NumberColumn("P20", format="%.1f"),
            "P40": st.column_config.NumberColumn("P40", format="%.1f"),
            "P60": st.column_config.NumberColumn("P60", format="%.1f"),
            "P80": st.column_config.NumberColumn("P80", format="%.1f"),
            "P99": st.column_config.NumberColumn("P99", format="%.1f"),
            "Max": st.column_config.NumberColumn("Max", format="%.1f"),
            "dur_optima": st.column_config.NumberColumn("Duracion optima INSS", format="%.1f"),
            "dur_estandar": st.column_config.NumberColumn("Duracion estandar INSS", format="%.1f"),
        },
    )

csv_detalle = tabla_detalle.to_csv(index=False).encode("utf-8")
st.download_button(
    "Exportar tabla detallada CSV",
    data=csv_detalle,
    file_name="visualizacion_percentiles_detalle.csv",
    mime="text/csv",
)
