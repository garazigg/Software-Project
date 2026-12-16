# Sprint 3 report · CLARIAH Resource Builder · Team 2

Project P4 · Software Project · Master HAP/LAP · EHU · 2026-27 · Scrum Master: Ángela Garrido · 16 December 2026

> AI use: drafted with the help of an AI assistant (Claude) from our repository, plan and documents; reviewed by the team.

| | |
|---|---|
| **Sprint** | Sprint 3, final (GitHub milestone "Sprint 2") |
| **Dates** | 9 to 16 December 2026 |
| **Review** | Final presentation and live demo, 16 December 2026 |
| **Release** | Tag `v1.0`, created on the last commit of the sprint |
| **Plan** | [`sprint-3-plan.md`](sprint-3-plan.md) |

## 1. Sprint goal and result

**Goal:** deliver v1.0 of `crb`: the `crb` command and the web page run FS → Schema → Agreement → ZIP on one or two annotated TSV files; an instructor installs and runs it from the README in ten minutes; the repository contains every document of the final delivery.

**Result:** goal met. The command line and the web work on the sample files (80% agreement); every original is stored with its SHA-256 checksum and every action is logged; 174 tests pass with 97% coverage; two rounds of manual tests were done; and the documents of the final delivery are in the repository. The checksum (F5) and the log (F6) arrived on the last day (15–16 December), after a broken upload that the team caught and fixed the same night.

## 2. What we delivered

| Area | Tasks | Owner | Result | Evidence |
|---|---|---|---|---|
| Command line, Orchestrator, Facade, web | Already done (9 Dec) | Garazi | `crb run / submit / check / agree / package`; web page with FastAPI | `src/crb/main/`, `src/crb/api/`, PR #58, #59 |
| Checksum and action log | F5, F6 | Ali | SHA-256 of every original in `metadata.json`; every action (submit, check, agree, package) in `log.jsonl`, inside the ZIP; with tests | `fs/store.py`, `fs/log.py`, `src/tests/test_log.py` |
| Code review and fixes | R1 | Garazi | Bugs #92, #93 and #94 fixed, each with a test; web uploads limited to 10 MB | commits of 15 Dec |
| Integration test | M4 | Marta | Sample files: 80%, ZIP contents, originals unchanged | `src/tests/test_integration.py` |
| Manual tests | T1, T2 | Marta, Ángela | Command line: round 1 20/21 OK, round 2 21/21 OK. Web: round 1 15/16 OK, round 2 16/16 OK | `docs/testing/manual-tests.md` |
| CI and release | C1 | Olga | CI fails under 90% coverage; release workflow on tag; version 1.0.0 | `.github/workflows/`, `pyproject.toml` |
| Quick start | Q1 | Marta | 10-minute quick start for the instructor, tested on a clean folder | `README.md` |
| Course documents | D1, D2, D3 | Marta | `data/README.md` with sources and terms of use; `.env.example`; `AGENTS.md`; `CONTRIBUTING.md` with our workflow; MIT `LICENSE` and the licences of the dependencies | repository root, `data/` |
| Reports and diagrams | D5, D6, D7, D8 | Olga | Technical report, final UML diagrams, evaluation report with baseline, module READMEs | `docs/`, `docs/uml/`, `src/crb/*/README.md` |
| Traceability and milestones | B1, B2 | Ali | Requirement → story → test, with client acceptance; "Future work" milestone and milestone names updated | `docs/backlog/product-backlog.md`, `docs/board/board.md` |
| Demo | G1 | Garazi | Demo script for the command line and the web; no fallback video (not needed, agreed by the team) | `docs/sprints/demo-script.md` |
| Process | P1–P5 | Ángela | Plan, one issue per task, risk register (start and end), retrospective 2 (PDF), speaker script and slides, this report and retrospective 3 | `docs/sprints/`, `docs/risks/risks.md` |
| Release note | D4 | Ali | What v1.0 does and its limitations | `docs/release-note.md` |

Quality numbers: **174 tests** pass, **97% coverage** (minimum 90%); `scripts/evaluate.py` gives every number of the evaluation report from one command.

## 3. Not delivered (Future work)

| What | Why |
|---|---|
| Cohen's kappa (US-11, #26) | Moved at planning, agreed with the Product Owner |
| Metadata forms, format and submitter fields | Out of scope since Meeting 5 with the client |
| Documentation website | Not needed; the README and `docs/` are the documentation (plan decision) |

## 4. Hours

| Member | Estimated (h) | Real (h) | Difference (h) |
|---|---|---|---|
| Ali Faraz | 14 | 13 | −1 |
| Ángela Garrido | 14.5 | 16.5 | +2 |
| Olga Makarova | 13 | 10.5 | −2.5 |
| Marta Salvatierra | 14 | 9.5 | −4.5 |
| Garazi Garrido | 8 | 5 (+ 6 already done = 11) | −3 |
| **Team** | **63.5** | **54.5** | **−9 (−14%)** |

With Garazi's work already done before planning, the team used 60.5 h of the 75 h available (5 × 15 h). Initial sprint: +38% over the estimate; Sprint 2: −5%; Sprint 3: −14%. This time we overestimated: most tasks were documents and tests on code that already worked. Coordination took more than planned (Scrum Master +2 h), because many tasks depended on each other. Task-level hours are in the plan.

## 5. Problems found during the sprint

| Problem | What we did |
|---|---|
| The deadline moved from 17 to 16 December | Calendar re-planned one day earlier; due date set on the milestone so every issue showed it |
| Code planned for 13 December arrived on 15 December, the checksum and the log on the night of 15 December | Followed up with the team; the plan's cut order was ready (F6, then F5, then D4), but in the end nothing had to be cut |
| On the night of 15 December, an upload of the log broke the tool (wrong indentation and code pasted with chat formatting) | Caught by running the tests and `crb run`; fixed the same night, before the tag |
| Tasks depended on each other (tests on code, evaluation report on the baseline, technical report on the checksum and log, slides on the script) | The Scrum Master tracked the dependencies and told each person when they could go on; new risk R-27 |
| The web computed the agreement on files with format errors (#92) | Found in the web manual tests; fixed with a test; checked in round 2 |
| `crb run` made no ZIP when two files could not be compared (#93) | Found in the command-line manual tests; fixed with a test; checked in round 2 |
| Quote tokens (`"`) were misread in the agreement step (#94) | Fixed with a test |
| The tag `v1.0.0` was created on 13 December, before the last fixes | Deleted; the final tag `v1.0` was created on the last commit, after the last fix (risk R-25) |
| One change was uploaded with a pull request (#96), although we upload directly to `main` | Documented as an exception in `CONTRIBUTING.md` |

## 6. Decisions taken this sprint

- No pull requests: everything directly to `main` (teacher's decision); `CONTRIBUTING.md` describes the workflow.
- No documentation website and no profiling (teacher).
- MIT licence for our code, after checking that all dependencies have permissive licences (MIT, BSD-3-Clause, Apache-2.0).

## 7. Risks

The risk register was reviewed at the start (9 December) and at the end (15 December) of the sprint ([`docs/risks/risks.md`](../risks/risks.md)). R-08, R-10, R-12, R-23 and R-24 were mitigated; R-19, R-21 and R-25 happened, and what we did is recorded; R-26 (missing deliverables) and R-27 (dependencies between tasks) were added.

## 8. Board at the end of the sprint

All Sprint 3 issues are closed. Only Cohen's kappa (US-11, #26) stays open, in the "Future work" milestone.
