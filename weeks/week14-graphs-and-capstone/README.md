# Week 14 — Graphs, BFS, design and testing

> Part 14 of the Prog 1 repo. Previous week: see `../week13-*` (if any).
> Next week: see the folder list.

**Goal:** Graphs and BFS for the flagship; specification, testing and complexity for the exam and the project.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--student-registry) | Student registry | `tests/t01` |
| [t02](#t02--top-words) | Top words | `tests/t02` |
| [t03](#t03--metro-common-stops) | Metro common stops | `tests/t03` |
| [t04](#t04--maze-distance) | Maze distance | `tests/t04` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week14-graphs-and-capstone
# or one task:
python tools/check.py weeks/week14-graphs-and-capstone --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 23. Graphs and BFS/DFS

### 23.1 Graphs

A graph is a set of vertices and edges. Directed or undirected, weighted or
unweighted. Examples: metro network (stations and lines), social network, maze
grid, dependency graph.

Representations:

**Adjacency matrix**: `bool m[n][n]`; `m[u][v] = true` if edge. O(1) edge
lookup, O(n^2) memory. Good for dense graphs.

**Adjacency list**: for each vertex, a list of neighbors. O(n + e) memory,
O(degree) to iterate neighbors. Good for sparse graphs.

```c
typedef struct Edge {
    int to;
    struct Edge *next;
} Edge;

typedef struct {
    Edge **adj;
    int n;
} Graph;

Graph *graph_create(int n) {
    Graph *g = malloc(sizeof *g);
    if (!g) return NULL;
    g->adj = calloc((size_t)n, sizeof *g->adj);
    if (!g->adj) { free(g); return NULL; }
    g->n = n;
    return g;
}

bool graph_add_edge(Graph *g, int u, int v) {
    Edge *e = malloc(sizeof *e);
    if (!e) return false;
    e->to = v;
    e->next = g->adj[u];
    g->adj[u] = e;
    return true;
}

void graph_free(Graph *g) {
    if (!g) return;
    for (int i = 0; i < g->n; ++i) {
        Edge *e = g->adj[i];
        while (e) { Edge *n = e->next; free(e); e = n; }
    }
    free(g->adj);
    free(g);
}
```

For an undirected graph, add both `(u,v)` and `(v,u)`.

### 23.2 BFS

Breadth-first search explores by distance layers. It finds shortest paths in
**unweighted** graphs.

```c
#include <stdio.h>

void bfs(const Graph *g, int start) {
    bool *visited = calloc((size_t)g->n, sizeof *visited);
    int *dist = malloc((size_t)g->n * sizeof *dist);
    int *queue = malloc((size_t)g->n * sizeof *queue);
    if (!visited || !dist || !queue) { /* handle */ }

    for (int i = 0; i < g->n; ++i) dist[i] = -1;

    int head = 0, tail = 0;
    visited[start] = true;
    dist[start] = 0;
    queue[tail++] = start;

    while (head < tail) {
        int u = queue[head++];
        for (const Edge *e = g->adj[u]; e != NULL; e = e->next) {
            if (!visited[e->to]) {
                visited[e->to] = true;
                dist[e->to] = dist[u] + 1;
                queue[tail++] = e->to;
            }
        }
    }

    for (int i = 0; i < g->n; ++i)
        printf("%d: %d\n", i, dist[i]);

    free(visited); free(dist); free(queue);
}
```

The queue is a simple array: each vertex is enqueued at most once, so capacity
`n` is enough. This is faster and simpler than a linked queue.

To reconstruct a path, store a `parent[]` array when you discover a vertex, then
walk backward from the target and reverse.

```c
int *parent = malloc(n * sizeof *parent);
for (int i = 0; i < n; ++i) parent[i] = -1;
/* when discovering v from u: parent[v] = u; */
```

### 23.3 DFS

Recursive:

```c
static void dfs_rec(const Graph *g, int u, bool *visited) {
    visited[u] = true;
    printf("%d ", u);
    for (const Edge *e = g->adj[u]; e != NULL; e = e->next)
        if (!visited[e->to])
            dfs_rec(g, e->to, visited);
}

void dfs(const Graph *g, int start) {
    bool *visited = calloc((size_t)g->n, sizeof *visited);
    if (!visited) return;
    dfs_rec(g, start, visited);
    free(visited);
}
```

DFS is O(n + e). It finds paths, components, cycles, and topological orders, but
not shortest paths.

Iterative DFS with an explicit stack is possible; push neighbors and pop. Mark
visited when pushing (or when popping with a check) to avoid duplicates.

### 23.4 Connected components

```c
int components(const Graph *g) {
    bool *visited = calloc((size_t)g->n, sizeof *visited);
    if (!visited) return -1;
    int count = 0;
    for (int i = 0; i < g->n; ++i) {
        if (!visited[i]) {
            ++count;
            dfs_rec(g, i, visited);
        }
    }
    free(visited);
    return count;
}
```

For directed graphs this gives weakly connected components unless you follow
edge directions only; strongly connected components need Tarjan/Kosaraju
(advanced, not required).

### 23.5 Cycle detection

Undirected: during DFS, if you reach a visited vertex that is not the parent,
there is a cycle.

```c
static bool has_cycle_undirected(const Graph *g, int u, int parent, bool *visited) {
    visited[u] = true;
    for (const Edge *e = g->adj[u]; e; e = e->next) {
        if (!visited[e->to]) {
            if (has_cycle_undirected(g, e->to, u, visited)) return true;
        } else if (e->to != parent) {
            return true;
        }
    }
    return false;
}
```

Directed: track three colors (white/gray/black); an edge to a gray vertex is a
back edge → cycle.

### 23.6 Grid BFS (maze)

A grid is a graph where each cell has up to four neighbors.

```c
int shortest_path(char **grid, int rows, int cols,
                  int sr, int sc, int tr, int tc) {
    if (grid[sr][sc] == '#' || grid[tr][tc] == '#') return -1;

    int *dist = malloc((size_t)rows * cols * sizeof *dist);
    if (!dist) return -1;
    for (int i = 0; i < rows * cols; ++i) dist[i] = -1;

    int *queue = malloc((size_t)rows * cols * sizeof *queue);
    if (!queue) { free(dist); return -1; }
    int head = 0, tail = 0;

    dist[sr * cols + sc] = 0;
    queue[tail++] = sr * cols + sc;

    const int dr[] = {-1, 1, 0, 0};
    const int dc[] = {0, 0, -1, 1};

    while (head < tail) {
        int cur = queue[head++];
        int r = cur / cols, c = cur % cols;
        if (r == tr && c == tc) break;
        for (int d = 0; d < 4; ++d) {
            int nr = r + dr[d], nc = c + dc[d];
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) continue;
            if (grid[nr][nc] == '#') continue;
            int next = nr * cols + nc;
            if (dist[next] != -1) continue;
            dist[next] = dist[cur] + 1;
            queue[tail++] = next;
        }
    }

    int answer = dist[tr * cols + tc];
    free(dist);
    free(queue);
    return answer;
}
```

This is the course's maze lab, minus the game loop. BFS gives the shortest
number of steps. DFS can find *a* path but not necessarily the shortest.

### 23.7 Topological sort (DAG)

Kahn's algorithm: repeatedly remove a vertex with in-degree 0. If not all
vertices are removed, the graph has a cycle.

```c
bool topo_sort(const Graph *g, int *order) {
    int *indeg = calloc((size_t)g->n, sizeof *indeg);
    int *queue = malloc((size_t)g->n * sizeof *queue);
    if (!indeg || !queue) { free(indeg); free(queue); return false; }

    for (int u = 0; u < g->n; ++u)
        for (const Edge *e = g->adj[u]; e; e = e->next)
            ++indeg[e->to];

    int head = 0, tail = 0, k = 0;
    for (int i = 0; i < g->n; ++i)
        if (indeg[i] == 0) queue[tail++] = i;

    while (head < tail) {
        int u = queue[head++];
        order[k++] = u;
        for (const Edge *e = g->adj[u]; e; e = e->next) {
            if (--indeg[e->to] == 0)
                queue[tail++] = e->to;
        }
    }

    bool ok = (k == g->n);
    free(indeg);
    free(queue);
    return ok;
}
```

If `k < n`, the graph contains a directed cycle and no topological order
exists. The queue holds each vertex at most once, so capacity `n` suffices.

### 23.8 Weighted graphs

BFS works only for equal edge costs. For weighted shortest paths:

- **Dijkstra** with a priority queue (binary heap): O((n + e) log n) for
  non-negative weights.
- **Bellman–Ford**: O(n·e), handles negative weights, detects negative cycles.
- **Floyd–Warshall**: O(n^3), all pairs.

Dijkstra's core is BFS with a priority queue instead of a FIFO queue. The course
covers the idea; implementing a heap is a good extension for the flagship.

### 23.9 The metro network

A metro network is a graph with two useful models:

1. **Station graph**: vertices are stations; edges connect consecutive stations
   on a line. Riding one stop costs 1. Transfers cost 0 edges but time/penalty.
2. **State graph**: vertices are `(station, line)`, edges are rides (same line)
   and transfers (same station, different line). This models "which line am I
   on" and lets you minimize transfers as well as stops.

The flagship uses the state graph. BFS gives minimum stops; a second pass or a
0-1 BFS gives minimum transfers among shortest routes. See
`projects/FLAGSHIP-MINIMETRO.md`.

**Key ideas**

- Adjacency list for sparse graphs; matrix for dense.
- BFS = shortest paths in unweighted graphs; queue + visited + distance.
- DFS = exploration, components, cycles; recursion or explicit stack.
- Grids are graphs; BFS gives shortest paths.
- Store parents to reconstruct paths.
- Topological sort only for DAGs.

**Traps**

- Forgetting the visited array → infinite loop.
- Marking visited when popping instead of when pushing → duplicates and
  exponential behavior in dense graphs.
- Using BFS on weighted graphs.
- Reusing `dist` across searches without reinitializing.
- Queue capacity smaller than n (each vertex enqueued once, so n is enough).

## Part IV — Engineering

---

---

## 24. Specification and program design

### 24.1 The specification is the contract

A specification says **what** the program does, not how. It must be testable:
for every input, the expected output is defined.

A minimal spec contains:

1. **Purpose** — one paragraph.
2. **Input** — source (stdin, files, argv), format, size limits, encoding.
3. **Output** — destination, exact format, ordering, precision.
4. **Commands / interaction** — every command, its arguments, its output,
   its errors.
5. **Error behavior** — what happens on missing files, malformed lines,
   unknown commands, allocation failure.
6. **Examples** — at least one complete input/output pair.
7. **Constraints** — memory, time, platform, no external libraries.

If you cannot write the examples, you do not understand the task yet.

### 24.2 From spec to data structures

Ask, in this order:

1. What are the entities? (station, line, booking, student)
2. What identifies each entity? (name, id)
3. What are the relationships? (a line has many stations; a student has many
   grades)
4. What operations are required? (lookup by name, list sorted, insert, delete)
5. What is the expected size? (10, 10^4, 10^7)

The answers choose the structure:

| Need | Structure |
|---|---|
| fixed small count | array |
| unknown count, append | dynamic array |
| frequent insert/delete in middle | linked list |
| ordered lookup/range | BST or sorted array |
| exact lookup only | hash table |
| many relationships | adjacency lists |

Do not start with the structure; start with the operations and the size.

### 24.3 Decomposition

Split the program into layers:

```
main.c        argument parsing, command loop, wiring
io.c          read/write files, parse lines
model.c       entities and operations (pure)
algo.c        search/sort/graph algorithms
util.c        small helpers (strings, memory)
```

Rules:

- The model does not know about `FILE *` or `printf`.
- The I/O layer converts text ↔ model, and reports errors.
- `main` is a thin dispatcher.
- Each module has a header with a documented interface.

This makes each part testable and keeps `main` short.

### 24.4 Error handling policy

Decide once, apply everywhere:

| Situation | Policy |
|---|---|
| Missing input file | print to stderr, exit non-zero |
| Malformed line | print line number, skip the line (or abort if strict) |
| Unknown command | print usage hint, continue |
| Allocation failure | free what you own, exit non-zero |
| Invalid numeric argument | print usage, continue |
| Write failure | abort (data loss risk) |

Never ignore a failure and continue with invalid state. Never `exit` from deep
inside a library function without documenting it; return an error and let the
caller decide.

In C, return codes are the norm:

```c
typedef enum {
    OK = 0,
    ERR_ARGS,
    ERR_IO,
    ERR_MEM,
    ERR_FORMAT
} Status;

Status load_network(const char *path, Network **out);
```

`bool` is enough when there is only one failure mode; an enum when callers
need to react differently.

### 24.5 Milestones

A milestone is a runnable, testable subset:

- M1: read input, print a summary.
- M2: implement the core query.
- M3: add mutations and persistence.
- M4: add statistics/reports.
- M5: polish errors, tests, documentation.

After each milestone: compile, run the tests, commit. Never have a milestone
that leaves the program unable to compile.

### 24.6 A spec template

```markdown
# <Program name>

## Purpose
<one paragraph>

## Invocation
`./app [options] [files]`

## Input format
<grammar / examples>

## Commands
| Command | Arguments | Output | Errors |
|---|---|---|---|

## Output format
<exact lines, ordering, number formatting>

## Error handling
<policy>

## Limits
<max input size, memory>

## Examples
<full session>

## Acceptance tests
- [ ] ...
```

Use it for every project, including the flagship. The grader (and future you)
will thank you.

### 24.7 Worked example: a tiny spec

```markdown
# wordcount

## Purpose
Count lines, words, and bytes in a text file.

## Invocation
./wordcount [file]
If no file, read stdin.

## Output
One line: "<lines> <words> <bytes>\n"
A word is a maximal run of non-whitespace bytes.

## Errors
Missing file: "wordcount: <path>: <system error>\n" to stderr, exit 1.
Too many arguments: usage line to stderr, exit 1.

## Example
$ printf 'a b\nc\n' | ./wordcount
2 3 6
```

This is small enough to implement in 30 lines and complete enough to test.

**Key ideas**

- A spec defines observable behavior, including errors and formatting.
- Choose data structures from operations and expected size.
- Separate model, I/O, algorithms, and wiring.
- Decide an error policy once.
- Milestones keep the program runnable.

**Traps**

- Coding before the input/output format is fixed.
- Mixing parsing and computation in one function.
- Silent error handling ("if it fails, continue").
- A spec with no examples.


---

---

## 25. Testing and debugging

### 25.1 What to test

For every program, test:

1. **Typical** input (the example in the spec).
2. **Empty** input (0 elements, empty file, empty line).
3. **One** element.
4. **Boundaries**: first, last, maximum, minimum, exactly full buffer.
5. **Invalid** input: letters where numbers are expected, missing fields,
   extra fields, negative sizes, huge values.
6. **Duplicates** and **ties** if ordering matters.
7. **Large** input (performance and memory), at least once.

A test is: input + exact expected output + exit status. Store them as files so
they can be rerun.

```sh
./app < tests/01.in > /tmp/out.txt
diff -u tests/01.out /tmp/out.txt
```

If output is large or contains pointers, normalize first (sort, strip
addresses) — but never normalize away the bug.

### 25.2 Test-first for functions

Before implementing a function, write down its cases:

```text
parse_int:
  "0" -> 0, true
  "-7" -> -7, true
  "+7" -> 7, true
  "" -> false
  "-" -> false
  "12a" -> false
  "2147483648" -> false (overflow)
  " 7" -> false (no leading space allowed)
```

Then implement until all pass. This is faster than debugging a half-written
function through `main`.

### 25.3 Assertions

```c
#include <assert.h>

assert(n > 0);
assert(index < len);
```

`assert` documents invariants and aborts with file/line when violated. It is
disabled by `NDEBUG` (release builds). Use it for programmer errors, not for
user input (which must produce a message, not an abort).

```c
/* bad: user input is not an assertion */
assert(scanf("%d", &x) == 1);

/* good */
if (scanf("%d", &x) != 1) { /* report and recover */ }
```

### 25.4 Debugging with printf

The fastest tool:

```c
fprintf(stderr, "[debug] i=%zu len=%zu value=%d\n", i, len, value);
```

- Print to `stderr` so it does not pollute the compared output.
- Print labels and values, not just values.
- Print at the boundaries of loops and before/after calls.
- Remove the probes after fixing; do not leave debug output in the submission.

Bisect: comment out half the pipeline to find which half corrupts the result.
For memory bugs, print pointers and allocation sizes.

### 25.5 GDB

Compile with `-g -O0`. Basic session:

```gdb
gdb ./app
(gdb) run < tests/01.in
(gdb) break main
(gdb) break file.c:42
(gdb) next            # step over
(gdb) step            # step into
(gdb) print x
(gdb) print *node
(gdb) backtrace       # call stack after a crash
(gdb) frame 2
(gdb) info locals
(gdb) continue
(gdb) quit
```

- `run args...` passes command-line arguments.
- `set args ...` sets them for later runs.
- `watch x` stops when `x` changes (slow, but excellent for corruption).
- `x/16xb ptr` examines memory.
- On a segfault, `backtrace` shows the line; `print` the pointers involved.

IDE equivalent: set a breakpoint by clicking the gutter, run in debug mode,
inspect variables, step. The concepts are identical.

### 25.6 Memory tools

| Tool | Command | Finds |
|---|---|---|
| debugmalloc | include header | leaks, overruns, double free (course) |
| AddressSanitizer | `-fsanitize=address` | out-of-bounds, UAF, double free |
| UBSan | `-fsanitize=undefined` | signed overflow, bad shifts, misaligned access |
| Valgrind | `valgrind --leak-check=full ./app` | leaks, invalid reads/writes |
| GCC analyzer | `-fanalyzer` | some leaks and null derefs at compile time |

A clean debugmalloc/ASan run is part of "done".

### 25.7 Reading a crash

1. Reproduce deterministically. Note the exact input and command.
2. Run under the debugger or sanitizer; get the stack trace.
3. The crash line is often not the bug: a buffer overflow earlier corrupted a
   pointer used later. Sanitizers point at the first invalid access; trust them.
4. Minimize the input (delete lines/fields while the bug remains). The minimal
   case usually reveals the cause.
5. Fix the cause, not the symptom. Adding a NULL check may hide an earlier bug.

### 25.8 Common runtime failures

| Symptom | Likely cause |
|---|---|
| Segfault immediately | NULL/uninitialized pointer, bad `scanf` argument |
| Segfault later | buffer overflow corrupted a pointer, UAF |
| Infinite loop | loop variable not updated, `continue` skips update, unsigned underflow |
| Wrong numbers | integer division, `%d` with wrong type, uninitialized variable |
| Garbage strings | missing `'\0'`, buffer too small, `strncpy` without terminator |
| Program reads old data | `feof` used as loop condition |
| Random behavior | UB, uninitialized memory, reading out of bounds |
| Leak report | missing `free` on an error path |

### 25.9 Regression tests

Every fixed bug gets a test case. A shell script is enough:

```sh
#!/bin/sh
set -e
for f in tests/*.in; do
    base=${f%.in}
    ./app < "$f" > /tmp/out.txt
    diff -u "$base.out" /tmp/out.txt
done
echo "all tests passed"
```

Keep tests small and deterministic. Do not depend on timing or absolute paths.

### 25.10 A simple fuzz test

For parsers, throw random bytes at the program and check it does not crash:

```c
for (int i = 0; i < 100000; ++i) {
    char buf[64];
    for (int j = 0; j < 63; ++j) buf[j] = (char)(rand() % 256);
    buf[63] = '\0';
    parse(buf);          /* must not crash or hang */
}
```

Run under ASan. This finds missing bounds checks that example-based tests miss.
Real fuzzers (libFuzzer, AFL) automate coverage; the idea is the same.

**Key ideas**

- Test typical, empty, one, boundary, invalid, duplicate, and large inputs.
- A test is input + expected output + exit status.
- `assert` for invariants, error messages for user input.
- Debug with `stderr` probes, GDB, and sanitizers.
- Fix the first invalid access; later symptoms are consequences.
- Every bug fix becomes a regression test.

**Traps**

- Testing only the happy path.
- Leaving debug output on `stdout`.
- "It works on my input" after one run.
- Ignoring warnings.
- Fixing the crash line instead of the corruption source.


---

---

## 26. Complexity and performance

### 26.1 Counting operations

Complexity describes how the running time grows with input size `n`, ignoring
constants and hardware. Write the count as a function of `n`:

```c
for (int i = 0; i < n; ++i)       /* n iterations */
    sum += a[i];
```

O(n).

```c
for (int i = 0; i < n; ++i)
    for (int j = 0; j < n; ++j)
        f(i, j);
```

O(n^2).

```c
for (int i = 1; i < n; i *= 2)    /* log2(n) iterations */
    f(i);
```

O(log n).

### 26.2 Big-O rules

- Drop constant factors: `3n + 7` is O(n).
- Keep the fastest-growing term: `n^2 + n log n + n` is O(n^2).
- Sequential blocks add: O(n) + O(n^2) = O(n^2).
- Nested loops multiply: O(n) inside O(n) = O(n^2).
- Halving the problem each step is O(log n).
- Recursion: write the recurrence (e.g. merge sort `T(n) = 2T(n/2) + O(n)` →
  O(n log n)).

Formal definition (for the exam): `f(n) = O(g(n))` if there exist constants
`c > 0` and `n0` such that `f(n) <= c·g(n)` for all `n >= n0`.

### 26.3 Growth table

| n | log n | n | n log n | n^2 | 2^n |
|---|---|---|---|---|---|
| 10 | 3 | 10 | 33 | 100 | 1024 |
| 100 | 7 | 100 | 664 | 10^4 | 10^30 |
| 1,000 | 10 | 10^3 | 10^4 | 10^6 | — |
| 10^6 | 20 | 10^6 | 2·10^7 | 10^12 | — |

Practical intuition: ~10^8 simple operations per second in C. n = 10^6 with an
O(n^2) algorithm is 10^12 operations — hours/days. With O(n log n), seconds.

### 26.4 Complexity of the structures in this course

| Operation | Array | Dynamic array | List | BST (balanced) | Hash |
|---|---|---|---|---|---|
| Access by index | 1 | 1 | n | log n (by key) | 1 (by key) |
| Search | n | n | n | log n | 1 avg |
| Insert front | n | n | 1 | log n | 1 avg |
| Insert end | n | 1 amortized | 1 with tail | log n | 1 avg |
| Delete | n | n | 1 given node | log n | 1 avg |
| Memory | compact | compact | pointers | pointers | buckets + pointers |

Amortized: a dynamic array's occasional O(n) reallocation, spread over many
appends, is O(1) per append.

### 26.5 Space complexity

Count extra memory, not the input itself (state which convention you use).

- Merge sort: O(n) extra.
- Quick sort: O(log n) stack.
- BFS: O(n) visited + queue.
- Recursion: O(depth) stack.
- Hash table: O(n) plus load-factor slack.

Memory can be the limiting factor: a 10^6-node list with two pointers per node
on 64-bit is ~24 MB plus allocator overhead; an array of the same data is 4 MB.

### 26.6 Best, average, worst

State which one you mean:

- Quick sort: best/average O(n log n), worst O(n^2) (sorted input, bad pivot).
- Hash lookup: average O(1), worst O(n) (all keys collide).
- BST lookup: average O(log n), worst O(n) (degenerate).
- Linear search: best O(1), average/worst O(n).

Exams often ask for the worst case and the conditions that cause it.

### 26.7 Optimizing

Order of priorities:

1. **Correct.** A fast wrong answer is worthless.
2. **Right algorithm.** Changing O(n^2) to O(n log n) beats micro-optimization.
3. **Right data structure.** Hash instead of linear scan, vector instead of list.
4. **Measure.** Use `clock()`/`time` or a profiler; do not guess.
5. **Micro-optimize** only if measurements demand it: locality, fewer
   allocations, avoid repeated `strlen` in loops.

```c
#include <time.h>
clock_t t0 = clock();
/* work */
double secs = (double)(clock() - t0) / CLOCKS_PER_SEC;
```

Beware: optimized builds may remove work whose result is unused; use the
result.

**Key ideas**

- Big-O ignores constants and describes growth.
- Nested loops multiply; halving is log; sequential blocks add.
- Choose algorithms before micro-optimizing.
- Know best/average/worst and the conditions.
- Measure before and after.

**Traps**

- Confusing O(n) with "fast" for small n (constant factors matter there).
- Forgetting the hidden O(n) in `strlen`/`strcmp` inside a loop.
- Assuming hash is always O(1).
- Ignoring allocator and cache costs.


---


## Task details

### t01 — Student registry

**File:** `work/t01.c`

The first argument is `students.csv` with `id,name,score` (no header). Load
the valid records into a dynamic array (id > 0 and unique, score 0..100).
Then read commands from stdin:

- `list` — all records sorted by name, then id: `<id> <name> <score>`
- `top <n>` — top n by score descending, name ascending: `<rank>. <name> (<score>)`
- `avg` — `average: <two decimals>`
- `pass` — `passed: <count> / <total>` (score >= 50)
- `quit`

Free everything. Split the code into modules in the P2 project; this task is
compiled as a single `work/t01.c` by the checker.

### t02 — Top words

**File:** `work/t02.c`

Read stdin. Print the top 5 ASCII words case-insensitively as
`<word> <count>`, count descending, ties alphabetically.

### t03 — Metro common stops

**File:** `work/t03.c`

The two arguments are files, each with one station name per line. Print:

```text
common: <count>
<station>
...
```

with the common stations in the order they appear in the first file.

### t04 — Maze distance

**File:** `work/t04.c`

The first argument is a maze file: first line `rows cols`, then the grid
with `.` free, `#` wall, `S` start, `E` exit. Print `steps: <N>` for the
shortest 4-directional path, or `no path`. Use BFS.

