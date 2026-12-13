# Flagship — MINIMETRO

A console network manager and journey planner for a metro/bus network. This is
the capstone: it uses dynamic arrays, strings, files, a hash table, a BST, a
linked list, sorting, BFS, a state-space search, and a command parser.

Read the whole spec before coding. Build it milestone by milestone.

---

## 1. Invocation

```text
./minimetro [network-file] [script-file]
```

- `network-file` defaults to `network.txt`.
- `script-file` defaults to stdin. A script is a sequence of commands, one per
  line, exactly as if typed.
- `-` as a file name means stdin.
- Load failure (missing/unreadable/malformed network):
  `error: <file>:<line>: <message>` to `stderr`, exit 1.
- EOF ends the session with exit 0.

The program must work with redirected stdin and with a terminal. No prompts are
printed; the command output is the only stdout.

## Work and tests

Put all sources in `work/` (any number of `.c` files; `suite.txt` builds them
together). Run:

```sh
python tools/check.py projects/flagship
```

The checker copies `data/` into each run directory, so the tests invoke the
program with `network_small.txt` as the first argument and the command script
on stdin. Expected outputs are in `tests/main/`.

`data/network.txt` is the larger demo network for manual play; the tests use
`data/network_small.txt` so the expected routes stay readable.

---

## 2. Network file format

One entry per line:

```text
LINE <id>;<display name>;<station>;<station>;...
```

- `#` at the start of a line: comment. Blank lines ignored.
- `<id>`: 1..15 characters, no `;`, no whitespace.
- `<display name>`: 1..63 characters, no `;`.
- Stations: 2..100 per line, each 1..63 characters, no `;` or `|`; surrounding
  spaces are trimmed and the result must be non-empty.
- A station name identifies a station globally. The same name on two lines is
  a transfer.
- A line may not contain the same station twice.
- Duplicate line ids are an error.
- Limits: at most 64 lines, at most 10,000 distinct stations.
- Any violation is a load error with the file line number.

Example (`data/network_small.txt`):

```text
# id;name;stations...
LINE M1;Red Line;A;B;C;D
LINE M2;Blue Line;C;E;F
LINE M3;Green Line;D;F;G
```

---

## 3. Data model

Required structures (this is graded):

| Entity | Representation |
|---|---|
| Station | `char name[64]`, `uint64_t line_mask`, dynamic array of line indexes (or derive from mask) |
| Line | `char id[16]`, `char name[64]`, dynamic array of station indexes, length |
| Network | dynamic array of lines, dynamic array of stations |
| Station lookup | hash table `name -> station index` (open addressing or chaining) |
| Prefix search | BST keyed by station name, storing station indexes |
| Favorites | singly linked list of `{from, to}` pairs, loaded/saved from `favorites.txt` |
| Route | BFS/DP over states `(station, line)` |

The `line_mask` is a bitset of the lines serving the station (`1u << line
index`). It makes `info`, `top`, and transfer checks O(1) per station.

Everything is allocated and freed by you. No fixed-size global arrays except
small limits (name buffers). Run clean under debugmalloc/ASan.

---

## 4. Commands

Commands are case-sensitive, lowercase. Arguments are separated by spaces,
except `find` and `fav add`, which use `|` because station names contain
spaces. Leading/trailing whitespace is ignored. Blank lines are ignored.

### `lines`

For each line in load order:

```text
<id>: <name> (<n> stops) <first> -> <last>
```

`<n> stops` is the number of stations on the line. Example:

```text
M1: Red Line (4 stops) A -> D
```

### `stations`

All stations, sorted by name (byte order, `strcmp`):

```text
<name> (<id1>,<id2>,...)
```

Line ids in load order. Example:

```text
C (M1,M2)
```

### `stations <line-id>`

Stations of that line in travel order, one per line, no decorations.
Unknown line: `error: unknown line '<id>'` to stderr.

### `info <station>`

```text
<name>
lines: <id1>,<id2>,...
neighbors: <n1>,<n2>,...
```

- `lines` in load order.
- `neighbors`: all distinct stations adjacent on any serving line, sorted by
  name.
- Unknown station: `error: unknown station '<name>'` to stderr.

### `near <station>`

The neighbors, one per line, sorted, no header. Same set as `info`'s
`neighbors`.

### `find <from>|<to>`

Find a route minimizing **stops** first, then **transfers**. A stop is one edge
between consecutive stations. A transfer is a change of line at the same
station. If `from == to`, print a zero-stop route.

Output:

```text
route: <from> -> <to>
stops: <N>
transfers: <T>
<line-id>: <station> -> <station>
...
```

One segment per line used, in travel order. `T = number of segments - 1`.
Segments start at `from`, end at `to`, and consecutive segments meet at the
transfer station. A single-segment route has `transfers: 0`.

If either station is unknown:

```text
error: unknown station '<name>'
```

If no route exists:

```text
no route
```

Determinism: if several optimal routes exist, any is accepted, but the
reported `stops` and `transfers` must be minimal. (Make your own choice
deterministic; document it.)

### `top [n]`

Top `n` stations by number of distinct lines, ties by name ascending. `n`
defaults to 10, valid range 1..100. Output:

```text
1. <name> (<k> lines)
2. ...
```

Bad argument: `error: bad argument` to stderr.

### `prefix <p>`

All stations whose name starts with `p`, sorted by name, one per line. `p`
must be non-empty. Empty: `error: bad argument`.

### `stats`

```text
lines: <L>
stations: <S>
transfers: <T>
average stops per line: <X.XX>
longest line: <id> (<n> stops)
```

- `T` = number of stations served by at least two lines.
- average = total stations over all lines / L, 2 decimals.
- longest: the line with the most stations; ties → first in load order.

### `add line <id>;<name>;<station>;...`

Same validation as the file (except the `LINE ` prefix). New station names are
added to the registry; existing ones are reused. New lines are appended.

```text
added <id>
```

Errors (stderr, no state change): duplicate id, fewer than 2 stations,
duplicate station within the line, limits exceeded, malformed.

### `del line <id>`

Delete the line; stations with no remaining line are removed from the registry.
Line indexes shift: rebuild `line_mask` and the station line lists afterwards.

```text
deleted <id>
```

Unknown: `error: unknown line '<id>'`.

### `save [file]`

Write the network in the input format (comments are not preserved), one `LINE`
per line, stations in travel order. Default: the file loaded at startup (or
`network.txt` if stdin was used). Print `saved <file>`. Write failure:
`error: cannot write '<file>'`, exit 1.

### `load <file>`

Replace the current network with the file's contents (same validation). On
success: `loaded <file>`. On failure: error to stderr, exit 1 (no partial
state).

### `fav add <from>|<to>`

Append a favorite (both stations must exist). Duplicates: `error: duplicate
favorite`. Output `favorite added: <from> -> <to>`. Rewrites `favorites.txt`.

### `fav list`

```text
1. <from> -> <to>
2. ...
```

Empty: print nothing.

### `fav del <index>`

1-based; remove and print `favorite deleted: <from> -> <to>`. Bad index:
`error: bad index`.

### `help`

Print a short command summary (content not graded).

### `quit`

Exit 0.

Unknown command: `error: unknown command '<first-token>'` to stderr.

---

## 5. Algorithms

### Station lookup

Hash the name (djb2 or FNV-1a), open addressing or chaining. The registry must
survive station deletions (`del line`) — rebuild it from the surviving array
rather than implementing tombstones, if that is simpler.

### Prefix search

Build a BST over station names (store the index; compare names). In-order
traversal with a prefix check yields sorted matches. Rebuild the tree after
load/add/del. Alternatively, sorted array + `lower_bound` is acceptable if you
document it; the BST is the exercise.

### Route search

Model states as `(station, line)`. From a state you can:

- ride to the previous/next station on the same line: +1 stop, same line;
- transfer to any other line serving the station: +0 stops, +1 transfer.

BFS over ride edges gives the minimum number of stops (transfers cost 0). Then
among all states at the destination station with minimal stop distance,
minimize transfers with a second pass over the BFS DAG (process states in
increasing distance; `transfers[s] = min(transfers[p] + changed_line)`).

Reconstruct the segments from the chosen parent chain, merging consecutive
edges on the same line into one segment. Count `stops` as the number of ride
edges; `transfers` as the number of line changes.

Complexity: states <= stations × lines <= 10^4 × 64; BFS is O(states + edges).
Do not precompute an adjacency matrix of stations (10^8 booleans).

### Sorting

`stations`, `top`, and `near` use `qsort`. Comparators:

- name: `strcmp` with tie-break by index for determinism;
- top: line count descending, name ascending.

---

## 6. File `favorites.txt`

One favorite per line:

```text
<from>|<to>
```

Loaded at startup if present (malformed lines: warning to stderr, skipped).
Rewritten on every `fav` mutation. If it cannot be written, print a warning
to stderr but keep running.

---

## 7. Milestones

**M0 — Skeleton and loader.**
- Parse the network file, validate every rule.
- `lines`, `stats`, `quit`.
- Free the network.
- Test: `tests/01_basic.in` matches `01_basic.out`.

**M1 — Registry and reports.**
- Hash lookup; `stations`, `stations <line>`, `info`, `near`.
- `top`, `prefix` (BST), tie-breaks.
- Test: `02_info.in`.

**M2 — Routing.**
- BFS over states; transfer minimization; segment output.
- `find` for all pairs in the small network; verify minimality by brute force
  in a test script.
- Test: `03_routes.in`.

**M3 — Mutation and persistence.**
- `add line`, `del line`, `save`, `load`; rebuild masks/indexes/tree.
- Test: `04_edit.in`; save → load round-trip; `diff` the network files.

**M4 — Favorites.**
- Linked list, `fav add/list/del`, persistence, malformed-file handling.
- Manual tests plus a leak check.

**M5 — Hardening.**
- Fuzz the command parser and the network loader with random bytes (no crash,
  no hang).
- Run debugmalloc/ASan on every scripted test.
- Write `README.md` with build and usage.
- Profile the largest allowed network; document complexity.

---

## 8. Acceptance tests

`tests/` contains scripted sessions and expected stdout for
`data/network_small.txt`. Run:

```sh
gcc -std=c17 -Wall -Wextra -Wpedantic -g -o minimetro *.c
python tests/check.py ./minimetro data/network_small.txt
```

The checker ignores trailing whitespace but not ordering or spelling.

Required manual checks:

- [ ] `find A|A` → 0 stops, 0 transfers, no segments.
- [ ] `find` between every pair; verify the stop count with an independent
      brute-force script for the small network.
- [ ] `add line` then `del line` returns `stats` to its original values.
- [ ] Save, modify, load; the restored network behaves identically.
- [ ] `fav` add/list/del; restart; favorites persist.
- [ ] 64 lines of 100 stations each loads and answers `stats` quickly.
- [ ] Every error path exits with the specified status and prints only to
      stderr.
- [ ] debugmalloc/ASan clean for the whole suite.

---

## 9. Suggested module layout

```text
minimetro/
├── main.c          argument parsing, command loop
├── network.h/.c    Network, Line, Station, load/save, validation
├── registry.h/.c   hash table, BST prefix index
├── route.h/.c      BFS/DP, segment reconstruction
├── favorites.h/.c  linked list + file persistence
├── command.h/.c    tokenizer/dispatch
├── util.h/.c       strings, dynamic arrays, error helpers
└── tests/
```

Keep `network` free of `printf`; return error codes and messages. `main`
decides how to report them. This makes the loader testable without a console.

---

## 10. Stretch goals

- Dijkstra with travel times per line (weighted graph, binary heap).
- `find ... avoid <line>` and `find ... via <station>`.
- A second criterion: minimize transfers first, then stops.
- Interactive network editor with undo (stack of operations).
- Export to Graphviz/DOT and render the network.
- Property-based tests: random networks, compare BFS with brute-force
  all-pairs shortest paths.

---

## 11. Common pitfalls

- Station names with spaces: parse commands by the first token and `|`, not by
  splitting every space.
- Line indexes change after `del line`; every mask and station line list must be
  rebuilt.
- BFS marks states, not just stations: `(A, M1)` and `(A, M2)` are different
  states.
- Transfer edges cost 0 stops but 1 transfer; naive BFS over stations alone
  cannot minimize transfers.
- Duplicate stations on a line are invalid; detect while parsing.
- Integer indexes vs `size_t` in loops; avoid underflow.
- `qsort` comparators must be total orders (tie-break explicitly).
- Rebuilding the BST after every mutation is O(n log n); that is fine at these
  limits and simpler than incremental updates.
