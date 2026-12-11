# Manual tests

> AI use: drafted with the help of an AI assistant (Claude) and reviewed by the team.

Manual tests of the command line (T1, #67, Marta) and of the web page (T2, Ángela).
Status: **OK** = works as expected, **Bug (#n)** = reported as a GitHub issue with the label `bug`, **note** = small remark, not a bug.

## Command line (T1)

### Round 1 — 11 Dec 2026

**Environment:** university PC, Linux (Ubuntu, KDE), Python 3.10.12, code from `main` on 11 Dec 2026.
The project requires Python 3.12, which this PC does not have, so it was installed in a virtual environment with:

```
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install "pandas<3"
pip install --ignore-requires-python -e ".[dev]"
```

All commands below were run from the root of the repository. Exit codes were read with `echo $?` (0 = OK, 1 = format issues, 2 = usage or input error).
Test files created for these tests (outside the repository, in `~/crb-tests/`): `notes.txt` (text file), `empty.tsv` (empty file), `carpeta/` (folder), `short.tsv` (`annotator_b.tsv` without its last line), `con espacios/mi fichero.tsv` (copy of `annotator_a.tsv`), `windows.tsv` (copy of `annotator_a.tsv` with Windows line endings).

| ID | Command | What I did | Expected | What happened | Status |
|---|---|---|---|---|---|
| C01 | `crb --help` | Show the help | Help text with the 5 commands, exit 0 | Help text with submit, check, agree, package, run and the exit codes; exit 0 | OK |
| C02 | `crb run scripts/sample/annotator_a.tsv` | Run with one valid file | "OK, no issues", report + ZIP in `workspace/`, exit 0 | "OK, no issues", report.json and ZIP created, exit 0 | OK |
| C03 | `crb run scripts/sample/annotator_a.tsv scripts/sample/annotator_b.tsv` | Run with the two sample files | Both OK, agreement 80.0%, exit 0 | Both OK, 80.0% of 10 tokens, 2 differences listed (ADJ/ADV), agreement.json created, exit 0 | OK |
| C04 | `crb run scripts/sample/annotator_errors.tsv` | File with format errors | 3 issues with row, column and message; exit 1 | 3 issues (missing_value row 8, inconsistent_label row 3, unknown_label row 6), report + ZIP created, exit 1 | OK (note 1) |
| C05 | `crb run scripts/sample/annotator_a.tsv scripts/sample/annotator_a.tsv` | Same file twice | 100.0%, no differences, exit 0 | 100.0% of 10 tokens, no differences, exit 0 | OK |
| C06 | `crb run ~/crb-tests/no_existe.tsv` | File that does not exist | Clear error, no traceback, exit 2 | "Cannot open ...: it must be an existing, readable .tsv file.", exit 2 | OK |
| C07 | `crb run ~/crb-tests/notes.txt` | File that is not TSV (.txt) | Clear error, exit 2 | Same clear message, exit 2 | OK |
| C08 | `crb run ~/crb-tests/empty.tsv` | Empty .tsv file | Clear message that the file is empty, no crash | 1 issue "structure - The file is empty", report + ZIP created, exit 1 | OK (note 2) |
| C09 | `crb run ~/crb-tests/carpeta` | Folder instead of a file | Clear error, exit 2 | "Cannot open ...: it must be an existing, readable .tsv file.", exit 2 | OK |
| C10 | `crb run scripts/sample/annotator_a.tsv ~/crb-tests/short.tsv` | Two files that cannot be compared (B has one token less) | Clear error about the token mismatch, exit 2, and each file still gets its ZIP | Clear error "Token mismatch between files: 1 token(s) only in A, 0 token(s) only in B.", exit 2. Both files stored and checked (metadata.json, report.json), but **no ZIP** for either | Bug (#93) |
| C11 | `crb runn scripts/sample/annotator_a.tsv` | Wrong command name | "invalid choice" error, exit 2 | Usage + "invalid choice: 'runn' (choose from ...)", exit 2 | OK |
| C12 | `crb` | No command | Error: command required, exit 2 | Usage + "the following arguments are required: COMMAND", exit 2 | OK |
| C13 | `crb run "$HOME/crb-tests/con espacios/mi fichero.tsv"` | Path with spaces | OK, no issues, exit 0 | OK, no issues, report + ZIP, exit 0 | OK |
| C14 | `crb run ~/crb-tests/windows.tsv scripts/sample/annotator_b.tsv` | File with Windows line endings (CRLF) vs B | Both OK, 80.0%, exit 0 | Both OK, 80.0% of 10 tokens, exit 0 | OK |
| C15 | `crb submit scripts/sample/annotator_a.tsv` and `crb submit scripts/sample/annotator_b.tsv` | Store both files (step by step) | "Stored ... as resource ID", exit 0 | Stored as 52b147d2 and b368f191, exit 0 | OK |
| C16 | `crb package 52b147d2` | Package before check | Clear error asking to run check first, exit 2 | "report.json is missing for resource '52b147d2'. Run 'crb check 52b147d2' first.", exit 2 | OK |
| C17 | `crb check 52b147d2` | Check the stored file | OK, no issues, exit 0 | OK, no issues, report.json created, exit 0 | OK |
| C18 | `crb agree 52b147d2 b368f191` | Agreement between the two stored files | 80.0%, exit 0 | 80.0% of 10 tokens, 2 differences, agreement.json created, exit 0 | OK (note 3, see #92) |
| C19 | `crb package 52b147d2` | Package after check | ZIP created, exit 0 | `workspace/52b147d2.zip`, exit 0 | OK |
| C20 | `crb package A`, `crb check A`, `crb agree A B` | Unknown resource id | Clear error, exit 2 | "Unknown resource id 'A'.", exit 2 | OK |
| C21 | `git status --short scripts/` | After all the tests, check that the original sample files did not change | No changes | No output: the originals are unchanged | OK |

**Summary of round 1:** 21 cases, 20 OK, 1 bug (#93). Exit codes 0, 1 and 2 behave as documented.

**Notes (not bugs, to discuss with the team):**

1. C04: the issues are not sorted by row (8, 3, 6). Sorting them would make the output easier to read.
2. C08: the message for the empty file shows `row 0, column :` (row 0 and an empty column name). The text could be clearer, e.g. without row and column.
3. C18: `crb agree` computes the agreement even if one of the files (here B) was never checked. This is the same gap found in the web page (#92).
4. Environment: the project asks for Python ≥ 3.12, but it also works with Python 3.10 when installed with `--ignore-requires-python` and `pandas<3`. Useful if the instructor's computer has an older Python.

### Round 2 — 14 Dec 2026

_To do after the last code changes (checksum and log). Repeat C01–C21 and check that #93 is fixed._

| ID | Command | What I did | Expected | What happened | Status |
|---|---|---|---|---|---|

## Web page (T2)

_Ángela: W01, W02, …_

| ID | Command | What I did | Expected | What happened | Status |
|---|---|---|---|---|---|
