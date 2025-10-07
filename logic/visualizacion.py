from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Sequence

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

DEFAULT_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "visualizacion_muestra.csv"


@st.cache_data(show_spinner=False)
def cargar_datos_visualizacion(data_path: str | Path = DEFAULT_DATA_PATH) -> pd.DataFrame:
    path = Path(data_path)
    if not path.exists():
        raise FileNotFoundError(f"No se encontro el archivo de datos de visualizacion: {path}")
    if path.suffix.lower() in {".xlsx", ".xls"}:
        df = pd.read_excel(path)
    else:
        df = pd.read_csv(path)
    df["codigo"] = df["codigo"].astype(str)
    if "genero" in df.columns:
        df["genero"] = df["genero"].astype(str)
    if "edad_rango" in df.columns:
        df["edad_rango"] = df["edad_rango"].astype(str)
    if "ocupacion" in df.columns:
        df["ocupacion"] = df["ocupacion"].astype(str)
    return df


def _weighted_mean(series: pd.Series, weights: pd.Series | None) -> float:
    if weights is None or weights.sum() == 0:
        return float(series.mean())
    return float(np.average(series, weights=weights))


@st.cache_data(show_spinner=True)
def get_visualizacion_metrics(
    codigos: Sequence[str],
    edad: str | None = None,
    genero: str | None = None,
    ocupacion: str | None = None,
    data_path: str | Path = DEFAULT_DATA_PATH,
) -> pd.DataFrame:
    """
    Devuelve al menos:
      - codigo (str)
      - p50 (float)
      - p75 (float)
      - p90 (float)
      - dur_optima (float)
      - dur_estandar (float)
    Aplica filtros si existen.
    """
    if not codigos:
        return pd.DataFrame(columns=["codigo", "p50", "p75", "p90", "dur_optima", "dur_estandar", "muestras"])

    df = cargar_datos_visualizacion(data_path)
    codigos_set = {str(c) for c in codigos}
    df_filtrado = df[df["codigo"].isin(codigos_set)].copy()

    if edad:
        df_filtrado = df_filtrado[df_filtrado["edad_rango"] == edad]
    if genero and genero != "Todos":
        df_filtrado = df_filtrado[df_filtrado["genero"] == genero]
    if ocupacion and ocupacion != "Todos":
        df_filtrado = df_filtrado[df_filtrado["ocupacion"] == ocupacion]

    if df_filtrado.empty:
        return pd.DataFrame(columns=["codigo", "p50", "p75", "p90", "dur_optima", "dur_estandar", "muestras"])

    resultados: List[Dict[str, float | str]] = []
    for codigo, grupo in df_filtrado.groupby("codigo"):
        pesos = grupo["muestras"] if "muestras" in grupo.columns else None
        resultados.append(
            {
                "codigo": codigo,
                "p50": _weighted_mean(grupo["p50"], pesos),
                "p75": _weighted_mean(grupo["p75"], pesos),
                "p90": _weighted_mean(grupo["p90"], pesos),
                "dur_optima": _weighted_mean(grupo["dur_optima"], pesos),
                "dur_estandar": _weighted_mean(grupo["dur_estandar"], pesos),
                "muestras": float(grupo["muestras"].sum()) if "muestras" in grupo.columns else float(len(grupo)),
            }
        )

    df_resultado = pd.DataFrame(resultados).sort_values("codigo").reset_index(drop=True)
    df_resultado["gap_estandar"] = df_resultado["dur_estandar"] - df_resultado["p50"]
    df_resultado["gap_optima"] = df_resultado["p50"] - df_resultado["dur_optima"]
    return df_resultado


def render_bloque_visualizacion(
    codigos_priorizados: Sequence[str],
    data_path: str | Path = DEFAULT_DATA_PATH,
    state_key: str = "filtros_visualizacion",
) -> Dict[str, object]:
    st.markdown("### Visualizacion de percentiles y duraciones")

    codigos_priorizados = sorted({str(c) for c in codigos_priorizados})
    if not codigos_priorizados:
        st.info("Prioriza diagnosticos en el bloque superior para activar esta visualizacion.")
        return {"codigos_disponibles": [], "resultado": pd.DataFrame()}

    df_base = cargar_datos_visualizacion(data_path)
    df_disponible = df_base[df_base["codigo"].isin(codigos_priorizados)]

    codigos_con_datos = sorted(df_disponible["codigo"].unique().tolist())
    codigos_sin_datos = sorted(set(codigos_priorizados) - set(codigos_con_datos))

    if codigos_sin_datos:
        st.warning(f"{len(codigos_sin_datos)} codigos no tienen datos en la visualizacion: {', '.join(codigos_sin_datos)}")

    if not codigos_con_datos:
        st.info("Carga datos para los diagnosticos priorizados y vuelve a intentarlo.")
        return {"codigos_disponibles": [], "resultado": pd.DataFrame()}

    stored_state = st.session_state.setdefault(state_key, {})
    priorizados_hash = tuple(codigos_priorizados)
    if stored_state.get("priorizados_hash") != priorizados_hash:
        st.session_state.pop(f"{state_key}_resultado", None)
        stored_state["priorizados_hash"] = priorizados_hash

    codigo_key = f"{state_key}_codigos"
    if codigo_key not in st.session_state:
        st.session_state[codigo_key] = codigos_con_datos

    genero_key = f"{state_key}_genero"
    if genero_key not in st.session_state:
        st.session_state[genero_key] = "Todos"

    edad_key = f"{state_key}_edad"
    if edad_key not in st.session_state:
        st.session_state[edad_key] = "Todos"

    ocupacion_key = f"{state_key}_ocupacion"
    if ocupacion_key not in st.session_state:
        st.session_state[ocupacion_key] = "Todos"

    selected_codigos = st.multiselect(
        "Diagnosticos a visualizar",
        options=codigos_con_datos,
        default=st.session_state[codigo_key],
        key=codigo_key,
    )

    genero_opciones = ["Todos"] + sorted(df_disponible["genero"].dropna().unique().tolist()) if "genero" in df_disponible.columns else ["Todos"]
    if st.session_state[genero_key] not in genero_opciones:
        st.session_state[genero_key] = "Todos"
    selected_genero = st.selectbox(
        "Genero",
        genero_opciones,
        index=genero_opciones.index(st.session_state[genero_key]),
        key=genero_key,
    )

    edad_opciones = ["Todos"] + sorted(df_disponible["edad_rango"].dropna().unique().tolist()) if "edad_rango" in df_disponible.columns else ["Todos"]
    if st.session_state[edad_key] not in edad_opciones:
        st.session_state[edad_key] = "Todos"
    selected_edad = st.selectbox(
        "Edad (rangos)",
        edad_opciones,
        index=edad_opciones.index(st.session_state[edad_key]),
        key=edad_key,
    )

    ocupacion_opciones = ["Todos"] + sorted(df_disponible["ocupacion"].dropna().unique().tolist()) if "ocupacion" in df_disponible.columns else ["Todos"]
    if st.session_state[ocupacion_key] not in ocupacion_opciones:
        st.session_state[ocupacion_key] = "Todos"
    selected_ocupacion = st.selectbox(
        "Ocupacion",
        ocupacion_opciones,
        index=ocupacion_opciones.index(st.session_state[ocupacion_key]),
        key=ocupacion_key,
    )

    update_requested = st.button("Actualizar", type="primary")

    result_key = f"{state_key}_resultado"
    should_compute = update_requested or st.session_state.get(result_key) is None

    if should_compute and selected_codigos:
        metricas = get_visualizacion_metrics(
            codigos=tuple(selected_codigos),
            edad=None if selected_edad == "Todos" else selected_edad,
            genero=None if selected_genero == "Todos" else selected_genero,
            ocupacion=None if selected_ocupacion == "Todos" else selected_ocupacion,
            data_path=data_path,
        )
        st.session_state[result_key] = metricas
        stored_state.update(
            {
                "codigos": list(selected_codigos),
                "genero": selected_genero,
                "edad": selected_edad,
                "ocupacion": selected_ocupacion,
            }
        )
    elif should_compute:
        st.session_state[result_key] = pd.DataFrame()

    metricas_df: pd.DataFrame = st.session_state.get(result_key, pd.DataFrame())

    if selected_codigos:
        st.caption(
            f"Diagnosticos activos: {', '.join(selected_codigos)} - Filtros -> Genero: {selected_genero}, Edad: {selected_edad}, Ocupacion: {selected_ocupacion}"
        )
    else:
        st.info("Selecciona al menos un diagnostico en el multiselect para actualizar la visualizacion.")

    if metricas_df.empty:
        st.warning("No hay datos para los filtros actuales.")
        return {"codigos_disponibles": codigos_con_datos, "resultado": metricas_df}

    st.markdown("#### Tabla de percentiles y duraciones")
    tabla = metricas_df.copy()
    tabla["p50"] = tabla["p50"].round(1)
    tabla["p75"] = tabla["p75"].round(1)
    tabla["p90"] = tabla["p90"].round(1)
    tabla["dur_optima"] = tabla["dur_optima"].round(1)
    tabla["dur_estandar"] = tabla["dur_estandar"].round(1)
    tabla["gap_optima"] = tabla["gap_optima"].round(1)
    tabla["gap_estandar"] = tabla["gap_estandar"].round(1)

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

    st.markdown("#### Comparativa grafica")
    grafico_df = tabla.melt(
        id_vars=["codigo"],
        value_vars=["p50", "p75", "p90", "dur_estandar", "dur_optima"],
        var_name="metrica",
        value_name="dias",
    )
    fig = px.bar(
        grafico_df,
        x="codigo",
        y="dias",
        color="metrica",
        barmode="group",
        title="Percentiles y duraciones por diagnostico",
    )
    fig.update_layout(margin=dict(l=40, r=20, t=60, b=40))
    st.plotly_chart(fig, use_container_width=True)

    csv_bytes = tabla.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Exportar CSV",
        data=csv_bytes,
        file_name="visualizacion_percentiles.csv",
        mime="text/csv",
    )

    return {"codigos_disponibles": codigos_con_datos, "resultado": metricas_df}
