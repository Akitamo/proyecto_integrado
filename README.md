# Proyecto Integrado: Seleccion y Visualizacion de Diagnosticos

## Situacion actual

- Aplicacion multipagina en Streamlit dividida en dos fases: priorizacion y visualizacion.
- La priorizacion opera sobre `data/Dx_consolidadov3.xlsx` (o un equivalente con la misma estructura) y la visualizacion sobre `data/PERCENTILES Y RIESGOS FINAL.xlsx`.
- Los diagnosticos que cumplen filtros y umbrales se guardan automaticamente en `st.session_state["diagnosticos_priorizados"]` para la segunda pagina.

## Caracteristicas principales

- Filtros laterales por episodios, porcentaje de episodios >15 dias y tipo de diagnostico en la pagina de priorizacion.
- Matriz de priorizacion con resumen numerico; sin seleccion manual: el cuadrante priorizado define la salida.
- Pagina de visualizacion con filtros adicionales (diagnosticos priorizados, genero, edad, ocupacion) y grafica + tabla de percentiles con descarga CSV.

## Requisitos

- Python 3.10 o superior
- Dependencias listadas en `requirements.txt`
- Ficheros de datos en `data/` siguiendo la estructura esperada

## Puesta en marcha

```bash
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
streamlit run app.py
```

La app se abre en `http://localhost:8501/`.

## Flujo de uso

1. **Priorizacion**: Ajusta los filtros; los diagnosticos del cuadrante se priorizan automaticamente.
2. **Visualizacion**: Selecciona (opcionalmente) diagnosticos priorizados y filtros extra; pulsa "Aplicar Filtros y Visualizar" para ver percentiles y exportar CSV.

## Datos de entrada

- `data/Dx_consolidadov3.xlsx`: base para la priorizacion (diagnostico, descripcion, capitulo, tipo, episodios, dias, etc.).
- `data/PERCENTILES Y RIESGOS FINAL.xlsx`: percentiles, duraciones de referencia y campos opcionales para filtros.
- Puedes sustituirlos por ficheros propios respetando nombres de columnas o ajustando los mapeos en `logic/seleccion.py` y `logic/visualizacion.py`.

## Personalizacion rapida

- Cambia rutas en `app.py` o `pages/2_Visualizacion.py` si tus datos residen en otra ubicacion.
- Extiende metricas/visualizaciones en `logic/`.
- Conecta `st.session_state["diagnosticos_priorizados"]` a tu almacenamiento si necesitas persistencia compartida.

## Estructura

```text
.
|-- app.py
|-- data/
|   |-- Dx_consolidadov3.xlsx
|   |-- PERCENTILES Y RIESGOS FINAL.xlsx
|-- logic/
|   |-- seleccion.py
|   |-- visualizacion.py
|-- pages/
|   `-- 2_Visualizacion.py
|-- requirements.txt
`-- README.md
```
