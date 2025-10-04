from __future__ import annotations

from typing import Dict, Optional

import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.colors import ListedColormap

try:
    from pyvis.network import Network
except Exception:  # pragma: no cover
    Network = None  # type: ignore


_PALETTE = [
    "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd",
    "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf",
]


def draw_communities_matplotlib(
    G: nx.Graph,
    comunidades: Optional[Dict[str, int]] = None,
    figsize=(10, 8),
    title: str = "Red Académica",
):
    pos = nx.spring_layout(G, seed=42, weight="peso")

    if comunidades is None:
        comunidades = {n: 0 for n in G.nodes}

    com_values = [comunidades.get(n, 0) for n in G.nodes]
    cmap = ListedColormap(_PALETTE)

    sizes = [300 if G.nodes[n].get("rol") == "profesor" else 120 for n in G.nodes]

    fig, ax = plt.subplots(figsize=figsize)
    nx.draw_networkx_edges(G, pos, alpha=0.25, ax=ax)
    nx.draw_networkx_nodes(G, pos, node_color=com_values, cmap=cmap, node_size=sizes, ax=ax)
    nx.draw_networkx_labels(G, pos, labels={n: G.nodes[n].get("nombre", n) for n in G.nodes}, font_size=7, ax=ax)
    ax.set_title(title)
    ax.set_axis_off()
    fig.tight_layout()
    return fig


def to_pyvis_html(
    G: nx.Graph,
    comunidades: Optional[Dict[str, int]] = None,
    outfile: str = "red_academica.html",
    height: str = "750px",
    width: str = "100%",
) -> Optional[str]:
    if Network is None:
        return None

    net = Network(height=height, width=width, notebook=False, directed=False, cdn_resources="in_line")
    net.barnes_hut()

    comunidades = comunidades or {n: 0 for n in G.nodes}

    for n, data in G.nodes(data=True):
        c = comunidades.get(n, 0)
        color = _PALETTE[c % len(_PALETTE)]
        label = f"{data.get('nombre', n)}\n{data.get('rol')} | {data.get('carrera')}\nIntereses: {', '.join(data.get('intereses', []))}"
        size = 18 if data.get("rol") == "profesor" else 10
        net.add_node(n, label=label, color=color, size=size)

    for u, v, d in G.edges(data=True):
        w = d.get("peso", 1.0)
        net.add_edge(u, v, value=w)

    # Evitar modo notebook y forzar UTF-8
    with open(outfile, "w", encoding="utf-8") as f:
        f.write(net.generate_html(notebook=False))

    return outfile


if __name__ == "__main__":
    from data import set_seed, generar_personas, generar_colaboraciones
    from graph_model import construir_grafo
    from community_analysis import detectar_comunidades_louvain

    set_seed(42)
    personas = generar_personas(40, 10)
    edges = generar_colaboraciones(personas)
    G = construir_grafo(personas, edges)

    part = detectar_comunidades_louvain(G)
    fig = draw_communities_matplotlib(G, part)
    plt.show()
    print(to_pyvis_html(G, part))
