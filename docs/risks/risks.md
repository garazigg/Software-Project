# Risk register · CLARIAH Resource Builder

Project P4 · Software Project · Master HAP/LAP · EHU · 2026-27 · **Team 2**
Written by: Garazi Garrido · Reviewed by: Marta Salvatierra · Approved by: Ali Faraz (PO) · Updated by: Ángela Garrido (SM)
Status: **active** · Last update: 9 December 2026 (start of Sprint 3, GitHub milestone "Sprint 2")

> AI use: drafted with the help of an AI assistant (Claude) and reviewed by the team.

## How we use this register

- Every risk has an **owner**, who watches it and acts if it happens.
- Risks that need a specific action this sprint have a **mitigation issue** in GitHub
  (label `risk`) linked in the last column. When a user story or task
  already covers the mitigation, that issue is linked instead. The other risks are covered
  by our normal way of working (stand-ups, hours log, Definition of done).
- The register is reviewed at the **start and end of each sprint** (sprint planning and
  retrospective). Changes are recorded in the [review log](#review-log).
- Closed risks stay in the table with the reason, so that the history is visible.

**Scale**

| Value | Probability | Impact |
|---|---|---|
| 1 | Low: unlikely in this course | Low: small delay, easy to fix |
| 2 | Medium: could happen | Medium: a deliverable is late or incomplete |
| 3 | High: likely to happen | High: the sprint goal or the product is at risk |

**Score = Probability × Impact** · 1–2 🟢 low · 3–4 🟡 medium · 6–9 🔴 high

## Risks

| ID | Risk | Category | P | I | Score | Mitigation (prevent) | Contingency (if it happens) | Owner | Status | Issue |
|---|---|---|---|---|---|---|---|---|---|---|
| R-01 | Requirements are not confirmed by Jon, so stories rest on assumptions | Client | 1 | 3 | 🟡 3 | Prepare the questions in advance (interview guide); ask the most important first; restate each need and log every confirmed answer as a `CR-nn` | Mark unconfirmed items as assumptions in the backlog and validate them at the review | Ali | closed: the client conversations are over; the open points were decided by the team in class (S07): TSV input with `sentence_id`, `token_index`, `token`, `label`; the 17 UPOS labels; JSON reports; agreement as a percentage. Later changed to the real corpus format: 9 columns and 7 labels | — |
| R-02 | Some members are not yet comfortable with GitHub (issues, milestones, board, uploading files) | Process | 2 | 2 | 🟡 4 | Garazi helps each member upload their first files; step-by-step guide in `docs/board/`; this sprint we upload directly to `main` (the teacher told us pull requests are not needed) | Pair the member with Garazi until the files are in `main` | Garazi | open: lower than in the initial sprint, every member has uploaded files | — |
| R-03 | Misunderstandings because of different backgrounds, cultures and levels of English | Team | 2 | 2 | 🟡 4 | Decisions written in English in the issues; ask instead of assuming; help members who do not master English | Clarify in the moment, focusing on the work (team charter §6) | Ángela | open | — |
| R-04 | A member falls behind, stops answering or misses a deadline | Team | 2 | 3 | 🔴 6 | Internal deadlines before the official ones; progress shared in WhatsApp and in the stand-ups issue; warn in advance | The SM follows up and the task is split or shared; if it happens again, the instructors are told | Ángela | open | — |
| R-05 | Hours are underestimated, so the sprint plan cannot be completed. Initial sprint: 59 h estimated, 81.5 h real (+38%); Sprint 2: 66 h estimated, 62.5 h real (−5%) | Process | 2 | 2 | 🟡 4 | Sprint 3 plans 63.5 h of tasks within 75 h; small tasks of 1–5 h with one owner each; estimated and real hours in `sprint-3-plan.md` and the task sheet; hours check by the SM on Monday 14 December | Cut scope in this order: F6 log, F5 checksum, D4 release note reduced to a section of the README | Ángela | open: lowered after the −5% of Sprint 2 | #63 (P1) |
| R-06 | Scope creep: trying to do more than the core steps of V1 (submit, format check, agreement, package) | Product | 1 | 3 | 🟡 3 | Input limited to TSV files with the 9 columns of the corpus; Sprint 3 limited to checksum, log, tests and the final documents (the CLI and the web are already done); Cohen's kappa moved to the "Future work" milestone; out-of-scope list in the product vision §6 | The PO cuts the extra work and sends it to "Future work" | Ali | mitigated | #26 (US-11), #66 (B2) |
| R-07 | The original file is modified or lost by a bug | Product / data | 2 | 3 | 🔴 6 | The original is never opened for writing; FS keeps a read-only copy with its metadata (F2 `store`); every output is a new file. Sprint 3: SHA-256 saved in `metadata.json` (F5) and an integration test that checks that the originals do not change (M4) | Restore from the stored copy; report the bug as an issue with priority | Garazi | open | #17 (F5), #62 (M4) |
| R-08 | Data without approval or with an unclear licence is used in the project (Jon warned that some OMW languages and other NLTK corpora have different terms) | Legal / data | 2 | 3 | 🔴 6 | Synthetic data written by the team for tests and demos (`src/tests/data/`); only the datasets recommended by Jon or approved by the instructors; the licence of the exact version and files is checked and marked in `data/README.md` before use (task D1) | Remove the file from the work and from the history, and tell the instructors | Garazi | open: `data/README.md` does not exist yet, because `data/` is ignored by Git; fixed in D1 | #28 (T-01), #71 (D1) |
| R-09 | A wrong licence or access category is assigned to a resource in a package | Legal / product | 2 | 3 | 🔴 6 | — | — | Garazi | closed: licences and access categories are out of the V1 scope (Meeting 5) | — |
| R-10 | Keys or data are committed to the repository | Security | 1 | 3 | 🟡 3 | `.env` and `data/` in `.gitignore`; `.env.example` without values (today it is a copy of `.gitignore` and is fixed in D1); each member checks their files before every commit | Revoke the key immediately and remove it from the history | Garazi | open | #71 (D1) |
| R-11 | The optional Latxa API is unavailable, slow or gives different answers | Technical | 2 | 2 | 🟡 4 | — | — | Garazi | closed: no Latxa feature in the V1 scope (Meeting 5); reopen if one is added | — |
| R-12 | Large files make the format check, the checksum or the agreement too slow, or break the tool | Technical | 2 | 2 | 🟡 4 | Size limit chosen and documented by the team (typical files: a few MB to 200 MB; up to 1 GB is out of scope in V1); test with a file at the limit. The web upload has no size limit yet: reviewed in R1 | Reject the file with a clear message | Garazi | open | #16 (US-01), #69 (R1) |
| R-13 | Not every member understands the architecture well enough to explain any part of it in the defence (the CLI, the Runner, the Facade and the web were added on 9 December, mostly by one member) | Team | 3 | 3 | 🔴 9 | Final diagrams with the main module and the web (D6); technical report (D5); Garazi explains `main` and the web to the team before the rehearsal; everyone runs `crb run` and the web page at least once; full rehearsal on 15 December | Each member prepares the questions of their part with the owner of that code | Olga | open: raised, the individual defence is 40% of the defence mark | #73 (D6), D5 |
| R-14 | AI-generated content (documents, stories, code) contains errors or is not understood by its author | Quality | 2 | 2 | 🟡 4 | Each member reads and understands the code an AI assistant drafts before uploading it and can explain it; every function has its own tests; `AI use: …` line in documents; `AGENTS.md` describes how we used AI and what it got wrong | Correct the content and note it in the retrospective | whole team | open | #72 (D2) |
| R-15 | Nobody turns plans into concrete steps (no Implementer in the team) | Team | 2 | 2 | 🟡 4 | Every task in the Sprint 3 plan has one owner, one file, estimated hours, its own issue and a ready AI prompt | Re-plan in the next stand-up | Ángela | open | #64 (P2) |
| R-16 | The report format inside the ZIP is still undecided (JSON, web page, PDF or several), and building several formats takes more effort than planned | Technical | 2 | 2 | 🟡 4 | Build a JSON report first (US-04) | — | Garazi | closed: reports are JSON only (decision in class, S07) | #19 (US-04) |
| R-17 | The scope changes again (as in Meeting 5, or by the instructors), and work already done or planned is thrown away | Client / product | 2 | 3 | 🔴 6 | Each module is separate, with one responsibility and its own tests, so a change in one does not break the others; every scope change recorded in the backlog and the sprint plan | The PO re-plans the backlog; finished work is kept in the repository and reused where possible | Ali | open | — |
| R-18 | The agreement score is wrong or misleading (tokens matched wrongly, files that do not match) | Product | 2 | 3 | 🔴 6 | Tokens matched by `sentence_id` + `token_index`; only the `label` column compared; non-comparable files refused (US-10); tests against hand-computed examples (`test_agreement.py`); integration test on the 9-column sample files that checks 80% (M4). Cohen's kappa moved to "Future work" | Withdraw the score from the report, fix the bug and re-run the affected pairs | Marta | open | #24, #25, #62 (M4) |
| R-19 | Code stays on a member's computer and is not in GitHub before the deadline | Process | 2 | 3 | 🔴 6 | Definition of done: a task is done only when it is in `main`; upload at least every two days (retrospective 2, rule 1); all code in `main` on Sunday 13 December | What is not in `main` before the tag (15 December) is not part of v1.0 and moves to "Future work" | Ángela | open | #63 (P1) |
| R-20 | Renaming or duplicating a file breaks the imports (it happened with `S6 checker.py` and a second `checks.py`) | Technical | 2 | 2 | 🟡 4 | File names without spaces, as given in the Sprint 2 plan; `test_skeleton.py` imports every module; tests run in CI (T2) on every push | Fix the name, run the tests and tell the team in the stand-ups issue | Garazi | open: renaming the UML files (D6) and deleting the pull request template (D3) are announced first in the stand-ups issue | #29 (T-02), #73 (D6), #76 (D3) |
| R-21 | Only 7 days until the final presentation on 16 December, the hard deadline, with no late submission | Process | 2 | 3 | 🔴 6 | All code in `main` on 13 December, then only fixes; everything (documents, PDFs, tag) ready on 15 December; documents and rehearsal have their own tasks and hours; one issue per task on the board | Cut scope in the order of R-05; what is cut goes to "Future work" and is explained in the release note | Ángela | open | #63 (P1) |
| R-22 | The demo only works on our own laptops, so the instructor cannot run the tool from the README in ten minutes | Technical | 2 | 3 | 🔴 6 | Quick start for the instructor in the README, followed on a clean machine on 14 December (Q1); CI installs the package and runs the tests and the demo; fallback video of the demo (G1) | Run the demo from the fallback video and fix the README step that failed | Marta | open | #75 (Q1), #70 (C1), G1 |
| R-23 | An input crashes the tool or leaves the work half done in front of the instructor (e.g. two files that cannot be compared: no ZIP is made) | Technical | 3 | 2 | 🔴 6 | Two rounds of manual tests of the command line and the web (T1, T2) with edge cases; code review of `main` and the web with a test for each fix (R1); every bug becomes an issue with label `bug` | Show the clear error message and the issue that tracks it; explain it as a known limitation in the release note | Garazi | open | #67 (T1), #68 (T2), #69 (R1) |
| R-24 | Documents still describe the old design (CSV/JSONL, 17 UD labels, branches and pull requests), and the instructor reads them | Quality | 2 | 2 | 🟡 4 | CONTRIBUTING and the last old lines of the README (D3); module READMEs (D8); technical report with the changes since the initial specification (D5) | Fix the document and list the change in the technical report | Marta | open | #76 (D3), D8, D5 |
| R-25 | The tag `v1.0` is created before the last fix (as happened with `v0.2`), so the release does not contain the final code | Process | 2 | 2 | 🟡 4 | Tag only after the last fix, in the evening of 15 December or on 16 December before the presentation (retrospective 2, rule 4); the release workflow builds the release from the tag (C1) | Delete the wrong tag and release before the presentation, and create them again on the right commit | Ángela | open | #70 (C1), #63 (P1) |

## Top risks this sprint

1. **R-13** · Every member must explain any part of the code in the individual defence.
2. **R-22** · The instructor must run the tool from the README in ten minutes on a clean machine.
3. **R-23** · Unhandled inputs that crash the tool or leave the work half done.
4. **R-21** · Hard deadline: the presentation on 16 December, no late submission.

## Review log

| Date | Sprint | Change | By |
|---|---|---|---|
| 16 November 2026 | 1 | Register created | Garazi Garrido |
| 17 November 2026 | 1 | Updated with the product vision v1.1: R-01 and R-06 mitigated; R-08, R-09 and R-12 updated; R-16 added | Garazi Garrido |
| 19 November 2026 | 1 | Updated for the new scope of Meeting 5: R-01 and R-06 rewritten (still mitigated); R-09 and R-11 closed (out of V1 scope); R-05 raised with the Sprint 1 estimate; R-07, R-08, R-12, R-14, R-15 and R-16 updated and linked to their stories; R-17 (scope change) and R-18 (agreement errors) added; top risks changed | Garazi Garrido |
| 4 December 2026 | 2 | Reviewed at the end of Sprint 2 (midterm): R-01 and R-16 closed; R-02 lowered; R-05 updated with the real velocity (+38%); R-06, R-07, R-10, R-12, R-13, R-14, R-15, R-17 and R-18 updated for the Sprint 2 scope (no pull requests, checksum and kappa moved to later sprints); R-18 owner changed to Marta (Agreement module); R-19 (code not uploaded) and R-20 (broken imports) added; top risks changed | Ángela Garrido |
| 9 December 2026 | 3 | Reviewed at the start of Sprint 3 (GitHub milestone "Sprint 2"): R-05 lowered with the real velocity of Sprint 2 (−5%); R-06, R-07, R-08, R-10, R-12, R-14, R-15, R-18, R-19 and R-20 updated for the Sprint 3 scope and linked to their task issues; R-13 raised (individual defence); R-21 (deadline: presentation on 16 December), R-22 (clean install), R-23 (unhandled inputs), R-24 (outdated documents) and R-25 (tag) added; top risks changed | Ángela Garrido |
