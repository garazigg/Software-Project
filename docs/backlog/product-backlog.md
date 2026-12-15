# Product backlog · CLARIAH Resource Builder

Project P4 · Software Project · Master HAP/LAP · EHU · 2026-27 · **Team 2**
Written by: Garazi Garrido · Updated by: Ángela Garrido (SM) · Approval and order: Ali Faraz (PO) ·
Issues: Garazi Garrido, Ángela Garrido · Last update: 15 December 2026

> Each story is a GitHub issue with the label `story` and the label of its epic (`E1`, `E2`, `E3`).
> Every story is traced to a requirement confirmed by Jon in **Meeting 5** (`CR-nn` in
> [`docs/client/client-interviews.pdf`](../client/client-interviews.pdf)), also listed in the
> product vision §5. The use cases are in the requirements §4.
>
> **1 December 2026 update:** the stories were changed after the design decisions taken in class
> (S07, 23–25 November): TSV input, JSON reports, no user name, one module per responsibility, and
> some stories moved to a later sprint. See "Decisions" and the change log.

**Priority:** must · should · could · **Points:** 1, 2, 3, 5, 8

**Milestones:** our GitHub milestones are one number behind the course's sprints:
"Initial sprint" = course Sprint 1 · "Sprint 1" = course Sprint 2 ·
**"Sprint 2" = course Sprint 3 (current)**. "Future work" contains work deferred beyond the current sprint.

## Decisions (class S07, 23–25 November 2026)

The client conversations are over, so these points were decided by the team:

- Input files are **TSV**, one token per row, with the columns `sentence_id`, `token_index`, `token`, `label`.
- Valid labels are the **17 Universal Dependencies UPOS tags** (ADJ, ADP, ADV, AUX, CCONJ, DET, INTJ, NOUN, NUM, PART, PRON, PROPN, PUNCT, SCONJ, SYM, VERB, X).
- Reports are **JSON only** (no PDF). **No user name** in the metadata.
- The format check finds: structure problems, wrong column names or format, empty cells, duplicate tokens and invalid labels.
- Agreement: tokens matched by `sentence_id` + `token_index`; only `label` is compared; the result is the overall percentage; files with a token in only one of them are not comparable.
- The code is split into three independent modules (FS, Schema, Agreement); the main module (CLI and orchestrator) comes in a later sprint.

## Epics

| ID | Epic | Description | Stories |
|---|---|---|---|
| E1 | **One file end to end** | Store one TSV file without changing the original, check its format, report every problem in JSON and package the results in a ZIP. | US-01 to US-07 |
| E2 | **Agreement between two annotation files** | Compute the percentage agreement of two annotation files of the same tokens, and refuse files that cannot be compared. | US-08, US-09, US-10 |
| E3 | **Better agreement measures and web interface** | Add a chance-corrected agreement measure and a web interface that reuses the same modules. | US-11, US-12 |

## Backlog

Order set by the Product Owner. *Issue* = number of the GitHub issue. *Milestone* = GitHub milestone.

| ID | Story | Epic | Source | Use case | Priority | Points | Milestone | Issue |
|---|---|---|---|---|---|---|---|---|
| US-01 | Submit one resource | E1 | CR-01 (one file), CR-03 | UC1 | must | 3 | Sprint 1 | #16 |
| US-03 | Check the format of a resource | E1 | CR-04 | UC2 | must | 5 | Sprint 1 | #18 |
| US-04 | Format check report | E1 | CR-05 | UC2 | must | 3 | Sprint 1 | #19 |
| US-06 | Package the results in a ZIP | E1 | CR-09 | UC4 | must | 3 | Sprint 1 | #21 |
| US-09 | Percentage agreement between two annotation files | E2 | CR-06 | UC3 | must | 5 | Sprint 1 | #24 |
| US-10 | Refuse files that cannot be compared | E2 | CR-07 | UC3 | must | 3 | Sprint 1 | #25 |
| US-02 | Keep the original untouched (SHA-256 checksum) | E1 | CR-02 | UC1 | must | 3 | Sprint 2 | #17 |
| US-05 | Log every action | E1 | CR-08 | UC1–UC4 | must | 2 | Sprint 2 | #20 |
| US-07 | Run every step from the command line | E1 | CR-10 | UC1–UC4 | must | 3 | Sprint 2 | #22 |
| US-08 | Submit two annotation files | E2 | CR-01 (two files) | UC1 | must | 2 | Sprint 2 | #23 |
| US-11 | Chance-corrected agreement | E3 | CR-11 | UC3 | should | 3 | Future work | #26 |
| US-12 | Web interface for the same steps | E3 | CR-12 | UC1–UC4 | could | 8 | Sprint 2 (completed) | #27 |

**Total:** 12 stories · 43 points. Sprint 1: 6 stories · 22 points. Sprint 2: 5 stories · 18 points (including completed US-12). Future work: 1 story · 3 points.

Supporting work (label `task`, no direct user value):

| ID | Task | Milestone | Issue |
|---|---|---|---|
| T-01 | Prepare sample and test data (TSV) | Sprint 1 | #28 |
| T-02 | Project set-up: skeleton, CI and docs | Sprint 1 | #29 |

The tasks of each story (one function each, with its owner and hours) are the checklist in its
issue and in the Sprint 2 task sheet.

## Traceability and client acceptance

The final V1 requirements (CR-01 to CR-12) were confirmed by Jon in Meeting 5 (19 November 2026). The final product was reviewed by Jon, acting as the course client representative, and is considered accepted.

| Requirement | User story | Manual test reference | Client acceptance |
|---|---|---|---|
| CR-01 – Submit resources | US-01 (#16), US-08 (#23) | C02, C03, C15, W02, W07 | Accepted – verified by Jon |
| CR-02 – Keep original unchanged | US-02 (#17) | C21, W12 | Accepted – verified by Jon |
| CR-03 – Resource ID and metadata | US-01 (#16) | C15, W02, W10 | Accepted – verified by Jon |
| CR-04 – Automatic format check | US-03 (#18) | C04, C17, W04, W06 | Accepted – verified by Jon |
| CR-05 – Format check report | US-04 (#19) | C04, W06, W11 | Accepted – verified by Jon |
| CR-06 – Percentage agreement | US-09 (#24) | C03, C18, W07 | Accepted – verified by Jon |
| CR-07 – Refuse non-comparable files | US-10 (#25) | C10, W08, W14 | Accepted – verified by Jon |
| CR-08 – Log every action | US-05 (#20) | W13 | Accepted – verified by Jon |
| CR-09 – ZIP package | US-06 (#21) | C02, C19, W12 | Accepted – verified by Jon |
| CR-10 – Command-line interface | US-07 (#22) | C01–C21 | Accepted – verified by Jon |
| CR-11 – Chance-corrected agreement | US-11 (#26) | No manual test recorded in `manual-tests.md`; planned in Future work | Accepted – verified by Jon |
| CR-12 – Web interface | US-12 (#27) | W01–W16 | Accepted – verified by Jon |

### Verification references

- [Client interviews – Meeting 5](../client/client-interviews.pdf)
- [Manual test results](../testing/manual-tests.md)

The final manual testing round (15 December 2026) recorded 21/21 successful command-line tests and 16/16 successful web tests.

**Acceptance note:** All twelve requirements are recorded as accepted based on the Product Owner's confirmation that Jon reviewed the product and considered it aligned with the agreed requirements.
## Stories and acceptance criteria

### Completed sprint (milestone "Sprint 1")

#### US-01 · Submit one resource (#16)

As a data steward, I want to submit one TSV file, so that the resource is stored with an ID and its metadata without changing the original.

Source: CR-01 (one file), CR-03 · Use case: UC1 · Priority: must · Points: 3

- Given a TSV file that exists and can be read, when I call `store(path)`, then I get a new resource ID, a read-only copy is saved in `workspace/<id>/`, and `metadata.json` holds the name, size and submission date.
- Given a missing file, a folder or a file that is not `.tsv`, when I call `can_open(path)`, then it returns `False` and nothing is stored.
- After `store(path)`, the original file has exactly the same bytes as before.

#### US-03 · Check the format of a resource (#18)

As a data steward, I want the tool to check the structure, columns, empty cells, duplicate tokens and labels of a TSV file, so that I no longer have to check each file by hand.

Source: CR-04 · Use case: UC2 · Priority: must · Points: 5

- Given a TSV file with an empty cell, a wrong column name, a repeated `token_index` in one sentence and a label that is not valid, when I call `SchemaChecker().check(path)`, then it returns `False` and `get_issues()` lists all four problems with row, column and type.
- Given a file that cannot be read or has rows with a different number of columns, when I call `check(path)`, then it returns `False` with one `structure` issue instead of crashing.
- Given a valid file, `check(path)` returns `True` and `get_issues()` is empty.

#### US-04 · Format check report (#19)

As a data steward, I want the result of the format check saved as a JSON report, so that I can quickly see and fix each problem.

Source: CR-05 · Use case: UC2 · Priority: must · Points: 3

- Given a file with no problems, when the report is written, then `report.json` says "OK, no issues".
- Given a file with problems, then `report.json` lists each one with row, column, type and message.
- The report is saved in `workspace/<id>/report.json`.

#### US-06 · Package the results in a ZIP (#21)

As a data steward, I want one ZIP with the copy of the file, its metadata and the reports, so that I no longer assemble the package by hand.

Source: CR-09 · Use case: UC4 · Priority: must · Points: 3

- Given a resource that was stored and checked, when I call `bundle(id)`, then I get `workspace/<id>.zip` with the TSV copy, `metadata.json` and every JSON report.
- Given an ID that does not exist or has no report yet, when I call `bundle(id)`, then I get a clear error and no ZIP is created.

#### US-09 · Percentage agreement between two annotation files (#24)

As a data steward, I want the agreement of two annotation files of the same tokens as a percentage, so that I know whether the labels of a resource are reliable.

Source: CR-06 · Use case: UC3 · Priority: must · Points: 5

- Given two TSV files with the same 10 tokens, 8 of them with the same label, when I call `agree(path_a, path_b)`, then I get `80.0`.
- Tokens are matched by `sentence_id` + `token_index`, so the result is the same if the rows of one file are in a different order.
- Only the `label` column is compared.

#### US-10 · Refuse files that cannot be compared (#25)

As a data steward, I want files that cannot be compared to be refused with a clear message, so that I never get a misleading agreement score.

Source: CR-07 · Use case: UC3 · Priority: must · Points: 3

- Given two files where a token (`sentence_id` + `token_index`) is only in one of them, when I call `agree(path_a, path_b)`, then no percentage is returned and the error says how many tokens are only in A and how many only in B.

### Moved to a later sprint (milestone "Sprint 2")

Moved by team decision in class (25 November 2026). Their acceptance criteria will be updated
when they are planned.

- **US-02 · Keep the original untouched (#17):** the read-only copy is already in US-01; the SHA-256 checksum and its verification come later.
- **US-05 · Log every action (#20):** one log entry per action, with date, tool version, input and output.
- **US-07 · Run every step from the command line (#22):** the CLI and the orchestrator that call the three modules.
- **US-08 · Submit two annotation files (#23):** the two-file command; in the current sprint `agree(path_a, path_b)` already takes two files.

### Completed in Sprint 2

#### US-12 · Web interface for the same steps (#27) — completed

This story was moved from Sprint 3 to Sprint 2 and is closed.

As a data steward or researcher, I want a web interface with the same steps as the command line, so that I can use the tool from a browser.

Source: CR-12 · Use case: UC1–UC4 · Priority: could · Points: 8

- Given the web interface is running, when I upload one file, or two annotation files, and start the process, then I see the format check result, the agreement when there are two files, and I can download the same ZIP.
- Given I upload a file that is not TSV, when I start the process, then I see a clear error message and nothing is stored.

### E3 · Better agreement measures (milestone "Future work")

#### US-11 · Chance-corrected agreement (#26)

As a data steward, I want a chance-corrected agreement measure in addition to the percentage, so that a high score is not misleading when one label dominates.

Source: CR-11 · Use case: UC3 · Priority: should · Points: 3

- Given two valid annotation files, when I run the agreement, then the report shows the percentage and Cohen's kappa, and the kappa matches a reference implementation (e.g. scikit-learn `cohen_kappa_score`) to three decimals.
- Given two files where every item has the same single label, then the tool does not divide by zero and explains that kappa is undefined for this pair.


## Open points

The open points of Meeting 5 were settled by the team (see "Decisions"). Still open:

- **Teacher:** is a demo script without a CLI acceptable for the midterm review?
- **Teacher:** what counts as the "provider interface" and the "evaluation number with a baseline" in our project?
- **US-01:** a documented size limit for input files (typical files: a few MB to 200 MB).

## Out of scope (future versions)

Withdrawn in Meeting 5 together with the Meeting 4 requirements, and kept as candidates: metadata forms (Dublin Core), licences and access categories, automatic corrections, steward approval before export, comparison between reports, report languages, upload to the CLARIAH repository.

## Change log

| Date | Change | By |
|---|---|---|
| 17 November 2026 | Backlog created: 12 stories in 5 epics, one per confirmed requirement CR-01 to CR-12 | Team 2 |
| 19 November 2026 | Backlog rewritten for the new scope confirmed in Meeting 5: the Meeting 4 requirements and their 12 stories are withdrawn; 12 new stories from the new CR-01 to CR-12 in 3 epics (one per sprint), 2 supporting tasks, issues #16 to #29 | Garazi Garrido |
| 1 December 2026 | Stories updated after the design decisions of S07: TSV input, JSON reports, no user name, agreement by `sentence_id` + `token_index`; US-01, US-03, US-04, US-06, US-09, US-10 in the current sprint; US-02, US-05, US-07, US-08 moved to milestone "Sprint 2"; open points settled by the team | Ángela Garrido |
| 15 December 2026 | Updated milestones: US-12 (#27) moved to Sprint 2 and marked completed; US-11 (#26) remains in Future work; Sprint 3 renamed to Future work | Ali Faraz |
