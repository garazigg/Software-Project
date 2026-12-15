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
4. Environment: the project asks for Python ≥ 3.12, but it also works with Python 3.10 when installed with `--ignore-requires-python` and `pandas<3`. Useful if the instructor's computer has an older Python. (Round 2: this way of installing breaks the web part on Python 3.10; see the new install steps in round 2 and in the README quick start.)

### Round 2 — 15 Dec 2026

**Environment:** same university PC (Linux, Python 3.10.12). Final code (version 1.0.0, `main` after the fixes of #92, #93 and #94), **new download in an empty folder** (`~/sp-clean`), new virtual environment, empty workspace. This was also the clean-machine test of the README quick start (Q1, #75).

Install used (the round 1 install broke the web part on Python 3.10, because `--ignore-requires-python` also let pip install FastAPI, Starlette and python-multipart versions that need Python 3.11+):

```
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install "pandas<3" fastapi uvicorn python-multipart pytest pytest-cov httpx
pip install --ignore-requires-python --no-deps -e .
pytest -q          # 166 passed
```

The 21 cases of round 1 were run again in one block, with the same test files in `~/crb-tests/`; the output was saved with `tee` to `round2.txt`.

| ID | Command | What I did | Expected | What happened | Status |
|---|---|---|---|---|---|
| C01 | `crb --help` | Show the help | Help with the 5 commands, exit 0 | Same help as round 1, exit 0 | OK |
| C02 | `crb run scripts/sample/annotator_a.tsv` | One valid file | OK, report + ZIP, exit 0 | OK, no issues, report + ZIP, exit 0 | OK |
| C03 | `crb run scripts/sample/annotator_a.tsv scripts/sample/annotator_b.tsv` | Two sample files | 80.0%, exit 0 | 80.0% of 10 tokens, 2 differences (ADJ/ADV), exit 0 | OK |
| C04 | `crb run scripts/sample/annotator_errors.tsv` | File with format errors | 3 issues, exit 1 | 3 issues (rows 8, 3, 6), report + ZIP, exit 1 | OK (note 1 still open) |
| C05 | `crb run scripts/sample/annotator_a.tsv scripts/sample/annotator_a.tsv` | Same file twice | 100.0%, exit 0 | 100.0% of 10 tokens, exit 0 | OK |
| C06 | `crb run ~/crb-tests/no_existe.tsv` | File that does not exist | Clear error, exit 2 | "Cannot open ...", exit 2 | OK |
| C07 | `crb run ~/crb-tests/notes.txt` | Not a .tsv file | Clear error, exit 2 | "Cannot open ...", exit 2 | OK |
| C08 | `crb run ~/crb-tests/empty.tsv` | Empty file | Message that the file is empty, exit 1 | "structure - The file is empty", exit 1 | OK (note 2 still open) |
| C09 | `crb run ~/crb-tests/carpeta` | Folder instead of a file | Clear error, exit 2 | "Cannot open ...", exit 2 | OK |
| C10 | `crb run scripts/sample/annotator_a.tsv ~/crb-tests/short.tsv` | Two files that cannot be compared | Clear error, exit 2, **both files still packaged** | "Token mismatch ... Both files were still checked and packaged: workspace/12546630.zip, workspace/20a2ae2e.zip", exit 2 | OK (**#93 fixed**) |
| C11 | `crb runn scripts/sample/annotator_a.tsv` | Wrong command | "invalid choice", exit 2 | "invalid choice: 'runn'", exit 2 | OK |
| C12 | `crb` | No command | Command required, exit 2 | "the following arguments are required: COMMAND", exit 2 | OK |
| C13 | `crb run "$HOME/crb-tests/con espacios/mi fichero.tsv"` | Path with spaces | OK, exit 0 | OK, no issues, exit 0 | OK |
| C14 | `crb run ~/crb-tests/windows.tsv scripts/sample/annotator_b.tsv` | Windows line endings | 80.0%, exit 0 | 80.0% of 10 tokens, exit 0 | OK |
| C15 | `crb submit` A and B | Store both files | Two ids | 3d9f81f4 and c083d985 | OK |
| C16 | `crb package 3d9f81f4` | Package before check | Error asking for check, exit 2 | "report.json is missing ... Run 'crb check 3d9f81f4' first.", exit 2 | OK |
| C17 | `crb check 3d9f81f4` | Check | OK, exit 0 | OK, no issues, exit 0 | OK |
| C18 | `crb agree 3d9f81f4 c083d985` | Agreement | 80.0%, exit 0 | 80.0% of 10 tokens, exit 0 | OK (note 3: B was not checked; still possible in the command line) |
| C19 | `crb package 3d9f81f4` | Package after check | ZIP, exit 0 | workspace/3d9f81f4.zip, exit 0 | OK |
| C20 | `crb check zzzz9999` | Unknown id | Clear error, exit 2 | "Unknown resource id 'zzzz9999'.", exit 2 | OK |
| C21 | `git status --short scripts/` | Originals unchanged after all the tests | No changes | No output | OK |

**Summary of round 2:** 21 cases, 21 OK. Bug #93 is fixed. Exit codes 0, 1 and 2 behave as documented.

**Notes after round 2:**

- Fixed since round 1: #93 (C10).
- Still open (small improvements, not bugs): note 1 (issues not sorted by row), note 2 (`row 0, column :` for the empty file), note 3 (`crb agree` does not require `crb check`; #92 fixed this in the web, not in the command line).
- Note 4 updated: use the install above on Python 3.10.

## Web page (T2)

**Tester:** Ángela Garrido (SM) · **Issue:** #68

### Round 1 — 11 Dec 2026

**Setup:** Windows, Anaconda Prompt, Python 3.13.9. `main` downloaded as ZIP, installed with `python -m pip install -e ".[dev]"`, web started with `python -m uvicorn crb.api.app:app --reload` and opened at http://127.0.0.1:8000 (Chrome; Edge for W15).

| ID | Section | What I did | Expected | What happened | Status |
|---|---|---|---|---|---|
| W01 | Dashboard | Opened the web page | 4 counters and "CRB Online" | 4 counters (0) and "CRB Online" | OK |
| W02 | Submit Resource | Uploaded `scripts/sample/annotator_a.tsv` | Success message and a Resource ID | "Resource submitted successfully", ID 939b994c | OK |
| W03 | Submit Resource | Uploaded a non-TSV file (`pyproject.toml`) after switching the file picker to "All files" | File rejected with a clear error | The file picker shows only .tsv by default; when forced, "Only TSV files are allowed." | OK |
| W04 | Schema Validation | Validated ID 939b994c | Valid, 0 issues | "Resource Valid", Total Issues: 0 | OK |
| W05 | Submit Resource | Uploaded `scripts/sample/annotator_errors.tsv` | Upload accepted (checked in the next step), new ID | "Resource submitted successfully", ID 7b3e7fb9 | OK |
| W06 | Schema Validation | Validated ID 7b3e7fb9 | Invalid, 3 issues listed | "Resource Invalid", 3 issues with row and message: row 8 empty tag, row 3 'verb' should be 'VERB', row 6 unknown label 'FOO' | OK |
| W07 | Agreement Analysis | Compared `annotator_a.tsv` with `annotator_b.tsv` | 80% | "Agreement Analysis Completed", 80% | OK |
| W08 | Agreement Analysis | Compared `annotator_a.tsv` with `annotator_errors.tsv` (3 format errors) | A warning or error about the format errors in file B | 70%, "completed successfully", no warning | Bug (#92) |
| W09 | Submit Resource | Uploaded an empty file (`vacio.tsv`, 0 bytes) | Clear error, file not stored | "vacio.tsv is empty.", not stored | OK |
| W10 | Resource Management | Opened the resource list | Every stored resource; empty file not listed | 8 resources with ID, name, size, date, Validation and Agreement; empty file not listed | OK |
| W11 | Reports & Downloads | Selected 939b994c, Load Reports, downloaded `report.json` | The validation report | `report.json`: resource 939b994c, valid: true, issues: [], time | OK |
| W12 | Reports & Downloads | Created and downloaded the ZIP of 939b994c | ZIP with the original and its reports | `annotator_a.tsv` (byte-identical to the original, same SHA-256), `metadata.json`, `report.json` | OK |
| W13 | Recent Activity | Opened Recent Activity | Latest operations, newest first | Last 10 operations (uploads, validation, both agreements, ZIP), newest first | OK |
| W14 | Agreement Analysis | Compared `annotator_a.tsv` with `src/tests/data/annotator_b.tsv` (old format, other sentences) | Clear error, no percentage | "Cannot compare …: Token mismatch between files: 10 token(s) only in A, 10 token(s) only in B." | OK |
| W15 | All sections | Opened the web in a second browser (Edge) | Same page and numbers as in Chrome | Same Dashboard: 10 resources, 2 validations, 2 agreements, 1 ZIP | OK |
| W16 | Resource Management | `crb submit scripts\sample\annotator_b.tsv` in a second terminal, then Refresh Resources | The CLI resource appears in the web | CLI: resource 8a7ab145; web: 8a7ab145 at the top, 11 resources | OK |

**Summary of round 1:** 16 cases, 15 OK, 1 bug (#92).

**Notes (not bugs, to discuss with the team):**

1. W06: the issues are not sorted by row (8, 3, 6). Same as C04 in the command line.
2. W07/W10: every agreement stores both files again with new IDs, so copies pile up in Resource Management.
3. W07/W10: the "Resource ID" shown after an agreement is the ID of file A, which looks like the ID of the agreement.
4. W10: the Resource Management table needs horizontal scroll to see the last columns (Created, Validation, Agreement).
5. W12: `metadata.json` has no checksum yet (F5, #17).
6. W13: Recent Activity shows only the last 10 operations and does not say so.
7. W14: the error names the files by their IDs, not their names; both files are stored even though the comparison failed.

### Round 2 — 15 Dec 2026

Final code (version 1.0.0, `main` after the fixes of #92, #93 and #94), new download and install, empty workspace.

| ID | Section | What I did | Expected | What happened | Status |
|---|---|---|---|---|---|
| W01 | Dashboard | Opened the web page | 4 counters at 0 and "CRB Online" | All counters at 0, "CRB Online" | OK |
| W02 | Submit Resource | Uploaded `scripts/sample/annotator_a.tsv` | Success message and a Resource ID | "Resource submitted successfully", ID 6e5a219c | OK |
| W03 | Submit Resource | Uploaded `pyproject.toml` (file picker on "All files") | File rejected with a clear error | "Only TSV files are allowed." | OK |
| W04 | Schema Validation | Validated ID 6e5a219c | Valid, 0 issues | "Resource Valid", Total Issues: 0 | OK |
| W05 | Submit Resource | Uploaded `scripts/sample/annotator_errors.tsv` | Upload accepted, new ID | "Resource submitted successfully", ID c29f03ae | OK |
| W06 | Schema Validation | Validated ID c29f03ae | Invalid, 3 issues listed | "Resource Invalid", the same 3 issues with row and message | OK |
| W07 | Agreement Analysis | Compared `annotator_a.tsv` with `annotator_b.tsv` | 80% | "Agreement Analysis Completed", 80% | OK |
| W08 | Agreement Analysis | Compared `annotator_a.tsv` with `annotator_errors.tsv` (3 format errors) | Error about the format errors, no percentage | "Agreement not computed: annotator_errors.tsv has 3 format issue(s). Check it in Schema Validation (resource 866c007f)." **#92 fixed** | OK |
| W09 | Submit Resource | Uploaded an empty file (`vacio.tsv`) | Clear error, file not stored | "vacio.tsv is empty." | OK |
| W10 | Resource Management | Opened the list, then Refresh Resources | Every stored resource; empty file not listed | 6 resources after Refresh; empty file not listed; Validation now "Available" for every file, because the agreement runs the checks first | OK |
| W11 | Reports & Downloads | Selected 6e5a219c, Load Reports | The validation report | `report.json`: valid: true, issues: [] | OK |
| W12 | Reports & Downloads | Created and downloaded the ZIP of 6e5a219c | ZIP with the original and its reports | `annotator_a.tsv` (byte-identical, same SHA-256), `metadata.json`, `report.json` | OK |
| W13 | Recent Activity | Opened Recent Activity | Latest operations, newest first | Last 10 operations, newest first, now including the automatic validations before each agreement | OK |
| W14 | Agreement Analysis | Compared `annotator_a.tsv` with `src/tests/data/annotator_b.tsv` (old format) | Clear error, no percentage | "Agreement not computed: annotator_b.tsv has 9 format issue(s)…" (the format check now comes first and the file is named) | OK |
| W15 | All sections | Opened the web in Edge | Same page and numbers as in Chrome | Same Dashboard: 10 resources, 10 validated, 2 agreements, 1 ZIP | OK |
| W16 | Resource Management | `crb submit scripts\sample\annotator_b.tsv` in a second terminal, then Refresh Resources | The CLI resource appears in the web | CLI: resource fe1adbfe; web: fe1adbfe at the top, 11 resources | OK |

**Summary of round 2:** 16 cases, 16 OK. Bug #92 is fixed.

**Notes after round 2:**

- Fixed since round 1: note 7 (the error now names the file, not only its ID).
- Still open (small improvements, not bugs): notes 1–4 and 6; note 5 (checksum in `metadata.json`) depends on F5.
- New: the Resource Management list does not refresh by itself when the section is opened; press Refresh Resources.
