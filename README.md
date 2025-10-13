# Proyecto Integrado: Seleccion y Visualizacion de Diagnosticos

Aplicacion web multipagina desarrollada con Streamlit para priorizar diagnosticos medicos y analizar percentiles de duracion frente a referencias del INSS.

## Estado actual (octubre 2025)

- Flujo completo operativo: la pagina 1 prioriza diagnosticos y la pagina 2 muestra percentiles y descargas.
- Filtro de genero actualizado; ahora admite valores individuales o colecciones sin provocar errores de comparacion.
- La franja final entre P99 y Max se renderiza siempre con una anchura minima para resaltar el tramo rojo aunque ambos valores coincidan.
- Tabla detallada de percentiles (por codigo, genero, edad, ocupacion y perfil) disponible en un expander para evitar ruido visual y permitir exportacion directa.
- Ficheros de ejemplo en `data/` para probar el recorrido de principio a fin.
- Cache con `st.cache_data` para acelerar la carga de los Excel.
- Aun no hay tests automatizados; se recomienda revisar manualmente la interfaz tras cambios de logica.

## Pagina 1 · Seleccion y Priorizacion

- Matriz interactiva (dispersion logit) para detectar diagnosticos prioritarios.
- Filtros laterales sobre volumen minimo, porcentaje <15 dias y tipos excluidos.
- Resumen dinamico con episodios, dias IT y diagnosticos priorizados.
- Graficos auxiliares por capitulo para apoyar la toma de decisiones.

## Pagina 2 · Visualizacion de Percentiles

- Selector avanzado con checkboxes, busqueda, indicadores de datos y acciones masivas.
- Filtros adicionales por genero, edad (rangos) y ocupacion.
- Grafico comparativo de percentiles historicos frente a duraciones INSS estandar y optima.
- Tabla agregada con medias ponderadas (p50, p75, p90) y brechas respecto a INSS.
- Exportacion a CSV tanto del resumen como del detalle filtrado.

## Requisitos

- Python 3.10 o superior.
- Dependencias listadas en `requirements.txt`: streamlit, pandas, numpy, matplotlib, plotly, openpyxl.

## Puesta en marcha

```bash
python -m venv .venv
.venv\Scripts\activate            # PowerShell (usa el equivalente en tu SO)
pip install -r requirements.txt
streamlit run app.py
```

La aplicacion estara disponible en `http://localhost:8501/`.

## Estructura principal

```text
app.py                     # Pagina 1 · seleccion y priorizacion
pages/2_Visualizacion.py   # Pagina 2 · percentiles y descargas
logic/seleccion.py         # Logica de priorizacion
logic/visualizacion.py     # Logica de filtros y grafico de percentiles
data/                      # Ficheros Excel de entrada
```

## Datos de entrada

- `Dx_consolidadov3.xlsx`: episodios, dias IT, porcentajes >15 dias, etc.
- `PERCENTILES Y RIESGOS FINAL.xlsx`: percentiles de duracion por codigo, genero, edad y ocupacion junto con referencias INSS.

Las rutas por defecto apuntan a `data/`; modifica `app.py` y `pages/2_Visualizacion.py` si necesitas cargar otras fuentes.

## Personalizacion rapida

- Ajusta los diccionarios de mapeo de columnas en `logic/seleccion.py` y `logic/visualizacion.py` si cambia la nomenclatura del Excel.
- Amplia `calcular_metricas` o `PercentileVisualizationManager` para agregar nuevas KPI o estilos de grafico.
- Conecta `st.session_state` con almacenamiento externo si quieres persistir resultados entre sesiones.

## Licencia

Proyecto academico/profesional interno; adapta la licencia antes de redistribuirlo.
