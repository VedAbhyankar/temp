# Tier 10's analytical mechanics: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 10). It audits `physics/analytical/` on `main` at c9734071: `coordinates.py`, `numbers.py`, `lagrangian.py`,
`hamiltonian.py`, `linear.py`, `integrators.py`, `krawczyk.py`, `bands.py`, `noether.py`, `brackets.py`, `modes.py`,
`central.py`, `potentials.py`, `frames.py`, `catalog.py`, `typed.py`, `action.py`, `cloud.py`, `chaos.py`,
`section.py` and `assumptions.py`, with the simulation code that enforces Tier 10's assumptions
(`simulation/lagrangian_systems.py`, the A10 lines of `simulation/scene.py` and `simulation/readings.py`, and the
registry rows A10.17 to A10.21 in `simulation/assumptions.py`). `simulation/systems.py`, named in the brief, holds
the Scene's statistical systems (A12.66 to A12.68) and no A10 line: it belongs to the Tier 12 audit.

`Quantity` belongs to the Tier 0 audit, vectors to the Tier 1 audit (its G8, the missing matrix type, and
`docs/project/plans/mathematics_advanced.md` 2.2), Tier 5's `Dual` and the integrators' error to
`docs/notes/rigor/tier5_calculus_audit.md` and `tier5_lohner_audit.md`. The float path of `numbers.py`'s sin, cos, sqrt, exp
and log is the elementary functions audit's D14, and `power`'s range exponent its D4, fixed by sprint S4 (merged:
`numbers.py:288-293` now takes `exp(a ln x)` for any exponent that is not an exact whole number); its S11 points
`_proven` at Tier 0's exp and log. Both are cited here and audited there.

Line numbers are those of `main` at c9734071. The runs are two scratch scripts; the doubtful roundings and the
closed forms were set against exact `fractions.Fraction` arithmetic.

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked whether its refusals raise with an assumption id on the line of the
check, in the form of the one named `enforce` (owner items 81 and 88, `docs/project/plans/creative_mode.md` section 1);
whether each comparison decides by the ranges, or refuses, or (item 89) subdivides and then carries a range that
covers every outcome; whether it is written in vector notation; whether the law it computes is a named function;
whether a truncated model carries its model error (`docs/guides/data.md`, "A model's own error"); whether each passage from
the discrete to the continuous is named with its criterion and its model error (item 86,
`docs/project/plans/discrete_to_continuous.md` section 1); and whether each tolerance names its derivation.

Tier 10 works in two arithmetics (`numbers.py:1-13`): the run in binary64 floats, with derivatives by the float dual
number `Jet`, and every reading in the engine's `Quantity` with Tier 5's `Dual`. The audit takes both: the proven
arithmetic against rules 1 to 8 of the sweep, and the float run as what it is, an estimate, against the rule that an
estimate is labelled with why it is one and how large it can be.

The runs:

- Störmer–Verlet on H = p²/2m + kq²/2 in exact rationals, 800 random (m, k, h, q, p) with ωh < 2, five steps each:
  the shadow energy H̃ = p²/2m + ½k(1 − (ωh/2)²)q² kept exactly and H in [H̃, H̃(1 + (ωh)²/(4 − (ωh)²))]: 7050 checks,
  0 failures. The same step in floats at ωh = 0.1 from (1, 0): H̃ drifts by 1.9e-15 of itself after 10³ steps and
  8.7e-14 after 10⁵ (D3).
- The quintic Hermite interpolant of `section.py:126-154`: each of its six basis functions at the six end conditions,
  and its rate against the derivative of the quintic, in rationals: 48 checks, 0 failures.
- `modes._proven_root`'s returned range against the bracket [lo, hi] it proved, in rationals, at 20000 random roots
  and widths: 0 brackets left uncovered.
- Krawczyk's inclusion test at `krawczyk.py:33` compares K(X)'s ends with c − r and c + r rounded to nearest. In 10019
  of 20000 random boxes fl(c − r) lies below c − r; section 4.3 proves the strict comparison sound nevertheless.
- `prove_midpoint_step` on the linear oscillator, 300 random (m, k, h, x₀, p₀), against the exact implicit midpoint
  step (I − hA/2)⁻¹(I + hA/2)z₀ in rationals: 300 steps proven, the exact step inside every box.
- Noether's verdict on a shift of x for U = kxy at the state x = 1, y = 0, ẋ = 0, ẏ = 1: "promised", while
  ṗₓ = −ky and p̈ₓ = −kẏ = −k ≠ 0 there (D1).
- `separable_mass` on T = ½m(1 + (x − 0.3 m)²/m²)ẋ² at x = 0.3 m: passes, and the simulation's `default_method`
  chooses Störmer–Verlet for it (D2).
- The double pendulum's mass matrix in the proven arithmetic by both routes: kg m², radius 5.1e-16 kg m².
- The double pendulum's modes about its proven equilibrium: λ = 5.75255836 s⁻² and 33.5283598 s⁻², each 1.31e-8 of
  itself wide, which is 2 × 1e-12 × 3⁸, a rung of the bracket ladder (G4); the period 2.61969 ± 3.4e-6 s.
- Störmer–Verlet's Jacobian for the pendulum at θ = 0.3, h = 0.01 s, in ranges: the defect entry (0, 1) is
  0 ± 1.13e-11, and `is_symplectic` says True (D6). The same in floats raises `NotSeparableError` from
  `separable_mass`, since `value != 0.0` on a `Jet` compares an object with a float and is always true (D2).

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken, or a proven quantity is refused), gap (the result holds and is wider than it need be, or a piece the
theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | lagrangian.py:131-193 | the Euler–Lagrange equations M q̈ = ∂L/∂q − Σ ∂²L/∂q̇∂q q̇ − ∂²L/∂q̇∂t, and Lagrange's identities Σ m J·(Jq̈ + a₀) = −∂U/∂q, each derivative by nested duals (A10.2) | holds | section 4.1; the directional seed along (q̇, 1) gives both mixed terms in one evaluation, a₀ is the second directional derivative of x(q + sq̇, t + s); both routes give kg m² for the double pendulum's M (run). The enclosure of each derivative is Tier 5's `Dual`, audited there |
| H2 | lagrangian.py:246-297; hamiltonian.py | H = ½(p − b)ᵀM⁻¹(p − b) − L₀; ṗ = ∂L/∂q at fixed q̇ (A10.4, A10.5) | holds | section 4.2. Rests on A10.4, which a typed T can break (D23) |
| H3 | linear.py:25-76 | L D Lᵀ in ranges; a pivot whose lower end is at or below zero refused (A10.3) | holds | each operation encloses, so the factors and the solve hold every symmetric matrix in the box (the lower triangle alone is read; the mass matrices are filled symmetric at lagrangian.py:156 and 218). L_jk L_jk d_k multiplies a range by itself and may widen (G3). The refusal names its id; its form is D20 |
| H4 | linear.py:79-104 | Gaussian elimination and the inverse, pivots chosen by the middle | holds in ranges | each pivot's division refuses a range holding zero (A0.11); the choice of pivot affects the width alone. In floats it is the float run's (D5) |
| H5 | krawczyk.py:26-73 | K(X) = c − YF(c) + (I − YF′(X))(X − c) ⊂ int X proves one zero of F in X (A10.8) | holds | section 4.3: the theorem with Y any matrix, F′ enclosed on a box holding X, and the strict float comparison sound because no float lies strictly between c − r and fl(c − r); 300 of 300 midpoint steps proven, the exact step inside each |
| H6 | krawczyk.py:140-155 | the implicit midpoint step's Jacobian is (I − hA/2)⁻¹(I + hA/2), A at the midpoint | holds | differentiate z₁ = z₀ + hX((z₀ + z₁)/2): (I − hA/2)dz₁ = (I + hA/2)dz₀. The Cayley transform of a Hamiltonian matrix is symplectic (section 4.4) |
| H7 | bands.py:14-27 | Verlet keeps H̃ exactly, and H ∈ [H̃, H̃(1 + (ωh)²/(4 − (ωh)²))] (A10.10) | holds in exact arithmetic | section 4.5; 7050 checks, 0 failures. In floats D3 |
| H8 | central.py:59-64, 108-118; potentials.py:24-30 | U = −F₀a(a/r)^(n−1)/(n − 1), dU/dr = F₀(a/r)^n; e = ((l²/r − mk)r̂ − l p_r φ̂)/(mk) | holds | section 4.9; 1 − n is exact in binary64 for 1/2 ≤ n < 2⁵³ (n − 1 is a multiple of n's spacing and no larger than n). For n below 1/2 it is rounded and not counted (D8) |
| H9 | potentials.py:16-21 | U = GMm(r − R)/(rR) with r − R = (\|x\|² + 2Ry)/(r + R) | holds | r² = \|x\|² + 2Ry + R², so r − R = (r² − R²)/(r + R) with no cancellation |
| H10 | frames.py:43-87 | tan φ = (1 − Ω²R³/GM) tan φ_plumb; the ground's axes turned by Ωt (A10.12) | holds | section 4.10; scalar times vector throughout |
| H11 | section.py:115-154 | the quintic Hermite interpolant and its rate | holds | 48 checks in rationals, 0 failures. The window is an estimate (D14) |
| H12 | action.py:29-41; cloud.py:62-76 | Richardson's factors 15 for Simpson's rule and 3 for the polygon | holds as estimates | section 4.11: Simpson's error is −(b − a)h⁴f⁽⁴⁾/180, so S_n − S_(n/2) = −15E_n; a polygon inscribed in a smooth loop errs by O(N⁻²), ratio 4. Labelled A10.10 and A10.19; their size and form are D15, D16 |
| H13 | modes.py:95-142, 189-198 | the equilibrium proven by Krawczyk with F′ = −K; each λ bracketed by a sign change of det(K − λM) worked in ranges | holds, except D10, D11 | the determinant over the box of K and M has surely opposite signs at the two ends, so every matrix pair in the box has a root between (intermediate value theorem); 20000 checks of the returned range against [lo, hi], 0 failures, Quantity's outward ends supplying the slack. `_bare` drops the dimensions for the test by hand (G2) |
| H14 | brackets.py:16-42 | {f, g} = Σ(∂f/∂q ∂g/∂p − ∂f/∂p ∂g/∂q); "surely nonzero" proves change, "agrees with zero" is evidence (A10.13) | holds in ranges | the verdict is labelled; the float branch decides on a nominal float (D5) |
| H15 | numbers.py:25-113, 246-296 | the Jet's rules with ordered tags; \|u\| and max decided by ranges or refused | holds | the product, quotient and nesting rules are the chain rule; `x.value − x.radius > 0.0` is one rounded subtraction, and rounding is monotone with 0 a float, so its sign is the exact sign; likewise fl(a) > fl(b) implies a > b. The refusals' form is D20, their outcome item 89's (sprint 11) |
| H16 | integrators.py:215-247 | Φ by one dual seed per component; ΦᵀΩΦ − Ω entrywise | holds | a range of the defect that excludes zero proves the step is not symplectic: RK4 and forward Euler are refuted by ranges. What a range holding zero proves is D6 |
| H17 | central.py:66-71 | the apse angle 2π/√(3 − n) | holds as the near-circular limit | ω_r/ω_φ = √(3 − n) from the curvature of U + l²/(2mr²) (section 4.9); a float and without its O(e²) model error (D8) |
| H18 | typed.py:36-206 | T and U read by recursive descent, no eval; U never sees a rate (A10.15) | holds | every character outside the grammar is refused with its place; the grammar has no conditional, so a typed system is a straight-line program (used in section 4.6). Figures and dimensions are D17, the refusals' form D20 |
| D1 | noether.py:117-130 | "promised": the slope of L along a symmetry is exactly zero at the states checked, "so it holds by L's form, at every state" (A10.6) | defect | an exact zero computed at a state proves nothing at other states. U = kxy at y = 0 gives the slope k y = 0 exactly, the verdict "promised", while p̈ₓ = −k (run). Section 4.6 gives the sound test: the value carries no component along the seed |
| D2 | integrators.py:69-106; lagrangian_systems.py:72-73, 119-131, 180-184 | M constant and b = 0 checked at one state, then kept (A10.9) | defect | a slope zero at a point is evidence; T = ½m(1 + (x − 0.3)²)ẋ² passes at x = 0.3 and is run by Verlet with a frozen M (run). `_surely_nonzero` passes a range holding zero as separable (item 76), and on a `Jet` it is always true (run). `default_method` probes one made-up state and swallows every `ValueError` |
| D3 | bands.py:14-27 | the band about H̃, proven, "with no growth" (A10.10) | defect | the band holds for the exact step; the float run's H̃ drifts by its rounding, 8.7e-14 of itself after 10⁵ steps (run), outside a band stated about H̃(z₀). Both functions return bare floats, and the refusal at ωh ≥ 2 decides on a float |
| D4 | lagrangian_systems.py:39-40, 393-414, 653-674 | a kept quantity judged kept when \|Q − Q₀\| ≤ 3 × Richardson's estimate + 10⁻⁹ × scale; "BROKEN" otherwise (A10.18) | defect | KEPT_SHARE = 1e-9 names no derivation; the rounding drift of a kept quantity grows with the step count (D3's run: 8.7e-14 at 10⁵ steps, so 1e-9 is passed near 10⁹ steps); three times an estimate is used as a three-standard-uncertainty rule though the estimate is no standard uncertainty; the verdict decides on floats |
| D5 | krawczyk.py:102-137; integrators.py; numbers.py; lagrangian_systems.py:293-327 | the run and its "proven" steps | defect | every step starts from a float state; `prove_midpoint_step` proves the exact solution of the discrete step's equation from that float start, which differs from the motion by the step's truncation, O(h³) each step, uncounted; the proven box is discarded and the next step starts from the float. Every reading (H, Noether's quantities, the eccentricity vector, `proven_hamiltonian`) is the value at a float state. The run is an estimate and is nowhere labelled so; its size is Richardson's estimate on the shadow run (A10.10). The float branches of `brackets.verdict`, `noether.verdict` (through `_proven`, which holds), `linear._lowest` and `is_symplectic` decide on nominal floats |
| D6 | integrators.py:250-259; lagrangian_systems.py:330-357 | "symplectic" when every entry of the defect agrees with zero within its range (A10.7) | defect | a range holding zero proves nothing (item 76): 0 ± 1.13e-11 reads True (run). The step is symplectic by a theorem (section 4.4), which the reading should cite; the check can refute and otherwise agrees. The float branch `entry != 0.0` decides on rounding noise |
| D7 | integrators.py:167-181; modes.py:100-109 | Newton's stop: max \|correction\| ≤ 4e-16 × max \|z\|, or a stall below 1e-12 × max \|z\|; 1e-15 × max(1, \|q\|) for an equilibrium | defect | the tolerances name no derivation (rule 8), and the maximum runs over coordinates and momenta of different dimensions in SI numbers (and over metres and radians in `modes`), so the stop depends on the choice of units. Any stop is sound where Krawczyk follows (the centre is free); the float run's own step (D5) uses the stop unproven |
| D8 | modes.py:51-53; central.py:66-71; cloud.py:47; action.py:51-54 | 2.0 × math.pi; 2π(1/√(3 − n) − 1) | defect | math.pi is the binary64 number 1.2e-16 below π, taken as exact by `Quantity.__truediv__` (A0.10): Tier 1's `angles.PI` holds π. `apse_turn` returns a bare float from `math`; it is the near-circular limit with no O(e²) model error; 1 − n below n = 1/2 is rounded and uncounted |
| D9 | modes.py:126-142 | ω = √λ about an equilibrium | defect | the small-amplitude limit, compared with finite swings, carries no model error (item 72). The first omitted term is computed in section 4.8: −ω₀A²/16 for the pendulum |
| D10 | modes.py:154-198 | n brackets prove the n roots | defect | each bracket holds an odd number of roots; n brackets prove n roots only when they are pairwise disjoint and det(K − λM) has degree n (det M ≠ 0). Neither is checked: two float roots 1e-13 apart can be widened into overlapping brackets around one root. The search's margin 1.01 and floor 1e-300 are unnamed (the count makes them safe, section 4.8). The refusals at 159, 182 and 198 carry no id |
| D11 | modes.py:45-49 | stable = λ.lower > 0 | defect | a λ whose range holds zero reads "not stable" with no growth rate; item 76 asks for the third answer, and item 89 for the range covering both: a frequency range from 0 and a growth range from 0 |
| D12 | modes.py:201-223 | the mode's shape, its first component above 1e-12 set to 1 | defect | floats unlabelled (rule 1); the threshold names no derivation and compares components of different dimensions. The shape can be enclosed (G5) |
| D13 | chaos.py:33-120 | the largest Lyapunov exponent, its windows, the horizon (A10.11) | defect | `separation` with its default scales 1.0 adds squares of metres, radians and momenta; the estimate is a float whose label (the windows' spread) omits three named sizes: the finite-time bias ln C/t, the rounding floor u\|z\|/δ₀ of the first separation, and the step map's own exponent against the flow's (section 4.12). `horizon` decides on floats |
| D14 | section.py:69-112, 157-177 | the crossing's window; `triangle_area`; `on_energy` | defect | the window is labelled an estimate (A10.14) with no statement of its size or of the run's own error, which it leaves out; `triangle_area` and `on_energy` return bare floats, the latter with −b + √(b² − 4ac) cancelling when b > 0; the momenta are cast with `float()` |
| D15 | action.py:29-62 | S by Simpson's rule; the wiggle η = ε sin(π(t − t₀)/τ) "zero at both ends" | defect | floats throughout; Simpson's rule is a fourth quadrature beside Tier 5's (the operators inventory, row 59); sin(math.pi) = 1.22e-16, so η(t₁) = 1.2e-16 ε where the docstring states zero. The second variation ½∫(Mη̇² − Kη²)dt is stated in the docstring and computed nowhere as a named function with its remainder (G8) |
| D16 | cloud.py:30-86 | the loop's I and its estimate; `spread` | defect | bare floats; `spread` adds squares of coordinates and momenta in SI numbers |
| D17 | typed.py:46, 180-206 | a typed figure "read as written" | defect | `float("0.1")` is the binary64 number 5.6e-18 above 0.1, taken as exact in the proven arithmetic; Tier 0's `decimal` holds the decimal figure. T is not required to be an energy: a typed T and U of one wrong dimension pass |
| D18 | catalog.py:38-46, 253, 278 | the Sun's and Jupiter's GM, Jupiter's distance, the Pantheon's latitude | defect | figures held in engine code outside the dataset records, with no uncertainty and no convention (rule 3); Jupiter's distance is Standish's mean element, a model value; the circular restricted problem leaves out Jupiter's eccentricity 0.0484, a model error not carried (item 72) |
| D19 | lagrangian_systems.py:581-586 (`_substeps`) | n = ⌈span/dt − 1e-9⌉ | defect | the margin names no derivation |
| D20 | linear.py:36; modes.py:109, 122, 159, 182, 198; central.py:50, 70; chaos.py:37, 91; section.py:173; action.py:33; lagrangian.py:44, 48, 50, 54; numbers.py:256, 268; typed.py:121, 146; krawczyk.py:129; integrators.py:76, 83, 96, 182; bands.py:25; catalog.py:52, 350 | the refusals | defect | none goes through `enforce`; lagrangian.py:49 and 55, modes.py:159, 182 and 198, central.py:70, chaos.py:38, section.py:174, action.py:34, typed.py:121 and 146, bands.py:26's float decision and catalog.py:52 carry no id; numbers.py:256 and 268 raise `ValueError` with A1.3 for an undecided branch, which is A0.11's `IndeterminateError` |
| D21 | numbers.py:193-245 | sin, cos, sqrt, exp and log of a float | defect | the elementary functions audit's D14 (bare float results), with its sprint S11 |
| D22 | lagrangian_systems.py:175-190, 581-586 | the substep `dt` | defect | `set_integrator` takes `dt.value`, a nominal float, and nothing checks the step against the motion's fastest time scale (the criterion of the passage from a flow to steps, item 86): Verlet is unstable at ωh ≥ 2, the implicit midpoint step loses accuracy there (G10) |
| D23 | lagrangian.py:246-267; typed.py:180-206; assumptions.py:45-53 | L is ½q̇ᵀMq̇ + b·q̇ + L₀ (A10.4) | defect | unenforced where it can fail: a typed T = `0.5*m*x_dot^4` is accepted, and M from the second derivative at q̇ = 0 is then zero, refused by A10.3 as if the coordinates failed, or for T with a quartic added to a quadratic, M is wrong away from q̇ = 0 and the Legendre transform q̇ = M⁻¹(p − b) is false |
| D24 | integrators.py:48, 109-153; modes.py:67-92; lagrangian.py:195-244; brackets.py:16-32; noether.py:64-101 | the partial derivative by one seed, written seven times; RK4 and Verlet again | defect | the operators rule: one named `partial` (and `jacobian`) used everywhere; RK4 and Verlet are the fourth and third copies of Tier 5's and Tier 6's (the tool's R5) |
| D25 | central.py:117-118 | e = radial r̂ + across φ̂ | defect | written as components cast to a vector, `vector(radial c − across s, radial s + across c)`, where the theory's form is a scalar times r̂ = vector(c, s) plus a scalar times φ̂ = vector(−s, c) |
| G1 | the run | a proven enclosure of the motion | gap | the trajectory is never enclosed; Lohner's method for a Lagrangian system waits on Tier 5's L2s to L6s. Until then D5's label |
| G2 | linear.py; krawczyk.py; modes.py:255-262 | matrices as lists of lists; phase points as flat lists | gap | the Tier 1 audit's G8 and `mathematics_advanced.md` 2.2: the matrix type, with Cholesky's and Krawczyk's tests as its operations, and the phase point as a vector of its own dimensions in place of `_bare` and `_units` |
| G3 | linear.py:35, 45 | L_jk L_jk d_k by two multiplications | gap | sound and wider than the square's range; a named square closes it |
| G4 | modes.py:35, 191-197 | the bracket ladder 1e-12 × 3^k | gap | the proven width is up to three times the narrowest provable (1.31e-8 of λ in the run); bisection on proven signs narrows it to the width the ranges of K and M allow |
| G5 | modes.py:201-223 | the mode shape | gap | the null vector of K − λM over λ's range can be enclosed by an interval solve of the reduced system |
| G6 | central.py:66-71 | the apse angle | gap | the exact angle is a quadrature (section 4.9), provable with Tier 5's named integral once it carries its bound |
| G7 | frames.py:56-87; datasets/constants.py:44-53 | the sphere in place of the ellipsoid (A10.12) | gap | the docstring states the sphere's gap, 0.098° against the ellipsoid's 0.191°; no run carries it as model error: for Foucault's rate Ω sin φ the latitude's 0.093° gap gives 1.4e-3 of the rate (cot 48.8° × 1.6e-3 rad) |
| G8 | action.py:12-21 | the second variation and Jacobi's conjugate point | gap | no named function; section 4.11 gives the general form ½∫(η̇ᵀL_q̇q̇η̇ + 2ηᵀL_qq̇η̇ + ηᵀL_qqη)dt with its cubic remainder |
| G9 | assumptions.py:28, 54, 122, 139, 148 | A10.2, A10.5, A10.12, A10.13, A10.14 | gap | no check is possible for a statement of method (A10.2), a choice of coordinates (A10.12) or a label (A10.13, A10.14), and A10.5 follows from A10.4; the registry says none of this (rule 6) |
| G10 | integrators.py; section.py; cloud.py; action.py | the passages from discrete to continuous | gap | four passages: the flow stepped at h (criterion ω_max h, error Richardson's), the run's samples joined by the quintic (criterion ωh, error O(h⁶) estimated), the loop by its polygon (criterion the neighbours' spacing against the loop's curvature radius, error O(N⁻²)), the action by Simpson's sum. Each is named with its estimate; none computes its criterion as a number of the run or refuses where the expansion breaks down (a filament: successive Richardson differences stop shrinking) |

### The tool's 94 findings

`docs/notes/RIGOR_AUDIT.md` lists 94 findings for `physics/analytical`. Ruled: 37 defects, 21 gaps, 36 false
positives.

R1, bare floats (41): 24 defects, 7 gaps, 10 false positives.

- Defects: action.py:53, 54 (D15, D8); bands.py:17, 27 (D3); central.py:71 twice (D8); chaos.py:45, 60, 93, 120
  (D13); cloud.py:84, 86 (D16); modes.py:53 (D8); numbers.py:161, 198, 201, 209, 212, 221, 224, 234, 243 (D21, the
  elementary functions audit's D14 and S11); section.py:157, 168 (D14).
- Gaps: action.py:41, 62; cloud.py:71, 76; section.py:112, 129, 143: labelled estimates of the float run (A10.10,
  A10.14, A10.19) carried as bare floats, which the labelled-estimate form of the Tier 5 audit (Tier 9's sprint 14)
  will carry.
- False positives: catalog.py:130 (0.5 is exact, the operands quantities in the proven arithmetic); central.py:64 and
  potentials.py:30 (n − 1 exact, H8); potentials.py:21 (H9); cloud.py:49, 50 (the start's points are any loop: its
  area is measured from the polygon; πab is never used); linear.py:126 (the identity's 0 and 1); numbers.py:322, 331
  (the exact zero slope of a value that never saw the seed), 328 (0.0 times a dimension is an exact zero quantity).

R2, tolerances (4): 4 defects. integrators.py:177, 178 and modes.py:106 (D7); modes.py:222 (D12).

R3, data (3): 1 defect, 1 gap, 1 false positive. integrators.py:177's 4e-16 is a defect (D7). modes.py:162's 1.01 is
a gap: a search margin the root count makes safe (section 4.8), unnamed on its line. action.py:41's 15 is exact,
2⁴ − 1 from Simpson's order (H12).

R4, assumptions (33): 5 defects, 8 gaps, 20 false positives.

- Defects: assumptions.py:45, A10.4 has no check where one is possible (D23); integrators.py:255, the check returns
  "symplectic" on agreement (D6); noether.py:125, the exact zero taken as a promise (D1); lagrangian.py:48, the raise
  on line 49 carries no id (D20); typed.py:188, A10.15's refusal is the parser's `TypedError` with no id (D20).
- Gaps: action.py:41 (A10.10, a label); assumptions.py:28 (A10.2), 54 (A10.5), 122 (A10.12), 139 (A10.13), 148
  (A10.14), the registry's reason missing (G9); chaos.py:111 (A10.11 decided on floats, D13); section.py:82 (A10.14's
  window without its size, D14).
- False positives: assumptions.py:63 (A10.6 is enforced by `noether.verdict`, a verdict that labels and does not refuse) and 73
  (A10.7 likewise by `is_symplectic`); brackets.py:39 (A10.13's verdict); catalog.py:37 (a parameter, A5.30 Tier 5's);
  central.py:39, 94 (the metric's set and its arithmetic; the raise is at line 81 and in `absolute` and `larger`), 57
  (the what-if flag); frames.py:62, 77, 79, 82 (comments naming the formula, A10.12 a choice of coordinates);
  integrators.py:26, 128 (the limit and the call; the raises at 77, 84, 96 and 183); krawczyk.py:22, 23, 34, 73 (the
  constants and the failed test's `None`, refused at 129; the test itself holds, H5); lagrangian.py:141 (the raise is
  linear.py:37); noether.py:127, 129 (the verdict's other two branches, labelled).

R5, duplicates (13): 3 defects, 5 gaps, 5 false positives.

- Defects: integrators.py:48 (RK4) and 122 (Verlet), modes.py:67 (a gradient by seeds) (D24).
- Gaps: numbers.py:193, 204, 215, 227, 237, dispatchers to Tier 5's and Tier 9's functions for quantities, which the
  elementary functions audit's S11 points at Tier 0's single family.
- False positives: modes.py:242 (calls Tier 0's sqrt); central.py:108 and section.py:115, 126, 139 (the tool's
  "complex multiply" pattern matches a product of a cosine and a sine; no complex product is computed).

## 3. Dimensions, vector notation and named laws

Dimensions. In the proven arithmetic every coordinate carries its dimension (`coordinates.py:16-55`), the momenta
J s/[q], the seeds' slopes the dimension of the value over the coordinate's, and an addition of unlike dimensions
raises (A0.5): the audit's first script built U = kxy with k in N/m² and the engine refused the sum of T and U. The
breaks are in the float run and its readings, where SI numbers of unlike dimensions are compared or summed: Newton's
stop (D7), the mode shape's threshold (D12), the twins' separation (D13), the cloud's spread (D16), Krawczyk's
residuals made dimensionless by dropping the dimension (`modes._bare`, G2) where the midpoint step divides by a unit
(`krawczyk._units`), and a typed T not required to be an energy (D17).

Vector notation. Places are written as scalars times vectors (`places` of every catalogue entry; `frames.turning`;
`frames.on_turning_planet`). The eccentricity vector is components cast to a vector (D25). `Arrow`, the float run's
vector, mirrors Tier 1's operations. Phase points are flat lists (G2).

Named laws. The Euler–Lagrange equations (`accelerations`), the Legendre transform (`hamiltonian`, `velocities`),
Hamilton's equations (`phase_velocity`), Noether's charge (`kept_quantity`), the Poisson bracket, Liouville's
invariant (`PhaseCloud.invariant`), Bertrand's apse angle (`apse_turn`), the Laplace–Runge–Lenz vector
(`eccentricity_vector`), the shadow energy, Krawczyk's operator and the planet's pull are named functions. Missing:
the second variation and Jacobi's conjugate point (G8), the geocentric latitude of a plumb line (inline in
`on_turning_planet`, G7), and the frequency's amplitude correction (D9).

## 4. The proofs the sprints rest on

### 4.1 The Euler–Lagrange equations by seeds (H1)

With L(q, q̇, t), d/dt ∂L/∂q̇ᵢ = Σⱼ ∂²L/∂q̇ᵢ∂q̇ⱼ q̈ⱼ + Σⱼ ∂²L/∂q̇ᵢ∂qⱼ q̇ⱼ + ∂²L/∂q̇ᵢ∂t. The last two terms are the derivative
of ∂L/∂q̇ᵢ along the direction (q̇, 0, 1) in (q, q̇, t); `_lagrangian_equations` seeds q with q̇ and t with 1 under one
tag (`along`), and q̇ᵢ under an inner tag, so the nested slope is exactly that sum. M q̈ = ∂L/∂q − (that sum).

From places, T = Σ ½mₖ ẋₖ·ẋₖ, ẋₖ = Σ Jₖᵢq̇ᵢ + ∂ₜxₖ, and Lagrange's identities ∂ẋₖ/∂q̇ᵢ = Jₖᵢ and
d/dt Jₖᵢ = ∂ẋₖ/∂qᵢ reduce the equations to Σₖ mₖ Jₖᵢ·ẍₖ = −∂U/∂qᵢ. With ẍₖ = Σ Jₖⱼq̈ⱼ + a₀ₖ, where a₀ₖ =
d²/ds² xₖ(q + sq̇, t + s) at s = 0 (two nested seeds along (q̇, 1)), this is Mq̈ = −∂U/∂q − Σ mₖJₖᵢ·a₀ₖ, M = Σ mₖJᵀJ.

### 4.2 The Legendre transform (H2)

For L = ½q̇ᵀMq̇ + b·q̇ + L₀, p = Mq̇ + b, so q̇ = M⁻¹(p − b) and H = p·q̇ − L = ½(p − b)ᵀM⁻¹(p − b) − L₀. At fixed p,
∂H/∂qᵢ = pᵀ∂q̇/∂qᵢ − ∂L/∂qᵢ − (∂L/∂q̇)ᵀ∂q̇/∂qᵢ = −∂L/∂qᵢ, since ∂L/∂q̇ = p. So ṗ = −∂H/∂q = ∂L/∂q at q̇(q, p),
`phase_velocity`'s form. Both steps use the quadratic form of A10.4: for a T of higher degree in q̇, p = ∂L/∂q̇ is not
affine in q̇ and the inverse is not M⁻¹(p − b) (D23).

A10.4 has a check: T is quadratic in q̇ exactly when every third derivative ∂³T/∂q̇ᵢ∂q̇ⱼ∂q̇ₖ vanishes identically. For a
straight-line program (section 4.6) that holds when the value of T seeded with three nested tags on q̇ carries no
component along the innermost of them.

### 4.3 Krawczyk's test, and its float comparison (H5)

Theorem (Krawczyk 1969; Moore, Kearfott and Cloud, Introduction to Interval Analysis, SIAM 2009, chapter 8; Rump 1983
for the strict form).
Let F be continuously differentiable on a box X ⊂ Rⁿ, c ∈ X, Y any real n × n matrix, and F′(X) an interval matrix
holding F′(x) for every x in X. If K(X) = c − YF(c) + (I − YF′(X))(X − c) lies in the interior of X, then Y and every
matrix in F′(X) are nonsingular, and F has exactly one zero in X, which lies in K(X).

The code's hypotheses: `residual(point)` encloses F(c) (interval evaluation at the exact float c); `jacobian(box)`
encloses F′ over the quantity Quantity(c, r), whose ends are rounded outward and so hold [c − r, c + r]; X − c is
Quantity(0, r), exactly [−r, r]; Y is a float inverse, and any Y serves.

The comparison `c − r < k.lower` rounds c − r to the nearest float f. If f > c − r, then k.lower > f > c − r. If
f ≤ c − r, every float g > f is at least the float after f, and that float exceeds c − r, else it would lie nearer to
c − r than f does; so k.lower > f again gives k.lower > c − r. The upper end is the mirror. The strict inequalities
thus decide K(X) ⊂ int [c − r, c + r] exactly, though f lies below c − r in half the boxes tried (run).

What the test proves is the step's equation: the box holds the exact implicit midpoint step from the float start
z₀, which differs from the motion by the step's truncation (D5).

### 4.4 The two steps are symplectic (H6, D6)

Störmer–Verlet is the composition of three maps: (q, p) ↦ (q, p + (h/2)F(q)), (q, p) ↦ (q + hM⁻¹p, p), and the first
again, F = −∇U. Each has Jacobian [[I, 0], [S, I]] or [[I, T], [0, I]] with S = (h/2)∂F/∂q = −(h/2)∇²U symmetric and
T = hM⁻¹ symmetric (M constant and symmetric), and a block shear with a symmetric block satisfies ΦᵀΩΦ = Ω. So the
composition is symplectic, for every h and every state, when M is constant and H separable (A10.9).

The implicit midpoint step's Jacobian is C = (I − hA/2)⁻¹(I + hA/2) with A = Ω∇²H at the midpoint (H6), A Hamiltonian:
AᵀΩ + ΩA = 0. Then (I + hA/2)ᵀΩ(I + hA/2) = Ω + (h/2)(AᵀΩ + ΩA) + (h²/4)AᵀΩA = (I − hA/2)ᵀΩ(I − hA/2), so CᵀΩC = Ω.

The check by ranges can only refute: an entry of ΦᵀΩΦ − Ω whose range excludes zero proves the step is not symplectic
(RK4, Euler). A range holding zero agrees with the theorem and proves nothing more.

### 4.5 Verlet's shadow energy, and the float run (H7, D3)

For H = p²/2m + kq²/2 and x = ωh, ω² = k/m, the step is linear: q₁ = (1 − x²/2)q + (h/m)p,
p₁ = −kh(1 − x²/4)q + (1 − x²/2)p, of determinant (1 − x²/2)² + x²(1 − x²/4) = 1. The form
H̃ = p²/2m + ½k(1 − x²/4)q² is invariant: Φᵀ diag(k(1 − x²/4), 1/m) Φ = diag(k(1 − x²/4), 1/m) entry by entry, checked
in rationals at 7050 states. The band is pointwise and needs no dynamics: H − H̃ = (x²/4)·½kq², and
½kq²(1 − x²/4) ≤ H̃, so 0 ≤ H − H̃ ≤ H̃x²/(4 − x²) at every state (q, p), for x < 2.

The run is in floats, and each step adds a rounding r_n with H̃(z_(n+1)) = H̃(Φz_n + r_n): H̃ walks. The band
therefore holds about H̃(z_n), the value at the state now, and H̃(z_n) − H̃(z₀) is the run's rounding drift, measured
by evaluating H̃ in quantities at the float states. The proven reading is the pair: H(z_n) ∈ [H̃(z_n),
H̃(z_n)(1 + x²/(4 − x²))], with H̃(z_n) and the drift as ranges.

### 4.6 Noether's promise by structure (D1)

Call a system's functions straight-line in q when every branch they take is decided by parameters alone, with no
coordinate, rate or t among its inputs. The typed grammar has no conditional (H18); the catalogue's branches read the
metric and the exponent, parameters. `absolute` and `larger` branch on a value; a system that calls them is
straight-line only where the branch is decided by the ranges, which they enforce by refusing otherwise.

Dual arithmetic propagates a seed's tag to every intermediate computed from the seeded input, at any depth of
nesting (`Dual.of` keeps the tag even with a zero slope: calculus.py:40-47). If L's value at a state carries no
component along the seed of ε, then no operation of the program took ε as an input; the program being straight-line,
the same operations run at every state, so L(G_ε(q), ...) does not depend on ε at any state: ∂L/∂ε ≡ 0, and
Noether's charge is kept by L's form. A slope computed to an exact zero (k y at y = 0) has the tag and promises
nothing beyond its state: it is evidence. The verdict becomes: promised where the value never carries the tag (and the
gauge term likewise); evidence where it carries it and the slope's range holds zero at every state checked; broken
where the range excludes zero at some state.

### 4.7 A10.9 as a model error (D2)

Verlet with M frozen at M₀ integrates H₀ = ½pᵀM₀⁻¹p + U(q) exactly symplectically. The system's H, where b = 0 and
T₀ = 0, is ½pᵀM(q)⁻¹p + U(q). Their vector fields differ by δq̇ = (M(q)⁻¹ − M₀⁻¹)p and δṗ = ½pᵀ∂_q(M⁻¹)p. Over a step
whose places lie in the box Q = hull(q_n, q_(n+1)) (the drift is a straight segment, so it stays in the hull), the
proven ranges of M(Q) − M₀ and of ∂_qM over Q bound both. Where they are surely nonzero, A10.9 fails and the step
refuses; where they hold zero, their widths are the frozen mass matrix's model error, carried beside the run (item
89: a covering range in place of a guess). For the pendulum M = ml²(cos²θ + sin²θ) holds ml² to rounding, and the
model error is of order 10⁻¹⁶ of the force; for the moving mass of the run it is surely nonzero at the first step
away from x = 0.3.

### 4.8 Normal modes: the count, and the first omitted term (D9, D10, D11)

det(K − λM) is a polynomial in λ of degree n with leading coefficient (−1)ⁿ det M, nonzero when Cholesky's pivots of
M are surely positive (A10.3). Each bracket with surely opposite signs at its ends holds an odd number of roots,
counted with multiplicity. If the n brackets are pairwise disjoint, they hold at least n roots, and the polynomial has
exactly n: one in each, simple. Overlapping brackets prove fewer. The float scan's interval [−1.01 B, 1.01 B], B the
largest row sum of |M⁻¹K| in floats, need not hold every root; a root it misses lowers the count of brackets below n
and the call refuses, so the margin is a search choice and carries no part of the proof.

The frequency's amplitude correction. Along one mode with the others at rest, take the mode coordinate y in which the
mass is constant, dy = √(m(x)/m₀) dx, so L = ½m₀ẏ² − V(y) exactly. With V = ½V₂y² + V₃y³/6 + V₄y⁴/24 + ..., the
equation is ÿ + ω₀²y = −αy² − βy³ with ω₀² = V₂/m₀, α = V₃/(2m₀), β = V₄/(6m₀), and Lindstedt's method (Landau and
Lifshitz, Mechanics, section 28, eq. 28.13) gives ω = ω₀ + (3β/(8ω₀) − 5α²/(12ω₀³))A² + O(A⁴). For the pendulum,
V = mgl(1 − cos y), V₃ = 0, V₄ = −mgl: ω = ω₀(1 − A²/16), the known first term of 1/M(1, cos(A/2)) (Tier 9's H10).
V₃ and V₄ in y come from the derivatives of U and m in x by dx/dy = √(m₀/m(x)) and Faà di Bruno's formula, by nested
seeds. The expansion breaks down where its terms stop decreasing, and, between modes, near an internal resonance
ω_i ≈ 2ω_j or 3ω_j, where the small divisor of the coupled expansion appears: there the single-mode term is no model
error and the reading refuses.

### 4.9 Orbits under r⁻ⁿ (H8, H17, G6)

U_eff = U + l²/(2mr²) has its minimum at r₀ with F(r₀) = l²/(mr₀³); its curvature there is F′(r₀) + 3l²/(mr₀⁴) =
F(r₀)(3 − n)/r₀ for F ∝ r⁻ⁿ (attractive F counted positive), so ω_r² = F(r₀)(3 − n)/(mr₀), while ω_φ² = l²/(m²r₀⁴) =
F(r₀)/(mr₀): ω_r/ω_φ = √(3 − n), and the angle from perihelion to perihelion is 2π/√(3 − n). The exact angle at
eccentricity e is Δφ = 2∫ (l/r²) dr/√(2m(E − U) − l²/r²) from r_min to r_max, whose endpoint singularities go by the
substitution r = r_min + (r_max − r_min) sin²(s); it differs from the limit by O(e²).

The vector A = P × L − mk r̂: with P = p_r r̂ + (l/r) φ̂ and L = l ẑ, r̂ × ẑ = −φ̂ and φ̂ × ẑ = r̂, so P × L =
(l²/r) r̂ − l p_r φ̂, and e = A/(mk) as at central.py:113-118.

### 4.10 The plumb line's latitude (H10, G7)

On a sphere of radius R turning at Ω, the pull at the ground is −g(cos φ, sin φ) in the meridian plane (s outward from
the axis, z along it), g = GM/R², and the centrifugal pull Ω²R cos φ (1, 0). The plumb line hangs along their sum,
−((g − Ω²R) cos φ, g sin φ), so tan φ_plumb = tan φ/(1 − q), q = Ω²R³/GM. The code's (cos φ_plumb,
(1 − q) sin φ_plumb), normalised, is (cos φ, sin φ). The model error of the sphere is the ellipsoid's: the dataset
record's 1/f = 298.25642 ± 0.00001 gives tan φ = (1 − f)² tan φ_plumb.

### 4.11 Quadrature, the polygon, and the second variation (H12, D15, G8)

Simpson's rule on [a, b] with step h errs by −(b − a)h⁴f⁽⁴⁾(ξ)/180; doubling h multiplies the leading error by 16, so
S_n − S_(n/2) = −15E_n + O(h⁶). The polygon through N points of a smooth closed curve errs by O(N⁻²) (each chord's
sliver is O(N⁻³), N of them), so (I_N − I_(N/2))/3 estimates it. Both are estimates: a proof needs a bound on f⁽⁴⁾
along a path known only at the run's float samples.

For S[q + η] about a true path q, with η zero at both ends, S[q + η] − S[q] = ½∫(η̇ᵀL_q̇q̇η̇ + 2ηᵀL_qq̇η̇ +
ηᵀL_qqη)dt + R₃, the first variation vanishing by the Euler–Lagrange equations after an integration by parts, and
|R₃| at most (1/6)∫ sup |d³L| (|η| + |η̇|)³ dt. About the pendulum's rest the integrand is ml²η̇² − mglη², and with
η = ε sin(π(t − t₀)/τ) it is (ml²ε²τ/4)(π²/τ² − ω²), negative past τ = π/ω (Jacobi's conjugate point). For the thrown
ball, L is quadratic in (q, q̇) and R₃ = 0: S is exactly quadratic in ε.

### 4.12 The Lyapunov estimate's sizes (D13)

Benettin's sum (1/Nτ)Σ ln(δₖ/δ₀) is a finite-time exponent of the step map. Three sizes bound its distance from the
flow's λ, none proven: two norms ‖·‖_a ≤ C‖·‖_b ≤ C²‖·‖_a change the finite-time value by at most (ln C)/t; the first
separation δ₀ is resolved to the float spacing of z, a relative error u max|zᵢ/sᵢ|/δ₀ in δ₁; the step map's exponent
differs from the flow's by O(h^p), estimated by the same run at h/2. The label carries the three, beside the windows'
spread.

## 5. The simulation's checks

`simulation/lagrangian_systems.py` builds Tier 10's systems on the Scene's clock. Its A10 lines:

- A10.17 (scene.py:2645, 4167, 4286, 4524): systems by name, reset, stepped on the scene's clock, each to the scene's time and no further.
  Holds.
- A10.9 (lagrangian_systems.py:72, 119-131, 180-184, 350): M checked at one state and frozen (D2).
- A10.7 and A10.8 (lagrangian_systems.py:330-357): every SYMPLECTIC_EVERY = 100 steps, the last step's Jacobian
  in ranges, reported True on agreement (D6); the 100 is the owner's answer to question Q5 of the Tier 10 plan, a
  cost choice, named.
- A10.10 (lagrangian_systems.py:307-309, 369-371, 405): the shadow run at h/2 and Richardson's estimate, labelled; the
  float run itself is not labelled an estimate (D5), and `dt` is a nominal float never set against the motion's time
  scale (D22).
- A10.18 (lagrangian_systems.py:393-414, 433-469, 653-674): the Noether table and the laws' rows, KEPT_SHARE and the
  three-estimate rule (D4), the promise from D1.
- A10.14, A10.19, A10.20 (sections, clouds, twins): the estimates of D13, D14 and D16, carried to the readings.
- A10.3 (lagrangian_systems.py:525): H's contour grid skips the states where the mass matrix fails. Holds.
- `_substeps`' 1e-9 (D19).

The registry rows A10.17 to A10.21 (simulation/assumptions.py:1400-1444) each name an enforcing function and a test.

## 6. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes, with a test that would have caught the defect. Line numbers are those of
c9734071. Refusals are written in the form of `enforce` (`docs/project/plans/creative_mode.md`, section 1); until
`mathematics/enforcement.py` lands on `main`, a sprint raises the same exception with the same
message and id, and sprint 11 converts them. None touches `quantity.py` or another tier's files, so the sprints run
beside other tiers' (`rigor_sweep.md`, section 7).

### Sprint 1: Noether's promise by structure (D1, A10.6)

Add to `numbers.py` `carries(value, tag)`: true when `value` is a `Jet` or `Dual` whose tag is `tag`, or whose base or
slope carries it, recursively; an `Arrow` or `Vector` carries it when a component does. In `noether.symmetry_slope`
return the pair (slope, carried), carried = `carries` of the value L (and of the gauge term) along the seed. In
`verdict`: PROMISED only when no state's value carries the seed; EVIDENCE when it carries it and every slope's range
holds zero; BROKEN when a range excludes zero (section 4.6). The registry's A10.6 text adds the straight-line
condition. The test, in `tests/test_tier10_noether.py`: U = kxy (k in N/m) at x = 1 m, y = 0, ẋ = 0, ẏ = 1 m/s gives
EVIDENCE for the shift of x, and BROKEN at y = 1 m; the pendulum's shift in time stays PROMISED.

### Sprint 2a: the frozen mass matrix's model error (D2, A10.9)

In `integrators.py`, `separable_mass` decides each b and each ∂M/∂q_k by the ranges with a third answer: surely
nonzero refuses `enforce("A10.9", False, ...)` as now; a range holding zero that is not the point zero is no longer
taken as zero. Add `frozen_mass_error(system, q_box, mass0, t)`: the proven ranges of M(Q) − M₀ and of ∂_qM over the
box Q (section 4.7), returned as a quantity bounding |δq̇| and |δṗ| per unit |p|. `_surely_nonzero` on a `Jet` reads
its `value`. The test: for T = ½m(1 + (x − 0.3 m)²/m²)ẋ², `frozen_mass_error` over x ∈ [0.3, 0.4] m is surely nonzero;
for the pendulum over θ ∈ [0.2, 0.4] it holds zero and is below 1e-15 of ml²; `step_jacobian` of a float Verlet step
no longer raises.

### Sprint 2b: Verlet checked on every step's box (D2, A10.9)

In `simulation/lagrangian_systems.py`, `default_method` and `restart` stop probing one state: Störmer–Verlet is the
default only where `frozen_mass_error` over the start's box is not surely nonzero, and `Systems.step` checks each
Verlet step's box hull(q_n, q_(n+1)), refusing with `enforce("A10.9", ...)` where it is surely nonzero and carrying the
largest width in the row as "frozen-mass model error". `default_method` catches `NotSeparableError` alone. The test:
the moving mass above, started at x = 0.3 m with ẋ = 1 m/s and set to "stormer-verlet", is refused within its first
step that leaves x = 0.3 m; the pendulum runs and its row shows the model error.

### Sprint 3: the band about H̃ now, in ranges (D3, A10.10)

`bands.shadow_energy` and `bands.band` take quantities and return quantities; `band` refuses x ≥ 2 by
`enforce("A10.10", decide(x, "<", 2.0), ...)`. A reading `verlet_band(q, p, mass, stiffness, dt)` returns
(H̃(z_n), [H̃(z_n), H̃(z_n)(1 + x²/(4 − x²))]) at the state now, and the drift H̃(z_n) − H̃(z₀) as a range (section 4.5).
The module docstring says the band holds at every state about the shadow energy of that state, and the rounding drift
is shown beside it. The test, in `tests/test_tier10_linear_band.py`: after 10⁵ float steps at ωh = 0.1 from (1 m, 0),
H lies in the band about H̃(z_n), the drift range holds the exact rational drift of the same float states, and the
drift is nonzero.

### Sprint 4: the run labelled an estimate (D5, A10.8, A10.10)

`prove_midpoint_step`'s and `proven_midpoint`'s docstrings, A10.8's registry text and the reading say what is proven:
the exact solution of the implicit midpoint step's equation from the float start; the motion itself is unenclosed. The rows of
`Systems._row` and the trajectory mark q, p and H "estimate (A10.10): Richardson's from the run at h/2", and the
float branches of `brackets.verdict`, `noether.verdict` and `is_symplectic` refuse a float input with
`enforce` naming A10.13, A10.6 or A10.7, the decision being the proven arithmetic's alone. The test: `brackets.verdict(0.0)` raises naming A10.13;
a scene row's q carries the estimate label.

### Sprint 5: the symplectic verdict, three answers (D6, A10.7)

`is_symplectic` becomes `symplectic_verdict(method, defect)`: "symplectic by theorem" for stormer-verlet (with the
A10.9 check passed) and implicit-midpoint, the proofs of section 4.4 cited in the docstring; "refuted" where some
entry's range excludes zero; "agrees" otherwise. A theorem step whose defect is refuted is a defect of the engine and
raises `enforce("A10.7", False, ...)`. The readings show the verdict's words. The test: RK4's Jacobian on the pendulum
is "refuted"; Verlet's is "symplectic by theorem" with its defect agreeing; a hand-made defect with an entry 1 ± 0.1
for Verlet raises naming A10.7.

### Sprint 6: Newton's stops by units, and named (D7, D12)

In `integrators.implicit_midpoint` each component's correction is compared with its own size: stop when every
|cᵢ| ≤ STOP × max(|z0ᵢ|, |z1ᵢ|, tiny), STOP = 4 × 2⁻⁵³ ("a few units of rounding of z1: below it the correction is
rounding noise; any stop is sound where Krawczyk proves the centre, and for the float run the stop is part of the
estimate"), tiny the smallest normal float;
the stall rule keeps its test on the same per-component sizes, with its 1e-12 named "a stall below the run's
truncation estimate leaves the estimate unchanged; Krawczyk proves the centre where a proof is read". `modes.equilibrium`
the same, per coordinate. `_shape` normalises by its component of largest size, with no threshold. The stop is a pure
function `settled(correction, z0, z1)`. The test: a correction of 1e-10 rad at θ = 1e-6 rad beside p = 1e6 kg m²/s is
not settled (the old rule accepts it: 1e-10 ≤ 4e-16 × 1e6); the double pendulum's shapes are unchanged.

### Sprint 7: π, the apse and the period (D8, A10.16)

`Mode.period` uses `2.0 * PI / self.frequency` with Tier 1's `angles.PI`; `cloud.disc` and `action.wiggled` use
`angles.sin` and `angles.cos` of PI-based angles (the wiggle's end then holds zero in its range); `apse_turn` returns
a quantity 2·PI·(1/√(3 − n) − 1) and its model error "O(e²), the near-circular limit" in the reading (the exact angle
is sprint 15's). `CentralPower` refuses `enforce("A10.16", ...)` for n below 1/2, where 1 − n is rounded (H8), until the
exponent is a quantity. The test: `Mode.period` of a mode with ω = 2π s⁻¹ exactly holds 1 s; the wiggle's η at t₁ holds
zero.

### Sprint 8: the modes counted and decided (D10, D11, A10.3, A10.8)

In `normal_modes`, prove det M ≠ 0 by `linear.cholesky(m)` (A10.3); after proving the brackets, refuse with
`enforce("A10.8", ...)` where two overlap ("two brackets hold one root; the roots are not separated"), after first
narrowing each by bisection on proven signs (G4). `Mode.stable` is True, False or UNDECIDED; where λ's range holds
zero the mode carries the covering ranges, frequency √(max(λ, 0)) and growth √(max(−λ, 0)), each from 0 (item 89).
The refusals at modes.py:159, 182, 198 gain their id. The test: K = diag(1, 1 + 1e-14), M = I gives two brackets that
overlap at the ladder's first rung and are separated by bisection; K = diag(0, 1) with K₀₀'s range ±1e-12 gives an
UNDECIDED mode whose frequency range starts at 0.

### Sprint 9: the linearization's model error (D9, item 72)

Add `modes.amplitude_correction(system, at, mode, amplitude)` for one coordinate (n = 1): V₂, V₃, V₄ of section 4.8 by
nested seeds of U and m along x with dx/dy = √(m₀/m(x)), and Δω = (3β/(8ω₀) − 5α²/(12ω₀³))A² as a quantity, the model
error of ω₀ at amplitude A; refuse with `enforce("A10.22", ...)` (a new id: "a mode's frequency is its small-amplitude
limit, with Lindstedt's first term as its model error") where the next term's estimate (the A⁴ term's size, taken as
(Δω/ω₀)² ω₀) exceeds Δω. Register A10.22. The test: the pendulum at A = 0.2 rad gives Δω = −ω₀ × 0.0025 within its
range, and the period of `elliptic`'s 1/M(1, cos 0.1) lies within ω₀'s period and that model error.

### Sprint 10: A10.4 enforced (D23)

In `LagrangianSystem.__init__` for a T given by hand, and in `typed_system`, check at the start state (any state
serves for a straight-line program, section 4.6) that T seeded with three nested tags on the velocities carries no
component along the innermost tag; else `enforce("A10.4", False, "T is not quadratic in the velocities", ...)`. The
registry's A10.4 names the check. The test: a typed T `0.5*m*x_dot^4` is refused naming A10.4; `0.5*m*x_dot^2` and
every catalogue entry pass.

### Sprint 11: every refusal through `enforce` (D20)

After `enforcement.py` lands: each line of D20 becomes `enforce(id, holds, message, error, lift=...)`, its id in the
call, with the ids the lines lack: modes.py:159, 182, 198 (A10.8), central.py:70 (A10.16), chaos.py:38 and 92 (A10.11),
section.py:174 (A10.14), action.py:34 (A10.10), lagrangian.py:49 and 55 (A10.1), typed.py:121 and 146 (A10.15 for a
rate in U, A10.1 otherwise), catalog.py:52 (A10.17). numbers.py:256 and 268 become `enforce("A0.11", UNDECIDED, ...)`,
and `absolute` of an undecided range returns the covering range [0, max(|lower|, |upper|)] with the slope range
[−1, 1] times the slope where the value alone is read (item 89). G9's registry reasons are written in the same sprint:
A10.2, A10.5, A10.12, A10.13 and A10.14, each "no check possible: ..." with its reason. The test: each refusal's
`assumption_ids`; `absolute` of 0 ± 1 holds [0, 1].

### Sprint 12: typed figures and T's dimension (D17, A10.1)

`typed.tokens` keeps each number's text; `evaluate` in the proven arithmetic makes it `decimal(text, DIMENSIONLESS)`,
in floats `float(text)`. `typed_system` requires T and U in joules at the start state (`require`, A0.5). The test: a
typed T `0.1*m*x_dot^2` at m = 1 kg, ẋ = 1 m/s holds Fraction(1, 10) J; a typed U in newtons is refused.

### Sprint 13: the separation and the spread in scales (D13, D16, A10.11)

`chaos.separation`, `benettin`, `PhaseCloud.spread` and the twins' rows require one scale per component, each a
quantity of that component's dimension, unless every coordinate is dimensionless and the momenta share one
dimension; else `enforce("A10.11", False, ...)`. `LyapunovEstimate` carries the three sizes of section 4.12 beside the
spread: (ln C)/t with C the ratio of the largest to the smallest scale used, the floor u max|zᵢ/sᵢ|/δ₀, and the
difference from a run at h/2. The test: a double pendulum's twins with no scales are refused; with scales, the
estimate's label holds the three sizes.

### Sprint 14: the kept quantities judged by derived terms (D4, D19, A10.18)

Replace KEPT_SHARE by a rounding bound derived in the sprint: each Verlet step's three multiply-adds leave a rounding
r_n with |r_n| ≤ 4u|z| componentwise, which moves Q by at most |∇Q||r_n|, so n × 4u × |∇Q||z| over n steps, with
|∇Q| in ranges at the float states (a counted bound for the step, labelled an estimate for the implicit step whose
Newton stop adds its own); and the verdict by ranges: Q at the start and now in quantities at the float states, and the three-way decision of
|Q_n − Q₀| against 3 × Richardson's estimate + the rounding bound, "undecided" kept as its own answer, under the
convention the owner chooses (question 4). `_substeps`' 1e-9 becomes an exact test: n = ⌈span/dt⌉ computed by
`Fraction(span) / Fraction(dt)`. The test: a pendulum run of 10⁴ steps keeps its energy with the derived bound; the
same with a deliberately biased step reads BROKEN.

### Sprint 15: the exact apse angle (G6, A10.16)

`central.apse_angle(system, state)`: Δφ by the quadrature of section 4.9 after the substitution r = r_min + (r_max −
r_min) sin² s, with Tier 5's named integral once its bound lands; until then Simpson's rule labelled an estimate. The
eccentricity row reads it beside the near-circular limit. The test: at n = 2 the angle holds 2π for e = 0.5; at
n = 2.1 and e → 0 it tends to 2π/√0.9.

### Sprint 16: the data records (D18, G7)

The Sun's and Jupiter's GM (DE440, Park et al. 2021, table 8, with the source's uncertainty or the note that it
prints none), Jupiter's mean distance (Standish 2006, table 1, a mean element whose validity interval is stated), and
the Pantheon's latitude (its source) become records in `simulation/datasets/constants.py`; the catalogue's defaults
become parameters the simulation fills from the records, since `engine/` does not import `simulation/`. The
restricted problem's row carries Jupiter's eccentricity 0.0484 as the circular orbit's model error, and the Foucault
preset carries the sphere's latitude gap (G7). The test: `tests/test_tier10_data.py` reads each record's source and
uncertainty.

### Sprint 17: one partial derivative (D24)

`numbers.partial(f, args, i, per)` and `numbers.jacobian(f, args, per)`: one seed, one slope. `integrators.forces`,
`field_jacobian`, `step_jacobian`, `modes.gradient`, `stiffness`, `lagrangian._jacobians`, `momenta`,
`phase_velocity`, `brackets.poisson_bracket` and `noether.variation` call them. RK4 and Verlet join Tier 5's named
integrators when the Tier 5 audit's S-sprints land. The test: the existing Tier 10 tests pass unchanged, and
`partial` of x² at 3 m holds 6 m.

### Sprint 18 onward: the second variation, the passages, and the enclosure

- The second variation (G8): `action.second_variation(system, path, eta, times)` by section 4.11's integrand with
  nested seeds, its R₃ bound, and Jacobi's sign change found on the pendulum at τ = π/ω. After Tier 5's named integral.
- The passages (G10, item 86): each run's criterion as a number in its row (ω_max h from the field Jacobian's largest
  entry, the section's ωh, the loop's largest spacing over its curvature radius) and a refusal where the successive
  Richardson differences stop shrinking; D22's step checked against ω_max h < 2 for Verlet.
- The mode shape enclosed (G5), the square in Cholesky (G3), and the matrix type (G2) after
  `mathematics_advanced.md` 2.2.
- The enclosure of the run (G1) after Tier 5's L2s to L6s.

## 7. For the owner

The analytical machinery is sound where it claims a proof: the Euler–Lagrange equations by nested duals, the
Legendre transform, Krawczyk's test (including its float comparison), the implicit step's Jacobian, Verlet's shadow
energy and band in exact arithmetic, the normal modes' sign-change brackets, the eccentricity vector, the plumb line
and the quintic interpolant all hold in every run made (7398 exact checks and 20000 bracket checks, 0 failures). The
defects are a promise of Noether's read from a zero at one state (D1), a separable H decided at one state (D2), a
band stated without the run's rounding (D3), verdicts on agreement and on floats (D4, D6), the run's proofs being
proofs of the discrete step (D5), unnamed tolerances mixing dimensions (D7, D12, D13, D16), π taken as a float (D8),
the small-amplitude modes and the apse angle without their model error (D8, D9), unchecked bracket overlap (D10),
A10.4 unenforced for a typed T (D23), and refusals outside `enforce` (D20).

Six questions.

1. Tier 10's run is a float estimate; its readings are proven at the float states. It can (a) gain a proven
   enclosure by Lohner's method after Tier 5's L-sprints, or (b) stay a labelled estimate with Richardson's size.
   Recommended: (a) for the presets that compare a run with a closed form or data (the modes, Foucault, the eastward
   fall), (b) for chaos, where an enclosure grows as e^(λt): the horizon is then the moment the enclosure spans the
   motion, a proven horizon in place of A10.11's estimate.
2. Noether's promise from the structure of L (sprint 1) holds for a system written as a straight-line program, which
   every catalogue and typed system is. Recommended: adopt it, and state the straight-line condition in A10.6.
3. A10.9 by item 89: Verlet with a frozen mass matrix carries the proven range of M(q) − M₀ over each step as model
   error, refusing where it is surely nonzero (sprints 2a and 2b), in place of a check at one state. Recommended:
   adopt it.
4. A kept quantity is judged against 3 × Richardson's estimate, which is no standard uncertainty. The verdict can
   (a) treat the estimate as a standard uncertainty by a labelled convention, (b) wait for the proven bound of
   question 1, or (c) show "consistent" or "inconsistent" as an estimate, and drop "BROKEN". Recommended: (c) now, and a
   proven "broken" once (b) lands for the quantity.
5. The modes' model error (sprint 9) is Lindstedt's first term along one coordinate. For several coordinates the
   single-mode term holds away from internal resonances (ω_i ≈ 2ω_j, 3ω_j), where the expansion breaks down.
   Recommended: compute the single-mode term along each mode, refuse near those resonances, and build the coupled
   term as a later sprint.
6. The Sun–Jupiter preset uses the circular restricted problem, which leaves out Jupiter's eccentricity 0.0484.
   Recommended: carry it as the model error of Jacobi's integral now, and offer the elliptic restricted problem as a
   Scene switch later, where Jacobi's integral is no longer kept and the reading says why.

## Pass 1 (2026-10-15)

The window's pass over Tier 10 (`docs/project/plans/archive/window.md`, item 100), against the owner's notes of 2026-10-07 to
2026-10-15, CLAUDE.md's directives, `docs/guides/data.md`, `discrete_to_continuous.md`, `creative_mode.md` and `worlds.md`.
It read `physics/analytical/`, `simulation/presets/tier10.py` (11 presets), `docs/notes/tier_notes/tier10.md` (218
lines), `docs/lab/walkthrough/tier10.md` (56 lines), the guide page `tier10_least_action.html` and this audit, on `main` at
5a306b05. Checks run: a script over the 11 keys (each has an explainer, a link from the notes and a place in the
walkthrough); `tier10.md` searched for "model error" (no hit); the presets' data reads (one evidence function,
`lagrange_evidence`); the literal figures of `tier10.py`.

What this audit did not cover, or left open where an owner item has since decided:

- Item 93 (1): Lohner's enclosure for the presets that compare a run with a closed form or data, after Tier 5's
  L-sprints, and chaos a labelled estimate with the proven horizon the enclosure gives. "Sprint 18 onward" names the
  enclosure (G1) with no preset list and no horizon.
- Item 93 (2): Noether's promise decided both ways, from the structure of L and checked over the box of states the run
  visits. Sprint 1 builds the structure; the check over the box has no sprint.
- Item 93 (4): a kept quantity shows no verdict until a proven bound exists, no "BROKEN" and no "consistent", only the
  measured change and its estimate, labelled. Sprint 14's test reads "BROKEN" for a biased step, against the decision.
- Item 95, Tier 10 (5): Lindstedt's single-mode term along each mode, refused near internal resonances (ω_i ≈ 2ω_j,
  3ω_j), the coupled term later. Sprint 9 builds one coordinate.
- Item 95, Tier 10 (6): Jupiter's eccentricity 0.0484 carried as the model error of Jacobi's integral in
  `LAGRANGE_POINTS`, the elliptic restricted problem a later Scene switch. No sprint.
- Data in code: `FOUCAULT_PANTHEON` gives the latitude as the float `0.8525270170876542` rad (`tier10.py:199`), with no
  source and no least count, while `simulation/datasets/pendulums.py` holds Foucault's pendulums.
- The tier is thin for what it teaches: 11 presets and a 218-line lesson for the Lagrangian, the action, Noether,
  phase space, normal modes, chaos, central forces and the three-body problem. The families lack their historical
  apparatus (the brachistochrone as Johann Bernoulli posed it in 1696 and as five solvers answered; Hénon and Heiles's
  1964 sections; the Trojans as Wolf found 588 Achilles in 1906) and a normal-modes preset with its breakdown at large
  amplitude.

### Sprint P1: kept quantities without a verdict (item 93 (4)), with sprint 14

The worker changes sprint 14's reading: each kept quantity shows its measured change |Q_n − Q₀| as a range and, beside
it, Richardson's estimate and the derived rounding bound, labelled an estimate, with no word "kept", "BROKEN" or
"consistent" until a proven bound exists for that quantity; the Laws table reads "measured change" for them. The
verdict returns, proven, with P4 for the systems P4 encloses. The test: a pendulum with a deliberately biased step shows
a change larger than its estimate and no verdict. The review checks no code path still prints "BROKEN" for an estimate.

### Sprint P2: Noether's promise checked over the box (item 93 (2)), after sprint 1

The worker adds to `noether.verdict` the second decision: the symmetry's slope evaluated over the box of states the run
visits (the hull of its states widened by their ranges), PROMISED when the slope's range is zero over the box and the
structure test of sprint 1 agrees; the two disagreeing is a defect the run raises naming A10.6. The test: U = kxy over
a box holding y = 0 and y = 1 m reads BROKEN for the shift of x; the pendulum's time shift stays PROMISED. The review
checks the box is a proven hull of the run's states.

### Sprint P3: Lindstedt's term along every mode (item 95 (5)), after sprint 9

The worker extends `modes.amplitude_correction` to each normal mode of a system of several coordinates, the single-mode
term along the mode's direction, and refuses with `enforce("A10.22", ...)` where two modes' frequencies lie near a
resonance, |ω_i − 2ω_j| or |ω_i − 3ω_j| below the term's size, where the expansion breaks down. The coupled term is a
later sprint, named in A10.22. The test: the double pendulum at small amplitude gives each mode's Δω; a system tuned to
ω₂ = 2ω₁ refuses. The review checks the resonance condition against Nayfeh and Mook, *Nonlinear Oscillations* (1979),
chapter on internal resonance.

### Sprints P4 to P6: Lohner's enclosure for the presets that compare (item 93 (1)), after Tier 5's L2s to L6s

P4: `KEPLER_IN_HAMILTONS_FORM` and `HAMILTONIAN_KEPT` enclosed by Tier 5's Lohner machinery, their comparisons with
the closed form made on the enclosure. P5: `FOUCAULT_PANTHEON` and `BEAD_ON_A_SPINNING_HOOP`. P6: the chaotic runs
(`DOUBLE_PENDULUM_TWINS`, `DOUBLE_PENDULUM_SECTIONS`) enclosed until the enclosure spans the motion, that moment printed
as the proven horizon, the run past it a labelled estimate (A10.11's estimate replaced). The test of each: the
enclosure holds a 50-digit reference run from a point of the start's box; P6's horizon is printed. The review checks
the enclosure's hypotheses against `tier5_lohner_audit.md`.

### Sprint P7: Jupiter's eccentricity as Jacobi's model error (item 95 (6))

The worker carries in `LAGRANGE_POINTS` the model error of the circular restricted problem: Jupiter's eccentricity
0.0484 from a dataset record with source and σ, and the size of the change it gives Jacobi's integral over a Jupiter
orbit, derived in the notes (the integral's rate in the elliptic problem, of order e times the potential's
time-varying part). The test: the run prints the model error beside the integral's measured change. The review checks
the derivation's order.

### Sprint P8: the elliptic restricted problem as a Scene switch (item 95 (6)), after P7

The worker adds a Scene setting that runs the restricted problem with Jupiter on its ellipse, where Jacobi's integral
is no longer kept and the Laws table says why. The test: the switch on, the integral's change over an orbit lies
within P7's model error. The review checks the reading.

### Sprint P9: the Panthéon's figures from the record (rule 3)

The worker records the Panthéon pendulum's latitude, length and bob (Foucault, *Comptes rendus* 32, 1851, and the
Panthéon's coordinates from a geodetic source) with source and least count in `pendulums.py`, and `FOUCAULT_PANTHEON`
reads them; the radian is computed from the degrees in code. The test: no float latitude remains in `tier10.py`. The
review checks the sources.

### Sprint P10: the brachistochrone as Bernoulli posed it (historical apparatus)

A preset `BERNOULLIS_CHALLENGE_1696`: Johann Bernoulli's problem in *Acta Eruditorum* (June 1696) with the straight
line, the circle Galileo proposed (*Two New Sciences*, Third Day) and the cycloid, the times read from the runs beside
the cycloid's closed form; the explainer tells the challenge and the solutions printed in the *Acta* of May 1697, each
solver named from the issue as read. The test: the cycloid's time holds its closed form (π √(R/g) from the cusp to the
lowest point) and the others' times exceed it. The review checks the history against the *Acta*.

### Sprint P11: Hénon and Heiles's sections (historical apparatus)

A preset `HENON_HEILES_1964`: the potential of Hénon and Heiles (*Astron. J.* 69, 73, 1964) at their energies 1/12,
1/8 and 1/6, the surface of section filled from their starting states, the share of the section covered by chaos read
from the run beside the paper's figures. The test: at E = 1/12 every orbit tested lies on a curve (its section points
within a band); at E = 1/6 most fill an area. The review checks the energies and the potential against the paper.

### Sprint P12: the Trojans as found (historical apparatus)

The worker records 588 Achilles's discovery (Wolf, 1906) and its elements from JPL Horizons (retrieved and dated), and
`LAGRANGE_POINTS` gains a second preset `ACHILLES_AT_L4` with the asteroid on its observed orbit, its libration about
L4 read from the run beside the record's. The test: the libration's period lies within its range of the record's. The
review checks the retrieval note.

### Sprint P13: normal modes as a family (item 69)

A preset `TWO_MODES_OF_A_CHAIN`: two coupled pendulums started in each mode and in their sum, the beat read from the
run beside the modes' closed forms, then the same at 0.5 rad where P3's model error is printed and at an amplitude where
the expansion breaks down and A10.22 refuses. The test: the beat period holds 2π/(ω₂ − ω₁) within the model error. The
review checks the refusal point.

### Sprints P14 and P15: the lesson told along its runs (worlds.md section 6)

The worker rewrites `tier10.md`'s lesson around its runs, each idea with "Why it must be so", "What breaks without it"
and "The numbers": P14 the action and the Lagrangian (P10, `BEAD_ON_A_SPINNING_HOOP`), Noether's theorem
(`NOETHER_WITH_A_BENT_LAW`, P2), normal modes with their model error (P13); P15 phase space and the Hamiltonian
(`LIOUVILLE_BLOB`, `KEPLER_IN_HAMILTONS_FORM`), chaos with its proven horizon (P6, P11), the three-body problem (P7, P12).
The checkable result: every figure appears in its preset's `tools/run_preset.py` output. The review re-runs one preset
per section.

### Sprint P16: the families of Tier 10 in the notes, and the classification (item 69; C14 after sprint 11)

The worker adds the table "Every topic and its family", the six slots each, a preset key or "missing" with its sprint,
and sets each A10 id's `liftable` slot with its reason by sprint 11's kinds. The checkable result: every key loads; the
C14 registry test passes. The review checks the slots and the reasons.

### Sprint P17: the explainers, walkthrough and Measured rows read from runs

The worker runs the presets (11 and those P10 to P13 add) and checks every figure of their explainers, of the
walkthrough and of `tier10.md`'s "Measured and logged" against the output, adding the new presets to the walkthrough.
The checkable result: the list of keys, each marked checked. The review re-runs three presets.
