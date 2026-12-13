# Week 12 — State machines and parsing

> Part 12 of the Prog 1 repo. Previous week: see `../week11-*` (if any).
> Next week: see the folder list.

**Goal:** Process text with context: comments, CSV quoting, numbers, dates, command languages.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--count-ly) | Count ly | `tests/t01` |
| [t02](#t02--words-with-a-state-machine) | Words with a state machine | `tests/t02` |
| [t03](#t03--parse-ints-with-an-fsm) | Parse ints with an FSM | `tests/t03` |
| [t04](#t04--validate-times) | Validate times | `tests/t04` |
| [t05](#t05--quoted-csv) | Quoted CSV | `tests/t05` |
| [t06](#t06--strip-comments) | Strip comments | `tests/t06` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week12-state-machines
# or one task:
python tools/check.py weeks/week12-state-machines --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 21. State machines and parsing

### 21.1 What a state machine is

A **finite-state machine (FSM)** processes input one symbol at a time. It has:

- a finite set of **states**, one of them the **start** state;
- a **transition function**: (state, input symbol) → next state;
- optionally **output** actions and **accepting** states.

The state summarizes everything about the input seen so far that matters for
the future. This is exactly what you need for text processing where context
changes the meaning of a character: inside a comment, inside a string, after a
backslash, in the middle of a number.

Two equivalent representations:

**Transition graph**: circles and labeled arrows. Good for thinking.

**State table**: rows = states, columns = input classes, cells = next state.
Good for coding and for exams.

Example: count occurrences of `ly` (the Hungarian digraph). States: `BASE`
(previous char was not `l`), `L` (previous char was `l`). Alphabet classes:
`l`, `y`, other.

| state | `l` | `y` | other |
|---|---|---|---|
| BASE | L | BASE | BASE |
| L | L | BASE (+1) | BASE |

The action `+1` happens on the `L --y--> BASE` transition.

### 21.2 Implementation with `enum` and `switch`

```c
typedef enum { ST_BASE, ST_L } State;

int count_ly(const char *s) {
    State st = ST_BASE;
    int count = 0;
    for (const char *p = s; *p != '\0'; ++p) {
        switch (st) {
        case ST_BASE:
            if (*p == 'l') st = ST_L;
            break;
        case ST_L:
            if (*p == 'y') {
                ++count;
                st = ST_BASE;
            } else if (*p != 'l') {
                st = ST_BASE;
            }
            /* if *p == 'l', stay in ST_L (handles "lly") */
            break;
        }
    }
    return count;
}
```

The `else if (*p != 'l')` is the subtle part: `"lly"` contains one `ly`
(positions 2–3), so an `l` after `l` keeps the state. Write the table first,
then transcribe it; do not invent branches while coding.

### 21.3 A generic table-driven FSM

For larger machines, separate the table from the driver:

```c
typedef enum { S0, S1, S2, S_COUNT } StateId;
typedef enum { C_A, C_B, C_OTHER, C_COUNT } CharClass;

static const StateId transition[S_COUNT][C_COUNT] = {
    /*          A     B     OTHER */
    /* S0 */ { S1,   S0,   S0 },
    /* S1 */ { S1,   S2,   S0 },
    /* S2 */ { S1,   S0,   S0 },
};

CharClass classify(char c) {
    if (c == 'a') return C_A;
    if (c == 'b') return C_B;
    return C_OTHER;
}
```

The driver is a loop over characters with `state = transition[state][cls(c)]`.
Actions are trickier; either attach them to transitions in a parallel table of
function pointers, or use a `switch` on the transition. For exams, the explicit
`switch` version is usually clearer.

### 21.4 Parsing an integer

Requirements: optional sign, at least one digit, nothing else. States:
`START`, `SIGN`, `DIGITS`, `ERROR`.

```c
#include <stdbool.h>
#include <limits.h>

bool parse_int(const char *s, int *out) {
    enum { START, SIGN, DIGITS, ERROR } st = START;
    bool negative = false;
    long long value = 0;

    for (const char *p = s; ; ++p) {
        char c = *p;
        switch (st) {
        case START:
            if (c == '+' || c == '-') {
                negative = (c == '-');
                st = SIGN;
            } else if (c >= '0' && c <= '9') {
                value = c - '0';
                st = DIGITS;
            } else {
                st = ERROR;
            }
            break;
        case SIGN:
            if (c >= '0' && c <= '9') {
                value = c - '0';
                st = DIGITS;
            } else {
                st = ERROR;
            }
            break;
        case DIGITS:
            if (c >= '0' && c <= '9') {
                value = value * 10 + (c - '0');
                if (value > (long long)INT_MAX + 1) st = ERROR;
            } else if (c == '\0') {
                if (negative) value = -value;
                if (value < INT_MIN || value > INT_MAX) return false;
                *out = (int)value;
                return true;
            } else {
                st = ERROR;
            }
            break;
        case ERROR:
            return false;
        }
        if (c == '\0') return false;   /* ended in SIGN or ERROR */
    }
}
```

This is more code than `strtol`, but it demonstrates the technique. In real
code, use `strtol` and check `end` and `errno` (chapter 12).

### 21.5 Filtering comments

Goal: copy input to output, removing `// ...` and `/* ... */` comments, while
not treating comment markers inside string literals as comments. States:

- `NORMAL`
- `SLASH` (saw `/`, waiting for `/` or `*`)
- `LINE_COMMENT` (until newline)
- `BLOCK_COMMENT`
- `BLOCK_STAR` (saw `*` inside block comment, waiting for `/`)
- `STRING` (inside `"..."`)
- `STRING_ESCAPE` (after `\` inside a string)

```c
#include <stdio.h>

void filter_comments(FILE *in, FILE *out) {
    enum { NORMAL, SLASH, LINE, BLOCK, BLOCK_STAR, STRING, ESCAPE } st = NORMAL;
    int c;
    while ((c = fgetc(in)) != EOF) {
        switch (st) {
        case NORMAL:
            if (c == '/') st = SLASH;
            else if (c == '"') { fputc(c, out); st = STRING; }
            else fputc(c, out);
            break;

        case SLASH:
            if (c == '/') st = LINE;
            else if (c == '*') st = BLOCK;
            else {
                fputc('/', out);
                if (c == '"') { fputc(c, out); st = STRING; }
                else { fputc(c, out); st = NORMAL; }
            }
            break;

        case LINE:
            if (c == '\n') { fputc(c, out); st = NORMAL; }
            break;

        case BLOCK:
            if (c == '*') st = BLOCK_STAR;
            break;

        case BLOCK_STAR:
            if (c == '/') st = NORMAL;
            else if (c != '*') st = BLOCK;
            break;

        case STRING:
            fputc(c, out);
            if (c == '\\') st = ESCAPE;
            else if (c == '"') st = NORMAL;
            break;

        case ESCAPE:
            fputc(c, out);
            st = STRING;
            break;
        }
    }
    if (st == SLASH) fputc('/', out);   /* trailing slash was not a comment */
}
```

Handle the end-of-input cases: an unterminated block comment, a trailing `/`.
Decide whether to report an error or just stop. The table makes the edge cases
visible.

### 21.6 Parsing CSV with quotes

Rules:

- fields separated by `,`;
- a field may be quoted with `"`;
- inside quotes, `,` is data and `""` is a literal quote;
- outside quotes, `"` starts a quoted field (only valid at field start).

```c
#include <stdbool.h>
#include <stddef.h>

/* Parses one line in place. Returns field count, or (size_t)-1 on error.
   fields[] receives pointers into line; empty fields are preserved. */
size_t csv_parse(char *line, char **fields, size_t max_fields) {
    size_t nf = 0;
    char *r = line, *w = line;

    for (;;) {
        if (nf == max_fields) return (size_t)-1;
        fields[nf++] = w;

        bool quoted = false, closed = false;
        if (*r == '"') {
            quoted = true;
            ++r;
        }

        while (*r != '\0') {
            if (quoted) {
                if (*r == '"') {
                    if (r[1] == '"') { *w++ = '"'; r += 2; }
                    else { ++r; closed = true; break; }   /* closing quote */
                } else {
                    *w++ = *r++;
                }
            } else {
                if (*r == ',' || *r == '"') break;
                *w++ = *r++;
            }
        }

        if (quoted && !closed) return (size_t)-1;    /* unterminated quote */
        char sep = *r;                                /* capture the delimiter */
        if (!quoted && sep == '"') return (size_t)-1; /* quote in the middle */
        *w++ = '\0';

        if (sep == ',') { ++r; continue; }
        if (sep == '\0') break;
        return (size_t)-1;                            /* garbage after a field */
    }
    return nf;
}
```

This parser is subtle; test it on:

```text
a,b,c
"a,b",c
"""quoted""",x
,empty,
```

Expected fields: 3 each; empty fields preserved. The in-place compaction
(`w` never passes `r`) is safe because output is never longer than input.

### 21.7 Command parsing for interactive programs

A typical loop:

```c
char line[256];
while (fgets(line, sizeof line, stdin) != NULL) {
    line[strcspn(line, "\r\n")] = '\0';
    char *cmd = strtok(line, " \t");
    if (cmd == NULL) continue;

    if (strcmp(cmd, "add") == 0) {
        char *a = strtok(NULL, " \t");
        char *b = strtok(NULL, " \t");
        if (a == NULL || b == NULL) {
            puts("usage: add <a> <b>");
            continue;
        }
        /* parse a and b */
    } else if (strcmp(cmd, "quit") == 0) {
        break;
    } else {
        printf("unknown command: %s\n", cmd);
    }
}
```

Problems with `strtok` here:

- It destroys the line; if you need the original for error messages, copy it.
- It skips empty fields and collapses delimiters.
- Names with spaces cannot be parsed. If the command language has quoted
  arguments, write a tokenizer that respects quotes (same state-machine idea).

For a more robust command parser, split at most N times and keep the rest:

```c
char *rest;
char *cmd = line;
char *space = strchr(line, ' ');
if (space) { *space = '\0'; rest = space + 1; }
```

### 21.8 Regular expressions (concept)

A regular expression describes a regular language, exactly the languages a DFA
can recognize:

| Regex | Meaning | DFA idea |
|---|---|---|
| `a` | literal | transition on `a` |
| `ab` | concatenation | state after `a`, then `b` |
| `a|b` | alternative | branch on the symbol |
| `a*` | zero or more | loop back |
| `a+` | one or more | one transition, then loop |
| `a?` | optional | skip transition |
| `[0-9]` | character class | classify the symbol |
| `[^,]` | negated class | other-symbol transition |

The course shows the correspondence; you are not expected to implement a regex
engine. But you can implement a **matcher for a fixed pattern** with an FSM, and
you can read a regex and draw its automaton.

Example: identifier `[A-Za-z_][A-Za-z0-9_]*` is an FSM with two states (first
char vs rest).

### 21.9 Designing a state machine for an exam

1. Write down the input alphabet classes, not every character. (digits, letters,
   whitespace, `,`, `"`, other)
2. Write the states as "what do I need to remember?".
3. Fill the table row by row; add states as needed.
4. Mark the start state and the accepting/error states.
5. Only then write the `enum` and the `switch`.
6. Test with: empty input, one symbol, repeated symbols, symbols that switch
   state, unterminated constructs, trailing garbage.

If the table has more than ~8 states, look for a simplification or split the
problem (tokenizer + parser).

**Key ideas**

- State = summary of the past that affects the future.
- Table first, code second.
- `switch` on an `enum` is the clearest implementation.
- Handle end-of-input explicitly.
- CSV quoting, comments, numbers, and command languages are FSM problems.

**Traps**

- Forgetting the state after a closing quote/escape.
- Treating delimiters inside quotes as delimiters.
- Not handling `""` as an escaped quote.
- Forgetting the final state check (unterminated comment/string).
- Reusing `strtok` when empty fields matter.


---


## Task details

### t01 — Count ly

**File:** `work/t01.c`

Read one line. Count occurrences of the substring `ly`, including overlaps
(`lly` contains one, `lyly` contains two). Use a two-state machine.

### t02 — Words with a state machine

**File:** `work/t02.c`

Read one line. Using an in-word/out-of-word state machine (no `strtok`),
print `<word count> <longest word length>`.

### t03 — Parse ints with an FSM

**File:** `work/t03.c`

Read lines until EOF. Validate each whole line as an `int` using an explicit
state machine (`START`, `SIGN`, `DIGITS`, `ERROR`). Print `ok <value>` or
`bad`. Reject overflow.

### t04 — Validate times

**File:** `work/t04.c`

Read `HH:MM:SS` lines until EOF. Print `ok` or `bad` per line. Exactly two
digits per field, ranges `00..23`, `00..59`, `00..59`, no trailing characters.

### t05 — Quoted CSV

**File:** `work/t05.c`

Read one line of CSV. Fields are separated by commas; a field may be quoted
with `"`; inside quotes, commas are data and `""` is a literal quote. Print
each field on its own line between `<` and `>`.

### t06 — Strip comments

**File:** `work/t06.c`

Read C source from stdin and write it to stdout with `//` and `/* */`
comments removed. Do not remove `//` or `/*` inside string literals; handle
`\` escapes. A trailing newline inside a block comment disappears with the
comment.

