# The guides: how work on this project is done

This folder holds the standing instructions that govern engineering, writing, data provenance, and interfaces across
the repository. Project plans live in `docs/project/plans/`, while these guides define the rules for executing work.

## The set

| Guide | Governs |
| --- | --- |
| `../../AGENTS.md` | Top-level project rules, architecture invariants, exact verification commands, and package boundaries. |
| `../../.agents/rules/` | Scoped Antigravity rules (`testing-and-git.md`) and workflow skills in `../../.agents/skills/`. |
| `mcp-and-sdk.md` | Public Python SDK, `physics_engine` facade, `world` CLI, `physics-mcp` server, and RLVR verifier. |
| `agent-operations.md` | Long work run cheaply and safely: tokens, memory, resumable scripts, verification, and authority. |
| `agent-delegation.md` | Sub-agents: task briefs, isolated workspaces, review gates, escalation, and coordination. |
| `research-guide.md` | Primary-source reading, verified claims, gaps, citations for the monograph, datasets, and history. |
| `style-guide.md` | General prose rules: direct phrasing, zero intensifiers, zero staged framing, and report style. |
| `project-style.md` | Project additions to the style guide: tier notes, explainers, docstrings, commits, and `tools/style.py scan`. |
| `data.md` | Measured data: primary-source citations, uncertainties, quadrature model errors, and 3σ / 5σ verdicts. |

The four general guides (`agent-operations.md`, `agent-delegation.md`, `research-guide.md`, `style-guide.md`) are
shared across projects and kept verbatim as given on 2026-10-24. Where any general guide differs from `AGENTS.md` or
`docs/project/GOAL.md`, `docs/project/GOAL.md` and `AGENTS.md` take precedence.

## Reconciliations (owner note 134)

1. Parallel subagents: stay scoped and bounded, start fresh when context grows large, and enforce disjoint file
   ownership across parallel edits (`.agents/skills/delegate-sprints/SKILL.md`).
2. Sources read in full: `research-guide.md` forbids citing a source from an abstract alone; any source awaiting
   full-text inspection is tracked in `docs/project/sources/TO_READ.md` and `UNVERIFIED.md`.
3. Heavy gates and throttling: serialize or bound heavy commands with `python3 tools/queue_run.py -- <command>`.
4. Routine tests: run scoped pytest targets via `tools/test.sh` (`.agents/rules/testing-and-git.md`).
5. Status tracking: live status lives in `docs/project/STATUS.md`, `docs/project/plans/status.md`, and `HANDOVER.md`.

## Two registers (owner note 138)

Technical text (engineering notes, READMEs, plans, docstrings, commit messages, guides): tight, transparent, and
maintainable. State what a component is, what it accepts and returns, what it assumes, and where its check lives.

Teaching text (the monograph in `docs/book/`, lab guide pages, explainers): self-contained graduate exposition with
intuition, explicit derivations, numerical worked examples, diagrams, and problems (`docs/book/STYLE.md`).
