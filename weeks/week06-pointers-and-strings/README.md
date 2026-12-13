# Week 06 — Pointers and strings

> Part 06 of the Prog 1 repo. Previous week: see `../week05-*` (if any).
> Next week: see the folder list.

**Goal:** The heart of C: addresses, pointer arithmetic, C strings, safe input, and the string library.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--reverse-a-string) | Reverse a string | `tests/t01` |
| [t02](#t02--palindrome) | Palindrome | `tests/t02` |
| [t03](#t03--words-in-a-line) | Words in a line | `tests/t03` |
| [t04](#t04--normalize-spaces) | Normalize spaces | `tests/t04` |
| [t05](#t05--split-csv) | Split CSV | `tests/t05` |
| [t06](#t06--parse-ints) | Parse ints | `tests/t06` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week06-pointers-and-strings
# or one task:
python tools/check.py weeks/week06-pointers-and-strings --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 11. Pointers

### 11.1 Addresses

Every object has an address. `&x` is the address of `x`; its type is
"pointer to the type of x".

```c
int x = 42;
int *p = &x;        /* p holds the address of x */
printf("%p\n", (void *)p);
printf("%d\n", *p); /* 42: dereference */
*p = 7;             /* x becomes 7 */
```

A pointer is a variable whose value is an address. On 64-bit systems it is 8
bytes, regardless of the pointed-to type.

### 11.2 Declaration syntax

```c
int *p;             /* pointer to int */
int* p;             /* same; spacing is style */
int *p, *q;         /* two pointers */
int *p, q;          /* p is int*, q is int — the star binds to the name */
```

Read declarations right to left: `int *p` — "p is a pointer to int";
`const int *p` — "p is a pointer to const int" (cannot write `*p`);
`int * const p` — "p is a const pointer to int" (cannot reassign `p`);
`const int * const p` — both.

### 11.3 NULL

```c
#include <stddef.h>

int *p = NULL;
if (p != NULL) { /* safe to dereference */ }
```

`NULL` is a null pointer constant (often `((void*)0)` or `0`). Dereferencing
NULL is UB and almost always crashes. Initialize pointers to NULL, and test
before dereferencing pointers that may be absent.

`if (p)` is idiomatic for `p != NULL`; `if (!p)` for the opposite.

### 11.4 Pointer arithmetic

Pointer arithmetic is in **elements**, not bytes:

```c
int a[5] = {10, 20, 30, 40, 50};
int *p = a;         /* &a[0] */
printf("%d\n", *(p + 2));   /* 30 */
printf("%d\n", p[2]);       /* 30; p[i] == *(p+i) */
p++;                         /* now points to a[1] */
printf("%d\n", *p);          /* 20 */
printf("%td\n", p - a);      /* 1, ptrdiff_t */
```

- `p + n` is only defined within the array (or one past the end) and for the
  null pointer in limited ways. Anything else is UB.
- `p2 - p1` is defined only for pointers into the same array; result is
  `ptrdiff_t`.
- `a[i]` is `*(a+i)`, hence `i[a]` is legal but never use it.
- One-past-the-end is valid to compute and compare, not to dereference. This is
  why `[begin, end)` loops work.

### 11.5 Arrays and pointers

```c
int a[5];
int *p = a;             /* array decays to &a[0] */
```

`a` is not a pointer, but in most expressions it converts to one. Differences:

```c
sizeof(a)   /* 20 (whole array) */
sizeof(p)   /* 8 (pointer) */
```

You cannot assign to an array (`a = p` is an error), but you can assign a
pointer. An array parameter is a pointer, so `sizeof` inside the function is
the pointer size.

### 11.6 Pointers to pointers

```c
int x = 5;
int *p = &x;
int **pp = &p;

**pp = 9;           /* x = 9 */
*pp = NULL;         /* p = NULL */
```

Use cases: modifying a caller's pointer (e.g. `insert(Node **head, ...)`),
dynamic 2D arrays (`int **`), arrays of strings (`char **`), and `main`'s
`argv`.

```c
void allocate_int(int **out) {
    *out = malloc(sizeof **out);
    if (*out) **out = 42;
}
```

Do not go deeper than two levels unless you can draw the diagram.

### 11.7 `void *`

`void *` is a generic pointer: it converts to/from any object pointer without a
cast. You cannot dereference or do arithmetic on it (GCC allows arithmetic as
an extension; do not rely on it).

```c
void *raw = malloc(100);
int *ip = raw;      /* implicit conversion in C */
```

This is the basis of `qsort`, `bsearch`, and generic containers
(chapter 22).

### 11.8 Pointers and `const`

```c
void print(const char *s);       /* reads only */
void fill(char *dest, size_t n);
```

Passing a string literal to a `char *` parameter and then writing to it is UB
(literals are read-only, often in read-only memory). `const char *` catches
this at compile time.

### 11.9 Functions and pointers

A function's name decays to a pointer to the function:

```c
int (*cmp)(const void *, const void *) = ...;   /* function pointer */
```

Chapter 22 covers function pointers in depth. For now, know the syntax exists
and that `qsort` uses it.

### 11.10 Passing by pointer

```c
void swap(int *a, int *b) {
    int t = *a;
    *a = *b;
    *b = t;
}

void min_max(const int *a, size_t n, int *lo, int *hi) {
    /* out-parameters */
}

int parse_int(const char *s, int *out) {
    return sscanf(s, "%d", out) == 1;
}
```

Rules:

- The pointer must point to a valid object of the right type.
- Out-parameters are usually last.
- Document whether the function writes through the pointer.
- Return a `bool`/error code when the operation can fail; do not silently
  ignore invalid pointers.

### 11.11 Common pointer bugs

| Bug | Symptom | Fix |
|---|---|---|
| Uninitialized pointer (`int *p; *p = 1;`) | crash or corruption | initialize to `NULL` / a real object |
| Dangling pointer (points to freed or out-of-scope object) | random corruption | set to NULL after free; never return addresses of locals |
| Double free | allocator abort | one owner per allocation |
| Off-by-one (`p[n]`) | corruption | indices `0..n-1` |
| Wrong pointer type cast | misaligned/wrong reads | keep types honest |
| Modifying a string literal | crash | `const char *` / `char[]` |

```c
int *bad(void) {
    int x = 5;
    return &x;          /* x dies when the function returns: dangling */
}
```

### 11.12 Worked example: pointer-based array traversal

```c
#include <stdio.h>
#include <stddef.h>

int sum(const int *begin, const int *end) {
    int s = 0;
    for (const int *p = begin; p != end; ++p)
        s += *p;
    return s;
}

int main(void) {
    int a[] = {1, 2, 3, 4, 5};
    printf("%d\n", sum(a, a + 5));   /* 15 */
    return 0;
}
```

The `[begin, end)` convention is used throughout the C++ standard library and
by many C APIs. It is worth internalizing.

**Key ideas**

- A pointer stores an address; `&` takes one, `*` follows one.
- Pointer arithmetic is in elements; one-past-end is valid.
- Arrays decay to pointers in expressions; `sizeof` distinguishes them.
- Initialize pointers; free exactly once; never return addresses of locals.
- `void *` is the generic object pointer.

**Traps**

- `int *p, q;` (q is not a pointer).
- Dereferencing NULL or an uninitialized pointer.
- Comparing pointers from different arrays.
- Forgetting that `p++` in `*p++` increments the pointer, not the value; `(*p)++`
  increments the value.


---

---

## 12. Strings

### 12.1 Representation

A C string is a sequence of bytes terminated by `'\0'` (value 0). The length
does not include the terminator.

```c
char s1[] = "hello";        /* 6 bytes: h e l l o \0 */
char s2[10] = "hello";      /* 10 bytes, 4 zero bytes after '\0' */
const char *s3 = "hello";   /* pointer to a read-only literal */
```

`s1` is modifiable; `s3[0] = 'H'` is UB (often a segfault). If you need a
modifiable string from a literal:

```c
char buf[32];
strcpy(buf, "hello");
```

### 12.2 `sizeof` vs `strlen`

```c
char s[10] = "hello";
sizeof s      /* 10, the array */
strlen(s)     /* 5, up to '\0' */
sizeof "hello" /* 6 */
```

For a `char *p`, `sizeof p` is the pointer size, not the string length.

### 12.3 Reading strings

```c
char name[32];

/* token style: stops at whitespace, cannot read spaces */
if (scanf("%31s", name) == 1) { ... }

/* line style: reads spaces, includes '\n' if it fits */
if (fgets(name, sizeof name, stdin) != NULL) {
    name[strcspn(name, "\n")] = '\0';   /* remove newline */
}
```

`strcspn(s, "\n")` returns the index of the first `\n` (or the end). This is
the cleanest newline removal. The `chomp` function from chapter 5 is equivalent.

Never use `gets`. `scanf("%s")` without a width is a buffer overflow waiting to
happen.

### 12.4 The standard string library

Include `<string.h>`.

| Function | Meaning | Notes |
|---|---|---|
| `strlen(s)` | length | O(n) every call; store it if reused |
| `strcpy(dst, src)` | copy including `\0` | no bounds check; dst must be big enough |
| `strncpy(dst, src, n)` | copy at most n bytes | does **not** terminate if src is too long |
| `strcat(dst, src)` | append | no bounds check |
| `strncat(dst, src, n)` | append at most n | terminates (space for `\0` still needed) |
| `strcmp(a, b)` | lexicographic compare | returns <0, 0, >0; not necessarily -1/1 |
| `strncmp(a, b, n)` | compare at most n | |
| `strchr(s, c)` | first occurrence of `c` | returns `char *` or NULL |
| `strrchr(s, c)` | last occurrence | |
| `strstr(hay, needle)` | substring search | returns pointer or NULL |
| `strtok(s, delim)` | split into tokens | modifies `s`, keeps state; not reentrant |
| `strspn`, `strcspn` | span of set / complement | useful for trimming |
| `memcpy(dst, src, n)` | copy bytes | undefined for overlapping regions |
| `memmove(dst, src, n)` | copy bytes | safe for overlap |
| `memcmp(a, b, n)` | compare bytes | |
| `memset(p, c, n)` | fill bytes | |

`sprintf`/`snprintf` are in `<stdio.h>`:

```c
char buf[64];
int n = snprintf(buf, sizeof buf, "%d-%02d", year, month);
if (n < 0 || (size_t)n >= sizeof buf) {
    /* truncated; handle */
}
```

`snprintf` always NUL-terminates (if the buffer size is > 0) and returns the
length that *would* have been written. Use it instead of `sprintf`.

#### `strncpy` is not a safe `strcpy`

```c
char dst[5];
strncpy(dst, "hello", sizeof dst);   /* dst = {'h','e','l','l','o'} — NO NUL */
```

You must add the terminator:

```c
dst[sizeof dst - 1] = '\0';
```

Or write your own bounded copy:

```c
void copy_string(char *dst, size_t cap, const char *src) {
    if (cap == 0) return;
    size_t i = 0;
    for (; i + 1 < cap && src[i] != '\0'; ++i)
        dst[i] = src[i];
    dst[i] = '\0';
}
```

### 12.5 Writing the library functions yourself

Exams often ask for these. Write them from the contract, not from memory.

```c
size_t my_strlen(const char *s) {
    const char *p = s;
    while (*p != '\0') ++p;
    return (size_t)(p - s);
}

char *my_strcpy(char *dst, const char *src) {
    char *d = dst;
    while ((*d++ = *src++) != '\0') { }
    return dst;
}

char *my_strcat(char *dst, const char *src) {
    char *d = dst + my_strlen(dst);
    while ((*d++ = *src++) != '\0') { }
    return dst;
}

int my_strcmp(const char *a, const char *b) {
    while (*a != '\0' && *a == *b) {
        ++a; ++b;
    }
    return (unsigned char)*a - (unsigned char)*b;
}
```

The `(unsigned char)` casts matter: `char` may be signed, and comparing bytes
above 127 would then order them before ASCII letters. The standard specifies
unsigned byte comparison.

```c
char *my_strchr(const char *s, int c) {
    char ch = (char)c;
    while (*s != '\0') {
        if (*s == ch) return (char *)s;
        ++s;
    }
    return ch == '\0' ? (char *)s : NULL;
}

char *my_strstr(const char *hay, const char *needle) {
    if (*needle == '\0') return (char *)hay;
    for (; *hay != '\0'; ++hay) {
        const char *h = hay, *n = needle;
        while (*h != '\0' && *n != '\0' && *h == *n) { ++h; ++n; }
        if (*n == '\0') return (char *)hay;
    }
    return NULL;
}
```

Naive `strstr` is O(n*m); that is fine for the course.

### 12.6 Splitting strings

#### `strtok`

```c
char line[] = "apple,banana,,cherry";
char *tok = strtok(line, ",");
while (tok != NULL) {
    printf("[%s]\n", tok);
    tok = strtok(NULL, ",");
}
```

- The first call gets the string; subsequent calls pass `NULL`.
- It writes `'\0'` over delimiters, destroying the original.
- Consecutive delimiters are skipped; empty fields are lost. For CSV with empty
  fields, write your own splitter.
- It keeps global state; nested/parallel tokenization breaks. POSIX provides
  `strtok_r`; MSVC provides `strtok_s`. The C standard has neither.

Manual splitter that preserves empty fields:

```c
size_t split(char *s, char delim, char **fields, size_t max_fields) {
    size_t count = 0;
    char *start = s;
    for (char *p = s; ; ++p) {
        if (*p == delim || *p == '\0') {
            if (count < max_fields) fields[count++] = start;
            if (*p == '\0') break;
            *p = '\0';
            start = p + 1;
        }
    }
    return count;
}
```

Guard `max_fields`; the function may lose fields when there are too many. A
dynamic version is chapter 13's exercise.

### 12.7 Trimming and case

```c
#include <ctype.h>

char *trim(char *s) {
    while (isspace((unsigned char)*s)) ++s;
    char *end = s + strlen(s);
    while (end > s && isspace((unsigned char)end[-1])) --end;
    *end = '\0';
    return s;
}

void to_upper_ascii(char *s) {
    for (; *s; ++s)
        if (*s >= 'a' && *s <= 'z')
            *s = (char)(*s - 'a' + 'A');
}
```

`isspace`/`toupper` require an `unsigned char` or EOF value; passing a negative
`char` is UB. The cast is not optional pedantry.

Case conversion is ASCII-only. Accented UTF-8 letters are multi-byte and are
not converted.

### 12.8 String to number

```c
#include <stdlib.h>
#include <errno.h>

long parse_long(const char *s, bool *ok) {
    char *end;
    errno = 0;
    long v = strtol(s, &end, 10);
    *ok = (errno == 0 && end != s && *end == '\0');
    return v;
}
```

- `atoi` cannot report errors; it returns 0 for invalid input.
- `strtol`/`strtoul`/`strtod` report where parsing stopped and set `errno` on
  overflow. Use them when validation matters.
- `sscanf("%d")` is convenient when the whole line is a number; check the
  return value.

### 12.9 Number to string

```c
char buf[32];
snprintf(buf, sizeof buf, "%d", x);      /* decimal */
snprintf(buf, sizeof buf, "%08x", x);    /* zero-padded hex */
```

### 12.10 Strings and dynamic memory

A string literal has static storage; an array has automatic or static storage;
a `malloc`ed buffer has dynamic storage. Ownership rules:

- `char s[] = "x";` — you own the array; it dies at scope exit.
- `char *s = "x";` — you own nothing; do not modify or free.
- `char *s = malloc(n);` — you own it; `free` exactly once.

`strdup` is POSIX, not standard C. Write your own:

```c
char *string_dup(const char *s) {
    size_t n = strlen(s) + 1;
    char *p = malloc(n);
    if (p != NULL)
        memcpy(p, s, n);
    return p;
}
```

Chapter 13 covers allocation and failure handling.

### 12.11 UTF-8 and Hungarian text

- `"árvíztűrő"` in UTF-8 is 13 bytes, 9 characters (á, í, ű, ő are two bytes
  each). `strlen` returns 13.
- Indexing bytes can cut a character in half. If you must handle characters,
  decode UTF-8 deliberately (lead byte + continuation bytes).
- `toupper`/`tolower`/`isalpha` from `<ctype.h>` operate on single bytes and
  only portably for ASCII.
- Sorting Hungarian strings with `strcmp` is byte order, not Hungarian
  collation.
- For exams, unless the task says otherwise, treat text as bytes and keep
  logic ASCII-safe. Store accented data but do not manipulate it character by
  character.

**Key ideas**

- A string is a `char` array ending in `'\0'`; length excludes the terminator.
- `sizeof` is not `strlen`.
- Never use unbounded copies; `snprintf` and explicit capacity.
- `strcmp` returns a sign, not a magnitude.
- `strtok` modifies the input and skips empty fields.
- `isspace`/`toupper` need `(unsigned char)`.
- UTF-8 means bytes ≠ characters.

**Traps**

- Writing to a string literal.
- Off-by-one when allocating: `strlen(s) + 1`.
- `strncpy` without manual termination.
- Using `strtok` on a read-only string literal.
- Assuming `strlen` is O(1).



## Task details

### t01 — Reverse a string

**File:** `work/t01.c`

Read one line (without its newline) and print it reversed. Modify the
buffer in place through pointers; do not allocate a second string.

### t02 — Palindrome

**File:** `work/t02.c`

Read one line. Print `yes` if it is a palindrome ignoring case and spaces,
otherwise `no`. An empty line is a palindrome.

### t03 — Words in a line

**File:** `work/t03.c`

Read one line. Print `<word count> <length of the longest word>`.
Words are maximal runs of non-space characters. For no words print `0 0`.

### t04 — Normalize spaces

**File:** `work/t04.c`

Read one line. Remove leading and trailing spaces and collapse every run of
spaces into one. Print the result between `[` and `]`.

### t05 — Split CSV

**File:** `work/t05.c`

Read one line and split it on commas, preserving empty fields. Print each
field on its own line between `<` and `>`. Do not use `strtok`.

### t06 — Parse ints

**File:** `work/t06.c`

Read lines until EOF. For each line print `ok <value>` if the whole line is
a valid `int` (optional sign, digits, nothing else, no overflow), or `bad`.

