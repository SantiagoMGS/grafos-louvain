from __future__ import annotations

from typing import List, Dict, Tuple

import networkx as nx

from data import Person


def construir_grafo(
    personas: List[Person],
    edges: List[Tuple[str, str, Dict[str, float]]],
) -> nx.Graph:
    G = nx.Graph()

    # Añadir nodos con atributos
    for p in personas:
        G.add_node(
            p.id,
            nombre=p.nombre,
            rol=p.rol,
            carrera=p.carrera,
            intereses=p.intereses,
        )

    # Añadir aristas con atributos
    for u, v, attrs in edges:
        G.add_edge(u, v, **attrs)

    return G


def centralidades_principales(G: nx.Graph) -> Dict[str, Dict[str, float]]:
    """Calcula centralidades clave y las devuelve por nodo."""
    if G.number_of_nodes() == 0:
        return {}

    # Evitar costos altos en grafos muy grandes
    between = nx.betweenness_centrality(G, weight="peso", normalized=True)
    degree = nx.degree_centrality(G)
    try:
        eigen = nx.eigenvector_centrality_numpy(G, weight="peso")
    except Exception:
        eigen = {n: 0.0 for n in G.nodes}

    result: Dict[str, Dict[str, float]] = {}
    for n in G.nodes:
        result[n] = {
            "degree": float(degree.get(n, 0.0)),
            "betweenness": float(between.get(n, 0.0)),
            "eigenvector": float(eigen.get(n, 0.0)),
        }
    return result


if __name__ == "__main__":
    import pandas as pd
    from data import set_seed, generar_personas, generar_colaboraciones, a_dataframes

    set_seed(42)
    personas = generar_personas()
    edges = generar_colaboraciones(personas)
    G = construir_grafo(personas, edges)

    cent = centralidades_principales(G)
    df = pd.DataFrame.from_dict(cent, orient="index")
    print(df.head())
