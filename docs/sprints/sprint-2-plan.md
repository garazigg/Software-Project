# Sprint 2 plan · CLARIAH Resource Builder · Team 2

Project P4 · Software Project · Master HAP/LAP · EHU · 2026-27 · Scrum Master: Ángela Garrido · 1 December 2026 (updated 6 December 2026)

> AI use: drafted with the help of an AI assistant (Claude) and reviewed by the team.

## Sprint goal

Sprint 2 delivers **v0.2 of crb**: a Python package whose FS, Schema and Agreement modules work on annotated TSV files, each module with its own tests, so that the CLI can join them in the next sprint.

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

This sprint builds the three core modules separately, each with one responsibility and its own tests; the main module (CLI and orchestrator) comes next sprint and will join them.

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
| T1 | Set up skeleton + Issue object | Set-up | Garazi | `pyproject.toml`, `src/crb/`, `schema/issue.py` | 3 | 3 | 0 |
| F1 | Can the file be opened? (`can_open`) | FS | Ali (with Garazi's help, G1) | `fs/store.py` | 2 | 2 | 0 |
| F2 | Store the file (`store`, `get_path`) | FS | Ali | `fs/store.py` | 4 | 4 | 0 |
| F3 | Write a JSON report (`write_report`) | FS | Ali | `fs/report.py` | 3 | 3 | 0 |
| F4 | Make the ZIP (`bundle`) | FS | Ali | `fs/bundle.py` | 3 | 4 | +1 |
| S1 | Read the TSV (`read_tsv`) | Schema | Olga | `schema/checks_S1.py` | 3 | 3 | 0 |
| S2 | Check the columns (`check_columns`) | Schema | Olga | `schema/checks_S2.py` | 3 | 3 | 0 |
| S3 | Find empty cells (`check_missing`) | Schema | Marta | `schema/checks_S3.py` | 2 | 2 | 0 |
| S4 | Find duplicate tokens (`check_duplicates`) | Schema | Olga | `schema/checks_S4.py` | 2 | 2.5 | +0.5 |
| S5 | Check the labels (`check_labels`) | Schema | Marta | `schema/checks_S5.py` | 3 | 2 | -1 |
| S6 | Run all the checks (`SchemaChecker`) | Schema | Olga | `schema/checker.py` | 2 | 1.5 | -0.5 |
| A1 | Match the tokens (`match_tokens`) | Agreement | Marta (with Garazi's help, G3) | `agreement/agreement.py` | 3 | 2 | -1 |
| A2 | Calculate the percentage (`percentage`) | Agreement | Marta | `agreement/agreement.py` | 2 | 2 | 0 |
| A3 | Agreement between two files (`agree`) | Agreement | Marta | `agreement/agreement.py` | 3 | 2 | -1 |
| T2 | Continuous integration | Set-up | Garazi | `.github/workflows/tests.yml` | 2 | 2 | 0 |
| T3 | README and CONTRIBUTING | Set-up | Garazi | `README.md`, `CONTRIBUTING.md` | 3 | 1 | -2 |
| G1 | Help FS: pairing + reviews | Support | Garazi | `fs/` | 1 | 1 | 0 |
| G2 | Help Schema: pairing + reviews | Support | Garazi | `schema/` | 1 | 1 | 0 |
| G3 | Help Agreement: pairing + reviews | Support | Garazi | `agreement/` | 1 | 1 | 0 |
| G4 | Demo script: all modules together | Support | Garazi | `scripts/demo.py` | 3 | 2 | -1 |
| P1 | Sprint 2 plan and tracking | Process | Ángela | `docs/sprints/` | 4 | 5 | +1 |
| P2 | Architecture diagrams | Process | Olga | `docs/uml/` | 2 | 1 | -1 |
| P3 | Backlog update | Process | Ángela | GitHub issues, `docs/backlog/` | 3 | 3 | 0 |
| P4 | Review video preparation and risk register | Process | Ángela | `docs/sprints/`, `docs/risks/` | 3 | 3 | 0 |
| P5 | Sprint report and retrospective 2 | Process | Ángela | `docs/sprints/` | 3 | 3 | 0 |
| P6 | ADR-001 | Process | Ángela | `docs/adr/ADR-001.md` | 2 | 1.5 | -0.5 |

## Hours per member

Every member is planned between 12 h and 15 h, within the 15 h limit. The Real (h) column is the sum of each member's real hours in the Tasks table.

| Member | Role | Main work | Estimated (h) | Real (h) | Difference (h) |
| --- | --- | --- | --- | --- | --- |
| Ali Faraz | Product Owner | FS module | 12 | 13 | +1 |
| Ángela Garrido | Scrum Master | Plan, backlog, review, report, retrospective and ADR-001 | 15 | 15.5 | +0.5 |
| Olga Makarova | Developer | Schema module + architecture diagrams | 12 | 11 | -1 |
| Marta Salvatierra | Developer | Agreement module + two schema checks | 13 | 10 | -3 |
| Garazi Garrido | Developer | Set-up, CI, docs, help to every module, demo script | 14 | 13 | -1 |
| **Total** | | | **66** | **62.5** | **-3.5** |

## Order of work

Only T1 blocks the others; after it the three modules are built in parallel.

1. **First:** Garazi sets up the skeleton and the Issue object (T1), so everyone starts from the same empty functions.
2. **In parallel:** Ali builds FS (F1–F4), Olga and Marta build Schema (S1–S6), Marta builds Agreement (A1–A3). Garazi adds CI (T2) and helps each member (G1–G3).
3. **During the sprint:** stand-ups in the issue "Stand-ups Sprint 2" (Tuesday 1 and Wednesday 2 December, in class); real hours logged; hours check by the Scrum Master on Wednesday 2 December.
4. **End of the sprint:** Garazi writes the demo script (G4); Olga updates the diagrams (P2); Ángela writes ADR-001 (P6); README and CONTRIBUTING are final (T3).
5. **Before handing in the video:** video preparation (P4) and tag `v0.2`.
6. **After the video:** sprint report, retrospective 2 and the Sprint 3 plan (P5).

## Definition of done and team rules

A task is done only when all of these are true:

- The code is in `main`, in the file given in the Tasks table.
- Its own tests pass.
- Real hours are filled in the Tasks table.
- For a story: the Product Owner has accepted it.

Team rules:

- This sprint we upload directly to `main`: the teacher told us that pull requests are not needed in this sprint.
- Each schema check has its own file (`checks_S1.py` to `checks_S5.py`), so nobody edits the same file as someone else.
- Everyone reads and understands the code an AI assistant drafts before uploading it.
- Retrospective 1 actions still apply: issues are closed, never deleted; estimated and real hours are logged for every task.

## Risks and open questions

| Risk | Mitigation | Owner |
| --- | --- | --- |
| We underestimate again (+38% in the initial sprint) | 9 h buffer; hours check on Wednesday 2 December; if over 20%, cut scope in this order: G4 demo script, A3 `agree`, P6 ADR-001 | Ángela |
| Two people edit the same file | Each check has its own file and one owner; Garazi helps when two people need the same file | Garazi |
| No CLI this sprint, so no command for the demo | The CLI is planned for the next sprint; in the video we show the modules working through their tests | Ángela |
| Members new to GitHub get blocked | Garazi helps each member upload their first files | Garazi |

Open questions (all settled):

- [x] All real hours of the initial sprint are in (velocity +38%).
- [x] Pull requests: not needed this sprint (teacher).
- [x] CLI: not in this sprint; this sprint builds the modules and their tests, and the CLI comes next (teacher).
- [x] Provider interface and evaluation number with a baseline: not needed for our project (teacher).

The client conversations are over, so the team decided the open data points: the TSV columns are `sentence_id`, `token_index`, `token`, `label`, and the valid labels are the 17 Universal Dependencies UPOS tags.
