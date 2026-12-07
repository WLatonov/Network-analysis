from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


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
        manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
        if manifest["unique_pages"] != 2:
            raise RuntimeError(manifest)
    print("smoke test: ok")


if __name__ == "__main__":
    main()

