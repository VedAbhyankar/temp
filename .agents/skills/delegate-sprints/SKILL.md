---
name: delegate-sprints
description: >-
  Use this skill when splitting large multi-file work in physics-engine across parallel Antigravity
  subagents or workflows. Defines sprint briefs, shared-file ownership, workspace isolation, and
  review hand-offs.
---

# Delegating Sprints in Physics Engine

Keep coordination lean, prevent merge collisions on shared files, and preserve physics rigour across parallel work. Read [roles.md](./references/roles.md) for the exact scope and constraints of each delegated role.

## Core Delegation Rules

1. One owner per shared file. Never run two editing subagents simultaneously on the same shared file. High-contention files include:
   - Compiler core: `simulation/language/{lower,run,names,check,tables,printer,evaluate,answers,pipeline,action,principles}.py`
   - Runtime core: `simulation/scene.py`, `simulation/readings.py`, `simulation/presets/__init__.py`
   - Book apparatus: `docs/book/src/book.md`, `docs/book/papers.json`, `docs/book/references.json`
2. Choose the right Antigravity delegation primitive:
   - Read-only discovery or codebase survey: `invoke_subagent` with `TypeName: "research"` (`Workspace: "inherit"`).
   - Independent parallel editing sprints: `invoke_subagent` with `TypeName: "self"` and `Workspace: "share"` or `"branch"` (isolated copy; integrate edits cleanly before ending).
   - Many uniform independent items (for example, auditing 10+ tiers or files): `run_workflow` (read the built-in `run-workflow` skill first).
   - Small inline edits (under ~20 lines): do them directly without delegation overhead.
3. Keep active concurrency bounded (at most 4 to 6 parallel agents) and throttle heavy test or compare gates through `python3 tools/queue_run.py -- <command>`.
4. Size each sprint to one verifiable deliverable: a specific solver capability, one compiler rule, one book chapter pass, or one clean refactor.
5. Never pass figures, page numbers, DOIs, or symbol names from memory in a brief. Point the subagent to the exact file path to read, and instruct it to mark unread sources explicitly.

## Mandatory Sprint Brief Template

Include every item below when invoking a worker subagent:

```text
Role: <Scout | Clerk | Builder | Verifier | Reviewer> (see .agents/skills/delegate-sprints/references/roles.md)
Read first: <exact file paths>
Goal: <concrete deliverables: named files, functions, worlds, or figures>
Rules: <key invariants from AGENTS.md and matching .agents/rules/*.md>
Done when: <exact run command, scoped tests, style.py scan 0 hits, and checks>
Out of scope: <files and areas owned elsewhere>
Stop and report if: <scope ambiguity, defect outside brief, unreadable source, or command exceeding budget>
Return: <changed files, exact numbers read from runs with units/uncertainties, check results, open items>
```

## Integration Discipline

- Spot-check one or two key figures from every builder report by hand before accepting the work.
- Route changes touching physics derivations, proven ranges, empirical datasets, or book prose through the `physics-review` skill before merging.
- Regenerate conflicted generated files (assumption tables, built HTML, lock files) with their build scripts after integrating parallel branches.
