# Sprint 2 retrospective

Software Projects (Language Technologies)
Team 2 · Project P4 · CLARIAH Resource Builder

> Held after the Sprint 2 review, led by the Scrum Master.
> AI use: draft prepared with the help of an AI assistant (Claude) from our documents; completed and agreed by the team at the retrospective.

| | |
|---|---|
| **Team** | Team 2 |
| **Sprint** | Sprint 2, midterm (GitHub milestone "Sprint 1"), 25 November to 7 December 2026 |
| **Date** | <date> |
| **Led by** | Ángela Garrido Linares (Scrum Master) |
| **Present** | Ali Faraz · Ángela Garrido Linares · Olga Makarova · Marta Salvatierra · Garazi Garrido |

## 1. What went well (keep)

- **Our estimates were right this time:** 62.5 h real of 66 h planned (−5%), against +38% in the initial sprint.
- **Small tasks with one owner and one file** let us work in parallel without waiting for each other or editing the same file (ADR-001).
- **Everyone uploaded code to GitHub.** Every member has commits in `main` this sprint.
- **Tests and CI from the start:** 112 tests, run by GitHub Actions on every push, caught broken imports quickly.
- **We fixed problems as soon as we found them** (#51, #53, imports), even on the day of the video.
- **The demo script** shows the three modules working together, which made the review video easy to follow.

## 2. What did not go well (stop)

- **Renaming and duplicating files broke the imports** (`S6 checker.py`, a second `checks.py`, wrong imports in the FS tests).
- **Some code stayed on members' computers until the last weekend**, so the board did not show the real state of the work for several days.
- **The S5 labels did not match our real data** (17 UD tags instead of our 7 corpus tags). We found it only on the day of the video, after the `v0.2` tag was created.
- **Last-minute changes to the slides and the script**: several versions were in circulation, and some had outdated facts.
- <add or remove points at the retrospective>

## 3. Actions from the previous retrospective

| Action (retrospective 1) | Owner | Result |
|---|---|---|
| A story becomes an issue only after Olga has reviewed it and Ali has ordered it | Ali | <confirm: done / partly / not done> |
| Close or relabel old issues; never delete them | Garazi | Done: no issue was deleted; two closed by mistake were reopened |
| Each member logs estimated and real hours when a task starts and ends | Ángela | Partly: every task has estimated and real hours, but they were filled in the plan at the end, not in the issue as we worked |
| One consistency check of all documents before the review | Marta | <confirm: done / not done> |
| Every member makes at least one commit and one pull request | Garazi | Partly: every member committed; pull requests were dropped this sprint at the teacher's request |
| Planned hours ≤ capacity, and the difference shown in the sprint report | Ángela | Done: 66 h planned of 75 h; 62.5 h real, shown in the sprint report |

## 4. What we change in the next sprint (start)

| Action | Owner | How we check it at the next retrospective |
|---|---|---|
| Upload work to `main` at least every two days, even if unfinished, and move the card on the board | whole team | No task is "In progress" on the board without a commit in the last two days |
| Never rename or move a file without telling the team in the stand-ups issue; file names have no spaces | Garazi | CI passes on every push; no import errors |
| Check each module against the real corpus files, not only test data, before the review | Olga | Each module has at least one test with a real corpus file |
| Create the release tag only after the last fix, on the day the review is handed in | Ángela | The tag points to the last commit of the sprint |
| One final version of the slides and script, frozen the day before recording | Ángela | Only one version shared in the group chat |
| <add at the retrospective> | | |
