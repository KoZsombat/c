# Week 09 — Files and modules

> Part 09 of the Prog 1 repo. Previous week: see `../week08-*` (if any).
> Next week: see the folder list.

**Goal:** Persist data in text and binary files, split code into modules, and build with a Makefile.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--numbered-copy) | Numbered copy | `tests/t01` |
| [t02](#t02--config-parser) | Config parser | `tests/t02` |
| [t03](#t03--delete-a-line) | Delete a line | `tests/t03` |
| [t04](#t04--binary-records) | Binary records | `tests/t04` |
| [t05](#t05--read-a-csv-file) | Read a CSV file | `tests/t05` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week09-files-and-modules
# or one task:
python tools/check.py weeks/week09-files-and-modules --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 14. Files

### 14.1 Streams and modes

```c
#include <stdio.h>

FILE *f = fopen("data.txt", "r");
if (f == NULL) {
    perror("data.txt");   /* prints "data.txt: No such file or directory" */
    return 1;
}
/* ... */
if (fclose(f) != 0) {
    perror("fclose");
}
```

| Mode | Meaning |
|---|---|
| `"r"` | read text; fails if missing |
| `"w"` | write text; truncate or create |
| `"a"` | append text; create if missing |
| `"r+"` | read/write, must exist |
| `"w+"` | read/write, truncate/create |
| `"a+"` | read/append, create |
| `"rb"`, `"wb"`, `"ab"`, `"r+b"` ... | binary versions |

On Windows, text mode translates `\n` ↔ `\r\n`; binary mode does not. This
matters for byte-exact files. `fflush` before switching from writing to reading,
or use `fseek`.

Always check `fopen`. Always check `fclose` when the file matters (it can fail
to flush). Always close what you open.

### 14.2 Text output

```c
fprintf(f, "%d %s %.2f\n", id, name, score);
fputs("line without newline", f);
fputc('\n', f);
```

`fprintf` is `printf` with a stream. Format strings are the same.

### 14.3 Text input

#### Line by line

```c
char line[256];
while (fgets(line, sizeof line, f) != NULL) {
    /* process line, including '\n' if present */
}
```

This is the default for text files. Check truncation:

```c
if (strchr(line, '\n') == NULL && !feof(f)) {
    /* line was longer than the buffer; discard the rest or grow */
    int ch;
    while ((ch = fgetc(f)) != '\n' && ch != EOF) { }
}
```

#### Token by token

```c
int id;
char name[64];
double score;
while (fscanf(f, "%d %63s %lf", &id, name, &score) == 3) {
    /* ... */
}
```

`fscanf` skips whitespace between tokens. It fails on malformed lines and
leaves the offending input unread; recovery is messy. For structured files,
prefer `fgets` + `sscanf`.

#### Whole file

```c
fseek(f, 0, SEEK_END);
long size = ftell(f);
fseek(f, 0, SEEK_SET);
char *buf = malloc((size_t)size + 1);
size_t got = fread(buf, 1, (size_t)size, f);
buf[got] = '\0';
```

`ftell` returns `long`; for files > 2 GB use `fgetpos`/`fsetpos`. `fseek` on
text files has portability limits; this is fine for the course.

### 14.4 Writing and rewriting safely

Never write the new version over the file you are still reading. Write to a
temporary file, then rename:

```c
FILE *in = fopen("data.txt", "r");
FILE *out = fopen("data.tmp", "w");
/* copy with modifications */
fclose(in);
if (fclose(out) != 0) { /* handle */ }
remove("data.txt");
rename("data.tmp", "data.txt");
```

On POSIX, `rename` atomically replaces; on Windows, `remove` first. If the
program crashes mid-write, the original is intact (with the temp leftover).

### 14.5 Binary files

```c
typedef struct {
    int id;
    char name[32];
    double score;
} Record;

/* write one record */
Record r = {1, "Anna", 4.5};
size_t n = fwrite(&r, sizeof r, 1, f);   /* n == 1 on success */

/* read one record */
Record out;
if (fread(&out, sizeof out, 1, f) == 1) {
    /* got a complete record */
}
```

- `fwrite`/`fread` take element size and count; they return the number of
  complete elements transferred.
- Binary files are fast and fixed-size, but **not portable**: padding,
  endianness, `int` size, and floating-point representation vary.
- Do not write a struct with pointers; write the pointed-to data or an index.
- Text is portable and debuggable; prefer it unless the task demands binary.

Checking for EOF correctly:

```c
while (fread(&out, sizeof out, 1, f) == 1) { ... }
/* after the loop: feof(f) or ferror(f) */
```

Do not use `while (!feof(f))` with `fread` either: the last read sets EOF and
the body runs once more with stale data.

### 14.6 Seeking

```c
fseek(f, 0, SEEK_SET);       /* beginning */
fseek(f, 0, SEEK_END);       /* end */
fseek(f, offset, SEEK_CUR);  /* relative */
long pos = ftell(f);
```

Binary record file: record `i` starts at `i * sizeof(Record)`:

```c
fseek(f, (long)i * (long)sizeof(Record), SEEK_SET);
fread(&r, sizeof r, 1, f);
```

For text, offsets are byte positions but line endings may be translated; keep
seeking to binary files.

### 14.7 Parsing CSV

Simple case, no quotes:

```c
char line[512];
while (fgets(line, sizeof line, f) != NULL) {
    line[strcspn(line, "\r\n")] = '\0';
    char *fields[16];
    size_t nf = split(line, ',', fields, 16);
    if (nf < 3) continue;                /* skip malformed */
    int id = atoi(fields[0]);
    /* ... */
}
```

Quoted CSV (`"Smith, John"`) needs a state machine (chapter 21): inside quotes,
commas are data; `""` is a literal quote. Do not pretend a `strtok` call handles
it.

`\r\n` on Windows: strip both `\r` and `\n` with `strcspn(line, "\r\n")`.

### 14.8 Error handling

```c
if (f == NULL) {
    fprintf(stderr, "Cannot open '%s'\n", path);
    return false;
}
```

`perror(prefix)` appends the system error message for `errno`. Use it for
I/O failures.

Distinguish:

- file missing/unreadable (recoverable: report, skip, create);
- malformed content (report line number, skip or abort);
- write failure (disk full, permissions — abort);
- allocation failure (abort or degrade).

Print errors to `stderr`, not `stdout`, so test harnesses that compare output
are not polluted.

### 14.9 Standard input/output as files

```sh
./app < input.txt > output.txt 2> errors.txt
```

`stdin`, `stdout`, `stderr` are already open `FILE *`. You can pass them to
functions expecting a stream:

```c
void process(FILE *in, FILE *out);
```

This makes the same code work on files and on the console. It is also how you
test: feed a file, compare output.

### 14.11 Worked example: word count

```c
#include <ctype.h>
#include <stdio.h>

int main(int argc, char **argv) {
    FILE *f = stdin;
    if (argc == 2) {
        f = fopen(argv[1], "r");
        if (!f) { perror(argv[1]); return 1; }
    } else if (argc > 2) {
        fprintf(stderr, "usage: %s [file]\n", argv[0]);
        return 1;
    }

    unsigned long lines = 0, words = 0, bytes = 0;
    int ch, in_word = 0;
    while ((ch = fgetc(f)) != EOF) {
        ++bytes;
        if (ch == '\n') ++lines;
        if (isspace((unsigned char)ch)) {
            in_word = 0;
        } else if (!in_word) {
            in_word = 1;
            ++words;
        }
    }
    if (argc == 2) fclose(f);
    printf("%lu %lu %lu\n", lines, words, bytes);
    return 0;
}
```

This is the `wc` program in miniature. Note `unsigned char` in `isspace`.

### 14.12 Worked example: load a CSV into a dynamic array

```c
typedef struct {
    int id;
    char name[64];
    double score;
} Student;

Student *load_students(const char *path, size_t *out_count) {
    *out_count = 0;
    FILE *f = fopen(path, "r");
    if (!f) return NULL;

    Student *arr = NULL;
    size_t len = 0, cap = 0;
    char line[256];

    while (fgets(line, sizeof line, f) != NULL) {
        line[strcspn(line, "\r\n")] = '\0';
        if (line[0] == '\0' || line[0] == '#') continue;

        Student s;
        char extra;
        if (sscanf(line, "%d,%63[^,],%lf %c", &s.id, s.name, &s.score, &extra) != 3)
            continue;   /* malformed line */

        if (len == cap) {
            size_t nc = cap ? cap * 2 : 16;
            Student *p = realloc(arr, nc * sizeof *p);
            if (!p) { free(arr); fclose(f); return NULL; }
            arr = p;
            cap = nc;
        }
        arr[len++] = s;
    }

    fclose(f);
    *out_count = len;
    return arr;      /* caller frees; returns NULL for empty file too */
}
```

The `%c` trick detects trailing garbage: it matches only if there is an extra
character after the expected fields. Whitespace before `%c` is skipped; if a
line has trailing spaces, it may match. For strict parsing, parse fields with
your own splitter and validate each.

Caller:

```c
size_t n;
Student *s = load_students("students.csv", &n);
if (!s && n != 0) { /* error */ }
for (size_t i = 0; i < n; ++i) { /* ... */ }
free(s);
```

Note the ambiguity: `NULL` can mean "error" or "empty". Return a status flag or
use an output parameter for the error. Design contracts carefully
(chapter 24).

**Key ideas**

- `fopen` modes; always check for NULL; always `fclose`.
- Text: `fgets` + `sscanf`/manual parsing is the robust default.
- Binary: `fwrite`/`fread` with element counts; not portable.
- Test read calls, not `feof`.
- Rewrite via temp file + rename.
- Errors to `stderr`; support `stdin`/`stdout`.

**Traps**

- `while (!feof(f))` processing stale data.
- `fscanf` infinite loop on malformed input.
- Writing structs with pointers or padding to disk.
- Forgetting `\r` when parsing Windows files.
- Using `fopen`'s failure as "empty file".


---

---

## 15. Modules and the build

### 15.1 Why split

A 2000-line `main.c` is hard to navigate, test, and reuse. Split by
responsibility:

```
project/
├── main.c
├── station.h
├── station.c
├── network.h
├── network.c
├── io.h
├── io.c
└── Makefile
```

- `.h` files contain **declarations**: types, prototypes, macros, `extern`
  declarations.
- `.c` files contain **definitions**: function bodies, global variable storage.

One `.c` per module, one `.h` per module's public interface. Internal helpers
are `static` in the `.c`.

### 15.2 Headers and include guards

```c
/* station.h */
#ifndef STATION_H
#define STATION_H

#include <stddef.h>

typedef struct {
    char name[64];
    unsigned line_mask;
} Station;

/* Returns the index of the station or -1. */
int station_find(const Station *stations, size_t n, const char *name);

#endif
```

The guard prevents double inclusion in one translation unit. Alternatives:
`#pragma once` (non-standard but universally supported). Use guards in the
course; they always work.

The header should include what it uses (`<stddef.h>` for `size_t`,
`<stdbool.h>` for `bool`), or forward-declare. Do not include `.c` files.

### 15.3 Definition and linkage

```c
/* station.c */
#include "station.h"
#include <string.h>

int station_find(const Station *stations, size_t n, const char *name) {
    for (size_t i = 0; i < n; ++i)
        if (strcmp(stations[i].name, name) == 0)
            return (int)i;
    return -1;
}
```

```c
/* main.c */
#include <stdio.h>
#include "station.h"

int main(void) {
    Station s[] = {{"Deak", 0x1}, {"Keleti", 0x2}};
    printf("%d\n", station_find(s, 2, "Keleti"));
    return 0;
}
```

Build:

```sh
gcc -std=c17 -Wall -Wextra -Wpedantic -g -c station.c -o station.o
gcc -std=c17 -Wall -Wextra -Wpedantic -g -c main.c -o main.o
gcc station.o main.o -o app
```

Or in one command:

```sh
gcc -std=c17 -Wall -Wextra -Wpedantic -g station.c main.c -o app
```

- `static` at file scope: the name has internal linkage (visible only in that
  `.c`). Use it for helpers.
- `extern` on a declaration: "defined elsewhere". For functions, `extern` is
  implied.
- A global variable defined in one `.c` and declared `extern` in the header is
  possible, but globals are hard to test; prefer passing a context struct.

### 15.4 The common linker errors

| Error | Cause | Fix |
|---|---|---|
| `undefined reference to 'foo'` | declared but not defined, or `.c` not compiled/linked | add the source file or define it |
| `multiple definition of 'x'` | a variable/function defined in a header included by several `.c` | declare `extern` in `.h`, define in one `.c`; functions: define once |
| `implicit declaration of function` | missing `#include` or prototype | include the header |
| `redefinition of struct` | header included twice without guard | add `#ifndef` guard |
| `conflicting types for 'foo'` | prototype and definition disagree | make signatures identical |

### 15.5 A Makefile

```make
CC      = gcc
CFLAGS  = -std=c17 -Wall -Wextra -Wpedantic -g
LDLIBS  = -lm
TARGET  = app
OBJS    = main.o station.o network.o io.o

$(TARGET): $(OBJS)
	$(CC) $(CFLAGS) -o $@ $^ $(LDLIBS)

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) $(TARGET)

.PHONY: clean
```

**The recipe lines must start with a TAB, not spaces.** This is the number one
Makefile error. On Windows, use `mingw32-make` or `make` from MSYS2; or just
keep a `build.bat`:

```bat
gcc -std=c17 -Wall -Wextra -Wpedantic -g main.c station.c network.c io.c -o app.exe
```

### 15.6 Design rules for modules

1. **One responsibility per module.**
2. **Hide representation.** Expose functions, not internals. If callers reach
   into your struct fields, you can never change the layout.
3. **No hidden global state.** Pass what you need.
4. **Headers are documentation.** Every public function gets a contract
   comment.
5. **Compile each `.c` with warnings.** A warning in an unused module is still
   a bug.
6. **Avoid circular includes.** Forward-declare structs (`struct Node;`) in the
   header and include the full definition only in the `.c` that needs it.

Example of a clean interface:

```c
/* list.h */
#ifndef LIST_H
#define LIST_H
#include <stdbool.h>
#include <stddef.h>

typedef struct List List;   /* opaque type */

List *list_create(void);
void  list_destroy(List *l);
bool  list_push(List *l, int value);
size_t list_size(const List *l);
bool  list_get(const List *l, size_t index, int *out);
#endif
```

The caller cannot touch the representation; you can change it freely.

### 15.7 debugmalloc in a multi-file project

Include `debugmalloc.h` **last** in every `.c`:

```c
#include "station.h"
#include "debugmalloc.h"
```

All translation units must use the same allocator macros. If one file calls
plain `free` on memory allocated through debugmalloc, the bookkeeping breaks.
Remove debugmalloc from all files at once when you stop using it.

### 15.8 Build variants

```sh
# release
gcc -std=c17 -O2 -Wall -Wextra -o app *.c
# debug
gcc -std=c17 -O0 -g -fsanitize=address,undefined -Wall -Wextra -o app *.c
```

Never debug optimized code: variables disappear, lines reorder, UB changes
behavior. Compile with `-O0 -g` while developing.

**Key ideas**

- Headers declare, sources define; guards prevent double inclusion.
- `static` hides; `extern` shares.
- Compile all sources; link once.
- Makefiles/tabs (or a build script) automate the command.
- Hide representation behind functions.

**Traps**

- Defining a function in a header (multiple definition).
- Forgetting a source file in the link command.
- Missing include guard.
- Makefile with spaces instead of tabs.
- Mixing debugmalloc and plain malloc across files.


---

### Part II checkpoint

From a blank directory, without notes:

1. Write `vector.h`/`vector.c` implementing an `int` vector with
   `init/push/get/free`, plus a `main.c` that reads numbers until EOF and
   prints them reversed. Build with a Makefile.
2. Load a CSV of `id,name,score` into a dynamic array, compute the average,
   print the top three, and free everything.
3. Write a program that copies a text file line by line, numbering each line,
   and handles a missing input file gracefully.
4. Implement `my_strlen`, `my_strcpy`, `my_strcmp`, `my_strstr` and test them
   against the library on random strings.
5. Explain the output of `debugmalloc` for a deliberate leak and a deliberate
   double free.
## Part III — Data structures and algorithms


## Task details

### t01 — Numbered copy

**File:** `work/t01.c`

The first argument is a file name. Copy its lines to stdout with a 1-based
line number in a 4-character right-aligned field:

```text
%4d: <line>
```

A final line without `'\n'` is still copied. Missing argument or unreadable
file: message to stderr, exit 1.

### t02 — Config parser

**File:** `work/t02.c`

Read `key=value` lines from stdin. Ignore blank lines and lines starting
with `#`. Recognized keys: `host` (default `localhost`), `port` (default
`80`), `debug` (default `0`). Print exactly:

```text
host=<value>
port=<value>
debug=<value>
```

### t03 — Delete a line

**File:** `work/t03.c`

Arguments: `<file> <id>`. The file contains `id text` lines. Print every
line whose id is not `<id>`, preserving order. If the id is absent, print the
file unchanged.

### t04 — Binary records

**File:** `work/t04.c`

Create `records.bin` with 100 records of type

```c
typedef struct { int id; char name[24]; double score; } Record;
```

with `id = i`, `name = "name<i>"`, `score = i`. Then read record 42 with
`fseek`/`fread`, set its score to `99.5`, write it back in place, and print:

```text
count=100
id=42 name=name42 score=99.50
```

### t05 — Read a CSV file

**File:** `work/t05.c`

The first argument is a CSV file `id,name,score` (no header). Parse it
line by line; skip malformed lines (wrong field count or invalid numbers).
Print:

```text
valid=<count>
<id> <name> <score>
...
```

in file order.

