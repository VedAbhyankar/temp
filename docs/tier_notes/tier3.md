# Tier 3: work, energy and power

Tier 3 measures what Tier 2's forces do: the work a force does over a displacement, the kinetic energy a body carries, the potential energy a uniform field gives it, and the rate at which a force does work. The tier has three cornerstones: the mathematics, the physics and the simulation.

The mathematics is the dot product, joules and watts, each formula with a proven *range*. A range is the interval value ± radius that holds every value a number's inputs allow, rounding included (`engine/tier1_vectors/vector.py`'s `dot`, `engine/tier3_energy/units.py`). The physics is the work–energy theorem and the conservation of mechanical energy in a uniform field (`engine/tier3_energy/energy.py`). It applies to a *body with a mass*, Tier 2's body, whose acceleration is the net force over its mass; a *body without a mass*, whose acceleration is given directly, has no energy.

The simulation is a scene advanced step by step, a *step* being one advance of the clock, of length dt, and each body is checked against the *calculator*, the closed-form answer worked out from the formulas x = x₀ + v₀t + ½at² and their kin. The simulation reads energy, work and power from the scene's own run, after its steps, and shows them in the sandbox. A *preset* is a ready-made scene, and its *explainer* is the page that explains it (`simulation/readings.py`, `viz/energy_panel.py`, `viz/energy_view.py`). Energy is a diagnostic throughout: nothing uses it to move or stop anything.

## Scope

**In.** Work as force dot displacement, W = F · d. Kinetic energy, ½ m v · v. The potential energy of a uniform field, −m g · (x − x_ref), m g h for a height h above the reference. The work–energy theorem. Conservation of mechanical energy, as a diagnostic computed after a step. Power, F · v. Joules and watts.

**Forbidden at this tier** (spec, Tier 3). Energy used to solve for a motion (Tier 10). Momentum (Tier 4). Any potential not known in closed form yet: springs (Tier 9), gravitation between bodies (Tier 5).

**Trigger to leave.** Forward Euler does not keep a falling ball's energy: the spec's own trigger, measured, and recorded as `tests/test_tier3_energy_drift.py` (see *The trigger to leave*).

## The mathematics

### The dot product

Work needs a force dotted with a displacement, and Tier 1 closed with no product of two vectors (A1.6). The dot product therefore entered Tier 1's vectors as a logged re-opening (`tier1.md`, *Re-openings*, item 1): `Vector.dot` sums the products of the components, Σ aᵢbᵢ, each product's and each sum's rounding counted (A0.8), and multiplies the dimensions: newtons dotted with metres give kg m²/s² (**A3.1**). A test of three hundred random pairs holds the exact answer, in fractions, in every range.

### Joules and watts

A joule is a newton metre, kg m²/s², and a watt a joule per second, kg m²/s³ (A3.7). The units algebra prints them as they are, `kg m^2/s^2` and `kg m^2/s^3`; the sandbox writes them J and W. Work, energy and power add only to their own kind: a joule and a watt cannot be added, nor a joule and a newton.

### The formulas

- Work, W = F · d: only the part of the force along the displacement does work (A3.2).
- Kinetic energy, K = ½ m v · v (A3.3).
- Potential energy in a uniform field g, U = −m g · (x − x_ref), zero at a reference point x_ref chosen for it. With g pointing down, U = m |g| h for a height h above the reference (A3.4). Only differences of U are physical.
- Power, P = F · v (A3.6).
- Mechanical energy, E = K + U.

Each is the engine's arithmetic on quantities with ranges, so each energy carries its own range: a kinetic energy's from the velocity's, a potential energy's from the position's, which holds Euler's declared error.

### The work–energy theorem, under a constant force

Under a constant force F on a mass m, from x₀ at v₀, the exact motion has v = v₀ + (F/m)t and x − x₀ = v₀t + ½(F/m)t². Then F · (x − x₀) = m v₀ · (F/m) t + ½ m |F/m|² t², and ½ m v · v − ½ m v₀ · v₀ is the same expression. The work done is the kinetic energy gained, exactly. Forward Euler's velocity is the exact one, but its position lags by ½ a t dt, so the work worked out from its displacement is short of the kinetic energy gained by exactly F · (½ a t dt). That is inside the range Euler declares for its position (A1.7), so the two agree within their ranges, which is what the readings check (A3.10).

### Euler's energy drift

Dropped from rest at height h, forward Euler's height after n steps of dt, at t = n dt, is h − ½ g t (t − dt). Its velocity, −g t, is exact. Its mechanical energy is then

E_n = ½ m g² t² + m g (h − ½ g t² + ½ g t dt) = m g h + ½ m g² t dt.

It climbs by ½ m g² t dt, in proportion to the time and to the step, and it only rises. At dt = 0.1 s, a 1 kg ball gains 48.02 J in 10 s; at 0.001 s, 0.4802 J. The position's declared radius is ½ g t dt, so the potential energy's range is m g · ½ g t dt = ½ m g² t dt wide each way: exactly the drift. The energy's range therefore always holds the m g h it started with, and the engine claims nothing it does not know. An integrator that keeps the energy itself would not need that admission; Tier 5 brings one.

## The physics

**The work–energy theorem.** The total work done on a body is the kinetic energy it gains. A force along the motion does positive work; one against it, negative work, taking kinetic energy away: brakes take a car's 200 kJ in 40 m. A force across the motion does work only through the displacement it causes along itself: a 2 N push across a 10 m/s glide does 2 N × 25 m = 50 J. Only the 25 m along the push count; the 55.9 m the body travels in all do not enter.

**A uniform field is conservative.** The weight's work depends only on the start and the end: m g h for a fall of h, whether the body falls straight down or is thrown level. So the weight's work can be written as the loss of a potential energy, and where the weight alone acts, kinetic plus potential energy is constant: a ball thrown up turns its 108.045 J of kinetic energy into potential energy at the top and back again; balls thrown from a cliff at one speed in any direction land at one speed. Where potential energy is zero is a choice: two balls falling 20 m above and below the origin have potential energies 392 J apart all the way down, and lose the same 392 J.

**Power** is the rate of doing work, F · v. A constant force on a body that speeds up does work ever faster: a car driven by 2000 N reaches 40 kW at 20 m/s. The same 50 J done in 2 s and in 0.5 s is done at a quarter and at four times the power.

**Equal and opposite forces do unequal work.** Skaters pushed apart by one pair of forces have 100 J and 50 J done on them: the lighter one moves farther under the same force.

**Energy and mass.** A 10 kg ball has five times a 2 kg ball's energy and falls at the same speed: energy is proportional to mass, speed is not.

## The simulation

**The readings** (`simulation/readings.py`). Energy is read from the scene after each step, and nothing in a step uses it (A3.9).

- `energy(scene, id)`: a body's kinetic, potential and mechanical energy now, each a figure; potential energy is zero at the scene's origin (A3.8), and there is none without a field; None for a body without a mass.
- `energy_history(scene, id)`: the same at every recorded step, for a graph.
- `work_done(scene, id)`: the work each named force and the weight have done, their total, the kinetic energy's change, and whether the two agree. Each force does F · d over each stretch of the calculator's motion in which it is constant, d the body's simulated displacement over the steps that stretch drove (A3.10). A jump by hand has no displacement and does no work; a velocity set by hand starts the account over (A3.11).
- `power(scene, id)`: each force's F · v now, the weight's, and the net force's.
- A snapshot gives each body with a mass its energies, and its telemetry gains its kinetic energy.

Every calculator stretch keeps the forces in force through it (`Phase.forces`, `Phase.weight`) and what began it (`Phase.cause`), so the work can be counted force by force.

**The sandbox** (`python3 -m viz`) gains, once a body has a mass, an Energy tab in the Readings and an Energy tab in the graphs. The tab in the Readings gives the selected body's energies now, the work account force by force with its verdict, and each force's power, each with its range. The graph plots kinetic, potential and mechanical energy against time, and the mechanical energy also at a scale of its own beside a dashed line at its starting value: forward Euler's drift shows there, the line climbing while its band still reaches the start. Compare, at two step sizes, gives each run's change in mechanical energy: 100 times larger at 0.1 s than at 0.001 s (`tests/test_viz_energy.py`). The sandbox never imports the engine: every number comes from `simulation.readings`.

**The lessons** (`python3 -m viz.lessons --lesson 3`) set these notes beside a live scene, each preset below a link that loads it.

**The presets** (`simulation/presets/tier3.py`), each built by the Scene's public calls alone, each with an explainer whose code builds the very same scene and whose every Try is run by a test:

1. [Energy of a dropped ball](preset:DROP_ENERGY): the spec's first scenario
2. [Euler's energy drift](preset:EULER_ENERGY_DRIFT): the spec's second, and the trigger to leave
3. [Work on a pushed block](preset:BLOCK_WORK): the spec's third
4. [Energy of a ball thrown up](preset:THROWN_UP_ENERGY)
5. [Energy of a launched ball](preset:LAUNCH_ENERGY)
6. [One speed, any direction](preset:SAME_SPEED_ANY_DIRECTION)
7. [The weight's work, by two paths](preset:WORK_BY_WEIGHT)
8. [Work done by a sideways push](preset:SIDEWAYS_WORK)
9. [A car's power](preset:CAR_POWER)
10. [The work on a rocket](preset:ROCKET_WORK)
11. [Braking: work taken away](preset:BRAKING_WORK)
12. [One work, two powers](preset:SAME_WORK_TWO_RATES)
13. [Skaters pushing apart](preset:PUSH_APART)
14. [Where potential energy is zero](preset:ZERO_OF_POTENTIAL)
15. [Heavy and light, one speed](preset:HEAVY_AND_LIGHT_ENERGY)
16. [Kicks in three directions](preset:KICKS_IN_SPACE): a solid scene, three axes
17. [A drone's slanted thrust](preset:DRONE_CLIMB): a solid scene, three axes

At every stop of every preset the work done on each body agrees with the kinetic energy it gained, and wherever the weight alone acts its mechanical energy holds its start in range at every recorded step (`tests/test_tier3_presets.py`).

### Every scenario, and the preset that shows it

| Scenario | Where it comes from | Preset |
|---|---|---|
| A dropped ball lands with kinetic energy m g h | the spec's first Tier 3 scenario | `DROP_ENERGY` |
| Euler's energy drift, measured, and smaller at a smaller step | the spec's second; the trigger | `EULER_ENERGY_DRIFT` |
| W = F · d on a frictionless floor is the kinetic energy gained | the spec's third; A3.2 | `BLOCK_WORK` |
| Kinetic energy into potential and back, straight up | conservation in a uniform field | `THROWN_UP_ENERGY` |
| Kinetic energy left at the top of a launch, ½ m v_x² | A3.3 | `LAUNCH_ENERGY` |
| One launch speed, any direction, one landing speed | conservation in a uniform field | `SAME_SPEED_ANY_DIRECTION`, `KICKS_IN_SPACE` |
| The weight's work does not depend on the path | a conservative field | `WORK_BY_WEIGHT` |
| Only the displacement along a force counts | A3.2, the dot product | `SIDEWAYS_WORK` |
| Power, F · v, grows with the speed | A3.6 | `CAR_POWER` |
| A thrust and a weight together; negative work by the weight | the work–energy theorem | `ROCKET_WORK` |
| Negative work takes kinetic energy away | the work–energy theorem | `BRAKING_WORK` |
| One work at two rates | A3.6 | `SAME_WORK_TWO_RATES` |
| Equal and opposite forces doing unequal work | A3.2 with Tier 2's pairs | `PUSH_APART` |
| The zero of potential energy is a choice | A3.4, A3.8 | `ZERO_OF_POTENTIAL` |
| Energy in proportion to mass, speed not | A3.3 | `HEAVY_AND_LIGHT_ENERGY` |
| Work along three axes by a slanted force | A3.1, A3.2 | `DRONE_CLIMB` |
| Energy, a scalar, the same whichever way a body moves | A3.3 | `KICKS_IN_SPACE` |

## Assumptions

Every assumption is stated in code, beside the code that enforces it and the tests that check it, and the enforcing code cites the assumption back by its id. Tests fail if an entry names missing code or a missing test, if the code does not cite its entry, or if an entry is missing here. The registries in `engine/tier3_energy/assumptions.py` and `simulation/assumptions.py` (`TIER3_ASSUMPTIONS`) are authoritative. The assumptions of Tiers 0, 1 and 2 all still hold.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| **A3.1** | The dot product | Two vectors of one number of axes multiply by the dot product, the sum of their components' products, its dimension the product of theirs, every rounding counted; it entered Tier 1's vectors when Tier 3's work needed it. | `tier1_vectors.vector.Vector.dot` |
| **A3.2** | Work is force dot displacement | The work a constant force does on a body over a displacement is F . d, in joules: only the part of the force along the motion does work. | `tier3_energy.energy.work` |
| **A3.3** | Kinetic energy is half m v dot v | A body's kinetic energy is 1/2 m v . v; with the work-energy theorem, the work done on a body is the kinetic energy it gains. | `tier3_energy.energy.kinetic` |
| **A3.4** | A uniform field's potential energy | In a uniform field g a mass's potential energy is -m g . (x - x_ref), zero at a reference point chosen for it: m |g| h for a height h above the reference. Only a difference of potential energy is physical; the reference is a choice. | `tier3_energy.energy.potential` |
| **A3.5** | Energy is a diagnostic of the motion | Energy is worked out from a body's state after a step, and nothing uses it to move the body: the functions read a particle and leave it as it was, and no step calls them. In the exact motion under a uniform field alone the mechanical energy is constant; the simulated energy's range holds that constant, and its nominal value drifts by Euler's error. | `tier3_energy.energy.total_mechanical_energy`, `tier3_energy.energy` |
| **A3.6** | Power is force dot velocity | The rate a force does work on a body is F . v, in watts. | `tier3_energy.energy.power` |
| **A3.7** | Joules and watts | A joule is a newton metre, kg m^2/s^2; a watt is a joule per second. Work, energy and power carry these dimensions and add only to their own kind. | `tier3_energy.units` |
| **A3.8** | Potential energy is zero at the scene's origin | A body's potential energy in the scene's field is measured from the scene's origin, where a ground at y = 0 would be: only its changes are physical, and the origin is the one reference every reading shares. | `simulation.readings._energies`, `simulation.readings.energy` |
| **A3.9** | Energy is read after each step, and nothing in a step uses it | The scene never consults an energy: the readings work energies out with Tier 3's functions from the scene's states after its steps, and reading them changes nothing in the run. | `simulation.readings.energy`, `simulation.readings.energy_history`, `simulation.readings.power` |
| **A3.10** | Work is counted stretch by stretch | Each named force and the weight do work F . d over every stretch of the calculator's motion in which they are constant, d the body's simulated displacement over the steps that stretch drove; a body moved by hand jumps at one moment, with no displacement and no work. | `simulation.readings.work_done`, `simulation.scene.Scene._phase`, `simulation.scene.Phase` |
| **A3.11** | A velocity set by hand is no work | Setting a body's velocity by hand changes its kinetic energy with no force: the work-energy account starts over from that moment. | `simulation.readings.work_done` |

## Measured and logged

Each figure is also checked by a test (`tests/test_tier3_energy.py`, `tests/test_simulation_energy.py`, `tests/test_tier3_presets.py`, `tests/test_viz_energy.py`).

| Run | Measured | Exact |
|---|---|---|
| 1 kg falling 10 s, dt = 0.1 s | mechanical energy 48.02 J above its start, range ± 48.02 J holding it | ½ m g² t dt = 48.02 J |
| Same, dt = 0.05, 0.01, 0.001 s | 24.01 J, 4.802 J, 0.4802 J above the start | in proportion to dt |
| 1 kg falling 100 s, dt = 0.1 s and 0.001 s | 480.2 J and 4.802 J above the start, a ratio of 100 within rounding | ½ m g² t dt |
| 2 kg falling 10 s, dt = 0.1 s, in the sandbox | 488.04 ± 96 J against 392 J at the start: +96.04 J | ½ m g² t dt = 96.04 J |
| 2 kg dropped from 20 m, dt = 10 ms | kinetic plus potential holds 392 J at every one of 202 steps | m g h = 392 J |
| 1 kg pushed by 5 N for 2 s, dt = 10 ms | work 49.75 J nominal, its range holding 50 J; kinetic energy 50 J; power 50 W | W = ΔK = 50 J |
| 2 kg rocket on the Earth, 50 N for 2 s then coasting (`ROCKET_WORK`) | the thrust's work 1517.22 ± 0.76 J, 50 N over Euler's 30.3444 m of the burn, holding 1517.98 J; potential energy at the top 1517.98 ± 1.2 J; the weight's work over the flight 0.29 ± 3.2 J | 50 N × 30.3596 m = 1517.98 J |
| 2 kg dropped from 20 m on the Earth, dt = 0.1 ms (`DROP_ENERGY`) | kinetic plus potential holds 392.8077 J at every one of 20 183 steps; +0.0195 J nominal at the landing, its range ± 0.039 J | m G M (1/R − 1/(R + h)) = 392.8077 J; ½ m g² t dt = 0.0195 J |
| 1 kg dropped from 490 m on the Earth, dt = 0.1 s, 10 s | mechanical energy 48.2035 J above its start, 4811.5394 J, its range ± 97 J | ½ m g² t dt with g = 9.81871 m/s² at 490 m: 48.2036 J |
| One step of 1 ms from rest, 2 kg | kinetic energy gained = m g × the fall Euler declares | ½ m (g dt)² |

Cost on this machine: reading a body's energy now takes about 68 µs, its work account about 0.15 ms, and its energy at each of 1001 recorded steps about 30 ms, which is why the sandbox reads the history at most a few times a second while it plays.

### Measured data

[Energy of a dropped ball](preset:DROP_ENERGY) sets energy kept beside Galileo's folio 116v (`simulation/datasets/galileo.py`; A0.40). On it Galileo let a ball roll down a ramp from five heights, 300 to 1000 punti above a table; a horizontal shelf at the ramp's foot sent it off the table level, and he marked where it landed: 800, 1172, 1328, 1340 and 1500 punti out (Ms. Gal. 72, folio 116v, as Drake read it; Dickey and Arnold, Journal of Statistics Education 3, no. 1, 1995, Table 1b). Each ball falls the same height from the table, so the distance is in proportion to the speed the ball left with. Energy kept, ½ m v² = m g h, gives that speed as h^(1/2); the ball's rolling takes a fixed share of the energy, whatever h, and leaves the power unchanged. A speed in proportion to the height fallen, the rule Galileo first held (Two New Sciences, pp. 167 to 168), gives h^1.

The folio prints no uncertainty. The power b of d = c h^b fitted in logarithms is 0.5152 ± 0.0148, its σ estimated from the scatter about that power law with a free power, three degrees of freedom: a σ that tests any one power. Energy kept agrees at 1.03σ; a speed in proportion to height disagrees at 32.7σ.

## Deliberately left out

- Momentum and collisions: Tier 4. Equal and opposite forces doing unequal work (`PUSH_APART`) is as far as Tier 3 goes with two bodies.
- The potential energy of a spring, ½ k x²: Tier 9. Gravitational potential energy between bodies, −G M m / r: Tier 5.
- Friction, drag and the heat they make: Tiers 8, 9 and 12. Every surface here is frictionless.
- Energy used to find a motion, as a Lagrangian or Hamiltonian method would: Tier 10. Here energy is read after the steps, and no step uses it.
- Any cure for Euler's drift: Tier 5's symplectic integrator. The drift is measured, logged and admitted in the ranges, and left uncorrected.
- Work by a force that varies within a stretch: no such force exists yet; every force is constant between changes.

## Departures from the spec

1. **The potential's reference is a point.** The spec names `gravitational_pe(particle, g, reference_height)`. The engine's field is a vector of any direction, so the reference is a position: U = −m g · (x − x_ref). For g pointing down it is m g h, h the height above the reference's.
2. **Energy in the simulation.** The spec keeps energy to tests and diagnostics. The simulation reads it too, after the steps and at no point inside one (A3.9), so the sandbox can show the drift the spec asks to be measured.
3. **The dot product as a re-opening of Tier 1.** The spec says `Vector2.dot()` is added here. Tier 1 is closed, so it entered as a logged re-opening, in its own commit, with its failing test in Tier 1's own test file (`tier1.md`, *Re-openings*).

## The trigger to leave

`tests/test_tier3_energy_drift.py` asks Tier 3 for what it cannot do: keep a falling ball's mechanical energy to a millionth over 100 s at dt = 0.1 s. Under forward Euler the energy's nominal value climbs by ½ m g² t dt, 480.2 J above the 196 J the ball started with, while its declared range still holds the 196 J. The test fails on that assertion and is marked as an expected failure, strictly: the lasting record of the drift. The spec gives the cure to Tier 5, an integrator that keeps the energy error bounded over any length of run.

## Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 11 (its recording is titled "Work - Kinetic Energy - Potential Energy - Conservative Forces - Conservation of Mechanical Energy - Newton's Law of Universal Gravitation"): work, kinetic and potential energy, conservative forces, and the conservation of mechanical energy. The spec's range for Tier 3 starts at Lecture 10, whose recording is "Hooke's Law - Springs - Simple Harmonic Motion - Pendulum - Small Angle Approximation": springs, left to Tier 9. Lecture 12, "Non-Conservative Forces - Resistive Forces - Air Drag - Terminal Velocity", lies beyond Tier 3. The recordings are at archive.org/details/MIT8.01F99.
- MIT 18.03 *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method for y'=f(x,y)": the first-order error of forward Euler, which the energy drift measures.
- MIT 8.01 Fall 1999 (Lewin), Lecture 3, "Vectors": the dot product, shown there and built here when work needed it.

## Re-openings

1. **The energy account includes the field's (2026-10-07, Tier 11c).** A3.5 said the mechanical energy of bodies under a uniform field is constant, and Tier 3's ledger had no other place for energy to be. Tier 11c's field holds energy of its own, u = (ε₀/2)(E² + c² B²) in each cubic metre, and carries it at Poynting's S = E × B/μ₀ (A11.44). Between moving charges the bodies' energy alone is then not kept. The kept sum is the bodies' energy, plus the field's, plus what the field has radiated out of the region: `energy.energy_counting_field(bodies, field, radiated)`. Its check, on A3.5's line, refuses three terms in different units and refuses a radiated energy that is surely negative, since energy that has left the region does not come back. The first check of this re-opening was circular, and is withdrawn: Tier 11c's `EnergyAccount.reading` booked, as `total_change`, the work on the currents, the field's change and the energy an absorbing edge drank, but it inferred the energy drunk as minus the remainder of the other two, so the sum was zero by construction. The check now stands in a closed box, where nothing leaves and each share is computed apart (A11.88). A sheet of 2 × 10¹⁴ electrons per square metre, with e = 1.602176634 × 10⁻¹⁹ C exact and m_e = 9.1093837015(28) × 10⁻³¹ kg (CODATA 2018), moves at 10⁶ m/s between perfectly conducting walls 0.297 m apart. The carriers' energy is μ v²/2 from their velocity, μ their mass per square metre; the field's is the grid's, from E and B alone. Their motion and the field's are solved together at each step's midpoint, the energy-conserving push of Markidis and Lapenta (*J. Comput. Phys.* 230, 7037, 2011), so the sum is kept exactly in exact arithmetic; the floats round, and the sum is kept within a bound proven from the grid's rounding radius and from the two roundings of each step's coupling. In 1200 steps, 15.6 ns, the carriers give up to 84% of their 9.11 × 10⁻⁵ J/m² to the field and take it back as the wave returns from the walls; the sum's change is −7.6 × 10⁻¹⁹ J/m², within its bound of 8.8 × 10⁻¹³ J/m². The check can fail: the explicit push, which reads E at one time and v at another, moves the sum by 7.3 × 10⁻⁷ J/m² in 300 steps, past the bound by seven powers of ten (`tests/test_tier3_energy.py`). The carriers' energy here is Newton's, μ v²/2, the energy of the model's own equation of motion; at 10⁶ m/s it differs from the relativistic (γ − 1) μ c² by 3β²/4 of itself, 8 × 10⁻⁶. With an absorbing edge the layer counts the energy it drinks, and Poynting's account closes there as well (A11.44; `tier11c.md`, "The layer's reflection, measured"). Where a body acts on another at once through a potential, the field's share is zero and the sum is Tier 3's mechanical energy unchanged. Ref: J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), §6.7.
