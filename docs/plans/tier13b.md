# Plan: Tier 13b, special relativity

Part of `docs/plans/tiers_8_to_13.md`, whose section 8 lists what relativity changes across the codebase and section
7.1 the bounds that keep Newtonian mechanics as its limit. Package `engine/tier13b_relativity/`.

## In one paragraph

Two failures force it. A gas at 10⁹ K has 5.16% of its electrons faster than light under Maxwell–Boltzmann; and
Maxwell's equations, carried to a moving frame by Galileo's rules, fail there. Tier 13b keeps the principle of
relativity and the speed of light as a law, and changes what follows: the Lorentz transformation; a 4-vector for
every event and every momentum, built on Tier 1's `Vector` with the Minkowski metric; a proper time for every body;
energy and momentum as one 4-vector, mass and energy as one quantity; electric and magnetic fields as one field seen
differently from different frames. Every Newtonian preset stays, validated within the domain its bound allows.

## The trigger

- `tests/test_tier12_hot_electron_gas.py::test_no_electron_in_a_hot_gas_moves_faster_than_light` (Tier 12's last
  commit, the spec's trigger): 5.16% of the electrons faster than light.
- `tests/test_tier11c_maxwell_under_galileo.py::test_maxwells_equations_hold_in_a_frame_moving_at_half_the_speed_of_light`
  (11c's, the amendment's): the Ampère–Maxwell residual 0.75 c² ∂B′/∂x′.

## The physics, and why each law must be so

- **Two principles.** Galileo's ship: the laws are the same in every frame moving steadily. Maxwell: light travels at
  c = 1/√(μ₀ ε₀), a law. Together: c is the same in every such frame. Galileo's transformation cannot keep that (the
  trigger), so the transformation changes (Einstein, 1905).
- **The light clock.** Light bouncing between two mirrors 1 m apart ticks every 2 m/c. Moving at v across its length,
  the light runs a diagonal; c the same, the tick takes longer: (c t/2)² = (1 m)² + (v t/2)² gives t = γ (2 m/c),
  γ = 1/√(1 − v²/c²). Time dilation from Pythagoras.
- **Simultaneity.** A flash at the middle of a moving train reaches its two ends together in the train's frame and at
  different moments in the ground's: "at the same time" depends on the frame (spec A4 relaxed).
- **The Lorentz transformation** from linearity (a steady motion stays steady), the principle and the invariance of c;
  it keeps the interval −(c Δt)² + |Δx|², as a rotation keeps a length.
- **Velocities compose by rapidities.** tanh φ = v/c, and rapidities add: 0.5 c and 0.5 c compose to 0.8 c.
- **Why p = γ m v (Lewis and Tolman).** In a glancing collision seen from two frames, m v is kept in one and lost in the
  other, because their clocks disagree on the transverse velocities. γ m v is kept in every frame.
- **Why E = γ m c².** The time component of the 4-momentum. At rest, m c²; its excess, (γ − 1) m c², is the kinetic
  energy, ½ m v² for small v (section 7.1's bound).
- **Mass and energy are one.** Two 1 kg balls at 0.6 c meet head-on and stick: the composite rests with mass 2.5 kg;
  the kinetic energy became rest mass (spec A9 relaxed).
- **Magnetism is electricity seen from a moving frame (Purcell).** A charge moving beside a neutral wire carrying a
  current feels q v × B in the lab. In its own frame it is at rest, so it feels no magnetic force; the wire's moving
  charges are length-contracted differently from its resting ones, the wire is charged, and the force is electric. The
  two agree after the transformation of force.
- **Nothing reaches c.** A constant force gives hyperbolic motion: v = a₀ t/√(1 + (a₀ t/c)²) approaches c, and the
  energy grows without bound.
- **The twins.** The proper time along a world line, ∫ √(1 − v²/c²) dt, is longest along the unaccelerated one: the
  interval's triangle inequality runs backwards.

## The mathematics

- **4-vectors on Tier 1's `Vector`.** An event is (ct, x, y, z), every component in metres, so A1.4 holds; a
  4-momentum is (E/c, p), every component in kg m/s. `MINKOWSKI` joins `metric.py` (a logged re-opening), signature
  (−, +, +, +): `interval(a, b)`; a separation's kind (timelike, lightlike, spacelike) decided on its range, undecided
  flagged.
- **Functions with proven ranges.** tanh, atanh, sinh, cosh, asinh from Tier 9's exp and log.
- **The Lorentz boost** along a unit n̂ at speed v: ct′ = γ(ct − β n̂ · x), x′ = x + (γ − 1)(n̂ · x) n̂ − γ β ct n̂,
  written as vector operations; composition by rapidities along a line, by the boost composition formula otherwise.
- **Dynamics.** dp/dt = q(E + v × B) with p = γ m v; the relativistic Boris pusher on u = γ v; proper time τ advanced
  by dt/γ.
- **Closed forms.** Hyperbolic motion: x = (c²/a₀)(√(1 + (a₀ t/c)²) − 1), τ = (c/a₀) asinh(a₀ t/c); a circle at
  ω = qB/(γ m) in a uniform B; steady motion with τ = t/γ.
- **Collisions.** 4-momentum kept; the elastic case solved in the centre-of-momentum frame and boosted back; the
  sticking case's rest mass M = √((Σ E)² − (Σ p c)²)/c².
- **Fields.** E′_∥ = E_∥, B′_∥ = B_∥, E′_⊥ = γ(E + v × B)_⊥, B′_⊥ = γ(B − v × E/c²)_⊥; the invariants E · B and E² − c² B².
- **Maxwell–Jüttner** in two dimensions: f ∝ e^(−γ m c²/kT) over momentum space, no speed above c.
- **The Newtonian bounds** of the main file's section 7.1, in `limits.py`.

## Numerical methods and their declared error

| What | Method | Error declared |
|---|---|---|
| γ, boosts, intervals | closed forms | proven; γ refused where β's range reaches 1 (A0.11): no frame moves at c |
| Constant force | hyperbolic motion | proven |
| A uniform B | relativistic Boris | proven rotation and phase error, as 11a |
| Other forces | relativistic Boris or Verlet on (x, p) (H = √(p²c² + m²c⁴) + U is separable) | estimated by the half-step shadow |
| Proper time | exact for steady motion and constant force; the trapezoid otherwise | proven by the trapezoid's remainder with the step's bounds on acceleration and its rate, or estimated where no bound is given |
| A scene seen from a moving frame | each body's event at the chosen t′, by bisection on its recorded world line | proven bracket, as 11c's retarded time |
| Newtonian scenes | section 7.1's bounds | proven, accumulated per step in each stretch's model error |

## Engine additions

`engine/tier13b_relativity/`: `functions.py` (`tanh`, `atanh`, `sinh`, `cosh`, `asinh`); `spacetime.py` (`event`,
`interval`, `separation_kind`); `lorentz.py` (`gamma`, `Boost`, `rapidity`, `compose`); `dynamics.py`
(`RelativisticParticle(x, u, rest_mass)` with `proper_time`, `four_momentum`, `energy`, `relativistic_boris`);
`closed_form.py` (`hyperbolic_motion`, `proper_time_under_constant_force`, `circle_in_magnetic_field`);
`collisions.py` (`elastic`, `sticking`); `fields.py` (`transform_fields`, `field_invariants`); `limits.py`
(`newtonian_bound`, `galilean_addition_bound`, `kinetic_energy_bound`); `juttner.py`; `assumptions.py`.

**Excluded:** general relativity (the spec); gravitation in a relativistic scene beyond Newton's, flagged; rigid bodies
moving so fast that their size over c exceeds the step (refused); spin and Thomas precession; accelerated frames as
the scene's own frame; the transformation of temperature; quantum mechanics.

## Re-openings this tier forces

| Earlier tier | What | Commit |
|---|---|---|
| 0 | A0.1, A0.22, A0.38: one coordinate time per frame; a proper time per body; events ordered within a frame, timelike pairs in every frame (spec A4) | `tier0: one clock per frame, and a proper time for each body` |
| 1 | `metric.py` gains `MINKOWSKI` and `interval`; A1.3 (spec A3) and A1.13 reworded, Galilean addition kept as a limit | `tier1: the Minkowski interval of spacetime` |
| 2 | A2.1 (spec A9) holds in Newtonian scenes; A2.3 becomes F = dp/dt in relativistic ones | `tier2: mass is kept in Newtonian scenes` |
| 3 | A3.3: ½ m v · v as the limit of (γ − 1) m c², with its bound | `tier3: kinetic energy as the limit of (γ − 1) m c²` |
| 4 | A4.1, A4.6, A4.7: m v as the limit of γ m v; collisions keep the 4-momentum | `tier4: momentum as the limit of γ m v` |
| 7 | rigid bodies and contacts declare their size over c | `tier7: a rigid body in a relativistic scene declares its size over c` |
| 5 | gravitation flagged in a relativistic scene | `tier5: gravitation stays Newton's, flagged in a relativistic scene` |

## Older models kept as limits

Every Newtonian quantity, with the bounds of the main file's section 7.1: kinetic energy, momentum, time, the
acceleration along the velocity, Galileo's velocity addition. ELECTRON_THROUGH_A_MEGAVOLT shows the Newtonian run's
model error crossing the run's tolerance near 0.1 c, flagged before Newton's answer passes c. Maxwell–Boltzmann as the
low-temperature limit of Maxwell–Jüttner: at 10⁹ K the two differ in the tail by the 5.16% Tier 12 found. 11a's
instantaneous Coulomb field as the limit of the boosted field of a steady charge (Heaviside's squashed field), its
error of order β².

## Assumptions to register

- **A13.1** Light's speed is c in every inertial frame.
- **A13.2** Events are points (ct, x, y, z) in metres; the interval −(c Δt)² + |Δx|² is the same in every inertial
  frame (spec A3 relaxed).
- **A13.3** Each body carries a proper time advanced by dt/γ; the scene's clock is the coordinate time of its frame
  (spec A4 relaxed).
- **A13.4** Frames are related by Lorentz boosts; γ is refused where β's range reaches 1.
- **A13.5** p = γ m v and E = γ m c²; an isolated system's 4-momentum is kept.
- **A13.6** Rest mass is invariant; a composite's rest mass includes its internal energy (spec A9 relaxed).
- **A13.7** F = dp/dt; the Lorentz force in this form holds at every speed.
- **A13.8** E and B transform into each other under a boost.
- **A13.9** Velocities compose by Lorentz; Galileo's sum is the limit, its bound declared.
- **A13.10** A Newtonian scene declares the Newtonian bound each step and flags a body past its tolerance.
- **A13.11** A rigid body declares its size over c; a contact whose lag would exceed the step is refused.
- **A13.12** Gravitation in a relativistic scene is Newton's and is flagged.
- **A13.13** (simulation) A scene can be read from any inertial frame; its events are transformed.
- **A13.14** (simulation) Two events keep their order in every frame when their separation is timelike; spacelike
  pairs are flagged.
- **A13.15** (simulation) A "what if" speed of light, as 11c's, flagged.

## The Scene, the sandbox's controls and views

| Scene call | Sandbox control |
|---|---|
| `set_relativity(on)` | Environment: Mechanics, Newton's or Einstein's |
| `set_frame(velocity)` | View: "Seen from a frame moving at", a slider in units of c |
| `watch_proper_time(object_id, tau)`, `set_lifetime(object_id, tau)` | Inspector: the body's clock, its lifetime |
| `add_light_clock(name, at, length)` | Objects panel |
| `set_speed_of_light(c)` | What if group |

Readings: each body's γ, proper time, 4-momentum, rest mass; the system's 4-momentum and rest mass; events in any frame
and their order; the field invariants. Views: the spacetime diagram (ct up, x along) with world lines, light cones at
events, the lab's axes and a moving frame's tilted axes, lines of simultaneity in each, proper-time ticks along each
world line; the plane view in any frame; a light clock animated beside a moving one; the field layers in the chosen
frame.

## Presets

### The spec's acceptance scenarios

| Key | What it shows |
|---|---|
| MUON_RACE | a muon made 15 km up at 0.9994 c: γ = 28.87; it takes 50.06 μs of the ground's time and 1.734 μs of its own, and survives with probability 45.4%; without time dilation it would cover 658 m in its lifetime and survive with probability 1.3 × 10⁻¹⁰. In its own frame the atmosphere is 520 m thick |
| HOT_ELECTRON_GAS | the trigger made to pass: Maxwell–Jüttner at 10⁹ K, no electron above c |
| MAXWELL_UNDER_LORENTZ | 11c's trigger made to pass: the transformed wave satisfies both laws, its residual agreeing with zero |

### Wacky scenarios

| Key | What it shows, and why it is vivid |
|---|---|
| TWIN_PARADOX | a twin flies to a star 4 light-years away at 0.8 c and back: 10 years pass at home, 6 on board; the spacetime diagram shows the turn |
| LIGHT_CLOCK | two light clocks, one at rest and one at 0.6 c: the moving one ticks 1.25 times slower, its light running a diagonal |
| BARN_AND_POLE | a 20 m pole at 0.866 c (γ = 2) and a 10 m barn: in the barn's frame both doors close with the pole inside; in the pole's the barn is 5 m long and the doors close at different moments |
| BALL_THROWN_FROM_A_FAST_TRAIN | a ball thrown forward at 0.5 c from a train at 0.5 c moves at 0.8 c; Galileo's 1.0 c beside it, flagged outside its domain |
| ELECTRON_THROUGH_A_MEGAVOLT | Newton's run reaches 1.98 c; Einstein's 0.941 c; the Newtonian bound flags the first run near 0.1 c |
| CYCLOTRON_FALLS_OUT_OF_STEP | 11a's cyclotron driven at the Newtonian frequency: by 20 MeV the proton turns 2.1% slower (γ = 1.0213), falls out of step with the voltage and stops gaining energy; why the synchrocyclotron changes its frequency |
| MAGNETISM_FROM_A_MOVING_FRAME | Purcell's wire, in the lab (a magnetic force) and in the charge's frame (an electric one), the two forces agreeing after the transformation |
| MR_TOMPKINS_TOWN | a "what if": c = 10 m/s. Cyclists contract, runners' clocks lag, at walking speeds (Gamow, 1940) |
| HEAVIER_WHEN_STUCK | two 1 kg balls meet at 0.6 c each and stick: a 2.5 kg ball at rest |
| BELLS_SPACESHIPS | two rockets with the same acceleration in the ground's frame, joined by a thread: in their own frame they drift apart and the thread breaks (Bell, 1976) |
| ONE_G_FOR_A_YEAR | a rocket at a steady 9.82 m/s² in its own frame for a year of the ground's time: Newton says 1.034 c; Einstein 0.719 c, 0.424 light-years covered, 0.875 years on board |
| HEAVISIDES_SQUASHED_FIELD | the field of a charge passing at 0.9 c, from 11c's retarded field, flattened into a disc across its motion, and equal within ranges to the boosted Coulomb field |

## The lesson

- **The story.** A gas with electrons faster than light, and Maxwell's equations that hold in one frame alone.
- **Why.** The two principles; the light clock; the train's flash; the interval; rapidities; the glancing collision;
  E = γ m c²; Purcell's wire; the twins.
- **What if.** Galileo's transformation kept (the trigger); light at 10 m/s.
- **The numbers.** 28.87 and 45.4%; 10 and 6 years; 0.8 c; 2.5 kg; 0.719 c.
- **Guide page.** `docs/guide/pages/tier13b_spacetime.html`, "The interval every frame agrees on": the light clock
  worked; a spacetime diagram with two frames' axes; the boost as a hyperbolic rotation; the bounds of section 7.1.
- **Literature.** L. Susskind, *Special Relativity and Classical Field Theory: The Theoretical Minimum*, Stanford 2012:
  Lecture 1 (the Lorentz transformation), 2 (adding velocities, proper time), 3 (relativistic laws of motion,
  E = mc²), 6 (the Lorentz force law), 8 (Maxwell's equations). MIT 8.033 notes. Feynman, *Lectures*, Vol. I, ch. 15
  to 17; Vol. II, ch. 13-6 (the relativity of magnetic and electric fields), 25 and 26. Purcell and Morin, ch. 5.
  Griffiths, ch. 12. A. Einstein, "Zur Elektrodynamik bewegter Körper", Ann. Phys. 17, 891 (1905); "Ist die Trägheit
  eines Körpers von seinem Energieinhalt abhängig?", Ann. Phys. 18, 639 (1905). G. N. Lewis and R. C. Tolman, Phil.
  Mag. 18, 510 (1909). J. S. Bell, "How to teach special relativity", Prog. Sci. Culture 1 (1976). G. Gamow, *Mr
  Tompkins in Wonderland* (1940). B. Rossi and D. B. Hall, Phys. Rev. 59, 223 (1941): the muons. F. Jüttner, Ann.
  Phys. 339, 856 (1911). J.-L. Vay, Phys. Plasmas 15, 056701 (2008): the relativistic pusher.

## Commits, in order

1. `tier1: the Minkowski interval of spacetime` (re-opening).
2. `tier13b: tanh, atanh, sinh, cosh and asinh with proven ranges`.
3. `tier13b: events, the interval and the Lorentz boost` — the Galilean test of 11c passes under Lorentz.
4. `tier13b: momentum and energy as one 4-vector; the relativistic Boris pusher` — the hot gas's trigger passes
   (Maxwell–Jüttner).
5. `tier0: one clock per frame, and a proper time for each body` (re-opening), then the engine's proper time.
6. `tier13b: hyperbolic motion and other closed forms`.
7. `tier13b: collisions that keep the 4-momentum`; `tier2: …`, `tier3: …`, `tier4: …` (re-openings).
8. `tier13b: the fields seen from a moving frame`.
9. `tier13b: the Newtonian bounds, declared in every Newtonian scene`; `tier7: …`, `tier5: …` (re-openings).
10. The engine's assumptions; Scene (frames, proper-time watches); sandbox (the spacetime view); presets; notes,
    walkthrough, guide page.

## Risks, and questions for the owner

- **The Newtonian bound in every scene.** Declaring it each step in every older preset changes their ranges (by 10⁻¹⁷ at
  everyday speeds) and needs every Newtonian explainer re-read. Question 1: declare it in every scene (rigour), or only
  in scenes past a speed (the plan's choice: past 10⁻⁴ c, with the bound below the ranges' resolution otherwise, stated)?
- **Frames in the sandbox.** Drawing a scene at one moment of a moving frame needs each body's recorded world line.
  Question 2: limit frame views to scenes whose history is recorded (the default)?
- **Rigid bodies.** Refusing contacts whose lag exceeds the step may surprise; question 3: refuse, or flag and allow?

## The trigger to leave

None planned. The spec leaves Tier 13 open: general relativity, quantum mechanics and fluids each wait for a scenario
that forces them. The flag on gravitation in a relativistic scene (A13.12) is where the next one is written down.
