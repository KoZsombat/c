# Week 03 — Functions and structs

> Part 03 of the Prog 1 repo. Previous week: see `../week02-*` (if any).
> Next week: see the folder list.

**Goal:** Break programs into testable functions and model records with structs.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--first-20-primes) | First 20 primes | `tests/t01` |
| [t02](#t02--gcd-and-lcm) | GCD and LCM | `tests/t02` |
| [t03](#t03--next-date) | Next date | `tests/t03` |
| [t04](#t04--student-report) | Student report | `tests/t04` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week03-functions-and-structs
# or one task:
python tools/check.py weeks/week03-functions-and-structs --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 7. Functions

### 7.1 Why

A function names a computation, gives it a contract (parameters and return
value), and lets you test it separately. It also removes duplication. The
course's rule: if you write the same 5 lines twice, make it a function.

### 7.2 Declaration, definition, call

```c
#include <stdio.h>

/* declaration / prototype: tells the compiler the signature */
int add(int a, int b);

int main(void) {
    printf("%d\n", add(2, 3));
    return 0;
}

/* definition: the body */
int add(int a, int b) {
    return a + b;
}
```

- The prototype is needed if the function is used before its definition.
- A definition is also a declaration.
- Parameter names in a prototype are optional (`int add(int, int);`).
- In C17, `int f()` means "unspecified parameters" (not "no parameters").
  Write `int f(void)` for no parameters.

Multiple files: declare in a header, define in one `.c`, include the header
everywhere (chapter 15).

### 7.3 Parameters are passed by value

C always passes **copies**:

```c
void try_to_change(int x) {
    x = 100;            /* changes the local copy only */
}

int main(void) {
    int a = 5;
    try_to_change(a);
    printf("%d\n", a);  /* 5 */
}
```

To change the caller's variable, pass its address:

```c
void set_to_100(int *p) {
    *p = 100;
}

int main(void) {
    int a = 5;
    set_to_100(&a);
    printf("%d\n", a);  /* 100 */
}
```

Arrays do not behave like other values: the array name decays to a pointer to
its first element, so a function receives the address (chapter 8). This is why
a function can modify an array's elements but cannot determine its length from
the parameter.

### 7.4 Return values

```c
int square(int x) { return x * x; }

void print_square(int x) {
    printf("%d\n", x * x);
    /* no return statement needed; return; is allowed early */
}
```

- A non-`void` function must return a value on every path. Falling off the end
  of a non-`void` function and using the result is UB. With `-Wall` GCC warns
  (`-Wreturn-type`).
- `return` exits the function immediately; early returns are good for handling
  errors and reducing nesting.

```c
int parse_positive(const char *s) {
    int x;
    if (sscanf(s, "%d", &x) != 1) return -1;
    if (x <= 0) return -1;
    return x;
}
```

### 7.5 `const` parameters

```c
size_t count_char(const char *s, char c);   /* s is not modified through this pointer */
void print_array(const int *a, size_t n);   /* elements are read-only */
```

`const` on a pointer parameter documents and enforces the contract. It also
lets you pass string literals without warnings.

`const int *p` = pointer to const int (cannot write `*p`).
`int * const p` = const pointer (cannot change `p`, can write `*p`).
`const int * const p` = both.

### 7.6 Scope, storage, shadowing

```c
int counter = 0;             /* file scope, external linkage */

static int helper(void);     /* file scope, internal linkage (chapter 15) */

void f(void) {
    int counter = 5;         /* shadows the global; avoid */
    for (int i = 0; i < 3; ++i) {
        /* i lives only in the loop */
    }
}
```

- A local variable's lifetime ends at the end of its block; its address must
  not escape.
- `static` local: initialized once, persists across calls, visible only in that
  function.

```c
int next_id(void) {
    static int id = 0;
    return ++id;
}
```

Use static locals sparingly; they make functions stateful and harder to test.

### 7.7 Recursion (preview)

```c
long long factorial(int n) {
    if (n <= 1) return 1;          /* base case */
    return n * factorial(n - 1);   /* recursive case */
}
```

Every recursion needs a base case that does not recurse, and progress toward it.
Chapter 16 covers recursion properly, including the stack and backtracking.

### 7.8 Designing functions

1. **One job.** `read_and_sort_and_print` is three functions.
2. **No hidden I/O.** A function that computes should return, not print.
   Printing belongs at the edge of the program. This makes it testable.
3. **Explicit inputs and outputs.** Pass data in; return a result or fill an
   out-parameter. Avoid globals.
4. **Document the contract** in a comment: preconditions, return value,
   ownership of allocated memory.

```c
/* Returns the number of bytes in s, excluding the terminating NUL.
   s must be a valid NUL-terminated string. */
size_t my_strlen(const char *s);
```

5. **Names are verbs**: `compute_average`, `read_line`, `free_list`.

### 7.9 Example: a small statistics module

```c
#include <stdio.h>
#include <stddef.h>

double average(const int *a, size_t n) {
    if (n == 0) return 0.0;          /* empty: define the contract */
    long long sum = 0;
    for (size_t i = 0; i < n; ++i)
        sum += a[i];
    return (double)sum / (double)n;
}

int maximum(const int *a, size_t n) {
    /* precondition: n > 0 */
    int max = a[0];
    for (size_t i = 1; i < n; ++i)
        if (a[i] > max)
            max = a[i];
    return max;
}

int main(void) {
    int data[] = {3, 1, 4, 1, 5, 9, 2, 6};
    size_t n = sizeof data / sizeof data[0];
    printf("avg = %.2f, max = %d\n", average(data, n), maximum(data, n));
    return 0;
}
```

**Key ideas**

- Parameters are passed by value; use pointers to modify the caller's data.
- Prototypes before use; `(void)` for no parameters.
- Return on every path.
- Arrays decay to pointers: pass the length separately.
- Functions should compute, not print, when possible.

**Traps**

- Returning a pointer to a local variable (dangling).
- Forgetting `return` in a non-void function.
- Changing a parameter and expecting the caller to see it.
- Using a function before declaring it (implicit declaration in old C, error
  in C99+).


---

### Part I checkpoint

You are ready for Part II when you can, from a blank file:

1. Write a program that reads `n`, then `n` integers, and prints sum, average,
   min, max, and the count of even numbers, with correct behavior for `n = 0`.
2. Write `bool is_prime(int n)` and a loop that prints the first 20 primes.
3. Read lines with `fgets` and print the longest one, handling arbitrarily many
   lines.
4. Explain the difference between `scanf("%d")` and `fgets` + `sscanf`, and when
   each is appropriate.
5. Given a buggy 30-line program, find the three bugs without compiling.
## Part II — Data and memory

---

## 9. Structs, enums, unions

### 9.1 Why structs

Real data has several fields that belong together: a station has a name, a
line mask, coordinates; a student has a Neptun code, grades, credits. A struct
groups them into one type.

```c
struct Point {
    double x;
    double y;
};

struct Point p;             /* declaration */
p.x = 1.0;
p.y = 2.5;
```

`struct Point` is the type name. The `struct` keyword is required in C unless
you `typedef`.

### 9.2 `typedef`

```c
typedef struct Point {
    double x, y;
} Point;

Point p = {1.0, 2.5};
```

Now `Point` is an alias for `struct Point`. Common style:

```c
typedef struct {
    char name[64];
    int age;
} Person;
```

This defines an anonymous struct and aliases it. You cannot refer to
`struct Person` afterwards, only `Person`. That is usually fine.

The course uses both `typedef struct X { ... } X;` and `struct X`. Pick one and
be consistent; headers usually use the typedef.

### 9.3 Initialization and assignment

```c
typedef struct {
    int year, month, day;
} Date;

Date a = {2025, 12, 13};
Date b = {.day = 1, .month = 9, .year = 2024};   /* designated initializers, C99 */
Date c = a;                                     /* copies all fields */
```

Struct assignment copies the whole object. It is not a reference. For a struct
containing a pointer, the pointer is copied, not the pointed-to data (shallow
copy); chapter 13 covers deep copies.

Uninitialized local structs contain garbage. Zero them:

```c
Date d = {0};
```

`memset(&d, 0, sizeof d)` also works for POD structs, but `= {0}` is clearer and
does not depend on all-bits-zero meaning zero (it does for integers and
pointers; not guaranteed for `double`).

### 9.4 Access and pointers

```c
Point p = {1.0, 2.0};
Point *q = &p;

printf("%.1f\n", p.x);      /* direct */
printf("%.1f\n", q->x);     /* through pointer: (*q).x */
q->y = 3.0;
```

`->` is shorthand for `(*p).field`. Precedence: `*p.x` is `*(p.x)` (wrong);
use `(*p).x` or `p->x`.

### 9.5 Passing structs

By value: the function gets a copy. Fine for small structs, expensive for
large ones, and modifications are lost.

```c
void print_point(Point p) { printf("(%.1f, %.1f)\n", p.x, p.y); }
```

By pointer: the function can modify, and no copy is made.

```c
void move(Point *p, double dx, double dy) {
    p->x += dx;
    p->y += dy;
}
```

By const pointer: read-only, no copy — the usual choice for large structs.

```c
double distance(const Point *a, const Point *b);
```

Returning a struct by value is fine; the compiler copies it. Do not return a
pointer to a local struct.

### 9.6 Arrays of structs

```c
typedef struct {
    char name[32];
    int score;
} Player;

Player team[3] = {
    {"Anna", 10},
    {"Bela", 7},
    {"Csilla", 12},
};

for (size_t i = 0; i < 3; ++i)
    printf("%s: %d\n", team[i].name, team[i].score);
```

This is the workhorse of exam tasks: an array of records, with a count. Dynamic
arrays of structs are chapter 13.

### 9.7 Nested structs

```c
typedef struct {
    int year, month, day;
} Date;

typedef struct {
    char name[64];
    Date birth;
    double height;
} Person;

Person p = {"Kiss Anna", {2005, 3, 14}, 1.68};
printf("%d\n", p.birth.year);
```

### 9.8 Comparing structs

There is no `==` for structs. Compare field by field:

```c
bool date_equal(Date a, Date b) {
    return a.year == b.year && a.month == b.month && a.day == b.day;
}
```

Do **not** use `memcmp` on structs: padding bytes are indeterminate, so two
logically equal structs can compare unequal.

### 9.9 Padding and `sizeof`

The compiler may insert padding between fields to satisfy alignment:

```c
struct A { char c; int i; };       /* often 8 bytes: 1 + 3 padding + 4 */
struct B { int i; char c; };       /* often 8 bytes too */
struct C { char c; int i; char d; }; /* often 12 */
```

`sizeof` includes padding. Order fields from largest to smallest to reduce it,
but do not depend on exact layout for file formats. Serialize field by field
(chapter 14).

### 9.10 Enums

```c
typedef enum {
    DIR_NORTH,
    DIR_EAST,
    DIR_SOUTH,
    DIR_WEST
} Direction;

Direction d = DIR_NORTH;
```

- Enum constants are integers, starting at 0 unless assigned.
- They are excellent for `switch` and for readable flags.
- `enum` size is implementation-defined (usually `int`).
- `scanf("%d", &d)` with an enum is technically type-punning; read into an
  `int` and validate, or use a string parser.

```c
typedef enum { RED = 1, GREEN = 2, BLUE = 4 } Color;   /* bit flags */
```

Bit flags are covered in chapter 10.

### 9.11 Unions

A union holds one of several members in the same storage:

```c
typedef enum { VAL_INT, VAL_DOUBLE, VAL_STR } ValueKind;

typedef struct {
    ValueKind kind;
    union {
        int i;
        double d;
        char s[32];
    } as;
} Value;
```

Only the member corresponding to `kind` is valid. This is a **tagged union**,
the C way to model a variant. Reading a different member than the one last
written is implementation-defined (type punning); avoid it except for
low-level tricks.

Why use it: memory saving (one storage for alternatives), and a uniform record
type. Why avoid it: easy to read the wrong member; prefer separate structs
unless the exercise demands a union.

### 9.12 Bitfields

```c
struct Packed {
    unsigned ready : 1;
    unsigned mode  : 3;
    unsigned       : 4;   /* unnamed padding */
};
```

Bitfields pack small integers into bits. Layout, ordering, and even the
underlying type are implementation-defined; do not use them for file formats
or network protocols. They are useful for memory-constrained flags in a single
program. Chapter 10 shows the portable alternative: explicit masks.

### 9.13 Worked example: a date type

```c
#include <stdbool.h>
#include <stdio.h>

typedef struct {
    int year, month, day;
} Date;

bool is_leap(int y) {
    return (y % 4 == 0 && y % 100 != 0) || y % 400 == 0;
}

int days_in_month(int y, int m) {
    static const int days[] = {31,28,31,30,31,30,31,31,30,31,30,31};
    if (m == 2 && is_leap(y)) return 29;
    return days[m - 1];
}

bool date_valid(Date d) {
    if (d.year < 1 || d.month < 1 || d.month > 12) return false;
    return d.day >= 1 && d.day <= days_in_month(d.year, d.month);
}

int date_compare(Date a, Date b) {
    if (a.year != b.year)   return a.year < b.year ? -1 : 1;
    if (a.month != b.month) return a.month < b.month ? -1 : 1;
    if (a.day != b.day)     return a.day < b.day ? -1 : 1;
    return 0;
}

Date date_next(Date d) {
    if (++d.day > days_in_month(d.year, d.month)) {
        d.day = 1;
        if (++d.month > 12) {
            d.month = 1;
            ++d.year;
        }
    }
    return d;
}

int main(void) {
    Date d = {2024, 2, 28};
    d = date_next(d);
    printf("%04d-%02d-%02d\n", d.year, d.month, d.day);  /* 2024-02-29 */
    return 0;
}
```

**Key ideas**

- A struct groups related fields; assignment copies.
- `p->field` for pointers, `p.field` for values.
- Pass structs by `const` pointer unless they are tiny or must be copied.
- Enums make integer codes readable and `switch` safe.
- Unions are tagged variants; bitfields are non-portable packing.
- `sizeof` includes padding; never `memcmp` structs.

**Traps**

- Forgetting `struct` when not using a typedef.
- Returning a pointer to a local struct.
- Assuming field order equals memory order for serialization.
- Comparing structs with `==`.
- Enum values from untrusted input not validated.


---


## Task details

### t01 — First 20 primes

**File:** `work/t01.c`

No input. Print the first 20 prime numbers, space-separated, then a newline.
Write a `bool is_prime(int n)` function; `main` must not contain the primality logic.

### t02 — GCD and LCM

**File:** `work/t02.c`

Read pairs of non-negative integers until EOF. For each pair print
`<gcd> <lcm>` on one line. `lcm(0, x) == 0`.

### t03 — Next date

**File:** `work/t03.c`

Read one date `year month day`. Print:

```text
valid YYYY-MM-DD next YYYY-MM-DD
```

if the date is valid (including leap years), otherwise `invalid`.
Use `struct Date` and functions; `main` only reads and prints.

### t04 — Student report

**File:** `work/t04.c`

Read `n`, then `n` lines `name score` (name is one token). Print:

```text
avg: <two decimals>
best: <name>
pass: <count>
```

`best` is the first student with the highest score; `pass` counts scores >= 50.
Use a `Student` struct and functions.

