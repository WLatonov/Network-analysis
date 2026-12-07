from __future__ import annotations

import argparse
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import networkx as nx
import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from gallica_network.definitions import ENTITIES, EVENT_ORDER, EVENTS, PERIODS


PERIOD_LABELS = [label for _, _, label in PERIODS]
EDGE_THRESHOLD = 100
COLORS = {
    "alexander_i": "#F28E2B",
    "holy_alliance": "#2CA02C",
    "person": "#D95F5F",
    "state": "#4C78A8",
    "institution": "#59A14F",
    "other": "#999999",
}


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate the article network figures.")
    parser.add_argument("--input", type=Path, default=Path("results"))
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--edge-threshold", type=float, default=EDGE_THRESHOLD)
    return parser.parse_args()


def load_graph(directory: Path, period: str | None = None) -> nx.Graph:
    path = directory / (f"network_{period}.graphml" if period else "04_network.graphml")
    graph = nx.read_graphml(path)
    for _, _, data in graph.edges(data=True):
        data["weight"] = float(data["weight"])
    return graph


def node_color(graph: nx.Graph, node: str) -> str:
    if node in ("alexander_i", "holy_alliance"):
        return COLORS[node]
    return COLORS.get(str(graph.nodes[node].get("type", "other")), COLORS["other"])


def resolve_labels(anchors, widths, heights, bounds, padding=16.0, iterations=2400):
    centres = anchors.astype(float).copy()
    origin = anchors.copy()
    cloud = anchors.mean(axis=0)
    vectors = anchors - cloud
    norms = np.linalg.norm(vectors, axis=1)
    for index in range(len(centres)):
        centres[index] += vectors[index] / norms[index] * 22.0 if norms[index] > 1e-6 else (0, 22)
    left, bottom, right, top = bounds
    for _ in range(iterations):
        shifts = np.zeros_like(centres)
        collisions = 0
        for i in range(len(centres)):
            for j in range(i + 1, len(centres)):
                dx, dy = centres[j] - centres[i]
                overlap_x = (widths[i] + widths[j]) / 2 + padding - abs(dx)
                overlap_y = (heights[i] + heights[j]) / 2 + padding - abs(dy)
                if overlap_x > 0 and overlap_y > 0:
                    collisions += 1
                    if overlap_y <= overlap_x:
                        sign = 1.0 if dy >= 0 else -1.0
                        amount = overlap_y / 2 + 1.2
                        shifts[i, 1] -= sign * amount
                        shifts[j, 1] += sign * amount
                    else:
                        sign = 1.0 if dx >= 0 else -1.0
                        amount = overlap_x / 2 + 1.2
                        shifts[i, 0] -= sign * amount
                        shifts[j, 0] += sign * amount
        centres += shifts * 0.73
        centres += (origin - centres) * 0.0007
        for index in range(len(centres)):
            half_width = widths[index] / 2 + 7
            half_height = heights[index] / 2 + 7
            centres[index, 0] = min(max(centres[index, 0], left + half_width), right - half_width)
            centres[index, 1] = min(max(centres[index, 1], bottom + half_height), top - half_height)
        if collisions == 0:
            break
    return centres


def add_labels(fig, axis, graph, positions, font_size):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    nodes = list(graph.nodes())
    texts = [
        axis.text(
            positions[node][0],
            positions[node][1],
            str(graph.nodes[node].get("label", node)),
            fontsize=font_size,
            fontfamily="DejaVu Sans",
            ha="center",
            va="center",
            zorder=6,
            clip_on=False,
        )
        for node in nodes
    ]
    fig.canvas.draw()
    boxes = [text.get_window_extent(renderer=renderer) for text in texts]
    anchors = np.array([axis.transData.transform(positions[node]) for node in nodes])
    axis_box = axis.get_window_extent(renderer=renderer)
    centres = resolve_labels(
        anchors,
        np.array([box.width for box in boxes]),
        np.array([box.height for box in boxes]),
        (axis_box.x0 + 8, axis_box.y0 + 8, axis_box.x1 - 8, axis_box.y1 - 8),
    )
    for text, centre, anchor in zip(texts, centres, anchors):
        text.set_position(axis.transData.inverted().transform(centre))
        if np.linalg.norm(centre - anchor) > 20:
            start = axis.transData.inverted().transform(anchor)
            end = axis.transData.inverted().transform(centre)
            axis.plot(
                [start[0], end[0]],
                [start[1], end[1]],
                color="#666666",
                linewidth=0.8,
                alpha=0.62,
                zorder=5,
            )


def legend_items() -> list[Line2D]:
    return [
        Line2D([0], [0], marker="o", color="none", markerfacecolor=COLORS["alexander_i"], markeredgecolor="white", markersize=13, label="Александр I"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=COLORS["person"], markeredgecolor="white", markersize=13, label="Другие персоны"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=COLORS["state"], markeredgecolor="white", markersize=13, label="Государства"),
        Line2D([0], [0], marker="o", color="none", markerfacecolor=COLORS["holy_alliance"], markeredgecolor="white", markersize=13, label="Священный союз"),
    ]


def draw_figure_1(source: Path, target: Path, threshold: float) -> None:
    graph = load_graph(source)
    edges = [(u, v, d) for u, v, d in graph.edges(data=True) if d["weight"] >= threshold]
    visible = nx.edge_subgraph(graph, [(u, v) for u, v, _ in edges]).copy()
    positions = nx.spring_layout(
        visible, seed=42, weight="weight", k=1.1 / math.sqrt(max(1, len(visible)))
    )
    strength = dict(visible.degree(weight="weight"))
    maximum_strength = max(strength.values(), default=1)
    maximum_edge = max((data["weight"] for _, _, data in edges), default=1)
    fig, axis = plt.subplots(figsize=(20, 15))
    nx.draw_networkx_edges(
        visible,
        positions,
        ax=axis,
        alpha=0.24,
        edge_color="#666666",
        width=[0.4 + 2.8 * math.log1p(data["weight"]) / math.log1p(maximum_edge) for _, _, data in edges],
    )
    nx.draw_networkx_nodes(
        visible,
        positions,
        ax=axis,
        node_color=[node_color(visible, node) for node in visible],
        node_size=[350 + 2600 * strength[node] / maximum_strength for node in visible],
        alpha=0.9,
    )
    axis.margins(0.23)
    axis.axis("off")
    add_labels(fig, axis, visible, positions, 24)
    fig.savefig(target / "figure_1_overall_network.png", dpi=240, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_figure_2(source: Path, target: Path, threshold: float) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(24, 15.5))
    fig.subplots_adjust(left=0.015, right=0.985, top=0.84, bottom=0.025, wspace=0.08, hspace=0.16)
    for axis, period in zip(axes.flat, PERIOD_LABELS):
        graph = load_graph(source, period)
        edges = [(u, v) for u, v, data in graph.edges(data=True) if data["weight"] >= threshold]
        visible = nx.edge_subgraph(graph, edges).copy()
        positions = nx.spring_layout(
            visible,
            seed=42,
            weight="weight",
            k=1.08 / math.sqrt(max(1, visible.number_of_nodes())),
            iterations=350,
        )
        strength = dict(visible.degree(weight="weight"))
        maximum_strength = max(strength.values(), default=1)
        maximum_edge = max((visible[u][v]["weight"] for u, v in visible.edges()), default=1)
        nx.draw_networkx_edges(
            visible,
            positions,
            ax=axis,
            width=[0.9 + 3.8 * visible[u][v]["weight"] / maximum_edge for u, v in visible.edges()],
            edge_color="#555555",
            alpha=0.40,
        )
        nx.draw_networkx_nodes(
            visible,
            positions,
            ax=axis,
            node_size=[560 + 2750 * strength[node] / maximum_strength for node in visible],
            node_color=[node_color(visible, node) for node in visible],
            edgecolors="white",
            linewidths=1.7,
            alpha=0.94,
        )
        axis.set_title(period, fontsize=25, pad=13)
        axis.margins(0.23)
        axis.axis("off")
        add_labels(fig, axis, visible, positions, 23)
    fig.suptitle("Динамика сети совместных упоминаний", fontsize=32, y=0.982)
    fig.legend(handles=legend_items(), loc="upper center", bbox_to_anchor=(0.5, 0.935), ncol=4, frameon=False, fontsize=19)
    fig.savefig(target / "figure_2_period_networks.png", dpi=250, facecolor="white")
    plt.close(fig)


def draw_figure_3(source: Path, target: Path) -> None:
    data = pd.read_csv(source / "16_alexander_alliance.csv")
    periods = data["period"].tolist()
    joint = data["joint_contexts"].astype(int).tolist()
    first = data["pct_alexander_with_alliance"].astype(float).tolist()
    second = data["pct_alliance_with_alexander"].astype(float).tolist()
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.titlesize": 19, "axes.labelsize": 16, "xtick.labelsize": 13, "ytick.labelsize": 13})

    fig, axis = plt.subplots(figsize=(11.2, 6.6))
    bars = axis.bar(periods, joint, color="#4C78A8", edgecolor="#274C77", linewidth=0.9)
    axis.set_title("Совместные упоминания Александра I и Священного союза", pad=16, weight="bold")
    axis.set_xlabel("Период")
    axis.set_ylabel("Число 100-словных окон")
    axis.set_ylim(0, max(joint or [1]) * 1.25 + 1)
    axis.grid(axis="y", alpha=0.25)
    axis.bar_label(bars, labels=[str(value) for value in joint], padding=4, fontsize=14)
    axis.tick_params(axis="x", rotation=25)
    fig.tight_layout()
    fig.savefig(target / "figure_3a_joint_windows.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(11.2, 6.6))
    axis.plot(periods, first, marker="o", markersize=8, linewidth=2.8, color="#E07B39", label="Доля контекстов Александра I со Священным союзом")
    axis.plot(periods, second, marker="o", markersize=8, linewidth=2.8, color="#2A9D8F", label="Доля контекстов Священного союза с Александром I")
    axis.set_title("Направленные доли совместной встречаемости", pad=16, weight="bold")
    axis.set_xlabel("Период")
    axis.set_ylabel("Доля контекстов, %")
    axis.grid(axis="y", alpha=0.25)
    axis.tick_params(axis="x", rotation=25)
    axis.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(target / "figure_3b_conditional_shares.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def ego_neighbourhood(graph: nx.Graph, threshold: float) -> nx.Graph:
    qualifying = [(u, v, data) for u, v, data in graph.edges(data=True) if data["weight"] >= threshold]
    selected = {"alexander_i", "holy_alliance"}
    for ego in ("alexander_i", "holy_alliance"):
        neighbours = []
        for source, target, data in qualifying:
            if source == ego:
                neighbours.append((data["weight"], target))
            elif target == ego:
                neighbours.append((data["weight"], source))
        selected.update(node for _, node in sorted(neighbours, reverse=True)[:5])
    result = nx.Graph()
    for node in selected:
        if node in graph:
            result.add_node(node, **graph.nodes[node])
    for source, target, data in qualifying:
        if source in result and target in result:
            result.add_edge(source, target, weight=data["weight"], layout_weight=math.sqrt(data["weight"]))
    return result


def draw_figure_4(source: Path, target: Path, threshold: float) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(24, 15.5))
    fig.subplots_adjust(left=0.015, right=0.985, top=0.84, bottom=0.025, wspace=0.08, hspace=0.16)
    rows = []
    for index, (axis, period) in enumerate(zip(axes.flat, PERIOD_LABELS)):
        graph = ego_neighbourhood(load_graph(source, period), threshold)
        positions = nx.spring_layout(
            graph,
            weight="layout_weight",
            seed=210 + index,
            iterations=900,
            k=1.35 / math.sqrt(max(1, graph.number_of_nodes())),
        )
        maximum_edge = max((data["weight"] for _, _, data in graph.edges(data=True)), default=1)
        nx.draw_networkx_edges(
            graph,
            positions,
            ax=axis,
            width=[0.8 + 4.3 * data["weight"] / maximum_edge for _, _, data in graph.edges(data=True)],
            edge_color="#555555",
            alpha=0.42,
        )
        nx.draw_networkx_nodes(
            graph,
            positions,
            ax=axis,
            node_size=[1150 if node in {"alexander_i", "holy_alliance"} else 560 for node in graph],
            node_color=[node_color(graph, node) for node in graph],
            edgecolors="white",
            linewidths=1.6,
            alpha=0.95,
        )
        axis.set_title(period, fontsize=25, pad=13)
        axis.margins(0.36)
        axis.axis("off")
        add_labels(fig, axis, graph, positions, 20)
        for ego in ("alexander_i", "holy_alliance"):
            neighbours = sorted(
                ((graph[ego][node]["weight"], node) for node in graph.neighbors(ego)),
                reverse=True,
            ) if ego in graph else []
            for weight, neighbour in neighbours:
                rows.append({"period": period, "ego": ego, "neighbour": neighbour, "neighbour_label": ENTITIES[neighbour][0], "weight": weight})
    fig.suptitle("Эго-сети Александра I и Священного союза", fontsize=32, y=0.982)
    fig.legend(handles=legend_items(), loc="upper center", bbox_to_anchor=(0.5, 0.935), ncol=4, frameon=False, fontsize=19)
    fig.savefig(target / "figure_4_ego_networks.png", dpi=250, facecolor="white")
    plt.close(fig)
    pd.DataFrame(rows).to_csv(target / "figure_4_neighbours.csv", index=False, encoding="utf-8-sig")


def actor_order(data: pd.DataFrame, actor_ids: list[str]) -> list[str]:
    event_rank = {event: index for index, event in enumerate(EVENT_ORDER)}
    totals = data.groupby("actor")["contexts"].sum().to_dict()
    scores = {}
    for actor in actor_ids:
        rows = data[data["actor"] == actor]
        scores[actor] = (
            float(np.average([event_rank[event] for event in rows["event"]], weights=rows["contexts"]))
            if not rows.empty else len(EVENT_ORDER) + 1
        )
    return sorted(actor_ids, key=lambda actor: (scores[actor], -totals.get(actor, 0), ENTITIES[actor][0]))


def draw_bipartite(data: pd.DataFrame, target: Path, include_all: bool) -> None:
    graph = nx.Graph()
    for event in EVENT_ORDER:
        graph.add_node("e_" + event, label=EVENTS[event][0], bipartite=0)
    actor_ids = list(ENTITIES) if include_all else sorted(data["actor"].unique())
    for actor in actor_ids:
        graph.add_node("a_" + actor, label=ENTITIES[actor][0], bipartite=1)
    for row in data.itertuples(index=False):
        graph.add_edge("e_" + row.event, "a_" + row.actor, weight=float(row.contexts))
    ordered = actor_order(data, actor_ids)
    event_nodes = ["e_" + event for event in EVENT_ORDER]
    actor_nodes = ["a_" + actor for actor in ordered]
    event_y = np.linspace(0.92, 0.08, len(event_nodes))
    actor_y = np.linspace(0.965 if include_all else 0.92, 0.035 if include_all else 0.08, len(actor_nodes))
    positions = {}
    for node, y in zip(event_nodes, event_y):
        positions[node] = (0.5 - 0.46 * np.sqrt(max(0, 1 - ((y - 0.5) / 0.47) ** 2)), y)
    for node, y in zip(actor_nodes, actor_y):
        positions[node] = (0.5 + 0.46 * np.sqrt(max(0, 1 - ((y - 0.5) / 0.47) ** 2)), y)
    maximum = max((data["weight"] for _, _, data in graph.edges(data=True)), default=1)
    widths = [(0.35 if include_all else 0.55) + (3.4 if include_all else 5.4) * (data["weight"] / maximum) ** 0.65 for _, _, data in graph.edges(data=True)]
    fig, axis = plt.subplots(figsize=(20, 12))
    nx.draw_networkx_edges(graph, positions, width=widths, alpha=0.34 if include_all else 0.48, edge_color="#555555", ax=axis)
    nx.draw_networkx_nodes(graph, positions, nodelist=event_nodes, node_color="#7B6FD0", node_shape="s", node_size=1450 if include_all else 1550, edgecolors="white", ax=axis)
    nx.draw_networkx_nodes(graph, positions, nodelist=actor_nodes, node_color="#E69F5B", node_size=650 if include_all else 950, edgecolors="white", ax=axis)
    nx.draw_networkx_labels(graph, {node: positions[node] for node in event_nodes}, {node: graph.nodes[node]["label"] for node in event_nodes}, font_size=24 if include_all else 25, horizontalalignment="left", ax=axis)
    nx.draw_networkx_labels(graph, {node: positions[node] for node in actor_nodes}, {node: graph.nodes[node]["label"] for node in actor_nodes}, font_size=21 if include_all else 24, horizontalalignment="right", ax=axis)
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1)
    axis.axis("off")
    fig.tight_layout(pad=0.15)
    fig.savefig(target, dpi=240, bbox_inches="tight", pad_inches=0.04, facecolor="white")
    plt.close(fig)


def draw_figure_6(source: Path, target: Path) -> None:
    matrix = pd.read_csv(source / "12_event_actor_matrix.csv")
    draw_bipartite(matrix, target / "figure_6a_full_bipartite.png", True)
    core = (
        matrix.sort_values(["event", "contexts", "actor_label"], ascending=[True, False, True])
        .groupby("event", group_keys=False)
        .head(5)
    )
    core.to_csv(target / "figure_6b_core_edges.csv", index=False, encoding="utf-8-sig")
    draw_bipartite(core, target / "figure_6b_readable_core.png", False)


def main() -> None:
    args = arguments()
    source = args.input
    target = args.output or source / "figures"
    target.mkdir(parents=True, exist_ok=True)
    draw_figure_1(source, target, args.edge_threshold)
    draw_figure_2(source, target, args.edge_threshold)
    draw_figure_3(source, target)
    draw_figure_4(source, target, args.edge_threshold)
    draw_figure_6(source, target)
    print(target)


if __name__ == "__main__":
    main()

