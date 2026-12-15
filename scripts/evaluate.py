"""Evaluation script: regenerate every number of the evaluation report with one command.

Run it from the repository root, after `pip install -e ".[dev]"`:

    python scripts/evaluate.py                       # sample files only
    python scripts/evaluate.py A.tsv B.tsv           # sample files + one corpus pair
    python scripts/evaluate.py A.tsv B.tsv C.tsv D.tsv   # + two corpus pairs

The corpus files are given in pairs: two annotations of the same text
(annotator A, annotator B). A single file at the end is checked alone.

For every file the script runs the full crb workflow (Orchestrator().run:
submit -> check -> agreement -> package) and prints:

1. the baseline: what you get without crb, on the same files (see below);
2. a table: file, number of issues for each Schema check (S1-S5), agreement %;
3. a summary that separates linguistic failures (wrong labels, annotator
   disagreement) from engineering failures (file not readable, wrong columns,
   crashes).

The baseline answers "how much does crb add?":

- Check baseline: the simple check people do without crb, "does the file
  open as a table?" (pandas.read_csv). It finds a problem only when the
  file cannot be read at all, so it misses wrong labels, empty cells,
  duplicates and wrong token order. Compare its count with crb's issues.
- Agreement baseline: chance agreement, the agreement two annotators would
  reach by luck if each one picked labels at random with the same label
  frequencies they really used (sum over labels of p_A(label) * p_B(label)).
  The real agreement must be clearly above it to mean anything.

Everything is written to a temporary folder, never to the repository, and the
input files are never modified.
"""

from __future__ import annotations

import csv
import os
import sys
import tempfile
from collections import Counter
from pathlib import Path

import pandas as pd

from crb.main.orchestrator import CRBError, Orchestrator

# Folder with the sample files, found from the place of this script.
SAMPLE_DIR = Path(__file__).resolve().parent / "sample"

# Sample runs: a pair (A, B) and the file with errors alone.
SAMPLE_RUNS = [
    (SAMPLE_DIR / "annotator_a.tsv", SAMPLE_DIR / "annotator_b.tsv"),
    (SAMPLE_DIR / "annotator_errors.tsv", None),
]

# Baseline (by Garazi, #79): computed on the same files by naive_check() and
# chance_agreement() below, so the numbers are regenerated with the rest.

# Each Issue has a type (e.g. "missing_value"), but not the check that found it.
# This table gives the check (S1-S5) for each type, as written in checks_S1.py ... checks_S5.py.
CHECK_OF_TYPE = {
    "structure": "S1",            # file empty, not UTF-8, wrong number of fields
    "column_name": "S2",          # missing or unexpected column
    "column_format": "S2",        # value with the wrong format
    "missing_value": "S3",        # empty cell
    "duplicate_row": "S4",        # the same row twice
    "duplicate_token": "S4",      # token_index or token_id repeated
    "token_order": "S4",          # token_index not 1, 2, 3 ...
    "unknown_label": "S5",        # label not in the 7 tags
    "inconsistent_label": "S5",   # right tag, wrong case (e.g. "verb")
}
CHECKS = ["S1", "S2", "S3", "S4", "S5"]

# Linguistic failures: problems in the annotation itself.
LINGUISTIC_CHECKS = {"S5"}
# Engineering failures: problems with the file (S1, S2) or a crash. S3 and S4 are data
# problems (empty cells, duplicates, token order); they are counted apart.
ENGINEERING_CHECKS = {"S1", "S2"}


def count_by_check(issues: list) -> Counter:
    """Count the issues of one file for each Schema check (S1-S5).

    A type that is not in CHECK_OF_TYPE is counted as "other", so a new type
    added later is never lost.
    """
    return Counter(CHECK_OF_TYPE.get(issue.type, "other") for issue in issues)


def read_table(path: Path) -> pd.DataFrame:
    """Read a TSV the simple way, as anyone would without crb."""
    # QUOTE_NONE: a " token is ordinary text, as in crb (#94).
    return pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False,
                       quoting=csv.QUOTE_NONE)


def naive_check(path: Path) -> int:
    """Check baseline: 1 problem if the file does not open as a table, else 0."""
    try:
        read_table(path)
    except Exception:  # noqa: BLE001 - any error means "cannot be read"
        return 1
    return 0


def chance_agreement(path_a: Path, path_b: Path) -> float:
    """Agreement baseline: % of tokens two random annotators would share by luck.

    Each annotator picks labels at random with the frequencies they used in
    their file, so the chance that both pick the same label is
    sum over labels of p_A(label) * p_B(label).
    """
    labels = []
    for path in (path_a, path_b):
        table = read_table(path)
        column = "tag" if "tag" in table.columns else "label"
        labels.append(table[column].value_counts(normalize=True))
    shared = labels[0].index.intersection(labels[1].index)
    return round(float((labels[0][shared] * labels[1][shared]).sum()) * 100, 1)


def evaluate_run(path_a: Path, path_b: Path | None) -> list[dict]:
    """Run crb on one file or on a pair of files and return one table row per file."""
    # crb opens every file before it starts, so if one file of a pair cannot be
    # opened, nothing is checked: the error row names the whole run.
    run_name = path_a.name if path_b is None else f"{path_a.name} + {path_b.name}"
    try:
        result = Orchestrator().run(str(path_a), str(path_b) if path_b else None)
    except CRBError as error:
        # The file cannot be opened: crb stops before checking. Engineering failure.
        return [{"file": run_name, "counts": Counter(), "agreement": None,
                 "tokens": None, "naive": None, "chance": None, "error": str(error)}]
    except Exception as error:  # noqa: BLE001 - any other error is a crash
        return [{"file": run_name, "counts": Counter(), "agreement": None,
                 "tokens": None, "naive": None, "chance": None,
                 "error": f"crash: {type(error).__name__}: {error}"}]

    paths = [path_a] + ([path_b] if path_b else [])
    agreement = result.agreement  # None if one file has issues, or with one file
    # The chance agreement is only compared when crb computed a real agreement.
    chance = chance_agreement(path_a, path_b) if agreement else None
    rows = []
    for position, (path, file_run) in enumerate(zip(paths, result.files)):
        rows.append({
            "file": path.name,
            "counts": count_by_check(file_run.check.issues),
            # The agreement is one number for the pair; it is shown on both rows.
            "agreement": agreement.agreement if agreement else None,
            "tokens": agreement.tokens if agreement else None,
            # Disagreements are given on the first row only, so they are counted once.
            "disagreements": len(agreement.disagreements) if agreement and position == 0 else None,
            "naive": naive_check(path),
            "chance": chance,
            "error": None,
        })
    return rows


def print_baseline(rows: list[dict]) -> None:
    """Print the baseline next to crb, file by file."""
    header = (f"{'file':<32}{'naive check':>13}{'crb issues':>12}"
              f"{'chance agr. %':>15}{'crb agr. %':>12}")
    print("BASELINE (without crb) vs crb")
    print("  naive check  = problems found by only opening the file as a table")
    print("  chance agr.  = agreement two random annotators would reach by luck")
    print(header)
    print("-" * len(header))
    for row in rows:
        if row["error"]:
            print(f"{row['file']:<32}  ERROR: {row['error']}")
            continue
        chance = "-" if row["chance"] is None else f"{row['chance']:.1f}"
        agreement = "-" if row["agreement"] is None else f"{row['agreement']:.1f}"
        print(f"{row['file']:<32}{row['naive']:>13}{sum(row['counts'].values()):>12}"
              f"{chance:>15}{agreement:>12}")
    print()


def print_table(rows: list[dict]) -> None:
    """Print one line per file: issues for each check and the agreement %."""
    header = f"{'file':<32}" + "".join(f"{c:>6}" for c in CHECKS) + f"{'other':>7}{'agreement %':>13}"
    print("FINAL NUMBERS")
    print(header)
    print("-" * len(header))
    for row in rows:
        if row["error"]:
            print(f"{row['file']:<32}  ERROR: {row['error']}")
            continue
        counts = row["counts"]
        agreement = "-" if row["agreement"] is None else f"{row['agreement']:.1f}"
        print(f"{row['file']:<32}" + "".join(f"{counts[c]:>6}" for c in CHECKS)
              + f"{counts['other']:>7}{agreement:>13}")
    print()


def print_summary(rows: list[dict]) -> None:
    """Print the error analysis: linguistic failures vs engineering failures."""
    linguistic = sum(row["counts"][c] for row in rows for c in LINGUISTIC_CHECKS)
    engineering = sum(row["counts"][c] for row in rows for c in ENGINEERING_CHECKS)
    data = sum(row["counts"]["S3"] + row["counts"]["S4"] for row in rows)
    not_run = sum(1 for row in rows if row["error"])

    disagreements = sum(row.get("disagreements") or 0 for row in rows)

    print("ERROR ANALYSIS")
    print("  Linguistic failures")
    print(f"    wrong labels (S5):                     {linguistic}")
    print(f"    tokens where the annotators disagree:  {disagreements}")
    print("  Engineering failures")
    print(f"    file structure / columns (S1, S2):     {engineering}")
    print(f"    runs stopped (not readable, crash):    {not_run}")
    print("  Data problems (S3 empty cells, S4 duplicates and token order): "
          f"{data}")


def main(arguments: list[str]) -> int:
    """Evaluate the sample files and the corpus files given as arguments."""
    # Absolute paths first, because the script then moves to a temporary folder.
    corpus = [Path(argument).resolve() for argument in arguments]
    runs = list(SAMPLE_RUNS)
    # Corpus files go in pairs; a single file at the end is run alone.
    for i in range(0, len(corpus), 2):
        runs.append((corpus[i], corpus[i + 1] if i + 1 < len(corpus) else None))

    rows = []
    with tempfile.TemporaryDirectory() as folder:
        start = os.getcwd()
        os.chdir(folder)  # crb writes to ./workspace: keep it out of the repository
        try:
            for path_a, path_b in runs:
                rows.extend(evaluate_run(path_a, path_b))
        finally:
            os.chdir(start)

    print_baseline(rows)
    print_table(rows)
    print_summary(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
