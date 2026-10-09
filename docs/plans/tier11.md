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

## Presets across the sub-tiers

Each sub-tier's acceptance presets make its trigger pass and cover the spec's scenarios; its inventive presets make a
law vivid by running the world with it, without it, or beside a historical measurement. The scenes the owner named
are marked.

| Sub-tier | Acceptance | Inventive | The owner's named scenes |
|---|---|---|---|
| 11a | 5: LIKE_AND_UNLIKE, CYCLOTRON_ORBIT, DIPOLE_FIELD_LINES (the spec's three), PITH_BALLS, OPPOSITE_CURVES | 16 | MAGNETIC_BOTTLE; CYCLOTRON_ACCELERATES |
| 11b | 4: MAGNET_INTO_A_RING, RL_RISE, LC_SLOSH, FARADAYS_RING | 11 | MAGNET_THROUGH_A_COPPER_TUBE and BAR_ON_RAILS_BRAKES, the eddy-current brake |
| 11c | 4: WIGGLE_AND_WAIT, SHEETS_IN_ONE_DIMENSION, RADIO_ANTENNA_RADIATES, PAINT_B_WATCH_E | 15 | RADIO_ANTENNA_RADIATES |
| 11d | 4: GLASS_SLAB_REFLECTS, SNELL_AT_30_DEGREES, DOUBLE_SLIT_FRINGES, RAYS_AGREE_WITH_WAVES | 17 | MIRAGE_ON_A_HOT_ROAD; RAINBOW_FROM_A_DROP |

The historical measurements each have a preset that sets the theory's prediction beside them: Coulomb's balance,
Cavendish's shell, Ørsted's needle, Thomson's tube, Millikan's drops, Geiger and Marsden's counts (11a); Faraday's
ring, Weber and Kohlrausch's speed from the bench (11b); Rømer's Io, Fizeau's wheel, Hertz's standing waves, Laplace's
delayed pull (11c); Ptolemy's table, Newton's rings, Young's slits, Arago's spot, Descartes's bow, Foucault's water
(11d).

## Finite propagation, across the sub-tiers

11a and 11b keep A5.1 for electromagnetism and say so in every reading (A11.8, A11.26): 11b reads the quasi-static
ratio, the light-crossing time of the scene over the time in which its sources change, and flags it above the scene's
tolerance. 11c ends instantaneous action for electromagnetism, and its plan's section *Finite propagation, for every
force so far* looks back over every force the engine has: contact and joints at the speed of sound (Tier 9's chain
as the model of a solid), gravity at the speed of light (Laplace's 1805 argument and its resolution; GW170817), and
electromagnetism; each earlier instantaneous model kept as a limit, with its bound in the ratio of a crossing time to
the time over which the sources move.

## The regime of each scene

A scene shows what it claims only in the regime its numbers put it in. Wherever charges move among one another, each
sub-tier's plan states the ratio of their Coulomb energy to their kinetic energy and chooses charges, masses and
distances to match the claim: 11a's trigger to Tier 12 holds 0.528 (Tier 12's plan found the draft's numbers at 53, a
crowd of charges pressing on the walls, and asked for these); RUTHERFORD's α particles start where the ratio is
4.55 × 10⁻⁴; two charges whose motion a scene is about are driven, so their push on each other cannot change it.
The readings flag a preset pushed out of its regime, with the ratio shown.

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
11. The charged gas of the trigger to Tier 12 takes 10⁻¹⁹ C per disc, Tier 12's request: the draft's 10⁻¹⁸ C made
    the Coulomb energy 53 times the kinetic.
12. The two protons of the trigger's second test leave one place: they are run as members of the magnetic field
    alone, since two protons at one place would hold an unbounded Coulomb energy.
13. Coulomb's 1785 trials and Geiger and Marsden's counts carry uncertainties estimated from their scatter about the
    model, labelled, in place of half a unit of their last printed digit.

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
| Q11.4 | Historical figures printed without uncertainty (Coulomb, Fizeau, Weber and Kohlrausch, Geiger and Marsden, Ptolemy, Young, Newton, Brewster) | never `quoted()` alone, which understates the scatter (Tier 12's plan found Boyle's table "disagreeing" with Boyle's law at 7 to 8 σ that way): an uncertainty estimated from the table's scatter about the model, labelled so, the lesson saying it cannot test the model beyond that scatter; √N beside it for counts; a single figure with no repeated readings shown as history with no verdict |
| Q11.5 | Who reads the unverified sources | an agent with access to Gallica, the Biodiversity Heritage Library, the Royal Society's archive and the APS archive, given the registers' "to read" rows as its brief |
| Q11.6 | The run-time budget per preset (the overview's D18) | under two minutes by `tools/run_preset.py`; grids in floats with the proven rounding bound (decision D11) |
