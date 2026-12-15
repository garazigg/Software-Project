# Contributing to the CLARIAH Resource Builder

> AI use: drafted with the help of an AI assistant (Claude) and reviewed by the team.

How Team 2 really works on the code and the documents of this repository. The team rules and the way
we decide are in the [README](README.md#how-we-work) and the [team charter](docs/team/2.team-charter.pdf).

## 1. Set up

You need Python **3.12 or newer** and Git. (On a computer with an older Python, see the quick start
in the [README](README.md).)

```bash
git clone https://github.com/garazigg/Software-Project.git
cd Software-Project
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                             # everything should pass before you start
```

## 2. Pick an issue

- Every piece of work is a GitHub issue (story, task or bug), with its labels and the milestone of
  the sprint. Bugs found in the manual tests get the label `bug` and are assigned to the owner of
  the module.
- When you start, move its card to **In progress** on the
  [board](https://github.com/users/garazigg/projects/4/views/1).

## 3. Write the code and its tests

- The code lives in `src/crb/<module>/`, the tests in `src/tests/test_<file>.py`.
- **Import with the package name**: `from crb.fs.store import store`, not `from fs.store import …`.
- Every public function has a docstring and at least one test for the normal case and one for each
  error it raises.
- Small test files go in `src/tests/data/`. Use only synthetic data made by the team (see
  [`data/README.md`](data/README.md)); never commit real data, `.env` or keys.
- Write code, comments, commits and documents in **English**.

## 4. Run the tests

```bash
pytest                             # all the tests
pytest src/tests/test_store.py -v  # one file
```

Upload your change only when everything passes on your computer.

## 5. Upload directly to `main`

We **do not use pull requests or branches**: everyone uploads directly to `main` (decision of the
teacher for Sprint 3). Until 9 December some code changes went through pull requests (#56–#61);
since then we upload directly (one exception: #96, opened by an AI assistant session and merged by
Garazi). You can upload with Git or from the GitHub web page ("Add file" or the pencil ✏️).

```bash
git pull                           # get the latest main first
git add <files>
git commit -m "M4 #62: integration test on the sample files (AI-assisted)"
git push
```

- Commit with your own GitHub account.
- The commit message starts with the **task id and the issue number**, so GitHub links it to the
  issue: `T1 #67: CLI manual tests round 1`.
- If an AI assistant helped, add **`(AI-assisted)`** at the end of the message, and an
  `AI use: …` line at the top of the documents. See [`AGENTS.md`](AGENTS.md).
- Do not commit generated files (`workspace/`, `__pycache__/`, `.venv/`).
- Because there is no review before `main`, check the result yourself: GitHub runs the tests on
  every push ([`tests.yml`](.github/workflows/tests.yml)). If the **tests** check turns red, fix it
  at once.

## 6. Finish the task

1. Tick the checklist of the issue, if it has one.
2. Write your **real hours** in the sprint plan (`docs/sprints/`).
3. Close the issue with a short comment saying what was done and in which commit. Never delete an
   issue.

Stand-ups are written as comments in the stand-ups issue of the sprint on class days.

## 7. Releases

At the end of each sprint, with `main` green, the Scrum Master or a developer tags the release
(`v0.2` for Sprint 2, `v1.0` for the final delivery):

```bash
git pull
git tag v1.0
git push origin v1.0
```
