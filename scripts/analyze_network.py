from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import networkx as nx

import _bootstrap  # noqa: F401
from gallica_network.definitions import ENTITIES, EVENTS, PERIODS
from gallica_network.metrics import calculate_metrics
from gallica_network.text import normalize_text, repair_mojibake, word_windows


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build actor and actor-event networks from Gallica OCR pages."
    )
    parser.add_argument(
        "--corpus",
        action="append",
        type=Path,
        required=True,
        help="Corpus root; repeat the option for additional roots.",
    )
    parser.add_argument("--newspapers", type=Path, required=True, help="CSV whitelist.")
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--window", type=int, default=100)
    parser.add_argument("--step", type=int, default=100)
    parser.add_argument("--minimum-window", type=int, default=30)
    parser.add_argument("--year-from", type=int, default=1812)
    parser.add_argument("--year-to", type=int, default=1825)
    return parser.parse_args()


def read_newspapers(path: Path) -> set[str]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows or "newspaper" not in rows[0]:
        raise ValueError("The newspaper CSV must contain a 'newspaper' column")
    selected = {
        repair_mojibake(row["newspaper"]).strip()
        for row in rows
        if row.get("newspaper")
        and (not row.get("source_type") or row["source_type"].strip() == "газета")
    }
    if not selected:
        raise ValueError("The newspaper whitelist is empty")
    return selected


def period_label(year: int) -> str | None:
    return next((label for first, last, label in PERIODS if first <= year <= last), None)


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def make_graph(edges: Counter, contexts: Counter) -> nx.Graph:
    graph = nx.Graph()
    used = {node for pair, weight in edges.items() if weight for node in pair}
    for node in used:
        label, node_type, _ = ENTITIES[node]
        graph.add_node(node, label=label, type=node_type, contexts=int(contexts[node]))
    for (source, target), weight in edges.items():
        if weight:
            graph.add_edge(source, target, weight=int(weight), distance=1.0 / weight)
    return graph


def main() -> None:
    args = arguments()
    if args.window <= 0 or args.step <= 0 or args.minimum_window <= 0:
        raise ValueError("Window parameters must be positive")
    for root in args.corpus:
        if not root.is_dir():
            raise FileNotFoundError(root)
    if not args.newspapers.is_file():
        raise FileNotFoundError(args.newspapers)

    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    allowed = read_newspapers(args.newspapers)
    actor_patterns = {
        key: [re.compile(pattern) for pattern in patterns]
        for key, (_, _, patterns) in ENTITIES.items()
    }
    event_patterns = {
        key: [re.compile(pattern) for pattern in patterns]
        for key, (_, patterns) in EVENTS.items()
    }

    files: list[Path] = []
    for root in args.corpus:
        for page in root.rglob("*_ocr_clean.txt"):
            files.append(page)
    files.sort()

    hashes: set[str] = set()
    eligible_files = 0
    duplicate_pages = 0
    unique_pages = 0
    word_count = 0
    fragment_count = 0
    actor_presence: Counter = Counter()
    actor_periods: dict[str, Counter] = defaultdict(Counter)
    edge_counts: Counter = Counter()
    edge_period: dict[str, Counter] = defaultdict(Counter)
    event_actor: dict[str, Counter] = defaultdict(Counter)

    for index, page in enumerate(files, 1):
        metadata_path = page.with_name(page.name.replace("_ocr_clean.txt", "_metadata.json"))
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8-sig"))
        except (FileNotFoundError, json.JSONDecodeError, UnicodeError):
            metadata = {}

        fallback_title = page.parts[-4] if len(page.parts) >= 4 else ""
        title = repair_mojibake(str(metadata.get("periodical_title") or fallback_title)).strip()
        if title not in allowed:
            continue
        eligible_files += 1

        normalized = normalize_text(page.read_text(encoding="utf-8", errors="replace"))
        digest = hashlib.sha1(re.sub(r"\W", "", normalized).encode("utf-8")).hexdigest()
        if digest in hashes:
            duplicate_pages += 1
            continue
        hashes.add(digest)

        date = str(metadata.get("issue_date") or page.parts[-3])[:10]
        try:
            year = int(date[:4])
        except (TypeError, ValueError):
            continue
        if not args.year_from <= year <= args.year_to:
            continue
        period = period_label(year)
        if period is None:
            continue

        unique_pages += 1
        words = normalized.split()
        word_count += len(words)
        for _, fragment in word_windows(
            words, args.window, args.step, args.minimum_window
        ):
            present = {
                key
                for key, patterns in actor_patterns.items()
                if any(pattern.search(fragment) for pattern in patterns)
            }
            # В акторную сеть входят окна с Александром I или Священным союзом и хотя бы ещё одним актором.
            if not ({"alexander_i", "holy_alliance"} & present) or len(present) < 2:
                continue

            events = {
                key
                for key, patterns in event_patterns.items()
                if any(pattern.search(fragment) for pattern in patterns)
            }
            fragment_count += 1
            for actor in present:
                actor_presence[actor] += 1
                actor_periods[actor][period] += 1
                for event in events:
                    event_actor[event][actor] += 1
            for source, target in combinations(sorted(present), 2):
                edge_counts[source, target] += 1
                edge_period[period][source, target] += 1
        if index % 1000 == 0:
            print(f"processed {index}/{len(files)}", flush=True)

    graph = make_graph(edge_counts, actor_presence)
    node_metrics = calculate_metrics(graph)

    node_rows = []
    for node, metrics in node_metrics.items():
        row = {
            "id": node,
            "label": graph.nodes[node]["label"],
            "type": graph.nodes[node]["type"],
            "contexts": actor_presence[node],
        }
        row.update(
            {key: round(value, 6) if isinstance(value, float) else value for key, value in metrics.items()}
        )
        node_rows.append(row)
    node_rows.sort(key=lambda row: row["strength"], reverse=True)
    for rank, row in enumerate(node_rows, 1):
        row["strength_rank"] = rank
    rows_by_id = {row["id"]: row for row in node_rows}
    table_3_rows = [
        rows_by_id.get(
            actor,
            {
                "id": actor,
                "label": ENTITIES[actor][0],
                "contexts": 0,
                "strength": 0,
                "strength_rank": None,
                "betweenness": 0.0,
                "eigenvector": 0.0,
            },
        )
        for actor in ("alexander_i", "holy_alliance", "metternich")
    ]
    write_csv(
        output / "table_3_actor_metrics.csv",
        table_3_rows,
        [
            "id",
            "label",
            "contexts",
            "strength",
            "strength_rank",
            "betweenness",
            "eigenvector",
        ],
    )
    period_nodes: list[dict] = []
    for _, _, label in PERIODS:
        contexts = Counter({node: actor_periods[node][label] for node in ENTITIES})
        period_graph = make_graph(edge_period[label], contexts)
        metrics = calculate_metrics(period_graph)
        for node, values in metrics.items():
            period_nodes.append(
                {
                    "period": label,
                    "id": node,
                    "label": ENTITIES[node][0],
                    "contexts": actor_periods[node][label],
                    **values,
                }
            )
        nx.write_graphml(period_graph, output / f"network_{label}.graphml")

    write_csv(
        output / "period_node_metrics.csv",
        period_nodes,
        ["period", "id", "label", "contexts", "strength", "betweenness", "eigenvector"],
    )

    event_rows = []
    for event, counts in event_actor.items():
        for actor, count in counts.items():
            event_rows.append(
                {
                    "event": event,
                    "event_label": EVENTS[event][0],
                    "actor": actor,
                    "actor_label": ENTITIES[actor][0],
                    "contexts": count,
                }
            )
    event_rows.sort(key=lambda row: row["contexts"], reverse=True)
    write_csv(
        output / "event_actor_matrix.csv",
        event_rows,
        ["event", "event_label", "actor", "actor_label", "contexts"],
    )

    pair_rows = []
    pair = tuple(sorted(("alexander_i", "holy_alliance")))
    for _, _, label in PERIODS:
        joint = edge_period[label][pair]
        alexander = actor_periods["alexander_i"][label]
        alliance = actor_periods["holy_alliance"][label]
        pair_rows.append(
            {
                "period": label,
                "joint_contexts": joint,
                "alexander_contexts": alexander,
                "alliance_contexts": alliance,
                "pct_alexander_with_alliance": 100 * joint / alexander if alexander else 0,
                "pct_alliance_with_alexander": 100 * joint / alliance if alliance else 0,
            }
        )
    write_csv(
        output / "alexander_alliance_shares.csv",
        pair_rows,
        ["period", "joint_contexts", "alexander_contexts", "alliance_contexts", "pct_alexander_with_alliance", "pct_alliance_with_alexander"],
    )

    write_csv(
        output / "actor_dictionary.csv",
        [
            {"id": key, "label": value[0], "type": value[1], "patterns": " | ".join(value[2])}
            for key, value in ENTITIES.items()
        ],
        ["id", "label", "type", "patterns"],
    )
    write_csv(
        output / "event_dictionary.csv",
        [
            {"id": key, "label": value[0], "patterns": " | ".join(value[1])}
            for key, value in EVENTS.items()
        ],
        ["id", "label", "patterns"],
    )

    manifest = {
        "corpora": [root.name for root in args.corpus],
        "newspaper_whitelist": len(allowed),
        "eligible_page_files": eligible_files,
        "duplicate_pages_excluded": duplicate_pages,
        "unique_pages": unique_pages,
        "words": word_count,
        "query_centred_windows": fragment_count,
        "window_words": args.window,
        "step_words": args.step,
        "minimum_window_words": args.minimum_window,
        "year_from": args.year_from,
        "year_to": args.year_to,
        "actors_in_network": graph.number_of_nodes(),
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

