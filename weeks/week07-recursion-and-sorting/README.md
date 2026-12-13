# Week 07 — Recursion and sorting

> Part 07 of the Prog 1 repo. Previous week: see `../week06-*` (if any).
> Next week: see the folder list.

**Goal:** Solve problems by reducing them, and implement the classic sorts plus qsort/bsearch.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--two-fibonaccis) | Two fibonaccis | `tests/t01` |
| [t02](#t02--towers-of-hanoi) | Towers of Hanoi | `tests/t02` |
| [t03](#t03--permutations) | Permutations | `tests/t03` |
| [t04](#t04--merge-sort) | Merge sort | `tests/t04` |
| [t05](#t05--lower-and-upper-bound) | Lower and upper bound | `tests/t05` |
| [t06](#t06--two-factorials) | Two factorials | `tests/t06` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week07-recursion-and-sorting
# or one task:
python tools/check.py weeks/week07-recursion-and-sorting --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 16. Recursion and backtracking

### 16.1 The idea

A recursive function solves a problem by calling itself on a smaller instance,
with one or more **base cases** that stop the recursion.

```c
long long factorial(int n) {
    if (n <= 1) return 1;              /* base case */
    return (long long)n * factorial(n - 1);   /* recursive case */
}
```

Every correct recursion has:

1. a base case reachable from every input;
2. a recursive call on a strictly "smaller" problem;
3. a way to combine the results.

Missing any of these gives infinite recursion or a wrong answer.

### 16.2 The call stack

Each call gets a **stack frame** holding parameters, locals, and the return
address. Recursion depth is limited by stack size (often 1–8 MB; each frame
may be tens of bytes to kilobytes).

```c
void infinite(void) {
    int local[1000];
    (void)local;
    infinite();          /* stack overflow: crash */
}
```

Deep recursion on a large input (e.g. a linked list of a million nodes) can
overflow. Convert to iteration when depth is proportional to input size and
the input can be large.

### 16.3 Classic recursions

#### Sum of digits

```c
int digit_sum(unsigned n) {
    if (n < 10) return (int)n;
    return (int)(n % 10) + digit_sum(n / 10);
}
```

#### Power

```c
double power(double base, int exp) {
    if (exp == 0) return 1.0;
    if (exp < 0) return 1.0 / power(base, -exp);   /* INT_MIN overflow! */
    double half = power(base, exp / 2);
    return (exp % 2 == 0) ? half * half : half * half * base;
}
```

Fast exponentiation is O(log exp). Guard `INT_MIN` before negating.

#### GCD

```c
int gcd(int a, int b) {
    return b == 0 ? a : gcd(b, a % b);
}
```

Works for non-negative inputs. For negatives, take absolute values first
(again, `INT_MIN`).

#### Reverse a string in place

```c
void reverse_rec(char *s, size_t lo, size_t hi) {   /* [lo, hi) */
    if (hi - lo < 2) return;
    char t = s[lo];
    s[lo] = s[hi - 1];
    s[hi - 1] = t;
    reverse_rec(s, lo + 1, hi - 1);
}
```

#### Fibonacci

```c
long long fib_naive(int n) {
    if (n < 2) return n;
    return fib_naive(n - 1) + fib_naive(n - 2);
}
```

Correct but O(2^n): `fib(40)` takes seconds, `fib(50)` takes years. The same
subproblem is recomputed exponentially often.

Iterative O(n):

```c
long long fib(int n) {
    long long a = 0, b = 1;
    for (int i = 0; i < n; ++i) {
        long long t = a + b;
        a = b;
        b = t;
    }
    return a;
}
```

Memoized recursion (top-down dynamic programming):

```c
long long fib_memo(int n, long long *memo) {
    if (n < 2) return n;
    if (memo[n] != -1) return memo[n];
    return memo[n] = fib_memo(n - 1, memo) + fib_memo(n - 2, memo);
}
```

Initialize `memo[0..n]` to -1. O(n) time, O(n) memory.

#### Towers of Hanoi

```c
void hanoi(int n, char from, char to, char via) {
    if (n == 0) return;
    hanoi(n - 1, from, via, to);
    printf("%d: %c -> %c\n", n, from, to);
    hanoi(n - 1, via, to, from);
}
```

`hanoi(64, ...)` performs 2^64 - 1 moves; the recursion is correct, the runtime
is astronomical. Use small `n`.

### 16.4 Recursion over arrays and trees

```c
int sum_array(const int *a, size_t n) {
    if (n == 0) return 0;
    return a[0] + sum_array(a + 1, n - 1);
}

int count_leaves(const Node *root) {
    if (root == NULL) return 0;
    if (root->left == NULL && root->right == NULL) return 1;
    return count_leaves(root->left) + count_leaves(root->right);
}
```

Trees are naturally recursive: a tree is a node plus two smaller trees
(chapter 19).

### 16.5 Permutations

```c
static void swap(int *a, int *b) { int t = *a; *a = *b; *b = t; }

void permute(int *a, int n, int k) {
    if (k == n) {
        for (int i = 0; i < n; ++i) printf("%d%c", a[i], i + 1 == n ? '\n' : ' ');
        return;
    }
    for (int i = k; i < n; ++i) {
        swap(&a[k], &a[i]);
        permute(a, n, k + 1);
        swap(&a[k], &a[i]);      /* backtrack */
    }
}
```

Call `permute(a, n, 0)`. Complexity O(n! · n) to print all permutations. The
swap-back is mandatory: the array must be restored before trying the next
choice.

### 16.6 Subsets and combinations

Include/exclude recursion:

```c
void subsets(const int *a, int n, int k, int *chosen, int cn) {
    if (k == n) {
        putchar('{');
        for (int i = 0; i < cn; ++i) printf("%s%d", i ? "," : "", chosen[i]);
        puts("}");
        return;
    }
    subsets(a, n, k + 1, chosen, cn);          /* exclude a[k] */
    chosen[cn] = a[k];
    subsets(a, n, k + 1, chosen, cn + 1);      /* include a[k] */
}
```

`chosen` must have room for `n` elements. There are 2^n subsets.

Combinations of `k` out of `n`:

```c
void choose(const int *a, int n, int k, int start, int *out, int depth) {
    if (depth == k) { /* print out[0..k) */ return; }
    for (int i = start; i <= n - (k - depth); ++i) {
        out[depth] = a[i];
        choose(a, n, k, i + 1, out, depth + 1);
    }
}
```

The loop bound `n - (k - depth)` is the pruning that avoids running out of
elements.

### 16.7 Backtracking

Backtracking is recursion over choices with undo. Template:

```c
bool solve(State *s) {
    if (is_complete(s)) return true;
    for (each possible choice c) {
        if (!is_valid(s, c)) continue;
        apply(s, c);
        if (solve(s)) return true;
        undo(s, c);
    }
    return false;
}
```

#### Maze

```c
bool maze_solve(char **maze, int rows, int cols, int r, int c,
                bool **visited, int **path, int *path_len) {
    if (r < 0 || r >= rows || c < 0 || c >= cols) return false;
    if (maze[r][c] == '#' || visited[r][c]) return false;

    visited[r][c] = true;
    path[*path_len][0] = r;
    path[*path_len][1] = c;
    ++*path_len;

    if (maze[r][c] == 'E') return true;

    const int dr[] = {-1, 1, 0, 0};
    const int dc[] = {0, 0, -1, 1};
    for (int d = 0; d < 4; ++d) {
        if (maze_solve(maze, rows, cols, r + dr[d], c + dc[d],
                       visited, path, path_len))
            return true;
    }

    --*path_len;         /* backtrack */
    return false;
}
```

Marking visited on entry and never unmarking is correct for **reachability**
and for finding *a* path in a maze without cycles. If you need all paths, you
must unmark on backtrack. Know which problem you are solving.

#### N-queens

```c
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

static bool safe(const int *col_of_row, int row, int col) {
    for (int r = 0; r < row; ++r) {
        int c = col_of_row[r];
        if (c == col || abs(c - col) == row - r)
            return false;
    }
    return true;
}

static void solve(int *col_of_row, int row, int n) {
    if (row == n) {
        for (int r = 0; r < n; ++r) {
            for (int c = 0; c < n; ++c)
                putchar(c == col_of_row[r] ? 'Q' : '.');
            putchar('\n');
        }
        putchar('\n');
        return;
    }
    for (int c = 0; c < n; ++c) {
        if (safe(col_of_row, row, c)) {
            col_of_row[row] = c;
            solve(col_of_row, row + 1, n);
        }
    }
}
```

Call with `col_of_row` uninitialized (every entry is written before use in
`safe` because only rows `< row` are read). Complexity is roughly O(n!) but
pruning makes it fast for n <= 12.

#### Sudoku

Same template: find the first empty cell, try 1..9, check row/column/box,
recurse, undo on failure. The check function is the work; the recursion is 15
lines.

### 16.8 Mutual recursion

```c
bool is_even(unsigned n);
bool is_odd(unsigned n) { return n == 0 ? false : is_even(n - 1); }
bool is_even(unsigned n) { return n == 0 ? true  : is_odd(n - 1); }
```

A forward declaration is required. Mutual recursion is elegant for grammars
(expression parsing, chapter 21/22) and state machines.

### 16.9 Recursion or iteration?

Use recursion when:

- the data is recursive (trees, nested expressions, filesystem-like
  structures);
- the problem is naturally divide-and-conquer (merge sort, binary search);
- backtracking is required (permutations, puzzles).

Use iteration when:

- the depth can be large (linked lists, long strings);
- the recursion is a simple loop (sum of an array);
- performance is critical and the call overhead matters.

C does **not** guarantee tail-call optimization. A tail-recursive function can
still overflow the stack.

### 16.10 Debugging recursion

- Print the arguments on entry and the result on exit, indented by depth.
- Check the base case first with the smallest inputs (0, 1, empty).
- Verify that every recursive call gets closer to the base case.
- For backtracking, print the choice and the undo; a missing undo shows up as
  wrong later branches.
- Draw the first three levels of the call tree by hand.

**Key ideas**

- Base case + smaller subproblem + combination = recursion.
- The call stack limits depth; each frame costs memory.
- Naive Fibonacci is exponential; memoization or iteration fixes it.
- Backtracking = choose, recurse, undo.
- Trees and divide-and-conquer are the natural homes of recursion.

**Traps**

- No base case, or a base case not reached (e.g. `n - 2` from odd `n`).
- Forgetting to undo in backtracking.
- Mutating shared state and not restoring it.
- Using recursion on a million-element list.
- Assuming the compiler optimizes tail calls.


---

---

## 17. Sorting and searching

### 17.1 Why so many sorts

Sorting is the canonical algorithm topic: simple enough to code in an exam,
rich enough to teach invariants, complexity, stability, and trade-offs. You
must be able to write selection, insertion, bubble, merge, and quick sort from
memory, and use `qsort`.

**Stability**: equal elements keep their relative order. Insertion, bubble, and
merge sort are stable; selection, shell, and quick sort (typical
implementations) are not.

**In-place**: O(1) extra memory (ignoring recursion stack). Merge sort needs
O(n) extra; quick sort is in-place but uses O(log n) stack.

### 17.2 Bubble sort

```c
void bubble_sort(int *a, size_t n) {
    for (size_t end = n; end > 1; --end) {
        bool swapped = false;
        for (size_t i = 1; i < end; ++i) {
            if (a[i - 1] > a[i]) {
                int t = a[i - 1];
                a[i - 1] = a[i];
                a[i] = t;
                swapped = true;
            }
        }
        if (!swapped) break;      /* already sorted */
    }
}
```

O(n^2) worst/average, O(n) best (already sorted, with the flag). Rarely useful
except as a teaching example.

### 17.3 Selection sort

```c
void selection_sort(int *a, size_t n) {
    for (size_t i = 0; i < n; ++i) {
        size_t min = i;
        for (size_t j = i + 1; j < n; ++j)
            if (a[j] < a[min]) min = j;
        if (min != i) {
            int t = a[i]; a[i] = a[min]; a[min] = t;
        }
    }
}
```

Always O(n^2) comparisons, O(n) swaps; not stable (a long-distance swap can
reorder equals). Simple and predictable.

### 17.4 Insertion sort

```c
void insertion_sort(int *a, size_t n) {
    for (size_t i = 1; i < n; ++i) {
        int key = a[i];
        size_t j = i;
        while (j > 0 && a[j - 1] > key) {
            a[j] = a[j - 1];
            --j;
        }
        a[j] = key;
    }
}
```

O(n^2) worst, O(n) best, stable, in-place, excellent for small or nearly
sorted arrays. This is the sort to use inside quicksort for small partitions.

### 17.5 Shell sort

```c
void shell_sort(int *a, size_t n) {
    for (size_t gap = n / 2; gap > 0; gap /= 2) {
        for (size_t i = gap; i < n; ++i) {
            int key = a[i];
            size_t j = i;
            while (j >= gap && a[j - gap] > key) {
                a[j] = a[j - gap];
                j -= gap;
            }
            a[j] = key;
        }
    }
}
```

Insertion sort with gaps; O(n^1.3) to O(n^2) depending on the gap sequence and
data. Not stable. Faster than O(n^2) on medium data, simple to code.

### 17.6 Merge sort

```c
static void merge(int *a, int *tmp, size_t lo, size_t mid, size_t hi) {
    size_t i = lo, j = mid, k = lo;
    while (i < mid && j < hi)
        tmp[k++] = (a[i] <= a[j]) ? a[i++] : a[j++];
    while (i < mid) tmp[k++] = a[i++];
    while (j < hi)  tmp[k++] = a[j++];
    for (k = lo; k < hi; ++k) a[k] = tmp[k];
}

static void msort(int *a, int *tmp, size_t lo, size_t hi) {
    if (hi - lo < 2) return;
    size_t mid = lo + (hi - lo) / 2;
    msort(a, tmp, lo, mid);
    msort(a, tmp, mid, hi);
    merge(a, tmp, lo, mid, hi);
}

bool merge_sort(int *a, size_t n) {
    if (n < 2) return true;
    int *tmp = malloc(n * sizeof *tmp);
    if (!tmp) return false;
    msort(a, tmp, 0, n);
    free(tmp);
    return true;
}
```

Always O(n log n), stable, needs O(n) extra. The `<=` in the merge preserves
order of equal elements. Recursion depth is O(log n).

### 17.7 Quicksort

Lomuto partition, last element as pivot:

```c
static void swap_int(int *a, int *b) { int t = *a; *a = *b; *b = t; }

static size_t partition(int *a, size_t lo, size_t hi) {  /* [lo, hi) */
    int pivot = a[hi - 1];
    size_t store = lo;
    for (size_t i = lo; i + 1 < hi; ++i) {
        if (a[i] < pivot)
            swap_int(&a[i], &a[store++]);
    }
    swap_int(&a[store], &a[hi - 1]);
    return store;
}

static void qs(int *a, size_t lo, size_t hi) {
    while (hi - lo > 1) {
        size_t p = partition(a, lo, hi);
        /* recurse into the smaller side, loop on the larger: O(log n) stack */
        if (p - lo < hi - (p + 1)) {
            qs(a, lo, p);
            lo = p + 1;
        } else {
            qs(a, p + 1, hi);
            hi = p;
        }
    }
}

void quick_sort(int *a, size_t n) {
    qs(a, 0, n);
}
```

- Average O(n log n), worst O(n^2) when the pivot is always the smallest or
  largest (already sorted data with a first/last pivot).
- Not stable.
- In-place, O(log n) stack with the smaller-side recursion trick.
- Improvement: median-of-three pivot, or random pivot:

```c
size_t r = lo + (size_t)rand() % (hi - lo);
swap_int(&a[r], &a[hi - 1]);
```

Seed once with `srand(time(NULL))` if you use `rand`.

- For tiny ranges (`hi - lo < 16`), switch to insertion sort.

#### Hoare partition

Hoare's scheme does fewer swaps and handles duplicates better, but the bounds
are easy to get wrong. Lomuto is simpler for exams; use it unless performance
matters.

### 17.8 Counting sort

For small non-negative integer keys:

```c
void counting_sort(const int *a, size_t n, int max_key, int *out) {
    int *count = calloc((size_t)max_key + 1, sizeof *count);
    if (!count) return;
    for (size_t i = 0; i < n; ++i) ++count[a[i]];
    for (int k = 0, i = 0; k <= max_key; ++k)
        while (count[k]-- > 0) out[i++] = k;
    free(count);
}
```

O(n + k), not comparison-based, stable if implemented with prefix sums.
Requires known, small key range.

### 17.9 Complexity summary

| Algorithm | Best | Average | Worst | Extra | Stable |
|---|---|---|---|---|---|
| Bubble | n | n^2 | n^2 | 1 | yes |
| Selection | n^2 | n^2 | n^2 | 1 | no |
| Insertion | n | n^2 | n^2 | 1 | yes |
| Shell | n log n | ~n^1.3 | n^2 | 1 | no |
| Merge | n log n | n log n | n log n | n | yes |
| Quick | n log n | n log n | n^2 | log n | no |
| Counting | n+k | n+k | n+k | k | yes* |

\*Stable when implemented with cumulative counts and output placement.

### 17.10 `qsort`

```c
#include <stdlib.h>

int cmp_int_asc(const void *pa, const void *pb) {
    int a = *(const int *)pa;
    int b = *(const int *)pb;
    return (a > b) - (a < b);       /* -1, 0, 1; no overflow */
}

int main(void) {
    int a[] = {5, 2, 9, 1};
    size_t n = sizeof a / sizeof a[0];
    qsort(a, n, sizeof a[0], cmp_int_asc);
    return 0;
}
```

The comparator must return:

- negative if `*pa < *pb`,
- zero if equal,
- positive if `*pa > *pb`.

Do **not** `return *pa - *pb` for `int`: it overflows for extreme values and
the result is not a valid ordering. Use comparisons.

Descending: negate the comparison, or swap the arguments:

```c
int cmp_int_desc(const void *pa, const void *pb) {
    return cmp_int_asc(pb, pa);
}
```

#### Sorting structs

```c
typedef struct {
    char name[32];
    int score;
    int id;
} Player;

/* score descending, then name ascending, then id ascending */
int cmp_player(const void *pa, const void *pb) {
    const Player *a = pa, *b = pb;
    if (a->score != b->score) return (a->score < b->score) - (a->score > b->score);
    int c = strcmp(a->name, b->name);
    if (c != 0) return c;
    return (a->id > b->id) - (a->id < b->id);
}
```

#### Sorting strings

```c
int cmp_str(const void *pa, const void *pb) {
    const char *const *a = pa;
    const char *const *b = pb;
    return strcmp(*a, *b);
}

char *words[] = {"pear", "apple", "fig"};
qsort(words, 3, sizeof words[0], cmp_str);
```

The comparator receives pointers to the array elements; for `char *[]`, the
element type is `char *`, so the argument is `char **`.

### 17.11 `bsearch`

```c
int *found = bsearch(&key, a, n, sizeof a[0], cmp_int_asc);
if (found != NULL) { /* *found == key */ }
```

Requires a sorted array and the same comparator as `qsort`. Returns a pointer
to an arbitrary matching element, or NULL.

### 17.12 Binary search boundaries

`lower_bound`: first index with `a[i] >= key`; `upper_bound`: first index with
`a[i] > key`. Count of `key` = `upper - lower`.

```c
size_t lower_bound(const int *a, size_t n, int key) {
    size_t lo = 0, hi = n;
    while (lo < hi) {
        size_t mid = lo + (hi - lo) / 2;
        if (a[mid] < key) lo = mid + 1;
        else              hi = mid;
    }
    return lo;          /* n if all elements < key */
}
```

These are the versions you need for duplicates.

### 17.13 Which sort to use

- Exam: write insertion or selection for small n; merge/quick when asked.
- Real code: `qsort` unless you need stability, then merge sort.
- Nearly sorted: insertion sort.
- Integers in a small range: counting sort.
- Do not implement your own sort for production C unless there is a measured
  reason.

**Key ideas**

- O(n log n) comparison sorts: merge (stable, extra memory) and quick
  (in-place, worst-case O(n^2)).
- O(n^2) sorts: selection, insertion, bubble; insertion is the useful one.
- `qsort` comparator contract: negative/zero/positive; no subtraction overflow.
- Binary search needs sorted data and a consistent interval invariant.
- Stability matters when sorting records by one field after another.

**Traps**

- Comparator returning `a - b` for large ints.
- `qsort` on an array of pointers vs an array of structs (different comparator
  argument types).
- Recursing on both sides of quicksort without shrinking the stack.
- Using binary search on unsorted data.
- Off-by-one in `lower_bound`.



## Task details

### t01 — Two fibonaccis

**File:** `work/t01.c`

Read `n` (`0..30`). Print:

```text
<fib(n) computed naively> <fib(n) computed iteratively> <number of calls made by the naive version>
```

The naive version is `f(n)=n` for `n<2`, else `f(n-1)+f(n-2)`. Count every call,
including the top one.

### t02 — Towers of Hanoi

**File:** `work/t02.c`

Read `n` (`1..10`). Print the moves of the optimal solution (disk numbers,
source peg, destination peg), then the total number of moves:

```text
<disk>: <from> -> <to>
...
moves: <total>
```

Start with all disks on `A`, target `C`, using `B`.

### t03 — Permutations

**File:** `work/t03.c`

Read a word of up to 8 distinct lowercase letters. Print every permutation
in lexicographic order, one per line. Generate them by recursion with
swap/backtrack; do not call a library permutation function.

### t04 — Merge sort

**File:** `work/t04.c`

Read `n`, then `n` integers. Sort them with your own merge sort (temporary
buffer, O(n log n)) and print the sorted values separated by spaces.

### t05 — Lower and upper bound

**File:** `work/t05.c`

Read a sorted array of `n` integers, then `q`, then `q` keys. For each key
print `<lower> <upper> <count>`, where lower is the first index with
`a[i] >= key`, upper is the first index with `a[i] > key`, and count is the
number of occurrences.

### t06 — Two factorials

**File:** `work/t06.c`

Read `n` (`0..12`). Print `<n! iterative> <n! recursive>`. Use
`long long` and recursion for the second value.

