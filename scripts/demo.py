"""G4 · Demo script: the FS, Schema and Agreement modules working together.

Run it from the repository root, after `pip install -e ".[dev]"`:

    python scripts/demo.py

It uses the sample files in `scripts/sample/` and does, step by step:

1. FS: checks that each file can be opened (`can_open`), stores a read-only copy
   (`store`) and finds the stored copy again (`get_path`).
2. Schema: runs every check (S1-S5) on the stored copy with `SchemaChecker`
   and saves the result as `report.json` (`write_report`).
3. Agreement: matches the tokens of annotator A and annotator B (`match_tokens`)
   and computes the percentage of tokens with the same label (`percentage`).
   The result is saved as `agreement.json` in the folder of annotator A.
4. FS: packages each resource folder into a ZIP (`bundle`).

Everything is written to a temporary folder (or to `--workspace DIR`), never to
the repository, and the sample files are never modified.
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
import tempfile
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE_DIR = REPO_ROOT / "scripts" / "sample"

# Let the script run even if the package was not installed with pip.
sys.path.insert(0, str(REPO_ROOT / "src"))

import pandas as pd  # noqa: E402

from crb.agreement.agreement import match_tokens, percentage  # noqa: E402
from crb.fs.bundle import bundle  # noqa: E402
from crb.fs.report import write_report  # noqa: E402
from crb.fs.store import can_open, get_path, store  # noqa: E402
from crb.schema.checker import SchemaChecker  # noqa: E402

FILES = {
    "annotator A": SAMPLE_DIR / "annotator_a.tsv",
    "annotator B": SAMPLE_DIR / "annotator_b.tsv",
    "file with errors": SAMPLE_DIR / "annotator_errors.tsv",
}


def title(text: str) -> None:
    print(f"\n=== {text} ===")


def read_for_agreement(path: str) -> pd.DataFrame:
    """Read a stored TSV in the shape the Agreement module expects.

    The Schema module calls the label column `tag` (the real file format),
    while `match_tokens` expects a column called `label`. Until the two modules
    use the same name, the demo renames it here.
    """
     # quoting=QUOTE_NONE: a " token is ordinary text, like in Schema S1 (read_tsv), #94.
    df = pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False, quoting=csv.QUOTE_NONE)
    return df.rename(columns={"tag": "label"})[["sentence_id", "token_index", "label"]]


def run(workspace: Path) -> int:
    workspace.mkdir(parents=True, exist_ok=True)
    # The FS module writes to ./workspace, relative to the current folder.
    os.chdir(workspace)
    print(f"Working folder: {workspace.resolve()}")

    # 1. FS: open and store every file.
    title("1. FS: can_open, store, get_path")
    ids: dict[str, str] = {}
    for name, path in FILES.items():
        if not can_open(str(path)):
            print(f"  {name}: cannot open {path}")
            return 1
        resource_id = store(str(path))
        ids[name] = resource_id
        print(f"  {name}: stored as {resource_id} -> {get_path(resource_id)}")

    # 2. Schema: check every stored copy and save the report.
    title("2. Schema: SchemaChecker (S1-S5) + write_report")
    checker = SchemaChecker()
    for name, resource_id in ids.items():
        valid = checker.check(get_path(resource_id))
        issues = checker.get_issues()
        report = write_report(
            {"valid": valid, "issues": [issue.to_dict() for issue in issues]},
            resource_id,
        )
        print(f"  {name}: {'OK, no issues' if valid else f'{len(issues)} issue(s)'}")
        for issue in issues:
            print(f"    row {issue.row}, column {issue.column}: {issue.type} - {issue.message}")
        print(f"    report: {report}")

    # 3. Agreement between annotator A and annotator B.
    title("3. Agreement: match_tokens + percentage")
    id_a, id_b = ids["annotator A"], ids["annotator B"]
    matched = match_tokens(
        read_for_agreement(get_path(id_a)),
        read_for_agreement(get_path(id_b)),
    )
    score = percentage(matched)
    disagreements = matched[matched["label_a"] != matched["label_b"]]
    print(f"  {len(matched)} tokens matched, agreement = {score}%")
    for row in disagreements.itertuples(index=False):
        print(f"    {row.sentence_id} token {row.token_index}: A={row.label_a}, B={row.label_b}")
    agreement_report = write_report(
        {
            "file_a": id_a,
            "file_b": id_b,
            "tokens": len(matched),
            "agreement": score,
            "disagreements": disagreements.to_dict(orient="records"),
        },
        id_a,
        name="agreement",
    )
    print(f"    report: {agreement_report}")

    # 4. FS: package each resource.
    title("4. FS: bundle")
    for name, resource_id in ids.items():
        zip_path = bundle(resource_id)
        with zipfile.ZipFile(zip_path) as archive:
            contents = ", ".join(sorted(archive.namelist()))
        print(f"  {name}: {zip_path} [{contents}]")

    title("Done")
    print("All three modules ran together. The sample files were not modified.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--workspace",
        type=Path,
        help="folder for the results (default: a new temporary folder)",
    )
    args = parser.parse_args(argv)
    workspace = args.workspace.resolve() if args.workspace else Path(tempfile.mkdtemp(prefix="crb-demo-"))
    return run(workspace)


if __name__ == "__main__":
    sys.exit(main())
