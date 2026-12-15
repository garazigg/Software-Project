# Evaluation report

> AI use: drafted with the help of an AI assistant (Claude) and reviewed by the team.

## 1. What we evaluate and how

This report gives the numbers for `crb` version 1.0.0: how many problems the
Schema checks (S1–S5) find in each file, and how much two annotators agree.

All numbers come from one command, run from the repository root:

```
python scripts/evaluate.py [file_A file_B ...]
```

The numbers in this report come from:

```
python scripts/evaluate.py data/annotator_04.tsv data/annotator_01.tsv data/annotator_02.tsv data/annotator_03.tsv
```

(The corpus files are kept in `data/`, which is not in Git.)

The script first computes the baseline (what you get without `crb`), then runs
the full `crb` workflow (submit → check → agreement → package) on the sample
files in `scripts/sample/` and on the corpus files given as arguments. Corpus files are given in pairs: two annotations of the same text.
Everything is written to a temporary folder, so the input files and the
repository are never changed.

Data used for this report:

- **Sample files** (`scripts/sample/`): `annotator_a.tsv` and `annotator_b.tsv`
  (two annotations of the same text) and `annotator_errors.tsv` (a file with
  errors on purpose).
- **Real corpus files**: four annotations by four annotators, evaluated as two
  pairs: `annotator_04.tsv` + `annotator_01.tsv`, and `annotator_02.tsv` +
  `annotator_03.tsv`.

## 2. Baseline

The baseline answers the question "how much does `crb` add?". It is computed by
the same script, on the same files (method by Garazi, #79):

- **Naive check**: the simple check people do without `crb`, "does the file
  open as a table?" (`pandas.read_csv`). It counts a problem only when the file
  cannot be read at all, so it cannot see wrong labels, empty cells, duplicates
  or wrong token order.
- **Chance agreement**: the agreement two annotators would reach by luck, if
  each one picked labels at random with the same label frequencies they really
  used (sum over labels of p_A(label) × p_B(label)). The real agreement must be
  clearly above it to mean anything.

| File | Naive check | crb issues | Chance agreement % | crb agreement % |
|---|---:|---:|---:|---:|
| annotator_a.tsv | 0 | 0 | 16.0 | 80.0 |
| annotator_b.tsv | 0 | 0 | 16.0 | 80.0 |
| annotator_errors.tsv | 0 | 3 | – | – |
| annotator_04.tsv | 0 | 0 | 22.8 | 87.1 |
| annotator_01.tsv | 0 | 0 | 22.8 | 87.1 |
| annotator_02.tsv | 0 | 0 | 22.6 | 89.4 |
| annotator_03.tsv | 0 | 0 | 22.6 | 89.4 |

- On the file with errors, the naive check finds **0** problems and `crb`
  finds **3** (one empty cell, two wrong labels). Opening the file as a table
  is not enough to see them.
- The real agreement is far above chance: **80.0 %** against **16.0 %** on the
  sample pair, and **87.1 %** against **22.8 %** and **89.4 %** against
  **22.6 %** on the two real corpus pairs. The
  agreement is far from what luck alone would give.

## 3. Final numbers

Number of issues found by each check, and agreement between the two annotators.
"–" means that agreement was not computed: `crb` only compares two files when
both pass all checks, and a single file has nothing to compare with.

| File | S1 | S2 | S3 | S4 | S5 | Other | Agreement % |
|---|---:|---:|---:|---:|---:|---:|---:|
| annotator_a.tsv | 0 | 0 | 0 | 0 | 0 | 0 | 80.0 |
| annotator_b.tsv | 0 | 0 | 0 | 0 | 0 | 0 | 80.0 |
| annotator_errors.tsv | 0 | 0 | 1 | 0 | 2 | 0 | – |
| annotator_04.tsv | 0 | 0 | 0 | 0 | 0 | 0 | 87.1 |
| annotator_01.tsv | 0 | 0 | 0 | 0 | 0 | 0 | 87.1 |
| annotator_02.tsv | 0 | 0 | 0 | 0 | 0 | 0 | 89.4 |
| annotator_03.tsv | 0 | 0 | 0 | 0 | 0 | 0 | 89.4 |

What each check looks for:

- **S1**: the file can be read (not empty, UTF-8, same number of fields in every row).
- **S2**: the 9 expected columns, and the right format in each column.
- **S3**: empty cells.
- **S4**: duplicate rows or tokens, and token order inside a sentence.
- **S5**: labels in the column `tag` (the 7 tags NOUN, PROPN, VERB, ADJ, ADV, OTHER, PUNCT).
- **Other**: any issue type that is not linked to a check (none were found).

## 4. Error analysis

We separate two kinds of failures: problems in the **annotation** (linguistic)
and problems with the **file or the program** (engineering). Empty cells,
duplicates and token order (S3, S4) are data problems and are counted apart.

| Kind | What | Count |
|---|---|---:|
| Linguistic | Wrong labels (S5) | 2 |
| Linguistic | Tokens where the two annotators disagree | 1135 |
| Engineering | File structure or columns (S1, S2) | 0 |
| Engineering | Runs that stopped (file not readable, crash) | 0 |
| Data | Empty cells (S3), duplicates and token order (S4) | 1 |

**Linguistic failures.** All wrong labels (2) are in `annotator_errors.tsv`,
the sample file made with errors on purpose. The real corpus files have no
wrong labels: every tag is one of the 7 valid tags.

Disagreement between annotators is the main linguistic result. On the real
corpus, the pair 04 + 01 agrees on 87.1 % of the tokens (621 tokens differ)
and the pair 02 + 03 on 89.4 % (512 tokens differ). On the sample pair the
annotators agree on 80.0 % (2 tokens differ). The 1135 tokens in the table are
the three pairs together.

**Engineering failures.** None. Every file could be read, had the 9 expected
columns in the right format, and no run stopped or crashed.

**Data problems.** One empty cell, in `annotator_errors.tsv`. The real corpus
files have no empty cells, duplicates or token-order problems.

**Summary.** The checks find every error that was put into the sample file on
purpose (3 problems, where the naive check finds none), and find no format problem in the real corpus files. The real
corpus files are clean; the only real difference is between the annotators
(87.1 % and 89.4 % agreement, against about 23 % by chance). No engineering failure was found.

## 5. Limitations

- The four corpus files are evaluated as two pairs (04 + 01, 02 + 03). The
  other possible pairs (for example 01 + 02) are not shown.
- Agreement is only computed when both files pass all checks. A file with even
  one issue gives no agreement number until it is fixed.
- A file with issues is still packaged (ZIP) together with its report.
