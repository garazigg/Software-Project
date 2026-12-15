# CRB: command line, API and web interface

How to run the CLARIAH Resource Builder from the command line and from the web page.
Run every command from the repository root (the folder with `README.md`), on an up-to-date `main`.

## 1. Set up the terminal

Once, install the libraries:

```powershell
python -m pip install pandas fastapi uvicorn python-multipart
```

In **every new** PowerShell window, before any command, tell Python where the code is:

```powershell
cd path\to\Software-Project
$env:PYTHONPATH = "src"
```

With Python 3.12 or newer you can run `pip install -e ".[dev]"` instead: then `PYTHONPATH` is not
needed and you can type `crb` instead of `python -m crb.main.cli`.

Results are saved in the `workspace\` folder (ignored by git).

## 2. Command line (CLI)

Every command starts with `python -m crb.main.cli` (or `crb` if installed with pip). The ids in
the examples change on every run: use the one printed by `submit`.

| Command | What it does | Saves |
|---|---|---|
| `--help` | Shows every command | nothing |
| `submit FILE.tsv` | Stores a read-only copy and prints its id | `workspace\ID\` with the copy and `metadata.json` |
| `check ID` | Runs the format checks S1–S5 | `workspace\ID\report.json` |
| `agree ID_A ID_B` | Percentage of tokens with the same label for two annotators | `workspace\ID_A\agreement.json` |
| `package ID` | Creates the ZIP of the resource (run `check` first) | `workspace\ID.zip` |
| `run FILE.tsv [FILE_B.tsv]` | `submit` + `check` + `package` in one go; with two valid files, also `agree` | all of the above |

**Everything at once (quickest for a demo):**

```powershell
python -m crb.main.cli run scripts\sample\annotator_a.tsv scripts\sample\annotator_b.tsv
```

It ends with:

```text
Agreement 1e8305e2 vs 830b0b5d: 80.0% of 10 tokens
  sentence s0001, token 4: A=ADJ, B=ADV
  sentence s0002, token 3: A=ADV, B=ADJ
Report: workspace/1e8305e2/agreement.json
```

**Step by step:**

```powershell
python -m crb.main.cli submit scripts\sample\annotator_a.tsv
# Stored scripts\sample\annotator_a.tsv as resource 1e8305e2
python -m crb.main.cli submit scripts\sample\annotator_b.tsv
# Stored scripts\sample\annotator_b.tsv as resource 830b0b5d
python -m crb.main.cli check 1e8305e2
# Resource 1e8305e2: OK, no issues
# Report: workspace/1e8305e2/report.json
python -m crb.main.cli agree 1e8305e2 830b0b5d
# Agreement 1e8305e2 vs 830b0b5d: 80.0% of 10 tokens
python -m crb.main.cli package 1e8305e2
# Package: workspace/1e8305e2.zip
```

**A file with errors** (to show the issue report):

```powershell
python -m crb.main.cli run scripts\sample\annotator_errors.tsv
```

```text
Resource 2c766caf: 3 issue(s)
  row 8, column tag: missing_value - Empty cell
  row 3, column tag: inconsistent_label - Label 'verb' should be 'VERB'
  row 6, column tag: unknown_label - Unknown label 'FOO'
```

**Exit codes** (see them with `echo $LASTEXITCODE` right after a command):

| Code | Meaning | Example |
|---|---|---|
| 0 | Everything worked, no issues | `run` with `annotator_a.tsv` |
| 1 | The command worked, but the file has format issues | `run` with `annotator_errors.tsv` |
| 2 | Wrong command or input that cannot be used | `check nope` → `Unknown resource id 'nope'`; `package` before `check` → `Run 'crb check ID' first` |

## 3. Start the API and the web page

With `$env:PYTHONPATH = "src"` already set (step 1):

```powershell
python -m uvicorn crb.api.app:app --reload
```

When you see `Uvicorn running on http://127.0.0.1:8000`, open in the browser:

- **http://127.0.0.1:8000**: the web page.
- **http://127.0.0.1:8000/docs**: interactive API documentation (try each endpoint with *Try it out*).

Stop it with `Ctrl + C` in the terminal. The web uses the same `workspace\` folder as the CLI, so
what you create with one appears in the other.

## 4. Web features

The menu on the left has one section per step:

| Section | What you do | Button |
|---|---|---|
| **Dashboard** | See 4 counters (stored resources, validated, agreement checks, ZIP packages), the "CRB Online" status and quick links to the first three actions. | Get Started |
| **Submit Resource** | Choose a `.tsv` file and upload it. It returns the Resource ID and copies it into the validation section. | Upload Resource |
| **Schema Validation** | Type a Resource ID and run the format checks. Shows "Resource Valid" or a table with every issue (row, column, type, message). | Run Validation |
| **Agreement Analysis** | Choose the file of annotator A and of annotator B. Shows the agreement percentage and the two files compared. | Compare Annotations |
| **Resource Management** | Table of all resources: id, name, size, date, and whether they have a validation or agreement report. | Refresh Resources |
| **Reports & Downloads** | Choose a resource, see its reports (`report.json`, `agreement.json`) and download them. Below, create and download its ZIP (validate it first). | Load Reports, Create ZIP Package |
| **Recent Activity** | The 10 latest actions (uploads, validations, agreements, ZIPs) with their date. | (loads by itself) |

The web accepts `.tsv` files up to **10 MB**. For bigger files use the command line (`crb run`), which has no limit.

**One-minute demo:** upload `scripts\sample\annotator_a.tsv`, validate the id it returns and create
its ZIP in Reports & Downloads. In Agreement Analysis compare `annotator_a.tsv` with
`annotator_b.tsv`: **80%**. To show errors, upload and validate `annotator_errors.tsv` (3 issues).

**API endpoints** (what the web page uses):

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | Checks that the server is running |
| POST | `/api/resources/submit` | Upload a TSV (`file`) → `resource_id` |
| POST | `/api/resources/{id}/validate` | Format checks → `valid`, `total_issues`, `issues` |
| POST | `/api/resources/agreement` | Upload two TSVs (`file_a`, `file_b`) → `agreement_percentage` and the disagreements |
| POST | `/api/resources/{id}/package` | Create the ZIP → `download_url` |
| GET | `/api/resources/{id}/package/download` | Download the ZIP |
| GET | `/api/resources` | List every resource |
| GET | `/api/resources/{id}/reports` | List the reports of a resource |
| GET | `/api/resources/{id}/reports/{name}` | Download `report.json` or `agreement.json` |
| GET | `/api/dashboard/stats` | Dashboard counters |
| GET | `/api/dashboard/activity` | The 10 latest actions |

Errors come back with status `400` (wrong input) or `404` (unknown resource) and a message in `detail`.
