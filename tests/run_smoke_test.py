from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_RESULT_FILES = {
    "table_3_actor_metrics.csv",
    "period_node_metrics.csv",
    "event_actor_matrix.csv",
    "alexander_alliance_shares.csv",
    "actor_dictionary.csv",
    "event_dictionary.csv",
    "manifest.json",
    "network_1812–1814.graphml",
    "network_1815–1817.graphml",
    "network_1818–1819.graphml",
    "network_1820–1821.graphml",
    "network_1822–1823.graphml",
    "network_1824–1825.graphml",
}
EXPECTED_FIGURES = {
    "figure_1_period_networks.png",
    "figure_2_ego_networks.png",
    "figure_3_conditional_shares.png",
    "figure_4a_full_bipartite.png",
    "figure_4b_readable_core.png",
}


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="gallica_network_test_") as temporary:
        output = Path(temporary) / "results"
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "analyze_network.py"),
                "--corpus",
                str(ROOT / "tests" / "fixture_corpus"),
                "--newspapers",
                str(ROOT / "config" / "newspapers.csv"),
                "--output",
                str(output),
            ],
            check=True,
        )
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "validate_results.py"),
                "--input",
                str(output),
            ],
            check=True,
        )
        actual_results = {path.name for path in output.iterdir() if path.is_file()}
        if actual_results != EXPECTED_RESULT_FILES:
            raise RuntimeError(
                f"Unexpected result set: {sorted(actual_results ^ EXPECTED_RESULT_FILES)}"
            )
        figure_directory = output / "figures"
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "generate_figures.py"),
                "--input",
                str(output),
                "--output",
                str(figure_directory),
                "--edge-threshold",
                "1",
            ],
            check=True,
        )
        actual_figures = {path.name for path in figure_directory.iterdir() if path.is_file()}
        if actual_figures != EXPECTED_FIGURES:
            raise RuntimeError(
                f"Unexpected figure set: {sorted(actual_figures ^ EXPECTED_FIGURES)}"
            )
        manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
        if manifest["unique_pages"] != 2:
            raise RuntimeError(manifest)
    print("smoke test: ok")


if __name__ == "__main__":
    main()

