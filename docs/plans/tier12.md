# Plan: Tier 12, thermodynamics and statistical mechanics

Part of `docs/plans/tiers_8_to_13.md`. Package `engine/tier12_thermodynamics/`. It can open when 11a closes, beside
11b to 11d (decision D2).

## In one paragraph

A box of charged discs has trajectories and nothing else: no temperature, no pressure. Tier 12 reads the many-body
motion statistically, as the spec asks: temperature from the mean kinetic energy, pressure from the momentum the
walls receive, the Maxwell–Boltzmann distribution as what collisions produce, the ideal gas law as a dilute limit,
and entropy by counting the arrangements a coarse view cannot tell apart. The discs are stepped from collision to
collision at the exact moments, each collision Tier 4's elastic closed form. Run backwards, the gas does not return to
its corner, and the engine's own ranges show why: they grow by a large factor at every collision and cover the box
before the reversal.

## The trigger

`tests/test_tier11a_charged_gas_pressure.py::test_a_charged_gas_in_a_box_has_a_temperature_and_a_pressure` (11a's
last commit): 200 discs of charge 10⁻¹⁸ C and mass 10⁻²⁶ kg in a box, stepped by the World under Coulomb's law and
Tier 7's walls. The question, what is their temperature and the pressure on the walls, has no call to answer it:
`readings.temperature(scene)` raises `AttributeError`.

## The physics, and why each law must be so

- **Temperature is energy per degree of freedom.** When two kinds of disc collide for long enough, a heavy and a light
  one end with the same mean ½ m v², whatever their masses (EQUIPARTITION_HEAVY_AND_LIGHT). That shared number, per
  quadratic term of the energy, is ½ k T. A disc in a plane has two: ⟨½ m v²⟩ = k T.
- **Pressure is momentum delivered.** A disc of speed v_x hitting a wall of length L gives it 2 m v_x and returns
  every 2 L_x/v_x: in a box of area A, the force per length is P = (N/A) m ⟨v_x²⟩ = N k T/A. The ideal gas law,
  P A = N k T in two dimensions, follows from mechanics and the definition of T, for discs that take no room.
- **Why Maxwell–Boltzmann (Maxwell's argument, 1860).** In equilibrium the distribution of v_x cannot depend on v_y
  (independence) and the distribution of velocities cannot depend on direction (isotropy). The one function with
  f(v_x) f(v_y) = φ(v_x² + v_y²) is an exponential of v², so the velocities are Gaussian and the speeds follow
  f(v) = (m v/kT) e^(−mv²/2kT) in two dimensions. Boltzmann's route: of all distributions with a given energy, this one
  has the most arrangements.
- **Why entropy is a logarithm.** Two independent systems have W₁ W₂ arrangements together; a quantity that adds must be
  a logarithm: S = k ln W.
- **The second law is counting.** Of all the arrangements of 100 discs in a box, a fraction 2⁻¹⁰⁰ = 7.9 × 10⁻³¹ has every
  disc in the left half. A gas started there spreads because almost every arrangement is spread.
- **Reversible laws, an irreversible gas (Loschmidt, 1876).** Reverse every velocity and the laws run the motion back.
  Any error at all, a rounding of 10⁻¹⁶, grows at each collision by a factor of about the mean free path over the
  disc's radius, of order ten at the densities used, so after a few dozen collisions the reversed run has lost the
  corner. With exact arithmetic it returns (EXACT_REVERSAL). The arrow is in the starting state and in the growth of
  errors, and the laws themselves keep time's symmetry.
- **What if.** A demon that sorts fast discs from slow lowers the entropy, at the price of the information it keeps
  (MAXWELLS_DEMON, flagged as no mechanism). A chain whose nonlinearity is weak never forgets its starting mode
  (FERMI_PASTA_ULAM_TSINGOU): Maxwell–Boltzmann needs collisions that mix.

## The mathematics

- **The kelvin** (Tier 0 re-opening): temperature as a fifth base dimension, k = 1.380649 × 10⁻²³ J/K exact (SI 2019),
  decision D14.
- **When two discs meet.** Discs of diameter σ at separation Δx with relative velocity Δv touch when |Δx + Δv t| = σ:
  t = (−b − √(b² − |Δv|² (|Δx|² − σ²)))/|Δv|², b = Δx · Δv, for approaching discs (b < 0) with a positive
  discriminant: the earlier root, worked in the engine's arithmetic, its range proven. A wall's time is linear. Under
  the Earth's pull two discs fall alike, so their relative motion stays linear; a disc's time to the floor is a
  quadratic's root.
- **The collision.** Smooth discs exchange momentum along the line of centres: Tier 4's `collisions.elastic`, unchanged.
- **Statistics.** The 2D speed distribution and its tail, P(v > v₀) = e^(−m v₀²/2kT); χ² against it with an even number
  of degrees of freedom, whose tail has the closed form e^(−x/2) Σ_(j<m) (x/2)^j/j!, by Tier 9's exp; block averages
  and their standard errors (Flyvbjerg and Petersen, 1989).
- **Counting.** For N discs in cells with counts n_i, ln W = ln N! − Σ ln n_i!, by summed logarithms with ranges.
- **Hard discs at density** (the ideal law's limit): the reduced pressure P A/(N k T) = 1 + 2η + … with η the packing
  fraction; Henderson's (1975) (1 + η²/8)/(1 − η)² as the comparison.
- **The reversible gas** (Levesque and Verlet, 1993): soft discs on an integer lattice, positions and velocities whole
  numbers, forces rounded to whole numbers the same way forward and back, stepped by leapfrog: each step is undone
  exactly by the step with velocities reversed.

## Numerical methods and their declared error

| What | Method | Error declared |
|---|---|---|
| The motion between collisions | free flight, exact | proven |
| Collision times | the quadratic's earlier root | proven; a tie between two events the ranges cannot order is flagged and the two are resolved in a fixed order |
| Each collision | Tier 4's closed form | energy and momentum kept within rounding, proven |
| Each disc's place | carried with its range through every collision | proven; the range grows by the chaos factor each collision, and when it spans the box the disc's place is declared unknown |
| Temperature | from the total energy, which every collision keeps | proven: the energy of the true motion is the starting energy, whatever the trajectories |
| Pressure, distributions | time averages over the run | statistical: a mean with a standard error from block averages, said so; the proven ranges no longer apply to them |
| The reversible gas | integer leapfrog | exact, by construction |

This is where the meaning of a run's error changes. Up to a few dozen collisions per disc the engine proves where each
disc is; after that it proves the energy and the momentum and states the rest as statistics with error bars, and the
readings say which is which.

## Engine additions

`engine/tier12_thermodynamics/`: `units.py` (`KELVIN`, `BOLTZMANN`); `events.py` (a binary heap of events written in the
engine, which imports `math` alone); `gas.py` (`HardDiscGas(discs, box)`: `collision_time`, `wall_time`,
`next_event`, `advance_to`, the walls' impulses accumulated); `diagnostics.py` (`temperature`, `pressure`,
`speed_histogram`, `maxwell_boltzmann`, `tail_fraction`, `chi_squared`, `chi_squared_tail`); `statistics.py`
(`block_average`, `standard_error`); `entropy.py` (`coarse_counts`, `log_multiplicity`, `entropy`);
`reversible.py` (`LatticeGas`, `reverse`); `equations_of_state.py` (`ideal_pressure`, `henderson`); `assumptions.py`.

The engine draws nothing at random: the simulation builds starting states with a seeded `random.Random`, so a run is
reproduced from its seed (spec A8).

**Excluded:** quantum statistics (the spec); Coulomb gases stepped by events (the trigger's charged gas is read by the
same diagnostics over the World's stepped run, its pressure from Tier 7's wall impulses); phase transitions; heat
engines and their cycles; transport coefficients beyond the heat-flow preset.

## Re-openings this tier forces

| Earlier tier | What | Commit |
|---|---|---|
| 0 | `Dimension` gains `temperature`, the kelvin; A0.41 "Five base dimensions" | `tier0: the kelvin, a fifth base dimension` |
| 4, 7 | none in code: a test proves one event-driven collision equals Tier 4's closed form and Tier 7's solve at e = 1 with no friction | — |

The spec forbids changing Tiers 5 and 7 to add thermodynamics; Tier 12 measures them and changes neither.

## Older models kept as limits

- **The ideal gas law** is the dilute limit of the hard-disc gas: the reduced pressure departs from 1 by 2η at first
  order; the prediction's range carries the virial term, an estimate (the series' remainder is unproven). DENSE_GAS at
  η = 0.3 fails it, and Henderson's formula holds.
- **Maxwell–Boltzmann** is itself the limit kT ≪ mc² of Maxwell–Jüttner (13b): HOT_ELECTRON_GAS is the preset where it
  fails, Tier 12's trigger to leave.
- **A time-stepped gas** (Tier 7's contacts) is the limit dt → 0 of the event-driven one: the equality test above.

## Assumptions to register

- **A12.1** Temperature is the mean kinetic energy per degree of freedom: ⟨½ m v²⟩ = k T for a disc in a plane.
- **A12.2** Pressure is the momentum delivered to a wall per unit time per unit length.
- **A12.3** Discs are smooth and hard: they meet at the exact moment their distance is σ and exchange momentum along
  the line of centres, elastically (A4.5, A4.6 carried).
- **A12.4** Events are taken in time order; two the ranges cannot order are flagged and taken in a fixed order.
- **A12.5** A disc's place is proven until its range spans the box; then it is declared unknown.
- **A12.6** Averages over a run are statistics: a mean and a standard error from block averages.
- **A12.7** The Maxwell–Boltzmann prediction assumes molecular chaos and equal probability of the states of one energy;
  the χ² test is passed at the stated significance or the run is flagged.
- **A12.8** Entropy is k ln W over a stated coarse grid of cells.
- **A12.9** The kelvin is the fifth base dimension, k exact.
- **A12.10** The lattice gas is exact on an integer lattice: space is discrete there, A6 broken knowingly and flagged.
- **A12.11** (simulation) Starting states are drawn from a seeded generator; the seed is part of the scene.
- **A12.12** (simulation) A thermal wall re-emits discs with velocities drawn at its temperature: heat enters and
  leaves, the system is open (A7 stressed), and the Laws table says so.
- **A12.13** (simulation) A "what if" demon is a rule, no mechanism; it is flagged in every reading.

## The Scene, the sandbox's controls and views

| Scene call | Sandbox control |
|---|---|
| `add_gas(name, count, region, temperature, mass, diameter, seed)` | Objects panel: "Add a gas", its numbers and seed |
| `add_partition(name, region)`, `remove_partition(name)` | Partition tool; a button to lift it |
| `set_wall_temperature(wall_id, temperature)` | Inspector for a wall |
| `move_wall(wall_id, path)` | a piston, a driven body (Tier 8) |
| `reverse_velocities()` | Run menu: Reverse every velocity |
| `set_arithmetic("binary64" or "integer lattice")` | Gas group (the lattice gas) |
| `add_demon(name, door, rule)` | What if group, flagged |
| `set_coarse_grid(nx, ny)` | Entropy view |

Readings: `temperature`, `pressure(wall)`, `speed_histogram`, `chi_squared`, `entropy`, `predictability` (the fraction
of discs whose place is still proven), each statistic with its standard error. Views: discs coloured by speed; the
speed histogram with the Maxwell–Boltzmann curve over it; the entropy against time; the wall's pressure trace; the
range of each disc drawn as a faint circle growing at each collision, until it fills the box.

## Presets

### The spec's acceptance scenarios

| Key | What it shows |
|---|---|
| MAXWELL_BOLTZMANN_FROM_ONE_SPEED | 400 discs all at one speed in random directions: within about fifty collisions each the histogram fits the 2D Maxwell–Boltzmann curve at the measured temperature, χ² passed at the stated significance |
| IDEAL_GAS_LAW | runs at N = 100, 200 and 400 and three temperatures, at packing fraction 0.02: P A against N k T on a straight line of slope 1 within its standard errors |
| ENTROPY_AND_THE_ARROW | 100 discs started in a corner: the coarse entropy rises and levels near its maximum; the velocities reversed at 10 s, and the corner does not come back |

### Wacky scenarios

| Key | What it shows, and why it is vivid |
|---|---|
| GAS_THAT_FORGETS_ITS_CORNER | the arrow run beside the discs' ranges: each grows at every collision until it covers the box, and the engine itself says the reversal cannot be predicted, before running it |
| EXACT_REVERSAL | a "what if": the same gas on an integer lattice, run 10⁴ steps, reversed, run 10⁴ more: every disc back in the corner, bit for bit |
| MAXWELLS_DEMON | a door that opens for fast discs going right and slow ones going left: the right side heats, the left cools, the entropy falls; the readings flag the demon as a rule with no mechanism, and the lesson gives the cost of the information it holds, at least k T ln 2 per bit erased (Landauer, 1961) |
| BROWNIAN_MOTION | a disc 50 times heavier than its 400 neighbours wanders; its mean square distance grows in proportion to time (Einstein, 1905, in the same volume of Annalen der Physik as relativity) |
| EQUIPARTITION_HEAVY_AND_LIGHT | discs of two masses, ten times apart, end with the same mean kinetic energy; the heavy ones move √10 = 3.16 times slower |
| PISTON_HEATS_THE_GAS | a wall pushed in slowly: T A stays constant (in two dimensions γ = 2); slammed in, the gas heats more, the extra being entropy made |
| FREE_EXPANSION | a partition lifted: the gas fills the box, its temperature unchanged, its entropy up by N k ln 2 |
| ATMOSPHERE_IN_A_BOX | a gas of molecules of 250 000 u at 300 K in the Earth's real pull, in a box 4 m tall: its density falls by e every 1.0 m, k T/(m g) |
| FERMI_PASTA_ULAM_TSINGOU | 32 masses joined by Tier 9's springs with a weak cubic term, all the energy in the lowest mode: it spreads to a few modes and comes back nearly whole, and never reaches equipartition in the run (1955) |
| HEAT_FLOWS_DOWNHILL | a hot wall and a cold wall: a steady temperature profile, nearly linear between them (Fourier's law); the Laws table names the open system |
| POINCARE_RECURRENCE | three discs in a small box come back near their start within the run; the lesson counts how long 100 would take |
| GIBBS_MIXING | red and blue discs mix and the entropy rises by 2 N k ln 2; two halves of one colour "mixing" change nothing |
| DENSE_GAS | the ideal law's limit (above) |

## The lesson

- **The story.** Two hundred charged discs, each with a perfect trajectory: what is their temperature?
- **Why.** Equipartition; pressure from momentum; Maxwell's two symmetries; entropy as a logarithm; the second law as
  counting; Loschmidt's reversal and the growth of errors.
- **What if.** Exact arithmetic (the gas returns); a demon; a chain that does not mix.
- **The numbers.** 7.9 × 10⁻³¹; N k ln 2; 3.16; 1.0 m; 5.16% (the trigger to leave).
- **Guide page.** `docs/guide/pages/tier12_counting.html`, "Why heat flows one way": counting arrangements of a few discs
  by hand, then many; a disc's range growing collision by collision, with the factor worked from the mean free path.
- **Literature.** L. Susskind, *Statistical Mechanics: The Theoretical Minimum*, Stanford 2013: Lecture 1 (entropy and
  conservation of information), 2 (temperature), 3 (maximizing entropy), 4 (the Boltzmann distribution), 5 (the
  pressure of an ideal gas), 7 (entropy and reversibility), 8 (entropy, reversibility and magnetism). MIT 8.01 Fall
  1999 (Lewin), Lecture 33 (kinetic gas theory, ideal gas law, isothermal atmosphere). MIT 8.044 notes; MIT 8.333 Fall
  2013 (Kardar) lectures as the rigorous cross-check. Feynman, *Lectures*, Vol. I, ch. 39 to 41 and 44 to 46 (kinetic
  theory, the laws of thermodynamics, the ratchet and pawl). J. C. Maxwell, Phil. Mag. 19, 19 (1860). J. Loschmidt,
  Sitzungsber. Akad. Wiss. Wien 73, 128 (1876). B. J. Alder and T. E. Wainwright, J. Chem. Phys. 31, 459 (1959). D.
  Levesque and L. Verlet, J. Stat. Phys. 72, 519 (1993). E. Fermi, J. Pasta and S. Ulam, Los Alamos report LA-1940
  (1955), with M. Tsingou. R. Landauer, IBM J. Res. Dev. 5, 183 (1961). A. Einstein, Ann. Phys. 17, 549 (1905). D.
  Henderson, Mol. Phys. 30, 971 (1975). H. Flyvbjerg and H. G. Petersen, J. Chem. Phys. 91, 461 (1989).

## Commits, in order

1. `tier0: the kelvin, a fifth base dimension`.
2. `tier12: temperature and pressure read from a run` — the trigger passes on the charged gas.
3. `tier12: a gas of hard discs stepped from collision to collision`; the equality test with Tiers 4 and 7.
4. `tier12: the speed distribution and its χ² test`.
5. `tier12: entropy by counting on a coarse grid`.
6. `tier12: block averages and standard errors`.
7. `tier12: each disc's range through its collisions, and when it is lost`.
8. `tier12: the lattice gas, reversible exactly`.
9. The engine's assumptions; Scene; sandbox; presets; notes, walkthrough, guide page.
10. `tier12: a hot electron gas has electrons faster than light` (13b's trigger), a strict xfail.

## Risks, and questions for the owner

- **Statistical tolerances.** The spec asks for χ² within "a tolerance band". Question 1: a significance of 0.01, with
  the seed fixed so the test is reproducible (the plan's choice)?
- **Speed.** An event costs a few neighbour predictions, each about 20 Quantity operations; 400 discs and 20 000
  collisions take of order a minute. Question 2: the gas's size per preset.
- **Ranges that stop meaning anything.** After the predictability is lost, the engine proves energy and momentum and
  states the rest as statistics. Question 3: show the lost ranges (the faint circles), as planned, or hide them?
- **The demon.** A preset that breaks the second law by fiat may confuse; the plan flags it in every reading. Question
  4: keep it?

## The trigger to leave

`tests/test_tier12_hot_electron_gas.py::test_no_electron_in_a_hot_gas_moves_faster_than_light`. An electron gas at
10⁹ K: by Tier 12's 2D Maxwell–Boltzmann, a fraction e^(−mc²/2kT) = e^(−5.93 × 10⁹ K/(2 × 10⁹ K)) = 5.16% of the
electrons move faster than light. The test asserts that none does, and fails: nothing in the model knows c is a limit.
