# CLARIAH Resource Builder · Team 2

[![tests](https://github.com/garazigg/Software-Project/actions/workflows/tests.yml/badge.svg)](https://github.com/garazigg/Software-Project/actions/workflows/tests.yml)

**Software Project** (Language Technologies) · Master HAP/LAP · EHU · 2026-27
Project **P4 · CLARIAH Resource Builder** · Client: **Jon**, technical coordinator and data steward
for CLARIAH-EUS (played by a Latxa-based agent)

> A tool that prepares linguistic resources for CLARIAH-EUS: it checks their format, measures how
> far two annotations agree and packages the results in a ZIP, without ever changing the original
> files. ([Product vision](docs/product/product-vision.pdf))

**Quick links:** [Team charter](docs/team/2.team-charter.pdf) ·
[Requirements traceability and client acceptance](docs/backlog/product-backlog.md#traceability-and-client-acceptance)
[Product vision](docs/product/product-vision.pdf) ·
[Product backlog](docs/backlog/product-backlog.md) ·
[Risk register](docs/risks/risks.md) ·
[Initial sprint backlog](docs/sprints/initial-sprint-backlog.md) ·
[Sprint 2 plan](docs/sprints/sprint-2-plan.md) ·
[ADR-001](docs/adr/ADR-001.md) ·
[Contributing](CONTRIBUTING.md) ·
[Issues](../../issues) ·
[Project board](https://github.com/users/garazigg/projects/4/views/1)

---

## Quick start for the instructor (10 minutes)

Every command below was run on a clean folder on 15 December 2026, on Linux with Python 3.12
and on the university PC (Linux, Python 3.10). Run them **one by one**, in the order given; the
line after each command says what you should see. More detail: [`docs/usage.md`](docs/usage.md).

You need **Git** and **Python 3.12 or newer** (with Python 3.10 or 3.11, use step 3b instead of 3).

**1. Download the project**

```bash
git clone https://github.com/garazigg/Software-Project.git
cd Software-Project
```
→ A folder `Software-Project` with `README.md`, `src/`, `scripts/`, `docs/`.

**2. Create and activate a virtual environment**

| Linux / macOS | Windows (PowerShell) |
|---|---|
| `python3 -m venv .venv` | `python -m venv .venv` |
| `source .venv/bin/activate` | `.venv\Scripts\activate` |

→ The prompt now starts with `(.venv)`. (Windows: if PowerShell refuses to run the script, first
run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, or use the Anaconda Prompt.)

**3. Install `crb` with the tests and the web part** (Python 3.12 or newer)

```bash
pip install -e ".[dev]"
```
→ Ends with `Successfully installed ... crb-...`.

**3b. Only if your Python is 3.10 or 3.11** (e.g. the university PCs): instead of step 3, run

```bash
pip install --upgrade pip
pip install "pandas<3" fastapi uvicorn python-multipart pytest pytest-cov httpx
pip install --ignore-requires-python --no-deps -e .
```
→ The first `pip install` picks versions that work with your Python; the last line installs only
`crb` itself. (Do not put `--ignore-requires-python` on the first line: the web part would break.)

**4. Run the tests**

```bash
pytest -q
```
→ `166 passed` (all green, no `failed`).

**5. Compare two annotators**

| Linux / macOS | Windows (PowerShell) |
|---|---|
| `crb run scripts/sample/annotator_a.tsv scripts/sample/annotator_b.tsv` | `crb run scripts\sample\annotator_a.tsv scripts\sample\annotator_b.tsv` |

→ Both files `OK, no issues`, then `Agreement ...: 80.0% of 10 tokens` with the 2 tokens where the
annotators disagree (ADJ/ADV). Every file gets a report and a ZIP in `workspace/`.

**6. Check a file with format errors**

| Linux / macOS | Windows (PowerShell) |
|---|---|
| `crb run scripts/sample/annotator_errors.tsv` | `crb run scripts\sample\annotator_errors.tsv` |

→ `3 issue(s)`: an empty cell (row 8), `verb` that should be `VERB` (row 3) and the unknown label
`FOO` (row 6). The exit code is `1` (`echo $?` on Linux/macOS, `echo $LASTEXITCODE` on Windows).

**7. Look at the results**

```bash
python -m zipfile -l workspace/<id>.zip
```
Use one of the ids printed in step 5 (8 characters, e.g. `21ea6358`).
→ The ZIP of file A contains the copy of the file, `metadata.json`, `report.json` and
`agreement.json`. The original files in `scripts/sample/` are never changed.

**8. Open the web page**

```bash
uvicorn crb.api.app:app --reload
```
→ `Uvicorn running on http://127.0.0.1:8000`. Open <http://127.0.0.1:8000> in the browser:
- **Agreement Analysis**: upload `annotator_a.tsv` as A and `annotator_b.tsv` as B → 80%.
- **Submit Resource**, then **Schema Validation**: upload `annotator_errors.tsv` → the same 3 issues.
- **Reports & Downloads**: the JSON reports and the ZIP packages, also those made in steps 5–6.

Stop the server with `Ctrl+C`.

---

## Contents

0. [Quick start for the instructor (10 minutes)](#quick-start-for-the-instructor-10-minutes)
1. [The product](#the-product)
2. [The code: install, test and demo](#the-code-install-test-and-demo)
3. [The team](#the-team)
4. [Our objectives](#our-objectives)
5. [How we work](#how-we-work)
6. [Team rules](#team-rules)
7. [What is where](#what-is-where)
8. [Initial sprint checklist](#initial-sprint-checklist)
9. [Git workflow](#git-workflow)
10. [Data, keys and external services](#data-keys-and-external-services)
11. [License](#license)

---

## The product

A data steward submits one or two annotation files in **TSV (9 columns)**. The tool stores the original
read-only with a **SHA-256 checksum** and records its metadata (name, format, size, checksum, date,
submitter) from the file and the run, never typed in. It then **checks the format** (structure,
column names, missing values, inconsistent labels) and returns either "OK, no issues" or a report
that says where every issue is (file, row or line, column or field, type). For two annotation files
of the same items, it computes their **agreement** as a percentage with the detail per label, and
refuses files that cannot be compared. Finally it **packages** the report, the metadata and the log
into one **ZIP**. Every action is logged, and the original file is never modified.

```
1 or 2 files (TSV, 9 columns)
        │
        ▼
 1. submit ── original stored read-only + SHA-256 + metadata + log entry
        │
        ▼
 2. format check ── issues? ──yes──► issue report ──────────────┐
        │ no                                                    │
        ▼                                                       │
 3. agreement (2 files) ── % + per label (later: Cohen's kappa)  │
        │                                                       │
        ▼                                                       ▼
 4. package ── ZIP = report + metadata + log (originals copied or referenced, never modified)
```

The same steps can be run from the command line (`crb`) or from a web page, both on top of the same core (see [The code](#the-code-install-test-and-demo)).

**Epics (V1), one per sprint:** E1 One file end to end (CLI) · E2 Agreement between two annotation
files · E3 Better agreement measures and web interface. The client requirements CR-01 to CR-12,
confirmed in Meeting 5, are listed in the [product vision](docs/product/product-vision.pdf) and traced to
the user stories in the [product backlog](docs/backlog/product-backlog.md).

**Out of scope (V1), agreed with Jon in Meeting 5:** metadata forms (Dublin Core); licences and
access categories; automatic corrections; steward approval before export; comparison between
reports; report languages; uploading packages to CLARIAH or any other repository; Excel or ZIP files
as input; user roles, permissions and notifications; very large files (a size limit is documented).
These are kept as candidates for future versions.

## The code: install, test and demo

CRB is a Python command-line tool that stores, validates, compares and packages linguistic
annotation files in **TSV** format (one token per row). Since Sprint 2 the format is fixed
(decision taken in class, S07): the labels must be one of the 7 tags used in our corpus
(`NOUN`, `PROPN`, `VERB`, `ADJ`, `ADV`, `OTHER`, `PUNCT`).

### Architecture

The modules are joined as agreed in class. There are two user interfaces, the command line
and the web page, and both call the same core. Each layer only knows the layer on its right, and
always through an interface (`src/crb/main/interfaces.py`):

```text
crb CLI (argparse) ─┐                                     ┌──> FS module      (crb.fs)
                    ├──> Orchestrator ("Run") ──> Facade ──┼──> Schema module  (crb.schema)
Web API (FastAPI) ──┘                                     ├──> Agreement      (crb.agreement)
                                                          └──> ...            (future modules)
```

The interfaces never call the modules directly, so a new module (the action log, kappa, ...) only
needs an interface in `interfaces.py` and an adapter in `facade.py`.

### Project structure

```text
Software-Project/
├── src/
│   ├── crb/
│   │   ├── fs/          store.py · report.py · bundle.py
│   │   ├── schema/      checker.py · checks_S1.py … checks_S5.py · issue.py
│   │   ├── agreement/   agreement.py
│   │   ├── main/        cli.py · orchestrator.py · facade.py · interfaces.py
│   │   └── api/         app.py (web API) · frontend/ (index.html, css, js, images)
│   └── tests/           test_*.py (one file per module) + data/ (small synthetic TSV files)
├── scripts/
│   ├── demo.py          the three modules together, step by step
│   └── sample/          annotator_a.tsv · annotator_b.tsv · annotator_errors.tsv
├── docs/                product, requirements, sprints, UML, ADRs
├── pyproject.toml       package, dependencies and pytest settings
└── README.md
```

### Modules

| Module | What it does | Public functions | Owner | Tests |
|---|---|---|---|---|
| [`crb.fs`](src/crb/fs/README.md) | Checks that a TSV file can be opened, stores a read-only copy with its metadata and a unique 8-character id, writes JSON reports and packages a resource as a ZIP. The original file is never modified. | `can_open`, `store`, `get_path`, `write_report`, `bundle` (F1–F4) | Ali | `test_store.py`, `test_report.py`, `test_bundle.py` |
| [`crb.schema`](src/crb/schema/README.md) | Checks the format of one TSV file: reading (S1), columns and number formats (S2), missing values (S3), duplicates and token order (S4), labels (S5). `SchemaChecker` runs them all (S6) and returns a list of `Issue` (row, column, type, message). | `SchemaChecker().check(path)`, `get_issues()`, `Issue` | Olga · Marta | `test_checks_S1.py` … `test_checks_S5.py`, `test_checker.py` |
| [`crb.agreement`](src/crb/agreement/README.md) | Matches the tokens of two annotation files by `sentence_id` + `token_index` and computes the percentage of tokens with the same label: agreement (%) = same labels / matched tokens × 100. | `match_tokens`, `percentage`, `agree` (A1–A3) | Marta | `test_agreement.py` |
| [`crb.main`](src/crb/main/README.md) | Joins the modules: the `crb` command line (argparse) calls the Orchestrator, which reaches every module only through the Facade. | `crb` command, `Orchestrator`, `Facade` (T1) | Garazi | `test_cli.py`, `test_orchestrator.py`, `test_facade.py` |
| `crb.api` | Web interface: a FastAPI app that calls the Orchestrator, and the web page (dashboard, submit, validation, agreement, resources, reports and downloads, recent activity). | `app` (FastAPI) | Ali · Garazi | `test_api.py` |

The Orchestrator offers one method per step:

| Method | What it does |
|---|---|
| `submit(path)` | Checks that the file can be opened and stores a read-only copy. Returns the resource id. |
| `check(id)` | Runs the Schema checks and saves `report.json` (also when the file has issues). |
| `agree(id_a, id_b)` | Compares two stored files and saves `agreement.json` in the folder of A. |
| `package(id)` | Creates the ZIP of the resource (run `check` first). |
| `run(file, [file_b])` | `submit` + `check` + `package`; with two valid files, also `agree`. |

### Install

Python **3.12 or newer** is needed.

```bash
git clone https://github.com/garazigg/Software-Project.git
cd Software-Project
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"            # pandas, pytest, the web dependencies and the crb command
```

Only the command line, without the web: `pip install -e .`. Only the web dependencies:
`pip install -e ".[web]"` (FastAPI, Uvicorn, python-multipart).

Without installing the package (for example with an older Python on Windows), install the
dependencies by hand and tell Python where the code is:

```powershell
python -m pip install pandas fastapi uvicorn python-multipart
$env:PYTHONPATH = "src"            # in every new PowerShell window
```

### Use the command line

Run the commands from the repository root. Results go to `./workspace`.

```bash
crb --help                                         # every command
crb run scripts/sample/annotator_a.tsv             # submit + check + package one file
crb run scripts/sample/annotator_a.tsv scripts/sample/annotator_b.tsv   # also the agreement
```

Or one step at a time (each command prints the id or the path of what it saved):

```bash
crb submit scripts/sample/annotator_a.tsv          # Stored ... as resource 1808dbf7
crb submit scripts/sample/annotator_b.tsv          # Stored ... as resource af324387
crb check 1808dbf7                                 # Report: workspace/1808dbf7/report.json
crb agree 1808dbf7 af324387                        # 80.0% of 10 tokens, workspace/1808dbf7/agreement.json
crb package 1808dbf7                               # Package: workspace/1808dbf7.zip
```

Without `pip install`, use `python -m crb.main.cli` instead of `crb` (after `$env:PYTHONPATH = "src"`):

```powershell
python -m crb.main.cli run scripts\sample\annotator_a.tsv scripts\sample\annotator_b.tsv
```

Exit codes: `0` OK, `1` a file has format issues, `2` usage or input error (unknown id, file
that cannot be opened).

### Use the web interface

Start the server from the repository root, then open <http://127.0.0.1:8000> in the browser:

```bash
uvicorn crb.api.app:app --reload                 # after pip install -e ".[dev]"
python -m uvicorn crb.api.app:app --reload       # without installing (PYTHONPATH=src)
```

The page has one section per step: **Dashboard** (counters of resources, validations, agreement
checks and ZIP packages), **Submit Resource** (upload a TSV file), **Schema Validation**,
**Agreement Analysis** (upload the files of annotator A and B), **Resource Management**,
**Reports & Downloads** (JSON reports and ZIP packages) and **Recent Activity**. It uses the same
`./workspace` folder as the command line, so resources made with one are seen by the other.

The page talks to a JSON API, which can also be used on its own (interactive documentation at
<http://127.0.0.1:8000/docs>):

| Method | Path | What it does |
|---|---|---|
| `GET` | `/` | The web page |
| `GET` | `/health` | Checks that the server is running |
| `POST` | `/api/resources/submit` | Upload a TSV file (`file`) and store it → `resource_id` |
| `POST` | `/api/resources/{id}/validate` | Schema checks → `valid`, `total_issues`, `issues` |
| `POST` | `/api/resources/agreement` | Upload two TSV files (`file_a`, `file_b`) → `agreement_percentage`, `disagreements` |
| `POST` | `/api/resources/{id}/package` | Create the ZIP → `download_url` |
| `GET` | `/api/resources/{id}/package/download` | Download the ZIP |
| `GET` | `/api/resources` | List every stored resource |
| `GET` | `/api/resources/{id}/reports` | List the reports of a resource |
| `GET` | `/api/resources/{id}/reports/{name}` | Download `report.json` or `agreement.json` |
| `GET` | `/api/dashboard/stats` | Counters for the dashboard |
| `GET` | `/api/dashboard/activity` | The 10 latest actions |

Errors come back with a status code (`400` wrong input, `404` unknown resource) and a `detail`
message.

### Workspace and generated files

```text
workspace/
├── 1808dbf7/
│   ├── annotator_a.tsv      read-only copy of the original
│   ├── metadata.json        name, size and date
│   ├── report.json          Schema result: valid + list of issues
│   └── agreement.json       only for file A, when two files are compared
└── 1808dbf7.zip             everything in the folder above
```

`workspace/` is in `.gitignore`: it is never committed.

### Run the tests

```bash
pytest -v                          # every test in src/tests (155 tests)
pytest src/tests/test_cli.py -v    # only one file
```

The same tests run on GitHub on every push and every pull request
([`.github/workflows/tests.yml`](.github/workflows/tests.yml), Python 3.12 and 3.13); the badge
at the top shows the result on `main`.

### Run the demo

```bash
python scripts/demo.py
```

[`scripts/demo.py`](scripts/demo.py) runs the three modules together on the sample files in
[`scripts/sample/`](scripts/sample/): it stores each file (FS), checks it (Schema), computes the
agreement between annotator A and annotator B (Agreement), writes the JSON reports and packages
each resource as a ZIP (FS). The results go to a temporary folder (or `--workspace DIR`), never to
the repository.

## The team

| Member | Background | Belbin (P / M) | Role in sprint 1 | Looks after |
|---|---|---|---|---|
| **Ali Faraz** | BSc Computer Science | Coordinator / Monitor Evaluator | **Product Owner** | Leads every conversation with the client; approves and orders the final user stories; the vision and the demo |
| **Ángela Garrido Linares** | Translation and Interpreting (German and French) | Resource Investigator / Shaper | **Scrum Master** | Communicates the tasks, logs the working hours, internal communication; the board, the sprint plan and report, the retrospective |
| **Olga Makarova** | Linguistics / data analysis | Completer Finisher / Coordinator | Developer | Client interview guide; reviews the user stories and the technical parts of the vision (clear, buildable and testable) |
| **Marta Salvatierra** | Spanish and English Philology | Completer Finisher / Teamworker | Developer | Client meeting logs and transcripts; turns Jon's confirmed needs into user stories; the requirements document; reviews the wording of our documents; supports the Scrum Master |
| **Garazi Garrido** | Artificial Intelligence | Resource Investigator / Specialist | Developer | GitHub set-up (repository, folders, board, milestones) and teaching the team to use it; GitHub issues from the user stories; reviews the risk register and creates the mitigation issues; sample data and licences; this README |

P = preferred Belbin roles, M = manageable roles.

**Role rotation:** the Scrum Master role rotates at the start of each sprint. The Product Owner
keeps the role for the whole course.

### Team diagnosis

- **Covered naturally:** Coordinator (Ali), Resource Investigator (Ángela, Garazi), Completer
  Finisher (Olga, Marta). We organise well, look for ideas and tools outside the team, and check
  the quality of what we deliver.
- **Somebody steps up:** Monitor Evaluator (Ali), Shaper (Ángela, as Scrum Master), Teamworker
  (Marta), Specialist (Garazi), Coordinator as backup (Olga).
- **Uncovered: Plant and Implementer.**
  - *Implementer* → every story issue is split into small tasks (2 to 8 hours) in its checklist,
    and the Scrum Master makes sure each one has an owner and a deadline.
  - *Plant* → at the start of each sprint we hold a short brainstorming in which everyone proposes
    ideas, and the Resource Investigators bring examples and tools from outside the team.

## Our objectives

- Deliver a CLARIAH Resource Builder that Jon can really use, combining our linguistic profiles
  (translation, philology, linguistics) with our technical ones (computer science, AI).
- Learn the tools of a real software team (Scrum, GitHub issues, board, pull requests): the
  linguists gain confidence with them, and the technical members learn to work with linguistic
  requirements.
- Understand the architecture of our project well enough that every member can explain any part of
  it at the reviews.

## How we work

Summary of the [team charter](docs/team/2.team-charter.pdf). The charter is the reference if anything
here disagrees with it.

| | |
|---|---|
| **Meetings** | Day and time agreed each week according to availability; face-to-face or on Google Meet. Stand-ups go to the GitHub issue *"Stand-ups Sprint 1"* (while the team learns GitHub, they are posted in WhatsApp and the Scrum Master copies them there). |
| **Communication** | Work and decisions in **GitHub issues**; logistics in the WhatsApp group and by e-mail. We answer within **2 hours** on working days between 10:00 and 20:00; messages sent later are answered the next working day. |
| **Availability** | About **15 hours per member in sprint 1** (≈ 7 h/week). Exact hours are set in each sprint plan. |
| **Decisions** | Majority vote of the whole team, giving weight to each member's expertise on the topic (linguistic or technical). On a tie (e.g. if someone abstains), the Scrum Master decides. Product decisions (priority and order of the backlog) are taken by the Product Owner after hearing the team. Every decision is written in the related issue. |
| **Tasks** | The Scrum Master assigns tasks in consensus with the team (role, skills, availability); the owner is written next to each task in its GitHub issue. Each task logs **estimated** and **real** hours. |
| **Sprints** | An *Initial sprint* (10–22 November: team, client, vision, backlog, no code), then one epic per sprint. Each sprint is a GitHub milestone (*Initial sprint*, *Sprint 1*, *Sprint 2*, *Future work*); see [how we use the board](docs/board/board.md). |
| **AI assistants** | Used to draft, review and explain. Each member reviews what they commit and can explain it. Every document that used AI says so in one line (`AI use: …`) and every commit that used AI ends with `(AI-assisted)`; see [`AGENTS.md`](AGENTS.md). |

## Team rules

1. **Working language: English.** We help those who do not master it to communicate.
2. **Respect** for each other and each other's efforts: if a deadline or the expected quality is
   missed despite genuine effort, no one is blamed.
3. **Deadlines and attendance:** we aim to meet every deadline with the expected quality. A member
   who cannot attend a meeting warns in advance and catches up through chat or e-mail.
4. **Disagreeing constructively:** we always propose an alternative instead of only criticising.
5. **Healthy environment:** assertiveness and active listening come first.

**Conflicts.** Misunderstandings are clarified in the moment, focusing on the work. Work that meets
the definition of done is finished; extra improvements go to the backlog. If a member falls behind,
the Scrum Master follows up and the task is split or shared; if it happens again, the instructors
are told. Full table in the [team charter](docs/team/2.team-charter.pdf).

## What is where

| Folder | What it holds | Owner |
|---|---|---|
| [`docs/team/`](docs/team/) | Team charter: roles, rules, how we decide, conflicts, signatures | Ángela (harmonises) · whole team |
| [`docs/belbin/`](docs/belbin/) | Belbin roles of each member and the team diagnosis | whole team |
| [`docs/client/`](docs/client/) | Interview guide, one log per conversation with Jon, exported transcripts | Marta (logs) · Olga (guide) · Ali (lead) |
| [`docs/product/`](docs/product/) | Product vision | Ali (PO) · reviewed by Olga |
| [`docs/backlog/`](docs/backlog/) | Product backlog: epics and user stories. Each story is also a GitHub issue | Marta (writes) · Olga (reviews) · Ali (approves and orders) · Garazi (issues) |
| [`docs/requirements/`](docs/requirements/) | Stakeholders, use cases, constraints and the use case diagram | Marta · Garazi |
| [`docs/uml/`](docs/uml/) | Component diagram and deployment diagram | Olga |
| [`docs/risks/`](docs/risks/) | Risk register and mitigation issues | Garazi (review and issues) |
| [`docs/sprints/`](docs/sprints/) | Sprint backlog, sprint report and retrospective, one set per sprint | Ángela (SM) |
| [`docs/board/`](docs/board/) | How we use the GitHub project board and milestones, with a snapshot per sprint | Ángela (SM) · Garazi (set-up) |
| [`data/README.md`](data/README.md) | Which data we use (synthetic test files made by the team, the real annotator files given by the teacher), where it comes from and its licence; the data itself is not committed | Garazi · Marta |
| [`docs/adr/`](docs/adr/) | Architecture decision records | Ángela |
| [`src/crb/`](src/crb/) | Python package: `fs`, `schema` and `agreement` modules; `main` (command line, Orchestrator, Facade and interfaces); `api` (web API and web page) | developers |
| [`src/tests/`](src/tests/) | pytest tests of every module, with their small TSV test files in `src/tests/data/` | developers |
| [`scripts/`](scripts/) | `demo.py`, which runs the three modules together, and its sample files | Garazi |
| [`.github/`](.github/) | Issue templates (user story, task) and the workflows that run the tests and create releases | Garazi |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to set up, test and upload changes directly to `main` | Garazi · Marta |
| [`AGENTS.md`](AGENTS.md) | How we used AI assistants and what they got wrong | Marta |
| [`LICENSE`](LICENSE) | MIT licence of the code | Marta |

## Initial sprint checklist

Deliverables of the **initial sprint (10–22 November)** for the review at **S06 (<date>)**.

| Deliverable | File | Owner | Status |
|---|---|---|---|
| Belbin roles and team diagnosis | [`docs/belbin/`](docs/belbin/) | whole team | ⬜ to do |
| Team charter | [`docs/team/`](docs/team/) | Ángela (harmonises) · whole team | ✅ done (review by Ángela) |
| Client conversation logs with confirmed requirements | [`docs/client/client-interview.pdf`](docs/client/client-interview.pdf) | Marta | ✅ done (Meetings 1 to 5, CR-01 to CR-12) |
| Product vision | [`docs/product/`](docs/product/) | Ali | ✅ done |
| 10 to 15 user stories as issues | [`docs/backlog/product-backlog.md`](docs/backlog/product-backlog.md) + [Issues tab](../../issues?q=label%3Astory) (12 stories, #16 to #27) | Marta · Ali · Garazi | ✅ done |
| Requirements (use cases, constraints) | [`docs/requirements/requirements.md`](docs/requirements/requirements.md) | Marta · Garazi | 🔄 to update for Meeting 5 |
| Use case diagram | [`docs/requirements/`](docs/requirements/) | Garazi | 🔄 final version to choose |
| Architecture (component and deployment diagrams) | [`docs/uml/`](docs/uml/) | Olga | ⬜ to do |
| Risk register | [`docs/risks/risks.md`](docs/risks/risks.md) | Garazi | ✅ done (review pending) |
| Project board | [Board](https://github.com/users/garazigg/projects/4) · [`docs/board/board.md`](docs/board/board.md) | Ángela · Garazi | ✅ done (review pending) |
| Initial sprint backlog with hours per member | [`docs/sprints/initial-sprint-backlog.md`](docs/sprints/initial-sprint-backlog.md) | Ángela · whole team | 🔄 hours to fill in |
| Initial sprint retrospective | [`docs/sprints/initial-sprint-retrospective.md`](docs/sprints/initial-sprint-retrospective.md) | Ángela · whole team | ⏳ at S06 |

Status key: ⬜ to do · 🔄 in progress · ✅ done · ⏳ at the review session.

All documents are kept as Markdown so GitHub renders them and every change is visible in the
history. For the eGela submission each document is exported to PDF.

## Git workflow

- **No pull requests and no branches:** everyone uploads directly to `main` (decision of the
  teacher for Sprint 3). Until 9 December some code changes went through pull requests (#56–#61).
- Every member commits with their own GitHub account.
- Every story, task and bug is an issue, with its labels (`story`, `task` or `bug`, priority, epic)
  and the milestone of its sprint. The [board](https://github.com/users/garazigg/projects/4/views/1)
  shows where each one is.
- The commit message starts with the task id and the issue number (e.g. `T1 #67: CLI manual tests
  round 1`), so GitHub links the commit to the issue. Commits that used AI end with `(AI-assisted)`.
- GitHub runs the tests on every push; if they turn red on `main`, the author fixes it at once.
- When a task is finished: real hours in the sprint plan, then the issue is closed with a short
  comment (issues are never deleted). The full steps are in [CONTRIBUTING.md](CONTRIBUTING.md).
- Commits, issues and documents are written in English.

## Data, keys and external services

- Keys and data never enter the repository: `.env` and `data/` are ignored (except
  `data/README.md`). `.env.example` explains that `crb` needs no variables or keys.
- The application runs entirely on CPU and needs no external service.
- Only synthetic data made by the team, instructor-provided, instructor-approved or
  client-recommended data is processed, after checking the licence of the exact files in
  [`data/README.md`](data/README.md).

## License

The code of `crb` is released under the [MIT License](LICENSE) © 2026 Team 2 (Ali Faraz, Ángela Garrido
Linares, Olga Makarova, Marta Salvatierra, Garazi Garrido). The data files are described, with
their sources and licences, in [`data/README.md`](data/README.md).

### Dependencies and their licences

`crb` does not include the code of other projects: `pip` installs these libraries from PyPI, and
each one keeps its own licence.

| Library | Used for | Installed with | Licence |
|---|---|---|---|
| pandas (with numpy) | Reading the TSV files | always | BSD-3-Clause |
| fastapi (with starlette and pydantic) | The web interface | `.[web]` | MIT (starlette: BSD-3-Clause) |
| uvicorn | Running the web interface | `.[web]` | BSD-3-Clause |
| python-multipart | File uploads in the web interface | `.[web]` | Apache-2.0 |
| pytest, pytest-cov (with coverage) | Tests and coverage | `.[dev]` | MIT (coverage: Apache-2.0) |
| httpx | Tests of the web interface | `.[dev]` | BSD-3-Clause |

### Why MIT

All our dependencies have permissive open-source licences (MIT, BSD-3-Clause, Apache-2.0): they
allow use, change and redistribution, as long as their copyright notices are kept. None of them is
copyleft (like the GPL), so we were free to choose the licence of our own code. We compared three
options:

- **MIT**: short and simple; anyone can use our code if they keep our names. The same licence as
  fastapi and pytest.
- **Apache-2.0**: similar, but longer, with a patent clause we do not need for this project.
- **GPL**: anyone who shares a changed version must also share it as GPL; more restrictive than we
  need.

We chose **MIT**, the simplest open licence, compatible with all our dependencies.
