# Week 05 — Command line and standard streams

> Part 05 of the Prog 1 repo. Previous week: see `../week04-*` (if any).
> Next week: see the folder list.

**Goal:** Read arguments, use stdin/stdout/stderr, return exit codes. This is lab week 5 and the base of every tool you will write.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--echo-arguments) | Echo arguments | `tests/t01` |
| [t02](#t02--sum-arguments) | Sum arguments | `tests/t02` |
| [t03](#t03--wc) | wc | `tests/t03` |
| [t04](#t04--grep-lite) | grep-lite | `tests/t04` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week05-command-line
# or one task:
python tools/check.py weeks/week05-command-line --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

### 14.10 Command-line arguments

```c
int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: %s <filename>\n", argv[0]);
        return 1;
    }
    const char *path = argv[1];
    /* ... */
    return 0;
}
```

- `argc` includes the program name; `argv[argc] == NULL`.
- Arguments are strings; convert numbers with `strtol`.
- Quote paths with spaces in the shell; the program receives them as one
  argument.
- Return non-zero on usage errors.


## Task details

### t01 — Echo arguments

**File:** `work/t01.c`

Print every command-line argument after the program name, one per line:

```text
1: <arg>
2: <arg>
...
```

If there are no arguments, print nothing. Do not print `argv[0]`.

### t02 — Sum arguments

**File:** `work/t02.c`

Treat every command-line argument as an integer and print their sum.
If there are no arguments, print `0`.

### t03 — wc

**File:** `work/t03.c`

Read stdin and print one line:

```text
<lines> <words> <bytes>
```

A line is counted per `'\n'`. A word is a maximal run of non-whitespace bytes.
Bytes includes every byte read, including whitespace.

### t04 — grep-lite

**File:** `work/t04.c`

The first argument is a substring. Read stdin lines and print every line
containing the substring, prefixed by its 1-based line number:

```text
<line>: <text>
```

Exit with status 0 if at least one line matched, 1 otherwise.

