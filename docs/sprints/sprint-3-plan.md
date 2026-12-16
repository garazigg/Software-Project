# Sprint 3 plan · CLARIAH Resource Builder · Team 2

Project P4 · Software Project · Master HAP/LAP · EHU · 2026-27 · Scrum Master: Ángela Garrido · 9 December 2026

> AI use: drafted with the help of an AI assistant (Claude) and reviewed by the team.

## Sprint goal

Sprint 3 delivers **v1.0 of crb**: the `crb` command and the web page run FS → Schema → Agreement → ZIP on one or two annotated TSV files. An instructor installs and runs it from the README in ten minutes, and the repository contains every document of the final delivery.

- **Dates:** 9 December to **Wednesday 16 December 2026**, the day of the final presentation (final sprint, 50% of the final mark). Everything must be ready before the presentation: hard deadline, no late submission.
- **Delivery:** tag `v1.0` on GitHub, created after the last fix (evening of 15 December, or 16 December before the presentation if a last fix is needed); links pasted in the eGela assignment; slides and demo script uploaded before our slot.
- **Defence (16 December):** 20 minutes: presentation (~10 min, every member speaks), live demo (5 min) and client acceptance and individual questions (5 min).
- **Milestones:** our GitHub milestones are one number behind the course's sprints, so this sprint is the milestone **"Sprint 2"** on GitHub. Documents use the course's names (`sprint-3-plan`, `retrospective-3`, …).

## Already done (9 December, before the tasks below)

This work is in `main` and is **not** a task of this plan. Garazi fills in her real hours here; they count towards her 15 h.

| Done | Story | Who | Files | Evidence | Real (h) |
| --- | --- | --- | --- | --- | --- |
| Orchestrator (Runner), Facade and interfaces | US-07, US-08 | Garazi | `src/crb/main/orchestrator.py`, `facade.py`, `interfaces.py` | PR #58; `test_orchestrator.py`, `test_facade.py` | 2 |
| Command line: `crb run FILE [FILE_B]`, `crb submit / check / agree / package`; exit codes 0 / 1 / 2 | US-07 | Garazi | `src/crb/main/cli.py` | PR #58; `test_cli.py` | 2 |
| Web interface (FastAPI + web page) on the same Runner | US-12 | Garazi | `src/crb/api/` | PR #59; `test_api.py` | 1 |
| README: install, command line, web interface, TSV with 9 columns and 7 labels; README of `main` | Task | Garazi | `README.md`, `src/crb/main/README.md` | PR #61 | 0.5 |
| Usage guide for the command line and the web (with Windows commands) | Task | Garazi | `docs/usage.md` | commit of 9 December | 0.5 |

With the sample files (`scripts/sample/annotator_a.tsv` + `annotator_b.tsv`), `crb run` gives **80%** agreement and puts `agreement.json` in the ZIP of file A.

## Capacity and velocity

The tasks below add up to **63.5 h**. With the work already done and its real hours, we stay within **75 h** (5 members × 15 h).

| Sprint | Estimated (h) | Real (h) | Difference |
| --- | --- | --- | --- |
| Initial sprint | 59 | 81.5 | +38% |
| Sprint 2 (midterm) | 66 | 62.5 | −5% |

| Member | Sprint 2 estimated (h) | Sprint 2 real (h) | Difference (h) |
| --- | --- | --- | --- |
| Ali Faraz | 12 | 13 | +1 |
| Ángela Garrido | 15 | 15.5 | +0.5 |
| Olga Makarova | 12 | 11 | −1 |
| Marta Salvatierra | 13 | 10 | −3 |
| Garazi Garrido | 14 | 13 | −1 |

Source: [`sprint-2-plan.md`](sprint-2-plan.md) and [`sprint-2-report.md`](sprint-2-report.md).

What we do with this velocity:

- Small tasks of 1–5 h with one owner and one file worked well in Sprint 2, so we keep them.
- Documentation and rehearsal have their own tasks and hours, not "extra time at the end".
- Real hours are checked on **Monday 14 December**. If they run more than 20% over, we cut scope in the order given under Risks.

## Scope

**In this sprint (still to do)**

- **US-02 (#17) · SHA-256 checksum:** the checksum of the original is saved in `metadata.json`, which shows that the original never changes.
- **US-05 (#20) · Log:** every action (store, check, agreement, bundle) is written to `log.jsonl` and goes into the ZIP.
- **US-07 / US-08 · Integration test** on the 9-column sample files, **manual tests** of the command line and the web, and a **review of error handling**.
- **Final delivery:** a 10-minute quick start in the README for the instructor, quality gates and CI/CD, licence, `AGENTS.md`, `data/README.md`, `.env.example`, technical report, evaluation report, release note, traceability and client acceptance.

**Moved to the "Future work" milestone (agreed with the Product Owner)**

- US-11 (#26) · Cohen's kappa.

**Decisions for this sprint**

- No pull requests: we upload directly to `main` (teacher's decision). CONTRIBUTING describes this workflow.
- No documentation website: the README and `docs/` are the documentation.
- No change request from the client in this sprint.
- Garazi prepares the baseline for the evaluation report.

## New functions

The code of `main` is already there. The two new FS functions keep these names, so they can be built without waiting for anyone.

| Function | File | Owner | What it does |
| --- | --- | --- | --- |
| `checksum(path: str) -> str` | `fs/store.py` | Ali | Returns the SHA-256 of a file; `store()` saves it in `metadata.json` |
| `log_action(resource_id: str, action: str, detail: str = "") -> None` | `fs/log.py` | Ali | Adds one line to `log.jsonl` in the resource folder; called through the Facade (adapter + method, as `facade.py` explains) |

## Tasks

**Each member fills in the Real (h) and Difference (h) of their own tasks when the task is finished.** Code files are under `src/crb/` unless the path says otherwise.

| ID | Task | Story | Owner | File | Estimated (h) | Real (h) | Difference (h) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| M4 | Integration test on the 9-column sample files: 80%, ZIP contents, originals unchanged | US-07, US-08 | Marta | `src/tests/test_integration.py` | 2 | 1.5 | −0.5 |
| F5 | SHA-256 checksum of the original (`checksum`) | US-02 | Ali | `fs/store.py`, `src/tests/test_store.py` | 2 | 2 | 0 |
| F6 | Log of every action (`log_action`), connected through the Facade | US-05 | Ali | `fs/log.py`, `main/facade.py`, `main/orchestrator.py`, `src/tests/test_log.py` | 4 | 4 | 0 |
| C1 | CI: coverage threshold (90%) and release on tag; version 1.0.0 | Task | Olga | `.github/workflows/`, `pyproject.toml` | 2 | 1 | -1 |
| Q1 | README: 10-minute quick start for the instructor (exact commands and what each one shows; links to `docs/usage.md` for details), tested on a clean machine | Task | Marta | `README.md` | 2 | 1 | −1 |
| D1 | `data/README.md` with data licences; fix `.gitignore` and `.env.example` | Task | Marta | `data/README.md`, `.gitignore`, `.env.example` | 2 | 1 | −1 |
| D2 | `AGENTS.md`: how we used AI assistants and what they got wrong | Task | Marta | `AGENTS.md` | 2 | 1 | −1 |
| D3 | CONTRIBUTING with our workflow (directly to `main`, no pull requests), `LICENSE`, delete the unused pull request template, last old lines of the README (CSV/JSONL, Git workflow) | Task | Marta | `CONTRIBUTING.md`, `LICENSE`, `.github/pull_request_template.md`, `README.md` | 2 | 1 | −1 |
| D4 | Release note: what v1.0 does and its limitations | Task | Ali | `docs/release-note.md` | 2 | 2 | 0 |
| D5 | Technical report: final architecture and changes since the initial specification | Task | Olga | `docs/technical-report.md` | 3 | 2 | -1 |
| D6 | Final UML diagrams (main, Facade, web; file names without spaces) | Task | Olga | `docs/uml/` | 2 | 2 | 0 |
| D7 | Evaluation report: baseline (from Garazi), final numbers, error analysis (linguistic vs engineering); numbers from one command | Task | Olga | `docs/evaluation-report.md`, `scripts/evaluate.py` | 3 | 2 | -1 |
| D8 | READMEs of schema, agreement and fs up to date (9 columns, 7 labels, checksum, log) | Task | Olga | `src/crb/schema/README.md`, `agreement/README.md`, `fs/README.md` | 1 | 1.5 | +0.5 |
| B1 | Traceability (requirement → story → test) and client acceptance per requirement | Task | Ali | `docs/backlog/product-backlog.md` | 3 | 3 | 0 |
| B2 | Milestones: "Sprint 3" renamed "Future work" (US-11 only; US-12 to "Sprint 2" and closed), "Initial sprint" and "Sprint 1" closed, due date 16 December for "Sprint 2"; references updated | Task | Ali | GitHub milestones, `docs/board/board.md`, `docs/backlog/product-backlog.md` | 1 | 1 | 0 |
| T1 | Manual tests of the command line (2 rounds: 10–11 and 14 December); each bug reported as an issue | Task | Marta | `docs/testing/manual-tests.md`, GitHub issues | 2 | 2 | 0 |
| T2 | Manual tests of the web interface (2 rounds: 10–11 and 14 December); each bug reported as an issue | Task | Ángela | `docs/testing/manual-tests.md`, GitHub issues | 2 | 2.5 | +0.5 |
| R1 | Code review of `main` and the web for gaps and unhandled errors; fix them with a test each, plus the `main`/web bugs from T1 and T2 | Task | Garazi | `main/orchestrator.py`, `api/app.py` and their tests | 4 | 2 | -2 |
| G1 | Demo script (command line and web page) and fallback video | Task | Garazi | `docs/sprints/demo-script.md` | 2 | 1|-1 |
| P1 | Sprint 3 plan (already drafted) and hours tracking | Process | Ángela | `docs/sprints/sprint-3-plan.md` | 2 | 3 | +1 |
| P2 | One issue per task (documents, tests and rehearsals included) and a `bug` label for T1/T2; board and backlog update | Process | Ángela | GitHub issues, `docs/backlog/` | 2 | 3 | +1 |
| P3 | Risk register review (start and end of sprint) | Process | Ángela | `docs/risks/risks.md` | 1 | 1 | 0 |
| P4 | Slides and speaker script (one final version, closed on 15 December) | Process | Ángela | `docs/sprints/` | 2.5 | 3 | +0.5 |
| P5 | Sprint 3 report, retrospective 2 (PDF) and retrospective 3 | Process | Ángela | `docs/sprints/` | 3 | 2 | −1 |
| X1 | Own part of the presentation, rehearsal and peer assessment | Defence | Ali | slides | 2 | 1 | −1 |
| X2 | Own part of the presentation, rehearsal and peer assessment | Defence | Ángela | slides | 2 | 2 | 0 |
| X3 | Own part of the presentation, rehearsal and peer assessment | Defence | Olga | slides | 2 | 2 | 0 |
| X4 | Own part of the presentation, rehearsal and peer assessment | Defence | Marta | slides | 2 | 2 | 0 |
| X5 | Own part of the presentation, rehearsal and peer assessment | Defence | Garazi | slides | 2 | 2 | 0 |

## Hours per member

Hours of the tasks above. Garazi's real hours of the work already done are added in the "Already done" table; if her total goes over 15 h, the R1 fixes go to the owner of each module.

| Member | Role | Main work | Estimated (h) | Real (h) | Difference (h) |
| Ali Faraz | Product Owner | SHA-256, log, traceability, client acceptance, milestones, release note | 14 | 13 | −1 |
| Ángela Garrido | Scrum Master | Plan, issues, manual tests of the web, risks, slides and script, report and retrospectives | 14.5 | 16.5 | +2 |
| Olga Makarova | Developer | CI/CD, technical and evaluation reports, UML diagrams, module READMEs | 13 | 10.5 | −2.5 |
| Marta Salvatierra | Developer | Integration test, manual tests of the command line, README quick start, AGENTS.md, data licences, CONTRIBUTING and licence | 14 | 9.5 | −4.5 |
| Garazi Garrido | Developer | Code review and error fixes, demo script (plus the work already done: main module, web, README) | 8 | 5 (+ 6 already done = 11) | −3 |
| **Total** | | | **63.5** | **54.5** | **−9 (−14%)** |

## Order of work

1. **Wednesday 9 December:** plan, one issue per task. New issue `P1 · Stand-ups Sprint 3`.
2. **10–11 December:** first round of manual tests (T1 command line, T2 web); every bug becomes an issue. Garazi starts the code review (R1).
3. **10–13 December, in parallel:** F5, F6, M4, C1 and R1 (with the bugs of T1/T2). Marta starts D1, D2 and the quick start (Q1); Olga starts D6. Ali fixes the milestones (B2). Stand-ups as comments in the stand-ups issue on class days.
4. **Sunday 13 December:** all code in `main`, tests green. After this day only bug fixes, no new features.
5. **Monday 14 December:** hours check by the Scrum Master; second round of manual tests (T1, T2); the quick start followed on a clean machine (Q1); documents D3–D8, B1 and D4 finished.
6. **Tuesday 15 December:** slides and script closed (one final version); full rehearsal with the demo, if possible in front of another team; fallback video recorded; retrospective 3; risk register reviewed; sprint report; documents exported to PDF; in the evening, tag `v1.0` **after the last fix**.
7. **Wednesday 16 December:** before the presentation, links in eGela, milestone "Sprint 2" closed and peer assessment (tag `v1.0` here only if a last fix was needed); then the final presentation and defence.

## Definition of done and team rules

A task is done only when all of these are true:

- The code or document is in `main`, in the file given in the Tasks table.
- Its tests pass and the CI is green (coverage at least 90%).
- Real hours are filled in the Tasks table.
- For a story: the Product Owner has accepted it and it is traced to its requirement and test.
- For a course document: it is exported to PDF in `docs/` with the course's name before the tag.

Team rules (retrospective 2 actions, checked in retrospective 3):

1. Upload to `main` at least every two days and move the card (everyone).
2. Do not rename, move or delete files without saying so in the stand-ups issue; names without spaces (Garazi).
3. Test every module with real corpus files, not only with test data (Olga).
4. Create the tag only after the last fix, on the day of delivery (Ángela).
5. One final version of slides and script, closed the day before the defence (Ángela).

Other rules:

- Everyone reads and understands the code an AI assistant drafts before uploading it, and can explain it in the defence.
- Every task has its own issue, documents and rehearsals included.
- Issues are closed, never deleted.

## Risks

| Risk | Mitigation | Owner |
| --- | --- | --- |
| Only 7 days until the presentation on 16 December, no late submission | Code finished on 13 December; if over 20%, cut in this order: F6 log, F5 checksum, D4 release note reduced to a section of the README | Ángela |
| The demo only works on our own laptops | Quick start followed on a clean machine on 14 December (Q1); CI runs the command; fallback video (G1) | Marta |
| An input crashes the tool or leaves the work half done in front of the instructor | Two rounds of manual tests (T1, T2) with edge cases; code review with a test for each fix (R1); every bug tracked as an issue | Garazi |
| Most of the code was written by one member, and each member must explain any part | Garazi explains `main` and the web to the team before the rehearsal; everyone can run `crb run` and open the web page | Garazi |
| AI-generated code that someone cannot explain | Each owner explains their code in the rehearsal on 15 December; `AGENTS.md` records what the AI got wrong | Ángela |
| The tag is created before the last fix (as with `v0.2`) | Tag `v1.0` only after the last fix (evening of 15 December or 16 December before the presentation) | Ángela |
| Overrunning the 20-minute slot or one speaker only | Every member about five minutes; full rehearsal with a timer on 15 December | Ángela |
| Documents still describe the old design (CSV/JSONL, 17 UD labels, pull requests) | CONTRIBUTING and README leftovers (D3); module READMEs (D8); checked in the rehearsal on 15 December | Marta |
