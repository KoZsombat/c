# Week 08 — Dynamic memory

> Part 08 of the Prog 1 repo. Previous week: see `../week07-*` (if any).
> Next week: see the folder list.

**Goal:** Allocate at runtime, grow arrays, build 2D structures, and free everything. debugmalloc is your referee.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--read-until-eof) | Read until EOF | `tests/t01` |
| [t02](#t02--sort-lines) | Sort lines | `tests/t02` |
| [t03](#t03--dynamic-matrix) | Dynamic matrix | `tests/t03` |
| [t04](#t04--jagged-triangle) | Jagged triangle | `tests/t04` |
| [t05](#t05--longest-line) | Longest line | `tests/t05` |
| [t06](#t06--filter-evens) | Filter evens | `tests/t06` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week08-dynamic-memory
# or one task:
python tools/check.py weeks/week08-dynamic-memory --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 13. Dynamic memory

### 13.1 Stack and heap

Automatic variables live on the **stack**: allocated on block entry, freed on
exit, fast, limited (typically 1–8 MB). They cannot survive the function.

Dynamic memory lives on the **heap**: allocated explicitly with `malloc`,
freed explicitly with `free`, limited by available RAM, slower, and can outlive
the function that created it.

```c
int on_stack[1000];                 /* automatic */
int *on_heap = malloc(1000 * sizeof *on_heap);   /* dynamic */
free(on_heap);
```

If the size is known and small, use the stack. If it is chosen at runtime,
large, or must be returned, use the heap.

### 13.2 `malloc`, `calloc`, `realloc`, `free`

```c
#include <stdlib.h>

void *malloc(size_t size);                  /* uninitialized bytes */
void *calloc(size_t count, size_t size);    /* zeroed */
void *realloc(void *ptr, size_t new_size);  /* resize, may move */
void free(void *ptr);                       /* release */
```

```c
int *a = malloc(10 * sizeof *a);
if (a == NULL) {
    /* allocation failed: handle, do not dereference */
}

int *b = calloc(10, sizeof *b);     /* all zeros */
if (b == NULL) { /* ... */ }

int *c = realloc(a, 20 * sizeof *c);
if (c == NULL) {
    /* a is still valid and must be freed; do not overwrite it */
} else {
    a = c;
}

free(b);
free(a);
```

Rules:

- `sizeof *p` is the idiomatic element size; it stays correct if the type
  changes. `malloc(n * sizeof(int))` is fine but duplicates the type.
- Check for `NULL`. `malloc(0)` may return `NULL` or a unique pointer; do not
  rely on either.
- `free(NULL)` is a no-op and safe.
- `free` must receive a pointer returned by `malloc/calloc/realloc` (or NULL).
  Freeing a stack address or an interior pointer is UB.
- After `free(p)`, `p` is dangling. Set `p = NULL` if it may be used again.
- `realloc(p, 0)` is implementation-defined; free explicitly instead.
- Do not mix `malloc` and `new`/`delete` (C++); this is C.

#### Overflow in the size computation

```c
size_t n = ...;
if (n > SIZE_MAX / sizeof *p) { /* too large */ }
int *p = malloc(n * sizeof *p);
```

`n * sizeof *p` can wrap for enormous `n`, allocating a small buffer. `calloc`
is specified to fail when the product overflows.

### 13.3 Ownership

Every allocation has exactly one owner responsible for freeing it. Ownership
must be documented:

```c
/* Returns a newly allocated copy; caller must free(). */
char *read_line(void);

/* Borrowed pointer into the list; do not free. */
const char *list_name(const List *l);
```

Common ownership patterns:

- The function that allocates returns the pointer and transfers ownership.
- The function that receives an owned pointer frees it (or stores it with a
  clear contract).
- A container owns its elements and frees them when it is destroyed.

If two parts of the program think they own the same block, you get a double
free. If nobody owns it, you get a leak.

### 13.4 A dynamic array (vector)

The most important pattern in the course. Grow on demand; keep length and
capacity separate.

```c
#include <stdbool.h>
#include <stddef.h>
#include <stdlib.h>

typedef struct {
    int *data;
    size_t len;
    size_t cap;
} IntVec;

void vec_init(IntVec *v) {
    v->data = NULL;
    v->len = 0;
    v->cap = 0;
}

void vec_free(IntVec *v) {
    free(v->data);
    v->data = NULL;
    v->len = v->cap = 0;
}

bool vec_reserve(IntVec *v, size_t need) {
    if (need <= v->cap) return true;
    size_t newcap = v->cap ? v->cap : 8;
    while (newcap < need) {
        if (newcap > SIZE_MAX / 2) { newcap = need; break; }
        newcap *= 2;
    }
    int *p = realloc(v->data, newcap * sizeof *p);
    if (p == NULL) return false;
    v->data = p;
    v->cap = newcap;
    return true;
}

bool vec_push(IntVec *v, int value) {
    if (!vec_reserve(v, v->len + 1)) return false;
    v->data[v->len++] = value;
    return true;
}

int main(void) {
    IntVec v;
    vec_init(&v);
    for (int i = 0; i < 100; ++i)
        if (!vec_push(&v, i * i)) { vec_free(&v); return 1; }
    for (size_t i = 0; i < v.len; ++i)
        printf("%d\n", v.data[i]);
    vec_free(&v);
    return 0;
}
```

Why double the capacity? Appending `n` elements one by one costs O(n) *amortized*
because reallocation happens O(log n) times and copies a total of O(n)
elements. Growing by +1 each time costs O(n^2).

Shrinking: usually do not. If memory matters, halve when `len < cap/4`, but
beware of thrashing.

`vec_reserve` returns `bool`; callers must handle failure. In exam code,
`exit(EXIT_FAILURE)` on allocation failure is acceptable if the task does not
require recovery.

### 13.5 Two-dimensional dynamic arrays

#### Array of row pointers

```c
int **matrix_alloc(size_t rows, size_t cols) {
    int **m = malloc(rows * sizeof *m);
    if (m == NULL) return NULL;
    for (size_t r = 0; r < rows; ++r) {
        m[r] = malloc(cols * sizeof *m[r]);
        if (m[r] == NULL) {
            for (size_t k = 0; k < r; ++k) free(m[k]);
            free(m);
            return NULL;
        }
    }
    return m;
}

void matrix_free(int **m, size_t rows) {
    if (m == NULL) return;
    for (size_t r = 0; r < rows; ++r) free(m[r]);
    free(m);
}
```

- Each row is a separate allocation; rows can have different lengths.
- `m[r][c]` works.
- Freeing requires freeing every row first, then the pointer array.
- `rows` and `cols` are not stored in the pointer; pass them or wrap in a
  struct.

#### Flat array

```c
typedef struct {
    int *data;
    size_t rows, cols;
} Matrix;

bool matrix_init(Matrix *m, size_t rows, size_t cols) {
    m->data = calloc(rows * cols, sizeof *m->data);
    if (m->data == NULL) return false;
    m->rows = rows;
    m->cols = cols;
    return true;
}

static inline int *matrix_at(Matrix *m, size_t r, size_t c) {
    return &m->data[r * m->cols + c];
}

void matrix_free2(Matrix *m) {
    free(m->data);
    m->data = NULL;
    m->rows = m->cols = 0;
}
```

One allocation, one free, better cache behavior. The index arithmetic is the
only complication.

### 13.6 Arrays of strings

```c
char **lines = malloc(capacity * sizeof *lines);
/* each lines[i] = malloc(len + 1) or a pointer to an existing string */
```

Freeing: free each string, then the array. Ownership must be clear: did you
`strdup` each line, or point into one big buffer? Mixing is a leak/double-free
bug.

A safer design is one big `char *buf` containing all bytes plus offsets, or a
`StringVec` struct with `char **data, size_t len, size_t cap`.

### 13.7 Deep copy

```c
typedef struct {
    char *name;
    int *values;
    size_t n;
} Record;

Record *record_clone(const Record *src) {
    Record *dst = malloc(sizeof *dst);
    if (!dst) return NULL;
    dst->name = NULL;
    dst->values = NULL;
    dst->n = 0;

    size_t name_len = strlen(src->name) + 1;
    dst->name = malloc(name_len);
    if (!dst->name) goto fail;
    memcpy(dst->name, src->name, name_len);

    if (src->n > 0) {
        dst->values = malloc(src->n * sizeof *dst->values);
        if (!dst->values) goto fail;
        memcpy(dst->values, src->values, src->n * sizeof *dst->values);
    }
    dst->n = src->n;
    return dst;

fail:
    free(dst->name);
    free(dst->values);
    free(dst);
    return NULL;
}
```

Struct assignment (`*dst = *src`) would copy the pointers, not the data: two
records sharing the same buffers, then a double free. Deep copy duplicates
everything.

### 13.8 The classic dynamic-memory bugs

| Bug | Cause | Symptom |
|---|---|---|
| Leak | missing `free` | memory grows; debugmalloc reports at exit |
| Double free | two owners | crash/abort |
| Use-after-free | using `p` after `free(p)` | garbage or crash |
| Invalid free | `free(stack_ptr)` / `free(p + 1)` | abort |
| Lost pointer | `p = malloc(...); p = malloc(...);` | leak |
| Off-by-one | `malloc(n)` then writing `n` bytes | heap corruption |
| Uninitialized read | `malloc` then reading before writing | garbage |
| `realloc` misuse | `p = realloc(p, n)` then failure | leak of old block |
| Wrong size | `malloc(sizeof p)` instead of `sizeof *p` | too small |
| Wrong cast | `malloc(n * sizeof(int*))` for ints | too large/small |

`realloc` misuse detail:

```c
int *q = realloc(p, new_size);
if (q == NULL) {
    /* p is still allocated and valid; do not lose it */
    free(p);
    return false;
}
p = q;
```

### 13.9 Tools

- **debugmalloc** (course): include in every `.c`; reports leaks, overruns,
  double frees at exit.
- **AddressSanitizer**: `-fsanitize=address` catches out-of-bounds, UAF,
  double free with precise stack traces. Best on Linux/macOS; MinGW support
  varies.
- **Valgrind** (Linux): `valgrind --leak-check=full ./app`.
- **Static analysis**: compiler warnings, `-fanalyzer` (GCC), `clang-tidy`.

Run one of these before submitting. A leak that "works" on your machine loses
points in the lab.

### 13.10 Worked example: read all lines from a stream

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    char **items;
    size_t len, cap;
} StringVec;

bool sv_push(StringVec *v, char *owned) {
    if (v->len == v->cap) {
        size_t nc = v->cap ? v->cap * 2 : 8;
        char **p = realloc(v->items, nc * sizeof *p);
        if (!p) return false;
        v->items = p;
        v->cap = nc;
    }
    v->items[v->len++] = owned;
    return true;
}

void sv_free(StringVec *v) {
    for (size_t i = 0; i < v->len; ++i)
        free(v->items[i]);
    free(v->items);
    v->items = NULL;
    v->len = v->cap = 0;
}
```

Reading lines of unknown length with `getline` (POSIX) is convenient on Linux;
on Windows, write your own growable line reader:

```c
char *read_line(FILE *f) {
    size_t cap = 128, len = 0;
    char *buf = malloc(cap);
    if (!buf) return NULL;
    int ch;
    while ((ch = fgetc(f)) != EOF && ch != '\n') {
        if (len + 1 >= cap) {
            size_t nc = cap * 2;
            char *p = realloc(buf, nc);
            if (!p) { free(buf); return NULL; }
            buf = p;
            cap = nc;
        }
        buf[len++] = (char)ch;
    }
    if (ch == EOF && len == 0) { free(buf); return NULL; }
    buf[len] = '\0';
    return buf;
}
```

Check the `EOF`-with-data case: the last line without a newline is returned.
Check the empty-line case: `len == 0`, `ch == '\n'` returns `""`.

### 13.11 Flexible array members (C99)

```c
typedef struct {
    size_t len;
    int data[];
} IntArray;

IntArray *ia = malloc(sizeof *ia + n * sizeof ia->data[0]);
ia->len = n;
```

One allocation for header + elements. Useful, but not required by the course;
do not use it if the task asks for a conventional struct.

**Key ideas**

- Heap memory is explicit: `malloc` → use → `free`.
- Keep length and capacity in a struct; grow geometrically.
- Every allocation has one owner; document transfers.
- `realloc` may move; keep the old pointer until success.
- Deep copy duplicates pointed-to data.
- Test with debugmalloc/ASan.

**Traps**

- `p = realloc(p, n)` losing the original on failure.
- `sizeof(pointer)` instead of `sizeof *pointer`.
- Freeing rows of a 2D array in the wrong order.
- Returning a pointer to a local array.
- Forgetting `strlen + 1`.


---


## Task details

### t01 — Read until EOF

**File:** `work/t01.c`

Read integers until EOF into a dynamically growing array of `int`. Print them
in reverse order, space-separated, then free everything. For no input print
nothing.

### t02 — Sort lines

**File:** `work/t02.c`

Read lines until EOF into a dynamically growing array of strings. Sort them
lexicographically, print one per line, and free every string and the array.

### t03 — Dynamic matrix

**File:** `work/t03.c`

Read `rows cols`. Allocate a 2D matrix dynamically (array of row pointers),
fill it with `r * cols + c`, print it row by row (values separated by one
space), then free every row and the pointer array.

### t04 — Jagged triangle

**File:** `work/t04.c`

Read `n`. Allocate a jagged array with `n` rows, row `i` having `i + 1`
integers (0-based `i`). Fill row `i` with `i + 1` repeated, print each row
(space-separated), then free everything.

### t05 — Longest line

**File:** `work/t05.c`

Read lines of unknown length until EOF using a growable buffer. Print the
first longest line as `<length>: <text>`. For no input print `0: `.

### t06 — Filter evens

**File:** `work/t06.c`

Read `n`, then `n` integers into a dynamic array. Remove all even values in
place and print `<count>: <remaining values>`. For none print `0:`.

