# Sprint 2 plan · CLARIAH Resource Builder · Team 2

Project P4 · Software Project · Master HAP/LAP · EHU · 2026-27 · Scrum Master: Ángela Garrido · 1 December 2026

> AI use: drafted with the help of an AI assistant (Claude) and reviewed by the team.

## Sprint goal

Sprint 2 delivers **v0.2 of crb**: a Python package whose FS, Schema and Agreement modules work on annotated TSV files, each module with its own tests, and a demo script that runs them together.

- **Dates:** S06 to the review on **Friday 4 December 2026** (midterm sprint, 20% of the final mark).
- **What the review shows:** the plan is our target, not a promise. At the review we show honestly how far we got; every unfinished task stays open on the board and moves to the next sprint.
- **Delivery:** tag `v0.2` on GitHub before the review; repository, board and `docs/` updated.
- **Milestones:** our GitHub milestones are one number behind the course's sprints, so this sprint is the milestone **"Sprint 1"** on GitHub.
- **Task sheet:** owners, files, hours and LLM prompts for every task.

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
- We keep a 9 h buffer and check real hours in the task sheet on Wednesday 2 December.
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

| ID | Task | Module | Owner | File | Est. (h) |
| --- | --- | --- | --- | --- | --- |
| T1 | Set up skeleton + Issue object | Set-up | Garazi | `pyproject.toml`, `crb/`, `crb/schema/issue.py` | 3 |
| F1 | Can the file be opened? (`can_open`) | FS | Ali | `crb/fs/store.py` | 2 |
| F2 | Store the file (`store`, `get_path`) | FS | Ali | `crb/fs/store.py` | 4 |
| F3 | Write a JSON report (`write_report`) | FS | Ali | `crb/fs/report.py` | 3 |
| F4 | Make the ZIP (`bundle`) | FS | Ali | `crb/fs/bundle.py` | 3 |
| S1 | Read the TSV (`read_tsv`) | Schema | Olga | `crb/schema/checks.py` | 3 |
| S2 | Check the columns (`check_columns`) | Schema | Olga | `crb/schema/checks.py` | 3 |
| S3 | Find empty cells (`check_missing`) | Schema | Marta | `crb/schema/content_checks.py` | 2 |
| S4 | Find duplicate tokens (`check_duplicates`) | Schema | Olga | `crb/schema/checks.py` | 2 |
| S5 | Check the labels (`check_labels`) | Schema | Marta | `crb/schema/content_checks.py` | 3 |
| S6 | Run all the checks (`SchemaChecker`) | Schema | Olga | `crb/schema/checker.py` | 2 |
| A1 | Match the tokens (`match_tokens`) | Agreement | Marta | `crb/agreement/agreement.py` | 3 |
| A2 | Calculate the percentage (`percentage`) | Agreement | Marta | `crb/agreement/agreement.py` | 2 |
| A3 | Agreement between two files (`agree`) | Agreement | Marta | `crb/agreement/agreement.py` | 3 |
| T2 | Continuous integration | Set-up | Garazi | `.github/workflows/tests.yml` | 2 |
| T3 | README, CONTRIBUTING and protected main | Set-up | Garazi | `README.md`, `CONTRIBUTING.md` | 3 |
| G1 | Help FS: pairing + PR reviews | Support | Garazi | `crb/fs/` | 1 |
| G2 | Help Schema: pairing + PR reviews | Support | Garazi | `crb/schema/` | 1 |
| G3 | Help Agreement: pairing + PR reviews | Support | Garazi | `crb/agreement/` | 1 |
| G4 | Demo script: all modules together | Support | Garazi | `scripts/demo.py` | 3 |
| P1 | Sprint 2 plan and tracking | Process | Ángela | `docs/sprints/` | 4 |
| P2 | Architecture diagrams and ADR-001 | Process | Olga | `docs/architecture/`, `docs/adr/` | 4 |
| P3 | Backlog update | Process | Ángela | GitHub issues, `docs/backlog/` | 3 |
| P4 | Review preparation and risk register | Process | Ángela | `docs/review/`, `docs/risks/` | 3 |
| P5 | Sprint report and retrospective 2 | Process | Ángela | `docs/sprints/` | 3 |

## Hours per member

Every member is planned between 12 h and 14 h, under the 15 h limit. Real hours are logged in the task sheet when each task ends and reported in the sprint report.

| Member | Role | Main work | Planned (h) | Limit (h) |
| --- | --- | --- | --- | --- |
| Ali Faraz | Product Owner | FS module | 12 | 15 |
| Ángela Garrido | Scrum Master | Plan, backlog, review, report and retrospective | 13 | 15 |
| Olga Makarova | Developer | Schema module + architecture and ADR-001 | 14 | 15 |
| Marta Salvatierra | Developer | Agreement module + two schema checks | 13 | 15 |
| Garazi Garrido | Developer | Set-up, CI, docs, help to every module, demo script | 14 | 15 |
| **Total** | | | **66** | **75** |

## Order of work

Only T1 blocks the others; after it the three modules are built in parallel.

1. **First:** Garazi sets up the skeleton and the Issue object (T1), so everyone starts from the same empty functions.
2. **In parallel:** Ali builds FS (F1–F4), Olga and Marta build Schema (S1–S6), Marta builds Agreement (A1–A3). Garazi adds CI (T2) early and pairs with each member on their first branch and pull request (G1–G3).
3. **During the sprint:** stand-ups in the issue "Stand-ups Sprint 2"; real hours logged in the task sheet; hours check by the Scrum Master on Wednesday 2 December.
4. **End of the sprint:** Garazi writes the demo script (G4) once the modules are merged; Olga updates the diagrams and ADR-001 (P2); README and CONTRIBUTING are final (T3).
5. **Before the review:** review preparation (P4) and tag `v0.2`.
6. **After the review:** sprint report, retrospective 2 and the Sprint 3 plan (P5).

## Definition of done and team rules

A task is done only when all of these are true:

- The code is in a pull request that says `Closes #<issue>`.
- Another member has reviewed and approved the pull request.
- Its own tests pass in CI.
- It is merged into `main`.
- Real hours are logged in the task sheet.
- For a story: the Product Owner has accepted it.

Team rules (in `CONTRIBUTING.md`):

- One branch per task, named `<issue-number>-<short-name>`; small pull requests.
- Nobody pushes to `main` directly (protected branch).
- Olga and Marta write their schema checks in separate files (`checks.py` and `content_checks.py`), so they never edit the same file.
- Everyone reads and understands the code an AI assistant drafts before opening the pull request.
- Retrospective 1 actions still apply: every member makes at least one pull request; issues are closed, never deleted; estimated and real hours are logged for every task.

## Risks and open questions

| Risk | Mitigation | Owner |
| --- | --- | --- |
| We underestimate again (+38% in the initial sprint) | 9 h buffer; hours check on Wednesday 2 December; if over 20%, cut scope in this order: G4 demo script, A3 `agree`, P2 ADR-001 (diagrams stay) | Ángela |
| Conflicts in shared files | Each schema file has one owner; one function per task, own branch, small pull requests; Garazi helps merge | Garazi |
| No CLI this sprint, so no command for the demo | Demo with `scripts/demo.py` and the tests running; ask the teacher if this is enough | Ángela |
| Members new to GitHub get blocked | Garazi pairs with each member on their first branch and pull request | Garazi |

Open questions:

- [x] All real hours of the initial sprint are in (velocity +38%).
- [ ] Teacher: is a demo script without a CLI acceptable for the review?
- [ ] Teacher: what counts as the "provider interface" and the "evaluation number with a baseline" in our project?

The client conversations are over, so the team decided the open data points: the TSV columns are `sentence_id`, `token_index`, `token`, `label`, and the valid labels are the 17 Universal Dependencies UPOS tags.
