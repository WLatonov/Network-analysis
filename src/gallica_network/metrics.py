from __future__ import annotations

import networkx as nx


def eigenvector_centrality(graph: nx.Graph) -> dict[str, float]:
    try:
        return nx.eigenvector_centrality_numpy(graph, weight="weight")
    except Exception:
        return {node: 0.0 for node in graph}


def calculate_metrics(graph: nx.Graph) -> tuple[dict, dict]:
    if graph.number_of_nodes() == 0:
        return {}, {}

    degree = dict(graph.degree())
    strength = dict(graph.degree(weight="weight"))
    betweenness = nx.betweenness_centrality(graph, weight="distance", normalized=True)
    eigenvector = eigenvector_centrality(graph)
    clustering = nx.clustering(graph, weight="weight")
    node_metrics = {
        node: {
            "degree": degree[node],
            "strength": strength[node],
            "betweenness": betweenness[node],
            "eigenvector": eigenvector[node],
            "clustering": clustering[node],
        }
        for node in graph
    }

    components = list(nx.connected_components(graph))
    largest = graph.subgraph(max(components, key=len)) if components else graph
    graph_metrics = {
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges(),
        "density": nx.density(graph),
        "components": len(components),
        "largest_component": largest.number_of_nodes(),
        "transitivity": nx.transitivity(graph),
        "average_clustering": nx.average_clustering(graph, weight="weight"),
    }
    return node_metrics, graph_metrics

