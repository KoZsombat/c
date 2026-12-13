# Setup

## 1. Compiler

Any conforming C compiler works. The course uses **Code::Blocks + MinGW**; GCC
from MSYS2 or the `mingw-w64` package works the same. VS Code with the C/C++
extension and a compiler on `PATH` is fine too.

### Windows, Code::Blocks (closest to the course)

1. Install Code::Blocks **with the bundled MinGW** (`mingw-setup` installer).
2. `Settings → Compiler → Compiler settings`: enable `-Wall`, `-Wextra`, and
   the ISO C17 standard.
3. Create a **Console application** project, C language.
4. Put `debugmalloc.h` in the project folder (for memory-checked tasks).

### Windows, command line (MSYS2 / mingw-w64)

```sh
pacman -S mingw-w64-ucrt-x86_64-gcc   # inside MSYS2
gcc --version
```

### Linux / macOS

```sh
sudo apt install build-essential    # Debian/Ubuntu
# or: brew install gcc
```

### Flags used by this repo

```sh
gcc -std=c17 -Wall -Wextra -Wpedantic -O2 main.c -o app
```

For debugging:

```sh
gcc -std=c17 -Wall -Wextra -Wpedantic -g -O0 main.c -o app
```

On Linux/macOS, add `-fsanitize=address,undefined` while learning. On Windows,
prefer the course's `debugmalloc.h` (support for ASan varies by MinGW build).

## 2. Python

The checker is a single Python 3 script with no third-party dependencies:

```sh
python --version
python tools/check.py weeks/week01-types-and-control
```

On Windows, `python` may not be on `PATH`; then use `py`:

```sh
py tools/check.py weeks/week01-types-and-control
```

## 3. How the checker works

A suite is a `weeks/...` or `projects/...` directory with:

```text
tests/<task>/<case>/
    stdin.txt      (optional; input on stdin)
    args.txt       (optional; one line of command-line arguments)
    expected.txt   (required; exact stdout)
    exit.txt       (optional; expected exit code, default 0)
    ...            (any other file is copied into the run directory)
work/<task>.c      (your source)
```

For projects, `suite.txt` contains `build=work/*.c`, so the checker compiles all
sources together. Data files in the suite's `data/` folder are copied into the
run directory (the flagship uses this for `network_small.txt`).

The program runs in a fresh temporary directory, so it may create files (e.g.
`records.bin`) without touching the repo. Stdout is compared line by line with
trailing whitespace ignored; stderr is shown only when a case fails.

Run one suite, one task, or everything:

```sh
python tools/check.py weeks/week01-types-and-control
python tools/check.py weeks/week01-types-and-control --task t01
python tools/check.py all
```

## 4. debugmalloc

The course's `debugmalloc.h` is a header-only memory debugger. Rules:

```c
#include <stdio.h>
#include <stdlib.h>
#include "debugmalloc.h"   /* LAST include, in EVERY .c file */
```

- Copy `debugmalloc.h` next to your sources (and add its folder to the include
  path in Code::Blocks).
- Do not mix it with plain `malloc` in other translation units: include it in
  all of them.
- A clean run prints nothing at exit. Leaks, overruns, double frees and
  use-after-free are reported with file/line.
- Remove it before submitting code that must build elsewhere.

## 5. Troubleshooting

| Problem | Fix |
|---|---|
| `error: no C compiler found` | Install GCC/MinGW and add it to `PATH`; or pass `--cc C:\path\to\gcc.exe`. The checker also searches common Code::Blocks and MSYS2 install folders on Windows. |
| `python` not found | Use `py` on Windows. |
| Compiler says `implicit declaration of printf` | `#include <stdio.h>`. |
| `undefined reference to ...` | You declared but did not define, or forgot a `.c` file. |
| Program reads one fewer line than expected | `fgets` includes `\n`; remove it. |
| Hungarian accents look wrong in the console | Set the terminal to UTF-8 (`chcp 65001`) or keep test data ASCII. |
| Tests pass locally but not after copying | Paths are relative to the run directory; use the provided `args.txt`, not absolute paths. |
| Everything fails with `exit: expected 0, got 1` | Read the stderr block printed by the checker. |

## 6. Editor setup (optional)

VS Code: install the C/C++ extension, then add a task:

```json
{
  "version": "2.0.0",
  "tasks": [{
    "label": "build",
    "type": "shell",
    "command": "gcc",
    "args": ["-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-g",
             "${file}", "-o", "${fileDirname}/app"],
    "problemMatcher": "$gcc"
  }]
}
```

The checker is the source of truth; the editor is only for editing.
