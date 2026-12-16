# Technical report · CLARIAH Resource Builder (crb) 1.0.0

> AI use: drafted with the help of an AI assistant (Claude) and reviewed by the team.

Team 2 · Project P4 · Software Project (Language Technologies) · Master HAP/LAP · UPV/EHU · 2026-27

## 1. Purpose

`crb` helps a data steward at CLARIAH-EUS prepare annotated language resources.
It takes one or two annotated TSV files and:

1. stores a read-only copy of each file with its SHA-256 checksum (the
   original is never changed);
2. checks the format of each file (Schema checks S1–S5) and writes a JSON report;
3. for two annotations of the same text, computes the agreement between the
   annotators (percentage of tokens with the same tag);
4. packages the copy, its metadata, the reports and the action log into one ZIP.

Every step is recorded in an action log (`log.jsonl`).

The same steps can be run from the command line (`crb`) or from a web page.

## 2. Final architecture

### 2.1 Layers

There are two user interfaces (command line and web), one main module that
joins everything, and three modules that do the work. Each layer only knows
the next one, always through an interface (`typing.Protocol` classes in
`src/crb/main/interfaces.py`):

```text
CLI ─┐
     ├─ RunnerInterface ─> Orchestrator ─> Facade
Web ─┘                                       ├─ FileStore ───────> fs (store, report, bundle)
                                             ├─ ActionLogger ────> fs (log)
                                             ├─ SchemaValidator ─> schema
                                             └─ AgreementScorer ─> agreement
```

- The CLI and the web app only talk to the Orchestrator (the Runner).
- The Orchestrator only talks to the Facade.
- The Facade reaches each module through one small adapter
  (`FSAdapter`, `LogAdapter`, `SchemaAdapter`, `AgreementAdapter`), so the code
  of the three modules did not have to change.
- A new module needs only an interface in `interfaces.py`, an adapter in
  `facade.py` and one step in the Orchestrator. The action log was added in
  exactly this way in Sprint 3 (`ActionLogger` + `LogAdapter`); Cohen's kappa
  could be added in the same way.

### 2.2 What each part does

| Part | Folder | What it does |
|---|---|---|
| CLI | `crb/main/cli.py` | The `crb` command: `submit`, `check`, `agree`, `package`, `run`. Exit codes: 0 OK, 1 the file has format issues, 2 usage or input error. |
| Web app | `crb/api/` | FastAPI app and web page (`frontend/`) with the same steps; it runs on the steward's computer only (`http://127.0.0.1:8000`). It also reads `./workspace` directly to list resources and download files. |
| Orchestrator (Runner) | `crb/main/orchestrator.py` | The order of the steps and the rules of the workflow. For example, agreement is only computed when both files pass the checks. After each step (submit, check, agree, package) it writes one entry to the action log. |
| Facade | `crb/main/facade.py` | The only door to the modules, with one adapter per module. |
| Interfaces | `crb/main/interfaces.py` | The contracts between the layers (`RunnerInterface`, `FileStore`, `ActionLogger`, `SchemaValidator`, `AgreementScorer`) and the results they pass (`CheckResult`, `AgreementResult`, `FileRun`, `RunResult`). |
| FS module | `crb/fs/` | Everything that touches files: `can_open`, `checksum` (SHA-256), `store` (read-only copy + `metadata.json` with the checksum), `write_report` (JSON), `log_action` (one JSON line per action in `log.jsonl`), `bundle` (ZIP). The only module that writes to disk. |
| Schema module | `crb/schema/` | Format checks. `SchemaChecker` (S6) runs S1 (read the TSV, structure, line numbers), S2 (9 columns and their formats), S3 (empty cells), S4 (duplicates and token order) and S5 (the 7 tags). Every problem is an `Issue` (row, column, type, message). |
| Agreement module | `crb/agreement/` | `match_tokens` matches the tokens of two files by `sentence_id` + `token_index`; `percentage` gives the percentage of tokens with the same tag. |

All results go to `./workspace/<resource_id>/` (read-only TSV copy,
`metadata.json`, `report.json`, `agreement.json`, `log.jsonl`) and
`./workspace/<resource_id>.zip`.

### 2.3 Diagrams

Component diagram (what calls what):

![Component diagram](uml/component%20Sprint3.png)

Deployment diagram (where the parts run):

![Deployment diagram](uml/deployment%20Sprint3.png)

The PlantUML source of both diagrams is in `docs/uml/` (`.puml` files, with a
comment on each part).

## 3. Changes since the initial specification

The initial specification is the product vision of 19 November 2026 (after
Meeting 5 with the client) and the product backlog. The table lists what is
different in version 1.0.0.

| Change | Initial specification | Final (1.0.0) | Reason |
|---|---|---|---|
| Input format | CSV or JSONL | TSV, one token per row | Decided in class (S07, 23–25 November); the team followed this decision. |
| Columns | Not fixed in the vision; in the Sprint 2 plan, 4 columns (`sentence_id`, `token_index`, `token`, `label`) | 9 columns: `document_id, sentence_id, token_index, token_id, form, tag, annotation_target, start, end` | The real annotator files have these 9 columns. |
| Labels | Not fixed in the vision; in the Sprint 2 plan, the 17 Universal Dependencies UPOS tags | 7 tags: NOUN, PROPN, VERB, ADJ, ADV, OTHER, PUNCT | Our corpus uses these 7 tags; with the 17 UD tags every `OTHER` was a false error (issue #51). |
| Report format | "Issue report"; format not fixed | JSON only (`report.json`, `agreement.json`) | Decided in class (S07, 23–25 November); the team followed this decision. |
| Data | Synthetic pairs, 20 Newsgroups, Open Multilingual WordNet, Brown Corpus | Sample TSV files in `scripts/sample/` and the real annotator files of our corpus | The teacher gave us the real annotator files, so we used them instead of the datasets in the vision. |
| Matching tokens | By a shared ID column, otherwise by row order | Only by `sentence_id` + `token_index`; files with different tokens are refused | The result does not depend on the order of the rows (US-09). Every file has these columns, so row order is not needed. |
| Agreement detail | Percentage with detail per label | Percentage and the list of tokens where the annotators disagree | Dropped by the team for lack of time in Sprint 3. |
| Cohen's kappa (E3, US-11) | "Should", if Epic 3 is completed | Not built; moved to "Future work" | Dropped by the team for lack of time in Sprint 3; kept as future work. |
| Command line | CLI for the four steps | CLI with `submit`, `check`, `agree`, `package` and `run` (all steps in one command), and exit codes | `run` does the whole workflow at once; exit codes let other scripts use the result. |
| Architecture | Not fixed | CLI / web → Orchestrator → Facade → modules, through interfaces | Agreed in class: each layer can change or be tested alone, and new modules can be added without changing the old ones. |
| Web interface (E3, US-12) | "Could", if Epic 3 is completed | Built (FastAPI, runs on localhost) | Done in Sprint 3 by Garazi, on top of the same core. |
| SHA-256 checksum (US-02) | Original stored with a SHA-256 checksum | Done in Sprint 3 (F5): `checksum()` computes it at submission; it is saved in `metadata.json` and in the `submit` log entry | As specified; built last, in Sprint 3. |
| Metadata | Name, format, size, checksum, date, submitter | Name, size, date and SHA-256 checksum | Format and submitter were not planned in any sprint. |
| Action log (US-05) | One log entry per action, log in the ZIP | Done in Sprint 3 (F6): one JSON line per action (submit, check, agree, package) in `log.jsonl`, included in the ZIP | As specified; added through a new interface (`ActionLogger`) without changing the other modules. |
| Releases and CI | Not in the specification | GitHub Actions: tests on Python 3.12 and 3.13, coverage at least 90 %; release on a version tag (v1.0.0 with the wheel and the source package) | So that every change is tested and the package can be installed from a release. |

## 4. Architecture decision: ADR-001

ADR-001 (accepted, decided in class S07, written by Ángela Garrido) decides
that each Schema check is **one function in its own file** (`checks_S1.py` to
`checks_S5.py`). Each function receives the DataFrame of the file and returns
its own list of `Issue`, without knowing the other checks. `SchemaChecker`
(`checker.py`, S6) runs them in order and joins their issues; the rest of the
program only uses `check(path)` and `get_issues()`. The team chose this over
one shared file or one big function because two people (Olga and Marta) could
work in parallel without editing the same file, each check can be tested alone,
and a new check is one new file plus one line in `SchemaChecker`. The cost is
that file names must stay exactly as `SchemaChecker` imports them.

## 5. Limitations

- **A file with format issues is still packaged.** `crb run` returns exit code 1
  but still makes the ZIP, with the report inside; `crb package` also works on
  a file that failed the checks.
- **Agreement is only the observed percentage.** `crb` does not correct for
  agreement by chance (Cohen's kappa) and gives no detail per tag. The
  evaluation script shows the chance agreement next to it (see the evaluation
  report).
- **Agreement needs two valid files.** If one file has even one issue, no
  agreement is computed until it is fixed.
- **No size limit** for input files: the code does not check the size of a file.
- **Local use only.** The web interface runs on localhost, for one user; there
  are no user accounts, and nothing is uploaded to the CLARIAH repository.
