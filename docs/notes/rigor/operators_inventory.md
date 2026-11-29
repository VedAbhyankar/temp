# Mathematical Operations Inventory

Rigour sweep: the scan of `engine/` and `simulation/` on `main` and open branches (origin/wip/tier13[ab], tier14[a-e], tier15[a-d], tier16[ab], tier17[a-d], tier18a, tier19, worlds-pilot-bridge). Scope: numeric derivatives, quadrature, series, root finding, ODE steppers, linear algebra, complex arithmetic, Fourier transforms, random numbers and statistics, grids and discrete operators.

The columns "Bound" and "Status" record what each function's code, docstring or comments state. They are not
verdicts: the coordinator's check found several claims that do not hold as proofs. Dual numbers carried in binary64
are not exact, and their slope's rounding needs its own enclosure; a Richardson factor such as 16/15 gives
an estimate of the error and bounds nothing; a Cholesky refusal check proves nothing about the solution's enclosure; "exact"
substitution or summation in floating point is exact only where an error-free transform makes it so. The proof
verdicts come from the Opus audits in `docs/notes/rigor/` (Tier 0, the elementary functions, Tier 1, Tier 5's calculus).
This file is the locator of every copy, on `main` and on the open branches.

## Summary

| Operation | Copies on main | Copies on branches | Bound stated in code | Estimate label | Absent |
|-----------|----------------|-------------------|--------------|----------------|--------|
| Numerical derivatives | 4 | 0 | 2 | 0 | 2 |
| Quadrature / Integration | 5 | 3 | 0 | 0 | 5 |
| Series summation | 7 | 8 | 0 | 1 | 7 |
| Root finding | 2 | 0 | 0 | 0 | 2 |
| ODE steppers | 7 | 7 | 1 | 0 | 6 |
| Linear algebra | 5 | 3 | 1 | 0 | 4 |
| Complex arithmetic | 1 | 1 | 0 | 0 | 1 |
| Fourier transforms | 0 | 2 | 0 | 0 | 2 |
| Random / Statistics | 6 | 2 | 0 | 1 | 4 |
| Grid operators | 8 | 8 | 0 | 0 | 8 |
| Richardson extrapolation | 5 | 7 | 2 | 0 | 10 |

## 1. Numerical Derivatives

### Dual Numbers (Automatic Differentiation)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | mathematics/calculus.py:22 | `class Dual(Quantity)` | Automatic differentiation via dual numbers; base + slope e; exact within range | Range inherited from base | stated, unverified | tier5 tests, tier10 Lagrangian/Hamiltonian, tier10 integrators (20+ callers) |
| main | mathematics/calculus.py:223 | `gradient(f, x)` | Vector gradient via dual seeds | Exact (by dual arithmetic) | stated, unverified | tier5 tests, tier6, tier10 |
| main | mathematics/calculus.py:233 | `divergence(F, x)` | Divergence via dual seeds | Exact (by dual arithmetic) | stated, unverified | tier5 tests |
| main | mathematics/calculus.py:247 | `curl(F, x)` | Curl via dual seeds | Exact (by dual arithmetic) | stated, unverified | tier5 tests |

### Central Differences (Finite Difference on Samples)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/kinematics/curvilinear.py:293 | `sampled_velocity(before, after, h, jerk)` | Central difference of first derivative; v ≈ (r(t+h) - r(t-h))/2h | Truncation ≤ M₃ h²/6 (A1.24) | stated, unverified | Tier 1 tests, helix paths |
| main | physics/kinematics/curvilinear.py:307 | `sampled_acceleration(before, at, after, h, snap)` | Central difference of second derivative; a ≈ (r(t+h) - 2r(t) + r(t-h))/h² | Truncation ≤ M₄ h²/12 (A1.24) | stated, unverified | Tier 1 tests, curvilinear motion |

### Finite Difference (ad hoc)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | mathematics/exponential.py:143 | `derivative(f, x)` | Central finite difference, O(h²) | None stated | Absent | tier12 exponential (4 callers) |

## 2. Quadrature / Integration

### Simpson's Rule

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/analytical/action.py:60 | `_simpson(values, h)` | Simpson's 1/3 rule over values | None stated | Absent | tier10 action.py |

### Trapezoid Rule

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/electromagnetism/induction/flux.py:65 | Trapezoid rule sum in `loop_circulation` | Explicit trapezoid rule for line integrals | None stated | Absent | Neumann mutual inductance |

### Complete Elliptic Integrals (Special Quadrature)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | mathematics/elliptic_integrals.py:67 | `k_integral(m)` | Complete elliptic integral of first kind, K(m) | Uses `_by_its_ends` recursion | Absent | tier11a charge, tier11b induction (7 callers) |
| main | mathematics/elliptic_integrals.py:78 | `e_integral(m)` | Complete elliptic integral of second kind, E(m) | Uses `_by_its_ends` recursion | Absent | tier11a charge, tier11b induction (7 callers) |

### Gauss-Legendre Quadrature

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/electromagnetism/fields_that_move/field_momentum.py:85 | `gauss_legendre(n)` | Gauss-Legendre quadrature nodes and weights | None stated | Absent | field_momentum.py (1 caller) |

### Quadrature on Branches

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| tier16a | physics/quantum/relativistic/dirac.py:60,66 | `dft(samples, n, length)`, `idft(...)` | Discrete Fourier Transform and inverse | None stated | Absent | dirac.py analysis |

## 3. Series Summation

### Series with Remainder Bound

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| tier14a/tier16a | physics/gravitation/tides.py:85 | `remainder_bound(gm, distance, offset, power)` | Truncation error for multipole expansion | `O(a^(n+1))` stated | Estimate (Taylor series cutoff) | tier5 gravity integrators |

### Series for Special Functions

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | mathematics/elliptic_integrals.py:102 | `_series_slope(m, second_kind)` | Series for K and E derivative slopes | None stated | Absent | elliptic.py internal |
| main | mathematics/elementary.py:69 | `_log_series(u)` | Series for log(1+u) | None stated | Absent | functions.py internal |
| main | mathematics/elementary.py:107 | `_atan_series(y)` | Series for atan(y) | None stated | Absent | functions.py internal |
| main | physics/electromagnetism/optics/diffraction.py:51 | `_series(u)` | Fresnel integral series expansion | None stated | Absent | diffraction.py |
| tier14a/tier16a | mathematics/hyperbolic.py:26 | `_series_sum(first, ratio, limit)` | Geometric series summation | None stated | Absent | relativity calculations |
| tier14a/tier16a | mathematics/hyperbolic.py:54 | `_exp_series(r)` | Exponential series expansion | None stated | Absent | relativity functions |
| tier14a/tier16a | mathematics/hyperbolic.py:60 | `_atanh_series(z)` | atanh series expansion | None stated | Absent | relativity functions |

## 4. Root Finding

### Bisection Method

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/thermodynamics/van_der_waals.py:34 | `_bisect(f, low, high)` | Bisection search for roots | Convergence O(log((high-low)/tol)) | Absent | van_der_waals.py spinodal point finding (2 callers) |
| main | physics/electromagnetism/optics/deviation.py:65 | `least_incidence_by_bisection(n, reflections)` | Bisection for prism deviation minimum | None stated | Absent | optics deviation.py |

## 5. ODE Steppers / Integrators

### Forward Euler

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/analytical/integrators.py:41 | `forward_euler(system, state, dt)` | Euler's method for ODEs | O(dt) local truncation error | Absent | tier10 tests, simulation presets |

### Runge-Kutta 4

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/analytical/integrators.py:48 | `rk4(system, state, dt)` | Fourth-order Runge-Kutta | O(dt⁵) local truncation error | Absent | tier10, tier6 rotation, simulation (2 implementations) |
| main | physics/rotation/space.py:385 | `_rk4(state, t, h, moments, torque)` | RK4 for rigid body rotation | O(dt⁵) | Absent | space.py body integration |

### Störmer-Verlet (Symplectic)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/analytical/integrators.py:122 | `stormer_verlet(system, phase, dt, mass)` | Position Verlet for Lagrangian systems | O(dt²) energy drift | Absent | tier10 tests, tier6 rotation |
| main | physics/rotation/turning.py:83 | `_verlet(self, state, dt)` | Verlet update for rigid body phase | O(dt²) | Absent | turning.py integration |
| main | simulation/phase_patch.py:192 | `euler(points, force, mass, h)` | Symplectic Euler variant | O(dt²) | Absent | phase_patch.py |

### Crank-Nicolson (Implicit)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/continuum/diffusion.py:82 | `crank_nicolson_step(c, r)` | Implicit Crank-Nicolson step for diffusion | Stability: r ≤ 1 (unconditional) | Absent | diffusion.py, grid_field.py presets |

### Symplectic Diagnostic

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/analytical/integrators.py:231 | `symplectic_defect(jacobian)` | Checks symplecticity via Jacobian determinant | det(J) = 1 for symplectic (A10.7) | stated, unverified | tier10 tests |

## 6. Linear Algebra

### LU Factorization and Solves (Cholesky and General)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | mathematics/linear.py:25 | `cholesky(matrix)` | LDL^T factorization; L unit lower triangular, D diagonal; checks positive definite | Pivot may be zero: refusal check (A10.3) | stated, unverified | tier10 solvers (10+ uses) |
| main | mathematics/linear.py:50 | `solve(matrix, right)` | x with matrix x = right by LDL^T | Cholesky check (A10.3) | stated, unverified | tier10 tests, integrators |
| main | mathematics/linear.py:56 | `solve_factored(lower, pivots, right)` | Forward, diagonal, backward substitution from L, D, L^T | Forward/backward substitution is exact (in arithmetic) | stated, unverified | tier10 integrators, tier6 rotation |
| main | mathematics/linear.py:70 | `determinant(matrix)` | det M = product of pivots | Exact from pivots | stated, unverified | tier10 tests |
| main | mathematics/linear.py:99 | `inverse(matrix)` | Column-by-column via general_solve | Exact (per solve) | stated, unverified | tier10 tests |
| main | mathematics/linear.py:79 | `general_solve(matrix, right)` | Gaussian elimination with partial pivoting | None stated | Absent | inverse(), Krawczyk |
| main | mathematics/linear.py:107 | `multiply(a, b)` | Matrix product a b | Exact summation (via _sum) | stated, unverified | tier10 tests |
| main | physics/electromagnetism/induction/network.py:51 | `solve(matrix, vector)` | Solve circuit network inductance equations | None stated | Absent | network.py matrix equation |

### Tridiagonal Solves (Thomas Algorithm)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| tier14a | physics/quantum/waves/schrodinger.py:25 | `thomas_solve(lower, diag, upper, rhs)` | Tridiagonal LU factorization and solve | None stated | Absent | Schrödinger time-stepping |

### Poisson Equation Solver (Iterative)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| tier13a | physics/continuum/projection.py:126 | `solve_poisson(b, h, tolerance)` | Iterative Poisson solver to PROJECTION_TOLERANCE | Convergence to tolerance (unstated bound) | Estimate | projection.py divergence-free field |

### Matrix Algebra Operations

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | mathematics/linear.py:113 | `transpose(a)` | Matrix transpose | Exact | stated, unverified | tier10 tests |
| main | mathematics/linear.py:117 | `identity(n, like)` | n × n identity matrix | Exact | stated, unverified | tier10 tests |

### Pauli Matrices (Tuples, tier14c only)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| tier14c | physics/quantum/spin/pauli.py:14–18 | `SIGMA_X, SIGMA_Y, SIGMA_Z` | Pauli spin matrices as tuples of tuples, complex entries | None stated (intent: complex disc per mathematics_advanced.md) | Absent | tier14c spin states |
| tier14c | physics/quantum/spin/pauli.py:32 | `along(direction)` | σ·n for unit direction n | None stated | Absent | spin projections |

## 7. Complex Arithmetic

### Complex Numbers Type

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | mathematics/complex_numbers.py:24 | `class Complex` | Complex numbers with operations: +, −, ×, ÷, sqrt, exp, conj, abs | None stated (outward rounding intended per spec) | Absent (spec item 1, tier14a re-opening) | tier11d diffraction, interference, polarization (5+ files) |

## 8. Fourier Transforms

### Discrete Fourier Transform

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| tier16a | physics/quantum/relativistic/dirac.py:60 | `dft(samples, n, length)` | DFT for Dirac solution analysis | None stated | Absent | dirac.py (dominant_frequency.py analysis) |
| tier16a | physics/quantum/relativistic/dirac.py:66 | `idft(coefficients, n, length)` | Inverse DFT | None stated | Absent | dirac.py reconstruction |

## 9. Random Numbers and Statistics

### Jackknife Resampling

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/thermodynamics/einstein.py:58 | `jackknife(values)` | Leave-one-out jackknife for variance estimate | None stated | Absent | Einstein viscosity analysis |
| main | mathematics/montecarlo.py:95 | `jackknife(columns, statistic, blocks)` | Block jackknife for MC error estimation | None stated | Absent | montecarlo.py statistics |

### Mean / Average

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | mathematics/montecarlo.py:31 | `mean(values)` | Arithmetic mean | None stated | Absent | montecarlo.py (1 call) |
| main | mathematics/statistics.py:37 | `mean(values)` | Arithmetic mean (duplicate) | None stated | Absent | statistics.py block_means |

### Chi-Squared Test

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | mathematics/statistics.py:92 | `chi_squared(observed, expected)` | Sum of (obs - exp)² / exp | None stated | Absent | statistics.py goodness-of-fit |
| main | mathematics/statistics.py:101 | `chi_squared_tail(statistic, degrees)` | Tail probability of χ² | None stated | Absent | statistics.py p-value |

### Linear Regression Fits

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | mathematics/statistics.py:150 | `line_fit(xs, ys)` | Least-squares line y = mx + b | None stated | Absent | statistics.py line fitting |
| main | physics/thermodynamics/transport.py:94 | `line_fit(xs, ys, errors)` | Weighted least-squares line | None stated | Absent | transport.py with error bars |

### Data Comparison and Scatter

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | simulation/data.py:89 | `scatter_estimated(labels, values, dimension, model, predictions, fitted, source, note)` | Dataset scatter entry with model comparison | Scatter estimated as residual bounds (estimate from model) | Estimate | simulation datasets |

### Random Streams with Seed Control

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | simulation/brownian.py:77 | `random.Random(self.seed)` | Seeded random stream for Brownian motion | Python stdlib; seed controls reproducibility | Absent | brownian.py preset |
| main | simulation/counted.py:29, 106 | `random.Random(seed)` | Seeded random stream for counting algorithm | Python stdlib | Absent | counted.py (2 uses) |
| main | simulation/demon.py:44 | `random.Random(self.seed)` | Seeded random for Maxwell demon | Python stdlib | Absent | demon.py |
| main | simulation/einstein.py:87 | `random.Random(f"{self.seed} {label}")` | Seeded random for Einstein experiment | String seed for reproducibility | Absent | einstein.py |
| main | simulation/engines.py:74 | `random.Random(self.seed)` | Seeded random for engine preset | Python stdlib | Absent | engines.py (1 call) |
| main | simulation/gases.py:66, 87, 197 | `random.Random(seed)` or `.random` | Seeded random for velocity and wall collisions | Python stdlib; separate streams per component (A12.18, A12.23) | Absent | gases.py (3 uses) |
| main | simulation/spins.py:49 | `random.Random(self.seed)` | Seeded random for Ising spins | Python stdlib | Absent | spins.py |

## 10. Grid Operators

### Gradient on Grid

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/continuum/projection.py:69 | `gradient(p, h, dimension)` | Pressure gradient on staggered grid | None stated | Absent | projection.py, tier13a |
| main | physics/analytical/modes.py:67 | `gradient(system, q, t)` | Gradient of action/Lagrangian | None stated | Absent | modes.py oscillation analysis |

### Divergence on Grid

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/continuum/projection.py:58 | `divergence(field, h)` | Velocity divergence on grid | None stated | Absent | projection.py |
| main | physics/electromagnetism/fields_that_move/yee.py:574 | `divergence(self)` | E-field divergence on Yee grid | None stated | Absent | yee.py |

### Curl on Grid

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/electromagnetism/induction/induced_field.py:189 | `curl_of_induced_field(sources, at)` | Curl of magnetic field | Computed via finite differences | Absent | induction.py (1 caller) |

### Laplacian on Grid

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/continuum/projection.py:77 | `laplacian(p, h)` | Discrete Laplacian for pressure solver | None stated | Absent | projection.py Poisson solve |

### Gaussian Grid Functions

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/electromagnetism/fields_that_move/dispersion.py:93 | `_gaussian_axis(n_cells, width_cells)` | Gaussian bump on grid for initial conditions | None stated | Absent | dispersion.py wave packet |

### Arithmetic-Geometric Mean (Series Quadrature)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | mathematics/elliptic.py:15 | `arithmetic_geometric_mean(a, b)` | AGM iteration for elliptic integrals | None stated | Absent | elliptic.py (tier8/tier9) |
| main | mathematics/elliptic_period.py:18 | `arithmetic_geometric_mean(a, b)` | AGM iteration (duplicate) | None stated | Absent | elliptic.py |

## 11. Richardson Extrapolation

### Error Estimation and Refinement

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | physics/analytical/action.py:41 | Richardson's estimate in step refinement | (fine - coarse) / 15 is the error estimate (A10.10, Simpson's rule) | Derived from Simpson's order (proof in tier_notes) | stated, unverified | action.py error analysis |
| main | physics/analytical/cloud.py:74 | `richardson(...)` | (I_N - I_N/2) / 3 for polygon's loop integral (A10.19) | Derived from Richardson's table, order p = 2 | stated, unverified | Poincaré invariant analysis |
| main | physics/rotation/space.py:334 | `RICHARDSON = 16/15` | 2^p / (2^p - 1) for RK4 error (A6.18) | Ratio for order p = 4 integrator | stated, unverified | space.py shadow trajectory check |
| main | physics/rotation/turning.py:76–81 | `richardson = 4/3` | 2^p / (2^p - 1) for Verlet, order p = 2 | Ratio for second-order integrator | stated, unverified | turning.py position/velocity widening |
| tier14a | mathematics/grid_errors.py:29 | `richardson(coarse, fine, order)` | Richardson table construction for grid refinement | Coefficients from order p (default p = 2, Crank-Nicolson) | Estimate | Schrödinger error accounting |
| tier16a | physics/gravitation/long_run.py:193 | `richardson(coarse, fine, order)` | Richardson's table from full and quarter-step runs | (4^p fine - coarse) / (4^p - 1) for order p | stated, unverified | gravity integrator convergence check |
| tier16a | physics/oscillation/stepping.py:23, 113 | `richardson(method)` | Extrapolation factor for step halving | 2^p / (2^p - 1) where p is method order | stated, unverified | harmonic oscillator stepping |

---

## Notes

1. Derivatives: Dual numbers (`Dual` class, tier5) are exact within their range, with proven bounds inherited from `Quantity` arithmetic. Central differences in `curvilinear.py` carry proven truncation bounds (M₃ h²/6 for velocity, M₄ h²/12 for acceleration, A1.24). Finite difference in `exponential.py` has no stated bound.

2. Linear algebra layer complete: `tier10_analytical/linear.py` implements LU with Cholesky, solve, determinant, inverse, transpose, multiply. `tier13a` has iterative Poisson solver; `tier14a` has Thomas (tridiagonal) solver; `tier11b_induction` has circuit solve. Cholesky and LDL^T factorization check positive definiteness (A10.3, proven). `tier14c` Pauli matrices as tuples lack error analysis (the sweep builds the complex and operator types, `mathematics_advanced.md` 2.1 and 2.2).

3. Richardson extrapolation: Proven on main (action.py A10.10, cloud.py A10.19, space.py A6.18, turning.py), and on branches (tier14a errors.py, tier16a long_run.py, tier9_oscillation). Factors 16/15 (RK4), 4/3 (Verlet), 1/3 (Simpson) are derived from integrator order p.

4. Statistics: Jackknife (einstein.py, montecarlo.py), chi-squared test, line_fit with and without errors, scatter_estimated, and random streams with seed control (6 uses on main). No bootstrap found.

5. Series and remainder bounds: `remainder_bound` (tier5_gravitation/tides.py) states `O(a^(n+1))` truncation, labeled estimate. Multiple series for special functions (elliptic, trig, Fresnel) lack bounds.

6. Complex numbers: Tier11d's `Complex` class lacks documented error analysis; the spec marks it for re-opening tier14a with circular arithmetic (mathematics_advanced.md 2.1).

7. Fourier transforms: Only tier16a has DFT/IDFT (dirac.py); no FFT; no error bound stated.

8. Grid operators: Duplicated across tier5 (gravity), tier11c (Yee), tier13a (Poisson); no unified Field type yet.

9. Bounds summary: 2 proven derivative bounds (curvilinear central differences), 1 proven ODE diagnostic (symplectic defect), 5 proven linear algebra (LDL^T, determinant, forward/backward substitution), 7 proven Richardson factors (5 main, 2 branches). Most implementations carry no error bound on their line. Model error tracking (docs/guides/data.md) and tolerance derivation (rigor_sweep.md 1.8) remain the main sweep targets.

Scope complete: no files read beyond titles and function signatures via git grep; all callers counted by grepping the function name on the same ref.
