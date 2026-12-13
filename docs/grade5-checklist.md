# Grade 5 checklist

A 5 is not "I know the syntax". It is: correct on edge cases, no warnings, no
leaks, and able to explain why. Tick a box only if you can do it **from a blank
file, without notes**.

## C core

- [ ] Write any loop/condition from a problem statement without hesitation.
- [ ] Explain integer division, modulo with negatives, overflow, and
  signed/unsigned conversions.
- [ ] Use `printf`/`scanf` correctly, including `%zu`, `%lld`, `%lf`, width
  limits, and return values.
- [ ] Use `fgets` + newline stripping + `sscanf`/`strtol` for robust input.
- [ ] Write functions with prototypes, `const` parameters, and clear contracts.
- [ ] Explain value vs pointer parameters and when each is right.

## Arrays and algorithms

- [ ] Sum, count, min/max, average, decision, linear search, binary search.
- [ ] Reverse, rotate (triple reverse), merge two sorted arrays, unique,
  histogram, prefix sums.
- [ ] 2D arrays: row-major layout, transpose, multiply, correct parameter types.
- [ ] State and check loop invariants.

## Structs and data modelling

- [ ] Define/init/assign structs, arrays of structs, pointers to structs.
- [ ] `typedef`, nested structs, enums, tagged unions.
- [ ] Explain padding/`sizeof` and why `memcmp` on structs is wrong.
- [ ] Sort an array of structs with `qsort` and a total-order comparator.

## Bits

- [ ] Two's complement, ranges, unsigned wrap, signed UB.
- [ ] Masks: set/clear/toggle/test; `x & (x-1)`; popcount; power of two.
- [ ] Shifts: widths, UB cases, `1u`.
- [ ] Bitfields vs masks; endianness and why binary structs are not portable.

## Pointers and strings

- [ ] Address/dereference, `NULL`, pointer arithmetic, one-past-end.
- [ ] Array/pointer decay; `sizeof` differences; pointer-to-pointer.
- [ ] `const` placements and string literals.
- [ ] Implement `strlen`, `strcpy`, `strcat`, `strcmp`, `strchr`, `strstr`
  yourself, with unsigned byte comparisons.
- [ ] Avoid buffer overflows; use `snprintf`; handle `strncpy` termination.
- [ ] `strtok` limitations; write a splitter that preserves empty fields.

## Dynamic memory

- [ ] `malloc/calloc/realloc/free`, failure handling, `sizeof *p`.
- [ ] Vector with length/capacity, amortized growth, shrink.
- [ ] 2D arrays both layouts; free order.
- [ ] Deep copy; ownership rules; no leaks/double free/UAF.
- [ ] `realloc` failure pattern; integer overflow in size computations.
- [ ] Clean under `debugmalloc` and/or ASan.

## Files and modules

- [ ] Text vs binary, modes, `fgets`/`fprintf`/`fwrite`/`fread`.
- [ ] Check read calls, not `feof`.
- [ ] CSV/line parsing with clear error handling.
- [ ] Rewrite via temporary file + rename.
- [ ] Headers, guards, `static`, `extern`, multi-file build, Makefile.
- [ ] Pass streams (`FILE *`) to functions; keep I/O at the edges.

## Recursion and algorithms

- [ ] Base case, progress, combination; stack depth.
- [ ] Factorial, Fibonacci (naive vs memo/iterative), GCD, Hanoi, permutations,
  subsets, backtracking (maze, n-queens).
- [ ] Bubble/selection/insertion/shell/merge/quick, `qsort`, `bsearch`,
  lower/upper bound, stability, complexity.

## Data structures

- [ ] Singly/doubly linked lists: push, traverse, search, delete (pointer to
  pointer), reverse, merge, free; empty/one/two-node cases.
- [ ] BST: insert, search, min/max, delete (3 cases), 4 traversals, height,
  count, leaves, validate with ranges, free.
- [ ] Hash table: hash function, chaining, resize/load factor, delete, free;
  open addressing + tombstones.
- [ ] Graphs: adjacency list, BFS (shortest unweighted), DFS, components,
  grid BFS, path reconstruction. Dijkstra idea for weighted graphs.

## Parsing

- [ ] Design a state table before coding.
- [ ] Implement with `enum` + `switch`, handle end-of-input and errors.
- [ ] Numbers, dates/times, comments (with strings/escapes), quoted CSV,
  command tokenizer.
- [ ] Read a regex and draw its automaton; know the regex/DFA equivalence.

## Engineering

- [ ] Write a spec: input/output/errors/examples.
- [ ] Test empty/one/boundary/invalid/large; regression test per bug.
- [ ] Debug with GDB/IDE breakpoints, `strace`-free printf probing, ASan.
- [ ] Complexity: count loops, state best/average/worst, choose structures.
- [ ] Style: names, short functions, guard clauses, no globals, no dead code,
  comments that explain why.
- [ ] Compile with zero warnings; explain every warning you suppress.

## Extras that push 4 → 5

- [ ] `qsort`/`bsearch` with correct comparators for ints, doubles, strings,
  structs, and multi-key orders.
- [ ] Function pointers, callbacks, dispatch tables, generic `void *` code.
- [ ] Hash table implementation, not just use.
- [ ] Graphs/BFS beyond the lecture (the flagship needs it).
- [ ] Makefile and multi-file project layout.
- [ ] Testing and memory tooling as part of the workflow.
- [ ] A complete project with persistence, validation, and a clean README.

## Exam performance

- [ ] 90-minute mock exam completed with a compiling, tested solution.
- [ ] Can write the standard skeletons from memory in under 2 minutes each:
  vector push, list delete, BST insert/traverse, file read loop, FSM switch,
  qsort comparator.
- [ ] Can find an off-by-one by checking the interval invariant, not by random
  edits.
- [ ] Can explain the complexity of everything you wrote.

## The 5 test

Without notes, in 90 minutes:

1. Read unknown `name;score` lines into a dynamic array, print the top 5 with
   tie-breaks, free everything.
2. Implement a linked list with sorted insert, delete-all, reverse; no leaks.
3. Implement BST insert, in-order, height, free.
4. Validate `YYYY-MM-DD HH:MM` with a state machine.
5. Implement `my_strstr` and a quoted-CSV splitter.
6. State the complexity of each function.

If all six are correct and clean, you are at 5 level.
