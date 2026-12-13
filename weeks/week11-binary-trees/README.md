# Week 11 — Binary trees

> Part 11 of the Prog 1 repo. Previous week: see `../week10-*` (if any).
> Next week: see the folder list.

**Goal:** BST insert/search/delete, traversals, height, and validation.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--bst-traversals) | BST traversals | `tests/t01` |
| [t02](#t02--tree-statistics) | Tree statistics | `tests/t02` |
| [t03](#t03--min-and-max) | Min and max | `tests/t03` |
| [t04](#t04--delete-a-bst-node) | Delete a BST node | `tests/t04` |
| [t05](#t05--level-order) | Level order | `tests/t05` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week11-binary-trees
# or one task:
python tools/check.py weeks/week11-binary-trees --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 19. Binary trees

### 19.1 Nodes and the BST property

A binary tree node has a value and two children:

```c
typedef struct TreeNode {
    int key;
    struct TreeNode *left;
    struct TreeNode *right;
} TreeNode;
```

A **binary search tree (BST)** maintains:

> for every node, all keys in the left subtree are smaller, all keys in the
> right subtree are larger.

Equal keys are either rejected or stored with a count; pick a rule and keep it.

```
        8
       / \
      3   10
     / \    \
    1   6    14
       / \   /
      4   7 13
```

In-order traversal yields sorted order: 1 3 4 6 7 8 10 13 14.

### 19.2 Insert

Recursive, with clean allocation-failure reporting. The `TreeNode **` parameter
points to the link that must be updated (the root pointer or a child field):

```c
static bool bst_insert_rec(TreeNode **link, int key) {
    if (*link == NULL) {
        TreeNode *n = malloc(sizeof *n);
        if (n == NULL) return false;          /* tree unchanged */
        n->key = key;
        n->left = n->right = NULL;
        *link = n;
        return true;
    }
    if (key < (*link)->key)
        return bst_insert_rec(&(*link)->left, key);
    if (key > (*link)->key)
        return bst_insert_rec(&(*link)->right, key);
    return true;                              /* duplicate: ignore */
}

bool bst_insert(TreeNode **root, int key) {
    return bst_insert_rec(root, key);
}
```

Call: `bst_insert(&root, key);`. If it returns `false`, nothing was modified.

Iterative alternative (no recursion, same semantics):

```c
bool bst_insert_iter(TreeNode **rootp, int key) {
    while (*rootp != NULL) {
        if (key == (*rootp)->key) return true;      /* already present */
        rootp = (key < (*rootp)->key) ? &(*rootp)->left : &(*rootp)->right;
    }
    TreeNode *n = malloc(sizeof *n);
    if (n == NULL) return false;
    n->key = key;
    n->left = n->right = NULL;
    *rootp = n;
    return true;
}
```

Both versions are O(height). The iterative one cannot overflow the stack on a
degenerate tree. Learn both; use one of these in real code. Do **not** write a
version that returns the new subtree root and assigns it to the child: on
allocation failure it would replace the subtree with `NULL` and lose data.

### 19.3 Search

```c
TreeNode *bst_find(TreeNode *root, int key) {
    while (root != NULL) {
        if (key < root->key) root = root->left;
        else if (key > root->key) root = root->right;
        else return root;
    }
    return NULL;
}
```

O(height). Balanced: O(log n). Degenerate (insert sorted data): O(n).

### 19.4 Min, max

```c
TreeNode *bst_min(TreeNode *root) {
    if (root == NULL) return NULL;
    while (root->left != NULL) root = root->left;
    return root;
}

TreeNode *bst_max(TreeNode *root) {
    if (root == NULL) return NULL;
    while (root->right != NULL) root = root->right;
    return root;
}
```

### 19.5 Traversals

```c
void inorder(const TreeNode *root) {
    if (root == NULL) return;
    inorder(root->left);
    printf("%d ", root->key);
    inorder(root->right);
}

void preorder(const TreeNode *root) {
    if (root == NULL) return;
    printf("%d ", root->key);
    preorder(root->left);
    preorder(root->right);
}

void postorder(const TreeNode *root) {
    if (root == NULL) return;
    postorder(root->left);
    postorder(root->right);
    printf("%d ", root->key);
}
```

- **In-order**: sorted order for a BST; used for validation and output.
- **Pre-order**: root first; used to copy/serialize a tree.
- **Post-order**: children first; used to free a tree and evaluate expression
  trees.

**Level-order** (breadth-first) needs a queue:

```c
void level_order(const TreeNode *root) {
    if (root == NULL) return;
    size_t cap = 16, head = 0, tail = 0;
    const TreeNode **q = malloc(cap * sizeof *q);
    if (!q) return;
    q[tail++] = root;
    while (head < tail) {
        const TreeNode *n = q[head++];
        printf("%d ", n->key);
        const TreeNode *children[2] = {n->left, n->right};
        for (int k = 0; k < 2; ++k) {
            if (children[k] == NULL) continue;
            if (tail == cap) {
                size_t nc = cap * 2;
                const TreeNode **p = realloc(q, nc * sizeof *p);
                if (p == NULL) { free(q); return; }
                q = p;
                cap = nc;
            }
            q[tail++] = children[k];
        }
    }
    free(q);
}
```

Each node is enqueued once, so the queue never holds more than `n` pointers;
the doubling is defensive. Alternatively use the list-based queue from chapter
18.

### 19.6 Height, count, leaves

```c
int tree_height(const TreeNode *root) {
    if (root == NULL) return 0;
    int l = tree_height(root->left);
    int r = tree_height(root->right);
    return 1 + (l > r ? l : r);
}

size_t tree_count(const TreeNode *root) {
    if (root == NULL) return 0;
    return 1 + tree_count(root->left) + tree_count(root->right);
}

size_t tree_leaves(const TreeNode *root) {
    if (root == NULL) return 0;
    if (root->left == NULL && root->right == NULL) return 1;
    return tree_leaves(root->left) + tree_leaves(root->right);
}
```

Height is the number of nodes on the longest root-to-leaf path; some
definitions use edges (so an empty tree has height -1). State your definition.

These are O(n); a balanced tree is O(log n) per search but O(n) to compute
height.

### 19.7 Delete

Three cases:

1. No left child: return right child.
2. No right child: return left child.
3. Two children: replace the key with the in-order successor (minimum of the
   right subtree), then delete the successor.

```c
TreeNode *bst_delete(TreeNode *root, int key) {
    if (root == NULL) return NULL;

    if (key < root->key) {
        root->left = bst_delete(root->left, key);
        return root;
    }
    if (key > root->key) {
        root->right = bst_delete(root->right, key);
        return root;
    }

    /* found */
    if (root->left == NULL) {
        TreeNode *right = root->right;
        free(root);
        return right;
    }
    if (root->right == NULL) {
        TreeNode *left = root->left;
        free(root);
        return left;
    }

    TreeNode *succ = root->right;
    while (succ->left != NULL) succ = succ->left;
    root->key = succ->key;
    root->right = bst_delete(root->right, succ->key);
    return root;
}
```

Alternative: replace with the in-order predecessor (max of left subtree). Both
are correct; be consistent.

### 19.8 Free

```c
void tree_free(TreeNode *root) {
    if (root == NULL) return;
    tree_free(root->left);
    tree_free(root->right);
    free(root);
}
```

Post-order: free children before the parent. A pre-order free would use the
children after freeing the parent.

### 19.9 Validation

A common mistake: checking only `left->key < root->key` and
`right->key > root->key`. This fails for deeper violations. Pass down the
allowed range:

```c
static bool validate(const TreeNode *root, const int *min, const int *max) {
    if (root == NULL) return true;
    if (min && root->key <= *min) return false;
    if (max && root->key >= *max) return false;
    return validate(root->left, min, &root->key) &&
           validate(root->right, &root->key, max);
}

bool bst_valid(const TreeNode *root) {
    return validate(root, NULL, NULL);
}
```

Duplicates are rejected here; adjust comparisons if you allow them.

### 19.10 Building a balanced tree from a sorted array

```c
static TreeNode *build_balanced(const int *a, size_t lo, size_t hi) {
    if (lo >= hi) return NULL;
    size_t mid = lo + (hi - lo) / 2;
    TreeNode *n = malloc(sizeof *n);
    if (!n) return NULL;
    n->key = a[mid];
    n->left = build_balanced(a, lo, mid);
    n->right = build_balanced(a, mid + 1, hi);
    return n;
}
```

Height is ceil(log2(n+1)), the best possible for a BST built from those keys.
Inserting sorted data one by one into a naive BST gives a chain of height n.

### 19.11 Balance

A tree is balanced if, for every node, the heights of the left and right
subtrees differ by at most 1 (AVL definition). Checking:

```c
int check_height(const TreeNode *root, bool *ok) {
    if (root == NULL) return 0;
    int l = check_height(root->left, ok);
    int r = check_height(root->right, ok);
    if (l - r > 1 || r - l > 1) *ok = false;
    return 1 + (l > r ? l : r);
}
```

Naive height computations inside a balance check are O(n^2); the version above
is O(n).

Self-balancing trees (AVL, red-black) rotate on insert/delete to keep height
O(log n). The course explains the idea; implementing rotations is optional
unless the task asks. A balanced BST is not required for correctness, only for
performance.

### 19.12 Tree sort

In-order traversal of a BST outputs sorted data. Insert n elements (O(n log n)
average, O(n^2) worst), traverse (O(n)). For random data this is a valid sort;
for sorted input it degenerates. `qsort` is simpler and faster.

### 19.13 Expression trees

An expression tree stores operators in internal nodes and numbers in leaves.
Build from postfix with a stack:

```c
typedef struct Expr {
    char op;                 /* '+', '-', '*', '/' or '\0' for a number */
    int value;
    struct Expr *left, *right;
} Expr;

Expr *parse_postfix(const char *s) {
    /* tokenize; push leaves; on operator pop two, push node */
}
```

Evaluate:

```c
int eval(const Expr *e) {
    if (e->op == '\0') return e->value;
    int a = eval(e->left);
    int b = eval(e->right);
    switch (e->op) {
        case '+': return a + b;
        case '-': return a - b;
        case '*': return a * b;
        case '/': return b != 0 ? a / b : 0;   /* handle division by zero */
        default:  return 0;
    }
}
```

Free with post-order. This is a favorite exam task: parse, print in-order with
parentheses, evaluate, free.

### 19.14 BST vs sorted array vs hash

| Operation | Sorted array | BST (balanced) | Hash table |
|---|---|---|---|
| Search | O(log n) | O(log n) | O(1) average |
| Insert/delete | O(n) | O(log n) | O(1) average |
| Sorted iteration | O(n) | O(n) | O(n log n) to sort |
| Range query | O(log n + k) | O(log n + k) | poor |
| Worst case | O(log n) | O(n) unbalanced | O(n) |

Use a BST when you need order and dynamic updates; a hash table for pure
lookup; a sorted array for static data.

**Key ideas**

- BST property: left < node < right, recursively.
- In-order = sorted; pre-order = copy/serialize; post-order = free/evaluate.
- Insert/search are O(height); degenerate trees are O(n).
- Delete with two children: replace by successor, then delete.
- Validate with ranges, not just parent-child comparisons.

**Traps**

- Using `root->left->key` without checking NULL.
- Returning from insert without assigning the new subtree.
- Freeing a node before its children.
- Assuming a BST is balanced.
- Duplicate handling inconsistent between insert and search.


---


## Task details

### t01 — BST traversals

**File:** `work/t01.c`

Read `n`, then `n` keys. Insert them into a BST (ignore duplicates).
Print three lines: in-order, pre-order, post-order, values separated by spaces.

### t02 — Tree statistics

**File:** `work/t02.c`

Read `n`, then `n` keys into a BST. Print one line:
`count=<nodes> height=<height in nodes> leaves=<leaves>`.

### t03 — Min and max

**File:** `work/t03.c`

Read `n`, then `n` keys into a BST. Print `min=<key> max=<key>`.

### t04 — Delete a BST node

**File:** `work/t04.c`

Read `n`, then `n` keys into a BST, then a key `k`. Delete `k` (all three
cases must work) and print the in-order traversal.

### t05 — Level order

**File:** `work/t05.c`

Read `n`, then `n` keys into a BST. Print the tree level by level, one
level per line, values separated by spaces. Use a queue.

