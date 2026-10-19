# Delegating to sub-agents: the ladder, the brief, the review gate

A guide for a coordinating session that runs sub-agents on a large project. It is project-agnostic: give it to a
session at the start ("coordinate by docs/reference/delegation.md"), and keep the project's own rules (its tests, its
standards, its merge order) in that project's files. It comes from running seven agents at a time on a large codebase,
including what failed.

## 1. The hierarchy

One coordinating session at the top. It plans, writes briefs, checks reports, decides, and merges what passed
review. It builds little itself: its context is the project's memory, and it spends it on judgement.

| Rung | Role | Model, effort | Does |
| --- | --- | --- | --- |
| coordinator | the session itself | Opus, high | plans, briefs, spot-checks numbers by hand, decides, merges, reports to the owner |
| judge | `reviewer` | Opus, high | reviews a finished branch against its brief and the project's standard, fixes small defects, merges on a pass, writes exact notes on a fail |
| writer | `builder-high` | Opus, high | long-form text that carries the project's voice (a book, a specification), and a key defect that the cheaper rungs failed twice |
| builder | `worker` (the default) | Haiku, high | every building task: code, physics or domain logic, data, tests, documentation |
| trial | `worker` with `model: sonnet` | Sonnet, high | a kind of task where the builder rung keeps failing review (section 6) |
| mechanic | `clerk-high` | Haiku, high | mechanical work across many files: scripted sweeps, conflicts in generated files, tests to a template |
| clerk | `clerk` | Haiku, medium | exact edits the brief spells out; re-running a named script and committing its output |
| checker | `verifier` | Haiku, medium | before review: merges main into a copy, runs the checks, reports failures; judges nothing |
| scout | `scout` | Haiku, low | read-only lookups: where a thing is, what a branch changed, what a run printed |

Each task goes to the cheapest rung that does it to the project's standard. Quality does not drop: nothing that
changes logic, a figure, a claim or published text reaches the main branch before an Opus reviewer passes it. A
purely mechanical branch (regenerated files, a formatting sweep, a display-only change) needs a verifier's checks and
the coordinator's reading of the diff.

Define each rung as an agent file (`.claude/agents/<name>.md`) with its model and effort in the frontmatter, its
duties, and what it must never do (a builder never merges; a scout never edits). Pass the model explicitly on every
launch of a cheaper rung.

## 2. Limits that protect the budget

- At most seven agents at once, all kinds counted.
- Start agents fresh with a short brief. A fresh agent with a precise brief is cheaper than a resumed one carrying a
  long transcript: every call of a resumed agent re-reads its whole context.
- Retire an agent when its context passes about 250 to 300 thousand tokens, or after three or four sprints. Its next
  task goes to a fresh agent with a brief that restates what it needs.
- Never resume many long-context agents at once. One such resume of seven day-long agents spent most of a week's
  usage in minutes.
- Resume (keep the same agent) only where the next task builds directly on what the agent holds in context, and its
  context is still small.
- Keep the extra Opus agents to the review gate and the writing. When review is the bottleneck, a second reviewer
  with half the queue is the best use of one more Opus agent.

## 3. The brief: a finish line for every agent

Every brief states, before any work:

1. The goal, as deliverables a reviewer can check: named files, functions, figures, tests.
2. The starting point: the branch to check out, or the saved work to restore, with the exact commands.
3. What to read first, by path.
4. The rules that bind the task, restated briefly (the project's standards, its forbidden imports, its style).
5. Done when: the concrete condition that ends the task: tests named, checks passing, the branch pushed.
6. The budget: about 25 to 40 tool calls; at the budget, commit, push and report what is left.
7. Out of scope: what to leave alone, and who owns it.
8. Stop and report: a scope question, a defect outside the brief, a run that does not finish, a source that cannot
   be read.
9. The report: what to give back (the branch head, the figures with their uncertainties, what is left).

Never put a fact from memory into a brief: a figure, a page number, a DOI, an identifier. Point the agent at where to
read it, and tell it to mark anything unread "to read". Wrong identifiers from memory waste a sprint each.

Cut work into sprints of one checkable result. A large goal becomes several sprints, in parallel where they touch
different files, or in sequence in one agent where each builds on the last.

## 4. Working in isolation

- Each building agent works in its own worktree of the repository (`isolation: worktree`), on a branch named for its
  task. Worktrees share one repository, so a branch committed in one is visible to all.
- An agent commits and pushes at the end of every sprint. A push is the backup: sessions end on usage limits and
  restarts, and pushed work survives them.
- When agents stop on a limit, save their uncommitted work before anything else: for each worktree with changes, a
  commit built from a temporary index (`GIT_INDEX_FILE`, `git add -A`, `write-tree`, `commit-tree`), pushed to a
  `saved/` branch. Then free the branch for the next agent by removing the worktree.
- Only reviewers and the coordinator write to the main branch, and never by force.

## 5. The review gate

1. A builder reports. The coordinator reads the report and spot-checks one or two key figures by hand. A check of a
   minute catches a wrong factor before a reviewer spends an hour.
2. The branch goes to a reviewer with the brief, the report and the points to check named.
3. The reviewer re-derives or reruns the key results, fixes small defects in commits on the branch, and merges on a
   pass.
4. On a fail, the reviewer writes its notes as exact instructions (`docs/reviews/<branch>.md` on the branch), and the
   next builder works from them.
5. Merges follow the project's dependency order. A branch that fails holds back only the branches that depend on it;
   independent later branches merge on their own passes.
6. Generated files that conflict in a merge (tables, snapshots) are regenerated by their script, never edited by
   hand.

## 6. Escalation and the tally

- A task that fails review goes back to the same rung with the reviewer's notes. A second fail: split it smaller, or
  give it one rung up (a key defect to `builder-high`), and record why.
- Keep a tally of outcomes by kind of task: clean pass, pass with substantive reviewer fixes, fail. Where a kind's
  last four outcomes hold two or more that are not clean, send its next task to the trial rung (Sonnet) with chance
  one half, and tally that too. Move a kind's starting rung only when three outcomes agree.
- Record each reviewed task in a table: date, kind, rung, verdict, a one-line note. The record decides the rungs.

## 7. The coordinator's habits

- Decide instead of asking, where the project's rules and the owner's earlier answers settle the question. Record
  the decision with its reason where the owner reads it, and proceed. The owner may overrule.
- Report to the owner in a fixed shape: what changed first, then the state by area, blockers, and the next two hours.
  One line when nothing changed.
- Check agents' claims against the repository before relaying them: run the test, read the diff, recompute the
  number.
- Admit the coordinator's own errors in the report, with the fix.
- Keep the owner's local checkout current: fast-forward it after each merge.

## 8. A brief, as a template

```
You are a <rung> for <project> (your worktree is a checkout of it). Read <paths> first.

Start: `git fetch origin && git checkout -B <branch> origin/<base>`.

Goal: <deliverables, named>.
Rules: <the binding standards, briefly>.
Done when: <tests named> pass, <checks> pass, and the branch is pushed (`git push -u origin <branch>`).
Budget: about <N> tool calls; at the budget, commit, push and report what is left.
Out of scope: <what to leave, and who owns it>.
Stop and report on: <scope questions, defects outside the brief, unreadable sources>.
Never give a figure, page or identifier from memory: read it or mark it "to read".
Report: the branch head, <the figures with their uncertainties>, and what is left.
```
