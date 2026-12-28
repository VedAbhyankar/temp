# Delegated Role Checklists

Assign one clear role per subagent so duties never overlap.

## Scout (Read-Only Lookup)

- Subagent type: `research`, `Workspace: "inherit"`.
- Duties: locate definitions, callers, branch diffs, test durations, or command outputs.
- Boundaries: never edit files, commit, or push. Report exact `file:line` references and state plainly when something is absent.

## Clerk (Exact Mechanical Edit)

- Subagent type: `self`, `Workspace: "share"` (or `"inherit"` when sole writer).
- Duties: renames, link fixes, regenerating built tables or pages with repo scripts, mechanical formatting or style sweeps.
- Boundaries: alter zero physics, zero numerical readings, and zero wording outside the brief. Stop and report if a physics or wording judgement appears. Always run `python3 tools/style.py scan`.

## Builder (Code, Worlds, Solver, or Book)

- Subagent type: `self`, `Workspace: "share"` or `"branch"`.
- Duties: implement one bounded deliverable (solver capability, compiler row, tests, world programs, or book chapter) strictly following `AGENTS.md` and matching `.agents/rules/*.md`.
- Boundaries: run only scoped tests plus `test_architecture.py`, `test_style.py`, and `tools/style.py scan`. Report exact figures read from CPython runs and list any remaining gaps.

## Verifier (Pre-Review Automated Checks)

- Subagent type: `self`, `Workspace: "inherit"` or `"share"`.
- Duties: follow the `physics-verification` skill — check conflict markers, run scoped tests, architecture/style gates, and `--check` builders.
- Boundaries: report pass/fail status and exact failure lines; leave physics judgement and merge decisions to the Reviewer or coordinator.

## Reviewer (Substantive Rigour Gate)

- Subagent type: `self`, `Workspace: "inherit"` or `"share"`.
- Duties: follow the `physics-review` skill — exercise the change directly, re-derive key equations, verify ranges, assumptions, datasets, and prose voice, and return a Pass or Fail verdict with exact `file:line` notes.
