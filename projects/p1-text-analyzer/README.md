# P1 — Text analyzer

**After chapters 8, 12, 14 (weeks 7–9).**

`./analyzer [file]`

Reads a text file (or stdin) and prints statistics.

## Output

```text
lines: <L>
words: <W>
chars: <C>
longest: <word> (<n>)
average word length: <X.XX>
top:
<rank>. <word> <count>
...
```

- A word is a maximal run of ASCII letters (`A-Z`, `a-z`). Digits and
  punctuation separate words.
- Words are compared case-insensitively (lowercase for counting and output).
- `chars` is the number of bytes read, including whitespace and newlines.
- `longest` is the first longest word in input order; if there are no words,
  print `longest: - (0)` and `top:` followed by nothing.
- `top` lists at most 10 words, by count descending, ties alphabetically.
- `average word length` is the mean length of all word occurrences, 2 decimals.
- Words longer than 63 characters are counted with their full length for the
  average and the longest-word report, but the printed word is truncated to 63
  characters. Document this in your README.
- Missing file: `analyzer: <path>: <reason>` to stderr, exit 1.

## Example

```text
in:  "The cat and the dog."
out: lines: 1
     words: 5
     chars: 20
     longest: the (3)
     average word length: 3.00
     top:
     1. the 2
     2. and 1
     3. cat 1
     4. dog 1
```

## Work and tests

Put all sources in `work/` (one or more `.c` files; the checker builds
`work/*.c` together). Run:

```sh
python tools/check.py projects/p1-text-analyzer
```

Missing sources are reported as "not attempted"; a project is done when every
case passes and the compiler prints no warnings. Keep the program free of
`debugmalloc` reports.

## Milestones

1. Read and count lines/words/chars with `fgets`/`fgetc`.
2. Longest word and average length.
3. Frequency table with a dynamic array of `{char word[64]; int count;}`.
4. Top 10 with `qsort` and the exact tie-break.
5. Tests and debugmalloc.

## Acceptance

- Empty file: `lines: 0`, `words: 0`, `chars: 0`, `longest: - (0)`.
- One word, no newline at EOF.
- A 10,000-word file; no fixed word limit beyond the 63-character print
  truncation.
- Words with mixed case merge in the counts.
- `wc -c` agrees with `chars` on Linux; on Windows, text-mode translation may
  differ, so compare against bytes read by your own `fgetc` loop.

---
