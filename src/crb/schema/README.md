# schema — Schema module

Checks that an annotated TSV file is correct. Every problem found is an `Issue`.

**Expected columns:** `sentence_id`, `token_index`, `token`, `label` (one token per row).
**Owners:** Olga and Marta · **Reviews:** Garazi (G2)

## Files

| File | What it does | Tasks | Owner | Tests |
|---|---|---|---|---|
| `issue.py` | `Issue(row, column, type, message)` + `to_dict()`. **Already done.** | T1 | Garazi | `tests/test_skeleton.py` |
| `checks.py` | One independent function per check | S1–S5 | Olga, Marta | `tests/test_checks.py` |
| `checker.py` | `SchemaChecker`: runs all the checks | S6 | Olga | `tests/test_checker.py` |

> ⚠️ `checks.py` is **shared**. Each person only fills in the body of their own function, in their own branch and small pull request, so there are no merge conflicts.

## Rows
The header is row 1; the first data row is row 2.

## What to build

### S1 · `read_tsv(path) -> tuple[DataFrame | None, list[Issue]]` — Olga
Read with `pandas.read_csv(path, sep="\t", dtype=str, keep_default_na=False)`.
OK → `(df, [])`. If pandas fails (`ParserError`, `UnicodeDecodeError`, `EmptyDataError`) → `(None, [Issue(0, "", "structure", <reason>)])`.
Test files: `tests/data/valid.tsv` and `tests/data/broken.tsv`.

**Added during implementation (compared to the plan above):**
- `quoting=csv.QUOTE_NONE`: a `"` token is read as a normal character. Without it, a `"` swallowed
  the next lines without any error (5 rows were read as 3).
- A first pass with `csv.reader` counts the fields on every line. pandas alone does not report
  a line with too few fields (it fills the gap with an empty cell).
- Structure problems give the real line number in the file, not row 0:
  `Issue(<line>, "", "structure", "expected 9 fields, found 10")`, one Issue per wrong line.
- Blank lines between sentences are skipped, but counted in the line numbers.
- The returned DataFrame has an extra column `_line`: the real line number of each row in the file.
  The other checks can use it for their row numbers (see the issue on row numbers).
  `_line` exists only in the DataFrame and is never written to a file.
- File: `src/crb/schema/checks_S1.py`. Tests: `test/test_checks_S1.py` (6 tests).
  Extra test files: `short_row.tsv` (missing field), `quotes.tsv` (`"` tokens), `empty.tsv`.

### S2 · `check_columns(df) -> list[Issue]` — Olga
`EXPECTED_COLUMNS = ["sentence_id", "token_index", "token", "label"]`.
One `column_name` Issue (row 1) per missing or unexpected column; one `column_format` Issue per row where `token_index` is not a whole number.

**Added during implementation (compared to the plan above):**
- `EXPECTED_COLUMNS` now has the 9 columns of the real annotator files:
  `document_id, sentence_id, token_index, token_id, form, tag, annotation_target, start, end`
  (the plan had 4: `sentence_id, token_index, token, label`).
- `token_index` must be a positive whole number (1, 2, 3 ...), not just a whole number: `0`, `01`, `1.0`, `-1` are reported.
- Format checks for more number columns (`column_format`):
  - `annotation_target`: `0` or `1`
  - `start`, `end`: whole number, 0 or more
- New check: `end` must be greater than `start` (only where both have a valid format).
- Row numbers come from the `_line` column added by `read_tsv` (S1), so they are correct after blank lines.
- Empty cells are skipped here (reported by S3 `check_missing`); the order of `token_index` inside a sentence is checked in S4.
- S2 does not stop after a column problem: all problems are reported in one run. S6 decides whether to run S3–S5 (it stops if an expected column is missing).

### S3 · `check_missing(df) -> list[Issue]` — Marta
One `missing_value` Issue ("Empty cell") per cell that is `""` or only spaces. Use pandas operations, not a loop over every cell.

### S4 · `check_duplicates(df) -> list[Issue]` — Olga
Inside each sentence, `token_index` must not repeat. One `duplicate_token` Issue per repeat, using `df.duplicated(subset=["sentence_id", "token_index"])`.

**Added during implementation (compared to the plan above):**
- New check, repeated whole row: one `duplicate_row` Issue when every column (all except `_line`) repeats an earlier row, e.g. `row repeats line 3`. A copied row is reported only once and is left out of the next checks. Rows with only empty cells are skipped (S3).
- New check, repeated `token_id` in the whole file: one `duplicate_token` Issue per repeat.
- New check, order of `token_index` in each sentence: it starts with 1 and goes up by 1. One `token_order` Issue where the order breaks (`1, 2, 4, 5` → one Issue on 4); sentences with an empty or wrongly written `token_index` are not order-checked (S2/S3 report that cell).
- Messages give the line of the first occurrence, e.g. `token_index 2 repeated in sentence s0001 (first on line 3)`.
- Row numbers come from the `_line` column added by `read_tsv` (S1).
- Empty cells are skipped (S3 reports them); a repeated row is not reported again as an order problem.
- Uses `POSITIVE_WHOLE_NUMBER` and `HELPER_COLUMNS` from `checks_S2.py`.
- Not checked: a sentence split into parts (s0001, s0002, then s0001 again).

### S5 · `check_labels(df) -> list[Issue]` — Marta
`VALID_LABELS` = the 17 Universal Dependencies UPOS tags (ADJ, ADP, ADV, AUX, CCONJ, DET, INTJ, NOUN, NUM, PART, PRON, PROPN, PUNCT, SCONJ, SYM, VERB, X), to be confirmed with the client.
- Valid after `.strip().upper()` (e.g. `adj`) → `inconsistent_label`, saying the expected label.
- Otherwise (e.g. `FOO`) → `unknown_label`.
- Empty labels are skipped (S3 already reports them).

### S6 · `SchemaChecker` (`checker.py`) — Olga
Only combines the functions of `checks.py` (imports them, does not rewrite them).
- `check(path) -> bool`: empties the list, calls `read_tsv`; if `df` is `None`, keeps its issues and returns `False`; otherwise adds the issues of the four checks and returns `True` if there are none.
- `get_issues() -> list[Issue]`: returns a copy of the list (empty = OK).
Tests replace the five functions with `monkeypatch`, so they do not depend on them.

**Added during implementation (compared to the plan above):**
- Imports come from `checks_S1.py` … `checks_S5.py` (there is no shared `checks.py`); `EXPECTED_COLUMNS` comes from `checks_S2.py`.
- New stop rule after S2: if an expected column is missing, `check()` returns `False` without running S3–S5 (they need that column). Only an unexpected column → S3–S5 still run.
- S3, S4 and S5 never stop the run: all three always run, and all issues are reported in one go.
- `check()` and `get_issues()` are two separate calls: `check()` gives only `True`/`False`; the Orchestrator calls `get_issues()` to get the list for the report.
- The file must exist: this is checked before S6 by the fs module (`can_open`); `read_tsv` does not check it.
