# Final presentation · Speaker script · Team 2

Project P4 · CLARIAH Resource Builder (`crb`) · Software Project (Language Technologies) · 16 December 2026

> AI use: structure decided by the Scrum Master; drafts prepared with the help of an AI assistant (Claude); each member wrote and reviewed their own part.

## 0 · Ángela · Opening: how the presentation and the project are organised (about 2 minutes)

### How the presentation is organised (about 20 seconds)

*Slide: title and team.*

Good morning. We are Team 2, and our project is P4, the CLARIAH Resource Builder. I am Ángela, the Scrum Master.

I will start by explaining how we organised ourselves. Then each of my colleagues explains one part of the project and what they did in this last sprint, including how they used AI: Ali, our Product Owner, with the client and the purpose of the tool; Olga with the architecture and the documentation; Garazi with the Python tools and Git; and Marta with the tests. I will close with the difficulties we had and how we solved them, and then Garazi will run the live demo.

### General part · how we organised the whole project (about 40 seconds)

*Slide: the three sprints and the board.*

We worked with Scrum in three sprints. The initial sprint had no code: we formed the team, met the client, and wrote the vision and the backlog. In Sprint 2, the midterm, we built the three modules and tagged v0.2. In Sprint 3 we joined everything with the command line and the web, tested it and finished the documentation.

Every task is a GitHub issue with an owner, a label and a milestone, and it moves on the project board from Backlog to Done. Bugs are issues too, with the label bug: when the manual tests found one, it got its own issue, and the commit that fixed it closed it automatically. For our stand-ups — what each of us did, what we do next, and what is blocking us — we used one GitHub issue per sprint, where everyone wrote a short comment on class days.

Each task logs estimated and real hours, and that is how we improved: in the initial sprint we were 38% over our estimate; in Sprint 2, with small tasks of one owner and one file, we finished 5% under.

### Sprint 3 part · how we organised this sprint and what I did (about 1 minute)

*Slide: Ángela · Sprint 3 and AI.*

This sprint was short: one week, from 9 to 16 December. Before planning, I checked GitHub: part of the code was already done, so it went to an "Already done" table. Then I wrote the plan with small tasks, one owner and one file each, at most 15 hours per person, and created one issue per task, 32 in total, rehearsals for today included.

To manage it, we also used our own task sheet: one row per task, with its owner, its file, its hours and a ready AI prompt, so that everyone could start alone and we could all work in parallel.

During the sprint, I followed up on everyone's work: I checked that each task was done and reflected on GitHub, and I moved issues on the board when they were not up to date.

When something was missing, teammates told me, and I passed it on to the right person. This sprint, I also tracked the dependencies between tasks: the tests waited for the code, the evaluation report for the baseline, the technical report for the checksum and the log, and the slides for everyone's part of the script. So I told each person when they could go on.

I also reviewed the risk register, completed retrospective 2, and did the manual tests of the web: 16 cases in each round. Every case is tracked in one document, docs/testing/manual-tests.md, together with Marta's tests of the command line: what we did, what we expected, what happened, and the bugs we found.

How I used AI. I used Claude in two ways. First, to draft documents: the sprint plan, the texts of the issues, the risk register and the retrospectives. Second, as a log: after each message we exchanged, it told me whether something had changed on GitHub, so I could keep track of the team's work more easily.

At the start, I gave it the eGela requirements, so it adapted every suggestion to them. But it was not always up to date: some requirements changed during the classes, and I had to correct things in the process and update my prompts. That caused some errors. Sometimes it did not tell me about changes on GitHub, and it did not always remember that the instructions had changed. So I learnt to check everything against the real thing — GitHub and what the teacher said in class — before using it.

Ali, over to you

## 1 · Ali · Purpose and client (about 2 minutes)

### General part · the whole project (about 1 minute)

*Slide: purpose of the tool and the client meetings.*

Our client is Jon, the technical coordinator and data steward of CLARIAH-EUS. His problem is simple to say: before a linguistic resource goes into the infrastructure, someone has to check that its format is correct, measure how far two annotators agree, and package everything — without ever touching the original file.

So we built the CLARIAH Resource Builder, crb. It takes one or two annotated TSV files, keeps a read-only copy of each, checks the format, computes the agreement between two annotators and packages the copy, the metadata and the reports in one ZIP. It works from the command line and from a web page.

As Product Owner, I led every conversation with the client. In the initial sprint we had five meetings with Jon. They gave us twelve confirmed requirements, CR-01 to CR-12, and in Meeting 5 we agreed the final scope with him: some ideas, like metadata forms, stayed out as future work. From those requirements we wrote the user stories, and I ordered the product backlog, so that every sprint the team worked on what mattered most to the client.

### Sprint 3 part · Ali (about 1 minute)

*Slide: Ali · Sprint 3 and AI.*

**Sprint 3 – My Contributions**


**Requirements Traceability (B1)**

- Connected client requirements → User Stories → Tests.
- Tracked client acceptance for each requirement.

**Release Documentation (D4)**

- Prepared the release notes for the final delivery.

**File Integrity (F5) – Done**

- The SHA-256 checksum of every original is saved in metadata.json, with its test.

**Action Logging (F6) – Done**

- Every action (submit, check, agree, package) is written to log.jsonl, which goes into the ZIP, with its tests.

**Milestones (B2) – Done**

- "Future work" milestone and milestone names updated in the board, the backlog and the README.

**Final Scope**

- Delivered functionality based on the agreed project scope.
- Future work: Cohen's Kappa and metadata forms.

**How I Used AI**

- Helped understand requirements, plan tasks and understand implementation.
- Supported test writing and Git/GitHub workflows.
- AI mistake: its initial system design did not fully match the client requirements. I identified this by comparing it with the agreed requirements and clarified module responsibilities.

## 2 · Olga · Architecture, documentation and evaluation (about 2 minutes)

### General part · the whole project (about 1 minute)

*Slide: component diagram (docs/uml) and the list of documents.*

The tool is built in layers. At the top there are two doors for the user: the command line and the web page. Both talk only to one piece, the Orchestrator, which decides the order of the steps: store, check, compare, package, and writes every step to an action log. The Orchestrator talks to a Facade, and the Facade reaches the three modules that do the real work: FS for everything that touches files, including the SHA-256 checksum and the action log, Schema for the format checks, and Agreement for the agreement between annotators. Each layer only knows the next one through an interface, so we can add a new module without changing the others.

We built it step by step: in Sprint 2 each module was built and tested on its own, and in Sprint 3 the command line and the web joined them, and the FS module got the checksum and the action log. Inside the Schema module we took one design decision that we wrote down in ADR-001: each format check, S1 to S5, is one function in its own file, and a SchemaChecker class runs them all and joins their issues. That way, two people could write checks at the same time without touching the same file, each check is tested on its own, and a new check only needs one new file.

For documentation, everything is in the repository: the README with the quick start, a usage guide for the command line and the web, a README for each module, the technical report with the final architecture and what changed since the first specification, and the evaluation report. Its numbers come from one command, scripts/evaluate.py: on the sample files crb finds the 3 planted format errors that just opening the file as a table does not find. On the real corpus, all four files pass every check, and the annotators agree 87% and 89%, against about 23% that two random annotators would reach by chance.

### Sprint 3 part · Olga (about 1 minute)

*Slide: Olga · Sprint 3 and AI.*

In Sprint 3 I worked on quality and documentation. I set up the CI: the tests run on Python 3.12 and 3.13 and fail if coverage drops below 90 percent; we are at 97. A version tag builds the release automatically, which is how v1.0 was made.

The diagrams are written in PlantUML. Claude drafted the PlantUML code and drew the pictures; I checked them against the code and uploaded them.

I wrote the technical report and the evaluation report with its script, and updated the module READMEs.

What I learnt: writing documentation is also a kind of testing. To describe the architecture I had to explore every module, and I found that the agreement step read files with quote tokens differently from the checks, though no test caught it. Garazi fixed it with tests.

I used Claude to draft code, tests, diagrams and reports. My workflow was always the same. First I asked Claude to explain the task, and I asked questions until everything was clear. Then I asked it to write the code, the test, the diagram or the report. I reviewed every part of the result and challenged it with more questions, usually over several rounds. I ran everything myself before uploading.

It also made mistakes. When I set up the 90 percent coverage gate, its first instructions were incomplete. I asked: "don't we also need to change the workflow and pyproject.toml?" And I was right: the coverage tool had to be added to the dependencies, and the threshold to the workflow. Claude can also invent things, for example in the technical report it wrote a reason for one of our changes that sounded logical but was a guess.

## 3 · Garazi · Python tooling and Git workflow (about 2 minutes)

### General part · the whole project (about 1 minute)

*Slide: the tooling chain and the Git workflow.*

crb is a normal Python package, for Python 3.12 or newer. Everything is described in one file, pyproject.toml: the code lives in src/, the dependencies are split into extras — web for FastAPI and uvicorn, dev for pytest and pytest-cov — and installing with pip install -e ".[dev]" gives you the crb command. The web page is a FastAPI app that you start with uvicorn and open in the browser on your own computer.

GitHub Actions runs all the tests on every push, on Python 3.12 and 3.13, and the run fails if coverage goes under 90%. When we create a tag that starts with v, a second workflow runs the tests again, builds the package and publishes a GitHub release.

About Git: in Sprint 2 we worked with branches and pull requests. From 9 December, following the teacher's decision, we upload directly to main. Every commit message starts with the task ID and the issue number, for example T2 #68, and ends with (AI-assisted) when AI helped, so each change is linked to its task. A commit that says Closes #92 closes the bug issue by itself. Each sprint ends with a tag: v0.2 for the midterm and v1.0 today.

*Slide: licence.*

All our dependencies — pandas, FastAPI, uvicorn, pytest and the others — have permissive open-source licences: MIT, BSD or Apache. None of them is copyleft, so we could choose our own licence, and we chose MIT, the simplest open one. The README lists each dependency with its licence.

### Sprint 3 part · Garazi (about 1 minute)

*Slide: Garazi · Sprint 3 and AI.*

What was difficult was joining the modules. Each module worked and passed its own tests, but when I connected them, they did not always agree. For example, Schema called the label column "tag" and Agreement expected "label", and the agreement step read quote tokens differently from the checks. No single module was wrong. The bugs were in the joins. What I learnt is that integration needs its own tests, and that the interfaces between modules must be agreed by everyone before we start writing code.

How I used AI. I used Claude as a guide for the code. It explained how to join the modules, drafted the code and the tests for the command line, the web and the bug fixes, and gave me the exact Git commands. I ran every command on my own computer, commits where AI helped are marked "AI-assisted" so it is visible in the history, and I only moved on when the CI on GitHub was green.

It also got things wrong. Once it saved extra branches in our GitHub repository without being asked; I noticed when I looked at the branch list. In the demo script it used web button names that do not exist; I noticed because I checked it against the real web page. And its install instructions assumed Python 3.12, but my computer has 3.10, so they failed.

My lesson: the AI is fast, but I always check it against the real repository and the real tool.

## 4 · Marta · Testing and coverage (about 2 minutes)

### General part · the whole project (about 1 minute)

*Slide: automatic tests, coverage and manual tests.*

We tested at two levels. First, automatic tests with pytest. From Sprint 2, every module had its own tests, one test file per check, and GitHub Actions ran them on every push: at the midterm we had 112 tests. Today there are 174 tests, they all pass, and they cover 97% of the code. The CI fails if coverage goes under 90%, and every bug we fixed came with a new test, so the same bug cannot come back without us noticing.

Second, manual tests, because some problems only appear when a person uses the tool. In Sprint 3 we did two rounds: I tested the command line and Ángela the web page, with normal files and with edge cases — an empty file, a file that is not TSV, two files that cannot be compared, a file with format errors. In the first round, 37 cases, we found two bugs; each one became a GitHub issue with the label bug, was fixed with a test and checked again in the second round. Everything is written in docs/testing/manual-tests.md.

### Sprint 3 part · Marta (about 1 minute)

*Slide: Marta · Sprint 3 and AI.*

In this sprint I tested the command line by hand, in two rounds of 21 cases. In the first round I found bug #93: when two files could not be compared, the tool stopped and made no ZIP. Garazi fixed it, and in the second round all 21 cases passed.

I also wrote the integration test. It runs the whole tool on the sample files and checks three things: the agreement is 80%, the ZIP has all the reports, and the original files do not change, byte by byte.

And I finished the documents for the delivery: the quick start for the instructor at the top of the README, CONTRIBUTING with our real workflow, the MIT licence, the data README and AGENTS.md.

What I learnt: the university PCs have Python 3.10, and our project asks for 3.12. So I tested the quick start on a clean folder there, and added a step for older Python versions.

How I used AI. I used Claude to draft the integration test and the documents, and to guide me step by step through the manual tests. It also made mistakes. Its first way to install on Python 3.10 seemed to work, but it broke the web part. We only saw it when we ran all the tests, not just one command. And in Sprint 2, two of my Schema checks drafted with AI gave wrong row numbers and used the wrong list of labels. Olga found both by reading the code. So the lesson is: the AI follows what you tell it, not the real data. A person has to check.

## 5 · Ángela · Closing: difficulties and how we solved them (about 1 minute)

*Slide: events and difficulties → what we changed.*

To close, the difficulties we had, and what we did about them.

In general, our first challenge was the team itself: three of us come from languages and linguistics, and two from computer science, so some of us had never used GitHub or written tests. We solved it by helping each other, with small tasks of one owner and one file, so everyone could work alone and in parallel. Every time, the retrospective turned the problem into a rule for the next sprint, and the risk register helped us see problems coming.

Our second challenge was estimating. As I said at the beginning, in the first sprint we were 38% over our hours, and in the midterm sprint 5% under. In this sprint we estimated 63.5 hours and used 54.5, so we were 14% under. This time we overestimated: most tasks were documents and tests on code that already worked, and they took less than we expected. The one place that took more was coordination: as Scrum Master I used 2 hours more than planned, following up on the tasks that depended on each other.

In this sprint, the hardest part was time, and how our tasks depended on each other. Until now our tasks had been independent, but this sprint was mostly testing and documenting what others had built, so some waiting was unavoidable: the tests waited for the code, the reports for the results, and the slides for everyone's part of the script. And some code arrived later than planned.

What we learnt is that small tasks, a visible board and honest retrospectives make problems appear early, when they are still easy to fix.

Thank you. Now Garazi will show you the tool working live.

## 6 · Demo

Demo (5 minutes, Garazi at the computer) — follow docs/sprints/demo-script.md. The teacher asks to see:

1. the tests running (pytest with coverage);
2. a CI run on GitHub Actions;
3. the documentation in the repository;
4. the application on real data, on the command line and on the web page.

After the demo: Jon's acceptance and the individual questions (5 minutes). Anyone may be asked about any part, so everyone should be able to run crb run and open the web page.
