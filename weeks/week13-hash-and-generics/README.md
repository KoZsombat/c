# Week 13 — Hash tables, function pointers, generic code

> Part 13 of the Prog 1 repo. Previous week: see `../week12-*` (if any).
> Next week: see the folder list.

**Goal:** The extras that separate a 4 from a 5: hash maps, void*, comparators, callbacks.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--sort-records) | Sort records | `tests/t01` |
| [t02](#t02--dispatch-calculator) | Dispatch calculator | `tests/t02` |
| [t03](#t03--n-queens-count) | N-queens count | `tests/t03` |
| [t04](#t04--word-frequency) | Word frequency | `tests/t04` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week13-hash-and-generics
# or one task:
python tools/check.py weeks/week13-hash-and-generics --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 20. Hash tables

### 20.1 Idea

A hash table maps keys to values in expected O(1):

1. Compute `h = hash(key)`.
2. Reduce to a bucket index: `h % capacity`.
3. Store/lookup the entry in that bucket.

Collisions (different keys, same bucket) are handled by **chaining** (a list per
bucket) or **open addressing** (probe other slots).

Load factor = elements / buckets. Keep it below ~0.75 for chaining and ~0.5 for
open addressing; resize when exceeded.

### 20.2 A string-keyed map with chaining

```c
#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct Entry {
    char *key;
    int value;
    struct Entry *next;
} Entry;

typedef struct {
    Entry **buckets;
    size_t cap;
    size_t len;
} HashMap;

static uint64_t hash_str(const char *s) {
    uint64_t h = 5381;                     /* djb2 */
    while (*s != '\0')
        h = ((h << 5) + h) + (unsigned char)*s++;
    return h;
}

bool hm_init(HashMap *m, size_t cap) {
    m->buckets = calloc(cap, sizeof *m->buckets);
    if (m->buckets == NULL) return false;
    m->cap = cap;
    m->len = 0;
    return true;
}

static char *dup_str(const char *s) {
    size_t n = strlen(s) + 1;
    char *p = malloc(n);
    if (p) memcpy(p, s, n);
    return p;
}
```

#### Lookup

```c
Entry *hm_find(const HashMap *m, const char *key) {
    size_t idx = (size_t)(hash_str(key) % m->cap);
    for (Entry *e = m->buckets[idx]; e != NULL; e = e->next)
        if (strcmp(e->key, key) == 0)
            return e;
    return NULL;
}
```

#### Insert or update

```c
bool hm_put(HashMap *m, const char *key, int value);

static bool hm_grow(HashMap *m) {
    size_t newcap = m->cap * 2;
    Entry **nb = calloc(newcap, sizeof *nb);
    if (!nb) return false;
    for (size_t i = 0; i < m->cap; ++i) {
        Entry *e = m->buckets[i];
        while (e != NULL) {
            Entry *next = e->next;
            size_t idx = (size_t)(hash_str(e->key) % newcap);
            e->next = nb[idx];
            nb[idx] = e;
            e = next;
        }
    }
    free(m->buckets);
    m->buckets = nb;
    m->cap = newcap;
    return true;
}

bool hm_put(HashMap *m, const char *key, int value) {
    Entry *e = hm_find(m, key);
    if (e != NULL) {
        e->value = value;
        return true;
    }
    if ((m->len + 1) * 4 > m->cap * 3) {     /* load factor > 0.75 */
        if (!hm_grow(m)) return false;
    }
    size_t idx = (size_t)(hash_str(key) % m->cap);
    e = malloc(sizeof *e);
    if (!e) return false;
    e->key = dup_str(key);
    if (!e->key) { free(e); return false; }
    e->value = value;
    e->next = m->buckets[idx];
    m->buckets[idx] = e;
    ++m->len;
    return true;
}
```

The nodes are reused during resize; only the bucket array is reallocated.

#### Delete

```c
bool hm_remove(HashMap *m, const char *key) {
    size_t idx = (size_t)(hash_str(key) % m->cap);
    Entry **pp = &m->buckets[idx];
    while (*pp != NULL) {
        if (strcmp((*pp)->key, key) == 0) {
            Entry *dead = *pp;
            *pp = dead->next;
            free(dead->key);
            free(dead);
            --m->len;
            return true;
        }
        pp = &(*pp)->next;
    }
    return false;
}
```

#### Free

```c
void hm_free(HashMap *m) {
    for (size_t i = 0; i < m->cap; ++i) {
        Entry *e = m->buckets[i];
        while (e != NULL) {
            Entry *next = e->next;
            free(e->key);
            free(e);
            e = next;
        }
    }
    free(m->buckets);
    m->buckets = NULL;
    m->cap = m->len = 0;
}
```

### 20.3 Open addressing

Instead of lists, store entries in a single array and probe:

```c
typedef struct {
    char *key;          /* NULL = empty, TOMBSTONE = deleted */
    int value;
    uint64_t hash;      /* cached for fast rehash */
} Slot;

#define TOMBSTONE ((char *)1)
```

Linear probing:

```c
size_t probe(const Slot *t, size_t cap, const char *key) {
    size_t i = (size_t)(hash_str(key) % cap);
    for (;;) {
        if (t[i].key == NULL) return i;                 /* empty: not found */
        if (t[i].key != TOMBSTONE && strcmp(t[i].key, key) == 0) return i;
        i = (i + 1) % cap;
    }
}
```

- Insertion records the first tombstone to reuse.
- Lookup stops at an empty slot; tombstones do not stop the search.
- Deletion sets a tombstone; too many tombstones degrade performance, so
  resize/rehash.
- Clustering is the weakness of linear probing; quadratic probing and double
  hashing reduce it.

Open addressing has better cache behavior, no per-entry pointer, but deletion
is trickier and performance collapses near full capacity.

### 20.4 Hash function quality

- Must be deterministic and fast.
- Should spread keys uniformly across buckets.
- For strings, djb2 or FNV-1a are fine for the course:

```c
uint64_t fnv1a(const char *s) {
    uint64_t h = 1469598103934665603ull;
    while (*s) {
        h ^= (unsigned char)*s++;
        h *= 1099511628211ull;
    }
    return h;
}
```

- Do not use `hash = strlen(key)` or `hash = key[0]`; collisions explode.
- Use unsigned arithmetic; overflow is defined and desirable here.
- For integer keys, a multiplicative hash or `key % cap` with a prime cap works.
- Avoid `% cap` when `cap` is a power of two if the low bits of the hash are
  weak; mix first or use a prime capacity.

### 20.5 Worked example: word frequency

```c
/* Read words, count occurrences, print the top 10. */
```

Sketch:

1. `HashMap` from word to count.
2. Parse words with `isalpha`/`tolower` (ASCII).
3. `hm_put(m, word, old + 1)` (lookup first, or an `hm_add` helper).
4. Collect entries into an array of `{key, count}`; `qsort` descending by count,
   tie-break alphabetically.
5. Print the first 10.
6. Free the map.

This combines files, strings, hash, sorting, and memory management — a
classic project.

### 20.6 Hash vs BST vs array

| Need | Structure |
|---|---|
| Exact key lookup, no order | hash table |
| Sorted iteration, range queries | BST / sorted array |
| Tiny n (< 20) | linear scan |
| Static keys, read-only | sorted array + binary search |

A hash table with a bad hash is a linked list with extra steps. Test the
distribution.

**Key ideas**

- Hash → bucket index; collisions via chaining or probing.
- Keep the load factor bounded; resize and rehash.
- Chaining is simpler; open addressing is more compact.
- Keys must be copied if the caller's storage is temporary.
- O(1) average, O(n) worst.

**Traps**

- Forgetting to free keys and nodes.
- Resizing while holding a pointer into the table (it may move).
- Using a mutable key (changing the string after insertion) — the entry
  becomes unreachable.
- `hash % cap` with cap 0.
- Tombstone handling in open addressing (stopping the probe too early).


---

## 22. Generic code and function pointers

### 22.1 `void *` and byte-wise operations

A generic function operates on any element type by treating elements as raw
bytes. The caller supplies the element size and, when needed, a comparator.

```c
#include <stddef.h>
#include <string.h>

void swap_bytes(void *a, void *b, size_t size) {
    unsigned char *pa = a, *pb = b;
    for (size_t i = 0; i < size; ++i) {
        unsigned char t = pa[i];
        pa[i] = pb[i];
        pb[i] = t;
    }
}

void *array_element(void *base, size_t index, size_t size) {
    return (unsigned char *)base + index * size;
}
```

`memcpy`/`memmove` work the same way; use them when copying whole elements.

Why `unsigned char *` and not `char *`? Byte access through `char` is allowed,
but `unsigned char` avoids sign issues and is the standard "raw byte" type.

### 22.2 Function pointers

A function pointer stores the address of a function with a given signature.

```c
int add(int a, int b) { return a + b; }

int (*op)(int, int) = add;
int r = op(2, 3);          /* 5 */
```

`typedef` makes it readable:

```c
typedef int (*BinOp)(int, int);
BinOp op = add;
```

Without the typedef: `int (*op)(int, int)` — "op is a pointer to a function
taking two ints and returning int". Read the declaration right to left.

An array of function pointers is a dispatch table:

```c
typedef struct {
    const char *name;
    void (*handler)(void);
} Command;

void cmd_help(void)  { puts("help"); }
void cmd_quit(void)  { puts("bye"); }

const Command commands[] = {
    {"help", cmd_help},
    {"quit", cmd_quit},
};

for (size_t i = 0; i < sizeof commands / sizeof commands[0]; ++i)
    if (strcmp(input, commands[i].name) == 0)
        commands[i].handler();
```

This replaces a long `if/else` chain and is easy to extend.

### 22.3 Callbacks: `map`, `filter`, `fold`

```c
typedef int (*IntUnary)(int);
typedef bool (*IntPred)(int);

void map_int(int *a, size_t n, IntUnary f) {
    for (size_t i = 0; i < n; ++i) a[i] = f(a[i]);
}

size_t filter_int(const int *src, size_t n, int *dst, IntPred keep) {
    size_t w = 0;
    for (size_t i = 0; i < n; ++i)
        if (keep(src[i])) dst[w++] = src[i];
    return w;
}

int fold_int(const int *a, size_t n, int init, BinOp f) {
    int acc = init;
    for (size_t i = 0; i < n; ++i) acc = f(acc, a[i]);
    return acc;
}
```

Callbacks let the caller customize behavior without rewriting the loop. This is
the C approximation of higher-order functions.

### 22.4 Generic find and sort

```c
void *generic_find(void *base, size_t n, size_t size,
                   const void *key,
                   int (*cmp)(const void *, const void *)) {
    for (size_t i = 0; i < n; ++i) {
        void *p = (unsigned char *)base + i * size;
        if (cmp(p, key) == 0) return p;
    }
    return NULL;
}
```

A generic bubble sort (teaching only; use `qsort` in practice):

```c
void generic_sort(void *base, size_t n, size_t size,
                  int (*cmp)(const void *, const void *)) {
    unsigned char *a = base;
    for (size_t end = n; end > 1; --end) {
        bool swapped = false;
        for (size_t i = 1; i < end; ++i) {
            unsigned char *x = a + (i - 1) * size;
            unsigned char *y = a + i * size;
            if (cmp(x, y) > 0) {
                swap_bytes(x, y, size);
                swapped = true;
            }
        }
        if (!swapped) break;
    }
}
```

Note the comparator receives **pointers to elements**, not the elements. For an
`int` array, `cmp` casts to `const int *`; for a `char *` array, to
`const char *const *`.

### 22.5 A generic vector

```c
#include <stdbool.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    unsigned char *data;
    size_t len, cap, elem;
} Vec;

bool vec_init(Vec *v, size_t elem_size) {
    v->data = NULL;
    v->len = v->cap = 0;
    v->elem = elem_size;
    return true;
}

bool vec_reserve(Vec *v, size_t need) {
    if (need <= v->cap) return true;
    size_t nc = v->cap ? v->cap * 2 : 8;
    while (nc < need) nc *= 2;
    unsigned char *p = realloc(v->data, nc * v->elem);
    if (!p) return false;
    v->data = p;
    v->cap = nc;
    return true;
}

bool vec_push(Vec *v, const void *item) {
    if (!vec_reserve(v, v->len + 1)) return false;
    memcpy(v->data + v->len * v->elem, item, v->elem);
    ++v->len;
    return true;
}

void *vec_at(Vec *v, size_t i) {
    return v->data + i * v->elem;
}

void vec_free(Vec *v) {
    free(v->data);
    v->data = NULL;
    v->len = v->cap = 0;
}
```

Usage:

```c
Vec v;
vec_init(&v, sizeof(Point));
Point p = {1, 2};
vec_push(&v, &p);
Point *q = vec_at(&v, 0);
vec_free(&v);
```

If the elements own memory (e.g. `char *`), the vector cannot free them
generically; the caller must walk and free, or the vector needs a destructor
callback. Document ownership.

### 22.6 Type safety

`void *` erases the type. Errors become runtime corruption instead of compile
errors. Mitigate:

- Keep the generic core small and wrap it in typed functions.
- Always pass the correct element size (`sizeof *ptr`, not `sizeof(ptr)`).
- Use `const` on read-only parameters.
- `static inline` typed wrappers:

```c
static inline Point *pointvec_at(Vec *v, size_t i) {
    return vec_at(v, i);
}
```

### 22.7 Function pointer pitfalls

- Calling through a NULL function pointer crashes. Check.
- Function pointer types must match exactly; a cast hides bugs.
- Functions with internal state (static locals) as callbacks are dangerous
  (reentrancy, testing).
- Overusing callbacks makes code hard to follow; use them where the variation
  is real.

**Key ideas**

- `void *` + element size + comparator = generic algorithms.
- Function pointers enable callbacks and dispatch tables.
- Comparators take pointers to elements, not elements.
- Generic containers need ownership/destructor rules.
- Keep generics behind typed wrappers.

**Traps**

- `sizeof(pointer)` passed as the element size.
- Wrong comparator argument indirection.
- Freeing elements the container does not own, or vice versa.
- Alignment: `unsigned char *` arithmetic is fine, but casting arbitrary
  offsets to a stricter type requires correctly aligned storage. `malloc`
  returns suitably aligned memory; `char` arrays may not be aligned for
  `double`. Use unions or `_Alignas` if you store mixed types in raw bytes.


---


## Task details

### t01 — Sort records

**File:** `work/t01.c`

Read `n`, then `n` lines `name score` (name is one token). Sort them with
`qsort` by score descending, then name ascending, and print `name score`.

### t02 — Dispatch calculator

**File:** `work/t02.c`

Read lines `op a b` until `q`, where `op` is `+`, `-`, `*`, `/` and `a`, `b`
are integers. Print each result on its own line. Division is integer division;
division by zero prints `error`.

### t03 — N-queens count

**File:** `work/t03.c`

Read `n` (`1..8`). Print the number of solutions to the n-queens problem.
Use backtracking with column/diagonal checks.

### t04 — Word frequency

**File:** `work/t04.c`

Read stdin. Count ASCII-letter words case-insensitively. Print the top 3 as
`<word> <count>`, count descending, ties alphabetically. Use a hash table you
wrote; free every key.

