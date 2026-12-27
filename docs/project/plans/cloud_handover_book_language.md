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

| Piece | Branch, head | State |
|---|---|---|
| Chained runs, rule 6.4.6: `start from WORLD at MOMENT` (a time, a watch, `LABEL[k]`, `end`) | `cloud/lang-continue-gaps2` `e43636c2` | Built and tested (`tests/test_language_gaps.py`, three tests); spec 6.4.6 marked built; worlds `GALILEO_116V_RAMP` and `GALILEO_116V_FLIGHT` run (1538.09 punti against √(20 hH/7) = 1538.06 and Galileo's 1500); OUTLINE's Chapter 6 entry marks them (runs). Left out: the handed range carried through an action world's run, a lock entry for the chained-from world. |

## Next, in order

1. A non-integer exponent (E217): `(𝐯·𝐯)^(3/2)` and the power 1 + 4/243 of Chapter 10.
2. Names that collide with a unit or constant (A, B, C, c, s) refused with a message that says so.
3. An `anchor` with a mass, and a sum over a list of bodies (the shell of 162 points).
4. The remaining (needed) worlds of Part I in OUTLINE.md, and their views.
