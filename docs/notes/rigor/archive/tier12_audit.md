# Tier 12's thermodynamics: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 12). It audits `physics/thermodynamics/` on `main` at 6fef1932, and the simulation code that enforces its
assumptions. The tier is the largest of the sweep (4777 lines, 351 tool findings), so the audit follows the brief's
order: the core is audited in full (`gas.py` with `meeting.py`, `arithmetic.py` and the cells' margin;
`distributions.py`; `equations_of_state.py`; `kinetic.py`; `fluctuations.py`; `brownian.py`; `einstein.py`;
`counting.py`; `ising.py`; `ising_exact.py`; `montecarlo.py`; `statistics.py`; the registry), and the rest
(`transport.py`, `van_der_waals.py`, `walls.py`, `piston.py`, `moving_wall.py`, `cycles.py`, `cells.py`, `heap.py`,
`units.py`, and the line-level reading of the thirteen simulation modules) is listed by module with its tool findings
and a sprint to audit each (section 6, sprints A1 to A8).

`exponential.py` belongs to `docs/notes/rigor/elementary_functions_audit.md`: exp, log, power, log_of_whole, the hyperbolic
functions and atanh hold there (its rows for `tier12 exponential.py:33` to `:115`); their width defects are its D6
and D12; S13 moves them to Tier 0 and leaves `mean_of_means`, `elliptic_k` and `derivative` here; `mean_of_means` is
one of the five arithmetic-geometric means of its D15, made one named function by its S25. They are cited here and
audited there. `Quantity` belongs to the Tier 0 audit, `Vector` to the Tier 1 audit, Tier 4's elastic formula to the
Tier 2 to 4 audit, and Tier 5's dual numbers (`partial`, A5.18) to the Tier 5 audits.

Line numbers are those of 6fef1932. The runs are two scratch scripts: every closed form against the same quantity
worked to 60 digits in `decimal` (series with positive terms, Γ of half-integers from √π), the Ising lattice's
partition function against every state counted in exact integers, and a proven gas of 40 discs.

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every
rounding counted. Each operation was also asked whether its refusals raise with an assumption id on the line of the
check and go through one named `enforce` (owner items 81 and 88, `docs/project/plans/creative_mode.md` section 1); whether
each comparison decides by the ranges (item 76) and what it does with an undecided branch (item 89); whether it is
written in vector notation with dimensions; whether the law it computes is a named function; whether a truncated
model carries its model error (`docs/guides/data.md`, "A model's own error"), the thermodynamic passage above all (item 86,
`docs/project/plans/discrete_to_continuous.md`, row "Molecules as a gas with a pressure and a temperature"); whether a
statistic is a named function with its derivation, labelled as an estimate with its error, from a seeded and
recorded stream; and whether each tolerance names its derivation.

The runs:

- `meeting.discs_meet` on 3000 random pairs of discs (places within 3 nm, speeds within 900 m/s, radii 0.1 to 0.5
  nm), each float input taken as exact: 171 pairs decided to meet, and each moment's range holds the 60-digit root
  c/(√D − b): 0 failures, relative width at most 5.1e-14.
- Kaufman's ln Z of the 3 × 3 and 4 × 4 tori (`ising_exact.log_partition_torus`) against ln Σ g(B) e^(KB) over every
  state counted by `density_of_states`, at K = 0.1, 0.3, 0.4406868 (T_c), 0.6 and 1.0: 10 checks, 0 failures, width at
  most 4.4e-13. `exact_averages` of the 3 × 3 lattice at t = 2.5, h = 0.1: the energy and ⟨|m|⟩ hold the 60-digit
  values (width 6.7e-15).
- `distributions.lower_gamma` against the 60-digit P(s, x) at s = 1/2 to 3 and 10.5, x from 1e-8 to 50: the worst
  case is P(10.5, 1e-8), returned as 1.96e-19 where the value is 8.40e-92 (D6).
- `distributions.incomplete_beta` against the 60-digit hypergeometric series at a = 1, 1.5 and b up to 1498.5:
  worst relative error 1.5e-12, at I(1.5, 1498.5; 1e-6) (D6).
- `equations_of_state.sound_speed`'s central difference of η Z at step 10⁻⁶ against the exact slope of Henderson's
  η Z: relative errors 3.0e-12 (η = 0.05), 3.7e-11 (0.3) and 4.6e-11 (0.6); the docstring claims an error near 10⁻¹²
  (D7). The rounding of a difference of step h is near u/h = 1.1e-10 of the value, larger than the truncation h².
- Ising across the critical point: `spontaneous_magnetization` and `energy_per_spin` at t = T_c ± 10⁻⁶ raise Tier 0's
  `IndeterminateError`, naming no A12 id; `mean_field_magnetization` on the square lattice at t = 4 ± 10⁻³ returns 0
  alone, and at t = 4 − 10⁻¹² raises "not bracketed" although the root exists (D12).
- A proven gas of 40 discs of radius 1.5 nm in a 100 nm square at 300 m/s, seed 5: the first disc's proof ends at 1.9
  collisions per disc and half the discs' at 3.1, every loss "an undecided meeting" (16) or "a lost partner" (4).
  Krylov's estimate (`kinetic.horizon`, start error 2⁻⁵³ L) puts the horizon at 11.2 collisions, the growth factor
  2λ/σ at 19.6. The gas's energy then reads 3.206e-19 ± 6.1e-21 J (D3, D5).

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken), gap (the result holds and is wider than it need be, or a piece the theory uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | meeting.py:12-35 | the moment two discs meet, the root of \|dx + t dv\|² = σ², as a range, decided only where b < 0, D > 0 and c > 0 are proven (A12.3, A12.4) | holds | c/(√D − b) is the smaller root with no subtraction of near equals; with b surely negative and D surely positive the divisor is surely positive, and interval evaluation encloses the root for every input in the ranges; 171 meetings, 0 failures |
| H2 | meeting.py:54-74 | the moment a disc's edge reaches a plane (A12.3) | holds | gap/speed with the speed surely positive and the gap surely non-negative: one division of ranges |
| H3 | gas.py:240-242, 402-411 | the order of one disc's own candidate events decided by ranges (A12.4) | holds within one disc's list | the four candidates of lowest lower end are kept; if the chosen event is not among them, four others have lower ends at or below its own, so the check finds one; else every rival is in the list. Rivals predicted by other discs are D1 |
| H4 | gas.py:467-474 | the outcome of a proven meeting, Tier 4's elastic formula on ranges (A12.3) | holds | `collisions.elastic` on Vectors of quantities, at the meeting's moment range |
| H5 | gas.py:126-132, 270-272 | the cells' margin: a disc whose range stays within the margin meets only discs in its block of cells (A12.14) | holds, except G1 | two centres within σ_a + σ_b ≤ w of each other, each within m = (W − w)/2 of its nominal place, have nominal places within w + 2m = W, the narrowest cell, so in neighbouring cells |
| H6 | gas.py:91-94, 413-427 | a mirror reflection exact; a lost disc's events stale through its count (A12.5) | holds | one component's sign turned; the count moves on, so no event is taken on a range the disc no longer has |
| H7 | equations_of_state.py:25-52, 71-131, 160-163 | Henderson's Z = (1 + η²/8)/(1 − η)², Carnahan and Starling's (1 + η + η² − η³)/(1 − η)³, F(η) = ∫(Z − 1)/η dη, the adiabat (d/2) d ln T = Z d ln η, the walls' excess c₂ = 2/3, c₃ = π/4 (A12.19, A12.35, A12.95) | holds as mathematics | (Z_H − 1)/η = (2 − 7η/8)/(1 − η)² = (9/8)/(1 − η)² + (7/8)/(1 − η), integrated: 9/(8(1 − η)) − (7/8) ln(1 − η) − 9/8; (Z_CS − 1)/η = (4 − 2η)/(1 − η)³ and the derivative of (4η − 3η²)/(1 − η)² is the same; ∫₀^σ∫_z^σ 2√(σ² − y²) dy dz = (2/3)σ³ and ∫₀^σ y π(σ² − y²) dy = πσ⁴/4. The floats are D7, the model errors D8 |
| H8 | equations_of_state.py:55-68; fluctuations.py:29-46 | c² = (kT/m)[d(ηZ)/dη + 2Z²/d]; S(0) = 1/[d(ηZ)/dη] (A12.93) | holds as mathematics | (∂P/∂ρ)_S = (∂P/∂ρ)_T + T(∂P/∂T)²_ρ/(ρ²c_v) with c_v = (d/2)k/m gives the second term 2kTZ²/(md); the slopes of Henderson's and Carnahan and Starling's η Z written in `structure_factor` check by differentiation |
| H9 | kinetic.py:17-57 | λ = 1/(√2 n s), s = 2σ or πσ²; ⟨v⟩; the wall's kick rate; the pressure's relative scatter √(4/(πRτ)) | holds as mathematics | for a compound Poisson sum of kicks 2mv_n the relative variance is ⟨J²⟩/(Rτ⟨J⟩²), and the flux-weighted v_n has ⟨v_n²⟩/⟨v_n⟩² = (2kT/m)/(πkT/2m) = 4/π in any number of axes. The floats and labels are D7 |
| H10 | brownian.py:68-79, 177-196 | Ornstein's ⟨x²⟩ = 2D[t − τ(1 − e^(−t/τ))] with departure at most τ/t; N_A = RTt/(3πηa⟨x²⟩); the delta method's var ln R | holds as mathematics | τ(1 − e^(−t/τ))/t ≤ τ/t; ⟨x²⟩ = 2Dt with D = RT/(6πηaN_A); ln R = ln m₁ − ½ ln m₂ gives var r/m₁² + ¼ var r²/m₂² − cov(r, r²)/(m₁m₂). The backflow bound is D8 |
| H11 | einstein.py:1-11, 58-62 | ⟨Δx⟩_F = F⟨Δx²⟩/(2kT) at every t in linear response; the jackknife's √((n − 1)/n Σ(θᵢ − θ̄)²) (A12.102) | holds as mathematics | both are (F/kT) and 2 times ∫₀ᵗ(t − s)C(s)ds; Efron's leave-one-out variance. The force's second order is D8 |
| H12 | counting.py:26-52, 129-156 | Ω(N, q) = C(q + N − 1, q), the pair's table, the urns' and Kac's ring's states, exact integers; ln Ω a proven range (A12.61, A12.77, A12.78) | holds | `math.comb` and integer sums; Kac's ring by exclusive or, exactly reversible; `log_of_whole` holds (elementary functions audit) |
| H13 | ising.py:41-66, 106-167 | the bond sum and magnetization kept as integers by every Metropolis and Wolff flip (A12.63, A12.64) | holds | a flip changes the bond sum by −2s Σ neighbours; a cluster's by −2·sign Σ over bonds leaving it, each counted from inside once (on a side of 2 the doubled neighbour is the doubled bond, consistently); `int(u·count)` < count for every float u < 1, since u·count rounds below count for count < 2⁵³ |
| H14 | ising_exact.py:73-123 | Kaufman's ln Z of a torus, its energy and heat capacity by dual numbers (A5.18) | holds, except D11 | 10 checks against counting, 0 failures; `exponential.derivative` is Tier 5's dual-number `partial`, exact within its range: `operators_inventory.md` row 51 calls it a central difference, which it is not |
| H15 | ising_exact.py:126-175, 211-264 | the ring's transfer matrix; the chain's m and correlation length; the counted lattice's canonical averages, each a range | holds, except D11 | λ₋ > 0 exactly when K > 0, so ln(1 + (λ₋/λ₊)^N) is defined; `top` is any float and cancels in every ratio; the 3 × 3 run holds |
| H16 | ising_exact.py:183-208 | Weiss's root between two points whose gaps are proven of opposite signs (A12.65) | holds while it runs | the ends move only to a middle whose sign is proven; it stops where the sign is undecided and returns the hull. The decisions before the loop are D12 |
| H17 | montecarlo.py:52-112; statistics.py:56-126 | Sokal's integrated time with window c = 6; Flyvbjerg and Petersen's blocking; the χ² tail e^(−χ²/2) Σ_(j<k)(χ²/2)^j/j! for even degrees; the jackknife over blocks (A12.6, A12.8, A12.62) | holds as named functions | each derivation stated and cited; each result an `Estimate` labelled statistical. Duplicates and the errors of the errors are D14 |
| H18 | simulation/gases.py:66, 87, 197; simulation/brownian.py:77; simulation/demon.py:44; simulation/systems.py:55 | random streams seeded and recorded (A12.18, A12.23, A12.67) | holds | each a `random.Random` of a recorded seed (string seeds hash by SHA-512 in Python's seeding, stable across runs); places, velocities and walls from separate streams. The generator's name is G7 |
| H19 | simulation/datasets/brownian.py:120-200; simulation/datasets/thermal.py:1-79 | Perrin's displacements and counts, Chaudesaigues's series, Boyle's table, each a record with source and σ convention | holds, except D18 | ring counts with Poisson σ = √n; ratios with the delta method's σ; Boyle's σ from scatter about D·A constant (DATA.md rule 3), its circularity stated in the module |
| D1 | gas.py:221-253, 402-411, 438-442 | two events of one disc whose moments the ranges cannot order end its proof (A12.4) | defect | `_order_undecided` reads the candidates each disc chose at its own last change of course. A meeting of B with C, predicted by C after B last chose (C's own change of course pushes it under C alone), is in neither A's nor B's list, so an A–B meeting popped first on its nominal moment, with ranges overlapping the C–B meeting's, is taken as proven. The order is then decided on the midpoint, which item 76 forbids |
| D2 | gas.py:159-177 | every disc starts inside the box and no two overlap (A12.3) | defect | decided on nominal floats: `lo + r <= c <= hi - r` on `.value` and `gap.dot(gap) < (r + r)**2` in binary64; a start within rounding of contact passes or fails by the rounding (item 76) |
| D3 | gas.py:135-137, 461, 511-518, 578-586, 693-697; diagnostics.py:80-88 | the virial Σσ\|J\|, each wall's kicks, the heat each wall gives, the pushes' work, the gas's energy | defect | bare floats from nominal velocities while the discs are proven; `energy()` turns a lost disc's nominal velocity into an exact quantity, so its "range" (run: ± 6.1e-21 J) does not hold the true energy once any disc is lost. the proven range A12.1 names is the start energy's |
| D4 | gas.py:605-616 | the measure the centres reach and a wall's size (A12.33) | defect | `math.prod` of floats: bare numbers with no units or ranges (rule 1, 2) |
| D5 | gas.py:429-454, 484-494; assumptions.py:66-90, 171-176; kinetic.py:37-44 | at its first undecided event a disc's proof ends and it runs on in binary64 (A12.4, A12.5, A12.27) | defect | item 89 asks the step to be subdivided and decided again, then the run to carry the covering range of every outcome; here the proof is dropped at once and the place carried as a nominal float with no range. The covering range of a lost disc's place is the box; past the horizon the readings are statistics of an ensemble the binary64 trajectory samples, and they are labelled per disc (`proven`) but not per reading. The horizon is not stated on any reading: `kinetic.horizon` returns a bare float with no label, takes ln of 2λ/σ without refusing where it is at most 1 (a dense gas), and is Krylov's estimate of the information horizon, while the run shows the proof horizon at 2 to 3 collisions per disc (G8) |
| D6 | distributions.py:20-67, 70-104, 143-146, 158 | the cumulative shares of Maxwell and Boltzmann, the shell, effusion; the incomplete beta (A12.8, A12.9, A12.39) | defect | bare floats from `math.exp`, `math.erf` and `math.lgamma`, which carry no error bound; `lower_gamma` steps P(s + 1) = P(s) − x^s e^(−x)/Γ(s + 1) upward and cancels (run: P(10.5, 1e-8) = 1.96e-19 against 8.40e-92), and P(1, x) = 1 − exp(−x) loses relative accuracy as x → 0; the clamp to [0, 1] hides the sign; `incomplete_beta`'s Lentz loop stops at an underived 1e-15 and its front factor subtracts lgammas near 10⁴ (run: 1.5e-12 relative); s tested as half-integer by `1e-12` on a float; the expected counts enter χ² with no error |
| D7 | equations_of_state.py (all); kinetic.py (all); fluctuations.py:29-57; brownian.py:35-66, 166-205; counting.py:55-58 | the laws of the gas and the grain as functions | defect | bare floats with no units and no ranges (rules 1 and 2): Z, P = NkT/V, c, λ, ν, ζ = 6πηa, D = kT/ζ, τ, the scale height, N_A. `sound_speed`'s slope by a difference of step 10⁻⁶ errs by up to 4.6e-11 (run), not "near 10⁻¹²"; `shock_speed`'s step 10⁻⁴ is underived; `piston_front`'s bracket "proven" is a sign of floats, its `1e-12` and `1e-13` underived, and [c, c + 4u] a guess that refuses where it fails |
| D8 | equations_of_state.py:25-32, 80-101; brownian.py:32, 76-91; fluctuations.py:27; einstein.py:73-77 | each truncated model carries its model error (rule 7; items 72 and 86) | defect | (a) Henderson's and Carnahan and Starling's Z carry none: Henderson's expansion 1 + 2η + 3.125η² + 4.25η³ against the hard discs' virial series 1 + 2η + 3.1280η² + 4.2578η³ (B₃/B₂² = 4/3 − √3/π), Carnahan and Starling's integers 4, 10, 18, 28, 40 against 4, 10, 18.365, 28.224, 39.815 (Clisby and McCoy, J. Stat. Phys. 122, 15, 2006). (b) The walls' excess is first order and its accuracy sourced to the runs it is judged by, which `docs/guides/data.md` excludes. (c) Stokes's drag carries no model error where Oseen's computes it, 3Re/8 with Re on the radius. (d) The backflow term 2√(τ_f/(πt)) is the leading term of the hydrodynamic memory (Hinch, J. Fluid Mech. 72, 499, 1975), called "at most" with no proof. (e) `MODEL_ERROR = 0.03` for S(0) has no source or derivation. (f) The delta method's ratio error is first order in 1/n, unlabelled. (g) Einstein's relation in the gas is exact at F → 0; the force's second-order share is not computed |
| D9 | brownian.py:32, 82-91; fluctuations.py:37 | refusals by fixed thresholds | defect | `MOST_REYNOLDS = 0.01` and `check_walk`'s `most = 1e-3` are fixed shares, which `docs/guides/data.md` excludes as a refusal rule; a model is refused only where its expansion breaks down. η < 0.5 for S(0) is the freezing of hard discs and spheres, a physical figure with no record (D18) |
| D10 | (none); simulation/gas_readings.py | molecules as a gas with a pressure and a temperature: the thermodynamic limit (item 86) | defect | no assumption names the passage, its criterion (N in the averaging volume, the averaging time against the collision time) or its model error; the readings carry the measured scatter (the 1/√N fluctuation, as a block-averaged σ) but not the ensemble's own correction: an isolated gas of N discs is microcanonical, and one disc's speeds follow the shell (`shell_marginal`), which departs from Maxwell and Boltzmann's law at order 1/N |
| D11 | ising_exact.py:88, 243 | the angle πl/n and m = M/N as ranges | defect | `float(l) / float(n)` and `float(moment) / sites` are rounded quotients taken as exact by `Quantity` arithmetic (A0.10): 1/3 and 1/9 are not binary64 numbers. The runs held because the ranges are 10³ times wider than the slip; the enclosure is unproven |
| D12 | ising_exact.py:47-70, 183-198 | Yang's m, Onsager's u and Weiss's m on a range of t | defect | `t.value >= z` and `h.value == 0.0` decide on the midpoint (run: t = 4 ± 10⁻³ gives 0 alone, where [0, m(3.999)] is the set); at t straddling T_c Yang's and Onsager's raise Tier 0's IndeterminateError with no A12 id, where covering ranges exist (Yang's m lies in [0, upper]; Onsager's u is continuous through T_c, −√2 there, and rises with t); Weiss's lower end `1e-9` is underived and fails near z, where tanh's range cancels (elementary functions D12); the refusal is an `ArithmeticError` without the id |
| D13 | ising.py:90-103 | the acceptance table rounded, "the chain samples a temperature within 1e-15 of its own share of t" (A12.64) | defect | rounded acceptances need not satisfy Kolmogorov's cycle condition, so the chain's stationary law is not Boltzmann's at any one t; its distance from Boltzmann's is the perturbation of the transition matrix (a few units in the last place, plus the 2⁻⁵³ quantization of the uniform) times the chain's mixing time (Mitrophanov, J. Appl. Prob. 42, 1003, 2005), not 1e-15 |
| D14 | montecarlo.py:18-40, 95-112; statistics.py:22-53, 150-160; einstein.py:22-62; transport.py:94 | the statistics as one named family (rule 4; `operators_inventory.md` rows 214-236) | defect | two `Estimate` classes, three means, three least-squares lines, two jackknives; `einstein.relation` returns tuples where estimates belong; no estimate states the error of its error (Sokal's var τ ≈ 2(2W + 1)τ²/n; the blocking plateau read as the largest level, whose own error at 8 blocks is near 27 %); the verdict thresholds are `math.erfc` floats |
| D15 | einstein.py:31-36 | a sample's time in a window | defect | `start - 1e-15 <= t <= end + 1e-15` in seconds: an absolute tolerance with no derivation and no scale |
| D16 | 93 raises listed in section 5 | each refusal names its assumption and goes through one named check (items 81, 88) | defect | 93 of the 131 raises in `physics/thermodynamics` and the thirteen simulation modules name no id in their message; none goes through `enforce`; Tier 0's IndeterminateError escapes without an A12 id (D12) |
| D17 | assumptions.py:22-205; statistical_assumptions.py; simulation/gas_assumptions.py:51 | the registry says where each assumption is checked, or why it cannot be | defect | A12.1, A12.4, A12.5, A12.6, A12.7, A12.9, A12.11, A12.18, A12.19, A12.31, A12.32 and A12.34 name no raising line and say no check is possible: A12.1, A12.6 and A12.7 are definitions of readings, A12.4 and A12.5 are enforced by the loss of proof (D5), A12.18's raise lacks its id (gas.py:536), A12.19's model errors are D8. A12.40 and A12.98 are registered and cited nowhere |
| D18 | simulation/datasets/thermal.py:16-26; simulation/datasets/brownian.py:155-166; units.py:25; moving_wall.py:27 | measured figures with source and uncertainty (rule 3) | defect | Boyle's rows were "matched through a web search of that page"; "the page itself could not be fetched": the source was not read. Perrin's series VII's σ omits the grain radius's error (as its note states), so a verdict against today's N_A in σ overstates the tension. The dalton is CODATA 2018's in code; CODATA 2022 gives 1.66053906892(52) × 10⁻²⁷ kg. The freezing packings 0.69 and 0.49 are figures in code with no source or uncertainty |
| D19 | counting.py:55-58, 118-126, 159-162 | kT/ε of a solid, Kac's mean recurrence, the urns' relaxation, Kac's prediction | defect | float logs and powers where exact rationals or ranges exist; `2**count / math.comb(...)` overflows above N = 1023 |
| G1 | meeting.py:77-87; gas.py:337-349, 390-400 | a cell's crossing as bookkeeping (A12.14) | gap | the crossing's moment is a float; its rounding (a unit in the last place of t times v) places the nominal centre a hair on the wrong side of the edge, a slip outside the margin's budget, which H5 spends on the range alone. Below 10⁻¹⁵ of a cell; unproven |
| G2 | brownian.py:94-109; walls.py:89-104 | Gaussian draws by Box and Muller (A12.18) | gap | the transform's rounding (a few units in the last place of each draw) changes the sampled law by far less than the 1/√n resolution of any statistic; the bound is not written |
| G3 | ising.py:138 | Wolff's bond probability 1 − e^(−2/t) by `expm1` | gap | as D13, a rounded probability; Wolff's chain satisfies detailed balance for any p, so the error moves the sampled t by the rounding alone |
| G4 | distributions.py:157-163; statistics.py:117-126 | the χ² test's open last bin; the critical value | gap | the expected counts use `cumulative(top)` with 1 − P(top) < 10⁻¹² for the open bin, a bias of n·10⁻¹² unstated; `critical_value`'s bracket [0, 10k + 100] fails below a tail near e^(−60) and returns its top |
| G5 | ising_exact.py:253-254 | heat capacity and susceptibility from separate means | gap | sound and wide by the dependency of ⟨E²⟩ and ⟨E⟩²; the susceptibility uses ⟨\|m\|⟩, Binder's finite-lattice χ′, a convention the docstring does not name |
| G6 | statistics.py:14-17, 78-89 | verdict thresholds as floats | gap | a tail within a unit in the last place of 2.6998e-3 or 5.7330e-7 is decided by the float; a proven erfc (Tier 0) would decide by ranges |
| G7 | simulation/gases.py:66, 87, 197 | the stream's generator recorded | gap | the seed is recorded, the generator (MT19937, Python's seeding version 2) is not named in any run's record |
| G8 | gas.py; arithmetic.py | the horizon of proof against the horizon of information | gap | interval vectors lose the correlation of a disc's place and velocity at each meeting (the wrapping effect), so proof ends near 2 to 3 collisions where a rounding error of 2⁻⁵³ L would reach a diameter near 11. A representation relative to a reference trajectory (Lohner's, as Tier 5 has) would carry the proof toward the information horizon (question 1) |

### The tool's 351 findings

`docs/notes/RIGOR_AUDIT.md` lists 351 findings for `physics/thermodynamics`. Ruled: 177 defects, 18 gaps, 94 false
positives, and 62 left for the module audits of section 6 (in modules this audit did not read line by line).

R1, bare floats (176): 82 defects, 16 gaps, 31 false positives, 47 unruled.

- Defects. distributions.py (22: 26 to 67 the two special functions, 102-103 the effusion density, 146 the most
  probable speed; D6); equations_of_state.py (22; D7); kinetic.py (14; D7); brownian.py (14: 40, 72, 73, 73, 79, 79,
  123, 163, 168, 168, 168, 174, 186, 194; D7, D8); counting.py (4: 58, 58, 126, 162; D19); einstein.py (46, 62; D14);
  fluctuations.py (45, 52; D7); diagnostics.py:88 (the virial pressure, D3); statistics.py:160 (`line_fit`, D14).
- Gaps. brownian.py 99, 99, 101, 101, 101 (Box and Muller, G2); ising.py 101, 138 (D13, G3); meeting.py:87 (the
  crossing, G1); statistics.py 16, 16, 17, 17, 89, 89, 114, 114 (thresholds and the tail in floats, G6).
- False positives. arithmetic.py 54, 155 (binary64 is the declared unproven arithmetic of A12.27, its type the
  label); diagnostics.py 34, 39 (quantity arithmetic); exponential.py 92, 98, 107, 117, 140, 169, 191 (proven ranges,
  the elementary functions audit); gas.py 594 (a ratio of counts), 713 (the bent outcome's e is a setting);
  ising_exact.py 31, 70, 101, 123, 136, 154, 175 (ranges, H14, H15); meeting.py 46, 48, 50 (the nominal moment of an
  undecided pair, used only as the disc's proof ends); montecarlo.py 47, 59, 63, 82, 112, 119 (labelled statistical
  estimates); statistics.py 53, 126.
- Unruled (A1 to A6): transport.py 16, van_der_waals.py 10, walls.py 10, piston.py 8, moving_wall.py 2, cycles.py 1.

R2, tolerances (13): 8 defects, 2 false positives, 3 unruled. Defects: distributions.py 27, 29, 33 (the half-integer
test on a float), 65 (Lentz's stop), 158 (the open bin's top); einstein.py:33 twice (D15); equations_of_state.py:220
(D7). False positives: exponential.py:177 (any split point serves, the series' bound covering \|s\| < 0.172);
gas.py:132 (the margin's half, derived in H5; the derivation goes on the line in Sprint 1). Unruled: moving_wall.py:23,
piston.py:21, van_der_waals.py:18.

R3, figures in code (15): 4 defects, 2 gaps, 7 false positives, 2 unruled. Defects: moving_wall.py:27 twice (the
freezing packings, D18); units.py:25 twice (the dalton, D18). Gaps: statistics.py:119 twice (G4). False positives:
exponential.py 26 (ln 2's float with its radius), 28 (700 with its reason), 177; ising_exact.py:55 (the exponent
1/8); kinetic.py:82 (the series' 192); van_der_waals.py:113 twice (27/64 and 1/8 of van der Waals's critical point).
Unruled: moving_wall.py:138, transport.py:60.

R4, assumption citations (127): 71 defects, 46 false positives, 10 unruled.

- Defects. The registry's twelve rows (D17). Raises whose message lacks the id (D16): brownian.py 38, 50, 57, 97,
  160, 192, 202; counting.py 28, 69, 102, 136; cycles.py 74, 78, 130, 133, 201; distributions.py:155; einstein.py 24,
  34, 51, 69; equations_of_state.py:89; exponential.py at the raises of 56-57, 79-80 and 153-154 (three rows);
  fluctuations.py 37, 43, 50; gas.py 535, 683, 685 (the last raise names A12.101 and not A12.34); ising.py 28, 36,
  110, 136, 184; ising_exact.py 36, 197, 220; kinetic.py 67, 69; statistics.py 65, 107; transport.py 37, 43, 68, 77,
  97; piston.py 31, 33, 38, 59, 61; van_der_waals.py 24, 37, 54; moving_wall.py:74. Thresholds (D9):
  brownian.py:32, fluctuations.py:27.
- False positives (46). gas.py (25: 41, 61, 72, 74, 135, 137, 226, 233, 246, 426, 432, 440, 450, 461, 470, 492, 502,
  511, 518, 533, 642, 689, 692, 697, 698: the A2.2 check by `checked_mass`, the loss of proof that A12.4 and A12.5
  prescribe (whose policy is D5), the laws named beside their lines, the escape by omission); meeting.py 24, 30, 33
  (decisions by ranges whose outcome is the enforcement); diagnostics.py 34, 51; einstein.py 19, 74;
  equations_of_state.py 71, 104 (derivation blocks); exponential.py (five comment rows); ising.py 122, 138;
  ising_exact.py:208; montecarlo.py:67; statistics.py 14, 80, 82.
- Unruled (A1 to A5): transport.py 31, 32, 33; piston.py:43; moving_wall.py 24, 47; units.py 18, 20, 21, 24.

R5, duplicated operations (15): 11 defects, 4 false positives. Defects: exponential.py exp, log, log_of_whole, sinh,
cosh, tanh, atanh, `_exp_at`, `_log_at` (S13 of the elementary functions audit); distributions.py:20 `lower_gamma`
(the incomplete gamma, to one named special function, Sprint 6); van_der_waals.py:34 `_bisect` (a fifth root-finder,
to Tier 5's named bracketing). False positives: exponential.py:143 (`derivative` wraps Tier 5's `partial`);
ising_exact.py 73, 126 (they call log); kinetic.py:60 (no Simpson weights there).

R6, units (5): 1 defect (equations_of_state.py:134, `length` a plain float, D7), 4 false positives (the reduced field
h = μB/J of ising.py:49 and ising_exact.py 146, 183, 230 is dimensionless by A12.63).

## 3. Dimensions, vector notation, named laws and the statistics

The gas is written once in vector notation for both arithmetics (`arithmetic.py`), with Tier 1's `Vector` of
quantities while a disc is proven and `Floats` past its proof; impulses, velocities and places are vectors with
units; `push` is Δv = J/m as a scalar times a vector. Everything past the gas's state is plain numbers in SI units:
the equations of state, the kinetic estimates, the distributions, the Brownian laws, Einstein's relation read from
runs, the fluctuations (D7). The Ising model is dimensionless by its reduced units (A12.63), correctly.

The named laws: Henderson's and Carnahan and Starling's equations, the adiabat, the walls' excess, the speed of
sound, Rankine and Hugoniot's front, Stokes's drag, Einstein's relation, Ornstein's mean square, Perrin's count,
Boltzmann's ln Ω, Kac's recurrence, Kaufman's, Onsager's, Yang's, Ising's and Weiss's results: each a named function.
Maxwell and Boltzmann's law is a cumulative share, tested by χ², the only form a sample of speeds can be set against.

The statistics: σ (`standard_error`), the correlated σ (Flyvbjerg and Petersen; Sokal's τ), χ² with its exact tail
for even degrees, the jackknife over blocks and over pairs of runs, the delta method: each a named function with its
derivation in its docstring, each result an `Estimate` labelled "statistical", read at 3σ and 5σ by A0.40's rule.
Missing: one family (D14), the errors of the errors (D14), the Monte Carlo's bias bound (D13).

## 4. The proofs the sprints rest on

### 4.1 The order of events across discs (D1)

Every pending meeting of a proven disc B is either in B's candidate list (chosen when B last changed course) or was
pushed by a partner C after that, when C changed course. Let `pending[B]` be the set of every meeting range pushed
with B as either party and not yet stale (its two counts current). An event E of B with range [l_E, u_E] is first
among B's events, proven, when every other F in `pending[B]` ∪ B's plane, body and cell candidates has l_F > u_E.
Since a meeting goes stale exactly when either party's count moves, entries are dropped on the count; the check is
then complete, and H3's four-candidate argument applies to the union. Events of discs with no shared party commute,
so no other order matters.

### 4.2 The covering range past the proof (D5, item 89)

A lost disc's centre lies in the box its walls allow, [low + r, high − r] on each axis, for every outcome of every
undecided event: the walls are specular or thermal and turn every disc back. That box is the covering range item 89
asks for, proven and without information. A reading that is a time average over the lost discs (a pressure, a
temperature, a distribution of speeds) is then not a range but a statistic of the ensemble the binary64 trajectory
samples: its σ is the measured scatter, and its label names the trajectory as one sample of the ensemble.
The conserved energy is the exception: with elastic meetings and specular walls E is the start energy, a proven
range (A12.1), whatever the trajectory.

### 4.3 The thermodynamic limit (D10, item 86)

N discs with total kinetic energy E fixed sample the shell: one disc's speed has the cumulative I_u(d/2, d(N − 1)/2),
u = mv²/2E (`shell_marginal`). As N → ∞ at fixed E/N this tends to Maxwell and Boltzmann's P(d/2, mv²/2kT) with
kT = 2E/(dN); the first correction is of order 1/N, computed exactly by the shell itself, so the model error of
Maxwell and Boltzmann's law for a gas of N is the difference of the two cumulative shares, a computed first omitted
term. The criterion: N, and the averaging time against the collision time 1/ν, since a reading over less than one
collision per disc averages no ensemble. The fluctuation of a reading over a part of share p is √(Np(1 − p)S(0))
discs, relative 1/√(Np) times √((1 − p)S(0)), the 1/√N of item 86. The expansion breaks down where Np is near 1,
the count in the part of order one; there the passage refuses.

### 4.4 Ising's covering ranges (D12)

Onsager's u(t) rises with t on both sides of T_c (its derivative is the heat capacity, positive) and is continuous at
T_c, where u = −coth(2K_c) = −√2. So the hull of u at the two ends of a range of t holds u over the range; an end at
T_c takes −√2. Yang's m(t) falls with t and is 0 from T_c on: the hull of m at the lower end and 0. Weiss's root falls
with t and is 0 at t ≥ z: on a range straddling z, [0, m(t.lower)]. A proven lower bracket below z: tanh y ≥ y − y³/3
for y ≥ 0, so m − tanh(zm/t) ≤ m(1 − z/t) + (zm/t)³/3, negative for 0 < m < √(3(z/t − 1)) (t/z)^(3/2).

### 4.5 The model error of the closed-form equations of state (D8 a)

For hard discs Z = 1 + Σ_k B_k ρ^(k−1) with B₂ρ = 2η; the coefficients B₃ to B₁₀ are computed (Clisby and McCoy 2006,
each with its stated uncertainty). Henderson's form agrees through 2η and differs at η² by (3.1280 − 3.125)η² = 0.0030η²
and at η³ by 0.0078η³. The model error of Henderson's Z at η is the difference between it and the virial sum through
B₁₀, plus the first omitted term's estimate B₁₁ρ¹⁰ from the ratio of the last two, a sourced estimate; the expansion
breaks down where its terms stop decreasing (near the freezing η). Carnahan and Starling's for spheres in the same
form, with Labík, Kolafa and Malijevský's coefficients (Phys. Rev. E 71, 021105, 2005).

### 4.6 The Metropolis chain's distance from Boltzmann's law (D13)

Exact Metropolis at the given t is reachable: accept a flip with rise ΔE when u < e^(−ΔE/t), deciding by the proven
range of e^(−ΔE/t) and, where u falls inside it, by more bits of u drawn from the stream (u + v·2⁻⁵³). The decision is
then exact for the ideal uniform stream, and the chain's law is Boltzmann's at t with no bias term.

## 5. The simulation's checks

| module | raises | lacking the id (lines) | A12 citations | verdict |
|---|---|---|---|---|
| simulation/gases.py | 15 | 261, 271, 279, 282, 291, 295, 313, 349 | 51 | D16; seeds H18, G7 |
| simulation/einstein.py | 9 | 203, 235 | 27 | D16 |
| simulation/brownian.py | 4 | 161, 163, 167, 190 | 24 | D16 |
| simulation/engines.py | 5 | 132, 136, 140, 143, 145 | 11 | D16 |
| simulation/systems.py | 3 | 34, 41, 62 | 8 | D16 |
| simulation/demon.py | 1 | 102 | 14 | D16 |
| simulation/fluids.py | 1 | 84 | 6 | D16 |
| simulation/thermal_bends.py | 1 | 22 | 13 | D16 |
| simulation/gas_readings.py, piston_readings.py, transport_readings.py | 0 | | 39, 20, 7 | readings and flags with no raise: their decisions and labels read in A7 |
| simulation/gas_assumptions.py, statistical_assumptions.py | 0 | | 6, 18 | registry rows: A12.40 cited nowhere (D17) |

The thirteen modules' bare floats, tolerances and decisions are the shared `simulation/` audit's (rigor_sweep.md
section 7), split by module after this audit; sprint A7 reads them for Tier 12.

## 6. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes, with a test that would have caught the defect. Line numbers are those of
6fef1932. Each refusal is written as `enforce("A12.n", holds, message, Error, lift=KIND)` of `creative_mode.md`
section 1; until `enforcement.py` lands, a sprint writes the same check as a raise naming the id, with a `# enforce:`
comment naming its kind, so Sprint 19b converts it line for line. None touches `quantity.py` or the shared
registries beyond Tier 12's rows, so the sprints run beside other tiers'.

### Sprint 1: the order of events across discs (D1, A12.4, item 76)

In `HardDiscGas`, keep `pending`, a dict from disc index to the list of (lower, upper, kind, other, owner count, other
count) of every proven meeting pushed with that disc as either party; `_push` of a PAIR appends to both parties'
lists; `_order_undecided(disc, ...)` reads the disc's candidates and its `pending` list, skipping entries whose counts
are stale (section 4.1). At gas.py:132 write the margin's derivation (H5) on its line. Test, in
`tests/test_tier12_gas.py`: three proven discs placed so that C's meeting with B, pushed after B last chose, overlaps
the A–B meeting's range; the A–B event ends both proofs with "an undecided order".

### Sprint 2: the start decided by ranges (D2, A12.3)

`_check_inside` refuses unless `x[k] − r ≥ lo` and `x[k] + r ≤ hi` are proven on the ranges (`decide`, C2, when it
lands; until then lower and upper ends), and `_check_apart` takes |Δx|² − (r_a + r_b)² as a range and refuses unless
it is surely positive, with `enforce("A12.3", ..., ValueError, lift=INPUT)`. Test: two discs at a distance of
(r_a + r_b)(1 + 2⁻⁵³) are refused as undecided, and at (1 + 10⁻¹²) accepted.

### Sprint 3: the energy and the impulses as ranges or labelled estimates (D3, A12.1, A12.2)

`energy()` returns the start energy's range where every meeting is elastic and every wall specular (section 4.2), and
otherwise a labelled estimate whose label names the lost discs; the kicks and the virial take `exact` impulses as
quantities for proven events (Tier 4's outcome less the incoming velocity, a Vector with units) and nominal ones,
labelled, past the proof; `heat` and `pushed` become quantities. Test: a gas with one lost disc reads an energy
labelled estimate, and an all-proven gas's kicks sum to a range holding the 60-digit impulse of one mirrored disc.

### Sprint 4: the measures as quantities (D4, A12.33)

`volume()` and `wall_size()` return `Quantity` products of the reach's lengths in METRE, the reach from the radius's
range. Test: a 1 m square of discs of radius 0.01 m gives a volume range holding 0.9604 m² exactly.

### Sprint 5: the horizon stated and the past-proof readings labelled (D5, A12.5, item 89)

`kinetic.horizon` returns a labelled estimate (Krylov's, its label naming it) and refuses where 2λ/σ is at most 1
with `enforce("A12.5", ..., ValueError, lift=PRECONDITION)`; the gas records `proof_horizon`, the collisions per disc
at the first loss and at half lost, as a reading beside Krylov's estimate; every reading of `places` for a lost disc
carries the box as its covering range (section 4.2), and `pressure`, `mean_temperature` and the speed tests name in
their label the share of lost discs. Test: the 40-disc run of section 1 reports its proof horizon below Krylov's, and
a lost disc's place reads the box.

### Sprint 6: the incomplete gamma as a proven range (D6, A12.8)

Replace `lower_gamma(s, x)` by `lower_gamma(twice_s, x)` with an integer `twice_s`, computed as x^s e^(−x)
Σ_k x^k/Γ(s + k + 1): every term positive, the ratio x/(s + k + 1); once the ratio is at most 1/2, the tail is at
most twice the last term (a geometric bound), added as the range's radius. Γ of a half-integer is √π(2n)!/(4ⁿn!), Γ
of a whole number a factorial, both ranges from Tier 0's sqrt and the PI range; e^(−x) and x^s from the proven exp
and power. The complement for large x by 1 − P with the same series (x up to 700). Test: P(10.5, 1e-8) holds
8.4037687e-92, and 300 random (s, x) hold their 60-digit values.

### Sprint 7: the shell's share as a proven range (D6, A12.9)

`shell_marginal` in a plane returns 1 − (1 − u)^(n−1) by Tier 0's power on a range of u; in space `incomplete_beta`
becomes the hypergeometric series u^a(1 − u)^b/(aB(a, b)) Σ (a + b)_k/(a + 1)_k u^k (positive terms; the ratio tends
to u, so once it is at most (1 + u)/2 < 1 the tail is bounded geometrically), B from Γ of half-integers; the
symmetry I_u(a, b) = 1 − I_(1−u)(b, a) where u > a/(a + b). Lentz's loop and its `1e-15` and `1e-300` go. Test: the
section 1 case I(1.5, 1498.5; 1e-6) holds 4.360812350169032e-05.

### Sprint 8: the distributions' tolerances (D6, D15, R2)

`speed_test` picks the top where the proven 1 − P(top) is below 2⁻⁶⁰ and adds that bound to the open bin's expected
count; `most_probable_speed`, `effusion_density` and the expected counts become ranges; in `einstein.py`,
`_in_window` takes sample indices (the times are the run's own multiples of its step) and the `1e-15` goes. Test: the
expected counts of a 21-bin test sum to a range holding n.

### Sprint 9: the equations of state on quantities (D7, A12.19, A12.95)

`packing_fraction`, `ideal_pressure`, `hard_disc_z`, `hard_sphere_z`, `excess_integral` and `adiabat_temperature` take
and return quantities with units (Z and η dimensionless); `sound_speed` takes the exact slope d(ηZ)/dη from
`fluctuations.structure_factor`'s closed forms, moved into `equations_of_state.py` as `packing_slope(axes, eta)`, and
the difference of step 10⁻⁶ goes. Test: the slope at η = 0.3 in a plane holds the 60-digit value, and c² at Z = 1 is
(1 + 2/d)kT/m exactly.

### Sprint 10: the closed forms' model errors (D8 a, item 72)

Add `simulation/datasets/virial.py`: the hard discs' B₃/B₂² to B₁₀/B₂⁹ and the hard spheres' from the cited papers,
each with its printed uncertainty. `hard_disc_z` and `hard_sphere_z` return their value with a labelled model error,
section 4.5's difference from the virial sum plus the first omitted term's estimate; past the η where the series'
terms stop decreasing, `enforce("A12.19", ..., lift=PRECONDITION)`. Test: Henderson's model error at η = 0.1 is near
0.003η² + 0.009η³ and covers the virial sum.

### Sprint 11: the grain's model errors in place of thresholds (D8 c, d; D9; A12.85, A12.87)

`drag_coefficient` returns ζ with Oseen's 3Re/8 as its labelled model error, given the speed; `MOST_REYNOLDS` goes,
and the refusal is where Oseen's series breaks down (Re of order 1). `check_walk` carries τ/t and the backflow term as
the walk's model error, cites Hinch (1975) for the leading term, and refuses only where the leading term is not below
1; `most` goes. Test: at Perrin's scale the walk's model error is near 10⁻⁴ and is carried on N_A's estimate.

### Sprint 12: the walls' excess and S(0) sourced (D8 b, e; A12.35, A12.93)

`wall_excess_share` labels its first-order form with the next order's estimate from the second virial term at the
wall (the cap's second moment), the runs it is judged by left out as a source; `MODEL_ERROR` of `fluctuations.py` is replaced by
the part's edge correction, the share of the part within one diameter of its boundary, computed from the part's
measure and perimeter. Test: the model error falls as the part grows at fixed η.

### Sprint 13: the thermodynamic limit registered (D10, item 86)

Register A12.105, "Molecules as a gas with a pressure and a temperature": criterion N and the averaging time in
collision times; model error of Maxwell and Boltzmann's law the computed shell difference (section 4.3), carried on
every speed test's expected counts; the passage refused, `enforce("A12.105", ..., lift=PRECONDITION)`, where the part's
mean count Np is below 1 or the window holds less than one collision per disc. Test: a 20-disc gas's speed test
carries a model error equal to the shell's difference, and a 2-disc reading over half a collision is refused.

### Sprint 14: Ising across T_c by covering ranges (D12, A12.65, item 89)

`energy_per_spin` and `spontaneous_magnetization` on a range of t straddling T_c return the hull of section 4.4;
`mean_field_magnetization` decides `t ≥ z` and `h = 0` by the ranges, returns [0, m(t.lower)] where t straddles z, and
takes section 4.4's proven lower bracket in place of `1e-9`; its refusal becomes `enforce("A12.65", ...,
ArithmeticError, lift=HELD)`. Test: t = T_c ± 10⁻⁶ gives a range holding −√2 for u; t = 4 ± 10⁻³ gives a range
holding 0 and m(3.999); t = 4 − 10⁻¹² gives a root.

### Sprint 15: the exact quotients in Ising (D11, A0.10)

At ising_exact.py:88, the angle is `angles.PI * Quantity(l) / Quantity(n)`; at 243, `Quantity(moment) /
Quantity(sites)`. Test: the 3 × 3 torus at K = 0.6 and the 3 × 3 averages hold their 60-digit values with the quotients
proven.

### Sprint 16: Metropolis exact by ranges (D13, G3, A12.64)

`acceptance` holds proven ranges of e^(−ΔE/t); `metropolis_sweep` accepts when u is below the lower end, rejects at
or above the upper, and otherwise draws further bits (section 4.6); Wolff's bond chance alike. The "within 1e-15"
claim goes. Test: with a stream that returns a value inside an acceptance's range, the decision matches the 60-digit
comparison of the extended u.

### Sprint 17: one statistics family (D14, R5)

One `Estimate` (value, σ, unit, samples, method, label) in `statistics.py`; `montecarlo.Estimate` and its `mean`,
`einstein.slope` and `jackknife`, and `transport.line_fit` call the one `mean`, `line_fit` (weighted and unweighted,
with the slope's and intercept's standard errors) and `jackknife`; `einstein.relation` returns estimates. Test: the
three former line fits give the same slope and error on one data set.

### Sprint 18: the errors of the errors (D14)

`integrated_time` returns τ with Sokal's σ_τ = τ√(2(2W + 1)/n); `block_average` returns the plateau's error with its
own relative uncertainty 1/√(2(n_b − 1)) and reads the plateau as the first level whose error agrees with the next
within that uncertainty; the largest level is no longer taken. Test: on a series of independent draws, τ's estimate lies within 3σ_τ of
1/2.

### Sprint 19: the refusals with their ids, then through `enforce` (D16, items 81 and 88)

19a, now: add the ids to the 93 raises of D16 and section 5 (the engine's: A12.85 to A12.88 in brownian.py, A12.77
and A12.78 in counting.py, A12.102 in einstein.py, A12.8 in distributions.py and statistics.py, A12.19 and A12.35 in
equations_of_state.py, A12.93 in fluctuations.py, A12.3, A12.18, A12.34 and A12.101 in gas.py, A12.63 and A12.64 in
ising.py and ising_exact.py, A12.104 in kinetic.py, A12.62 in montecarlo.py, and each simulation raise with the id its
comment names); Tier 0's IndeterminateError caught at Ising's entries and raised again naming A12.65. 19b, once
`enforcement.py` is on main: each refusal one `enforce` call, the kinds by item 88: a mass, a temperature, a drag or a
viscosity above zero where the law divides by it `HELD`; the algorithm's name, the number of bins, the lattice's
shape `INPUT`; Wolff in zero field, the opening narrower than the free path, a part smaller than the box
`PRECONDITION`. Test: each raise's message names its id.

### Sprint 20: the registry (D17)

Each of A12.1, A12.4, A12.5, A12.6, A12.7, A12.9, A12.11, A12.18, A12.19, A12.31, A12.32 and A12.34 names its raising
line or states that no check is possible and why (a definition of a reading; a policy enforced by the loss of proof);
A12.40 and A12.98 are cited at their enforcing lines or removed. Test: `tests/test_tier12_assumptions.py` finds every
registered A12 id cited in `physics/thermodynamics` or the Tier 12 simulation, and every cited one registered.

### Sprint 21: the data (D18, rule 3)

Boyle's rows read from the 1662 text (a facsimile, or Giunta's page fetched and its rows checked one by one), the
source's `where` amended; Perrin's series VII σ with the grain radius's error from the scatter of Perrin's own
determinations of the radius (Atoms, 1916), added in quadrature; the dalton moved into a dataset record with CODATA
2022's 1.66053906892(52) × 10⁻²⁷ kg and CODATA 2018's kept as history; the freezing packings into a record (hard
discs: Bernard and Krauth, Phys. Rev. Lett. 107, 155704, 2011; hard spheres: Hoover and Ree, J. Chem. Phys. 49,
3609, 1968), each with its printed uncertainty. Test: each figure is read from its record, and Perrin's series VII
σ exceeds the counting floor.

### Sprint 22: counting exact (D19)

`solid_temperature` returns 1/ln((q + N)/(q + 1)) as a range from `log_of_whole` of numerator and denominator;
`mean_recurrence`, `urn_relaxation` and `kac_prediction` return `Fraction`s (exact for whole ticks). Test:
`mean_recurrence(2000, 1000)` returns an exact Fraction, where the float raised OverflowError.

### Sprint 23: the gaps

23a: the crossing's rounding in the margin's budget, the cell's slip bounded by one unit in the last place of t times
\|v\| and subtracted from the margin (G1). 23b: Box and Muller's rounding bound written on its line (G2). 23c: the open
bin's bias and the critical value's bracket grown until the tail is proven below the target (G4). 23d: Binder's χ′
named (G5). 23e: the verdict thresholds as proven erfc ranges once Tier 0's erf lands (G6). 23f: the generator named in
each run's record (G7).

### Sprint 24: the meeting time reads the ends (F12b, owner decision)

Found by the window's pass 1 on main: `test_a_moment_two_discs_meet_is_found_without_cancelling_digits` pins the stable
root's radius below 1e-3 of its value, 3.33e-28 s. Since c90e5be6 (F12b) a quantity's radius is the larger side of a
lopsided range, and the meeting-time code still rebuilds its ranges from `.radius`: the engine's 4.72e-28 s is sound,
but looser than the old figure. The owner decided not to loosen the pin: the test is marked `xfail(strict=True)` with
the reason "F12b: Tier 12's meeting time still reads the radius; restored by the Tier 12 sprint that reads the ends".
The sprint that restores it builds the meeting time's ranges from `.lower` and `.upper`, and the test's 3.33e-28 s bound
returns with its xfail removed.

### Sprint 25: the piston's adiabat bound is underived (sweep rule 8)

`test_a_slow_compression_of_a_dilute_gas_follows_the_adiabat` asserts that the discs' final temperature lies below
1.02 times the point adiabat's. The measured values, from the test's run: t1 = 654.137 K for the discs (the temperature
from the energy after the piston's work, 60 discs), against the adiabat's 638.389 K for point particles, the walls' adiabat 636.807 K. The
discs' value is 2.47 % above the point adiabat, outside the 2 % bound, which was never derived. The owner's decision:
the bound is not changed to pass. The test is marked `xfail(strict=True)` with the reason "the 2 % bound is underived;
the quasi-static compression's model error (of order the piston's speed over the sound speed) replaces it". The
sprint that restores it derives the model error of the quasi-static compression, of order the piston's speed over the
sound speed, and states the bound from that error.

### Sprint 26: the saved pairs of EINSTEINS_RELATION (decision 6)

Finding: `test_the_saved_pairs_are_the_runs_of_their_seed` fails at 74f59c02, the commit that saved the 120 pairs, with its
own test file. Pair 119, second component of the free run: saved −3.276840827347586e-10 m, re-run −3.276840811614611e-10 m
at 74f59c02 itself (difference 1.57e-18 m, 4.8e-9 relative; the test's tolerance 1e-18 m). The parent of 74f59c02 gives the
same re-run value with the saved file, so the record was not made by the code of 74f59c02 or its parent. No merge after
74f59c02 changed the run: the mismatch is present from the commit that saved it, and the record stores no code hash to
date it further.

Determinism checked: pair 119 and pair 0, computed in one process as a single pair and again inside the four-chunk path of
tools/long_runs.py, agree bit for bit with each other and with the chunk record; a second run of a pair in one process
repeats it exactly. Each run seeds its own generator from the string "seed label" (simulation/einstein.py), so neither the
chunking nor the order of pairs in a process enters the sums. The cause is the saved record's origin: the chunking and the
order of the sums do not enter the run.

Fix: the 120 pairs are re-recorded from the current code (tools/long_runs.py einstein, gathered); the record now carries the
seed and the code's hash (simulation/presets/saved_runs.code_hash, as saved_runs keeps them). The gathered pairs match the
re-run exactly (0 mismatches). The old record's values, which this code does not reproduce, are no longer in the file.

### Sprints A1 to A8: the modules this audit lists without reading line by line

Each an Opus audit of one module in this audit's form, with its rows of the tool appended here:

- A1 `transport.py` (R1 16, R3 1, R4 8; Chapman and Enskog's shape factor, the weighted line fit).
- A2 `van_der_waals.py` (R1 10, R2 1, R3 2, R4 3, R5 1; the spinodal by a private bisection).
- A3 `walls.py` (R1 10; thermal and speed-keeping walls' draws).
- A4 `piston.py` and `moving_wall.py` (R1 10, R2 2, R3 3, R4 9; the moving wall's event times, which item 89 governs as
  the gas's do).
- A5 `cycles.py` (R1 1, R4 5; Carnot's and the engines' efficiencies against the second law).
- A6 `cells.py`, `heap.py`, `units.py` (R4 4; the tie order of the heap, A12.4's "order pushed").
- A7 the simulation modules' line-level reading: `gas_readings.py`, `piston_readings.py`, `transport_readings.py`,
  `demon.py`, `engines.py`, `fluids.py`, `thermal_bends.py`, `systems.py`.
- A8 the presets of Tier 12 (`simulation/presets/`), with the shared presets audit.

### Sprint 24: the dalton from the record, and the demon's verdict (item 105)

Tier 12's `DALTON` reads CODATA 2022's dalton from the record (`records.CODATA_2022["dalton"]`, 1.66053906892(52) × 10⁻²⁷
kg), where it held CODATA 2018's 1.66053906660(50). The change is 1.4 × 10⁻⁹ relative to the argon mass. The Szilard
engine's molecule is 39.948 DALTON and its run is seeded, so the change moves each draw of the run, and its last digits with it. Verdicts, from `system_readings.szilard` on `demon_scene(400)` (seed 3), before and after:

| Figure | CODATA 2018 dalton (before) | CODATA 2022 dalton (after) |
|---|---|---|
| work, in kT ln 2 | 0.98755 ± 0.00865, 1.44 standard errors from 1, agrees | 0.97520 ± 0.00814, 3.05 from 1, in tension |
| erasure | 1.00268 ± 0.00776, 0.35 from 1, agrees | 1.01561 ± 0.00780, 2.00 from 1, agrees |
| net | −0.01514 ± 0.01165, 1.30 from zero, agrees | −0.04041 ± 0.01136, 3.56 from zero, in tension |

The test `tests/test_tier12_demon.py::test_szilards_work_and_landauers_cost_are_each_kt_ln_2_when_slow` now asserts these
verdicts and says in its comment that they are one seeded draw. The explainers and the notes quote the runs of
`tools/run_preset.py` with the same seeds. Before and after, as printed:

- SZILARD_ENGINE, 1000 turns, seed 1: work 0.99384 ± 0.0052 → 0.98735 ± 0.0055; erasure 1.0128 ± 0.0049 → 1.0196 ±
  0.0046; net −0.018979 ± 0.0071 → −0.032198 ± 0.007.
- DEMON_PAID_NOTHING, 1000 turns: work 0.99459 ± 0.0052 → 0.99245 ± 0.0054.
- DEMON_WHO_NEVER_FORGETS, 1000 turns: work 0.99399 ± 0.0052 → 0.99257 ± 0.0053.
- SZILARD_IN_A_HURRY, 2.5 m/s, 400 turns: work 0.8842 ± 0.020 → 0.78768 ± 0.022; erasure 1.0262 → 1.045; net
  −0.14199 → −0.25734. At 25 m/s, 4000 turns: work 0.40513 ± 0.0098 → 0.45911 ± 0.010; erasure 1.3286 → 1.3255; net
  −0.9235 → −0.86639.

The 25 m/s work moves by 0.054, about 5 of its printed standard errors, and the 2.5 m/s work by 0.096, about 5 of its
own. A relative change of 10⁻⁹ in a mass changes the seeded run's averages by several standard errors, so the printed
σ, taken from the scatter of the turns, is too small for this run to be read as the spread of the ensemble. Finding: a seeded run is one draw of the
ensemble, and its σ must include the ensemble's spread across seeds, or the verdict must be labelled one draw. Not done
here: the ensemble spread over seeds (a sweep of seeds, each run once). The explainers' intermediate checkpoints (10, 100
and 200 turns in SZILARD_ENGINE and DEMON_WHO_NEVER_FORGETS, and the 20-turn line) are not printed by
`tools/run_preset.py`, so they keep their former figures and are open.

Test: the demon test above; the Tier 12 suite's other failures (test_tier12_einstein's saved pairs, test_tier12_gas and
test_tier12_piston_gas) fail on origin/main too and are left to the spare lane.

## 7. For the owner

The core is sound where it is proven: the moment two discs meet (171 meetings, 0 failures), the order of one disc's
own events, the margin of the cells, Tier 4's outcome on ranges, the integer bookkeeping of the Ising lattice,
Kaufman's partition function (10 checks against every state counted, 0 failures), the counted lattice's averages,
the entropies by exact counts, and the statistics as named functions with their derivations. The defects are an order
check blind to meetings predicted by a third disc (D1), starting checks on floats (D2), readings of the gas in bare
floats beside a proven state (D3, D4, D7), the loss of proof at the first undecided event with no covering range and a
horizon stated nowhere (D5), special functions with no bound and one cancellation of 72 orders (D6), the closed forms'
model errors missing and two fixed thresholds (D8, D9), the thermodynamic limit unnamed (D10), Ising's decisions on
midpoints across T_c (D12), the statistics duplicated (D14), refusals without ids (D16) and four data records short of
their sources (D18).

Eight questions.

1. The horizon of proof (D5, G8). The proof ends at 2 to 3 collisions per disc, where the information horizon is near
   11. Options: (a) keep A12.5's loss of proof, carry the box as each lost disc's covering range, and label every
   reading past it as a statistic of the sampled ensemble (Sprints 3 and 5); (b) also carry each proven disc's state
   relative to a nominal trajectory, Lohner's representation, to push the proof toward the information horizon;
   (c) carry every outcome of each undecided meeting, which branches without bound and is refused. Recommended: (a)
   now, (b) after Tier 5's Lohner sprints, as a sprint of its own.
2. The thermodynamic limit (D10). Recommended: A12.105 with the criterion of section 4.3, the shell's computed
   difference as Maxwell and Boltzmann's model error for a gas of N, and the refusal where the part's count is of
   order one or the window holds less than one collision per disc (Sprint 13).
3. The equations of state's model errors (D8 a). Options: (a) the virial coefficients' sum and first omitted term as a
   sourced model error (section 4.5); (b) the best simulation data (for spheres, Kolafa, Labík and Malijevský 2004) as
   a dataset of Z(η) with σ. Recommended: (a) for both, and (b) beside it as the measured check where the series
   stops converging.
4. The fixed thresholds (D9). Stokes's Re below 0.01, the walk's departure below 10⁻³, the freezing at η = 0.5.
   Recommended: each replaced by its computed model error carried on the reading, with the refusal where the
   expansion breaks down (Sprints 11 and 12); the freezing a dataset record (Sprint 21).
5. Metropolis (D13). Options: (a) exact acceptance by ranges with more bits of u where undecided (section 4.6); (b) a
   stated bias bound from the mixing time. Recommended: (a), a few lines and no bias.
6. Boyle (D18). His table entered through a search summary of Giunta's transcription. Recommended: read the 1662
   text in facsimile and record each row from the page; keep the σ from scatter, which his book gives no other way.
7. Perrin's σ (D18). Series VII's σ is the counting floor alone. Recommended: add the radius's error from the scatter
   of his own determinations of the grains' radius, read from Atoms (1916), so the verdict against today's N_A is not
   overstated.
8. The dalton (D18). Recommended: a dataset record with CODATA 2022's 1.66053906892(52) × 10⁻²⁷ kg as the value used,
   CODATA 2018's kept as history, as Tier 11c's μ₀ question was answered.
