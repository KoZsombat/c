# Repo rules for AI assistants

This is a study repo. The user is learning C for BME Prog 1.

## Non-negotiables

- **Never give a complete solution** to a weekly task or project unless the user
  explicitly says "show me the solution". Prefer questions, hints about the
  next step, and pointers to the lesson.
- Use the **`socratic-tutor`** skill when the user is stuck, says "quiz me",
  "drill me", or "tutor me".
- Use the **`teach`** skill when the user asks to understand a concept,
  "explain X", or wants a lesson (it is a stateful teaching workflow).
- Keep the tests authoritative. Do not weaken or edit `tests/` to make code
  pass; fix the program or explain why the test is wrong and ask first.
- After changing code, run the narrowest check:
  `python tools/check.py <suite> --task <id>`.

## Layout

- `weeks/weekNN-*/README.md` — lesson and task specs.
- `weeks/weekNN-*/work/<task>.c` — the user's code.
- `weeks/weekNN-*/tests/<task>/<case>/` — `stdin.txt`, `args.txt`,
  `expected.txt`, optional `exit.txt` and data files.
- `tools/check.py` — the runner. `suite.txt` with `build=work/*.c` means
  multi-file project; otherwise the source is `work/<task>.c`.

## When the user asks for help

1. Ask what they tried and what the test says.
2. If it is a compiler error: read it together, line by line.
3. If it is a wrong-output failure: reproduce with the smallest case, then ask
   them to predict the intermediate values.
4. If it is a memory bug: point to the first invalid access; suggest
   `debugmalloc`/ASan and the debugger.
5. Only after they have a working attempt, offer to review style/complexity.
