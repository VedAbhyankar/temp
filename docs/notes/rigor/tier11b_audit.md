# Tier 11b's induction: the rigour audit

Written 2026-10-15 for the rigour sweep (`docs/project/plans/rigor_sweep.md`, section 3, item 2, and section 7's row for
Tier 11b). It audits `physics/electromagnetism/induction/` on `main` at c9734071: `flux.py`, `ring.py`, `magnet_and_ring.py`,
`motional.py`, `induced_field.py`, `eddy.py`, `circuit.py`, `network.py`, `transformer.py`, `field_energy.py`,
`quasi_static.py` and `assumptions.py`, with the simulation code that enforces Tier 11b's assumptions and builds its
systems (`simulation/induction.py`, `simulation/induction_assumptions.py`; no other file in `simulation/` or `tools/`
cites A11.19 to A11.32). `Quantity` belongs to the Tier 0 audit, vectors to the Tier 1 audit, the duals and the
integrators to `tier5_calculus_audit.md`, the elliptic integrals K and E and the functions exp, log, atan and sin to
the Tier 11a audit and `elementary_functions_audit.md`; they are cited here where 11b stands on them.

Tier 11b has its engine, its simulation and its dataset record on `main`, and no presets, no lesson
(`docs/notes/tier_notes/tier11b.md`, which every 11b docstring cites, does not exist), no walkthrough and no guide page.
Section 6 lists what the sweep needs before those are written.

Line numbers are those of c9734071. The runs are two scratch scripts. Each closed form was set against the same formula
worked to 50 digits in `decimal`, Maxwell's mutual inductance against K and E from a 50-digit arithmetic-geometric
mean, and the circuit solve against Gaussian elimination in `fractions.Fraction`. The Tier 11b tests pass on `main`
(48 passed, 1 expected failure, the 11c trigger).

## 1. The method

An operation holds when its result encloses the exact result for every input in the input ranges, with every rounding
counted. Each operation was also asked whether its refusals raise with an assumption id on the line of the check (owner
items 81 and 88, through one named `enforce`, `docs/project/plans/creative_mode.md` section 1); whether each comparison
decides by the ranges, and where the ranges leave it open, whether the run carries every outcome (items 76 and 89);
whether it is written in vector notation; whether the law it computes is a named function; whether a truncated model
carries its model error (`docs/guides/data.md`, "A model's own error", item 72); whether each passage from the discrete to
the continuous is named with its criterion and its model error (item 86, `docs/project/plans/discrete_to_continuous.md`);
whether each measured figure comes from a dataset record with its source and least count; and whether each tolerance
names its derivation.

The runs:

- `dipole_flux_on_axis` and its slope by duals, at 1000 random exact inputs each (p from −3 to 3 A m², a from 1 mm to
  1 m, z from −2 to 2 m), against μ₀pa²/(2(a² + z²)^(3/2)) and its derivative −3μ₀pa²z/(2(a² + z²)^(5/2)) to 50
  digits: 0 failures in 2000 checks. The widest relative radius, 4.5e-10, is μ₀'s own range (CODATA 2018).
- `mutual_inductance_of_rings` at 400 random pairs of radii and separations, one in twenty coincident in radius and
  10⁻⁶ to 10⁻³ m apart: 372 computed, 0 failures, the widest relative radius 9.3e-9. 28 were refused inside Tier 11a's
  arithmetic-geometric mean (`elliptic.py:64`, "the AGM did not converge"), each a pair of rings closer than about a
  fiftieth of their radius. Two 5 cm rings give M = 1.076928e-7 H at 1 cm and are refused at 1 mm (D17).
- `Ring.step` at 600 random rings (R from 1 mΩ to 1 Ω, L from 10 nH to 1 μH, h from 1 ns to 100 ns) under an EMF
  ramp E₀ + E₁t with the bound |E₁|, half with Lenz's sign reversed, against the 50-digit closed form of
  sL dI/dt + RI = E₀ + E₁t: 0 failures in 600.
- `network.solve` at 300 symmetric positive definite systems of three, against elimination in `Fraction`: 0 failures
  in 900 components.
- `CoupledCircuits.step` of one loop, 1 μH ± 1 nH, 1 Ω ± 1 mΩ, 1 A ± 1 mA, one step of 0.1 μs: the current
  0.9047619047619048 A with radius 0 (D2).
- `check_positive_definite` with M₁₂ = 0.5 ± 0.1 H beside M₂₁ = 0.55 H: accepted (G1).
- `flux_through_ring` of a point dipole 0.5a, 0.1a, 0.03a and 0.01a inside the wire of a 5 cm ring, against the
  trapezoid at 40000 points: the four ranges hold the reference; at 0.01a the range is 1.977e-3 ± 1.96e-3 Wb about a
  flux of 4.135e-4 Wb (D7).
- `CarriedMagnet.electric_at` for a moment of 1 A m² along z carried at 1 m/s along x, at (0, 3, 2) cm: the engine
  gives E = (0, 2.13346e-3, 0) V/m; the field of a moving magnet, −v × B, is (0, −1.64112e-4, −2.95402e-3) V/m, and
  (v · ∇)A − ∇(v · A) reproduces it to six digits (D1, section 4.4).
- `SolenoidRamp.electric_at` and `ring_potential_per_ampere` at a place whose range is 1 nm across the axis: both
  raise `IndeterminateError` (D16).
- `AxialRun` with a free 7.5 g magnet of 1 A m² released from rest 5 cm above the ring under −0.0736 N, 50 steps of
  1 ms against 800 of 1/16 ms: the offsets differ by 1.73e-8 m within the coarse run's radius 2.3e-8 m; the currents
  by 1.29e-3 A within its radius 2.1e-3 A. The ranges hold in this run with no proof behind them (D8).
- The eddy brake's tail: (128/(35π)) 30⁻⁷ = 5.32e-11 for one side of the magnet, 1.065e-10 for both, beside
  `TAIL = 1e-10` (D6).

0 failures in 3872 enclosure checks of the closed forms, the exact step and the solve.

## 2. The findings

The verdict is one of three: holds (the enclosure is proven and the operation is clean), defect (a rule of the sweep
is broken, or a proven quantity is refused), gap (the result holds and is wider than it need be, or a piece the theory
uses is missing).

| id | file:line | claim | verdict | evidence |
|---|---|---|---|---|
| H1 | flux.py:28-38 | Φ = μ₀pa²/(2(a² + z²)^(3/2)) for a dipole on the axis (A11.19) | holds | 1000 checks, 0 failures |
| H2 | flux.py:41-45; magnet_and_ring.py:48-54 | dΦ/dz by duals, and the EMF −Φ′(z)w by the chain rule (A5.18) | holds | 1000 checks, 0 failures. The EMF as a time derivative carries no truncation: the derivative is exact by duals and the time enters through w |
| H3 | flux.py:94-114 | Maxwell's M = μ₀√(ab)((2/k − k)K − (2/k)E), refused where m = k² may reach 1 (A11.23) | holds where 11a's mean converges | 372 checks, 0 failures; symmetric in a and b by construction; the refusal at m ≥ 1 is right (K diverges as ln(4/k′)). Refused below about a/50 (D17) |
| H4 | ring.py:77-103 | the exact step for a held EMF, the drift max\|dE/dt\| min(h²/(2L), h/R), both signs of Lenz (A11.21, A11.24) | holds | section 4.1; 600 checks, 0 failures |
| H5 | ring.py:105-114; field_energy.py:50-64 | a perfect ring keeps L I + Φ_ext; the push −(Φ/L)Φ′ peaks at z = a/√7 | holds | (a² + z²) − 8z² = 0 at the peak of z(a² + z²)⁻⁴ |
| H6 | network.py:36-48 | positive definiteness by a Cholesky factorization with ranges (A11.23) | holds | when the factorization with ranges completes, every symmetric matrix in the ranges is positive definite (Alefeld and Mayer, "The Cholesky method for interval data", Linear Algebra Appl. 194, 161-182 (1993)); the symmetry test is G1 |
| H7 | network.py:51-67 | x with Ax = b by Gaussian elimination with ranges | holds | 900 components, 0 failures; elimination with ranges encloses the solution of every system in the ranges whenever no pivot's range holds zero (Neumaier, *Interval Methods for Systems of Equations*, CUP 1990, chapter 4), and `Quantity` raises on such a pivot |
| H8 | eddy.py:35-59 | k = (45μ₀²p²σ/1024)(1/3)(a₁⁻³ − a₂⁻³); the thin wall's 45μ₀²p²σw/(1024a⁴); Rm = μ₀σwv/2 | holds | section 4.2; 45/1024 is exact in binary64 |
| H9 | motional.py:65-258 | the bar on rails, Faraday's disc, the spinning ring, the disc motor, the Hall voltage | holds | each closed form re-derived: the bar's heat (B²l²/R)∫v²dt, the ring's mean torque ½E₀I₀ cos φ/ω with cos φ = R/\|Z\|, the motor's τ = JR/k² and supplied work (V²/R)τ(1 − e^(−t/τ)) |
| H10 | circuit.py:18-61 | a series loop as Tier 9's damped oscillator, RC, RL, Q, the driven current (A11.28) | holds for R ≥ 0 | Tier 9's H1; a negative R inherits Tier 9's D1 (G9) |
| H11 | transformer.py:23-82 | \|V_L/V₁\| = R_L ΩM/\|(R₂ + R_L + jX₂)(R₁ + jX₁) + X_M²\|, \|I₂/I₁\|, the efficiency | holds | Kirchhoff round both loops solved for I₁ and I₂; the phasors are pairs of reals (G3) |
| H12 | induced_field.py:68-143, 146-157, 181-191, 225-231 | the ramped solenoid's E inside and outside, the hull on its wall; the ring's A per ampere; superposition; curl by Tier 5's duals; Wideröe's ratio (A11.25) | holds off the axis | the ring's A is Smythe's (μ₀I/(πk))√(a/ρ)((1 − k²/2)K − E) rewritten with k = 2√(aρ)/β; on the wall the field carries both forms (item 89). A range holding the axis is refused (D16) |
| H13 | ring.py:28-36 | Faraday's law −s dΦ/dt with Lenz's sign s, a named function (A11.20, A11.21) | holds | Lenz's law is the sign s = +1; its energy check is the ledger (A11.31) |
| D1 | induced_field.py:159-178, 219-222 | the carried magnet's E = (v · ∇)A | defect | the field of a magnet moving at v is −v × B to first order in v/c (section 4.4); the code omits −∇(v · A), the field of the moving magnet's electric dipole v × m/c², of the same order. Circulations and the curl are unchanged, since the omitted term is a gradient, so every EMF holds; the field at a place and `push_on_charge` are wrong |
| D2 | network.py:70-159; induction.py:287-319 | a run of coupled loops "carried at nominal values, its error estimated at half the step" (A11.28) | defect | `nominal` drops every range and the step returns points of radius 0; no run at half the step exists in the code. Every scene with two rings, a coil of several turns or a lumped coil goes through it, so its currents read as exact. Section 4.3 gives the proven bound |
| D3 | induction.py:262-296 | a lone ring's EMF rate "estimated from the step's two ends"; the network's EMF a straight line between them (A11.30) | defect | 2\|ΔE\|/h with a factor chosen by taste turns A11.24's proven drift into an estimate, and the current's range carries no label of the estimate; the straight line's error h²max\|E″\|/8 is uncarried. The proven rate bound is AxialRun's form on the hull of the bodies' places over the step (sprint 10) |
| D4 | quasi_static.py:22-36; induction.py:452-477 | the quasi-static limit as a flag at l/(cT) > 10⁻³ (A11.26) | defect | a fixed threshold, and no model error (item 72). The model error is the first omitted term (3/2)ε² of the near field, and the expansion breaks down at (3/2)ε² ≥ 1 (section 4.5). The simulation's l is the largest ring or solenoid diameter; the distances between the sources and the conductors are left out of it |
| D5 | flux.py:24, 117-134; ring.py:42-55 | the thin ring's L, "its next term declared", refused above b/a = 0.1 (A11.22) | defect | the next term's coefficient is "from memory" (the docstring); 0.1 is a threshold by taste where the expansion in (b/a)² runs to b/a near 1. The uniform (−7/4) and surface (−2) forms are chosen by a flag with no criterion: the skin depth δ = √(2ρ/(ωμ₀)) against b; the resistance is the DC one in both |
| D6 | eddy.py:31-32, 77-106 | the ring stack's sum, its refinement gap, its tail below 10⁻¹⁰ of the drag (A11.29) | defect | the tail bound counts one side (section 4.2): two sides give 1.065e-10 at REACH = 30. The midpoint sums in r and z carry the gap to a coarser stack, an estimate; the resistive limit's share of order Rm is uncarried; the point dipole stands for magnets as wide as the tube (Levin's 6.35 mm magnet in a 7.85 mm pipe) with no model error |
| D7 | flux.py:64-91; induced_field.py:194-216; motional.py:42-62; eddy.py:94-106; induction.py:177-187 | integrals round a ring and along a bar, their error "estimated from the same sum at half the points" | defect | the gap between N and N/2 points is an estimate the range presents as a proof: a tangential A = cos(64θ) gives both sums 2πa and the integral 0. Near a wire the estimate holds and is wide (99% at 0.01a). The simulation's `_general_flux` calls `_circulation` and carries no quadrature error at all. Section 4.6 gives the proven bound |
| D8 | magnet_and_ring.py:78-114 | the step's span of offsets and the free magnet's acceleration (A11.24) | defect | the reach is the hull of z and z + wh widened by \|wh\|, which misses ½\|a\|h² (a magnet released from rest has a point for its reach); the acceleration span takes the current between I₀ and E₀/R, which the EMF's change within the step can leave; the free magnet's velocity Verlet carries no truncation. The run of section 1 held by margin |
| D9 | every refusal in the package; assumptions.py | each 11b refusal names its id | defect | no message names its id except network.py:34; the even-count refusals of the three quadratures cite A11.19, A11.20 and A11.25, physical laws, for a rule of the numerical method; A11.24 and A11.27 have no check and the registry gives no reason; `enforce` is not yet on `main` |
| D10 | ring.py:24; induction.py:617 | copper's resistivity 1/58 Ω mm²/m and conductivity 58e6 S/m | defect | literals in code; D11b.6 is cited and has no record in `simulation/datasets/induction.py`. The IACS figure is a definition; a sample departs from it (hard-drawn copper about 97% IACS, the coefficient 0.00393 K⁻¹ at 20 °C, both to be read from the source), a model error uncarried; Levin's pipe prints 1.75e-8 Ω m, 1.5% above IACS |
| D11 | induction.py:197-198, 224, 430, 471-475, 495-496, 572 | the simulation's decisions | defect | decided on nominal values (item 76): `_larger`, the shortest time scale, a speed above zero, the drive's switch, the ledger's "kept", the step's sign. `_solenoid_flux` takes the solenoid's radius whenever the ring's may exceed it; on an undecided comparison it carries one outcome where item 89 asks for the hull of both |
| D12 | induction.py:46, 283-284, 364-405, 423-439, 505-512 | the induction's energy account (A11.31) | defect | `BALANCE_SHARE = 0.01` and `1e-30` are underived; a source's work is h E(t₀) I(t₁) and the brake's heat h k v(t₁)², rectangle rules with uncarried error; the pushes are set at nominal values (`_newtons`), so the bodies' ranges omit the push's own; the one-step lag between the EMF and the push is estimated and has no bound |
| D13 | induced_field.py:68-109; field_energy.py:35-47; induction.py:380-387, 613-623; transformer.py:36-46; induction.py:64-66 | idealizations named with their limits | defect | the long solenoid (no length: Nagaoka's coefficient for L, the end field for B and Φ), the tube with no ends (the brake acts on the magnet wherever it is, and a moment across the tube's axis is braked as one along it), N turns bunched as N²L_ring, and lumped L and C (A11.28) carry no criterion and no model error. A lumped element's criterion is A11.26's ratio at the circuit's size |
| D14 | ring.py, network.py, motional.py:244-258 | a current I = dQ/dt (item 86) | defect | the passage from discrete carriers to a continuous current has no id, no criterion and no model error. The trigger's ring at 15.646 mA over a step of 10 μs carries N = 9.8e11 electrons through a section, a relative shot fluctuation 1/√N = 1.0e-6 for independent carriers; its thermal fluctuation √(kT/L) at 293 K is 0.123 μA, 7.9e-6 of the current (section 4.7) |
| D15 | simulation/datasets/induction.py | measured figures read by the code | defect | no code reads the INDUCTION record; Levin's pipe, magnet and times are `stated` with no uncertainty, so they give no verdict; the magnet's moment, on which the drag goes as p², is absent from the record; D11b.2, 3, 4, 7, 8 and 9 are unread |
| D16 | induced_field.py:116-121, 134-142 | E of a ramped solenoid and A of a ring at a place near the axis | defect | a place whose range holds the axis is refused (ρ² holds zero), though the near form needs no division and \|A₁\| ≤ μ₀ρa²/(4(a² + z²)^(3/2)) bounds the ring's potential there |
| D17 | 11a's elliptic.py:55-64 (used at flux.py:113) | M of two rings closer than about a/50 | defect | refused by 11a's arithmetic-geometric mean, whose stop on \|c\| never fires at m near 1; 28 of 400 near-coincident pairs. Transformer coils and stacked rings need these. The fix is 11a's (its audit) |
| G1 | network.py:31-34 | the inductance matrix is symmetric | gap | a pair whose difference may be zero passes as symmetric. Reciprocity is a theorem (Neumann's integral is symmetric), so both entries can take the intersection of their ranges, refused when it is empty |
| G2 | network.py, ring.py, flux.py | Kirchhoff's and Lenz's laws and the flux as ∫B · dA | gap | Kirchhoff's voltage law lives inside `step`, and the current law holds by the loop currents' construction, unsaid; Lenz's law has no check of its own beside the ledger; the flux is computed through Stokes alone, with no named surface integral to check it |
| G3 | transformer.py:58-82; motional.py:160-194; circuit.py:54-61 | phasors | gap | pairs of reals; the complex type of `mathematics_advanced.md` 2.1 replaces them |
| G4 | induced_field.py:141; flux.py:113; motional.py:101-123 | cancellations | gap | (1 − m/2)K − E near the axis (relative width 2.1e-9 at ρ = 0.1 mm, z = 2 cm), Maxwell's bracket far apart (9.3e-9), 1 − e^(−x) at small x: each holds and is wider than a series form would give |
| G5 | flux.py:94; motional.py:134-258; circuit.py:37-61; quasi_static.py:39-46; induced_field.py:149-164; transformer.py:26 | entry checks of dimension | gap | many inputs lack `require`; `Quantity` still checks each sum, so a wrong dimension surfaces in the result |
| G6 | induced_field.py:205-210 | the circle of `circulation` | gap | built from components cast to a vector; `flux._circulation`'s radius(c e₁ + s e₂) is the vector form |
| G7 | every module's docstring | "Derivation: docs/notes/tier_notes/tier11b.md" | gap | the file does not exist |
| G8 | induction.py:194-195, 631-640; ring.py:34, 49 | rings off a solenoid's axis; Lenz's sign | gap | a ring wholly inside or wholly round a long solenoid has the proven flux πa²B or πR²B wherever it sits, and is refused off the axis; in creative mode the sign s may take any real value (item 88(4)), and is held to ±1 |
| G9 | circuit.py:18-34 | a loop with a negative resistance | gap | unrefused, and Tier 9's regime decision fails for a fed damping (Tier 9's D1, its sprint 1) |

### The tool's 77 findings

`docs/notes/RIGOR_AUDIT.md` lists 77 findings for `physics/electromagnetism/induction`. Ruled: 40 defects, 37 false positives.

R1, bare floats (30): 5 defects, 25 false positives.

- Defects: field_energy.py:42 (the long solenoid's L without its end correction, D13); flux.py:73 (the bare
  trapezoid sum, D7); induced_field.py:109 (the long solenoid's flux, D13; the tool read `self.radius` as a range's
  radius), 212 (D7); network.py:129 (the energy of a state carried at nominal values, D2).
- False positives, every operand a `Quantity` and every float an exact binary64 constant (0.5, 1.0, 2.0, 45/1024) or
  Tier 1's π: circuit.py:23; eddy.py:44, 51, 59, 119; field_energy.py:32; flux.py:38, 61, 97, 114;
  induced_field.py:120, 143, 154; magnet_and_ring.py:76; motional.py:101, 120, 131, 138, 184, 194, 222, 233, 237;
  quasi_static.py:41; ring.py:75.

R2, tolerances (1): flux.py:57, false positive. The 0.9 chooses a helper vector off the normal, so that
\|n × helper\| ≥ √(1 − 0.81) = 0.436; any value below 1 serves, and the line should state that reason.

R3, data (7): 1 defect, 6 false positives.

- Defect: ring.py:24 (D10).
- False positives: eddy.py:31 (REACH, a choice of the sum; its tail bound is D6); eddy.py:44 and 51, twice each (45
  and 1024, exact constants of the Beta integral B(3/2, 7/2) = 5π/128, section 4.2); flux.py:132 (7/4 = 2 − 1/4,
  the external −2 and the internal inductance μ₀a/4 of a uniform current, exact in binary64).

R4, assumptions (37): 33 defects, 4 false positives.

- Defects, registry rows (10): A11.19, A11.20, A11.21, A11.22, A11.25, A11.29 (their raises lack the id, and the
  quadratures' raises cite them for a numerical rule, D9); A11.24 and A11.27 (no check, and no reason given, D9);
  A11.26 (D4); A11.28 (no check, and the lumped element's criterion missing, D2, D13).
- Defects, lines (23): eddy.py:41, 72, 100 (D9), 105 (the one-sided tail, D6); field_energy.py:53 (D9); flux.py:24
  (a threshold by taste, D5), 85 (D9), 110 (D9), 129 (D9, D5), 133 (an unproven next term, D5); induced_field.py:77,
  139, 197 (D9); motional.py:48, 78 (D9); network.py:43 (D9); quasi_static.py:29 (D9); ring.py:34, 49, 51, 69, 84, 109
  (D9).
- False positives, lines that mark where a model acts with no check to make: induced_field.py:123 (the wall's hull,
  item 89); ring.py:87 (the bent sign, recorded by A11.32's reading), 93 (A11.24's proven drift, carried in the
  range); transformer.py:29 (a call to the check, whose raises are network.py's).

R5, duplicates (2): 1 defect, 1 false positive.

- Defect: flux.py:64 `_circulation`. Its "complex_multiply" is a misreading, and the duplication is real: the
  trapezoid round a circle is written twice (here and induced_field.py:200-212), and the refinement-gap estimate four
  times (flux.py:88-91, induced_field.py:214-216, motional.py:60-62, eddy.py:102-106). One named quadrature with its
  proven bound replaces them (D7; `operators_inventory.md`, the trapezoid row).
- False positive: induced_field.py:189 `curl_of_induced_field` calls Tier 5's `calculus.curl`.

R6, units (0).

## 3. Dimensions, vector notation, named laws, and the passages to the continuous

Dimensions. Every 11b unit is built from Tier 0's, Tier 2's and Tier 11a's (`TESLA_PER_SECOND`, `AMPERE_PER_SECOND`,
`SIEMENS_PER_METRE`, `ELASTANCE`, `OHM_METRE`, `JOULE_PER_CUBIC_METRE`), and every sum checks its dimension. The
constructors and the trigger's functions require theirs; many closed forms do not (G5). A radian is a plain number
(A6.1), so ω carries s⁻¹. `_drag_units` converts (Bl)²/R from Ω⁻¹ T² m² to kg/s by its value and radius: the two are
one dimension, and the conversion should be a `require` on the product.

Vector notation. The magnetic push per charge is v × B (`push_per_charge`, with −B_z perp(v) in a plane); the ring's
circle is radius(c e₁ + s e₂) in `flux._circulation`; the induced fields are scalars times n × ρ; the forces are a
current times ∇Φ; the brake is −k v projected by (v · n)n. Two places build vectors from components: `circulation`'s
spoke (G6) and `_newtons`, which strips each component to its value (D12).

Named laws. Faraday's law is `faraday_emf` and `motional_emf`; Lenz's law is the sign s in `faraday_emf` and
`Ring.step`; Maxwell's mutual inductance, the thin ring's self-inductance, the field's energy density, the
quasi-static ratio, the Hall voltage, Wideröe's condition and the eddy drag are named functions. Kirchhoff's voltage
law is inside `CoupledCircuits.step` and the current law is unnamed (G2). Ohm's law is the ring's `emf / R`, unnamed.

The passages from the discrete to the continuous in 11b, each to be named with its criterion and model error:

| Passage | Where | Criterion | Model error | State |
|---|---|---|---|---|
| electrons as a current I = dQ/dt | every ring and loop | N = \|I\|Δt/e carriers in the run's window | 1/√N relative for independent carriers (Schottky); √(kT/L) thermal in a ring | absent (D14) |
| a wall as a stack of rings | eddy.py | the layer and slice widths against a and the magnet's scale | the midpoint rule's (b − a)h²M₂/24 in r and in z | estimated (D6, D7) |
| a sum round a ring as its integral | flux.py, induced_field.py | N against the integrand's analytic strip | 4πζ(p)M_p/N^p (section 4.6) | estimated (D7) |
| a magnet as a point dipole | flux.py, eddy.py, induction.py | the magnet's size R_m against its distance from the conductor | the next multipole, of relative order (R_m/a)² | absent (D6) |
| fields as lumped L and C | circuit.py, network.py | A11.26's ε at the circuit's size | (3/2)ε² | absent (D4, D13) |
| a thick wire as a line at its centre | flux.py, induction.py | b/a | O((b/a)²) in the flux linkage | absent (D5) |

## 4. The proofs the sprints rest on

### 4.1 A ring's step and its drift (H4, A11.24)

The ring obeys sL dI/dt + RI = E(t), s = ±1 the sign of Lenz's law (s = −1 the reversed universe, the ring's own
EMF turned round). With E held at E₀, the code's solution is I(h) = E₀/R + (I₀ − E₀/R)e^(−h/τ), τ = sL/R: for s = +1
the relaxation toward E₀/R, for s = −1 the runaway from it. Let δ(t) be the change of the current made by the EMF's
departure ΔE(t) = E(t) − E₀, with |ΔE(t)| ≤ Mt for M = max|dE/dt|. Then sL dδ/dt + Rδ = ΔE, δ(0) = 0, so
δ(h) = (1/(sL))∫₀ʰ e^(−(h−u)/τ) ΔE(u) du.

For s = +1, e^(−(h−u)/τ) ≤ 1 gives |δ(h)| ≤ (M/L)∫₀ʰ u du = Mh²/(2L), and u ≤ h gives |δ(h)| ≤ (Mh/L)∫₀ʰ
e^(−(h−u)/τ) du = (Mh/L)τ(1 − e^(−h/τ)) ≤ Mh/R. Hence |δ(h)| ≤ M min(h²/(2L), h/R).

For s = −1, e^(−(h−u)/τ) = e^((h−u)R/L) ≤ e^(hR/L), so |δ(h)| ≤ (M/L)e^(hR/L)h²/2, the code's
h²/(2L) · fade. Both are the code's `reach`; the run of section 1 found no failure in 600.

The simulation's estimate M = 2|E(t + h) − E(t)|/h (D3) gives a drift |ΔE| min(h/L, 2/R), which covers a jump ΔE
inside the step (a jump moves the current by at most |ΔE| min(h/L, 1/R)). It misses an EMF that turns within the
step: a step centred on the EMF's peak has E(t + h) = E(t) and an estimate of zero, while the EMF departs from its
held value by c h²/4, c its curvature there.

### 4.2 The eddy brake's integral and its tail (H8, D6)

On the axis Φ′(z) = −(3/2)μ₀pa²z(a² + z²)^(−5/2). With u = z/a,

∫Φ′² dz = (9/4)μ₀²p²a⁻³ ∫u²(1 + u²)⁻⁵ du = (9/4)μ₀²p²a⁻³ B(3/2, 7/2) = (9/4)μ₀²p²a⁻³ · 5π/128,

since ∫_ℝ u²(1 + u²)⁻⁵ du = Γ(3/2)Γ(7/2)/Γ(5) = (√π/2)(15√π/8)/24 = 5π/128. The ring at radius r, of section dr dz,
has resistance 2πr/(σ dr dz), so the drag per unit speed is σ∫∫Φ′² dz dr/(2πr) = σ∫45μ₀²p²/(1024r⁴) dr =
(45μ₀²p²σ/1024)(1/3)(a₁⁻³ − a₂⁻³). The thin wall's form is its first term in w/a.

The stack sums z over [−Z, Z] with Z = REACH · a₂. For a layer at r ≤ a₂ the omitted share is

2∫_{Z/r}^∞ u²(1 + u²)⁻⁵ du / (5π/128) ≤ 2 · (r/Z)⁷/7 · 128/(5π) = (256/(35π))(r/Z)⁷ ≤ (256/(35π)) REACH⁻⁷,

since u²(1 + u²)⁻⁵ ≤ u⁻⁸. At REACH = 30 this is 1.065e-10; the line's 1e-10 counts one side. The share bounds the
omitted part of the infinite integral, and the stack's sum is below the integral, so `TAIL * abs(fine)` must use the
bound over 1 − bound to cover it: TAIL = b/(1 − b), b = (256/(35π))REACH⁻⁷, worked with ranges.

### 4.3 The coupled loops' proven bound (D2, A11.28)

The loops obey x′ = Ax + f(t) for x = (I, q), with L I′ = −RI − Sq + E(t), q′ = I, S = diag(1/C_i) ≥ 0. In the
inner product ⟨x, y⟩_W = I_xᵀ L I_y + q_xᵀ S q_y (L the true inductance matrix),

⟨x, Ax⟩_W = Iᵀ(−RI − Sq) + qᵀSI = −IᵀRI ≤ 0,

so A is dissipative. The implicit midpoint rule is (I − hA/2)y₁ = (I + hA/2)y₀ + h f(t + h/2), the code's equation at
network.py:134. For any z, ‖(I ∓ hA/2)z‖²_W = ‖z‖²_W ∓ h⟨z, Az⟩_W + (h²/4)‖Az‖²_W, so ‖(I + hA/2)z‖_W ≤ ‖(I −
hA/2)z‖_W and ‖z‖_W ≤ ‖(I − hA/2)z‖_W. Hence C = (I − hA/2)⁻¹(I + hA/2) and (I − hA/2)⁻¹ both have W-norm at most 1
(the rule is B-stable: Hairer and Wanner, *Solving Ordinary Differential Equations II*, section IV.12).

The exact solution satisfies (I − hA/2)x₁ = (I + hA/2)x₀ + h f(m) + d, m = t + h/2, with the defect

d = [x(t + h) − x(t) − h x′(m)] − hA[(x(t) + x(t + h))/2 − x(m)],

since x′(m) = Ax(m) + f(m). By the midpoint rule's remainder and Taylor's theorem in integral form, each component
gives ‖d‖ ≤ h³(M₃/24 + ‖A‖M₂/8), M_k a bound on ‖x⁽ᵏ⁾‖ over the step. The errors obey e₁ = Ce₀ + (I − hA/2)⁻¹(d + ρ),
ρ the solve's residual, so

‖e_n‖_W ≤ ‖e₀‖_W + Σ_k (‖d_k‖_W + ‖ρ_k‖_W),

with no growth. The bounds M₂ and M₃ follow from x″ = Ax′ + f′ and x‴ = Ax″ + f″ and the energy inequality
(d/dt)½‖x‖²_W = −IᵀRI + IᵀE ≤ ‖L^(−1/2)E‖ ‖x‖_W, which gives ‖x(t)‖_W ≤ ‖x₀‖_W + ∫‖L^(−1/2)E‖.

The solve's residual. The step solves M y = r with M = L/h + D, D = diag(R/2 + Sh/4) ⪰ 0. For an approximate ỹ, let
ρ = r − Mỹ (worked with ranges) and e = M⁻¹ρ. Then eᵀLe/h ≤ eᵀMe = eᵀρ ≤ ‖e‖_L ‖ρ‖_(L⁻¹), so ‖e‖_L ≤ h‖ρ‖_(L⁻¹),
and ‖ρ‖²_(L⁻¹) = ρᵀw with Lw = ρ solved through the Cholesky factor with ranges that `check_positive_definite`
already returns. A loop with no capacitor has S_i = 0: its charge does not feed back, and its error grows by at most
h Σ|e_I|, added row by row. The bound in the W-norm becomes a range on each component through the least eigenvalue of
L, bounded below by the Cholesky factor with ranges (for the factor G, λ_min(L) ≥ 1/‖G⁻¹‖², with ‖G⁻¹‖ bounded by the
Frobenius norm of the triangular inverse worked with ranges).

The element's own ranges (L, R, C from the data) enter by running the bound at the nominal values and adding the
sensitivity: two runs at the corners of a monotone element widen the range where the sign of the derivative is
proven; where it is unproven, the run is labelled an estimate in the A0.27 form until Tier 5's Lohner machinery
(item 82) carries the ranges.

### 4.4 The field of a carried magnet (D1)

In the magnet's rest frame E′ = 0 and B′ is the dipole's field. The fields transform as E = γ(E′ − v × B′) across v
and E_∥ = E′_∥ (Jackson, *Classical Electrodynamics*, 3rd ed., section 11.10), so to first order in v/c the lab field
is E = −v × B. The identity v × (∇ × A) = ∇(v · A) − (v · ∇)A for a constant v gives

−v × B = (v · ∇)A − ∇(v · A).

The code's (v · ∇)A is −∂A/∂t for A(x − vt); the term −∇(v · A) is the field of the scalar potential φ = v · A. For a
point dipole, φ = μ₀ v · (m × r)/(4πr³) = (v × m) · r/(4πε₀c²r³), the potential of an electric dipole p = v × m/c²:
the moving magnet's polarization, present in the Coulomb gauge as the instantaneous potential of its charge density.
Both fields have the curl −∂B/∂t, so every circulation, every EMF and A11.25's tests hold; the force qE on a charge
near the magnet differs. The run of section 1 confirms the identity to six digits.

### 4.5 The quasi-static model error (D4, A11.26)

The field of a magnetic dipole m e^(−iωt) is (Jackson, 3rd ed., equation 9.36)

B = (μ₀/4π){k²(n × m) × n e^(ikr)/r + [3n(n · m) − m](1/r³ − ik/r²)e^(ikr)},
E = −(Z₀k²/4π)(n × m)(e^(ikr)/r)(1 − 1/(ikr)),  Z₀ = μ₀c.

With x = kr = ωr/c, the quasi-static term of each (the one that survives as k → 0) carries the factor
e^(ix)(1 − ix) = 1 + x²/2 + ix³/3 − x⁴/8 + ..., since 1 − 1/(ix) = −(1 − ix)/(ix). The radiation term of B k²(n × m) × n/r has, beside the static
[3n(n · m) − m]/r³, the ratio x² |(n × m) × n|/|3n(n · m) − m| ≤ x², since |3n(n · m) − m|² = m² + 3(n · m)² ≥ m²
and |(n × m) × n| ≤ m. The first omitted term of the quasi-static B is therefore at most (1/2 + 1)x² = (3/2)ε² of
it, and of E at most ε²/2, ε = l/(cT) with T = 1/ω and l the largest distance from a source to a conductor. The term
ix³/3 is the radiation reaction, the energy the ledger leaves out.

The expansion breaks down where the first omitted term reaches the kept one, (3/2)ε² ≥ 1, ε ≥ √(2/3) = 0.816: the
refusal under A11.26. Below it the run carries (3/2)ε² as the labelled model error of every field and flux (a
relative standard uncertainty, combined with σ in quadrature). For a magnet carried at v, the time scale is a/v and
the correction to the field of a uniformly moving source is of order (v/c)² (Heaviside's field of a moving charge),
inside the same bound. The trigger's ε = 3.3e-9 gives 1.6e-17.

### 4.6 The trapezoid round a ring (D7)

For g 2π-periodic with p continuous derivatives, its Fourier coefficients obey |ĝ(m)| ≤ M_p/|m|^p, M_p = max|g⁽ᵖ⁾|
(p integrations by parts). The trapezoid T_N = (2π/N)Σ_k g(2πk/N) equals 2πΣ_j ĝ(jN) (the sum over k of e^(i m 2πk/N)
is N when N divides m and 0 otherwise), and I = 2πĝ(0), so

|T_N − I| ≤ 2π Σ_(j≠0) M_p/(|j|N)^p = 4πζ(p) M_p/N^p.

With p = 2, ζ(2) = π²/6 and M₂ is Tier 5's second derivative by nested duals over the whole circle as one range,
θ ∈ [0, 2π]. The bound replaces the gap between N and N/2; it is proven and grows wide near a wire, where the
range should be read with it. For the midpoint rule along a bar or across the eddy wall, |E| ≤ (b − a)h²M₂/24 with M₂
by duals over the interval.

### 4.7 Carriers and fluctuations (D14, item 86)

A current I through a section over a window Δt carries N = |I|Δt/e electrons. For independent carriers their count is
Poisson, and the current's relative fluctuation is 1/√N (Schottky 1918, ⟨δI²⟩ = 2eIΔf with Δf = 1/(2Δt)). In a
metal the electrons are correlated and the shot noise is suppressed below this (by a Fano factor of 1/3 in a
diffusive wire shorter than the inelastic length: Beenakker and Büttiker, Phys. Rev. B 46, 1889 (1992); to read), so
1/√N is an upper estimate there. The thermal fluctuation of a ring's current follows from equipartition: the mode's
energy ½LI² has mean ½kT, so ⟨δI²⟩ = kT/L (Nyquist 1928, Johnson 1928, for the resistance's noise filtered by L).

For the trigger's ring (a = 5 cm, b = 1 mm, copper at IACS): R = 1.7241e-3 Ω, L = 2.665e-7 H. At 15.646 mA and a
step of 10 μs, N = 9.8e11 and 1/√N = 1.0e-6; at 293 K, √(kT/L) = 1.23e-7 A, 7.9e-6 of the current and 4% of the
declared step error 2.8 μA. The criterion is N (refused at N < 1 in a window, where a current has no meaning as a
rate); the model error carried is the larger of the two, labelled. kT needs a temperature, a Tier 12 concept (owner
question 5).

## 5. The simulation's checks

| id | where | how it is enforced | verdict |
|---|---|---|---|
| A11.21 | induction.py:633-634 | `set_lenz_sign` raises for a sign other than ±1 | the raise lacks the id (D9); held to ±1 in creative mode (G8) |
| A11.22 | induction.py:115-118, 271-273 | a perfect ring keeps its flux and resets it | holds |
| A11.23 | induction.py:331-344 | rings off one axis refused; their M by Maxwell | the raise lacks the id (D9); near-coincident rings refused by 11a (D17) |
| A11.24 | induction.py:262-285 | the lone ring's exact step | its rate bound an estimate (D3) |
| A11.26 | induction.py:452-477 | the ratio read and flagged | a threshold by taste; l too small (D4, D11) |
| A11.28 | induction.py:287-319 | the network step | at nominal values (D2) |
| A11.29 | induction.py:613-623 | the tube's drag coefficient | tail and estimate (D6); no ends, any moment direction (D13) |
| A11.30 | induction.py:194-195, 534-541, 597-598 | a name names one ring; turns a whole number; a ring in space has an axis; a solenoid off a line; a ring on the solenoid's axis | the raises lack the id (D9); off-axis rings over-refused (G8); the forces at nominal values (D12) |
| A11.31 | induction.py:423-439 | the ledger's "kept" at a gap below 1% of its largest row | underived (D12) |
| A11.32 | induction.py:441-450 | every bend named in every reading | holds |

The laws each assumption carries (item 88(1)), so that creative mode withdraws only those when an assumption is lifted:
A11.20 carries Faraday's law and with it every EMF; A11.21 carries the energy account (with Lenz's sign reversed, the
ring's own current grows as e^(t/τ) and the ledger breaks, proven by section 4.1's s = −1 solution); A11.22 carries the
ring's time constant and the perfect ring's kept flux; A11.23 carries the symmetry of M and the positive field energy
½IᵀLI; A11.24 carries the step's enclosure; A11.26 carries every field's being that of the present state, and with it
the momentum balance of A11.31 (the field's momentum and the radiation omitted); A11.28 carries Kirchhoff's voltage law
round each loop; A11.29 carries the eddy drag's closed form. The proof of each is the section named; the registry
records them when sprint 1 routes the refusals.

## 6. What the presets and the lesson need first

The plan's presets (`docs/project/plans/archive/tier11b.md`, "Presets") and its lesson stand on the following, in order:

1. MAGNET_AND_CONDUCTOR, Einstein's asymmetry, compares v × B on a moving ring's charges with the induced E of a
   moving magnet; with D1 the local field is wrong, though the EMFs agree. Sprint 2 comes first.
2. FARADAYS_RING, LC_SLOSH, RL_RISE with a coil, JUMPING_RING and every transformer run go through the network step
   (D2, D3). Sprints 9a to 9c and 10 come first. FARADAYS_RING's rings 5 cm apart compute; a coil's turns closer than
   a/50 wait for D17.
3. MAGNET_THROUGH_A_COPPER_TUBE needs the tube's ends (D13), the two-sided tail and the proven quadrature (D6, D7), the
   resistive limit's model error, a magnet of finite size or its multipole model error (owner question 4), and the
   data with uncertainties: Levin's times and dimensions with σ read from the paper, the magnet's moment, MacLatchy's
   speeds against the wall's thickness (D11b.7) (D15).
4. Every preset prints the quasi-static ratio with its model error (D4) and, for the currents, the carrier count with
   its fluctuation (D14); the BETATRON preset's induced field is the solenoid's, whose length is a Scene setting with
   its end correction (D13).
5. Every copper ring reads its resistivity from a dataset record (D10); the lesson's "Where the energy goes" reads the
   ledger only after D12, so that a "kept" account is a proven one.
6. The lesson (`docs/notes/tier_notes/tier11b.md`), cited by every module (G7), states each proof of section 4 in full, the
   passages of section 3's table, and the world form of item 69: each preset a world with the minimal model inside it
   as a check (the closed form beside the run).
7. TWO_BENCH_CONSTANTS_MAKE_A_SPEED needs Weber and Kohlrausch's individual determinations, to estimate their σ from
   the scatter (D11b.5, `docs/project/sources/TO_READ.md`).

## 7. The fix sprints, in order

Each sprint is one worker's 5 to 10 minutes, with a test that would have caught the defect. Line numbers are those of
c9734071. The sprints touch Tier 11b's files and its registry rows alone, except 17, which belongs to Tier 11a.
Refusals are written in the `enforce` form of `creative_mode.md` section 1:
`enforce("A11.22", decide(ratio, ">", 0.0), "a thin ring has b/a above zero", lift=INPUT)`. Until
`mathematics/enforcement.py` lands (creative mode's first sprint), sprint 1 writes the id into each
message and sets `failure.assumption_ids`, and a later clerk sprint rewrites the lines in the `enforce` form.

### Sprint 1: the ids on every refusal, and the registry's reasons (D9)

Every raise in `physics/electromagnetism/induction/` and in `simulation/induction.py` ends its message with its id: eddy.py:42,
73, 101 (A11.29); field_energy.py:54 (A11.22); flux.py:111 (A11.23), 130 (A11.22); induced_field.py:78, 140 (A11.25);
motional.py:79 (A11.22); network.py:44 (A11.23); quasi_static.py:30 (A11.26); ring.py:35, 50 (A11.21), 52, 70, 85,
110 (A11.22); induction.py:195, 535, 537, 541, 598 (A11.30), 341 (A11.23), 634 (A11.21). The kinds: inputs for
signs, radii, turns and resistivities; preconditions for the thin ring, the perfect ring, the coincident circles and
the wire. Register A11.33, "A quadrature's points": the trapezoid and midpoint rules take an even count, at least 8
round a ring and 2 along a bar, so the bound at half the points exists (until sprint 12 replaces it); flux.py:85,
induced_field.py:197 and motional.py:48 cite A11.33. A11.24's registry text adds "no refusal: the drift is carried in
the range, proven (section 4.1 of the audit)"; A11.27's, "no refusal: the heat is booked; its check is the ledger,
A11.31". The test: each refusal's message ends with its id, one test per module, raised from a bad input.

### Sprint 2: the carried magnet's field (D1)

`CarriedMagnet.electric_at` returns (v · ∇)A − ∇(v · A): the first by the existing duals, the second as
`calculus.gradient(lambda x: self.velocity.dot(self.dipole.vector_potential_at(x)), at)`, with section 4.4's proof
in the docstring and the electric dipole v × m/c² named. A11.25's text adds "a carried magnet's field is −v × B to
first order in v/c, its scalar potential v · A". The test: at (0, 3, 2) cm, for m = 1 A m² along z and v = 1 m/s
along x, the field's range holds −v × B worked from `dipole.field_at`, and the circulation round a circle about the
magnet's path is unchanged.

### Sprint 3: the eddy tail on both sides (D6)

In eddy.py, `TAIL` becomes the function `tail_share(reach)`: b = (256/(35π)) reach⁻⁷ with Tier 1's π, returned as
b/(1 − b) in ranges (section 4.2), its derivation in the docstring; line 105 uses `tail_share(REACH)`. The test: the
share at 30 holds 1.0646e-10 within its range and exceeds the one-sided 5.32e-11; the integral of u²(1 + u²)⁻⁵ from
30 to 10⁴ by the midpoint rule at 10⁶ pieces lies below 30⁻⁷/7.

### Sprint 4: copper as data (D10)

Add to `simulation/datasets/induction.py` the record "International Annealed Copper Standard, resistivity at 20 °C",
"1/58" Ω mm²/m, convention "a definition", its source the IEC's standard of 1913 as printed in US Bureau of Standards
Circular 31 (to read for its page; the source of the temperature coefficient 0.00393 K⁻¹ alongside). In ring.py the
default resistivity goes: `Ring` requires one. `simulation/induction.py` reads the record for `add_ring`'s default and
for `add_copper_tube`'s σ (its 58e6 goes). The engine never imports the simulation, so the record is read there. The
test: a scene's default ring has R = ρ_IACS · 2a/b² within its range, and `Ring(radius, wire)` with no resistivity
raises.

### Sprint 5: the quasi-static model error and its refusal (D4, D11)

In quasi_static.py add `quasi_static_model_error(ratio)`, (3/2)ε² as a labelled relative standard uncertainty with
section 4.5's proof, and `enforce("A11.26", decide(1.5 * ratio * ratio, "<", 1.0), "the near-field expansion breaks
down at (3/2)(l/(cT))^2 = 1", lift=PRECONDITION)` in `quasi_static_ratio`; `TOLERANCE` and `flagged` go. In
`Induction.quasi_static`, l is the largest distance between any two of the scene's rings, magnets and solenoids plus
their radii, and ε is worked with the least of the candidate time scales' lower ends, so it bounds the ratio from
above. The readings print the model error. The test: two rings 3 km apart driven at 10 kHz (ε = 0.63) report a model
error of 0.6 relative; at 20 kHz the run refuses with A11.26.

### Sprint 6a: the thin ring's next term, read (D5)

A reading sprint: E. B. Rosa and F. W. Grover, "Formulas and tables for the calculation of mutual and
self-inductance", Bulletin of the Bureau of Standards 8, 1-237 (1912), the formula for a circular ring of round wire
(Wien's of 1896) with its second-order terms in (b/a)², for the uniform current and for the surface current. Record
the formula, page and equation number in `docs/project/sources/` and the TO_READ entry closed. No code.

### Sprint 6b: the thin ring's model error (D5)

`self_inductance_of_ring` keeps its leading term and carries the second-order term read in 6a as its labelled model
error (the first omitted term, item 72); `THIN_RING` goes, and the refusal moves to where the second-order term reaches
the leading one, `enforce("A11.22", decide(second, "<", leading), ..., lift=PRECONDITION)`. The uniform and surface
forms take the skin depth δ = √(2ρ/(ωμ₀)) as their criterion where a frequency is given: b/δ < 1 the uniform form,
b/δ > 1 the surface form, the range between carrying both (item 89). The test: at b/a = 0.02 the range holds the
second-order formula's value; at b/a = 0.5 the run carries a model error of the second-order size.

### Sprint 7: near the axis (D16)

`SolenoidRamp.electric_at` computes `far` only where `inside` is False or None, so a place whose range holds the axis
is inside and takes the near form. `ring_potential_per_ampere`, for a ρ whose range holds zero, uses Stokes on the
disc of radius ρ about the axis: A_φ(ρ) = Φ(ρ)/(2πρ), so |A_φ| ≤ (ρ/2) max|B_z| over the disc, the maximum taken by
the ring's B_z per ampere with the disc's range of places (Tier 11a's ring field); each component is the range
[−bound, bound]. The test: at a place 1 nm across the axis, both return ranges that hold the values at the axis and at
1 nm, and the ring's bound is near μ₀a²ρ/(4(a² + z²)^(3/2)), half the axial field times ρ.

### Sprint 8: symmetry by intersection (G1)

`check_positive_definite` replaces M_ij and M_ji by the intersection of their ranges (reciprocity, Neumann's integral
being symmetric) and refuses with A11.23 where the intersection is empty; it returns the factor and the symmetrized
matrix. The test: 0.5 ± 0.1 against 0.55 gives both entries [0.55, 0.55] widened by the second's radius; 0.5 ± 0.01
against 0.55 raises with A11.23.

### Sprint 9a: the solve's residual bound (D2)

Add `solve_with_bound(matrix, vector, factor, h)` to network.py: the nominal solve, the residual ρ worked with ranges,
and the bound ‖e‖_L ≤ h‖ρ‖_(L⁻¹) of section 4.3 through the Cholesky factor with ranges. The test: for 300 random SPD
systems of three, the bound holds the `Fraction` solution's distance in the L-norm.

### Sprint 9b: the step's defect and the run's bound (D2)

`CoupledCircuits` carries a `bound` in the W-norm: each step adds h³(M₃/24 + ‖A‖M₂/8) and the solve's residual
(section 4.3), with M₂ and M₃ from the energy inequality over the step; `nominal` stays for the arithmetic and the
currents leave `step` widened by the bound turned to components through λ_min(L). The test: an LC loop of 1 mH and
1 μF charged to 1 V, R = 0, after 1000 steps of 1 μs: each current's range holds the closed form cos(ω₀t) worked to 50
digits, and the bound is within a factor of 10 of the true error.

### Sprint 9c: the network in the scene (D2)

`Induction._step_network` takes the widened currents of 9b; `energy()` and the ledger read them. The registry's A11.28
text drops "estimated at half the step" and states the bound. The test: Faraday's ring in the scene (two 5 cm rings,
5 cm apart, 1 mV switched on) has the second ring's pulse area within its range of M ΔI₁.

### Sprint 10: the lone ring's rate bound (D3)

In `Induction._step_alone`, the rate bound of the EMF over the step is worked as `AxialRun._rate_bound` works it: the
EMF's derivative by duals on the hull of each carrier's place over the step, widened by |v|h + ½|a|h², with the
carriers' accelerations from their forces' ranges. A source's switch inside a step splits the step there. The network's
EMF line carries h²max|E″|/8 by the same duals. The test: a ring alone with a magnet carried at 1 m/s through its
plane: its current's range holds the run at a step a hundred times smaller.

### Sprint 11: the free magnet's step (D8)

In `AxialRun.step`, the reach widens by ½|a|h² with a from `_acceleration_span`, whose current spans the ring's range
over the whole step (the hull of I₀ and the step's end widened by its drift); the magnet's place and velocity take
velocity Verlet's local error bound from Tier 5's named integrator, once its L-sprints land (`tier5_lohner_audit.md`).
The test: a magnet released from rest has a reach of width at least ½|a|h²; the first two parts land now, the third
after Tier 5.

### Sprint 12: one quadrature round a ring, proven (D7)

Add to Tier 5's calculus (or call, if the operators inventory's named integral has landed) `periodic_trapezoid(g, n)`
with the bound 4πζ(2)M₂/N² of section 4.6, M₂ by nested duals over θ ∈ [0, 2π] as one range, and `midpoint(g, a, b,
n)` with (b − a)h²M₂/24. `flux_through_ring`, `circulation`, `motional_emf` and `TubeOfRings._sum` call them; the four
gap estimates go; `_circulation` and `circulation`'s inner sum become one call; `_general_flux` in the simulation calls
`flux_through_ring`. A11.33's evenness refusal goes with the gap. The test: the four dipoles of section 1 have ranges
that hold the 40000-point reference; a tangential A = cos(64θ) round a ring gives a range holding 0.

### Sprint 13a: the resistive limit's model error (D6)

`TubeOfRings.drag_coefficient` takes the speed and carries the share left out by the resistive limit as a labelled
model error of size Rm = μ₀σwv/2 (its order; the first-order coefficient read from Partovi and Morris, "Electrodynamics
of a magnet moving through a conducting pipe", Can. J. Phys. 84, 253 (2006), to read). The test: at Levin's terminal
speed (0.074 m/s) the model error is 5.1e-3 relative.

### Sprint 13b: the tube's ends and the moment's direction (D13)

`add_copper_tube` takes the tube's two ends; `_brake` applies the drag only where the magnet's range lies inside the
tube's span, with the stack summed between the ends relative to the magnet (TubeOfRings with the span in place of
±REACH) where it is near an end, the hull where its place straddles an end; a moment whose direction is off the tube's
axis is refused with A11.29. The test: a magnet dropped through a 0.2 m tube leaves it and falls at g below.

### Sprint 13c: the long solenoid's end correction (D13)

`SolenoidRamp` and `long_solenoid` take a length ℓ; the field on the axis inside is μ₀nI(cos θ₁ + cos θ₂)/2, and the
inductance carries Nagaoka's coefficient (Rosa and Grover 1912, Nagaoka's table) or, until it is read, its
first-order correction 8R/(3πℓ) as a labelled model error. An infinite solenoid stays as the limit ℓ → ∞, a Scene
setting. The test: a solenoid of ℓ = 10R has its centre field's range holding 0.98058 μ₀nI (cos θ = 5/√26), and
the coefficient 8R/(3πℓ) is checked against Nagaoka's table once read.

### Sprint 14: the ledger's bound (D12)

The source's work and the brake's heat by the trapezoid over the step with its error h³max|f″|/12; the pushes carried
with their ranges (`_newtons` keeps the radius); the gap of A11.31 compared with the bound of the one-step lag,
Σ h²|dF/dt|·|v| over the steps, worked from the same duals as sprint 10. `BALANCE_SHARE` and `1e-30` go; "kept" is a
decision by ranges: True when the gap's range lies inside the lag's bound, False when it lies outside, undecided
otherwise. The test: BAR_ON_RAILS_BRAKES' ledger is kept with its bound; with Lenz reversed it is broken.

### Sprint 15: decisions by the ranges in the scene (D11, G8)

Each comparison at induction.py:197-198, 224, 471-475, 495-496 and 572 decides with `decide` and carries the hull of
the outcomes the ranges leave open (item 89); the solenoid's flux takes the hull of πa²B and πR²B where the radii's
order is undecided, and a ring off the axis wholly inside or wholly round the solenoid takes its proven flux. The test:
a ring of radius 0.1 m ± 1 mm in a solenoid of 0.1 m gives the hull; a ring 1 cm off the axis inside gives πa²B.

### Sprint 16: the laws named (G2, G5, G6)

Add `kirchhoff_voltage(loop terms)`, the sum of the EMFs round a loop with its range, used by `CoupledCircuits.step`
as a check of its own result; a docstring line that the loop currents satisfy the current law by construction
(mesh analysis); `surface_flux(field, centre, normal, radius)` by a proven quadrature over the disc, beside
`flux_through_ring`, so Stokes's theorem is checked in a test; `require` at the entries G5 lists; `circulation`'s spoke
as radius(c e₁ + s e₂). The test: Stokes's two sides agree within their ranges for a dipole 2 cm from a 5 cm ring.

### Sprint 17: a current from carriers (D14)

Register A11.34, "A current is a flow of charge": criterion N = |I|Δt/e with Tier 11a's e, refused at N < 1; model
error 1/√N relative, the bound for independent carriers (Schottky), labelled. Add `carrier_count(current, window)` and
`carrier_fluctuation(count)` to ring.py; `Ring.step` records both for the step. The thermal term follows the owner's
answer to question 5. The test: the trigger's ring at 15.646 mA over 10 μs counts 9.77e11 electrons and reports
1.01e-6.

### Sprint 18 onward: other audits' work

Tier 11a's arithmetic-geometric mean stops on a criterion that never fires at m near 1 (D17): the 11a audit's sprint,
with a test that two 5 cm rings 1 mm and 0.1 mm apart give M within its range of Maxwell's formula worked to 50 digits.
The phasors become the complex type (G3, `mathematics_advanced.md` 2.1). The series forms of G4 after Tier 0's named
`expm1`. G9 after Tier 9's sprint 1. The lesson and its proofs (section 6) after the sprints above.

## 8. For the owner

The closed forms hold: the dipole's flux and its slope, Maxwell's mutual inductance, the ring's exact step in both
universes, the eddy drag, the machines and the circuit solve enclose the exact values in every check made (3872, 0
failures). The defects: one physics error, the carried magnet's field (D1); a coupled-circuit run carried at nominal
values whose currents read as exact (D2); estimates that read as proofs (D3, D6, D7, D8, D12); a quasi-static flag in
place of a model error (D4); idealizations with no limit named (D5, D13); the passage from electrons to a current
absent (D14); copper's figure in code (D10); unread or unquantified data (D15); refusals without their ids (D9); a
proven field refused near an axis (D16); and 11a's mean refusing close rings (D17).

Seven questions.

1. The carried magnet's field (D1). (a) Correct it to −v × B, the field relativity gives, adding the electric dipole
   v × m/c²; (b) keep (v · ∇)A and label it the field's transverse part. Recommended: (a). Einstein's asymmetry, the
   preset the lesson turns on, compares exactly these two fields.
2. The coupled loops (D2). (a) The proven bound of section 4.3 (the energy norm, the rule's B-stability, the residual
   of each solve); (b) a run at half the step as a labelled estimate. Recommended: (a); it costs one residual and one
   Cholesky solve per step, and the passive circuit's error does not grow.
3. The quasi-static limit (D4). (a) Carry (3/2)ε² as the model error of every field and refuse at (3/2)ε² ≥ 1; (b)
   keep the flag at 10⁻³. Recommended: (a), item 72's rule; it lets a run at ε = 0.3 proceed with a 13% model error
   shown.
4. The magnet in the copper tube (D6). Levin's magnets are as wide as four fifths of the pipe's bore. (a) Model the
   magnet as a uniformly magnetized cylinder (a sheet of current, its flux through a coaxial ring a closed form in K
   and E), which the ring stack integrates; (b) keep the point dipole and carry its next multipole as a labelled model
   error of relative order (R_m/a)², 0.65 for Levin's magnet. Recommended: (a); with (b) the comparison with the data
   decides nothing.
5. The current's fluctuation (D14, item 86). (a) Carry the carrier count and Schottky's 1/√N now, and the thermal
   √(kT/L) when Tier 12 brings a temperature; (b) add a scene temperature now and carry the larger of the two.
   Recommended: (a), so no tier imports a later tier's concept; the trigger's figures (1.0e-6 and 7.9e-6) go into the
   lesson as the forward reference.
6. The thin ring's model error (D5) waits on reading Rosa and Grover (1912). Recommended: sprint 6a first, by a reader
   with the PDF, and no bound "from memory" in the range meanwhile; until then the range carries the docstring's bound
   labelled an estimate in the A0.27 form.
7. Lenz's sign in creative mode (G8). The sign is held to ±1. (a) In creative mode allow any real s (a partial or
   magnified Lenz), shown as A11.21 lifted; (b) keep ±1 in every mode. Recommended: (a), item 88(4); s = 0 is
   induction switched off and stays A11.32's what-if.
