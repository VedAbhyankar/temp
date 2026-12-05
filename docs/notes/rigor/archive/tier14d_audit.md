# Tier 14d's quantum statistics: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tiers 14a to 14e). It audits the open branch `wip/tier14d` at 704c5752: `physics/quantum/statistics/` (`photons.py`,
`fermions.py`, `lane_emden.py`, `units.py`, `assumptions.py`), its two dataset records (`simulation/datasets/firas.py`,
`simulation/datasets/sirius_b.py`), its presets and explainers (`simulation/presets/tier14d_statistics.py`,
`BLACK_BODY_FIRAS.md`, `SIRIUS_B_DEGENERATE.md`), its tests and `docs/notes/tier_notes/tier14d.md`, against the tier's scope
in `docs/project/plans/tier15_onward.md` (row 14d: Bose and Fermi statistics, the black body, white dwarfs and Chandrasekhar's
limit, condensation; data COBE FIRAS's spectrum, Sirius B, Anderson et al. 1995).

`Quantity` belongs to the Tier 0 audit, the exponential and its kin to `docs/notes/rigor/elementary_functions_audit.md`,
Tier 10's `rk4` and `_simpson` to the operators inventory and the Tier 10 audit; they are cited here. Line numbers are
those of 704c5752.

The runs: one scratch script set every closed form of the tier beside an independent evaluation: Chandrasekhar's
closed form of the degenerate pressure (1935), the exact Lane–Emden solution for n = 1 (θ = sin ξ/ξ, ξ₁ = ω₁ = π),
the solver at three step sizes, the peak equation and Wien's equation solved by Newton's method in binary64, and the
tool `tools/rigor_audit.py` (from `main`) run with `scan --ref origin/wip/tier14d`. The tier's tests and
`tests/test_architecture.py` pass on the branch (43 passed).

## 1. The method

As in `docs/notes/rigor/tier12_audit.md`: an operation holds when its result encloses the exact result for every input in
the input ranges, with every rounding counted. Each operation was also asked whether its refusals raise with an
assumption id on the line of the check and go through one named `enforce` (owner items 81 and 88,
`docs/project/plans/creative_mode.md` section 1); whether it decides by ranges (item 76); whether it carries dimensions;
whether the law it computes is a named function; whether a truncated model carries its model error and is refused only
where its expansion breaks down (`docs/guides/data.md`, "A model's own error"; item 72); whether each passage from the
discrete to the continuous is named with its criterion and model error (item 86, `docs/project/plans/discrete_to_continuous.md`
rows "A sum over modes as an integral" and "Quantum levels as a classical continuum"); whether each measured figure
is read from a dataset record with source, least count and convention; and whether each tolerance names its derivation.

The verdict is one of three: holds (the enclosure is proven, or the mathematics is right and the operation clean),
defect (a rule of the sweep is broken), gap (the result holds and is wider than it need be, or a piece the theory or
the brief uses is missing).

The runs' results, used in the table:

- The peak root: 2.8214393721220787, equal in every printed digit to an independent Newton solve; radius 1.23e-14.
  The slope 1 − 3e^(−x) at 2.8 is 0.81757.
- Lane–Emden, n = 1: ξ₁ − π = −1.9e-13, ω₁ − π = 5.4e-13, against the returned error 7.3e-14 (7 times too small).
  n = 3: ξ₁ = 6.896848619378, ω₃ = 2.018235950967 at h = 1e-3, 5e-4 and 2.5e-4, agreeing to 3e-12 (the differences are
  rounding). n = 3/2: ξ₁ = 3.653753736219, ω = 2.714055120114, agreeing to 5e-11.
- Chandrasekhar's mass with μ_e = 2 and m_u: 1.4562976 M_☉, as the notes state; (√(3π)/2) ω₃ (ħc/G)^(3/2)/(μ_e m_u)²
  equals 4π ω₃ (K/πG)^(3/2) with the ultra-relativistic K, checked by algebra.
- Sirius B at its mean density (2.70e9 kg/m³ on the measured radius, n_e = 8.14e35 m⁻³): x = p_F/(m_e c) = 1.1153.
  Chandrasekhar's exact pressure is 0.734 of the non-relativistic formula there; the exact pressure is 0.938 of the
  uniform sphere's virial demand, where the lesson quotes the non-relativistic 1.28.
- The pressure by Simpson's rule (4000 panels) against the closed form: 1.1e-15 at x = 1.115, −8.8e-10 at x = 0.0119,
  −1.7e-15 at x = 554. The non-relativistic formula exceeds the exact pressure by 5.10e-5 at x = 0.0119 (the first
  omitted term, 5x²/14 = 5.10e-5); the ultra-relativistic formula exceeds it by 3.25e-6 at x = 554 (1/x² = 3.25e-6).
- The n = 3/2 radius for 1.018 M_☉: 0.0126865 R_☉, 99.75 σ above the measured radius on the radius's σ alone; the
  mass's σ, carried through R ∝ M^(−1/3), adds 4.57e-5 R_☉, and the combined distance is 70.8 σ.
- `degeneracy_pressure_nonrelativistic(n, temperature=-1e12)` returns 1.66e22 Pa: a negative temperature passes A14d.2.
- At 1e7 K, kT/E_F = 2.7e-3 (non-relativistic E_F); the relativistic kinetic Fermi energy is 0.498 m_e c², the
  non-relativistic 0.622 m_e c², 25 % high.
- The Planck quadrature: S − aT⁴ = 5.4239e-24 J/m³, the Richardson estimate 5.4241e-24 J/m³ (relative 1.3e-10).
- The notes' figures not computed by the engine, recomputed: σ = ac/4 = 5.6703744e-8 W m⁻² K⁻⁴; n_γ = 4.10718e8 m⁻³
  at 2.72548 K; mean photon energy π⁴/(30ζ(3)) kT = 2.70118 kT; Wien's x_λ = 4.965114231744 (root of
  5(1 − e^(−x)) = x) and b = hc/(k x_λ) = 2.8977719552e-3 m K.
- The cavity's mode spacing against kT, hc/(2LkT), for a cube of side 1 cm at 2.72548 K: 0.264.

## 2. The findings

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | photons.py:38-60 | the root x* of 3(1 − e^(−x)) = x, with radius (\|r\| + 1e-14)/0.81 | holds, except D2 and G5 | by the mean value theorem \|x − x*\| ≤ \|r\|/min\|f′\| on an interval holding both, and min\|3e^(−x) − 1\| on [2.8, 2.9] is 0.81757 > 0.81; the run's root is exact to every digit |
| H2 | photons.py:63-75 | ν_peak = x* kT/h and a = 8π⁵k⁴/(15h³c³), aT⁴, as Quantities | holds | Quantity arithmetic on SI 2019's exact h, k, c and π with its half-ulp radius; a = 7.565733e-16 J m⁻³ K⁻⁴ with radius 1.2e-30 |
| H3 | photons.py:78-84; test_tier14d_statistics.py:79-85 | 0 ≤ 1/(e^x − 1) − (1/x − 1/2) ≤ x/12 for x > 0 | holds as mathematics | the difference is L(x/2)/2 with Langevin's L(y) = coth y − 1/y, and 0 < L(y) < y/3 for y > 0 (coth y − 1/y = Σ 2y/(y² + π²k²) ≤ 2y Σ 1/(π²k²) = y/3); the run gives 0.99999 of x/12. The test's factor 1.01 is underived (D9) |
| H4 | fermions.py:1-36, 70-97 | p_F = ħ(3π²n)^(1/3); P_NR = (3π²)^(2/3)ħ²n^(5/3)/(5m_e) = (2/5)nE_F; P_UR = (3π²)^(1/3)ħcn^(4/3)/4 = n p_F c/4 | holds as mathematics | n = 2(4π/3)p_F³/h³; P = (8π/3h³)∫p³v dp with v = p/m_e and v = c; the floats are D1, the model errors D3 |
| H5 | fermions.py:100-114 | the degenerate pressure by Simpson's rule on (8π/3h³)∫p³v dp, v = pc²/E | holds as an estimate | agrees with Chandrasekhar's closed form to 1.1e-15 at x = 1.115; returns no error (D9) |
| H6 | lane_emden.py:1-73 | ξ₁ and ω_n by RK4 from the centre's series, the surface by bisection inside the last step | holds as an estimate | n = 1 exact within 5.4e-13; n = 3 and 3/2 converged to 3e-12 and 5e-11 under step halving; the error it returns is no bound (D8) |
| H7 | fermions.py:127-139 | M_Ch = 4π ω₃ (K_UR/πG)^(3/2) = (√(3π)/2) ω₃ (ħc/G)^(3/2)/(μ_e m_u)² | holds as mathematics | (K/πG)^(3/2) = √3 π (ħc/G)^(3/2)/(8π^(3/2) m²), times 4π ω₃; 1.4562976 M_☉ reproduced. Its model error is D3, its ranges D1 |
| H8 | fermions.py:142-155 | R = ξ₁α, α³ = 4π ω C³/M, C = 5K/(8πG), for n = 3/2 | holds as mathematics | M = 4πα³ρ_c ω with α² = (n + 1)Kρ_c^(1/n − 1)/(4πG) = Cρ_c^(−1/3) gives ρ_c = (C/α²)³ and α³ = 4πωC³/M. Its use past its expansion is D4 |
| H9 | fermions.py:117-124 | P = nkT; ⟨P⟩ = 3GM²/(20πR⁴) for a uniform sphere | holds as mathematics | 3V⟨P⟩ = \|Ω\| with Ω = −(3/5)GM²/R; the model error of the uniform sphere is D3 |
| H10 | simulation/datasets/firas.py; sirius_b.py | T = 2.72548 ± 0.00057 K (Fixsen 2009); M = 1.018 ± 0.011 M_☉, R = 0.008098 ± 0.000046 R_☉ (Bond et al. 2017) | holds, except D11 | records with source, DOI, the text read and the 1σ convention stated; the brief's unverified radius 0.00864 kept out of the record, with the search stated |
| H11 | photons.py:73-74; assumptions.py:11-22 | A14d.1 raises with its id on the line of its check, registered and tested | holds, except D7 | `if chemical_potential != 0.0:  # A14d.1` and the message names A14d.1; `test_a_nonzero_chemical_potential_is_refused_by_a14d_1` |
| H12 | physics/quantum/statistics/*.py | no tier imports a later tier | holds | imports from Tiers 0, 3, 5, 11a and 12 only; `tests/test_architecture.py` passes |
| D1 | photons.py:78-117; fermions.py:56-155; lane_emden.py; units.py:18-19 | every number a proven enclosure or a labelled estimate, with its dimension (rules 1, 2) | defect | the occupations, u(ν, T), the Rayleigh–Jeans density and energy, p_F, the four pressures, the virial demand, M_Ch, R, ξ₁, ω and both quadratures return bare floats with no unit; ω₃'s error is computed and discarded (`_, omega_3, _`); `SOLAR_MASS = SUN_GM.value / G.value` drops G's range (its relative σ 2.2e-5 enters M_Ch/M_☉ as G^(−1/2)); `HBAR` is a float whose rounding is unlabelled and whose comment says "exactly". Tool: 30 R1 and 2 R6 rows |
| D2 | photons.py:30-35, 84; fermions.py:61-64 | the exponential with a bound | defect | `math.exp` and `math.expm1` carry no error bound (elementary functions D5); H1's radius rests on a libm residual |
| D3 | photons.py:87-96; fermions.py:70-155 | each truncated model carries its model error (rule 7, item 72) | defect | none does. The Rayleigh–Jeans limit's first omitted term is −hν/2 per mode, relative x/2; the non-relativistic pressure's −(5/14)x² (run: 5.10e-5 at x = 0.0119); the ultra-relativistic's −1/x² (run: 3.25e-6 at x = 554); the zero temperature's Sommerfeld term (5π²/12)(kT/E_F)²; the uniform sphere's demand against a polytrope's, \|Ω\| = 3GM²/((5 − n)R), 1.43 times larger at n = 3/2 and 2.5 times at n = 3; Chandrasekhar's mass the ideal polytrope's, with the Coulomb lattice, general relativity's instability, neutronization, rotation and composition omitted (section 4.4) |
| D4 | fermions.py:142-155; presets/tier14d_statistics.py:83-92; SIRIUS_B_DEGENERATE.md:17, 32; tier14d.md section "Fermions" | the n = 3/2 radius set beside the measured radius, "99.8 σ away"; the degenerate pressure "1.28 times the demand" | defect | the non-relativistic pressure is the series of Chandrasekhar's P(x) in x², whose radius of convergence is 1 (the branch points of √(1 + x²) at x = ±i, section 4.1); at Sirius B's mean density x = 1.115 and more at the centre, so the expansion has broken down and `docs/guides/data.md` refuses it there. The evidence row passes the estimate as a Quantity of radius 0, so the mass's σ (4.6e-5 R_☉, as large as the measured σ) is dropped: 70.8 σ, not 99.8 σ, before any model error. The exact pressure gives 0.938 of the demand, not 1.28 |
| D5 | fermions.py:51-53, 72-97; assumptions.py:23-34 | A14d.2: zero-temperature degenerate electrons, the ions supplying the mass | defect | the refusal is a fixed share, kT/E_F ≥ 1e-2, which `docs/guides/data.md` excludes as a refusal rule; the comment "of order its square" omits the coefficient 5π²/12 = 4.1; E_F is the non-relativistic p_F²/2m_e where x ≈ 1.1 (25 % high); a negative temperature passes (run); the ultra-relativistic pressure, whose docstring names the check, has none; the half "the ions supply the mass" has no check and no statement of why none is possible |
| D6 | photons.py:1-16, 87-96; fermions.py:3-12; tier14d.md, "The trigger" | the passages from sums to integrals and from quantum levels to a continuum, named with criterion and model error (item 86) | defect | the mode count g(ν) = 8πν²/c³ and the Fermi sphere's n = 8πp_F³/(3h³) are the continuum limits of lattice counts; no assumption names either, no criterion is computed (the mode spacing against kT, hc/(2LkT); for the electrons h/(L p_F)), no model error is carried. A 1 cm cube at 2.725 K has hc/(2LkT) = 0.264, where Planck's integral is not the cavity's energy. The Rayleigh–Jeans line as the classical continuum of Planck's levels is row 42 of the plan, with criterion x = hν/kT; its relative error x/2 is D3 |
| D7 | fermions.py:59, 69, 132, 147; lane_emden.py:70; photons.py:76 | each refusal names its assumption and goes through `enforce` (items 81, 88; `rigor_sweep.md` section 4) | defect | six raises name no id (a temperature, a density, μ_e, a mass, a polytrope index, a frequency at or below zero); the two with ids (A14d.1, A14d.2) are bare `raise ValueError`, not `enforce` calls with a kind |
| D8 | lane_emden.py:1-73 | the integrator's error stated and carried | defect | (ω(h) − ω(h/2))/15 is Richardson's estimate of the coarse result's leading error, returned as the error of the fine one and under no proof; on the exact n = 1 case it is 7 times too small (run); ξ₁'s error is not returned; the step 1e-3, the bisection's `1e-17` (tool R2) and the series' "below 1e-15" (the series is even; its next term is n(8n − 5)ξ⁶/15120, 3.8e-21 at n = 3, ξ₀ = 1e-3) name no derivation on their lines; θ^(3/2) is not twice differentiable at θ = 0, so RK4's order drops in the last step for n = 3/2, unstated. A private RK4 duplicates Tier 10's `rk4` (tool R5) |
| D9 | photons.py:98-117; fermions.py:100-114; photons.py:49; test files | quadratures and tolerances derived | defect | two private Simpson sums duplicate Tier 10's `_simpson` (tool R5); the Planck one returns an estimate with no label as such, the Fermi one no error at all; Newton's stop `1e-15` (tool R2), the tests' `rel_tol=1e-3`, `1e-4`, `x/12 * 1.01`, `2e-5` and `1.455 < … < 1.457` are underived, where the first omitted terms of D3 give each (5.1e-5 and 3.3e-6 for the two pressure limits) |
| D10 | tier14d.md, "The trigger" and "The numbers"; BLACK_BODY_FIRAS.md:26; DATA.md (14d) | measured figures are records | defect | "the total energy density of the cosmic background measured by COBE FIRAS (4.17 × 10⁻¹⁴ J/m³)", "the Rayleigh–Jeans density is 5.6 times the measured one" and "the measured spectrum does not" speak of a measured spectrum and energy density that no record holds: 4.17e-14 J/m³ is aT⁴ at the measured T, and the 5.6 is Planck's law against Rayleigh–Jeans's at that T. No FIRAS spectral point is recorded, so no verdict on Planck's law is made anywhere in the tier |
| D11 | firas.py:19-22; sirius_b.py:39-50; units.py:19-20; presets/tier14d_statistics.py:39-40, 72 | records complete and read by the code (rule 3) | defect | FIRAS's `where` says "the fit's section and table were not read" while its note reads section 3.1 and figure 2 of v2 for the σ convention; Sirius B's radius σ is the fit's internal error, the systematic the paper notes unrecorded, so every σ distance from it is overstated; whether Bond et al. use IAU 2015's nominal R_☉ (the code's `SOLAR_RADIUS`) is unchecked; the core temperature 1e7 K and μ_e = 2 are figures in code (the first a model value with no source; the second derived from ¹²C and ¹⁶O, whose masses per electron, 2 u and 1.99936 u, are not read from a record); `4 * 3.141592653589793` in place of π (tool R3) |
| D12 | tier14d.md, "Stefan–Boltzmann", "Wien's peak", "The numbers" | the lesson's numbers are the engine's | defect | σ = 5.670374e-8, n_γ = 4.107e8 m⁻³ and 2.7012 kT (both through ζ(3)) and Wien's b are written in the notes and computed nowhere in the engine; b is called "CODATA value as recalled; unchecked" though it follows exactly from h, c, k and the root of 5(1 − e^(−x)) = x (run: 2.8977719552e-3 m K); Euler's ζ(4) = π⁴/90 and the exchange of sum and integral (monotone convergence) are used without proof |
| D13 | tier14d.md, "Fermions", "Bose's counting" | historical statements sourced | defect | "the often-quoted 1.44 … the choice of mass unit, and not rounding, sets the third figure": the mass per electron of a carbon and oxygen core is A u/Z, 2 u for ¹²C, so m_H is not an alternative unit but a wrong mass for this core, and the 1.44 of the literature comes from Chandrasekhar's own coefficient with the constants of his day, unread here; Bose's derivation is attributed to his paper while its text is stated as not read |
| G1 | (none) | Bose–Einstein condensation and its temperature (the brief, `tier15_onward.md` row 14d) | gap | no massive Bose gas, no T_c = (2πħ²/mk)(n/ζ(3/2))^(2/3), no trap form T_c = ħω̄(N/ζ(3))^(1/3)/k, no condensate fraction, no record of Anderson et al. (1995) |
| G2 | (none) | the Bose and Fermi integrals, ζ(s) and the polylogarithm Li_s(z) with proven remainders | gap | `elementary_functions_audit.md` has Γ (S23) and no ζ or Li_s; the tier uses ζ(4) through π⁴/90 and ζ(3) in the notes; the finite-temperature Fermi gas and the condensation need g_s(z) = Li_s(z) and F_j(η) = −Li_(j+1)(−e^η) |
| G3 | (none) | COBE FIRAS's spectrum and Anderson et al. 1995 as records | gap | the brief names the spectrum; the record holds the temperature alone (D10). Fixsen et al. 1996 (ApJ 473, 576) print the 43 points with their σ |
| G4 | presets/tier14d_statistics.py | presets as worlds (item 69) | gap | two calculator presets, each a body at rest for one second; no spectrum drawn, no sweep in T or in the cavity's size, no breakdown preset (the small cold cavity; a white dwarf past x = 1), no alternate universe (fermionic photons, bosonic electrons, a space of four axes with u ∝ T⁵) |
| G5 | photons.py:56-57 | the peak root's docstring | gap | the docstring divides by 0.82, which exceeds the true minimum slope 0.81757 and would not hold; the code divides by 0.81, which does. That x lies in [2.8, 2.9] is true and unchecked |
| G6 | units.py:16-18 | HBAR | gap | the binary64 of h/2π, correctly rounded in the run, held as a float; a Quantity with its half-ulp would carry it |
| G7 | tools/rigor_audit.py:66 (main) | the tool reads Tier 14d's ids | gap | `ASSUMPTION_ID = re.compile(r"\bA\d+\.\d+\b")` does not match A14d.1, so its two R4 rows ("no enforcing citation") are false and every lettered tier (14a to 17d) is misread; `operators_inventory.md` has no 14d rows (RK4, two Simpson sums, Newton, Richardson) |
| G8 | origin/wip/tier19: physics/quantum/statistics/{fermions,units,assumptions}.py | one Lane–Emden, one copy of 14d | gap | Tier 19's `structure.py` imports `solve_lane_emden` from 14d, so the solver is not duplicated; the Tier 19 branch carries an older copy of three 14d files with m_H for the mass per electron (13 lines differ), which conflicts with this branch at merge and states the opposite physics |

### The tool's findings

`tools/rigor_audit.py scan --ref origin/wip/tier14d` gives 56 rows that name Tier 14d's files: R1 30 (bare floats,
D1), R2 2 (photons.py:49, lane_emden.py:56; D8, D9), R3 10 (of which 120.0, 30.0, 15.0 twice and 20.0 are exact
coefficients of the series, Richardson's factor and the virial theorem, false as figures; 60.0 is the quadrature's
cut, derived in its docstring; 700.0, 0.81, 6.957e8 and the literal π are real, D2, G5, D11), R4 5 (two false by G7;
three cite A11.2 and A5.2 on lines that check nothing, comments that belong in the registry's references, D1), R5 7
(the RK4 and Simpson duplicates, D8, D9), R6 2 (D1).

## 3. Scope against the brief

The branch builds the photon gas (Bose's occupation, Planck's law, its peak, aT⁴) and the zero-temperature Fermi gas
in a white dwarf (Chandrasekhar's limit, the n = 3/2 radius). It lacks the condensation (G1), the Bose and Fermi
integrals and ζ as functions (G2), the FIRAS spectrum and Anderson's record (G3), and the finite-temperature Fermi gas
beyond its occupation function. The tier is a first slice of its scope. Its lesson names the spectrum and the
relativistic star as open work and is silent on the condensation.

## 4. The proofs the sprints rest on

### 4.1 The degenerate pressure and where its limits break down (D3, D4)

With x = p_F/(m_e c), the integral (8π/3h³)∫₀^(p_F) p⁴c²/E dp evaluates in closed form (Chandrasekhar, MNRAS 95, 207,
1935):

  P(x) = (π m_e⁴ c⁵ / 3h³) [x(2x² − 3)√(1 + x²) + 3 asinh x].

Its expansion at small x is P_NR (1 − (5/14)x² + O(x⁴)); at large x, P_UR (1 − 1/x² + O(x⁻⁴ ln x)). The bracket is
analytic except at the branch points of √(1 + x²) and asinh x, x = ±i, so the series in x² converges for x < 1 and
diverges for x > 1: the non-relativistic expansion breaks down at p_F = m_e c, and `docs/guides/data.md`'s refusal belongs
there, with the first omitted term (5/14)x² as the model error below it. The large-x series converges for x > 1; the
ultra-relativistic form's model error is 1/x² and its expansion breaks down at x = 1 from above. The closed form needs
asinh with a range (`elementary_functions_audit.md`, the hyperbolic family) and for small x the cancellation of its
two terms (both of order x³ cancel to order x⁵) is avoided by the series with its alternating remainder.

### 4.2 The sum over modes (D6, item 86)

The energy of a cubic cavity of side L is the sum over the lattice of positive triples, two polarisations each (with
the modes having one zero index carrying one), of hν/(e^(hν/kT) − 1) with ν = c|n|/(2L). Replacing the sum by the
integral gives aT⁴V. The criterion is ε = hc/(2LkT), the mode spacing over kT. The model error is computable without a
theorem: the sum itself converges (terms fall as e^(−ε|n|)), so the sum over |n| ≤ N plus a proven tail bound (the
tail is below the integral of the occupation over the shell beyond N − √3, a closed form in incomplete gamma) gives a
proven range of the cavity's energy, and the difference from aT⁴V is the model error, carried beside the integral. The
smooth part of the difference is Weyl's expansion of the mode count, whose leading correction for the electromagnetic
field in a conducting box is a term of lower order in L (Baltes and Hilf, "Spectra of Finite Systems", 1976, to be
read before its coefficient is quoted); the sum computes it without the source. The Fermi sphere's count is the same
passage with criterion h/(L p_F), and its first correction the surface term of the lattice count. One-dimensional sums
(ζ below) carry Euler–Maclaurin's remainder, proven.

### 4.3 ζ(s), the polylogarithm and the condensation (G1, G2)

For s > 1: ζ(s) = Σ_(m≤N) m^(−s) + N^(1−s)/(s − 1) − N^(−s)/2 + s N^(−s−1)/12 − R, with Euler–Maclaurin's remainder
0 < R < s(s + 1)(s + 2) N^(−s−3)/720 (the derivatives of m^(−s) alternate in sign and decrease, so the remainder is
bounded by the first omitted term). With N = 20 this gives ζ(3/2), ζ(3), ζ(5/2) to better than 1e-8 relative, and the
outward-rounded sum a proven range. For |z| ≤ 1, Li_s(z) = Σ z^m/m^s; for 0 < z < 1 the tail after M terms is below
z^(M+1)/((M + 1)^s (1 − z)); for −1 ≤ z < 0 the series alternates and the tail is below the first omitted term. The
Bose integral of index s is Γ(s) Li_s(z) and the Fermi integral −Γ(s) Li_s(−e^η); for e^η > 1 the Fermi integral
needs its inversion formula (integer s) or a proven quadrature (half-integer s), a sprint of its own. The ideal uniform
Bose gas condenses where n λ³ = ζ(3/2), λ = h/√(2πmkT); the ideal gas in a harmonic trap where N = ζ(3)(kT/ħω̄)³. Both
are thermodynamic limits (item 86): the finite-N shift of T_c and the interaction shift are the model errors, each a
sourced estimate (to be read for Anderson's conditions before a verdict).

### 4.4 Chandrasekhar's mass's model error (D3)

M_Ch is the mass of the n = 3 polytrope of an ideal, zero-temperature, ultra-relativistic electron gas in Newtonian
gravity. The omitted physics, each lowering the maximum mass of a cold carbon and oxygen star: the electrons' finite
x at any finite central density (the full P(x) of 4.1 gives a maximum mass approached only as ρ_c → ∞); the
electrostatic energy of the ion lattice (Salpeter, ApJ 134, 669, 1961; Hamada and Salpeter, ApJ 134, 683, 1961);
general relativity's instability at finite density; inverse beta decay (neutronization) above its threshold density;
and rotation and magnetic fields, which raise it. Item 72 asks for a sourced estimate where the next term is not
computed: the sprint reads Hamada and Salpeter's maximum mass for carbon and states its difference from 1.4563 M_☉
as M_Ch's model error, labelled; no figure is quoted here before it is read. Sirius B's mass is a measurement and M_Ch
a bound, so the comparison is an inequality between ranges, decided by them (item 76); a σ distance from a bound is
no verdict, as the explainer already says.

## 5. The simulation's checks

A14d.1 and A14d.2 are enforced in the engine only; the presets compute closed forms and run no check of their own.
The sandbox shows neither failing condition (CLAUDE.md, "failing conditions shown in the simulation"): a preset at a
temperature where A14d.2 refuses, or with a chemical potential, is a breakdown preset (G4).

## 6. The fix sprints, in order

Each lands on `wip/tier14d`, 5 to 10 minutes, with a test that would have caught its defect. Refusals are written in
the `enforce(id, holds, message, error, lift=kind)` form once `creative_mode.md` C1 is on main; until then the id is
on the line and the kind in its comment.

### Sprint 1: the ids and kinds of every refusal (D5, D7)

Register A14d.3, "a state of the gas has positive temperature, density and mass", and route the six unnamed raises to
it, kind `HELD` (each law divides by the quantity or takes its fractional power); A14d.1 kind `PRECONDITION` (lifted, a
Bose gas with a conserved number and μ < 0, which G1 builds); A14d.2 kind `PRECONDITION`. A negative temperature is
refused; `degeneracy_pressure_ultrarelativistic` takes the temperature and checks it. Test: each raise's message names
its id; `temperature=-1e12` raises A14d.3.

### Sprint 2: A14d.2 by its first omitted term (D5, D3)

Replace the fixed 1e-2 by the Sommerfeld term (5π²/12)(kT/E_F)² carried as the pressure's model error, with E_F the
relativistic kinetic energy √(p_F²c² + m_e²c⁴) − m_e c²; refuse where the expansion breaks down (the second Sommerfeld
term larger than the first; the criterion derived in the docstring). State in the registry that "the ions supply the
mass" is a definition of ρ, checked by the composition record of Sprint 12. Test: at 1e7 K the model error is
4.1 × (2.7e-3)² relative; at kT = E_F the call refuses.

### Sprint 3: Chandrasekhar's pressure as the named law (D3, D4, section 4.1)

`degeneracy_pressure(n)` by the closed form, on Quantities, with the series below a stated x; the two limits keep their
names and return their first omitted terms (5/14)x² and 1/x² as model errors; the non-relativistic form refuses at
x ≥ 1 (its expansion breaks down, A14d.2's new clause). Test: the closed form against the quadrature to the
quadrature's bound; P_NR at Sirius B's mean density (x = 1.115) refuses.

### Sprint 4: the quadratures named and bounded (D9)

Both Simpson sums go through Tier 10's `_simpson` (or the named integral of Tier 5's calculus sprints when it lands),
each with Simpson's bound (b − a)h⁴ max|f⁗|/180 or its result labelled an estimate; the Fermi quadrature returns its
error; Newton's stop derived (the step below the radius it gives). Test: the Fermi quadrature returns an error, and
the closed form lies within it.

### Sprint 5: Lane–Emden's error carried (D8)

On Tier 10's `rk4`; the error of the fine result from the three-level Richardson table (or labelled as Richardson's
estimate with the factor stated), ξ₁'s error returned, the step and the bisection's stop derived on their lines, the
order drop at θ = 0 for non-integer n stated. Test: for n = 1 the returned ranges hold π for both ξ₁ and ω₁ (today the
error 7.3e-14 misses ω₁'s 5.4e-13).

### Sprint 6: M_Ch and R as Quantities (D1)

ω₃'s range, G's, m_u's and the solar mass's (GM_☉'s range over G's, as a Quantity) carried into M_Ch and the n = 3/2
radius; HBAR a Quantity (G6). Test: M_Ch's range holds 1.4562976 M_☉ and its width is G's share.

### Sprint 7: the white dwarf with the full pressure (D4)

Chandrasekhar's equation of hydrostatic equilibrium with P(x) of Sprint 3, integrated from a central density by the
named RK4 with its error, giving the mass–radius relation; Sirius B's radius predicted from its mass with the mass's σ
propagated; the verdict in σ with the measured σ and the model error (Sprint 8) in quadrature. The n = 3/2 row stays
in the preset as the failure shown, refused for a verdict past x = 1. Test: the predicted radius for 1.018 M_☉ lies
below the n = 3/2 one, and the evidence row carries a nonzero range.

### Sprint 8: the model errors of the star (D3, section 4.4)

Read Salpeter (1961) and Hamada and Salpeter (1961); record the Coulomb correction's size at Sirius B's density and
the carbon star's maximum mass as sourced estimates; carry the first as Sprint 7's model error and the second beside
M_Ch, labelled. The virial demand states its uniform-sphere model and the polytropic factor 3/(5 − n). Test: M_Ch's
reading carries a model error with a source.

### Sprint 9: the sum over modes (D6, section 4.2)

Register A14d.4, "the modes of a cavity, or the electrons' states, counted as a continuum", with criterion
hc/(2LkT) (h/(L p_F) for electrons); `cavity_energy(L, T)` by the direct mode sum with its proven tail; the difference
from aT⁴V carried as the integral's model error; the Rayleigh–Jeans line's relative error x/2 (row 42). Test: for
L = 1 cm at 2.725 K the sum and aT⁴V differ by more than their ranges; for L = 1 m they agree within them.

### Sprint 10: ζ and Li_s with proven remainders (G2, D12, section 4.3)

Rows S25 (ζ by Euler–Maclaurin) and S26 (Li_s for |z| ≤ 1) added to `elementary_functions_audit.md` and built in Tier
0's functions; the engine then computes σ = ac/4, n_γ = (2ζ(3)/π²)(kT/ħc)³, the mean photon energy and Wien's b from
x_λ, and the notes read them from runs. Test: ζ(3)'s range holds 1.2020569031595942; b's range holds 2.8977719552e-3.

### Sprint 11: the condensation (G1, section 4.3)

11a: the record of Anderson et al. 1995 (Science 269, 198): the atom number, trap frequencies and T_c as printed, each
with its σ and convention, from the paper's text. 11b: the massive Bose gas (A14d.1 lifted to the conserved-number
case), T_c for the uniform gas and the trap, the condensate fraction, with the finite-N and interaction shifts as
sourced model errors. 11c: the preset and the lesson's section. Test: T_c from the recorded N and ω̄ beside the
recorded T_c, with a verdict in σ.

### Sprint 12: the data (D10, D11, G3)

FIRAS's spectrum from Fixsen et al. 1996, table 4 (the 43 frequencies, the monopole and its 1σ), with the units
conversion stated; Planck's law fitted in T with χ² per degree of freedom, a verdict in σ; FIRAS's `where` amended to
what was read; Sirius B's systematic radius uncertainty read from the published paper and recorded, and its R_☉
convention checked; the core temperature as a sourced estimate; the composition (¹²C, ¹⁶O masses per electron) as a
record. The words "measured" in the notes and explainers kept for what a record holds. Test: the spectrum's χ²/dof
is near one at the fitted T, and no number in the notes calls aT⁴ measured.

### Sprint 13: the notes' history and sources (D13)

The 1.44 traced to its source (Chandrasekhar's coefficient with his constants, read in the 1939 book or the 1983
Nobel lecture); m_H stated as the wrong mass per electron for a carbon and oxygen core; Bose's 1924 text read (an
English translation is in print) or the derivation attributed to the reconstruction it follows; ζ(4) = π⁴/90 and the
exchange of sum and integral proved in the notes and listed for the book's appendix.

### Sprint 14: the presets as worlds (G4, section 5)

The black body: the spectrum drawn with FIRAS's points (Sprint 12), a sweep in T, the small cold cavity of Sprint 9.
The white dwarf: the mass–radius curve of Sprint 7 with Sirius B on it, a breakdown preset past x = 1, and alternate
universes as Scene switches on the assumption each bends (bosonic electrons with no degeneracy pressure; a space of
four axes, u ∝ T⁵). Test: each preset loads and its explainer's numbers are the engine's.

### Sprint 15: the tools and the branches (G7, G8)

`ASSUMPTION_ID` in `tools/rigor_audit.py` widened to `\bA\d+[a-z]?\.\d+\b` (on main, a shared tool); 14d's rows added
to `operators_inventory.md`; the Tier 19 branch rebased onto this branch's 14d files (m_u), its own copy dropped.
Test: the tool finds A14d.1's enforcing line.

## 7. For the owner

The tier's mathematics is right where it is written: Bose's occupation and its classical limit with the bound x/12,
Planck's law and its peak (the root exact to every digit, with a proven radius), aT⁴ from exact constants, the Fermi
momentum and both limiting pressures, Chandrasekhar's mass through the polytrope (1.4562976 M_☉ reproduced), and the
Lane–Emden constants (n = 1 within 5.4e-13 of π). The defects: bare floats everywhere past the photon gas's four
Quantities (D1); no model error on any truncated law (D3); the non-relativistic star set beside Sirius B where its
expansion has broken down, and its σ distance stated without the mass's σ (D4); A14d.2 refused by a fixed share and
open to a negative temperature (D5); the passages from sums to integrals unnamed (D6); estimates returned as errors
(D8, D9); and figures in the lesson called measured or recalled that no record or run holds (D10, D12). Missing from
the brief's scope: the condensation, ζ and the polylogarithms, FIRAS's spectrum and Anderson's record (G1 to G3).

Counts: 12 hold, 13 defects, 8 gaps.

Seven questions.

1. The non-relativistic radius of Sirius B (D4). Options: (a) refuse it past x = 1, as `docs/guides/data.md` reads; (b) keep it
   as the failure shown, with no verdict, beside the full-pressure star of Sprint 7, which carries the verdict.
   Recommended: (b), the refusal named on the row; the lesson's "99.8 σ" withdrawn for the combined figure of Sprint 7.
2. Chandrasekhar's mass's model error (D3, section 4.4). Recommended: M_Ch stays the ideal limit, labelled as such, with
   the Coulomb and general-relativistic corrections as a sourced estimate read from Hamada and Salpeter (1961) and a
   later relativistic treatment, quoted only once read.
3. The condensation (G1). Options: (a) build it in 14d now, after Sprints 1 to 10; (b) leave it to a later slice and
   merge 14d without it. Recommended: (a), as Sprint 11's three slices: it is in the tier's scope and its data
   (Anderson 1995) are named in the plan.
4. FIRAS's spectrum (G3, D10). Recommended: record the 43 points of Fixsen et al. (1996) and fit T, the strongest test
   of Planck's law there is; until then every "measured spectrum" in the text goes.
5. The mass per electron (D13, G8). Recommended: m_u, as A u/Z of the core's nuclei from a composition record, and the
   Tier 19 branch rebased onto it; m_H named in the lesson as the wrong mass for this core.
6. The sum over modes (D6). Recommended: A14d.4 with its criterion and the direct mode sum as its computed model error
   (Sprint 9), and the small cold cavity as a preset that shows the passage failing.
7. Sirius B's radius σ and the core temperature (D11). Recommended: read the published Bond et al. (2017) for the
   systematic radius uncertainty and record both errors, the verdict on the combined σ; the core temperature a sourced
   estimate from a white dwarf cooling model, with the lesson's conclusion stated for every temperature below
   1.2e9 K as now.

## Gate review (2026-10-16, item 110)

Fixed or labelled on `prep/tier14d` (kinds 1 and 2): D4, the n = 3/2 radius's verdict, is withdrawn: the preset gives no evidence row, since the expansion has broken down at x = 1.115 (DATA.md); the degenerate pressure "1.28 times the demand" is replaced by the exact P(x)'s 0.938, labelled an estimate; D10, the energy density "measured by COBE FIRAS" and "the measured spectrum" are restated as Planck's a T⁴ at the measured temperature, no spectrum being in the record; D13, the 1.44 "set by the choice of mass unit" is withdrawn; D1, `HBAR` and `SOLAR_MASS` are labelled estimates (G's 2.2e-5 not carried), and fermions.py's docstring no longer says its floats carry their rounding; D5, A14d.2 is checked on the ultra-relativistic pressure's line, and a negative temperature is refused. Open, as the sprints of section 6: D1's Quantities (Sprint 6), D2, D3, D5's refusal rule (Sprint 2), D6 to D9, D11, D12, G1 to G8.
