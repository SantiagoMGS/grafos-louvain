# Red Social de Colaboración Académica (Grafos)

Aplicación interactiva en Python que modela una red social académica (estudiantes y profesores) con análisis de comunidades, recomendaciones interdisciplinarias, resiliencia, detección de brechas/riesgos y simulación temporal. Visualización y exploración mediante Streamlit.

## Requisitos

- Python 3.10+
- Ver dependencias en `requirements.txt`

## Instalación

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
