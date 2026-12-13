# Week 10 — Linked lists

> Part 10 of the Prog 1 repo. Previous week: see `../week09-*` (if any).
> Next week: see the folder list.

**Goal:** Nodes, pointers and ownership: insert, delete, reverse, merge, and free.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--build-a-list) | Build a list | `tests/t01` |
| [t02](#t02--delete-all-occurrences) | Delete all occurrences | `tests/t02` |
| [t03](#t03--sorted-insert) | Sorted insert | `tests/t03` |
| [t04](#t04--reverse-a-list) | Reverse a list | `tests/t04` |
| [t05](#t05--merge-two-sorted-lists) | Merge two sorted lists | `tests/t05` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week10-linked-lists
# or one task:
python tools/check.py weeks/week10-linked-lists --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 18. Linked lists

### 18.1 Nodes and heads

A linked list is a chain of separately allocated nodes. Each node stores a value
and a pointer to the next node. The list is identified by a pointer to the
first node (**head**); the last node's `next` is `NULL`.

```c
typedef struct Node {
    int value;
    struct Node *next;
} Node;

Node *head = NULL;      /* empty list */
```

The `struct Node` tag is required inside the struct: the typedef name `Node`
does not exist yet at that point.

Memory picture:

```
head ──▶ [ 3 | ● ]──▶ [ 7 | ● ]──▶ [ 1 | / ]
```

Each node is a separate `malloc`; there is no contiguity, no indexing, and no
size stored in the list. You must traverse to reach the k-th element.

### 18.2 Creating and inserting

```c
#include <stdlib.h>

Node *node_new(int value) {
    Node *n = malloc(sizeof *n);
    if (n != NULL) {
        n->value = value;
        n->next = NULL;
    }
    return n;
}

bool list_push_front(Node **head, int value) {
    Node *n = node_new(value);
    if (n == NULL) return false;
    n->next = *head;
    *head = n;
    return true;
}
```

`Node **head` is needed because the function changes the caller's head pointer.
If the head cannot change (e.g. a sentinel node), a single pointer suffices.

Appending at the tail:

```c
bool list_push_back(Node **head, int value) {
    Node *n = node_new(value);
    if (n == NULL) return false;
    if (*head == NULL) {
        *head = n;
        return true;
    }
    Node *p = *head;
    while (p->next != NULL) p = p->next;
    p->next = n;
    return true;
}
```

O(n) per append → O(n^2) to build a list of n elements. Keep a `tail` pointer
in a list struct to make it O(1):

```c
typedef struct {
    Node *head;
    Node *tail;
    size_t len;
} List;
```

Maintaining `tail` correctly on every operation (including delete) is the
price. For the course, either is acceptable; choose one and be consistent.

Insert after a given node:

```c
bool list_insert_after(Node *pos, int value) {
    Node *n = node_new(value);
    if (n == NULL) return false;
    n->next = pos->next;
    pos->next = n;
    return true;
}
```

Order matters: link the new node to the successor **before** changing the
predecessor's `next`.

### 18.3 Traversal

```c
void list_print(const Node *head) {
    for (const Node *p = head; p != NULL; p = p->next)
        printf("%d ", p->value);
    putchar('\n');
}

size_t list_len(const Node *head) {
    size_t n = 0;
    for (const Node *p = head; p != NULL; p = p->next) ++n;
    return n;
}

const Node *list_find(const Node *head, int value) {
    for (const Node *p = head; p != NULL; p = p->next)
        if (p->value == value) return p;
    return NULL;
}
```

Use `const Node *` for read-only traversal; it prevents accidental writes.

### 18.4 Deleting

Delete the first occurrence using a pointer-to-pointer. This avoids special
cases for the head and for the middle:

```c
bool list_remove_first(Node **head, int value) {
    Node **pp = head;
    while (*pp != NULL && (*pp)->value != value)
        pp = &(*pp)->next;
    if (*pp == NULL) return false;      /* not found */
    Node *dead = *pp;
    *pp = dead->next;
    free(dead);
    return true;
}
```

`pp` points to the field that points at the current node: either the head
pointer or the previous node's `next`. When found, `*pp = dead->next` unlinks
it.

Delete all nodes:

```c
void list_free(Node **head) {
    Node *p = *head;
    while (p != NULL) {
        Node *next = p->next;   /* save before free */
        free(p);
        p = next;
    }
    *head = NULL;
}
```

Never do `free(p); p = p->next;` — use-after-free.

Deleting while traversing:

```c
Node **pp = head;
while (*pp != NULL) {
    if (should_remove((*pp)->value)) {
        Node *dead = *pp;
        *pp = dead->next;
        free(dead);
    } else {
        pp = &(*pp)->next;
    }
}
```

Note: `pp` is advanced only when the node is kept, because after unlinking,
`*pp` already points to the next candidate.

### 18.5 Sorted insert

```c
bool list_insert_sorted(Node **head, int value) {
    Node **pp = head;
    while (*pp != NULL && (*pp)->value < value)
        pp = &(*pp)->next;
    Node *n = node_new(value);
    if (n == NULL) return false;
    n->next = *pp;
    *pp = n;
    return true;
}
```

Duplicates are kept (insert before the first `>=`). To reject duplicates,
compare equality and return.

### 18.6 Reverse

Iterative:

```c
Node *list_reverse(Node *head) {
    Node *prev = NULL;
    while (head != NULL) {
        Node *next = head->next;
        head->next = prev;
        prev = head;
        head = next;
    }
    return prev;
}
```

Call: `head = list_reverse(head);`

Recursive (elegant, but O(n) stack):

```c
Node *list_reverse_rec(Node *head) {
    if (head == NULL || head->next == NULL) return head;
    Node *new_head = list_reverse_rec(head->next);
    head->next->next = head;
    head->next = NULL;
    return new_head;
}
```

### 18.7 Merge two sorted lists

```c
Node *list_merge(Node *a, Node *b) {
    Node dummy = {0, NULL};       /* sentinel on the stack */
    Node *tail = &dummy;
    while (a != NULL && b != NULL) {
        if (a->value <= b->value) {
            tail->next = a;
            a = a->next;
        } else {
            tail->next = b;
            b = b->next;
        }
        tail = tail->next;
    }
    tail->next = (a != NULL) ? a : b;
    return dummy.next;
}
```

The nodes are relinked, not copied. The inputs are destroyed as separate lists
(they become part of the result). Document that.

### 18.8 Doubly linked lists

```c
typedef struct DNode {
    int value;
    struct DNode *prev;
    struct DNode *next;
} DNode;
```

Insert at front:

```c
bool dlist_push_front(DNode **head, int value) {
    DNode *n = malloc(sizeof *n);
    if (n == NULL) return false;
    n->value = value;
    n->prev = NULL;
    n->next = *head;
    if (*head != NULL) (*head)->prev = n;
    *head = n;
    return true;
}
```

Delete a known node in O(1):

```c
void dlist_unlink(DNode **head, DNode *n) {
    if (n->prev != NULL) n->prev->next = n->next;
    else *head = n->next;                 /* n was the head */
    if (n->next != NULL) n->next->prev = n->prev;
    free(n);
}
```

Doubly linked lists allow backward traversal and O(1) deletion given the node.
Cost: one extra pointer per node and four updates per operation. Get all four
right or the list corrupts.

### 18.9 Sentinel nodes

A dummy node at the front removes the empty-list special case:

```c
typedef struct {
    Node sentinel;      /* sentinel.next is the first real node */
} List;
```

Operations always have a predecessor, so insertion/deletion code is uniform.
The cost is one extra node and one level of indirection. This is a common
professional pattern; the course may or may not require it.

### 18.10 Lists as stacks and queues

**Stack** (LIFO): push front, pop front. O(1) each.

```c
bool stack_push(Node **top, int v) { return list_push_front(top, v); }

bool stack_pop(Node **top, int *out) {
    if (*top == NULL) return false;
    Node *dead = *top;
    *out = dead->value;
    *top = dead->next;
    free(dead);
    return true;
}
```

**Queue** (FIFO): enqueue at tail, dequeue at head. With a head and tail
pointer, both O(1).

```c
typedef struct {
    Node *head, *tail;
} Queue;

bool queue_push(Queue *q, int v) {
    Node *n = node_new(v);
    if (!n) return false;
    if (q->tail) q->tail->next = n;
    else q->head = n;
    q->tail = n;
    return true;
}

bool queue_pop(Queue *q, int *out) {
    if (!q->head) return false;
    Node *dead = q->head;
    *out = dead->value;
    q->head = dead->next;
    if (!q->head) q->tail = NULL;
    free(dead);
    return true;
}
```

Forgetting `q->tail = NULL` when the last element is removed leaves a dangling
tail pointer.

### 18.11 List vs array

| Operation | Array | Linked list |
|---|---|---|
| Access by index | O(1) | O(n) |
| Append at end | O(1) amortized (vector) | O(1) with tail |
| Insert/delete at front | O(n) | O(1) |
| Insert/delete in middle given a node | O(n) | O(1) |
| Search | O(n) | O(n) |
| Memory per element | compact | pointer overhead |
| Cache locality | excellent | poor |
| Binary search | yes | no |

Use an array/vector by default. Use a list when you insert/delete frequently at
known positions, when you need stable node addresses, or when the course
requires it.

### 18.12 Common list bugs

| Bug | Consequence |
|---|---|
| Losing `head` (`head = head->next` without saving) | leak, lost list |
| `free(p); p = p->next;` | use-after-free |
| Not updating `tail` on delete | dangling tail |
| Inserting before updating links in the wrong order | lost tail of list |
| Returning a pointer to a local `Node` | dangling |
| Double-freeing shared nodes | abort |
| Infinite loop from a cycle created by a bad insert | hang |

Test every list function with: empty list, one node, two nodes, delete head,
delete tail, delete missing, delete all.

### 18.13 Worked example: remove duplicates from a sorted list

```c
void list_unique_sorted(Node *head) {
    Node *p = head;
    while (p != NULL && p->next != NULL) {
        if (p->value == p->next->value) {
            Node *dead = p->next;
            p->next = dead->next;
            free(dead);
        } else {
            p = p->next;
        }
    }
}
```

Do not advance `p` after a deletion: the new `p->next` may also be a duplicate.

**Key ideas**

- A list is a head pointer plus nodes; the last `next` is NULL.
- `Node **` when the head can change; pointer-to-pointer for deletion.
- Save `next` before `free`.
- Insert: link the new node first, then the predecessor.
- Array for indexing, list for insertion/deletion.
- Test empty/one/two/head/tail cases.

**Traps**

- Forgetting to update the caller's head (pass `Node **`).
- Deleting while traversing without the pointer-to-pointer trick.
- Losing the rest of the list on insert.
- Cycles from linking a node that is already in the list.


---


## Task details

### t01 — Build a list

**File:** `work/t01.c`

Read integers until EOF. Push each at the **front** of a singly linked list.
Print the list values separated by spaces (omit the line if empty), then
`len=<count>`. Free the list.

### t02 — Delete all occurrences

**File:** `work/t02.c`

Read `n`, then `n` integers, then `k`. Delete every node whose value is
`k` (one traversal, relink, free). Print the remaining values separated by
spaces (omit the line if empty), then `len=<count>`.

### t03 — Sorted insert

**File:** `work/t03.c`

Read `n`, then `n` integers. Insert each into a sorted singly linked list
(duplicates allowed) and print the list values separated by spaces.

### t04 — Reverse a list

**File:** `work/t04.c`

Read `n`, then `n` integers into a singly linked list. Reverse the list
iteratively by relinking the nodes (do not allocate new nodes) and print the
values separated by spaces.

### t05 — Merge two sorted lists

**File:** `work/t05.c`

Read two sorted lists: `n1`, `n1` values, `n2`, `n2` values. Merge them
by relinking nodes (no new nodes) and print the merged values separated by
spaces.

