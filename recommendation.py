from __future__ import annotations

from typing import Dict, List, Tuple

import networkx as nx


def similitud_jaccard_intereses(G: nx.Graph, u: str, v: str) -> float:
    iu = set(G.nodes[u].get("intereses", []))
    iv = set(G.nodes[v].get("intereses", []))
    if not iu and not iv:
        return 0.0
    inter = len(iu & iv)
    union = len(iu | iv)
    return inter / union if union else 0.0


def recomendar_colaboraciones(
    G: nx.Graph,
    nodo: str,
    k: int = 5,
    penalizar_misma_carrera: float = 0.15,
) -> List[Tuple[str, float]]:
    """Recomienda nodos no conectados basados en una mezcla de similitud y diversidad.

    Score = 0.6*sim_intereses + 0.3*common_neighbors + 0.1*diversidad_carrera
    Donde diversidad_carrera premia conexiones de distinta carrera.
    """
    if nodo not in G:
        return []

    vecinos = set(G.neighbors(nodo)) | {nodo}
    candidatos = [n for n in G.nodes if n not in vecinos]

    def score(target: str) -> float:
        s_sim = similitud_jaccard_intereses(G, nodo, target)
        s_cn = 0.0
        try:
            s_cn = len(list(nx.common_neighbors(G, nodo, target)))
        except nx.NetworkXError:
            s_cn = 0.0
        # diversidad: +1 si carrera distinta, -penalización si misma carrera
        c_origen = G.nodes[nodo].get("carrera")
        c_target = G.nodes[target].get("carrera")
        diversidad = 1.0 if c_origen != c_target else -penalizar_misma_carrera
        return 0.6 * s_sim + 0.3 * s_cn + 0.1 * diversidad

    scored = [(c, score(c)) for c in candidatos]
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:k]


def recomendar_interdisciplinario_por_comunidades(
    G: nx.Graph,
    comunidades: Dict[str, int],
    nodo: str,
    k: int = 5,
) -> List[Tuple[str, float]]:
    """Recomienda nodos fuera de la comunidad del nodo usando score de similitud.
    """
    if nodo not in G or not comunidades:
        return []
    com_nodo = comunidades.get(nodo)
    candidatos = [n for n, c in comunidades.items() if c != com_nodo and n != nodo]

    def score(target: str) -> float:
        s_sim = similitud_jaccard_intereses(G, nodo, target)
        return s_sim

    scored = [(c, score(c)) for c in candidatos if not G.has_edge(nodo, c)]
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:k]


if __name__ == "__main__":
    from data import set_seed, generar_personas, generar_colaboraciones
    from graph_model import construir_grafo
    from community_analysis import detectar_comunidades_louvain

    set_seed(42)
    personas = generar_personas()
    edges = generar_colaboraciones(personas)
    G = construir_grafo(personas, edges)

    n0 = list(G.nodes)[0]
    recs = recomendar_colaboraciones(G, n0)
    print("Recs locales:", recs)

    part = detectar_comunidades_louvain(G)
    recs2 = recomendar_interdisciplinario_por_comunidades(G, part, n0)
    print("Recs inter-comunidad:", recs2)
