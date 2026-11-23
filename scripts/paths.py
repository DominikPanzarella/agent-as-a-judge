"""Where the project keeps its data, its selection files, its runs and its charts.

Every script takes its paths from here, so a file moves in one place only.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Raw data, not tracked by git: scripts/download_data.sh fetches it.
RAW = ROOT / "data/raw"
CLASSEVAL = RAW / "classeval/ClassEval_data.json"
AUGMENTED = RAW / "benchmarks_plus/benchmarks+/classeval_augmented.jsonl"

# The classes and methods we keep, and the checks on them.
SELECTION = ROOT / "data/selection"
CLASSES = SELECTION / "classes.csv"
DEV_CLASSES = SELECTION / "dev_classes.csv"
METHOD_ORDER = SELECTION / "method_order.csv"
REFERENCE_CHECK = SELECTION / "reference_check.csv"
WEAK_TESTS = SELECTION / "weak_tests.csv"

# Results of the coder and of the judge, one folder per run.
RUNS = ROOT / "runs"
JUDGE_RUNS = RUNS / "judge"

FIGURES = ROOT / "docs/figures"
