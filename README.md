# Seleccion y Visualizacion de Diagnosticos (Piloto)

Piloto minimo que integra la seleccion original de diagnosticos con una visualizacion enfocada en percentiles y duraciones.

## Requisitos

- Python 3.10 o superior
- Dependencias de `requirements.txt`

## Instalacion

```bash
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

## Ejecucion

```bash
streamlit run app.py
```

La aplicacion abre una unica pagina con dos bloques:

1. **Seleccion y Priorizacion de Diagnosticos**  
   Conserva filtros, graficos y tablas del repositorio original. Marca los diagnosticos deseados mediante los checkboxes y confirma para almacenarlos en `st.session_state["diagnosticos_priorizados"]`.

2. **Visualizacion de percentiles y duraciones**  
   Solo se activa con diagnosticos priorizados. Permite elegir subconjuntos, aplicar filtros (genero, edad, ocupacion), actualizar los calculos y exportar el resultado a CSV.

## Datos de ejemplo

Los archivos de `data/` contienen muestras minimas para arrancar el piloto:

- `diagnosticos_muestra.csv`: replicado del selector.
- `visualizacion_muestra.csv`: datos agregados con percentiles, duraciones optima/estandar y un recuento de muestras.

Sustituye estos ficheros por tus fuentes reales (CSV o Excel) manteniendo las columnas esperadas.

## Personalizacion rapida

- Ajusta rutas de datos en `app.py` si necesitas otra ubicacion.
- Extiende `logic/visualizacion.py` con calculos adicionales reutilizando `get_visualizacion_metrics`.
- Si introduces nuevos filtros, almacena el estado en `st.session_state["filtros_visualizacion"]` para preservar la UX.

