# Week 04 — Number representation and bit operations

> Part 04 of the Prog 1 repo. Previous week: see `../week03-*` (if any).
> Next week: see the folder list.

**Goal:** Understand two's complement, masks, flags and shifts. This is where KZH 4 lives.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--print-binary) | Print binary | `tests/t01` |
| [t02](#t02--population-count) | Population count | `tests/t02` |
| [t03](#t03--bit-edit) | Bit edit | `tests/t03` |
| [t04](#t04--powers-of-two) | Powers of two | `tests/t04` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week04-numbers-and-bits
# or one task:
python tools/check.py weeks/week04-numbers-and-bits --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 10. Bits and number representation

### 10.1 Bases

| Base | Prefix | Digits | Example |
|---|---|---|---|
| 10 | none | 0–9 | `123` |
| 16 | `0x` | 0–9 a–f | `0x7B` |
| 8 | `0` | 0–7 | `0173` |
| 2 | none in C17 | 0–1 | `0b1111011` only as a GCC extension |

Convert by repeated division:

```c
void print_base(unsigned n, unsigned base) {
    static const char digits[] = "0123456789ABCDEF";
    char buf[64];
    int i = 0;
    if (n == 0) buf[i++] = '0';
    while (n > 0) {
        buf[i++] = digits[n % base];
        n /= base;
    }
    while (i > 0) putchar(buf[--i]);
}
```

`printf("%x", n)` does it for hex; `%o` for octal. There is no `%b` in standard
C.

### 10.2 Unsigned representation

An N-bit unsigned integer stores values `0 .. 2^N - 1` in plain binary. The
bits are the value.

### 10.3 Two's complement (signed)

On all modern platforms, signed integers use two's complement:

- The top bit has weight `-2^(N-1)`.
- Range: `-2^(N-1) .. 2^(N-1)-1`.
- To negate: invert all bits and add 1.
- `-1` is all ones; `INT_MIN` is `1000...0`.
- `INT_MIN` has no positive counterpart; `-INT_MIN` is UB.

```c
int8_t x = -1;      /* 11111111 */
int8_t y = -128;    /* 10000000 */
```

### 10.4 Bitwise operators

| Op | Name | Example | Result (4-bit) |
|---|---|---|---|
| `&` | AND | `1100 & 1010` | `1000` |
| `\|` | OR | `1100 \| 1010` | `1110` |
| `^` | XOR | `1100 ^ 1010` | `0110` |
| `~` | NOT | `~1100` | `0011` |
| `<<` | left shift | `0011 << 1` | `0110` |
| `>>` | right shift | `1100 >> 1` | `0110` (logical) / `1110` (arithmetic) |

Shifts:

- `x << n` multiplies by `2^n` for unsigned (and for signed when no overflow,
  but overflow is UB). Shifting into or past the sign bit of a signed value is
  UB.
- `x >> n` divides by `2^n` for unsigned. For signed negative values, the
  result is implementation-defined (arithmetic shift on all common compilers).
- Shifting by a negative count or by `>=` the type width is UB.
- Use `1u << n` for masks; `1 << 31` is UB for 32-bit `int`.

### 10.5 Masks

A mask is an integer with 1s at the positions you care about.

```c
#define BIT(n) (1u << (n))

unsigned flags = 0;

flags |= BIT(3);            /* set bit 3 */
flags &= ~BIT(3);           /* clear bit 3 */
flags ^= BIT(3);            /* toggle bit 3 */
int is_set = (flags & BIT(3)) != 0;   /* test bit 3 */

unsigned low4 = flags & 0xFu;          /* extract low 4 bits */
unsigned high = (flags >> 4) & 0xFu;   /* extract next 4 bits */
```

Always parenthesize mask macros: `flags & BIT(3)` expands to
`flags & (1u << (3))`. Without parentheses, `BIT(3) + 1` or `~BIT(3)` breaks.

### 10.6 Counting bits

```c
int popcount(unsigned x) {
    int c = 0;
    while (x) {
        x &= x - 1;      /* clears the lowest set bit */
        ++c;
    }
    return c;
}
```

`x & (x - 1)` clears the lowest set bit; `x & -x` isolates it (for unsigned).
`x & 1` tests parity.

```c
bool is_power_of_two(unsigned x) {
    return x != 0 && (x & (x - 1)) == 0;
}
```

### 10.7 Printing binary

```c
void print_binary(unsigned x, int width) {
    for (int i = width - 1; i >= 0; --i)
        putchar((x >> i) & 1u ? '1' : '0');
    putchar('\n');
}
```

Check `width <= (int)(sizeof x * 8)`; shifting by the width is UB.

### 10.8 Bit flags for sets

For up to 64 items, a `uint64_t` is a set:

```c
#include <stdint.h>

typedef uint64_t Set;

static inline Set set_add(Set s, int i)    { return s | (UINT64_C(1) << i); }
static inline Set set_remove(Set s, int i) { return s & ~(UINT64_C(1) << i); }
static inline bool set_has(Set s, int i)   { return (s >> i) & 1u; }
static inline Set set_union(Set a, Set b)  { return a | b; }
static inline Set set_intersect(Set a, Set b) { return a & b; }
static inline int set_count(Set s)         { /* popcount */ }
```

This is exactly how the flagship stores "which lines serve this station". With
more than 64 items, use an array of words or a hash set.

`UINT64_C(1)` is a portable 64-bit constant macro from `<stdint.h>`; on most
platforms `1ull` also works.

### 10.9 XOR swap and friends

```c
a ^= b; b ^= a; a ^= b;    /* swaps a and b if they are distinct objects */
```

Do not use it: it is slower than a temporary on modern CPUs, unreadable, and
wrong if `&a == &b` (sets both to zero). This is a classic exam trick question,
not a technique.

Other classics:

- `x ^ x == 0`, `x ^ 0 == x`.
- `~x == -x - 1` (two's complement).
- `x << 1` is `x * 2`; `x >> 1` is `x / 2` for non-negative values.
- `n & 1` is odd; `n % 2` is the same.

### 10.10 Bitfields vs masks

Bitfields:

```c
struct {
    unsigned ready : 1;
    unsigned mode  : 3;
} f;
f.mode = 5;
```

Masks:

```c
unsigned f = 0;
f |= 1u << 0;                 /* ready */
f = (f & ~(7u << 1)) | (5u << 1);   /* mode = 5 */
```

Masks are portable, explicit, and work with files and protocols. Prefer them
unless the task explicitly asks for bitfields. If you use bitfields, document
the layout assumptions and never serialize them directly.

### 10.11 Endianness

A 32-bit value `0x11223344` in memory:

```
little endian: 44 33 22 11   (x86, ARM default)
big endian:    11 22 33 44   (network byte order)
```

If you `fwrite` an `int` and read it on another machine, you get garbage.
Text files avoid this. Binary formats specify byte order explicitly. The course
runs on one machine, so this matters mostly for the exam's "why is binary file
not portable" question.

**Key ideas**

- Unsigned wraps modulo 2^N; signed overflow is UB.
- Masks: set `|=`, clear `&= ~`, toggle `^=`, test `&`.
- `x & (x-1)` clears the lowest set bit.
- Shifts by negative or >= width are UB; use `1u`.
- Bitfields and struct layout are implementation-defined; masks are portable.

**Traps**

- `1 << 31` (signed UB) instead of `1u << 31`.
- `~mask` on a signed value then using it as a mask (sign extension); use
  unsigned.
- Assuming `char` is 8 bits (it is, in practice) or signed.
- Forgetting that `^` is XOR, not exponentiation.


---


## Task details

### t01 — Print binary

**File:** `work/t01.c`

Read an unsigned integer `x` and a width `width` (`1..32`). Print `x` in
binary using exactly `width` bits, most significant bit first, then a newline.

### t02 — Population count

**File:** `work/t02.c`

Read unsigned integers until EOF. For each, print `<value> <number of 1 bits>`.

### t03 — Bit edit

**File:** `work/t03.c`

Read `x n op` where `op` is `set`, `clear`, `toggle` or `test`.
Bit `n` is 0-based (`0..31`). Print the resulting value, or `0`/`1` for `test`.

### t04 — Powers of two

**File:** `work/t04.c`

Read unsigned integers until EOF. For each print `yes` if it is a power of
two, otherwise `no`. Zero is not a power of two.

