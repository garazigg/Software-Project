# Demo script · CLARIAH Resource Builder · Team 2

Project P4 · Software Project · Master HAP/LAP · EHU · 2026-27 · Final presentation, **16 December 2026** · Task G1 (#83)

> AI use: drafted with the help of an AI assistant (Claude); every command and output below was run on `main` (commit `b51735b`) and reviewed by the team.

**Presenter:** Garazi · **Length:** 5 minutes · **Machine:** Windows, PowerShell, Python 3.10, no `pip install -e` (code run with `PYTHONPATH=src`).

## What the demo shows

One story, from start to end: *an annotator hands in a TSV file; crb checks it, compares it with a second annotator and packages everything, from the command line and from the web page, and we can show with numbers that crb finds more than a person who just opens the file.*

| Time | Part | What the audience sees | User stories |
| --- | --- | --- | --- |
| 0:00 – 0:30 | 1. Quality | GitHub Actions green: 165 tests, coverage ≥ 90%, demo run in CI | (Process) |
| 0:30 – 2:15 | 2. Command line | `crb run`: 80% agreement + ZIP; file with 3 errors (exit 1); files that cannot be compared (exit 2, still packaged); quotes file | US-07, US-08 |
| 2:15 – 3:45 | 3. Web page | Submit → Schema Validation (3 issues) → Agreement 80% → invalid file refused → file over 10 MB refused | US-12 |
| 3:45 – 4:30 | 4. Evaluation | `evaluate.py`: naive check finds 0 problems, crb finds 3; chance agreement 16% vs real 80% | Evaluation report |
| 4:30 – 5:00 | 5. Close | One-sentence summary, tag `v1.0` | — |

## Before the presentation (10 minutes before our slot)

Do this **before** walking to the front. Nothing in this list is shown to the audience.

1. `git pull` on `main` (or check out tag `v1.0`).
2. Open **PowerShell window 1** (command line) in the repository root and run:

   ```powershell
   $env:PYTHONPATH = "src"
   python -c "import pandas, fastapi, uvicorn, multipart; print('ready')"
   Remove-Item -Recurse -Force workspace -ErrorAction SilentlyContinue
   python -c "open(r'$HOME\big.tsv','w').write('x\t' * 6000000)"
   cls
   ```

   - `ready` must be printed. If not: `python -m pip install pandas fastapi uvicorn python-multipart`.
   - The last command creates a 12 MB file in your user folder for the size-limit step (not in the repository).
3. Open **PowerShell window 2** (web server) in the repository root and run:

   ```powershell
   $env:PYTHONPATH = "src"
   python -m uvicorn crb.api.app:app
   ```

   Leave it running. It must say `Uvicorn running on http://127.0.0.1:8000`.
4. Open the browser with three tabs, in this order:
   1. `https://github.com/garazigg/Software-Project/actions` (logged in, last run on `main` green)
   2. `http://127.0.0.1:8000` (the crb web page, on Dashboard)
   3. The fallback video, paused at 0:00 (see the end of this document)
5. Make the text big: PowerShell `Ctrl` + mouse wheel (font ≥ 20), browser zoom 125–150%.
6. Turn off notifications (Windows: Focus assist / Do not disturb).
7. The web page loads its style (Bootstrap) from the internet. Check the classroom Wi-Fi works; without internet the page still works but looks plain.

## The script

The **Say** lines are suggestions, not text to read. Commands are typed (or pasted) in PowerShell window 1 from the repository root. The resource ids (8 letters/numbers) change on every run.

### 1. Quality: tests and CI (0:00 – 0:30)

**Do:** browser tab 1 (GitHub Actions). Click the last green run on `main` → job `pytest (3.12)` → open the step *Run the tests* and scroll to the end.

**Shows:** `165 passed`, coverage above 90% (the run fails under 90%), and the step *Run the demo script*.

**Say:** "Every push to `main` runs 165 automatic tests on Python 3.12 and 3.13. If coverage drops under 90% or the demo breaks, the build goes red. So what you see now is the same code the tests checked."

### 2. Command line (0:30 – 2:15)

#### 2a. Two annotators, agreement and ZIP (0:30 – 1:05)

```powershell
python -m crb.main.cli run scripts\sample\annotator_a.tsv scripts\sample\annotator_b.tsv
```

**Shows:**

```text
Resource 73e55a44: OK, no issues
Report: workspace/73e55a44/report.json
Package: workspace/73e55a44.zip
Resource 868d38e6: OK, no issues
...
Agreement 73e55a44 vs 868d38e6: 80.0% of 10 tokens
  sentence s0001, token 4: A=ADJ, B=ADV
  sentence s0002, token 3: A=ADV, B=ADJ
Report: workspace/73e55a44/agreement.json
```

Then show what is in the ZIP (use the first id printed):

```powershell
tar -tf workspace\<ID_A>.zip
```

**Shows:** `report.json`, `annotator_a.tsv`, `agreement.json`, `metadata.json`.

**Say:** "One command does the whole workflow: it stores a read-only copy of each file, checks the 9 columns and the 7 labels, compares the two annotators token by token and packages everything. 80% agreement, and crb tells us exactly which 2 tokens they disagree on: ADJ against ADV."

#### 2b. A file with errors (1:05 – 1:30)

```powershell
python -m crb.main.cli run scripts\sample\annotator_errors.tsv
$LASTEXITCODE
```

**Shows:**

```text
Resource 92382ddc: 3 issue(s)
  row 8, column tag: missing_value - Empty cell
  row 3, column tag: inconsistent_label - Label 'verb' should be 'VERB'
  row 6, column tag: unknown_label - Unknown label 'FOO'
...
1
```

**Say:** "Here the annotator wrote `verb` in lower case, an unknown label `FOO`, and left a cell empty. crb gives the row, the column and what to fix. Exit code 1 means: the tool worked, but the file has issues, so it can be used in scripts."

#### 2c. Files that cannot be compared (1:30 – 1:55)

```powershell
python -m crb.main.cli run scripts\sample\annotator_a.tsv src\tests\data\valid.tsv
$LASTEXITCODE
```

**Shows:**

```text
crb: error: Cannot compare ... Token mismatch between files: 4 token(s) only in A, 0 token(s) only in B. Both files were still checked and packaged: workspace/....zip, workspace/....zip
2
```

**Say:** "These two files are not annotations of the same text, so crb refuses to compare them: exit code 2. But it does not lose the work: both files were still checked and packaged. This was bug #93, found in our own code review and fixed this week."

#### 2d. Quotation marks (1:55 – 2:15)

```powershell
python -m crb.main.cli run src\tests\data\quotes.tsv src\tests\data\quotes.tsv
```

**Shows:** `OK, no issues` twice and `Agreement ...: 100.0% of 5 tokens`.

**Say:** "Real corpora have tokens that are just a quotation mark. The CSV reader treated them as quoting and broke the agreement. Bug #94: now a `\"` is read as a normal token, so the file passes and the agreement is 100%."

### 3. Web page (2:15 – 3:45)

**Do:** browser tab 2 (`http://127.0.0.1:8000`). Start on *Dashboard* for 2 seconds.

**Say:** "Not every linguist uses a terminal, so the same workflow is in a web page. It calls exactly the same code as the command line."

#### 3a. Submit and Schema Validation (2:20 – 2:55)

1. Sidebar *Submit Resource* → choose `scripts\sample\annotator_errors.tsv` → *Upload Resource*.
   **Shows:** `Resource submitted successfully.` with the file name and its Resource ID.
2. Sidebar *Schema Validation* (the id is already filled in) → *Run Validation*.
   **Shows:** `Resource Invalid`, `Total Issues: 3` and a table with row, column, type and message (same 3 issues as the command line).

**Say:** "Same file, same 3 issues, but now in a table the annotator can read."

#### 3b. Agreement (2:55 – 3:20)

1. Sidebar *Agreement Analysis* → File A: `scripts\sample\annotator_a.tsv`, File B: `scripts\sample\annotator_b.tsv` → *Compare Annotations*.
   **Shows:** `Agreement Analysis Completed`, **80%**, both file names.
2. Change File A to `scripts\sample\annotator_errors.tsv` → *Compare Annotations* again.
   **Shows:** `Agreement not computed: annotator_errors.tsv has 3 format issue(s). Check it in Schema Validation (resource ...)`.

**Say:** "80%, the same number as the command line. And if one file is wrong, the web refuses to compute an agreement on bad data and tells you where to look. Before bug #92 was fixed, the web skipped this check."

#### 3c. Size limit (3:20 – 3:45)

1. Sidebar *Submit Resource* → choose `big.tsv` in your user folder (`C:\Users\<you>\big.tsv`) → *Upload Resource*.
   **Shows:** `big.tsv is larger than 10 MB. Use the command line (crb run) for big files.`
2. Optional, if time: sidebar *Dashboard* shows the counters (resources, validations, agreement checks).

**Say:** "The web server refuses files over 10 MB so one upload cannot block it; big corpora go through the command line, which has no limit."

### 4. Evaluation: what does crb add? (3:45 – 4:30)

**Do:** PowerShell window 1, `cls` first.

```powershell
python scripts\evaluate.py
```

**Shows** (point at the first table):

```text
file                              naive check  crb issues  chance agr. %  crb agr. %
annotator_a.tsv                             0           0           16.0        80.0
annotator_b.tsv                             0           0           16.0        80.0
annotator_errors.tsv                        0           3              -           -
```

and at the end the *ERROR ANALYSIS* (linguistic failures vs engineering failures).

**Say:** "This is our baseline. Opening the file as a table, which is what people do without crb, finds 0 problems in the file with errors; crb finds 3. And two annotators picking labels at random with the same frequencies would agree 16% of the time; ours agree 80%, so the agreement means something. Every number in our evaluation report comes from this one command."

### 5. Close (4:30 – 5:00)

**Do:** browser tab 1, repository page with tag `v1.0` (or the README).

**Say:** "So: one command or one web page, every file checked, compared and packaged, 165 tests behind it, and it is all in release v1.0 with a README to install it in ten minutes. Thank you, we are happy to take questions."

## If something goes wrong (fallback)

**Rule:** if a step fails or hangs for more than **10 seconds**, do not debug in front of the audience. Say *"Let me show you the recording of this step"*, switch to browser tab 3 and play the video from that part's timestamp. Then go back to the live demo for the next part if it is working.

| Problem | What to do |
| --- | --- |
| `No module named crb` | `$env:PYTHONPATH = "src"` was not set in this window (or you are not in the repository root). Set it and repeat. |
| `No module named pandas / fastapi / uvicorn / multipart` | Go to the video. After the demo: `python -m pip install pandas fastapi uvicorn python-multipart`. |
| Web page does not open | Look at PowerShell window 2. If the server stopped, run `python -m uvicorn crb.api.app:app` again (5 seconds). If `address already in use`, add `--port 8001` and open `http://127.0.0.1:8001`. |
| Web page has no style (plain HTML) | No internet: the page still works, continue. |
| GitHub does not load | Skip part 1, say "165 tests, coverage over 90%, green on every push", go to part 2. |
| Out of time | Skip 2d and 3c (each is only one sentence). Never skip part 4: it is the evaluation. |

### Fallback video

- **Who / when:** Garazi records it on **15 December** after the rehearsal, on the same machine, following this script exactly (same commands, same order).
- **How:** OBS Studio (records the whole screen in one clip, recommended) or Windows Game Bar (`Win` + `Alt` + `R` to start and stop; it records only one window, so record the PowerShell parts and the browser parts as separate clips).
- **Length:** at most 5 minutes, no sound needed (Garazi talks over it live).
- **Where:** a copy on the laptop (opened in tab 3 or a video player) **and** a copy on a USB stick / Google Drive, in case the laptop fails. Link it in the eGela delivery.
- **Timestamps:** write the start time of each part here after recording, so you can jump straight to it:

| Part | Starts at |
| --- | --- |
| 1. Quality (GitHub Actions) | 0:00 |
| 2. Command line | |
| 3. Web page | |
| 4. Evaluation | |
| 5. Close | |

## After the demo

- Close the server (`Ctrl` + `C` in window 2).
- Delete the test data: `Remove-Item -Recurse -Force workspace; Remove-Item $HOME\big.tsv`.
