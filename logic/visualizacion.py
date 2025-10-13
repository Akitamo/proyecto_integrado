from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Sequence

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
import streamlit as st

DEFAULT_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "PERCENTILES Y RIESGOS FINAL.xlsx"

VISUALIZACION_RENAME_MAP = {
    "cie9 3dig": "codigo",
    "codigo": "codigo",
    "cod genero": "genero",
    "genero": "genero",
    "gr edad 10": "edad_rango",
    "edad_rango": "edad_rango",
    "gr ocupac": "ocupacion",
    "ocupacion": "ocupacion",
    "perfil": "perfil",
    "n": "muestras",
    "p20": "P20",
    "p40": "P40",
    "p60": "P60",
    "p80": "P80",
    "p99": "P99",
    "min": "Min",
    "max": "Max",
    "durestd inss1": "dur_estandar",
    "durestd inss min": "dur_estandar",
    "duropt inss1": "dur_optima",
    "duropt inss min": "dur_optima",
}

PERCENTILE_COLUMNS = ["Min", "P20", "P40", "P60", "P80", "P99", "Max"]

MATPLOTLIB_RC = {
    "font.size": 10,
    "axes.labelsize": 12,
    "axes.titlesize": 14,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "figure.titlesize": 16,
    "figure.dpi": 100,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
}

VISUAL_CONFIG = {
    "figure_size": (16, 12),
    "colormap": "RdYlGn_r",
    "left_margin": 35,
    "right_margin": 35,
    "min_bar_height": 0.25,
    "max_bar_height": 0.6,
    "min_segment_width": 0.5,
    "min_segment_ratio": 0.01,
    "colors": {
        "light_gray": "lightgray",
        "dark_gray": "dimgray",
        "black": "black",
        "blue": "#1F77B4",
        "max_overlap": "#C62828",
    },
}

LEGEND_TEXTS = {
    "min": "Min",
    "p20": "P20",
    "p40": "P40",
    "p60": "P60",
    "p80": "P80",
    "p99": "P99",
    "constant": "Distribucion constante",
    "standard": "Duracion estandar INSS",
    "optimal": "Duracion optima INSS",
}

plt.rcParams.update(MATPLOTLIB_RC)


@st.cache_data(show_spinner=False)
def cargar_datos_visualizacion(data_path: str | Path = DEFAULT_DATA_PATH) -> pd.DataFrame:
    path = Path(data_path)
    if not path.exists():
        raise FileNotFoundError(f"No se encontro el archivo de datos de visualizacion: {path}")
    if path.suffix.lower() in {".xlsx", ".xls"}:
        df = pd.read_excel(path)
    else:
        df = pd.read_csv(path)

    df = df.copy()

    trimmed_columns = {col: str(col).strip() for col in df.columns}
    df = df.rename(columns=trimmed_columns)

    rename_candidates: Dict[str, str] = {}
    for original in list(df.columns):
        normalized = str(original).strip().lower()
        target = VISUALIZACION_RENAME_MAP.get(normalized)
        if target and original != target:
            rename_candidates[original] = target
    if rename_candidates:
        df = df.rename(columns=rename_candidates)

    df.columns = [str(col).strip() for col in df.columns]

    if "codigo" not in df.columns:
        available = ", ".join(df.columns)
        raise ValueError(
            "El dataset de visualizacion debe contener una columna 'codigo'. "
            f"Columnas disponibles: {available}"
        )

    df["codigo"] = df["codigo"].astype(str).str.strip()

    for optional in ("genero", "edad_rango", "ocupacion", "perfil"):
        if optional in df.columns:
            df[optional] = df[optional].astype(str).str.strip()

    numeric_candidates = [
        "p20", "P20",
        "p40", "P40",
        "p50",
        "p60", "P60",
        "p75",
        "p80", "P80",
        "p90",
        "p99", "P99",
        "min", "Min",
        "max", "Max",
        "dur_optima",
        "dur_estandar",
        "muestras",
    ]
    for col in numeric_candidates:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "p50" not in df.columns:
        source_50 = None
        if "p40" in df.columns:
            source_50 = df["p40"]
        elif "P40" in df.columns:
            source_50 = df["P40"]
        elif "p60" in df.columns:
            source_50 = df["p60"]
        elif "P60" in df.columns:
            source_50 = df["P60"]
        if source_50 is not None:
            df["p50"] = pd.to_numeric(source_50, errors="coerce")
    if "p75" not in df.columns:
        source_75 = None
        if "p60" in df.columns:
            source_75 = df["p60"]
        elif "P60" in df.columns:
            source_75 = df["P60"]
        elif "p80" in df.columns:
            source_75 = df["p80"]
        elif "P80" in df.columns:
            source_75 = df["P80"]
        if source_75 is not None:
            df["p75"] = pd.to_numeric(source_75, errors="coerce")
    if "p90" not in df.columns:
        source_90 = None
        if "p80" in df.columns:
            source_90 = df["p80"]
        elif "P80" in df.columns:
            source_90 = df["P80"]
        if source_90 is not None:
            df["p90"] = pd.to_numeric(source_90, errors="coerce")

    if "muestras" in df.columns:
        df["muestras"] = df["muestras"].fillna(0.0)
    else:
        df["muestras"] = 1.0

    return df


def _weighted_mean(series: pd.Series, weights: pd.Series | None) -> float:
    if series is None or series.empty:
        return float("nan")

    series_clean = series.dropna()
    if series_clean.empty:
        return float("nan")

    if weights is None:
        return float(series_clean.mean())

    weights_clean = weights.loc[series_clean.index].fillna(0.0)
    if weights_clean.sum() == 0:
        return float(series_clean.mean())

    return float(np.average(series_clean, weights=weights_clean))


def _weighted_mean_column(df: pd.DataFrame, column: str, weights: pd.Series | None) -> float:
    if column not in df.columns:
        return float("nan")
    series = pd.to_numeric(df[column], errors="coerce")
    return _weighted_mean(series, weights)


def calcular_metricas(df: pd.DataFrame) -> pd.DataFrame:
    base_columns = ["codigo", "p50", "p75", "p90", "dur_optima", "dur_estandar", "muestras"]
    if df.empty:
        return pd.DataFrame(columns=base_columns + ["gap_estandar", "gap_optima"])

    resultados: List[Dict[str, float | str]] = []
    pesos = df["muestras"] if "muestras" in df.columns else None

    for codigo, grupo in df.groupby("codigo"):
        peso_grupo = pesos.loc[grupo.index] if pesos is not None else None
        resultados.append(  # type: ignore[list-item]
            {
                "codigo": codigo,
                "p50": _weighted_mean_column(grupo, "p50", peso_grupo),
                "p75": _weighted_mean_column(grupo, "p75", peso_grupo),
                "p90": _weighted_mean_column(grupo, "p90", peso_grupo),
                "dur_optima": _weighted_mean_column(grupo, "dur_optima", peso_grupo),
                "dur_estandar": _weighted_mean_column(grupo, "dur_estandar", peso_grupo),
                "muestras": float(np.nansum(grupo["muestras"])) if "muestras" in grupo.columns else float(len(grupo)),
            }
        )

    resultado_df = pd.DataFrame(resultados).sort_values("codigo").reset_index(drop=True)
    resultado_df["gap_estandar"] = resultado_df["dur_estandar"] - resultado_df["p50"]
    resultado_df["gap_optima"] = resultado_df["p50"] - resultado_df["dur_optima"]
    return resultado_df


def filtrar_datos_visualizacion(
    df: pd.DataFrame,
    codigos: Sequence[str],
    genero: str | None = None,
    edad: str | list[str] | None = None,
    ocupacion: str | list[str] | None = None,
) -> pd.DataFrame:
    if not codigos:
        return pd.DataFrame(columns=df.columns)

    filtrado = df[df["codigo"].isin([str(c) for c in codigos])].copy()

    # Obtener columnas como lista de Python para evitar comparaciones de pandas
    cols = list(filtrado.columns)

    # Filtro de genero - aceptar cadenas o colecciones
    if genero is not None and "genero" in cols:
        if isinstance(genero, str):
            if genero and genero != "Todos":
                filtrado = filtrado[filtrado["genero"] == genero]
        elif isinstance(genero, (list, tuple, set)):
            generos_validos = [g for g in genero if isinstance(g, str) and g and g != "Todos"]
            if generos_validos:
                filtrado = filtrado[filtrado["genero"].isin(generos_validos)]

    # Filtro de edad - normalizar a lista si es string
    if edad is not None and "edad_rango" in cols:
        if isinstance(edad, str):
            if edad != "Todos":
                filtrado = filtrado[filtrado["edad_rango"].isin([edad])]
        elif isinstance(edad, list) and len(edad) > 0:
            filtrado = filtrado[filtrado["edad_rango"].isin(edad)]

    # Filtro de ocupacion - normalizar a lista si es string
    if ocupacion is not None and "ocupacion" in cols:
        if isinstance(ocupacion, str):
            if ocupacion != "Todos":
                filtrado = filtrado[filtrado["ocupacion"].isin([ocupacion])]
        elif isinstance(ocupacion, list) and len(ocupacion) > 0:
            filtrado = filtrado[filtrado["ocupacion"].isin(ocupacion)]

    # Convertir columns a set para comparaciones seguras
    cols_set = set(filtrado.columns)
    sort_columns = [col for col in ["codigo", "genero", "edad_rango", "ocupacion", "perfil"] if col in cols_set]
    if sort_columns:
        filtrado = filtrado.sort_values(sort_columns).reset_index(drop=True)
    else:
        filtrado = filtrado.reset_index(drop=True)

    return filtrado


class PercentileVisualizationManager:
    def __init__(self) -> None:
        self.config = VISUAL_CONFIG
        self.cmap = plt.cm.get_cmap(self.config["colormap"])

    def create_chart(self, df: pd.DataFrame) -> plt.Figure | None:
        if df.empty:
            return None

        available_percentiles = [col for col in PERCENTILE_COLUMNS if col in df.columns]
        if len(available_percentiles) < 2:
            st.error("No se encontraron columnas de percentiles suficientes para la visualizacion")
            return None

        x_min = float(df[available_percentiles].min().min())
        x_max = float(df[available_percentiles].max().max())
        fig, ax = plt.subplots(figsize=self.config["figure_size"])
        ax.set_xlim(x_min - self.config["left_margin"], x_max + self.config["right_margin"])

        x_span = max(1.0, x_max - x_min)
        heights = self._calculate_bar_heights(df)

        for idx, (_, row) in enumerate(df.iterrows()):
            self._draw_percentile_segments(ax, row, idx, heights[idx], available_percentiles, x_span)
            self._add_inss_markers(ax, row, idx, heights[idx])
            self._add_labels(ax, row, idx, x_min, x_max)

        ax.invert_yaxis()
        self._add_diagnosis_shading(ax, df)
        self._customize_axes(ax)
        self._add_legend(ax)
        plt.tight_layout()
        return fig

    def _calculate_bar_heights(self, df: pd.DataFrame) -> np.ndarray:
        if "muestras" not in df.columns:
            default_height = (self.config["min_bar_height"] + self.config["max_bar_height"]) / 2
            return np.full(len(df), default_height)

        counts = pd.to_numeric(df["muestras"], errors="coerce").fillna(0.0)
        range_counts = counts.max() - counts.min()
        if range_counts <= 0:
            default_height = (self.config["min_bar_height"] + self.config["max_bar_height"]) / 2
            return np.full(len(df), default_height)

        scaled = self.config["min_bar_height"] + (
            (counts - counts.min()) / range_counts
        ) * (self.config["max_bar_height"] - self.config["min_bar_height"])
        return scaled.values

    def _draw_percentile_segments(
        self,
        ax: plt.Axes,
        row: pd.Series,
        idx: int,
        height: float,
        percentiles: List[str],
        x_span: float,
    ) -> None:
        values = [row[col] for col in percentiles if pd.notna(row[col])]
        if len(values) < 2:
            return

        has_variation = not all(v == values[0] for v in values)
        if not has_variation:
            ax.barh(
                idx,
                width=values[0] if values else 0,
                height=height,
                color=self.config["colors"]["light_gray"],
            )
            ax.text(
                values[0] + 1 if values else 0,
                idx,
                "sin variacion",
                va="center",
                fontsize=7,
                color=self.config["colors"]["dark_gray"],
            )
            return

        segments = len(values) - 1
        min_width = max(
            self.config.get("min_segment_width", 0.5),
            self.config.get("min_segment_ratio", 0.01) * x_span,
        )
        for i in range(segments):
            left = values[i]
            right = values[i + 1]
            if pd.isna(left) or pd.isna(right):
                continue

            width = right - left
            color = self.cmap(i / segments)

            if width <= 0:
                if i == segments - 1:
                    width = min_width
                    left = left if pd.notna(left) else right
                    color = self.config["colors"].get("max_overlap", color)
                else:
                    continue
            elif width < min_width:
                width = min_width

            if width <= 0:
                continue

            ax.barh(
                idx,
                width=width,
                left=left,
                height=height,
                color=color,
            )

    def _add_inss_markers(self, ax: plt.Axes, row: pd.Series, idx: int, height: float) -> None:
        dur_estandar = row.get("dur_estandar")
        if pd.notna(dur_estandar):
            ax.plot(
                [dur_estandar, dur_estandar],
                [idx - height / 2, idx + height / 2],
                color=self.config["colors"]["black"],
                linewidth=2,
            )

        dur_optima = row.get("dur_optima")
        if pd.notna(dur_optima):
            ax.plot(
                dur_optima,
                idx,
                "o",
                color=self.config["colors"]["blue"],
                markersize=7,
                markeredgecolor="#0d3b66",
                markeredgewidth=1,
            )

    def _add_labels(self, ax: plt.Axes, row: pd.Series, idx: int, x_min: float, x_max: float) -> None:
        perfil = row.get("perfil") or f"{row.get('codigo', '')}"
        ax.text(
            x_min - self.config["left_margin"] + 2,
            idx,
            str(perfil),
            va="center",
            ha="right",
            fontsize=8,
        )

        muestras = row.get("muestras")
        right_label = None
        if perfil is not None and pd.notna(muestras):
            right_label = f"{perfil} | n={int(muestras)}"
        elif perfil is not None:
            right_label = str(perfil)

        if right_label:
            ax.text(
                x_max + self.config["right_margin"] - 2,
                idx,
                right_label,
                va="center",
                ha="left",
                fontsize=8,
            )

    def _add_diagnosis_shading(self, ax: plt.Axes, df: pd.DataFrame) -> None:
        if "codigo" not in df.columns or df.empty:
            return

        codigos = df["codigo"].tolist()
        boundaries: List[float] = [0.0]
        last_codigo = codigos[0]
        for index, value in enumerate(codigos, start=1):
            if value != last_codigo:
                boundaries.append(index - 0.5)
                last_codigo = value
        boundaries.append(len(codigos))

        for i in range(1, len(boundaries)):
            if i % 2 == 0:
                ax.axhspan(boundaries[i - 1], boundaries[i], color="whitesmoke", alpha=0.35)

    def _customize_axes(self, ax: plt.Axes) -> None:
        ax.set_xlabel("Duracion (dias)")
        ax.set_yticks([])
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        ax.set_title("Comparativa INSS vs historial mutua")

    def _add_legend(self, ax: plt.Axes) -> None:
        legend_elements = [
            Patch(facecolor=self.cmap(0.0), label=LEGEND_TEXTS["min"]),
            Patch(facecolor=self.cmap(0.2), label=LEGEND_TEXTS["p20"]),
            Patch(facecolor=self.cmap(0.4), label=LEGEND_TEXTS["p40"]),
            Patch(facecolor=self.cmap(0.6), label=LEGEND_TEXTS["p60"]),
            Patch(facecolor=self.cmap(0.8), label=LEGEND_TEXTS["p80"]),
            Patch(facecolor=self.cmap(1.0), label=LEGEND_TEXTS["p99"]),
            Patch(facecolor=self.config["colors"]["light_gray"], label=LEGEND_TEXTS["constant"]),
            Line2D([0], [0], color=self.config["colors"]["black"], linewidth=2, label=LEGEND_TEXTS["standard"]),
            Line2D([0], [0], marker='o', color=self.config["colors"]["blue"], linestyle='None', markersize=6, label=LEGEND_TEXTS["optimal"]),
        ]
        ax.legend(handles=legend_elements, loc='lower center', bbox_to_anchor=(0.5, -0.05), ncol=3)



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

    default_codigos = stored_state.get("codigos", codigos_con_datos)
    default_codigos = [codigo for codigo in default_codigos if codigo in codigos_con_datos] or codigos_con_datos
    selected_codigos = st.multiselect(
        "Diagnosticos a visualizar",
        options=codigos_con_datos,
        default=default_codigos,
    )
    stored_state["codigos"] = selected_codigos

    genero_opciones = ["Todos"] + sorted(df_disponible["genero"].dropna().unique().tolist()) if "genero" in df_disponible.columns else ["Todos"]
    default_genero = stored_state.get("genero", "Todos")
    if default_genero not in genero_opciones:
        default_genero = "Todos"
    selected_genero = st.selectbox("Genero", genero_opciones, index=genero_opciones.index(default_genero))
    stored_state["genero"] = selected_genero

    edad_opciones = ["Todos"] + sorted(df_disponible["edad_rango"].dropna().unique().tolist()) if "edad_rango" in df_disponible.columns else ["Todos"]
    default_edad = stored_state.get("edad", "Todos")
    if default_edad not in edad_opciones:
        default_edad = "Todos"
    selected_edad = st.selectbox("Edad (rangos)", edad_opciones, index=edad_opciones.index(default_edad))
    stored_state["edad"] = selected_edad

    ocupacion_opciones = ["Todos"] + sorted(df_disponible["ocupacion"].dropna().unique().tolist()) if "ocupacion" in df_disponible.columns else ["Todos"]
    default_ocupacion = stored_state.get("ocupacion", "Todos")
    if default_ocupacion not in ocupacion_opciones:
        default_ocupacion = "Todos"
    selected_ocupacion = st.selectbox("Ocupacion", ocupacion_opciones, index=ocupacion_opciones.index(default_ocupacion))
    stored_state["ocupacion"] = selected_ocupacion

    if not selected_codigos:
        st.info("Selecciona al menos un diagnostico en el multiselect para mostrar la visualizacion.")
        return {"codigos_disponibles": codigos_con_datos, "resultado": pd.DataFrame()}

    df_filtrado = filtrar_datos_visualizacion(
        df_base,
        selected_codigos,
        genero=selected_genero,
        edad=selected_edad,
        ocupacion=selected_ocupacion,
    )

    if df_filtrado.empty:
        st.warning("No hay datos para los filtros actuales.")
        return {"codigos_disponibles": codigos_con_datos, "resultado": pd.DataFrame()}

    st.caption(
        "Filtros activos → Diagnosticos: {diag} | Genero: {genero} | Edad: {edad} | Ocupacion: {ocup}"
        .format(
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
        return {"codigos_disponibles": codigos_con_datos, "resultado": metricas_df}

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

    return {"codigos_disponibles": codigos_con_datos, "resultado": metricas_df}
