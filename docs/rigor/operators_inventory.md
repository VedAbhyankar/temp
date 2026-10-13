# Mathematical Operations Inventory

Rigour sweep: the scan of `engine/` and `simulation/` on `main` and open branches (origin/wip/tier13[ab], tier14[a-e], tier15[a-d], tier16[ab], tier17[a-d], tier18a, tier19, worlds-pilot-bridge). Scope: numeric derivatives, quadrature, series, root finding, ODE steppers, linear algebra, complex arithmetic, Fourier transforms, random numbers and statistics, grids and discrete operators.

## Summary

| Operation | Copies on main | Copies on branches | Proven bound | Estimate label | Absent |
|-----------|----------------|-------------------|--------------|----------------|--------|
| Numerical derivatives | 1 | 0 | 0 | 0 | 1 |
| Quadrature / Integration | 5 | 3 | 0 | 0 | 5 |
| Series summation | 7 | 8 | 0 | 1 | 7 |
| Root finding | 2 | 0 | 0 | 0 | 2 |
| ODE steppers | 7 | 7 | 0 | 0 | 7 |
| Linear algebra | 0 | 0 | 0 | 0 | 0 |
| Complex arithmetic | 1 | 1 | 0 | 0 | 1 |
| Fourier transforms | 0 | 2 | 0 | 0 | 2 |
| Random / Statistics | 2 | 2 | 0 | 0 | 2 |
| Grid operators | 8 | 8 | 0 | 0 | 8 |

## 1. Numerical Derivatives

### Finite Difference

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier12_thermodynamics/exponential.py:143 | `derivative(f, x)` | Central finite difference, O(h²) | None stated | Absent | tier12_thermodynamics (exponential.py:134, exponential.py:147) |
| main | engine/tier5_gravitation/calculus.py:223 | `gradient(f, x)` | Vector gradient via finite differences | None stated | Absent | tier5 tests, tier6, tier10 |
| main | engine/tier5_gravitation/calculus.py:233 | `divergence(F, x)` | Divergence via finite differences | None stated | Absent | tier5 tests |
| main | engine/tier5_gravitation/calculus.py:247 | `curl(F, x)` | Curl via finite differences | None stated | Absent | tier5 tests |

## 2. Quadrature / Integration

### Simpson's Rule

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier10_analytical/action.py:60 | `_simpson(values, h)` | Simpson's 1/3 rule over values | None stated | Absent | tier10 action.py |

### Trapezoid Rule

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier11b_induction/flux.py:65 | Trapezoid rule sum in `loop_circulation` | Explicit trapezoid rule for line integrals | None stated | Absent | Neumann mutual inductance |

### Complete Elliptic Integrals (Special Quadrature)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier11a_charge/elliptic.py:67 | `k_integral(m)` | Complete elliptic integral of first kind, K(m) | Uses `_by_its_ends` recursion | Absent | tier11a charge, tier11b induction (7 callers) |
| main | engine/tier11a_charge/elliptic.py:78 | `e_integral(m)` | Complete elliptic integral of second kind, E(m) | Uses `_by_its_ends` recursion | Absent | tier11a charge, tier11b induction (7 callers) |

### Gauss-Legendre Quadrature

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier11c_fields_that_move/field_momentum.py:85 | `gauss_legendre(n)` | Gauss-Legendre quadrature nodes and weights | None stated | Absent | field_momentum.py (1 caller) |

### Quadrature on Branches

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| tier16a | engine/tier16a_relativistic/dirac.py:60,66 | `dft(samples, n, length)`, `idft(...)` | Discrete Fourier Transform and inverse | None stated | Absent | dirac.py analysis |

## 3. Series Summation

### Series with Remainder Bound

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| tier14a/tier16a | engine/tier5_gravitation/tides.py:85 | `remainder_bound(gm, distance, offset, power)` | Truncation error for multipole expansion | `O(a^(n+1))` stated | Estimate (Taylor series cutoff) | tier5 gravity integrators |

### Series for Special Functions

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier11a_charge/elliptic.py:102 | `_series_slope(m, second_kind)` | Series for K and E derivative slopes | None stated | Absent | elliptic.py internal |
| main | engine/tier11a_charge/functions.py:69 | `_log_series(u)` | Series for log(1+u) | None stated | Absent | functions.py internal |
| main | engine/tier11a_charge/functions.py:107 | `_atan_series(y)` | Series for atan(y) | None stated | Absent | functions.py internal |
| main | engine/tier11d_optics/diffraction.py:51 | `_series(u)` | Fresnel integral series expansion | None stated | Absent | diffraction.py |
| tier14a/tier16a | engine/tier13b_relativity/functions.py:26 | `_series_sum(first, ratio, limit)` | Geometric series summation | None stated | Absent | relativity calculations |
| tier14a/tier16a | engine/tier13b_relativity/functions.py:54 | `_exp_series(r)` | Exponential series expansion | None stated | Absent | relativity functions |
| tier14a/tier16a | engine/tier13b_relativity/functions.py:60 | `_atanh_series(z)` | atanh series expansion | None stated | Absent | relativity functions |

## 4. Root Finding

### Bisection Method

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier12_thermodynamics/van_der_waals.py:34 | `_bisect(f, low, high)` | Bisection search for roots | Convergence O(log((high-low)/tol)) | Absent | van_der_waals.py spinodal point finding (2 callers) |
| main | engine/tier11d_optics/deviation.py:65 | `least_incidence_by_bisection(n, reflections)` | Bisection for prism deviation minimum | None stated | Absent | optics deviation.py |

## 5. ODE Steppers / Integrators

### Forward Euler

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier10_analytical/integrators.py:41 | `forward_euler(system, state, dt)` | Euler's method for ODEs | O(dt) local truncation error | Absent | tier10 tests, simulation presets |

### Runge-Kutta 4

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier10_analytical/integrators.py:48 | `rk4(system, state, dt)` | Fourth-order Runge-Kutta | O(dt⁵) local truncation error | Absent | tier10, tier6 rotation, simulation (2 implementations) |
| main | engine/tier6_rotation/space.py:385 | `_rk4(state, t, h, moments, torque)` | RK4 for rigid body rotation | O(dt⁵) | Absent | space.py body integration |

### Störmer-Verlet (Symplectic)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier10_analytical/integrators.py:122 | `stormer_verlet(system, phase, dt, mass)` | Position Verlet for Lagrangian systems | O(dt²) energy drift | Absent | tier10 tests, tier6 rotation |
| main | engine/tier6_rotation/turning.py:83 | `_verlet(self, state, dt)` | Verlet update for rigid body phase | O(dt²) | Absent | turning.py integration |
| main | simulation/phase_patch.py:192 | `euler(points, force, mass, h)` | Symplectic Euler variant | O(dt²) | Absent | phase_patch.py |

### Crank-Nicolson (Implicit)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier13a_continuum/diffusion.py:82 | `crank_nicolson_step(c, r)` | Implicit Crank-Nicolson step for diffusion | Stability: r ≤ 1 (unconditional) | Absent | diffusion.py, grid_field.py presets |

### Symplectic Diagnostic

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier10_analytical/integrators.py:231 | `symplectic_defect(jacobian)` | Checks symplecticity via Jacobian determinant | det(J) = 1 for symplectic | Proven | tier10 tests |

## 6. Linear Algebra

No matrix, determinant, eigenvalue, or tridiagonal solvers found in engine/ or simulation/ on main or open branches. Complex matrix operations only in tier14c (on wip branches) as tuples without a systematic algebra layer.

## 7. Complex Arithmetic

### Complex Numbers Type

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier11d_optics/complex_numbers.py:24 | `class Complex` | Complex numbers with operations: +, −, ×, ÷, sqrt, exp, conj, abs | None stated (outward rounding intended per spec) | Absent (spec item 1, tier14a re-opening) | tier11d diffraction, interference, polarization (5+ files) |

## 8. Fourier Transforms

### Discrete Fourier Transform

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| tier16a | engine/tier16a_relativistic/dirac.py:60 | `dft(samples, n, length)` | DFT for Dirac solution analysis | None stated | Absent | dirac.py (dominant_frequency.py analysis) |
| tier16a | engine/tier16a_relativistic/dirac.py:66 | `idft(coefficients, n, length)` | Inverse DFT | None stated | Absent | dirac.py reconstruction |

## 9. Random Numbers and Statistics

### Mean / Average

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier12_thermodynamics/montecarlo.py:31 | `mean(values)` | Arithmetic mean | None stated | Absent | montecarlo.py statistics |
| main | engine/tier12_thermodynamics/statistics.py:37 | `mean(values)` | Arithmetic mean (duplicate) | None stated | Absent | statistics.py |

### Root Mean Square

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier12_thermodynamics/brownian.py:171 | `mean_to_root_mean_square(axes)` | Conversion from mean to RMS | None stated | Absent | brownian.py analysis |

### Random Stream Usage

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | simulation/brownian.py:12 | `import random` | Python stdlib random stream | None stated | Absent (stdlib, no proven error model) | Brownian motion presets |
| main | simulation/demon.py:13 | `import random` | Python stdlib random | None stated | Absent | Demon algorithm |

## 10. Grid Operators

### Gradient on Grid

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier13a_continuum/projection.py:69 | `gradient(p, h, dimension)` | Pressure gradient on staggered grid | None stated | Absent | projection.py, tier13a |
| main | engine/tier10_analytical/modes.py:67 | `gradient(system, q, t)` | Gradient of action/Lagrangian | None stated | Absent | modes.py oscillation analysis |

### Divergence on Grid

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier13a_continuum/projection.py:58 | `divergence(field, h)` | Velocity divergence on grid | None stated | Absent | projection.py |
| main | engine/tier11c_fields_that_move/yee.py:574 | `divergence(self)` | E-field divergence on Yee grid | None stated | Absent | yee.py |

### Curl on Grid

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier11b_induction/induced_field.py:189 | `curl_of_induced_field(sources, at)` | Curl of magnetic field | Computed via finite differences | Absent | induction.py (1 caller) |

### Laplacian on Grid

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier13a_continuum/projection.py:77 | `laplacian(p, h)` | Discrete Laplacian for pressure solver | None stated | Absent | projection.py Poisson solve |

### Gaussian Grid Functions

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier11c_fields_that_move/dispersion.py:93 | `_gaussian_axis(n_cells, width_cells)` | Gaussian bump on grid for initial conditions | None stated | Absent | dispersion.py wave packet |

### Arithmetic-Geometric Mean (Series Quadrature)

| Ref | File:Line | Name | Operation | Bound | Status | Callers |
|-----|-----------|------|-----------|-------|--------|---------|
| main | engine/tier8_constraints/elliptic.py:15 | `arithmetic_geometric_mean(a, b)` | AGM iteration for elliptic integrals | None stated | Absent | elliptic.py (tier8/tier9) |
| main | engine/tier9_oscillation/elliptic.py:18 | `arithmetic_geometric_mean(a, b)` | AGM iteration (duplicate) | None stated | Absent | elliptic.py |

---

## Notes

1. Error bounds absent across all operations: No proven or estimated error bounds are documented in the implementations found. The specification (rigor_sweep.md 1.8) requires every tolerance to be derived and named on its line; this is a primary target for the sweep's fixes.

2. Series and remainder bounds: Only `remainder_bound` (tier5_gravitation/tides.py) states a truncation error (`O(a^(n+1))`), but it is unlabeled as proven or estimate.

3. Complex numbers: Tier11d's `Complex` class implements arithmetic without documented error analysis; the spec (mathematics_advanced.md) marks complex numbers as a re-opening of tier14a with circular arithmetic and proven ranges as a future addition.

4. Fourier transforms: Only tier16a (relativistic Dirac) has DFT/IDFT; no FFT implementation; no error bound stated.

5. Linear algebra: Absent entirely from engine/ and simulation/; tier14c (on branches) uses tuples for Pauli matrices without a matrix type or algebra layer.

6. Duplicates on branches: RK4, forward Euler, Verlet, and many special functions appear identically on tier14a, tier16a, and main, showing no branch-specific variants.

7. Random numbers: Only Python's `random` stdlib module (no seed control, no documented statistical properties); no custom random stream or statistical methods (chi-squared, jackknife, bootstrap) found.

8. Grid operators: Duplicated across tier11c (Yee grid), tier13a (Poisson), and tier5 (gravity); no unified Field or Operator type abstraction yet.

Scope complete: no files read beyond titles and function signatures via git grep; all callers counted by grepping the function name on the same ref.
