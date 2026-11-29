# The guides: how work on this project is done

This folder holds every instruction that binds the whole project. A session, a sub-agent or a person starts here.
Folders keep only notes of their own (`docs/book/STYLE.md` for the book, the explainers' template in
`simulation/presets/`); the plans in `docs/project/plans/` say what to build next, and these guides say how.

## The set

| Guide | Governs |
| --- | --- |
| `../../CLAUDE.md` | The project's own rules: the non-negotiable rules, the owner's standing directives, the rigour sweep. It stays at the repository root, where Claude Code reads it. |
| `agent-operations.md` | Long work run cheaply and safely: tokens, memory, scripts that survive restarts, recovery after a crash, verification, the owner's authority. |
| `agent-delegation.md` | Sub-agents: the ladder of models, the brief, worktrees, the review gate, escalation and the tally. The project's record of rungs is `.claude/skills/delegation/SKILL.md`. |
| `research-guide.md` | Reading sources in full, claims with their sources, gaps, directions and experiments, reports. It governs the book's sources, every dataset record and the history road-tree. |
| `style-guide.md` | Words in every text: the core rule, no intensifiers, no staged framing, emphasis, voice, the marks of machine text, reports. |
| `project-style.md` | The project's additions to the style guide: the tier notes, walkthroughs, explainers, the sandbox's words, docstrings, commits, code. `tools/style.py scan` enforces it. |
| `data.md` | Measured data: every figure with its source, least count and uncertainty, model errors, the 3σ and 5σ verdicts. |

The four general guides (`agent-operations.md`, `agent-delegation.md`, `research-guide.md`, `style-guide.md`) are the
owner's, shared with other projects, and kept here as the owner gave them on 2026-10-24. Where one of them and
`CLAUDE.md` differ, `CLAUDE.md` wins, and the reconciliations below record each case.

## Reconciliations (owner note 134)

1. The number of agents. `agent-delegation.md` allows seven at once, each started fresh with a short brief and
   retired near 250 to 300 thousand tokens; `agent-operations.md` runs one agent at a time and resumes agents. On this
   project seven is the ceiling (CLAUDE.md), and the coordinator runs one lane at a time whenever the owner asks to
   conserve usage, as on 2026-10-24. An agent is resumed only while its context is small and the next task builds on
   what it holds; otherwise a fresh agent takes the task.
2. Sources read in full. `research-guide.md` forbids citing a source from its abstract. A figure the project took
   from an abstract alone (Fixsen 2009 in Chapter 31; Shapiro, Davis, Lebach and Gregory 2004 in Chapter 27 and the
   record SUN_BENDS_LIGHT) is listed as "not read" until the full text is read, and the rigour sweep reads it.
3. Memory. `agent-operations.md` puts every command that may pass about 2 GB under a memory guard with lock classes.
   The project's guard is `tools/guard.sh` (to write), with the classes `suite` (test shards), `render` (films) and
   `scratch` (agents' runs).
4. Long runs. A run longer than a minute (the full test suite, a film, the Tier 14a suite of 76 minutes) is a script
   in `tools/`, started detached with its log in `logs/`, and waited on by one watcher. `tools/README.md` is the
   index of scripts.
5. Status. The status list of `agent-operations.md` is `HANDOVER.md`, sections 4 and 8; `docs/project/plans/status.md` is
   the owner's view of the same.

## Two registers (owner note 138)

Technical text (the tier notes' engineering record, READMEs, plans, docstrings, commit messages, the guides): tight,
technical, transparent and maintainable. It says what a thing is, what it takes and gives, what it assumes and where
its proof lives, and stops.

Teaching text (the book, the lessons, the lab pages, the explainers, the guide pages): rich and rigorous, in the
manner `docs/book/STYLE.md` sets after Griffiths: intuition, every step with its reason, worked examples with their
figures, problems, and a figure for every object, example and equation about space or time.

