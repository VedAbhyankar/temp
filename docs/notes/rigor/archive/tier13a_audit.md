# Tier 13a's continuum: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 13a). It audits `physics/continuum/` on `main` at 6fef1932: `diffusion.py` (FTCS and Crank–Nicolson),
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
error (`docs/guides/data.md`, "A model's own error"), the grid as a field above all (item 86,
`docs/project/plans/discrete_to_continuous.md`, rows "A grid of field values as a field" and "A gas as a continuous fluid");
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

`docs/notes/RIGOR_AUDIT.md` lists 41 findings for `physics/continuum`. Ruled: 29 defects, 5 gaps, 7 false positives.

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

## 3. Dimensions, vector notation and named laws

Dimensions. The engine's diffusion and advection work on plain floats in SI by the caller's convention, the cavity in
its own units (lengths in L, speeds in U, times in L/U), and the projection carries one dimension for a whole
`VelocityField`, read out by `at` as Quantities. The simulation's dye grid checks every input's dimension at entry
(`require` with kg/m³, m, s, m²/s and m/s) and holds there. The defects are D9 (a tolerance in the wrong unit, the
pressure's dimension misnamed, the cavity's lengths as floats) and D17 (`gaussian`'s mass a plain float).

Vector notation. The theory's velocity is a vector field; the code holds two component grids, as Tier 11c's Yee grid
does, and `at` reads a place as a `Vector2` of Quantities. On the MAC grid u and v live at different places, so a
vector at one place is an interpolation (the branch's `velocities()` averages two faces), a model error of order h²
that no label carries. The operators are component stencils; a named divergence, gradient and Laplacian on one field
type that carries the staggering waits on `mathematics_advanced.md` 2.5 (G2).

Named laws. Chorin's projection (Math. Comp. 22, 745-762, 1968) and Harlow and Welch's MAC grid (Phys. Fluids 8,
2182-2189, 1965) are cited in the docstrings; incompressibility is the named `divergence` and `max_divergence`. Fick's
flux and the Navier–Stokes momentum rate are inline (G5).

## 4. The proofs the sprints rest on

γ_k = ku/(1 − ku), u = 2⁻⁵³ (Higham, Accuracy and Stability of Numerical Algorithms, 2nd ed., 2002, lemma 3.1).

### 4.1 FTCS's rounding radius (D1, S6)

The step computes fl(c_i + fl(r·fl(fl(c_(i+1) − 2c_i) + c_(i−1)))), where 2c_i is exact. Each term passes through at
most four roundings, so the computed value differs from the exact step of the computed input by at most
γ₄(|c_i| + r(|c_(i+1)| + 2|c_i| + |c_(i−1)|)) ≤ γ₄(1 + 4r)‖ĉ‖∞. For r ≤ 1/2 the exact step S has non-negative
coefficients r, 1 − 2r, r (at an end, 1 − r and r) summing to 1, so ‖Sx‖∞ ≤ ‖x‖∞. The error obeys e_(n+1) = Se_n +
δ_n, hence

  ‖e_N‖∞ ≤ γ₄(1 + 4r) Σ_(n<N) ‖ĉ_n‖∞ ≤ N γ₄(1 + 4r) max_n ‖ĉ_n‖∞,

an a posteriori radius read from the computed values. The run: 900 checks, 0 failures, worst 0.116 of the bound. The
scheme runs at the float r, which differs from D·dt/dx² by at most γ₃ of itself: that difference is a change of D by
the same share and joins D's own range (S9).

### 4.2 Upwind's rounding radius (D1, S7)

For u ≥ 0 the step computes c_i − ρ̂·(F_i − F_(i−1)), F_i = fl(u c_i), ρ̂ = fl(dt/dx). With ρ̂ taken as given, the
exact step is (1 − Ĉ)c_i + Ĉc_(i−1), Ĉ = ρ̂|u|, and the four roundings (the two fluxes count once, each term passing
through one) give at most γ₄(1 + 2Ĉ)‖ĉ‖∞ per step. ‖S‖∞ = |1 − Ĉ| + Ĉ, which is 1 for Ĉ ≤ 1 and 2Ĉ − 1 above it; with
S2's tolerance and ρ̂'s own rounding Ĉ ≤ (1 + 5.0001u)(1 + u) ≤ 1 + 6.001u, so ‖S‖∞ ≤ 1 + 13u and

  ‖e_N‖∞ ≤ (1 + 13u)^N · N γ₄(1 + 2Ĉ) max_n ‖ĉ_n‖∞.

The run's worst, 1.35 N u M, lies inside 12 N u M.

### 4.3 Crank–Nicolson's radius by Varah's bound (D1, S8)

The explicit half takes four roundings: at most γ₄(1 + 2r)‖ĉ‖∞. For the solve, form the residual ρ = d̂ − A x̂ of
Thomas's result against the matrix of the float r (diagonal 1 + r, 1 + r/2 at the ends, off-diagonals −r/2), each
entry formed in floats with its rounding counted, so |ρ̂ − ρ| ≤ γ₄(|A||x̂| + |d̂|). A is strictly diagonally dominant
with min_i(|a_ii| − Σ_(j≠i)|a_ij|) = 1 in every row, so ‖A⁻¹‖∞ ≤ 1 (Varah, Linear Algebra Appl. 11, 3-5, 1975) and

  ‖x̂ − A⁻¹d̂‖∞ ≤ ‖ρ̂‖∞ + γ₄‖|A||x̂| + |d̂|‖∞.

Propagation: for r ≤ 1 the step is non-expansive in the largest magnitude (H3), and the per-step bounds add; for r > 1
it is non-expansive in the 2-norm, so the sum of the per-step bounds is multiplied by √n. The residual costs one pass
of n places a step.

### 4.4 The truncation and Lax and Richtmyer's theorem (D5, S11, S12)

The modified equations, from Taylor's theorem with c_tt = D²c_xxxx:

- FTCS: c_t = D c_xx + (D dx²/12)(1 − 6r) c_xxxx + O(dx⁴);
- Crank–Nicolson: c_t = D c_xx + (D dx²/12) c_xxxx + O(dt²) + O(dx⁴);
- upwind: c_t + u c_x = (u dx/2)(1 − C) c_xx + O(dx²) (Warming and Hyett, 1974).

Each scheme is consistent at that order and stable in the norm of H2, H3 or H6; the problems are linear and well
posed, so by Lax and Richtmyer's equivalence theorem (Comm. Pure Appl. Math. 9, 267-293, 1956) each converges at its
order. A proven bound for FTCS at r ≤ 1/2: the local truncation τ obeys |δ²c/dx² − c_xx| ≤ (dx²/12) max|c_xxxx| over
the stencil and |(c^(n+1) − c^n)/dt − c_t| ≤ (dt/2) D² max|c_xxxx| (Taylor with the mean-value remainder), and the
step is non-expansive, so

  ‖c_grid(T) − c(T)‖∞ ≤ T (D dx²/12 + D² dt/2) max_(x, t ≤ T) |c_xxxx|.

For the Gaussian release |c_xxxx| is largest at the peak, 3c(0, t)/σ⁴ with σ² = 2Dt (|He₄(x)|e^(−x²/2) is largest at
x = 0, where it is 3). Crank–Nicolson has the same form in the 2-norm with the √n of 4.3, or in the largest magnitude
for r ≤ 1, with D dx²/12 + D³dt²/12 max|c_xxxxxx|/max|c_xxxx| in the bracket. The leading-term estimate (the table of
section 1) is 2.4 to 2.6 times the observed error; the proven bound is wider, about 5 times the estimate at r = 1/4.
For data with no closed form the bound needs max|c_xxxx|, which the grid's fourth difference gives as a labelled
estimate.

### 4.5 The bounded grid's images (D6, S10)

The mirrored ghost puts a no-flux wall half a place beyond each end, at x = ±W, W = n dx/2. A release at 0 on that
interval is the image sum Σ_k G(x − 2kW, t), all images of one sign. The first omitted terms against the unbounded
closed form are k = ±1; relative to the peak, e^(−(2W − |x|)²/4Dt), largest at a wall: e^(−W²/2σ²). The series
decreases at every term, so `docs/guides/data.md` gives no refusal: the image term is the model error, and the image sum
itself can serve as the closed form on the bounded grid.

### 4.6 The Courant tolerance (D2, S2)

dt = fl(dx/|u|) has exact C = 1 + δ₀, |δ₀| ≤ u, and the computed C = fl(fl(|u|·dt)/dx) is at most (1 + u)³ ≤ 1 + γ₃
(measured worst 2.00u). Accepting a computed C ≤ 1 + γ₃ admits an exact C of at most (1 + γ₃)/(1 − u)² ≤ 1 + 5.0001u,
whose growth per step 4.2 carries. `CFL_TOLERANCE = γ₃` is then derived; the present 1e-12 admits C up to 1 + 1e-12,
a growth 1 + 2e-12 per step that nothing counts.

### 4.7 The cavity's step on every face (D8, S16)

Frozen at the step's start, the predictor for u at a face is a combination of the face and its neighbours with
coefficients 1 − dt((|u| + |v̄|)/h + 4ν/h²), dt|u|/h, dt|v̄|/h and dtν/h² (four times), v̄ the averaged v. All are
non-negative when s = max_faces dt((|u| + |v̄|)/h + 4ν/h²) ≤ 1, and likewise for v; the linearised step is then
non-expansive in the largest magnitude. `stable_time_step` meets s ≤ 0.9 only while |u| + |v̄| ≤ 2U; the check of s on
every step replaces that hypothesis. The frozen-coefficient condition is the linearised step's: for the non-linear
step it is a labelled estimate.

### 4.8 The steady criterion (D10, S18)

If the slowest mode decays as e^(−λt), the state differs from its steady limit by about u_t/λ, so stopping at a rate ε
leaves ε/λ: a labelled estimate. λ comes from the run, from the ratio of the rates over a window, rate(t + τ)/rate(t) =
e^(−λτ). At n = 16 the minimum moved 2.85e-4 between the stops at 1e-3 and 1e-5. Carried as a model error, ε/λ makes
the choice of ε decide no verdict.

### 4.9 The odd periodic grid (D15, S14)

For odd n, i ↦ i + 2 mod n is one cycle, so the stride-two stencil couples every place and the null space is the
constants. The eigenvalues of −L are (sin²(2πk₁/n) + sin²(2πk₂/n))/h², and sin(2πk/n) = 0 only at k = 0; the smallest
non-zero |sin(2πk/n)| is at 2k = n ± 1, where it is sin(π/n). So λ₁ = sin²(π/n)/h² for odd n and sin²(2π/n)/h² for
even n.

## 5. The simulation's checks

| id | where | how it is enforced | verdict |
|---|---|---|---|
| A13a.0.1 | grid_field.py:77-80, 109-110 | two places or more; a spacing above zero | the raises lack the id (D3); the six spreads unchecked (D6) |
| A13a.0.2 | grid_field.py:113-114, 47 | D above zero; r from the nominal values | the raise lacks the id (D3); the ranges dropped (D17) |
| A13a.0.3 | grid_field.py:120-125 | r from the worst ends at most 1/2, named | holds; the float decision is D2 |
| A13a.0.4 | grid_field.py:118-119 | the scheme's name | the raise lacks the id; a setting checked (INPUT) |
| A13a.1.1 | grid_field.py:84-94, 126, 133 | C from the worst ends at most 1, named | holds; `CFL_TOLERANCE` is D2 |
| A13a.1.2, A13a.1.3 | grid_field.py:65-70 | each tick an upwind step, then a diffusion step | the ends' mismatch (D7) |
| A12.66 | grid_field.py:59-63 | the grid steps to the scene's clock | the `+ 1e-9` (D2) |
| A13a.1.1 | brownian.py:48, 107, 122, 168-169 | the drift's dimension by `require` | holds as a dimension check; "carried exactly" (D4) |

## 6. The open branch `wip/tier13a`, for its sweep

Three commits beyond `main` (dd4a9fc3, e7e703dd, d744f030), 14 files, 774 lines added and 22 removed. Listed for
planning; not audited line by line.

| file | lines | what it adds | what its sweep will meet |
|---|---|---|---|
| physics/continuum/cavity.py | +59 −22 | `run_to_steady` split into `start`, `step` and `rate` | `rate` is in m/s² (D9's unit; the constant's comment still says 1/s); the `n < 4` raise moves to `start` without the id (D3); every finding of section 2 on the cavity carries over |
| simulation/flow_grid.py | +213 | `FlowField`, `FlowMixin.add_flow` for the vortex and the cavity | cites "A13a.2", an id the registry does not hold; `_check_positive` and the `n` type check raise without an id; the cavity's bound is worked from the nominal lid while dt is checked by its upper end; Re a plain float; the `+ 1e-9`; one rounding of radius per velocity (D1); a centre's velocity as the mean of two faces, an O(h²) interpolation unlabelled; the box 2π a float with the sine's argument "taken as a number"; `CFL_TOLERANCE` reused (D2) |
| simulation/presets/tier13a_flow.py | +54 | the vortex and the cavity presets | run figures written in code ("met at 7.63 s", "602 steps of 0.01267 s", "off by about 0.02"), to be read from the runs; Ghia's figure beside the run (D12) |
| simulation/presets/explainers/LID_DRIVEN_CAVITY.md, TAYLOR_GREEN_PROJECTED.md | +87 | the two explainers | Ghia's UNVERIFIED figure; to wait on S20's record |
| simulation/system_readings.py | +26 | `flow` rows for the view | reads `.value` alone, the radii dropped |
| `simulation/scene.py`, `simulation/presets/__init__.py` | +4 −1 | registration | none expected |
| viz/flow_view.py, viz/systems_view.py | +78 −2 | the arrows view | to confirm it computes nothing |
| tests/test_tier13a_flow_presets.py, test_tier13a_flow_scene.py, test_viz_flow.py | +259 | the branch's tests | to be extended with each branch sprint |
| docs/notes/tier_notes/tier13a.md | +15 | the flows in the notes | the word style and the figures' sources |

The branch's sweep, after `main`'s Sprints 1 to 5 and rebased on them: B1, "A13a.2" replaced by A13a.2.1 or A13a.2.2
on each line and an id on every raise; B2, the cavity's bound from `lid.upper` and Re a checked number; B3, the
face-to-centre mean labelled as a model error, the velocities carrying the radius of S6 to S8 once those land; B4, the
presets' figures read from runs, Ghia from S20's record. Its merge stays frozen until Tier 13a passes the gate
(`rigor_sweep.md`, section 5).

### 6.1 The branch merged by the gate of item 110 (2026-10-16)

The owner's item 110 ended the freeze: `wip/tier13a` (d744f030) merged into `main` by the branch gate of
`owner_notes_2026-10-11.md`, item 110. Done at the merge: Ghia's two figures moved into the dataset record
`GHIA_1982` (`simulation/datasets/cavity_ghia.py`), with source, least counts (1e-5 in u, 1e-4 in y) and the label
UNVERIFIED, and both cavity tests read them from it (the record half of Sprint 20; the reading of the page stays
open); the flow's readings carry the label `ESTIMATE` (`simulation/flow_grid.py`), shown in the arrows view's footer,
and the two explainers say their run figures are estimates computed in floats (B3's label; the radius stays open).

Open, as sprints on `main` for the window's rounds: B1 ("A13a.2" on the kind check of `add_flow` is no registered
id; `_check_positive` and the `n` type check raise without an id); B2 (the cavity's bound from `lid.upper`, Re a
checked number); B3's radius (the velocities with the radius of S6 to S8, the face-to-centre mean as a model error);
B4 (the presets' figures "7.63 s", "602 steps of 0.01267 s", "about 0.02" read from runs); Sprint 20's reading of
Table I from the page, with the other 16 places; and every finding of section 2 on the cavity and the projection.

## 7. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes, with a test that would have caught the defect. Line numbers are those of
6fef1932. Each refusal is written as a raise whose message names the id, with a comment `# enforce: KIND` naming its
kind by `creative_mode.md` section 2, so that S25 converts it to `enforce(id, holds, message, Error, lift=KIND)` line
for line once `enforcement.py` lands. None touches `quantity.py` or another tier's registry, so the sprints run beside
other tiers'.

### Sprint 1: the explicit bound on the floats' exact values (D2, A13a.0.3)

In `diffusion.py`, `diffusion_number` returns the float r rounded up: r = D·dt/(dx·dx) in floats, then, while
`Fraction(r) < Fraction(D) * Fraction(dt) / Fraction(dx) ** 2`, `r = math.nextafter(r, math.inf)`. A float r ≤ 1/2
then implies the exact r ≤ 1/2, since 1/2 is a float. `largest_stable_time_step` returns dt = dx·dx/(2D), stepped down
by `math.nextafter(dt, 0.0)` while `Fraction(D) * Fraction(dt) > Fraction(dx) ** 2 / 2`. The comment on line 73 names
the derivation ("r rounded up: the float bound implies the exact one"). Test, in `tests/test_tier13a_diffusion.py`: D =
6.321805352961522, dx = 0.06008145054721239: `explicit_step` takes the step at `largest_stable_time_step`'s dt, and
refuses one float above it naming A13a.0.3.

### Sprint 2: the Courant tolerance derived (D2, A13a.1.1)

`CFL_TOLERANCE = 3 * UNIT_ROUNDOFF / (1 - 3 * UNIT_ROUNDOFF)` (UNIT_ROUNDOFF = 2⁻⁵³ from Tier 0), its line naming
section 4.6: "γ₃: dt = fl(dx/|u|) and C's two roundings; an exact C up to 1 + 5.0001u is admitted, its growth carried
in the radius". Test: 10⁴ random pairs (u, dx) with dt = dx/|u| are accepted; dt·(1 + 1e-14) is refused naming
A13a.1.1.

### Sprint 3: the refusals with their ids (D3)

Every raise of D3's list names its id in the message, with its kind: diffusion.py:35 (A13a.0.1; count INPUT, dx HELD,
two raises), 44 (A13a.0.2, HELD: a square root of a non-positive), 52 (A13a.0.2; dx HELD, D and dt INPUT), 59
(A13a.0.3, HELD), 74 (A13a.0.3, PRECONDITION: in creative mode the unstable scheme runs and its radius is withdrawn,
item 88 (3)), 86 (A13a.0.4, INPUT), 100 (A13a.0.1, HELD), 128 (A13a.0.2 in place of A13a.0.5, INPUT), 145 (A13a.0.5,
HELD), 153 (A13a.0.5, HELD); advection.py:41 (A13a.1.1; dx HELD, dt INPUT), 50 (A13a.0.1, INPUT), 53 (A13a.1.1,
PRECONDITION); projection.py:87 (A13a.1.1, PRECONDITION), 137 (A13a.2.1, HELD); cavity.py:156 (A13a.2.2, INPUT), 195,
221, 235, 240 (A13a.2.2, HELD); grid_field.py:80 (A13a.0.1, INPUT), 110 (A13a.0.1, HELD), 114 (A13a.0.2, INPUT), 119
(A13a.0.4, INPUT). Test: one call per id with a bad input, each `pytest.raises(ValueError, match="A13a...")`.

### Sprint 4: the registry (D4)

A13a.0.4 and A13a.0.5: "a theorem: no check is possible beyond r above zero; the tests named verify it". A13a.1.2 and
A13a.1.3: "a construction of the step: no check is possible". A13a.0.5's measured figures move to a test that computes
them. A13a.1.1's "carried exactly" becomes "carried by one float addition per interval, rounded". A13a.2.2's
UNVERIFIED figure waits on S20. Test: `tests/test_tier13a_assumptions.py` checks that every 13a entry names an
enforcing line or a reason.

### Sprint 5: the units of the pressure and of the steady rate (D9)

`STEADY_TOLERANCE`'s comment: "U²/L (m/s² for L = 1 m and U = 1 m/s): a rate of change of velocity"; the
docstrings at cavity.py:11-12 and assumptions.py:159 say the right side is div u* and φ = dt·p; projection.py:6 says p
is dt times the pressure over density, in m²/s. The cavity's registry entry declares its units (L, U, L/U) and
`stable_time_step` and `run_to_steady` lose `length` (the cavity is the unit square in those units) or take Quantities.
Test: `run_to_steady` with a `length` keyword raises `TypeError`, and the registry text of A13a.2.2 holds "U^2 / L".

### Sprint 6: FTCS's rounding radius (D1, section 4.1)

`diffusion.explicit_radius(steps, r, largest)` returns steps·γ₄(1 + 4r)·largest, rounded up, with section 4.1's
proof in its docstring; `run` returns the grid and the radius when asked (`with_radius=True`), the largest value
tracked step by step. Test: the scratch check of section 1 (40 places, 60 steps, r = 0.5, against `Fraction`): every
error within the radius.

### Sprint 7: upwind's rounding radius (D1, section 4.2)

`advection.upwind_radius(steps, courant, largest)` returns (1 + 13u)^steps · steps·γ₄(1 + 2C)·largest, rounded up;
`run` carries it as in S6. Test: against `Fraction`, C = 1 and C = 0.7, 60 steps: every error within the radius.

### Sprint 8: Crank–Nicolson's radius (D1, section 4.3)

`crank_nicolson_step` returns, when asked, the step's bound: the explicit half's γ₄(1 + 2r)‖c‖∞ plus the solve's
‖ρ̂‖∞ + γ₄‖|A||x̂| + |d̂|‖∞ (Varah's ‖A⁻¹‖∞ ≤ 1); `run` adds them, times √n for r > 1. Test: against `Fraction` at r
= 0.5, 2.66 and 10, 30 steps: every error within the sum.

### Sprint 9: the dye grid's readings carry their radius and the inputs' ranges (D1, D17)

`GridField` carries the radius of S6 to S8; `field_profile` returns each c as a Quantity of that radius, the places
with their one rounding, the total with the fsum's rounding and the radius times n·dx. The run at nominal D, dx and dt
carries D's range as a labelled estimate: |∂c/∂D|·ΔD from the closed form's derivative where the profile is a release,
else from runs at D's ends. Test: the DYE_SPREADS preset's reading at 1000 s holds the closed form within radius plus
model error, and its radius is above zero.

### Sprint 10: the bounded grid's image term (D6, section 4.5)

`diffusion.image_term(half_width, diffusivity, t)` returns e^(−W²/(2σ²)) as a labelled model error (the first omitted
image, relative to the peak); A13a.0.1's "six spreads" is replaced by it; the dye grid's reading carries it. Test: at W
= 6σ it is 1.523e-8 to four figures; the grid against the closed form agrees within the image term plus S11's bound.

### Sprint 11: the grid as a field, its criterion and its bound (D5, item 86, section 4.4)

Register A13a.0.6, "A grid of concentrations as a field": the criterion σ/dx (places per spread) and r, Lax and
Richtmyer's theorem, the bound of section 4.4. `diffusion.truncation_bound(scheme, D, dx, dt, T, fourth)` returns it,
`fourth` the bound of |c_xxxx| (3c(0, t)/σ⁴ for a release). The refusal follows `docs/guides/data.md`: where the bound's
series stops decreasing, σ/dx below about 1, `enforce("A13a.0.6", ..., lift=PRECONDITION)`. Test: the four runs of
section 1: the observed error within the bound, and the bound falls by 4 when dx halves at fixed r.

### Sprint 12: upwind's numerical diffusion carried (D5, A13a.1.1)

The dye grid's reading carries D_num = |u|dx(1 − C)/2 and the variance's model error 2D_num·t, labelled (Warming and
Hyett). Test: the stream preset at C = 1 reports zero; at C = 0.5 the variance's growth lies within 2(D + D_num)t and
the label.

### Sprint 13: the split step on one ring (D7, A13a.1.3)

`diffusion.crank_nicolson_periodic_step(c, r)`: the cyclic tridiagonal solve by Sherman and Morrison's formula on
Thomas's algorithm; `split_step` and the dye grid's tick with a current use it, so both operators are circulant and
commute, and A13a.1.3's claim holds on the grid. Test: on a ring of 64 places, advection then diffusion and diffusion
then advection agree within the two radii.

### Sprint 14: the odd periodic grid (D15, section 4.9)

`projection.smallest_eigenvalue(n, h)` returns sin²(2π/n)/h² for even n and sin²(π/n)/h² for odd n; `solve_poisson`'s
docstring states both cases, the null space and the rate. Test: for n = 5 and 6, the formula against the least non-zero
eigenvalue listed from (sin²θ₁ + sin²θ₂)/h² over every k.

### Sprint 15: the painted vortex on ranges (D16)

`taylor_green` paints each value with Tier 0's sine and cosine on ranges and keeps the float with its radius; the
painted divergence's bound is the radius over h. Test: at n = 32 the painted divergence lies within that bound, and the
advected one (0.097) far above it.

### Sprint 16: the cavity's step checked on every face (D8, section 4.7)

`_predict` computes s and refuses s > 1 naming A13a.2.2 (PRECONDITION). Test: a state with u = 2 on the interior
faces and the step of `stable_time_step(16, 1.0, 0.01)` is refused at the first step; the n = 16 run from rest is
not.

### Sprint 17: the Poisson residual decided with its rounding and carried (D11)

`_worst_residual` and `_poisson_residual` return the residual and its rounding bound (γ₆ times the stencil's absolute
sum over h², plus |b|'s rounding); the stop is decided on their sum; `project` and the cavity's step carry the
divergence left as a Quantity in 1/s. The tolerances name their basis on their lines: "a setting of the run; the
divergence left is carried as the incompressibility's model error". Test: after the projection at n = 32 the carried
divergence holds the measured 9.75e-13.

### Sprint 18: the steady criterion's model error, and no reading from a state not steady (D10, section 4.8)

`run_to_steady` estimates λ from the rates of the last window and stores ε/λ on the state as a labelled model error;
`centreline_minimum` and `centreline_value` refuse a state with `steady` False, naming A13a.2.2 (PRECONDITION). Test:
`run_to_steady(16, 100.0, max_time=1.0)` gives a state the minimum refuses; at n = 16 the stored ε/λ is within a
factor 2 of the measured shift 2.85e-4.

### Sprint 19: the cavity's grid as a field (D5, D12, item 86)

Register A13a.2.3, "The cavity's grid as a field": the cell Reynolds number Uh/ν and the places across the wall layer
(about L/√Re thick); the model error of upwind's viscosity, ν_num/ν ≤ Uh/(2ν), carried on the state, labelled first
order. Test: n = 16 at Re = 100 reports 6.25 and 3.125.

### Sprint 20: Ghia as a dataset record, compared at the table's places (D12)

A reading sprint first: Ghia, Ghia and Shin, J. Comput. Phys. 48, 387-411 (1982), Table I, read from the page. Then
`simulation/datasets/cavity_ghia.py` holds the Re = 100 column (y and u at each of the 17 places), its source, its
least count (1e-5 in u, 1e-4 in y, as printed) and its convention ("the source prints no uncertainty" if the page shows
none); the test reads `centreline_value` at the table's places (0.2813, 0.4531, 0.5000, 0.6172 at least), each
extrapolated over the three grids, and judges each with the model errors of S18 and S19 combined in quadrature, 3σ to
agree. The least entry is no longer read as the profile's minimum.

### Sprint 21: a fluid as a continuum (D13, item 86)

Register A13a.2.4, "A fluid as a continuum": Kn = λ/L from the fluid's mean free path when the scene names a gas
(Tier 12's mean free path), the wall slip of order Kn as a labelled model error, and the refusal where the
Navier–Stokes description breaks down (Kn of order 0.1, a labelled order from Karniadakis, Beskok and Aluru,
Microflows and Nanoflows, 2005, chapter 1, to be read). For the dye, the molecules per place and the fluctuation 1/√N
as the concentration's model error. Test: air at 1 atm in a 1 µm cavity is refused naming A13a.2.4; in a 1 m cavity it
runs.

### Sprint 22: one Richardson (D14)

After the calculus operators' sprint (`operators_inventory.md`), `richardson` moves beside Tier 5's as the three-grid
form with an unknown order, its result a labelled estimate. Test: the pure power law of section 1.

### Sprint 23: Fick's flux and the momentum rate named (G5)

`diffusion.fick_flux(c, D, dx)` and `cavity.momentum_rate(...)` named and used by the steps. Test: the steps give the
same values as before, bit for bit.

### Sprint 24: Poiseuille's flow (G3)

A reading sprint first: Poiseuille's 1846 memoir (Mémoires présentés par divers savants à l'Académie royale des
sciences 9, 433-544) for his capillary data with their least counts, into a dataset record; then a channel on the MAC
grid driven by a pressure gradient, whose steady profile is the parabola to rounding (the second difference is exact on
a quadratic). Test: the steady profile within the radius of the parabola; the record's flow rates against Q = πR⁴ΔP/8ηL
with the record's σ.

### Sprint 25: through `enforce` (after `creative_mode.md` C1 and C2)

Each raise written by S1 to S21 becomes one `enforce` call of its kind, `holds` from `decide` where a range decides.
Test: in creative mode, an explicit step at r = 0.6 runs with its radius marked unbounded and the lift recorded.

## 8. For the owner

The core of Tier 13a is sound in exact arithmetic: the stability bounds of the three schemes, the conservation of the
dye, Crank–Nicolson's pivots, the projection's divergence equal to its residual on both grids, and the no-slip ghosts.
In floats the schemes stay close to exact arithmetic (900 FTCS checks against a proven radius, 0 failures). The
defects are the absence of any radius or model error on the grids' values and readings (D1, D5), stability decided on
floats (a returned step refused by its own scheme, D2), refusals without ids (D3), and the cavity's comparison: a
figure from memory, compared as a different quantity, on grids where upwind's viscosity exceeds the physical one
(D12).

Seven questions.

1. Ghia (D12). The figure −0.21090 is from memory and is the table's value at a table place. Recommended: read Table
   I from the paper (S20), compare at the table's places, and add one modern fine-grid or spectral solution for the
   minimum itself (to be read). The cavity's verdict is withheld until then.
2. Ghia's own uncertainty. Their table prints none, and their 129 by 129 grid has its own error. Recommended: record
   "the source prints none" once read, and carry Ghia's grid error as a model error estimated from the modern solution's
   difference, sourced.
3. The cavity's resolution (D12, S19). The cell Reynolds number is above 2 on every grid used, so the extrapolation
   corrects 17 % with an estimate of 1.4 %. Options: (a) grids of 32, 48 and 64 (about eight times the run time, which
   item 69 allows); (b) a second-order advection, a logged re-opening of 13a.2.2. Recommended: (a) now, (b) when a later
   tier needs higher Re.
4. The Poisson tolerances (D11). Recommended: keep them as settings and carry the divergence left as a model error
   with its rounding (S17), so the setting decides no verdict; a setting is chosen once per preset.
5. The split step (D7). Recommended: the periodic Crank–Nicolson (S13), which makes the commutator zero on the grid,
   over a label on the ends' mismatch.
6. Poiseuille (G3). Recommended: yes, after S20, with Poiseuille's 1846 data read from his memoir; plane Poiseuille
   flow is a proven check of the MAC grid's viscous term.
7. A fluid named (D13). The cavity has a Reynolds number and no fluid. Recommended: the cavity's preset names its fluid
   from a dataset record (water or air, ν and λ with their sources), Re derived from it, and the Knudsen number checked
   (S21).
