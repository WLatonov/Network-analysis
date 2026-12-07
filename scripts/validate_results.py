from __future__ import annotations

import argparse
import json
from pathlib import Path

import networkx as nx
import pandas as pd

import _bootstrap  # noqa: F401
from gallica_network.definitions import ENTITIES, EVENTS, PERIODS


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate network-analysis outputs.")
    parser.add_argument("--input", type=Path, default=Path("results"))
    return parser.parse_args()


def main() -> None:
    source = arguments().input
    expected = [
        "manifest.json",
        "actor_dictionary.csv",
        "event_dictionary.csv",
        "01_nodes.csv",
        "02_edges.csv",
        "03_windows.csv",
        "04_network.graphml",
        "08_period_network_metrics.csv",
        "09_period_node_metrics.csv",
        "10_period_edges.csv",
        "12_event_actor_matrix.csv",
        "16_alexander_alliance.csv",
        *[f"network_{label}.graphml" for _, _, label in PERIODS],
    ]
    missing = [name for name in expected if not (source / name).is_file()]
    if missing:
        raise RuntimeError(f"Missing files: {missing}")

    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    if manifest["window_words"] <= 0 or manifest["step_words"] <= 0:
        raise RuntimeError("Invalid window configuration")
    if manifest["newspaper_whitelist"] <= 0:
        raise RuntimeError("Empty newspaper whitelist")

    actors = pd.read_csv(source / "actor_dictionary.csv")
    events = pd.read_csv(source / "event_dictionary.csv")
    if set(actors["id"]) != set(ENTITIES) or len(actors) != 35:
        raise RuntimeError("Actor dictionary does not contain the expected 35 actors")
    if set(events["id"]) != set(EVENTS) or len(events) != 10:
        raise RuntimeError("Event dictionary does not contain the expected 10 events")

    graph = nx.read_graphml(source / "04_network.graphml")
    for source_node, target_node, data in graph.edges(data=True):
        weight = float(data["weight"])
        distance = float(data["distance"])
        if weight <= 0 or abs(distance - 1.0 / weight) > 1e-10:
            raise RuntimeError(f"Invalid edge {source_node!r}--{target_node!r}")

    pair = pd.read_csv(source / "16_alexander_alliance.csv")
    if pair["period"].tolist() != [label for _, _, label in PERIODS]:
        raise RuntimeError("Unexpected period order in the Alexander/Alliance table")
    for row in pair.itertuples(index=False):
        expected_a = 100 * row.joint_contexts / row.alexander_contexts if row.alexander_contexts else 0
        expected_h = 100 * row.joint_contexts / row.alliance_contexts if row.alliance_contexts else 0
        if abs(row.pct_alexander_with_alliance - expected_a) > 1e-9:
            raise RuntimeError(f"Invalid Alexander denominator for {row.period}")
        if abs(row.pct_alliance_with_alexander - expected_h) > 1e-9:
            raise RuntimeError(f"Invalid Alliance denominator for {row.period}")

    print(
        json.dumps(
            {
                "status": "ok",
                "actors": len(actors),
                "events": len(events),
                "nodes": graph.number_of_nodes(),
                "edges": graph.number_of_edges(),
                "periods": len(PERIODS),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

