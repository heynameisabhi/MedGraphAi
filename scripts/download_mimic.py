"""
scripts/download_mimic.py
=========================
Phase 1 — Download MIMIC-IV from Kaggle and inspect its directory structure.

Usage:
    python scripts/download_mimic.py

Requires:
    pip install kagglehub

The script prints:
    - The download path
    - Full directory tree
    - Column names for every CSV found
"""

import os
import sys

try:
    import kagglehub
except ImportError:
    print("ERROR: kagglehub is not installed.  Run: pip install kagglehub")
    sys.exit(1)

try:
    import pandas as pd
except ImportError:
    print("ERROR: pandas is not installed.  Run: pip install pandas")
    sys.exit(1)


# ── Download ────────────────────────────────────────────────────────────────

DATASET_SLUG = "mehrnooshazizi/mimic-iv-dataset"

print(f"Downloading dataset: {DATASET_SLUG}")
path = kagglehub.dataset_download(DATASET_SLUG)
print(f"\nDataset downloaded to: {path}\n")


# ── Directory tree ───────────────────────────────────────────────────────────

def print_tree(root: str, prefix: str = "") -> None:
    """Recursively print a directory tree."""
    try:
        entries = sorted(os.listdir(root))
    except PermissionError:
        return
    for i, entry in enumerate(entries):
        connector = "└── " if i == len(entries) - 1 else "├── "
        full = os.path.join(root, entry)
        print(prefix + connector + entry)
        if os.path.isdir(full):
            extension = "    " if i == len(entries) - 1 else "│   "
            print_tree(full, prefix + extension)


print("=" * 60)
print("DIRECTORY STRUCTURE")
print("=" * 60)
print_tree(path)
print()


# ── CSV inspection ───────────────────────────────────────────────────────────

print("=" * 60)
print("CSV FILE COLUMNS")
print("=" * 60)

csv_files: list[str] = []
for dirpath, _, filenames in os.walk(path):
    for fname in sorted(filenames):
        if fname.lower().endswith(".csv"):
            csv_files.append(os.path.join(dirpath, fname))

if not csv_files:
    print("No CSV files found in the downloaded dataset.")
else:
    for fpath in csv_files:
        rel = os.path.relpath(fpath, path)
        try:
            df = pd.read_csv(fpath, nrows=0)   # header only
            row_count_df = pd.read_csv(fpath)
            rows = len(row_count_df)
            print(f"\n{rel}  ({rows} rows)")
            print("  Columns:", list(df.columns))
        except Exception as exc:
            print(f"\n{rel}  — could not read: {exc}")

print("\nInspection complete.")
print(f"Dataset root: {path}")
