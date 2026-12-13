# Week 02 — Arrays and classic algorithms

> Part 02 of the Prog 1 repo. Previous week: see `../week01-*` (if any).
> Next week: see the folder list.

**Goal:** Store many values and compute what exams ask for: sum, min/max, search, reverse, merge, matrices.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--array-statistics) | Array statistics | `tests/t01` |
| [t02](#t02--reverse-in-place) | Reverse in place | `tests/t02` |
| [t03](#t03--second-largest) | Second largest | `tests/t03` |
| [t04](#t04--digit-frequencies) | Digit frequencies | `tests/t04` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week02-arrays
# or one task:
python tools/check.py weeks/week02-arrays --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 8. Arrays and classic algorithms

### 8.1 Declaration and initialization

```c
int a[5];                       /* 5 ints, uninitialized */
int b[5] = {1, 2, 3, 4, 5};     /* all five */
int c[5] = {1, 2};              /* {1, 2, 0, 0, 0} */
int d[] = {1, 2, 3};            /* size inferred: 3 */
int e[100] = {0};               /* all zero — useful idiom */
```

- Indices run `0 .. n-1`. There is **no bounds checking**. `a[n]` is UB; it may
  read garbage, corrupt another variable, or crash.
- `sizeof a` is the total size in bytes; `sizeof a[0]` is one element.
  `sizeof a / sizeof a[0]` is the element count — only where the array type is
  visible (not after it decays to a pointer).
- The size must be a compile-time constant in C90; C99 allows variable-length
  arrays (VLAs):

```c
int n = read_n();
int v[n];          /* VLA: size chosen at runtime */
```

VLAs are optional in C11/C17, live on the stack (a huge `n` crashes), and
cannot be initialized. The course allows them, but for anything that can grow,
use dynamic memory (chapter 13). A fixed `MAX + count` array is often simpler
and safer for exams.

### 8.2 Memory layout

`int a[5]` is five consecutive `int` objects:

```
index:   0     1     2     3     4
       +-----+-----+-----+-----+-----+
       | int | int | int | int | int |
       +-----+-----+-----+-----+-----+
addr:   a   a+4   a+8  a+12  a+16     (if sizeof(int)==4)
```

The name `a` in an expression (except `sizeof` and `&`) becomes a pointer to
`a[0]`. `a[i]` is defined as `*(a + i)`. This is why `0[a]` is legal (and
awful).

### 8.3 Passing arrays to functions

```c
void print_array(const int *a, size_t n) {
    for (size_t i = 0; i < n; ++i)
        printf("%d ", a[i]);
    putchar('\n');
}

void fill(int *a, size_t n, int value) {
    for (size_t i = 0; i < n; ++i)
        a[i] = value;
}

int main(void) {
    int v[5] = {1, 2, 3, 4, 5};
    print_array(v, 5);
    fill(v, 5, 0);
    return 0;
}
```

`int a[]` and `int *a` as parameters are identical; the size is lost. Always
pass the length. `const` prevents accidental writes.

A function **cannot return an array**. Return a pointer to dynamically
allocated memory (chapter 13), or fill an array passed by the caller, or wrap
the array in a struct (which can be returned by value).

### 8.4 Two-dimensional arrays

```c
int m[3][4];                    /* 3 rows, 4 columns */
int g[2][3] = {
    {1, 2, 3},
    {4, 5, 6},
};
```

Memory is **row-major**: the whole first row, then the second, etc. `m[r][c]`
is at offset `(r * cols + c) * sizeof(int)`.

Passing a 2D array requires the column count:

```c
void print_matrix(int rows, int cols, int m[rows][cols]);  /* VLA parameter, C99 */
void print_fixed(int m[][4], int rows);                    /* column count must be known */
```

The first dimension is irrelevant (it decays), the rest are part of the type.
With dynamic allocation there are two common layouts (chapter 13):

1. **Array of row pointers**: `int **m`, each row separately allocated. Rows
   can have different lengths; indexing is `m[r][c]`.
2. **Flat array**: `int *m` with `m[r * cols + c]`. One allocation, better
   locality, less pointer chasing.

For a fixed maximum, `int m[MAXR][MAXC]` plus actual dimensions is easiest.

#### Matrix operations

```c
void transpose(int n, int m[n][n]) {
    for (int r = 0; r < n; ++r)
        for (int c = r + 1; c < n; ++c) {
            int t = m[r][c];
            m[r][c] = m[c][r];
            m[c][r] = t;
        }
}

void matmul(int n, const int a[n][n], const int b[n][n], int out[n][n]) {
    for (int r = 0; r < n; ++r)
        for (int c = 0; c < n; ++c) {
            long long sum = 0;
            for (int k = 0; k < n; ++k)
                sum += (long long)a[r][k] * b[k][c];
            out[r][c] = (int)sum;
        }
}
```

Note the loop order: `r`, `c`, `k` accesses `b` with a stride, but is correct.
The number of multiplications is `n^3`.

### 8.5 Classic array algorithms

These are the "nevezetes algoritmusok" the course expects you to write from
memory.

#### Sum, count, average

```c
long long sum(const int *a, size_t n) {
    long long s = 0;
    for (size_t i = 0; i < n; ++i) s += a[i];
    return s;
}

size_t count_if_positive(const int *a, size_t n) {
    size_t c = 0;
    for (size_t i = 0; i < n; ++i)
        if (a[i] > 0) ++c;
    return c;
}

double average(const int *a, size_t n) {
    return n == 0 ? 0.0 : (double)sum(a, n) / (double)n;
}
```

Use `long long` for sums that may exceed `int`.

#### Minimum and maximum

```c
bool min_max(const int *a, size_t n, int *out_min, int *out_max) {
    if (n == 0) return false;
    int lo = a[0], hi = a[0];
    for (size_t i = 1; i < n; ++i) {
        if (a[i] < lo) lo = a[i];
        if (a[i] > hi) hi = a[i];
    }
    *out_min = lo;
    *out_max = hi;
    return true;
}
```

Returning `bool` signals "empty input has no answer". This is better than
returning 0 and hoping the caller checks.

#### Linear search

```c
int find_first(const int *a, size_t n, int key) {
    for (size_t i = 0; i < n; ++i)
        if (a[i] == key) return (int)i;
    return -1;
}
```

O(n). Works on unsorted data. To find all occurrences, do not stop; collect
indices or print them.

#### Binary search (sorted array)

```c
int binary_search(const int *a, size_t n, int key) {
    size_t lo = 0, hi = n;              /* search in [lo, hi) */
    while (lo < hi) {
        size_t mid = lo + (hi - lo) / 2;
        if (a[mid] < key)      lo = mid + 1;
        else if (a[mid] > key) hi = mid;
        else                   return (int)mid;
    }
    return -1;                          /* not found */
}
```

- Requires sorted input.
- O(log n).
- `mid = (lo + hi) / 2` can overflow `size_t` for enormous arrays; the form
  above is safe.
- Beware of the classic infinite loop when `hi = mid` is written as `hi = mid - 1`
  or the update is asymmetric. Keep the half-open interval invariant.
- On duplicates, this returns *some* matching index, not necessarily the first.
  For the first occurrence, continue searching left when equal.

#### Reverse

```c
void reverse(int *a, size_t n) {
    for (size_t i = 0, j = n - 1; i < j; ++i, --j) {
        int t = a[i];
        a[i] = a[j];
        a[j] = t;
    }
}
```

For `n == 0`, `j = n - 1` underflows if `n` is `size_t`. Guard `if (n < 2) return;`
or use signed indices.

#### Rotate left by k

```c
void reverse_range(int *a, size_t lo, size_t hi) {  /* [lo, hi) */
    while (lo + 1 < hi) {
        int t = a[lo];
        a[lo] = a[hi - 1];
        a[hi - 1] = t;
        ++lo; --hi;
    }
}

void rotate_left(int *a, size_t n, size_t k) {
    if (n == 0) return;
    k %= n;
    reverse_range(a, 0, k);
    reverse_range(a, k, n);
    reverse_range(a, 0, n);
}
```

The triple-reverse trick is worth memorizing; it is O(n) time, O(1) extra
space.

#### Merge two sorted arrays

```c
void merge_sorted(const int *a, size_t na,
                  const int *b, size_t nb,
                  int *out) {
    size_t i = 0, j = 0, k = 0;
    while (i < na && j < nb) {
        if (a[i] <= b[j]) out[k++] = a[i++];   /* <= keeps stability */
        else              out[k++] = b[j++];
    }
    while (i < na) out[k++] = a[i++];
    while (j < nb) out[k++] = b[j++];
}
```

`out` must have room for `na + nb`. This is the core of merge sort
(chapter 17).

#### Remove duplicates from a sorted array

```c
size_t unique_sorted(int *a, size_t n) {
    if (n == 0) return 0;
    size_t w = 1;
    for (size_t r = 1; r < n; ++r)
        if (a[r] != a[w - 1])
            a[w++] = a[r];
    return w;
}
```

The write index `w` never passes the read index `r`.

#### Histogram

```c
void histogram(const int *values, size_t n, int *bins, size_t nbins, int max_value) {
    for (size_t i = 0; i < nbins; ++i) bins[i] = 0;
    for (size_t i = 0; i < n; ++i) {
        int b = values[i] * (int)nbins / (max_value + 1);
        if (b >= 0 && (size_t)b < nbins) ++bins[b];
    }
}
```

Guard against negative values and values at the top boundary. Integer binning
has off-by-one edges; test them.

#### Swap halves, partition, etc.

All array manipulations reduce to index arithmetic. Write the loop bounds on
paper first: `[0, n)`, `[lo, hi)`, `[lo, hi]`. Pick one convention and stick to
it; mixing closed and open intervals is the source of most off-by-one bugs.

### 8.6 Invariants

An **invariant** is a statement that is true before and after every iteration.
For binary search: "the key, if present, is in `[lo, hi)`". For the merge:
"`out[0..k)` is sorted and contains the smallest `k` elements of both inputs".
If you can state the invariant, the loop writes itself, and you can check the
updates preserve it.

### 8.7 Strings are arrays

A C string is a `char` array ending in `'\0'`:

```c
char s[] = "abc";      /* { 'a', 'b', 'c', '\0' }, size 4 */
char t[10] = "abc";    /* rest zero-filled */
```

All array indexing rules apply. Chapter 12 is dedicated to strings.

### 8.8 Worked example: remove an element

```c
size_t remove_at(int *a, size_t n, size_t index) {
    if (index >= n) return n;
    for (size_t i = index; i + 1 < n; ++i)
        a[i] = a[i + 1];
    return n - 1;
}
```

Shifting is O(n). Removing many elements one by one is O(n^2); a single
compaction pass (like `unique_sorted`) is O(n).

**Key ideas**

- Indices are `0..n-1`; no bounds checks; `sizeof` idiom only for real arrays.
- Array parameters decay to pointers; pass the length.
- 2D arrays are row-major; the column count is part of the parameter type.
- Binary search needs sorted data and a correct half-open invariant.
- Most array code is index arithmetic plus an invariant.

**Traps**

- `a[n]` instead of `a[n-1]`.
- `for (size_t i = n - 1; i >= 0; --i)` — infinite loop, `i` wraps to huge.
- `sizeof(a)` inside a function where `a` is a pointer.
- Initializing `min` to 0 when all values are positive.
- Using `<=` in the merge and losing stability (or using `<` and reordering
  equal elements).


---


## Task details

### t01 — Array statistics

**File:** `work/t01.c`

Read `n`, then `n` integers (at most 1000). Print on one line:
`sum average min max evens`.

- `average` has exactly two decimals.
- `evens` is the count of even values.
- For `n == 0`, print `0 0.00 0 0 0`.

### t02 — Reverse in place

**File:** `work/t02.c`

Read `n`, then `n` integers. Reverse the array **in place** and print
the elements separated by one space, then a newline.

### t03 — Second largest

**File:** `work/t03.c`

Read `n`, then `n` integers. Print the second largest **distinct** value,
or `none` if it does not exist.

### t04 — Digit frequencies

**File:** `work/t04.c`

Read `n`, then `n` digits in `0..9`. Print ten lines:

```text
<digit>: <count>
```

