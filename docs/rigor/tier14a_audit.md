# Tier 14a's waves of matter: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/plans/rigor_sweep.md`, section 3, item 2, and section 7's row "14a to
14e"). It audits the open branches `wip/tier14a` and its continuation `wip/tier14a-tunnel` together, at dbc1a522:
`engine/tier14a_waves_of_matter/` (`grid.py`, `schrodinger.py`, `observables.py`, `errors.py`, `constants.py`,
`diffraction.py`, `double_slit.py`, `assumptions.py`), the runs in `simulation/wave_runs.py`, the registry rows in
`simulation/readings.py`, the tests `tests/test_tier14a_*.py` and the lesson `docs/tier_notes/tier14a.md`. `Quantity`
belongs to the Tier 0 audit; the electron's mass and the speed of light are Tier 11a's (`engine/tier11a_charge/units.py`)
and belong to its audit; Tier 11d's `orders` and its rectangular `Complex` (`engine/tier11d_optics/complex_numbers.py`
on `main`) belong to the Tier 11d audit. The owner's item 74 was set off by this code: Python's `complex`, a private
tridiagonal solve, a norm checked against a counted estimate, and bare tolerances.

Line numbers are those of dbc1a522. The runs are one scratch script: the box run against the method's own closed form;
one Crank–Nicolson step in exact rational arithmetic (a complex number as a pair of `fractions.Fraction`, the Thomas
sweep worked exactly on the float bands) against the binary64 step; the Davisson–Germer and tunnelling figures
recomputed. `tools/rigor_audit.py scan --ref HEAD` gives the tool's rows (section 2, "The tool's findings").

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every rounding
counted. Each operation was also asked: whether its refusals raise with an assumption id on the line of the check and
go through one named `enforce` (items 81 and 88, `docs/plans/creative_mode.md` section 1); whether it is written on the
types the theory uses (a complex number, a state, an operator; `mathematics_advanced.md` 2.1 and 2.2) with its
dimension; whether the law it computes is a named function used everywhere it applies; whether each truncated model
carries its model error (`docs/guides/data.md`, "A model's own error"; item 72), the passage from the grid to the line above
all (item 86); whether each measured figure sits in a dataset record with source and least count, its comparison in σ;
and whether each tolerance names its derivation.

The runs:

- The box. For the grid's own n-th stationary state, Crank–Nicolson rotates the state by the Cayley factor
  (1 − iy)/(1 + iy), y = τλ, λ = (2ħ²/m dx²) sin²(nπ/2(N + 1)), so the run's energy is (2ħ/dt) arctan y exactly.
  The run's `_box_energy` matches that closed form to 8 × 10⁻¹⁴ (n = 1, 2, 3; 99 and 199 points). Its gap from
  E_n = n²π²ħ²/2mL² is −9.540 × 10⁻⁵ (n = 1, 99 points) against the proven bracket of section 4.4,
  −(8.225 × 10⁻⁵ + 1.316 × 10⁻⁵): the bracket is sharp and holds in all six cases.
- One step in exact rationals. On the box's 99-point grid at τE_max = 25 the binary64 step's forward error is 4 u
  (u = 2⁻⁵³) in the 2-norm; at twenty times the step (τE_max = 509), 22 u; on 49 points, 3 u and 16 u. The counted
  budget (2n + 96)u is 294 u and 194 u. The exact rational step keeps the norm exactly in all four cases.
- Davisson and Germer: λ(54 eV) = 1.6690 Å, first order 50.92°, 0.40σ from 50°; λ(65 eV) = 1.5212 Å, 45.03°, 0.45σ
  from 44°, with σ = 4°/√3. The run's figures are reproduced.
- Tunnelling: k₀dx = 0.512 on the coarse grid and 0.256 on the fine one, so the grid's kinetic energy at k₀ is low by
  (k₀dx)²/12 = 2.2 % and 0.55 %: the leading error Richardson's step removes is that large.

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep is
broken), gap (the result holds and is wider than it need be, or a piece the theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | schrodinger.py:5-14, 54-65 | (1 + iτH)ψⁿ⁺¹ = (1 − iτH)ψⁿ, τ = dt/2ħ, keeps the norm for Hermitian H (A14a.2) | holds as mathematics | U = (1 + iτH)⁻¹(1 − iτH) is the Cayley transform; the two factors commute and U†U = 1 (section 4.1). The exact rational step keeps the norm to the last digit in four runs. The floats are D1, D2 |
| H2 | grid.py:42-75 | H = −(ħ²/2m)d²/dx² + V with ψ = 0 one spacing past each end; the bands ħ²/(m dx²) + V_j and −ħ²/(2m dx²) (A14a.3) | holds as mathematics | the second difference with the walls is the real symmetric matrix of section 4.4, so H is Hermitian for real V; its eigenvectors are sin(nπ(j + 1)/(N + 1)) with the eigenvalues used above. Real V is not checked (D13) |
| H3 | schrodinger.py:25-51 | the Thomas sweep needs no pivoting: every pivot is nonzero | holds | the k-th pivot is det(A_k)/det(A_{k−1}) with A_k = I + iτH_k, H_k the leading block of H, Hermitian; its eigenvalues 1 + iτλ have modulus at least 1, so no leading minor vanishes. The forward error is measured (3 to 22 u) and not bounded (D2) |
| H4 | diffraction.py:19-45 | p = √(2mE), λ = h/p; the relativistic momentum shortens λ by at most E/(4mc²) (A14a.5) | holds | p²_rel = 2mE(1 + ε), ε = E/2mc², so λ_rel/λ = (1 + ε)^(−1/2) ≥ 1 − ε/2 (Bernoulli). Quantity arithmetic; the bound is not carried on λ (D8) |
| H5 | diffraction.py:48-53 | a beam's orders are Tier 11d's sin θ_m = mλ/d at de Broglie's λ | holds | the named law reused, called by name |
| H6 | wave_runs.py:186-189 | the inner potential bends the beam inside the crystal and leaves the surface grating's outside angle | holds | the potential step is uniform along the surface, so the component of momentum along it is kept, and the grating condition on that component is unchanged |
| H7 | wave_runs.py:238-249 | T = [1 + V₀² sinh²(κa)/(4E(V₀ − E))]⁻¹, κ = √(2m(V₀ − E))/ħ, for E < V₀ | holds as mathematics | Griffiths, Introduction to Quantum Mechanics, 2nd ed., eq. 2.169 and problem 2.33. Floats (D20) |
| H8 | wave_runs.py:252-280 | the packet average weights T by \|φ(k)\|² ∝ exp(−2σ₀²(k − k₀)²); the cut beyond ±6σ_k moves the average by at most erfc(6/√2) | holds as mathematics | φ of a Gaussian of spatial σ₀ has σ_k = 1/2σ₀. With A, W the truncated sums and a ≤ w the tail's, \|A/W − (A + a)/(W + w)\| = \|aW − Aw\|/(W(W + w)) ≤ w/(W + w), since 0 ≤ T ≤ 1. Every k in the window lies below the barrier (E ≤ 2.5 eV < 3 eV) |
| H9 | double_slit.py:23-27 | λ = h/p with p² = 2mE(1 + E/2mc²) | holds as mathematics | 5.3553 pm at 50 keV against 5.4847 pm without the correction. Floats (D7) |
| H10 | observables.py:28-40 | ⟨x⟩ and σ_x summed about the mean in two passes | holds as mathematics | the standard two-pass forms; floats (D3) |
| H11 | wave_runs.py:130-151 | the box's energy read from the overlap's phase | holds | the run equals (2ħ/dt) arctan(τλ) to 8 × 10⁻¹⁴ (section 1); each step's phase is 0.113 rad at most in the presets (D14 asks for the check) |
| D1 | schrodinger.py:36, 37, 39, 43, 45, 61, 62, 63, 64; grid.py:42-62; observables.py:17, 46; wave_runs.py:45, 136, 138, 148, 294, 297, 301-303 | every complex amplitude a type with a proven range (rule 4; `mathematics_advanced.md` 2.1) | defect | Python's `complex` throughout: the zeros of the sweep, the right side (1 − iτH)ψ, the bands iτ·off and 1 + iτ·diag, the Laplacian and H applied to complex lists, \|p\|² and `conjugate()` in the readings, `cmath.exp` for the moving packet, `cmath.phase` for the box. No component has a range or a dimension (m^(−1/2) in one dimension). The replacement: each amplitude a `Complex` disc; the state a `ComplexVector` whose float components carry one ℓ² error radius (section 4.2), the discs used for the residual and the readings |
| D2 | errors.py:1-36; schrodinger.py:68-85 | a step whose norm drifts past (2n + 96)u is refused (A14a.2) | defect | the budget is a count, labelled an estimate in its docstring, and used as a refusal threshold: a correct run can be refused and a wrong one passed. It omits the right side's roundings and the solve's dependence on τE_max (25 to 51 on the box). A proven bound exists and costs one banded product a step: the residual of the solve in disc arithmetic, with ‖(I + iτH)⁻¹‖₂ ≤ 1 (section 4.2); errors add across steps since U is unitary. The norm then has a proven range and the refusal goes |
| D3 | observables.py:15-46 | the norm, ⟨x⟩, σ_x and the overlap as integrals | defect | bare floats with no range and no unit. Each is a Riemann sum named an integral: for the grid's own state the sum is the discrete ℓ² norm the scheme keeps; as the integral of the continuous ψ it is a quadrature whose error is not stated (item 86). `require_unit_norm` uses a one-step budget as its tolerance |
| D4 | errors.py:17-38; wave_runs.py:83-94, 114-124, 322-343 | the truncation O(dt² + dx²) against the continuous equation as a model error (rule 7, item 72) | defect | no reading carries it. The runs carry Richardson's estimate, returned as a bare float with no label; "agrees" compares the extrapolated value with the fine run's error estimate, a tolerance for a different number, as a boolean on floats. The time error has a proven bound mode by mode, t dt²‖H³ψ‖/(12ħ³) (section 4.3); the space error is proven for the box (section 4.4) and reachable for the free Gaussian (G4) |
| D5 | grid.py:47-48; assumptions.py:47-59 | the walls (A14a.3) | defect | the walls reflect every wave that reaches them, and the continuous problem on the line has none; the part of ψ that reaches a wall is the boundary's model error, carried by no reading. A14a.3 is cited on the lines that set ψ = 0, which define the model and check nothing; the registry does not say that no check is possible. For the free packet the method of images gives a proven bound (section 4.6); for tunnelling the probability in the outer cells, read at each checkpoint, is the labelled estimate |
| D6 | constants.py:13-15; grid.py:61, 70; schrodinger.py:59; double_slit.py:18-27; wave_runs.py:33-34 | ħ and m_e with their ranges (rule 1; A14a.4) | defect | `HBAR.value`, `ELECTRON_MASS.value`, `PLANCK.value` and `SPEED_OF_LIGHT.value` strip the ranges: m_e's CODATA 2018 relative σ of 3.1 × 10⁻¹⁰ is dropped from every grid. CODATA 2022 gives 9.1093837139(28) × 10⁻³¹ kg, 1.4 × 10⁻⁹ above the 2018 value used (the record is Tier 11a's). A14a.4 calls ħ "exact": it is exact as a real number, and in the code a range from π's range and one division; the test's `radius < 1e-49` names no derivation |
| D7 | double_slit.py:1-39 | the double slit's wavelengths and intensity | defect | floats and `math.*` (R1, R6): a second de Broglie law beside `diffraction.wavelength`, and Tier 11d's two-slit intensity (A11.69) written again in floats where the named law exists in Tier 11d's interference module |
| D8 | diffraction.py:22-45; assumptions.py:73-87 | the non-relativistic λ as a truncation (item 72; A14a.5) | defect | `wavelength` returns h/√(2mE) without its model error; `wavelength_bound` computes E/(4mc²) and nothing attaches it. Nothing refuses where the expansion of (1 + ε)^(−1/2) breaks down (ε ≥ 1, E ≥ 2mc²). A14a.5's statement reads "kinetic energy E below c". The relativistic form is the law and the other its truncation; the code has them the other way round, in two modules |
| D9 | wave_runs.py:154-222 | Davisson and Germer's figures (rule 3; `docs/guides/data.md`) | defect | the figures are written in the run; no record in `simulation/datasets/` holds them. The voltages 54 V and 65 V enter as exact (`54.0 * ELECTRON_VOLT`): the paper prints no σ, so by `docs/guides/data.md` their σ is unknown, and zero is no reading of it. The spacing 2.15 Å takes a σ from its printed digits, which `docs/guides/data.md` excludes unless the source states its digits as its precision; it is √3/2 of s = 2.48 Å, whose own source fixes its precision. Its 3σ widening (±0.0087 Å) is wider than the half-unit it claims to represent. The row "d sin θ" is the angle again, formatted from floats into a measurement; it is no second test. The angle is held in degrees as `DIMENSIONLESS`, its unit lost |
| D10 | wave_runs.py:348-360; tier14a.md:165-178 | Tonomura et al. 1989 | defect | the voltage is "the brief's", and d and L are "illustrative, unverified": `docs/guides/data.md` leaves out an untraced number. The apparatus was an electron biprism, and the slits are a stand-in: the two-slit cos² holds for the biprism's two virtual sources, whose separation the paper's geometry fixes. No verdict in σ is given |
| D11 | wave_runs.py:370-420 | the build-up's agreement | defect | (χ² − dof)/√(2·dof) is a normal approximation to the χ² law with 39 degrees of freedom, unlabelled; the bin probabilities are 100-point midpoint sums with no error bound; the window, bins and seed are fixed choices with no derivation |
| D12 | grid.py:27-30, 55-56, 69-70; schrodinger.py:34-35, 80-84; observables.py:25-26; wave_runs.py:245-246 | each refusal names its id and goes through `enforce` (items 81, 88) | defect | the grid's spacing and size, the potential's length and the mass's sign, the bands' shape, and the closed form's E < V₀ raise without an id; `require_unit_norm` names A14a.1 and is called by no run (`evolve` checks the drift and leaves the start's norm unchecked); `StepBudgetError` names A14a.2 for an estimate (D2). None goes through `enforce` (not yet on `main`) |
| D13 | grid.py:52-75 | the potential is real (the proof of H1) | defect | complex V passes unchecked; the step then loses the norm and the first sign is `StepBudgetError`, naming the drift and leaving the cause unnamed. Section 4.2's bound holds for Im V ≤ 0 (an absorbing potential), so the error bound's check is Im V ≤ 0 and the norm's conservation is the law withdrawn when Im V ≠ 0 |
| D14 | wave_runs.py:147-148 | the phase per step is below π ("small by construction") | defect | unchecked: a step whose phase passes π is unwrapped wrongly with no refusal |
| D15 | tests/test_tier14a_schrodinger.py:63; test_tier14a_grid.py:26, 28, 36, 53; test_tier14a_presets.py:19-20, 31, 39, 47; test_tier14a_tunnelling.py:17; test_tier14a_davisson_germer.py:53 | every tolerance derived (rule 8) | defect | `1e-13`, `1e-12`, `rel=0.05`, `1e-49`, `abs=0.02`, `1e-11`, `1e-5`, `1e-9`: none names its derivation |
| D16 | grid.py:20-33, 50-75; schrodinger.py:54-85; observables.py | dimensions at every operation (rule 2) | defect | x₀, dx, V, m and dt are floats in metres, joules, kilograms and seconds; ψ carries no m^(−1/2); every reading returns a float. A potential in eV passes unrefused |
| D17 | grid.py; wave_runs.py:283-304 | the wave function on a grid as a function on the line (item 86) | defect | no assumption names the passage, and no run computes its criterion: the points per wavelength (k dx), the grid's top energy E_max = 2ħ²/(m dx²) against the state's energy content, and τE. The discrete kinetic energy is low by (k dx)²/12 (2.2 % at the tunnelling's coarse k₀); no reading carries it, and nothing refuses past k dx = π, where the grid aliases the wave |
| D18 | errors.py:29-38 (R5) | Richardson's extrapolation, one named function with its label | defect | defined in three modules (here, Tier 5's `long_run.py`, Tier 9's `stepping.py`); returns floats with no label; the asymptotic regime it assumes is checked in a test and on no run |
| D19 | wave_runs.py:283-345 | the tunnelling comparison | defect | the run's T is Richardson's estimate on two grids with no criterion check (D17); its error and the sum's error are added as floats into a boolean "agrees"; `# an estimate (A0.40)` cites the data convention for a numerical estimate |
| D20 | wave_runs.py:238-280 | the closed form and its packet average as ranges | defect | `math.sqrt`, `math.sinh`, `math.exp`, `math.erfc` on floats (R1); the trapezoid error is the difference of two sums, an estimate, where Euler–Maclaurin gives a proven bound (the integrand is analytic and of size e^(−18) at the cut) |
| G1 | the tier | one named FFT (`mathematics_advanced.md` 2.3) | gap | 14a uses no Fourier transform: the packet average is done analytically. Its first uses in 14a are the reference solution of the walled grid (a discrete sine transform: each mode advanced by its exact Cayley phase) and the momentum reading of a state (the transmitted packet's spectrum). Without them, 16a's private `dft` is 2.3's first user |
| G2 | schrodinger.py:25-51 | one named tridiagonal solve | gap | Tier 13a's Crank–Nicolson diffusion (`diffusion.py:82` on `main`, `operators_inventory.md`) has its own sweep; the tool's R5 misses it by name |
| G3 | wave_runs.py:106-151 | the box's levels with a proven model error | gap | the run equals the method's closed form, and E_run/E_n lies in [(1 − θ²/3)(1 − y²/3), 1] with θ = nπdx/2L, y = τλ (section 4.4): Richardson's estimate can go from the box |
| G4 | wave_runs.py:37-103 | the free packet's space error proven | gap | the sampled Gaussian's lattice Fourier transform is a periodised Gaussian (Poisson summation); mode by mode the discrete kinetic energy is low by at most (k dx)²/12 of itself, and the time error is section 4.3's: a proven bound replaces Richardson's for the free packet |
| G5 | diffraction.py:17 | the electronvolt as one named constant | gap | `ELECTRON_VOLT` is defined here from e, exact; it belongs beside the elementary charge in Tier 11a's units |
| G6 | the tier | presets and the sandbox | gap | none of the runs is a Scene preset (the lesson states it); the sweep's other layers wait for them |

### The tool's findings

`tools/rigor_audit.py scan --ref HEAD` gives 27 rows for `engine/tier14a_waves_of_matter` and 29 for
`simulation/wave_runs.py`. Ruled: 52 defects, 4 false positives.

Engine, R1 (20): diffraction.py:31 and 45, false positives (Quantity arithmetic: a quotient of quantities and a scaling
by the exact 0.5, H4). Defects: double_slit.py:20 (twice), 27 (twice), 33, 34 (D7); errors.py:38 (D18); grid.py:75
(D1, D16); observables.py:40 (D3); schrodinger.py:36, 37, 39, 43, 45, 61, 62, 63, 64 (D1).

Engine, R4 (5): A14a.1 to A14a.5, defects. A14a.1's refusal exists and no run calls it (D12); A14a.2's refuses by an
estimate (D2); A14a.3 is a model choice with no check possible, which its entry does not say, and its model error is
missing (D5); A14a.4 is a constant with no check possible and its ranges are dropped (D6); A14a.5 refuses nothing (D8).

Engine, R5 (1): `richardson` in three modules, defect (D18). R6 (1): `two_slit_intensity`'s `distance` a float, defect
(D7, D16).

Simulation, R1 (25), all defects: 39, 45 (twice), 136 (twice), 137 (D1, D3, D4); 191, 203, 204, 205 (twice), 206 (D9:
the σ of a maximum is `measured(kind="maximum")`'s job, and the derived row goes); 247, 248, 249, 264, 272, 275, 279
(twice), 280 (D20); 291, 294, 296 (D1, D19); 419 (D11).

Simulation, R4 (4): 167 and 191, false positives (each cites A0.40 for σ = a/√3, the convention it states); 322 and
403, defects (a numerical estimate and a statistic labelled by a comment citing the data convention; each needs the
labelled-estimate type, D18, D11).

The tool misses: the `.value` reads of ħ and m (D6), `abs(p) ** 2` and `conjugate()` on `complex` (D1),
`cmath.phase` (D1, D14), the drift threshold `norm_budget` used as a refusal (D2), and Tier 13a's second tridiagonal
sweep (G2).

## 3. Dimensions, vector notation and named laws

The engine's quantities stop at the constants: `diffraction.py` alone works on `Quantity` (H4, H5). Everything on the
grid is a bare float or `complex` (D1, D16). One dimension has no vector notation to keep; the state is a vector in
the theory (a member of ℂⁿ with the inner product dx Σ conj(a)b), and the code holds it as a list. The laws: de
Broglie's appears twice (D7, D8), the two-slit intensity twice (D7), Richardson's three times (D18), the tridiagonal
solve twice (G2); Schrödinger's equation, the Cayley step, the transmission and the packet's spreading are each one
function. The packet's width σ(t) = σ₀√(1 + (ħt/2mσ₀²)²) (`wave_runs.py:37-39`) is a closed form in the simulation
layer; it is a law and belongs in the engine.

## 4. The proofs the sprints rest on

### 4.1 The Cayley step is unitary (H1)

For H Hermitian, A = I + iτH and B = I − iτH = A† commute (both are polynomials in H) and A is invertible, since
‖Ax‖‖x‖ ≥ Re⟨x, Ax⟩ = ‖x‖². With B = A†, U = A⁻¹A† gives U†U = A(A†)⁻¹A⁻¹A† = A(AA†)⁻¹A†, and since
AA† = A†A = I + τ²H², this is A(A†A)⁻¹A† = AA⁻¹(A†)⁻¹A† = I. On an eigenvector of H with eigenvalue λ, U acts as
(1 − iy)/(1 + iy) = e^(−2i arctan y), y = τλ.

### 4.2 The solve's proven error, for any step (D2, D13)

Let H̃ be the float bands taken as an exact real symmetric matrix, A = I + iτ̃H̃ with τ̃ the float τ, and
b = (I − iτ̃H̃)ψ̂ worked in disc arithmetic, so the exact b lies in the computed discs. For the computed x̂:

    x − x̂ = A⁻¹(b − Ax̂),   ‖A⁻¹‖₂ ≤ 1,

since ‖Ay‖ ≥ Re⟨y, Ay⟩/‖y‖ = ‖y‖ for every y. So ‖x − x̂‖₂ ≤ ‖b − Ax̂‖₂, the residual's 2-norm, whose upper end the
disc arithmetic gives. No condition number enters. The same argument holds when Im V ≤ 0 (the Hermitian part of A is
then I + τW with W ≥ 0), and fails for Im V > 0. Across steps, with r_k the distance of the computed state from the
exact discrete one, r_{k+1} ≤ ‖U‖r_k + ε_k = r_k + ε_k, ε_k the k-th residual bound, so the norm of the computed
state lies within r_k of the start's, proven. The exact rational runs of section 1 show ε of a few u.

The bands' own ranges (ħ, m, dx, V) make the true H = H̃ + E, E real symmetric with entries bounded by those ranges.
U − Ũ = 2[(I + iτH)⁻¹ − (I + iτH̃)⁻¹] = 2(I + iτH)⁻¹ iτ(H̃ − H)(I + iτH̃)⁻¹, so ‖U − Ũ‖ ≤ 2τ‖E‖₂, and over N steps
t‖E‖₂/ħ, with ‖E‖₂ at most E's largest absolute row sum.

### 4.3 The time error against exp(−iHt/ħ) (D4)

On an eigenvector, exact evolution turns the phase by 2y per step and the Cayley step by 2 arctan y. Since
y − y³/3 ≤ arctan y ≤ y for y ≥ 0, the difference is at most 2y³/3 per step, and |e^(ia) − e^(ib)| ≤ |a − b|. Over
N = t/dt steps, by the spectral theorem,

    ‖(Uᴺ − e^(−iHt/ħ))ψ‖ ≤ (t/dt)(2/3)(dt/2ħ)³‖H³ψ‖ = t dt²‖H³ψ‖/(12ħ³).

‖H³ψ‖ is the same at every step in exact arithmetic (H commutes with U) and is computed once, in disc arithmetic.

### 4.4 The box's levels (G3)

The walled second difference has eigenvalues (2ħ²/m dx²) sin²θ, θ = nπ/2(N + 1) = nπdx/2L, and E_n = (2ħ²/m dx²)θ².
From sin θ ≥ θ − θ³/6, sin²θ/θ² ≥ (1 − θ²/6)² ≥ 1 − θ²/3; from 4.3, arctan y/y ≥ 1 − y²/3. So the run's
E_run = (2ħ/dt) arctan y obeys

    (1 − θ²/3)(1 − y²/3) E_n ≤ E_run ≤ E_n,

a proven model error of both discretisations at once; θ²/3 = (nπdx/L)²/12 is the lesson's space error.

### 4.5 The non-relativistic wavelength (D8)

λ_rel = λ(1 + ε)^(−1/2), ε = E/2mc²; 0 ≤ 1 − (1 + ε)^(−1/2) ≤ ε/2 for ε ≥ 0. The first omitted term of the binomial
series is ε/2 and the series converges for ε < 1, so the model error is E/(4mc²) and the refusal stands at E ≥ 2mc².

### 4.6 The walls (D5)

For a free packet on [−L, L] with ψ = 0 at ±L, the continuous solution is the free one summed over its images,
ψ_box(x, t) = Σ_k (−1)^k ψ_free((−1)^k x + 2kL, t), so ψ_box − ψ_free on the interval is the sum of the images' values,
each a Gaussian whose centre lies at least 2L − |x₀| away; its sup is bounded by a geometric sum of Gaussian tails,
proven for the free packet's run. With a barrier no image form exists, and the probability in the outer cells is the
labelled estimate.

## 5. The other layers

The lesson (`docs/tier_notes/tier14a.md`) states the budget as an estimate (lines 86-96) and reports
Richardson's figures; it needs the proven bounds of section 4 once they land, the passage from grid to line (D17), and
Tonomura's geometry from the paper (D10). There is no preset, no guide page for the tier's hardest part (the Cayley
step and its error), and no book chapter yet; the dataset records of D9 and D10 do not exist.

## 6. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes, with a test that would have caught the defect, landing on
`wip/rigor-tier14a` (to merge with 14a after the sweep). Line numbers are those of dbc1a522. Each refusal is written as
`enforce("A14a.n", holds, message, Error, lift=KIND)` of `creative_mode.md` section 1; until `enforcement.py` lands on
`main`, a sprint writes the same check as a raise naming the id with an `# enforce: KIND` comment, so the routing
sprint converts it line for line. The mathematics comes first (2.1, then 2.2, then 2.3), each a logged re-opening of
14a with its commit in the format of CLAUDE.md rule 6, its failing test first, in 14a's vocabulary.

### Sprint 1: the complex disc, its sums and products (D1; `mathematics_advanced.md` 2.1)

`engine/tier14a_waves_of_matter/complex_disc.py`: a `ComplexDisc(centre_re, centre_im, radius, dimension)`, the radius
rounded up; +, −, × by Gargantini and Henrici (1972), radius |a|s + |b|r + rs for (a, r)·(b, s), plus the centre's
roundings counted (γ₂ on each part of the product, rounded up); the conjugate; |z|² as a `Quantity` range. Test, written
first: the norm dx Σ|ψ_j|² of a 301-point Gaussian, taken in discs, is a range holding the 60-digit `decimal` value; and
200 random products hold the exact `Fraction` products.

### Sprint 2: the disc's quotient and phase factor (D1, 2.1)

÷ by the inverse disc (c̄/(|c|² − r²), r/(|c|² − r²)), refusing a divisor disc that holds 0 with `enforce("A14a.7",
..., ZeroDivisionError, lift=HELD)` (a new id, "a complex quotient's divisor excludes 0"); `expi(θ)` from Tier 0's sin
and cos ranges; the modulus as a range. Test: 1/(1 + iy) for 100 y holds the exact quotient; a disc about 0 is refused
naming A14a.7.

### Sprint 3: the state, `ComplexVector` (D1, D3, 2.2)

`ComplexVector(components, radius, dx, dimension)`: float components (the fast twin) and one ℓ² error radius, the
inner product dx Σ conj(a)b as a disc, the norm as a range widened by the radius (section 4.2), scaling, the dimension
m^(−1/2). Test: a state with radius r has a norm range holding every norm within r of it.

### Sprint 4: the operator, `HermitianTridiagonal` (D1, D13, 2.2; item 91)

Bands as `Quantity` ranges from ħ, m, dx and V; `apply` to a `ComplexVector` in disc arithmetic; the float bands H̃ and
the bound ‖E‖₂ of section 4.2; V real checked with `enforce("A14a.2", ..., ValueError, lift=PRECONDITION)` (lifting it
withdraws the norm's conservation), Im V ≤ 0 checked with `lift=HELD` (the error bound needs it). Where Tier 7's matrix
type (item 91) is on `main` first, this sprint builds on it. Test: H applied to the box's sine holds λ times the sine;
a potential with Im V > 0 is refused.

### Sprint 5: the named solve with its proven error (D2, G2, section 4.2)

`solve_shifted(operator, tau, rhs)` replaces `thomas_solve`: the float sweep, then the residual b − Ax̂ in discs, its
ℓ² upper end the returned error bound, ‖A⁻¹‖ ≤ 1 cited in the docstring with section 4.2. Tier 13a's sweep is listed
for the Tier 13a fixes to call it. Test: one step on 99 points at τE_max = 25 and 509 lies within the bound of the
exact rational step (section 1's script, kept as the test's reference).

### Sprint 6: the step and the evolution carry the radius (D2, D12)

`crank_nicolson_step` on the types returns the state with radius r + ε + 2τ‖E‖₂‖ψ‖; `evolve` carries it;
`norm_budget`, `OPERATIONS_PER_POINT` and `StepBudgetError` go; A14a.2's entry says the norm's range is proven. Test:
2000 steps of the well's packet hold norm 1 in their proven range, and the range's width grows at most linearly.

### Sprint 7: the named FFT with its bound (G1, `mathematics_advanced.md` 2.3)

`fft(vector)` radix 2 on `ComplexVector`, its error bound the γ bound of Higham, Accuracy and Stability of Numerical
Algorithms, 2nd ed., Theorem 24.2 (the twiddles' error included), returned as the vector's radius; the discrete sine
transform through it. Test: a 64-point transform of random discs holds the exact rational DFT; the inverse returns the
start within the bound.

### Sprint 8: the walled grid's reference solution (G1, G4, D4)

The discrete sine transform of the start, each mode advanced by its Cayley phase (an `expi` disc), transformed back:
the method's exact answer with a proven range. Test: the free packet's run after 1000 steps lies within the sum of the
two radii of this reference.

### Sprint 9: the time error on every reading (D4, section 4.3)

`time_error(operator, psi, t, dt)` = t dt²‖H³ψ‖/(12ħ³), a labelled model error of the time discretisation, carried
beside each reading's range. Test: on the box's third level the bound holds the gap between (2ħ/dt) arctan y and
λ dt/ħ times the steps.

### Sprint 10: the box's levels proven (G3, section 4.4)

`box_levels` returns E_run as a range, E_n as a range, and the proven model error bracket; Richardson goes from the box.
Test: all six cases of section 1 lie in the bracket, and the bracket's width falls as dx² and dt².

### Sprint 11: the grid as a function on the line (D17, item 86)

Register A14a.6, "A wave function on a grid stands for a function on the line": its criterion k dx for the state's
largest wavenumber of weight (from Sprint 8's transform), E_max against the energy content, and τE; its model error the
kinetic energy's (k dx)²/12 of itself, proven per mode; refused at k dx ≥ π with `enforce("A14a.6", ...,
lift=PRECONDITION)`. Test: a packet with k₀dx = 3.3 is refused naming A14a.6; the tunnelling coarse run carries 2.2 %.

### Sprint 12: the walls' model error (D5, A14a.3, section 4.6)

A14a.3's entry says the wall is a model choice and no check is possible; `wall_error` gives the images' bound for a free
packet and, for other runs, the probability in the outer ten cells at each checkpoint, labelled an estimate. Test: the
free packet's wall error at 2t_s is below 10⁻¹⁰ and the tunnelling's is read and nonzero.

### Sprint 13: one Richardson, labelled (D18, D19)

One `richardson` in the engine's mathematics (Tier 5's `long_run.py`, re-opened, or the module the Tier 5 audit names),
returning the labelled estimate of the A0.27 form, its label naming the order; three runs check the observed order on
the run itself. Tier 9's and 14a's copies call it. Test: three runs with gaps in the ratio 4 pass, a ratio of 2 is
labelled outside the asymptotic regime.

### Sprint 14: the readings on the types (D3, D14)

`norm_squared`, `mean_position`, `spread` and `overlap` take a `ComplexVector` and return ranges and discs with units;
the Riemann sum's passage to the integral named in the docstring with its criterion; `_box_energy` refuses a step's
phase whose range reaches π with `enforce("A14a.2", ..., lift=HELD)`. Test: the spread of the free packet at t = 0 holds
σ₀ within its proven range.

### Sprint 15: the refusals with ids, then `enforce` (D12)

Ids on every raise of D12, with kinds: the grid's spacing and size `INPUT` (A14a.3); the mass's sign `HELD` (a division
by it); the bands' shape `HELD`; A14a.1's start norm `INPUT`, called by `evolve` on its start; the closed form's E < V₀
`PRECONDITION`. Test: each message names its id; `evolve` with a start of norm two raises naming A14a.1.

### Sprint 16: ħ and m with their ranges (D6, A14a.4)

Every `.value` read of ħ, m, h and c in 14a goes; the grid takes `Quantity` constants and the bands carry their ranges
(Sprint 4); A14a.4's statement: h exact by the SI of 2019, ħ = h/2π exact as a real and held as a range, m_e from Tier
11a's record (CODATA 2022 once the Tier 11a audit's sprint lands). Test: the bands' diagonal range holds ħ²/(m dx²)
for m at both ends of its range.

### Sprint 17: de Broglie's law, one function with its model error (D7, D8, A14a.5)

`wavelength(E, mass, relativistic=True)` the law, the non-relativistic form its truncation carrying E/(4mc²) as a
labelled model error, refused at E ≥ 2mc² with `enforce("A14a.5", ..., lift=PRECONDITION)`; `double_slit.py`'s float
copies go, and its intensity calls Tier 11d's named law. A14a.5's statement corrected. Test: at 50 keV the truncation's
range plus its model error holds the relativistic λ; 1.1 MeV is refused naming A14a.5.

### Sprint 18: Davisson and Germer's record (D9)

`simulation/datasets/davisson_germer.py`: the Table I beams (voltage, azimuth, colatitude), Table II's voltage sweep,
s = 2.48 Å with its source, the 0 to 4° offsets (p. 730) as a maximum, each with page and convention; the voltage's σ
by decision 6; the angle in degrees as an angle unit; the derived "d sin θ" row removed. The preset reads the record.
Test: every figure of the comparison is read from the record, and the verdicts stay at 0.40σ and 0.45σ.

### Sprint 19: Tonomura's record (D10)

Read Tonomura et al., Am. J. Phys. 57, 117 (1989): record the accelerating voltage, the biprism's virtual-source
separation (or its filament voltage and geometry) and the fringe spacing with their least counts in
`simulation/datasets/tonomura.py`; the run takes the biprism as two virtual sources and compares the fringe spacing in
σ; the illustrative world stays as its own preset, labelled, with no comparison. Test: the run's fringe spacing is set
beside the recorded one with a verdict.

### Sprint 20: the build-up's statistics (D11)

The χ² tail probability by the regularised incomplete gamma function (a named function with its series' remainder),
read in σ by the inverse normal; the bin probabilities by a quadrature with a proven bound (the intensity's second
derivative bounded on the window); the window and bin count derived from the fringe spacing. Test: the tail probability
of χ² = 43.8 on 39 degrees of freedom holds the 30-digit value.

### Sprint 21: the closed form and its packet average as ranges (D20, H7, H8)

`transmission` on `Quantity` with Tier 0's sinh and sqrt; the packet average with Euler–Maclaurin's proven remainder and
the tail bound erfc(6/√2) as a proven upper bound; the comparison sets the run's labelled estimate beside the closed
form's range, the model errors of D17 and Sprint 12 combined. Test: the average's range holds the 30-digit average.

### Sprint 22: the tests' tolerances derived (D15)

Each tolerance of D15 replaced by the bound it stands for (the solve's residual bound, the second difference's θ²/3,
the box bracket, the record's σ), or a comment naming its derivation. Test: `tools/rigor_audit.py` reports no R2 row for
the 14a tests.

### Sprint 23: dimensions at entry (D16, G5)

`Grid` takes x₀ and dx in metres, the potential in joules, the mass in kilograms and dt in seconds, each through
`require`; `ELECTRON_VOLT` moves to Tier 11a's units as one named constant; the packet's width law moves to the
engine. Test: a potential in eV-as-float or a dx in nanometres-as-float is refused with the dimension named.

## 7. For the owner

The tier's physics is right: the Cayley step, the bands with their walls, the pivots' existence, de Broglie's law and
its relativistic bound, the inner potential's argument, the barrier's transmission and its packet average, and the
verdicts on Davisson and Germer (0.40σ and 0.45σ). The defects are of rigour: Python's `complex` everywhere (D1), a
counted estimate used as a refusal (D2), the truncation and the walls without model errors (D4, D5), the constants'
ranges dropped (D6), measured figures outside dataset records and untraced figures in the double slit (D9, D10), and
refusals without ids (D12). The box shows what the fixes give: its run equals the method's closed form, and the proven
bracket of section 4.4 replaces Richardson's estimate there. Under the standing rule of 2026-10-15 the coordinator
decides each question; each is written as a decision with its recommendation.

1. Where the disc type lives and its name. Options: (a) a new `ComplexDisc` in 14a, as `mathematics_advanced.md` 2.1
   places it, Tier 11d's rectangular `Complex` kept and mapped later where a test shows the gain; (b) Tier 11d's
   `Complex` re-opened as a disc. Recommended: (a). Discs keep their size under the phase rotations a wave makes, and
   11d's tier is closed; two names avoid two classes called `Complex`.
2. How the state's range is carried. Options: (a) every component a disc through the Thomas sweep, which wraps (the
   radii grow with τE_max, 25 to 51 on the box); (b) float components with one ℓ² radius, proven by the residual and
   ‖A⁻¹‖ ≤ 1 (section 4.2). Recommended: (b): proven, about three times the step's cost, no condition number.
3. The operator type before Tier 7's matrix (item 91). Options: (a) build `HermitianTridiagonal` in 14a now and fold it
   into 2.2's `Operator` with Tier 7's matrix; (b) wait for Tier 7's matrix. Recommended: (a), built on Tier 7's type if
   it is on `main` when Sprint 4 runs.
4. The FFT in 14a. Options: (a) build 2.3 in 14a, used by the reference solution and the momentum readings (Sprints 7
   and 8); (b) leave 2.3 to 16a, its first user as the code stands. Recommended: (a): 14a gains a proven reference for
   every run and the momentum view the lesson lacks.
5. The free packet's space error. Options: (a) Richardson, labelled; (b) proven by Poisson summation mode by mode
   (G4). Recommended: (b) for the free packet and the box; the labelled estimate with the criterion of A14a.6 for the
   barrier, where no closed form of the discrete problem exists.
6. Davisson and Germer's voltages carry no printed σ. Options: (a) σ unknown, verdict undecided; (b) the voltmeter's
   resolution, if the paper states it; (c) the scatter of Table II about de Broglie's law, which is circular and
   excluded. Recommended: (b) after reading the paper for it; until then (a) for the voltage, with the angle's verdict
   shown beside it labelled "the voltage's σ unknown".
7. Tonomura's figures. Recommended: read the paper and record its geometry (Sprint 19); keep an illustrative world as
   its own preset, labelled, with no comparison.
8. The grid's refusal (A14a.6). `docs/guides/data.md` refuses where the expansion breaks down. The dispersion series
   1 − (k dx)²/12 + (k dx)⁴/360 − ... keeps decreasing past k dx = π, and the grid aliases at π. Recommended: refuse at
   k dx ≥ π, carry the model error below it, creative mode recording a run past it.
9. The kinds of 14a's refusals (Sprint 15). Recommended: real V `PRECONDITION` (lifting withdraws the norm's
   conservation; absorbing and emitting potentials become bends), Im V ≤ 0 `HELD` (the error bound needs it), the
   start's norm `INPUT`, the grid's shape `INPUT`, the mass's sign and the divisor disc `HELD`.

## 8. The merge into `main` (2026-10-16, owner item 110)

`wip/tier14a-tunnel` and this audit merged into `main` by the branch gate of item 110. Done at the merge: D9, Davisson
and Germer's angles, grating constant and voltages in the record `DAVISSON_GERMER_1927`
(`simulation/datasets/electron_waves.py`), read by `davisson_germer_1927`; D10 in part, Tonomura's 50 kV in the record
`TONOMURA_1989` as an UNVERIFIED statement, and the slit geometry labelled illustrative in the run's result; every run's
result carries the label `ESTIMATE` (the figures computed in floats and `complex`, rule 1 as item 110 words it); the
free packet's declared error carries its sums' rounding, n u of the width, an estimate, so that its test passes at
t = 0, where the branch's own test failed (Richardson's spread there is 1.7 × 10⁻²⁵ m, the gap 7 × 10⁻²⁵ m).

Open, as sprints on `main` for the rear's rounds, by kind (`consolidation.md`): kind 1 and 2, D1 (the complex disc),
D2, D3, D4, D5, D6, D8, D11, D12 to D14, D16, D17, D19, D20; D10's reading of Tonomura's geometry; kind 3, D7, D15, D18
and the gaps. The decisions of section 7 stand as recommended.

