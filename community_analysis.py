from __future__ import annotations

from typing import Dict, List

import networkx as nx
from community import community_louvain  # python-louvain


def detectar_comunidades_louvain(G: nx.Graph, peso: str | None = "peso") -> Dict[str, int]:
    if G.number_of_nodes() == 0:
        return {}
    # python-louvain espera un grafo sin atributos de lista no serializables
    # Interests es lista; no afecta el cálculo, así que no pasa nada.
    part = community_louvain.best_partition(G, weight=peso)
    # part: dict node->community
    return {str(n): int(c) for n, c in part.items()}


def resumen_comunidades(G: nx.Graph, comunidades: Dict[str, int]) -> List[Dict[str, object]]:
    """Devuelve resumen de tamaño y atributos agregados por comunidad.

    Nota: convierte listas/tuplas en cadenas para compatibilidad con Streamlit/Arrow.
    """
    if not comunidades:
        return []

    # Agrupar nodos por comunidad
    com_to_nodes: Dict[int, List[str]] = {}
    for n, c in comunidades.items():
        com_to_nodes.setdefault(c, []).append(n)

    resumen: List[Dict[str, object]] = []
    for c, nodes in sorted(com_to_nodes.items(), key=lambda x: x[0]):
        sub = G.subgraph(nodes)
        # promedio de peso/aristas por nodo
        edge_weights = [d.get("peso", 1.0) for _, _, d in sub.edges(data=True)]
        avg_weight = float(sum(edge_weights) / len(edge_weights)) if edge_weights else 0.0
        carreras = [G.nodes[n].get("carrera") for n in nodes]
        roles = [G.nodes[n].get("rol") for n in nodes]
        top_counts = _top_k(carreras, k=3)
        top_as_str = ", ".join([f"{name}({count})" for name, count in top_counts])
        resumen.append(
            {
                "comunidad": c,
                "tamano": len(nodes),
                "prom_peso": avg_weight,
                "frac_profesores": roles.count("profesor") / len(nodes) if nodes else 0.0,
                "top_carreras": top_as_str,
            }
        )
    return resumen


def _top_k(items: List[str], k: int = 3) -> List[tuple[str, int]]:
    from collections import Counter

    c = Counter(items)
    return c.most_common(k)


if __name__ == "__main__":
    from data import set_seed, generar_personas, generar_colaboraciones
    from graph_model import construir_grafo

    set_seed(42)
    personas = generar_personas()
    edges = generar_colaboraciones(personas)
    G = construir_grafo(personas, edges)

    part = detectar_comunidades_louvain(G)
    res = resumen_comunidades(G, part)
    print("Num comunidades:", len(set(part.values())))
    print(res[:3])
