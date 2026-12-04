# Sprint 2 plan · CLARIAH Resource Builder · Team 2

Project P4 · Software Project · Master HAP/LAP · EHU · 2026-27 · Scrum Master: Ángela Garrido · 1 December 2026 (updated 4 December 2026)

> AI use: drafted with the help of an AI assistant (Claude) and reviewed by the team.

## Sprint goal

Sprint 2 delivers **v0.2 of crb**: a Python package whose FS, Schema and Agreement modules work on annotated TSV files, each module with its own tests, and a demo script that runs them together.

- **Dates:** S06 to the review, a **recorded video on the weekend of 5–6 December 2026** (midterm sprint, 20% of the final mark).
- **What the review shows:** the plan is our target, not a promise. In the video we show honestly how far we got; every unfinished task stays open on the board and moves to the next sprint.
- **Delivery:** tag `v0.2` on GitHub before the video is handed in; repository, board and `docs/` updated.
- **Milestones:** our GitHub milestones are one number behind the course's sprints, so this sprint is the milestone **"Sprint 1"** on GitHub.

## Capacity and velocity

We plan **66 h of 75 h** (5 members × 15 h), leaving 9 h for unexpected work, because in the initial sprint we took about **38% longer** than we estimated.

| Member | Initial sprint estimated (h) | Initial sprint real (h) | Difference |
| --- | --- | --- | --- |
| Ali Faraz | 14 | 17.5 | +25% |
| Ángela Garrido | 10 | 16 | +60% |
| Olga Makarova | 12 | 17 | +42% |
| Marta Salvatierra | 9 | 10.5 | +17% |
| Garazi Garrido | 14 | 20.5 | +46% |
| **Whole team** | **59** | **81.5** | **+38%** |

Source: hours table in [`initial-sprint-backlog.md`](initial-sprint-backlog.md).

What we do with this velocity:

- Sprint 2 estimates assume that we use AI assistants to draft code, and include reading, understanding and testing it.
- We keep a 9 h buffer and check real hours on Wednesday 2 December.
- If real hours run more than 20% over, we cut scope in the order given under Risks.

## Scope

This sprint builds the three core modules separately, each with one responsibility; the main module (CLI and orchestrator) comes next sprint.

**In this sprint**

- **FS module:** check that a file can be opened, keep a read-only copy (the original is never touched) with its metadata, write JSON reports, make the ZIP.
- **Schema module:** check TSV files: structure, column names and format, empty cells, duplicate tokens, valid labels.
- **Agreement module:** match the tokens of two files by `sentence_id` + `token_index` and return the percentage of agreement.
- **Set-up:** package skeleton, CI, README and CONTRIBUTING, and a demo script that runs the modules together.

**Moved to a later sprint**

- Main module: CLI and orchestrator (US-07).
- SHA-256 checksum of the original (US-02, CR-02).
- Log of every action (US-05, CR-08).
- Cohen's kappa (US-11) and the web interface (US-12).

**Decisions taken in class (S07, 23–25 November)**

- Input files are **TSV**, one token per row, with the columns `sentence_id`, `token_index`, `token`, `label`; valid labels are the 17 Universal Dependencies UPOS tags.
- Reports are **JSON only** (no PDF).
- **No user name** in the metadata.
- Agreement: tokens matched by `sentence_id` + `token_index`; only the `label` column is compared; files with a token in only one of them are not comparable; output is one number, the percentage.

## Tasks

Each task is one function with one responsibility and its own tests, so every member can work without waiting for the others.
**Each member fills in the Real (h) and Difference (h) of their own tasks when the task is finished.** All files are under `src/crb/`.

| ID | Task | Module | Owner | File | Estimated (h) | Real (h) | Difference (h) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T1 | Set up skeleton + Issue object | Set-up | Garazi | `pyproject.toml`, `src/crb/`,
