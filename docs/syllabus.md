# Syllabus and study plan

## Official course shape

The InfoC Prog 1 material is a 14-week semester:

| Week | Lecture | Lab |
|---|---|---|
| 1 | types, variables, control | simple programs |
| 2 | classic algorithms, arrays | arrays, algorithms |
| 3 | functions, structs | structs, functions |
| 4 | operators, number representation | number representation |
| 5 | — | command line |
| 6 | pointers, strings | pointers, strings |
| 7 | sorting, recursion | recursion |
| 8 | dynamic memory | dynamic arrays I |
| 9 | files, modules | dynamic arrays II |
| 10 | linked lists | linked lists |
| 11 | binary trees | binary trees |
| 12 | state machines, regex | state machines |
| 13 | generic algorithms, backtracking | generic algorithms |
| 14 | summary | maze game |

Assessment (names and weights change yearly; check the current page):

- **KZH 1–6** — short tests: control flow, arrays, structs, pointers, dynamic
  arrays, linked lists.
- **NZH1** — strings, structs, files, dynamic memory.
- **NZH2** — lists/trees, state machines, files.
- **PZH / PPZH** — retake and replacement.
- **NHF** — a multi-week homework with a written specification.

## This repo

| Week | Folder | What it gives you |
|---|---|---|
| 01 | `week01-types-and-control` | 4 tested tasks: sum, FizzBuzz, classify, digits |
| 02 | `week02-arrays` | stats, reverse, second largest, frequencies |
| 03 | `week03-functions-and-structs` | primes, gcd/lcm, dates, student report |
| 04 | `week04-numbers-and-bits` | binary, popcount, bit edit, powers of two |
| 05 | `week05-command-line` | args, sum args, wc, grep-lite (exit codes) |
| 06 | `week06-pointers-and-strings` | reverse, palindrome, words, normalize, CSV, parse |
| 07 | `week07-recursion-and-sorting` | fib, Hanoi, permutations, merge sort, bounds, factorial |
| 08 | `week08-dynamic-memory` | read-until-EOF, string sort, matrices, triangle, longest line, filter |
| 09 | `week09-files-and-modules` | numbered copy, config, delete line, binary records, CSV |
| 10 | `week10-linked-lists` | build, delete, sorted insert, reverse, merge |
| 11 | `week11-binary-trees` | traversals, stats, min/max, delete, level order |
| 12 | `week12-state-machines` | ly, words, int parser, time, quoted CSV, comment filter |
| 13 | `week13-hash-and-generics` | qsort records, dispatch table, n-queens, word frequency |
| 14 | `week14-graphs-and-capstone` | student registry, top words, metro, maze BFS |
| 15 | `week15-exam-bootcamp` | top students, list ops, date validation + exam playbook |

Every task has scripted tests. The course's own extra material (exam archive,
TL-DR sheets, c_puska) lives in the original archive; use it for more practice.

## Weekly loop (6–8 hours)

1. **Read** the week's lesson once (30–45 min). Do not highlight; read for the
   shape of the topic.
2. **Type** the lesson's examples (45–60 min). Compile them. Break them.
3. **Tasks**, from scratch, one at a time (2–3 hours). Run the checker after
   each attempt; read the first failing case.
4. **Explain** the week out loud or in writing: what is a pointer, why does
   `qsort` need a comparator, why does `fgets` keep the newline (15 min).
5. **Review** the previous week's mistakes and the `errata.md` you keep (15 min).

A task is not done because "it works on the sample". It is done when all cases
pass and the compiler is silent.

## If you have three days

- Day 1: weeks 1–4 (control, arrays, structs, bits) + tasks. Write the array
  patterns from memory.
- Day 2: weeks 6, 8, 9 (pointers/strings, dynamic memory, files) + tasks. Build
  the vector and the CSV loader from memory.
- Day 3: weeks 10–12 (lists, trees, state machines) + one timed mock exam from
  week 15. Fix every mistake you make under time.

This is enough to pass; the projects are what turn a pass into a 5.

## Projects

| After | Project |
|---|---|
| week 9 | P1 text analyzer |
| week 10 | P2 student registry |
| week 11 | P3 phonebook (array/list/tree) |
| week 14 | P4 maze (BFS) |
| week 14 | flagship MINIMETRO (3–5 weeks) |

## Exam-week plan

- Two days before: one full mock exam, timed, no notes.
- One day before: review your `errata.md`, the memory patterns, and the standard
  library reference (week 15). Sleep.
- Morning: 10 minutes of syntax warm-up on paper (vector push, list traversal,
  FSM skeleton).
- During: compile early, handle empty/one/invalid input, leave time for memory
  checks and output formatting.
