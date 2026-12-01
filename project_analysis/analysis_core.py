from pathlib import Path
from collections import defaultdict
import csv
import math
import statistics

# ===== CONFIG: paths =========================================================
ROOT = Path(__file__).resolve().parent           # project_analysis/
PROJECT = ROOT.parent                            # repository root
RESULT_DIRS = [                                  # experiment CSVs, searched recursively
    PROJECT / 'results' / 'Binary',
    PROJECT / 'results' / 'Incremental',
    PROJECT / 'results' / 'Repeated',
    PROJECT / 'results' / 'ksweep',
]
DATA_DIR = PROJECT / 'data'                      # .col graph files
PROCESSED_DIR = ROOT / 'processed'               # summary_runs.csv, k_sweep.csv
FIGURES_DIR = ROOT / 'outputs' / 'figures'       # PNG figures
LATEX_DIR = ROOT / 'outputs' / 'tables'          # table1-3 .tex files
# =============================================================================


def read_csv(path):
    with path.open(newline='', encoding='utf-8-sig') as file:
        return list(csv.DictReader(file))


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]) if rows else [])
        writer.writeheader()
        writer.writerows(rows)


def number(value):
    """Text -> float, or None when empty / not a finite number."""
    try:
        value = float(value)
    except (ValueError, TypeError):
        return None
    return value if math.isfinite(value) else None


def integer(value):
    value = number(value)
    return int(value) if value is not None and value.is_integer() else None


def flag(value):
    """'true' / 'false' (any case) -> True / False, anything else -> None."""
    return {'true': True, 'false': False}.get(str(value).lower())


def median(values):
    values = [value for value in values if value is not None]
    return statistics.median(values) if values else None


def grouped(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[key(row)].append(row)
    return groups
