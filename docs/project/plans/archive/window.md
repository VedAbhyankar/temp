# The sliding window

Written 2026-10-15 by the coordinating session from the owner's note of that day (item 100): the sweep spread its agents
across every tier at once (an audit here, one sprint there), which kept each tier's work shallow and every finding
waiting a full round of the project before its next step. The work now moves as a window of consecutive tiers that
gets every agent, goes deep, and slides on; at the end of the scope it wraps to Tier 0 and goes round again.

## 1. The window

The scope is cut into groups in tier order: 0 | 1 | 2 to 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11a | 11b | 11c | 11d | 12 |
13a | 13b | 14a | 14b | 14c | 14d | 14e | 15a | 15b | 15c | 15d | 16a, 16b | 17a to 17d | 18a | 19. The window holds
three groups. Every agent works inside it.

## 2. The lanes

Seven agents, in fixed lanes:

- Three build lanes, one per group in the window. Each takes its group's fix sprints in the audit's order, one commit
  and one push per sprint, and is resumed (SendMessage, its context kept) with the next sprint as each lands, so a
  lane never waits for a fresh agent to read the tier again. Its rung follows the tally (`delegation/SKILL.md`).
- Two review lanes (Opus). Each takes a lane's stack of pushed sprints, reviews them together line by line, merges
  what passes in tier order and returns exact notes for what fails; a review lane is resumed for the next stack.
- One pass lane (Opus). For each group entering the window, a pass against the owner's whole standard: the notes
  (`owner_notes_*.md`, every item), CLAUDE.md's directives, the themes (discrete to continuous, model errors, worlds
  and their families, alternate universes and creative mode, data records with source and least count, the book's
  needs, the documents current) and every complaint on record. The pass writes what it finds as new sprints at the
  end of the group's audit, so the build lane takes them up in the same window.
- One spare lane: a clerk or verifier for rebuilds and merges, or a second pass when a group needs it.

## 3. The slide

The window slides by one group when its oldest group has no open sprint left that the window can do: each remaining
sprint is waiting on mathematics a later group builds (named in the sprint), or on a reading of a source. The leaving
group's state goes into `rigor_sweep.md` section 7: the tool's count for it, the sprints done, the sprints waiting
and on what. The entering group gets its pass first (and its audit, for a branch group not yet audited).

## 4. Rounds

After the last group the window wraps to Tier 0. Each round finds less: the first round closes the audits' sprints,
later rounds take the passes' new sprints, the sprints that waited on mathematics now built, and the owner's newest
notes. The sweep's gate (section 5 of `rigor_sweep.md`) is reached group by group inside the rounds.

## 5. Where it stands

Round 1 opens at groups 0 | 1 | 2 to 4 (2026-10-15): Tier 0 runs F12d, then F12e, F4 to F11, then the creative mode's
named check (C1, C2); Tier 1 runs its review of sprints 1 to 4, then sprints 6, 11 and 12 (the matrix type the Tier 7
proof of item 91 needs); Tiers 2 to 4 run sprints 7, 9 to 17 (sprint 1 waits for C1 and C2; sprint 8 for Tier 1's
sprint 1). The audits of the branches 15a to 15c were stopped by a limit (saves `wip/saved/wip-rigor-tier15*-1015c`)
and resume when the window reaches them.
