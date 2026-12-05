# Tier 15b's geodesics of the Schwarzschild metric: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tiers 15a to 15d). It audits what `wip/tier15b` adds beyond `wip/tier15a` (`git diff origin/wip/tier15a...
origin/wip/tier15b`, 17 files): `physics/relativity/general/` (`orbit.py`, `perihelion.py`, `plunge.py`, `radii.py`,
`assumptions.py`), the dataset `simulation/datasets/mercury_perihelion.py`, the presets `simulation/presets/tier15b.py`
with their two explainers, the five test modules `tests/test_tier15b_*.py` and the lesson `docs/notes/tier_notes/tier15b.md`.
Tier 15a's metric and clocks, Tier 5's `SUN_GM` and Tier 13b's `C` are read where 15b calls them and belong to their
own audits.

Line numbers are those of `origin/wip/tier15b` as fetched on 2026-10-15. No engine code changes here.

## 1. The method

An operation holds when its result encloses the exact result for every input in its input ranges with every rounding
counted, or when it is a labelled estimate whose label names why it is one and how large it can be. Each operation was
also asked whether its refusals raise with an assumption id on the line of the check, in the form `enforce(id, holds,
message, error, lift=kind)` (owner items 81, 88 and 89; `docs/project/plans/creative_mode.md`); whether each decision is taken
on ranges (item 76); whether the law it computes is a named function with dimensions; whether a truncated model
carries its model error (`docs/guides/data.md`, "A model's own error", item 72); and whether each tolerance names its
derivation. Verdicts: holds; defect (a claim that fails, shown by a run or a derivation, or a rule of the sweep
broken); gap (a claim that may hold, whose proof or check is missing).

The runs (scratch scripts, Python 3 from the worktree):

- A grid of 8172 points against `fractions.Fraction`: `effective_potential` and `potential_slope` at 2000 random
  (x, λ) with x in (1.0001, 40) and λ in (0, 20); `circular_lambda` at each x above 3/2; `potential_slope` at 199
  points x = 3 + k × 10⁻⁷ with λ = 3; `perihelion_state` and `closed_form_per_orbit` at 500 random (a, e) with a in
  (10¹⁰, 10¹²) m and e in (0, 0.9).
- The exact advance per revolution of the Schwarzschild geodesic, worked to 60 digits in `decimal`: the first
  integral w² = A + B u − u² + r_s u³ factored as r_s (u − u₁)(u − u₀)(u − u₃) by deflating the known perihelion root
  u₀, then the half-period ∫ du/√(...) = 2K(k)/√(r_s(u₃ − u₁)), k² = (u₀ − u₁)/(u₃ − u₁), with K by the
  arithmetic-geometric mean and π by Machin's formula. The inputs are the code's own floats, taken exactly.
- The plunge's proper time, coordinate time and angle as 40-digit Simpson quadratures after x = x₀ − s², at 2000
  and 4000 panels with Richardson's extrapolation (the two differ by 1.0 × 10⁻¹³).
- The code's runs at 1000, 2000, 4000 and 8000 steps a revolution for one revolution, at 2000 and 4000 for 415
  revolutions, `step_doubling` as the preset calls it, the black-hole orbit at 2000 and 4000 steps, and the plunge at
  h = 10⁻⁴ and 2 × 10⁻⁴.

The tool (`tools/rigor_audit.py` from `main`, run over the branch and then removed) reports 35 findings in
`physics/relativity/general/` (R1 18, R3 6, R4 8, R5 3) and 9 in `simulation/presets/tier15b.py` (R1 2, R3 4, R4 3);
none in the dataset. Its R5 rows for `_hermite_crossing` and `run` ("complex_multiply") are false positives of the
pattern; its R5 row for `rk4_step` is real (section 2, D10). Its R3 row for `JULIAN_CENTURY` is a definition (36 525
days of 86 400 SI seconds), exact, to be named as such.

## 2. The findings

### The counts

39 items audited: 28 engine functions, the registry, 6 preset functions, the dataset and the three test modules
that state numbers. 12 hold, 18 are defects, 9 are gaps. The numeric checks number about 8210 (8172 on the grid, the
rest the exact runs above); the failures against a claim are three (D3, D6, D7 below), and the grid's other 8000-odd
points are within 650 half-units in the last place, but none is an enclosure: every engine function returns a bare
float (R1).

| File | Function | Verdict | Finding |
| --- | --- | --- | --- |
| `orbit.py` | `C_SPEED` | holds | c = 299 792 458 m/s, exact in binary64; the `hasattr` fallback is dead code |
| `orbit.py` | `coefficients` | defect | D10, D11: r_s recomputed beside Tier 15a's `schwarzschild_radius`; two conditions in one `raise` |
| `orbit.py` | `acceleration` | gap | the orbit equation u'' = −u + GM/L² + 3GM u²/c², right, but named as an acceleration (it is d²u/dφ², in m⁻¹) |
| `orbit.py` | `first_integral_residual` | gap | D9: the energy check is computed but has no derived bound to be compared with |
| `orbit.py` | `perihelion_state` | defect | D1: divides by p = a(1 − e²) before any check (e = 1 gives ZeroDivisionError); the orbit's kind undecided |
| `orbit.py` | `rk4_step` | defect | D10: a fifth copy of classical RK4 (Tier 10's `integrators.rk4` is the named one) |
| `orbit.py` | `check_test_particle` | defect | D11, D12: the bound 10⁻⁶ underived; two conditions in one `raise` |
| `perihelion.py` | `_hermite_crossing` | gap | the root of the cubic is unique in the step only when w' < 0 on it, which holds near a perihelion for e > 0 and is not checked; 80 bisections where 53 reach the last place |
| `perihelion.py` | `run` | defect | D1, D2: no decision of bound, plunging or escaping; e → 0 gives perihelia from rounding noise; `1e-300` bare |
| `perihelion.py` | `advance_per_orbit` | holds | mean spacing less 2π; the perihelia's angles i h + s h are formed fresh, so the rounding does not accumulate in φ |
| `perihelion.py` | `closed_form_per_orbit` | defect | D3: first order without its model error, 2.01 × 10⁻⁷ of itself for Mercury |
| `perihelion.py` | `orbits_per_century` | defect | D4: Newton's period with no model error named |
| `perihelion.py` | `per_century_arcseconds` | gap | D13: arcseconds a century returned without a dimension; 206264.80624709636 is 648000/π rounded (8.1 × 10⁻¹² from the 60-digit value, under half an ulp) |
| `perihelion.py` | `advance_per_century_arcseconds` | defect | D5: a bare float, no error; the trigger test sets it beside the residual with σ = 0 |
| `perihelion.py` | `step_doubling` | holds | a labelled estimate; it predicts the century run's error to 0.5 % (section 2, D5) |
| `perihelion.py` | `sun_quadrupole_bound` | defect | D8: returns 0.03 and enforces nothing; the bound never enters the comparison |
| `plunge.py` | `_accel` | gap | d²x/dσ² = −V'(x)/2, right, a law under a private name |
| `plunge.py` | `release` | defect | D6: an open fall is assumed and left undecided; λ ≥ 3 releases are accepted |
| `plunge.py` | `plunge` | defect | D7: bare floats with no declared error; stop by linear interpolation, O(h²) |
| `plunge.py` | `horizon_proper_time` | defect | D7: its estimate is 17 times smaller than its error |
| `radii.py` | `effective_potential` | gap | right to 57.6 half-ulps on the grid; bare float |
| `radii.py` | `potential_slope` | defect | D6: 11 % relative error at x = 3 + 10⁻⁷, λ = 3 (cancellation at the double root) |
| `radii.py` | `circular_lambda` | holds | 1.7 half-ulps; the refusal at x ≤ 3/2 guards the pole and the sign of λ (HELD) |
| `radii.py` | `_sign` | holds | |
| `radii.py` | `_isco_slope_sign` | holds | the sign of 2x(x − 3)/(2x − 3)² is the sign of num − 3 den, in integers, exact |
| `radii.py` | `isco_proof` | holds | exact; the bracket (2.9, 3.1) shows the sign change, the factorisation gives x = 3, λ = 3 |
| `radii.py` | `isco_double_root` | holds | V'(3) = 0 and V''(3) = 0 exactly at λ = 3, from integers |
| `radii.py` | `_photon_slope_sign` | holds | exact |
| `radii.py` | `photon_proof` | holds | exact; x = 3/2 |
| `assumptions.py` | `ASSUMPTIONS` | defect | D8, D9: A15b.2, A15b.3 and A15b.4 have no enforcing line; two new ids needed (D1, D6) |
| `presets/tier15b.py` | `_perihelion_velocity` | holds | v² = GM(1 + e)/(a(1 − e)) at perihelion, Newton's twin |
| `presets/tier15b.py` | `mercury_perihelion` | gap | D12: Mercury's GM and the au written in code |
| `presets/tier15b.py` | `_advances` | defect | D5: an estimate stored as a `Quantity` radius; no model errors |
| `presets/tier15b.py` | `_mercury_evidence` | defect | D8, D13: dimensionless arcseconds a century; the comparison lacks its model errors |
| `presets/tier15b.py` | `black_hole_orbits` | holds | λ = 3.4 > 3, Ê² = V(4) = 0.9094 below the barrier V(2.234) = 0.9287: a bound orbit with periapsis 4 r_s, checked |
| `datasets/mercury_perihelion.py` | `MERCURY_PERIHELION` | defect | D12: the GM record is not the one the code reads and is mislabelled; Clemence's rows missing |
| `tests/test_tier15b_trigger.py` | the trigger | defect | D12: Clemence's figures typed in; `GR_SIGMA = 0.001` invented |
| `tests/test_tier15b_orbit.py` | the closed form | gap | D3: compared without the closed form's model error (passes by a margin of 50) |
| `tests/test_tier15b_plunge.py` | the plunge | gap | `1e-6` bare; the test's Simpson has D7's cancellation |

### The geodesic equations, checked

The derivations in `orbit.py`, `plunge.py`, `radii.py` and the lesson are right. From the conserved E = c²(1 −
r_s/r) dt/dτ and L = r² dφ/dτ and ds² = −c² dτ², (dr/dτ)² = c²Ê² − (1 − r_s/r)(c² + L²/r²), and with u = 1/r,
du/dφ = −(dr/dτ)/L, so (du/dφ)² = (Ê²c² − c²)/L² + (2GM/L²) u − u² + r_s u³; its derivative in φ over 2u' is u'' + u
= GM/L² + 3GM u²/c². The plunge's equations in σ = cτ/r_s: (dx/dσ)² = Ê² − V(x), dt̂/dσ = Ê/(1 − 1/x), dφ/dσ =
√λ/x², with V(x) = (1 − 1/x)(1 + λ/x²) and λ = L²/(c² r_s²); each follows by dividing the τ-equations by r_s/c.
V'(x) = (x² − 2λx + 3λ)/x⁴; λ(x) = x²/(2x − 3); dλ/dx = 2x(x − 3)/(2x − 3)²; the photon sphere's d/dx[(1 − 1/x)/x²]
= x⁻⁴(3 − 2x). All four agree with the 60-digit and Fraction runs.

One step of the ISCO's argument is missing from code and lesson: that the minimum of λ(x) is the edge of stability.
Differentiating V'(x; λ(x)) = 0 along the circular orbits gives V''(x) = −∂_λV' · λ'(x) = ((2x − 3)/x⁴) λ'(x), so for
x > 3/2 the sign of V'' at a circular orbit is the sign of dλ/dx: the circular orbits above x = 3 are minima of V
(stable), those below are maxima. The identity is exact and belongs in `radii.py` as a named function (Sprint 3).

The geodesic equations are not yet named functions: the conserved quantities (`energy_per_mass`,
`angular_momentum_per_mass`), the radial equation (`_accel`, private) and the orbit equation (`acceleration`) should be
the laws, taking Tier 15a's metric (`metric.py`, `schwarzschild.py`), with r_s not recomputed (D10).

### D1. The orbit's kind is not decided (item 76)

`perihelion_state` (lines 49 to 54) sets L² = GM p and A from u'(0) = 0 at u₀ = (1 + e)/p, and `run` integrates
whatever results. Nothing decides whether u₀ is a perihelion of a bound orbit. The cubic f(u) = A + B u − u² + r_s u³
has u₀ as a root; deflating it exactly gives f(u) = (u − u₀)(r_s u² + c₁ u + c₀) with c₁ = r_s u₀ − 1, c₀ = B + c₁ u₀.
The orbit is bound with u₀ its perihelion when the quadratic has two real roots u₁ < u₃ with 0 < u₁ < u₀ < u₃; it
escapes when u₁ ≤ 0 (A ≥ 0); it plunges when the quadratic has no real root or u₀ > u₃ (then f'(u₀) > 0 and u₀ is an
apoapsis, or the barrier is gone). With p ≤ 0 (e ≥ 1) the division at line 50 runs first: e = 1 raises
ZeroDivisionError, e > 1 raises "GM and L² are above zero (A15b.1)", which names the wrong condition. A circular orbit
(e → 0) gives perihelia from rounding noise in w, since w > 0 ≥ wn then turns on the last bit. The roots are the
turning points item 76 asks for; each comparison is a `decide` on their ranges. New id A15b.5 (Sprint 1).

### D2. `run`'s residual and floor

`run` keeps the largest relative residual of the first integral (line 71) and returns it; nothing compares it with a
bound, and the scale's floor `1e-300` is bare. The residual over 415 revolutions is 2.9 × 10⁻¹⁴ at 4000 steps and
4.9 × 10⁻¹³ at 2000 (both runs here): it measures the integrator's drift, and a bound derived from the step's local
error and the rounding of the five-term sum makes it a check (Sprint 8).

### D3. The closed form's model error (item 72)

`closed_form_per_orbit` (line 85) returns 6πGM/(c²a(1 − e²)), the first order in μ = GM/(c²p). The 60-digit advance of
the same geodesic, Mercury's a = 0.38709927 au, e = 0.20563593, GM = 1.32712440041 × 10²⁰ m³/s², is

    Δ_exact = 5.01866144888855317709 × 10⁻⁷ rad a revolution,
    Δ_1     = 5.01866043966842234022 × 10⁻⁷ rad (the closed form),
    (Δ_exact − Δ_1)/Δ_1 = 2.0109 × 10⁻⁷,   (Δ_exact − Δ_1)/(π μ²) = 45.31716,  μ = 2.66248 × 10⁻⁸.

In the code's parametrisation (L² = GM p exactly, u₀ = (1 + e)/p) the second-order coefficient fits 45 + (15/2)e² =
45.31715 to six digits, that is Δ = 6πμ + (15π/2)(6 + e²)μ² + O(μ³): the Poincaré–Lindstedt expansion of u'' + u = k +
εu² to second order gives this form, and Sprint 5 derives it in the lesson and checks it against the elliptic-integral
value. The coefficient is not the textbook (3π/2)(18 + e²) because that one belongs to the parametrisation by the two
turning points u = (1 ± e)/p; the code's aphelion root is u₁ p = 0.79436423, not 1 − e = 0.79436407. The model error
of the closed form for Mercury is 1.01 × 10⁻¹³ rad a revolution, 8.6 × 10⁻⁶″ a century (42.9804754 against
42.9804841): far below Clemence's 0.94, and at the seventh significant digit. The phrase "agreement to seven digits"
in the plan is restated in ranges below.

### D4. The century's count of revolutions

`orbits_per_century` divides the Julian century by Newton's period 2π√(a³/GM): 415.20088 revolutions. The geodesic's
radial period in coordinate time differs from Kepler's at the order GM/(c²a) ≈ 2.6 × 10⁻⁸, which moves the advance a
century by about 10⁻⁶″, and the true mean motion of Mercury carries the planets' perturbations as well. Both are model
errors of the conversion, below the run's own 6 × 10⁻⁵″, to be carried with their sizes (Sprint 6).

### D5. The run's declared error, and "seven digits" as ranges

The runs against the 60-digit Δ_exact:

| Run | Relative error of the run | Twin's shift, relative to Δ |
| --- | --- | --- |
| 1 revolution, 1000 steps | 1.626 × 10⁻⁴ | 1.626 × 10⁻⁴ |
| 1 revolution, 2000 steps | 1.0155 × 10⁻⁵ | 1.0155 × 10⁻⁵ |
| 1 revolution, 4000 steps | 6.46 × 10⁻⁷ | 6.53 × 10⁻⁷ |
| 1 revolution, 8000 steps | 6.06 × 10⁻⁸ | 5.3 × 10⁻⁹ |
| 415 revolutions, 2000 steps | 1.01605 × 10⁻⁵ | |
| 415 revolutions, 4000 steps | 6.32 × 10⁻⁷ | |

The error falls as h⁴ to 4000 steps; at 8000 the rounding of the per-revolution placement (about 10⁻¹⁴ rad) takes
over, and the twin's floor no longer tracks the error. The error is almost all RK4's phase error on the Newtonian part
u'' + u = k, which the twin shares: the run less the twin is right to about 7 × 10⁻⁹ at 4000 steps.

The preset's figure: 42.98051 a century, with the step-doubling estimate −2.730 × 10⁻⁵″ and the twin's floor 3 ×
10⁻⁵″, stored as `Quantity(42.98051..., radius=6 × 10⁻⁵)`. The true error is +2.717 × 10⁻⁵″ (42.9805112 against
42.9804841). The estimate holds as a labelled estimate, right to 0.5 %, and the radius contains the error by a factor
of two; but it is an estimate stored in the field of a proven radius, and the Richardson-corrected value 42.98051122 −
0.00002730 = 42.98048392 sits 1.3 × 10⁻⁷″ from the exact one, which the preset does not report.

Restated as ranges, for Mercury's a, e and the Sun's GM as floats:

- the geodesic's exact advance: 42.98048405″ a century (60 digits; the per-century conversion of D4 aside);
- the closed form: 42.98047541″, low by 8.6 × 10⁻⁶″ (2.0 × 10⁻⁷ relative), its model error;
- the 4000-step run: 42.98051122″, high by 2.72 × 10⁻⁵″ (6.3 × 10⁻⁷ relative): it agrees with the exact geodesic to
  six significant digits (seven does not hold), and with the closed form to 8.3 × 10⁻⁷ relative;
- the Richardson-corrected run: 42.98048392″, low by 1.3 × 10⁻⁷″ (3 × 10⁻⁹ relative): seven digits and more.

The proof path. The exact advance of the Schwarzschild geodesic is a closed form, 4K(k)/√(r_s(u₃ − u₁)) − 2π, and
the arithmetic-geometric mean encloses itself: after each step the limit lies between bₙ and aₙ, so K is enclosed by
outward-rounded AGM steps, and the roots u₁, u₃ by the outward-rounded quadratic formula of D1. That is a proven
enclosure of the advance, available now from Tier 0's ranges, with no integrator. The RK4 run stays as the simulation
of the orbit, its error measured against the enclosure and its step-doubling estimate labelled, until Tier 5's Lohner
machinery (`tier5_lohner_audit.md`, L2s to L6s; `tier5_calculus_audit.md`, S7 to S10) encloses the run itself
(Sprint 5 and "For the owner", 1).

### D6. The plunge's open path, and the slope at the double root

`release` (lines 28 to 34) accepts any x₀ > 1 and λ > 0; its docstring says the fall is open "as it is for λ < 3",
which is true (the numerator x² − 2λx + 3λ has discriminant 4λ(λ − 3) < 0) but not checked. With λ = 4 and x₀ = 7
(V'(7) = 2.08 × 10⁻³ > 0, Ê² = 0.92711 below the barrier V(2) = 1) the release is accepted, `plunge` then runs ten
million steps on a bound orbit before its RuntimeError, and `horizon_proper_time` fails inside `math.sqrt` with
"expected a nonnegative input, got −9.3 × 10⁻⁶", naming no assumption. With λ = 4 and x₀ = 2, the unstable circular
orbit, `horizon_proper_time` raises ZeroDivisionError. The fall is open when λ < 3, or when λ ≥ 3 and either x₀ lies
below the inner circular orbit x₋ = λ − √(λ² − 3λ) with V'(x₀) > 0, or Ê² > V(x₋). Each comparison is a `decide`; new
id A15b.6 (Sprint 2).

`potential_slope` (line 33) forms x² − 2λx + 3λ by expansion. At λ = 3 the numerator is (x − 3)², and at x = 3 + 10⁻⁷
the float carries 11 % relative error (Fraction run, 199 points): the sign is right there by luck of rounding, and
a decision of stable or unstable near the ISCO cannot rest on it. The form ((x − λ)² − λ(λ − 3))/x⁴ is the same
polynomial and has no cancellation at λ = 3; with λ − 3 formed exactly where λ is given exactly, the sign near the
double root is decided (Sprint 3).

### D7. The plunge's errors

`horizon_proper_time(2.9, 2.99)` returns 55.14413822388 with the estimate 2.97 × 10⁻⁹ from half the panels. The 40-digit
value is 55.14413817234: the error is 5.15 × 10⁻⁸, seventeen times the estimate. The estimate measures Simpson's
truncation, which is 10⁻¹³ at 2000 panels; the error is rounding in Ê² − V(x) at small s, where V'(x₀) = 5.4 × 10⁻⁴
and the gap is 2.6 × 10⁻¹⁰ at the first node. The gap is exact without cancellation as

    V(x₀) − V(x) = (x₀ − x) [1/(x x₀) − λ(x₀ + x)/(x² x₀²) + λ(x₀² + x₀ x + x²)/(x³ x₀³)],   x₀ − x = s²,

so the integrand 2s/√gap is 2/√[...], whose value at s = 0 is 2/√V'(x₀) with no special case (Sprint 4). The test's own
Simpson for φ has the same cancellation.

`plunge` returns σ, t̂, φ and x as bare floats with no error. Against the 40-digit quadratures at x_stop = 1.1:

| Output | 40-digit value | h = 10⁻⁴ error | h = 2 × 10⁻⁴ error |
| --- | --- | --- | --- |
| σ = cτ/r_s | 55.0253824294321 | −4.8 × 10⁻¹⁰ | −2.7 × 10⁻⁹ |
| t̂ = ct/r_s | 86.7685813593432 | +3.9 × 10⁻⁸ | +8.7 × 10⁻⁸ |
| φ | 14.6235263638415 | −2.6 × 10⁻¹⁰ | −5.7 × 10⁻¹⁰ |

The errors do not fall as h⁴: the stop is placed by linear interpolation (line 67), whose error is O(h²), while the
steps are O(h⁴). The quadratures of σ, t̂ and φ in x are the reference the run should be measured against, and the stop
should be placed by the Hermite interpolant as the perihelion is (Sprint 9). The default h = 10⁻⁵ and max_steps = 10⁷
are bare. The explainer's figures (55.025, 86.77, 2.33 turns; 55.133, 89.39; 55.144 to the horizon; the radial fall
7.01, exact 7.0052) agree with the 40-digit values at the digits shown; its "estimate 3 × 10⁻⁹" is D7's understated
one.

### D8. The Sun's quadrupole and the comparison's model errors (A15b.2, A15b.3)

A15b.2's enforcing function `sun_quadrupole_bound` returns |0.010| + 0.02 = 0.03″ a century and checks nothing; the
figure lives in engine code (line 119) and does not enter the comparison. Mercury's comparison has these named model
errors beside Clemence's σ = 0.94″, none carried today:

| Term | Size a century | Source |
| --- | --- | --- |
| The Sun's quadrupole J₂ | ≤ 0.03″ | Clemence's row 0.010 ± 0.02; Park et al. (2017) 0.0286 (read through Wikipedia) |
| The Sun's spin (Lense–Thirring) | of order 10⁻³″ | to be read from Park et al. (2017) |
| The planets' terms crossed with the relativistic term | to be sourced | Park et al. (2017) or Will (2018) |
| The second order of the closed form | 8.6 × 10⁻⁶″ | D3, computed |
| Mercury's own mass, m/M = 1.66 × 10⁻⁷ of Δ | 7.1 × 10⁻⁶″ | the two-body first order has G(M + m) |
| Newton's period in the conversion | about 10⁻⁶″ | D4 |
| The run's error | 2.7 × 10⁻⁵″ (estimate) | D5 |
| The inputs' ranges: GM's σ = 10¹⁰ m³/s², a and e to their least count 10⁻⁸ | 3 × 10⁻⁹″; 2.3 × 10⁻⁴″ | per century Δ ∝ GM^{3/2} a^{−5/2} |

Whether J₂ is a term to add or one Clemence already subtracted depends on whether his 531.54 contains the row 0.010 ±
0.02; the record holds the totals only, so the code cannot say ("For the owner", 3). A15b.3 (the planets from the
record) has no check written; a check is possible (the residual is read from the dataset by its key, and the row it
subtracts is named), or the registry states why none is.

The verdicts stand on any of these readings. Against 42.56 ± 0.94 the geodesic's 42.98048 is 0.45σ (agree, within
3σ); Newton's 0 is 45σ (disagree, beyond 5σ). If Clemence's ± were probable errors (the record reads them as standard
uncertainties on Berche and Medina's word; the paper is unread), σ = 1.39 and the two verdicts are 0.30σ and 30.6σ,
unchanged.

### D9. The registry

A15b.2, A15b.3 and A15b.4 have no line that refuses (tool R4). A15b.4's enforcing functions `step_doubling` and `run`
declare the estimate but refuse nothing: the estimate is trustworthy only in the asymptotic regime, and a check is
possible there (D5's table shows the ratio of successive differences, (Δ(h) − Δ(h/2))/(Δ(h/2) − Δ(h/4)), at 15.7 for
2000/4000 against the 16 of order four, and failing past 8000 where rounding enters). Lines cite ids where nothing is
checked: `radii.py` 21 to 23 (constants), `plunge.py` 51, `orbit.py` 70, `presets/tier15b.py` 31, 54 and 68. Two new
ids: A15b.5 (D1) and A15b.6 (D6).

### D10. One function for each operation (R5)

`orbit.rk4_step` and the RK4 written inline in `plunge.plunge` are the fifth and sixth copies of classical RK4; Tier
10's `physics/analytical/integrators.rk4` is the named one, an earlier tier, importable. `orbit.coefficients`
computes r_s = 2GM/c² beside Tier 15a's `schwarzschild_radius`. `plunge.horizon_proper_time` writes Simpson's rule a
third time (Tier 15a's `clocks._simpson`, the test's own), pending the named quadrature of the calculus audit.

### D11. Refusals

Every refusal is a bare `raise ValueError` or `RuntimeError`; four lines test two conditions at once (`orbit.py` 26,
79; `plunge.py` 32, 43). In the `enforce` form, the kinds by `creative_mode.md` section 2:

| Line | Condition | Id | Kind |
| --- | --- | --- | --- |
| `orbit.py` 26 | GM > 0 | A15b.1 | HELD (a range past it divides by it) |
| `orbit.py` 26 | L² > 0 | A15b.1 | HELD |
| `orbit.py` 79 | ratio ≥ 0 | A15b.1 | HELD |
| `orbit.py` 79 | ratio below the derived bound | A15b.1 | INPUT (lifted, the two-body problem in G(M + m) replaces it) |
| `perihelion.py` 51 | steps ≥ 2, orbits ≥ 1 | A15b.4 | INPUT, two calls |
| `perihelion.py` 78 | two perihelia | A15b.4 | EVENT |
| new, `run` | the orbit bound with u₀ its perihelion | A15b.5 | EVENT (a plunging or escaping orbit has no second perihelion) |
| `plunge.py` 32 | x₀ > 1 | A15b.6 | HELD (the release must be outside the horizon for Ê² = V(x₀) to mean an energy) |
| `plunge.py` 32 | λ > 0 | A15b.1 | INPUT (λ = 0 is the radial fall, a closed form; allowed once named) |
| new, `release` | the fall open | A15b.6 | EVENT |
| `plunge.py` 43 | 1 < x_stop, x_stop < x₀ | A15b.6 | HELD, PRECONDITION, two calls |
| `plunge.py` 81 | x_stop reached in max_steps | A15b.4 | EVENT |
| `plunge.py` 89 | panels even | A15b.4 | INPUT |
| `radii.py` 38 | x > 3/2 | A15b.1 | HELD (the pole of λ(x)) |
| `radii.py` 49, 51, 64, 80, 92 | positive rationals, off the pole, a sign change | A15b.1 | HELD |

### D12. The data

- The Sun's GM. The dataset's record is "IAU 2015 nominal, 1.3271244 × 10²⁰", stated; the code never reads it and
  reads Tier 5's `SUN_GM` = 1.32712440041 × 10²⁰ with σ = 10¹⁰, whose own line sources it to the IERS Conventions
  (2010), Technical Note 36, Table 1.1 (TDB-compatible). The lesson calls the figure the code uses "IAU 2015". The IAU
  2015 B3 value is a nominal conversion constant, exact by definition, and no measurement.
- Clemence's figures. The record holds the residual 42.56 ± 0.94 only; the observed 5599.74 ± 0.41, the precession
  5025.645 ± 0.50, the planets 531.54 ± 0.69 and the asphericity 0.010 ± 0.02 are in the source string and in the
  trigger test's code, and the engine holds the asphericity (perihelion.py 119). Each row of Table 2 is to be its own
  record with its convention; the arithmetic checks (5599.74 − 5557.18 = 42.56, √(0.41² + 0.85²) = 0.944, √(0.50² +
  0.69²) = 0.852).
- Mercury's GM, 2.2031868551 × 10¹³ m³/s² (DE440), is written in the preset (line 30) and in the test; the au (149 597
  870 700 m, exact by IAU 2012 B2) in the preset and three tests; c a second time in the preset (line 99).
- a and e are stated without their least count (10⁻⁸ au and 10⁻⁸); the source note's "2.5 parts in 10⁶" is the
  sensitivity to the table's alternative, which gives no range.
- The trigger test's `GR_SIGMA = 0.001` has no source; Park et al.'s 42.9799 is read through Wikipedia.

### D13. Dimensions

The advance a century is returned and compared as `DIMENSIONLESS`; it is an angle per time, the dimension Tier 5's
`_RATE` (time⁻¹, the radian a ratio) already carries. The semi-major axis in au is recorded as `DIMENSIONLESS` with
the unit in a note. Inside the engine every argument is a float in SI with no dimension checked: u in m⁻¹, L² in
m⁴/s², A in m⁻², k and B in m⁻¹, ε and r_s in m.

## 3. The proofs the sprints rest on

### 3.1 The orbit's kind from the cubic (D1)

f(u) = r_s u³ − u² + B u + A, with f(u₀) = 0 by construction. Synthetic division by (u − u₀) gives r_s u² + c₁ u + c₀,
c₁ = r_s u₀ − 1, c₀ = B + c₁ u₀, remainder A + c₀ u₀ = f(u₀) = 0. For the motion w² = f(u) ≥ 0 starting at u₀ with
w = 0: if f'(u₀) < 0, u decreases from u₀ (u'' = f'(u)/2 < 0) and u₀ is a periapsis; the motion is bounded below by the
next root down, u₁, if u₁ > 0, and reaches u = 0 (escape) otherwise. If f'(u₀) > 0, u₀ is an apoapsis and the motion
increases u to the next root up, u₃, or to the horizon if none lies below 1/r_s. Each sign is a `decide` on ranges of
the roots, which the quadratic formula gives with outward rounding (the smaller root as c₀/(r_s u₃) to avoid
cancellation).

### 3.2 The exact advance by the AGM (D5)

With u₁ < u₀ < u₃ the half-period is ∫_{u₁}^{u₀} du/√(r_s(u − u₁)(u₀ − u)(u₃ − u)) = 2K(k)/√(r_s(u₃ − u₁)), k² = (u₀ −
u₁)/(u₃ − u₁) (Byrd and Friedman, Handbook of Elliptic Integrals, 233.00), and K(k) = π/(2 M(1, √(1 − k²))) (Gauss).
For 0 < b < a, the AGM steps aₙ₊₁ = (aₙ + bₙ)/2, bₙ₊₁ = √(aₙbₙ) keep bₙ ≤ bₙ₊₁ ≤ M ≤ aₙ₊₁ ≤ aₙ, so each step's pair
is an enclosure, and aₙ − bₙ falls quadratically. With outward rounding of each step the enclosure is proven.

### 3.3 The stability identity (D6, section 2)

Along the circular orbits V'(x, λ(x)) = 0, so V'' + ∂_λV' · λ' = 0, with ∂_λV' = (3 − 2x)/x⁴. Hence V''(x) = ((2x −
3)/x⁴) λ'(x), and for x > 3/2 the signs of V'' and λ' agree.

### 3.4 The second order of the advance (D3)

The lesson to derive: u'' + u = k + εu², u = k[1 + e cos ψ + εk w₁(ψ) + (εk)² w₂(ψ)], ψ = (1 − δ)φ, δ = δ₁ εk +
δ₂ (εk)²; secular terms removed order by order give δ₁ = 1 and δ₂ = (5/4)(6 + e²) − 1 in the normalisation where the
advance a revolution is 2π(δ₁εk + (δ₁² + δ₂)(εk)²), with εk = 3μ; the run's fitted 45.31716 π μ² is the check. The
coefficients are to be worked in the lesson and checked against 3.2 to the 60-digit value, and taken from no
paragraph here.

## 4. The fix sprints, in order

Each lands on `wip/tier15b` with a test that would have caught its defect. Refusals are written as `enforce(id, holds,
message, error, lift=kind)` with `holds` from `decide` where a range decides; until `creative_mode.md` C1 and C2 reach
`main`, each refusal is a `raise` whose message begins with its id, converted by Sprint 11.

### Sprint 1: the orbit's kind decided (D1, A15b.5, item 76)

`orbit.turning_points(gm, l_squared, big_a)` returns the roots u₁, u₃ by section 3.1 as ranges; `orbit.orbit_kind`
returns BOUND, PLUNGING or ESCAPING by `decide`; `perihelion_state` checks 0 ≤ e < 1 before dividing; `run` refuses
anything not BOUND with u₀ the periapsis: `enforce("A15b.5", decide(u1, ">", 0) and decide(u0, "<", u3), "a run of
perihelia needs a bound orbit (A15b.5)", ValueError, lift=EVENT)`, and e below the rounding floor of w (derived) as
INPUT. Registry: A15b.5. Tests: Mercury bound; e = 1 refused naming A15b.5; λ = 2.9 (no barrier) refused as plunging;
A ≥ 0 refused as escaping.

### Sprint 2: the plunge's open path (D6, A15b.6)

`plunge.fall_is_open(x0, lam)` by section 2, D6: λ < 3 open by the discriminant; λ ≥ 3 by x₀ against x₋ and Ê² against
V(x₋), each a `decide`. `release` refuses a closed fall with `enforce("A15b.6", ..., lift=EVENT)` and x₀ ≤ 1 as HELD.
Tests: (7, 4) refused naming A15b.6; (2, 4) refused (on the unstable circle); (2.9, 2.99) open.

### Sprint 3: the slope at the double root, and stability (D6, section 3.3)

`potential_slope` as ((x − λ)² − λ(λ − 3))/x⁴; `radii.stability_sign(x)` returns the sign of V'' along the circular
orbits by section 3.3, in integers at rational x. Test: 199 points x = 3 + k × 10⁻⁷, λ = 3, within 4 half-ulps of the
Fraction value (was 11 %); stability negative at 29/10, positive at 31/10.

### Sprint 4: the horizon's proper time without cancellation (D7)

The integrand by the factored gap of section 2, D7; Simpson's rule from one named function (Tier 15a's `_simpson`
made public in 15a's re-opening, or the calculus audit's named quadrature when it lands); the estimate keeps its label
and adds the rounding bound of the sum. Test: (2.9, 2.99) within the declared error of 55.14413817233617 (the
40-digit value, in the test with its derivation), which the present code fails.

### Sprint 5: the exact advance enclosed, and the closed form's model error (D3, D5, sections 3.2 and 3.4)

`perihelion.exact_advance_per_orbit(gm, a, e)`: the AGM enclosure of section 3.2 on ranges, returning a `Quantity`
with its proven radius. `perihelion.closed_form_model_error(gm, a, e)`: the second-order term (15π/2)(6 + e²)μ²,
derived in the lesson by section 3.4, as the closed form's model error. Tests: the enclosure contains the 60-digit
5.01866144888855 × 10⁻⁷ for Mercury and 259.0920349° for the black-hole orbit; the closed form within its model error
of the enclosure's midpoint (to a factor below 1.1, after the third order is bounded).

### Sprint 6: Mercury's comparison with its model errors (D4, D8, A15b.2, A15b.3)

`_mercury_evidence` states the enclosure of Sprint 5 converted a century, with the model errors of section 2, D8 as
one named budget, each read from a dataset record or computed by a named function; the RK4 run is the simulation's
check beside it. A15b.2 enforced on the line where the bound joins the budget: `enforce("A15b.2", decide(bound, "<",
residual_sigma / 3), "the Sun's quadrupole is negligible against the residual's σ (A15b.2)", ValueError,
lift=PRECONDITION)`, the third from the requirement that the neglect cannot move a verdict across 3σ. A15b.3 checked
where the residual is read (its key and the row it subtracts). Test: the budget's terms named and sized; the verdict
0.45σ.

### Sprint 7: the data (D12, D13)

Records for each row of Clemence's Table 2 with its convention; the Sun's GM as Tier 5's IERS figure with σ (the IAU
2015 record removed or stated as the nominal constant); Mercury's GM from DE440 with its source; the au as the exact
IAU 2012 definition; a and e with their least count; the advance a century in rad/s (Tier 5's `_RATE`). The preset and
the trigger test read them; `GR_SIGMA` removed in favour of the enclosure. Tests: the trigger reads every figure from
the dataset.

### Sprint 8: the run's error checked (D2, D5, D9, A15b.4)

`step_doubling` runs h, h/2 and h/4 and enforces the ratio of successive differences within [16(1 − ρ), 16(1 + ρ)],
ρ derived from the next term's size at h (A15b.4, EVENT); the first integral's residual compared with its derived
bound; the declared error stored as an estimate, and no `Quantity` radius, until the Lohner enclosure. Tests: 2000,
4000 pass; 8000, 16000 (rounding-dominated) refused naming A15b.4.

### Sprint 9: the plunge's declared error (D7)

The run's σ, t̂ and φ measured against their quadratures in x (named functions, Sprint 4's integrand); the stop placed
by the cubic Hermite interpolant of x over the step; h derived from the target error. Test: errors at 10⁻⁴ and 2 ×
10⁻⁴ fall by the order of the method.

### Sprint 10: one RK4, one r_s (D10)

`orbit.rk4_step` and `plunge`'s inline steps through Tier 10's `integrators.rk4`; r_s from Tier 15a's
`schwarzschild_radius`; `acceleration` renamed to the orbit equation's name; the conserved E and L and the radial
equation as named public functions.

### Sprint 11: the refusals through `enforce` (D11; after C1 and C2 on `main`)

Section 2, D11's table, one call per condition, kinds as listed.

### Sprint 12: tolerances derived (D9, D12)

`TEST_PARTICLE_RATIO` from the comparison: (m/M) Δ must stay below half Clemence's least count of 0.01″, so m/M <
0.005/42.98 = 1.16 × 10⁻⁴, or the two-body G(M + m) replaces the bound; the tests' `1e-12`, `1e-5`, `1e-6` and
`1e-300` each named from a bound; the bisection count in `_hermite_crossing` from 2⁻⁵³.

### Sprint 13: the registry (D9)

A15b.2 to A15b.6 each with its enforcing line and test; the citations on lines that check nothing moved to
docstrings.

### Sprint 14: ranges across the boundary (R1)

`radii.py` on Fractions and ranges (its proofs are already exact); `orbit.py` and `perihelion.py` return `Quantity`s
with dimensions at the boundary, the RK4 loop's floats inside it as the simulation, its result carrying Sprint 8's
labelled estimate.

### Sprint 15: the lesson and explainers from the runs (item 69)

The lesson's table and the explainers' figures (259.09°, 79.41°, the plunge's σ, t̂ and turns, Mercury's 42.98051)
read from the runs by the build script; the lesson's "IAU 2015" for the IERS figure corrected; "seven digits" replaced
by section 2, D5's ranges; the plunge's "estimate 3 × 10⁻⁹" replaced by Sprint 4's.

The order: 1, 2 and 3 first (decisions by ranges, independent files); 4 and 5 next (the references the runs are measured
against); 6 and 7 together (the comparison and its data); 8, 9 and 10; 11 when C1 and C2 are on `main`; 12 to 15
last. Sprint 5's enclosure needs Tier 0's outward-rounded √; nothing in it waits for Tier 5's Lohner sprints.

## 5. For the owner

Recommended decisions, for the coordinator under item 94.

1. The figure Mercury's preset states. Options: (a) the proven enclosure of the geodesic's advance by the AGM (Sprint
   5), with the RK4 run as the simulation checked against it; (b) the RK4 run with its step-doubling estimate, labelled,
   until Tier 5's Lohner machinery encloses the run. Recommended: (a) now, since the advance has an exact closed form;
   the Lohner enclosure later for the plunge and for orbits under added forces, which have none.
2. Clemence's ± convention. The record reads them as standard uncertainties on Berche and Medina's word; the paper is
   unread. Recommended: read Clemence (1947) for the convention and Table 2's rows; until then mark the convention a
   secondhand reading. The verdicts hold either way (0.45σ or 0.30σ agree; 45σ or 30.6σ disagree).
3. The Sun's asphericity in Clemence's total. Recommended: carry each row of Table 2 as a record; add J₂'s bound to the
   comparison's model errors only if the row lies outside the 531.54, and say which in the record.
4. The Sun's GM. Recommended: Tier 5's IERS (2010) figure with σ = 10¹⁰ m³/s², as the code uses; the IAU 2015 nominal
   value stated only as the nominal constant it is, and the lesson's label corrected.
5. The model errors still to be sourced (Lense–Thirring, the planets crossed with the relativistic term). Recommended:
   read Park et al. (2017) in full and avoid Wikipedia, and take both terms with their sizes from it.
6. The black-hole worlds. ISCO, photon sphere and plunge have proofs and runs but no presets of their own (item 69:
   base case, sweep, breakdown, alternate universe). Recommended: after Sprints 1 to 3, a family of presets in which the
   Scene runs the geodesic (not Newton's law), the ISCO and the open fall decided on screen by the ranges of Sprints 1
   and 2.

## 6. The merge into `main` (2026-10-17, owner item 110)

`prep/tier15b` (13a4a424: `wip/tier15b` and this partial audit on `main`) merged by the branch gate of item 110,
reviewed by the merge lane. Done at the merge, each of kind 1 or 2: D12 in part, the trigger test reads Clemence's
observed advance and general precession from the record `mercury` and the planets' sum and the residual from
`MERCURY_PERIHELION` (the planets' row added), the invented σ = 0.001 of Einstein's 42.98 is gone (a prediction, no
measured σ), Mercury's GM is read from DE440's record (`third_law.gm_planet`), and the IAU 2015 row is labelled a
nominal constant read by no code; D5, each evidence row names its width an estimate; D7, the explainer gives the
horizon's proper time its measured error, about 5 × 10⁻⁸, and calls the 3 × 10⁻⁹ estimate no bound.

Open, as sprints on `main`: Sprints 1 to 15 of section 4, the enclosure of the advance by the AGM (Sprint 5) first,
and D12's remaining rows (Clemence's page read, a and e with their least count).

