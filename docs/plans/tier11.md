# Plan: Tier 11, electromagnetism in four sub-tiers, and optics

Part of `docs/plans/tiers_8_to_13.md`, whose section 4 is the amendment to the spec that this plan builds out. Written
on 2026-10-06 from the draft of the same day, in the form and to the depth of the finished Tier 8 plan
(`docs/plans/tier8.md` on `wip/plan-tier8`). This file is the index: it records the owner's decisions, the text of
the spec to change, what the four sub-tiers share, and the order in which they are built. Each sub-tier has a plan of
its own.

| File | Sub-tier | Package | Opened by (in the sub-tier before's vocabulary) | Leaves by |
|---|---|---|---|---|
| `docs/plans/tier11a.md` | 11a: charge, static fields and the Lorentz force | `engine/tier11a_charge/` | Tier 10's two charged pith balls hang straight down | a magnet pushed into a copper ring drives no current; a charged gas has no temperature (Tier 12) |
| `docs/plans/tier11b.md` | 11b: induction, in the quasi-static limit | `engine/tier11b_induction/` | the magnet and the ring | a charge 1 m from a ring feels the ring's current switched on at once |
| `docs/plans/tier11c.md` | 11c: fields that move, and the end of instantaneous action | `engine/tier11c_fields_that_move/` | the charge that answers too soon | a plane wave meets glass the grid cannot hold; Maxwell's equations fail under Galileo's change of frame (13b) |
| `docs/plans/tier11d.md` | 11d: optics, the field in matter | `engine/tier11d_optics/` | the glass slab | 11d closes the electromagnetic track; its open question is 13b's |

## The owner's decisions, recorded

- **The split is accepted** (the overview's decision D1): Tier 11 is four sub-tiers, each forced by a failing test
  written in the vocabulary of the sub-tier before it, each a package of its own, ordered by the architecture test
  as (11, "a") < (11, "b") < (11, "c") < (11, "d") < (12, "") < (13, "b") (decision D10).
- **The relaxation of the spec's A5 for electromagnetism is accepted**: forces act at once at a distance through
  11b, and from 11c the electromagnetic field travels at c, held either as the retarded field of each point charge or
  as a state of its own on a Yee grid. Gravitation keeps A5.1; 11c's plan looks back over every force the engine has
  and keeps each instantaneous model as a limit with a bounded error (`tier11c.md`, *Finite propagation, for every
  force so far*).
- **Real data, historical above all**, each theory's prediction beside it, each figure with its exact source, verified
  where the environment allowed and marked where it did not (below, *The data*).
- **Finite propagation for every force so far** is the owner's emphasis, and 11c carries it.
- **The fields as layers** the user toggles, separately and together, built on Tier 5's environment of fields, and the
  user disturbing one field to watch the other respond (below, *Fields seen and disturbed*).

## The spec text to change

The spec is a living document (its Operating Instructions, item 7). With the owner's approval these are the changes,
each quoted as the new text.

1. **Foundational Assumptions Registry, row A5.** "First holds at": *Tier 5 (gravity), Tier 11a (Coulomb and
   Biot–Savart)*. "Relaxed at": *Tier 11c, for electromagnetism: Maxwell's equations stepped on a Yee grid, and the
   retarded (Liénard–Wiechert) fields of point charges; the instantaneous fields of 11a and 11b stay as limits with a
   declared bound. Gravitation keeps A5: general relativity is out of scope; Newton's instantaneous pull stays, its
   error estimated at the post-Newtonian order and the speed of gravity bounded by observation (GW170817).*
2. **Tier 11's section** becomes four sections, Tier 11a to 11d, each in the spec's form:
   - *Tier 11a — Charge, static fields and the Lorentz force.* Physics scope: charge; Coulomb's law (the parallel with
     gravitation called out in the code); E and φ; B from currents and magnets by Biot–Savart and as curl A; the
     Lorentz force. Math/code introduced: the ampere; the cross product in space; complete elliptic integrals by the
     AGM; the Boris step. Forbidden: fields that change in time; retardation; relativistic electrodynamics. Trigger to
     leave: a magnet pushed into a copper ring drives no current; and a charged gas has no temperature (to Tier 12).
     Acceptance: the spec's three scenarios of Tier 11 (like and unlike charges, cyclotron motion at r = m v/(q B),
     the dipole's field lines), and the pith balls.
   - *Tier 11b — Induction, in the quasi-static limit.* Flux; Faraday's law; Lenz's law as energy conservation; rings
     with resistance and inductance; the induced E, a field with a curl; the quasi-static limit with its ratio read.
     Forbidden: the displacement current; retardation; radiation. Trigger to leave: a charge 1 m from a ring feels
     the ring's current switched on within the first nanosecond.
   - *Tier 11c — Fields that move.* The displacement current, forced by charge conservation; Maxwell's equations on
     a Yee grid; the retarded fields of point charges; energy and momentum in the field; the end of instantaneous
     action for electromagnetism. Forbidden: matter on the grid; radiation reaction; three-axis grids beyond tests.
     Triggers to leave: a plane wave meets a slab of glass the grid cannot hold; Maxwell's equations, carried to a
     moving frame by Galileo's rules, fail.
   - *Tier 11d — Optics.* Permittivity and conductivity per cell; reflection, refraction, interference,
     diffraction, thin films against Fresnel and against measurement; ray optics as the short-wavelength limit.
     Forbidden: dispersive and nonlinear media on the grid; quantum optics.
3. **Tier 11's "Explicitly forbidden"**: *Maxwell's equations as a grid PDE before 11c, where causality forces them;
   relativistic electrodynamics (Tier 13b).* The old text, "no curl/div PDE solver", is withdrawn.
4. **Tier 11's "Math/code introduced"**: *`charge` held by the environment's electromagnetic field for each member*,
   in place of a `charge` attribute on Tier 2's `Particle` and Tier 6's `RigidBody`, if the owner accepts `tier11a.md`,
   question Q1.
5. **Tier 13b's trigger** gains a second: *or Maxwell's equations, carried to a frame moving at 0.5 c by Galileo's
   rules, fail Ampère–Maxwell's law by a residual of 0.75 c² ∂B′/∂x′ (11c's second trigger).*
6. **The Appendix's growth table**: row 11 becomes four rows (11a `charge`, Coulomb, Biot–Savart, the Lorentz force,
   Boris, the ampere, the cross product in space; 11b flux, rings, the induced E; 11c the Yee grid, retarded fields,
   field energy and momentum; 11d materials, Fresnel, rays), each with what it forbids.
7. **The Literature Map** gains the rows of the overview's section 13 and of each sub-tier's literature: MIT 8.02
   Spring 2002 (Lewin) by lecture; MIT 8.03 Fall 2004 (Lewin); Feynman, *Lectures*, Vol. I ch. 26 to 34 and Vol. II;
   Purcell and Morin; Griffiths; Jackson; Taflove and Hagness; Susskind's *Special Relativity and Classical Field
   Theory*.

## What the four sub-tiers share

**Assumption ids.** `tools/assumptions_table.py` reads an id as `A<int>.<int>`, so the four sub-tiers share one
sequence, A11.1 onward, in the order the assumptions are made; each registry lives in its sub-tier's package, and the
table's tier column names the sub-tier.

| Sub-tier | Engine | Simulation |
|---|---|---|
| 11a | A11.1 to A11.14 | A11.15 to A11.18 |
| 11b | A11.19 to A11.29 | A11.30 to A11.32 |
| 11c | A11.33 to A11.48 | A11.49 to A11.53 |
| 11d | A11.54 to A11.63 | A11.64 to A11.66 |

**Data ids.** Each sub-tier's register numbers its figures D11a.n, D11b.n, D11c.n, D11d.n. A figure used in two
sub-tiers keeps the id of the first.

**Constants.** e = 1.602176634 × 10⁻¹⁹ C and c = 299 792 458 m/s are exact (SI 2019). μ₀ is measured; CODATA 2018
gives 1.25663706212(19) × 10⁻⁶ N A⁻² (from memory: `simulation/datasets/codata.py` is checked against NIST's table
when written). The engine holds μ₀ with that range, derives ε₀ = 1/(μ₀ c²) and writes Coulomb's constant as
k = (μ₀/4π) c², once, so that ε₀ μ₀ c² = 1 holds exactly within the ranges.

**The electromagnetic field in Tier 5's environment.** Tier 5's `Environment` holds fields by name, each with its
members, each written in the "force" or the "potential" formulation, read at any place by `field_at`, `potential_at`
and `curl_at` (`engine/tier5_gravitation/fields.py`), and differentiated exactly by dual numbers (`calculus.py`).
Tier 11 keeps that idiom and grows it in four steps:

| Sub-tier | What the environment gains | Formulations |
|---|---|---|
| 11a | `ElectricInteraction` (Coulomb among charged members, gravitation's twin); uniform E and B; sources with no members of their own (wires, loops, magnets, shells); the members' velocities and charges handed to each field (a re-opening of Tier 5) | "force" or "potential", as Tier 5's; the field of the sources' present places |
| 11b | sources that change in time; rings whose current is a state; the induced field −∂A/∂t, the first field of the environment with a curl and no source | "instantaneous" (quasi-static), its ratio read |
| 11c | one electromagnetic field with three formulations, the user's choice at any moment; the grid, a state stepped on the scene's clock (P8); the retarded formulation, recording each charge's trajectory | "instantaneous", "retarded", "grid" |
| 11d | materials painted into the grid; rays traced through regions | "grid", with matter; rays beside it |

**Time steps.** The owner's rule, dt small enough that the integrator's error does not affect what a preset shows,
sets each sub-tier's default: Ω dt = 0.01 for a charge in a magnetic field (11a), a ring's exact exponential step
(11b), a Courant number of 0.5 on a two-axis grid with at least twenty cells a wavelength (11c, 11d), and exactly 1
on a one-axis grid, where the scheme is exact.

## Fields seen and disturbed

The layers are readings of the scene, sampled by the engine with ranges on a coarse grid and in plain floats on a
fine one, labelled so (decision D12); the sandbox draws them and computes nothing (A11.16).

| Layer | What it shows | From |
|---|---|---|
| E | arrows coloured by \|E\| | 11a |
| B | in a flat scene the across-plane B_z as a diverging wash, red out of the page and blue into it; arrows in 3D | 11a |
| φ, A | equipotentials; arrows | 11a; the gauge chosen at 11c (Coulomb or Lorenz), E and B unchanged by the choice |
| Field lines | traced from the samples, labelled as drawing | 11a |
| The induced E | E's curl part alone, closed loops round a changing B | 11b |
| Flux | through each ring, a number and a graph | 11b |
| u | the energy density ½(ε₀ E² + B²/μ₀) | 11b (rings' fields), 11c |
| S | the Poynting vector E × B/μ₀, arrows and streamlines | 11c |
| ρ, J, the Gauss residual | charge and current on the grid; div E − ρ/ε₀ | 11c |
| The curl about to be applied | in the lesson mode, the curl of E or of B drawn before a half-step adds it | 11c |
| Materials, rays, an intensity screen | ε_r tinted; rays over waves; intensity along a line | 11d |

A split view shows any two layers side by side on one clock.

| Sub-tier | The user disturbs | The other field answers |
|---|---|---|
| 11a | drags a charge, a wire's end, a magnet | E and B follow at once, labelled "instantaneous (A11.8)" |
| 11b | moves a magnet, ramps a coil, spins a disc | loops of induced E appear round the changing B at once; a ring's current rises with its time constant L/R; the quasi-static ratio size/(c T) is shown |
| 11c | paints a bump of B, a swirl of E (no divergence, so Gauss's law holds), drags a charge, switches on a current, starts a dipole | after one Ampère–Maxwell half-step a ring of E surrounds the bump; after the next Faraday half-step a ring of B outside it; the rings spread at c; the far charge answers after r/c |
| 11d | launches a pulse at glass, paints a material, narrows a slit | the reflected and transmitted pulses, Fresnel's fractions beside them; fringes; rays drawn over the waves |

## Finite propagation, across the sub-tiers

11a and 11b keep A5.1 for electromagnetism and say so in every reading (A11.8, A11.26): 11b reads the quasi-static
ratio, the light-crossing time of the scene over the time in which its sources change, and flags it above the scene's
tolerance. 11c ends instantaneous action for electromagnetism, and its plan's section *Finite propagation, for every
force so far* looks back over every force the engine has: contact and joints at the speed of sound (Tier 9's chain
as the model of a solid), gravity at the speed of light (Laplace's 1805 argument and its resolution; GW170817), and
electromagnetism; each earlier instantaneous model kept as a limit, with its bound in the ratio of a crossing time to
the time over which the sources move.

## The data

The owner asked for real data, historical above all, verified by search and fetch. The environment blocked every
fetch (Gallica, archive.org, Wikipedia, Project Gutenberg, MIT, DESY, the publishers), so verification used web
search summaries alone, and the session's search budget ran out before the last items. Each register says, figure by
figure, what was verified and how; a figure not verified stays out of the datasets until it is read in its printed
source. Verified, with search summaries as the evidence: Coulomb's three trials (1785); the bounds of Cavendish,
Maxwell, Plimpton and Lawton, and Williams, Faller and Hill; the photon-mass limit; Ørsted's 45°; Millikan's
(4.774 ± 0.009) × 10⁻¹⁰ esu; three entries of Geiger and Marsden's gold column; Faraday's ring of 29 August 1831;
Weber and Kohlrausch's 3.107 × 10⁸ m/s and Maxwell's 1865 comparison with Fizeau's and Foucault's figures; Fizeau's
apparatus and 315 300 km/s; Foucault's 298 000 ± 500 km/s; Rømer's ten minutes and twenty-two minutes; Hertz's speed
in air and in wires, and its resolution by Sarasin and de la Rive; Young's wavelengths; Newton's 1/178 000 inch;
Arago's 2 mm disc; Ptolemy's table of refraction; Descartes's 41°47′; N-BK7's n_d = 1.51680; Laplace's
7 × 10⁶ c; GW170817's 1.74 ± 0.05 s and its bound. The rest is marked in each register.

## Corrections to the draft, found while finishing it

1. A ring of copper wire carrying a slowly changing current has the self-inductance μ₀ a (ln(8a/b) − 7/4), the
   current spread through the wire (0.26650 μH for the trigger's ring), where the draft used the high-frequency form
   with −2 (0.251 μH); and the annealed-copper standard's resistivity gives 1.72414 mΩ and 15.646 mA (11a's trigger
   to leave).
2. The ring's nearest point is 0.95 m from the test charge 1 m from its centre: the earliest moment the charge can
   feel the ring is 3.16886 ns, and the trigger asserts no force before it (11b's trigger to leave).
3. Slits 1.5 λ apart give bright fringes at 0° and 41.81° and a dark one at 19.47° (11d).
4. Cavendish's null test needs a sphere of charge in space: a ring of charges in a plane has a field inside under the
   inverse square (11a, CAVENDISHS_SHELL).
5. MIT 8.02 Spring 2002: Lecture 26 is "Traveling Waves and Standing Waves" and Lecture 27 "Resonance and Destructive
   Resonance", per the course listing; the overview's section 13 lists Lecture 27 for electromagnetic waves and should
   be corrected.
6. The force and torque on a magnet move from 11b to 11a, forced by Ørsted's needle.
7. A0.40 is the measured-data convention (DATA.md); the ampere's new Tier 0 assumption takes the next free id.
8. The Boris step's radius error, √(1 + (Ω dt/2)²) − 1, joins its phase error, both proven in closed form.
9. The instantaneous field's bound against the retarded one is restated: β²/(1 − β²) for a source in uniform motion,
   proven from Heaviside's field; the acceleration's share estimated (11c; the overview's section 7 row to follow).
10. The glass slab's reflection is set against N-BK7's measured index, 4.2165%, beside the trigger's chosen n = 1.5
    and its 4% (11d).

## The order of work

11a, then 11b and 11c and 11d in turn; Tier 12 may open when 11a closes and run beside 11b to 11d (the overview's
decision D2). Within each sub-tier, the roles of the overview (E, S, V, P, D, and a data role R) in the order of that
sub-tier's commit table. 11c has the most engine work and splits it between two agents: the Yee grid, and the
retarded fields with the look-back over every force.

## Decisions for the owner, across the sub-tiers

Each sub-tier's plan lists its own questions; these cut across them.

| Id | Question | Recommendation |
|---|---|---|
| Q11.1 | Where a body's charge lives (11a, Q1) | in the electromagnetic field's membership, Tier 5's idiom; the spec's text item 4 above |
| Q11.2 | One CODATA edition for the whole engine | 2018, Tier 5's, until a single re-opening moves every constant |
| Q11.3 | An upper limit in DATA.md (11a, Q5) | add it, with "allowed" and "excluded" |
| Q11.4 | Figures printed without uncertainty (Coulomb, Fizeau, Weber and Kohlrausch, Geiger and Marsden) | historical statements with no verdict where no spread can be defended; √N for counts; DATA.md's `quoted()` where the source's last digit carries meaning, the lesson saying the comparison is optimistic |
| Q11.5 | Who reads the unverified sources | an agent with access to Gallica, the Biodiversity Heritage Library, the Royal Society's archive and the APS archive, given the registers' "to read" rows as its brief |
| Q11.6 | The run-time budget per preset (the overview's D18) | under two minutes by `tools/run_preset.py`; grids in floats with the proven rounding bound (decision D11) |

---

The sections below are the draft of 11b, 11c and 11d as it stood on `wip/plans-tiers-8-13`, kept here until each is
finished in its own file; the index above describes the finished plans.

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
