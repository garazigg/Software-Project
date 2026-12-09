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
| R-12 | Large files make the format check, the checksum or the agreement too slow, or break the tool | Technical | 2 | 2 | 🟡 4 |
