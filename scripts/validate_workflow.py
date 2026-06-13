#!/usr/bin/env python3
"""Validate the Titanic portfolio workflow artifacts.

Default mode is a fast reviewer check: dependency preflight, expected figures,
and key outputs already stored in the solution notebook. Use --execute for a full
notebook rerun.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = REPO_ROOT / "titanic_analysis.ipynb"
FIGURES_DIR = REPO_ROOT / "slides" / "figures"
EXPECTED_FIGURES = [
    "01_survival_overview.png",
    "02_survival_by_sex.png",
    "03_survival_by_class.png",
    "04_survival_by_age.png",
    "05_fare_distribution.png",
    "06_correlation_heatmap.png",
    "07_title_survival.png",
    "08_confusion_matrices.png",
    "10_roc_curve_comparison.png",
    "11_feature_importance.png",
    "12_statistical_tests.png",
    "13_model_comparison.png",
    "14_lr_odds_ratios.png",
    "15_calibration.png",
    "16_permutation_importance.png",
]
REQUIRED_MODULES = {
    "pandas": "pandas",
    "numpy": "numpy",
    "matplotlib": "matplotlib",
    "seaborn": "seaborn",
    "sklearn": "scikit-learn",
    "openpyxl": "openpyxl",
    "scipy": "scipy",
    "lightgbm": "lightgbm",
}
EXPECTED_OUTPUT_SNIPPETS = [
    "Best model:   LightGBM  (AUC 0.864)",
    "LR (enhanced)       0.856     0.848",
    "LightGBM            0.864     0.842",
    "Correct Pipeline LR (preprocessing inside, base 11 features)",
    "Nested CV AUC (correct):",
]


def _output_text(notebook_path: Path) -> str:
    nb = json.loads(notebook_path.read_text(encoding="utf-8"))
    chunks: list[str] = []
    for cell in nb.get("cells", []):
        for output in cell.get("outputs", []):
            if "text" in output:
                chunks.extend(output["text"])
            data = output.get("data", {})
            text_plain = data.get("text/plain")
            if isinstance(text_plain, list):
                chunks.extend(text_plain)
            elif isinstance(text_plain, str):
                chunks.append(text_plain)
    return "".join(chunks)


def _check_dependencies() -> int:
    missing_deps = [package for module, package in REQUIRED_MODULES.items()
                    if importlib.util.find_spec(module) is None]
    if missing_deps:
        print("Missing Python dependencies:", ", ".join(missing_deps), file=sys.stderr)
        print("Install them with: pip install -r requirements.txt", file=sys.stderr)
        return 1
    return 0


def _check_artifacts(notebook_path: Path) -> int:
    missing = [name for name in EXPECTED_FIGURES if not (FIGURES_DIR / name).exists()]
    if missing:
        print("Missing generated figures:", ", ".join(missing), file=sys.stderr)
        return 1

    text = _output_text(notebook_path)
    missing_snippets = [s for s in EXPECTED_OUTPUT_SNIPPETS if s not in text]
    if missing_snippets:
        print("Missing expected notebook outputs:", file=sys.stderr)
        for snippet in missing_snippets:
            print(f"  - {snippet}", file=sys.stderr)
        return 1
    return 0


def _execute_notebook() -> Path | None:
    output_dir = Path(tempfile.mkdtemp(prefix="titanic_validate_"))
    executed = output_dir / "titanic_analysis.executed.ipynb"
    cmd = [
        sys.executable,
        "-m",
        "jupyter",
        "nbconvert",
        "--to",
        "notebook",
        "--execute",
        str(NOTEBOOK),
        "--output-dir",
        str(output_dir),
        "--output",
        executed.name,
        "--ExecutePreprocessor.timeout=900",
    ]
    print("Executing solution notebook...")
    result = subprocess.run(cmd, cwd=REPO_ROOT, text=True)
    if result.returncode != 0:
        print("Notebook execution failed.", file=sys.stderr)
        return None
    return executed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--execute",
        action="store_true",
        help="rerun titanic_analysis.ipynb before validating outputs",
    )
    args = parser.parse_args()

    if not NOTEBOOK.exists():
        print(f"Missing notebook: {NOTEBOOK}", file=sys.stderr)
        return 1

    dep_status = _check_dependencies()
    if dep_status:
        return dep_status

    notebook_to_check = NOTEBOOK
    if args.execute:
        executed = _execute_notebook()
        if executed is None:
            return 1
        notebook_to_check = executed

    artifact_status = _check_artifacts(notebook_to_check)
    if artifact_status:
        return artifact_status

    mode = "executed notebook" if args.execute else "stored notebook outputs"
    print("Workflow validation passed.")
    print(f"Verified dependencies, {len(EXPECTED_FIGURES)} figures, and key metrics from {mode}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
