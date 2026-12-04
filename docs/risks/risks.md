# Risk register · CLARIAH Resource Builder

Project P4 · Software Project · Master HAP/LAP · EHU · 2026-27 · **Team 2**
Written by: Garazi Garrido · Reviewed by: Marta Salvatierra · Approved by: Ali Faraz (PO) · Updated by: Ángela Garrido (SM)
Status: **active** · Last update: 4 December 2026 (end of Sprint 2, GitHub milestone "Sprint 1")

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
| R-01 | Requirements are not confirmed by Jon, so stories rest on assumptions | Client | 1 | 3 | 🟡 3 | Prepare the questions in advance (interview guide); ask the most important first; restate each need and log every confirmed answer as a `CR-nn` | Mark unconfirmed items as assumptions in the backlog and validate them at the review | Ali | closed: the client conversations are over; the open points were decided by the team in class (S07): TSV input with `sentence_id`, `token_index`, `token`, `label`; the 17 UPOS labels; JSON reports; agreement as a percentage | — |
| R-02 | Some members are not yet comfortable with GitHub (issues, milestones, board, uploading files) | Process | 2 | 2 | 🟡 4 | Garazi helps each member upload their first files; step-by-step guide in `docs/board/`; this sprint we upload directly to `main` (the teacher told us pull requests are not needed) | Pair the member with Garazi until the files are in `main` | Garazi | open: lower than in the initial sprint, every member has uploaded files | — |
| R-03 | Misunderstandings because of different backgrounds, cultures and levels of English | Team | 2 | 2 | 🟡 4 | Decisions written in English in the issues; ask instead of assuming; help members who do not master English | Clarify in the moment, focusing on the work (team charter §6) | Ángela | open | — |
| R-04 | A member falls behind, stops answering or misses a deadline | Team | 2 | 3 | 🔴 6 | Internal deadlines before the official ones; progress shared in WhatsApp and in the stand-ups issue; warn in advance | The SM follows up and the task is split or shared; if it happens again, the instructors are told | Ángela | open | — |
| R-05 | Hours are underestimated, so the sprint plan cannot be completed. In the initial sprint we estimated 59 h and spent 81.5 h (+38%) | Process | 3 | 2 | 🔴 6 | Sprint 2 plans 66 h of 75 h, leaving a 9 h buffer; small tasks of 1–4 h with one owner each; estimated and real hours in the Sprint 2 plan; hours check by the SM on Wednesday 2 December | Cut scope in this order: G4 demo script, A3 `agree`, P6 ADR-001; unfinished tasks stay open on the board and move to the next sprint | Ángela | open | — |
| R-06 | Scope creep: trying to do more than the core steps of V1 (submit, format check, agreement, package) | Product | 1 | 3 | 🟡 3 | Input limited to TSV files with the four agreed columns; Sprint 2 limited to the FS, Schema and Agreement modules with their tests; checksum, log, CLI, PDF, kappa and web moved to later sprints; out-of-scope list in the product vision §6 | The PO cuts the extra work and sends it to the backlog as a future version | Ali | mitigated | — |
| R-07 | The original file is modified or lost by a bug | Product / data | 2 | 3 | 🔴 6 | The original is never opened for writing; FS keeps a read-only copy with its metadata (F2 `store`); every output is a new file. The SHA-256 checksum and its test move to a later sprint | Restore from the stored copy; report the bug as an issue with priority | Garazi | open | #16 (US-01), #17 (US-02) |
| R-08 | Data without approval or with an unclear licence is used in the project (Jon warned that some OMW languages and other NLTK corpora have different terms) | Legal / data | 2 | 3 | 🔴 6 | Synthetic data written by the team for tests and demos (`src/tests/data/`); only the datasets recommended by Jon or approved by the instructors; the licence of the exact version and files is checked and marked in `data/README.md` before use | Remove the file from the work and from the history, and tell the instructors | Garazi | open | #28 (T-01) |
| R-09 | A wrong licence or access category is assigned to a resource in a package | Legal / product | 2 | 3 | 🔴 6 | — | — | Garazi | closed: licences and access categories are out of the V1 scope (Meeting 5) | — |
| R-10 | Keys or data are committed to the repository | Security | 1 | 3 | 🟡 3 | `.env` and `data/` in `.gitignore`; `.env.example` without values; each member checks their files before every commit | Revoke the key immediately and remove it from the history | Garazi | open | — |
| R-11 | The optional Latxa API is unavailable, slow or gives different answers | Technical | 2 | 2 | 🟡 4 | — | — | Garazi | closed: no Latxa feature in the V1 scope (Meeting 5); reopen if one is added | — |
| R-12 | Large files make the format check, the checksum or the agreement too slow, or break the tool | Technical | 2 | 2 | 🟡 4 | Size limit chosen and documented by the team (typical files: a few MB to 200 MB; up to 1 GB is out of scope in V1); test with a file at the limit | Reject the file with a clear message | Garazi | open: the size limit is not in the Sprint 2 scope; planned for a later sprint | #16 (US-01) |
| R-13 | Not every member understands the architecture (FS, Schema and Agreement modules now, the CLI in the next sprint) well enough to explain it at the reviews | Team | 2 | 2 | 🟡 4 | Architecture diagrams updated (P2, Olga); design decision recorded in ADR-001 (P6); each member explains their own module in the review video | Rehearse before recording the video | Olga | open | — |
| R-14 | AI-generated content (documents, stories, code) contains errors or is not understood by its author | Quality | 2 | 2 | 🟡 4 | Each member reads and understands the code an AI assistant drafts before uploading it and can explain it; every function has its own tests; `AI use: …` line in documents | Correct the content and note it in the retrospective | whole team | open | — |
| R-15 | Nobody turns plans into concrete steps (no Implementer in the team) | Team | 2 | 2 | 🟡 4 | Every task in the Sprint 2 plan has one owner, one file and estimated hours; the SM checks at sprint planning that every task has an owner | Re-plan in the next stand-up | Ángela | open | — |
| R-16 | The report format inside the ZIP is still undecided (JSON, web page, PDF or several), and building several formats takes more effort than planned | Technical | 2 | 2 | 🟡 4 | Build a JSON report first (US-04) | — | Garazi | closed: reports are JSON only (decision in class, S07) | #19 (US-04) |
| R-17 | The scope changes again (as in Meeting 5, or by the instructors), and work already done or planned is thrown away | Client / product | 2 | 3 | 🔴 6 | Each module is separate, with one responsibility and its own tests, so a change in one does not break the others; every scope change recorded in the backlog and the sprint plan | The PO re-plans the backlog; finished work is kept in the repository and reused where possible | Ali | open | — |
| R-18 | The agreement score is wrong or misleading (tokens matched wrongly, files that do not match) | Product | 2 | 3 | 🔴 6 | Tokens matched by `sentence_id` + `token_index`; only the `label` column compared; non-comparable files refused (US-10); tests against hand-computed examples (`test_agreement.py`). Cohen's kappa moves to a later sprint | Withdraw the score from the report, fix the bug and re-run the affected pairs | Marta | open | #24, #25, #26 |
| R-19 | Code stays on a member's computer and is not in GitHub before the review video | Process | 2 | 3 | 🔴 6 | Definition of done: a task is done only when its code is in `main`; the SM keeps a list of pending uploads and reminds the team; Garazi helps whoever needs it | The video shows only what is in `main`; the rest stays "In progress" on the board and moves to the next sprint | Ángela | open | #16, #18, #19, #21 |
| R-20 | Renaming or duplicating a file breaks the imports (it happened with `S6 checker.py` and a second `checks.py`) | Technical | 2 | 2 | 🟡 4 | File names without spaces, as given in the Sprint 2 plan; `test_skeleton.py` imports every module; tests run in CI (T2) on every push | Fix the name, run the tests and tell the team in the stand-ups issue | Garazi | open: both cases were fixed on 4 December | #29 (T-02) |

## Top risks this sprint

1. **R-19** · Code that is not uploaded to `main` before the review video.
2. **R-05** · Hours underestimated again (+38% in the initial sprint).
3. **R-07** · The original file must never change (the hard constraint of the product).

## Review log

| Date | Sprint | Change | By |
|---|---|---|---|
| 16 November 2026 | 1 | Register created | Garazi Garrido |
| 17 November 2026 | 1 | Updated with the product vision v1.1: R-01 and R-06 mitigated; R-08, R-09 and R-12 updated; R-16 added | Garazi Garrido |
| 19 November 2026 | 1 | Updated for the new scope of Meeting 5: R-01 and R-06 rewritten (still mitigated); R-09 and R-11 closed (out of V1 scope); R-05 raised with the Sprint 1 estimate; R-07, R-08, R-12, R-14, R-15 and R-16 updated and linked to their stories; R-17 (scope change) and R-18 (agreement errors) added; top risks changed | Garazi Garrido |
| 4 December 2026 | 2 | Reviewed at the end of Sprint 2 (midterm): R-01 and R-16 closed; R-02 lowered; R-05 updated with the real velocity (+38%); R-06, R-07, R-10, R-12, R-13, R-14, R-15, R-17 and R-18 updated for the Sprint 2 scope (no pull requests, checksum and kappa moved to later sprints); R-18 owner changed to Marta (Agreement module); R-19 (code not uploaded) and R-20 (broken imports) added; top risks changed | Ángela Garrido |
