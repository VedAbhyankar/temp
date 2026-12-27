# Cloud handover: the language rows, the language gaps and book worlds 2

Kept current by the cloud thread that carries on the Mac session's three non-chapter lanes (owner, 2026-12-27:
"from wherever mac left off"). Chapters 13 onward belong to another cloud thread. Every piece is on a `cloud/*` branch
off `origin/main`, pushed, never force-pushed, never pushed to `main`. Merge the branches in the order listed.

## The first cloud session (2026-12-26, 17:15–21:00 UTC)

Its branches (`cloud/book-continue-*`, `cloud/lang-continue-rows`, `cloud/lang-continue-worlds`) are all merged into
`main` by the Mac session. Nothing of them is left to merge.

## Where each Mac lane stood on main at 23:45 UTC, 2026-12-26

- Language rows: `density` (7ef2c825), `equation` (00791291, 52b94d97: rate, equilibrium and algebraic equations and
  least values by Radau IIA), `euclidean` (1f73e7cf and the tests on main), `gauge` (c302ac65: u1, zN, su2). The gauge
  row excludes SU(3) and SU(N > 2), matter fields on the sites, Wilson loops above one plaquette and the Polyakov loop.
- Language gaps: rules 4.4a (`1 / 6 s`), 6.2.3a (a prescribed place needs no mass), 6.2.3b (names with spaces),
  6.6.3a and 6.6.3b (`ask` of an action world at a moment read from the run) built. Chained runs (6.4.6) proposed only.
- Book worlds 2: views on the book worlds (924614f2, d3020a61), and the Eratosthenes, Kater, Ptolemy and heavy-beam
  worlds.

## This thread's pieces

All on `cloud/lang-continue-gaps2`, off `origin/main` 1fb02aa4-era main (fetched 23:45 UTC), in this order:

| Piece | Head | State |
|---|---|---|
| Chained runs, rule 6.4.6: `start from WORLD at MOMENT` (a time, a watch, `LABEL[k]`, `end`) | `e43636c2` | Built (`simulation/language/handover.py`, hooked in `pipeline.check`); three tests; spec 6.4.6 marked built; `GALILEO_116V_RAMP` and `GALILEO_116V_FLIGHT` run (1538.09 punti against √(20 hH/7) = 1538.06 and Galileo's 1500). Left out: the handed range carried through an action world's run; a lock entry for the chained-from world. |
| A rational exponent `^(p/q)`, rules 4.4b and 5.3a | `f0e1525b` | Built through parser, printer, types (E402 where the dimension does not take the power), evaluation, answers, the action IR (`{"pow", "n", "q"}`), the action, field and equation worlds and the emitter; `mathematics.numbers.rational_power` with the slope zero where du is exactly zero and a > 1/2, so `dot(B.v, B.v)^(3/2)` runs from rest; two tests. |
| A unit's symbol as a name (A, B, C, c, s, g, day) | `7f8003ec`, `82e9e444` | E303 naming the unit instead of E200; a let refused as a unit no longer ends in E901 on line 1; two tests. |
| Worlds: `CONICAL_PENDULUM` | `82e9e444` | Three circles in a parabolic bowl in one period, 1.41776 s against 2π√(p/g); series panel and zoom. |
| Worlds: `GALILEO_CHORDS_TWO_*`, `GALILEO_CHORDS_FOUR_*` | `8f4ae929` | Two and four chords chained at their corners: 0.598380 s and 0.592785 s, each against its closed form to 1e-6; written by `tools/book_figures/galileo_chords_worlds.py`. |

The language suite (`tests/test_architecture.py` and `tests/test_language_*.py`, sandbox test left out for want of
libEGL here) fails 57 tests on `main` itself at 23:45 UTC; the branch's run after the chained runs failed the same 57.

## Next, in order

1. `JUPITER_MOONS_THIRD_LAW` (written, running: four moons from circles at their mean distances, checked against
   Newton's table with Jupiter's J2 as the model error).
2. An `anchor` with a mass in `gravitation on`, and a sum over a list of bodies (the shell of 162 points).
3. The remaining (needed) worlds of Part I in OUTLINE.md, and their views.
