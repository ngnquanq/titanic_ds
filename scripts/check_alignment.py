#!/usr/bin/env python3
"""Check that every number quoted in slides/titanic_slides.tex matches what
titanic_analysis.ipynb actually produces.

By default the notebook is re-executed from scratch (Restart & Run All
semantics via nbconvert), so the comparison is against live results, not
stale saved outputs. Use --no-execute for a fast check against the outputs
already saved in the .ipynb.

Exit code 0 = everything aligned; 1 = at least one mismatch (details printed).
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NOTEBOOK = REPO / "titanic_analysis.ipynb"
TEX = REPO / "slides" / "titanic_slides.tex"
DATA = REPO / "data" / "titanic3.xlsx"


def execute_notebook(src: Path) -> Path:
    out = Path(tempfile.mkdtemp(prefix="nb_align_")) / "executed.ipynb"
    print(f"Executing {src.name} (this takes a few minutes)...")
    subprocess.run(
        ["jupyter", "nbconvert", "--to", "notebook", "--execute",
         str(src), "--output", str(out)],
        check=True, cwd=REPO,
    )
    return out


def notebook_text(path: Path) -> str:
    nb = json.loads(path.read_text())
    chunks = []
    for cell in nb["cells"]:
        for o in cell.get("outputs", []):
            text = o.get("text") or o.get("data", {}).get("text/plain") or []
            chunks.append("".join(text) if isinstance(text, list) else text)
    return "\n".join(chunks)


def grab(out: str, pattern: str) -> str:
    m = re.search(pattern, out, re.DOTALL)
    if not m:
        raise LookupError(pattern)
    return m.group(1)


def to_pct(v: str) -> str:           # "0.806" -> "80.6"
    return f"{float(v) * 100:.1f}"


def build_checks(out: str):
    """Yield (name, expected substrings in the .tex) from notebook output."""
    c = []

    def add(name, pattern, fmt=lambda v: [v]):
        try:
            c.append((name, fmt(grab(out, pattern))))
        except LookupError:
            c.append((name, None))  # extraction failure -> reported as FAIL

    # Leakage benchmark (clean vs leaky LR)
    add("clean model acc/f1/auc",
        r"Clean pre-outcome model\s+([\d.]+)\s+[\d.]+\s+[\d.]+")
    add("clean model f1", r"Clean pre-outcome model\s+[\d.]+\s+([\d.]+)")
    add("clean model auc", r"Clean AUC: ([\d.]+)")
    add("leaky model acc", r"Leaky post-outcome model\s+([\d.]+)")
    add("leaky model f1", r"Leaky post-outcome model\s+[\d.]+\s+([\d.]+)")
    add("leaky model auc", r"Leaky AUC: ([\d.]+)")

    # EDA headline rates
    add("female survival", r"Female survival rate: ([\d.]+)%")
    add("male survival", r"Male\s+survival rate: ([\d.]+)%")
    add("1st class survival", r"Class 1: ([\d.]+)% survived")
    add("2nd class survival", r"Class 2: ([\d.]+)% survived")
    add("3rd class survival", r"Class 3: ([\d.]+)% survived")
    add("base rate", r"Target distribution: ([\d.]+)% survived")

    # Statistical tests (exponent of p-value as quoted on the slide)
    add("sex p-value exponent", r"sex\s+Chi-squared\s+[\d.]+e-(\d+)",
        lambda v: [f"10^{{-{int(v)}}}"])
    add("pclass p-value exponent", r"pclass\s+Chi-squared\s+[\d.]+e-(\d+)",
        lambda v: [f"10^{{-{int(v)}}}"])
    add("fare p-value exponent", r"fare\s+Mann-Whitney U\s+[\d.]+e-(\d+)",
        lambda v: [f"10^{{-{int(v)}}}"])
    add("age p-value", r"age\s+Mann-Whitney U\s+([\d.]+e-\d+)",
        lambda v: [f"{float(v):.2f}"])

    # Fare confounder correlations
    add("fare-survival r (all)", r"correlation \(n = 1308\):\s+r = ([+-][\d.]+)",
        lambda v: [f"{float(v):+.2f}"])
    add("fare-survival r (1st)", r"Pclass 1\s+\(n =\s+323.*?r = ([+-][\d.]+)",
        lambda v: [f"{float(v):+.2f}"])
    add("fare-survival r (2nd)", r"Pclass 2\s+\(n =\s+277.*?r = ([+-][\d.]+)",
        lambda v: [f"{float(v):+.2f}"])
    add("fare-survival r (3rd)", r"Pclass 3\s+\(n =\s+709.*?r = ([+-][\d.]+)",
        lambda v: [f"{float(v):.2f}".replace("-0", "-0")])

    # Outliers
    add("IQR fence", r"IQR upper fence \(Q3 \+ 3×IQR\): £([\d.]+)")
    add("outlier count", r"Outliers identified: (\d+) passengers")
    add("outlier share", r"Outliers identified: \d+ passengers \(([\d.]+)%\)")
    add("outlier survival", r"Outlier survival rate: ([\d.]+)%")
    add("max fare", r"Max fare:\s+£([\d.]+)")

    # Shared tickets
    add("shared-ticket count", r"(\d+) of 1309 passengers \(46%\) share")
    add("shared-ticket share", r"\d+ of 1309 passengers \((\d+)%\) share",
        lambda v: [f"({v}\\%)"])

    # Model ladder (CV means; slide quotes accuracy as % and AUC raw)
    add("LR base accuracy",
        r"=== Logistic Regression - 5-Fold CV ===\s+accuracy\s+: ([\d.]+)",
        lambda v: [to_pct(v)])
    add("LR base AUC",
        r"=== Logistic Regression - 5-Fold CV ===.*?roc_auc\s+: ([\d.]+)",
        lambda v: [v])
    add("LR enhanced accuracy",
        r"=== Enhanced Logistic Regression \(5-fold CV\) ===\s+accuracy\s+: ([\d.]+)",
        lambda v: [to_pct(v)])
    add("LR enhanced AUC",
        r"=== Enhanced Logistic Regression \(5-fold CV\) ===.*?roc_auc\s+: ([\d.]+)",
        lambda v: [v])
    add("LightGBM accuracy",
        r"=== LightGBM \(tuned, 5-fold CV\) ===\s+accuracy\s+: ([\d.]+)",
        lambda v: [to_pct(v)])
    add("LightGBM AUC",
        r"=== LightGBM \(tuned, 5-fold CV\) ===.*?roc_auc\s+: ([\d.]+)",
        lambda v: [v])
    add("AUC gap", r"Performance gap: ([\d.]+)")

    # Grouped CV
    add("LR enhanced grouped AUC", r"LR \(enhanced\)\s+[\d.]+\s+([\d.]+)\s+-")
    add("LightGBM grouped AUC", r"LightGBM\s+[\d.]+\s+([\d.]+)\s+-0\.022")

    # Explainability
    add("sex odds ratio", r"Highest OR: 'Sex' = ([\d.]+)",
        lambda v: [f"{float(v):.1f}"])
    add("MDI #1 (fare)", r"Top 3 features:\s+Fare: ([\d.]+)")
    add("MDI #2 (age)", r"Top 3 features:\s+Fare: [\d.]+\s+Age: ([\d.]+)")

    # Counterfactual
    add("counterfactual male", r"As male\s+\(actual features\):\s+([\d.]+)%",
        lambda v: [f"{v}\\%"])
    add("counterfactual female", r"If female \(counterfactual\):\s+([\d.]+)%",
        lambda v: [f"{v}\\%"])
    add("counterfactual gain", r"Counterfactual gain:\s+\+([\d.]+)%",
        lambda v: [f"+{v}"])

    # Calibration (printed by cell 94 since the determinism update)
    add("LR Brier", r"LR \(enhanced\) Brier: ([\d.]+)")
    add("LightGBM Brier", r"LightGBM Brier: ([\d.]+)")

    # Sex x class crosstab (slide heatmap), printed by the section 2.4 cell
    rates = r"Survival rate \(%\) by sex and class:.*?\n"
    ns = r"Group sizes \(n\):.*?\n"
    for col, skip in [("1st", ""), ("2nd", r"[\d.]+\s+"), ("3rd", r"[\d.]+\s+[\d.]+\s+")]:
        add(f"heatmap female {col} rate", rates + r"female\s+" + skip + r"([\d.]+)",
            lambda v: [f"{v}\\%"])
        add(f"heatmap male {col} rate", rates + r".*?\nmale\s+" + skip + r"([\d.]+)",
            lambda v: [f"{v}\\%"])
        add(f"heatmap female {col} n", ns + r"female\s+" + skip.replace("[\\d.]", r"\d") + r"(\d+)",
            lambda v: [f"n = {v}"])
        add(f"heatmap male {col} n", ns + r".*?\nmale\s+" + skip.replace("[\\d.]", r"\d") + r"(\d+)",
            lambda v: [f"n = {v}"])

    # Baselines (section 4.1 cell)
    add("all-died accuracy", r"All-died:\s+accuracy ([\d.]+)%", lambda v: [f"{v}\\%"])
    add("gender-rule accuracy", r"Gender rule: accuracy ([\d.]+)%", lambda v: [f"{v}\\%"])

    # Shared-fate ticket groups (section 4.9 cell)
    add("multi-passenger groups", r"Multi-passenger ticket groups: (\d+)")
    add("uniform-fate groups", r"shared one fate: (\d+)")

    # Age missingness by class (section 3.5 cell; slide rounds to whole %)
    add("age missing 3rd class", r"class 3: ([\d.]+)%", lambda v: [f"{round(float(v))}\\%"])
    add("age missing 1st class", r"class 1: ([\d.]+)%", lambda v: [f"{round(float(v))}\\%"])

    # Survivor profile rows (section 8.1 cell)
    add("children <16 survival", r"Child under 16\s+n=\s*\d+\s+([\d.]+)%", lambda v: [f"{v}\\%"])
    add("boys <16 survival", r"Boy under 16\s+n=\s*\d+\s+([\d.]+)%", lambda v: [f"{v}\\%"])

    return c


def data_only_checks():
    """Slide numbers computed from the raw data that the notebook still does
    not print as text (only shows inside figures)."""
    import pandas as pd

    df = pd.read_excel(DATA)
    r = df["pclass"].corr(df["fare"])
    return [("pclass-fare correlation", [f"{r:.2f}"])]


# Stale values / claims that must never reappear in the slides.
FORBIDDEN = [
    "0.148",                              # old (wrong) LR Brier
    "0.152",                              # old (wrong) LightGBM Brier
    "Sex, title, and class dominate",     # contradicted MDI claim
    "top features agree",                 # contradicted MDI-vs-permutation claim
    "{+34 pp}",                           # stale counterfactual difference
    "{44\\%}",                            # stale counterfactual probability
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--no-execute", action="store_true",
                    help="use outputs saved in the .ipynb instead of re-running")
    args = ap.parse_args()

    nb_path = NOTEBOOK if args.no_execute else execute_notebook(NOTEBOOK)
    out = notebook_text(nb_path)
    tex = TEX.read_text()

    checks = build_checks(out) + data_only_checks()
    failures = []
    for name, expected in checks:
        if expected is None:
            failures.append((name, "could not extract value from notebook output"))
            print(f"  FAIL  {name}: value not found in notebook output")
            continue
        missing = [e for e in expected if e not in tex]
        if missing:
            failures.append((name, f"slide is missing {missing}"))
            print(f"  FAIL  {name}: expected {missing} in {TEX.name}")
        else:
            print(f"  ok    {name}: {expected}")

    for s in FORBIDDEN:
        if s in tex:
            failures.append((f"forbidden '{s}'", "stale value present"))
            print(f"  FAIL  forbidden stale string still in slides: {s!r}")
        else:
            print(f"  ok    stale string absent: {s!r}")

    print()
    if failures:
        print(f"{len(failures)} mismatch(es) between notebook and slides:")
        for name, why in failures:
            print(f"  - {name}: {why}")
        return 1
    print(f"All {len(checks) + len(FORBIDDEN)} checks passed: "
          "slides match the notebook's live outputs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
