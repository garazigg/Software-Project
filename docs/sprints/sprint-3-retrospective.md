# Sprint 3 retrospective

Software Projects (Language Technologies)
Team 2 · Project P4 · CLARIAH Resource Builder

> Held at the end of Sprint 3, led by the Scrum Master.
> AI use: draft prepared with the help of an AI assistant (Claude) from our repository and documents; completed and agreed by the team at the retrospective.

| | |
|---|---|
| **Team** | Team 2 |
| **Sprint** | Sprint 3, final (GitHub milestone "Sprint 2"), 9 to 16 December 2026 |
| **Date** | Wednesday 16 December 2026 |
| **Led by** | Ángela Garrido Linares (Scrum Master) |
| **Present** | Ali Faraz · Ángela Garrido Linares · Olga Makarova · Marta Salvatierra · Garazi Garrido |

## 1. What went well (keep)

- **The product works end to end:** command line and web, checksum and action log, 174 tests, 97% coverage.
- **Two rounds of manual tests** (command line and web, 37 cases each) found bugs #92 and #93 before the presentation; each one became an issue, was fixed with a test and checked again.
- **One issue per task**, including documents and rehearsals, so the board showed what was left.
- **Writing documentation helped find problems:** describing the architecture showed that the agreement step read quote tokens differently from the checks (#94).
- **Honest use of AI:** every member wrote in `AGENTS.md` what the AI got wrong and how we noticed.
- **Hours:** 54.5 h real of 63.5 h estimated (−14%), within the 15 h per person.

## 2. What did not go well (stop)

- **Code arrived late:** the code planned for 13 December arrived on 15 December, and the checksum and the log on the night of 15 December.
- **Tasks depended on each other:** tests waited for the code, the reports for the results, the slides for everyone's part of the script.
- **A late upload broke the tool for some hours** (code pasted from a chat with wrong indentation); the tests caught it.
- **A tag was created too early again:** `v1.0.0` on 13 December, before the last fixes.
- **Documents went out of date during the last day** (release note, traceability and technical report said different things about the checksum and the log) and had to be aligned.

## 3. Actions from the previous retrospective

| Action (retrospective 2) | Owner | Result |
|---|---|---|
| Upload work to `main` at least every two days, even if unfinished, and move the card on the board | whole team | Not met: after 9 December, most code and documents arrived on 13–15 December |
| Never rename or move a file without telling the team; file names have no spaces | Garazi | Partly: no import broke because of a rename, but the final UML file names still have spaces |
| Check each module against the real corpus files, not only test data | Olga | Done: the evaluation report runs every check and the agreement on the real corpus files |
| Create the release tag only after the last fix | Ángela | Partly: `v1.0.0` was created too early on 13 December; it was deleted and the final tag `v1.0` was created on the last commit |
| One final version of the slides and script | Ángela | Partly: one shared script that every member filled in, but the slides were only finished on the day of the presentation |

## 4. What we would change in a next sprint (start)

| Action | Why |
|---|---|
| Plan the tasks that others depend on first, with an earlier deadline | Dependencies were the main cause of waiting this sprint (risk R-27) |
| Upload small pieces every day and run the tests before uploading | A late, large upload broke the tool on the last night |
| Update every document in the same commit as the code it describes | The release note, traceability and technical report disagreed for some hours |
| Create the tag only from the Scrum Master's final check, never to test the release workflow | The tag was created too early twice (`v0.2`, `v1.0.0`) |
