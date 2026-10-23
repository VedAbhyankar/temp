# Tier 14c's spin, measurement and entanglement: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tiers 14a to 14e). It audits the open branch `wip/tier14c` at cdbaa3eb before it may merge: `engine/tier14c_spin/`
(`spinor.py`, `pauli.py`, `measurement.py`, `beam.py`, `two_spin.py`, `local.py`, `assumptions.py`), the simulation
code that builds its systems and enforces its assumptions (`simulation/spin_beam.py`, `simulation/spin_readings.py`,
the spin rows of `simulation/system_readings.py`), its presets and explainers (`simulation/presets/tier14c.py`,
`BELL_CHSH.md`, `STERN_GERLACH_SILVER.md`), its dataset record (`simulation/datasets/bell_tests.py`) and its lesson
(`docs/tier_notes/tier14c.md`). The sandbox's spin panel and views (`viz/spin_panel.py`, `viz/spin_view.py`) only
read rows and are left to the `simulation/` sweep. `Quantity` belongs to the Tier 0 audit and `Vector3` to the Tier 1
audit; the complex and operator types this tier needs are `mathematics_advanced.md` 2.1 and 2.2, whose sprints the
Tier 14a audit (`wip/rigor-tier14a`, in progress) writes.

Line numbers are those of cdbaa3eb. The branch was cut before `tools/rigor_audit.py` landed on `main`; main's tool,
run over the branch's tree, reports 43 findings in `engine/tier14c_spin` (R1 36, R2 2, R3 1, R4 3, R6 1) and 15 in
its simulation, presets and readings (R1 7, R3 3, R4 1, R6 4): 58 in all. The tool's rows are listed under section 2.

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked whether its refusals raise with an assumption id on the line of the
check, written for `enforce` (owner items 81 and 88; `docs/plans/creative_mode.md` section 1; `enforce` has not
landed on `main`, so each sprint below writes the raise with a `# enforce:` comment naming its kind); whether each
comparison decides by the ranges (item 76) and what an undecided branch does (item 89); whether the law it computes
is a named function; whether a truncated model carries its model error (`docs/guides/data.md`, "A model's own error", item
72); whether each sampled figure is a statistic with a named function and its derivation (the Tier 12 audit's
section 3 and its sprints 17 and 18); and whether each tolerance names its derivation.

The runs, in a scratch script against the branch's modules, with `decimal` at 60 digits and `fractions.Fraction` for
the exact values:

- `two_spin.chsh(singlet(), *standard_directions())` returns 2.82842712474619, 2.51e-16 below 2√2. A float a few
  units of the last place to either side of 2√2 is what binary64 gives; nothing in the code bounds it, so the
  computed S can lie above Tsirelson's bound by rounding.
- 20000 random states (`from_uniform`) against random directions (`on_sphere`), seed 7: |p(+1) + p(−1) − 1| at most
  4.4e-16; no probability below 0 or above 1 in the sample; the imaginary part that `probability` drops reaches
  1.4e-16. 5000 singlet pairs at random a and b: the four joint probabilities sum to one within 4.4e-16, none
  negative. These are a sample. No line proves p in [0, 1] or bounds the sum.
- The singlet as built, (0, 1/√2, −1/√2, 0) in floats, has norm 1 − 1.77e-16 exactly (by `Fraction`). State norms
  from `from_uniform` and direction norms from `on_sphere` stay within 4.4e-16 and 2.2e-16 of one. The tolerances in
  the code are 1e-12, about 2250 units in the last place of one, with no derivation.
- `on_sphere(0.0, 0.3)` returns the pole (−0, 0, −1). `local.alice(in_plane(0), pole)` raises "a zero projection
  gives no outcome" under A14c.2. `random.Random.random()` returns 0.0 with probability 2⁻⁵³ per draw, so a local
  run fails on a legitimate draw at that rate.
- `local.local_chsh` on one hidden vector raises ZeroDivisionError (the n − 1 of the sample variance).
- `measure(Spinor(√(1 − 1e-13), √1e-13), z, 0.9999999999999999)`: the draw lies above p(+1), the outcome −1 has
  Born probability 1e-13, and the call refuses it ("cannot be the result"), with no id. A legitimate Born outcome is
  refused.
- Bell's local model at the standard angles, worked exactly from E = −1 + 2θ/π: E = (0.5, −0.5, 0.5, 0.5), S = 2.
- Hensen's S = 2.42 ± 0.20 against 2√2: (2.42 − 2√2)/0.20 = −2.04σ; against 2: +2.10σ.
- `HBAR = H_PLANCK / (2.0 * math.pi)` differs from h/2π by 7.7e-17 of itself, and leaves the engine as a bare float
  in J s (`outcome_value`).
- The touched tests, run in the project's environment: `tests/test_tier14c_*.py`, 58 passed.

## 2. The findings

The verdict is one of three: holds (the result and its derivation are right, and the operation is clean or its
defects are listed elsewhere), defect (a rule of the sweep is broken), gap (a piece the theory or the brief needs is
missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | pauli.py:15-18 | σ_x, σ_y, σ_z and the identity | holds as values | every entry is 0, ±1 or ±i, exact in binary64; the type is D2 |
| H2 | pauli.py:44-57; measurement.py:29-35 | σ · n = Σ n_i σ_i, and P_s(n) = (1 + s σ · n)/2 projects onto the eigenvector of eigenvalue s (A14c.1) | holds as mathematics | (σ · n)² = \|n\|² 1 for real n, so for a unit n the eigenvalues are ±1 and P_s² = P_s, P_+ + P_− = 1. In floats, n_i times an entry of 0, ±1, ±i is exact, the sums add zeros, and 1 ± n_z takes one rounding: each entry lies within one rounding of the exact projector of the float n, with no range carried (D1, D2) |
| H3 | measurement.py:45-49 | the Born probability ⟨ψ\|P_s\|ψ⟩ (A14c.1) | holds as the law | Born, Z. Phys. 37, 863 (1926), in the projector form; the sample gives sums within 4.4e-16 and no value outside [0, 1]; the floats are D3 |
| H4 | measurement.py:52-66 | an outcome drawn by the inverse of the two-point distribution, and the state after it P_s ψ/√p | holds as the law | u < p(+1) has probability p(+1) for u uniform on [0, 1); Lüders's rule for a projective measurement. The refusal under ZERO_PROBABILITY is D5 |
| H5 | two_spin.py:36-67 | the product state, the Kronecker product (row 2i + k, column 2j + l) and ⟨ψ\|M\|ψ⟩ in the basis ↑↑, ↑↓, ↓↑, ↓↓ | holds as mathematics | indices checked by hand against (A ⊗ B)_{(ik),(jl)} = A_ij B_kl; the types are D2 |
| H6 | two_spin.py:70-85; tier14c.md:45-65 | E(a, b) = Σ s t p(s, t) = ⟨ψ⁻\|(σ · a) ⊗ (σ · b)\|ψ⁻⟩ = −a · b | holds | the derivation in the notes is right: ⟨σ_i ⊗ σ_j⟩ on the singlet is −δ_ij, checked term by term; Σ_t P_b(t) = 1 turns the sum of probabilities into the expectation of the product |
| H7 | two_spin.py:105-126; tier14c.md:67-81 | S = E(a, b) − E(a, b′) + E(a′, b) + E(a′, b′) = 2√2 at a = 0, a′ = −π/2, b = 3π/4, b′ = π/4 | holds as mathematics | each term is +1/√2 by E = −cos θ; the float result is 2.51e-16 below (D11) |
| H8 | tier14c.md:73 | the map to Hensen's equation (1), S = ⟨xy⟩₀₀ + ⟨xy⟩₀₁ + ⟨xy⟩₁₀ − ⟨xy⟩₁₁ | holds | their first side's 0 is a′ and 1 is a, their second side's 0 is b and 1 is b′: E(a′, b) + E(a′, b′) + E(a, b) − E(a, b′), the code's S |
| H9 | tier14c.md:75-79; local.py:15-54 | the local bound \|S\| ≤ 2, and Bell's model sign(a · λ), −sign(b · λ) with E = −1 + 2θ/π | holds | for each λ one of B(b) ± B(b′) is 0 and the other ±2, so S(λ) = ±2 and the mean lies in [−2, 2]. For λ uniform on the sphere, sign(a · λ) ≠ sign(b · λ) on the two lunes between the great circles normal to a and b, of total measure θ/π of the sphere, for any a and b in three axes. Run: S = 2 exactly at the standard angles |
| H10 | spinor.py:32-46; pauli.py:30-41 | a state and a direction uniform on the sphere from two draws (Archimedes) | holds as a sampling map | z = 2u − 1 uniform on [−1, 1] gives uniform area by Archimedes's hat-box theorem; the Bloch vector of cos(θ/2)\|+z⟩ + sin(θ/2)e^{iφ}\|−z⟩ is (sin θ cos φ, sin θ sin φ, cos θ). Norms within 4.4e-16 in the sample. The ensemble mean of \|ψ⟩⟨ψ\| is 1/2 (unstated, G7) |
| H11 | local.py:35-54 | S of the local model as the mean of per-pair terms, with the standard error of that mean | holds as an estimate | the four correlations share the pairs, so the per-pair term (±2 for this model) is the sampled quantity and its mean's σ is s/√n; unlabelled and bare (D8, D13) |
| H12 | spin_readings.py:23-64; tier14c.md:85 | a count's σ = √(N p(1 − p)), a correlation's σ = √((1 − E²)/N_k), S's σ the four in quadrature | holds as an estimate | a mean of ±1 products has variance 1 − E²; the four settings fall to disjoint pairs, so given the counts the four means are independent and the variances add; the plug-in E makes each σ an estimate (D13) |
| H13 | bell_tests.py:26-52; DATA.md | Hensen et al., Nature 526, 682 (2015): S = 2.42 ± 0.20 from 245 trials, p = 0.019 (conventional) and 0.039 (complete), k = 196 | holds | transcribed with its source, section and DOI; the 0.20 read as one standard uncertainty under A0.40 |
| H14 | spin_beam.py:91-180 | each system draws from random.Random(seed), the seed kept, the order fixed; reset returns to the seed | holds | `test_a_reset_run_reproduces_the_same_counts_from_its_seed` and `test_the_same_seed_reproduces_the_run_and_records_its_seed` pass |
| D1 | spinor.py:19-23; two_spin.py:24-30, 50-51, 63-67; measurement.py:38-49, 64-66 | a state's amplitudes | defect | Python's `complex` (the tool's 18 R1 rows of `complex`): two binary64 numbers with no range. The replacement is `ComplexVector` of `Complex` (2.2 over 2.1): a `Spinor` a ComplexVector of length 2, a `PairState` one of length 4, the singlet built from 1/√2 as a range, the after-state P_s ψ/√p a ComplexVector whose norm's range holds 1 |
| D2 | pauli.py:15-18, 44-57; measurement.py:29-43; two_spin.py:54-67 | the operators | defect | tuples of tuples with private `_apply`, `_kron`, `_expectation` (the operators inventory's rows for 14c). Each becomes 2.2's `Operator` and its named functions: `IDENTITY`, `SIGMA_X`, `SIGMA_Y`, `SIGMA_Z` four Operators; `along(n)` the sum of n_i times σ_i (a scalar times an operator, summed); `projector` (1 + s σ · n)/2 as Operators; `_apply` the operator acting on a state; `_kron` the tensor product; `_expectation` the expectation value ⟨ψ\|M\|ψ⟩. The Hermitian check of σ · n and of each projector, and P_s² = P_s within a range, are absent (G3) |
| D3 | measurement.py:45-49, 60-61; two_spin.py:70-80 | probabilities in [0, 1], summing to one | defect | bare floats; `.real` drops an imaginary part that is 0 only in exact arithmetic, unchecked (1.4e-16 in the sample); nothing proves p ≥ 0 or p ≤ 1. With 2.2's expectation value a probability is a range: the real part's range, its imaginary part's range checked to hold 0 (A14c.1), intersected with [0, 1], which the true p lies in. The sum's distance from one is bounded by the norm's range (Σ_s P_s = 1 exactly, so Σ p = ‖ψ‖²) |
| D4 | spinor.py:10, 22; pauli.py:13, 48; two_spin.py:28, 78; measurement.py:15, 62; local.py:17; spin_beam.py:44, 116, 161 | the tolerances 1e-12 and 1e-9 | defect | NORM_TOLERANCE, UNIT_TOLERANCE and ZERO_PROBABILITY are 1e-12 with no derivation (R2); the joint sum check borrows NORM_TOLERANCE for a different quantity; `+ 1e-9` in `advance_to` is the dye grid's guess (the Tier 13a audit). With ranges the first three go: a state is accepted when the range of its norm holds 1, a direction when the range of its length holds 1 (each input carrying its own least count); the clock decides by the ranges (A12.66) |
| D5 | measurement.py:58-63 | an outcome of probability below 1e-12 is refused | defect | run: an outcome of Born probability 1e-13 drawn by a legitimate u is refused, with no id. Any positive probability is a possible outcome. The only outcome to refuse is one whose probability's range is surely 0, and a draw within the rounding range of p(+1) leaves the outcome undecided: item 89 carries both outcomes (the counts become integer ranges) |
| D6 | two_spin.py:97-102 | the four-cell inverse distribution | defect | when the float sum of the four probabilities is below one, a draw in [sum, 1) falls through to (−1, −1) whatever its probability. At a = b on the singlet p(−1, −1) = 0, so a forbidden outcome is returned with probability up to 4.4e-16. The draw is to be scaled by the computed sum, or the last cell's range checked to hold a positive value |
| D7 | local.py:19-21; pauli.py:36-41 | a zero projection refused (A14c.2) | defect | run: the draw u = 0.0, legitimate, gives the pole and a run in the x-y plane fails. Bell's model is defined up to a null set of λ; the tie needs a rule in the model (sign(0) = +1 at each side, registered), and the refusal is no assumption's check |
| D8 | local.py:35-54 | the local model's S and σ | defect | ZeroDivisionError for fewer than two pairs (run); the σ is a bare float with no label (R1 local.py:54). A count below two is refused with an id (A14c.3) and the result is the Tier 12 `Estimate` (D13) |
| D9 | measurement.py:58; spinor.py:40; pauli.py:36; two_spin.py:25-26, 78, 94; beam.py:27-28; spin_beam.py:50-52, 80, 86, 195-219; spin_readings.py:28 | the ids on the refusals | defect | the draw-range checks cite A14c.1 (measurement, spinor, pauli) and A14c.2 (`measure_pair`), while draws are A14c.3's; the joint sum check cites A14c.2's "no undetected pair", while Born probabilities sum to one for any state and the check is the Born rule's rounding (A14c.1); the seed's type is checked in `measure_beam` with no id, and `add_spin_beam` and `add_spin_pairs` accept any seed, so a string seed fails at the first batch; the length check of `PairState` carries no id comment; `_finite_degrees` cites A14c.1, which says nothing of angles; `_batch` cites A12.66 with a message naming no id; `_count` cites none; the comment at spin_readings.py:28 cites A14c.3 on a line that raises nothing. The tool's R4 rows find no enforcing line for any of the three ids. No refusal is written for `enforce` |
| D10 | assumptions.py:20-76 | the registry | defect | A14c.1 bundles five conditions (unit norm, unit direction, ideal projective measurement, outcomes ±ħ/2, no orbital coupling); two of them admit no check, and the entry names neither as uncheckable. Missing: measurement independence (the settings drawn independently of λ, which Bell's theorem rests on and `SpinPairs._draw_batch` builds in by drawing the setting before λ); the loopholes of the data (locality, detection, freedom of choice), stated by the source and checkable by no line; the local model's tie rule (D7) |
| D11 | spin_readings.py:19-20; presets/tier14c.py:28, 59-68; two_spin.py:119-126 | the quantum value 2√2 and the local bound 2 as predictions | defect | bare floats (R1 rows); the local "prediction" is the point 2, while the local theory predicts the interval [−2, 2]; the computed S is a float that may lie past 2√2 by rounding. The quantum prediction is 2·sqrt(2) from Tier 0's sqrt, a range; the local one is `between(−2, 2)`; `chsh` returns a range, and Tsirelson's bound \|S\| ≤ 2√2 is a named function with its proof (section 4.2) that every computed S range meets |
| D12 | presets/tier14c.py:59-68; tier14c.md:91-96 | 2√2 set beside Hensen's S | defect | 2√2 is the ideal singlet with ideal readout at the optimal angles: a model. The source characterises its own state and readout and gives the S they lead to; that figure, read from the paper with its σ, is the prediction for this apparatus, or 2√2 carries a model error from the paper's fidelities (item 72), combined with the 0.20 in quadrature |
| D13 | spin_readings.py:23-64; local.py:51-54; system_readings.py:886-930 | the run's statistics | defect | σ's are written inline as `math.sqrt` (R1 rows), unlabelled, outside the one statistics family (`engine/tier12_thermodynamics/statistics.py`: `Estimate`, `standard_error`, `chi_squared`, `chi_squared_tail`, `verdict_of_separation`). A count's σ from the observed fraction is 0 at a fraction of 0 or 1 (a polarised beam along its own axis), and a verdict against the Born rule needs the σ of the null hypothesis, √(N p(1 − p)) with p the Born range. No χ² sets the counts against the Born probabilities: two cells for a beam (one degree of freedom), four per setting for a pair run (three each, twelve in all, the counts per setting fixed) |
| D14 | measurement.py:13-26 | ħ and the outcomes ±ħ/2 | defect | h exact by the 2019 SI definition, ħ = h/2π a float off by 7.7e-17 of itself, returned as a bare float in J s (R1, R3). ħ is a `Quantity` in J s whose range holds h/2π (π from Tier 0's range); h, as an SI defining constant, sits in a dataset record whose convention is "exact by definition" (BIPM, *The International System of Units*, 9th ed., 2019, table 1) |
| D15 | pauli.py:25-41; spinor.py:42-46; spin_beam.py:49-68 | directions and states from math.cos, math.sin, math.sqrt | defect | an angle enters as a plain number (R6 pauli.py:25) and leaves as Quantities of bare floats (R1). An analyser's direction is set by the scene and enters a prediction: its angle is a `Quantity` in radians and its components Tier 0's cos and sin ranges. A sampled state or hidden vector is a sample: its components may stay floats, labelled, provided the norm check (D4) holds for the rounded vector |
| D16 | bell_tests.py:17-20; DATA.md; tier14c.md:98 | the data the brief names | defect | Stern and Gerlach's two papers of 1922 (Z. Phys. 9, 349: the split; Z. Phys. 9, 353: the moment of silver, one Bohr magneton within the paper's stated error), Aspect, Grangier and Roger 1982 (PRL 49, 91), and the 2015 tests of Giustina et al. (PRL 115, 250401) and Shalm et al. (PRL 115, 250402) are absent. The trigger's two spots rest on no record, and the Stern–Gerlach preset compares nothing. The 2015 photon tests report the Clauser–Horne–Eberhard statistic and p-values; each is recorded in its own form with its own convention |
| D17 | tier14c.md:7, 102 | the trigger's citation and its moment | defect | the 1922 paper is Gerlach and Stern's (the test's docstring has the order right); "the measured magnitude of the deflection is one unit, the atom's spin magnetic moment" states no figure: the second paper's moment, μ_B within its stated error, with g ≈ 2 for the electron's spin, belongs in the lesson with its number |
| D18 | spin_beam.py:91-135; system_readings.py:886-905 | the outcome values ±ħ/2 as "spots" | defect | the spots carry the spin component in J s; a spot is a place on a plate. The trigger compares a band of places with two places, and the run draws no place. The apparatus (G6) gives each outcome its deflection |
| G1 | engine/tier14c_spin/ | three spins exactly (`tier15_onward.md`, row 14c) | gap | no state of three spins: the GHZ state (\|↑↑↑⟩ + \|↓↓↓⟩)/√2 and Mermin's combination ⟨XXX⟩ − ⟨XYY⟩ − ⟨YXY⟩ − ⟨YYX⟩ = 4 against the local bound 2 (Mermin, PRL 65, 1838 (1990)); the three-fold tensor product |
| G2 | engine/tier14c_spin/ | SU(2) and the exponential map (`mathematics_advanced.md` 2.4) | gap | no rotation of a spinor. exp(−iθ n · σ/2) = cos(θ/2) 1 − i sin(θ/2) n · σ (closed, since (n · σ)² = 1), composition, inverse, action on a state; the trigger of 2.4: θ = 2π sends ψ to −ψ while the Bloch vector returns. Turning the magnet's axis (`set_beam_axis`) is a rotation, and Larmor precession in a field is its time evolution |
| G3 | pauli.py | the algebra | gap | [σ_i, σ_j] = 2iε_ijk σ_k, σ_i² = 1, Hermiticity and tracelessness stated in the notes and checked by no line |
| G4 | measurement.py:45-49; two_spin.py:70-85 | the Born rule as one named function | gap | `probability` and `joint_probabilities` compute the same rule twice; one `born(state, projector)` on 2.2's types serves one spin, two and three. `measure` and `measure_pair` are one named sampler over the outcomes of a projective measurement |
| G5 | two_spin.py:83-85 | E(a, b) from the expectation value | gap | E is summed from four probabilities; ⟨(σ · a) ⊗ (σ · b)⟩ by 2.2's expectation value is the theory's form, and the two are to agree within their ranges (a test) |
| G6 | simulation/spin_beam.py | the Stern–Gerlach apparatus as a world (item 69) | gap | no gradient, mass, speed or plate: the deflection z = (μ_z ∂B/∂z / m)(L²/(2v²) + L D/v²) for a magnet of length L and a drift D, with Gerlach and Stern's figures from a record, would give the two spots as places and the classical band beside them |
| G7 | spinor.py; tier14c.md:13-19 | the unpolarised beam and entanglement's reduced state | gap | the beam is an ensemble of random pure states; its statistics equal those of the density operator 1/2 (the mean of \|ψ⟩⟨ψ\| over the uniform sphere), a fact proved nowhere; the singlet's reduced state of one side, also 1/2, and the partial trace are absent |

### The tool's 58 findings

| rule | rows | where | disposition |
|---|---|---|---|
| R1 | 36 engine, 7 simulation | complex literals and `complex()` (pauli.py:15-18, spinor.py:19-20, 46, two_spin.py:24, 51, 63); `math.sqrt`, `math.cos`, `math.sin` (pauli.py:27, 39, 41; spinor.py:43-46; two_spin.py:50; measurement.py:65; local.py:54; spin_beam.py:62; spin_readings.py:20, 28, 51, 55; presets/tier14c.py:28); ħ/2 (measurement.py:26) | D1, D2, D11, D13, D14, D15 |
| R2 | 2 | spinor.py:10, pauli.py:13 | D4 |
| R3 | 1 engine, 3 presets | measurement.py:13 (h); presets/tier14c.py:22, 25, 26 (the seeds 1922, 1964, 1969) | h is D14; the seeds are labels chosen for the run, no measured figure: the tool's rule reads them as figures, and each line names its seed as a seed (an exception for the tool's list) |
| R4 | 3 engine, 1 simulation | A14c.1 to A14c.3 with no enforcing line found; spin_beam.py:80 | D9, D10 |
| R6 | 1 engine, 4 simulation | pauli.py:25 (an angle as a number); spin_beam.py:102, 114, 149, 160 (time's `.value`) | D15; the clock is the shared `advance_to` pattern of the Tier 13a audit, decided by ranges under A12.66 |

## 3. Dimensions, vector notation and named laws

Directions are Tier 1 `Vector3`s of dimensionless quantities, combined with the Pauli matrices as scalar times
matrix (`along`); the hidden vector of the local model is a `Vector3`, and `a · λ` is the vector dot product. Every
other quantity of the tier is a bare float: amplitudes, probabilities, ħ in J s, correlations, S and the σ's (D1, D3,
D11, D13, D14).

The named laws: σ · n (`along`), the projector, the Born probability (`probability`, `joint_probabilities`), the
projective measurement with Lüders's after-state (`measure`), the product state (`tensor`), the singlet, the
correlation, CHSH and Bell's local model are named functions. Missing as named functions: Tsirelson's bound (D11),
the expectation value and the tensor product of operators as public mathematics (D2, G5), the χ² of a run against
the Born rule (D13), the rotation of a spinor (G2), the deflection in a field gradient (G6).

## 4. The proofs the sprints rest on

### 4.1 The Born probability as a range (D3, D4, D5)

Let ψ carry a proven range (a ComplexVector whose entries are discs) and P_s(n) be built from n's ranges. The
expectation ⟨ψ|P_s|ψ⟩ evaluated in disc arithmetic gives a disc holding the exact complex value for every ψ and n in
their ranges. For each such ψ and unit n the exact value is real (P_s Hermitian) and lies in [0, ‖ψ‖²], since P_s
is an orthogonal projector: ⟨ψ|P_s|ψ⟩ = ‖P_s ψ‖² ≤ ‖ψ‖². So the probability's range is the disc's real interval
intersected with [0, ‖ψ‖²'s upper end], and the disc's imaginary interval must hold 0 (a failure means a non-Hermitian
operator or a unit-norm violation: a held check under A14c.1). Σ_s P_s = 1 gives Σ_s p(s) = ‖ψ‖² exactly, so the
sum's distance from one is bounded by the range of ‖ψ‖², itself decided against 1 by the ranges (A14c.1). The fixed
tolerances 1e-12 have no role left.

An outcome by a draw u: the outcome is +1 when u < p(+1) surely (u below the range's lower end), −1 when u ≥ p(+1)
surely (u at or above its upper end), and undecided when u lies inside the range, whose width is a few units in the
last place. Under item 89 an undecided draw carries both outcomes: the run's counts become integer ranges (up in
[k, k + j], j the undecided draws so far). An outcome is refused only when its probability's range is the point 0,
since a draw cannot select it then.

### 4.2 Tsirelson's bound (D11)

For observables A, A′, B, B′ with eigenvalues ±1 (σ · a and the like, each squaring to 1), let C = A ⊗ (B − B′) +
A′ ⊗ (B + B′). Then C² = 4 · 1 + [A, A′] ⊗ [B, B′], and each commutator has operator norm at most 2, so ‖C²‖ ≤ 8 and
|⟨C⟩| ≤ 2√2 for every state (Tsirelson, Lett. Math. Phys. 4, 93 (1980)). For spin directions, [σ · a, σ · a′] = 2i(a ×
a′) · σ, so the commutators are largest at a ⊥ a′ and b ⊥ b′, and the singlet reaches the bound at the standard angles. A computed S range is checked to meet [−2√2, 2√2]; a range wholly outside refuses (a held check:
the quantum theory has no such value).

### 4.3 The statistics of a run (D13)

A beam of N atoms with Born probability p of +1 gives a binomial count k: mean Np, variance Np(1 − p). Under the
null hypothesis that the Born rule holds, the separation is (k − Np)/√(Np(1 − p)), with p's range giving the least
separation; χ² with one degree of freedom is its square. A pair run draws each pair's setting with probability 1/4,
so the counts N_k per setting are multinomial; given N_k, the four outcome counts of setting k are multinomial with
the Born probabilities p_k(s, t), and Pearson's χ² = Σ (n − N_k p)²/(N_k p) over the 16 cells has 12 degrees of
freedom (three per setting), read by `chi_squared_tail`. The σ of Ê_k given N_k is √((1 − E_k²)/N_k) with the Born
E_k under the null hypothesis; the estimate with Ê_k is a labelled `Estimate`. The four Ê_k are independent given
the N_k, so S's variance is their sum.

### 4.4 The local model's tie (D7)

λ uniform on the sphere meets the great circle a · λ = 0 with probability 0, so any rule on that circle leaves E(a, b)
and the bound unchanged. In floats the draw u = 0 lands there for directions in the x-y plane. The model is completed
by sign(0) = +1 at both sides' sign function, registered as part of the model (A14c.2); the runs' statistics are
unchanged and no legitimate draw refuses.

## 5. The simulation's checks

| id | where | how it is enforced | verdict |
|---|---|---|---|
| A14c.1 | spinor.py:21-23; pauli.py:46-49; two_spin.py:27-29; measurement.py:18-20; spin_beam.py:40-46 | the norm of a state and of a pair state, the length and the axis count of a direction, the sign ±1: each raises with the id | the checks stand; their tolerances are D4; the draw checks cite the wrong id (D9); ideal projective measurement and no orbital coupling admit no check, unstated (D10) |
| A14c.2 | local.py:17-21; two_spin.py:78-79, 94-95; spin_beam.py:215-216, 236, 244-246 | the hidden vector's length; the zero projection; the joint sum; the model's name; settings fixed before a run | locality holds by the signatures of `alice` and `bob` (tested); the zero projection is D7; the joint sum is the Born rule's (D9) |
| A14c.3 | spin_readings.py:28 (a comment); beam.py:27-28 (no id); spin_beam.py:105-108, 152-153 | the seed kept and the generator reset to it | reproduction holds (H14); no line refuses under the id, a non-integer seed passes the Scene's calls (D9) |
| A12.66 | spin_beam.py:79-82, 114-119, 160-164 | a batch per whole step | the batch check names no id in its message; the clock's `+ 1e-9` is the Tier 13a audit's |

## 6. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes on `wip/tier14c`, with a test that would have caught the defect. Line
numbers are those of cdbaa3eb. Each refusal is written as `enforce("A14c.n", holds, message, Error, lift=KIND)`
(`creative_mode.md` section 1); until `enforcement.py` lands on `main` and is merged into the branch, a sprint writes
the same check as a raise naming the id, with a `# enforce: KIND` comment, so the routing sprint converts it line for
line. Sprints 1 to 14 stand on what the branch has. Sprints T1 to T6 wait on the Tier 14a audit's `Complex` (2.1)
and operator (2.2) sprints. Sprints U1 and U2 build SU(2) here, where 2.4 places its trigger, after T2. The rest
follow.

### Sprint 1: a small Born probability is an outcome (D5, A14c.3)

In `measurement.measure`, ZERO_PROBABILITY goes. The outcome −1 is taken when u ≥ p(+1); the call refuses only when
the computed p of the drawn outcome is 0.0 (the draw fell in a rounding gap), naming A14c.3 (`# enforce: EVENT`).
Test: `measure(Spinor(√(1 − 1e-13), √1e-13), AXIS_Z, 0.9999999999999999)` returns −1 and a unit-norm state.

### Sprint 2: the four-cell draw (D6, A14c.3)

In `two_spin.measure_pair`, the draw is scaled by the computed sum of the four probabilities before the cumulative
walk, so no draw falls past the last cell; a cell whose probability is 0.0 is skipped. Test: on the singlet at a = b,
10⁵ seeded draws and the draw 1 − 2⁻⁵³ return no (1, 1) and no (−1, −1).

### Sprint 3: the local model's tie (D7, A14c.2; section 4.4)

`local._sign_along` returns +1 at a projection of exactly 0, the rule written in A14c.2's statement and in the
module's docstring; the refusal on that line goes. Test: `alice(in_plane(0), on_sphere(0.0, 0.3))` returns +1, and a
local run of 4000 pairs keeps S within 3σ of 2.

### Sprint 4: the local model's estimate (D8, A14c.3)

`local_chsh` refuses fewer than two hidden vectors naming A14c.3 (`# enforce: INPUT`) and returns
`statistics.Estimate` (Tier 12) labelled "statistical: the standard error of the mean of the per-pair terms". Test:
one vector raises ValueError naming A14c.3; two give an Estimate.

### Sprint 5: the ids on their lines (D9)

The draw-range checks at measurement.py:58, spinor.py:40, pauli.py:36 and two_spin.py:94 cite A14c.3; the joint sum
check at two_spin.py:78 cites A14c.1 with the message "the Born probabilities sum to the state's norm";
`PairState`'s length check, `_count` and `_batch` name their ids in their messages (A14c.1, A14c.3, A12.66);
`_finite_degrees` cites A14c.1 once its statement names a direction's angle as finite; `add_spin_beam` and
`add_spin_pairs` refuse a seed that is no integer, naming A14c.3, and `beam.measure_beam`'s seed check names it too.
The comment at spin_readings.py:28 goes. Each line carries its `# enforce:` kind. Test: a string seed refused at
`add_spin_beam` naming A14c.3; `tools/rigor_audit.py` reports no R4 row for the three ids.

### Sprint 6: the registry (D10)

A14c.1's statement lists its five conditions and names the two with no check (ideal projective measurement; no
orbital coupling) with the reason. A new A14c.4 states measurement independence, the settings drawn independently of
λ, enforced in `SpinPairs._draw_batch` by drawing the setting before λ from the one stream (a test reads the draw
order). A new A14c.5 states the loopholes of a measured S, as each source gives them, with no check possible. A14c.2's
statement gains the tie rule of Sprint 3. Test: `tests/test_tier14c_assumptions.py` asserts the five ids and each
check's citation.

### Sprint 7: the predictions as ranges (D11; section 4.2)

`two_spin` gains `QUANTUM_CHSH = 2 · sqrt(2)` from Tier 0's sqrt (a range) and `LOCAL_CHSH = between(−2, 2)`;
`spin_readings` and the BELL_CHSH evidence read them; the local row compares Hensen's S with the interval. Test: the
range of QUANTUM_CHSH holds 2√2 to 50 digits; the local row's least separation is 2.1σ.

### Sprint 8: Tsirelson's bound named (D11; section 4.2)

`two_spin.tsirelson_bound()` returns QUANTUM_CHSH; `chsh` checks its result against [−2√2, 2√2], by the ranges once
T5 lands, and on floats until then with the bound widened by four units in the last place, the derivation on the
line. The proof goes into the notes. Test: S at the standard angles lies within the bound; a fabricated correlation
set with S = 3 refuses naming A14c.1.

### Sprint 9: the run's statistics in one family (D13; section 4.3)

`spin_readings` builds each σ with `statistics.standard_error`, or with a binomial σ as a named function
`binomial_sigma(n, p)` in `engine/tier12_thermodynamics/statistics.py`, returning `Estimate`s labelled
"statistical"; the beam's σ under the Born rule uses the Born p. Test: a polarised beam along its own axis reports
σ = 0 under the Born p = 1 and a separation of 0, and an unpolarised one reports √(N/4).

### Sprint 10: χ² against the Born rule (D13; section 4.3)

`spin_readings.beam_chi_squared` (one degree of freedom) and `pair_chi_squared` (16 cells, 12 degrees of freedom),
with `chi_squared` and `chi_squared_tail`; STERN_GERLACH_SILVER gains an evidence row: the run's counts against the
Born prediction, with its verdict. Test: the preset's seed gives a tail above 0.0027 (3σ); a beam drawn with p = 0.6
in place of 0.5 over 10⁴ atoms is flagged.

### Sprint 11: ħ as a quantity (D14)

A dataset record of the SI defining constants (h, e, k_B, N_A, c) with BIPM's brochure as source and the convention
"exact by definition"; `measurement.HBAR` a `Quantity` in J s built from it and Tier 0's π; `outcome_value` returns
a Quantity. Test: HBAR's range holds h/2π to 50 digits; its dimension is J s.

### Sprint 12: Stern and Gerlach's records (D16, D17)

From the two papers (Z. Phys. 9, 349 and 353, 1922) read in full: the split's width, the field gradient, the beam's
temperature or speed, and the moment of silver with its stated error, each with its least count, in
`simulation/datasets/stern_gerlach.py`; the lesson's citation corrected to Gerlach and Stern and the moment given
with its number. Test: the record holds each figure as printed with its uncertainty.

### Sprint 13: the 2015 photon tests (D16)

Giustina et al., PRL 115, 250401 and Shalm et al., PRL 115, 250402, read in full: each test's statistic in its own
form (the Clauser–Horne–Eberhard J, the p-value) with the source's convention, beside Hensen's in `bell_tests.py`.
Aspect 1982 waits on question 5. Test: each record holds its figures as printed.

### Sprint 14: Hensen's own prediction (D12)

From Hensen et al.'s text: the S expected from the characterised state and readout, with its σ, recorded as the
apparatus's prediction; the evidence sets it beside the measured S, and 2√2 keeps its row with the model error of the
ideal state (item 72). Test: the combined σ is the quadrature sum.

### Sprints T1 to T6: the typed sprints (D1 to D4, D15, G4, G5), after the Tier 14a audit's 2.1 and 2.2 sprints

- T1: `Spinor` and `PairState` become `ComplexVector`s of `Complex`; the norm check decides by the range of ‖ψ‖²
  (A14c.1, HELD); NORM_TOLERANCE goes. Test: (1/√2, 1/√2) from floats is accepted with its range; norm 2 refused.
- T2: the Pauli matrices and the identity as `Operator`s; `along(n)` as Σ n_i σ_i, scalar times operator; the
  Hermitian check of σ · n; the algebra of G3 as tests ([σ_x, σ_y] = 2iσ_z, σ_i² = 1, each range holding the exact
  value).
- T3: one `born(state, projector)` (section 4.1) returning a probability range in [0, 1], used by `measure` and
  `measure_pair`; the undecided draw carries both outcomes (question 2). Test: a draw inside p's range yields count
  ranges one wide.
- T4: the tensor product and the expectation value from 2.2 in place of `_kron` and `_expectation`; E(a, b) as
  ⟨(σ · a) ⊗ (σ · b)⟩, tested against the sum over probabilities within their ranges (G5).
- T5: `chsh` returns a range; Sprint 8's check decides by the ranges.
- T6: `in_plane`, `analyser_direction` and `in_plane_direction` take an angle `Quantity` in radians and build their
  components from Tier 0's cos and sin; UNIT_TOLERANCE goes. The sampling maps (`on_sphere`, `from_uniform`) keep
  floats, labelled as samples.

### Sprints U1 and U2: SU(2) (G2; `mathematics_advanced.md` 2.4), after T2

- U1: an `SU2` element exp(−iθ n · σ/2) = cos(θ/2) 1 − i sin(θ/2) n · σ, with composition, inverse and the action on
  a spinor, each a range. Test, 2.4's trigger: θ = 2π sends ψ to a range holding −ψ, θ = 4π to one holding ψ, while
  the Bloch vector returns at 2π.
- U2: `set_beam_axis` turns the measured direction by an SU(2) element's action on σ · n; Larmor precession of a spin
  in a uniform field as its time evolution, with a preset.

### Sprints V1 and V2: three spins (G1)

- V1: the three-fold tensor product, the GHZ state (|↑↑↑⟩ + |↓↓↓⟩)/√2, Mermin's combination as a named function,
  its quantum value 4 and the local bound 2, with the proof in the notes. Test: the value 4 at the x and y settings.
- V2: a seeded GHZ run in the Scene and a preset with its explainer.

### Sprints W1 to W3: the apparatus, the reduced state, the lesson (G6, G7, D18)

- W1: the Stern–Gerlach world: mass, speed, gradient and lengths from Sprint 12's record; each outcome's place on the
  plate by the deflection of G6; the classical band drawn beside it. Test: the two places lie at ±z within the
  record's least count.
- W2: the density operator 1/2 of the unpolarised beam and the singlet's reduced state, with the partial trace on
  2.2's types; the proof that the ensemble of uniform pure states has the same statistics. Test: the reduced state's
  range holds 1/2.
- W3: the lesson takes the derivations of section 4 (the Born range, Tsirelson's bound, the statistics, the tie rule).

## 7. For the owner

1. The complex type. The typed sprints can use Tier 11d's `Complex` (on `main`, rectangular: two `Quantity` parts)
   now, or wait for the disc of `mathematics_advanced.md` 2.1 from the Tier 14a audit's sprints. Recommendation:
   wait, so one complex type serves 11d, 14a and 14c; Sprints 1 to 14 do not need it.
2. A draw that falls inside the rounding range of a Born probability. The run can carry both outcomes (item 89: the
   counts become integer ranges, at a rate near 10⁻¹⁶ a draw), or refine the probability and refuse when it stays
   undecided. Recommendation: carry both outcomes; the counts' ranges are then a proven enclosure of the true run.
3. The local model's tie. The great circle a · λ = 0 has probability 0; the model can give +1 there, or redraw λ.
   Recommendation: +1, registered in A14c.2: no statistic changes and the stream's order is kept.
4. The local bound beside Hensen's S. Set as the interval [−2, 2], the convention of `docs/guides/data.md` reads 2.42 ± 0.20
   as agreeing with locality at 2.1σ; the paper's exclusion is its p-value of 0.039. Recommendation: keep the σ
   verdict as the comparison and show the source's own test (its p-value and its analysis) as a second, labelled row.
5. Aspect, Grangier and Roger 1982. Its APS page refuses this sandbox. Recommendation: the owner supplies the PDF or
   names a permitted copy; until then the record stays empty, as the branch has it.
6. The model error of 2√2 for a real apparatus. Recommendation: read Hensen's own expected S from its
   characterisation (Sprint 14) and use it as the apparatus's prediction, with 2√2 kept as the ideal with its model
   error.
7. The SI defining constants. Recommendation: one dataset record with the convention "exact by definition", read by
   every tier that uses h, e, k_B, N_A or c.
8. SU(2) on this branch. `mathematics_advanced.md` 2.4 places it in a re-opening of 14c. Recommendation: build it here
   (U1, U2) after T2, since the tier's magnet already turns the measured direction.
9. Stern and Gerlach as a world (item 69). Recommendation: yes (W1), with the 1922 figures, so the trigger sets the
   band against two places on the plate.

## 8. The merge into `main` (2026-10-16, owner item 110)

`prep/tier14c` (7bb91916: `wip/tier14c` and this audit on `main`) merged by the branch gate of item 110, reviewed by
the merge lane, with the flows of 13a beside the spin systems in `system_readings.view_rows` and `viz/systems_view.py`.
Done at the merge: 14c's engine assumptions joined `readings.assumptions_held` and `docs/ASSUMPTIONS.md` (A14c.1 to
A14c.3 were in no table); D6, the joint draw scaled by the probabilities' computed sum and kept off any outcome of
probability zero; D11, 2√2 in the evidence is Tier 0's range of 2·√2 and the local row is labelled as the bound; D12,
the 2√2 row and the explainer say it is the ideal singlet's value with the apparatus's model error not carried; D3
and D13, the spin readings, rows and views carry the label of statistical estimates computed in floats.

Open, as sprints on `main`: D1 and D2 (the complex disc and the operator type), D4, D5, D7 to D10, D11's ranges for S,
D12's model error from Hensen's characterisation, D13's χ² and the statistics family, D14 to D18, and the gaps. The
view computes the gaps in σ it prints (`viz/spin_view.py`, `paint_pairs`), a computation that belongs in the readings.

