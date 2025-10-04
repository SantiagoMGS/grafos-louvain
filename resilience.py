from __future__ import annotations

from typing import Dict, List, Tuple

import networkx as nx


def vulnerabilidad_por_centralidad(G: nx.Graph) -> List[Tuple[str, float]]:
    """Riesgo por dependencia de nodos puente (betweenness)."""
    if G.number_of_nodes() == 0:
        return []
    between = nx.betweenness_centrality(G, weight="peso", normalized=True)
    scored = sorted(between.items(), key=lambda x: x[1], reverse=True)
    return scored


def impacto_remocion_nodo(G: nx.Graph, nodo: str) -> Dict[str, float]:
    """Evalúa el impacto de quitar un nodo: tamaño mayor componente y diámetro aprox."""
    if nodo not in G:
        return {"n_componentes": float(nx.number_connected_components(G))}

    G2 = G.copy()
    G2.remove_node(nodo)

    componentes = list(nx.connected_components(G2))
    n_comp = len(componentes)
    largest = max((len(c) for c in componentes), default=0)

    # diámetro aproximado usando excentricidad en el componente más grande
    diam = 0.0
    if componentes:
        cmax_nodes = max(componentes, key=len)
        sub = G2.subgraph(cmax_nodes)
        try:
            diam = float(nx.diameter(sub))
        except Exception:
            diam = 0.0

    return {"n_componentes": float(n_comp), "tamano_max_comp": float(largest), "diametro_aprox": diam}


def brechas_de_conocimiento(G: nx.Graph) -> List[Tuple[str, int]]:
    """Detecta carreras poco conectadas con otras (posibles brechas)."""
    if G.number_of_nodes() == 0:
        return []

    # matriz carrera-carrera por número de aristas entre carreras
    from collections import defaultdict

    cross: Dict[Tuple[str, str], int] = defaultdict(int)
    carreras = set(nx.get_node_attributes(G, "carrera").values())
    for u, v in G.edges:
        cu = G.nodes[u].get("carrera")
        cv = G.nodes[v].get("carrera")
        if cu and cv:
            key = tuple(sorted([cu, cv]))
            cross[key] += 1

    # sumar por carrera su conectividad con otras distintas
    conectividad: Dict[str, int] = {c: 0 for c in carreras}
    for (c1, c2), w in cross.items():
        if c1 == c2:
            continue
        conectividad[c1] += w
        conectividad[c2] += w

    # ordenar ascendente => potencial brecha
    return sorted(conectividad.items(), key=lambda x: x[1])


def riesgos_poblacionales(G: nx.Graph) -> List[str]:
    """Heurísticas simples de riesgo (profesores con edad ficticia alta, estudiantes con baja conexión)."""
    riesgos: List[str] = []

    # No tenemos edad real; usemos centralidad como proxy: profesores con baja conexión podrían retirarse invisibles
    degree = nx.degree_centrality(G)
    for n, data in G.nodes(data=True):
        rol = data.get("rol")
        if rol == "profesor" and degree.get(n, 0.0) < 0.02:
            riesgos.append(f"Profesor {data.get('nombre')} con baja integración (riesgo de desvinculación)")
        if rol == "estudiante" and degree.get(n, 0.0) < 0.01:
            riesgos.append(f"Estudiante {data.get('nombre')} con baja integración (riesgo de deserción)")

    return riesgos


if __name__ == "__main__":
    from data import set_seed, generar_personas, generar_colaboraciones
    from graph_model import construir_grafo

    set_seed(42)
    personas = generar_personas()
    edges = generar_colaboraciones(personas)
    G = construir_grafo(personas, edges)

    print("Top vulnerables:", vulnerabilidad_por_centralidad(G)[:5])
    n0 = list(G.nodes)[0]
    print("Impacto remoción:", impacto_remocion_nodo(G, n0))
    print("Brechas:", brechas_de_conocimiento(G)[:5])
    print("Riesgos:", riesgos_poblacionales(G)[:5])
