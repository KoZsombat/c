# Week 01 — Types, variables, control flow

> Part 01 of the Prog 1 repo. Previous week: see `../week00-*` (if any).
> Next week: see the folder list.

**Goal:** Write, compile and run C programs. Read input, make decisions, repeat work, and print formatted output.

## Before you start

- Read this week's lesson once. Do not memorize it.
- Write each task in `work/<id>.c` **from scratch**. No starter code.
- Run the tests (below). A task is done only when all its cases pass.
- Keep the compiler warnings at zero. Run with `debugmalloc` or ASan once the
  task involves `malloc`.

## Tasks

| ID | Task | Tests |
|---|---|---|
| [t01](#t01--sum-to-n) | Sum to n | `tests/t01` |
| [t02](#t02--fizzbuzz) | FizzBuzz | `tests/t02` |
| [t03](#t03--classify-numbers) | Classify numbers | `tests/t03` |
| [t04](#t04--digits) | Digits | `tests/t04` |

## How to check

From the repo root:

```sh
python tools/check.py weeks/week01-types-and-control
# or one task:
python tools/check.py weeks/week01-types-and-control --task t01
```

The checker compiles `work/<id>.c` with `-std=c17 -Wall -Wextra -Wpedantic`,
runs every case in `tests/<id>/`, and compares stdout exactly (trailing spaces
ignored). Missing source files are reported as "not attempted", not failures.

## Lesson

## 1. From problem to running program

### 1.1 The machine

A computer is three things:

- **CPU** — executes instructions: arithmetic, comparisons, memory loads/stores,
  jumps.
- **Memory (RAM)** — a huge array of bytes, each with an address. Everything is
  a number: integers, floating-point values, characters, instructions.
- **Peripherals** — keyboard, screen, disk, network. For this course: standard
  input, standard output, files.

A byte is 8 bits (on every platform you will use). A bit is 0 or 1. A `char` is
one byte and can hold 256 different values; an `int` is typically four bytes.
Memory is addressed by byte, not by bit.

Why binary? Because a wire is on or off. Everything else — text, images,
programs — is an agreement about how to interpret bit patterns.

### 1.2 Algorithms

An **algorithm** is a finite sequence of unambiguous steps that solves a
problem. "Finite" twice: finitely many steps written down, and finitely many
repetitions when executed. "Unambiguous" means a machine can execute it without
thinking.

Three control structures are enough for every algorithm:

1. **Sequence** — do A, then B.
2. **Selection** — if condition then A else B.
3. **Iteration** — while condition do A.

This is *structured programming*. It is why C has `if`, `for`, `while`, and
why unrestrained `goto` is discouraged.

**Pseudocode** is language-independent. Example — sum the numbers 1..n:

```
sum = 0
i = 1
while i <= n:
    sum = sum + i
    i = i + 1
return sum
```

**Flowchart**: boxes and arrows. **Structogram (Nassi–Shneiderman)**: nested
boxes. The course uses both; exams sometimes ask you to convert between them.
A flowchart can express unstructured jumps; a structogram cannot, which is a
feature.

### 1.3 Program = algorithm + data structure

The algorithm says *how*; the data structure says *what is stored and how it is
arranged*. Choosing the wrong structure makes a simple algorithm complicated
and slow:

| Problem | Bad choice | Good choice |
|---|---|---|
| Look up a name in a phone book | unsorted array, linear search | sorted array + binary search, or hash table |
| Insert at the front repeatedly | array + shifting | linked list |
| Find the smallest repeatedly | re-scan the array | sorted array / heap |
| Map station name → id | linear scan | hash table |

In this course you build the structures yourself: dynamic array, linked list,
binary search tree, hash table, graph.

### 1.4 From source to executable

Four stages:

```
main.c ──preprocess──▶ main.i ──compile──▶ main.s ──assemble──▶ main.o ──link──▶ app
```

1. **Preprocessing**: `#include` is textual insertion; `#define` is textual
   substitution; `#if` selects code. Output: a single expanded translation
   unit.
2. **Compilation**: C → assembly. Syntax and type errors appear here.
3. **Assembly**: assembly → machine code object file (`.o` / `.obj`).
4. **Linking**: combine your object files with libraries (`libc`) and resolve
   symbol references. "undefined reference" errors appear here: you declared a
   function but never defined it, or forgot to compile/link its `.c` file.

The compiler is not the enemy. Read its first error, fix it, recompile. Warnings
(`-Wall`) are errors you have not made yet.

### 1.5 Kinds of errors

| Kind | Example | Detected |
|---|---|---|
| Syntax | missing `;`, unbalanced brace | compiler |
| Type | passing `char *` where `int` is expected | compiler (often) |
| Link | declared but not defined function | linker |
| Runtime | division by zero, null dereference, out-of-bounds | maybe never |
| Logic | wrong formula, off-by-one | only by testing |

Undefined behavior (UB) is the dangerous category: the standard imposes no
requirement, so the program may "work" in a test and crash in the exam. The
classics: out-of-bounds access, use of uninitialized variables, signed integer
overflow, null pointer dereference, double free, reading past the end of a
string.

### 1.6 First program

```c
#include <stdio.h>

int main(void) {
    printf("Hello, Prog 1!\n");
    return 0;
}
```

Compile and run:

```sh
gcc -std=c17 -Wall -Wextra -Wpedantic -o hello hello.c
./hello
```

Break it deliberately: remove the semicolon; misspell `printf`; remove
`#include <stdio.h>`; change `main` to `mian`. Read each error message. You
will see these messages hundreds of times; learn their shape now.

### 1.7 Exactness

Computers do exactly what you say, not what you mean:

```c
for (int i = 1; i <= 10; ++i)
    printf("%d", i);        /* 12345678910 */
```

Missing space. The course's tea-making robot example makes the same point:
"pour water" is not an elementary instruction unless the robot knows it. Write
for a literal-minded executor.

**Key ideas**

- Memory is bytes with addresses; types are interpretations of bit patterns.
- Structured programming = sequence + selection + iteration.
- Compilation has four stages; the error text tells you which stage failed.
- "It compiled" proves only that the syntax is acceptable.

**Traps**

- Treating warnings as noise.
- Assuming uninitialized local variables are zero.
- Believing a program is correct because one test passed.


---

---

## 2. C program anatomy

### 2.1 The smallest complete program

```c
#include <stdio.h>

int main(void) {
    return 0;
}
```

- `#include <stdio.h>` — preprocessor directive; makes `printf` and `FILE`
  declarations visible.
- `int main(void)` — the entry point. It returns an `int` to the operating
  system: `0` means success, non-zero means failure. `void` means "no
  parameters"; on modern C, `int main(void)` is the correct form. `void main()`
  is not standard.
- `{ ... }` — a block; statements execute in order.
- `return 0;` — a statement, terminated by `;`.

The alternative entry point for command-line arguments:

```c
int main(int argc, char **argv) {
    /* argv[0] is the program name; argc >= 1 */
    return 0;
}
```

### 2.2 Statements, declarations, expressions

```c
int x = 3;          /* declaration with initializer */
x = x + 1;          /* expression statement (assignment) */
printf("%d\n", x);  /* expression statement (function call) */
if (x > 3) {        /* selection statement */
    x = 0;          /* statement inside a block */
}
```

A **declaration** introduces a name and a type. A **definition** allocates
storage. For variables, `int x;` is both. For functions, a declaration (the
prototype) only announces the signature; the definition provides the body.

C17 allows declarations anywhere in a block, but declarations at the top of a
function are easier to read for beginners and match older course examples.

### 2.3 Comments

```c
/* block comment: can span lines, cannot nest */

// line comment: from // to end of line (C99)
```

Comments explain **why**, not what. `i++; // increment i` is noise.
`i++; // skip the sentinel` is information.

Do not comment out dead code and leave it. Delete it; version control remembers.

### 2.4 Preprocessor

```c
#include <stdio.h>      /* system header */
#include "myheader.h"   /* your header, searched from the current directory first */

#define MAX 100         /* object-like macro: textual substitution */
#define SQUARE(x) ((x)*(x))   /* function-like macro: parenthesize everything */
```

`SQUARE(i+1)` expands to `((i+1)*(i+1))` only because of the parentheses.
`#define SQUARE(x) x*x` would expand to `i+1*i+1`. Prefer `static inline`
functions for anything nontrivial; macros are textual and have no type checking.

Conditional compilation:

```c
#define DEBUG 1
#if DEBUG
    printf("x = %d\n", x);
#endif
```

Include guards (in every `.h` file) are covered in chapter 15.

### 2.5 `printf` in one page

```c
printf("format string", arguments...);
```

| Specifier | Argument type | Example output |
|---|---|---|
| `%d` | `int` | `42`, `-7` |
| `%u` | `unsigned int` | `42` |
| `%ld` / `%lu` | `long` / `unsigned long` | |
| `%lld` / `%llu` | `long long` / `unsigned long long` | |
| `%zu` | `size_t` (from `sizeof`) | |
| `%x` / `%X` | unsigned int, hex | `2a` / `2A` |
| `%o` | unsigned int, octal | `52` |
| `%c` | `int` (a character code) | `A` |
| `%s` | `char *` (NUL-terminated) | `hello` |
| `%f` | `double` | `3.140000` |
| `%.2f` | `double`, 2 decimals | `3.14` |
| `%e` | `double`, scientific | `3.14e+00` |
| `%g` | `double`, shortest of `%f`/`%e` | `3.14` |
| `%p` | `void *` | `0000000000000000` |
| `%%` | none | `%` |

Width and flags:

```c
printf("[%5d]\n", 42);      /* [   42]  right-aligned in 5 columns */
printf("[%-5d]\n", 42);     /* [42   ]  left-aligned */
printf("[%05d]\n", 42);     /* [00042]  zero-padded */
printf("[%8.3f]\n", 3.14159); /* [   3.142] */
printf("%s\n", "hello");    /* pointer must be valid; NULL is UB */
```

`printf` returns the number of characters written or a negative value on
error. You rarely need it, but it is a valid `int` expression.

### 2.6 `main` return values and termination

```c
#include <stdlib.h>

int main(void) {
    if (problem)
        return EXIT_FAILURE;   /* 1, portable */
    return EXIT_SUCCESS;       /* 0, portable */
}
```

`exit(status)` terminates from anywhere and flushes open streams. `abort()`
terminates abnormally (no flushing, no `atexit`). On the exam, `return 0;` at
the end of `main` is enough unless the task says otherwise.

### 2.7 A complete example

```c
#include <stdio.h>

int main(void) {
    double celsius;
    printf("Temperature in Celsius: ");
    if (scanf("%lf", &celsius) != 1) {
        fprintf(stderr, "Not a number.\n");
        return 1;
    }
    double fahrenheit = celsius * 9.0 / 5.0 + 32.0;
    printf("%.1f C = %.1f F\n", celsius, fahrenheit);
    return 0;
}
```

```text
Temperature in Celsius: 100
100.0 C = 212.0 F
```

Note `9.0 / 5.0`, not `9 / 5` (which is `1`). This is the most common beginner
bug in the course.

**Key ideas**

- Program structure: includes, declarations, `main`, statements, `return`.
- `printf` formats are a contract between the specifier and the argument type.
- Whitespace is free-form; semicolons and braces are not.
- Compilation errors are read top-down; the first one is the real one.

**Traps**

- `void main()`.
- Forgetting `#include <stdio.h>` and ignoring the implicit-declaration warning.
- `9/5` instead of `9.0/5.0`.
- `%d` for `sizeof` (use `%zu`) or for `long` (use `%ld`).
- Printing a `double` with `%d`.


---

---

## 3. Types, variables, constants

### 3.1 Bits, bytes, and the integer types

| Type | Typical size | Range (typical) |
|---|---|---|
| `char` | 1 byte | -128..127 or 0..255 (implementation-defined signedness) |
| `signed char` | 1 | -128..127 |
| `unsigned char` | 1 | 0..255 |
| `short` | 2 | -32768..32767 |
| `unsigned short` | 2 | 0..65535 |
| `int` | 4 | -2147483648..2147483647 |
| `unsigned int` | 4 | 0..4294967295 |
| `long` | 4 or 8 | platform-dependent |
| `long long` | 8 | -9.2e18..9.2e18 |
| `float` | 4 | ~7 significant decimal digits |
| `double` | 8 | ~15 significant decimal digits |
| `long double` | 8/16 | platform-dependent |

Only the minimums are guaranteed: `char` = 1 byte, `short`/`int` >= 2 bytes,
`long` >= 4, `long long` >= 8, `sizeof(char) == 1` always. Never hard-code
sizes; use `sizeof`.

The standard fixed-width types (`<stdint.h>`) remove ambiguity:

```c
#include <stdint.h>
int8_t  a;   /* exactly 8 bits, signed */
uint32_t b;  /* exactly 32 bits, unsigned */
int64_t c;   /* exactly 64 bits */
```

`size_t` (from `<stddef.h>`, also via `<stdio.h>`) is the unsigned type of
`sizeof` and array lengths. Use it for sizes and indices when you use the
library; use `int` for small loops if you prefer, but be consistent.

`bool` comes from `<stdbool.h>`: `true`, `false`.

```c
#include <stdbool.h>
bool ok = true;
```

Any non-zero value is true in a condition. `bool` normalizes to 0/1 when
stored.

### 3.2 Variables

```c
int count;              /* uninitialized: indeterminate value */
int total = 0;          /* initialized */
const double pi = 3.141592653589793;
```

A local variable is **not** zero-initialized. Reading it before assignment is
undefined behavior. Global and `static` variables *are* zero-initialized.

Names: letters, digits, underscore; cannot start with a digit; case-sensitive;
cannot be a keyword. Use meaningful names: `station_count`, not `n` everywhere.
Hungarian notation (`iSzam`) is not required and not recommended in modern
code.

Declare as late as possible, and initialize at declaration:

```c
int sum = 0;
for (int i = 1; i <= n; ++i)
    sum += i;
```

`const` means "this name cannot be assigned through". It is documentation the
compiler enforces:

```c
const int max = 100;
/* max = 200;  error */
```

`#define MAX 100` vs `const int MAX = 100;`: the macro is replaced textually
with no type and no scope; the `const` variable is a real typed object. Use
`const` for values, `#define` for conditional compilation and array bounds in
old-style code.

### 3.3 Literals

```c
42          /* decimal int */
0x2A        /* hexadecimal, 42 */
052         /* octal, 42 — leading zero! */
42u         /* unsigned int */
42L         /* long */
42LL        /* long long */
3.14        /* double */
3.14f       /* float */
1e3         /* double, 1000.0 */
'A'         /* int character constant, value 65 in ASCII */
'\n'        /* newline */
'\0'        /* NUL, terminates strings */
"hello"     /* string literal: 6 bytes including '\0' */
```

**Never** write a decimal number with a leading zero: `010` is 8, not 10. This
bites people in dates and IDs.

Escape sequences: `\n` newline, `\t` tab, `\\` backslash, `\"` quote, `\'`
apostrophe, `\0` NUL, `\r` carriage return, `\b` backspace, `\f` form feed,
`\v` vertical tab, `\a` bell, `\xHH` hex byte, `\ooo` octal (1–3 digits).

Binary literals (`0b1010`) are **not** standard C17; GCC accepts them as an
extension. Use hex or write `1 << n`.

### 3.4 Integer arithmetic

```c
int a = 7, b = 2;
printf("%d\n", a / b);   /* 3  — truncates toward zero */
printf("%d\n", a % b);   /* 1  — remainder */
printf("%d\n", -7 / 2);  /* -3 (C99 and later) */
printf("%d\n", -7 % 2);  /* -1 */
```

Integer division truncates; the result of `%` has the sign of the dividend.
For "mathematical" modulo in `0..m-1`:

```c
int mod(int x, int m) {
    int r = x % m;
    return r < 0 ? r + m : r;
}
```

Divide by zero is undefined behavior (often a crash). Check before dividing.

#### Overflow

```c
int big = 2147483647;
big = big + 1;          /* signed overflow: UB */
unsigned u = 4294967295u;
u = u + 1;              /* wraps to 0: defined for unsigned */
```

Unsigned arithmetic is modulo 2^N. Signed overflow is undefined — do not rely
on wrap-around. Detect before it happens:

```c
if (a > INT_MAX - b) { /* handle overflow */ }
```

Use `long long` or `double` when the result can exceed `int`.

### 3.5 Conversions and casts

Implicit conversion happens in assignments, function calls, and mixed
expressions. The "usual arithmetic conversions" promote to a common type:

```c
int i = 3;
double d = i;             /* 3.0 */
double x = i / 2;         /* 1.0, because i/2 is integer 1 */
double y = i / 2.0;       /* 1.5 */
int t = 3.9;              /* 3, truncation toward zero */
int c = (int)3.9;         /* explicit, same result */
```

Rules of thumb:

- Integer → floating: exact for small integers, approximate for large.
- Floating → integer: truncates toward zero; out-of-range is UB.
- Signed ↔ unsigned of the same width: bit pattern preserved, value
  reinterpreted. `-1` as `unsigned` is `UINT_MAX`.
- Narrowing (e.g. `int` → `char`) keeps the low bits (implementation-defined
  for signed out-of-range).

The signed/unsigned comparison trap:

```c
unsigned u = 1;
int i = -1;
if (i < u)               /* false! i is converted to a huge unsigned */
    puts("less");
```

With `-Wall -Wextra` the compiler warns. Fix by comparing values of the same
signedness, or by casting deliberately after proving the range.

### 3.6 Floating point

```c
double x = 0.1 + 0.2;
printf("%.17f\n", x);    /* 0.30000000000000004 */
if (x == 0.3)            /* false */
    puts("equal");
```

Binary floating point cannot represent most decimal fractions exactly. Compare
with a tolerance:

```c
#include <math.h>
if (fabs(x - 0.3) < 1e-9)
    puts("close enough");
```

Never use `==` on floating-point results of arithmetic. Do not use floats for
money; use integer cents.

`printf("%f")` prints six decimals by default. `%e` is scientific. `%g`
chooses. `scanf` uses `%lf` for `double`, `%f` for `float`.

### 3.7 Scope and lifetime (first look)

```c
int global = 0;             /* static storage, zero-initialized, whole program */

void f(void) {
    int local = 1;          /* automatic storage, lives until block exits */
    static int calls = 0;   /* static storage, initialized once, keeps value */
    ++calls;
}
```

- **Block scope**: a name is visible from its declaration to the end of the
  enclosing block.
- **File scope**: globals and functions.
- **Shadowing**: an inner declaration hides an outer one. Avoid.

Chapter 7 covers functions; chapter 15 covers `static` and `extern` across
files.

**Key ideas**

- Sizes and ranges are platform-dependent; `sizeof` is the truth.
- Local variables start with garbage. Initialize.
- Signed overflow is UB; unsigned wraps.
- Integer division truncates, and `9/5` is 1.
- Floating point is approximate; never compare with `==`.

**Traps**

- Leading-zero octal literals.
- `char` signedness when storing values above 127.
- `%d` with `long long` (use `%lld`).
- Assigning a large `double` to `int`.


---

---

## 4. Expressions and operators

### 4.1 Expressions, lvalues, rvalues

An **expression** computes a value. An **lvalue** denotes an object that can be
assigned (`x`, `a[i]`, `*p`, `s.field`). An **rvalue** is just a value (`3`,
`x + 1`). `3 = x` is a compile error because `3` is not an lvalue.

Almost every operator returns a value, which is why chaining works:

```c
a = b = c = 0;      /* right-associative: a = (b = (c = 0)) */
```

### 4.2 Arithmetic

```c
+  -  *  /  %
```

Precedence: `* / %` bind tighter than `+ -`. Associativity: left to right.
Use parentheses when in doubt; they cost nothing and prevent bugs.

Compound assignment:

```c
x += 5;    /* x = x + 5 */
x -= 5;
x *= 2;
x /= 2;
x %= 7;
x <<= 1;   /* x = x << 1 */
x &= mask;
```

`i++` and `++i`:

```c
int i = 5;
int a = i++;   /* a = 5, i = 6 (post-increment) */
int b = ++i;   /* i = 7, b = 7 (pre-increment) */
```

Do not use a variable twice in one expression if one use modifies it:

```c
int i = 0;
i = i++ + ++i;   /* undefined behavior */
printf("%d %d", i++, i++);  /* undefined behavior: unsequenced */
```

Prefer `++i` in loops; it does not matter for `int`, but it matters for
iterators in C++ and costs nothing in C.

### 4.3 Relational and logical

```c
<  <=  >  >=  ==  !=
```

Result is `int` 0 or 1.

```c
&&  ||  !
```

`&&` and `||` **short-circuit**:

```c
if (p != NULL && p->value > 0)   /* safe: second operand not evaluated if p is NULL */
```

This idiom is essential. `&` and `|` are bitwise, do not short-circuit, and
have different precedence:

```c
if (x & 1)          /* odd? works, but write (x & 1) != 0 for clarity */
if (flags & FLAG_A && flags & FLAG_B)   /* && binds tighter than &, WRONG */
if ((flags & FLAG_A) && (flags & FLAG_B)) /* correct */
```

Precedence surprise: `==` binds tighter than `&`, `|`, `^`, so
`x & 1 == 0` parses as `x & (1 == 0)`. Parenthesize.

Assignment inside a condition:

```c
if (x = 0)      /* assigns 0, condition false — compiles, almost always wrong */
if (x == 0)     /* comparison */
```

Some compilers warn (`-Wparentheses`). Write `if ((x = read()) != EOF)` only
when you mean it.

### 4.4 Conditional and comma

```c
int max = (a > b) ? a : b;
```

The conditional operator is an expression and can be nested, but do not nest
more than one level; use `if`.

```c
for (i = 0, j = n - 1; i < j; ++i, --j) { /* comma in for clauses */ }
```

The comma operator evaluates left, discards the value, evaluates right, yields
the right value. Do not confuse it with the comma separating function
arguments.

### 4.5 `sizeof`, casts, address-of, dereference

```c
sizeof(int)         /* size_t, compile-time constant for types */
sizeof x            /* size of the object x */
sizeof arr          /* size of the whole array, ONLY where the array type is visible */
sizeof *p           /* size of the pointed-to type: the idiomatic malloc argument */
```

`sizeof` does not evaluate its operand (except VLAs), so `sizeof(x++)` does not
increment.

```c
(double)i           /* cast */
(int)3.99           /* 3 */
(uintptr_t)p        /* pointer as integer, if you must */
```

Casts silence the compiler; they do not fix the logic. Cast only when you can
explain why the conversion is safe.

`&x` yields a pointer to `x`; `*p` dereferences. Chapter 12.

### 4.6 Precedence table

From highest to lowest (simplified; `a` = associativity):

| Operators | a |
|---|---|
| `() [] -> .` | left |
| `! ~ ++ -- + - * & (type) sizeof` | right |
| `* / %` | left |
| `+ -` | left |
| `<< >>` | left |
| `< <= > >=` | left |
| `== !=` | left |
| `&` | left |
| `^` | left |
| `\|` | left |
| `&&` | left |
| `\|\|` | left |
| `?:` | right |
| `= += -= *= /= %= <<= >>= &= ^= \|=` | right |
| `,` | left |

Memorize the big picture: postfix, unary, multiplicative, additive, shifts,
relational, equality, bitwise AND/XOR/OR, logical AND/OR, conditional,
assignment, comma. When unsure, parenthesize.

### 4.7 Evaluation order and UB

C does not define the order in which most operands are evaluated. Do not depend
on it, and do not modify an object twice without a sequence point:

```c
f(i++, i++);        /* UB */
a[i] = i++;         /* UB */
x = x++ + 1;        /* UB */
```

`&&`, `||`, `?:`, `,` introduce sequence points; ordinary `+`, `*`, function
argument lists do not (argument evaluation order is unspecified).

**Key ideas**

- `&&`/`||` short-circuit; `&`/`|` do not.
- `=` is assignment; `==` is comparison.
- Precedence: arithmetic > shifts > relational > equality > bitwise > logical.
- Do not modify a variable twice in one expression.

**Traps**

- `if (x = 5)`.
- `x & 1 == 0`.
- Assuming left-to-right evaluation of function arguments.
- `sizeof(arr)` in a function where `arr` is a pointer.


---

---

## 5. Input and output

### 5.1 Streams

C has three standard streams:

| Stream | Purpose | Default |
|---|---|---|
| `stdin` | input | keyboard |
| `stdout` | normal output | console |
| `stderr` | error output | console, unbuffered |

`stdout` is line-buffered when connected to a terminal and fully buffered when
redirected to a file. This is why a `printf` before a crash may not appear if
you do not end it with `\n` or flush. Use `fflush(stdout)` when you need output
immediately (e.g. a prompt without newline).

### 5.2 `printf` details

Covered in chapter 2. Additional facts:

- `printf` returns the number of characters, or a negative value on error.
- Mixing `%d` and `long` is UB; the format string is not type-checked.
- `printf("%s", NULL)` is UB; guard it.
- `%.*s` lets you print a substring with a computed length:
  `printf("%.*s", len, p);`

### 5.3 `scanf`

```c
int x;
double d;
char word[32];

if (scanf("%d", &x) != 1) { /* error or EOF */ }
if (scanf("%lf", &d) != 1) { /* ... */ }
if (scanf("%31s", word) != 1) { /* ... */ }   /* width prevents overflow */
```

`scanf` reads **formatted** input:

- `%d` skips leading whitespace, then parses an optionally signed integer.
- `%lf` skips whitespace, parses a floating-point number.
- `%s` skips whitespace, reads a non-whitespace token, appends `'\0'`. Without
  a width, it can overflow any buffer.
- `%c` reads exactly one character, **including whitespace**. `scanf(" %c", &c)`
  with a leading space skips whitespace first.
- `%[abc]` reads a character set; `%[^\n]` reads until newline.
- `%n` stores the number of characters consumed (rarely needed, easy to abuse).

Return value: number of successful conversions, or `EOF` if input ends before
the first conversion.

```c
int n;
while (scanf("%d", &n) == 1) {
    printf("%d\n", n * 2);
}
```

This loop ends at the first non-number or at EOF. It does not distinguish the
two; if that matters, check `feof(stdin)` afterwards.

#### The newline problem

`scanf("%d", &n)` leaves the newline in the input buffer. A following
`scanf("%c", &c)` or `fgets` sees it immediately:

```c
int n; char c;
scanf("%d", &n);
scanf(" %c", &c);    /* space skips the leftover whitespace */
```

Mixing `scanf` and `fgets` is a common source of "the program skips my input".
Pick one style per program:

- **Token style**: `scanf` for whitespace-separated words/numbers.
- **Line style**: `fgets` for every line, then `sscanf`/`strtol` to parse it.

Line style is more robust for command-driven programs and file parsing.

#### `gets` is gone

`gets` was removed from C11 because it cannot be made safe. Never use it. Use
`fgets`.

#### `scanf` and EOF/errors

`scanf("%d", &x)` returns `0` if the next token is not a number, `EOF` if the
stream ends before any conversion. It does not consume the offending token on
a matching failure, so a naive retry loop spins forever:

```c
for (;;) {
    int x;
    int r = scanf("%d", &x);
    if (r == 1) break;
    if (r == EOF) { /* end of input */ break; }
    /* discard the rest of the line */
    int ch;
    while ((ch = getchar()) != '\n' && ch != EOF) { }
}
```

### 5.4 Character I/O

```c
int ch;
while ((ch = getchar()) != EOF) {
    putchar(ch);
}
```

Why `int` and not `char`? `getchar` returns `EOF` (typically -1) or an
`unsigned char` value 0..255. A `char` may not represent all 256 values plus
EOF, so use `int`.

`putchar` writes one character and returns it or `EOF`.

### 5.5 `fgets`

```c
char line[100];
if (fgets(line, sizeof line, stdin) != NULL) {
    /* line contains the text including '\n' if it fit */
}
```

- Reads at most `sizeof line - 1` characters, appends `'\0'`.
- Stops after a newline (included) or EOF.
- If the line is longer than the buffer, the remainder stays for the next call.
  To detect: no `'\n'` at the end and not EOF.
- Returns `NULL` on EOF or error.

Removing the newline:

```c
#include <string.h>

void chomp(char *s) {
    size_t len = strlen(s);
    if (len > 0 && s[len - 1] == '\n')
        s[len - 1] = '\0';
}
```

This is safe because `strlen` stops at the first NUL, which `fgets` guarantees.

Reading a line of unknown length (two approaches):

1. Fixed buffer + reject/truncate with an error message (fine for exams).
2. Grow a dynamic buffer with `realloc` until `'\n'` is found (chapter 13).

### 5.6 `sscanf` — parse a line you already have

```c
char line[100];
fgets(line, sizeof line, stdin);
int a, b;
char name[32];
if (sscanf(line, "%d %d", &a, &b) == 2) { /* ... */ }
if (sscanf(line, "%31[^;];%d", name, &a) == 2) { /* CSV-ish */ }
```

`sscanf` is useful after `fgets` because it does not consume stdin, and you can
retry with a different format.

### 5.7 Output to files, `stderr`

```c
fprintf(stderr, "Error: cannot open %s\n", filename);
```

Use `stderr` for diagnostics, `stdout` for program output. The exam harness
usually compares `stdout`; extra text on `stdout` can fail tests, while
`stderr` is ignored. For interactive programs, prompts belong on `stdout` (or
`stderr` if output is compared).

### 5.8 Text encoding

- C strings are byte strings, not Unicode strings.
- `strlen("árvíztűrő")` counts **bytes**, not characters (UTF-8: á is 2 bytes).
- `toupper`/`tolower` work on bytes; they do not handle accented letters
  portably.
- On Windows, the console code page decides what bytes 0xC3 0xA1 look like.
  The course's Hungarian text may be stored as ISO-8859-2 (Latin-2) in old
  materials and UTF-8 in new ones.
- For exams, use ASCII in identifiers and test data unless the task explicitly
  requires accented text. If you must handle UTF-8, treat it as bytes and do not
  split multi-byte sequences.

**Key ideas**

- `scanf` is token-based and leaves whitespace/newlines behind.
- `fgets` is line-based and includes the newline.
- Always bound `%s` or use `fgets`.
- Use `int` for `getchar` so EOF fits.
- Line-based input + `sscanf` is the most robust pattern.

**Traps**

- Unbounded `%s`.
- `while (!feof(f))` — `feof` becomes true only after a failed read, so the
  loop body runs one extra time. Test the read call's return value instead.
- `fflush(stdin)` — undefined behavior. Do not use it to discard input.
- `scanf("%c")` without a space.
- Comparing `getchar()` to a `char` variable holding EOF.


---

---

## 6. Control flow

### 6.1 `if` / `else`

```c
if (condition) {
    /* ... */
} else if (other) {
    /* ... */
} else {
    /* ... */
}
```

- The condition is any scalar; 0 is false, everything else is true.
- Braces are optional for a single statement but always write them. The
  dangling-else bug:

```c
if (a)
    if (b)
        puts("both");
else
    puts("not a?");   /* actually belongs to if (b) */
```

- `else if` is not a keyword; it is an `else` containing an `if`.
- Order conditions from most specific to most general; put the common case
  first for readability, not for speed.

### 6.2 `switch`

```c
switch (choice) {
    case 1:
        do_one();
        break;
    case 2:
    case 3:
        do_two_or_three();   /* fallthrough is intentional here */
        break;
    default:
        puts("unknown");
        break;
}
```

- The controlling expression must have integer type (including `char`, `enum`).
  It cannot be a string or a `double`.
- `case` labels must be compile-time integer constants.
- Without `break`, execution falls through. Sometimes useful; usually a bug.
  Comment intentional fallthrough (`/* fall through */`) or the compiler may
  warn.
- `default` is optional but almost always wanted.
- Declaring variables inside a `case` without braces can cause "jump into scope"
  errors; wrap the case body in `{ }` if needed.

`switch` on an `enum` plus a `default` that prints the value is a good pattern
for state machines (chapter 21).

### 6.3 `while`

```c
int i = 1;
while (i <= 10) {
    printf("%d ", i);
    ++i;
}
```

Use when the number of iterations is unknown, or when the condition is not a
simple counter.

### 6.4 `for`

```c
for (init; condition; update) {
    body;
}
```

Equivalent to:

```c
init;
while (condition) {
    body;
    update;
}
```

The `for` loop is best when you have an explicit counter or a clear
before/condition/after structure:

```c
for (int i = 0; i < n; ++i) { ... }          /* array traversal */
for (int i = n - 1; i >= 0; --i) { ... }     /* backwards; note int, not size_t */
for (int i = 0; i < n; i += 2) { ... }       /* every second */
```

`for (;;)` is an infinite loop; exit with `break` or `return`.

`continue` in a `for` loop still executes the update, which is usually what you
want:

```c
for (int i = 0; i < n; ++i) {
    if (a[i] < 0) continue;    /* skip negatives, i still increments */
    sum += a[i];
}
```

### 6.5 `do` / `while`

```c
int x;
do {
    printf("Enter a positive number: ");
    scanf("%d", &x);
} while (x <= 0);
```

The body runs at least once. Ideal for input validation. Do not forget the
semicolon after `while (...)`.

### 6.6 `break`, `continue`, and flags

```c
for (int i = 0; i < n; ++i) {
    if (a[i] == target) {
        found = 1;
        break;              /* exits the innermost loop/switch only */
    }
}
```

`break` leaves only the innermost loop or switch. To leave nested loops, use a
flag and check it in the outer condition, or `goto` to a single cleanup label
(acceptable in C for error handling, but not for normal control flow).

```c
int found = 0;
for (int i = 0; i < rows && !found; ++i)
    for (int j = 0; j < cols && !found; ++j)
        if (m[i][j] == target)
            found = 1;
```

### 6.7 The classic loop patterns

Learn these by heart; exams are built from them.

#### Accumulate

```c
int sum = 0;
for (int i = 0; i < n; ++i)
    sum += a[i];
```

#### Count matching

```c
int count = 0;
for (int i = 0; i < n; ++i)
    if (predicate(a[i]))
        ++count;
```

#### Min / max (and where it is)

```c
int min = a[0], min_index = 0;
for (int i = 1; i < n; ++i) {
    if (a[i] < min) {
        min = a[i];
        min_index = i;
    }
}
```

Guard `n > 0`. Initialize with the first element, not with 0 or `INT_MAX`,
unless the domain justifies it.

#### Decision / existence

```c
int all_positive = 1;
for (int i = 0; i < n; ++i)
    if (a[i] <= 0) {
        all_positive = 0;
        break;
    }
```

#### Linear search

```c
int index = -1;
for (int i = 0; i < n; ++i)
    if (a[i] == target) {
        index = i;
        break;
    }
```

#### Swap

```c
int tmp = a[i];
a[i] = a[j];
a[j] = tmp;
```

XOR swap exists (`a ^= b; b ^= a; a ^= b;`) but is slower, unreadable, and
breaks when both names refer to the same object. Do not use it.

#### Sentinel / read-until

```c
int x;
while (scanf("%d", &x) == 1 && x != 0) {
    /* process x */
}
```

#### Menu loop

```c
int running = 1;
while (running) {
    print_menu();
    int choice;
    if (scanf("%d", &choice) != 1) { /* handle */ break; }
    switch (choice) {
        case 0: running = 0; break;
        case 1: do_something(); break;
        default: puts("Invalid choice"); break;
    }
}
```

### 6.8 Worked examples

#### FizzBuzz

```c
for (int i = 1; i <= 100; ++i) {
    if (i % 15 == 0)      puts("FizzBuzz");
    else if (i % 3 == 0)  puts("Fizz");
    else if (i % 5 == 0)  puts("Buzz");
    else                  printf("%d\n", i);
}
```

Check `%15` first; checking `%3` first would print "Fizz" for 15.

#### Is `n` prime?

```c
#include <stdbool.h>
#include <math.h>

bool is_prime(int n) {
    if (n < 2) return false;
    if (n % 2 == 0) return n == 2;
    for (int d = 3; (long)d * d <= n; d += 2)
        if (n % d == 0)
            return false;
    return true;
}
```

`d * d` can overflow `int` for large `n`; cast to `long` or compare
`d <= n / d`.

#### Count the digits of a non-negative integer

```c
int digits = 1;
while (n >= 10) {
    n /= 10;
    ++digits;
}
```

For `n == 0`, the answer is 1. Negative numbers need special handling
(`n = -n` is UB for `INT_MIN`; use `long long` or handle the sign via
`unsigned`).

#### Reverse the decimal digits

```c
long long reversed = 0;
while (n > 0) {
    reversed = reversed * 10 + n % 10;
    n /= 10;
}
```

#### Collatz

```c
int steps = 0;
long long x = n;
while (x != 1) {
    x = (x % 2 == 0) ? x / 2 : 3 * x + 1;
    ++steps;
}
```

Use `long long`: intermediate values can exceed `int` even when the start fits.

#### Draw a diamond

```c
for (int row = 0; row < n; ++row) {
    int stars = 2 * row + 1;
    int spaces = n - 1 - row;
    for (int i = 0; i < spaces; ++i) putchar(' ');
    for (int i = 0; i < stars; ++i) putchar('*');
    putchar('\n');
}
for (int row = n - 2; row >= 0; --row) {
    /* same body, mirrored */
}
```

Factor the body into a function to avoid duplicating it.

### 6.9 `goto`

```c
int rc = 0;
FILE *f = fopen(path, "r");
if (!f) { rc = 1; goto out; }
/* ... */
fclose(f);
out:
    return rc;
```

`goto` forward to one cleanup label is acceptable in C, especially for
multi-resource cleanup. Backward `goto` loops are not; use a loop.

**Key ideas**

- `if`/`else if` chains for ranges; `switch` for exact integer values.
- `for` when you have a counter, `while` when you do not, `do/while` for
  "at least once".
- `break` exits one loop; `continue` skips to the next iteration.
- Learn the accumulate/count/min/max/decision/search patterns cold.

**Traps**

- Missing `break` in `switch`.
- `if (a);` — empty statement, body silently does nothing.
- Off-by-one: `i <= n` vs `i < n`.
- `continue` in a `while` loop skipping the update → infinite loop.
- Loop variable modified inside the body in a way the condition does not
  expect.


---


## Task details

### t01 — Sum to n

**File:** `work/t01.c`

Read one integer `n`. Print `1 + 2 + ... + n` computed with a loop.
If `n <= 0`, print `0`.

### t02 — FizzBuzz

**File:** `work/t02.c`

Read `n`. For every `i` from 1 to `n`, print one line:

- `Fizz` if `i` is divisible by 3,
- `Buzz` if divisible by 5,
- `FizzBuzz` if divisible by 15,
- otherwise the number.

### t03 — Classify numbers

**File:** `work/t03.c`

Read `n`, then `n` integers. Print exactly one line:
`neg=<a> zero=<b> pos=<c>` with the counts of negative, zero and positive values.

### t04 — Digits

**File:** `work/t04.c`

Read a non-negative integer. Print three values separated by spaces:
the number of digits, the sum of digits, and the number reversed
(leading zeros of the reversed number are dropped).

