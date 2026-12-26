# Research dossier: Interlude B, Stepping a law

Every quotation, figure and attribution in `docs/book/src/interlude-b-stepping-a-law.md`, with its source, the place
in it, and how it was read. Written 2026-12-27; replaces no earlier file. Citation keys are those of
`docs/book/references.json`. What was not read in its source this session is marked "Not read".

## Euler

| Claim | Source | Locus | How read |
|---|---|---|---|
| Problem 86: "The preceding method for approximating the integral is to be perfected more, so that it differs less from the true value"; the error "arises thus, since through the individual intervals the function V is considered as constant"; A, B, C, D the derivatives at (a, b); y = b + Aω + ½Bω² + ⅙Cω³ + ¹⁄₂₄Dω⁴ + etc.; B = (dV/dx) + V(dV/dy) | `euler1768institutiones` | vol. I, sec. II, chap. 7, §656 | Read 2026-12-27 in Ian Bruce's translation with the Latin (e342ch7.pdf on the Euler Archive mirror at eulerarchive.maa.org), English and Latin side by side |
| §658: "If we take only the first two terms of the series found, so that there shall be y = b + Aω, the preceding determination will be in place, from which likewise it is apparent that the whole error here to be equal to the sum of the following terms together" | `euler1768institutiones` | §658 | Read, as above; Latin "unde simul patet errorem ibi commissum sequentibus terminis iunctim sumtis aequari" |
| §659: not too large intervals, "especially if the quantities B, C, D etc. are not very great" | `euler1768institutiones` | §659 | Read, as above. §657 is not quoted: Bruce renders "intervalla quantumvis magna" as "intervals with a certain size", where the Latin says intervals as large as one pleases |
| §662: dy = dx(xx + yy); A = aa + bb, B = 2a + 2aab + 2b³, C = 2 + 4ab + 2a⁴ + 8aabb + 6b⁴; D with six terms, E with eight | `euler1768institutiones` | §662 | Read, as above. B and C checked in the text by B = V_x + V V_y and C = B_x + V B_y. Bruce's E prints 136a⁴b⁴ where his d⁵y/dx⁵ has 136x⁴y²; not used |
| §652: "yet meanwhile the errors in the individual points are joined together, and even if they are much smaller, on account of the multitude of these they add up" | `euler1768institutiones` | §652 | Read, as above; Latin "ob multitudinem coacervantur" |

## The rules and their history

| Claim | Source | Locus | How read |
|---|---|---|---|
| Newton's polygon of Book I, Prop. 1 is the Störmer–Verlet scheme; Störmer's use for charged particles; Verlet 1967 | `hairer2003geometric`, `verlet1967computer` | §1.3 | Not read this session (the cloud draft's citation, kept) |
| Kutta 1901 after Runge 1895, a family of rules evaluating the rate inside the step | `runge1895numerische`, `kutta1901beitrag` | | Not read |
| The order conditions of RK4 (eight for order 4) | `hairer1993solving` | sec. II.1–II.2 | Not read this session |
| Symplectic rules follow a modified energy over exponentially long times | `hairer2003geometric` | §§4–5 | Not read this session |
| Richardson 1910 (the masonry dam, h² f₂ + h⁴ f₄), 1927 "the deferred approach to the limit" | `richardson1911approximate`, `richardson1927deferred` | §1.2 | Not read this session |
| The derivatives of a central pull, ∂a_i/∂x_j = −μ(δ_ij r² − 3 x_i x_j)/r⁵ | Derivation | | Worked from 𝐚 = −μ𝐫/r³ |
| Taylor's theorem with Lagrange's remainder; the order proofs of Störmer–Verlet, the midpoint rule and RK4 on dy/dt = λy; the global bound; the stability factors | Derived in the text | | |

## The runs

| Claim | Source | Locus | How read |
|---|---|---|---|
| The opening table (misses 4.61, 0.180, 0.220, 0.000 55 m; energy changes), the sweep's misses and observed orders, Richardson's estimates, the ten- and hundred-orbit energies | The engine | `tools/book_figures/part2_motion_runs.py KEPLER_STEP_SWEEP` → `part2_motion_runs.json`, world `worlds/book/KEPLER_STEP_SWEEP.scene` | Run 2026-12-26 (cloud lane); repeated 2026-12-27 in parts under three minutes: every end place and energy the same to the last bit. 28 one-orbit runs, 26 s |
| The solver's default rule for the Kepler world is Störmer–Verlet; the line `integrator forward_euler` (stormer_verlet, implicit_midpoint, rk4) under `theory newtonian` sets the rule | The engine | `simulation/language/action.py`, `with_its_integrator` (A10.9) | Checked 2026-12-27 by building the world with each line |
| The spring's factors per step (Euler 1.1180 at 0.5, 2.1471 at 1.9; Störmer–Verlet 1.2213 at 2.01; RK4 0.8009, 0.9307, 1.1931) | The engine | `part2_motion_runs.py SPRING_STABILITY`, world `SPRING_STABILITY` | Repeated 2026-12-27, the same |
| The landing at 11.033 141 770 929 s within ±4 × 10⁻¹² s, labelled estimated | The engine | `python tools/world.py run worlds/book/PROJECTILE_WITH_DRAG.scene` | Run 2026-12-27 (31 s) |
| The quotient's errors in binary64 (0.061 m/s² at 1 m ... 0.043 m/s² at 10⁻¹⁴ m) | Arithmetic | `tools/book_figures/intb.py` | Computed at build |
