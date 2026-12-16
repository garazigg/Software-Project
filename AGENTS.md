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
| Ali Faraz | Product Owner | As Product Owner, I used Claude to understand project requirements, clarify user stories and acceptance criteria, and coordinate my work on the FS module. It also helped me understand SHA-256 checksum implementation, write and verify unit tests, check action logging functionality, run the complete test suite, and follow Git/GitHub workflows. I reviewed the code and verified the results myself, with all 174 tests passing locally. |
| Ángela Garrido Linares | Scrum Master | Sprint plans, sprint reports and retrospectives (drafted with Claude from our documents and completed by the team); texts of the GitHub issues; risk register. The task sheet (one row per task with owner, file, hours and a ready AI prompt) was built with Claude, but it is our own way of managing the project so that everyone could work in parallel. I also used Claude as a log: after each message it told me what had changed on GitHub and kept a document of the tasks I completed, to follow the flow of the sprint. Step-by-step guidance for the manual tests of the web (T2). For the speaker script, I decided the structure of the presentation and did not accept the AI's own versions |
| Olga Makarova | Developer | Code, tests, UML diagrams and reports (CI with the coverage gate, technical report, evaluation report, module READMEs). Always the same workflow: first Claude explained the task and I asked questions until everything was clear; then it wrote the code, test, diagram or report; I reviewed every part and challenged it with more questions, usually over several rounds; and I ran everything myself before uploading |
| Marta Salvatierra | Developer | Sprint 2: drafts of the Schema checks S3 and S5. Sprint 3: integration test (M4), manual test checklist and step-by-step help to run the tests on the university PC (T1), `data/README.md`, `.gitignore`, `.env.example` (D1), `CONTRIBUTING.md`, `LICENSE` and README fixes (D3), this file (D2), README quick start (Q1) |
| Garazi Garrido | Developer | A guide for the code: Claude explained how to join the modules, drafted the code and tests of the command line, the web and the bug fixes (R1), drafted the demo script and gave the exact Git commands. I ran every command on my own computer, marked the commits where AI helped as `(AI-assisted)`, and only moved on when the CI on GitHub was green |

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
| 6 | **Ángela:** Claude changed the team's task spreadsheet when I had not asked it to | I saw rows that I had not changed | I asked it to restore the previous version; since then, the AI only changes the files we ask for |
| 7 | **Ángela:** Claude wrote "pull request" in the plan and in issue texts, although we had decided not to use them | Reviewing every text before uploading it | Replaced with commit references; the rule is now in `CONTRIBUTING.md` (D3) |
| 8 | **Ángela:** Claude told me several times on 15 December that there were "no changes on GitHub", although teammates had uploaded commits (it was filtering by the wrong dates) | The new commits were visible in the repository | I checked the commit list myself; we do not take an AI's summary of the repository as the truth |
| 9 | **Ángela:** in my log of completed tasks, Claude wrote that the slides and script (P4) were finished, when the team was still filling in the script | I read the log and knew the task was still open | Corrected the log; the task stays open until every part is done |
| 10 | **Ángela:** Claude proposed its own structures for the final presentation (one slide per topic), which did not fit how we wanted to present | Comparing them with the teacher's list and with our idea | I decided the structure myself: I open with how we organised the project, each member explains one part, I close with the difficulties |
| 11 | **Olga:** when I set up the 90% coverage gate (C1), Claude's first instructions were incomplete | I asked: "don't we also need to change the workflow and `pyproject.toml`?" | Added the coverage tool (`pytest-cov`) to the dependencies and the threshold to the workflow; the CI now fails under 90% |
| 12 | **Olga:** in the technical report (D5), Claude wrote a reason for one of our design changes that sounded logical but was a guess | I knew the real reason for the change | Replaced it with the real reason; we do not let the AI explain our decisions for us |
| 13 | **Garazi:** Claude created extra branches in our GitHub repository without being asked | Looking at the branch list | Removed them; we only work on `main` |
| 14 | **Garazi:** in the demo script, Claude used names of web buttons that do not exist | Checking the script against the real web page | Corrected with the exact button names |
| 15 | **Garazi:** Claude's install instructions assumed Python 3.12, but my computer has Python 3.10, so they failed | Running them on my own computer | Installed with the steps that work on 3.10, now in the README quick start |
| 16 | **Ali Faraz:** AI assistant initially proposed a system design and workflow that did not fully match the client's understanding of the required functionality. Some features were missing, while others overlapped or duplicated responsibilities between modules. | I reviewed the proposed design from the Product Owner's perspective, comparing the workflow with the client's requirements and identifying missing and overlapping functionalities. | Refined the system flow, clarified module responsibilities and adjusted the requirements to ensure each functionality had a clear purpose without duplicating another module's responsibilities. |
## 5. What we learned

- AI drafts are fast, but they must be checked against the code, the data and the commands; the tests caught most problems.
- Some errors were only found by a person who knew the real data (cases 1 and 2): the AI did not see them, and Olga found them by reading the code. Reviewing each other's code is as important as the tests.
- Asking the AI to explain the code line by line helped us defend it ourselves.
- Being open about AI use (lines in documents, `(AI-assisted)` in commits) made it easy to see what needed a careful review.
