# P3 — Phonebook, three ways

**After chapters 18–20 (weeks 10–11).**

Implement the same CLI three times, behind one interface:

`./phonebook --backend array|list|tree [file]`

- `array`: dynamic array of records, linear search.
- `list`: singly linked list, linear search.
- `tree`: BST keyed by name.
- A hash table is optional; if implemented, add `hash` as a fourth backend.

Record: `name` (single token, <= 31 chars, unique) and `number`
(digits and `-`, <= 19 chars). File format: `name number` per line.

## Commands

| Command | Output |
|---|---|
| `add <name> <number>` | `added <name>`; duplicate → `error: duplicate` (stderr) |
| `find <name>` | `<name> <number>` or `not found` |
| `del <name>` | `deleted <name>` or `not found` |
| `list` | all records, name asc: `<name> <number>` |
| `load <file>` | `loaded <count>`; replaces current data |
| `save <file>` | `saved <count>` |
| `bench <n>` | inserts n synthetic records (`u000001` ...), then finds each; prints `insert: <ms> ms, find: <ms> ms` |
| `quit` | exits 0 |

Use `clock()` for `bench`; n is at most 100,000. Insert the synthetic names in
a deterministic shuffled order so the BST benchmark is not a sorted chain.

## Work and tests

Put all sources in `work/` (one or more `.c` files; the checker builds
`work/*.c` together). Run:

```sh
python tools/check.py projects/p3-phonebook
```

Missing sources are reported as "not attempted"; a project is done when every
case passes and the compiler prints no warnings. Keep the program free of
`debugmalloc` reports.

## Milestones

1. Define `Phonebook` as a set of function pointers (`add`, `find`, `del`,
   `list`, `free`) and the three implementations.
2. Array backend complete, all commands.
3. List backend with the same behavior; diff the outputs.
4. Tree backend with in-order listing and delete.
5. Benchmark; compare the three and write a short `RESULTS.md` table.

## Acceptance

- The same command script produces identical output for all backends.
- Empty phonebook: `list` prints nothing; `find` prints `not found`.
- Add/find/del/add the same name works.
- Delete the root, a leaf, and a two-child node in the tree backend.
- 100,000-record benchmark completes and frees all memory.
- No leaks in any backend.

---
