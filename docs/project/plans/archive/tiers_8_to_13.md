# Plan: Tiers 8 to 13b, with electromagnetism, fields that move, and optics

Written on 2026-10-06 for the owner to approve or change, and for the agents who will build it. It covers Tier 8
(constraints, joints, friction), Tier 9 (oscillation and waves), Tier 10 (analytical mechanics), Tier 11 split into
four sub-tiers (11a charges and the Lorentz force, 11b induction, 11c fields that move, 11d optics), Tier 12
(thermodynamics and statistical mechanics) and Tier 13b (special relativity). Each tier has a file of its own:

| File | What it plans |
|---|---|
| `docs/project/plans/tiers_8_to_13.md` | This file: the sequence, the amendment for electromagnetism and optics, the foundational assumptions mapped to the code, the re-openings, the older models kept as limits, what relativity changes, the laws and symmetries, the prerequisites, the owner's decisions. |
| `docs/project/plans/archive/tier8.md` | Constraints, joints, Coulomb friction, warm starting. |
| `docs/project/plans/archive/tier9.md` | Springs, damping, resonance, coupled oscillators, the chain and the wave equation. |
| `docs/project/plans/archive/tier10.md` | Generalized coordinates, the Lagrangian, the Hamiltonian, Noether, Liouville, chaos. |
| `docs/project/plans/archive/tier11.md` | 11a, 11b, 11c and 11d. |
| `docs/project/plans/archive/tier12.md` | Temperature, pressure, entropy, the arrow of time. |
| `docs/project/plans/archive/tier13b.md` | Special relativity, forced twice: by a hot gas and by Maxwell's equations. |

Every tier file has the same sections, in the same order: the trigger; the physics and why each law must be so; the
mathematics; the numerical methods and their declared error; the engine additions; the re-openings; the older models
kept as limits; the assumptions; the Scene, the controls and the views; the presets; the lesson; the commits in
order; the risks and the owner's questions; the trigger to leave.

## 1. What the owner asked, and how this plan answers it

The owner found the lessons sparse and formulaic, and asked for wacky scenarios shown in the simulation, lessons that
earn each law, a top-quality simulation, fields that disturb one another visibly, and granular plans up to
relativity. Later, the owner added: "as more tests fail or new phenomena are encountered we open up the layered
physics world and improve the modelling. When we get to relativity this will change more. Physical and mathematical
rigour and accuracy are paramount."

The plan answers in five ways.

1. Every law is earned before it is used. Each tier's lesson outline names the thought experiment or the symmetry
   that forces each law (Galileo's ship, Noether's theorem, Faraday's moving magnet, Einstein's light clock), the
   "what if" the sandbox runs with the law switched off or bent, and the numbers.
2. Every tier has at least five wacky presets, each a scene the sandbox runs, with an explainer whose numbers are
   read from runs. Across the six tier files there are 74 of them.
3. Fields become first-class. Tier 11 is split so that a changing magnetic field visibly makes an electric
   field, a changing electric field makes a magnetic one, and the two together travel at c. The fields are drawn as
   layers the user toggles, and the user disturbs one field and watches the other answer (section 4).
4. Older models stay, as limits with a bounded error. A deeper law does not delete the older one: the older one
   is derived from it, its error is bounded and declared in the ranges, and a preset outside its domain fails the
   check in the sandbox. That failure is the next tier's trigger (section 7).
5. Every assumption is mapped to the code, the spec's A1 to A9 and the ones the code leaves implicit, with the
   tier and the commit that relaxes each (section 5).

## 2. The sequence and the dependency graph

```
 Prerequisites, now, in parallel (section 10)          The laws-and-symmetries thread (section 9)
   P1 finish Tier 7          P4 the toolbar into panels      runs beside every tier: retrofits to the
   P2 the World's error      P5 split scene.py               closed Tiers 2 to 5 first, then each new
   P3 the Earth presets      P6 the laws as a registry       tier's rows in the Symmetries table
           |
           v
        Tier 8 ---> Tier 9 ---> Tier 10 ---> 11a ---+---> 11b ---> 11c ---> 11d
     constraints   springs    Lagrangian   charges  |   induction  fields   optics
                   waves      Hamiltonian  Lorentz  |              move
                                                    |                |
                                                    +---> Tier 12    |
                                                          gases      |
                                                            |        |
                                                            +--> 13b <+
                                                              relativity
```

### Why this order

Each arrow is a failing test written in the earlier tier's vocabulary:

| From | To | The failing scenario |
|---|---|---|
| 7 | 8 | Three boxes stacked on a floor sink and jitter; a block on a 30° incline slides where friction would hold it. |
| 8 | 9 | A block hung from a joint and pulled down 5 cm does not bounce: a joint is rigid, and a spring is forbidden at Tier 8. |
| 9 | 10 | A double pendulum built from two joints leaks energy and drifts at its joints; its slow normal mode, 2.39845 rad/s, is missed. |
| 10 | 11a | Two charged pith balls hang straight down: no Lagrangian of Tier 10 knows charge, and no U(q) bends two particles leaving one place with opposite velocities to opposite sides. |
| 11a | 11b | A magnet pushed into a ring of copper drives no current. |
| 11a | 12 | A gas of 200 charged discs in a box has no temperature and no pressure to read. |
| 11b | 11c | A current switched on in a coil pushes a charge 1 m away at once; light needs 3.33564 ns to get there. |
| 11c | 11d | A plane wave meets a slab of glass and the grid has no glass: it cannot reflect the 4% that (n − 1)²/(n + 1)² = 0.04 gives. |
| 11c | 13b | Maxwell's equations, Galilean-transformed to a frame moving at 0.5 c, fail Ampère–Maxwell's law by a residual of 0.75 c² times the field's slope. |
| 12 | 13b | An electron gas at 10⁹ K has 5.16% of its electrons faster than light under Maxwell–Boltzmann. |

### Parallel work

The spec says to work tier by tier, in order (Operating Instructions, item 1); the plan
keeps that rule for the order in which tiers close. Three kinds of work run in parallel without breaking it:

- Within a tier, five roles: the engine (E), the simulation (S), the sandbox (V), the presets and explainers (P),
  and the notes, walkthrough and guide page (D). E goes first, from the failing test; S and V start when E's first
  interfaces are committed; P starts when S's Scene calls exist; D starts when P's runs give numbers.
- Two tracks after 11a. The spec's own Tier 11 trigger to Tier 12 (a charged gas) is written in 11a's vocabulary,
  so Tier 12 can open when 11a closes and run beside 11b, 11c and 11d. This is a proposal for the owner (decision D2).
- The thread and the prerequisites touch closed tiers as logged re-openings, each its own commit, and run beside
  everything.

| Stage | Agents at once | Roles |
|---|---|---|
| Prerequisites P1 to P6 | 4 | P5 first (one agent, mechanical); then P1 (two agents: simulation and sandbox, presets and notes), P2 then P3 (one agent), P4 and P6 (one agent) |
| Tier 8 | 3 | E, then S and V, then P and D |
| Tier 9 | 3 | as Tier 8 |
| Tier 10 | 3 | as Tier 8 |
| 11a | 3 | as Tier 8 |
| 11b beside Tier 12 | 6 | three on each track |
| 11c | 4 | E split in two (the Yee grid; the retarded fields), S and V together, P and D |
| 11d | 3 | as Tier 8 |
| 13b | 4 | E, S, V (the spacetime view is new), P and D |
| The thread | 1 | throughout |

Each agent works in its own worktree with a complete brief and a scope of files; the coordinator merges in the order
E, S, V, P, D, and runs the tier's tests and `tools/style.py scan` before each merge.

## 3. The tiers in one paragraph each

Tier 8: constraints, joints and friction (`tier8.md`). Tier 7's three-box stack sinks because each contact is
solved alone with no memory and no friction. Tier 8 names the pattern Tier 7 used, a `Constraint`, and gives it a
memory: warm starting from last step's impulse, matched to the same contact by its features. It adds Coulomb friction
with a static and a kinetic coefficient, a contact that sticks while its sliding speed's range holds zero, a distance
joint and a revolute joint, and a position correction that moves bodies without touching their velocities and
declares the distance it moved. The pendulum's period gets its exact value, 4√(L/g) K(sin θ₀/2), with K computed by
Gauss's arithmetic-geometric mean, whose two sequences bracket the limit and so prove its range; the small-angle
formula becomes a limit with a proven error. The lesson earns the constraint force as the force with no formula,
d'Alembert's workless constraint and Gauss's least constraint, and friction from Bowden and Tabor's asperities.

Tier 9: oscillation and waves (`tier9.md`). A joint cannot bounce. Tier 9 adds the spring, Hooke's law earned as
the first term of any smooth potential near its minimum, damping, driving and resonance, coupled oscillators and
their normal modes, a chain of masses, and the first field with a state of its own, a string on a grid. For linear
systems the integrator's error is proven: the exact motion keeps the energy norm, so the global error is at most the
sum of the steps' local bounds. At a Courant number of exactly 1 the string's leapfrog scheme is exact on its nodes.

Tier 10: analytical mechanics (`tier10.md`). Joints solved one impulse at a time leak energy from a double
pendulum. Tier 10 derives equations of motion from L = T − U by nested dual numbers, exact within their ranges, and
integrates them with methods whose every step the engine proves symplectic by computing its Jacobian. Noether's
theorem becomes code: a coordinate on which L does not depend is found, and its momentum is promised. Phase-space
area, chaos and the prediction horizon, Bertrand's theorem (the inverse-cube universe), the brachistochrone and the
bead on a spinning hoop are its scenes.

Tier 11: electromagnetism in four sub-tiers (`archive/tier11.md`, and section 4 below). 11a adds charge, the ampere,
Coulomb's law, the magnetic field, the Lorentz force stepped by the Boris pusher (whose phase error per step is known
in closed form) and the three-axis cross product. 11b adds Faraday's law, Lenz's law as energy conservation, and
circuits with resistance and inductance, in the quasi-static limit. 11c relaxes A5 for electromagnetism: fields with a
state of their own on a Yee grid, and the retarded fields of point charges by Liénard–Wiechert; the user paints a
disturbance into one field and watches the other answer. 11d adds matter: permittivity, conductors, reflection,
refraction, interference, diffraction, thin films, and ray optics as the short-wavelength limit, checked against the
waves.

Tier 12: thermodynamics and statistical mechanics (`tier12.md`). A gas of hard discs, stepped from collision to
collision at the exact moments, gives temperature, pressure, the Maxwell–Boltzmann distribution, the ideal gas law
as a dilute limit, and entropy by counting. Run backwards, it does not return to its corner: the engine's own ranges
grow by a factor at every collision and cover the box before the reversal, which shows why.

Tier 13b: special relativity (`tier13b.md`). Forced twice: a hot gas with electrons faster than light, and
Maxwell's equations failing under a Galilean change of frame. 4-vectors on Tier 1's `Vector` with the Minkowski
metric, a proper time for every body, the Lorentz transformation, energy and momentum as one 4-vector, mass and
energy as one quantity. Newtonian mechanics stays, as the limit β → 0 with a proven bound declared in the ranges.

## 4. Proposed amendment to the spec: electromagnetism, fields that move, and optics

This section is a proposal to change the spec, made explicitly as the spec's Operating Instructions, item 7, and
CLAUDE.md, rule 8, ask: a tier boundary that turns out wrong is stated as wrong, with the code-level reason.

### 4.1 What the spec says, and why it cannot carry what the owner asked

The spec's Tier 11 computes fields from given charges and currents by Coulomb's law and the Biot–Savart law,
forbids "Maxwell's equations in full generality (no curl/div PDE solver)", and its assumption A5 (forces act
instantaneously at a distance) is "not relaxed anywhere in this spec". The owner now asks to see one field's
disturbance generate a disturbance in another field, and optics. Three code-level reasons put that outside the
spec's Tier 11:

1. An induced field has no source charge. Faraday's law, curl E = −∂B/∂t, gives an electric field whose curl is
   nonzero. The spec's Tier 11 builds E as a sum of Coulomb fields, each the gradient of a potential, and Tier 5's
   `calculus.curl` proves such a field curl-free wherever its potential is twice differentiable (A5.19). No sum of
   Coulomb fields can hold Faraday's E: the class that holds it is a new one.
2. A field that travels needs a state. Under A5 a field is a function of the sources' present positions:
   `Field.field_at(at, masses, positions, metric)` in `physics/gravitation/fields.py`. A wave between two
   charges is a field that exists where no source is and remembers what the sources did a while ago. It needs a state
   that the scene's clock steps, beside the bodies: a grid of values, or a history of each source's trajectory. No
   class in the engine holds either.
3. Optics is the behaviour of that state in matter. Reflection and refraction are boundary conditions on a
   travelling field at a change of permittivity; interference and diffraction are its superposition. Ray optics is
   its short-wavelength limit. None of it exists without point 2.

### 4.2 The split, each sub-tier forced by a failure

| Sub-tier | Adds | Forced by (written in the sub-tier before's vocabulary) | Relaxes |
|---|---|---|---|
| 11a: charge, static fields, the Lorentz force | charge, the ampere; Coulomb's law; E and its potential φ; B from wires and coils by Biot–Savart, and from the vector potential A as B = curl A by dual numbers; the Lorentz force; the Boris pusher; the three-axis cross product | `tests/test_tier10_charged_pith_balls.py`: the spec's own trigger | — |
| 11b: induction | magnetic flux; Faraday's law in a loop, EMF = −dΦ/dt; Lenz's law; rings with resistance and self-inductance; magnets as dipoles that move; the quasi-static limit, stated with its domain | `tests/test_tier11a_magnet_into_a_ring.py`: a magnet pushed into a copper ring at 1 m/s drives no current in 11a | — |
| 11c: fields that move | Maxwell's four equations stepped on a Yee grid, E and B each with its own state; the displacement current; charge-conserving current deposition; an absorbing boundary; Liénard–Wiechert retarded fields of point charges; field energy and momentum; the Poynting vector | `tests/test_tier11b_wiggle_and_wait.py`: a current switched on in a coil pushes a test charge 1 m away within the first nanosecond; causality forbids any push before 3.33564 ns | A5 for electromagnetism; the strong third law (momentum survives with the field's momentum counted) |
| 11d: optics | permittivity and conductivity per cell; perfect conductors; reflection and refraction checked against Fresnel's equations; interference, diffraction, thin films; complex numbers with ranges; ray optics by Fermat's principle, checked against the waves | `tests/test_tier11c_glass_slab.py`: a plane wave meets a slab of n = 1.5 and the grid has no glass to reflect 4% | — |

The spec's acceptance scenarios for Tier 11 (like and opposite charges with Coulomb's force exactly; cyclotron motion
at r = mv/(qB); the dipole's field lines from + to −) all belong to 11a. The spec's trigger to Tier 12 (a charged gas)
is written in 11a's vocabulary. The spec's forbidden list for Tier 11 keeps its second item (relativistic
electrodynamics waits for 13b) and drops its first, replaced by: "Maxwell's equations as a grid PDE arrive at 11c,
forced by causality, and no earlier."

### 4.3 Package names and the architecture test

The four sub-tiers are four packages: `physics/electromagnetism/charge/`, `physics/electromagnetism/induction/`,
`physics/electromagnetism/fields_that_move/`, `physics/electromagnetism/optics/`, and `physics/relativity/special/` for relativity.
`tests/test_architecture.py` reads a tier from `tier(\d+)_`; it becomes `tier(\d+)([a-z]?)_`, ordered as the pair
(11, "a") < (11, "b") < (11, "c") < (11, "d") < (12, "") < (13, "b"), so an 11a module never imports an 11b module.
Its LATER_TIER_WORDS gain rows for the sub-tiers: 11b `induct\w*|flux|emf|lenz`, 11c `retarded|yee|poynting|
radiat\w*`, 11d `refract\w*|permittivity|fresnel|snell|optic\w*`. This change is its own commit, a logged re-opening
of the architecture test, made when 11a opens.

### 4.4 A flat scene's fields, and why a flat grid is a world of line charges

A flat scene is a plane through space (A5.20): Coulomb's force between two point charges in it falls as 1/r², as
gravitation does. A two-dimensional Maxwell grid holds fields that do not change along z, so each charge on it is an
infinite line of charge across the plane, whose field falls as 1/r. The plan keeps both and says which is which:

- 11a and 11b use point charges in a plane through space (A5.20 kept): 1/r².
- 11c's retarded formulation uses point charges, in two axes or three: 1/r² near, 1/r radiation far.
- 11c's grid formulation in two axes holds line charges and line currents: the field near a charge falls as 1/r,
  its radiation as 1/√r, and a pulse leaves a wake behind its front, since in two dimensions the wave equation's
  Green's function is proportional to H(t − r/c)/√(t² − r²/c²), nonzero for every t > r/c (Huygens's principle, a
  sharp front with nothing behind it, holds in three dimensions and fails in two). The wake is itself a preset
  (FLASH_IN_FLATLAND).
- The grid's two polarizations. In two axes Maxwell's equations split into two independent sets: (E_x, E_y, B_z),
  E in the plane, for charges moving in the plane; and (E_z, B_x, B_y), E across the plane. A grid chooses one. A
  charge moving in the plane feels q(E + v × B) with E in the plane and v × (B_z ẑ) = B_z (v_y, −v_x) in the plane,
  so it stays in the plane: the first set is the one particles couple to. Brewster's angle appears for one set and
  not the other, as Fresnel's equations say (BREWSTER_TWO_WAYS).
- One-dimensional grids hold sheets of charge. In one dimension the scheme at a Courant number of exactly 1 is
  exact on its nodes, so the causality trigger is answered with a proven range: a sheet shaken in its own plane, the
  field of a surface current K = σ v(t), E = −K(t − |x|/c)/(2 ε₀ c) (Feynman, Lectures Vol. II, §18-4), arrives at a
  sheet 1 m away at 3.33564 ns, exactly.

### 4.5 Seeing one field make another

The environment's fields of Tier 5 (fields with members, each in a formulation) carry over. The electromagnetic field
is one field of the environment with three formulations, the user's choice at any moment:

| Formulation | Holds | A5 | What the user sees |
|---|---|---|---|
| "instantaneous" (11a, 11b) | Coulomb and Biot–Savart from the sources' present places; Faraday's E from dΦ/dt | held | the far charge answers at once |
| "retarded" (11c) | Liénard–Wiechert from each charge's own recorded trajectory, at its retarded time | relaxed | the far charge answers after r/c; a kink in the field lines runs outward at c |
| "grid" (11c, 11d) | E and B on a Yee grid, each its own state, stepped by Faraday's and Ampère–Maxwell's laws | relaxed | waves, cavities, radiation patterns, optics |

#### Layers

Each is a reading of the scene and a toggle in the view: E (arrows coloured by |E|, Tier 5's style); B
(in two axes the across-plane B_z as a diverging wash, red out of the page, blue into it); φ and A (potentials, in
the Coulomb gauge or the Lorenz gauge, the user's choice, with E and B unchanged by the choice); the energy density
u = ½(ε₀ E² + B²/μ₀); the Poynting vector S = E × B/μ₀; the charge density ρ and the current density J; the Gauss
residual div E − ρ/ε₀; field lines traced from the samples. A split view shows E and B side by side on one clock.

#### Disturbing a field

The user can drag a charge and let go; paint a bump of B_z with a brush; paint a swirl of E
(a curl with no divergence, so Gauss's law still holds); switch on a current in a wire; or start a dipole source.
Probes, placed by a click, graph E and B at a point against time.

#### One law at a time

The Yee scheme alternates the two laws by half-steps: Faraday's, B ← B − dt curl E, then
Ampère–Maxwell's, E ← E + c² dt curl B − dt J/ε₀. In the lesson mode the sandbox steps one half at a time, with two
buttons, "Faraday: B from the curl of E" and "Ampère–Maxwell: E from the curl of B", and draws the curl that is
being applied as its own layer just before it is added. A bump of B_z painted in an empty grid has a curl; the first
Ampère–Maxwell half-step turns that curl into a ring of E around the bump; the next Faraday half-step turns the ring's
curl into B outside the bump; and the ring spreads at c. The toggles "displacement current" (the c² curl B term's
partner, ∂E/∂t) and "Faraday's law" switch either law off: without the displacement current a disturbance spreads
by diffusion and nothing travels (WITHOUT_DISPLACEMENT_CURRENT).

### 4.6 Relativity forced by Maxwell

Beside the spec's trigger from Tier 12 (a particle faster than c), 11c gives relativity a second trigger, the one
Einstein named in the first paragraph of "On the electrodynamics of moving bodies" (Annalen der Physik 17, 891–921,
1905): a magnet moved past a conductor and a conductor moved past a magnet give the same current, by two different
explanations. The failing test, `tests/test_tier11c_maxwell_under_galileo.py`, takes a plane wave the grid holds,
E_y = E₀ f(x − ct), B_z = E₀ f(x − ct)/c, and changes to a frame moving at v = 0.5 c along x by Galileo's rules:
x′ = x − vt, t′ = t, E′ = E + v × B, B′ = B. In the new frame Faraday's law still holds, but Ampère–Maxwell's
law, ∂E′/∂t′ = −c² ∂B′/∂x′, fails by a residual of (c² − (c − v)²) ∂B′/∂x′ = 0.75 c² ∂B′/∂x′. Either Maxwell's
equations hold in one frame alone, which Galileo's principle of relativity (the same laws in every frame moving
steadily) forbids, or Galileo's transformation is wrong. Tier 13b keeps the principle and changes the transformation.

### 4.7 What is deliberately left out of the amendment

Radiation reaction (an accelerated charge's own field acting on it: the energy it radiates is read from the Poynting
flux and shown in the energy ledger as radiated and not taken from the charge, with its size bounded, see
`archive/tier11.md`); dispersive media on the grid (a rainbow is a ray preset, with the ray model's n(λ)); nonlinear optics;
three-axis grids beyond small tests (cost: section 10); quantum optics.

## 5. The foundational assumptions mapped to the code

### 5.1 The spec's A1 to A9

| Spec | Statement | Registered today as | Enforced at | Relaxed at, and by which commit |
|---|---|---|---|---|
| A1 | Space is a vector space | A1.1 | `Vector.__add__`, `Vector.__mul__` | Not relaxed. Minkowski spacetime (13b) is a vector space too; only its metric changes. |
| A2 | The number of axes is stated and switchable | A1.2, A1.14 | `Vector`'s axis count; `Scene.set_axes` | A design choice. 13b adds four-axis spacetime vectors, their count stated as before. |
| A3 | The metric is Euclidean | A1.3; the metric as a scene's choice, A5.14 | `Metric.length`, `EUCLIDEAN` | 13b: "tier1: the Minkowski interval of spacetime, for Tier 13b". The Euclidean metric stays as the spatial slice of one frame. |
| A4 | One universal time | A0.1 (a particle keeps no clock), A0.22 (one clock per scene), A0.17 (time steps forward), A0.38 (events pair in order) | `Particle1D.step`; `Scene.step`, `Scene.time` | 13b: "tier0: one clock per frame, and a proper time for each body" (engine) and the simulation's own commit for the Scene, its watches and its events. |
| A5 | Forces act instantly at a distance | A5.1 | `gravity.acceleration`, `integrators.mutual_gravitation` | 11c for electromagnetism: "tier5: instantaneous action is gravitation's assumption; electromagnetism relaxes it at 11c" (the registry's wording), then 11c's retarded and grid formulations. Gravitation keeps it; general relativity is out of scope. |
| A6 | Space and time are continuous | A0.2 | `Quantity.__init__`, `_make` | Not relaxed. Tier 12's reversible gas on an integer lattice breaks it knowingly as a "what if", flagged by its own assumption. |
| A7 | The system is closed | A0.3, A0.23, A2.9 | `Particle1D.step`, `Scene.step`, `Particle.apply_force` | Not relaxed for a scene as a whole. Each input from outside is a flag in the Laws table: friction's heat (8), a drive (9), a driven body (8), a heat bath (12). |
| A8 | Dynamics are deterministic | A0.4 | `Particle1D.step` | Not relaxed. Tier 12 draws random starting states in the simulation layer from a seeded `random.Random`, so a run is reproduced from its seed. The engine imports `math` alone and draws nothing. |
| A9 | Mass is conserved separately from energy | A2.1 | `Particle.mass` | 13b: "tier2: mass is kept in Newtonian scenes; a composite's rest mass includes its energy". |

### 5.2 Assumptions the code holds and leaves implicit, made explicit

Each row below becomes a registered assumption in the tier named, as its own commit, so that a later tier can relax
it by name.

| Implicit assumption | Where the code holds it | Registered as | Fails or is relaxed at |
|---|---|---|---|
| Velocities add (Galilean) | `tier1_vectors.closed_form.relative_velocity`; registered as A1.13, with "no limit on its size" | already A1.13 | 13b: Lorentz composition; Galileo's sum kept as the limit uv ≪ c², with the bound of section 7 |
| The scene's frame is inertial | A2.10 | already A2.10 | Tier 10 adds rotating coordinates as a choice of coordinates, with Coriolis and centrifugal terms derived from L; the scene's frame stays inertial |
| The third law, strong form: equal, opposite and along the line between the bodies | A2.15 (a push between two bodies is a pair), A4.5 (along the line of centres), A5.3 (gravitation along the line), A7.5 (equal and opposite at one point) | new: A2.18, "Forces between bodies come in equal and opposite pairs along the line between them" | 11a: the magnetic forces between two charges moving at right angles are neither opposite nor along the line (THIRD_LAW_FAILS); 11c: momentum is kept once the field's momentum ε₀ ∫ E × B dV is counted |
| Momentum is the bodies' alone | A4.3 | amended by 11c: "tier4: an isolated system's momentum includes its field's" | 11c |
| Energy is the bodies' and their pairs' alone | A3.5, A5.10 | new at 11c: field energy ½(ε₀ E² + B²/μ₀) | 11c |
| A force depends on positions alone | A2.9; `Law.accelerations(masses, positions)` in `tier5_gravitation/integrators.py` | new at 9: drag on a velocity; at 11a: the Lorentz force | 9 and 11a: "tier5: a law of motion may depend on the bodies' velocities" |
| A contact acts at once across a rigid body | A4.5, A4.9, A7.5 to A7.10 | new at 13b, A13.n: "A rigid body passes a push across itself at once; in a relativistic scene its size over c is declared, and a body faster than the bound allows is refused" | 13b |
| Mechanical energy has nowhere to go but motion and position | A3.5 | new at 8: "Friction's work is heat", read in the ledger; given its meaning at 12 | 8, 12 |
| Fields superpose | `Environment.forces` sums the fields | new at 11a: "Electromagnetic fields superpose": exact in vacuum | not relaxed (gravity's nonlinearity is general relativity's) |
| Inertial mass is gravitational mass | A2.7 | already A2.7 | Kept: the seed of general relativity, out of scope. The thread's "what if" breaks it in a preset (HEAVY_FALLS_FASTER) |
| An accelerated charge does not feel its own field | — | new at 11c: "No radiation reaction", with the bound τ₀ ω on the fraction of energy lost per radian, τ₀ = 2ke²/(3mc³) = 6.26 × 10⁻²⁴ s for an electron | not relaxed |
| Space is isotropic and homogeneous; the laws do not change in time | the Euclidean metric's symmetries; no time in a force law | new at the thread's first commit: the Symmetries table, each symmetry checked by computation (section 9) | broken in chosen presets (taxicab space, scheduled fields, a planet's pull) |
| Molecular chaos, equal a-priori probability | — | new at 12 | Tier 12 states them as the assumptions under which Maxwell–Boltzmann is expected, and FERMI_PASTA_ULAM_TSINGOU shows a system where they fail |
| Small amplitude, small slope, quasi-static, linear media, far field | — | new at 9, 9, 11b, 11d, 11d, each with its domain and its bound (section 7) | each at the tier that brings the deeper model |

## 6. Re-openings forced by each tier

Each re-opening is its own commit, prefixed with the earlier tier's number, logged in that tier's notes under
*Re-openings* (CLAUDE.md, rule 5), with its Failure line naming the later tier's need. The tier files give the
details; this is the full list.

| Forced by | Earlier tier | File, class or assumption | Change | Commit title |
|---|---|---|---|---|
| 8 | 7 | `tier7_collision/narrow.py`, `ContactPoint` | each contact point carries the feature pair that made it (the reference face and the incident corner), for persistence | `tier7: contact points carry the features that made them` |
| 8 | 7 | `tier7_collision/solver.py`; A7.7, A7.11 | the solver stays as the memoryless baseline; Tier 8's solver with memory off and no friction is proven to give the same impulses | `tier7: the memoryless contact solver becomes Tier 8's baseline` |
| 8 | 5 (simulation) | `Scene.laws`, `readings.laws`; A5.16 | the laws checked become a registry each tier adds to | `tier5: the laws a scene checks become a registry` |
| 8 | 0 (simulation) | `Phase`, `Spin` in `simulation/scene.py`; A0.32 | a calculator's stretch becomes any closed form with a state at each moment; constant acceleration and constant torque are two kinds | `tier0: a calculator's stretch is any closed form` |
| 8 | 6 | `tier6_rotation/shapes.py` | `Ring`, I = m r², if the owner keeps the hoop race (decision D9) | `tier6: a ring, for a race down a ramp` |
| 9 | 1 | `tier6_rotation.body.reduced` moves to `tier1_vectors/angles.py` | an oscillator's phase passes ±8 rad within a second; reduction by whole turns is Tier 1's mathematics | `tier1: angles reduced by whole turns before their series` |
| 9 | 5 | `integrators.Law`, `World`; A5.5, A5.6 | a law of motion may depend on velocities (drag); the World passes them | `tier5: a law of motion may depend on the bodies' velocities` |
| 10 | 5 | `tier5_gravitation/calculus.py`, `Dual` | sines, cosines and exponentials of dual numbers, d sin u = cos u du | `tier5: dual numbers carry sines, cosines and exponentials` |
| 10 | 2 | A2.10 | the scene's frame stays inertial; rotating coordinates are a Lagrangian's choice | `tier2: the frame is inertial; rotating coordinates are a choice of coordinates` |
| 11a | 0 | `Dimension`, A0.5, A0.6 | a fourth base dimension, current, in amperes; new A0.40 | `tier0: the ampere, a fourth base dimension` |
| 11a | 1 | `Vector.cross`; A1.6 | the cross product of two vectors in space, a vector | `tier1: the cross product in space, for the Lorentz force` |
| 11a | 5 | `Environment.laws`; A5.13 | a force at right angles to the velocity does no work and keeps energy | `tier5: a force at right angles to the velocity keeps energy` |
| 11a | 2 | new A2.18 | the strong third law made explicit | `tier2: the third law in its strong form, stated` |
| 11a | tests | `tests/test_architecture.py` | sub-tiers ordered; new word rows | `tier11a: the architecture test orders sub-tiers` |
| 11c | 5 | A5.1's wording | instantaneous action is gravitation's | `tier5: instantaneous action is gravitation's assumption` |
| 11c | 4 | A4.3 | an isolated system's momentum includes its field's | `tier4: an isolated system's momentum includes its field's` |
| 11c | 3 | A3.5 | energy includes the field's; the ledger gains "radiated" | `tier3: the energy account includes the field's` |
| 12 | 0 | `Dimension` | a fifth base dimension, temperature, in kelvins; new A0.41 (decision D14) | `tier0: the kelvin, a fifth base dimension` |
| 13b | 0 | A0.1, A0.22, A0.38 | one coordinate time per frame; a proper time per body; events in order within a frame, timelike pairs in every frame | `tier0: one clock per frame, and a proper time for each body` |
| 13b | 1 | `metric.py`; A1.3, A1.13 | `MINKOWSKI`, the interval; Galilean addition kept as a limit | `tier1: the Minkowski interval of spacetime` |
| 13b | 2 | A2.1, A2.3 | rest mass; F = dp/dt | `tier2: mass is kept in Newtonian scenes` |
| 13b | 3, 4 | A3.3, A4.1, A4.6, A4.7 | kinetic energy and momentum as limits; collisions keep the 4-momentum | `tier3: kinetic energy as the limit of (γ − 1) m c²`, `tier4: momentum as the limit of γ m v` |
| 13b | 6, 7, 8 | rigid bodies, contacts, joints | a rigid body's size over c declared; refused beyond the bound | `tier7: a rigid body in a relativistic scene declares its size over c` |

## 7. Older models kept as limits, with a bounded error

When a deeper model arrives the older one stays. It is derived as a limit of the new law; its error is bounded and
declared in the ranges, as the integrator's truncation is; so an old preset stays validated only within its derived
domain, and a preset outside that domain fails the check in the sandbox, which is where the next tier's trigger is
seen. The engine does this once already: Tier 5 derived the uniform field from Newton's gravitation, bounded what
g h leaves out by g h²/R (A5.21), and `Scene._bound_planet_model` grows each calculator stretch's model error by the
pull's variation over the region the body visits (A5.28).

### The mechanism, generalized

A calculator's stretch already carries `phase.model`, a pair (dx, dv) added to its
ranges. Each older model below gets a function `model_bound(state, dt)` in the tier that brings the deeper law,
returning how far one step of the older model can stray from the deeper one; the Scene adds it to `phase.model` each
step, as `_bound_planet_model` does. When the accumulated bound passes the scene's stated tolerance, the readings
flag the older model as "outside its domain" in the Laws table and the Assumptions panel, naming the assumption.

| Older model | Deeper law (tier) | Domain | Proven bound | Where it enters the ranges | The preset where it fails |
|---|---|---|---|---|---|
| The uniform field | Newton's gravitation (5) | h ≪ R | g h²/R; the pull's variation over the visited region | `phase.model`, A5.28 (exists) | FALL_FROM_THE_MOONS_DISTANCE (exists) |
| The small-angle pendulum, T₀ = 2π√(L/g) | the exact period, 4√(L/g) K(k), k = sin(θ₀/2) (8) | θ₀ small | k²/4 ≤ T/T₀ − 1 ≤ k²/(4(1 − k²)), from the series of K with every coefficient c_n² ≤ 1/4 | the small-angle calculator's period widened by the upper bound | PENDULUM_SWINGS_WIDE: at 90° the small-angle period, 2.00502 s, misses the run's 2.36661 s by 18% |
| A rigid joint | a stiff spring (9) | k ≫ m g/ℓ_tolerance | static stretch m g/k; the spring's own period 2π√(m/k) set against the motion's | the joint's length range widened by m g/k | RIGID_ROD_FROM_A_SPRING: a 1 kg bob on a 10⁴ N/m spring stretches 0.98 mm and the joint's pendulum agrees within it; at 100 N/m it does not |
| A point contact (an impulse, 4 and 7) | a stiff spring contact (9) | contact time τ = π√(m*/k) ≪ the times that matter | the motion during contact: |Δx| ≤ |v| τ; the change of velocity by other forces |a| τ | added to A7.10's lag where a scene gives the contact a stiffness | SOFT_FLOOR: a 1 kg ball on a floor of 1000 N/m stays in contact 0.0993 s |
| Hooke's law | any smooth potential (9) | small amplitude | ‖U − ½ U″x²‖ ≤ max‖U‴‖ ‖x‖³/6 over the visited range | the harmonic calculator's place widened | ANHARMONIC_CLOCK |
| The continuum wave speed a√(k/m) | the chain's dispersion ω = 2√(k/m) sin(qa/2) (9) | qa ≪ 1 | the group speed's relative error 1 − cos(qa/2) ≤ (qa)²/8 | the pulse's arrival window | DISPERSION_RACE |
| Newtonian mechanics | special relativity (13b) | β = v/c ≪ 1 | see 7.1 | every body's ranges, each step, by its speed | ELECTRON_THROUGH_A_MEGAVOLT |
| Galilean velocity addition | Lorentz composition (13b) | u v ≪ c² | for collinear u, v ≥ 0: 0 ≤ (u + v) − w ≤ (u + v) u v/c², w = (u + v)/(1 + uv/c²) | `readings.relative` widened | BALL_THROWN_FROM_A_FAST_TRAIN: Galileo 1.0 c, Lorentz 0.8 c |
| Coulomb's and Biot–Savart's instantaneous fields | retarded fields (11c) | r ≪ c T, T the sources' time scale | the source has moved at most v_max r/(c − v_max) since the field now arriving left it; with the radiation term k q a_max/(c² r), a proven, loose bound | the field's and the force's ranges | WIGGLE_AND_WAIT; DIPOLE_ANTENNA's far zone, where the bound exceeds the field |
| The lumped circuit | full fields (11c) | the circuit's size ≪ λ | the delay ℓ/c set against the period | the EMF's range | — (11c's antenna shows it) |
| Ray optics | wave optics (11c, 11d) | Fresnel number a²/(λL) ≫ 1 | the diffraction blur λL/a, estimated (the first dark fringe of the aperture's Fraunhofer pattern); a proven bound is out of reach in general | each ray's lateral range | SLIT_NARROWED: at a slit 3 λ wide the ray model's sharp shadow fails |
| The ideal gas law PA = NkT | the hard-disc gas (12) | dilute: N b/A ≪ 1, b = π σ²/2 | the second virial term, estimated; the series' remainder unproven | the pressure's predicted range | DENSE_GAS |
| Maxwell–Boltzmann | Maxwell–Jüttner (13b) | kT ≪ mc² | the 2D fraction faster than light, e^(−mc²/2kT), as the measure of failure | the distribution's prediction | HOT_ELECTRON_GAS (Tier 12's trigger) |
| Instantaneous signal across a rigid body | an elastic body, sound speed ≤ c (13b) | size/c ≪ dt | the body's size over c | the contact's lag | — (13b refuses) |

### 7.1 Newtonian mechanics as the limit of relativity, with proven bounds

With β = v/c and γ = (1 − β²)^(−1/2) = Σ c_n β^(2n), c_n = binom(2n, n)/4ⁿ, every c_n positive and c_n ≤ c₂ = 3/8 for
n ≥ 2:

- Kinetic energy. (γ − 1) m c² − ½ m v² = m c² Σ_(n≥2) c_n β^(2n), so 0 ≤ (γ − 1) m c² − ½ m v² ≤ (3/8) m v⁴/c²
  / (1 − β²). At 30 km/s (the Earth's orbital speed) the bound is 7.5 × 10⁻⁹ of ½ m v², since its ratio to ½ m v²
  is (3/4) β²/(1 − β²).
- Momentum. 0 ≤ γ m v − m v ≤ ½ m v β²/(1 − β²), since c_n ≤ ½.
- Time. β²/2 ≤ 1 − 1/γ ≤ β²/(2 − β²), since 1 − √(1 − β²) = β²/(1 + √(1 − β²)) and √(1 − β²) ≥ 1 − β².
- Acceleration along the velocity. A force F along v gives dv/dt = F/(γ³ m); Newton's F/m is too large by
  F/m (1 − γ⁻³) ≤ (3/2) β² F/m, since γ⁻³ = (1 − β²)^(3/2) ≥ 1 − (3/2) β² (Bernoulli's inequality, exponent ≥ 1).

In a scene with relativity off, `tier13b_relativity.limits.newtonian_bound(v, a, dt)` returns the step's (dx, dv) from
these, and the Scene adds it to the stretch's model error. An electron accelerated through 1 MV across 1 m (Newton:
1.98 c at the end) is flagged "outside the Newtonian domain" at the step where the bound passes the run's tolerance,
near 0.1 c, long before the Newtonian answer passes c (ELECTRON_THROUGH_A_MEGAVOLT).

## 8. What relativity changes across the codebase

| Part | Now | In a relativistic scene (13b) |
|---|---|---|
| The clock (spec A4; A0.1, A0.22) | one scene clock; a particle keeps none | one coordinate time t per scene, the time of the scene's frame; each body also carries its proper time τ, advanced by ∫ dt/γ: exact under steady motion, with the trapezoid's error bounded by the convexity of 1/γ in v otherwise |
| Stepping | every body steps dt at once | unchanged in the scene's frame: a step is a slice of constant t. A body's τ advances by its own amount. |
| Watches and events (A0.27, A0.28, A0.38) | an event is a moment, its window a stretch of the one clock | an event is a point (t, x) of spacetime, its window proven in the scene's frame as now. The readings give it in any frame by the Lorentz transformation. Two events whose separation is timelike keep their order in every frame; spacelike pairs are flagged "order depends on the frame". New watch: a proper time reached (`watch_proper_time`, the muon's decay). |
| Simultaneity | absolute | `Scene.set_frame(velocity)` draws the scene at one moment of a moving frame: each body at the event on its world line where t′ = γ(t − v·x/c²) is the chosen t′, found by bisection on its recorded trajectory, with the proven bracket that 11c's retarded time uses |
| Velocity addition (A1.13) | Galilean, unlimited | Lorentz composition; Galileo's sum kept as the limit (section 7) |
| Momentum and energy (A3.3, A4.1) | m v; ½ m v² | p = γ m v, E = γ m c²; one 4-momentum (E/c, p); Newton's forms as limits |
| Mass (spec A9; A2.1) | conserved separately | rest mass invariant per body; a composite's rest mass M = √((Σ E)² − (Σ p c)²)/c² includes its internal energy: two bodies that stick weigh more than the sum (A9 relaxed) |
| The second law (A2.3) | F = m a | F = dp/dt; the Boris pusher on u = γ v |
| The vector type (spec A3; A1.3, A1.4) | `Vector` of one dimension; Euclidean metric | a 4-vector is a `Vector` of four axes, all in metres: (ct, x, y, z), one dimension, so A1.4 holds. `MINKOWSKI` joins `metric.py` with signature (−, +, +, +): `interval(a, b)` = −(Δct)² + Δx² + Δy² + Δz², its sign decided on its range (timelike, lightlike, spacelike, or undecided and flagged) |
| The calculator's closed forms | constant acceleration; constant torque | hyperbolic motion under a constant force: x = (c²/a₀)(√(1 + (a₀t/c)²) − 1), v = a₀t/√(1 + (a₀t/c)²), τ = (c/a₀) asinh(a₀t/c); a circle at ω = qB/(γm) in a uniform B; steady motion with τ = t/γ |
| The Laws table | energy, momentum, angular momentum, each alone | the 4-momentum, one law of four components, from spacetime translation; angular momentum and the boost charge (the centre of energy moves steadily), from Lorentz rotations; mass no longer a law of its own |
| Fields (11) | E and B separate | one field F^μν; a boost mixes E and B; the layers show both in the chosen frame, and the invariants E · B and E² − c² B² |
| Gravitation | Newton's, instantaneous (A5.1) | kept with A5.1 and flagged: a scene with relativity on and gravitation on warns that gravitation is out of the relativistic model (general relativity is out of scope) |
| Rigid bodies and contacts | a push crosses a body at once | declared by the body's size over c; refused where the declared lag exceeds the step |

### What stays

the Quantity arithmetic and its proven ranges (A0.5 to A0.12), SI with c exact, the dual-number
calculus, the environment's fields with members and formulations, the calculator idiom and validation by overlapping
ranges, determinism (A8), continuity (A6), the vector space (A1), and conservation laws as consequences of symmetry,
with energy and momentum now one law. Every Newtonian preset stays, validated within its derived domain.

## 9. The laws and symmetries thread

Noether's theorem says each continuous symmetry of the laws gives a conserved quantity. The thread makes that the
spine of every lesson from Tier 2 on, and makes each symmetry a computed fact of the scene.

### The Symmetries table

Beside the Laws table, `readings.symmetries(scene)` lists each symmetry, whether the scene's
laws have it, how the engine checked, and the quantity it keeps:

| Symmetry | Checked by | Keeps | Broken in a preset by |
|---|---|---|---|
| Time translation | no scheduled change and no force depending on t | energy | a field switched on at 2 s (FIELD_TURNED_OFF, exists); a driving force (9); a swing pumped by changing its length (10) |
| Translation along each axis | every force computed at x and at x + a (a = 1 m on each axis) agrees within its range | momentum along that axis | a planet's pull; a one-sided force; a spring tied to a fixed point (9) |
| Rotation | every force computed after turning every place by 0.3 rad agrees with the force turned | angular momentum | taxicab space (TAXICAB_ORBIT_BY_POTENTIAL, exists); a spring stiffer along x than y (ANISOTROPIC_SPRING, 9) |
| Galilean boost | every force computed with every velocity changed by 1 m/s agrees | the centre of mass moves steadily | drag (9); the Lorentz force (11a), which needs E to change with the frame: 13b's question |
| Phase-space volume (Hamiltonian structure) | the step's Jacobian, by duals, has determinant 1 within its range | Liouville's area | forward Euler (det = 1 + ω² dt²); damping (10) |
| Gauge | the potentials changed by a gradient give the same E and B | charge | a current deposition that does not conserve charge (11c): the Gauss residual grows |
| Time reversal | velocities reversed and run, against the run backward | — (the arrow is in the starting state) | friction (8); the gas's reversal failing by rounding (12) |
| Lorentz boost (13b) | forces and fields transformed by Λ | the 4-momentum and the boost charge | Newtonian gravitation in a relativistic scene |

The quantity kept when a translation symmetry holds only up to a constant is shown too: in a uniform field g the
Lagrangian changes by m g · a under a translation by a, a total time derivative, so P − M g t is kept
(UNIFORM_FIELD_KEEPS_P_MINUS_MGT, a retrofit to Tier 5).

Retrofits to closed tiers (each a logged re-opening, its own commit, a preset with an explainer and a "Why it
must be so" section added to that tier's notes):

| Tier | Preset | What it shows |
|---|---|---|
| 2 | GALILEOS_SHIP | the same throw on a ship moving at 5 m/s and on the shore: identical relative to each; the first law as the statement that such frames exist |
| 2 | THIRD_LAW_BROKEN | a "what if": a force on A from B with none on B from A. The pair accelerates itself with no outside force, its centre of mass leaving at a steady acceleration: a reactionless drive. Momentum's row reads BROKEN, and the lesson shows the third law is momentum conservation is translation symmetry |
| 2 | HEAVY_FALLS_FASTER | a "what if": a body whose gravitational mass is twice its inertial mass falls at 2 g. `Scene.set_gravitational_mass(id, m)`, flagged by A2.7. Galileo's result as the equivalence principle |
| 3 | WHIRLPOOL_FIELD | a force F = k ẑ × r with curl 2k: a puck carried round a loop gains the same work every turn, a perpetual-motion machine; the curl decides (A5.19) |
| 4 | MOMENTUM_IN_TWO_FRAMES | one collision seen from the ground and from a moving frame: momentum kept in both, kinetic energy different, its loss the same |
| 5 | INVERSE_CUBE_UNIVERSE (with Tier 10) | `Scene.set_gravitation_exponent(n)`: n = 2 closes, n = 2.1 precesses, n = 3 spirals (Cotes's spiral); Bertrand's theorem at Tier 10 |
| 5 | UNIFORM_FIELD_KEEPS_P_MINUS_MGT | above |

## 10. What the earlier tiers' simulation needs before these tiers

| Id | Need | Why | Who, when |
|---|---|---|---|
| P1 | Finish Tier 7 (HANDOVER, item 1): the Scene's contacts, restitution and static bodies; readings of contacts; the overlay; presets; the three-box stack and the incline as strict xfails | Tier 8's trigger is Tier 7's stack, measured | two agents, after P5 |
| P2 | Finish `wip/world-error-model` (HANDOVER, item 2) | the World's ranges carry G's and the masses' ranges; every later tier quotes World ranges | one agent, now |
| P3 | Finish `wip/earth-presets` (item 3) | every preset in the Earth's real pull | the same agent, after P2 |
| P4 | Each environmental property in a panel of its own (item 5) | Tier 8 adds Surfaces, Joints and Solver panels; Tier 9 Springs; Tier 11 Charges and currents, Electromagnetic field | one agent, now |
| P5 | Split `simulation/scene.py` (2264 lines), `viz/app.py` (1896), `viz/panels.py` (1453) and `simulation/readings.py` (1124) by what their parts do (STYLE.md, *Code*: about 600 lines a module) | each tier from 8 on adds a stage to `Scene.step` (contacts, joints, springs, grids, charges); a 2264-line module takes them badly | one agent, first, as a logged re-opening of the simulation layer, tests unchanged |
| P6 | The laws as a registry; the Symmetries table | Tiers 8 to 13b add laws (heat, phase-space area, charge, field energy, the 4-momentum) | one agent, now |
| P7 | Units shown by name in the sandbox (N, J, W, C, V, T, Ω, H, F, Wb, K) | the readings print "kg m^2/(s^3 A)" for a volt otherwise | a formatting table in `viz/formatting.py`, with 11a |
| P8 | A field that is its own state, stepped on the scene's clock | Tier 9's string; 11c's grid | built at Tier 9 and 11c, each forced; P5 leaves a place for it in the step |
| P9 | Constraint forces in the readings: normal, friction, tension, each an arrow and an Inspector row, and its work | Tier 8 | Tier 8's S role |
| P10 | Speed: Quantity addition costs 1.13 µs and multiplication 2.03 µs on this machine; a 200 × 200 Yee grid step in plain floats 22.8 ms; in Quantities about 1 s | 11c and Tier 12 | 11c's grid in floats with a proven global rounding bound (`archive/tier11.md`, decision D11); Tier 12's gas event by event |
| P11 | The engine imports `math` alone (`tests/test_architecture.py`): no `array`, `heapq` or `random` in `engine/` | the grid is a list of lists of floats; the gas's event queue a binary heap written in the engine; random starting states drawn in `simulation/` | each tier's E role |

## 11. Where each tier's error is proven, and where it is estimated

| Tier | Proven | Estimated, and how it is said |
|---|---|---|
| 8 | a single fresh contact (Tier 7's proof); stick or slip decided on ranges; a joint's violation measured; the pendulum's period by the AGM's bracket | a stack's solve: each point's residual after the passes, declared in the velocities (A7.9 carried); the half-step shadow where no contact changes |
| 9 | every linear system: the exact flow keeps the energy norm, so the global error is at most the sum of the local bounds; the string at Courant number 1, exactly; the dispersion relation per Fourier mode | nonlinear springs by Richardson (A5.6); the string below Courant 1 by a half-step, half-cell run |
| 10 | the Euler–Lagrange accelerations (nested duals); each step symplectic (its Jacobian checked); the implicit step's solution existing and unique (Krawczyk) | the truncation by Richardson; H's drift bounded only by backward error analysis, whose constants are not computed |
| 11a | the Boris pusher in a uniform B: the gyrophase error per step 2 atan(θ/2) − θ, −8.32 × 10⁻⁵ rad at θ = 0.1; energy kept by rotation; fields of wires and loops (elliptic integrals by the AGM) | nonuniform fields (the bottle) by Richardson; the adiabatic invariant read |
| 11b | the coaxial flux of a dipole through a ring, closed form | the coupled magnet and ring by Richardson |
| 11c | the 1D grid at Courant 1; Gauss's law kept by the Yee scheme's identity div curl = 0 with charge-conserving deposition; the grid's accumulated rounding by its discrete energy; retarded fields of the simulated trajectory | the grid's truncation (dispersion) by a run at half the cell and half the step, beside the dispersion relation's exact phase error per mode; the absorbing boundary's reflection measured |
| 11d | Fresnel's coefficients and Snell's law in closed form; rays through uniform regions | staircased interfaces; the grid against Fresnel, measured |
| 12 | each collision's time, the root of a quadratic; energy and momentum kept at each collision | the statistics: chi-squared against Maxwell–Boltzmann, a stated tolerance band |
| 13b | γ, the Lorentz transformation, hyperbolic motion, proper time under steady motion, the Newtonian bounds of 7.1 | proper time under changing speed by the trapezoid within a convexity bound; forces depending on position by Richardson |

## 12. Decisions for the owner

Each with the plan's recommendation. The tier files carry more detailed questions.

| Id | Decision | Recommendation |
|---|---|---|
| D1 | Accept the split of Tier 11 into 11a to 11d, A5 relaxed for electromagnetism at 11c, and the spec's text amended as in section 4 | Accept |
| D2 | Allow two tracks after 11a: 11b to 11d beside Tier 12 | Accept; the spec's trigger to Tier 12 is written in 11a's vocabulary |
| D3 | Tier 8's trigger to leave: the spec points both Tier 8 and Tier 9 at Tier 10. Replace Tier 8's with "a joint cannot bounce" (a spring), and fold the spec's pendulum question into Tier 10's motivation | Accept: it gives Tier 9 a failing test of its own |
| D4 | Tier 10: equations of motion by nested dual numbers (exact within ranges, already in Tier 5) where the spec says finite differences | Duals; show finite differences in the guide page as a "what if" with their truncation and cancellation error |
| D5 | Keep Tier 7's solver as a selectable memoryless baseline, or retire it | Keep, proven equal to Tier 8's with memory off and no friction |
| D6 | Position correction: split impulses (velocities untouched, distance moved declared) or Baumgarte's bias (box2d-lite; adds kinetic energy) | Split impulses; Baumgarte available as a "what if" whose energy gain is measured |
| D7 | Retrofits to closed Tiers 2 to 5 for the thread (section 9) | Accept, one re-opening commit each |
| D8 | Proven bounds for nonlinear motion by a validated (Taylor-model) integrator | Not now; estimates by Richardson as at Tier 5, with the closed forms as checks |
| D9 | A `Ring` shape for the hoop in the rolling race (re-opening Tier 6) | Accept: the race needs a hoop, I = m r² |
| D10 | Package names `tier11a_charge` … `tier13b_relativity` and the architecture test's sub-tier order | Accept |
| D11 | 11c's grid stores plain floats in lists, with one proven rounding bound for the whole grid from its discrete energy, and Quantities at every read | Accept: about 40 times faster than a Quantity per cell, and the bound is proven |
| D12 | Field drawings: a coarse grid with ranges, a fine grid nominal and labelled so | Accept |
| D13 | Radiation reaction left out, its size bounded and shown in the ledger | Accept |
| D14 | Temperature in kelvins, a fifth base dimension with k_B exact (SI, A0.6), or in joules as kT | Kelvins |
| D15 | Tier 12's gas stepped event by event (exact collision times, Tier 4's elastic formula at each), beside a proof that one collision equals Tier 7's at e = 1 | Accept: Tier 7's stepped contacts try 79 800 pairs a step at 400 discs, each with its declared ranges, and a disc that moves farther than its diameter in a step passes through another |
| D16 | A free-form Lagrangian editor in the sandbox (needs a small safe expression parser, no `eval`) | A catalogue of systems first; the editor as Tier 10's last commit |
| D17 | Tier 13a (fluids) | Not planned here; the owner asked up to relativity |
| D18 | A run-time budget per preset (a 10-box pyramid with ranges at dt = 1 ms is estimated at minutes for 5 s) | Ask: the plan assumes under 2 minutes per preset run by `tools/run_preset.py` |

## 13. Literature to add to the spec's Literature Map

Lecture numbers marked † were confirmed against the course listings while this plan was written; the others are to
be confirmed by the agent writing the notes.

| Resource | Covers | Tiers |
|---|---|---|
| MIT 8.01 Fall 1999 (Lewin): Lec. 8† friction; Lec. 10† Hooke's law, springs, pendulums, simple harmonic motion; Lec. 24† rolling motion, gyroscopes; Lec. 25† static equilibrium, stability; Lec. 33† kinetic gas theory, ideal gas law | 8, 9, 12 |
| MIT 8.02 Spring 2002 (Lewin): Lec. 1 Coulomb's law; Lec. 2† field lines, superposition, induced dipoles; Lec. 11† magnetic field, Lorentz force; Lec. 13† moving charges in B fields, cyclotron, mass spectrometer; Lec. 14† Biot–Savart, Gauss's law for magnetism; Lec. 15† Ampère's law; Lec. 16† induction, Faraday's law, Lenz's law; Lec. 17† motional EMF, eddy currents, magnetic braking; Lec. 18† displacement current; Lec. 20† inductance, RL circuits, field energy; Lec. 22† Maxwell's equations; Lec. 25† driven LRC circuits; Lec. 27† electromagnetic waves, speed of light; Lec. 28† index of refraction, Poynting vector, radiation; Lec. 29† Snell's law, total reflection, dispersion, Huygens; Lec. 30† polarizers, Malus, Brewster; Lec. 31† rainbows; Lec. 33† double-slit interference; Lec. 34† gratings, single-slit diffraction, angular resolution | 11a–11d |
| MIT 8.03 Fall 2004 (Lewin), full video: Lec. 1† periodic oscillations, physical pendulum; 2† beats, damping, Q; 3† and 4† driven oscillations, resonance; 5† to 7† coupled oscillators, the wave equation; 11† Fourier analysis; 12† dispersion; 13† electromagnetic waves, Maxwell's equations; 14† accelerated charges, Poynting vector, Rayleigh scattering; 16† standing EM waves, radiation pressure; 17† wave guides; 18† Snell, Fresnel, Brewster; 20† Huygens, interference, thin films; 21† diffraction; 22† rainbows | 9, 11c, 11d |
| MIT 18.03 Spring 2010 (Mattuck): Lec. 9† second-order linear ODEs, the three cases; Lec. 14† resonance | 9 |
| MIT 18.085 Fall 2008 (Strang): Lec. 8† springs and masses; Lec. 9† oscillation | 9 |
| Susskind, Classical Mechanics (2011): Lec. 3 least action; 4 symmetry and conservation; 5, 6 Hamiltonian; 7 Liouville; 8 Poisson brackets | 10 |
| Susskind, Special Relativity and Classical Field Theory (2012): Lec. 1† the Lorentz transformation; 2† adding velocities; 3† relativistic laws of motion, E = mc²; 6† the Lorentz force law; 7† the fundamental principles (gauge invariance); 8† Maxwell's equations; 9† the Lagrangian for Maxwell's equations; 10† mechanical, canonical and Noether momentum | 11c, 13b |
| Susskind, Statistical Mechanics (2013): Lec. 1† entropy and conservation of information; 2† temperature; 3† maximizing entropy; 4† the Boltzmann distribution; 5† pressure of an ideal gas; 7† entropy vs. reversibility; 8† entropy, reversibility and magnetism | 12 |
| Feynman, Leighton and Sands, *The Feynman Lectures on Physics*: Vol. I ch. 26 (Fermat), 28 to 30 (radiation, interference, diffraction), 15 and 16 (relativity), 39 to 46 (kinetic theory to the ratchet); Vol. II ch. 13-6 (the relativity of E and B), 18 (Maxwell's equations; §18-4 a travelling field), 19 (least action), 26-2 (the third law and moving charges), 27 (field energy and momentum) | 10, 11, 12, 13b |
| E. M. Purcell and D. J. Morin, *Electricity and Magnetism*, 3rd ed. (2013), ch. 5 (fields of moving charges; magnetism from relativity) | 11a, 13b |
| D. J. Griffiths, *Introduction to Electrodynamics*, 4th ed. (2017), ch. 7 (Faraday), 9 (waves; Fresnel), 10 (retarded potentials, Liénard–Wiechert), 11 (radiation, Larmor), 12 (relativity) | 11, 13b |
| A. Taflove and S. C. Hagness, *Computational Electrodynamics: The Finite-Difference Time-Domain Method*, 3rd ed. (2005), ch. 3 (the Yee algorithm), 4 (numerical dispersion and stability), 7 (perfectly matched layers); K. S. Yee, IEEE Trans. Antennas Propag. 14, 302 (1966) | 11c, 11d |
| E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed. (2006), ch. VI (symplectic integration), VII (constrained systems, RATTLE), IX (backward error analysis) | 8, 10 |
| L. D. Landau and E. M. Lifshitz, *Mechanics*, 3rd ed.: §2 (least action), §§6 to 9 (conservation laws), §15 (Kepler), §30 (a rapidly oscillating field: Kapitza) | 10 |
| E. Catto, "Understanding Constraints" (GDC 2014); "Iterative Dynamics with Temporal Coherence" (2005); box2d-lite `Arbiter.cpp`, `Joint.cpp` | 8 |
| B. J. Alder and T. E. Wainwright, J. Chem. Phys. 31, 459 (1959): event-driven molecular dynamics | 12 |
