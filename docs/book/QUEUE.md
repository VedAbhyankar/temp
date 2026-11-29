# The book's queue

Written 2026-10-19 by the coordinating session from the owner's note of that day (item 123). One agent writes the
book. Its work is this queue, a graph of tasks: each task names the tasks it comes after, and the lane takes the
first task, in the order listed, whose predecessors are done. The front's review lane merges each pushed stretch into
`main`; the book lane does not wait for the merge before it starts the next task.

A task done is struck from here in the commit that pushes it, with its branch and hash.

Every task, in every stage, carries the thread from discrete to continuous (owner item 86,
`docs/project/plans/discrete_to_continuous.md`, section 4). Wherever the argument passes from a discrete description to a
continuous one, in the mathematics (sums to integrals, steps to flows, differences to derivatives, the float to the
real) or in the physics (bodies to densities, carriers to currents, molecules to a fluid, masses to a string, a
lattice to a field), the text motivates the passage: why the continuous picture is wanted, the theorem or model that
licenses it with its criterion and its error, and the evidence that the discrete picture is the true one where it is.
The stage-2 revision checks every chapter for it.

## Stage 0. Written, waiting for the merge (review lane)

| Stretch | Branch | Head |
| --- | --- | --- |
| ~~23. The same speed for everyone~~ | `book/ch23` | d881b678, merged at c091e545 |
| ~~12. Constraint and friction~~ | `book/chapters-2` | 4cd21e13, merged at 7961a4ed |
| ~~25. Clocks in gravity; 26. Orbits in curved spacetime~~ | `book/gravitation` | 807c448c, merged at f37eb924 |
| 30. Flow | `book/quanta` | f3a05c67 |

## Stage 1. The missing text, in reading order

| Task | Comes after | Starts from |
| --- | --- | --- |
| ~~G1. 24, spacetime dynamics~~ | 23 | done: `book/ch24` at cd8128d0 |
| ~~G1a. The dossier of 23 (the review lane's note of 2026-10-19)~~ | 23 | done with 24's: `book/ch24` at cd8128d0 |
| ~~G2. 15, Lagrange~~ | 14 | done: `book/ch15` at dc28960a |
| ~~G3. 16, Hamilton, phase space and chaos~~ | G2 | done: `book/ch16` at 4c28a721 |
| ~~G3a. The typed figures of Chapters 25 and 26 (listed in merge f37eb924's message) and of the "In the simulation" blocks of Chapters 23 and 30, read through `{{eval}}` (the review lane, 2026-10-19)~~ | 23, 25, 26, 30 | done: `book/typed-figures` at 93e9ab64, with Chapter 16's Shinbrot comparison in both uncertainties |
| ~~G3b. The dossiers of Chapters 25, 26 and 30 (the review lane, 2026-10-19)~~ | 25, 26, 30 | done: `book/dossiers-25-26-30` at 45e85bd0, stacked on `book/typed-figures` |
| ~~G4. Interlude D, the geometry of numerical integration~~ | G3 | done: `book/interlude-d` (the exponential estimate's proof and three sources left Untraced in its dossier) |
| ~~G5. 18, induction~~ | 17 | done: `book/ch18` (Lenz's German original, Faraday's diary and the journal's pages of Levin's paper left Untraced in its dossier) |
| ~~G6. Interlude C, solving many contacts at once~~ | 12 | done: `book/interlude-c` from 6c314343 |
| ~~G7. 27, light past the Sun~~ | 26 | done: `book/ch27`, the second half (VLBI, the delay, the lens, the ending, problems) on the first |
| ~~G8. 28, gravitational waves~~ | G7 | done: `book/ch28`, the second half (de/dt and a(e), the chirp at leading order and 1PN, GW150914 told from Abbott et al. 2016 and beyond every order in its band, the ending into Interlude F, five problems) on the first |
| ~~G9. Interlude F, curvature~~ | G8 | done: `book/interlude-f`, the first half (F.1 to F.6), and `book/interlude-f-2`, the second (Gauss's theorem for every surface, the symmetries, Ricci, Bianchi and Einstein, tides as curvature, Riemann's lecture, six problems) |
| ~~G10. 31, the black body~~ | 30 | done: `book/ch31`, the first half (the cavity, the modes counted with their edge term, Rayleigh–Jeans, the displacement law, Planck 1901, FIRAS), and `book/ch31-2`, the second (Einstein 1905 and 1917, the count of quanta in cells, σ, seven problems) |
| G11. 32, waves of matter | G10 | |
| G12. 33, the hydrogen atom | G11 | |
| G13. Interlude G, unitary steps and eigenvalues | G12 | |
| G14. 34, spin and entanglement | G12 | |
| G15. 35, the nucleus | G14 | |
| G16. 36 to 38, the stars | G15, G10 | |
| G17. 39 and 40, relativistic quanta | G16, 24 | |
| G18. 41 to 44, fields of quanta | G17 | |
| G19. 45 and 46, the cosmos | G18, G9 | |
| G20. The epilogue | G19 | |

A tier built or re-opened after this date brings its stretch into this stage, ahead of the tasks not yet begun (item
119).

## Stage 2. The revision of the text, after every task of stage 1

The existing chapters rewritten as one argument under the whole-arc notes (items 59, 86, 113, 118) and against every
entry of `FEEDBACK.md`, in reading order: 5, 6, 7, 8, 9, Interlude B, 10, 11, 13, 14, 17, 19, Interlude E, 22; then
Chapters 1 to 4, Interlude A and the stretches of stage 1, read again as parts of the whole.

Repetitions to resolve in the revision (the review lane, 2026-10-19):

- Hafele and Keating's clocks, NTS-2 and Ashby's offset are told in both Chapter 24 (Section 24.7) and Chapter 25:
  one telling, the other a reference to it.
- Chapter 25 proves again the Taylor theorem with Lagrange's remainder that Chapter 3 proves: a reference to Chapter
  3 in its place.

## Stage 3. Last (item 118)

The chapter cuts, the exercises, the notes, the appendices and the indexes, made once the whole text stands.
