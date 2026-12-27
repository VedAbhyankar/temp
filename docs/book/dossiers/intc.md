# Research dossier: Interlude C, Solving many contacts at once

Every quotation, figure of data and attribution in `docs/book/src/interlude-c-solving-many-contacts-at-once.md`, with
its source, the place in it, and how it was read. Written 2026-12-27 with the rewritten interlude; the dossier of the
earlier text is `docs/book/earlier/dossiers/intc.md`. Citation keys are those of `docs/book/references.json`. What was
not read in its source this session is marked "Not read".

## The conditions of contact

| Claim | Source | Locus | How read |
|---|---|---|---|
| The conditions g ≥ 0, λ ≥ 0, gλ = 0 named after Signorini; his problem of an elastic body on a rigid support with an unknown region of contact, set out in a short note of 1933 and a course of 1959 | `signorini1959questioni` | | Not read. The attribution and the dates as the Wikipedia article "Signorini problem" gives them, read 2026-12-27; the article cites the 1959 paper (Rendiconti di Matematica e delle sue Applicazioni (5) 18, 95–139) and does not name the 1933 note. A paper of Signorini's in the Annali della Scuola Normale Superiore di Pisa (2) 2 (1933), 231–251, "Sopra alcune questioni di statica dei sistemi continui", was found on Numdam; whether it is that note was not checked |
| The velocity-level conditions; restitution as u ≥ −e u⁻; Coulomb's bound and the cone | Stated in the text | | Coulomb's law as Chapter 15 gives it from `coulomb1785machines` |
| A = J M⁻¹ Jᵀ symmetric and semidefinite; the change of kinetic energy f(λ); the LCP as the least of f; existence and uniqueness for definite A, uniqueness of the velocities for semidefinite A | Proved in the text | | The classical arguments, the book's own; no attribution made |
| The box's matrix 3.4 and −1.4 kg⁻¹; the impulse m g dt/2 a corner | Computed | `intc.box_matrix` | I = m(w² + h²)/12 |
| The three discs: λ = (4/3, 2/3) m v₀, velocities (−1/3, 2/3, 2/3) v₀ | Derived in the text | | Checked by the run of `CRADLE_RIGID_TOUCHING` (below) |

## The linear complementarity problem

| Claim | Source | Locus | How read |
|---|---|---|---|
| "Given a real p-vector q and a real p x p matrix M, find vectors w and z which satisfy the conditions"; (1) w = q + Mz, w ≥ 0, z ≥ 0; (2) zw = 0 | `cottle1967complementary` | §1, p. 1 | Read 2026-12-27 in the DTIC scan (AD0653874), its OCR text, through a web reader that answered in short quotations; (2) is printed as the scalar product of z and w, written zᵀw in the forms block |
| Theorem 12: "The principal pivoting method terminates in a solution of (1), (2) if M has positive principal minors (and, in particular, if M is positive definite)." | `cottle1967complementary` | Theorem 12, p. 32 | As above, read in two pieces; the OCR prints "miaors" |
| Their method after Lemke's; Lemke, "Bimatrix equilibrium points and mathematical programming", Management Science 11 (1965) | `cottle1967complementary`, `lemke1965bimatrix` | §§2–3, p. 26; their reference [16] | Cottle and Dantzig's report read as above (§2 is "Lemke's iterative solution of the fundamental problem"; §3 says their principal pivoting method "predates that of Lemke"). Lemke's paper: Not read (Crossref) |
| The report printed in Linear Algebra and its Applications 1 (1968), 103–125 | Crossref | | Confirmed 2026-12-27; the journal version Not read |
| The meeting of linear and quadratic programming and bimatrix games in the problem | `cottle1967complementary` | title, §2 | Read as above, at the level of the section titles |

## Projected Gauss–Seidel and sequential impulses

| Claim | Source | Locus | How read |
|---|---|---|---|
| "This is an iterative algorithm based on matrix splitting" | `catto2005iterative` | §7 | Read 2026-10-19 in the author's PDF (earlier dossier); confirmed 2026-12-27 through a web reader |
| "Bounds are handled by simple clamping, which is surprisingly effective." | `catto2005iterative` | §7.2 | Read 2026-12-27 through a web reader on the author's PDF at box2d.org |
| "According to Cottle [4], convergence is guaranteed if JB is positive definite." | `catto2005iterative` | §7.2 | Read 2026-10-19 (earlier dossier). His [4] is Cottle, Pang and Stone, *The Linear Complementarity Problem* (1992): Not read |
| The update as the least of f along one axis; the decrease ½ Aᵢᵢ t²; the convergence proof | Proved in the text | | The classical argument (its literature, Cryer 1971 and Cottle, Pang and Stone 1992, Not read), so no attribution |
| Sequential impulses as the same iteration on the velocities | `catto2005iterative`; the engine | | Catto's later slides (`catto2006sequential`) not reread; the identity shown in the text and in `physics/constraints/constraint.py` |
| The proof does not cover friction rows, whose bound moves | Stated in the text | | Reasoned from the update |

## The rate of the passes

| Claim | Source | Locus | How read |
|---|---|---|---|
| Jacobi's eigenvectors cos((j − 1)θ), θ = (2k − 1)π/(2n); ρ(GS) = ρ(J)² for a tridiagonal matrix; ρ = cos²(π/(2n)) | Proved in the text | | The relation is Young's (thesis, Harvard 1950): Not read, so it is proved without attribution. Checked by `intc.gs_rate(intc.column(n, 1))` against cos²(π/(2n)), 0.75 and 0.975 528 for n = 3, 10 |
| 0.933 n² passes a factor of ten | Arithmetic | | 4 ln 10/π² = 0.9332 |
| Boxes on two corners: 0.821 (three) and 0.9826 (ten), 11.7 and 131 passes | Computed | `intc.gs_rate(intc.column(n))` | Power iteration, 3000 sweeps, recomputed 2026-12-27: 0.821 335, 0.982 615 |
| ρ = m₂/(m₁ + m₂); 0.990 and 231 passes for 1 kg on 10 g; 0.0099 the other way | Derived; computed | `intc.gs_rate(intc.column(2, 1, masses))` | 0.990 099, 231.4 passes |
| "heavy objects can support light objects, but not vice-versa" | `catto2005iterative` | §9.2 | Read 2026-12-27 through a web reader (the sentence opens "This leads the the design principle:") |
| Jacobi on the column of three boxes diverges (problem) | Computed | | Eigenvalue −1.634 at θ = 5π/6, checked 2026-12-27 by the matrix of `intc.column(3)` |

## Warm starting

| Claim | Source | Locus | How read |
|---|---|---|---|
| "by caching the constraint force multiplier λ, we can improve the solution over several time steps" | `catto2005iterative` | §8 | Read 2026-10-19 and 2026-12-27 |
| "a stack of three boxes simulated without contact caching" and "a stack of ten boxes simulated with contact caching"; the first unstable, the second standing | `catto2005iterative` | §9.1, Figures 5 and 6 | The phrases read 2026-12-27 through a web reader; "unstable" and "stable" as the earlier dossier quotes §9 ("Without contact caching, a stack of three boxes is unstable"; "a stack of ten boxes is stable") |
| The first-step impulses 0.011 51 and 0.012 97 N s, 0.831 of 3 m g dt = 0.029 46 N s; the sinking 2.58 mm/s and residual 1.9 × 10⁻³ m/s at 0.2 s; ten boxes 21.4 mm/s at 30 ms | The engine | `STACK_THREE_FROM_NOTHING`, `STACK_TEN_FROM_NOTHING` | `intc_runs.py rigid`, run twice 2026-12-27, every logged figure the same |
| With the memory: residuals 1.26 × 10⁻⁸ and 9.5 × 10⁻¹¹ m/s at 1 s, the corners 0.014 734 and 0.014 726 N s, the top box 1.4 × 10⁻⁹ m/s; ten boxes at 100 ms, residual 9.3 × 10⁻¹⁰ m/s, the floor 10 m g dt to five figures, the late factor 0.973 a pass | The engine | `STACK_THREE_REMEMBERED`, `STACK_TEN_REMEMBERED` | As above; the late factor by `intc.late_rate` |

## Events and steps

| Claim | Source | Locus | How read |
|---|---|---|---|
| The bouncing ball's T = 2v/(g(1 − e)), 1.018 s | Derived in the text | | |
| Moreau 1988: velocity jumps, impulses as measures in time, each step a problem of complementarity for the velocities at its end | `moreau1988unilateral` | | Not read: Crossref confirms title, book (Nonsmooth Mechanics and Applications, CISM Courses and Lectures 302, Springer 1988) and pages 1–82; the description is the standard account of the method, and the abstract of Stewart and Trinkle's paper names Moreau's velocity-based approach |
| Jean's non-smooth contact dynamics, with Coulomb's friction, for collections of many bodies, granular materials and walls of stone blocks among them | `jean1999nonsmooth` | abstract | Not read beyond the abstract (a catalogue page giving it, 2026-12-27) |
| Stewart and Trinkle: an implicit step with inelastic impacts and Coulomb's friction that keeps the bodies from passing into one another | `stewart1996implicit` | abstract | Not read beyond the abstract, in the University of Iowa's repository record, 2026-12-27 |
| Anitescu and Potra: the step of many rigid bodies with friction as a linear complementarity problem that always has a solution | `anitescu1997formulating` | title | Not read: the title, and Crossref's record (Nonlinear Dynamics 14 (1997), 231–247) |
| The cradle of balls 0.1 mm apart: ball 5 at 0.316 835 m/s and the others at rest | The engine | `NEWTONS_CRADLE_GAPS` | `intc_runs.py cradles`, run twice 2026-12-27 |

## Inside a contact

| Claim | Source | Locus | How read |
|---|---|---|---|
| Hertz's law F = K x^{3/2} for two spheres; K = (4/3) E* √R* | `hertz1882` | 168–171 | Read for an earlier chapter (dossier `earlier/dossiers/11.md`), not reread; the form with E* and R* is the modern one |
| E = 210 GPa, ν = 0.30 for carbon steel | Nominal values | | Labelled nominal in the text; no source of measurement |
| ∫₀¹ (1 − y^{5/2})^{−1/2} dy = 1.4716 | Computed; `hertz1882` | 170 | By the midpoint rule after y = 1 − z² (`intc_runs._hertz_integral`) and as √π Γ(7/5)/Γ(9/10); Hertz prints the constant (Chapter 15's dossier) |
| x_max = 8.150 μm, t = 75.71 μs at 0.316 84 m/s | Computed | `intc_runs.json` cradles | Closed forms; the runs' blow agrees |
| The opening table: Hertz −0.0711, −0.0303, −0.0145, 0.1270, 0.9888; linear −0.1323, −0.0753, −0.0310, 0.2962, 0.9424; momentum and energy kept to eight figures | The engine | `NEWTONS_CRADLE_HERTZ`, `NEWTONS_CRADLE_LINEAR` | `intc_runs.py cradles`, emitted Störmer–Verlet at 0.25 μs, run twice 2026-12-27, the same to the last bit |
| "From their simulations of a five-ball cradle, Herrmann and Seitz found that after the first collision, balls 1, 2, and 3 move backward, while balls 4 and 5 move forward with ball 4 carrying about 12% of the initial momentum of the incident ball." | `hutzler2004rocking` | §I | Read 2026-12-27 in the copy at the University of Toronto's practical laboratory, through a web reader, in three pieces. Herrmann and Seitz's paper (`herrmann1982ballchain`): only its abstract read, so they are cited through Hutzler and his coauthors |
| "We tested removing the multiball collisions by introducing very small gaps, Dx, between the balls in the simulation"; gaps of about 0.1 mm | `hutzler2004rocking` | §VI | As above; the text paraphrases the first clause in quotation marks and gives the size |
| The outcome independent of K (proof); the stiffened runs equal to six figures | Proved; the engine | `hertz_stiff`, `linear_stiff` in `intc_runs.json` | Run twice 2026-12-27 |
| The gap sweep: compression 26, 4.1 and 1.6 times the gap give 0.9932, 0.999 36 and 0.999 99; below, within 10⁻⁶ | The engine | `NEWTONS_CRADLE_GAPS` at nine stiffnesses | As above |
| The step sweep: second order; at 0.25 μs, 1.2 × 10⁻⁶ of the striker's speed against the run at 62.5 ns, about 1.3 × 10⁻⁶ in all; energy to 5 × 10⁻⁹ | The engine | `step_sweep` in `intc_runs.json` | As above |

## The dominoes

| Claim | Source | Locus | How read |
|---|---|---|---|
| Van Leeuwen's model: dominoes that only rotate and do not slip on the table, and stay in contact once struck, with Coulomb's friction between them | `vanleeuwen2008domino` | §§1–2 | Read 2026-12-27 in the arXiv PDF (physics/0401018, the version dated February 2, 2008), through a web reader |
| Table 1, d/h = 0.179, s/h = 0.5: 1.678 65 frictionless, 1.447 71, 1.272 72, 1.134 20 for μ = 0.1, 0.2, 0.3 | `vanleeuwen2008domino` | Table 1 | As above |
| "Their values seem to correspond best with the friction coefficient μ = 0.3"; μ = 0.2 estimated "by estimating the angle of the supporting table at which dominoes start to slide" | `vanleeuwen2008domino` | §10 | As above; MacLachlan, Beaupre, Cox and Gore, SIAM Review 25 (1983) 403, his [6]: Not read |
| Larham's measured waves: "all the reliable data points give normalised wave speeds in the range ∼1−1.6" | `larham2008validation` | §6 | Read 2026-12-27 in the arXiv PDF (0803.2898) through a web reader; his H is the height |
| The domino's size: 48 mm by 24 mm spacing, 8.592 mm thick (d/h = 0.179, s/h = 0.5), 8.5 g | Chosen | `intc_worlds.py` | Van Leeuwen's ratios at a common domino's height; the mass a nominal value |
| The pull at the table 9.8202 m/s² | The engine | `intc_runs.json` dominoes, `g` | The planet's pull at the table in the world |
| Wave speeds 1.6785 (stiff), 1.6746 (soft), 1.2713 (μ = 0.2) √(g h); the lean 1.304 02 rad (stiff) and 1.304 11 rad (soft) against arccos(d/(s + d)) = 1.304 02 rad | The engine | `DOMINO_ROW_STIFF`, `DOMINO_ROW`, `DOMINO_ROW_FRICTION` | `intc_runs.py dominoes`, emitted RK4, run twice 2026-12-27, the same to the last bit |
| The rigid row stops at 0.1005 s, the first domino's angle beyond ±8 rad (A7.19) | The engine | `DOMINO_ROW_RIGID` | `intc_runs.py rigid`, 2026-12-27 |

## The engine (sim blocks)

| Claim | Where | How checked |
|---|---|---|
| Rows, `rate`, `inverse_effective_mass` | `physics/constraints/rows.py` | Read 2026-12-27 |
| A normal row per manifold point, a friction row where the pair has friction; target −e u⁻ (A7.6), zero for a persisting row when the memory is on (A8.6) | `physics/constraints/contact.py`, `prepare` | Read 2026-12-27 (`row.persistent = settings.memory and self.began`) |
| The passes, the clamps (A7.6, A8.1), the second round of passes for rows that break loose (A8.2), ten passes by default (A7.7), no test of convergence | `physics/constraints/constraint.py`, `_passes`, `_update`, `_broke_loose`; `physics/collision/solver.py`, `ITERATIONS` | Read 2026-12-27 |
| `_largest_residual`: the largest miss of a target, a row with no push counted only while closing, a friction row at its bound not counted | `constraint.py` | Read 2026-12-27 |
| The warm start after removing the last step's applied constraint force; an impact's impulse never carried | `_solve_island`, `_remove_applied`; `ContactConstraint.impulses` | Read 2026-12-27 |
| Corrections `none`, `projection`, `baumgarte`; fraction 0.2, slop 0.01 mm (A8.7) | `constraint.py`, `CORRECTIONS`, `FRACTION`, `SLOP` | Read 2026-12-27 |
| Ranges proven for one fresh point, estimated for several (A7.9) and for Tier 8's rows (A8.8) | `physics/collision/solver.py`, `declared.py` | Read 2026-12-27 |
| `CRADLE_RIGID_TOUCHING`: −0.333 332 ± 0.0024, 0.666 666 ± 0.016, 0.666 666 ± 0.016 m/s | `intc_runs.py rigid` | Run twice 2026-12-27 |

## Not read

- Signorini's note of 1933 and his paper of 1959 (`signorini1959questioni`).
- Lemke 1965; the journal version of Cottle and Dantzig (1968).
- Moreau 1988; Jean 1999 (abstract only); Stewart and Trinkle 1996 (abstract only); Anitescu and Potra 1997 (title only).
- Cottle, Pang and Stone, *The Linear Complementarity Problem* (1992), named in Further reading; Cryer 1971; Young 1950.
- Herrmann and Seitz 1982 beyond its abstract; MacLachlan and others 1983.
- Hertz 1882, read for an earlier chapter and not reread.
