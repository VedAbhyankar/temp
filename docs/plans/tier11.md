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

---

The section below is the draft of 11d as it stood on `wip/plans-tiers-8-13`, kept here until it is finished in its
own file; the index above describes the finished plans.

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
