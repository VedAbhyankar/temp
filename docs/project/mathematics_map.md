# The map of the mathematics

Written at M0 of the roadmap (`docs/project/plans/roadmap.md`), for the owner's note 147 (`docs/project/plans/owner_notes_2026-10-11.md`): every mathematical object and operation the book's theory uses is built here from nothing, as a type or a named function, with its proof. This page lists each one, in the order the book's argument needs it (`docs/book/OUTLINE.md`), with the module that builds it today, where its proof lives, whether it carries proven ranges, and the stop of the march that must build or complete it.

Every module entry was found by grep in this checkout (`mathematics/`, `physics/`, `simulation/`); every "missing" was checked by grep before it was written. The grep for each name is the test: a name with no hit is missing.

## Columns and conventions

- Object or operation: what the theory uses.
- First needed: the book chapter (`book NN` = `docs/book/src/NN-*.md`), interlude, or tier that first needs it.
- Module today: the file and the names that build it. `missing` means no module builds it. `partial` means some of it is built (the part named is what exists).
- Proof: where the proof lives. `tier-notes tierN.md, §X` is a section of `docs/notes/tier_notes/tierN.md`. `book NN` is the chapter, `App. A` is `docs/book/src/appendix-a-the-engines-arithmetic.md`, `App. B` is `docs/book/src/appendix-b-numerical-methods-a-compendium.md`. `no proof` means no section of a tier note or of the book presents a proof. A citation of an assumption id in a docstring is not a proof; it is listed as `no proof (cites A…)`.
- Proven ranges: `yes` when the result is an enclosure that holds the exact value; `exact` for dimensions and combinatorial values; `no` for binary64 floats and labelled estimates; `partial` where only some of the object carries a range.
- Stop: the stop of the march that must build or complete it. `done` means built with what the book needs. `M2` is Stops
  2 to 3 (Tiers 2 to 5), `M3` is Stops 4 to 9 (Tiers 6 to 13b), `M4` is Stops 10 to 16 (Tiers 13a to 19). The exact stop
  number inside each M-row is set by the roadmap's own listing. Where this map gives only the M-row, the number is to be
  read there.

Counts use the module and proof columns: a row whose module starts with `missing` is missing. One whose module starts
with `partial` is partial. One whose proof starts with `no proof` is built without proof. Every other row is built with
proof. Rows that are built but live in `physics/` are counted as built, and the move into `mathematics/` is named in the
stop column.

## 1. Numbers, ranges and the arithmetic

| Object or operation | First needed | Module today | Proof | Proven ranges | Stop |
| --- | --- | --- | --- | --- | --- |
| Integers and exact decimal values | book 01 | `mathematics/quantity.py` (`_parse_decimal`, `_decimal_ratio`); `mathematics/arithmetic.py` (`Ranges`) | App. A, Numbers a computer can hold | exact | done |
| Binary64 floating point (the run's arithmetic) | book 01 | `mathematics/numbers.py`; `mathematics/arithmetic.py` | App. A, Numbers a computer can hold | no | done |
| Real numbers as ranges `[lo, hi]` (a `Quantity`'s range) | book 01 | `mathematics/quantity.py` (`Quantity`, `written_range`, `_make_from_ends`) | App. A, Ranges that carry their operands' doubt; tier-notes tier0.md | yes | done |
| Ranges through +, −, ×, ÷, √ and powers (interval arithmetic) | book 01, Interlude A | `mathematics/quantity.py` (`sqrt`, `_power`); `mathematics/arithmetic.py` | App. A, Ranges that carry their operands' doubt; App. A, How tight the ranges are | yes | done |
| Outward rounding, up and down | Interlude A | `mathematics/rounding.py` (`up`, `mul_up`, `sum_up`, `spread`); `mathematics/quantity.py` (`_up`, `_down`, `_float_up`) | App. A, Rounding the radius up | yes | done |
| Error-free transformations (TwoSum, TwoProduct) | Interlude A | `mathematics/quantity.py` (`_two_sum`, `_two_product`) | App. A, The rounding error of a sum, exactly | yes | done |
| Fixed-point register | book 01 | `mathematics/register.py` (`chopped`) | tier-notes tier0.md, "Methods and proofs", The register | no | done |
| Dimensions as exponents of base units | book 01 | `mathematics/quantity.py` (`Dimension`) | tier-notes tier0.md, "Methods and proofs", Dimensions | exact | done |
| The decision rule: true, false, undecided on ranges | book 01 | `mathematics/enforcement.py` (`decide`, `Undecided`, `enforce`) | book 01, the decision rule; tier-notes tier0.md, A0.49 | yes | done |
| Sets: membership, union, intersection, the empty set | book 34 (events of a measurement) | missing (`Ranges` covers intervals only) | no proof | no | M4 |
| Functions as values, with domains and composition | book 02 | missing as a named type; callables are used throughout | no proof | no | M2 |
| Limits, convergence and the bounded tail of a series | Interlude B, book 08 | partial: bounded tails inside `mathematics/elementary.py` (`_series`, `_log_series`, `_atan_series`) and `mathematics/hyperbolic.py` (`_series_sum`) | App. B, Series with a bounded tail | yes | M2 |
| Taylor series with a remainder bound | book 13, book 35 | partial: `mathematics/spectrum.py` (`_taylor`) | no proof | yes | M2 |
| Power series with proven ranges: exp, log, atan | book 09 | `mathematics/elementary.py` (`exp`, `log`, `atan`); `mathematics/functions.py` (`exp`, `log`) | App. B, Special functions with proven ranges; tier-notes tier9.md, A9.5 | yes | done |
| Sine, cosine, tangent, inverse trigonometric functions with proven ranges | book 03, book 13 | `mathematics/elementary.py` (`sin`, `cos`, `asin`, `atan2`); `mathematics/trigonometric.py` (`sin`, `cos`, `tan`, `asin`, `acos`, `atan2`); `mathematics/angles.py` | App. B, Special functions with proven ranges | yes | done |
| Powers and roots of quantities | book 01 | `mathematics/exponential.py` (`power`); `mathematics/quantity.py` (`sqrt`) | no proof (cites A9.5) | yes | done |
| Hyperbolic functions with proven ranges (sinh, cosh, tanh, asinh, atanh) | book 23 | `mathematics/hyperbolic.py`; `mathematics/exponential.py` (`sinh`, `cosh`, `tanh`, `acosh`, `atanh`) | no proof (cites A13.5) | yes | M3 |
| Exponentials and logarithms of quantities with proven ranges | book 09 | `mathematics/exponential.py` (`exp`, `log`, `log_of_whole`); `mathematics/functions.py` | App. B, Special functions with proven ranges | yes | done |
| Bessel J_n and its zeros | book 20 (diffraction) | `mathematics/trigonometric.py` (`bessel_j`, `bessel_zero`) | no proof | yes | M3 |
| Bessel K_1 by its integral representation | book 41 (massive fields) | `mathematics/bessel.py` (`k1`, `k1_asymptotic`) | no proof (cites A17a.2 in the docstring) | yes | M4 |
| Modified Bessel I_n, integer order | book 41 (massive fields) | `mathematics/bessel_i.py` (`bessel_i`) | no proof (cites A17c.4) | yes | M4 |
| Complete elliptic integrals K(m), E(m) by the arithmetic-geometric mean | book 13 (pendulum period) | `mathematics/elliptic_integrals.py` (`k_integral`, `e_integral`); `mathematics/elliptic.py` and `mathematics/elliptic_period.py` (both define `arithmetic_geometric_mean` and `complete_elliptic_k`, a duplicate) | App. B, The arithmetic-geometric mean and the elliptic integrals; tier-notes tier9.md, A9.23 | yes | done |
| Riemann zeta at 3/2 and 3 with an enclosure | book 31 (Bose sums) | `mathematics/zeta.py` (`zeta_three_halves`, `zeta_three`) | no proof (docstring: Euler 1737, the integral test) | yes | M4 |
| Gamma function | book 31 (Bose and Maxwell integrals) | missing (grep hits for `gamma` are Lorentz factors and grid constants) | no proof | no | M4 |
| Legendre polynomials P_n and Gauss–Legendre nodes | book 33 and Tier 11d | partial: `mathematics/quadrature.py` (`_legendre`, `_nodes_and_weights`) for the nodes only | App. B, Quadrature | no | M3 |
| General Legendre P_l^m and spherical harmonics Y_lm | book 33 (hydrogen's angles) | partial: `physics/quantum/atom/angular.py` (`spherical_harmonic`, `ladder`, `real_harmonic`); no general P_l^m | tier-notes tier14b.md, §The spherical harmonics (A14b.8) | no | M4 |
| Hermite polynomials H_n | not yet in the outline (oscillator states) | missing (`_hermite_crossing` in `physics/relativity/general/deflection.py` is cubic interpolation, another object) | no proof | no | M4 |
| Laguerre polynomials, associated Laguerre | book 33 (hydrogen's radial functions) | missing (the radial functions are solved by Numerov in `physics/quantum/atom/radial_l.py`) | no proof | no | M4 |

## 2. Calculus, integration and the integrators

| Object or operation | First needed | Module today | Proof | Proven ranges | Stop |
| --- | --- | --- | --- | --- | --- |
| Dual numbers: exact first derivatives, forward mode | book 02, book 09 | `mathematics/numbers.py` (`Jet`, `seeded`, `slope`); `mathematics/slopes.py` (`slopes`); `mathematics/calculus.py` (`Dual`) | book 09, §Slopes without a step: dual numbers; tier-notes tier5.md, A5.17 and A5.18 | yes | done |
| Second derivatives, the Hessian and curvature, by dual numbers | book 09, book 15 | `mathematics/slopes.py` (`hessian`, `curvature`) | tier-notes tier5.md, A5.23 and A5.24 | yes | done |
| Partial derivatives, gradient, divergence and curl in two or three axes | book 09 | `mathematics/calculus.py` (`partial`, `gradient`, `divergence`, `curl`) | book 09; tier-notes tier5.md, A5.18 and A5.19 | yes | done |
| Exterior derivative in d axes | Interlude F | partial: the d-axis branch inside `mathematics/calculus.py` (`curl`); no form type | no proof | yes | M4 |
| Laplacian as a named operator | book 29, book 34 | `physics/quantum/waves/grid.py` (`laplacian`) and `physics/continuum/projection.py` (`laplacian`); no Laplacian in `mathematics/`, to move there | tier-notes tier14a.md, §The grid and the Laplacian | no | M4 |
| Gradient, divergence and Laplacian on a grid of discrete values | book 29, Interlude E | `physics/continuum/projection.py` (`gradient`, `divergence`, `laplacian`); `physics/electromagnetism/fields_that_move/yee.py` (`divergence`, `pending_curl`) | book, Interlude E (text) | no | M3 |
| The Poisson solve (SOR) and the projection that keeps a flow free of divergence | book 30 | `physics/continuum/projection.py` (`solve_poisson`); `physics/continuum/cavity.py` and `physics/continuum/channel.py` (`_poisson`, SOR) | book 30 (text) | no | M4 |
| Discrete Fourier transform (direct sum) | book 32, Interlude E | `mathematics/fft.py` (`dft_direct`); `physics/quantum/relativistic/dirac.py` (`dft`, a duplicate) | no proof (cites A14a.12) | yes | M4 |
| Radix-2 FFT with its error bound | book 32, Interlude E | `mathematics/fft.py` (`fft`, `fft_error_bound`, `fft_float`, `dft_norm`) | no proof (cites A14a.12) | yes | M4 |
| Continuous Fourier series and transform | Interlude E (book 19) | missing (the grid DFT is the only transform) | no proof | no | M3 |
| Quadrature: Gauss–Legendre integration with an error estimate | book 27, book 33 | `mathematics/quadrature.py` (`integrate`; the error is |I(2n) − I(n)|) | App. B, Quadrature | no | M3 |
| Simpson's rule with its error | book 26, book 33 | `physics/relativity/general/shapiro.py` (`_simpson_from_turning_point`); `physics/quantum/atom/orbital.py` (`product_quadrature`, `simpson_error`) | no proof | no | M4 |
| Quadrature with a proven enclosure of the integral | book 27 (the deflection and delay integrals) | missing | no proof | no | M4 |
| Richardson extrapolation and its error | book 08, Interlude B | `mathematics/grid_errors.py` (`richardson`); `physics/rotation/space.py` (`RICHARDSON`) | tier-notes tier14a.md, §The method and its error | no | done |
| Declared rounding budget per step (the γ_n bound) | Interlude B | `mathematics/grid_errors.py` (`norm_budget`) | tier-notes tier14a.md, §The method and its error | yes | done |
| Sensitivity of a run to its inputs, with a box | book 08, Interlude B | `mathematics/sensitivity.py` (`Sensitivity`, `Input`); `mathematics/enclosure.py` (`Enclosure`) | tier-notes tier5.md, A5.23 to A5.25 | yes | done |
| Lohner's QR enclosure of a flow's box | book 08 | `mathematics/lohner.py` (`Joint`, `Step`, `advance`) | no proof (cites A8.21 in tier-notes tier8.md) | yes | done |
| Proven enclosure of an implicit midpoint step, by Krawczyk's test | book 16, Interlude D | partial: `physics/analytical/krawczyk.py` (`krawczyk`, `prove_midpoint_step`, `proven_midpoint`), for the midpoint step only | tier-notes tier10.md, A10.7 and A10.8 | yes | M3 |
| Explicit one-step methods: forward Euler, RK4 | book 02, book 08, book 15 | `physics/analytical/integrators.py` (`forward_euler`, `rk4`); `physics/gravitation/laws.py` (`METHODS`); `physics/rotation/space.py` (`_rk4`) | App. B, Explicit one-step methods | no | M2 |
| Symplectic integrators: Størmer–Verlet, velocity Verlet, symplectic Euler | book 08, book 16 | `physics/analytical/integrators.py` (`stormer_verlet`); `physics/oscillation/stepping.py` (`METHODS`); `physics/gravitation/long_run.py` (`ORDER`) | App. B, Symplectic and splitting methods | no | M2 |
| The implicit midpoint rule | book 16 | `physics/analytical/integrators.py` (`implicit_midpoint`, `phase_step`) | App. B, The implicit midpoint rule | no | M3 |
| The symplectic defect and the symplectic test on a Jacobian | book 16, Interlude D | `physics/analytical/integrators.py` (`symplectic_defect`, `is_symplectic`) | tier-notes tier10.md, A10.7 | no | M3 |
| Shadow Hamiltonian and backward error analysis | Interlude D | `physics/analytical/bands.py` (`verlet_shadow`) | book, Interlude D (text) | no | M3 |
| Newton's method for an equilibrium | book 13, book 15 | `physics/analytical/modes.py` (`equilibrium`, `gradient`) | tier-notes tier10.md, §Equilibria and normal modes (the engine finds it by Newton's method) | no | M3 |
| Bisection on a bracket | book 21 (van der Waals), book 33 | `physics/thermodynamics/van_der_waals.py` (`_bisect`); `physics/quantum/atom/radial.py` (`_bisect`); `physics/relativity/general/waveform.py` (`_bisect`), duplicates | no proof | no | M3 |
| Runge–Kutta for a Lane–Emden ODE | book 36 | `physics/quantum/statistics/lane_emden.py` (`_rk4_step`) | no proof | no | M4 |
| Taylor's theorem as a named operator on a function | book 08 | missing as a named operation | no proof | no | M2 |
| Finite differences of sampled values, with a bounded error | book 02 | `physics/kinematics/curvilinear.py` (`sampled_velocity`, `sampled_acceleration`), no bound named in `mathematics/` | no proof | no | M2 |
| Integral theorems: divergence (Gauss) and Stokes | book 09 | missing as named theorems (the divergence of a flux is computed pointwise) | no proof | no | M3 |
| The Dirac delta and distributions | book 17, Thread 6 | missing | no proof | no | M3 |
| Euler–Maclaurin formula with its remainder | book 41 | missing (the book's text, book 31, uses it; no code) | no proof | no | M4 |
| Central limit theorem with a bound | book 29 | missing | no proof | no | M4 |

## 3. Vectors, metrics and the geometry of space

| Object or operation | First needed | Module today | Proof | Proven ranges | Stop |
| --- | --- | --- | --- | --- | --- |
| Vector: one quantity per axis, dimension-parametric | book 03 | `mathematics/vector.py` (`Vector`, `Vector2`, `Vector3`, `basis`) | book 03, Space; tier-notes tier1.md, A1.1 to A1.11 | yes | done |
| Scalar times vector, sums of vectors | book 03 | `mathematics/vector.py` (`__mul__`, sums) | book 03; tier-notes tier1.md | yes | done |
| Dot product | book 03 | `mathematics/vector.py` (`dot`) | book 03; tier-notes tier1.md | yes | done |
| Cross product | book 10 (torque) | `mathematics/vector.py` (`cross`); `mathematics/handedness.py` (`product`) | tier-notes tier1.md, "Methods and proofs", The cross product and the triple product | yes | done |
| Triple product and the handedness of a frame | book 03 | `mathematics/handedness.py` (`triple_product`, `handedness`, `reflect`) | tier-notes tier1.md, "Methods and proofs", The cross product and the triple product | yes | done |
| Metric of space: distance between two places, per scene | book 03 | `mathematics/metric.py` (`Metric`) | book 03, the taxicab metric; tier-notes tier1.md, A1.3 | yes | done |
| Angles, polar and spherical components | book 03 | `mathematics/angles.py` (`polar`, `spherical`, `reduced`) | tier-notes tier1.md, "Methods and proofs", Angles; "Angles, sines and cosines with proven ranges" | yes | done |
| Matrix acting on vectors, a rectangle of quantities | book 03, book 10 | `mathematics/matrix.py` (`Matrix`) | tier-notes tier1.md, "Methods and proofs", The matrix of quantities; re-openings 21 and 22 | yes | done |
| Small linear systems: solve, determinant, inverse, Cholesky | book 13 (the mass matrix) | `mathematics/linear.py` (`solve`, `solve_factored`, `determinant`, `inverse`, `cholesky`) | no proof (cites A10.3) | yes | done |
| Tridiagonal solve (the Thomas algorithm) | book 29 | `physics/quantum/waves/schrodinger.py` (`thomas_solve`) | no proof | yes | M4 |
| Finite-dimensional inner product on complex vectors | book 32 | `mathematics/complex_vector.py` (`inner`, `norm_range`) | tier-notes tier14a.md, §Complex vectors (M2) | yes | done |
| Hilbert space: a complete inner-product space, infinite-dimensional | book 32 | missing (`complex_vector.py` is finite-dimensional) | no proof | no | M4 |
| Minkowski product, four-vectors and proper time | book 23, book 24 | `mathematics/spacetime.py` (`FourVector`, `minkowski`, `interval`, `proper_time_between`) | book 24; tier-notes tier13b.md, A13.1 to A13.3 | yes | done |
| Tensors of rank n: indices, contraction, transformation | book 10 (the inertia tensor), Interlude F | missing in `mathematics/` (the inertia tensor is in `physics/rotation/space.py`, `InertiaTensor`) | no proof | no | M4 |
| Differential forms: the exterior algebra | Interlude F | missing (see the d-axis curl above) | no proof | no | M4 |
| Metric tensor g_μν and the Christoffel symbols | Interlude F, book 25, book 26 | missing in `mathematics/` (the weak-field and Schwarzschild factors in `physics/relativity/general/clocks.py`, with no Christoffel symbols) | no proof | no | M4 |
| The geodesic equation | book 26 | partial: the orbit equation in u = 1/r in `physics/relativity/general/perihelion.py` and `physics/relativity/general/orbit.py` (`rk4_step`) | book 26 (text) | no | M4 |
| Riemann curvature | Interlude F, book 26 | missing | no proof | no | M4 |
| Lorentz boosts and rotations as matrices (the Lorentz group) | book 23, book 24 | `physics/quantum/thomas/groups.py` (`boost`, `boost_generator`, `compose`, `inverse`); `physics/relativity/special/lorentz.py` (`Boost`, `rapidity`, `velocity`), a duplicate | tier-notes tier16c.md, §The Wigner rotation (A16c.1); tier-notes tier13b.md, A13.4 | yes | M3 |
| Quaternions: product, rotation, orientation rate | book 10 | `physics/rotation/space.py` (`Quaternion`, `_quaternion_product`, `orientation_rate`) | no proof (cites A6.15 to A6.19 in tier-notes tier6.md) | partial | M3 |
| Inertia tensor, a symmetric rank-two tensor | book 10 | `physics/rotation/space.py` (`InertiaTensor`, `sum_of`) | no proof | no | M3 |
| Gravity-gradient torque from a tensor | book 10 | `physics/rotation/space.py` (`gravity_gradient_torque`) | no proof | no | M3 |

## 4. Operators, commutators and quantum mathematics

| Object or operation | First needed | Module today | Proof | Proven ranges | Stop |
| --- | --- | --- | --- | --- | --- |
| Complex numbers with ranges (a real and an imaginary quantity) | book 32 | `mathematics/complex_numbers.py` (`Complex`, `exp`, `sqrt`, `cos`, `sin`) | no proof (cites A11.58) | yes | done |
| Complex discs: a complex value in a disc, circular arithmetic | book 32 | `mathematics/complex_disc.py` (`ComplexDisc`, `add`, `multiply`, `divide`, `exponential`, `modulus`) | tier-notes tier14a.md, §Complex discs (M1) | yes | done |
| Operators as matrices of discs, acting on complex vectors | book 32, book 34 | `mathematics/operators.py` (`Operator`, `apply`, `product`) | tier-notes tier14a.md, §Operators (M2) | yes | done |
| Commutator [A, B] of operators | book 32, book 34 | `mathematics/operators.py` (`commutator`) | tier-notes tier14a.md, §Operators (M2) | yes | done |
| Adjoint A† of an operator | book 34 | `mathematics/operators.py` (`adjoint`) | tier-notes tier14a.md, §Operators (M2) | yes | done |
| Hermitian and unitary checks | book 34 | `mathematics/operators.py` (`is_hermitian`) | tier-notes tier14a.md, §Operators (M2) | yes | done |
| Tensor product of operators and of states | book 34 | `mathematics/operators.py` (`tensor`); `physics/quantum/spin/two_spin.py` (`tensor`), a duplicate | tier-notes tier14a.md, §Operators (M2); tier-notes tier14c.md, A14c.1 | yes | done |
| Expectation value ⟨ψ|A|ψ⟩ | book 32, book 34 | `mathematics/operators.py` (`expectation`); `physics/quantum/spin/two_spin.py` (`_expectation`), a duplicate | tier-notes tier14a.md, §Operators (M2) | yes | done |
| Eigenvalues of a Hermitian operator with enclosures | book 33, book 34 | `mathematics/spectrum.py` (`eigenvalue_enclosures`, `_gershgorin`, `_radius_frobenius`) | tier-notes tier14a.md, §Operators (M2), A14a.9 to A14a.11 | yes | done |
| Weyl and Bauer–Fike bounds on eigenvalues | Interlude G | missing (the spectrum module uses Gershgorin and the Frobenius radius only) | no proof | no | M4 |
| Eigenvectors and the spectral decomposition | Interlude G, book 33 | partial: `mathematics/spectrum.py` gives values only; `physics/quantum/atom/radial_l.py` (`eigenvalue`) | no proof | no | M4 |
| The exponential exp(−iHt/ħ) with a bound | book 32 | `mathematics/spectrum.py` (`evolution`, `_time_factor`, `_taylor`) | no proof (cites A14a.9, A14a.10) | yes | done |
| The Cayley transform: the unitary Crank–Nicolson step | book 32, Interlude G | `physics/quantum/waves/schrodinger.py` (`crank_nicolson_step`, `solve_shifted`, `crank_nicolson_step_with_bound`) | tier-notes tier14a.md, §Crank-Nicolson, and why it keeps the norm | yes | done |
| The Hamiltonian operator on a grid | book 32 | `physics/quantum/waves/grid.py` (`hamiltonian`, `hamiltonian_bands`) | tier-notes tier14a.md, §The grid and the Laplacian | no | done |
| Differential operators as objects (d/dx and its algebra) | book 32 | missing as a named object (`laplacian` and `gradient` are functions) | no proof | no | M4 |
| Pauli matrices as operators | book 34 | `physics/quantum/spin/pauli.py` (`in_plane`, `on_sphere`, `along`) | no proof (cites A14c.1) | no | done |
| Spinors, and the Bloch sphere | book 34 | `physics/quantum/spin/spinor.py` (`Spinor`, `from_uniform`) | no proof (the Bloch parametrization in its docstring) | no | done |
| The Born rule: the probability of an outcome | book 34 | `physics/quantum/spin/measurement.py` (`probability`) | no proof | no | done |
| Joint probabilities and correlations of two spins, and CHSH | book 34 | `physics/quantum/spin/two_spin.py` (`joint_probabilities`, `correlation`, `chsh`) | no proof | no | done |
| Angular-momentum ladder operators | book 33 | `physics/quantum/atom/angular.py` (`ladder`, `ladder_checks`) | no proof (cites A14b.8) | no | done |
| Numerov's method for the radial equation, with its error | book 33 | `physics/quantum/atom/radial_l.py` (`outward`, `nodes`, `eigenvalue`) | no proof (cites A14b.4, A14b.5) | no | done |
| Shooting for the levels as the roots of a function | book 33 | `physics/quantum/atom/radial_l.py` (`eigenvalue`, `nodes`) | no proof | no | done |
| Schrödinger's equation: the grid solver, with a step budget | book 32 | `physics/quantum/waves/schrodinger.py` (`evolve`, `evolve_bounded`) | tier-notes tier14a.md, §Crank-Nicolson, and why it keeps the norm | yes | done |
| The Dirac gamma matrices as a Clifford algebra | book 39 | missing as an algebra (`physics/quantum/relativistic/dirac.py` holds the one-dimensional equation) | tier-notes tier16a.md (cites A16a.3; no proof section) | no | M4 |
| SL(2,C) and its action on Dirac spinors | book 39 | missing | no proof | no | M4 |
| Clebsch–Gordan and Wigner coefficients (addition of spins) | book 34, book 40 | missing (`physics/quantum/thomas/wigner.py` is the Wigner rotation of Thomas precession, another object) | no proof | no | M4 |

## 5. Lagrangians, Hamiltonians and symmetry

| Object or operation | First needed | Module today | Proof | Proven ranges | Stop |
| --- | --- | --- | --- | --- | --- |
| Lagrangian L(q, q̇) and the Euler–Lagrange equations | book 15 | `physics/analytical/lagrangian.py` (`LagrangianSystem`); `physics/analytical/modes.py` (`rest_lagrangian`, `gradient`) | book 15, Lagrange; tier-notes tier10.md, A10.1 to A10.5 | no | done |
| The charged-particle Lagrangian and canonical momentum | book 17 | `physics/electromagnetism/charge/lagrangian.py` (`charged_lagrangian`, `canonical_momentum`) | no proof | no | done |
| Variation of an action, δS | book 15 | partial: `physics/analytical/action.py` (`wiggled`, `action`); `physics/analytical/noether.py` (`variation`); no functional derivative | no proof | no | M3 |
| The Hamiltonian H(q, p) and Hamilton's equations | book 16 | `physics/analytical/hamiltonian.py` (`HamiltonianSystem`) | book 16, Hamilton; tier-notes tier10.md, A10.4, A10.5, A10.9 | no | done |
| Liouville's theorem: phase-space area is kept | book 16 | `physics/analytical/cloud.py` (`PhaseCloud`); `physics/analytical/hamiltonian.py` | tier-notes tier10.md, §Phase space, and Liouville's theorem | no | done |
| The Poisson bracket {f, g} | book 16 | `physics/analytical/brackets.py` (`poisson_bracket`) | no proof (cites A10.13 in tier-notes tier10.md) | no | done |
| Noether's theorem: a symmetry gives a conserved quantity | book 16 | partial: `physics/analytical/noether.py` (`TimeShift`, `Shift`, `Family`, `kept_quantity`), for the named families only | tier-notes tier10.md, A10.5, A10.6; book 16 | no | M3 |
| Canonical transformations and generating functions | book 16 | missing | no proof | no | M3 |
| Hamilton–Jacobi equation | book 16 | missing | no proof | no | M3 |
| Lagrangian density and field equations (Euler–Lagrange for fields) | book 43 | missing | no proof | no | M4 |
| Gauge invariance of an action on a lattice | book 43 | `physics/fields/lattice/u1_lattice.py` (`gauge_transform`, `wilson_action`) | no proof (cites A17c.2 to A17c.5) | no | done |

## 6. Groups, rotations and gauge theory

| Object or operation | First needed | Module today | Proof | Proven ranges | Stop |
| --- | --- | --- | --- | --- | --- |
| Group elements, composition and inverse (SO(3) and the Lorentz boosts) | book 10, book 16, book 34 | `physics/quantum/thomas/groups.py` (`SO3`, `compose`, `inverse`, `generators`, `Lorentz`) | tier-notes tier16c.md, §The Wigner rotation (A16c.1) | yes | M3 |
| Group actions on vectors and states | book 10 | partial: `physics/rotation/space.py` (`Quaternion.rotate`); `physics/quantum/thomas/groups.py` | no proof | no | M3 |
| Two-dimensional rotations, SO(2) | book 10 | missing as a named group (a planar turn appears only as an angle) | no proof | no | M3 |
| Lie groups and Lie algebras, the exponential map | book 34, book 42 | missing | no proof | no | M4 |
| SU(2), its spinors, and exp(−iθ n·σ/2) | book 34 | partial: `physics/quantum/spin/spinor.py`, `physics/quantum/spin/pauli.py`; the group element and its exponential are missing | no proof (cites A14c.1) | no | M4 |
| SU(3) and its representations | book 43, book 44 | missing as a group; `physics/fields/standard_model/octet.py` (`gmo_residual`, `isospin_average`) holds the first-order relation only | no proof (cites A17d.12; no tier-notes section) | no | M4 |
| U(1) link variables, the plaquette and the gauge transformation | book 43 | `physics/fields/lattice/u1_lattice.py` (`plaquette_angle`, `wilson_action`, `gauge_transform`, `metropolis_sweep`) | no proof (cites A17c.2 to A17c.5) | no | done |
| Representations of a group | book 34, book 43 | missing | no proof | no | M4 |

## 7. Probability, statistics and Monte Carlo

| Object or operation | First needed | Module today | Proof | Proven ranges | Stop |
| --- | --- | --- | --- | --- | --- |
| Means, standard errors and block averages of a run | book 22 | `mathematics/montecarlo.py` (`Estimate`, `mean`, `variance`, `block_means`); `mathematics/statistics.py` (`Estimate`, `mean`, `standard_error`, `block_average`) | no proof (cites A12.6 to A12.8, A12.62) | no | done |
| The jackknife error of a correlated run | book 22, book 43 | `mathematics/montecarlo.py` (`jackknife`); `physics/thermodynamics/einstein.py` (`jackknife`), a duplicate | no proof (cites A12.62) | no | done |
| Autocorrelation and the integrated time | book 43 | `mathematics/montecarlo.py` (`autocorrelation`, `integrated_time`) | no proof (cites A12.62) | no | done |
| Verdicts at 3σ and 5σ | book 37 | `mathematics/statistics.py` (`verdict`, `verdict_of_separation`) | no proof | no | done |
| The χ² distribution and its tail, a line fit and a histogram | book 22 | `mathematics/statistics.py` (`chi_squared`, `chi_squared_tail`, `critical_value`, `histogram`, `line_fit`) | no proof | no | done |
| Probability distributions as named functions (Gaussian, Maxwell–Boltzmann, Fermi–Dirac) | book 21, book 29, book 38 | partial: `physics/continuum/diffusion.py` (`gaussian`); `physics/thermodynamics/distributions.py` (`most_probable_speed`, `bin_probabilities`); `physics/quantum/statistics/fermions.py` (`fermi_dirac_occupation`) | no proof | no | M3 |
| Probability space: events, measure, random variables as a type | book 22, book 34 | missing | no proof | no | M3 |
| Monte Carlo integration with a sampled mean and its error | book 22 | missing as a named function (`montecarlo.py` computes means of a given run) | no proof | no | M3 |
| Metropolis sampling of a lattice (the acceptance rule and the sweep) | book 22, book 43 | `physics/thermodynamics/ising.py` (`metropolis_sweep`, `wolff_sweep`); `physics/fields/monte_carlo/phi4.py` (`accept_probability`, `sweep`, `run_chain`) | no proof (cites A12.62, A17c.6, A17c.7) | no | done |
| The Ising model's exact solution (Onsager) | book 43 | `physics/thermodynamics/ising_exact.py` | no proof | no | done |

## 8. Fields, Fourier and the continuum

| Object or operation | First needed | Module today | Proof | Proven ranges | Stop |
| --- | --- | --- | --- | --- | --- |
| Fields on a grid as a shared type | Interlude E | partial: `physics/quantum/waves/grid.py` (`Grid`); `physics/electromagnetism/fields_that_move/yee.py`; no shared type | book, Interlude E (text) | no | M3 |
| The Courant number and the stability bound of an explicit scheme | book 30, Interlude E | `physics/continuum/advection.py` (`courant_number`, `upwind_step`) | book, Interlude E (text) | no | M3 |
| Dispersion of a grid: the relation between frequency and wavenumber | Interlude E | `physics/electromagnetism/fields_that_move/dispersion.py` | no proof | no | M3 |
| Gaussian solution of the diffusion equation | book 29 | `physics/continuum/diffusion.py` (`gaussian`) | book 29 (text) | no | M4 |
| Crank–Nicolson on the diffusion equation, second order in time | book 29 | `physics/continuum/diffusion.py` (`crank_nicolson_step`, `diffusion_number`) | book 29 (text) | no | M4 |
| Flow as a field: the Taylor–Green vortex and the lid-driven cavity | book 30 | `physics/continuum/cavity.py`; `physics/continuum/cylinder.py` | book 30 (text) | no | M4 |
| Ising and φ⁴ theory on a lattice, its critical exponents | book 43 | `physics/fields/monte_carlo/criticality.py` (`binder`, `crossing`, `exponent_estimate`) | no proof (cites A17c.6, A17c.7) | no | done |
| The standard model's relations (CKM, oscillations, the running couplings) | book 44 | `physics/fields/standard_model/ckm.py`; `physics/fields/standard_model/oscillation.py`; `physics/fields/standard_model/running.py` | no proof | no | done |

## Counts

The table has 145 rows. Some objects appear in two sections (the Lorentz group as matrices and as a group, the
quaternions as a type and as a group), so the rows count entries. Distinct objects are fewer.

| Status | Rows |
| --- | --- |
| Built with proof | 53 |
| Built without proof (the module exists; no tier-notes section or book chapter presents the proof) | 47 |
| Partial (some of the object is built) | 14 |
| Missing | 31 |

Most built rows that live in `physics/` (the integrators, the lattice, the spin modules) carry no proven range: their results are labelled estimates or floats. The proven-range rows are the `Quantity` arithmetic, the elementary functions, the enclosures of the complex discs and of the spectrum, and the grid error budget.

## Missing, in the order the march needs it

Stops follow the roadmap's marches: M2 is Stops 2 to 3, M3 is Stops 4 to 9, M4 is Stops 10 to 16. Within a stop, the order is the book's.

M2, Stops 2 to 3 (Tiers 2 to 5, Chapters 4 to 9 and Interlude B)

1. Functions as values, with domains and composition.
2. Taylor's theorem as a named operator on a function, with its remainder.

M3, Stops 4 to 9 (Tiers 6 to 13b: rotation, contact, waves, analytical mechanics, electromagnetism, heat, special relativity)

3. The divergence theorem and Stokes's theorem (Gauss's law, Chapter 9; the flux of Chapter 17).
4. The Dirac delta and distributions (charge and current, Chapter 17; thread 6).
5. Continuous Fourier series and transform (Interlude E's dispersion, Chapter 19).
6. Canonical transformations and generating functions (Chapter 16).
7. The Hamilton–Jacobi equation (Chapter 16).
8. SO(2) as a named group (Chapter 10).
9. A probability space: events, measure, random variables (Chapters 21 and 22).
10. Monte Carlo integration with a sampled mean and its error (Chapter 22).

M4, Stops 10 to 16 (Tiers 13a to 19: continua, quanta, gravitation, stars, relativistic quanta, fields, cosmology)

11. Sets: membership, union, intersection (Chapter 34's events).
12. The Gamma function (Chapter 31's Bose integrals).
13. Hermite polynomials (the oscillator's states; not yet in the outline).
14. Laguerre polynomials and the associated Laguerre functions (Chapter 33's radial functions).
15. Quadrature with a proven enclosure of the integral (Chapters 26 and 27).
16. Euler–Maclaurin with its remainder (Chapter 41).
17. The central limit theorem with its bound (Chapter 29).
18. Hilbert space, infinite-dimensional and complete (Chapter 32).
19. Tensors of rank n: indices, contraction, transformation (Interlude F).
20. Differential forms and the exterior algebra (Interlude F).
21. The metric tensor g_μν and the Christoffel symbols (Interlude F, Chapters 25 and 26).
22. The Riemann curvature (Interlude F).
23. The Weyl and Bauer–Fike bounds on eigenvalues (Interlude G).
24. Differential operators as objects, and their algebra (Chapter 32).
25. The Clifford algebra of the Dirac gamma matrices (Chapter 39).
26. SL(2,C) and its action on Dirac spinors (Chapter 39).
27. Clebsch–Gordan and Wigner coefficients for the addition of spins (Chapters 34 and 40).
28. The Lagrangian density and the field equations it gives (Chapter 43).
29. Lie groups and Lie algebras, with the exponential map (Chapters 34 and 42; SU(2)).
30. SU(3) and its representations (Chapters 43 and 44; Phase B for the lattice).
31. Representations of a group (Chapters 34 and 43).

The Laplacian is built twice in `physics/` (`physics/quantum/waves/grid.py`, `physics/continuum/projection.py`) and belongs in `mathematics/` at Phase R (M5).

## Partial rows to complete

The 14 partial rows, each with the part that exists: the bounded series tails and the Taylor remainder (M2). The
Legendre nodes, the Krawczyk test for the midpoint step, the variation of an action, the Noether families and the group
actions (M3). The general Legendre functions and Y_lm, the d-axis exterior derivative, the geodesic equation, the
eigenvectors and the spectral decomposition, SU(2) and its exponential, and the distributions as named functions and the
grid as a shared type (M4). Each is in its row.

## Duplicates to fold into one named function

- The arithmetic-geometric mean and `complete_elliptic_k` are defined in both `mathematics/elliptic.py` and `mathematics/elliptic_period.py`.
- Gauss–Legendre nodes are built four times: `mathematics/quadrature.py`, `physics/quantum/atom/angular.py`, `physics/electromagnetism/fields_that_move/field_momentum.py` and `physics/electromagnetism/optics/diffraction.py` (`_NODES`).
- The discrete Fourier transform is built in `physics/quantum/relativistic/dirac.py` (`dft`) beside `mathematics/fft.py`.
- The tensor product and the expectation value are built in `mathematics/operators.py` and again in `physics/quantum/spin/two_spin.py`.
- The jackknife is built in `mathematics/montecarlo.py` and again in `physics/thermodynamics/einstein.py`.
- The Lorentz boosts are built in `physics/quantum/thomas/groups.py` and `physics/relativity/special/lorentz.py`.
- The integrators (forward Euler, RK4, Størmer–Verlet, implicit midpoint) live in `physics/analytical/integrators.py`
  and are used by `physics/rotation/space.py` and `physics/gravitation/`. They move to `mathematics/` with their proofs
  at Phase R.

## Method and limits

- Each module and name was found by grep in this checkout (`mathematics/`, `physics/`, `simulation/`). Each "missing" row is a name with no hit, checked by grep, and the duplicates above were found the same way.
- Proofs were located by the section headings of `docs/notes/tier_notes/` and the chapters of `docs/book/src/`, and by
  grep for the assumption ids the docstrings cite. A docstring that cites an id is listed as `no proof (cites …)`. No
  proof was read in full for this map, so a "built with proof" row means a tier note or chapter has a section on the
  object. The proof itself was not checked.
- The tier notes are in `docs/notes/tier_notes/`; `CLAUDE.md` names `docs/tier_notes/`, which does not exist in this checkout.
- The stop numbers inside each M-row are the roadmap's; this map gives only the M-row where the roadmap does not number the stop.
