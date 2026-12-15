# How we used AI assistants

> AI use: drafted with the help of an AI assistant (Claude) and reviewed by the team.

Team 2 · P4 CLARIAH Resource Builder (`crb`) · Software Project (Language Technologies), master HAP/LAP, UPV/EHU.

`crb` is a command-line tool and web page that stores a TSV annotation file read-only, checks its format (Schema checks S1–S5), computes the agreement between two annotators (percentage) and packages everything in a ZIP.
This file says which AI assistants we used, for what, the rules we followed, and concrete cases where the AI was wrong.

## 1. Assistants we used

| Assistant | Used by | Mainly for |
|---|---|---|
| Claude (Anthropic), in the chat and in coding sessions | the whole team | drafts of documents, code and tests; reviews; explanations; step-by-step help with Git and GitHub |
| [TO CHECK: other assistants, e.g. ChatGPT, Copilot] | [TO CHECK] | [TO CHECK] |

## 2. What each member used them for

| Member | Role | What the AI helped with |
|---|---|---|
| Ali Faraz | Product Owner | [TO CHECK] |
| Ángela Garrido Linares | Scrum Master | [TO CHECK] (sprint plans, reports and retrospectives were drafted with Claude from our documents and completed by the team) |
| Olga Makarova | Developer | [TO CHECK] |
| Marta Salvatierra | Developer | Sprint 2: drafts of the Schema checks S3 and S5. Sprint 3: integration test (M4), manual test checklist and step-by-step help to run the tests on the university PC (T1), `data/README.md`, `.gitignore`, `.env.example` (D1), `CONTRIBUTING.md`, `LICENSE` and README fixes (D3), this file (D2), README quick start (Q1) |
| Garazi Garrido | Developer | [TO CHECK] (Sprint 3 fixes of the orchestrator and the web, R1; demo script; evaluation baseline) |

## 3. Our rules

1. **The owner understands what they upload.** Every piece of AI code is read, run and tested by the member who uploads it, and that member can explain it at the defence (risk R-14 in [`docs/risks/risks.md`](docs/risks/risks.md)).
2. **Every function has its own tests**, so a wrong AI draft shows up as a red test; the tests run on GitHub on every push.
3. **We check AI claims against the real thing**: the code, the real data files and the output of the commands, not what the AI says they do.
4. **We say when AI was used:**
   - documents have the line `> AI use: …` at the top;
   - commits that used AI end with `(AI-assisted)` (we have no pull requests, so the commit message is where we say it);
   - commits made directly by an AI coding session appear in the history with the author `Claude`.
5. **No data or keys go to the AI** beyond the synthetic sample files of the repository.

## 4. What the AI got wrong, and how we found it

| # | What went wrong | How we found it | What we did |
|---|---|---|---|
| 1 | S5 (drafted by Marta with an AI assistant) checked the **17 Universal Dependencies UPOS tags** instead of the **7 tags** of our corpus (`NOUN, PROPN, VERB, ADJ, ADV, OTHER, PUNCT`), so every `OTHER` was a false error. The AI followed the Sprint 2 plan, which also said 17 UD tags, and did not notice that the real files use 7. | Olga, **without AI**, while reading S3 and S5 to explain the module set-up: she knew the real file format from her S1 work | Fixed by Olga (#51); the 7 tags are now in the Schema README and tested |
| 2 | S3 and S5 (drafted by Marta with an AI assistant) gave **wrong row numbers after blank lines**: the AI computed the row as position + 2, which is only right until the first blank line between sentences. | Olga, **without AI**, in the same reading: she knew from S1 that the real files have blank lines between sentences | Fixed by Marta (#53) |
| 3 | To install on the university PC (Python 3.10, the project asks for 3.12), the AI proposed `pip install --ignore-requires-python -e ".[dev]"`. The command line worked, but **the web part and its tests broke**: the flag made pip install versions of FastAPI, Starlette and python-multipart that need Python 3.11+. | Running the whole test suite (`pytest`), not only `crb --help` | Install the dependencies first without the flag (pip then picks versions for 3.10), and only `crb` itself with `--ignore-requires-python --no-deps`; written in the README quick start |
| 4 | In the manual tests the AI wrote commands with **placeholders** (`CODIGO1`, `A`, `B`) instead of the real resource ids, and they were copied literally. | The commands answered "Unknown resource id 'A'" | We asked for commands with the real ids; the mistake became a useful test case (C20, unknown id) |
| 5 | Our task description suggested an optional `CRB_WORKSPACE` setting in `.env.example`, but **`crb` reads no environment variables** (the `workspace` folder is fixed in the code). | Searching the code before writing the file | `.env.example` only explains that `crb` needs no variables |
| 6 | [TO CHECK: one example from each member] | | |

## 5. What we learned

- AI drafts are fast, but they must be checked against the code, the data and the commands; the tests caught most problems.
- Some errors were only found by a person who knew the real data (cases 1 and 2): the AI did not see them, and Olga found them by reading the code. Reviewing each other's code is as important as the tests.
- Asking the AI to explain the code line by line helped us defend it ourselves.
- Being open about AI use (lines in documents, `(AI-assisted)` in commits) made it easy to see what needed a careful review.
