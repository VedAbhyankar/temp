# Plan: Tier 11, electromagnetism in four sub-tiers, and optics

Part of `docs/plans/tiers_8_to_13.md`, whose section 4 is the proposed amendment to the spec that this file builds
out. Packages `engine/tier11a_charge/`, `engine/tier11b_induction/`, `engine/tier11c_fields_that_move/`,
`engine/tier11d_optics/`.

**Assumption ids.** `tools/assumptions_table.py` reads an id as `A<int>.<int>`, so the four sub-tiers share one
sequence, A11.1 onward, in the order the assumptions are made; each registry lives in its sub-tier's package, and the
table's tier column names the sub-tier. The proposed ranges: 11a A11.1–A11.14, 11b A11.15–A11.24, 11c A11.25–A11.41,
11d A11.42–A11.52.

**Constants.** Since the SI of 2019, e = 1.602176634 × 10⁻¹⁹ C and c = 299 792 458 m/s are exact. μ₀ is measured:
CODATA 2018 gives 1.25663706212(19) × 10⁻⁶ N/A². The engine holds μ₀ with that range and derives ε₀ = 1/(μ₀ c²) =
8.8541878128 × 10⁻¹² F/m from it, written once, so that ε₀ μ₀ c² = 1 holds exactly within the ranges (the same care
Tier 5 took writing G M once). Coulomb's constant k = 1/(4π ε₀) = 8.9875517923 × 10⁹ N m²/C² carries μ₀'s range.

---

## 11a: charge, static fields and the Lorentz force

### In one paragraph

Two charged pith balls hang straight down because no Tier 10 Lagrangian knows charge, and no potential U(q) bends two
particles leaving one place in opposite directions to opposite sides. 11a adds charge as a property of a body and the
ampere as a fourth base dimension; Coulomb's law, written as a near-duplicate of Tier 5's gravitation on purpose, the
parallel called out in the code; the electric field and its potential; the magnetic field of wires, loops and
magnets by Biot–Savart, and from a vector potential as B = curl A by Tier 5's dual numbers; the Lorentz force, the
first force whose direction depends on the velocity; and the Boris pusher, whose rotation in a uniform magnetic field
is exact in size and wrong in phase by an amount known in closed form.

### The trigger

`tests/test_tier10_charged_pith_balls.py` (Tier 10's last commit): `scene.set_charge(ball, …)` raises
`AttributeError`; the balls should hang 0.1314 m apart, each thread at 7.55°; and no U(q) curves two particles leaving
one place with opposite velocities to opposite sides.

### The physics, and why each law must be so

- **Why the inverse square.** Draw the field as lines leaving a charge, their number fixed by the charge. Through a
  sphere of radius r they spread over 4π r², so their density, the field, falls as 1/r²: Gauss's law, div E = ρ/ε₀,
  in three dimensions. The test that the exponent is exactly 2 is a null one: inside a charged hollow sphere the field
  is zero exactly when the force is 1/r² (Cavendish 1773; Williams, Faller and Hill 1971 found the exponent 2 within
  3 × 10⁻¹⁶). CHARGED_SHELL_WHAT_IF shows a shell under 1/r^2.1 with a field inside.
- **The parallel with gravitation.** k q₁ q₂/r² and G m₁ m₂/r² have the same geometry; the differences are two signs of
  charge and a strength 1.24 × 10³⁶ times larger between two protons. `coulomb_force` is a near-duplicate of
  `gravitational_force` by the spec's rule, and its docstring says so.
- **Why there is no stable trap (Earnshaw, 1842).** In empty space φ obeys Laplace's equation, ∇²φ = 0, and a function
  whose Laplacian is zero has no minimum: its value at a point is the average of its values on any circle around it. A
  charge placed among fixed charges sits at a saddle and slides off (EARNSHAWS_SADDLE).
- **The Lorentz force, and why the magnetic part does no work.** F = q(E + v × B). The magnetic part is at right angles
  to v, so its power, F · v, is zero: a magnetic field turns a charge and never speeds it up. Why a force should depend
  on velocity at all is relativity's answer: a magnetic force in one frame is an electric force in another (Purcell),
  the subject of 13b's MAGNETISM_FROM_A_MOVING_FRAME.
- **No magnetic charges.** div B = 0: B's lines close on themselves. With B = curl A, div B = div curl A = 0 wherever A
  is twice differentiable, the same equality of mixed partials Tier 5 used for curl grad = 0.
- **The third law fails between moving charges.** Two charges, one moving along x and one along y, each in the other's
  magnetic field: the forces on them are neither opposite nor along the line between them (Feynman, Lectures Vol. II,
  §26-2). Mechanical momentum changes with no outside force (THIRD_LAW_FAILS). 11c answers: the field carries momentum,
  and the total is kept.

### The mathematics

- **The ampere.** `Dimension` gains `current`; C = A s, V = kg m² s⁻³ A⁻¹, T = kg s⁻² A⁻¹, Wb = T m², H = Wb/A,
  F = C/V, Ω = V/A.
- **The cross product in space** (Tier 1 re-opening): a × b = (a_y b_z − a_z b_y, a_z b_x − a_x b_z, a_x b_y − a_y b_x),
  each product's rounding counted. In a flat scene, a velocity in the plane and B across it give
  v × (B ẑ) = B (v_y, −v_x) = −B perpendicular(v), with Tier 6's `perpendicular`.
- **Fields of sources.** A point charge: φ = kq/r, E = −∇φ by duals. A straight wire segment: B of size
  (μ₀ I/4π d)(sin α₂ − sin α₁), its vector potential along the wire. A loop of radius a: on its axis B = μ₀ I a²/(2(a² +
  z²)^(3/2)); off it, through the complete elliptic integrals K(k) and E(k), both by Tier 8's arithmetic-geometric mean
  (E from the AGM's companion sum, its tail bounded by the quadratic convergence). A point dipole:
  B = (μ₀/4π)(3(m · r̂) r̂ − m)/r³.
- **Closed forms for the calculator.** Cyclotron motion: a circle of radius m v⊥/(|q| B) at ω = qB/m. Crossed fields:
  the guiding centre drifts at E × B/B², whatever the charge or the mass, and the charge runs a cycloid. Rutherford
  scattering: tan(θ/2) = k q Q/(m v² b). The magnetic mirror: μ = m v⊥²/(2B) is kept while B changes slowly; the
  charge turns back where B reaches B₀/sin² α₀; the loss cone is sin² α < B_min/B_max (30° for a ratio of 4).

### Numerical methods and their declared error

| What | Method | Error declared |
|---|---|---|
| A charge in uniform E and B | the Boris pusher: half an electric kick, a rotation of v by the angle θ = 2 atan(qB dt/2m), half a kick | proven: the speed exact up to rounding; the phase error per step, 2 atan(θ/2) − θ (at θ = 0.1 rad, −8.32 × 10⁻⁵ rad), accumulated exactly and declared in the place; the E × B drift reproduced exactly |
| Nonuniform B (a bottle, a dipole) | Boris | estimated by the half-step shadow (A5.6) |
| Many charges | Tier 5's World with the Coulomb field, Verlet | estimated as gravitation's (A5.6) |
| The fields of loops | the AGM | proven |
| The magnetic mirror's invariant μ | — | read each step; kept to a measured fraction |

### Engine additions

`engine/tier11a_charge/`: `units.py` (`AMPERE`, `COULOMB`, `VOLT`, `TESLA`, `WEBER`, `HENRY`, `FARAD`, `OHM`; `E`,
`C`, `MU0`, `EPSILON0`, `COULOMB_CONSTANT`); `coulomb.py` (`coulomb_force`, `coulomb_potential_energy`,
`ElectricInteraction(Field)` with charged members in either formulation, `UniformElectricField`); `magnetic.py`
(`UniformMagneticField`, `WireSegment`, `WireInThePlane`, `Loop`, `PointDipole`, each with `field_at` and
`vector_potential_at`); `elliptic.py` (`complete_elliptic_e`, with Tier 8's K); `lorentz.py` (`lorentz_force`,
`boris_step`, `boris_phase_error`); `closed_form.py` (`cyclotron`, `drift_in_crossed_fields`, `rutherford_angle`,
`mirror_turning_point`); `assumptions.py`.

**Excluded:** induction (11b); retardation and radiation (11c); matter and conductors as boundary-value problems
(11d's grid has conductors); relativistic momentum (13b); magnetic monopoles.

### Re-openings

| Earlier tier | What | Commit |
|---|---|---|
| 0 | `Dimension` gains `current`, the ampere; A0.40 "Four base dimensions: length, time, mass and current" | `tier0: the ampere, a fourth base dimension` |
| 1 | `Vector.cross` in three axes returns a vector; A1.6 reworded | `tier1: the cross product in space, for the Lorentz force` |
| 2 | A2.18, the third law's strong form, registered as a statement the Scene's pairs keep | `tier2: the third law in its strong form, stated` |
| 5 | `Environment.laws`: a force at right angles to the velocity keeps energy; A5.13 reworded | `tier5: a force at right angles to the velocity keeps energy` |
| tests | the architecture test orders sub-tiers; new word rows | `tier11a: the architecture test orders sub-tiers` |

### Older models kept as limits

- **Tier 5's instantaneous field** is the formulation here (A5.1 holds through 11b). Its error against the retarded
  field is bounded at 11c (the main file's section 7).
- **A uniform magnetic field** stands for a coil's field near its centre: the loop's off-axis field, by K and E,
  bounds the variation over the region a charge visits, as A5.28 bounds a planet's pull, and the cyclotron calculator
  is widened by it.

### Assumptions to register

- **A11.1** Charge is a property of a body, in coulombs, any real value; no process in the engine creates or destroys it.
- **A11.2** The ampere is the fourth base dimension; e and c are exact; μ₀ is CODATA 2018's with its range; ε₀ = 1/(μ₀ c²).
- **A11.3** Coulomb's law: k q₁ q₂/r² along the line between two charges, equal and opposite; in a flat scene, the
  inverse square of space (A5.20 carried).
- **A11.4** Electric and magnetic fields superpose.
- **A11.5** The Lorentz force, q(E + v × B); its magnetic part does no work.
- **A11.6** In a flat scene E lies in the plane and B across it, so a charge in the plane stays there; a source whose
  field would push a charge out of the plane is refused.
- **A11.7** B from wires, loops and dipoles by Biot–Savart; div B = 0; B = curl A by dual numbers.
- **A11.8** Through 11b the fields are those of the sources' present places (A5.1 for electromagnetism, relaxed at 11c).
- **A11.9** The Boris pusher; in a uniform B its rotation per step is 2 atan(qB dt/2m), its phase error proven.
- **A11.10** Magnetic forces between moving charges are no equal and opposite pair along the line; mechanical momentum
  is not promised where two moving charges interact.
- **A11.11** A magnet is a point dipole.
- **A11.12** Complete elliptic integrals by the arithmetic-geometric mean, their ranges proven by its bracket.
- **A11.13** (simulation) Charges, wires, loops and magnets by name, changed at any moment.
- **A11.14** (simulation) The field layers are readings: the sandbox draws E, B, φ and A from them and computes none.

### The Scene, the sandbox's controls and views

| Scene call | Sandbox control |
|---|---|
| `set_charge(object_id, charge)` | Inspector, Charge |
| `set_electrostatics(on)` | Environment: the electric field's group, its members ticked (Tier 5's idiom) |
| `add_uniform_electric_field(E)`, `add_uniform_magnetic_field(B)` | Environment: "Add a field" |
| `add_wire(name, start, end, current)`, `add_loop(name, centre, radius, current, axis=None)`, `add_magnet(name, at, moment, carried_by=None)` | Charges and currents panel; Wire tool (drag a segment), Loop tool, Magnet tool |
| `set_field_formulation("electric", "force" or "potential")` | the field's group |

Views: the layers E (arrows), B (in a flat scene a diverging wash, red out of the page and blue into it), φ
(equipotentials, Tier 5's style) and A (arrows); field lines traced from the samples; the speed and μ read for a
charge in a bottle.

### Presets

The spec's acceptance scenarios:

| Key | What it shows |
|---|---|
| LIKE_AND_UNLIKE | two 1 μC charges 1 m apart repel with k q²/r² = 8.98755 × 10⁻³ N; flip one and they attract with the same force, exactly |
| CYCLOTRON | a proton at 10⁶ m/s in 1 T circles with r = 1.04397 cm at 15.2452 MHz; the Boris phase error declared step by step |
| DIPOLE_FIELD_LINES | + and − charges 0.2 m apart: the lines leave + and end on −, the field along the axis pointing from + to − between them |
| PITH_BALLS | the trigger made to pass: 7.55° and 0.1314 m |

Wacky scenarios:

| Key | What it shows, and why it is vivid |
|---|---|
| MAGNETIC_BOTTLE | a charge between two coils, mirror ratio 4: it spirals back and forth along the axis, trapped; a second charge inside the 30° loss cone escapes through a neck |
| DRIFT_IN_CROSSED_FIELDS | in E = 1000 V/m across B = 0.01 T an electron and a proton, from rest, run cycloids of very different sizes and drift together at E/B = 10⁵ m/s the same way |
| EARNSHAWS_SADDLE | a charge at the centre of four fixed like charges: pushed in one direction it returns, in the other it leaves; no arrangement of charges holds it still |
| RUTHERFORD_GOLD_FOIL | 5 MeV alpha particles at a gold nucleus, at many impact parameters: the closest approach 45.5 fm, the deflections matching tan(θ/2) = k q Q/(m v² b), a few bounced straight back |
| MASS_SPECTROMETER | three isotopes from one slit land at three radii in proportion to their masses |
| THIRD_LAW_FAILS | two charges crossing at right angles: the forces drawn on them are not opposite, and the momentum row of the Laws table changes "as the environment allows", with A11.10 named |
| CHARGED_SHELL_WHAT_IF | a "what if": Coulomb's law as 1/r^2.1; a test charge inside a charged ring of charges feels a push, where under 1/r² it feels none |
| MAGNETIC_FORCE_DOES_NO_WORK | a charge in a strong nonuniform B: turned every which way, its speed, and so its kinetic energy, unchanged within the rounding of the Boris rotation |

### The lesson

- **The story.** The pith balls hang straight down. What pushes them apart, and how does the push know where the other
  ball is?
- **Why.** The inverse square from the geometry of field lines; the null test of the shell; superposition; Laplace's
  equation forbidding a trap; the magnetic force at right angles to the velocity; no magnetic charges.
- **What if.** The shell under 1/r^2.1; a magnetic force along the velocity (a "what if" that does work: the speed
  climbs and the Laws table flags energy); the third law between moving charges.
- **The numbers.** 8.98755 mN; 1.04397 cm and 15.2452 MHz; 10⁵ m/s; 45.5 fm; 30°.
- **Guide page.** `docs/guide/pages/tier11a_fields.html`, "Lines that close and lines that end": div and curl of E and
  B by dual numbers at chosen places; B = curl A worked for a wire; the Boris rotation and its phase error.
- **Literature.** MIT 8.02 Spring 2002 (Lewin): Lecture 1 (charges, Coulomb's law), 2 (field lines, superposition,
  dipoles), 3 (Gauss's law), 4 and 5 (potential, E = −grad V), 11 (magnetic field, Lorentz force), 13 (moving charges
  in B fields, cyclotron, mass spectrometer), 14 (Biot–Savart, Gauss's law for magnetism), 15 (Ampère's law). E. M.
  Purcell and D. J. Morin, *Electricity and Magnetism*, 3rd ed., ch. 1 to 6. D. J. Griffiths, *Introduction to
  Electrodynamics*, ch. 2, 3.1 (Laplace, Earnshaw), 5. J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas
  (1970). C. K. Birdsall and A. B. Langdon, *Plasma Physics via Computer Simulation* (1991), ch. 4 (the Boris
  rotation). E. R. Williams, J. E. Faller and H. A. Hill, Phys. Rev. Lett. 26, 721 (1971). E. Rutherford, Phil. Mag.
  21, 669 (1911).

### Commits, in order

1. `tier0: the ampere, a fourth base dimension`; `tier11a: the architecture test orders sub-tiers`.
2. `tier11a: charge and Coulomb's law, gravitation's twin` — the pith balls pass.
3. `tier1: the cross product in space, for the Lorentz force`.
4. `tier11a: the Lorentz force and the Boris pusher, its phase error proven` — the second pith-ball test passes for
   a magnetic field; the cyclotron's test.
5. `tier11a: wires, loops and magnets by Biot–Savart; B as the curl of A`; `tier11a: elliptic integrals by the AGM`.
6. `tier5: a force at right angles to the velocity keeps energy`; `tier2: the third law in its strong form, stated`.
7. `tier11a: the engine's assumptions`.
8. `tier11a: charges, fields and currents in the Scene`; `tier11a: the sandbox's charges, currents and field layers`.
9. The spec's presets; the wacky presets; the notes, walkthrough and guide page.
10. `tier11a: a magnet pushed into a ring drives no current` (11b's trigger) and
    `tier11a: a charged gas has no temperature` (Tier 12's trigger), both strict xfails.

### Risks, and questions for the owner

- **Flat scenes.** A11.6 refuses wires across the plane, whose B lies in the plane. Question 1: allow them in solid
  scenes alone (the plan's choice)?
- **Field lines.** Tracing them is drawing (like marching squares); the plan traces them in `simulation.readings` from
  the engine's field, labelled as drawing. Question 2: accept.

### The triggers to leave

- `tests/test_tier11a_magnet_into_a_ring.py`: a magnet of moment 1 A m² moves at 1 m/s along the axis of a ring of
  radius 5 cm, bent from copper wire 1 mm in radius (resistance 1.68 mΩ, self-inductance 0.251 μH). At 10 cm the flux
  changes at dΦ/dt = 26.98 μV, so a current of 16.06 mA should flow (L/R = 0.15 ms is short beside the magnet's
  0.1 s). In 11a a loop's current is what the user sets: it reads 0 A, and the test fails.
- `tests/test_tier11a_charged_gas_pressure.py`: 200 charged discs in a box; `readings.temperature(scene)` raises
  `AttributeError` (Tier 12's trigger, the spec's own).

---

## 11b: induction, in the quasi-static limit

### In one paragraph

A magnet pushed into a copper ring drives a current, and the current pushes the magnet back. 11b adds magnetic flux,
Faraday's law in a ring, Lenz's law as energy conservation, rings with resistance and self-inductance whose current
is a state of the scene, capacitors, magnets carried by bodies with the force and torque a field gives them, and the
induced electric field, an E whose lines close on themselves around a changing B. Every field is still that of the
sources' present places: the quasi-static limit, with its domain stated and its ratio read.

### The trigger

`tests/test_tier11a_magnet_into_a_ring.py` (above).

### The physics, and why each law must be so

- **Faraday's law from two thought experiments.** (1) A ring moved through a magnet's field: its charges move with it,
  each pushed by q v × B along the wire; added round the ring, the push is −dΦ/dt, the rate at which the ring's flux
  changes, by geometry alone. (2) The magnet moved and the ring still: no charge moves, so v × B is zero, yet Faraday
  (1831) saw the same current. So a changing B must make an E that pushes charges round a closed path:
  ∮ E · dl = −dΦ/dt, curl E = −∂B/∂t. An electric field with a curl: it cannot be the gradient of any potential, and
  it has no charge for its lines to end on. Einstein opened his 1905 paper with this asymmetry: two explanations of
  one current (MAGNET_AND_CONDUCTOR).
- **Lenz's law is energy conservation.** The current induced opposes the change of flux. Were it the other way, a
  magnet nudged toward a ring would make a current that pulled it in faster, making more current, pulling harder:
  kinetic energy from nothing. LENZ_REVERSED runs that world and the Laws table flags energy BROKEN.
- **Self-inductance and the field's energy.** A ring's own changing current changes its own flux and opposes the
  change: L dI/dt. The work to start a current I is ½ L I², stored in the field, B²/(2μ₀) per unit volume: the first
  energy the engine keeps in a field and not in a body (11c makes it general).
- **The circuit is an oscillator.** A ring with a capacitor obeys L q̈ + R q̇ + q/C = 0: Tier 9's damped oscillator,
  with L for the mass, R for the damping and 1/C for the stiffness. Energy passes between the capacitor's E and the
  coil's B at ω = 1/√(LC) (LC_SLOSH).
- **The quasi-static limit.** Every field here is the field of the sources' present state. That holds while light
  crosses the scene in a time short beside the time the sources change in: size/(c T) ≪ 1. A 10 cm ring and a
  magnet moving at 1 m/s past it: 10⁻¹ m/(3 × 10⁸ m/s × 0.1 s) = 3.3 × 10⁻⁹. The ratio is read and flagged when it
  passes 10⁻³ (A11.19).
- **Ampère's law at a charging capacitor.** A surface through the gap carries no current, one through the wire does:
  ∮ B · dl = μ₀ I gives two answers. The lesson leaves it as the question 11c answers.

### The mathematics

- **Flux.** Φ = ∫ B · dA = ∮ A · dl (Stokes, Tier 5's curl). A dipole on a ring's axis: Φ = μ₀ m a²/(2(a² + z²)^(3/2)).
  Two coaxial rings: Maxwell's mutual inductance, M = μ₀ √(ab)((2/k − k) K(k) − (2/k) E(k)), k² = 4ab/((a + b)² + d²),
  by the AGM.
- **The ring's current.** L dI/dt + R I = EMF(t). Over a step with the EMF held at its value at the step's start the
  solution is exact: I(t + dt) = I e^(−dt R/L) + (EMF/R)(1 − e^(−dt R/L)), with Tier 9's exp; the EMF's change within
  the step, bounded by its rate, is the declared error.
- **A magnet in a field.** Force ∇(m · B), torque m × B, both by duals.
- **The induced field of a changing solenoid**: E = −(r/2) dB/dt inside, −(R²/2r) dB/dt outside, along the circles.
  The betatron condition: a charge on a circle of radius r keeps its radius when the field there is half the mean
  field inside it.

### Numerical methods and their declared error

| What | Method | Error declared |
|---|---|---|
| A ring's current | the exact exponential step for a constant EMF | proven: the EMF's change within the step times the step, bounded |
| The magnet and the ring together | velocity Verlet for the magnet, the exponential step for the ring, alternated | estimated by the half-step shadow |
| Flux and mutual inductance of rings | closed forms, K and E by the AGM | proven |
| Flux through a polygonal circuit | ∮ A · dl by Gauss–Legendre quadrature | estimated by halving the panels |
| The quasi-static limit | — | the ratio size/(c T) read; flagged above 10⁻³ |

### Engine additions

`engine/tier11b_induction/`: `flux.py` (`flux_of_dipole_through_ring`, `mutual_inductance_of_rings`,
`flux_through_circuit`); `ring.py` (`Ring(centre, axis, radius, resistance, inductance)`, its current a state,
`step(dt, emf)`); `circuit.py` (`Capacitor`, `series_rlc`, which calls Tier 9's damped oscillator with L, R and 1/C);
`magnet_motion.py` (`force_on_dipole`, `torque_on_dipole`); `induced_field.py` (`SolenoidRamp`, its E inside and
outside); `quasi_static.py` (`quasi_static_ratio`); `assumptions.py`.

**Excluded:** the displacement current, retardation and radiation (11c); ferromagnetism and hysteresis; transformers
beyond two coupled rings; a general circuit solver (Kirchhoff networks).

### Re-openings

None in the engine. The simulation's energy ledger gains "Joule heat" and "magnetic energy" rows through the laws
registry (prerequisite P6).

### Older models kept as limits

- **The quasi-static field** is the limit of 11c's retarded field for size ≪ c T; its bound is 11c's (main file,
  section 7), and here the ratio is read and flagged.
- **A ring with no inductance**, I = EMF/R, is the limit L/R ≪ the EMF's time scale: the ring's exact step shows the
  lag L/R, 0.15 ms in the trigger.

### Assumptions to register

- **A11.15** Faraday's law: the EMF round a ring is −dΦ/dt.
- **A11.16** Lenz's law: the induced current opposes the change; a "what if" that reverses it is flagged.
- **A11.17** A ring has a resistance and a self-inductance; its current is a state of the scene.
- **A11.18** A ring's step is exact for an EMF constant through the step; the EMF's change within the step is declared.
- **A11.19** The quasi-static limit: fields are those of the sources' present state; the ratio size/(c T) is read and
  flagged above 10⁻³.
- **A11.20** A ring's Joule heat, R I², enters the energy ledger.
- **A11.21** A magnet in a field feels ∇(m · B) and m × B.
- **A11.22** A capacitor is a lumped C; a ring with a capacitor is Tier 9's damped oscillator.
- **A11.23** (simulation) Rings, capacitors and magnets carried by bodies, by name.
- **A11.24** (simulation) The laws: energy is promised counting the rings' magnetic energy and Joule heat.

### The Scene, the sandbox's controls and views

`add_ring(name, centre, radius, resistance, inductance, axis=None, capacitor=None)`, `set_induction(on)`,
`set_lenz_sign(sign)` (a "what if", flagged), `drive_ring(name, emf_amplitude, angular_frequency)`,
`add_magnet(name, at, moment, carried_by=body_id)`, `ramp_solenoid(name, rate)`. Controls: the Ring tool, the
Charges and currents panel's rings with their current and flux, the What if group. Views: the ring drawn with an
arrow for its current and a glow for its heat; the flux through it as a number and a graph; the induced E around a
changing solenoid as closed loops of arrows, the first field the user sees whose lines end nowhere; the energy ledger's
magnetic and heat rows.

### Presets

Acceptance (proposed; the spec's Tier 11 has none for induction):

| Key | What it shows |
|---|---|
| MAGNET_INTO_A_RING | the trigger made to pass: 16.06 mA at 10 cm, the ring pushing the magnet back |
| RL_RISE | a ring driven by a step of EMF: its current rises with time constant L/R |
| LC_SLOSH | 1 mH and 1 μF: energy passes between the capacitor's E and the coil's B at 5.0329 kHz |

Wacky:

| Key | What it shows, and why it is vivid |
|---|---|
| MAGNET_THROUGH_A_COPPER_TUBE | a magnet dropped through a stack of copper rings falls at a slow, steady speed, its weight's work turned into heat (MacLatchy, Backman and Bogan, 1993) |
| LENZ_REVERSED | a "what if": the induced current's sign flipped. The magnet is sucked into the ring and speeds up; energy flagged BROKEN, A11.16 named |
| MAGNET_AND_CONDUCTOR | Einstein's asymmetry side by side: a ring moved past a resting magnet and a magnet moved past a resting ring give the same current, one from v × B on the ring's charges and one from the induced E |
| JUMPING_RING | an alternating current in a coil throws a ring off its top: the ring's current lags its EMF, and the push wins over the pull each cycle (Elihu Thomson, 1887) |
| FARADAY_DISC | a copper disc of radius 0.1 m spinning at 100 rad/s in 0.5 T makes a steady 0.25 V between its rim and its axle |
| EDDY_BRAKE_PENDULUM | a copper plate swinging through a magnet's gap stops within a swing; the same plate cut into fingers swings on (Waltenhofen's pendulum) |
| BETATRON | an electron on a circle in a solenoid whose field is ramped is accelerated by the induced E alone, with no charge anywhere; it keeps its radius when the field there is half the field inside |

### The lesson

- **The story.** The ring sits dark while the magnet passes. Faraday's question, 1831: if a current makes a magnetic
  field, can a magnetic field make a current?
- **Why.** The two thought experiments; Lenz as energy conservation; the field's energy; the circuit as an oscillator.
- **What if.** Lenz reversed; induction switched off (the magnet falls through the tube at g).
- **The numbers.** 16.06 mA; 0.15 ms; 5.0329 kHz; 0.25 V.
- **Guide page.** `docs/guide/pages/tier11b_induction.html`, "A field with no source": the induced E's curl computed by
  duals beside −∂B/∂t; the flux worked for the dipole and the ring.
- **Literature.** MIT 8.02 Spring 2002 (Lewin): Lecture 16 (electromagnetic induction, Faraday's law, Lenz's law), 17
  (motional EMF, dynamos, eddy currents, magnetic braking), 20 (inductance, RL circuits, magnetic field energy), 25
  (driven LRC circuits). Griffiths, ch. 7. A. Einstein, Ann. Phys. 17, 891 (1905), §1 and the introduction. C. S.
  MacLatchy, P. Backman and L. Bogan, Am. J. Phys. 61, 1096 (1993). J. C. Maxwell, *A Treatise on Electricity and
  Magnetism* (1873), Vol. 2, art. 701 (the mutual inductance of two circles).

### Commits, in order

1. `tier11b: flux through a ring` — dipole on the axis, closed form.
2. `tier11b: Faraday's law in a ring with resistance and inductance` — the trigger passes.
3. `tier11b: the force and torque on a magnet`; the coupled run.
4. `tier11b: capacitors, and the circuit as Tier 9's oscillator`.
5. `tier11b: the induced field of a changing solenoid`.
6. `tier11b: the quasi-static ratio`; the engine's assumptions.
7. Scene, sandbox, presets, notes, walkthrough, guide page.
8. `tier11b: a charge 1 m away feels a current switched on at once` (11c's trigger), a strict xfail.

### Risks, and questions for the owner

- **Copper tube.** Its terminal speed depends on the rings' spacing and resistance; the closed form exists for a thin
  continuous tube. Question 1: compare against the closed form, or against the run's own energy balance alone?
- **Stiffness.** A ring's L/R of 0.15 ms beside a step of 1 ms: the exact exponential step handles it; a scene with
  many coupled rings needs their mutual inductances solved together. Question 2: limit 11b to rings coupled to magnets,
  each ring alone?

### The trigger to leave

`tests/test_tier11b_wiggle_and_wait.py::test_a_charge_one_metre_away_feels_nothing_for_the_first_3_3_ns`. A ring of
radius 5 cm driven by an EMF switched on at t = 0; a test charge at rest 1 m away in the ring's plane. The quasi-static
induced E reaches the charge in the first step: at t = 1 ns the force on it is nonzero. Causality, with light's speed
c, forbids any force before 3.33564 ns. The test asserts zero force at 1 ns and fails.

---

## 11c: fields that move

### In one paragraph

A current switched on here pushes a charge 1 m away at once in 11b's world. 11c relaxes A5 for electromagnetism.
Maxwell's displacement current, forced by charge conservation, completes the four equations; a changing B makes a
curling E and a changing E makes a curling B, and together they travel at c = 1/√(μ₀ ε₀). The engine holds the field
two ways, the user's choice at any moment: on a Yee grid, E and B each a state stepped by alternating half-steps of
Faraday's and Ampère–Maxwell's laws; and as the retarded field of each point charge, computed from the charge's own
recorded trajectory at the moment its light left. Fields carry energy and momentum, and the momentum the third law
loses between moving charges is found in the field.

### The trigger

`tests/test_tier11b_wiggle_and_wait.py` (above).

### The physics, and why each law must be so

- **The displacement current is forced by charge conservation.** The divergence of a curl is zero, so Ampère's law,
  curl B = μ₀ J, demands div J = 0: charge could never pile up anywhere, and a capacitor could never charge. Charge
  conservation says ∂ρ/∂t + div J = 0, and Gauss says ρ = ε₀ div E; so J + ε₀ ∂E/∂t has zero divergence, and
  curl B = μ₀ (J + ε₀ ∂E/∂t) is the one law consistent with both (Maxwell, 1865). The capacitor's paradox of 11b is
  resolved: the gap carries ε₀ ∂E/∂t.
- **Each field's change makes the other.** Faraday: curl E = −∂B/∂t. Ampère–Maxwell: curl B = μ₀ J + μ₀ ε₀ ∂E/∂t.
  In empty space, taking the curl of one and putting in the other gives ∂²E/∂t² = (1/μ₀ ε₀) ∇²E: a wave at
  1/√(μ₀ ε₀) = 299 792 458 m/s, computed from two constants measured on a bench with capacitors and coils (Weber and
  Kohlrausch measured their ratio in 1856). Light is this wave.
- **Why the field at a place is the source's past.** Information about the source travels at c, so the field here and
  now depends on the source where it was when its light left: the retarded time. Liénard and Wiechert's field has two
  parts: one falling as 1/R², Coulomb's, squashed along the motion for a fast source; and one falling as 1/R, across
  the line of sight, in proportion to the source's acceleration: radiation.
- **Why radiation falls as 1/R (J. J. Thomson's kink).** A charge that stops suddenly: outside the sphere light has
  reached since, the field lines still point to where the charge would be; inside, to where it is. The lines join
  across a thin shell running outward at c, and the kink in them is a field across the line of sight whose size, from
  the geometry alone, falls as 1/R. Energy flux E²/μ₀c through a sphere of area 4πR² is then the same at every R: the
  energy leaves for good. Larmor's power, q² a²/(6π ε₀ c³), follows.
- **Energy and momentum in the field.** u = ½(ε₀ E² + B²/μ₀) per unit volume; the Poynting vector S = E × B/μ₀ is its
  flow; Poynting's theorem ∂u/∂t + div S = −J · E balances the field's energy against the work it does on charges.
  Momentum per unit volume ε₀ E × B: two charges moving at right angles change their mechanical momentum, and the field's
  changes by the opposite amount (THIRD_LAW_FAILS, the total kept).
- **In two dimensions a flash never ends.** A 2D grid holds fields constant along z: its charges are lines. The wave
  equation's response to a flash in two dimensions is nonzero at every time after the front arrives: the light lingers
  in a fading wake. In three dimensions the front is sharp (FLASH_IN_FLATLAND).
- **What if.** The displacement current removed: no waves, and a disturbance spreads by diffusion
  (WITHOUT_DISPLACEMENT_CURRENT). Light slowed to 10 m/s: the delay visible at human scale (SLOW_LIGHT_UNIVERSE).

### The mathematics

- **The Yee grid.** In two axes with E in the plane: E_x at (i + ½, j), E_y at (i, j + ½), B_z at (i + ½, j + ½); E at
  whole steps and B at half steps. Faraday's half: B_z ← B_z − (dt/ds)(ΔE_y − ΔE_x); Ampère–Maxwell's half:
  E ← E + c² (dt/ds) curl B − (dt/ε₀) J. On the staggered grid div curl = 0 identically, so with charge-conserving
  deposition div E − ρ/ε₀ stays at its starting value exactly, in exact arithmetic.
- **Stability and dispersion.** Courant: c dt ≤ ds/√d in d dimensions. A plane wave e^(i(k·x − ωt)) on the grid obeys
  (sin(ω dt/2)/(c dt))² = Σ_i (sin(k_i ds/2)/ds)², the scheme's exact phase error, mode by mode and direction by
  direction. In one dimension at c dt = ds the scheme is exact on its nodes, as Tier 9's string is.
- **The discrete energy.** In vacuum without sources the Yee scheme keeps W = ½ Σ (ε₀ |Eⁿ|² + B^(n−½) · B^(n+½)/μ₀) ds²
  exactly, positive for a Courant number below 1 and equivalent to the plain energy within factors set by the Courant
  number (Taflove and Hagness, ch. 4; the factors derived in the notes).
- **Charge-conserving deposition** (Villasenor and Buneman, 1992): a charge moving from one place to another within a
  step deposits the current whose divergence is exactly minus the change of the grid's charge density.
- **The retarded time.** g(t_r) = c(t − t_r) − |x − r(t_r)| decreases strictly for |v| < c, so the root is unique and
  bisection on a bracket of recorded steps finds it; between two steps the trajectory is the integrator's own polynomial
  (Verlet's quadratic), so the root is that of the run's own path.
- **Liénard–Wiechert.** E = (q/4π ε₀)[(n − β)(1 − β²)/(κ³ R²) + n × ((n − β) × β̇)/(c κ³ R)] at the retarded time,
  κ = 1 − n · β, B = n × E/c.
- **The Galilean test** (13b's trigger): E′ = E + v × B, B′ = B, x′ = x − vt; the Ampère–Maxwell residual of a
  transformed plane wave, (c² − (c − v)²) ∂B′/∂x′.

### Numerical methods and their declared error

| What | Method | Error declared |
|---|---|---|
| The 1D grid at c dt = ds | Yee | exact on the nodes; rounding alone |
| The 2D grid's truncation | Yee | estimated: a run at half the cell and half the step, the gap times 4/3 (second order); beside it, the dispersion relation's exact phase error for the dominant wavenumber, read in the panel |
| The grid's rounding | floats in lists, one radius for the whole grid | proven: each step's rounding bounded from the largest field values, summed without growth by the discrete energy (A11.29) |
| Gauss's law | the staggered identity and charge-conserving deposition | proven up to rounding; the residual div E − ρ/ε₀ read and drawn |
| The absorbing boundary | a perfectly matched layer (Berenger, 1994) | measured: a test pulse's reflected energy, declared as the boundary's reflection |
| Retarded fields | Liénard–Wiechert on the recorded trajectory | proven for the run's own path; the path's range is the integrator's |
| Charges under retarded forces | Verlet with history | estimated by the half-step shadow |
| Charges on the grid | Boris, fields interpolated with the deposition's weights (no force on a charge from its own field at rest) | estimated; the grid's self-force on a moving charge measured |

### Engine additions

`engine/tier11c_fields_that_move/`: `yee_line.py` (`YeeLine(cells, length, boundary)`, sheets of charge and current);
`yee_plane.py` (`YeePlane(nx, ny, cell, polarization, boundary)`: `half_step_faraday(dt)`,
`half_step_ampere(dt, current)`, `paint(component, centre, width, amplitude)`, `probe(at)`, `energy()`,
`momentum()`, `poynting()`, `gauss_residual()`); `absorbing.py` (`MatchedLayer(thickness, grading)`); `deposition.py`
(`deposit(charge, before, after, grid)`, `interpolate(grid, at)`); `rounding.py` (`GridRounding`); `retarded.py`
(`Trajectory`, `retarded_time`, `lienard_wiechert`, `RetardedField(Field)`); `radiation.py` (`larmor_power`,
`dipole_pattern`); `galilean.py` (`galilean_fields`, `ampere_maxwell_residual`); `assumptions.py`.

**Excluded:** three-axis grids beyond tests (a 100³ grid has 25 times the cells of a 200² one and twice the components, about a second a step in floats);
matter (11d); radiation reaction (A11.37, with its bound); dispersive media; relativistic charges (13b; 11c flags a
charge past the Newtonian bound, main file section 7).

### Re-openings

| Earlier tier | What | Commit |
|---|---|---|
| 5 | A5.1 reworded: instantaneous action is gravitation's assumption | `tier5: instantaneous action is gravitation's assumption` |
| 4 | A4.3 reworded: an isolated system's momentum includes its field's | `tier4: an isolated system's momentum includes its field's` |
| 3 | A3.5: the energy account includes the field's; the ledger gains "radiated" | `tier3: the energy account includes the field's` |

### Older models kept as limits

- **Coulomb's and Biot–Savart's instantaneous fields** (11a, 11b) against the retarded field: the source has moved at
  most v_max r/(c − v_max) since the field now arriving left it, so the instantaneous field's error is bounded by the
  field's change over that displacement plus the radiation term k q a_max/(c² r). In WIGGLE_AND_WAIT the instantaneous
  formulation's declared range grows past the field itself beyond r ≈ λ/2π, where the radiation term dominates: the
  instantaneous model fails, shown as a range wider than the value.
- **The quasi-static ring** (11b) is the instantaneous model; its ratio size/(c T) is the same bound's leading term.

### Assumptions to register

- **A11.25** Maxwell's equations are stepped on a Yee grid: E and B are states, alternating half-steps of Faraday's and
  Ampère–Maxwell's laws.
- **A11.26** The Courant number is surely at most 1/√d; a larger step is refused.
- **A11.27** In one dimension at c dt = ds the grid is exact on its nodes.
- **A11.28** The grid's truncation is estimated from a run at half the cell and half the step; the dispersion
  relation's phase error per mode is exact and read.
- **A11.29** The grid holds floats; its rounding is bounded each step from its largest values and summed without
  growth, the discrete energy being kept.
- **A11.30** Current is deposited so that charge is conserved on the grid; Gauss's law then holds to rounding.
- **A11.31** The absorbing boundary's reflection is measured and declared.
- **A11.32** A grid in two axes holds fields constant along z: its charges and currents are lines across the plane.
- **A11.33** A retarded field is Liénard–Wiechert's, from the charge's recorded trajectory at its retarded time,
  bracketed and found by bisection.
- **A11.34** Electromagnetic influence travels at c: A5 is relaxed for electromagnetism; gravitation keeps A5.1.
- **A11.35** Fields carry energy, u = ½(ε₀ E² + B²/μ₀), flowing as S = E × B/μ₀, and momentum ε₀ E × B.
- **A11.36** Momentum and energy are promised counting the field's.
- **A11.37** No radiation reaction: a charge's own field does not act on it; the energy it radiates is shown as radiated
  and not taken from it, the fraction lost per radian of its motion bounded by τ₀ ω, τ₀ = 2kq²/(3mc³) (6.26 × 10⁻²⁴ s
  for an electron).
- **A11.38** Charges are slow: the Newtonian bound of section 7 is declared, and a charge past the scene's tolerance is
  flagged.
- **A11.39** (simulation) The electromagnetic field's formulation, instantaneous, retarded or grid, is chosen at any
  moment, each change a new stretch for the laws.
- **A11.40** (simulation) A painted disturbance keeps Gauss's law: any B_z, and E only as a swirl with no divergence.
- **A11.41** (simulation) A "what if" speed of light, set by changing μ₀ ε₀, is flagged in every reading.

### The Scene, the sandbox's controls and views

| Scene call | Sandbox control |
|---|---|
| `set_field_formulation("electromagnetic", "instantaneous" or "retarded" or "grid")` | EM field panel: three buttons |
| `add_field_grid(name, bounds, cells, polarization, boundary, courant)` | EM field panel: the grid's size, cell, polarization ("E in the plane", "E across the plane"), boundary |
| `paint_field(name, component, centre, width, amplitude)` | B brush; E swirl brush |
| `add_probe(name, at)` | Probe tool: a click; a graph of E and B at that place against time |
| `add_source(name, kind, at, amplitude, angular_frequency, phase=0)` | Source tool: a dipole, a pulse, a switched current |
| `set_displacement_current(on)`, `set_faraday(on)` | What if group |
| `step_half(law)` | Lesson mode: "Faraday: B from the curl of E", "Ampère–Maxwell: E from the curl of B", the curl about to be applied drawn as its own layer |
| `set_speed_of_light(c)` | What if group, flagged |
| `set_gauge("coulomb" or "lorenz")` | the potential layers' gauge |

Views: the layers E, B, φ, A, the energy density, the Poynting vector, ρ, J and the Gauss residual, each toggled;
split view (E beside B on one clock); field lines; probes' graphs; the energy ledger with the field's energy and the
radiated energy; the momentum ledger with the field's momentum.

### Presets

Acceptance (proposed):

| Key | What it shows |
|---|---|
| WIGGLE_AND_WAIT | the trigger made to pass, in three formulations side by side: instantaneous (the far charge stirs at once), retarded and grid (it stirs at 3.33564 ns) |
| SHEETS_IN_ONE_DIMENSION | a sheet shaken in its plane; the field −K(t − |x|/c)/(2 ε₀ c) reaches a sheet 1 m away at 3.33564 ns, exactly, the grid at Courant 1 |
| DIPOLE_ANTENNA | the radiation pattern, strongest across the dipole and zero along it; power against Larmor's |
| PAINT_B_WATCH_E | the lesson mode: a bump of B_z, a ring of E around it after one Ampère–Maxwell half-step, then a ring of B, spreading at c |

Wacky:

| Key | What it shows, and why it is vivid |
|---|---|
| FLASH_IN_FLATLAND | a flash on the 2D grid leaves a glowing wake behind its front; the same flash between sheets in one dimension, and from a point charge in the retarded formulation, leaves none |
| KINKED_FIELD_LINES | a charge driven along a given path at 0.3 c and stopped in 1 ns: Thomson's kink runs out at c, field lines bent across it |
| CHOCOLATE_IN_A_MICROWAVE | a cavity driven at 2.45 GHz: its standing wave's hot spots 6.12 cm apart; c = 2 × 6.12 cm × 2.45 GHz = 3.0 × 10⁸ m/s, measured as with a chocolate bar in a microwave oven |
| WITHOUT_DISPLACEMENT_CURRENT | a "what if": the ε₀ ∂E/∂t term removed. The same bump of B spreads by diffusion, slower and slower, and nothing travels |
| SLOW_LIGHT_UNIVERSE | a "what if": c = 10 m/s. A charge dragged by the mouse sends ripples that visibly crawl; a charge 5 m away answers half a second late |
| THIRD_LAW_FAILS_AND_THE_FIELD_PAYS | two charges crossing at right angles on the grid: the mechanical momentum changes, the field's changes by the opposite amount, the total kept within its range |
| PHASED_ARRAY | four dipoles a half wavelength apart; a phase delay between them steers the beam; change the delay and the beam swings |
| WHY_THE_SKY_IS_BLUE | dipoles driven at two frequencies with equal amplitudes: the higher radiates ω⁴ times more, 5.86 times for blue (450 nm) against red (700 nm) |

### The lesson

- **The story.** Switch on a current here; when does a charge over there feel it? 11b said at once.
- **Why.** The displacement current from charge conservation; each field's change making the other; c from two bench
  constants; the retarded time; Thomson's kink; the field's energy and momentum; Flatland's wake.
- **What if.** The displacement current removed; light at 10 m/s.
- **The numbers.** 3.33564 ns; 6.12 cm; Larmor's power; ω⁴.
- **Guide page.** `docs/guide/pages/tier11c_fields_that_move.html`, "Two curls that make a wave": the Yee cell; a
  half-step at a time on a 5 × 5 grid with every number shown; the dispersion relation's curve against direction;
  why div curl = 0 on the staggered grid.
- **Literature.** MIT 8.02 Spring 2002 (Lewin): Lecture 18 (displacement current), 22 (Maxwell's equations), 27
  (electromagnetic waves, the speed of light), 28 (Poynting vector, oscillating charges, radiation). MIT 8.03 Fall 2004
  (Lewin): Lecture 13 (electromagnetic waves, Maxwell's equations), 14 (accelerated charges, Poynting vector, Rayleigh
  scattering), 16 (standing electromagnetic waves, radiation pressure), 17 (wave guides, resonance cavities). Susskind,
  *Special Relativity and Classical Field Theory* (2012), Lecture 8 (Maxwell's equations), 9 (the Lagrangian for
  Maxwell's equations), 10 (mechanical, canonical and Noether momentum). Feynman, *Lectures*, Vol. II, ch. 18 (§18-4,
  a travelling field), 21 (solutions of Maxwell's equations with currents and charges), 26-2 and 27 (field energy and
  momentum); Vol. I, ch. 28. Griffiths, ch. 7.3, 8, 10, 11. J. C. Maxwell, "A Dynamical Theory of the Electromagnetic
  Field", Phil. Trans. 155, 459 (1865). K. S. Yee, IEEE Trans. Antennas Propag. 14, 302 (1966). A. Taflove and S. C.
  Hagness, *Computational Electrodynamics*, 3rd ed. (2005), ch. 3, 4, 7. J.-P. Berenger, J. Comput. Phys. 114, 185
  (1994). J. Villasenor and O. Buneman, Comput. Phys. Commun. 69, 306 (1992). J. J. Thomson, *Electricity and Matter*
  (1904), ch. 3.

### Commits, in order

1. `tier5: instantaneous action is gravitation's assumption` (re-opening).
2. `tier11c: the field on a line, stepped by Faraday and Ampère–Maxwell` — the trigger passes for sheets, exactly.
3. `tier11c: the grid's rounding, bounded by its discrete energy`.
4. `tier11c: the field on a plane, its truncation estimated, its dispersion read`.
5. `tier11c: an absorbing boundary`.
6. `tier11c: charges on the grid, current deposited to keep Gauss's law`.
7. `tier11c: retarded fields from a recorded trajectory` — the trigger passes for point charges.
8. `tier11c: field energy, momentum and the Poynting vector`; `tier4: …`, `tier3: …` (re-openings).
9. `tier11c: the Galilean test of Maxwell's equations` (13b's second trigger, a strict xfail).
10. The engine's assumptions; Scene; sandbox (layers, brushes, probes, lesson mode); presets; notes, walkthrough,
    guide page.
11. `tier11c: a glass slab the grid cannot hold` (11d's trigger), a strict xfail.

### Risks, and questions for the owner

- **Speed.** 22.8 ms a step for a 200 × 200 grid in floats on this machine; with half-cell checking runs, four times
  that. Question 1: accept floats with a proven global rounding bound (decision D11).
- **Two pictures of a charge.** On the grid a charge is a line; in the retarded formulation a point. Question 2: keep
  both, each labelled (the plan's choice)?
- **Self-force and numerical Cherenkov radiation** on the grid for fast charges are known artefacts of particle-in-cell
  methods. Question 3: flag charges faster than 0.3 c on the grid?
- **Radiation reaction** (decision D13).

### The triggers to leave

- `tests/test_tier11c_glass_slab.py::test_a_plane_wave_meets_glass_and_four_percent_reflects`: a plane wave at normal
  incidence on a slab of refractive index 1.5; (n − 1)²/(n + 1)² = 0.04 of its energy should reflect.
  `grid.set_permittivity(region, 2.25)` raises `AttributeError`.
- `tests/test_tier11c_maxwell_under_galileo.py` (13b's second trigger): the Ampère–Maxwell residual of the
  Galilean-transformed wave, 0.75 c² ∂B′/∂x′ at 0.5 c, where the test asserts zero.

---

## 11d: optics, as the behaviour of the field in matter

### In one paragraph

A wave meets glass and the grid has no glass. 11d gives each cell a permittivity and a conductivity, and makes some
cells perfect conductors. Reflection and refraction follow from Maxwell's equations at the boundary, checked against
Fresnel's equations; interference and diffraction from superposition; thin films' colours from two reflections and a
half-wave flip. Ray optics returns as the short-wavelength limit, built from Fermat's principle, traced exactly through
uniform regions and checked against the wave model wherever the two should agree, and shown failing where they
should not.

### The trigger

`tests/test_tier11c_glass_slab.py` (above).

### The physics, and why each law must be so

- **Why light slows in glass.** The wave shakes the glass's charges; each shaken charge radiates (11c); their wave adds
  to the passing one a quarter cycle late, and the sum is a wave whose crests advance more slowly: n = √ε_r
  (Feynman, Lectures Vol. I, ch. 31).
- **Snell's law from matching crests.** Along the interface the incoming, reflected and transmitted waves must rise
  and fall together, or the boundary conditions fail somewhere; so their wavenumbers along the surface agree:
  n₁ sin θ₁ = n₂ sin θ₂. Fresnel's coefficients follow from the continuity of the tangential E and B.
- **Brewster's angle.** The reflected wave is radiated by the glass's shaken charges; a dipole does not radiate along
  its axis; at the angle where the refracted and reflected directions are at right angles, the charges in the
  polarization with E in the plane of incidence shake along the reflected direction, and no light reflects. Fresnel
  says tan θ_B = n₂/n₁: 56.31° for glass. The other polarization reflects at every angle (BREWSTER_TWO_WAYS).
- **Total internal reflection, and light that tunnels.** Past the critical angle, asin(1/1.5) = 41.81° from glass to
  air, no wave travels into the air, and a field decays within a wavelength of the surface. Bring a second glass block
  within that distance and light crosses the gap (LIGHT_TUNNELS), the optical twin of quantum tunnelling.
- **Fermat from waves.** Paths near the one of stationary optical length arrive in phase and add; paths elsewhere
  cancel their neighbours. Rays are the paths that survive: ray optics is the wave's limit as λ → 0, valid where
  apertures are many wavelengths across (the Fresnel number a²/(λL) ≫ 1).
- **Poisson's spot.** Poisson derived from Fresnel's wave theory that the shadow of a disc has a bright spot at its
  centre, as a proof the theory was absurd; Arago looked and found it (1818).
- **Rainbows.** Rays through a drop are deviated least near 138°, and many rays bunch there: the bow at 42° from the
  point opposite the sun. Water's index falls with wavelength, so red (n = 1.331) bows at 42.37° and violet (1.343) at
  40.65°.

### The mathematics

- `Complex`, a pair of quantities with ranges; e^(iθ) by Tier 1's sines; phasors for steady waves.
- Fresnel's coefficients for both polarizations; R = ((n − 1)/(n + 1))² at normal incidence; the critical and Brewster
  angles; the evanescent decay length λ/(2π √(n² sin² θ − 1)); frustrated transmission in closed form.
- Interference: the double slit's Fraunhofer intensity cos²(π d sin θ/λ) sinc²(π a sin θ/λ) and its exact form from path
  lengths at a finite screen; a grating's maxima d sin θ = m λ; a thin film's reflectance by Airy's sum.
- Rays: intersections of a line with segments and circles in the engine's arithmetic; Snell and total reflection at
  each; Fresnel's weights for the split; the optical path ∫ n ds; in a medium whose n² grows linearly with height, rays
  are parabolas, in closed form (the mirage); elsewhere the ray equation d/ds(n dr/ds) = ∇n, stepped by Verlet.
- Cauchy's dispersion, n(λ) = A + B/λ², for rays.

### Numerical methods and their declared error

| What | Method | Error declared |
|---|---|---|
| A medium on the grid | Yee with ε_r and σ per cell; the Courant number set by vacuum's c, the fastest | as 11c; interfaces not along the grid are staircased, softened by averaging ε over each cell (sub-pixel averaging); the reflection's error measured against Fresnel |
| Conductors | tangential E set to zero on their cells | — |
| Rays in uniform regions | exact geometry | proven |
| Rays in graded media | parabolas in closed form for a linear n²; Verlet on the ray equation otherwise | proven; estimated by the half-step shadow |
| Ray against wave | — | each ray's lateral range widened by the diffraction blur λL/a, an estimate (the first dark fringe of the aperture); a proven bound is out of reach in general |

### Engine additions

`engine/tier11d_optics/`: `complex_numbers.py` (`Complex`); `materials.py` (`Material(permittivity, conductivity)`,
`Region` (polygons and discs), `set_material(grid, region, material)` with averaging, `Conductor`); `fresnel.py`
(`reflectance`, `transmittance`, `snell`, `critical_angle`, `brewster_angle`, `evanescent_length`,
`frustrated_transmission`); `interference.py` (`double_slit_intensity`, `grating_maxima`, `thin_film_reflectance`);
`rays.py` (`Ray`, `trace`, `optical_path`, `fermat_path`); `graded.py` (`ray_in_linear_profile`,
`ray_equation_step`); `cauchy.py`; `measure.py` (`reflected_fraction`, `fringe_positions`); `assumptions.py`.

**Excluded:** dispersive media on the grid (Drude and Lorentz models), nonlinear optics, negative index, anisotropic
crystals, partial coherence, quantum optics.

### Re-openings

None.

### Older models kept as limits

**Ray optics** as the short-wavelength limit of 11c's waves, its blur λL/a declared in the ray's range (above);
SLIT_NARROWED narrows a slit from 100 λ to 3 λ, and the ray model's sharp shadow leaves its declared range below about
10 λ. **A perfect conductor** is the limit σ → ∞ of a lossy one: the skin depth √(2/(μ₀ σ ω)) bounds the error.

### Assumptions to register

- **A11.42** A medium is linear, isotropic, lossless unless it has a conductivity, and the same at every frequency on
  the grid: n = √ε_r.
- **A11.43** A perfect conductor's cells hold zero tangential E; a lossy cell has conductivity σ.
- **A11.44** Interfaces not along the grid are staircased and averaged over each cell; their error is measured against
  Fresnel's equations.
- **A11.45** Fresnel's equations and Snell's law in closed form, with proven ranges.
- **A11.46** Complex numbers carry ranges on both parts.
- **A11.47** Rays run straight in uniform regions, refract by Snell and reflect wholly past the critical angle, split by
  Fresnel's weights.
- **A11.48** The ray model is declared valid where the Fresnel number is large; each ray's lateral range carries the
  diffraction blur.
- **A11.49** In a graded medium rays follow d/ds(n dr/ds) = ∇n: parabolas for a linear n², stepped otherwise.
- **A11.50** Rays' indices follow Cauchy's dispersion.
- **A11.51** (simulation) Materials are painted into a grid by region and changed at any moment.
- **A11.52** (simulation) Rays and waves can run in one scene, each drawn, neither acting on the other.

### The Scene, the sandbox's controls and views

`set_material(grid, region, permittivity, conductivity=0)`, `add_conductor(grid, region)`,
`add_plane_wave(grid, direction, wavelength, polarization, envelope)`, `add_ray(name, start, direction, wavelength)`,
`set_rays_on(on)`, `fermat_path(start, end, regions)`. Controls: the Material brush (glass, water, metal, a typed ε);
the Ray tool (drag from a source); the plane-wave source. Views: materials tinted; rays over waves in one view; the
reflected and transmitted fractions; an intensity screen along a line; the wavelength drawn as a colour
(a perceptual table in `viz/`, no physics).

### Presets

Acceptance (proposed):

| Key | What it shows |
|---|---|
| GLASS_SLAB_REFLECTS | the trigger made to pass: 4.0% reflected at normal incidence, against Fresnel |
| SNELL_AT_30_DEGREES | a plane wave at 30° into glass bends to 19.47°; the ray agrees |
| DOUBLE_SLIT_FRINGES | slits 1.5 λ apart: the bright fringes at 19.47° and 41.81°, the wave model's, and none in the ray model |
| RAYS_AGREE_WITH_WAVES | a lens 40 λ across: the ray's focus inside the wave's focal spot |

Wacky:

| Key | What it shows, and why it is vivid |
|---|---|
| LIGHT_TUNNELS | two glass blocks with an air gap past the critical angle: as the gap shrinks below a wavelength, light crosses where no ray can, matching frustrated transmission |
| POISSONS_SPOT | a bright line at the centre of a strip's shadow, the prediction meant to sink the wave theory, and found |
| RAINBOW_FROM_A_DROP | rays through a water drop bunch at 42.08°; red at 42.37°, violet at 40.65°; the secondary bow reversed above it |
| MIRAGE_ON_A_HOT_ROAD | rays through air whose index rises with height curve up as parabolas: the sky seen on the road |
| LIFEGUARD_FERMAT | a lifeguard runs at 7 m/s on sand and swims at 2 m/s: the quickest path to the swimmer bends at the waterline by Snell's law with an index ratio of 3.5 |
| BREWSTER_TWO_WAYS | the two polarizations at a glass surface: one's reflection vanishes at 56.31°, the other's never does |
| SOAP_FILM_COLOURS | a film thinning toward its top: colours band by thickness, and the top turns black, where a film far thinner than a wavelength reflects nothing because of the half-wave flip |
| FARADAY_CAGE | a wave outside a box of conductor: inside, nothing |
| WAVEGUIDE_CUTOFF | a metal channel: waves above its cutoff frequency travel along it, below it they die within a width |
| CHERENKOV_CONE | a charge driven at 0.8 c through a medium of n = 2, faster than light there: a cone of light at cos θ = 1/(n β), 51.32° from its path, the optical sonic boom |
| SLIT_NARROWED | the ray model's limit (above) |

### The lesson

- **The story.** Light meets glass. Why does it slow, why does it bend, and why does some come back?
- **Why.** Shaken charges and the late wave; crests matching along the surface; dipoles that cannot radiate along their
  axis; Fermat from stationary phase.
- **What if.** Light made of rays alone (no fringes, no Poisson spot, no tunnelling); a drop whose index did not depend
  on colour (a white bow).
- **The numbers.** 4%; 19.47°; 56.31°; 41.81°; 42.08°.
- **Guide page.** `docs/guide/pages/tier11d_optics.html`, "Where rays come from": stationary phase drawn as Feynman's
  arrows along many paths; Fresnel's coefficients against the grid's measurement; the ray's declared blur.
- **Literature.** MIT 8.02 Spring 2002 (Lewin): Lecture 28 (index of refraction), 29 (Snell's law, total reflection,
  dispersion, prisms, Huygens), 30 (polarizers, Malus, Brewster), 31 (rainbows), 33 (double-slit interference), 34
  (gratings, single-slit diffraction, angular resolution). MIT 8.03 Fall 2004 (Lewin): Lecture 18 (boundary
  conditions, Snell, total internal reflection, Fresnel, Brewster), 20 (Huygens, interference, thin films), 21
  (diffraction), 22 (rainbows). Feynman, *Lectures*, Vol. I, ch. 26 (Fermat), 29 and 30 (interference, diffraction), 31
  (the origin of the refractive index), 33 (polarization). Griffiths, ch. 9. R. Descartes, *Les Météores* (1637), on
  the rainbow. A. Fresnel, "Mémoire sur la diffraction de la lumière" (1819), with Arago's report. A. Farjadpour et
  al., Opt. Lett. 31, 2972 (2006): sub-pixel averaging.

### Commits, in order

1. `tier11d: permittivity per cell` — the slab reflects 4%.
2. `tier11d: conductors`; `tier11d: complex numbers with ranges`; `tier11d: Fresnel's equations`.
3. `tier11d: interference and diffraction measured against closed forms`.
4. `tier11d: rays by Fermat's principle`; `tier11d: rays in graded media`; `tier11d: the ray model's declared blur`.
5. The engine's assumptions; Scene; sandbox; presets; notes, walkthrough, guide page.

### Risks, and questions for the owner

- **Wavelength against grid.** Twenty cells a wavelength keep the grid's phase speed within about 0.3% (at a Courant number of 0.5); a
  double slit 10 λ from its screen needs about 400 × 200 cells, 50 ms a step. Question 1: acceptable?
- **Colour.** A thin film's colours need runs at several wavelengths, combined into a colour by a perceptual table in
  `viz/`. Question 2: accept the table as drawing.

### The trigger to leave

11d closes the electromagnetic track. Its open question, left for 13b, is the one 11c raised: Maxwell's equations
under Galileo's transformation.
