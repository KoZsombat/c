# P4 — Maze

**After chapters 13, 16, 23 (week 13).**

`./maze <maze.txt>`

## Input

First line: `rows cols` (1..200 each). Then exactly `rows` lines of exactly
`cols` characters:

- `.` free
- `#` wall
- `S` start (exactly one)
- `E` exit (exactly one)

No trailing spaces. Invalid dimensions, characters, or counts: message to
stderr, exit 1.

## Output

```text
steps: <N>
<grid with the shortest path marked by '*'>
```

`N` is the number of moves (4-directional). The start and exit remain `S` and
`E`. If no path: `no path`.

The path must be a shortest path (BFS). If several shortest paths exist, any
of them is accepted; the step count must be minimal.

## Example

```text
in:
5 7
#######
#S....#
#.###.#
#...#E#
#######

out:
steps: 6
#######
#S****#
#.###*#
#***#E#
#######
```

## Work and tests

Put all sources in `work/` (one or more `.c` files; the checker builds
`work/*.c` together). Run:

```sh
python tools/check.py projects/p4-maze
```

Missing sources are reported as "not attempted"; a project is done when every
case passes and the compiler prints no warnings. Keep the program free of
`debugmalloc` reports.

## Milestones

1. Parse and validate; print the grid unchanged.
2. BFS distances; print `steps` only.
3. Parent array + path reconstruction; mark the grid.
4. Free all allocations; test no-path, 1x1, start == exit, and a 200x200 maze.

## Acceptance

- No path → `no path`, exit 0.
- Start adjacent to exit → `steps: 1`.
- A maze with multiple shortest paths → minimal step count.
- Malformed grid → exit 1.
- 200x200 open grid → completes quickly, no leak.

---

# Flagship

See `FLAGSHIP-MINIMETRO.md`. It assumes P1–P4 and all chapters. Do not start it
before P3 is finished; P4 (maze/BFS) can be done in parallel with the flagship's
first milestone, but its BFS skills are required for routing.
