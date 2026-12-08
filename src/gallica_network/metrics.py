from __future__ import annotations

import networkx as nx


def eigenvector_centrality(graph: nx.Graph) -> dict[str, float]:
    try:
        return nx.eigenvector_centrality_numpy(graph, weight="weight")
    except Exception:
        return {node: 0.0 for node in graph}


def calculate_metrics(graph: nx.Graph) -> dict[str, dict[str, float]]:
    if graph.number_of_nodes() == 0:
        return {}

    strength = dict(graph.degree(weight="weight"))
    betweenness = nx.betweenness_centrality(graph, weight="distance", normalized=True)
    eigenvector = eigenvector_centrality(graph)
    return {
        node: {
            "strength": strength[node],
            "betweenness": betweenness[node],
            "eigenvector": eigenvector[node],
        }
        for node in graph
    }

