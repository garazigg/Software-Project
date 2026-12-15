# Data

> AI use: drafted with the help of an AI assistant (Claude) and reviewed by the team.

This folder is where you put the data files you want to run `crb` on.
**The data itself is not committed to Git**: `.gitignore` ignores everything in `data/` except this README.

## Data in the repository (made by the team)

| Files | What they are | Source | Licence |
|---|---|---|---|
| `scripts/sample/annotator_a.tsv`, `annotator_b.tsv`, `annotator_errors.tsv` | Small sample files in the 9-column format, used by the demo, the README quick start and the integration test (A vs B = 80% agreement; the errors file has 3 format issues) | Written by the team | Same as the code: MIT (see [`LICENSE`](../LICENSE)) |
| `src/tests/data/*.tsv` | Small test files for the pytest tests (valid files, files with errors, empty file, files with other tokens) | Written by the team | Same as the code: MIT |

These files are synthetic: the sentences and labels were written by the team for testing. They contain no personal data.

## Data not in the repository

| Data | What it is | Source | Licence | Used for |
|---|---|---|---|---|
| Real annotator files of our corpus | TSV files with the 9 columns (`document_id, sentence_id, token_index, token_id, form, tag, annotation_target, start, end`) and the 7 tags (`NOUN, PROPN, VERB, ADJ, ADV, OTHER, PUNCT`), annotated by two annotators | Given by the teacher of the course | Not stated by the teacher. We use the files only for this course and do not redistribute them (they are not in the repository). | Testing the modules on real files and the evaluation report (`scripts/evaluate.py`) |

To use them, copy the files into `data/` on your own computer and run, for example:

```
crb run data/FILE_A.tsv data/FILE_B.tsv
```

They stay on your computer: Git ignores them.

## Datasets in the product vision that we did not use

The product vision listed datasets recommended by the client (20 Newsgroups, Open Multilingual WordNet, Brown Corpus via NLTK).
We did **not** use them, because the teacher gave us the real annotator files (see `docs/technical-report.md`).
If someone uses them later, they must check the licence of the exact version and files first and add them to the table above (the client warned that some OMW languages and NLTK corpora have different terms; risk R-08).
