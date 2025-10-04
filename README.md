# Red Social de Colaboración Académica (Grafos)

Aplicación interactiva en Python que modela una red social académica (estudiantes y profesores) con análisis de comunidades, recomendaciones interdisciplinarias, resiliencia, detección de brechas/riesgos y simulación temporal. Visualización y exploración mediante Streamlit.

### Inicio rápido (Windows)

1. Instala Python 3.10+ desde [python.org](https://www.python.org/downloads/).
2. Abre CMD y clona el repositorio:

```bat
git clone <URL_DEL_REPOSITORIO>
cd GRAFOS
```

3. Crea el entorno virtual:

```bat
py -m venv .venv
```

4. Activa el entorno virtual:

```bat
.\.venv\Scripts\activate.bat
```

5. Instala dependencias:

```bat
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

6. Ejecuta la aplicación:

```bat
streamlit run app.py
```

7. Abre el enlace local que muestra la consola (por ejemplo, `http://localhost:8501`).

## Requisitos

- Python 3.10+
- Ver dependencias en `requirements.txt`

## Instalación (macOS/Linux)

```bash
# Crear y activar entorno virtual (opcional pero recomendado)
python -m venv .venv
source .venv/bin/activate

# Instalar dependencias
pip install --upgrade pip
pip install -r requirements.txt
```

## Ejecución (App)

```bash
streamlit run app.py
```

## Uso de la aplicación

- Ajusta los parámetros en la barra lateral:
  - Semilla, número de estudiantes/profesores y densidad controlan los datos sintéticos.
  - En Simulación: define pasos, probabilidad de agregar y de quitar colaboraciones.
- Explora las vistas principales:
  - Nodos/Aristas: tablas con la red generada.
  - Comunidades y métricas: detección Louvain y centralidades top por eigenvector.
  - Visualización: gráfico rápido (Matplotlib) y HTML interactivo (PyVis) que se guarda como archivo.
  - Recomendaciones: sugerencias locales e inter-comunidad para el nodo seleccionado.
  - Resiliencia y riesgos: nodos críticos por intermediación, brechas entre carreras y riesgos potenciales.
  - Simulación temporal y líderes: evolución de aristas y top de líderes.

Notas rápidas:

- Para salir del entorno: `deactivate`.

## Estructura (prevista)

- `data.py`: Generación de datos académicos ficticios.
- `graph_model.py`: Construcción del grafo y gestión de atributos.
- `community_analysis.py`: Detección de comunidades (Louvain) y métricas.
- `recommendation.py`: Recomendaciones interdisciplinarias y por complementariedad.
- `resilience.py`: Resiliencia de la red, brechas de conocimiento y riesgos.
- `simulation.py`: Simulación temporal y detección de líderes.
- `visualization.py`: Visualización de comunidades y la red.
- `app.py`: Interfaz Streamlit que integra todo.

## Notas

- Los datos son ficticios pero verosímiles para un contexto institucional (p. ej., ITM).
- El grafo es no dirigido; las aristas representan colaboraciones (peso = intensidad/frecuencia).
- Las comunidades se visualizan por coloreación.
- La simulación agrega/remueve colaboraciones y sugiere nuevas conexiones.
