# Proyecto Integrado: Selección y Visualización de Diagnósticos

Aplicación web para la priorización automática de diagnósticos médicos y visualización de percentiles de duración, desarrollada con Streamlit.

## Descripción

Sistema multipágina que permite analizar y priorizar diagnósticos médicos basándose en:
- Volumen de episodios
- Duración media de los procesos
- Distribución temporal (episodios >15 días)
- Comparativa con duraciones estándar y óptimas del INSS

## Características principales

### Página 1: Selección y Priorización
- **Priorización automática**: Los diagnósticos en el cuadrante superior derecho de la matriz se priorizan automáticamente
- **Filtros dinámicos**:
  - Episodios mínimos para gestión activa
  - Porcentaje de episodios que terminan antes de 15 días
  - Exclusión de tipo EXCLUIDO_2000
- **Matriz interactiva**: Gráfico de dispersión con transformación logit y umbrales configurables
- **Métricas en tiempo real**: Resumen de diagnósticos, episodios y días IT priorizados
- **Visualizaciones por capítulo**: Distribución de diagnósticos, episodios y días IT

### Página 2: Visualización de Percentiles
- **Sistema de selección avanzado**:
  - Checkboxes individuales con indicadores visuales (✅ con datos / ⚠️ sin datos)
  - Campo de búsqueda para filtrar códigos
  - Botones "Seleccionar todos" / "Deseleccionar ninguno"
  - Toggle para mostrar solo diagnósticos con datos disponibles
- **Filtros adicionales**: Género, edad (rangos), ocupación
- **Gráfico de percentiles personalizado**: Comparativa visual entre percentiles históricos y duraciones INSS
- **Tabla agregada**: Medias ponderadas de p50, p75, p90 con gaps calculados
- **Exportación**: Descarga CSV de resumen y detalle filtrado

## Requisitos

- Python 3.10 o superior
- Dependencias listadas en `requirements.txt`:
  - streamlit >= 1.29.0
  - pandas >= 2.1.0
  - numpy >= 1.24.0
  - plotly >= 5.18.0
  - matplotlib >= 3.7.0
  - openpyxl >= 3.1.2

## Instalación y puesta en marcha

```bash
# Crear entorno virtual
python -m venv .venv

# Activar entorno virtual
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Windows CMD:
.venv\Scripts\activate.bat

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar aplicación
streamlit run app.py
```

La aplicación se abrirá automáticamente en `http://localhost:8501/`

## Estructura del proyecto

```text
.
├── app.py                          # Página principal: Selección y Priorización
├── pages/
│   └── 2_Visualizacion.py         # Página 2: Visualización de Percentiles
├── logic/
│   ├── seleccion.py               # Lógica de priorización y matriz
│   └── visualizacion.py           # Lógica de percentiles y gráficos
├── data/
│   ├── Dx_consolidadov3.xlsx      # Datos de diagnósticos y episodios
│   └── PERCENTILES Y RIESGOS FINAL.xlsx  # Datos de percentiles y duraciones INSS
├── requirements.txt               # Dependencias Python
└── README.md                      # Documentación
```

## Flujo de trabajo

1. **Priorización**:
   - Ajusta los parámetros de filtrado en el panel lateral
   - Modifica los umbrales de la matriz (duración media, % días IT)
   - Los diagnósticos del cuadrante superior derecho se priorizan automáticamente
   - Revisa la tabla y distribución por capítulos

2. **Visualización**:
   - Navega a la página "Visualizacion" desde el menú lateral
   - Selecciona los diagnósticos priorizados que deseas analizar (con sistema de checkboxes)
   - Aplica filtros adicionales (género, edad, ocupación)
   - Pulsa "Aplicar Filtros y Visualizar"
   - Analiza el gráfico de percentiles y la tabla agregada
   - Exporta los resultados en formato CSV

## Datos de entrada

### Dx_consolidadov3.xlsx
Fichero base para la priorización con las siguientes columnas:
- `Diagnostico`: Código del diagnóstico
- `Descripcion`: Descripción textual
- `Capitulo`: Capítulo CIE
- `Tipo`: Tipo de diagnóstico (PRINCIPAL, etc.)
- `Total episodios`: Número total de episodios
- `Total dias`: Días totales de IT
- `Dias IT >15 dias`: Días en episodios superiores a 15 días
- `Tod durac media`: Duración media del episodio
- `%TotEpis>15dias`: Porcentaje de episodios > 15 días
- Otras columnas de métricas

### PERCENTILES Y RIESGOS FINAL.xlsx
Fichero para visualización de percentiles con columnas:
- `CIE9 3dig` / `codigo`: Código del diagnóstico
- `Cod genero` / `genero`: Género (H/M/Todos)
- `Gr edad 10` / `edad_rango`: Rangos de edad
- `Gr ocupac` / `ocupacion`: Grupo de ocupación
- `P20`, `P40`, `P60`, `P80`, `P99`: Percentiles de duración
- `Min`, `Max`: Valores mínimo y máximo
- `DurEstd INSS1`: Duración estándar INSS
- `DurOpt INSS1`: Duración óptima INSS
- `N`: Número de muestras

## Personalización

### Rutas de datos
Modifica las rutas en `app.py` (línea 10) o `pages/2_Visualizacion.py` (línea 17):
```python
DATA_DIR = BASE_DIR / "data"
DATA_PATH = BASE_DIR / "data" / "PERCENTILES Y RIESGOS FINAL.xlsx"
```

### Mapeo de columnas
Ajusta los diccionarios de mapeo en:
- `logic/seleccion.py` (línea 28-43): `RENAME_MAP`
- `logic/visualizacion.py` (línea 15-37): `VISUALIZACION_RENAME_MAP`

### Métricas y visualizaciones
Extiende o modifica las funciones en `logic/seleccion.py` y `logic/visualizacion.py`:
- `calcular_metricas()`: Cálculo de métricas agregadas
- `estimar_pct_esperado()`: Estimación de percentiles esperados
- `PercentileVisualizationManager`: Gestor de gráficos de percentiles

## Estado de la aplicación

Los diagnósticos priorizados se almacenan automáticamente en:
```python
st.session_state["diagnosticos_priorizados"]
```

Este estado se mantiene entre páginas durante la sesión. Para persistencia entre sesiones, conecta con una base de datos o almacenamiento externo.

## Características técnicas

- **Caché de datos**: Uso de `@st.cache_data` para optimizar carga de Excel
- **Procesamiento vectorizado**: Operaciones eficientes con pandas/numpy
- **Normalización robusta**: Manejo de variaciones en nombres de columnas
- **Transformación logit**: Visualización de proporciones en escala logarítmica
- **Medias ponderadas**: Agregaciones por número de muestras
- **Manejo de valores faltantes**: Validaciones y valores por defecto

## Licencia

Este proyecto es parte de un proyecto integrado académico/profesional.
