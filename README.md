# Prog 1 — a tested, week-by-week C course

A complete, runnable study repo for **BME VIK «A programozás alapjai 1»**
(InfoC Prog 1), built from the course material in
`Info.zip → Info/1. félév/Prog 1`, plus the extras that are needed for a top
grade (5): hash tables, graphs/BFS, qsort/bsearch, function pointers, testing,
complexity, and exam technique.

Every week has:

- a lesson (the theory, with examples),
- 3–6 small tasks to write **from scratch**,
- **automated tests** for every task (input/expected output pairs),
- a checker that compiles your program and tells you exactly which case failed.

The endgame is four projects and a flagship (metro network manager + route
planner), each with its own test suite.

## Quick start

You need a C compiler (GCC/MinGW, clang, or MSVC) and Python 3.

```sh
# check one week (after writing work/t01.c, ...)
python tools/check.py weeks/week01-types-and-control

# check everything you have attempted
python tools/check.py all
```

Write solutions in the week's `work/` folder, named after the task id:

```
weeks/week01-types-and-control/work/t01.c
weeks/week01-types-and-control/work/t02.c
```

A task is done when:

1. it compiles with `-std=c17 -Wall -Wextra -Wpedantic` and **no warnings**,
2. all its cases pass,
3. if it uses `malloc`, `debugmalloc`/AddressSanitizer reports nothing.

`python tools/check.py weeks/... --task t01` runs a single task.
`make check` runs everything. Add `--strict` to treat compiler warnings as
failures (use it before the exam).

## Recommended workflow: fork, branch, work

Do not solve the tasks on `main`. Keep `main` identical to the course so you can
always reset, compare, and pull updates.

1. **Fork** this repository on GitHub (or copy the folder if you are offline).
2. Clone your fork and enter it:

   ```sh
   git clone https://github.com/<you>/prog1.git
   cd prog1
   ```

3. Create a long-lived work branch:

   ```sh
   git checkout -b work/<your-name>
   ```

4. Do everything on that branch. Commit after **each passing task**:

   ```sh
   git add weeks/week01-types-and-control/work/t01.c
   git commit -m "week01 t01: all 4 cases pass"
   ```

5. Push your branch and keep it as your progress log:

   ```sh
   git push -u origin work/<your-name>
   ```

6. To pull improvements from the upstream course repo while keeping your work:

   ```sh
   git remote add upstream https://github.com/<owner>/prog1.git
   git fetch upstream
   git checkout main
   git merge upstream/main
   git checkout work/<your-name>
   git rebase main
   ```

Rules for the branch:

- Never edit `tests/` to make a task pass. If a test is genuinely wrong, open an
  issue or ask; changing the oracle defeats the point.
- Never merge unfinished work into `main`.
- Commit only source you wrote (and your notes). Build outputs are ignored.
- A commit message that says "passes" is a claim; run the checker first.

If you are not using git yet: `git init`, `git add .`, `git commit -m "start"`,
then create the branch. The workflow is the same.

## How to learn from this repo

The repo is a treadmill, not a book. The learning happens when you struggle,
run the tests, and explain the failure.

**The daily loop (60–90 minutes)**

1. **Read** the week's lesson once, without highlighting. You are looking for
   the shape of the topic, not memorizing syntax.
2. **Type** one example from the lesson by hand. Compile it. Change one thing
   and predict what happens before running.
3. **Attempt one task from scratch**, no notes, no AI. Timebox it.
4. **Run the checker.** Read the first failing case, not the summary. Compare
   the expected and actual output character by character.
5. **Explain** the fix out loud in one sentence. If you cannot, you have not
   understood it yet.
6. **Log** the bug in `errata.md` (one line: symptom → cause → fix). This file
   is worth more than the notes.

**The weekly loop**

- Finish all tasks for the week. A task is done only when every case passes,
  the compiler is silent, and memory tools are clean.
- Redo one task from a previous week **from memory**, then diff it against your
  old solution.
- Do the week's project milestone if one is scheduled.
- If a concept is still fuzzy, ask an assistant to use the `teach` skill, or
  `socratic-tutor` to quiz you. Ask "why", not "give me the code".

**The 5-level loop**

- Read `docs/grade5-checklist.md` and tick only what you can do cold.
- After week 12, do a timed mock exam from week 15 every weekend.
- Keep a list of every mistake made under time; that list is your study plan.

**What not to do**

- Do not read solutions before attempting the task. There are none in this
  repo, on purpose.
- Do not copy-paste from the lesson; typing is part of the encoding.
- Do not move on because "it compiles". Move on when the tests and your
  explanation are both correct.
- Do not skip the empty/one-element/invalid cases. Exams are graded there.

## Repository map

| Path | What |
|---|---|
| `weeks/weekNN-*/README.md` | lesson + tasks + test instructions |
| `weeks/weekNN-*/work/` | **your code goes here** |
| `weeks/weekNN-*/tests/` | scripted cases (`stdin.txt`, `args.txt`, `expected.txt`) |
| `projects/p1…p4/` | four projects, increasing size, each tested |
| `projects/flagship/` | MINIMETRO capstone: spec, data, tests |
| `tools/check.py` | compile + run + diff runner |
| `docs/` | setup, syllabus, grade-5 checklist, extra practice |
| `templates/` | a minimal `main.c` |
| `.agents/skills/` | teaching skills for AI assistants (see below) |

Lesson headings keep the original course chapter numbers (1–30). Because the
material is split by week, a cross-reference such as "chapter 15" may point to a
later week; use the folder list or your editor's search. The week itself is
self-contained for its tasks.

## The 15 weeks

| Week | Topic | Course week |
|---|---|---|
| 01 | Types, variables, control flow | 1 |
| 02 | Arrays and classic algorithms | 2 |
| 03 | Functions and structs | 3 |
| 04 | Number representation and bits | 4 |
| 05 | Command line and standard streams | 5 |
| 06 | Pointers and strings | 6 |
| 07 | Recursion and sorting | 7 |
| 08 | Dynamic memory | 8 |
| 09 | Files and modules | 9 |
| 10 | Linked lists | 10 |
| 11 | Binary trees | 11 |
| 12 | State machines and parsing | 12 |
| 13 | Hash tables, function pointers, generic code | extras |
| 14 | Graphs, BFS, design and testing | 13–14 + extras |
| 15 | Exam bootcamp: style, playbook, mock exam | 14 |

Weeks 1–14 follow the official lecture/lab order. Week 15 is the revision and
exam-simulation week; it also covers the material the course only sketches
(complexity, style rules, the standard library).

## Projects

Do them in order:

1. **P1 — Text analyzer** (after week 9)
2. **P2 — Student registry** (after week 10)
3. **P3 — Phonebook, three implementations** (after week 11)
4. **P4 — Maze / BFS** (after week 14)
5. **Flagship — MINIMETRO** (after week 14; it is a 3–5 week program)

Each project has `suite.txt` telling the checker to build all `work/*.c`
together, plus scripted tests.

## Grade 5

`docs/grade5-checklist.md` lists the exact skills and the extras beyond the
course. If you can tick every box and pass a timed mock exam, you are ready for
a 5.

## AI help, without spoilers

Two agent skills are installed in `.agents/skills/` (and, for this workstation,
in `~/.omp/agent/skills/`):

- **`teach`** — for "explain this concept from the ground up".
- **`socratic-tutor`** — for "quiz me / drill me / tutor me" with one question
  at a time.

Ask for them by name. The intended workflow is: try the task, run the tests,
then ask *why* something fails. Do not ask for the solution; ask for the next
question. `AGENTS.md` tells coding agents to respect that.

## Notes

- The course rules (points, deadlines, allowed tools) change yearly. This repo
  teaches the material; read the current course page for the rules.
- Test cases are part of the repo. If a test is wrong, fix the test **and**
  explain why; never edit a test just to make your program pass.
- The material is based on the InfoC lecture/lab material, the Pohl textbook,
  and the exam archive. It is not an official BME publication.
