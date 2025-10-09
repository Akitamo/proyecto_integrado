# Proyecto Integrado: Seleccion y Visualizacion de Diagnosticos

## Situacion actual

- Piloto funcional multipagina desarrollado en Streamlit con dos fases: priorizacion y visualizacion.
- La app opera con los ficheros Excel alojados en `data/` (`Dx_consolidadov3.xlsx` para seleccion y `PERCENTILES Y RIESGOS FINAL.xlsx` para visualizacion). Se incluyen muestras anonimizadas para ejecutar el flujo end-to-end.
- El estado de la sesion se conserva en `st.session_state` para mantener la lista de diagnosticos priorizados y los filtros activos mientras dure la sesion.

## Caracteristicas principales

- Filtros iniciales por volumen de episodios, porcentaje de episodios >15 dias, tipo de diagnostico y exclusion de categorias directamente desde la barra lateral.
- Matriz de priorizacion configurable (grafico de burbujas con Plotly) con control de metricas para tamano y color, umbrales dinamicos y resaltes automaticos de diagnosticos criticos.
- Resumenes numericos y tablas con los diagnosticos priorizados, distribuciones por capitulo y listado de diagnosticos PRINCIPAL fuera del cuadrante para seguimiento manual.
- Visualizacion comparativa de percentiles y duraciones (Matplotlib) sobre los diagnosticos priorizados con filtros adicionales por genero, rango de edad y ocupacion.
- Exportacion a CSV tanto del detalle filtrado como del resumen agregado de percentiles desde la propia interfaz.

## Requisitos

- Python 3.10 o superior
- Dependencias de `requirements.txt`
- Datos base en formato Excel o CSV con la estructura descrita mas abajo

## Puesta en marcha

```bash
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
streamlit run 1_Priorizacion.py
```

La app se abre en el navegador en `http://localhost:8501/`.

## Uso

1. **Pagina 1 - Priorizacion de Diagnosticos**
   - Ajusta los filtros de la barra lateral (episodios minimos, % de episodios largos, tipo, etc.).
   - Revisa los indicadores rapidos y la matriz de priorizacion para identificar codigos relevantes.
   - Marca los diagnosticos que quieras priorizar y pulsa "Analizar Diagnosticos Priorizados" para guardar la seleccion en la sesion.
2. **Pagina 2 - Visualizacion de Percentiles y Duraciones**
   - Selecciona desde la barra lateral los diagnosticos priorizados y aplica filtros opcionales por genero, edad y ocupacion.
   - Pulsa "Aplicar Filtros y Visualizar" para generar la grafica de percentiles y la tabla agregada (p50, p75, p90, duraciones optima/estandar y gaps).
   - Descarga los CSV de resumen o detalle para documentar o compartir los resultados.

## Datos de entrada

- `data/Dx_consolidadov3.xlsx`: base del selector. Debe contener como minimo columnas equivalentes a `Diagnostico`, `Descripcion`, `Capitulo`, `Tipo`, `Total episodios`, `Total dias`, `Tod durac media`, `%TotEpis>15dias`, `%Totsobre total epis`. El script normaliza nombres y acepta variantes en minusculas o con espacios.
- `data/PERCENTILES Y RIESGOS FINAL.xlsx`: datos de visualizacion. Columnas esperadas: `codigo` (clave), percentiles (`P20`, `P40`, `P60`, `P80`, `P99`, `Min`, `Max`), referencias INSS (`dur_optima`, `dur_estandar`) y campos opcionales `genero`, `edad_rango`, `ocupacion`, `perfil`, `muestras`.
- `data/visualizacion_muestra.csv`: ejemplo ligero para pruebas rapidas del bloque de visualizacion.
- `data/Criterios interpretacion datos excel.xlsx`: documento de referencia con criterios de lectura de los datos.

Puedes sustituir estos ficheros por tus fuentes reales (Excel o CSV). Mantener la estructura permite que la carga sea automatica; en caso contrario ajusta los mapeos en `logic/seleccion.py` y `logic/visualizacion.py`.

## Personalizacion rapida

- Actualiza las rutas de datos en `1_Priorizacion.py` o `pages/2_Visualizacion.py` si necesitas apuntar a otra ubicacion o a nuevos ficheros.
- Extiende la logica de filtros, agregados o visualizaciones en `logic/seleccion.py` y `logic/visualizacion.py`; las funciones clave estan organizadas por bloques.
- Para persistir resultados mas alla de la sesion, conecta el estado guardado en `st.session_state` con tu sistema de almacenamiento (ej. API, base de datos o fichero compartido).

## Estructura del proyecto

```text
.
|-- 1_Priorizacion.py
|-- data/
|   |-- Dx_consolidadov3.xlsx
|   |-- PERCENTILES Y RIESGOS FINAL.xlsx
|   |-- visualizacion_muestra.csv
|   |-- Criterios interpretacion datos excel.xlsx
|-- logic/
|   |-- seleccion.py
|   |-- visualizacion.py
|-- pages/
|   `-- 2_Visualizacion.py
|-- requirements.txt
`-- README.md
```

## Proximos pasos sugeridos

- Conectar con fuentes oficiales para automatizar la actualizacion de datos.
- Anadir persistencia externa de seleccion de diagnosticos para compartir sesiones entre usuarios.
- Incorporar pruebas unitarias sobre transformaciones clave de `logic/` conforme se estabilicen las reglas de negocio.
