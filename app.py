from __future__ import annotations

import streamlit as st
import networkx as nx
import pandas as pd

from data import set_seed, generar_personas, generar_colaboraciones, a_dataframes
from graph_model import construir_grafo, centralidades_principales
from community_analysis import detectar_comunidades_louvain, resumen_comunidades
from recommendation import recomendar_colaboraciones, recomendar_interdisciplinario_por_comunidades
from resilience import vulnerabilidad_por_centralidad, impacto_remocion_nodo, brechas_de_conocimiento, riesgos_poblacionales
from simulation import simular_evolucion, detectar_lideres
from visualization import draw_communities_matplotlib, to_pyvis_html


st.set_page_config(page_title="Red Académica - Grafos", layout="wide")

st.title("Red Social de Colaboración Académica")

with st.sidebar:
    st.header("Parámetros de datos")
    seed = st.number_input("Semilla aleatoria", min_value=0, value=42, step=1)
    n_est = st.slider("Número de estudiantes", 20, 200, 60, step=5)
    n_prof = st.slider("Número de profesores", 5, 80, 20, step=5)
    densidad = st.slider("Densidad base de colaboraciones", 0.01, 0.3, 0.08, step=0.01)
    st.markdown("---")
    st.header("Simulación")
    pasos = st.slider("Pasos de simulación", 1, 10, 3)
    p_add = st.slider("P agregar colaboración", 0.0, 0.2, 0.05, step=0.01)
    p_remove = st.slider("P quitar colaboración", 0.0, 0.1, 0.02, step=0.01)

set_seed(int(seed))
personas = generar_personas(n_estudiantes=int(n_est), n_profesores=int(n_prof))
edges = generar_colaboraciones(personas, densidad=float(densidad))
G = construir_grafo(personas, edges)

nodos_df, aristas_df = a_dataframes(personas, edges)

col1, col2 = st.columns([1, 1])
with col1:
    st.subheader("Nodos")
    st.dataframe(nodos_df, use_container_width=True)
with col2:
    st.subheader("Aristas")
    st.dataframe(aristas_df.head(200), use_container_width=True)

st.markdown("---")

st.subheader("Comunidades y Métricas")
part = detectar_comunidades_louvain(G)
resumen = resumen_comunidades(G, part)
resumen_df = pd.DataFrame(resumen)

col3, col4 = st.columns([1, 1])
with col3:
    st.dataframe(resumen_df, use_container_width=True)
with col4:
    st.write("Centralidades (top 15 por eigenvector)")
    cent = centralidades_principales(G)
    cent_df = pd.DataFrame.from_dict(cent, orient="index").sort_values("eigenvector", ascending=False).head(15)
    st.dataframe(cent_df, use_container_width=True)

st.markdown("---")

st.subheader("Visualización de la Red")
vis_col1, vis_col2 = st.columns([1, 1])
with vis_col1:
    st.write("Gráfico rápido (matplotlib)")
    fig = draw_communities_matplotlib(G, part)
    st.pyplot(fig)
with vis_col2:
    st.write("Visual interactiva (PyVis)")
    html_path = to_pyvis_html(G, part)
    if html_path:
        st.markdown(f"Archivo generado: `{html_path}`. Ábrelo en el explorador.")
    else:
        st.info("Instala pyvis para usar la visualización interactiva")

st.markdown("---")

st.subheader("Recomendaciones")
lista_nodos = [f"{n} - {G.nodes[n].get('nombre')}" for n in G.nodes]
sel = st.selectbox("Selecciona un nodo", lista_nodos)
node_id = sel.split(" - ")[0]

recs_locales = recomendar_colaboraciones(G, node_id, k=8)
recs_inter = recomendar_interdisciplinario_por_comunidades(G, part, node_id, k=8)

c1, c2 = st.columns([1, 1])
with c1:
    st.write("Sugerencias locales (mezcla similitud y vecinos comunes)")
    st.table(pd.DataFrame(recs_locales, columns=["nodo", "score"]))
with c2:
    st.write("Sugerencias inter-comunidad (enfasis en similitud de intereses)")
    st.table(pd.DataFrame(recs_inter, columns=["nodo", "score"]))

st.markdown("---")

st.subheader("Resiliencia y Riesgos")

vuln = vulnerabilidad_por_centralidad(G)[:10]
col_v1, col_v2 = st.columns([1, 1])
with col_v1:
    st.write("Nodos con mayor intermediación (vulnerabilidad por dependencia)")
    st.table(pd.DataFrame(vuln, columns=["nodo", "betweenness"]))
with col_v2:
    st.write("Brechas de conocimiento entre carreras (menos conexiones)")
    st.table(pd.DataFrame(brechas_de_conocimiento(G), columns=["carrera", "conexiones_otras"]))

st.write("Riesgos potenciales")
for r in riesgos_poblacionales(G)[:10]:
    st.write("- ", r)

st.markdown("---")

st.subheader("Simulación temporal y Líderes")
hist = simular_evolucion(G, pasos=int(pasos), p_nueva_colab=float(p_add), p_quitar_colab=float(p_remove))
Gf = hist[-1]
edges_evol = [H.number_of_edges() for H in hist]
st.write("Evolución de aristas:", edges_evol)

leaders = detectar_lideres(Gf, top_k=10)
st.table(pd.DataFrame(leaders, columns=["nodo", "score"]))
