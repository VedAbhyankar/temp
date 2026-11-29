# Tier 14b's atom: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tiers 14a to 14e). It audits what branch `wip/tier14b` at 38c6183b adds beyond `wip/tier14a` (`git diff
origin/wip/tier14a...origin/wip/tier14b`): `physics/quantum/atom/` (`radial.py`, `balmer.py`, `constants.py`,
`assumptions.py`), `simulation/datasets/hydrogen_lines.py` with its saved NIST file, the 14b rows of
`docs/notes/ASSUMPTIONS.md` and `simulation/readings.py`, the three `tests/test_tier14b_*.py` modules and
`docs/notes/tier_notes/tier14b.md`. `Quantity` belongs to the Tier 0 audit, `Complex` and the operator types to the Tier
14a audit (`docs/project/plans/mathematics_advanced.md` 2.1 and 2.2).

The diff also carries Tier 14a work that is not on `wip/tier14a`: `physics/quantum/waves/double_slit.py`,
`tests/test_tier14a_double_slit.py`, `tests/test_tier14a_tunnelling.py`, the tunnelling and double-slit runs of
`simulation/wave_runs.py` and their sections of `docs/notes/tier_notes/tier14a.md` (commits c4bbd43a to dbc1a522). They
belong to the Tier 14a audit and are not audited here (G9).

Line numbers are those of 38c6183b. The runs are one scratch script: the shooting eigenvalue at four grid steps
against the exact −1/(2n²), the same with the first Numerov step corrected, the levels and brackets `eigenvalue`
returns for n = 2 to 5, and the Balmer residuals against NIST's standard uncertainties.

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked whether its refusals raise with an assumption id on the line of the
check, through one named `enforce` (owner items 81 and 88, `docs/project/plans/creative_mode.md` section 1); whether each
comparison decides by the ranges (item 76) and what it does with an undecided branch (item 89); whether it carries
dimensions; whether the law it computes is a named function; whether a truncated model carries its model error
(`docs/guides/data.md`, "A model's own error", item 72), the quantum levels' passage to the classical continuum above all
(item 86); whether each measured figure is a dataset record with source and uncertainty, read by the code, with its
verdict in σ (3σ agree, 5σ disagree); and whether each tolerance names its derivation.

The runs:

- The ground state's eigenvalue error, run − (−1/2) hartree, at h = 0.02, 0.01, 0.005 and 0.0025 bohr (r_max = 60):
  1.306e-4, 3.300e-5, 8.291e-6, 2.078e-6. The ratios are 3.96, 3.98, 3.99: the method converges at order 2. Level 2
  gives 1.633e-5, 4.125e-6, 1.036e-6, 2.598e-7, the same ratios.
- The same with the first Numerov step's missing term restored (D1): −1.489e-9, −9.854e-11, −6.412e-12, −5.913e-13,
  ratios 15.1 and 15.4 before the bisection's 1e-13 floor: order 4, and at h = 0.005 an error 1300 times smaller.
  Level 2: −1.49e-11 and −1.35e-12 at the two coarse steps.
- `eigenvalue(n)` for n = 2 to 5: the run's level lies above −1/(2n²) by 2.60e-7, 7.70e-8, 3.25e-8 and 1.66e-8 hartree,
  each within its declared error (7.8e-7, 2.3e-7, 9.7e-8, 5.0e-8). The returned bracket of level 2 is
  (−0.12499999999999956, −0.11999999999999955): the exact −0.125 lies 4.4e-16 below its lower end. Level 5's,
  (−0.019999999999999515, −0.014999999999999514), misses −0.02 by 4.9e-16 (D2).
- The Balmer residuals, run minus NIST in air wavenumbers: H-alpha −0.2564, H-beta −0.1762, H-gamma −0.2547 cm⁻¹.
  NIST's standard uncertainties, Δλ/λ²: 0.0697, 0.2116 and 0.0318 cm⁻¹. Without a model error the residuals read
  −3.7σ, −0.8σ and −8.0σ: H-gamma would disagree at 5σ. With the exact Schrödinger levels the residuals are
  −0.2163, −0.1263 and −0.2013 cm⁻¹: the grid's error is 0.040 to 0.053 cm⁻¹ of each.
- `tests/test_tier14b_atom.py`, `test_tier14b_balmer.py`, `test_tier14b_assumptions.py` and
  `tests/test_architecture.py`: 22 passed in 11 s.

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken), gap (the result holds and is wider than it need be, or a piece the theory or the brief asks for is
missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | radial.py:1-12 | u'' = (−2/r − 2ε)u for u = rR, l = 0, in atomic units | holds | the radial equation of −½∇² − 1/r with the centrifugal term at l = 0 (Griffiths, *Introduction to Quantum Mechanics*, 2nd ed., section 4.2) |
| H2 | radial.py:10-12, 55 | the start u = r − r² + (1 − ε)r³/3, error O(h⁴) | holds | u = Σc_k r^k in u'' = −2u/r − 2εu gives 2c₂ = −2, 6c₃ = −2c₂ − 2ε, 12c₄ = −2c₃ − 2εc₂, so c₄ = (4ε − 1)/18 is the first omitted coefficient |
| H3 | radial.py:58-64 for j ≥ 2; 77-81 | the Numerov recursion | holds for j ≥ 2 | u_{j+1} − 2u_j + u_{j−1} = (h²/12)(g_{j+1} + 10g_j + g_{j−1}), g = fu = u'', rearranged; local error −h⁶u⁽⁶⁾/240. g = u'' is a power series in r (u is), so the 1/r of f does not spoil the local error. The step j = 1 is D1 |
| H4 | radial.py:90-99, 106-122 | the level is the node count plus one (Sturm) | holds for the discrete problem, given c_j > 0 | with c_j = 1 − af_j and w_j = c_ju_j the recursion is w_{j+1} = 2(d_j/c_j)w_j − w_{j−1}, d_j = 1 + 5af_j: a symmetric three-term recurrence with unit off-diagonal, to which discrete Sturm theory applies, and sign w = sign u while c_j > 0. d/c rises in f with derivative 6a/(1 − af)² > 0, and f falls in ε, so the diagonal is monotone and the node count rises with ε. c_j > 0 is checked nowhere (D2) |
| H5 | balmer.py:51-65 | μ/m_e = 1/(1 + m_e/m_p); R_M = R_∞μ/m_e; 1/λ_vac = 2R_M(ε_n − ε_2) | holds | the reduced mass replaces m_e in the two-body Hamiltonian of the relative coordinate; R_∞ = E_h/(2hc), so a hartree difference is 2R_∞ in wavenumber |
| H6 | constants.py:13-16; balmer.py:74-83 | Edlén's index of standard air, σ in μm⁻¹; σ_air = nσ_vac | holds | Edlén, Metrologia 2, 71 (1966), the dispersion formula's coefficients as printed; λ_air = λ_vac/n |
| H7 | balmer.py:29-40 | the components of each line n → 2 lie from 0.071 cm⁻¹ below to 0.456 cm⁻¹ above the Schrödinger line | holds as physics | Dirac's E_nj = E_n − α²R_M/n³ (1/(j + ½) − 3/(4n)) with α²R_M = 5.84 cm⁻¹: 0.456 and 0.091 at n = 2, 0.162, 0.054, 0.018 at n = 3; per line, over the allowed components, H-alpha [−0.071, 0.402], H-beta [0.017, 0.428], H-gamma [0.052, 0.440] cm⁻¹; the Lamb shift of 2S₁/₂, 1057.8 MHz = 0.035 cm⁻¹, inside. The decision on it is D5 |
| H8 | simulation/datasets/hydrogen_lines.py; files/nist_asd_h_lines_2026-10-12.tsv | the three observed air wavelengths with their standard uncertainties | holds | ASD 5.12 cited with authors, version, query and retrieval date; the file saved; the help page's "one standard deviation" quoted; 656.279(3), 486.135(5), 434.0472(6) nm match the saved rows |
| H9 | physics/quantum/atom/*.py | no tier imports a later tier | holds | `tier14b_atom` imports Tier 0 and itself; `tests/test_architecture.py` passes |
| H10 | assumptions.py:17-31 | v/c = α/n; the n = 2, j = ½ level's correction 5α²/16 of it, 0.456 cm⁻¹ | holds as physics | α²/n²(n/(j + ½) − ¾) at n = 2, j = ½ is 5α²/16; times R_M/4 = 27 420 cm⁻¹ gives 0.456. The gate is D4 |
| H11 | radial.py, balmer.py | complex amplitudes | holds, none needed | the l = 0 bound states solve a real equation with real boundary values, so each is real up to a constant phase; `Complex` enters with the Zeeman states and time evolution (G1) |
| D1 | radial.py:59, 62 | the Numerov recursion from the origin, global error O(h⁴) | defect | at j = 1 the recursion needs u₀ − ag₀ with g₀ = lim f u = u''(0) = −2, so the term is 2a = h²/6; the code sets `f_prev = 0.0` and `earlier = 0`, a first-step error of h²/6 against u₂ ≈ 2h. The method converges at order 2 (runs: ratios 3.96 to 3.99), not 4; restored, order 4 and 1300 times smaller at h = 0.005. The notes' "declared errors exceed the true errors by a factor of about 3" is order 2's signature, 2² − 1 = 3. The docstring (line 9) and the notes (line 28) state O(h⁴) |
| D2 | radial.py:14-19, 106-135, 159-169; tier14b.md:32-43 | a bracket proven by the intermediate value theorem holds each eigenvalue | defect | (a) the bracket holds the root of the discrete problem at h = H with a wall at r_max, and `value` is the root at H/2: neither is the eigenvalue of the radial equation on [0, ∞); (b) the signs are float signs of u_N with no rounding bound; (c) u_N is no polynomial in ε (each step divides by 1 − af_{j+1}): it is rational, continuous where every c_j > 0, unchecked; (d) the bracket returned is the scan's interval of width 0.005, and the bisection's final interval is dropped; (e) run: the exact −0.125 and −0.02 lie outside the returned brackets of levels 2 and 5. `Eigen.bracket` is named as a proof and is none |
| D3 | radial.py:37-47, 159-169 | the level's declared error | defect | `width_fine + abs(fine − coarse)` is an estimate, labelled in the notes and unlabelled in the type: `Eigen.value` and `Eigen.error` are bare floats with no estimate label and no unit. Under order 4 the finer run's error is about the difference over 15; the proven enclosure is in reach (section 4.1) |
| D4 | radial.py:34, 138-146; assumptions.py:17-31 | the non-relativistic electron (A14b.1) | defect | the gate refuses α/n > 0.01, which no level n ≥ 1 reaches (α/n ≤ 0.0073): the check is vacuous, and its test passes n = 0.5, no level. 1 % is a fixed percentage threshold, which `docs/guides/data.md` excludes as a refusal rule. The model error is carried on no level: the first omitted term is the relativistic and spin–orbit correction, α²/n²(n/(j + ½) − ¾) of the level, 1.33e-5 (α²/4) at n = 1 and 5α²/16 = 1.66e-5 at n = 2 (item 72). The expansion is in (Zα)²; at Z = 1 it never breaks down, so no refusal is due |
| D5 | balmer.py:40, 68-71; test_tier14b_balmer.py:15 | each residual within the fine structure (A14b.3) | defect | `abs(residual) < 0.5` on nominal floats: a fixed threshold, symmetric while the shift is one-sided (H7), deaf to NIST's σ (H-beta's 0.21 cm⁻¹ is 42 % of the bound) and to the run's error; no verdict in σ. Under `docs/guides/data.md` the model error is the size of the first omitted term per line (0.402, 0.428, 0.440 cm⁻¹, H7) combined in quadrature with σ: −0.63σ, −0.37σ, −0.58σ, all agreeing. Without it H-gamma reads −8.0σ |
| D6 | balmer.py:42-48; constants.py:6-11 | the measured figures as dataset records read by the code | defect | NIST's wavelengths are written again in the engine, and `BALMER_AIR` is read by no code; E_h, R_∞, m_p/m_e and α are bare floats with their σ in comments, from CODATA 2018. CODATA 2022 gives R_∞ = 10 973 731.568 157(12) m⁻¹, m_p/m_e = 1836.152 673 426(32), α = 7.297 352 5643(11) × 10⁻³, E_h = 27.211 386 245 981(30) eV (the Tier 11c audit's D18 asks the same of μ₀). The comparison with data belongs in the simulation, which can read the record |
| D7 | balmer.py:97 | the residual carries the run's error | defect | `values = {n: levels[n].value ...}` drops every level's error; the wavenumber, the air conversion and the residual are bare floats in m⁻¹ and cm⁻¹ |
| D8 | radial.py:29, 35, 149-156, 163-164 | the truncation at r_max (A14b.4) | defect | (a) the check takes the exact −1/(2n²) in place of the run's level; (b) e^(−2κr_max) leaves out the polynomial factor of u² ~ r^(2n)e^(−2r/n) (250¹⁰ ≈ 1e24 at n = 5), and the notes give no relation between the tail and the level's shift; (c) a wall at r_max raises every eigenvalue (domain monotonicity, by the min–max principle), a proven one-sided bound left unused; (d) `TAIL_LIMIT = 1e-9` names no derivation; (e) `math.exp` and `** 0.5` carry no error bound; (f) the comment at 163, "2 n² / \|eps\| ~ 4 n²", is wrong: the l = 0 turning point is 1/\|ε\| = 2n² |
| D9 | radial.py:120, 122, 144-146, 155-156 | each refusal names its assumption and goes through one named check (items 81, 88) | defect | A14b.1 and A14b.4 raise `ValueError` directly; the scan's two raises name no id. `SCAN_HIGH = −0.015` caps the levels at n = 5, a limit registered nowhere: `eigenvalue(6)` is refused with no id |
| D10 | radial.py:28-35; test_tier14b_atom.py:33, 39, 45, 51 | each tolerance derived | defect | `H`, `R_MAX`, `SCAN_STEP`, `BISECT_WIDTH`, `TAIL_LIMIT` and `NON_RELATIVISTIC_SPEED` name no derivation (rule 8); the tests compare with 13.6 eV, a rounded figure (R_∞hc = 13.605 693 eV), within 0.01 eV, and ⟨r⟩ within 1e-3, neither derived |
| D11 | radial.py:172-183 | ⟨r⟩ of the ground state | defect | a bare float with no error; the trapezoid sum's error and the matching's error uncounted; `r_match = 5` fixed for every level, so a level with a node near 5 bohr divides by a value near zero, unchecked. The run's 1.50016 against 1.5 is D1's error |
| D12 | balmer.py:61-65; assumptions.py:32-45, 60-73; docs/notes/ASSUMPTIONS.md:463-466 | the registry says where each assumption is checked, or why it cannot be | defect | A14b.2's enforcer, `vacuum_wavenumber`, applies the reduced mass and checks nothing; its entry should say no check is possible and carry the omitted term as model error (the proton's size shifts nS levels by (2/(3n³))(r_p/a₀)² hartree, about 3.4e-10 of the 1s level for r_p = 0.84 fm). A14b.1 and A14b.3 overlap (the relativistic correction is part of the fine structure) |
| D13 | radial.py:1-3; balmer.py:97-98; test_tier14b_atom.py:5 | the Balmer lines from l = 0 levels | defect | the code solves l = 0 alone and takes the line n → 2 from two s levels, while every allowed component changes l by one. It rests on the Coulomb problem's l-degeneracy (Pauli 1926, the Runge–Lenz vector), stated nowhere, registered nowhere, run nowhere; the test docstring writes the l(l + 1)/r² term the code lacks |
| D14 | docs/notes/tier_notes/tier14b.md:28-30, 39-51, 65, 74 | the notes agree with the code and the data | defect | line 65 says the ASD query was refused and the figures are the coordinator's, which the dataset (retrieved, file saved) contradicts; "verify the section number" stands for *Numerical Recipes*; the air conversion's difference is "2e-4 cm⁻¹, to verify" here and "under 4e-5 cm⁻¹" in the dataset (σ_vac × 1e-8 is 1.5e-4 cm⁻¹ at H-alpha); the O(h⁴) claim (D1). No walkthrough, explainer or guide page |
| D15 | physics/quantum/atom/*.py | dimensions | defect | every value a bare float in atomic units, m⁻¹, cm⁻¹ or nm; the conversions are literal factors (1e-2, 1e7, 1e9, `HARTREE_EV`) with no `Quantity` and no unit check |
| G1 | brief, `tier15_onward.md` line 38 | the Zeeman effect | gap | absent. The normal effect ΔE = μ_B B m_l on the l = 1 levels needs the m-states as `ComplexVector`s and the Hamiltonian as an `Operator` with its spectrum bounded (Weyl, Bauer–Fike): waits on the Tier 14a audit's sprints for `mathematics_advanced.md` 2.1 and 2.2. The anomalous effect needs spin (14c) |
| G2 | brief | helium by a variational estimate | gap | absent. Section 4.3 gives the Rayleigh–Ritz upper bound and what Temple's lower bound needs |
| G3 | brief | the Lyman series and helium's ionisation energy from NIST | gap | absent: no dataset record of Lyman-α (the ASD's 2 → 1 level difference, 82 259.158 cm⁻¹ for the centroid, is already in the saved file's E_i column) or of He I's ionisation energy |
| G4 | brief; CLAUDE.md, the simulation directives; item 69 | the simulation: a Scene, presets, sandbox controls, explainers, worlds | gap | none: no 14b code in `simulation/` beyond the dataset and the readings row. A family of presets (the ground state, the Balmer series against NIST, a sweep in n, the Zeeman splitting, the breakdown of A14b.1 at large Z, an alternate universe: a 1/r² or 1/r³ well with no lowest level, the classical spiral's fate) is unwritten |
| G5 | item 86 | quantum levels and the classical continuum at large n | gap | absent. Section 4.4 gives the criterion and the model error |
| G6 | radial.py:125-135 | the signs near the root | gap | the float sign of u_N is unreliable only where \|u_N\| is below the rounding of the run, which near the root is ~1e-16 of the growing solution's scale, far inside 1e-11 hartree: sound in practice, unproven. A recurrence in `Quantity` or a forward error bound makes each sign proven |
| G7 | `docs/notes/rigor/operators_inventory.md` | 14b's operators listed | gap | Numerov's stepper, another private bisection, a trapezoid sum and a private Richardson difference (beside 14a's `richardson`) are missing from the inventory |
| G8 | radial.py:50-82 | Numerov's method as a named function | gap | the stepper is written twice, outward and inward, inside the solve; one named `numerov(f, u0, u1, h, n)` serves both and 14a's later radial work |
| G9 | the branch | 14a work outside 14a's branch | gap | the double slit and tunnelling (engine, simulation, tests, notes) ride on `wip/tier14b` and are absent from `wip/tier14a`; merging 14b brings them unaudited unless the 14a audit takes them |

### Counts

11 holds, 15 defects, 9 gaps.

## 3. Dimensions, vector notation and named laws

The whole tier works in atomic units as bare floats (D15); the conversions to eV, m⁻¹, cm⁻¹ and nm are literal
factors. No vector enters: the radial problem is one-dimensional. Named laws: the radial equation is inline in
`outward` and `inward`; the reduced mass, the reduced Rydberg, Edlén's index and the air wavenumber are named
functions. Bohr's formula −1/(2n²) lives in a test helper and in no engine function; Dirac's formula, used in balmer.py's comment
to derive the bound, is named nowhere (section 4.2). The l-degeneracy the lines rest on is named nowhere (D13).

## 4. The proofs the sprints rest on

### 4.1 A proven enclosure of a level (D2, D3)

For a self-adjoint H and any trial ψ in its domain with ‖ψ‖ = 1, the interval [λ − η, λ + η], λ = ⟨ψ, Hψ⟩ and η =
‖Hψ − λψ‖, holds an eigenvalue (Weinstein 1934; Kato, J. Phys. Soc. Japan 4, 334, 1949). The
eigenvalue is the n-th when the interval lies between proven ends of its neighbours, which the node count of the
trial (Sturm, H4) and the interval of the next run supply. For the radial run: take ψ the Numerov solution at the
bisected ε, matched inward as `expectation_radius` does, interpolated by a piecewise quintic so that ψ'' exists;
compute λ and η² = ∫(−½ψ'' − ψ/r − λψ)² dr by a quadrature with a proven error (the integrand's derivatives are
bounded on each cell from the polynomial pieces), every operation in `Quantity`. Temple's inequality then tightens
the lower side: λ − η²/(μ − λ) ≤ E_n for a proven lower bound μ of the next level, and here μ is the next level's
own lower end. The Dirichlet wall at r_max only raises each level (min–max), so a run on [0, r_max] with the wall
gives a proven upper side without any tail argument (D8 c).

For hydrogen the levels are known in closed form; the enclosure checks the method, which helium and the Zeeman
matrix then use.

### 4.2 The non-relativistic levels' model error (D4, D5)

The first omitted term of the Schrödinger level E_n = −R_M hc/n² is Dirac's α²/n²(n/(j + ½) − ¾)E_n, computed: its
size per n is α²/n²(n − ¾)|E_n| at j = ½, the largest. A line's model error is the size of the computed shift
over its allowed components (H7). The next term, the Lamb shift, is of order α³ ln(1/α) and is inside the bound for
the Balmer lines (0.035 cm⁻¹). The expansion is in (Zα)²; it breaks down where (Zα)² nears 1, so a later Z
parameter is refused near Z = 1/α ≈ 137 by A14b.1, and nowhere at Z = 1.

### 4.3 Helium by Rayleigh–Ritz, and what lower bound is available (G2)

With the trial ψ = (Z³/π) e^(−Z(r₁ + r₂)), ⟨H⟩ = Z² − 4Z + (5/8)Z hartree, least at Z = 27/16, giving
E = −(27/16)² = −2.8477 hartree: an upper bound on the ground level of the infinitely heavy nucleus (Rayleigh–Ritz;
Griffiths, section 7.2). The integrals are closed forms, so the bound is a proven range from rational arithmetic.
Since He⁺'s ground level is exactly −2 hartree, the ionisation energy is at least −2 − (−2.8477) = 0.8477 hartree =
23.07 eV: a proven one-sided statement, to set beside NIST's measured 24.587 eV (the ASD's figure with its σ, to be
read into a record). The upper bound's distance from the measured level is the correlation energy, 0.056 hartree
(1.5 eV); its model error is a labelled estimate from a cited nonrelativistic calculation (Pekeris, Phys. Rev. 115,
1216 (1959); Drake's later values); the residual itself is excluded as a source. Temple's lower bound needs ⟨H²⟩ (the integrals of 1/r₁₂²
among them) and a proven lower bound on the second ¹S level of the same symmetry; the ionisation threshold −2 is no
such bound, since the 1s2s ¹S level lies below it (−2.146 hartree). The lower bound is therefore not available in
14b's reach and is labelled open, with Bazley's intermediate problems named as the route.

### 4.4 The correspondence at large n (G5, item 86)

The line n → n − 1 has angular frequency ω = (1/(n − 1)² − 1/n²)/2 = (2n − 1)/(2n²(n − 1)²) in atomic units, and the
classical Kepler orbit of energy −1/(2n²) has ω_cl = 1/n³. Their ratio is n(2n − 1)/(2(n − 1)²) = 1 + 3/(2n) +
O(1/n²). The criterion is n; the model error of the classical frequency is 3/(2n) of it, the first omitted term. A
preset sweeps n from 2 to 100 and shows the ratio and its bound; at n = 1 there is no classical neighbour and the
passage is refused.

## 5. The checks of each assumption

| id | where | how it is enforced | verdict |
|---|---|---|---|
| A14b.1 | radial.py:138-146 | α/n against 0.01 | vacuous for every level; a fixed threshold; no model error carried (D4) |
| A14b.2 | balmer.py:65 | the reduced mass applied after the solve | no check; the omitted size and recoil terms carried nowhere (D12) |
| A14b.3 | balmer.py:68-71 | \|residual\| < 0.5 cm⁻¹ | nominal floats, symmetric, no σ (D5) |
| A14b.4 | radial.py:149-156 | e^(−2κr_max) against 1e-9 | on the exact level, without the polynomial factor, underived limit (D8) |
| (none) | balmer.py:97-98 | l-degeneracy | unregistered (D13) |
| (none) | radial.py:31, 120-122 | levels up to 5 | unregistered, refusal without an id (D9) |

## 6. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes, with a test that would have caught the defect, and lands on
`wip/tier14b`. Each refusal is written `enforce("A14b.n", holds, message, ValueError, lift=KIND)` of
`creative_mode.md` section 1; until `enforcement.py` lands, a sprint writes the same check as a raise naming the id
with an `# enforce:` comment naming its kind. Sprints 1 to 10 need no new type; Sprints 11 to 14 wait on the Tier 14a
audit's sprints for `Complex` and the operator types (`mathematics_advanced.md` 2.1, 2.2), and Sprint 6 on the
dataset convention the Tier 11a audit sets for CODATA.

### Sprint 1: the first Numerov step (D1)

In `radial.py`, `outward`: at j = 1 use `earlier = 2.0 * a` (u₀ − ag₀, g₀ = u''(0) = −2, from the Frobenius series),
with a comment citing it. Test, `tests/test_tier14b_atom.py`: the ground state's error at h = 0.01 and h = 0.005 has
ratio above 12 (order 4); the docstring's O(h⁴) then stands. Rerun the notes' table.

### Sprint 2: Numerov as one named function (G8)

`numerov(f, first, second, h, count)` in `radial.py`, returning the list; `outward` and `inward` call it. It checks
c_j = 1 − h²f_j/12 > 0 at every node, refusing with A14b.5 (new: the discrete Sturm condition, H4). Test: a step h
with c_j ≤ 0 is refused naming A14b.5.

### Sprint 3: the bracket as a statement about the discrete problem (D2 a, c, d)

`Eigen.bracket` becomes the bisection's final interval at the finer step, named `discrete_bracket`, its docstring
saying it holds the root of the walled discrete problem; the docstring's "polynomial" becomes "rational, continuous
where every c_j > 0 (Sprint 2)". Test: the returned interval's width is at most `BISECT_WIDTH`.

### Sprint 4: the level's error labelled (D3, D10)

`Eigen.error` becomes a labelled estimate in Tier 14a's form (`errors.py`, A0.40), the difference divided by
2⁴ − 1 under Sprint 1's order and the order checked from a third run (ratio within 10 % of 16, else refused naming
A0.40). `H`, `BISECT_WIDTH` and `SCAN_STEP` get their derivations in comments (the bisection width below a tenth of
the grid's estimate; the scan step below half the smallest spacing of the levels scanned). Test: the label is an
estimate, and the order check refuses a run at h = 0.1.

### Sprint 5: the fine structure as model error, verdict in σ (D4, D5, item 72)

In `balmer.py`, `dirac_shift(n, j)` (Dirac's correction, a named law) and `line_model_error(upper)`: the size of the
largest shift over the allowed components of upper → 2. `comparisons` gives each line the model error and the run's
error; the verdict moves to the simulation (Sprint 6). `require_non_relativistic` becomes the (Zα)² expansion's
check, refusing only where successive terms stop decreasing; `NON_RELATIVISTIC_SPEED` goes. Test: H-alpha's model
error is 0.402 cm⁻¹ within 1e-3, and the gate passes n = 1.

### Sprint 6: the data read from records (D6, D7)

`BALMER_LINES` keeps names and upper levels; the wavelengths are read from `BALMER_AIR` by a reading in
`simulation/` (new `simulation/atom_runs.py`), which forms each residual with the run's error, NIST's σ and Sprint
5's model error, combined in quadrature, and states agree (3σ) or disagree (5σ). CODATA's four constants become a
dataset record (`simulation/datasets/codata.py`, or the record the Tier 11a audit sets), with the 2022 values if the
owner so decides (question 1). Test: H-gamma's verdict is agree and its z lies within 1σ.

### Sprint 7: A14b.4 on the run's level, with the wall's sign (D8)

`check_boundary` takes the run's ε and the level n, bounds the tail as r_max^(2n)e^(−2κr_max) with κ from the
level, the limit derived from the declared error (the tail must sit below a tenth of it); the comment at 163 becomes
"the turning point is 2n² bohr". The docstring states that the wall raises each level (min–max). Test: a wall at 30
bohr for n = 3 is refused naming A14b.4.

### Sprint 8: the refusals named (D9)

The scan's two raises name a new A14b.6 (levels scanned up to n = 5, SCAN_HIGH) and every 14b refusal goes through
the `enforce` form. Test: `eigenvalue(6)` is refused naming A14b.6.

### Sprint 9: the l-degeneracy registered and run (D13)

Add the centrifugal term l(l + 1)/r² to `numerov`'s f (with the start u ~ r^(l+1)), register A14b.7 (the Coulomb
levels are l-degenerate in the non-relativistic model; Pauli 1926), and check it on the line where the Balmer lines
take an s level for a p level. Test: the 2p and 2s levels agree within their declared errors.

### Sprint 10: the notes brought level with the code (D14, D12)

Line 65 rewritten from the dataset; the *Numerical Recipes* section read or the citation removed; one figure for the
air conversion's size; the O(h⁴) table rerun after Sprint 1; A14b.2's registry entry says no check is possible and
names the finite-size term. `python3 tools/style.py scan` at 0 hits.

### Sprint 11: a proven enclosure of the ground level (D2 b, e, D3; section 4.1; waits on 14a's types)

`enclose_level(eps, n)` computes λ and η from the matched trial in `Quantity` and returns [λ − η, λ + η], with
the wall's upper side. Test: the interval holds −1/2 and its width is below 1e-6 hartree.

### Sprint 12: helium's Rayleigh–Ritz bound (G2; section 4.3)

`physics/quantum/atom/helium.py`: `variational_energy(z)` as an exact rational, its least at 27/16, the ionisation
energy's lower bound; a dataset record of He I's ionisation energy from the ASD with σ. Test: the bound lies above
the measured level, and the ionisation bound below NIST's figure.

### Sprint 13: the Lyman series (G3)

A record of Lyman-α to Lyman-γ (vacuum wavelengths) from the ASD; the run's levels give them with Sprint 5's model
error. Test: each agrees within 3σ.

### Sprint 14: the normal Zeeman effect (G1; waits on 14a's `Operator`)

The l = 1 level in a field B as a 3 × 3 Hermitian `Operator`, its spectrum with Weyl bounds, the splitting μ_B B m_l.
Test: the three levels at B = 1 T are enclosed and spaced by μ_B B.

The simulation (G4) and the correspondence preset (G5, section 4.4) are larger than one sprint and are listed for
the owner below.

## 7. For the owner

1. CODATA 2018 or 2022 for R_∞, m_p/m_e, α and E_h (D6)? The shift is 3e-13 of R_∞ and 7e-10 of α, far below every
   σ here. Recommendation: 2022, in one shared record with the Tier 11a audit's μ₀, so every tier reads one edition.
2. The fine-structure model error as a symmetric standard uncertainty, although its sign is known (D5, section 4.2)?
   Recommendation: carry it as `docs/guides/data.md` says (the size of the first omitted term, in quadrature) now, and let
   Tier 16's Dirac levels replace it by the computed shift; the one-sided interval is stated beside it in the notes.
3. Proven enclosures of the levels by the residual bound (section 4.1), or labelled estimates until the operator types
   land? Recommendation: Sprints 1 to 4 now (the estimate, labelled and of the right order), Sprint 11 after 14a's
   types; the hydrogen levels are a check, and helium and the Zeeman matrix need the enclosure more.
4. Helium's lower bound: Temple's inequality needs a proven lower bound on the second ¹S level, beyond 14b's means
   (section 4.3). Recommendation: the Rayleigh–Ritz upper bound and the ionisation energy's lower bound in 14b, the
   lower side labelled open, Temple's bound taken up when 14e's fitted and many-body work arrives.
5. Half the brief is absent: the Zeeman effect, helium, the Lyman series, the simulation and presets, the
   correspondence at large n (G1 to G5). Recommendation: hold the merge of `wip/tier14b` until Sprints 1 to 10 land
   (the engine's claims corrected), then merge the hydrogen slice as 14b's first part with the notes saying what it
   leaves out, and give the rest as their own sprints, the simulation's family of presets on Haiku with an Opus review.
6. The 14a work riding on `wip/tier14b` (G9). Recommendation: move it onto `wip/tier14a` (cherry-pick c4bbd43a to
   dbc1a522) so the 14a audit covers it and 14b's merge carries 14b alone.

## 8. The merge into `main` (2026-10-16, owner item 110)

`prep/tier14b` (98d5484f: `wip/tier14b` and this audit on `main`) merged by the branch gate of item 110, reviewed by
the merge lane. Done at the merge, each a kind 1 or 2 finding (`consolidation.md`): D1, the first step's term 2h²/12
restored, so the method is of order 4 (the ground state's error −1.5 × 10⁻⁹ hartree at h = 0.02, −9.8 × 10⁻¹¹ at
h = 0.01, a ratio of 15.2), and at h = 0.005 the grid's error is below the bisection's width; D2, the scan's interval
no longer named a proof in the code or the notes; D3, `Eigen.estimate` labels the value and its error; D6 for the
lines, the engine's copy of NIST's wavelengths removed, the comparison taking them from the caller, which reads
`BALMER_AIR`; D7, each comparison row labelled; D14 in part, the notes' table and residuals rerun (−0.216, −0.126,
−0.201 cm⁻¹, the exact levels' to 0.001 cm⁻¹) and the ASD's record named.

Open, as sprints on `main`: D2's proven enclosure (section 4.1), D4, D5 (the verdict in σ with the model error), D6's
constants (CODATA 2022 records in Tier 0), D8 to D13, D14's remaining lines, D15, and the gaps.

