# Tier 13a's continuum: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 13a). It audits `engine/tier13a_continuum/` on `main` at 6fef1932: `diffusion.py` (FTCS and Crank–Nicolson),
`advection.py` (first-order upwind and the split step), `projection.py` (the periodic pressure projection by
Gauss–Seidel), `cavity.py` (the lid-driven cavity on a MAC grid by SOR) and `assumptions.py` (A13a.0.1 to
A13a.2.2), with the simulation code that enforces 13a's assumptions: `simulation/grid_field.py` (the dye grid) and the
A13a.1.1 citations of `simulation/brownian.py`. `simulation/fluids.py` is Tier 12's van der Waals fluid (A12.80 to
A12.82) and cites no 13a id; it goes to the Tier 12 audit. The viewers (`viz/dye_grid_panel.py`,
`viz/scene_calls.py`) cite A13a.1.1 in docstrings and compute nothing. The open branch `wip/tier13a` is listed in
section 6 for its own sweep.

Line numbers are those of 6fef1932. The runs are two scratch scripts: each scheme against the same scheme stepped in
`fractions.Fraction` on the floats' own rational values, which is exact for its rational coefficients; and the
projection and the cavity run on the engine as it stands.

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked: whether its refusals raise with an assumption id on the line of the
check, and whether they go through the one named `enforce` (owner items 81 and 88; `enforce` is not yet on `main`, so
the sprints write the raise with the id and a `# enforce:` comment naming its kind, as the Tier 11c audit did);
whether a comparison decides by the ranges (item 76); whether the result carries its dimension and is written in
vector notation; whether the law it computes is a named function; whether each truncated model carries its model
error (`docs/DATA.md`, "A model's own error"), the grid as a field above all (item 86,
`docs/plans/discrete_to_continuous.md`, rows "A grid of field values as a field" and "A gas as a continuous fluid");
and whether each tolerance names its derivation.

The runs (u = 2⁻⁵³, M the largest starting value):

- FTCS, r ∈ {0.5, 0.3, 0.1}, 40 places, 60 steps, 5 random starts: 900 checks of the bound N·γ₄(1 + 4r)·M of
  section 4.1, 0 failures, worst 0.116 of the bound.
- Crank–Nicolson, r ∈ {0.5, 1, 2.66, 10}, 30 places, 30 steps, 3 starts: the error after N steps is at most
  1.5, 1.5, 2.0 and 3.9 times N·u·M. No bound is carried in the code.
- Upwind, C ∈ {0.25, 0.7, 1}, 40 places, 60 steps, 3 starts: at most 1.35 N·u·M.
- The dye's total after 2000 steps, relative drift: FTCS 2.9e-16, upwind 4.4e-16, Crank–Nicolson 2.9e-13.
- `courant_number` at dt = dx/|u|, 10⁵ random pairs: the float C exceeds 1 in 5913 cases, by at most 2.00 u; the
  exact C of the floats exceeds 1 in 50 147 cases.
- `largest_stable_time_step`, 10⁵ random pairs: the exact r of the returned dt exceeds 1/2 in 49 990 cases, and the
  float r exceeds 1/2 in 4968, so `explicit_step` refuses the step the function returns. A case: D =
  6.321805352961522, dx = 0.06008145054721239 gives r = 0.5000000000000001, refused.
- The modified equation's leading term against the observed error, D = 1, a Gaussian from t = 1 to t = 2, the error in
  units of the peak at dx = 0.1 and 0.05:

  | scheme | r | observed | order | leading-term estimate |
  |---|---|---|---|---|
  | FTCS | 0.25 | 7.82e-5, 1.95e-5 | 2.000 | 1.91e-4, 4.77e-5 |
  | FTCS | 0.5 | 3.13e-4, 7.82e-5 | 2.002 | 7.63e-4, 1.91e-4 |
  | Crank–Nicolson | 0.25 | 1.56e-4, 3.91e-5 | 2.000 | 3.81e-4, 9.53e-5 |
  | Crank–Nicolson | 2.0 | 1.49e-4, 3.86e-5 | 1.945 | 3.81e-4, 9.53e-5 |

  The estimate (section 4.4) exceeds the observed error by a factor 2.4 to 2.6 in each run.
- The projection of the Taylor–Green vortex after one self-advection (dt = 0.05): at n = 32 the painted divergence is
  2.8e-15, the advected one 0.097, Gauss–Seidel takes 279 sweeps and leaves 9.75e-13; at n = 16, 82 sweeps; at n = 33
  (odd), 991 sweeps, and the right side's sums over the four parity classes are −0.83, 0.024, 0.024 and 0.78.
- The cavity at n = 16, Re = 100: steady at t = 7.12 (334 steps, 1.3 s); the largest interior |u| is 0.774 and |v|
  0.416; the largest divergence 9.98e-7; the centreline minimum −0.17535 at y = 0.4925. Stopped at the steady
  tolerance 1e-5 in place of 1e-3, the minimum is −0.17564: a shift of −2.85e-4.
- `richardson((16, 24, 32), ...)` on f = 1 + h/2 returns p = 1.0000000000000586 and the limit 1.0000000000000013.

## 2. The findings

The verdict is one of three: holds (the result is proven and the operation is clean), defect (a rule of the sweep is
broken), gap (the result holds and a piece the theory uses is missing or wider than it need be).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | diffusion.py:40-46 | the point release M exp(−x²/4Dt)/√(4πDt) solves c_t = D c_xx on the line (A13a.0.2) | holds as mathematics | the heat kernel (Crank, The Mathematics of Diffusion, 2nd ed., 1975, chapter 2); the float result is D1 |
| H2 | diffusion.py:70-79 | FTCS is stable for r ≤ 1/2 (A13a.0.3) | holds | with the mirrored ghost the second difference L is symmetric, its eigenvectors cos(kπ(i + 1/2)/n), its eigenvalues −4 sin²(kπ/2n), k = 0 to n − 1; the factor 1 − 4r sin² lies in [−1, 1] for r ≤ 1/2, and every coefficient r, 1 − 2r, r (1 − r, r at an end) is non-negative, so the step does not raise the largest magnitude (section 4.1). The decision on the float r is D2 |
| H3 | diffusion.py:82-118 | Crank–Nicolson is bounded for every r > 0 and has no maximum principle above r = 1 (A13a.0.4) | holds | the step matrix (I − rL/2)⁻¹(I + rL/2) is symmetric with eigenvalues (1 − 2rs)/(1 + 2rs) ∈ (−1, 1], so it is non-expansive in the 2-norm for every r; for r ≤ 1 the explicit half has non-negative coefficients and the implicit half's inverse is a non-negative matrix with row sums 1, so it is non-expansive in the largest magnitude too (section 4.3) |
| H4 | diffusion.py:94-118 | Thomas's algorithm's pivots stay positive (A13a.0.4) | holds | the first pivot is 1 + r/2; inside, p_i = 1 + r − (r/2)²/p_(i−1) ≥ 1 + r − (r/2)²/(1 + r/2) > 1 + r/2; the last is 1 + r/2 − (r/2)²/p ≥ 1. The roundings are uncounted (D1) |
| H5 | diffusion.py:63-67, 136-138; advection.py:57-58 | the dye's total Σc_i dx is conserved (A13a.0.1, A13a.1.2) | holds in exact arithmetic | FTCS's flux differences telescope with the mirrored ghosts; for Crank–Nicolson L1 = 0 and L symmetric, so 1ᵀ(I − rL/2)⁻¹(I + rL/2) = 1ᵀ; upwind's faces telescope on the ring. The floats' drift (2.9e-13 after 2000 Crank–Nicolson steps) is bounded nowhere (G1) |
| H6 | advection.py:1-28 | the upwind factor \|g\|² = 1 − 2C(1 − C)(1 − cos kdx) and the bound C ≤ 1 (A13a.1.1) | holds | g = 1 − C + Ce^(−ikdx) expands to the stated modulus; at kdx = π, \|g\| = \|1 − 2C\| |
| H7 | advection.py:21-26 | upwind's numerical diffusion u dx(1 − C)/2, a labelled estimate (A13a.1.1) | holds as a labelled estimate | the modified equation to first order (Warming and Hyett, J. Comput. Phys. 14, 159-179, 1974); tested on the variance's growth. It is carried on no reading (D5) |
| H8 | projection.py:58-80, 150-157 | after the projection the discrete divergence is the solver's residual (A13a.2.1) | holds in exact arithmetic | `laplacian` is defined as `divergence(gradient(p))`, so div(u* − grad p) = b − Lp; measured 9.75e-13 at n = 32 |
| H9 | projection.py:50-55 | the painted Taylor–Green field is divergence-free on the grid | holds in exact arithmetic | the central differences give cos x cos y sin h/h − cos x cos y sin h/h = 0 at every place; the painted floats leave 2.8e-15 (D16) |
| H10 | projection.py:126-147 | for even n: the null space is the four parity-class constants, b is compatible, ρ_J = (1 + cos(4π/n))/2, and the pressure is within n·tol/λ₁ of the solution in the 2-norm, λ₁ = sin²(2π/n)/h² (A13a.2.1) | holds for even n | the stride-two stencil splits into four periodic grids of n/2 places; the central divergence telescopes on each class; the eigenvalues of −L are (sin²θ₁ + sin²θ₂)/h², θ = 2πk/n; ‖r‖₂ ≤ n‖r‖∞. Odd n is D15. The rate ρ_J² per sweep assumes a consistent ordering, which the periodic natural ordering is not: an estimate, unlabelled |
| H11 | cavity.py:81-143 | the cavity's divergence after the correction is the Poisson residual, and the Neumann system is consistent (A13a.2.2) | holds in exact arithmetic | the wall faces are zero in u* and stay zero, the mirrored ghost gives zero gradient across a wall, so div u = div u* − L_N φ; Σb = 0 since no wall face carries flux. Measured 9.98e-7 at the tolerance 1e-6 |
| H12 | cavity.py:37-52 | no slip by ghost cells: the ghost is −(neighbour) at a fixed wall and 2U − (neighbour) at the lid (A13a.2.2) | holds | the mean of ghost and neighbour, the linear interpolant at the wall half a cell away, is 0 or U; second order |
| H13 | cavity.py:116-130 | SOR with ω = 1.8 converges (A13a.2.2) | holds | Ostrowski–Reich: SOR converges for 0 < ω < 2 on a symmetric positive definite system; the singular consistent Neumann case converges on the complement of the constants (Keller, 1965, to be read). ω's choice is G4 |
| H14 | cavity.py:228-245 | Richardson's three-grid order and limit | holds as an estimate | recovers p = 1 and f₀ = 1 of a pure power law to 6e-14; the floats and the label are D14 |
| H15 | grid_field.py:84-94, 120-127 | the explicit bound and the Courant bound decided on the inputs' worst ends (A13a.0.3, A13a.1.1) | holds | r from D.upper, dt.upper and dx.lower; C from the larger end of \|speed\|; both raise naming the id. The floats' last rounding is D2 |
| H16 | grid_field.py:129-137 | a new current refused before the grid moves (A13a.1.1) | holds | the check precedes `advance_to` |
| D1 | diffusion.py, advection.py, projection.py, cavity.py (every step); projection.py:44-47; grid_field.py:143-155 | each grid value and each reading is an enclosure or a labelled estimate | defect | every scheme returns bare floats with no radius (the tool's R1 rows); `VelocityField.at` gives each value one rounding of radius, while the stored value differs from the exact-arithmetic run by up to N·γ·M; `field_profile` returns c, x and the total as Quantities of radius zero. Proven radii are in reach: FTCS and upwind in the largest magnitude, Crank–Nicolson by Varah's bound (sections 4.1 to 4.3) |
| D2 | diffusion.py:56-60, 70-74; advection.py:35, 52-53; projection.py:83-87; grid_field.py:61 | the stability bounds decided on floats, and each tolerance derived | defect | `largest_stable_time_step` returns a dt whose own r is refused by `explicit_step` in 5 % of cases (the case above); the float r is checked against 1/2 with the exact r unknown; `CFL_TOLERANCE = 1e-12` is 4500 times the 2.00 u that the rounding of C reaches; `advance_to`'s `+ 1e-9` names no derivation (forwarded from the Tier 11c audit) |
| D3 | diffusion.py:35, 44, 52, 59, 74, 86, 100, 128, 145, 153; advection.py:41, 50, 53; projection.py:87, 137; cavity.py:156, 195, 221, 235, 240; grid_field.py:80, 110, 114, 119 | each refusal names its assumption and goes through one named check (items 81, 88) | defect | these raise with no id in the message; `diffusion.run` cites A13a.0.5 (the truncation order) for a check on the scheme's name. No 13a refusal goes through `enforce` |
| D4 | assumptions.py | the registry says where each assumption is checked, or why it cannot be | defect | A13a.0.4 and A13a.0.5 are theorems and A13a.1.2 and A13a.1.3 constructions of the step: their entries name no check and give no reason; A13a.0.1's "six spreads" is checked on no line (D6); A13a.1.1 says the walkers' drift is "carried exactly", while each walker's place is a float sum rounded at each step; A13a.2.2 holds a figure marked UNVERIFIED (D12); A13a.0.5's text quotes measured figures (2.00, 9e-5, 6e-5) that no record holds |
| D5 | diffusion.py; advection.py; cavity.py; grid_field.py | each passage from the discrete to the continuous named, its criterion computed, its model error carried (items 72, 86) | defect | no assumption names the grid as a field; no run computes its criterion (points per spread σ/dx for the dye; the cell Reynolds number Uh/ν for the cavity) or carries the truncation's model error on a reading: FTCS's (D dx²/12)(1 − 6r)c_xxxx, Crank–Nicolson's (D dx²/12)c_xxxx + (D³dt²/12)c_xxxxxx, upwind's D_num c_xx. Lax and Richtmyer's equivalence theorem is named nowhere. `observed_order` and `peak_relative_error` return bare floats with no label |
| D6 | assumptions.py:19-31; diffusion.py | the bounded grid against the closed form of the unbounded line (A13a.0.1) | defect | "the half-width must exceed six spreads" is a threshold chosen by taste and checked on no line; the model error it leaves is computable: the first image term, e^(−W²/2σ²) of the peak at a wall of half-width W (1.5e-8 at W = 6σ), section 4.5 |
| D7 | advection.py:68-75; grid_field.py:65-70 | Lie splitting leaves no error for constant coefficients (A13a.1.3) | defect | the upwind step is periodic (A13a.1.2) and the Crank–Nicolson step has no-flux ends (A13a.0.1): the two discrete operators are circulant and non-circulant, and do not commute at the ends, so (dt/2)[A_h, B_h] is not zero on this grid. Its size is the profile's within a few places of the ends; unlabelled and unchecked |
| D8 | cavity.py:146-149, 55-78 | the predictor's explicit step is stable (A13a.2.2) | defect | the bound 1/(2U/h + 4ν/h²) assumes \|u\| + \|v\| ≤ 2U on every face at every step, which nothing proves (the Navier–Stokes equations have no maximum principle) and nothing checks; the run at n = 16 reaches 1.19 |
| D9 | cavity.py:11-12, 21, 146-180; projection.py:6; assumptions.py:159-160 | dimensions | defect | `STEADY_TOLERANCE` is a rate of change of velocity, m/s² (U²/L in the cavity's units), written "1/s"; the docstrings say the right side is div u*/dt, while the code solves Lφ = div u* for φ = dt·p; projection.py calls p "the pressure over density", while it is dt·P/ρ, in m²/s; `lid`, `length` and `nu` are plain floats (R6), `MAX_TIME` "s" in units where L = U = 1 |
| D10 | cavity.py:21, 24, 152-179, 200-212 | the run is steady when the minimum is read | defect | `STEADY_TOLERANCE = 1e-3` is underived; its share of the minimum is 2.85e-4 at n = 16, a tenth of the test's estimate, counted nowhere; `run_to_steady` returns `steady = False` at `MAX_TIME` and `centreline_minimum` reads such a state unrefused |
| D11 | projection.py:27, 114-124, 144; cavity.py:20, 86-94, 128 | the Poisson solves stopped by a proven residual bound | defect | `PROJECTION_TOLERANCE = 1e-12` and `PRESSURE_TOLERANCE = 1e-6` name no derivation; the residual is decided on a float whose rounding (about 1e-15 at n = 32, \|p\| = 0.026) is uncounted; the divergence left enters no reading as the incompressibility's model error |
| D12 | cavity.py:14-15; assumptions.py:146-170; tests/test_tier13a_cavity.py:7-47 | the cavity agrees with Ghia, Ghia and Shin (1982) | defect | the figure −0.21090 at y = 0.4531 is from memory (UNVERIFIED), written in the test with no dataset record, least count or convention; it is the table's least entry at a table place, while the run's figure is the profile's minimum; later solutions put that minimum near −0.214 (to be read, for example Marchi, Suero and Araki, J. Braz. Soc. Mech. Sci. Eng. 31, 2009). The estimate omits the parabola's vertex error, the steady tolerance's share and the residual's share. The cell Reynolds number is 6.25, 4.17 and 3.125 on the three grids, so upwind's viscosity is 3.1, 2.1 and 1.6 times ν: the extrapolation corrects 17 % at n = 16 with an estimate of 1.4 %, outside the asymptotic regime Richardson assumes. Lax and Richtmyer's theorem is linear: the cavity's convergence is an estimate, unlabelled |
| D13 | assumptions.py; cavity.py | a fluid as a continuum (item 86, the Knudsen number) | defect | the cavity is a fluid of Reynolds number alone: no fluid is named, no mean free path or Knudsen number Kn = λ/L is computed, and the slip of order Kn at the walls is no model error; for the dye, the molecules per cell (whose count sets the concentration's fluctuation 1/√N) is named nowhere |
| D14 | cavity.py:228-245 | one named Richardson operator | defect | a third Richardson beside `tier5_gravitation/long_run.py:193` and `tier9_oscillation/stepping.py:23`; its p and f₀ are bare floats, the estimate unlabelled |
| D15 | projection.py:31-42, 126-147 | odd n | defect | `VelocityField` takes any n ≥ 3; for odd n the stride-two stencil couples all places (two is invertible mod n), the null space is the constants alone, and λ₁ = sin²(π/n)/h², four times smaller than the docstring's, so its pressure bound understates by 4 and its rate is wrong (991 sweeps at n = 33 against 279 at n = 32) |
| D16 | projection.py:50-55 | the painted field | defect | `math.sin` and `math.cos` carry no error bound in IEEE 754; the painted floats enter as exact, and the trigger's "divergence before the projection" is set beside a painted divergence of 2.8e-15 with no bound |
| D17 | grid_field.py:41-48, 65-70; diffusion.py:40 | the inputs' ranges carried into the run | defect | the dye grid runs at the nominal D, dx and dt and drops their ranges (fluorescein's D of Culbertson et al. 2002 has a measured uncertainty); `gaussian`'s `mass` is a plain float (R6) |
| G1 | diffusion.py:136-138 | the total's drift bounded | gap | the drift is dx·Σ\|δ_i\| per step at most, a bound in reach from section 4.1's per-step roundings |
| G2 | projection.py:58-80, 114-147, 160-162; cavity.py:81-130, 182-188 | one field type with named operators | gap | the divergence, gradient and Laplacian twice (collocated periodic and staggered walled), and two Poisson solvers; Tier 5 and Tier 11c hold their own (`operators_inventory.md`, item 8). Waits on `mathematics_advanced.md` 2.5, which must carry the staggering of a MAC grid |
| G3 | (absent) | Poiseuille's flow against a dataset record | gap | no Poiseuille flow exists on `main` or on `wip/tier13a`. On the MAC grid with no-slip ghosts the second difference is exact for a parabola, so plane Poiseuille flow is a proven check; Hagen (1839) and Poiseuille (1846) give the historical data |
| G4 | cavity.py:23 | ω's derivation | gap | Young's optimum for the five-point Laplacian, 2/(1 + sin πh), is 1.82 at n = 32 and 1.67 at n = 16; the line names neither the optimum nor the convergence range (H13) |
| G5 | diffusion.py; cavity.py:55-78 | each law a named function | gap | Fick's flux J = −D dc/dx and the Navier–Stokes momentum rate are inline in the steps; neither is a named function |

### The tool's 41 findings

`docs/RIGOR_AUDIT.md` lists 41 findings for `engine/tier13a_continuum`. Ruled: 29 defects, 5 gaps, 7 false positives.

R1, bare floats (14): 13 defects, 1 false positive.

- cavity.py:42, the ghost, defect (D1); cavity.py:94, the residual, defect (D11); cavity.py:212, the minimum, defect
  (D12); cavity.py:245, Richardson, defect (D14).
- cavity.py:149, `stable_time_step`: false positive as a float. A step is a setting, and the factor 0.9 leaves 10 %
  against four roundings of at most 5u; the bound's own hypothesis is D8.
- diffusion.py:46, `math.exp` and `math.sqrt`, two defects (D1: the closed form is the reference of every comparison
  and has no enclosure); diffusion.py:60, defect (D2); diffusion.py:154, defect (D5, the observed order unlabelled).
- projection.py:53 and 54, four rows, defects (D16); projection.py:123, defect (D11).

R2, tolerances (5): 4 defects, 1 false positive. advection.py:35 (D2), cavity.py:20 (D11), cavity.py:21 (D10) and
projection.py:27 (D11) are defects. diffusion.py:73's 1/2 is the von Neumann bound, derived in A13a.0.3 and named on
its line ("dt <= dx^2 / (2 D)"): a false positive; the decision on the float r is D2.

R3, figures (2): 2 false positives. `SOR_OMEGA = 1.8` is a method's parameter (G4) and `MAX_TIME = 60.0` a run's
limit (D10); neither is a measured figure.

R4, assumptions without an enforcing citation (10): 8 defects, 2 false positives. A13a.0.1, A13a.0.2, A13a.0.3 and
A13a.1.1: the engine's raises lack the id (D3; the simulation names A13a.0.3 and A13a.1.1 at grid_field.py:122-125 and
90-93, split over lines the tool reads one at a time). A13a.0.4, A13a.0.5, A13a.1.2 and A13a.1.3: the registry gives no
reason why no check is possible (D4). A13a.2.1 (projection.py:41, 147) and A13a.2.2 (cavity.py:130) are named in their
raises' messages: false positives; their other raises lack the id (D3).

R5, duplicated operators (7): 1 defect, 5 gaps, 1 false positive. cavity.py:228, Richardson, defect (D14).
cavity.py:81, 182 and projection.py:58, 69, 160, the divergence and the gradient, gaps (G2). cavity.py:116, `_poisson`
read as a matrix product: a false positive; it is an SOR solve, whose duplicate is `solve_poisson` (G2).

R6, plain numbers for quantities (3): 3 defects. cavity.py:146 and 152, `length` (D9); diffusion.py:40, `mass` (D17).

Outside the 41, the preset `simulation/presets/tier13a_diffusion.py` holds three R3 rows: line 23, D = 4.25e-10 m²/s
of Culbertson et al. (2002), is a measured figure for a dataset record with its uncertainty (a defect, with D17);
`RELEASE` (line 24) and `STREAM_CENTRE` (line 56) are settings, false positives.
