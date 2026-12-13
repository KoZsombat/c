#!/usr/bin/env python3
"""Compile and test the programs in a suite.

A suite is a directory containing:

    tests/<task>/<case>/stdin.txt     (optional)
    tests/<task>/<case>/args.txt      (optional, one line, shlex-split)
    tests/<task>/<case>/expected.txt  (required: exact stdout)
    tests/<task>/<case>/exit.txt      (optional: expected exit code, default 0)
    tests/<task>/<case>/<other files> (copied into the run directory)

and the user's source at:

    work/<task>.c

Usage:
    python tools/check.py weeks/week01
    python tools/check.py all
    python tools/check.py weeks/week01 --task t01
    python tools/check.py weeks/week01 --cc gcc --asan
"""

from __future__ import annotations

import argparse
import difflib
import glob
import os
import shlex
import shutil
import subprocess
import sys
import tempfile

META = {"stdin.txt", "args.txt", "expected.txt", "exit.txt", "README.md"}


def normalize(text: str) -> list[str]:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in text.split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def suites_from(root: str) -> list[str]:
    root = os.path.abspath(root)
    if os.path.isdir(os.path.join(root, "tests")):
        return [root]
    found = []
    for base in ("weeks", "projects"):
        top = os.path.join(root, base)
        if not os.path.isdir(top):
            continue
        for name in sorted(os.listdir(top)):
            path = os.path.join(top, name)
            if os.path.isdir(os.path.join(path, "tests")):
                found.append(path)
    return found


def pick_compiler(explicit: str | None) -> str | None:
    candidates = []
    if explicit:
        candidates.append(explicit)
    env = os.environ.get("CC")
    if env:
        candidates.append(env)
    candidates += ["gcc", "cc", "clang", "zig"]
    for c in candidates:
        found = shutil.which(c)
        if found:
            return found

    # Common Windows installs that are not on PATH.
    if os.name == "nt":
        roots = [
            os.environ.get("ProgramFiles", r"C:\Program Files"),
            os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
            "C:\\",
        ]
        guesses = []
        for root in roots:
            guesses += [
                os.path.join(root, "CodeBlocks", "MinGW", "bin", "gcc.exe"),
                os.path.join(root, "MinGW", "bin", "gcc.exe"),
                os.path.join(root, "msys64", "mingw64", "bin", "gcc.exe"),
                os.path.join(root, "msys64", "ucrt64", "bin", "gcc.exe"),
                os.path.join(root, "msys64", "clang64", "bin", "gcc.exe"),
            ]
        local = os.environ.get("LOCALAPPDATA", "")
        if local:
            guesses += [
                os.path.join(local, "Programs", "mingw64", "bin", "gcc.exe"),
                os.path.join(local, "Programs", "mingw32", "bin", "gcc.exe"),
            ]
        for g in guesses:
            if os.path.isfile(g):
                return g
    return None


def compile_task(sources: list[str], out: str, cc: str, asan: bool) -> tuple[bool, str]:
    prefix = [cc]
    if os.path.basename(cc).lower().startswith("zig"):
        prefix.append("cc")
    cmd = [*prefix, "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-O2",
           *sources, "-o", out]
    if asan:
        at = len(prefix)
        cmd[at:at] = ["-g", "-fsanitize=address,undefined"]
    cmd.append("-lm")
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")
    return proc.returncode == 0, (proc.stderr or proc.stdout or "")


def run_case(exe: str, case_dir: str, timeout: int, suite_data: str | None = None) -> tuple[int, str, str]:
    stdin_path = os.path.join(case_dir, "stdin.txt")
    stdin_data = ""
    if os.path.isfile(stdin_path):
        with open(stdin_path, encoding="utf-8") as f:
            stdin_data = f.read()

    args: list[str] = []
    args_path = os.path.join(case_dir, "args.txt")
    if os.path.isfile(args_path):
        with open(args_path, encoding="utf-8") as f:
            args = shlex.split(f.read().strip())

    run_dir = tempfile.mkdtemp(prefix="prog1-")
    try:
        if suite_data and os.path.isdir(suite_data):
            for name in os.listdir(suite_data):
                src = os.path.join(suite_data, name)
                dst = os.path.join(run_dir, name)
                if os.path.isdir(src):
                    shutil.copytree(src, dst)
                else:
                    shutil.copy2(src, dst)
        for name in os.listdir(case_dir):
            if name in META:
                continue
            src = os.path.join(case_dir, name)
            dst = os.path.join(run_dir, name)
            if os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)

        try:
            proc = subprocess.run(
                [exe, *args],
                cwd=run_dir,
                input=stdin_data,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return -999, "", f"timeout after {timeout}s"

        expected_exit = 0
        exit_path = os.path.join(case_dir, "exit.txt")
        if os.path.isfile(exit_path):
            with open(exit_path, encoding="utf-8") as f:
                expected_exit = int(f.read().strip())

        ok = proc.returncode == expected_exit
        expected_path = os.path.join(case_dir, "expected.txt")
        with open(expected_path, encoding="utf-8") as f:
            expected = normalize(f.read())
        actual = normalize(proc.stdout or "")
        if actual != expected:
            ok = False

        detail = ""
        if proc.returncode != expected_exit:
            detail += f"exit: expected {expected_exit}, got {proc.returncode}\n"
        if actual != expected:
            detail += "\n".join(difflib.unified_diff(
                expected, actual, fromfile="expected", tofile="actual", lineterm=""))
        if proc.stderr.strip():
            detail += "\nstderr:\n" + proc.stderr.strip()
        return (0 if ok else 1), detail, ""
    finally:
        shutil.rmtree(run_dir, ignore_errors=True)


def check_suite(suite: str, cc: str, args: argparse.Namespace) -> tuple[int, int, int]:
    tests_root = os.path.join(suite, "tests")
    work_root = args.work or os.path.join(suite, "work")
    build_dir = os.path.join(suite, ".build")
    os.makedirs(build_dir, exist_ok=True)

    build_sources: list[str] | None = None
    suite_cfg = os.path.join(suite, "suite.txt")
    if os.path.isfile(suite_cfg):
        with open(suite_cfg, encoding="utf-8") as f:
            for line in f:
                if line.strip().startswith("build="):
                    pattern = line.split("=", 1)[1].strip()
                    build_sources = sorted(glob.glob(os.path.join(suite, pattern)))
    suite_data = os.path.join(suite, "data")

    tasks = sorted(d for d in os.listdir(tests_root)
                   if os.path.isdir(os.path.join(tests_root, d)))
    if args.task:
        tasks = [t for t in tasks if t == args.task]
        if not tasks:
            print(f"error: no tests for task '{args.task}' in {suite}")
            return 0, 0, 1

    passed = failed = skipped = 0
    print(f"\n== {os.path.relpath(suite)}")

    for task in tasks:
        src = os.path.join(work_root, task + ".c")
        if build_sources is not None and not build_sources:
            print(f"  skip {task}: no sources in {os.path.relpath(work_root)}/")
            skipped += 1
            continue
        if build_sources is not None:
            sources = build_sources
        elif os.path.isfile(src):
            sources = [src]
        else:
            print(f"  skip {task}: write {os.path.relpath(src)}")
            skipped += 1
            continue

        exe = os.path.join(build_dir, task + ".exe")
        ok, log = compile_task(sources, exe, cc, args.asan)
        if not ok:
            print(f"  FAIL {task}: compile error")
            for line in log.strip().splitlines()[:30]:
                print("    " + line)
            failed += 1
            continue
        warnings = [l for l in log.splitlines() if "warning:" in l]
        if warnings:
            print(f"  warn {task}: {len(warnings)} compiler warning(s)"
                  + (" (fix them)" if not args.verbose else ""))
            if args.verbose or args.strict:
                for line in warnings[:20]:
                    print("    " + line)
        if args.strict and warnings:
            print(f"  FAIL {task}: warnings under --strict")
            failed += 1
            continue

        case_root = os.path.join(tests_root, task)
        cases = sorted(d for d in os.listdir(case_root)
                       if os.path.isdir(os.path.join(case_root, d)))
        task_fail = 0
        for case in cases:
            rc, detail, _ = run_case(exe, os.path.join(case_root, case), args.timeout, suite_data)
            if rc == 0:
                continue
            task_fail += 1
            print(f"  FAIL {task}/{case}")
            if detail:
                for line in detail.splitlines():
                    print("    " + line)
        if task_fail == 0:
            print(f"  ok   {task} ({len(cases)} cases)")
            passed += 1
        else:
            failed += 1

    print(f"  {passed} passed, {failed} failed, {skipped} not attempted")
    return passed, failed, skipped


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("suite", help="week/project directory, or 'all'")
    ap.add_argument("--task", help="only this task id (e.g. t01)")
    ap.add_argument("--work", help="source directory (default: <suite>/work)")
    ap.add_argument("--cc", help="compiler (default: $CC, gcc, cc, clang, zig)")
    ap.add_argument("--asan", action="store_true", help="build with sanitizers")
    ap.add_argument("--timeout", type=int, default=10)
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--strict", action="store_true",
                    help="treat compiler warnings as failures")
    args = ap.parse_args()

    cc = pick_compiler(args.cc)
    if cc is None:
        print("error: no C compiler found. Install gcc/MinGW and put it on PATH,")
        print("       or pass --cc /path/to/gcc.")
        return 2

    if args.suite == "all":
        suites = suites_from(os.getcwd())
    else:
        suites = suites_from(args.suite)
        if not suites:
            print(f"error: '{args.suite}' is not a suite (no tests/ directory)")
            return 2

    total_pass = total_fail = total_skip = 0
    for suite in suites:
        p, f, s = check_suite(suite, cc, args)
        total_pass += p
        total_fail += f
        total_skip += s

    print(f"\nTOTAL: {total_pass} passed, {total_fail} failed, {total_skip} not attempted")
    return 1 if total_fail else 0


if __name__ == "__main__":
    sys.exit(main())
