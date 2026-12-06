# Contributing to the CLARIAH Resource Builder

How Team 2 works on the code and the documents of this repository. The team rules and the way we
decide are in the [README](README.md#how-we-work) and the [team charter](docs/team/2.team-charter.pdf).

## 1. Set up

You need Python **3.12 or newer** and Git.

```bash
git clone https://github.com/garazigg/Software-Project.git
cd Software-Project
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                             # everything should pass before you start
```

## 2. Pick an issue

- Every piece of work is a GitHub issue, made from the templates in
  [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/) (`story` or `task`), with its labels and the
  milestone of the sprint.
- Assign yourself, move it to **In progress** on the
  [board](https://github.com/users/garazigg/projects/4/views/1) and write the **estimated hours**.

## 3. Branch

- `main` only holds reviewed work. Never commit to `main` directly.
- Start from an up-to-date `main` and name the branch after the task:

```bash
git switch main
git pull
git switch -c F3-write-report      # <task id>-<short-description>
```

## 4. Write the code and its tests

- The code lives in `src/crb/<module>/`, the tests in `src/tests/test_<file>.py`.
- **Import with the package name**: `from crb.fs.store import store`, not `from fs.store import …`.
  The tests are run from the repository root, so only `crb.…` imports work, locally and on GitHub.
- Every public function has a docstring and at least one test for the normal case and one for each
  error it raises.
- Small test files go in `src/tests/data/`. Use only synthetic data made by the team (see
  [Data, keys and external services](README.md#data-keys-and-external-services)); never commit real
  data, `.env` or keys.
- Write code, comments, commits and documents in **English**.

## 5. Run the tests

```bash
pytest -v                          # all the tests
pytest src/tests/test_store.py -v  # one file
python scripts/demo.py             # the three modules together
```

Open the pull request only when everything passes on your computer.

## 6. Commit

- Commit with your own GitHub account.
- One commit per logical change, with a short message in the imperative:
  `Add write_report and its tests (F3)`, `Fix import in test_store`.
- Do not commit generated files (`workspace/`, `__pycache__/`, `.venv/`).

## 7. Open a pull request

```bash
git push -u origin F3-write-report
```

Then open the pull request on GitHub against `main` (or against the sprint branch, if the sprint
uses one) and fill in the [template](.github/pull_request_template.md):

- One or two lines on what it brings, and `Closes #<n>` for each issue it finishes.
- An `AI use: …` line if an AI assistant helped.
- Move the issue to **In review** on the board.

GitHub runs the tests automatically ([`tests.yml`](.github/workflows/tests.yml)) on every push and
every pull request. A pull request is merged only when:

1. the **tests** check is green, and
2. a member **who did not write it** has reviewed it and written "Approved".

After the merge, delete the branch, write the **real hours** in the issue and the sprint plan, and
move the issue to **Done**.

## 8. Releases

At the end of each sprint, with `main` green, the Scrum Master or a developer tags the release
(`v0.2` for Sprint 2, `v0.3` for Sprint 3, …):

```bash
git switch main && git pull
git tag v0.2
git push origin v0.2
```
