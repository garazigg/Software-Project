# Sprint 2 report · CLARIAH Resource Builder · Team 2

Project P4 · Software Project · Master HAP/LAP · EHU · 2026-27 · Scrum Master: Ángela Garrido · 9 December 2026

> AI use: drafted with the help of an AI assistant (Claude) from our repository and plan; reviewed by the team.

| | |
|---|---|
| **Sprint** | Sprint 2, midterm (GitHub milestone "Sprint 1") |
| **Dates** | 25 November to 7 December 2026 |
| **Review** | Recorded video, 7 December 2026 (about 18 min) |
| **Release** | Tag `v0.2` |
| **Plan** | [`sprint-2-plan.md`](sprint-2-plan.md) |

## 1. Sprint goal and result

**Goal:** deliver v0.2 of `crb`, a Python package whose FS, Schema and Agreement modules work on annotated TSV files, each module with its own tests, so that the CLI can join them in the next sprint.

**Result: goal met.** All 26 planned tasks are done and in `main`. The three modules work on their own, 112 tests pass in CI, and `scripts/demo.py` runs the three modules together on sample files without modifying them.

## 2. What we delivered

| Module | Tasks | Owner | Functions | Tests |
|---|---|---|---|---|
| FS | F1–F4 | Ali (F1 with Garazi's help) | `can_open`, `store`, `get_path`, `write_report`, `bundle` | `test_store.py`, `test_report.py`, `test_bundle.py` |
| Schema | S1–S6 | Olga (S1, S2, S4, S6), Marta (S3, S5) | `read_tsv`, `check_columns`, `check_missing`, `check_duplicates`, `check_labels`, `SchemaChecker` | one test file per check + `test_checker.py` |
| Agreement | A1–A3 | Marta (A1 with Garazi's help) | `match_tokens`, `percentage`, `agree` | `test_agreement.py` |
| Set-up | T1–T3, G1–G4 | Garazi | skeleton, `Issue`, CI (GitHub Actions, Python 3.12 and 3.13), README, CONTRIBUTING, demo script | `test_skeleton.py` |
| Process | P1–P6 | Ángela (P1, P3–P6), Olga (P2) | sprint plan, backlog, board, risk register, ADR-001, component and deployment diagrams | — |

Stories done: US-01 (#16), US-03 (#18), US-04 (#19), US-06 (#21), US-09 (#24), US-10 (#25); tasks T-01 (#28) and T-02 (#29).

## 3. Not delivered (moved on purpose)

These were taken out of Sprint 2 at planning, with the teacher's agreement:

- CLI and orchestrator (US-07): next sprint.
- SHA-256 checksum (US-02) and action log (US-05).
- Cohen's kappa (US-11) and the web interface (US-12).

## 4. Hours

| Member | Estimated (h) | Real (h) | Difference (h) |
|---|---|---|---|
| Ali Faraz | 12 | 13 | +1 |
| Ángela Garrido | 15 | 15.5 | +0.5 |
| Olga Makarova | 12 | 11 | −1 |
| Marta Salvatierra | 13 | 10 | −3 |
| Garazi Garrido | 14 | 13 | −1 |
| **Team** | **66** | **62.5** | **−3.5 (−5%)** |

In the initial sprint we were 38% over our estimate (59 h estimated, 81.5 h real). This sprint we planned 66 h of a 75 h capacity and finished 5% under. What helped: small tasks of 1–5 h, one owner and one file per task, and the 9 h buffer. Task-level hours are in the plan.

## 5. Problems found during the sprint

| Problem | What we did |
|---|---|
| `checker.py` was renamed to `S6 checker.py` (spaces break imports) and a duplicate `checks.py` appeared | Renamed back and the duplicate removed on 4 December; risk R-20 added |
| The FS tests imported `fs.store` instead of `crb.fs.store`, so they did not run | Imports fixed on 6 December; all tests pass |
| S3 and S5 gave wrong row numbers after blank lines (#53) | Fixed by Marta |
| S5 checked the 17 Universal Dependencies tags, but our corpus uses 7 tags (NOUN, PROPN, VERB, ADJ, ADV, OTHER, PUNCT), so every `OTHER` was a false error (#51) | Fixed by Olga on 7 December, with its tests and the demo data. This fix came after the `v0.2` tag was created <confirm: tag moved to the latest commit, or left as it is> |

## 6. Decisions taken this sprint

- **ADR-001:** one file and one function per schema check, joined by `SchemaChecker` ([`docs/adr/ADR-001.md`](../adr/ADR-001.md)).
- Pull requests not required this sprint (teacher); code uploaded directly to `main`.
- No provider interface or evaluation number with a baseline (teacher).
- S5 validates the 7 tags of our corpus, not the 17 UD tags.

## 7. Risks

The risk register was reviewed on 4 December ([`docs/risks/risks.md`](../risks/risks.md)). R-01 and R-16 were closed; R-19 (code not uploaded before the review) and R-20 (broken imports) were added. R-19 did not happen: all code was in `main` before the video.

## 8. Board at the end of the sprint

All Sprint 2 issues are closed. Open issues belong to later sprints: US-02 (#17), US-05 (#20), US-07 (#22), US-08 (#23), US-11 (#26), US-12 (#27). <confirm>
