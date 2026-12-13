# Week 15 — Exam bootcamp

> Part 15 of the Prog 1 repo. Previous week: see `../week14-*` (if any).
> Next week: see the folder list.

**Goal:** Style, the exam playbook, the standard library reference, and a timed mock exam. Read this twice before the ZH.

**Mock exam:** do `t01`–`t03` in one 90-minute sitting, with no notes and no
running the checker until the time is up. Then run the checker and grade
yourself honestly: a task counts only if all cases pass and you can explain
the code.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--top-three-students) | Top three students | `tests/t01` |
| [t02](#t02--list-delete-and-reverse) | List delete and reverse | `tests/t02` |
| [t03](#t03--validate-dates) | Validate dates | `tests/t03` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week15-exam-bootcamp
# or one task:
python tools/check.py weeks/week15-exam-bootcamp --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 27. Style and maintainability

The course's style page (`Segédanyagok/.../stilus/index.html`) is the authority
for submissions; this chapter is the working summary.

### 27.1 Names

- Variables: nouns, lowercase with underscores: `station_count`.
- Functions: verbs: `read_network`, `find_route`, `free_list`.
- Types: `PascalCase` or lowercase with `_t`: `Station`, `hash_map`.
- Constants/macros: `UPPER_CASE`.
- Booleans: `is_`, `has_`, `can_`: `is_valid`, `has_next`.
- Avoid abbreviations except conventional ones (`i`, `n`, `p`, `len`).
- No Hungarian notation, no single-letter names outside loop counters.

### 27.2 Functions

- One job, one level of abstraction.
- Short: if it does not fit on a screen, split it.
- Few parameters (<= 5); use a context struct for more.
- No hidden I/O in computation functions.
- Return early on errors; keep the happy path unindented.
- Document preconditions and ownership in a comment.

```c
/* Returns a newly allocated array of n zeros, or NULL on failure.
   The caller owns the result and must free() it. */
int *zeros(size_t n) {
    if (n == 0) return NULL;
    return calloc(n, sizeof(int));
}
```

### 27.3 Control flow

- Braces always, even for one statement.
- Guard clauses at the top:

```c
bool process(const char *path) {
    if (path == NULL) return false;
    FILE *f = fopen(path, "r");
    if (f == NULL) return false;
    /* main path */
}
```

- Avoid deep nesting (> 3 levels). Extract a function or invert the condition.
- `switch` with `default`, even if it just prints an error.
- No `goto` except forward cleanup labels.
- No assignments in conditions unless idiomatic and parenthesized.

### 27.4 Comments

- File header: purpose, author, date (course requirement may vary).
- Function comments: contract (inputs, outputs, ownership, errors).
- Inline comments: why, not what.
- Keep comments true. A wrong comment is worse than none.
- No commented-out code.

### 27.5 Formatting

- One statement per line.
- Indent 4 spaces consistently (or tabs; pick one).
- Space after keywords (`if (`, `for (`), around binary operators.
- No line longer than ~100 characters.
- Blank lines separate logical blocks.
- Declare variables close to use, initialize them.

### 27.6 Constants and magic numbers

```c
/* bad */
if (len > 99) ...

/* good */
#define MAX_NAME 99
if (len > MAX_NAME) ...
```

Use `const` for typed constants, `enum` for related codes, macros for array
bounds and configuration.

### 27.7 Memory and resources

- Every `malloc` has a matching `free` on every path.
- Every `fopen` has an `fclose` on every path.
- Use a single cleanup label for multi-resource functions:

```c
bool load(const char *path) {
    FILE *f = NULL;
    char *buf = NULL;
    bool ok = false;
    f = fopen(path, "r");
    if (!f) goto out;
    buf = malloc(1024);
    if (!buf) goto out;
    /* ... */
    ok = true;
out:
    free(buf);
    if (f) fclose(f);
    return ok;
}
```

- Prefer `const` pointers for read-only data.
- Set freed pointers to NULL if they could be reused.

### 27.8 Headers

- Include guards.
- Only declarations, types, macros, inline functions.
- Include what you use.
- Keep the public interface minimal; hide internals with `static`.

### 27.9 What not to do

- Copy-paste code instead of functions.
- Global variables for state that could be passed.
- Premature abstraction ("framework" for a 100-line program).
- Clever tricks (`a ^= b`) that save nothing.
- Ignoring return values of `scanf`, `fopen`, `malloc`, `fclose`.
- Mixing tabs and spaces.
- Leaving debugging output.

### 27.10 Pre-submission checklist

- [ ] Compiles with `-Wall -Wextra -Wpedantic` with zero warnings.
- [ ] Runs under debugmalloc/ASan with no report.
- [ ] Handles empty/one/boundary/invalid inputs.
- [ ] Frees everything on success and error paths.
- [ ] No hard-coded absolute paths.
- [ ] Output format matches the spec exactly.
- [ ] No debug prints on stdout.
- [ ] Comments match the code.
- [ ] Names are meaningful.
- [ ] Source files are organized and headers guarded.

**Key ideas**

- Code is read more than written; optimize for the reader.
- Functions have contracts; document them.
- Guard clauses flatten control flow.
- One owner per resource, freed on every path.
- Warnings are errors.


---

---

## 28. Exam playbook

### 28.1 The format

From the archive:

- **KZH** (6 topics): control flow, arrays, structs, pointers, dynamic arrays,
  linked lists. Short tasks, one topic, limited time.
- **NZH1**: strings, structs, files, dynamic memory.
- **NZH2**: lists/trees, state machines, files, complex data handling.
- **PZH/PPZH**: full-semester tasks, often 2–3 independent exercises.

The exact rules (time, points, allowed materials) change yearly; read the
current announcement.

### 28.2 Time strategy

1. Read all tasks first (2 minutes). Choose the order by confidence, not by
   numbering.
2. Write the skeleton immediately: includes, structs, prototypes, `main`.
   Compile an empty program early.
3. Implement one function at a time; compile after each.
4. Test with the sample input, then invent one edge case.
5. Leave 10 minutes for warnings, leaks, and output format.

If a task has partial scoring, a compiling program that handles the simple case
scores more than a perfect design that does not compile.

### 28.3 The standard skeleton

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

#include "debugmalloc.h"   /* only if the exam provides it */

typedef struct {
    /* fields */
} Item;

/* prototypes */

int main(void) {
    /* read, process, print */
    return 0;
}
```

Write the struct and the data flow before the loops:

- What is read?
- Where is it stored?
- What is computed?
- What is printed, in what order?

### 28.4 Task patterns by topic

#### Control flow

- Read n, then n numbers; compute sum/avg/min/max/count.
- Draw a shape (triangle, diamond, spiral) with loops.
- Number properties: primes, perfect numbers, digits, bases.
- Menu loop with validation.

Traps: `n == 0`, negative input, integer division, off-by-one in rows.

#### Arrays

- Frequency counting (histogram).
- Sort/search, second largest, duplicates.
- Matrix operations (transpose, multiply, spiral read).
- Sliding window / prefix sums (if taught).

Traps: indices, 2D parameter types, `size_t` underflow.

#### Structs

- Array of records, filter, sort by a field, aggregate.
- Date/time calculations.
- Nested structs and arrays of structs inside structs.

Traps: `->` vs `.`, passing by value, comparing structs with `==`.

#### Pointers

- Swap, min/max via out-parameters, split an array into two.
- Implement string functions.
- Pointer arithmetic traversal.

Traps: `*p++`, NULL, `const` placement, dangling pointers.

#### Dynamic arrays

- Read until EOF into a growing array.
- Filter/compact in place.
- 2D dynamic allocation and freeing.

Traps: `realloc` failure, `sizeof` mistakes, freeing rows.

#### Linked lists

- Build from input, print, count, search, delete, reverse.
- Sorted insert, merge, split.
- Free everything.

Traps: head updates, `free` before saving `next`, empty list.

#### Trees

- Insert, search, traverse, height, count, free.
- Build from an array, delete a node.
- Validate a BST.

Traps: NULL children, delete with two children, recursion on degenerate trees.

#### State machines

- Count patterns (`ly`, `aa`, overlapping).
- Parse numbers/dates/times.
- Strip comments / parse CSV / tokenize commands.

Traps: end of input, repeated symbols, escapes, final state.

### 28.5 The state-table method

1. List the states as "what have I seen so far".
2. List input classes.
3. Fill the table; include an error state.
4. Mark accept/output transitions.
5. Code `enum` + `switch`, with one case per state.
6. Test the table on paper with 3 inputs before coding.

### 28.6 What to memorize

You should be able to type these from memory in under two minutes each:

- `printf`/`scanf` format table (the common specifiers).
- A `for` loop over an array with `size_t`.
- `fgets` + strip newline.
- A struct definition + array of structs + `qsort` comparator.
- Dynamic array push with `realloc`.
- Singly linked list: node struct, push front, traverse, delete, free.
- BST: node struct, insert, in-order traversal, free.
- FSM skeleton with `enum` and `switch`.
- File read loop `while (fgets(...) != NULL)`.
- `malloc` + check + `free`.

### 28.7 Debugging under time pressure

- If it does not compile: fix the first error only, recompile.
- If it compiles but crashes: run under GDB, `backtrace`, inspect pointers.
- If output is wrong: print the intermediate data right after reading; the bug
  is usually in the parsing or the loop bounds.
- If it hangs: add a counter and abort after 10^7 iterations; find the loop
  that does not progress.
- If memory tools report: fix the first report, rerun.

### 28.8 Submission checklist

- [ ] All required files, correct names.
- [ ] Compiles with the course's compiler and flags.
- [ ] No debugmalloc report.
- [ ] Sample input produces exact sample output.
- [ ] Edge cases handled.
- [ ] No debug prints.
- [ ] Comments and names acceptable.
- [ ] Program terminates (no infinite loops on EOF).

**Key ideas**

- Compile early and often; partial credit rewards a working subset.
- Read the spec twice; output format is graded.
- Use the skeleton and known patterns.
- Test empty/one/invalid.
- Leave time for memory checks.


---

---

## 29. Standard library reference

Only the parts used in the course. Prototypes are simplified; read the header
for exact types.

### 29.1 `<stdio.h>`

| Function | Purpose |
|---|---|
| `printf`, `fprintf`, `sprintf`, `snprintf` | formatted output |
| `scanf`, `fscanf`, `sscanf` | formatted input |
| `fopen`, `fclose` | open/close |
| `fgetc`, `getchar`, `fputc`, `putchar` | character I/O |
| `fgets`, `fputs` | line/string I/O |
| `fread`, `fwrite` | binary I/O |
| `fseek`, `ftell`, `rewind` | positioning |
| `feof`, `ferror`, `clearerr` | status |
| `fflush` | flush output (not input!) |
| `perror` | print `errno` message |
| `remove`, `rename` | delete/rename files |
| `tmpfile` | temporary file |

`EOF` is a negative `int` constant, not a character.

Format specifiers: chapter 2.5. The argument type must match; the compiler
cannot check `printf` unless the format is a literal (GCC does with
`-Wformat`).

### 29.2 `<stdlib.h>`

| Function | Purpose |
|---|---|
| `malloc`, `calloc`, `realloc`, `free` | dynamic memory |
| `qsort`, `bsearch` | generic sort/search |
| `strtol`, `strtoul`, `strtod` | string → number with error reporting |
| `atoi`, `atol`, `atof` | string → number, no error reporting |
| `abs`, `labs` | absolute value |
| `rand`, `srand` | pseudo-random numbers |
| `exit`, `abort` | terminate |
| `getenv` | environment variable |
| `system` | run a shell command (avoid) |

`qsort`:

```c
void qsort(void *base, size_t nmemb, size_t size,
           int (*compar)(const void *, const void *));
```

`bsearch`:

```c
void *bsearch(const void *key, const void *base, size_t nmemb, size_t size,
              int (*compar)(const void *, const void *));
```

`strtol`:

```c
long strtol(const char *nptr, char **endptr, int base);
```

- Skips leading whitespace, parses optional sign and digits.
- Sets `*endptr` to the first unparsed character.
- Sets `errno = ERANGE` on overflow/underflow.
- `base` 0 auto-detects `0x`/`0`; use 10 for decimal.

`rand()` returns `0..RAND_MAX`; quality is poor and implementation-dependent.
Seed with `srand((unsigned)time(NULL))` once. For serious randomness, use the
platform's cryptographic API.

### 29.3 `<string.h>`

Covered in chapter 12.4. Additional notes:

- `memcpy` for non-overlapping, `memmove` for overlapping.
- `memset` sets **bytes**, so `memset(&x, 0, sizeof x)` zeroes integers and
  pointers but not necessarily floating-point zero (it usually is, but do not
  rely on it).
- `strerror(errno)` returns a human-readable error string.
- `strdup` is POSIX, not ISO C; `_strdup` on MSVC.

### 29.4 `<ctype.h>`

`isalpha`, `isdigit`, `isalnum`, `isspace`, `isupper`, `islower`, `ispunct`,
`isprint`, `toupper`, `tolower`.

All take an `int` that must be `EOF` or representable as `unsigned char`.
Always cast `char`:

```c
if (isdigit((unsigned char)c)) ...
```

They are locale-dependent; in the default "C" locale they are ASCII-only.

### 29.5 `<math.h>`

`sqrt`, `pow`, `fabs`, `floor`, `ceil`, `round`, `sin`, `cos`, `tan`, `log`,
`exp`, `fmod`.

Link with `-lm` on Linux/macOS. `pow` with integer exponents is slower and less
exact than repeated multiplication for small exponents.

### 29.6 `<stdbool.h>`, `<stdint.h>`, `<limits.h>`, `<float.h>`

```c
#include <stdbool.h>   /* bool, true, false */
#include <stdint.h>    /* int8_t ... uint64_t, INT32_MAX, UINT64_C */
#include <limits.h>    /* INT_MAX, INT_MIN, CHAR_BIT, LONG_MAX */
#include <float.h>     /* DBL_EPSILON, DBL_MAX */
```

`INT_MIN` negation, `INT_MAX + 1`, and `abs(INT_MIN)` are UB/overflow traps.

### 29.7 `<assert.h>`, `<errno.h>`, `<time.h>`

```c
assert(condition);            /* abort with message if false */
errno = 0;                    /* reset before a call that sets it */
if (fopen(...) == NULL) perror("open");
time_t now = time(NULL);
srand((unsigned)now);
```

`errno` is only meaningful after a call that failed and is allowed to set it.
Check the return value first.

### 29.8 `<stddef.h>`

`size_t`, `ptrdiff_t`, `NULL`, `offsetof(type, member)`.

`offsetof` gives the byte offset of a field; useful for serialization and
generic containers. It requires `<stddef.h>`.

**Key ideas**

- Know which header provides each function.
- `printf`/`scanf` specifiers are a contract.
- `strtol` is the safe string-to-number function.
- `rand` is not random enough for security; seed once.
- `ctype` functions need `unsigned char`.

one in the header or `man` page.

---

---

## 30. The 14-week study plan

Assumes ~8–10 hours per week: 3 hours reading/typing, 4 hours exercises, 2 hours
project, 1 hour review. Adjust, but keep the order.

| Week | Read | Do | Project |
|---|---|---|---|
| 1 | 1–7 | E1, E2.1–E2.6 | set up compiler, debugmalloc, hello world |
| 2 | 8 | E2.7–E2.14 | small array programs |
| 3 | 9 | E3 | date/student struct drills |
| 4 | 10 | E4 | bit and base drills |
| 5 | 14.10, 15 | E5 | file copier, `wc`, `grep-lite` |
| 6 | 11, 12 | E6 | implement the string library |
| 7 | 16, 17 | E7 | sorts and recursion drills |
| 8 | 13 | E8 | P1 starts: text analyzer on stdin |
| 9 | 14, 15 | E9 | P1 finish; P2 starts: CSV loader |
| 10 | 18 | E10 | P2 finish; P3 starts: array/list phonebook |
| 11 | 19, 20 | E11 | P3: BST backend and benchmark |
| 12 | 21, 22 | E12, E13 | P3 finish; flagship M0 (loader) |
| 13 | 23 | E14 | P4 maze; flagship M1–M2 |
| 14 | 24–30 | mock exam | flagship M3–M5; continue after week 14 |

The project column deliberately overlaps: a project can run one or two weeks
past its start. The flagship is a 3–5 week program of its own; start it once
M0's skills are ready and continue after the 14 weeks if necessary. The order
of the earlier projects matters more than the exact dates.

### 30.1 Daily loop (60–90 minutes)

1. 10 min: re-read yesterday's notes and errata.
2. 30 min: read + type the chapter examples.
3. 30 min: one exercise from scratch, no notes.
4. 10 min: write down what you learned and what broke.

### 30.2 Weekly review

- Re-implement one data structure from memory (rotating: vector, list, BST,
  hash, FSM).
- Do one timed exercise (30–45 min).
- Run debugmalloc/ASan on the week's code.
- Update `errata.md`; group bugs by category.

### 30.3 Checkpoints

End of week 4: can write any loop, array algorithm, function, and struct
program, and explain pointers at a basic level.

End of week 7: can implement all classic sorts, recursion, and string
functions; can debug memory errors.

End of week 9: can build a multi-file program with dynamic arrays and files,
clean under debugmalloc.

End of week 11: can implement a linked list and a BST from scratch, including
delete and free.

End of week 13: can implement a state machine and BFS; can design a program
from a spec.

End of week 14: can do a 90-minute mock exam with a compiling, tested solution.

### 30.4 If you have only three days

Day 1: chapters 3–8, E1–E2. Loop/array/function drills until automatic.

Day 2: chapters 11–14, E6/E8. Pointers, strings, dynamic arrays, files. Write
the vector and the CSV loader from memory.

Day 3: chapters 18–19, E10/E11. Lists and trees. Then one timed mock exam and
review every mistake.

This is enough to pass a typical KZH; it is not enough for a top grade.

### 30.5 Exam-week plan

- Two days before: one full mock exam, timed.
- One day before: review errata, memory patterns, format specifiers; sleep.
- Morning: 10 minutes of syntax warm-up (write a vector push and a list
  traversal on paper).
- During: compile early, test edges, leave time for memory checks.

### 30.6 Final self-test

Without notes, in 90 minutes, from a blank file:

1. Read an unknown number of `name;score` lines from a file into a dynamic
   array of structs; print the top 5 by score (ties by name).
2. Implement a singly linked list with push, delete, reverse, free; no leaks.
3. Implement a BST insert, in-order print, height, free.
4. Write a function that validates `YYYY-MM-DD HH:MM` with a state machine.
5. Implement `my_strstr` and a CSV line splitter with quoted fields.
6. Explain the complexity of each function you wrote.

If you can do this, you know Prog 1.

---

## Appendix A — Hungarian–English glossary

| Hungarian | English |
|---|---|
| tömb | array |
| mutató / pointer | pointer |
| sztring / karakterlánc | string |
| struktúra | struct |
| felsorolt típus | enum |
| unió | union |
| bitmező | bitfield |
| dinamikus memóriakezelés | dynamic memory management |
| memóriaszivárgás | memory leak |
| láncolt lista | linked list |
| verem | stack |
| sor | queue |
| bináris fa | binary tree |
| bináris keresőfa | binary search tree |
| bejárás | traversal |
| hash tábla | hash table |
| rekurzió | recursion |
| visszalépéses keresés | backtracking |
| rendezés | sorting |
| keresés | search |
| lineáris keresés | linear search |
| bináris keresés | binary search |
| állapotgép | state machine |
| állapotátmeneti tábla | state transition table |
| fájlkezelés | file handling |
| parancssor | command line |
| több modulos program | multi-module program |
| fordítás | compilation |
| szerkesztés | linking |
| figyelmeztetés | warning |
| hiba | error |
| futásidejű hiba | runtime error |
| szintaktikai hiba | syntax error |
| szemantikai hiba | semantic error |
| specifikáció | specification |
| követelmény | requirement |
| teszteset | test case |
| határidő | deadline |
| nagy házi feladat (NHF) | homework project |
| zárthelyi (ZH) | in-class test |
| pótzh | retake test |

## Appendix B — What to look up vs memorize

**Memorize** (must be automatic):

- `printf`/`scanf` common specifiers and `fgets` usage.
- Loop and array patterns, `sizeof` idiom.
- Struct/typedef syntax, `->`.
- `malloc/calloc/realloc/free` idioms and the vector push.
- List node struct, traversal, delete, free.
- BST node struct, insert, in-order, free.
- `qsort` comparator shape.
- FSM `enum` + `switch` skeleton.
- File open/read/close loop.

**Look up** (fine to consult):

- Exact `strtol`/`snprintf` semantics and edge cases.
- `qsort`/`bsearch` prototypes.
- `fseek` constants and binary I/O details.
- `ctype` function list.
- Bit manipulation formulas (`x & (x-1)`, popcount).
- Complexity of advanced structures.

**Derive** (do not memorize):

- Loop bounds from the invariant.
- Delete cases in a BST.
- State tables from the problem description.
- The right data structure from the operations.

## Appendix C — Where to go next in the course material

Inside the archive (`Info/1. félév/Prog 1/`):

- `Segédanyagok/c_jegyzet.pdf` — the full textbook (Pohl László). Read the
  chapters matching the week; the tutorial here is a faster path, the book is
  the reference.
- `Segédanyagok/infoc-20241227/` — the InfoC site: lecture slides (`ea*`),
  practice (`gy*`), lab materials (`f*`), topic pages (`debugmalloc`,
  `fajlkezeles`, `stilus`, `tldr1`, `tldr2`, `scanf_hibakezeles`, ...).
- `Bulk Prog. 1/TL-DR/` — compact worked examples for every data structure.
- `Bulk Prog. 1/NZH1/`, `NZH2/` — exam-style tasks with solutions.
- `Zárthelyi/` — the exam archive. Do these under time.
- `Bulk Prog. 1/c_puska.pdf` — the course cheat sheet.

Use the archive for **more practice**, not as a replacement for writing code
from scratch. Reading solutions feels productive and teaches little; struggling
for 30 minutes then checking one detail teaches a lot.

---

### Final word

Prog 1 is passable by memorizing patterns. It is *learnable* by building things.
The difference shows up in the second semester, in Prog 2, and in every
technical interview afterward.

Write code every day. Break it. Read the error. Fix it. Explain it out loud.
That loop, repeated for fourteen weeks, is the whole method.

---

## Appendix A — Hungarian–English glossary

| Hungarian | English |
|---|---|
| tömb | array |
| mutató / pointer | pointer |
| sztring / karakterlánc | string |
| struktúra | struct |
| felsorolt típus | enum |
| unió | union |
| bitmező | bitfield |
| dinamikus memóriakezelés | dynamic memory management |
| memóriaszivárgás | memory leak |
| láncolt lista | linked list |
| verem | stack |
| sor | queue |
| bináris fa | binary tree |
| bináris keresőfa | binary search tree |
| bejárás | traversal |
| hash tábla | hash table |
| rekurzió | recursion |
| visszalépéses keresés | backtracking |
| rendezés | sorting |
| keresés | search |
| lineáris keresés | linear search |
| bináris keresés | binary search |
| állapotgép | state machine |
| állapotátmeneti tábla | state transition table |
| fájlkezelés | file handling |
| parancssor | command line |
| több modulos program | multi-module program |
| fordítás | compilation |
| szerkesztés | linking |
| figyelmeztetés | warning |
| hiba | error |
| futásidejű hiba | runtime error |
| szintaktikai hiba | syntax error |
| szemantikai hiba | semantic error |
| specifikáció | specification |
| követelmény | requirement |
| teszteset | test case |
| határidő | deadline |
| nagy házi feladat (NHF) | homework project |
| zárthelyi (ZH) | in-class test |
| pótzh | retake test |


---

## Appendix B — What to look up vs memorize

**Memorize** (must be automatic):

- `printf`/`scanf` common specifiers and `fgets` usage.
- Loop and array patterns, `sizeof` idiom.
- Struct/typedef syntax, `->`.
- `malloc/calloc/realloc/free` idioms and the vector push.
- List node struct, traversal, delete, free.
- BST node struct, insert, in-order, free.
- `qsort` comparator shape.
- FSM `enum` + `switch` skeleton.
- File open/read/close loop.

**Look up** (fine to consult):

- Exact `strtol`/`snprintf` semantics and edge cases.
- `qsort`/`bsearch` prototypes.
- `fseek` constants and binary I/O details.
- `ctype` function list.
- Bit manipulation formulas (`x & (x-1)`, popcount).
- Complexity of advanced structures.

**Derive** (do not memorize):

- Loop bounds from the invariant.
- Delete cases in a BST.
- State tables from the problem description.
- The right data structure from the operations.


---

## Appendix C — Where to go next in the course material

Inside the archive (`Info/1. félév/Prog 1/`):

- `Segédanyagok/c_jegyzet.pdf` — the full textbook (Pohl László). Read the
  chapters matching the week; the tutorial here is a faster path, the book is
  the reference.
- `Segédanyagok/infoc-20241227/` — the InfoC site: lecture slides (`ea*`),
  practice (`gy*`), lab materials (`f*`), topic pages (`debugmalloc`,
  `fajlkezeles`, `stilus`, `tldr1`, `tldr2`, `scanf_hibakezeles`, ...).
- `Bulk Prog. 1/TL-DR/` — compact worked examples for every data structure.
- `Bulk Prog. 1/NZH1/`, `NZH2/` — exam-style tasks with solutions.
- `Zárthelyi/` — the exam archive. Do these under time.
- `Bulk Prog. 1/c_puska.pdf` — the course cheat sheet.

Use the archive for **more practice**, not as a replacement for writing code
from scratch. Reading solutions feels productive and teaches little; struggling
for 30 minutes then checking one detail teaches a lot.

---

### Final word

Prog 1 is passable by memorizing patterns. It is *learnable* by building things.
The difference shows up in the second semester, in Prog 2, and in every
technical interview afterward.

Write code every day. Break it. Read the error. Fix it. Explain it out loud.
That loop, repeated for fourteen weeks, is the whole method.


## Task details

### t01 — Top three students

**File:** `work/t01.c`

Read `n`, then `n` lines `name score`. Print the top three by score
descending, ties by name ascending:

```text
1. <name> (<score>)
2. ...
```

### t02 — List delete and reverse

**File:** `work/t02.c`

Read `n`, then `n` integers, then `k`. Delete every occurrence of `k`,
reverse the remaining list, print the values separated by spaces, then
`len=<count>`. Free the list.

### t03 — Validate dates

**File:** `work/t03.c`

Read `YYYY-MM-DD` lines until EOF. Print `ok` if the date is real (including
leap years), otherwise `bad`. Exactly four digits, dash, two digits, dash,
two digits.

