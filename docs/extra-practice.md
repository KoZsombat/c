# Extra practice (optional, not wired into the checker)

> The tested path is the weekly `README.md` tasks. This file is the larger
> drill bank: more problems per topic, but **no automated tests**. Use it when
> you want more reps after a week's tasks pass, or when a topic needs extra
> work. Attempt each problem before looking anything up; there are no
> solutions here by design.

# Prog 1 — Exercise Book

Rules:

- Every task is a complete program unless it says "write a function".
- Read from standard input and write to standard output unless stated otherwise.
- Match the output format exactly: spacing, newlines, number of decimals.
- No solutions are provided. "Done" means: compiles warning-free, passes the
  sample, and passes the edge cases you invented (empty, one, maximum,
  invalid).
- Do not use library functions the task forbids. If nothing is forbidden, use
  the standard library.
- Timebox: E1–E6: 20–40 min; E7–E12: 45–75 min; E13–E14: 60–90 min.
- If stuck for more than the timebox, write the input/output examples by hand,
  then the data, then the loop. Do not search for a solution.

---

## E1 — Types, expressions, control flow

**E1.1 Greeting.** Read one line (may contain spaces) and print
`Hello, <line>!`.

```text
in:  Anna Kiss
out: Hello, Anna Kiss!
```

**E1.2 Sum 1..n.** Read `n`. Print the sum `1 + 2 + ... + n` computed by a loop
(no formula). If `n <= 0`, print `0`.

```text
in: 10
out: 55
```

**E1.3 FizzBuzz.** Read `n`. For `i = 1..n`, print `Fizz` for multiples of 3,
`Buzz` for 5, `FizzBuzz` for 15, otherwise the number. One per line.

**E1.4 Classify.** Read `n`, then `n` integers. Print counts of negative, zero,
and positive values in the form `neg=<a> zero=<b> pos=<c>`.

**E1.5 Average.** Read `n`, then `n` integers. Print their average with exactly
two decimals. For `n = 0`, print `0.00`.

```text
in: 3
    2 4 9
out: 5.00
```

**E1.6 Celsius table.** Print a table from `-20` to `40` Celsius in steps of
5, converted to Fahrenheit, one per line: `%4d C = %6.1f F`.

**E1.7 GCD.** Read two positive integers and print their greatest common
divisor using Euclid's algorithm with `while` (no recursion yet).

**E1.8 Prime check.** Read one integer `n`. Print `prime` if it is prime,
`composite` if `n > 1` and not prime, and `neither` otherwise.

**E1.9 Diamond.** Read an odd `n` (1..99) and draw a diamond of `*` with `n`
rows at its widest, centered, using loops. No trailing spaces.

```text
in: 5
out:
  *
 ***
*****
 ***
  *
```

**E1.10 Calculator menu.** Repeatedly read one line: `+ a b`, `- a b`, `* a b`,
`/ a b`, or `q`. Print the result (`/` with two decimals; division by zero
prints `error`). Unknown operators print `error`. `q` exits.

**E1.11 Digits.** Read a non-negative integer. Print the number of digits, the
sum of digits, and the number reversed, separated by spaces.

```text
in: 1204
out: 4 7 4021
```

**E1.12 Vowels.** Read one line and print the count of vowels (a, e, i, o, u,
case-insensitive).

**E1.13 Bug hunt.** For each snippet, write down what it prints and why it is
wrong, then compile and check.

```c
int n = 7, m = 2;
printf("%f\n", n / m);
```

```c
int i = 0;
while (i < 5);
    printf("%d\n", i++);
```

```c
int x;
if (x == 0) puts("zero");
```

```c
for (int i = 1; i <= 3; ++i)
    printf("%d ", i);
printf("%d\n", i);
```

**E1.14 Interactive guessing (stretch).** The program picks a secret number in
1..100 using `rand()` seeded with a fixed seed (`srand(42)`), then reads guesses
until correct, printing `higher`, `lower`, or `correct` and the attempt count.
Do not print the secret before the end.

---

## E2 — Arrays and classic algorithms

Unless stated otherwise, read `n` (at most 1000), then `n` integers.

**E2.1 Stats.** Print sum, average (2 decimals), min, max, and count of even
numbers. For `n = 0`, print `0 0.00 0 0 0`.

**E2.2 Reverse.** Print the elements in reverse order, space-separated, then a
newline. Modify the array in place before printing (do not just print
backwards).

**E2.3 Second largest.** Print the second largest **distinct** value, or
`none` if it does not exist.

**E2.4 Frequencies.** Read n values in `0..9`. Print ten lines `d: count`.

**E2.5 Histogram.** Same input as E2.4; print a horizontal bar of `*` after
each count, e.g. `3: ***`.

**E2.6 Search.** Read `n`, the array, and a key. Print the number of
occurrences and all indices in increasing order (space-separated), or
`not found`.

**E2.7 Binary search.** Read a sorted array of `n` integers and a key. Print
the index of one occurrence (0-based) or `-1`. Do not use `bsearch`.

**E2.8 Sorted check.** Read `n` integers. Print `ascending`, `descending`,
`both` (all equal), or `unsorted`.

**E2.9 Merge.** Read two sorted arrays (sizes and elements). Print the merged
sorted array, space-separated, using a linear merge (no sorting call).

**E2.10 Matrix transpose.** Read `rows cols` then the matrix. Print the
transpose, one row per line, values separated by one space.

**E2.11 Matrix multiply.** Read `n` then two `n x n` matrices. Print their
product. Values fit in `int`.

**E2.12 Compact duplicates.** Read a sorted array. Remove duplicates in place
and print the remaining elements and the new length.

**E2.13 Rotate left.** Read `n`, the array, and `k`. Rotate left by `k`
(`k` may exceed `n`) using three reversals. Print the result.

**E2.14 Range sums.** Read `n`, the array, and `q`. Then `q` queries `l r`
(0-based, inclusive). For each, print the sum of `a[l..r]`. Use prefix sums;
each query must be O(1).

**E2.15 Bug hunt.** Explain and fix:

```c
int n = 0;
scanf("%d", &n);
int a[n];
for (int i = 0; i <= n; ++i) a[i] = i;
```

```c
int a[5] = {1,2,3,4,5};
for (size_t i = 4; i >= 0; --i) printf("%d\n", a[i]);
```

```c
void f(int a[]) { printf("%zu\n", sizeof a); }
int main(void) { int a[10]; f(a); }
```

---

## E3 — Functions and structs

**E3.1 Prime functions.** Write `bool is_prime(int n)` and
`int next_prime(int n)`. In `main`, print the first 20 primes separated by
spaces. `main` must contain no primality logic.

**E3.2 GCD/LCM.** Write `int gcd(int a, int b)` and `long long lcm(int a,
int b)`. Read pairs until EOF and print `gcd lcm` per line.

**E3.3 Stats module.** Write functions `sum`, `min`, `max`, `average`,
`count_if` over an `int` array + length. `main` reads data and prints a
one-line report. No global variables.

**E3.4 Swap.** Write `void swap(int *a, int *b)` and a `main` that reads two
ints, swaps them through pointers, and prints them.

**E3.5 Date type.** Define `typedef struct { int year, month, day; } Date;`
and write `bool date_valid(Date)`, `Date date_next(Date)`, `int
date_compare(Date, Date)`, `void date_print(Date)` printing `YYYY-MM-DD`.
Read dates until invalid, print each valid date and its successor.

**E3.6 Time type.** Define a `Time` struct (`hour, minute, second`) and
`Time time_add(Time t, int seconds)` that normalizes overflow into the next
day (wrapping at 24:00). Read `h m s add` and print the result `HH:MM:SS`.

**E3.7 Students.** Define `Student { char name[32]; int score; }`. Read `n`
students. Print the average score (2 decimals), the name of the best (first on
ties), and the number with score >= 50.

**E3.8 Rational.** Define `Rational { int num, den; }` with `rational_make`
(reduce by gcd, keep denominator positive), `rational_add`,
`rational_mul`, `rational_print` as `num/den`. Read two rationals and print
their sum and product.

**E3.9 Points.** Define `Point { double x, y; }`, `double distance(Point,
Point)`, and read `n` points. Print the distance of the farthest pair (2
decimals) and the indices of that pair (first found).

**E3.10 Enum days.** Define `enum Day { MON, ..., SUN }` and functions
`const char *day_name(enum Day)`, `enum Day day_next(enum Day)`. Read an
integer 0..6 (invalid → error) and print the name and the next day.

**E3.11 Bug hunt.** Explain:

```c
typedef struct { int x, y; } P;
void move(P p) { p.x++; }
int main(void) { P p = {0,0}; move(p); printf("%d\n", p.x); }
```

```c
typedef struct { int x; } P;
P *make(void) { P p = {1}; return &p; }
```

```c
struct A { char c; int i; };
struct A a, b;
a.c = 1; a.i = 2; b.c = 1; b.i = 2;
printf("%d\n", a == b);
```

---

## E4 — Number representation and bits

Use `uint32_t` unless stated otherwise.

**E4.1 Binary print.** Read an unsigned integer and a width (`1..32`), print
the value in binary with exactly `width` bits (zero-padded), MSB first.

**E4.2 Popcount.** Read integers until EOF; print each value and the number of
1 bits, one per line.

**E4.3 Bit edit.** Read `x n op`. `op` is `set`, `clear`, `toggle`, or `test`
for bit `n` (0-based, 0..31). Print the resulting value (or `0`/`1` for test).

**E4.4 Power of two.** Read unsigned values until EOF; print `yes` or `no`
for each. `0` is not a power of two.

**E4.5 Reverse bits.** Read a 32-bit unsigned value; reverse the order of all
32 bits and print the result in hex (`0x%08X`).

**E4.6 Rotate.** Read `x k` and print `rotate_left(x, k)` and
`rotate_right(x, k)` for `k` in `0..31`, in hex. A rotation by 32 is the
identity; handle `k % 32`.

**E4.7 Lowest bit.** For each input value, print `lowest` (value of the lowest
set bit, or 0) and the value with that bit cleared.

**E4.8 Base conversion.** Read an unsigned value and a base `2..16`. Print the
value in that base using uppercase digits. No `printf` base specifiers except
for base 10.

**E4.9 Permissions.** Represent permissions as bits: 1 read, 2 write, 4
execute, 8 admin. Read a starting mask and commands `+r -w +x -a` until `q`.
Print the final mask in decimal and as `rwxa` with `-` for missing bits.

**E4.10 Two's complement.** For `int8_t`, compute and print the bit patterns
of `0, 1, -1, 127, -128` in binary. Then explain why `-(-128)` is a problem.

**E4.11 Bug hunt.** Explain:

```c
unsigned x = 1;
printf("%d\n", x << 31);
printf("%d\n", 1 << 32);
printf("%u\n", ~0 >> 1);
```

---

## E5 — Command line and basic files

**E5.1 Echo args.** Print each argument (including `argv[0]`) on its own line,
prefixed by its index: `0: ./app`.

**E5.2 Sum args.** Sum all command-line arguments as integers. Invalid
arguments print `bad: <arg>` to stderr and make the exit status 1; valid ones
are still summed and printed.

**E5.3 Copy.** `./copy <src> <dst>` copies a text file byte by byte. Missing
arguments print a usage line to stderr and exit 2. Open failures print
`copy: <path>: <reason>` and exit 1.

**E5.4 wc.** `./wc [file]` prints `lines words bytes` (like `wc`). With no
file, read stdin. A word is a maximal run of non-whitespace bytes.

**E5.5 grep-lite.** `./grep <substring> [file]` prints each line containing the
substring, prefixed by `line_number:`. Exit 0 if at least one match, 1 if none.

**E5.6 Usage and exit codes.** Extend E5.5: `--help` prints usage to stdout and
exits 0; wrong arguments print usage to stderr and exit 2; missing file prints
an error and exits 1. Verify all three.

---

## E6 — Pointers and strings

**E6.1 String library.** Implement, without `<string.h>`:
`my_strlen`, `my_strcpy`, `my_strcat`, `my_strcmp`, `my_strchr`, `my_strstr`.
Write a `main` that tests each against the library on at least ten inputs
(including empty strings) and prints `ok`/`FAIL` per case.

**E6.2 Pointer stats.** Write `void stats(const int *a, size_t n, int *min,
int *max, double *avg)` (empty input returns false via a `bool` return).

**E6.3 Partition.** Read an array and rearrange it in place so that all
negative values come before all non-negative values, preserving relative order
within each group (stable). Print the result. O(n) time, O(1) extra space is
not required for the stable version; do the simplest correct thing.

**E6.4 Reverse string.** Read one line, reverse it in place through pointers,
print it. No second array.

**E6.5 Palindrome.** Read one line; check whether it is a palindrome ignoring
case and spaces. Print `yes`/`no`.

**E6.6 Word count.** Read one line; print the number of words (runs of
non-space characters) and the longest word (first on ties).

**E6.7 Normalize spaces.** Read one line; trim leading/trailing spaces and
collapse every run of spaces into one. Print the result between `[` and `]`.

**E6.8 Split CSV.** Read one line; split on `,` preserving empty fields. Print
each field on its own line between `<>`. Use your own splitter, not `strtok`.

```text
in:  a,,b,
out: <a>
     <>
     <b>
     <>
```

**E6.9 Parse int.** Read lines until EOF. For each, print `ok <value>` if the
whole line is a valid `int` (optional sign, digits, no spaces), or `bad`.
Handle overflow. Use `strtol`.

**E6.10 Replace.** Read three lines: text, pattern, replacement. Replace every
non-overlapping occurrence of pattern in text, in place if possible, else into
a new buffer. Print the result. If pattern is empty, print the text unchanged.

**E6.11 Sort words.** Read one line of words separated by spaces (at most 100
words, each at most 31 chars). Print the words sorted lexicographically, one
per line. Use your own copy into a 2D array; `qsort` may be used.

**E6.12 Pointer traversal.** Write `size_t count_between(const int *begin,
const int *end, int lo, int hi)` counting elements in `[lo, hi]`. `main` passes
`a` and `a + n`. No indexing inside the function.

**E6.13 Bug hunt.** Explain and fix:

```c
char *s = "hello";
s[0] = 'H';
```

```c
char dst[5];
strncpy(dst, "hello", 5);
printf("%s\n", dst);
```

```c
char *p = malloc(10);
free(p);
p[0] = 'x';
```

```c
char s[10];
strcpy(s, "0123456789");
```

---

## E7 — Recursion and sorting

**E7.1 Two factorials.** Compute `n!` iteratively and recursively; print both.
For `n > 20`, print `overflow` (use `unsigned long long` and detect overflow).

**E7.2 Two Fibonaccis.** Compute `fib(n)` naively and iteratively; print both
and the number of calls made by the naive version (use a global counter only
for this experiment). `n` in `0..35`.

**E7.3 Digit recursion.** Recursively print the decimal digits of a
non-negative integer, separated by spaces, in order. No loops.

**E7.4 Fast power.** Implement `long long ipow(int base, int exp)` in O(log
exp) by squaring. Handle `exp = 0` and negative base.

**E7.5 Hanoi.** Read `n` (1..10). Print the moves `disk from -> to` and the
total number of moves.

**E7.6 Permutations.** Read a string (no spaces, at most 8 chars). Print all
permutations in lexicographic order, one per line, no duplicates (the input may
contain repeated characters).

**E7.7 Subsets.** Read `n` and `n` distinct integers. Print all subsets as
`{a,b}` in the order produced by include/exclude recursion starting from
exclude, one per line.

**E7.8 Maze.** Read `rows cols`, then a grid of `.` (free), `#` (wall), `S`,
`E`. Find a path from `S` to `E` with backtracking; print the grid with `*` on
the path, or `no path`. Movement is 4-directional.

**E7.9 N-queens.** Read `n` (1..10). Print the number of solutions and the
first solution as an `n x n` board (`Q`/`.`), or `none`.

**E7.10 Recursive binary search.** Implement `int bsearch_rec(const int *a,
int lo, int hi, int key)` over `[lo, hi)` and test it on sorted arrays.

**E7.11 Merge sort.** Implement merge sort with a temporary buffer. Read n and
the array; print the sorted array. Also print the number of merges performed.

**E7.12 Quicksort.** Implement quicksort with Lomuto partition and the
last element as pivot. Add median-of-three pivot selection. Print the result
and the maximum recursion depth (pass a depth parameter).

**E7.13 qsort records.** Define `Player { char name[32]; int score; int id; }`.
Read n records. Sort by score descending, then name ascending, then id
ascending, using `qsort`. Print them as `name score id`.

**E7.14 Bounds.** Implement `lower_bound` and `upper_bound` on a sorted array.
Read n, the array, and q keys; for each print `lower upper count`.

**E7.15 Stability.** Create 8 records with the same score but different ids.
Sort by score with insertion sort and with selection sort. Print the id order
after each. Explain the difference in one line.

**E7.16 Bug hunt.** Explain:

```c
int cmp(const void *a, const void *b) {
    return *(const int *)a - *(const int *)b;
}
```

```c
void permute(int *a, int n, int k) {
    if (k == n) return;
    for (int i = k; i < n; ++i) {
        swap(&a[k], &a[i]);
        permute(a, n, k + 1);
    }
}
```

---

## E8 — Dynamic memory

**E8.1 Int vector.** Implement `IntVec` with `init`, `push`, `get`, `set`,
`pop`, `free`. Write a test `main` that pushes 1,000,000 values, checks the
length, prints every 100,000th value, and frees. Run debugmalloc/ASan.

**E8.2 Read until EOF.** Read integers until EOF into a dynamic array; print
them in reverse, then free. No fixed maximum.

**E8.3 String vector.** Read lines until EOF into a `StringVec` (each line
`strdup`ed or copied). Sort the lines lexicographically, print, and free every
string and the array.

**E8.4 Dynamic matrix.** Read `rows cols`, allocate a matrix as an array of row
pointers, fill it with `r * cols + c`, print it, free all rows and the array.
Then do the same with a flat array and compare the indexing code.

**E8.5 Jagged triangle.** Allocate `n` rows where row `i` has `i + 1` ints.
Fill row `i` with the first `i + 1` multiples of `i + 1`; print; free.

**E8.6 Read all lines.** Implement `char *read_line(FILE *)` that grows its
buffer with `realloc`. Read a file of unknown line lengths and print the
longest line and its length. No fixed limit.

**E8.7 Deep copy.** Define `Record { char *name; int *values; size_t n; }` and
`Record *record_clone(const Record *)`. Create a record, clone it, modify the
clone, print both, free both. Prove (with debugmalloc) there is no sharing.

**E8.8 Filter in place.** Read n into a vector, remove all even values in
place, shrink capacity to the length with `realloc`, print, free.

**E8.9 Dynamic multiplication.** Read `m n p`, allocate `A[m][n]` and
`B[n][p]` as dynamic 2D arrays, read them, compute `C[m][p]`, print C, free
everything. Check every allocation.

**E8.10 Error paths.** Write a function that allocates three blocks; make the
third allocation fail (simulate with a small limit or a parameter). Ensure the
first two are freed. Run under debugmalloc.

**E8.11 Bug hunt.** Explain:

```c
int *p = malloc(10 * sizeof(int));
p = realloc(p, 20 * sizeof(int));
if (!p) { /* handle */ }
```

```c
char *s = malloc(strlen(src));
strcpy(s, src);
```

```c
int *a = malloc(n * sizeof(int));
free(a);
a[0] = 1;
```

---

## E9 — Files and modules

**E9.1 Numbered copy.** Copy a text file to another, prefixing each line with
`%4d: `. Preserve the original line content (minus the newline) and write one
newline per line. Handle missing files with `perror`.

**E9.2 CSV filter.** Read `students.csv` with `id,name,score`, keep records
with `score >= 50`, and write them to `passed.csv` in the same format.

**E9.3 Log append.** Append one line `<timestamp> <message>` to `log.txt` for
each command-line argument. Use `time()` and `strftime`. Running the program
twice must keep both sets of lines.

**E9.4 Binary records.** Define `Record { int id; char name[24]; double
score; }`. Write `records.bin` with 100 records. Then read record 42 by
`fseek`/`fread`, update its score, write it back in place, and print all
records with id 42. Verify the file size is exactly `100 * sizeof(Record)`.

**E9.5 Rewrite safely.** Read a text file of `id name` lines, delete all lines
with `id` equal to a command-line argument, write the result via
`data.tmp` + rename. If the input is missing, create nothing and exit 1.

**E9.6 Config parser.** Read `key=value` lines (ignore blanks and `#`
comments) into a small struct with defaults. Print the effective settings.
Unknown keys are reported to stderr but do not abort.

**E9.7 Modules.** Split E9.2 into `student.h`, `student.c` (model + CSV
parse/print), `io.c` (file handling), and `main.c`. Build with:

```sh
gcc -std=c17 -Wall -Wextra -Wpedantic -g student.c io.c main.c -o app
```

**E9.8 Makefile.** Write a Makefile for E9.7 with `all`, `clean`, and object
files. Verify that touching one `.c` recompiles only what is needed.

**E9.9 Merge inventories.** Read two files `a.txt` and `b.txt` of
`name quantity` lines, merge quantities by name (sum), and write `merged.txt`
sorted by name. Missing files are errors; malformed lines are reported with
their line number and skipped.

**E9.10 Robust CSV.** Extend E9.2 to handle quoted names containing commas and
`""` escapes. Reject lines with the wrong field count and report the line
number. Write the accepted records back in canonical quoted form.

---

## E10 — Linked lists

**E10.1 Build and print.** Read integers until EOF, push each at the front,
print the list, print its length, and free it. Then do the same with push at
the back and compare the output order.

**E10.2 Search.** Add `bool list_contains(const Node *, int)` and
`size_t list_count(const Node *, int)`. Test on an empty list, one node, and
duplicates.

**E10.3 Delete.** Implement `bool list_remove_first(Node **, int)` and
`size_t list_remove_all(Node **, int)`. Test deleting the head, the tail, a
missing value, and all values.

**E10.4 Sorted insert.** Read n integers and insert each into a sorted list.
Print the list. Then read a value and insert it in sorted position.

**E10.5 Merge.** Build two sorted lists from input. Merge them into one sorted
list by relinking nodes (no new nodes). Print and free.

**E10.6 Reverse.** Reverse the list iteratively and print it. Then reverse it
again recursively and print it. Free.

**E10.7 Duplicates.** Remove duplicates from an **unsorted** list, keeping the
first occurrence. Preserve order. O(n^2) is acceptable.

**E10.8 Deque.** Implement a doubly linked list with `push_front`,
`push_back`, `pop_front`, `pop_back`, `print_forward`, `print_backward`, and
`free`. Test all operations on an empty list and a one-element list.

**E10.9 Stack and queue.** Implement a stack and a queue using the singly
linked list. Read commands `push x`, `pop`, `enqueue x`, `dequeue`, `print`
and print the results/errors. Free everything at exit.

**E10.10 List of records.** Read `id name score` lines from a file into a
linked list of structs, sort the list by score descending (relink, do not swap
values), print it, and free every node.

**E10.11 Bug hunt.** Explain:

```c
while (p != NULL) {
    free(p);
    p = p->next;
}
```

```c
void push(Node *head, int v) {
    Node *n = malloc(sizeof *n);
    n->value = v;
    n->next = head;
    head = n;
}
```

```c
Node *n = malloc(sizeof *n);
n->next = n;
```

---

## E11 — Binary trees

**E11.1 Build and traverse.** Read n integers, insert them into a BST (ignore
duplicates), and print in-order, pre-order, and post-order on three lines.

**E11.2 Stats.** For the tree from E11.1, print the number of nodes, the
height, and the number of leaves.

**E11.3 Min/max.** Print the minimum and maximum keys and their depth (root =
0).

**E11.4 Search path.** Read a key; print `found at depth d` and the path from
the root (`8 3 6`), or `not found` and the last visited node.

**E11.5 Delete.** Insert n keys, delete each of the three cases (leaf, one
child, two children) explicitly, and print the in-order traversal after each
deletion. Free the tree.

**E11.6 Validate.** Read n keys and a parent array describing a binary tree
(`parent[i]` is the parent index or -1), then print `bst` or `not bst`.
Do not build a BST; validate the given tree with range checks.

**E11.7 Balance.** Read a sorted array of n distinct integers, build a
balanced BST from it, print its height and in-order traversal. Then build a
BST by inserting the same array in order and print its height. Explain the
difference.

**E11.8 Tree sort.** Read n integers; insert into a BST; print the in-order
traversal. Compare the output with `qsort` on the same data (must be equal).

**E11.9 Expression tree.** Read a postfix expression with single-digit
operands and `+ - * /`. Build an expression tree, print the fully parenthesized
infix form, evaluate it, and free the tree. Division by zero prints `error`
and exits 1.

**E11.10 Level order.** Print the tree level by level, each level on its own
line, values separated by spaces. Use a queue.

**E11.11 Bug hunt.** Explain:

```c
if (root->left->key < root->key) ok = true;
```

```c
void free_tree(Node *root) {
    free(root);
    free_tree(root->left);
    free_tree(root->right);
}
```

```c
Node *insert(Node *root, int key) {
    if (!root) { root = malloc(sizeof *root); root->key = key; }
    else if (key < root->key) insert(root->left, key);
    return root;
}
```

---

## E12 — State machines

**E12.1 Overlapping `ly`.** Read one line; count `ly` occurrences including
overlaps (`lly` contains one, `lyly` contains two). Use an FSM with two states.

**E12.2 Word count FSM.** Read one line; count words with a state machine
(in-word / out-of-word). No `strtok`, no `strlen`-based splitting. Print the
count and the longest word length.

**E12.3 Parse int.** Implement E6.9 with an explicit FSM (`START`, `SIGN`,
`DIGITS`, `ERROR`) instead of `strtol`. Print `ok <value>` or `bad`.

**E12.4 Time parser.** Read `HH:MM:SS` lines. An FSM validates exactly two
digits per field and ranges (`00..23`, `00..59`, `00..59`). Print `ok` or
`bad` per line. Reject `1:02:03`, `24:00:00`, and trailing characters.

**E12.5 Comment filter.** Read C source from stdin and write it to stdout with
`//` and `/* */` comments removed. Respect string literals and escapes. Report
an unterminated block comment on stderr and exit 1.

**E12.6 CSV parser.** Implement the quoted CSV parser from the tutorial (or
your own) and test it on the cases:

```text
a,b,c
"a,b",c
"""quoted""",x
,empty,
```

Print the field count and each field between `<>`. Reject malformed lines.

**E12.7 Command tokenizer.** Read command lines where arguments may be quoted
with `"..."` and `\"` escapes. Print the command and each argument on its own
line. Handle empty quoted arguments (`""`).

**E12.8 Numbers vs words.** Read a line and classify each maximal token as
`num` (digits only), `word` (letters only), or `mixed`, separated by spaces.
Print the counts of each class.

**E12.9 State table.** For the language of binary strings with an even number
of `0`s and an odd number of `1`s, draw the state table (4 states), then
implement it and test all strings of length <= 4.

**E12.10 Bug hunt.** Explain:

```c
if (*p == '"') { in_quotes = !in_quotes; }
```

```c
/* inside a comment */ if (*p == '/' && p[1] == '*') state = BLOCK;
```

```c
while ((c = getchar()) != EOF) {
    if (c == '\n') state = NORMAL;
}
```

---

## E13 — Generic code, hash tables

**E13.1 Generic swap/find.** Implement `swap_bytes`, `generic_find`, and
`generic_sort` (bubble is fine). Test on `int`, `double`, and `Point` arrays
with the appropriate comparators.

**E13.2 Comparators.** Write comparators for: `int` ascending, `double`
descending, `const char *` ascending, and `Player` (score desc, name asc).
Use `qsort` on each and print the result.

**E13.3 Map/filter/fold.** Implement the three higher-order functions over
`int` arrays. Test: square all, keep primes, sum. `main` composes them.

**E13.4 Dispatch calculator.** Implement a calculator using a table of
`{name, function pointer}` entries for `add`, `sub`, `mul`, `div`. Read
`op a b` lines and dispatch; unknown ops print `unknown`.

**E13.5 Word frequency.** Read a text file, count words (ASCII letters,
lowercased), and print the top 10 with counts, ties alphabetical. Use a hash
table you wrote. Free all keys and entries.

**E13.6 Hash operations.** Extend the hash map with `remove`, `size`, and
`clear`. Insert 10,000 random string keys, remove half, verify lookups, then
free. Run under debugmalloc.

**E13.7 Phonebook.** Implement `add name number`, `find name`, `del name`,
`list` (sorted by name), `save file`, `load file`. Use a hash table for lookup
and a dynamic array for sorted listing. Free everything on `quit`.

**E13.8 Open addressing.** Implement a string-keyed map with linear probing,
tombstones, and resize at load factor 0.5. Test insert/find/delete/insert
cycles and verify that deleted keys are gone and new keys work.

**E13.9 Bug hunt.** Explain:

```c
int cmp(const void *a, const void *b) {
    return strcmp(*(char **)a, *(char **)b);
}
qsort(words, n, sizeof(char *), cmp);   /* words is char words[100][32] */
```

```c
int h = hash(key);          /* may be negative */
size_t idx = h % cap;
```

---

## E14 — Mixed exam-style tasks

**E14.1 Student registry.** Read `students.csv` (`id,name,score`) with up to
10,000 rows. Validate: id > 0, name non-empty, score in 0..100. Store valid
rows in a dynamic array. Commands: `list` (sorted by name), `top n` (by score,
ties by name), `avg`, `save out.csv`, `quit`. Report invalid rows with line
numbers to stderr. Free everything on exit.

**E14.2 Text statistics.** Read a file. Print: number of lines, words,
characters, the longest word, and the 10 most frequent words (ASCII letters,
case-insensitive) with counts. Use a hash table and `qsort`. Run under
debugmalloc.

**E14.3 Metro transfers.** Read two files, each a list of station names (one
per line) for a line. Print the common stations in the order they appear on
the first line, and the number of transfers. Use linked lists and a hash set;
free both lists.

**E14.4 Maze shortest path.** Read a grid as in E7.8. Print the length of the
shortest path from `S` to `E` (number of steps) and the grid with the path
marked, or `no path`. Use BFS, not DFS.

**E14.5 Library.** Read `books.csv` (`isbn,title,author,copies`) and
`loans.csv` (`isbn,member,days`). Commands: `list`, `find <substring>`,
`loan <isbn> <member>`, `return <isbn> <member>`, `overdue` (days > 30),
`save`. Use structs, dynamic arrays, files, and sorting. Validate everything.

**E14.6 Undo stack.** Implement a small integer editor: commands `set i v`,
`add v`, `undo`, `print`. Keep an undo stack of operations (linked list or
dynamic array). `undo` reverts the last operation; undoing an undo is not
required. Free the stack.

**E14.7 Mock exam (90 minutes, no notes).**
1. (30 min) Read `n`, then `n` `name;score` lines. Print the top 5 by score,
   ties by name ascending, formatted `%d. %s (%d)`.
2. (30 min) Implement a singly linked list with sorted insert, delete all
   occurrences, and reverse; free it. Write a `main` that demonstrates each.
3. (30 min) Implement a state machine that validates `YYYY-MM-DD` dates
   (including month lengths and leap years) and prints `ok`/`bad` per line.

---

## Code-reading drills

For each snippet: what is printed, or what is the bug? Compile to check, but
write your prediction first.

```c
int a[5] = {1,2,3};
printf("%zu %d\n", sizeof a / sizeof a[0], a[3]);
```

```c
char s[] = "abc";
printf("%zu %zu\n", sizeof s, strlen(s));
```

```c
int i = 1;
printf("%d %d\n", i++, ++i);
```

```c
unsigned u = 3;
int i = -1;
printf("%d\n", i < u);
```

```c
char c = 200;
printf("%d\n", c);
```

```c
int *p = NULL;
printf("%d\n", p == 0);
```

```c
int a = 1, b = 2;
int *p = &a;
*p = 5;
p = &b;
*p = 7;
printf("%d %d\n", a, b);
```

```c
char buf[8];
strcpy(buf, "1234567");
printf("%s\n", buf);
```

```c
int x = 5;
if (x = 0) puts("yes"); else puts("no");
```

```c
for (int i = 0; i < 3; ++i)
    for (int j = 0; j < 3; ++j)
        if (j == 1) break;
printf("%d %d\n", i, j);
```

```c
int f(int n) { return n < 2 ? n : f(n-1) + f(n-2); }
printf("%d\n", f(6));
```

```c
int x = 0;
printf("%d\n", x++ + ++x);
```

Several of these involve undefined or implementation-defined behavior; identify
them and explain why.
