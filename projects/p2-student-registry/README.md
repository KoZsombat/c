# P2 — Student registry

**After chapters 13–15 (weeks 8–10).**

`./registry <students.csv>`

CSV format: `id,name,score`, no header, names may contain spaces but not
commas or quotes.

## Validation

- `id`: integer > 0, unique (duplicate ids are invalid).
- `name`: non-empty after trimming, at most 63 characters.
- `score`: integer 0..100.
- Blank lines ignored.
- Invalid lines: `registry: <file>:<line>: <reason>` to `stderr`; skip the
  line; continue. Exit 0 if at least one valid record, 1 if none.
- Allocation failure: message to `stderr`, exit 1.

## Commands (stdin, one per line)

| Command | Output |
|---|---|
| `list` | all valid records, name asc, then id asc: `<id> <name> <score>` |
| `top <n>` | first `n` by score desc, name asc: `<rank>. <name> (<score>)` |
| `avg` | `average: <X.XX>` over valid scores |
| `pass` | `passed: <count> / <total>` (score >= 50) |
| `save <path>` | writes valid records as CSV, prints `saved <count>` |
| `quit` | exits 0 |

Invalid command: `error: unknown command` to stderr, continue.
`top 0` prints nothing; `n` larger than the count is clamped.

## Work and tests

Put all sources in `work/` (one or more `.c` files; the checker builds
`work/*.c` together). Run:

```sh
python tools/check.py projects/p2-student-registry
```

Missing sources are reported as "not attempted"; a project is done when every
case passes and the compiler prints no warnings. Keep the program free of
`debugmalloc` reports.

## Milestones

1. CSV loader with validation and a dynamic array.
2. `list` and `avg`.
3. `top` with `qsort` and tie-break.
4. `save` and error paths.
5. Split into `student.h/.c`, `registry.h/.c`, `main.c`; add a Makefile.

## Acceptance

- Empty file → exit 1, `error` on stderr, no crash.
- One valid row; all commands.
- Duplicate id rejected; negative score rejected; missing field rejected.
- Save then reload produces the same valid set.
- 10,000 rows: list is O(n log n), no leak.

---
