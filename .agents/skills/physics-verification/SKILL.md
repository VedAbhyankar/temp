---
name: physics-verification
description: >-
  Use this skill when verifying code, world programs, documentation, or a branch before committing
  or merging in the physics-engine repository. Runs scoped tests, architecture and word-style gates,
  and generated-artifact freshness checks.
---

# Physics Engine Verification Runbook

Run scoped verification fast and cleanly without triggering the 13-hour full test suite (owner note 167). Consult [check-matrix.md](./references/check-matrix.md) to map changed directories to the exact checks they need.

## Steps

1. Identify every file changed in the working tree or branch (`git status --short` or `git diff --name-only origin/main...HEAD`).
2. Check for leftover merge conflict markers:
   `git grep -n -E '^(<<<<<<<|=======|>>>>>>>)'`
3. Run the word-style scanner across tracked files (must return 0 hits):
   `python3 tools/style.py scan`
   For edited non-book Markdown files, also check Simplified Technical English:
   `python3 tools/style.py ste <edited-md-files>`
4. Run scoped tests plus the two mandatory invariant suites via `tools/test.sh`:
   `tools/test.sh tests/test_<touched>.py tests/test_architecture.py tests/test_style.py`
   Add `tests/test_suite_shards.py` if any test file was added, removed, or marked `slow`.
5. Run every generated-artifact `--check` script triggered by the changed paths (see [check-matrix.md](./references/check-matrix.md)):
   - Assumptions changed: `python3 tools/assumptions_table.py --check`
   - Scene parts changed: `python3 tools/world.py pin --check`
   - Scene language stages changed: `python3 tools/language_stages.py --check`
   - Guide pages or JS port changed: `python3 tools/build_guide.py --check`
   - Book chapters, figures, or apparatus changed: `python3 tools/build_book.py --check --jobs 8 --cache`
6. For any heavy gate (`compare_runs.py`, multi-shard test runs, or film builds), wrap the command in the machine-wide queue:
   `python3 tools/queue_run.py -- <command>`
7. Report a compact summary table: command, exit status, and the first error lines for any failure. Never claim a pass without running the command.
