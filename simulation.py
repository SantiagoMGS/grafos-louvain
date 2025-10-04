from __future__ import annotations

from typing import Dict, List, Tuple

import networkx as nx
import numpy as np


def simular_evolucion(
    G: nx.Graph,
    pasos: int = 5,
    p_nueva_colab: float = 0.05,
    p_quitar_colab: float = 0.02,
) -> List[nx.Graph]:
    """Genera una serie temporal de grafos aplicando cambios aleatorios controlados."""
    historia: List[nx.Graph] = [G.copy()]
    rng = np.random.default_rng(42)

    for _ in range(pasos):
        H = historia[-1].copy()
        nodos = list(H.nodes)

        # Agregar colaboraciones nuevas
        for i in range(len(nodos)):
            for j in range(i + 1, len(nodos)):
                u, v = nodos[i], nodos[j]
                if H.has_edge(u, v):
                    continue
                if rng.random() < p_nueva_colab:
                    H.add_edge(u, v, peso=float(rng.normal(5, 1.5)), afinidad=0.0)

        # Quitar algunas colaboraciones
        for u, v in list(H.edges()):
            if rng.random() < p_quitar_colab:
                H.remove_edge(u, v)

        historia.append(H)

    return historia


def detectar_lideres(G: nx.Graph, top_k: int = 10) -> List[Tuple[str, float]]:
    """Identifica líderes por combinación de centralidades (degree + eigenvector)."""
    if G.number_of_nodes() == 0:
        return []
    deg = nx.degree_centrality(G)
    try:
        eig = nx.eigenvector_centrality_numpy(G, weight="peso")
    except Exception:
        eig = {n: 0.0 for n in G.nodes}

    scores = [(n, 0.6 * deg.get(n, 0.0) + 0.4 * eig.get(n, 0.0)) for n in G.nodes]
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[:top_k]


if __name__ == "__main__":
    from data import set_seed, generar_personas, generar_colaboraciones
    from graph_model import construir_grafo

    set_seed(42)
    personas = generar_personas()
    edges = generar_colaboraciones(personas)
    G = construir_grafo(personas, edges)

    hist = simular_evolucion(G, pasos=3)
    print([H.number_of_edges() for H in hist])
    print("Líderes:", detectar_lideres(hist[-1])[:5])
