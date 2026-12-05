# Tier 14e's nuclei: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tiers 14a to 14e). It audits the open branch `wip/tier14e` at 22fb9021: `physics/quantum/nuclei/` (`binding.py`,
`semf.py`, `alpha.py`, `assumptions.py`), its two dataset records (`simulation/datasets/nuclei.py`,
`simulation/datasets/alpha_decay.py`, with the AME 2020 and NUBASE 2020 tables saved whole under `files/`), its presets
and explainers (`simulation/presets/tier14e.py`, `BINDING_ENERGY_CURVE.md`, `ALPHA_DECAY_GAMOW.md`), its tests and
`docs/notes/tier_notes/tier14e.md`, against the tier's scope in `docs/project/plans/tier15_onward.md` (row 14e: the semi-empirical
mass formula, alpha decay by tunnelling, decay chains, the Sun's proton–proton chain; data AME 2020, the Geiger–Nuttall
law, the solar luminosity and neutrino flux).

`Quantity` belongs to the Tier 0 audit, the inverse trigonometric functions to
`docs/notes/rigor/elementary_functions_audit.md`, the matrix type to item 91, the complex type and the tunnelling of a
packet to `docs/notes/rigor/tier14a_audit.md`, Numerov's method to `docs/notes/rigor/tier14b_audit.md`; they are cited here. Line
numbers are those of 22fb9021.

The runs: two scratch scripts set every result of the tier beside an independent evaluation: the least-squares fit
solved again in exact rational arithmetic (`fractions.Fraction`) on the same binary64 terms, its inverse normal matrix
for the coefficients' σ; the Gamow factor's closed form evaluated in 60-digit decimal arithmetic (arctangent by its
series after argument halving) for all fifteen emitters at the fitted r0 and at four ratios R/r_t up to 1 − 10⁻⁶; the
Q-values' σ and the electrons' share of Q carried to log₁₀ t½ by central differences; r0's σ from the misfit's
curvature; the fit with ²¹⁰Po left out; and the tool `tools/rigor_audit.py` (from `main`) run with
`scan --ref origin/wip/tier14e`. The tier's tests and `tests/test_architecture.py` pass on the branch (36 passed).

## 1. The method

As in `docs/notes/rigor/tier14d_audit.md`, section 1: an operation holds when its result encloses the exact result for every
input in the input ranges, with every rounding counted; refusals raise with an assumption id on the line of the check
and go through one named `enforce` (items 81 and 88); comparisons decide by ranges (item 76); a truncated or fitted
model carries its model error, refused only where its expansion breaks down (`docs/guides/data.md`, "A model's own error";
item 72); each passage from the discrete to the continuous is named with its criterion (item 86); each measured figure
is read from a dataset record with source, least count and convention; each tolerance names its derivation.

The verdict is one of three: holds (the enclosure is proven, or the mathematics is right and the operation clean),
defect (a rule of the sweep is broken), gap (the result holds and is wider than it need be, or a piece the theory or the
brief uses is missing).

The runs' results, used in the table:

- The fit: 2484 measured nuclides with A ≥ 16. The binary64 normal equations and the exact rational solve agree to
  1.3 × 10⁻¹¹ relative in every coefficient; the 1-norm condition number of XᵀX is 1.5 × 10⁸. The coefficients'
  standard uncertainties, s²(XᵀX)⁻¹ with s = 3.3163 MeV (2479 degrees of freedom): a_V 15.414 ± 0.023,
  a_S 16.860 ± 0.074, a_C 0.6952 ± 0.0016, a_A 22.497 ± 0.058, a_P 12.03 ± 0.91 MeV; the correlation of a_V and a_S
  is 0.992. The residual RMS over the 183 nuclides with A < 40 is 5.57 MeV, against 3.31 MeV over all; the largest
  residual is 26.5 MeV, at ²¹B (Z = 5). The peak, A = 58, Z = 26, B/A = 8.8317 MeV, is reproduced.
- The electrons' binding (Lunney, Pearson and Thibault, Rev. Mod. Phys. 75, 1021 (2003), appendix: 14.4381 Z^2.39 +
  1.55468 × 10⁻⁶ Z^5.35 eV, to be read from the page before it is quoted in code): 0.035 MeV for Fe, 0.568 MeV for Pb,
  0.763 MeV for U; the Thomas–Fermi estimate the branch uses gives 0.042, 0.611 and 0.799 MeV. A14e.1's threshold
  refuses Z = 118 only below A = 143: it refuses no nucleus that exists.
- The Gamow factor at r0 = 1.47599 fm: G from 16.53 (²¹²Po) to 44.92 (²³²Th); R/r_t from 0.146 to 0.334. The closed
  form against 60 digits: largest relative error 3.5 × 10⁻¹⁶ at the emitters; 3.1 × 10⁻¹⁵ at R/r_t = 0.9,
  6.9 × 10⁻¹³ at 0.99, 1.6 × 10⁻⁵ at 1 − 10⁻⁶ (the bracket's cancellation). The quadrature's true error lies under
  its stated error for 15 of 15 emitters, by a factor 15 to 40; the largest true relative error is 1.9 × 10⁻⁸.
- The Q-values' AME σ: 1.6 to 3.0 keV, moving log₁₀ t½ by at most 0.025 decades (²³⁸U). The electrons' binding
  difference B_e(Z) − B_e(Z − 2) − B_e(2), the share of the atomic Q the bare nuclei do not release (Lunney's formula):
  35.7 keV (Po) to 43.6 keV (Pu), moving log₁₀ t½ by −0.085 (²¹²Po) to −0.36 decades (²³²Th).
- r0 = 1.47599 fm, σ(r0) = 0.0093 fm from the misfit's curvature; the misfit has one minimum on [0.6, 2.4] fm (golden
  section's premise). The residual standard deviation is 0.3777 decades (14 degrees of freedom). With ²¹⁰Po left out,
  r0 = 1.48409 fm, the standard deviation of the other fourteen is 0.168 decades, and ²¹⁰Po lies at −1.319 decades,
  7.9 σ: a disagreement where the preset reports a 3.27 σ tension.
- Geiger–Nuttall in the form log₁₀ t½ against Z_d/√Q: the measured slope 1.455 ± 0.033 (OLS, 13 degrees of freedom),
  the model's 1.489, the leading order's 1.703.

## 2. The findings

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | binding.py:41 | B = Z·Δ(H) + N·Δ(n) − Δ(atom) | holds as mathematics | with atomic masses the Z electrons cancel except for their binding; ⁴He gives 28.2957 MeV, AME's figure. The rounding of sums near 2 × 10⁶ keV is 10⁻¹⁰ relative, far under σ. What it computes is the atomic binding (D2) |
| H2 | binding.py:42 | σ(B) = √((Zσ_H)² + (Nσ_n)² + σ_atom²) | holds as an estimate | Z σ_H is right (the same measured value Z times, fully correlated); the AME's correlations between H, n and the atom are neglected, as the docstring states |
| H3 | semf.py:26-41 | the five terms and the pairing sign | holds | the formula as Bethe and Bacher give it, Z(Z − 1) for the proton pairs, δ = ±a_P/√A |
| H4 | semf.py:52-84 | the least-squares coefficients by the normal equations | holds as an estimate | agrees with the exact rational solve to 1.3 × 10⁻¹¹; no bound is returned, and the normal equations square the condition number (1.5 × 10⁸) (G5) |
| H5 | semf.py:87-104 | the residual RMS 3.313 MeV, the peak at A = 58 | holds | both reproduced; the peak searches every Z for each A by the formula itself |
| H6 | alpha.py:32-43 | Q from atomic mass excesses, μ with M_d = A_d u | holds as mathematics | ²¹⁰Po 5.4075, ²¹²Po 8.9542 MeV reproduced; M_d = A_d u errs by the daughter's mass excess, 1.2 × 10⁻⁴ of M_d, 2 × 10⁻⁶ of μ, unlabelled. The electrons' share is D3 |
| H7 | alpha.py:63-68 | G = √(2μQ) r_t [π/2 − arcsin√x − √(x(1 − x))]/ħc, x = R/r_t | holds as mathematics | ∫_R^{r_t} √((r_t − r)/r) dr = r_t [arccos√x − √(x(1 − x))] (r = r_t sin²θ); 3.5 × 10⁻¹⁶ at the emitters. The cancellation at x → 1 (1.6 × 10⁻⁵ at 1 − 10⁻⁶) is unstated; the bracket's series (2/3)(1 − x)^(3/2)(1 + …) belongs there |
| H8 | alpha.py:71-95 | the substitution r = r_t − (r_t − R)s² and its Simpson sums | holds as an estimate | the integrand 2(r_t − R)^(3/2) √(2μQ) s²/(ħc √r) follows; the stated error covers the true one 15 of 15 times. Not a bound (D4) |
| H9 | alpha.py:142-149; tier14e.md:138-151 | the leading-order slope 2 log₁₀e π k √(2μc²)/ħc and the first-order correction −4√(μc² Z_d k R)/ħc | holds as mathematics | arcsin√x ≈ √x and √(x(1 − x)) ≈ √x give π/2 − 2√x; 1.703 reproduced |
| H10 | alpha.py:115-139 | r0 by golden section | holds as an estimate | 80 steps shrink [0.5, 2.5] below binary64's spacing; the misfit is unimodal on the grid read; r0's σ is not returned (D5) |
| H11 | alpha.py:152-167 | the Geiger–Nuttall line by ordinary least squares | holds as mathematics | slope 1.455 reproduced; the RMS divides by n where the σ of the fit needs n − 2, and the slope's σ is not returned (D5) |
| H12 | nuclei.py:41-115 | the AME table read whole, N + Z = A checked per row, '#' rows dropped, ¹²C's zero checked | holds | sha256 and retrieval in the note; 2484 measured rows with A ≥ 16; the records carry source, page and σ as printed |
| H13 | alpha_decay.py:61-91 | NUBASE ground states read by the file's columns, the branch "A=100" checked | holds, except D10 | the side branches printed beside A=100 (²³⁸U SF 5.44 × 10⁻⁵ %, ²²⁶Ra ¹⁴C 2.6 × 10⁻⁹ %) change the partial half-life by under 10⁻⁶, unnamed |
| H14 | presets/tier14e.py:77-89, 139-146 | the models' own σ: residual SD with n − 5 and n − 1 degrees of freedom | holds as mathematics | 3.3163 MeV and 0.3777 decades reproduced; the comparison in quadrature is `docs/guides/data.md`'s rule. The verdicts built on them are D13 |
| D1 | every module of the tier | results as Quantities with ranges and dimensions | defect | every result is a bare float in MeV, keV, fm or s; no range anywhere; the units live in names (`_MEV_FM`, `_kev`). Tool: R1 41 rows |
| D2 | binding.py:17-43; assumptions.py:13-25 | A14e.1, the electrons' binding neglected under 0.01 MeV per nucleon | defect | a fixed threshold, which `docs/guides/data.md` forbids as a refusal rule; it refuses no existing nucleus (Z = 118 only below A = 143). The neglected term is the atomic binding's excess over the nuclear, B_e(Z) − Z·13.6 eV: 0.763 MeV for ²³⁸U, 540 times the stated σ(B) of 1.4 keV, and carried nowhere. The function's docstring calls the atomic binding "a nucleus's binding energy". The test refuses Z = 300, A = 600 |
| D3 | alpha.py:32-37, 108 | Q as the tunnelling energy | defect | the atomic Q differs from the bare nuclei's by the electrons' binding difference, 35.7 to 43.6 keV, moving log₁₀ t½ by −0.085 to −0.36 decades, of the order of the model's whole scatter (0.378); unnamed (the screening correction of Perlman and Rasmussen, 1957, to be read). Q's own σ (1.6 to 3.0 keV, ≤ 0.025 decades) is dropped at `q_value_mev` |
| D4 | alpha.py:71-95, 108 | "the stated error of that quadrature" | defect | \|S_2N − S_N\|/15 is Richardson's estimate of S_2N's error, returned beside the extrapolated value, whose error it is not; it is no bound; `half_life_model` discards it (`G, _`). The closed form exists and is exact: the quadrature belongs in the test as the check, the closed form on ranges in the law |
| D5 | alpha.py:98-112 | t½ = ln2/(νP), "ν a labelled estimate" | defect | the law returns a bare float with no model error. Unnamed: the WKB's (the order-one prefactor at the well's sharp edge, where WKB's connection fails; Kemble's 1/(1 + e^(2G)) beside e^(−2G), 10⁻¹⁴ here); the assault frequency's (v from Q, where the alpha's kinetic energy in a well of depth V0 is V0 + Q: ν low by √((V0 + Q)/Q), absorbed in r0); the preformation's; the fit's 0.378 decades, which only the preset holds. r0 carries no σ (0.0093 fm) |
| D6 | semf.py:20-49 | the formula as a fitted model | defect | `semf_binding_mev` returns no model error; the coefficients carry no σ (section 1's run) or source line; one residual SD for every A, where A < 40 scatters at 5.57 MeV and A ≥ 40 below 3.3; the stored coefficients are rounded to 5 × 10⁻⁶ MeV, unstated |
| D7 | semf.py:18, 46, 55; assumptions.py:39-50 | A14e.2, refused below A = 16 | defect | A_MIN = 16 is underived. The fitted range is a domain, the formula's expansion is in A^(−1/3) (section 4.1): the refusal belongs where its terms stop decreasing, the fitted range's edge recorded with the data, and the band's residual SD carried above it |
| D8 | alpha.py:52-60, 98-105; assumptions.py:26-38 | A14e.3's checks | defect | `l` is a parameter that exists only to be refused; the checkable fact is the spin and parity, 0⁺ → 0⁺ forcing l = 0, which NUBASE prints (column Jπ) and no code reads. The preformation and the point charges are uncheckable, which the registry omits. Every refusal is a bare `ValueError`, no `enforce` form, no kind |
| D9 | alpha.py:24-28; binding.py:22-23; presets/tier14e.py:39 | the constants | defect | `ALPHA_MASS_MEV = 3727.379378`, labelled CODATA 2018, is CODATA 2014's value (2018 prints 3727.3794066 MeV): 8 × 10⁻⁹ relative, harmless, mislabelled. Every constant is CODATA 2018 inline, where item 97 (1) decided CODATA 2022 in one record; k = αħc is not derived from α in code; c in fm/s is exact by the SI's definition, unstated |
| D10 | alpha_decay.py:3-5, 45-58, 85-86 | "y is the Julian year, 365.25 days, the convention NUBASE states in its own notes" | defect | the saved file's header states no length of year; the convention is to be read from Kondev et al. (2021), section on half-lives, and recorded. If it is 365.2422 d the values shift by 2.1 × 10⁻⁵, 0.03 σ for ²³⁸U. The conversion is a float product printed to ten digits, where the record should hold the printed figure and unit as decimals |
| D11 | tests/test_tier14e_*.py | every tolerance derived | defect | `sigma < 0.01` (trigger:42), `1e-4`, `1e-7`, `3.2 < rms < 3.4` (semf:41, 49, 54), `0.002` against "known" Q-values with no source, `1e-9`, `1e-6`, `BAND_DECADES = 1.0`, `0.10` (alpha:46, 55, 56, 27, 78): none names its derivation. The A14e.1 test uses an atom that cannot exist |
| D12 | presets/tier14e.py:86, 104 | A14e.2 in the simulation | defect | the light nuclei are dropped by `continue`: a refusal no reader sees (CLAUDE.md: failing conditions shown in the simulation); the tool's R4 rows on both lines are true |
| D13 | presets/tier14e.py:139-174; tier14e.md:180-196; ALPHA_DECAY_GAMOW.md | ²¹⁰Po "in tension, 3.27 σ" | defect | the scatter it is judged against contains its own residual; with ²¹⁰Po left out the others scatter at 0.168 decades and ²¹⁰Po lies at 7.9 σ, a disagreement. The same holds for ²⁰⁸Pb's 3.07 σ against the formula, at a smaller degree. A verdict on a member of the fitted set is a leave-one-out verdict |
| D14 | tier14e.md:22-25, 233-234 | Lieb (1981) as "the electron binding bound" | defect | the Thomas–Fermi energy is the leading term of an asymptotic series (Scott's Z²/2 hartree next), and no bound on the binding; it overstates U's by 0.04 MeV against Lunney's fit |
| D15 | the tier | the passages from discrete to continuous (item 86) | defect | none named: the nucleons as a liquid drop (surface ∝ A^(2/3), a uniform charged sphere), the action as a classical integral (WKB, ħ → 0, criterion G ≫ 1 away from the turning points), and, when G1 lands, the count of nuclei as a continuous N(t) |
| G1 | the brief | decay chains | gap | absent: no Bateman solution, no secular equilibrium, no ²³⁸U series with NUBASE's half-lives |
| G2 | the brief | the proton–proton chain, the solar luminosity, the neutrino flux | gap | absent, with their data (the solar irradiance, Borexino's pp and ⁷Be fluxes, SNO's ⁸B flux) |
| G3 | presets/tier14e.py:42-56, 182-203 | the presets as worlds (item 69) | gap | two calculators with one body at rest for a second; no family: no historical apparatus (Geiger and Nuttall's ranges, Rutherford and Royds' tube), no sweep of Q, no breakdown preset (a light nucleus refused, R near r_t), no alternate universe (a stronger Coulomb constant, no pairing, a nucleus with no asymmetry term) |
| G4 | the data | Geiger and Nuttall's 1911 figures | gap | the law is tested only in its modern form; the paper's ranges in air and periods are not recorded, the historical statement not shown in its own form and mapped to the modern one |
| G5 | semf.py:52-84 | a proven fit | gap | the fit runs on the normal equations in binary64; a QR on the matrix type of item 91, or the exact rational solve the run did (2484 × 5, under a second), gives the coefficients exact for the binary64 data; the σ and the correlations of the coefficients belong in the result |
| G6 | semf.py:69-84 | one linear solver | gap | `_solve` is the tool's R5 row (a fourth matrix solve in the engine); item 91's matrix type holds it |
| G7 | alpha.py | the WKB's model error computed | gap | the exact s-wave Coulomb penetrability kR/(F₀² + G₀²) at R, with F₀ and G₀ integrated by 14b's Numerov from the region where their asymptotic series hold, gives the WKB's error emitter by emitter (section 4.2); 14a's packet tunnelling and this tier's never meet |
| G8 | tier14e.md:197-206 | ²¹⁰Po's hindrance | gap | the lesson names the N = 126 shell and declines the size; Wang, Qian, Ren et al. (2017) report deduced preformation factors that would give the expected hindrance as a sourced figure |

### The tool's findings

`tools/rigor_audit.py scan --ref origin/wip/tier14e` gives 72 rows that name Tier 14e's files: R1 41 (bare floats,
D1), R3 21, R4 5, R5 5 (one row for `fit_coefficients`, four for the other modules it duplicates, G6), R6 0. Of R3:
1000.0 (three times), 15.0 (twice) and 10.0 are exact (the keV to MeV factor, Richardson's factor for Simpson, the base
of log₁₀), false as figures; 208 and 212 are mass numbers, and 208 as `leading_order_slope`'s default is a choice that
belongs in its call; the constants and `FITTED` are real (D6, D9). Of R4: binding.py:17 and :24, semf.py:18 cite ids
on comments and constants, the check being elsewhere; presets/tier14e.py:86 and :104 select rows and refuse silently
(D12). R6 is 0 because every dimension lives in a name, which the tool cannot see (D1).

## 3. Scope against the brief

The branch builds the binding energy from AME 2020, the Bethe–Weizsäcker formula fitted to it, and Gamow's alpha
decay against NUBASE 2020 with the Geiger–Nuttall line. It lacks the decay chains (G1) and the proton–proton chain with
the Sun's luminosity and neutrino flux (G2); its lesson lists them in "Not in this tier". The tier is a first slice of its
scope, about half of it.

## 4. The proofs the sprints rest on

### 4.1 The liquid drop as an expansion (D6, D7, D15)

The formula's first two terms are the leading orders of an expansion of the binding in A^(−1/3) (the leptodermous
expansion: a volume, a surface, then a curvature term a_k A^(1/3) and a constant). Its terms decrease while
a_S/(a_V A^(1/3)) < 1, that is A > (a_S/a_V)³ = 1.31 with the fitted coefficients, so the expansion itself breaks down
only at the lightest nuclei. The refusal by `docs/guides/data.md` is then A ≤ 1.31 by the coefficients' ranges, a bound that
excludes nothing physical; the fitted range A ≥ 16 is a property of the data the fit used, recorded with it; the model
error above it is the residual SD of its own band of A (5.57 MeV under A = 40, a smaller figure above), one figure per band. The curvature term is the first omitted term; fitted as a sixth coefficient it gives the computed size of the
omission, and its residual change is the formula's model error by the first rule of `docs/guides/data.md`. The Coulomb
term's Z(Z − 1) form is the uniform sphere less the self-energy of each proton's charge; the exchange term ∝ Z^(4/3) is
the next correction, named.

### 4.2 The Gamow factor on ranges, and the WKB's error (D4, D5, G7)

The closed form G = (√(2μQ) r_t/ħc)[arccos√x − √(x(1 − x))] is exact; on ranges it needs arccos (or arctan of
√((1 − x)/x), the form the run used) with an enclosure, from `elementary_functions_audit.md`. For x near 1 the bracket
cancels: its expansion in u = 1 − x is (2/3)u^(3/2)(1 + (3/10)u + …), a convergent series with its remainder bounded, used
below a stated u. The quadrature stays as the test's check, with Simpson's bound (b − a)h⁴ max|f⁗|/180; the smooth
integrand s²/√(r_t − (r_t − R)s²) has f⁗ bounded in closed form on [0, 1] since r ≥ R > 0.

The WKB's exponent is the leading term of an expansion in ħ; the next is an order-one factor in P, from the connection
at r_t (exact for a linear turning point to O(1/G)) and from the sharp edge at R, where V jumps and WKB does not hold.
For l = 0 the exact penetrability of a Coulomb barrier from R is P = kR/(F₀(η, kR)² + G₀(η, kR)²), η = Z_d·2k_e μ/(ħ²k)
the Sommerfeld parameter, F₀ and G₀ the regular and irregular Coulomb functions. G₀ is integrated inward from a radius
where its asymptotic expansion converges to a stated remainder, by Numerov (14b) with its error; the ratio
P_exact/P_WKB is the WKB's computed model error emitter by emitter, in decades. The assault frequency and the
preformation remain, and the fit's residual SD is their model error by the third rule of `docs/guides/data.md`.

### 4.3 The electrons in the masses (D2, D3)

With atomic masses, Z·M(H) + N·M(n) − M(atom) = B_nuc + B_e(Z) − Z·B_e(1), B_e(1) = 13.6 eV. Either the function
names its result the atomic binding, or it subtracts B_e(Z) by a sourced formula (Lunney et al. 2003, read first) and
carries that formula's own error as the model error, a fraction of the 0.763 MeV for U. In Q the bare nuclei release
the atomic Q plus B_e(Z) − B_e(Z − 2) − B_e(2); the part of it the alpha meets as a lowered barrier is the screening
correction. The engine carries the correction with its source and the remainder as model error. Either way no
threshold remains: the refusal rule A14e.1 had has nothing to refuse, and A14e.1 becomes a stated definition with its
carried model error.

### 4.4 Decay chains by divided differences (G1)

Bateman's solution for a chain with distinct constants is N_n(t) = N₁(0) λ₁ ⋯ λ_(n−1) Σ_i e^(−λ_i t)/Π_(j≠i)(λ_j − λ_i).
The sum is the divided difference of e^(−λt) over λ₁, …, λ_n, times (−1)^(n−1); near equal constants its terms are large
and cancel. The divided difference equals t^(n−1)/(n − 1)! times the mean of e^(−λt) over the simplex (Hermite–Genocchi),
so it is positive and bounded by t^(n−1)e^(−λ_min t)/(n − 1)!, and it is computed stably as the corner entry of the
exponential of the bidiagonal matrix with the λ_i on its diagonal (Opitz, 1964; McCurdy, Ng and Parlett, 1984). The
engine computes it that way on ranges, or refuses where a range of a λ_j − λ_i contains zero and the matrix form is not
yet built; equal constants are the confluent case, the same formula's limit. The ²³⁸U series spans constants from
10⁻¹⁸ s⁻¹ to 10⁴ s⁻¹; secular equilibrium N_i λ_i = N₁λ₁ is the long-time limit with its relative error
e^(−(λ_min,daughters − λ₁)t), named.

### 4.5 The proton–proton chain (G2)

The rate is the thermal average of σ(E)v with σ = S(E)e^(−2πη)/E, the same Gamow tunnelling at low energy; the
average's integrand peaks at E₀ = (bkT/2)^(2/3) and Laplace's method gives the closed rate with the first omitted term
5/(12τ) (τ = 3E₀/kT), the model error by `docs/guides/data.md`'s first rule, the quadrature the check. S₁₁(0) from Adelberger
et al., "Solar fusion cross sections II", Rev. Mod. Phys. 83, 195 (2011), read and recorded. The luminosity's check
is the energy balance: 26.731 MeV per ⁴He less the neutrinos' mean energies (from the masses of AME 2020 and the
spectra), giving the pp-neutrino flux at 1 au from the measured irradiance, with the measured fluxes of Borexino
(Nature 562, 505 (2018)) and SNO beside it in σ. The solar luminosity L_☉ = 3.828 × 10²⁶ W of IAU 2015 B3 is a nominal value by definition and measures nothing; the measured figure is the total solar irradiance with its σ.

## 5. The simulation's checks

A14e.1 to A14e.3 are enforced in the engine only; the presets compute closed forms and skip the light nuclei without a
row. The sandbox shows no failing condition: a light nucleus refused, a radius past the turning point, a parent whose
spin and parity forbid l = 0 are breakdown presets (G3).

## 6. The fix sprints, in order

Each lands on `wip/tier14e`, 5 to 10 minutes, with a test that would have caught its defect. Refusals are written in
the `enforce(id, holds, message, error, lift=kind)` form once `creative_mode.md` C1 is on main; until then the id is
on the line and the kind in its comment.

### Sprint 1: the constants in one record (D9)

ħc, α, m_α c², u c², E_h and c from the CODATA 2022 record of item 97 (1) (or, until it is on main, a 14e record with
CODATA 2022's values, source and σ); k = αħc derived in code; m_α labelled correctly. Test: the record's m_α c² is
CODATA 2022's printed figure, and no 14e module holds a literal constant.

### Sprint 2: A14e.1 as a definition with its model error (D2, D14, section 4.3)

Read Lunney, Pearson and Thibault (2003), appendix; record the electron-binding formula with its source and stated
accuracy; `binding_energy_mev` returns the nuclear binding with B_e(Z) − Z·13.6 eV subtracted and the formula's error as
model error, or names its result the atomic binding and carries B_e as model error; the 0.01 MeV threshold goes; the
lesson's "bound" corrected. Test: ²³⁸U's model error is about 0.76 MeV (or its formula's fraction), and no threshold
remains.

### Sprint 3: Q with its σ and the electrons' share (D3)

`q_value_mev` takes and returns (value, σ); the screening correction read from its source and applied, its remainder
carried as model error; the run's −0.085 to −0.36 decades named in the lesson. Test: ²³⁸U's Q carries σ = 3.0 keV
and a model error.

### Sprint 4: the kinds and the real check of A14e.3 (D8)

The spin and parity of parent and daughter read from NUBASE's Jπ column into the emitter record; l = 0 checked from
0⁺ → 0⁺, kind `PRECONDITION`; Q > 0 and R < r_t kind `HELD`; the registry says the preformation is uncheckable.
Test: a parent printed 1⁻ is refused naming A14e.3.

### Sprint 5: the Gamow factor's closed form as the law (D4, section 4.2)

`gamow_factor` by the closed form on ranges, with the u-series below a stated 1 − x; the Simpson pair moves to the
test with Simpson's bound. Test: G's range holds the 60-digit value for ²¹²Po and for x = 1 − 10⁻⁶.

### Sprint 6: the half-life's model error (D5)

`half_life_model` returns log₁₀ t½ with the fit's residual SD (with ²¹⁰Po's treatment of Sprint 8), r0's σ propagated,
and the assault frequency's choice stated as an estimate with its alternative (V0 + Q) named. Test: the returned model
error is 0.168 to 0.38 decades, and r0 carries σ 0.009 fm.

### Sprint 7: the fitted formula with its σ (D6, G5, G6)

`fit_coefficients` returns the coefficients, their covariance s²(XᵀX)⁻¹ and the residual SD per band of A (16 to 39, 40
and up); the solve by the matrix type of item 91 or exact rationals; `FITTED` regenerated by a script into a record.
Test: a_P's σ is 0.91 MeV and the A < 40 band's SD 5.57 MeV.

### Sprint 8: verdicts by leave-one-out (D13)

Each member's verdict uses the scatter of the fit without it (r0 refitted, the formula refitted only for the judged
nuclei); the lesson's and the explainer's ²¹⁰Po moves from 3.27 σ tension to 7.9 σ disagreement, the shell named as the
reason; ²⁰⁸Pb likewise. Test: ²¹⁰Po's verdict is "disagree".

### Sprint 9: A14e.2 by its expansion (D7, D12, section 4.1)

The refusal at A ≤ (a_S/a_V)³ by ranges; the fitted range recorded with the data; the band's SD carried; the preset
shows the refused light nuclei as refusal rows. Test: ⁴He gets a refusal row in BINDING_ENERGY_CURVE; ¹⁶O gets the
light band's model error.

### Sprint 10: the tolerances (D11)

Each test tolerance replaced by a returned range or derived on its line (the Q-values against AME's own printed Q with
its σ; the RMS window from the bootstrap or dropped); the A14e.1 test removed with its threshold. Test: the style of
`tests/test_tier14e_*.py` carries no bare tolerance.

### Sprint 11: NUBASE's year and the printed figures (D10)

Read Kondev et al. (2021) for the year's length; the record holds the printed figure, unit and σ as decimals, the
conversion by the unit's exact decimal; the side branches named. Test: ²³⁸U's record reads "4.463 Gy" and converts by
the stated year.

### Sprint 12: Quantities (D1)

Every law of the tier on Quantities with MeV, fm and s as units, the readings carrying ranges. Test: G, Q and B carry
nonzero ranges and dimensions; the tool's R1 count on 14e falls to 0.

### Sprint 13: the passages named (D15)

The liquid drop (criterion A^(−1/3)), the WKB (criterion 1/G and the turning points), registered as assumptions with
their model errors from Sprints 6 and 7; rows added to `docs/project/plans/discrete_to_continuous.md`. Test: each id cited on a
line that checks it.

### Sprint 14: the WKB's computed error (G7, section 4.2)

The s-wave Coulomb functions at R by Numerov from their asymptotic region; P_exact/P_WKB per emitter as the WKB's model
error. Test: for ²¹²Po the ratio is computed with a range and lies within the fit's scatter.

### Sprint 15: Geiger and Nuttall's data (G4)

Read the 1911 paper; record its ranges and periods with their least counts; the preset shows log λ against log R in
their form, mapped to Z_d/√Q. Test: the record's figures carry the paper's page.

### Sprints 16 to 19: decay chains (G1, section 4.4)

(16) The divided difference of the exponential by the bidiagonal matrix exponential, on ranges; (17) the ²³⁸U series
from NUBASE with branchings; (18) secular equilibrium with its error and the radon preset; (19) the discrete decays as
a preset of counted nuclei beside N(t), the passage named with criterion N and model error 1/√N. Tests: equal constants
give the confluent limit; ²²⁶Ra/²³⁸U's equilibrium ratio within its range.

### Sprints 20 to 23: the proton–proton chain (G2, section 4.5)

(20) The data: the total solar irradiance, 1 au, Borexino and SNO fluxes, S₁₁(0), each a record; (21) the Gamow peak
and the thermal rate with Laplace's first omitted term; (22) the energy balance and the pp-neutrino flux at 1 au in σ;
(23) the Sun's core preset. Tests: the predicted pp flux carries a model error and a verdict.

### Sprint 24: the presets as worlds (G3)

Each topic a family: base case, historical apparatus, sweep, breakdown, alternate universe (a stronger Coulomb
constant, which moves the drip lines and the alpha half-lives; no pairing; a universe with A14e's asymmetry term
removed). Test: each preset runs and its explainer reads its numbers from the run.

## 7. For the owner

The tier's mathematics is right where it is written: the binding energy from atomic masses, the five terms of the
formula and their least squares (the binary64 fit agrees with the exact one to 1.3 × 10⁻¹¹), the Gamow factor's closed
form (3.5 × 10⁻¹⁶ against 60 digits) and its quadrature, the leading-order Geiger–Nuttall slope and its first
correction, and the two NUBASE and AME records with their files and checksums. The defects: bare floats everywhere
(D1); A14e.1 a threshold that refuses nothing while it neglects 0.76 MeV, 540 times the stated σ, and the electrons'
share of Q, which moves the half-lives by up to 0.36 decades (D2, D3); estimates returned as errors and laws with no
model error (D4 to D6); refusals underived or decorative (D7, D8); a constant mislabelled (D9); the year of NUBASE
asserted unread (D10); and ²¹⁰Po's verdict judged against a scatter that holds it, 3.27 σ where leaving it out gives
7.9 σ (D13). Missing from the brief's scope: decay chains and the proton–proton chain with the Sun's data (G1, G2).

Counts: 14 hold, 15 defects, 8 gaps.

Six questions, written as recommended decisions for the coordinator (item 94).

1. The binding energy's electrons (D2). Options: (a) name the result the atomic binding, carrying B_e as model error;
   (b) subtract B_e(Z) by Lunney's formula and carry its error. Recommended: (b), the nucleus's binding being what the
   lesson claims; the AME's atomic figure kept in the record beside it.
2. ²¹⁰Po's verdict (D13). Recommended: leave-one-out for every member of a fitted set, so ²¹⁰Po disagrees at 7.9 σ,
   the shell named as the cause, and Wang et al.'s preformation factor read for the size (G8).
3. A14e.2's refusal (D7). Recommended: the refusal where the leptodermous expansion breaks down, with the fitted range
   a recorded property of the data and a model error by band of A; the formula's use below A = 16 shown in a breakdown
   preset with its large model error.
4. The WKB's model error (D5, G7). Recommended: the fitted SD now (`docs/guides/data.md`'s third rule), the exact Coulomb
   penetrability (Sprint 14) after 14b's Numerov sprints, as a computed figure per emitter.
5. The tier's remaining scope (G1, G2). Options: (a) build decay chains and the pp-chain on this branch before merge;
   (b) merge the binding and alpha slice after Sprints 1 to 13, as 14b's first part merged under item 97 (5), and build
   the rest as 14e's second part. Recommended: (b), by item 97's precedent.
6. The constants (D9). Recommended: CODATA 2022 from the shared record of item 97 (1), the 14e branch rebased on it
   when it lands; until then a 14e record with CODATA 2022's values, merged into the shared one.

## Gate review (2026-10-16, item 110)

Fixed or labelled on `prep/tier14e` (kinds 1 and 2): D13, each emitter is now judged against the model fitted to the other fourteen, with their scatter (`gamow_without`): ²¹⁰Po lies 7.85σ from it against 0.168 decades and disagrees, where its own residual inside the scatter had given 3.27σ, in tension; the other fourteen agree within 0.94σ; the notes, explainer, preset text and test carry the new verdict. D2, `binding_energy_mev` is labelled the binding from atomic masses, the bare nucleus's lower by B_e(Z) − 13.6 eV·Z (0.76 MeV for U), a model error not in the returned σ. D9, `ALPHA_MASS_MEV` is labelled CODATA 2014's. D10, the Julian year is labelled unverified. D14, Lieb's Thomas–Fermi energy is labelled an estimate, no bound. D1, D3, D5, alpha.py's results are labelled binary64 estimates with the screening and the WKB prefactor omitted. Open, as the sprints of section 6: the Quantities (D1), the model errors carried (D3, D5, D6), A14e.1 and A14e.2's refusal rules (D2, D7), D4, D8, D11, D12, D15, ²⁰⁸Pb's leave-one-out against the formula (D13, a smaller effect over 2484 nuclides), G1 to G8.
