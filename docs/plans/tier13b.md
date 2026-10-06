# Plan: Tier 13b, special relativity

Part of `docs/plans/tiers_8_to_13.md`, whose section 7.1 bounds Newtonian mechanics as relativity's limit and whose
section 8 lists what relativity changes across the codebase; this file carries both down to files, functions and
commits. Package `engine/tier13b_relativity/`. Written on 2026-10-06 from the draft of the same day, in the form of the
finished Tier 8 plan (`docs/plans/tier8.md` on `wip/plan-tier8`), against the code on `wip/plans-tiers-8-13` (Tiers 0
to 7; the Scene's one clock in `simulation/scene.py`, A0.22) and the plans of the tiers 13b stands on: Tier 8 (the
arithmetic-geometric mean), Tier 9 (`exp` and `log` with proven ranges, the chain of masses), Tier 10
(`LagrangianSystem`), 11a (charge, the ampere, the Boris pusher), 11c (the Yee grid, retarded fields, the Galilean
test, the "what if" speed of light A11.41) and Tier 12 (the hard-disc gas, the kelvin). Measured figures follow
`docs/DATA.md` (A0.40, `simulation/data.py` on `wip/tier7-contacts`). The sections follow the overview's order; added
are a register of measured data, a section on finite propagation, the Scene's step in a relativistic scene, and what
relativity changes file by file.

## In one paragraph

Two failures force it, and nature measured both long ago. Push an electron through a megavolt in 11a's engine and
Newton's mechanics sends it out at 1.97836 c; Bertozzi timed electrons of 0.5 to 15 MeV over 8.4 m in 1964 and found
every one slower than light, their speed levelling at c while their energy grew thirtyfold. Carry Maxwell's equations
to a frame moving at 0.5 c by Galileo's rules, as 11c's test does, and Ampère–Maxwell's law fails by 0.75 c² ∂B′/∂x′;
Michelson and Morley expected their interferometer, turned through a right angle, to shift by 0.4 of a fringe in 1887
and saw less than a twentieth of that. Tier 13b keeps the principle of relativity (the same laws in every frame
moving steadily) and counts the speed of light among those laws. Three experiments then fix the transformation between
frames to Lorentz's: Michelson–Morley, Kennedy–Thorndike and Ives–Stilwell (Robertson, 1949). From it follow a 4-vector
for every event and every momentum, built on Tier 1's `Vector` with the Minkowski product; a proper time on every body;
energy and momentum as one 4-vector, kept as one law; a rest mass that includes internal energy (spec A9 relaxed);
electric and magnetic fields as one field seen from different frames; and no rigid body, since no push crosses a body
faster than light. Newtonian mechanics stays as the limit β → 0, its error proven and declared in every Newtonian
scene, so a slow preset keeps validating and a fast one is flagged at the step where Newton leaves his domain.

## The triggers, against what was measured

### What the earlier tiers do

The tiers that write the triggers (11a, 11c, 12) are planned and unbuilt. The figures in this subsection are their
closed forms, computed while this plan was written; each is read from a run once the tier exists, and the run's number
replaces it in the notes.

#### Trigger 1, the spec's: a particle pushed past c

The spec ends Tier 12 with "a charged particle accelerated by a
strong enough field in Tier 11's engine would, if run long enough, numerically exceed the speed of light with no
warning". In 11a's vocabulary: an electron (m c² = 0.51099895 MeV, D13.14) starts at rest in a uniform electric field
of 1 MV/m. Newton gives a = eE/m = 1.75882 × 10¹⁷ m/s². The speed reaches c at x = m c²/(2 e E) = 0.255499 m, at
t = c/a = 1.70451 ns, with 0.255499 MeV gained, and after 1 m the electron has 1 MeV and v = √(2K/m) = 1.97836 c. The
test `tests/test_tier12_electron_pushed_past_c.py::test_an_electron_through_a_megavolt_stays_slower_than_light`,
added in Tier 12's last commit beside Tier 12's hot gas (question Q10), watches the velocity's x component reach c
(`scene.watch_velocity(electron, c, axis=0)`) and asserts that no event occurs; today the event comes at 1.70451 ns.
Its second test, `test_electron_speeds_agree_with_bertozzis`, sets the run's speed at each of Bertozzi's five energies
beside his measurement (`simulation.data.compare`, D13.1): Newton's v²/c² of 1.957 at 0.5 MeV against a measured
0.752 disagrees, and so does every later point.

#### Trigger 1, in Tier 12's form: the hot gas

`tests/test_tier12_hot_electron_gas.py::test_no_electron_in_a_hot_gas_moves_faster_than_light` (Tier 12's plan,
commit 10). An electron gas at 10⁹ K: Tier 12's two-dimensional Maxwell–Boltzmann distribution puts a fraction
e^(−m c²/2kT) = e^(−5.92990 × 10⁹ K/(2 × 10⁹ K)) = 5.156% of the electrons above c. The test asserts none, and fails.

#### Trigger 2, Maxwell's: the wave under Galileo

`tests/test_tier11c_maxwell_under_galileo.py::test_maxwells_equations_hold_in_a_frame_moving_at_half_the_speed_of_light`
(11c's plan, its commit 9). A plane wave E_y = E₀ f(x − ct), B_z = E₀ f(x − ct)/c is carried to a frame at v = 0.5 c by
x′ = x − vt, t′ = t, E′ = E + v × B, B′ = B. Faraday's law holds in the new frame; Ampère–Maxwell's fails by
(c² − (c − v)²) ∂B′/∂x′ = 0.75 c² ∂B′/∂x′, and the wave there runs at c − v = 0.5 c.

The companion test this plan proposes for 11c's last commit sets the same rule against Michelson and Morley:
`tests/test_tier11c_michelson_morley.py::test_an_interferometer_turned_through_a_right_angle_keeps_its_fringes`. Light
runs at c in one frame (the "ether"); the apparatus moves through it at v; each arm is L long, D = L/λ wavelengths. By
Galileo's sum of velocities a round trip takes L/(c − v) + L/(c + v) = 2Lγ²/c along the motion and 2Lγ/c across it.
Turning the apparatus through 90° swaps the two, and the fringes move by 2D(γ² − γ) ≈ 2Dβ². With Michelson and
Morley's own figures, D = 2 × 10⁷ and β = 10⁻⁴ (the Earth's orbital speed over c, as they took it), the shift is
0.40 fringe (D13.2). They saw under 0.02. The test compares the 0.40 with D13.2 and expects agreement; it finds the
prediction excluded.

### What nature does: the register of measured data

Every figure below is named with its exact source. "Verified" says what was checked on 2026-10-06 with web search
alone: the environment refused every fetch of a publisher's page, of arXiv, of Wikipedia, of OSTI and of the course
pages, and the session's search budget ran out before D13.12, D13.13, D13.18 and the CODATA values were searched. A
figure marked unverified stays out of `simulation/datasets/` until it is checked against the printed source (DATA.md:
a number that cannot be traced to a source is left out).

| Id | Figure, as the source gives it | Source | Uncertainty stated | Verified | Used by |
|---|---|---|---|---|---|
| D13.1 | Electrons of kinetic energy 0.5, 1.0 and 1.5 MeV (a Van de Graaff generator) and 4.5 and 15 MeV (a linear accelerator), timed over a flight path of 8.4 m; v²/c² = 0.752, 0.828, 0.922, 0.974 and 1.0; the kinetic energy checked by calorimetry, the heat in an aluminium target divided by the electrons counted from the charge it collected. Flight times 3.23, 3.08, 2.92, 2.84 and 2.80 × 10⁻⁸ s | W. Bertozzi, "Speed and kinetic energy of relativistic electrons", *Am. J. Phys.* 32(7), 551–555 (1964), doi 10.1119/1.1970770; the film *The Ultimate Speed* (Educational Services Inc., 1962) | error bars in the paper's figure, to read | the paper, its pages, the energies, the 8.4 m, the method and the five v²/c², from search summaries; the flight times are unverified (from memory; they agree with the v²/c² to the printed digits); the calorimetric figure is to read | ELECTRONS_AT_THE_ULTIMATE_SPEED; trigger 1 |
| D13.2 | A light path of about 11 m, "2 × 10⁷ wave-lengths of yellow light", so "the displacement to be expected was 0.4 fringe"; "the actual displacement was certainly less than the twentieth part of this, and probably less than the fortieth part" | A. A. Michelson and E. W. Morley, "On the relative motion of the Earth and the luminiferous ether", *Am. J. Sci.* (3rd series) 34(203), 333–345 (November 1887) | an upper limit (question Q7); the readings at sixteen azimuths, noon and evening, printed in the paper, to transcribe | the journal, volume, pages, the 11 m, the 2 × 10⁷, the 0.4 and both quoted limits, from search summaries | MICHELSON_MORLEY; trigger 2; THREE_EXPERIMENTS_FIX_THE_TRANSFORMATION |
| D13.3 | An interferometer with arms of unequal length, watched for months while the Earth's velocity changed: no significant shift | R. J. Kennedy and E. M. Thorndike, "Experimental establishment of the relativity of time", *Phys. Rev.* 42, 400–418 (1932), doi 10.1103/PhysRev.42.400 | to read | the paper and its null result, from search summaries; the arms' difference (16 cm is quoted by some summaries, a path difference of 31.8 cm by another) and the velocity bound the authors draw are unverified | THREE_EXPERIMENTS_FIX_THE_TRANSFORMATION |
| D13.4 | The Hβ line (486.1 nm) of hydrogen canal rays from H₂⁺ and H₃⁺ ions accelerated through about 6700 to 20 755 V, seen forward and backward at once: the centre of gravity of the two Doppler-shifted lines moves to the red by λβ²/2 | H. E. Ives and G. R. Stilwell, "An experimental study of the rate of a moving atomic clock", *J. Opt. Soc. Am.* 28(7), 215–226 (1938) | per voltage, in the paper's table, to read | the paper, the ions, the line, the voltages' range and the method, from search summaries; the measured shifts are to read | CANAL_RAYS; THREE_EXPERIMENTS_FIX_THE_TRANSFORMATION |
| D13.5 | Mesotrons (muons) counted at Denver and at Echo Lake, about thirty miles west and higher; the softer group decays about three times faster than the more penetrating one; proper lifetime (2.4 ± 0.3) × 10⁻⁶ s | B. Rossi and D. B. Hall, "Variation of the rate of decay of mesotrons with momentum", *Phys. Rev.* 59, 223–228 (1941) | ± 0.3 μs | the paper, the two sites, the factor of three and the lifetime, from search summaries; the sites' altitudes (1616 m and 3240 m) are unverified | the lesson's history |
| D13.6 | Muons of 0.9950 to 0.9954 c counted on Mount Washington, 563 an hour over six runs, and at sea level in Cambridge, Massachusetts; about 27 an hour expected at sea level without time dilation; observed dilation factor 8.8 ± 0.8, against the effective factor 8.4 ± 2 calculated for the detection's geometry and the muons' slowing in the air | D. H. Frisch and J. H. Smith, "Measurement of the relativistic time dilation using μ-mesons", *Am. J. Phys.* 31, 342–355 (1963) | 8.8 ± 0.8; 8.4 ± 2; the counts' uncertainties to read | the paper, the speeds, the 563, the 27 and both factors, from search summaries. The sea-level count is given as 408 an hour by one summary and 412 by another; the height of the summit above the lower station as 1907 m by one and 1917 m above sea level by another: unverified until read | MOUNT_WASHINGTON_MUONS |
| D13.7 | Caesium clocks flown round the world on airliners in October 1971. Predicted gain over the ground clocks at the Naval Observatory: eastward −40 ± 23 ns, westward +275 ± 21 ns, of which the gravitational part 144 and 179 ns and the kinematic part −184 and +96 ns. Observed: −59 ± 10 ns and +273 ± 7 ns | J. C. Hafele and R. E. Keating, "Around-the-world atomic clocks: predicted relativistic time gains" and "…: observed relativistic time gains", *Science* 177, 166–168 and 168–170 (1972) | as printed; the parts' own uncertainties to read | the totals, the parts and the flights, from search summaries | AROUND_THE_WORLD_CLOCKS |
| D13.8 | Muons stored in a ring at γ = 29.33: mean lives τ⁺ = 64.419(58) μs and τ⁻ = 64.368(29) μs; the time dilation factor agrees with experiment to a fractional 2 × 10⁻³ at 95% confidence; assuming special relativity, τ₀⁻ = 2.1948(10) μs | J. Bailey, K. Borer, F. Combley, H. Drumm, F. Krienen, F. Lange, E. Picasso, W. von Ruden, F. J. M. Farley, J. H. Field, W. Flegel and P. M. Hattersley, "Measurements of relativistic time dilatation for positive and negative muons in a circular orbit", *Nature* 268, 301–305 (1977) | as printed | the figures, from search summaries; the author list from memory, to check; the ring's size and momentum (14 m, 3.094 GeV/c) are unverified | MUONS_IN_A_STORAGE_RING |
| D13.9 | Positive muon's mean life at rest 2 196 980.3(2.2) ps | MuLan collaboration (D. M. Webber et al.), "Detailed report of the MuLan measurement of the positive muon lifetime and determination of the Fermi constant", *Phys. Rev. D* 87, 052003 (2013) | 2.2 ps | the figure and the journal, from search summaries | every muon preset |
| D13.10 | A GPS satellite's clock loses about 7 μs a day by its speed and gains about 45 μs a day by its height in the Earth's potential, about 38 μs a day in all; before launch its frequency is set to 10.22999999543 MHz, below the nominal 10.23 MHz | N. Ashby, "Relativity in the Global Positioning System", *Living Rev. Relativity* 6, 1 (2003); the frequency also from *GPS World*, "Inside the box: GPS and relativity" | none printed in the summaries | the three rates and the frequency, from search summaries; the orbit's semi-major axis 26 561.75 km, used below, is unverified | GPS_CLOCK; the trigger to leave |
| D13.11 | Water at 7.059 m/s in two tubes of 1.487 m, light of 526 nm: the fringes moved 0.23 when the flow reversed; repeated in 1886 with the drag coefficient found 0.434 ± 0.02 | H. Fizeau, *Comptes Rendus* 33, 349–355 (1851); A. A. Michelson and E. W. Morley, "Influence of motion of the medium on the velocity of light", *Am. J. Sci.* 31, 377–386 (1886) | 1886: ± 0.02; 1851: to read | the figures, from search summaries (K. Brown's *MathPages*, "Fresnel's drag coefficient and dispersion"); the two papers' volumes and pages are from memory, to check | FIZEAUS_MOVING_WATER |
| D13.12 | γ-rays from neutral pions moving at 0.99975 c, timed over a known path: their speed is c whatever the source's; in c′ = c + k v, k = (−3 ± 13) × 10⁻⁵ | T. Alväger, F. J. M. Farley, J. Kjellman and I. Wallin, "Test of the second postulate of special relativity in the GeV region", *Phys. Lett.* 12, 260 (1964) | ± 13 × 10⁻⁵ | the paper, the pions' speed and the method, from search summaries; the value of k is unverified | the lesson: the second postulate |
| D13.13 | Momentum and speed of three groups of β-particles from radium B, each measured, against γ m v | M. M. Rogers, A. W. McReynolds and F. T. Rogers Jr., "A determination of the masses and velocities of three radium B beta-particles: the relativistic mass of the electron", *Phys. Rev.* 57, 379 (1940) | to read | the paper exists; its figures are to read | MOMENTUM_OF_BETA_RAYS, once read |
| D13.14 | m_e c² = 0.51099895000(15) MeV; m_μ c² = 105.6583755(23) MeV; m_p c² = 938.27208816(29) MeV; c, e and k exact | CODATA 2018: E. Tiesinga, P. J. Mohr, D. B. Newell and B. N. Taylor, *Rev. Mod. Phys.* 93, 025010 (2021) | as printed | unverified in this session (from memory); CODATA 2018 is the source DATA.md already uses for G | every preset with a particle |
| D13.15 | GRB 170817A arrived 1.74 ± 0.05 s after the gravitational wave GW170817; the speed of gravity differs from c by between −3 × 10⁻¹⁵ and +7 × 10⁻¹⁶ of c | B. P. Abbott et al. (LIGO, Virgo, Fermi GBM and INTEGRAL), *Astrophys. J. Lett.* 848, L13 (2017) | as printed | from search summaries | the lesson: gravity travels at c; A13.16 |
| D13.16 | Without aberration, Newton's gravity would need to travel faster than 2 × 10¹⁰ c; in general relativity aberration is cancelled by velocity-dependent terms | S. Carlip, "Aberration and the speed of gravity", *Phys. Lett. A* 267, 81–87 (2000) | (a theory) | from search summaries | RETARDED_NEWTON_ORBIT |
| D13.17 | One-dimensional molecular dynamics of a relativistic gas settles to Jüttner's distribution | D. Cubero, J. Casado-Pascual, J. Dunkel, P. Talkner and P. Hänggi, "Thermal equilibrium and statistical thermometers in special relativity", *Phys. Rev. Lett.* 99, 170601 (2007) | (a simulation) | from search summaries | HOT_ELECTRON_GAS |
| D13.18 | Lithium-7 struck by protons splits into two α-particles carrying about 17 MeV, the mass lost times c²; a direct test of E = m c² from γ-ray wavelengths and ion masses to about 4 × 10⁻⁷ | J. D. Cockcroft and E. T. S. Walton, *Proc. R. Soc. A* 137, 229 (1932); S. Rainville et al., "A direct test of E = mc²", *Nature* 438, 1096 (2005) | to read | unverified (from memory; the search budget ran out) | the lesson on A9, once read |
| D13.19 | Tier 12's gas at 10⁹ K: 5.156% of its electrons above c under Maxwell–Boltzmann | this engine, Tier 12 (planned): `tests/test_tier12_hot_electron_gas.py` | the run's own ranges | computed: e^(−m c²/2kT) with D13.14's m c² | HOT_ELECTRON_GAS |

Bertozzi's five points need a remark. Beside Einstein's prediction (the table below), the points at 1.0 and 4.5 MeV
lie lower by 0.058 and 0.016 in v²/c². Whether that lies within his error bars is read from his figure before any
verdict is printed; the plan claims agreement for no point until then. Newton's predictions miss every point by a
factor of 2.6 or more, so trigger 1 stands on any reading of the bars.

### What each model predicts beside the data

Light and clocks, under three transformations from the frame in which light runs at c in every direction (the
"ether") to the apparatus's frame: Galileo's; contraction alone (FitzGerald and Lorentz's hypothesis, lengths along
the motion shortened by γ and clocks unchanged); and Lorentz's.

| What is observed | Galileo | Contraction alone | Lorentz | Measured |
|---|---|---|---|---|
| Michelson–Morley: fringe shift on turning through 90°, D = 2 × 10⁷, β = 10⁻⁴ | 0.40 | 0 | 0 | under 0.02, probably under 0.01 (D13.2) |
| Kennedy–Thorndike: shift as the Earth's velocity changes, unequal arms | a shift, as Michelson–Morley's | a shift proportional to the change of γ (formula below) | 0 | none significant (D13.3) |
| Ives–Stilwell: red shift of the centre of gravity of the forward and backward Hβ lines, H₂⁺ at 20 000 V | 0 | 0 | λβ²/2 = 0.005180 nm (β = 4.6163 × 10⁻³) | per voltage, to read (D13.4) |
| Fizeau: fringe shift, water at 7.059 m/s, tubes 1.487 m, 526 nm, n = 1.333 | c/n + v (the water drags the light fully): 0.4733 | as Galileo | composition (c/n + v)/(1 + v/(nc)): 0.2069 | 0.23 (D13.11) |
| Muons from Mount Washington, sea-level rate from 563 an hour, 1907 m at 0.9952 c, τ₀ = 2.19698 μs | 30.7 an hour | 30.7 | 423.5 at a constant γ = 10.218; 404.5 at the paper's effective factor 8.8 | 408 or 412 an hour (D13.6, to read) |
| Muons in the CERN ring at γ = 29.33 | 2.19698 μs | 2.19698 μs | γ τ₀ = 64.4374 μs | 64.419(58) μs and 64.368(29) μs (D13.8) |
| GPS clock, the speed's part (orbit of 26 561.75 km, unverified) | 0 | 0 | −v²/2c² × 1 day = −7.2131 μs a day | about −7 μs a day (D13.10) |
| Clocks flown east and west round the equator at 250 m/s ground speed, 44.53 h (an idealised flight, chosen) | 0 | 0 | kinematic part −263.1 ns east, +151.6 ns west | kinematic parts predicted for the real routes −184 and +96 ns; observed totals −59 ± 10 and +273 ± 7 ns with the gravitational part (D13.7) |

Electrons, Newton against Einstein, at Bertozzi's five energies (m c² = 0.51099895 MeV). Newton: v²/c² = 2K/(m c²).
Einstein: v²/c² = 1 − 1/γ², γ = 1 + K/(m c²).

| Kinetic energy | Newton, v²/c² | Einstein, v²/c² | Einstein, flight time over 8.4 m | Measured v²/c² (D13.1) |
|---|---|---|---|---|
| 0.5 MeV | 1.9570 | 0.74453 | 32.473 ns | 0.752 |
| 1.0 MeV | 3.9139 | 0.88563 | 29.774 ns | 0.828 |
| 1.5 MeV | 5.8709 | 0.93543 | 28.970 ns | 0.922 |
| 4.5 MeV | 17.613 | 0.98960 | 28.166 ns | 0.974 |
| 15 MeV | 58.709 | 0.99891 | 28.035 ns | 1.0 |

The gas at 10⁹ K, kT/(m c²) = 0.168637:

| What is observed | Maxwell–Boltzmann (Tier 12) | Maxwell–Jüttner (13b) | Measured |
|---|---|---|---|
| Fraction of electrons above c | 5.156% | 0 | (no gas measured; Cubero and colleagues' simulation settles to Jüttner's distribution, D13.17) |
| Fraction above 0.9 c | 9.057% | 0.09792% | |
| Mean kinetic energy | kT | kT (1 + 2θ)/(1 + θ) = 1.14430 kT, θ = kT/(m c²) | |
| Tier 12's thermometer, ⟨½ m v · v⟩ | kT | 0.75663 kT; ⟨p · v⟩/2 = kT exactly | |

### How the figures enter

A dataset `simulation/datasets/relativity.py`, `RELATIVITY`, holds each verified figure as `measured(label, value,
uncertainty, dimension, source)` with its `Source` (citation, table or page, URL), and a second,
`simulation/datasets/particles.py`, `PARTICLES`, the CODATA masses and MuLan's lifetime once checked. Three kinds of
figure need care:

- A limit. Michelson and Morley print a bound, "less than the twentieth part", and no standard uncertainty.
  `simulation.data` holds no such kind. Question Q7 proposes `limit(label, bound, dimension, source)` with the verdicts
  "allowed" and "excluded", a logged re-opening of A0.40; and, beside it, the readings at sixteen azimuths transcribed
  from the paper, with the amplitude of their second harmonic and its standard uncertainty computed in code from the
  scatter, where the reader can check it.
- A figure read from a graph. Bertozzi's error bars and Frisch and Smith's counts' spreads are read from the
  printed figures, and the `Source` names the figure and the reading's method.
- A prediction from a source. Hafele and Keating's gravitational terms are general relativity's, outside the
  spec. A preset adds the engine's kinematic term to the authors' gravitational prediction and compares the sum with
  the observed total; the row is labelled "gravitational part from Hafele and Keating (general relativity, outside
  the engine)".

A figure with no uncertainty is a definition and enters through `decimal()`: c = 299 792 458 m/s, e and k exactly.

## The physics, and why each law must be so

### Two principles

- The first principle is relativity. Galileo's sailor below decks (*Dialogue*, 1632; GALILEOS_SHIP, the thread's Tier 2 retrofit) finds no
  experiment that tells the ship's steady speed. The principle: the laws take one form in every frame moving steadily
  with respect to an inertial one. Tier 2 holds it for mechanics with Galileo's transformation x′ = x − vt, t′ = t
  (A1.13, A2.10).
- The speed of light is a law. Maxwell's equations give waves at c = 1/√(μ₀ ε₀) with no frame named, and 11c's grid
  carries a pulse at that speed from μ₀ and ε₀ alone. If the laws hold in every frame, c holds in every frame, whatever
  the source's motion: γ-rays from pions moving at 0.99975 c travel at c (D13.12).
- Einstein's entry (1905, its first paragraph) sets two cases side by side: a magnet moved past a conductor and a conductor moved past a magnet
  drive the same current, and Maxwell–Lorentz theory explains the first by an electric field and the second by a
  magnetic force. What is measured depends on the relative motion alone. 11b's induction presets show the two
  currents equal.

Galileo's transformation keeps the first principle for mechanics and breaks the second: the trigger. Einstein kept
both and changed the transformation.

### Three experiments fix the transformation (Robertson, 1949; Mansouri and Sexl, 1977)

Let S be a frame in which
light runs at c in every direction, and S′ an apparatus moving through it at v along x. Take the transformation linear
(a steady motion stays steady) and symmetric about the x axis, with three unknown functions of v: lengths along the
motion scaled by 1/b(v) as S sees them, lengths across it by 1/d(v), and a clock at rest in S′ advancing α(v) seconds
for each second of S. Galileo's transformation has α = b = d = 1.

- Michelson–Morley compares light's round trips along and across the motion over arms of equal length L′ in S′. In
  S the arms measure L′/b and L′/d, and the round trips take 2(L′/b)γ²/c and 2(L′/d)γ/c. Equal times in every
  orientation require b = γ d.
- Kennedy–Thorndike compares round trips over unequal arms, L₁ along and L₂ across, while the Earth's velocity
  changes through the year. The source's phase advances ν₀ α cycles per second of S, so with b = γ d the count of
  fringes is N = ν₀ α (2γ/(c d))(L₁ − L₂). A count fixed while v changes requires α γ/d = 1.
- Ives–Stilwell measures α itself: the light of moving atoms, seen forward and backward, has its centre of gravity
  moved to the red by the factor 1/α. They found 1/α = γ within their plates' accuracy (D13.4, figures to read).

Together: α = 1/γ (time dilation), d = 1, b = γ (contraction along the motion). What remains, the term in x of t′,
depends on how S′'s clocks are set; Einstein's convention (light's one-way speed taken as c each way) fixes it, and the
transformation is Lorentz's. Contraction alone (b = γ, α = d = 1) passes Michelson–Morley and fails the other two.
THREE_EXPERIMENTS_FIX_THE_TRANSFORMATION runs the three experiments under Galileo's transformation, contraction alone
and Lorentz's, side by side.

### The same transformation from the two principles

Homogeneity makes it linear; isotropy and the principle make the
inverse the same with v → −v; a flash from the common origin is a sphere of radius ct in S and ct′ in S′. These give,
for a frame moving at velocity v with γ = 1/√(1 − v²/c²),

    c t′ = γ (c t − (v · x)/c),    x′ = x + (γ²/((γ + 1) c²)) (v · x) v − γ t v,

written as vector operations with no division by |v| (the coefficient (γ − 1)/|v|² equals γ²/((γ + 1) c²)). It keeps
the interval s² = −(c Δt)² + |Δx|² between any two events, as a rotation keeps a length (Einstein 1905, §3; Susskind,
*Special Relativity and Classical Field Theory*, Lecture 1).

### The light clock

Two mirrors 1 m apart with light between them tick every 2 m/c = 6.67128 ns. Carried across its
length at v, the light runs a diagonal: (c t/2)² = (1 m)² + (v t/2)², so t = γ (2 m/c). At 0.6 c, γ = 1.25 and a tick
takes 8.33910 ns (LIGHT_CLOCK). Every clock that keeps time by physics (an atom, a muon's decay) must slow by the same
factor, or two clocks in one cabin would drift apart and tell the cabin's speed, against the principle. Muons from a
mountain top reach the sea in the numbers time dilation predicts (D13.5, D13.6), and muons in a ring live 29.33 times
their lifetime at rest (D13.8).

### Simultaneity

A flash at the middle of a train 300 m long reaches both ends after 0.500346 μs, by the train's
clocks. Seen from the ground with the train at 0.6 c, the train is 240 m long; the light meets the rear after
120 m/(1.6 c) = 0.250173 μs and the front after 120 m/(0.4 c) = 1.000692 μs. Events at one time in one frame are at
different times in another, Δt′ = γ v Δx/c², 0.750519 μs here (SIMULTANEITY_ON_A_TRAIN). The spec's A4, one universal
time (A0.1, A0.22), is the limit v Δx/c² → 0.

### The interval and causality

The interval's sign sorts every pair of events: timelike (s² < 0, so a body can travel
from one to the other), lightlike (s² = 0) or spacelike (s² > 0). A boost keeps the order of a timelike pair and can
reverse a spacelike pair's. A signal faster than light joins a spacelike pair, so in some frame it arrives before it
leaves: a signal at 2 c across 1 light-second arrives 0.5 s before it was sent, seen from a frame at 0.8 c
(Δt′ = γ(Δt − v Δx/c²) = (5/3)(0.5 s − 0.8 s); Tolman, 1917; EFFECT_BEFORE_CAUSE). Causes precede their effects in
every frame only if no signal and no force travels faster than light. The next section rests on that.

### Length contraction, and the pole in the barn

A rod's length is the distance between its ends at one moment of
the frame that measures it. The two ends' events at one moment of the ground are at different moments of the rod, so
the lengths differ: L = L₀/γ. A 20 m pole carried at 0.866025 c (γ = 2) into a 10 m barn: in the barn's frame the pole
is 10 m long and both doors can shut on it at one moment; in the pole's frame the barn is 5 m long, and the two
shuttings, simultaneous for the barn and 10 m apart, happen 57.7750 ns apart, the far door's first (BARN_AND_POLE;
Taylor and Wheeler). If the far door stays shut, the pole's front stops, and its back learns of it no sooner than light
could tell it: the pole is crushed, since no rigid pole exists.

### Velocities compose, and rapidities add

Two boosts along one line compose into one: w = (u + v)/(1 + u v/c²). With
the rapidity φ = atanh(v/c), boosts along a line add their rapidities as rotations add their angles. 0.5 c on 0.5 c is
tanh(2 × 0.549306) c = 0.8 c (BALL_THROWN_FROM_A_FAST_TRAIN), and ten boosts of 0.5 c, each from the last frame, give
tanh(5.49306) c = 0.999966 c, where Galileo's sum says 5 c (TEN_HALF_LIGHT_BOOSTS). Fizeau's water: light runs at c/n
in water at rest, and in water moving at v the composition gives (c/n + v)/(1 + v/(nc)) = c/n + v (1 − 1/n²) less a
term of order v²/(nc). The factor 1 − 1/n² = 0.43722 at n = 1.333 is Fresnel's "drag coefficient", which Fresnel drew
from an ether partly carried along and relativity draws from composition alone (Laue, 1907). Its fringe shift is
0.2069, against Fizeau's 0.23 and Michelson and Morley's measured coefficient 0.434 ± 0.02 (D13.11;
FIZEAUS_MOVING_WATER).

### Proper time, and the twins

A clock carried along a world line counts τ = ∫ √(1 − v²/c²) dt. Between two events
the unaccelerated world line has the longest proper time: the interval's triangle inequality runs backwards. A twin who
flies to a star 4 light-years away at 0.8 c and back ages 6 years while 10 pass at home (TWIN_PARADOX; Langevin, 1911).
The data: Hafele and Keating's clocks (D13.7), and the CERN ring's muons (D13.8), which circle with a proper
acceleration near 10¹⁸ g (1.1 × 10¹⁸ g for a ring of 7 m radius, the radius unverified) and still decay on the schedule
their speed alone sets. Proper time depends on the speed along the world line, and acceleration adds nothing to it
(the clock hypothesis, which the ring tests).

### Why p = γ m v (Lewis and Tolman, 1909)

Two equal balls in a glancing collision, seen from a frame that moves with
one of them: each ball's transverse velocity is the same in its own frame, but the other's clock runs slow, so its
transverse velocity is smaller by γ. With m v the transverse momenta fail to balance; with γ m v they balance in every
frame. The action gives the same: a free particle's action is −m c² times its proper time, so
L = −m c² √(1 − v²/c²) − U and p = ∂L/∂v = γ m v (Susskind, Lecture 3). Tier 10's `LagrangianSystem`, given this
kinetic term, derives the equations of motion by its own dual numbers; a test sets them beside 13b's
a = (1/(γ m))(F − ((F · v)/c²) v) (commit 15).

### Why E = γ m c²

The 4-momentum p^μ = m dx^μ/dτ = (γ m c, γ m v) has a time component, and c times it is the energy.
Its Minkowski square is the same in every frame: E² − (pc)² = (m c²)². The work–energy theorem holds as it stands,
dE/dt = F · v. At rest E = m c²; the excess, (γ − 1) m c², is the kinetic energy, ½ m v² when v ≪ c within the bound
below. Bertozzi's electrons (D13.1) show the speed levelling at c while the energy grows from 0.5 to 15 MeV.

### Mass and energy are one (spec A9 relaxed)

Einstein's second paper of 1905: a body at rest sends out two equal
flashes of total energy L in opposite directions and stays at rest. Seen from a frame moving at v, the flashes carry
γ L between them (one Doppler-shifted up, one down), and the body, its speed unchanged, has lost kinetic energy
(γ − 1) L: its mass fell by L/c² (EINSTEINS_TWO_FLASHES). Two 1 kg balls meeting head-on at 0.6 c and sticking make one
ball at rest of mass 2 × 1.25 kg = 2.5 kg: their kinetic energy became rest energy (HEAVIER_WHEN_STUCK). A box of hot
gas weighs Σ E/c² in its rest frame, its heat included. Rest mass is the same in every frame, and it does not add: a
composite's M = √((Σ E)² − |Σ p|² c²)/c² is at least Σ m.

### Nothing reaches c

A constant force F from rest gives p = F t exactly, since dp/dt = F; so
v = a₀ t/√(1 + (a₀ t/c)²) with a₀ = F/m climbs toward c without reaching it, while E = m c² √(1 + (a₀ t/c)²) grows
without bound. A rocket at 9.82022 m/s² by its own accelerometer for a year of the Earth's time reaches 0.718733 c
(Newton: 1.03372 c), 0.423960 light-years out, with 0.875495 years gone on board (ONE_G_FOR_A_YEAR). With a starting
velocity across the force the path is a catenary: the momentum across the force stays fixed, so the velocity across
it, p⊥ c²/E, falls as the energy grows. An electron entering a field of 1 MV/m at 0.9 c across it slows sideways to
0.5 c by the time it has gained 0.937850 MeV, though no force acts sideways (CATENARY_IN_A_CAPACITOR).

### Magnetism is electricity seen from a moving frame (Purcell)

A charge q moving at v beside a neutral wire that
carries a current I feels the magnetic force q v μ₀ I/(2π r) in the lab. In its own frame it is at rest and feels no
magnetic force; there the wire's ions and electrons move at different speeds, contract by different factors, and the
wire carries a line charge γ v I/c², whose electric force is γ times the lab's; a transverse force seen from the
frame where its body rests is γ times larger, and the two accounts agree. For 10 A at 1 cm and an electron at
10⁶ m/s, B = 2.0 × 10⁻⁴ T and the force is 3.2044 × 10⁻¹⁷ N in both (MAGNETISM_FROM_A_MOVING_FRAME). E and B are one
field F^μν, and a boost mixes them: E′∥ = E∥, B′∥ = B∥, E′⊥ = γ (E + v × B)⊥, B′⊥ = γ (B − v × E/c²)⊥; E · B and
E² − c² B² are the same in every frame. Where E ⊥ B and |E| < c|B|, the frame moving at E × B/B² has no electric field:
the drift 11a found "whatever the charge or the mass" is that frame's velocity. The field of a charge passing at 0.9 c
is squashed into a disc: across its motion γ = 2.29416 times Coulomb's at the same distance, along it 1 − β² = 0.19
times, a ratio γ³ = 12.0745 (HEAVISIDES_SQUASHED_FIELD, from 11c's retarded field).

### Maxwell–Jüttner

In equilibrium a state's probability is e^(−E/kT) with E = γ m c²; over the plane of momenta that
is Jüttner's distribution (1911), and it puts no particle at c. Maxwell–Boltzmann is its limit kT ≪ m c², where
E − m c² → p²/2m. In two dimensions every moment has an elementary closed form, since p dp = E dE/c²: the fraction above
an energy E₁ is ((E₁ + kT)/(m c² + kT)) e^(−(E₁ − m c²)/kT); the mean kinetic energy is kT (m c² + 2kT)/(m c² + kT);
and ⟨p · v⟩ = 2kT exactly. Tier 12's thermometer, kT = ⟨½ m v · v⟩ in two dimensions, is the limit of that last law,
and the relativistic thermometer is kT = ⟨p · v⟩/2 (Cubero and colleagues compare such thermometers, D13.17). At
10⁹ K: 0.0979% of the electrons above 0.9 c, none above c, a mean kinetic energy of 1.14430 kT, and Tier 12's
thermometer reads 0.75663 of the temperature (by numerical integration of Jüttner's distribution while this plan was
written; the notes give the closed form through the exponential integral).

### What breaks without each law

- Galileo's transformation kept: Maxwell's equations hold in one frame alone, light's speed tells the lab's motion, and
  Michelson's fringes move 0.40 (the trigger; MICHELSON_MORLEY's "what if").
- m v kept as momentum: a collision that keeps it in the lab breaks it in a frame at 0.6 c (MOMENTUM_IN_TWO_FRAMES).
- A signal faster than light: an effect before its cause, in some frame (EFFECT_BEFORE_CAUSE).
- Action at a distance kept: the third law holds in one frame and momentum jumps in another
  (ACTION_AT_A_DISTANCE_SEEN_FROM_A_TRAIN).
- Light at 10 m/s: a cyclist at 5 m/s is 13.4% shorter, a thrown ball's path bends into a catenary, a runner's watch
  lags (MR_TOMPKINS_TOWN; Gamow, 1940).
- Newton's gravity sent at c with nothing else changed: a binary star's orbit spirals outward
  (RETARDED_NEWTON_ORBIT).

## Finite propagation: no signal and no force faster than light

The owner's thread from 11c, carried through every force the engine has. Relativity forbids a signal faster than light
(causality, above), and a force that acts at once across a distance is a signal at infinite speed. Three consequences
follow.

### No rigid body

A rigid body passes a push across itself at once: Tier 4's discs (A4.5, A4.9) and Tier 7's polygons
(A7.5 to A7.10) change their whole velocity in the step of the impulse. Born (1909) called a body rigid in relativity
when each element keeps its proper distance to its neighbours. Herglotz and Noether (1910) showed that such a body has
the freedom of one point's world line and, a uniform rotation aside, no more. Ehrenfest (1909) showed that a disc at
rest cannot be set spinning that way, since its rim would contract while its radius could not. A push crosses a body at
its speed of sound, √(E/ρ) for a thin rod: about 5.05 km/s for steel (E = 200 GPa, ρ = 7850 kg/m³, typical figures,
chosen: no handbook traced). A 1 km steel rod pushed at one end moves its far end 0.198 s later; light would cross it
in 3.336 μs; Tier 7's rigid rod moves it in the same step (PUSHED_ROD, built from Tier 9's chain of masses).
Relativity asks E/ρ < c² of every material, and steel meets it with nine orders of magnitude to spare.

### Bell's spaceships (Dewan and Beran, 1959; Bell, 1976)

Two rockets start together and follow the same program of
acceleration in the launch frame, a thread tied between them. In the launch frame their distance stays L, and the
thread, moving, must contract to L/γ to stay unstrained: it stretches by γ − 1 of its length and breaks. With a thread
that breaks at 1% strain (chosen) and rockets at 9.82022 m/s² by their own accelerometers, it breaks at β = 0.140371,
after 50.09 days (BELLS_SPACESHIPS). In the rockets' frame the front rocket's clock is ahead, and it has pulled away.

### The third law needs a simultaneity, and relativity gives none

Newton's third law for two separated bodies says
the forces are equal and opposite at one moment, and a moment of one frame is a slanted slice of another's. Two 1 kg
bodies 1 light-second apart exchange an equal and opposite push of 1 N s at one moment of the lab (Tier 2's push pair,
A2.15). Seen from a frame at 0.6 c, the far body's push comes 0.75 s before the near body's, and for those 0.75 s the
total momentum differs from its value before and after by 1.25 N s (ACTION_AT_A_DISTANCE_SEEN_FROM_A_TRAIN). The law
that survives is local: energy and momentum are kept because they flow continuously through space, ∂_μ T^μν = 0, and a
force between separated bodies is carried by something between them: a field with momentum density ε₀ E × B (11c),
the stress in a rod moving at the speed of sound. At a contact, action and reaction act at one event, and there the
third law holds in every frame.

### What 13b changes for each force the engine has

| Force | Where | How it acts now | What relativity says | In a relativistic scene |
|---|---|---|---|---|
| A given acceleration (Tiers 0, 1) | `Particle1D`, `Particle` without a mass | the acceleration is given; the speed is unbounded | a coordinate acceleration held long enough passes c | read as the body's proper acceleration, so its path is hyperbolic motion (A13.27, question Q4); a speed range reaching c is refused (A13.4) |
| A named force on one body (Tier 2) | `Particle.apply_force` | F = m a | F = dp/dt | the relativistic pusher on u = γ v (A13.7) |
| A push between two bodies (Tier 2, A2.15) | the Scene's pairs | equal and opposite at one moment, at two places | equal and opposite at one moment of one frame alone | flagged as action at a distance (A13.15) |
| The uniform field, a planet's pull, gravitation (Tiers 2, 5) | `gravity`, `integrators.World` | at once (A5.1) | gravity travels at c (D13.15); naive retardation fails (D13.16); its theory is general relativity, outside the spec | kept as it is and flagged (A13.16), its error estimated at order β² + G M/(r c²) |
| Collisions of discs (Tier 4) | `tier4_momentum/collisions.py` | at once, along the line of centres, both velocities changed at one moment at centres r₁ + r₂ apart | the 4-momentum is kept; the two changes are simultaneous in the lab frame alone | collisions keep the 4-momentum (A13.9); the lab frame's privilege over the distance r₁ + r₂ is declared |
| Contacts of rigid bodies (Tiers 6, 7) | `tier7_collision/solver.py` | a push crosses the body at once | no rigid body; the push crosses at the speed of sound | admitted as the limit of an elastic body, with declared bounds (A13.14); a rim reaching c is refused |
| Friction (Tier 8) | `tier8_constraints/contact.py` | at the contact point | local, so unchanged; its heat is rest energy | the heat books into the bodies' rest masses (A13.8) |
| Joints (Tier 8) | `tier8_constraints/joints.py` | a rigid length kept at once across the joint | as a rigid body | flagged as action at a distance (A13.15) |
| Springs (Tier 9) | the spring force | a massless spring pushes both ends at once | a spring is a body, its signal crossing at its sound speed | flagged as action at a distance; Tier 9's chain of masses carries the signal at a√(k/m) |
| Coulomb's and Biot–Savart's fields (11a, 11b) | `tier11a_charge` | at once (A5.1 until 11c) | the retarded field of Liénard and Wiechert, exact | kept as 11c's limits, with 11c's bound |
| Retarded fields and the Yee grid (11c) | `tier11c_fields_that_move` | at c, Lorentz-covariant already | the charges' motion changes | charges pushed by the relativistic Boris pusher (A13.7) |
| Collisions in the hard-disc gas (Tier 12) | Tier 12's event queue | as Tier 4 | as Tier 4 | as Tier 4; the lab frame's privilege over one diameter σ is declared |

## The mathematics

### 4-vectors on Tier 1's `Vector`

An event is (ct, x) with every component in metres, so A1.4 (one dimension per
vector) holds; a 4-momentum (E/c, p) is in kg m/s; a 4-velocity (γ c, γ v) in m/s. Spacetime has one axis more than
the scene: two on Tier 0's line, three in a flat scene, four in a solid one (A1.14). Addition, subtraction and scaling
are Tier 1's: this is the spec's "generalizing Vector". The Minkowski product with signature (−, +, +, +),
a · b = −a₀ b₀ + Σ aᵢ bᵢ, takes the dot product's place, and a separation's square, its interval, can be negative,
zero or positive.

Two code-level facts decide where the product lives (question Q2):

- `Metric` in `engine/tier1_vectors/metric.py` holds norms. Its `length` returns a size at least zero and its
  `direction` divides by that size, and Tier 5's force formulation calls `metric.direction`. The Minkowski square of a
  lightlike separation is zero for two distinct events, and that of a timelike one is negative: no `Metric` can hold
  it, and a scene that chose it as its metric of space would divide by zero in its first force. The overview's
  re-opening "`MINKOWSKI` joins `metric.py`" is therefore changed, as CLAUDE.md's rule 8 asks: the product lives in
  13b's `spacetime.py`, and Tier 1's re-opening is A1.3's wording and `metric.py`'s docstring (lengths in space are the
  metric's; spacetime's interval is 13b's). The architecture test agrees: `minkowski` is a Tier 13 word, and a Tier 1
  file holding it would need a recorded exception.
- A plain `Vector` of four axes has `magnitude()` and `dot()`, the Euclidean ones, and a 4-vector given to them
  returns a number that changes from frame to frame. A13.2 refuses them on the line of the check: `FourVector(Vector)`
  overrides both to raise. Tier 1's operations build their results as `Vector(...)`, so a `FourVector` would leave an
  addition as a plain `Vector`. The re-opening `tier1: a vector's operations keep its kind` builds them as
  `type(self)(...)`, one line in each method that returns a vector.

A separation's kind is decided on the range of s²: surely below zero, timelike; surely above, spacelike; a range
holding zero is lightlike where the scene states it (a flash's own path) and undecided otherwise, and flagged (A13.3,
A0.11).

### Functions with proven ranges

sinh, cosh, tanh, asinh and atanh, from Tier 9's `exp` and `log` (A9.5). Near zero,
where e^x − e^(−x) loses digits, each is summed as its series with a proven remainder: sinh x = Σ x^(2k+1)/(2k+1)!,
whose tail after the term in x^(2n−1) is at most (|x|^(2n+1)/(2n+1)!)/(1 − x²/((2n+2)(2n+3))) for |x| < 1; and
atanh x = Σ x^(2k+1)/(2k+1), the series Tier 9's `log` already sums, whose tail is at most |x|^(2n+1)/((2n+1)(1 − x²)).
Away from zero, sinh x = (e^x − e^(−x))/2 and atanh x = ½ log((1 + x)/(1 − x)), with Tier 9's ranges carried;
asinh x = log(x + √(x² + 1)) for x ≥ 0, and odd (A13.5).

### γ without cancellation

At 10 m/s, β² = 1.1 × 10⁻¹⁵, and γ − 1 computed as 1/√(1 − β²) − 1 keeps about one
significant digit. At 0.9994 c, 1 − β² = 0.00119964 loses three of β's digits. The state of a body is therefore its
place and its proper velocity u = γ v (A13.6), from which

    γ = √(1 + u · u/c²),    v = (1/γ) u,    γ − 1 = (u · u/c²)/(γ + 1),

with no subtraction of nearly equal numbers at any speed. A speed given as v is turned into u once, with γ from
1/√((1 − β)(1 + β)) and β's range checked surely below 1 (A13.4).

### The Lorentz boost

For a frame at velocity v: c t′ = γ (c t − (v · x)/c), x′ = x + (γ²/((γ + 1) c²)) (v · x) v − γ t v
(above). As a matrix on (ct, x) with β = v/c: Λ = [[γ, −γ βᵀ], [−γ β, 𝟙 + (γ²/(γ + 1)) β βᵀ]]. Along one line,
rapidities add (`lorentz.rapidity`). Two boosts along different lines compose into a boost and a rotation (the
Thomas–Wigner rotation): `lorentz.compose` multiplies the matrices in ranges and reads the rotation's angle from the
product. Velocities compose by

    u′ = (1/(1 − u · v/c²)) [ (1/γ_v) u − v + (γ_v/((1 + γ_v) c²)) (u · v) v ],

the velocity of a body moving at u, seen from a frame moving at v.

### Dynamics

dp/dt = F with p = m u gives a = (1/(γ m))(F − ((F · v)/c²) v): along v the inertia is γ³ m, across it
γ m. The Lorentz force is dp/dt = q (E + v × B) with v = (1/γ) u.

- The relativistic Boris pusher (J. P. Boris, 1970; Birdsall and Langdon, *Plasma Physics via Computer Simulation*,
  §15-4, to check): u⁻ = uⁿ + (q dt/2m) E; rotate u⁻ about B by θ = 2 atan(q |B| dt/(2 γ̄ m)), γ̄ = √(1 + |u⁻|²/c²), to
  u⁺; uⁿ⁺¹ = u⁺ + (q dt/2m) E; x advances by (dt/γⁿ⁺¹) uⁿ⁺¹. In a uniform B with E = 0, |u| is kept to rounding and
  the phase error per step is 2 atan(θ̃/2) − θ̃ with θ̃ = q B dt/(γ m): 11a's closed form with m replaced by γ m, so
  proven. In crossed fields at relativistic speeds Boris's pusher gives a wrong drift where E + v × B = 0 (J.-L. Vay,
  *Phys. Plasmas* 15, 056701 (2008)): question Q12.
- A force can come from a potential. H = √(m² c⁴ + |p|² c²) + U(x) is separable, so the leapfrog on (x, p) is symplectic:
  p½ = p − (dt/2) ∇U(x), x′ = x + dt v(p½), p′ = p½ − (dt/2) ∇U(x′), with v(p) = (c²/E(p)) p.

### Closed forms for the calculator

- In steady motion, x = x₀ + v t, τ = t/γ.
- Under a constant force, from any starting momentum p₀, p(t) = p₀ + F t exactly. With F̂ = (1/|F|) F, p∥ = p · F̂,
  p⊥ = p₀ − (p₀ · F̂) F̂ (fixed) and E⊥ = √(m² c⁴ + |p⊥|² c²):
  - along F, x∥(t) − x∥(0) = (E(t) − E(0))/|F|;
  - across it, x⊥(t) − x⊥(0) = (c/|F|)(φ(t) − φ(0)) p⊥, with φ = asinh(c p∥/E⊥);
  - proper time, τ = (m c/|F|)(φ(t) − φ(0)).

  From rest this is hyperbolic motion, x = (c²/a₀)(√(1 + (a₀ t/c)²) − 1), τ = (c/a₀) asinh(a₀ t/c). With p⊥ ≠ 0 the
  path is a catenary: E = E⊥ cosh φ, so x∥ − x∥(0) = (E⊥/|F|)(cosh(|F| x⊥/(|p⊥| c) + φ(0)) − cosh φ(0)), measuring x⊥
  from its start along p⊥.
- In a uniform B, with E = 0, the speed is kept, and the path is a helix whose circle has radius |p⊥|/(|q| B) and angular
  frequency ω = q B/(γ m), 11a's cyclotron with m replaced by γ m; τ = t/γ.
- In crossed uniform fields, E ⊥ B, where |E| < c|B|, the frame at w = E × B/B² has E′ = 0 and B′ = (1/γ_w) B, and there
  the motion is the uniform-B helix; where |E| > c|B|, the frame at c² E × B/|E|² has no magnetic field, and there the
  force is constant. Each closed form is the frame's motion boosted back.

### Collisions

Both kinds keep P = Σ p and E = Σ E exactly (A13.9).

- When two bodies stick, the composite has M = √(E² − |P|² c²)/c² and velocity (c²/E) P (A13.8).
- When two bodies meet elastically, in the centre-of-momentum frame, at velocity (c²/E) P, each momentum keeps its size and turns;
  for discs, the components along the line of centres are reversed (Tier 4's rule, A4.5); then boost back. Tier 4's
  elastic formula is its limit.
- Restitution between 0 and 1 needs a rule for sharing the heat between the two rest masses: refused for now (A13.26,
  question Q5).

### Maxwell–Jüttner in two dimensions

f(p) d²p = (1/Z) e^(−E(p)/kT) d²p with
Z = (2π/c²) kT (m c² + kT) e^(−m c²/kT); the fraction above E₁, the mean kinetic energy and ⟨p · v⟩ as above. Starting
states are drawn in the simulation layer from a seeded `random.Random` (A0.4): the energy by inverting the tail with
Tier 9's `log`, by bisection on the monotone tail; the direction uniform.

The Newtonian bounds, proven, the overview's §7.1 with remainders. With β = v/c, γ = Σ c_n β^(2n),
c_n = binom(2n, n)/4ⁿ: c₀ = 1, c₁ = 1/2, c₂ = 3/8, c₃ = 5/16, every c_n positive and falling.

- The kinetic energy's excess, (γ − 1) m c² − ½ m v², is m c² Σ_(n≥2) c_n β^(2n), so
  (3/8) m v⁴/c² ≤ (γ − 1) m c² − ½ m v² ≤ (3/8) m v⁴/c² + (5/16) m c² β⁶/(1 − β²). At 0.1 c the error is
  3.78153 × 10⁻⁵ m c², between the bounds 3.75000 × 10⁻⁵ and 3.78157 × 10⁻⁵; at 30 km/s it is 7.51 × 10⁻⁹ of ½ m v².
- The momentum's excess obeys ½ m v β² ≤ γ m v − m v ≤ ½ m v β²/(1 − β²).
- The clock's lag obeys β²/2 ≤ 1 − 1/γ ≤ β²/(2 − β²): a body's own clock lags the scene's by at most that fraction of the time (the
  limit that A0.1, one clock for everything, is).
- In acceleration, Newton's F/m and the true a differ by (1/m)(1 − γ⁻³) F∥ + (1/m)(1 − γ⁻¹) F⊥, of size at most
  (1 − γ⁻³)|F|/m ≤ (3/2) β² |F|/m, since (1 − β²)^(3/2) ≥ 1 − (3/2) β² (Bernoulli's inequality, exponent at least 1).
- For velocities u and v along one line in one sense, w = (u + v)/(1 + u v/c²) and 0 ≤ (u + v) − w ≤ (u + v) u v/c².
  For any directions, Lorentz's u′ and Galileo's u − v differ by at most
  [|u| β_v² + β_u β_v (|u| + ½ |v|)]/(1 − β_u β_v): the difference's numerator is
  (1/γ_v − 1) u + (u · v/c²)(u − v/(1 + γ_v)), with |1/γ_v − 1| ≤ β_v² and |u − v/(1 + γ_v)| ≤ |u| + ½|v|, and its
  denominator 1 − u · v/c² is at least 1 − β_u β_v. Over 200 000 random pairs below c the difference reached 0.9995 of
  the bound.

The bound accumulates over a stretch. The calculator's acceleration is F/m, constant over its stretch. The true
(relativistic) acceleration differs from it by at most δa = (3/2) β_max² |F|/m, where β_max is the largest speed the
body's range allows over the step. So |v_true − v_calc| ≤ Σ δa dt, and |x_true − x_calc| ≤ Σ (|Δv| dt + ½ δa dt²),
added to the stretch's `phase.model` as A5.28 adds the pull's variation (the overview's §7). The bound is proven
because the calculator's acceleration does not depend on the state. For bodies stepped by the World (A5.6) there is no
stretch, and the laws' totals are widened instead, by the momentum and kinetic-energy bounds summed over the bodies.

### Proper time

Over a step a body's speed lies in a range [s_lo, s_hi], proven from the velocities at the step's ends
and the acceleration's range over the step (v(t) ∈ v₀ + [0, dt] a). 1/γ falls as the speed rises, so
dτ ∈ [dt/γ(s_hi), dt/γ(s_lo)]: a proven enclosure that needs no bound on any derivative. Its nominal value is the
trapezoid, (dt/2)(1/γ₀ + 1/γ₁), of second order. The enclosure's width per step is about dt γ β Δβ with
Δβ ≈ |a| dt/c, so over a run it shrinks in proportion to dt. Steady motion and a constant force use the closed forms.

### Events in another frame

An event's window [t₁, t₂] at place x (a range) maps to t′ = γ (t − (v · x)/c²), a range
computed from ranges. Validation is the same in every frame: if the window and the calculator's moment share a point
in the lab, both images hold that point's image, so an event validated in the lab is validated in every frame
(A13.21).

### A frame's moment, drawn

A body's recorded world line is a list of events (tᵢ, xᵢ). Its event at t′ = T solves
g(t) = γ (t − (v · x(t))/c²) − T = 0, and g rises, since dg/dt = γ (1 − (v · ẋ)/c²) > 0 while |ẋ| < c. Bisection on the
bracket of recorded steps finds the root, with the integrator's own path between steps: the bracket 11c's retarded
time uses (A13.23).

## The Scene's step in a relativistic scene

Today's step (`Scene.step`, A0.22): every body takes one step of dt on the one clock, by the World or by its own
particle; the calculator validates each body (A0.29); the watches notice events (A0.27); collisions; scheduled changes;
the laws; the record. In a relativistic scene:

1. The clock is the coordinate time of the scene's frame, the lab, and t advances by dt as now (A13.20). A step is a
   slice of constant t.
2. Each body steps by its pusher: the relativistic Boris pusher where its forces are Lorentz forces in uniform fields,
   the leapfrog on (x, p) otherwise, and a body without a mass by its proper acceleration (A13.27).
3. Each body's proper time advances by its enclosure (A13.10), or by its closed form where the calculator has one.
4. The calculator's stretch is the relativistic closed form (steady motion, a constant force, a helix in B, crossed
   fields), and validation is as now (A0.29).
5. The watches: position and velocity as now, and proper time (`watch_proper_time`); each event is recorded as (t, x)
   with its window (A13.21).
6. Collisions keep the 4-momentum (A13.9).
7. The laws: the 4-momentum, the angular momentum, and the boost charge Σ (E x/c² − p t), which says the centre of
   energy moves steadily; the flags for action at a distance (A13.15), gravitation (A13.16) and rigid bodies' declared
   bounds (A13.14).
8. The record: each body's (t, x, τ), for the spacetime diagram and the views in other frames.

In a Newtonian scene the step is the step of Tiers 0 to 12, with `limits.newtonian_bound` added to each stretch's model
error and the laws' ranges widened (A13.13, A13.19).

## Numerical methods and their declared error

| What | Method | Error declared, in this engine's terms |
|---|---|---|
| γ, γ − 1, boosts, intervals, compositions | closed forms in ranges, from the proper velocity u | proven; a boost or a speed whose β range reaches 1 is refused (A13.4) |
| sinh, cosh, tanh, asinh, atanh | series with proven tails near zero; Tier 9's `exp` and `log` away from it | proven (A13.5) |
| Steady motion, a constant force, a uniform B, crossed fields | closed forms: hyperbolic motion and the catenary, the helix, the boosted frames | proven |
| A charge in uniform E and B | the relativistic Boris pusher | proven: in a pure B, \|u\| kept to rounding and the phase error per step 2 atan(θ̃/2) − θ̃, θ̃ = q B dt/(γ m), accumulated exactly and declared in the place; in crossed fields, the run set beside the closed form of the frame where E vanishes (question Q12) |
| A charge in nonuniform fields; a force from a potential | the relativistic Boris pusher; the leapfrog on (x, p) | estimated by the half-step shadow (A5.6) |
| Proper time | the closed form where the calculator has one; otherwise the enclosure from the step's speed range, the trapezoid as its nominal value | proven, the enclosure's width over a run proportional to dt (A13.10) |
| Collisions | exact maps in ranges through the centre-of-momentum frame | proven up to rounding; the lab frame's privilege declared: the two velocity changes are simultaneous in the lab across r₁ + r₂, and their order in a frame at v differs by up to γ v (r₁ + r₂)/c² |
| A scene seen from a moving frame | bisection on each recorded world line | proven bracket, with the integrator's path between steps (A13.23) |
| A scene as seen by an observer | bisection on the retarded time, 11c's method | proven bracket (A13.24) |
| Newtonian scenes | the bounds of the mathematics, accumulated in each stretch; the laws widened | proven (A13.13) |
| Jüttner's distribution | closed forms in two dimensions | proven; a gas's histogram against them by Tier 12's χ² band, a statistical verdict |
| The relativistic gas | Tier 12's event-driven stepping with 13b's elastic collisions | each collision as above; the lab frame's privilege over one diameter σ declared |
| Gravitation in a relativistic scene | Newton's, at once | estimated at order β² + G M/(r c²), flagged (A13.16); general relativity is outside the spec |
| Rigid bodies in a relativistic scene | Tier 7's and Tier 8's solvers | declared: the contraction (1 − 1/γ) L drawn as a range on the outline; the lag L/v_s where the scene gives a sound speed, L/c as its least value otherwise; a rim speed reaching c refused (A13.14) |

Honest limits: the half-step shadow stays an estimate for nonuniform fields, as at 11a; the declared lag of a rigid
body is a lower bound on its error unless the scene gives the material's sound speed; the gravitational flag carries
an order of magnitude and no proof.

## Engine additions

`engine/tier13b_relativity/`, on the `math` module alone, importing nothing from a later tier. It uses Tier 1's
`Vector`, Tier 9's `exp` and `log`, 11a's units and charges, and 11c's `retarded.Trajectory` and `retarded_time`. Its
names may use every word up to Tier 13's (`minkowski`, `lorentz`, `relativistic`); the architecture test gains a row
reserving spacetime's own words (commit 5).

| Module | Holds | Forced by (the failing test that opens it) |
|---|---|---|
| `functions.py` | `sinh`, `cosh`, `tanh`, `asinh`, `atanh`, each with a proven range | 0.5 c on 0.5 c composes to 0.8 c through tanh(2 atanh 0.5), the result's range holding 0.8 (commit 6) |
| `spacetime.py` | `FourVector(Vector)`, refusing `magnitude` and `dot` (A13.2); `event(t, place)`; `minkowski(a, b)`; `interval(a, b)`; `separation_kind(a, b)` (A13.3) | a flash's emission and arrival have an interval agreeing with zero in two frames, where `Vector.magnitude` of their separation gives √2 c t in one and a different number in the other (commit 9) |
| `lorentz.py` | `C`; `gamma(u)`, `gamma_minus_one(u)`, `proper_velocity(v)` (A13.4, A13.5); `Boost(velocity)` with `event`, `four_vector`, `inverse`; `compose(first, second)` and its `rotation_angle`; `rapidity(v)`; `relative_velocity(of, seen_from)` (A13.11); `doppler(beta, cosine)` | `tests/test_tier11c_michelson_morley.py` passes: light's round trips along and across the motion are equal when its velocity is carried by `Boost` (commit 10) |
| `fields.py` | `transform_fields(E, B, velocity)`, `field_invariants(E, B)` (A13.12) | `tests/test_tier11c_maxwell_under_galileo.py` passes: the boosted wave's Ampère–Maxwell residual agrees with zero, its amplitude scaled by the Doppler factor 0.577350 at 0.5 c (commit 12) |
| `dynamics.py` | `RelativisticParticle(place, proper_velocity, rest_mass, charge=None)` with `velocity`, `gamma`, `momentum`, `energy`, `kinetic_energy`, `four_momentum`, `proper_time`, `apply_force`, `step(dt)` (the leapfrog), `boris_step(E, B, dt)` (A13.6, A13.7); `proper_time_step(speed_range, dt)` (A13.10); `Flash(place, direction, energy)` (A13.18) | the electron through a megavolt stays below c (trigger 1, commit 14) |
| `closed_form.py` | `SteadyMotion`, `ConstantForce` (hyperbolic motion and the catenary), `Helix`, `CrossedFields`, each with `state(t)` and `proper_time(t)` | Bertozzi's five speeds read from one stretch of the calculator; ONE_G_FOR_A_YEAR's 0.875495 years on board (commits 16 and 18) |
| `collisions.py` | `elastic(first, second, line)`, `sticking(first, second)`, `centre_of_momentum(bodies)`, `rest_mass(energy, momentum)` (A13.8, A13.9) | two 1 kg balls at 0.6 c stick into 2.5 kg, where Tier 4's sticking collision gives 2 kg (commit 23) |
| `juttner.py` | `tail_fraction(energy, rest_energy, kT)`, `mean_kinetic_energy`, `fraction_faster_than(speed, rest_energy, kT)`, `equipartition_temperature(momenta, velocities, axes)` (A13.17) | the hot gas: none faster than light, the histogram within the χ² band of Jüttner's tail (commit 24) |
| `limits.py` | `newtonian_bound(speed_range, force, mass, dt)`, `kinetic_energy_bound(mass, speed)`, `momentum_bound`, `clock_bound`, `galilean_addition_bound(u, v)`, `coulomb_bound(beta)` (A13.13) | ELECTRON_THROUGH_A_MEGAVOLT in a Newtonian scene is flagged at 0.0447 c, 0.511 mm into the field (commit 29) |
| `rigid.py` | `declared_bounds(size, speed, rim_speed, sound_speed=None)` (A13.14) | a disc spun until its rim reaches c is refused (commit 36) |
| `retarded_gravity.py` | `RetardedNewton(Field)`: Newton's pull toward the source's retarded place, a "what if" labelled so | RETARDED_NEWTON_ORBIT's binary gains angular momentum, each star pulled forward by v/c of the attraction (commit 38) |
| `assumptions.py` | A13.1 to A13.18 | commit 39 |

### Excluded, though tempting

- general relativity, the curvature of spacetime, gravity carried at c with its aberration cancelled (forbidden by the
  spec); gravitation stays Newton's and is flagged;
- spin and Thomas precession: the rotation of composed boosts is read, and no body carries a spin vector;
- accelerated frames as the scene's own frame (Rindler's coordinates); the scene's frame stays inertial (A2.10);
- the temperature of a moving body, whose transformation has competing answers in the literature; Jüttner's
  distribution is used in the gas's rest frame alone;
- a relativistic dynamics of extended bodies (Born-rigid motion, relativistic elasticity): Tier 9's chain of masses is
  the model of a body that carries a push, and Tier 7's rigid body stays within declared bounds;
- radiation reaction (11c's A11.37, with its bound);
- `normalize`: the boost is written with no unit vector, so the vector operation stays held back;
- quantum mechanics, pair creation, photons as quanta: a `Flash` is a classical pulse with a lightlike 4-momentum.

## What relativity changes across the codebase, file by file

| File, class or function | Assumption | Now | In a relativistic scene | Commit |
|---|---|---|---|---|
| `engine/tier0_kinematics_scalar/particle.py`, `Particle1D` | A0.1 (spec A4), A0.17 | a particle keeps no clock; one time for everything | unchanged code; A0.1 reads "one clock per frame; a body's own time is 13b's proper time", its lag bounded by `limits.clock_bound` | `tier0: one clock per frame, and a proper time for each body` |
| `simulation/scene.py`, `Scene.time`, `Scene.step` | A0.22 | the scene's one clock; every body steps dt | the coordinate time of the scene's frame (A13.20); `Scene.proper_time(id)`; each body's τ advanced and recorded; the pusher chosen per body | `tier0: the Scene's clock is its frame's, and each body keeps its own` |
| `simulation/scene.py`, `Occurrence`, `_Tracker`, `watch_*` | A0.27, A0.28, A0.30, A0.38 | an event is a moment with a proven window; events pair in order | an event is a point (t, x) with its window (A13.21); `watch_proper_time`; order across frames (A13.22) | `tier0: the Scene's events are points of spacetime` |
| `simulation/scene.py`, `Phase`, `Spin` | A0.32 | Tier 8 makes a stretch any closed form with `state(t)` | 13b's `SteadyMotion`, `ConstantForce`, `Helix` and `CrossedFields` join, each with `proper_time(t)` | 13b's own commit 16, on Tier 8's re-opening |
| `simulation/data.py`, `measured`, `compare` | A0.40 | a figure with a standard uncertainty | `limit(label, bound, dimension, source)`, verdicts "allowed" and "excluded" (question Q7) | `tier0: a measurement may be an upper limit` |
| `engine/tier1_vectors/vector.py`, `Vector` | A1.1, A1.11 | each operation returns a `Vector` | each operation returns `type(self)`, so a `FourVector` stays one | `tier1: a vector's operations keep its kind` |
| `engine/tier1_vectors/metric.py`, `Metric` | A1.3 (spec A3) | norms of space, Euclidean by default | unchanged code; A1.3 and the docstring: the metric measures space within one frame, and spacetime's interval is 13b's | `tier1: the metric measures space; spacetime's interval is Tier 13b's` |
| `engine/tier1_vectors/closed_form.py`, `relative_velocity` | A1.13 | Galilean, with no limit on size | kept; A1.13 reads "the limit of Lorentz's composition, its error bounded by `limits.galilean_addition_bound`" | `tier1: velocities add as the limit of Lorentz's composition` |
| `engine/tier2_dynamics/particle.py`, `Particle` | A2.1 (spec A9) | mass is conserved | kept in Newtonian scenes; in relativistic ones each body's rest mass is invariant and a composite's includes its internal energy (A13.8) | `tier2: mass is kept in Newtonian scenes` |
| the same | A2.3 | F = m a | the limit of F = dp/dt, within `limits.newtonian_bound` | `tier2: F = m a as the limit of F = dp/dt` |
| `simulation/scene.py`, the push pairs | A2.15 | equal and opposite at once, at two places | flagged as action at a distance (A13.15) | `tier2: a push between two bodies acts at a distance, flagged in a relativistic scene` |
| `engine/tier3_energy/energy.py`, `kinetic_energy` | A3.3 | ½ m v · v | the limit of (γ − 1) m c², within `limits.kinetic_energy_bound` | `tier3: kinetic energy as the limit of (γ − 1) m c²` |
| `simulation/readings.py`, `energy_ledger` | A3.5 | kinetic, potential; heat at Tier 8, field at 11c | a line for rest energy: heat and sticking collisions move energy into rest mass | `tier3: the energy account books rest energy` |
| `engine/tier4_momentum/momentum.py` | A4.1, A4.3 | m v | the limit of γ m v, within `limits.momentum_bound` | `tier4: momentum as the limit of γ m v` |
| `engine/tier4_momentum/collisions.py` | A4.5, A4.6, A4.7 | Newton's elastic and sticking collisions | 13b's `collisions` in relativistic scenes; A4.7 reads "bodies that stick lose kinetic energy to rest energy" | `tier4: collisions keep the 4-momentum in a relativistic scene` |
| `engine/tier5_gravitation/gravity.py`, `integrators.py` | A5.1 (spec A5) | at once | unchanged code; flagged in a relativistic scene (A13.16) | `tier5: gravitation stays Newton's, flagged in a relativistic scene` |
| `simulation/readings.py`, the laws registry (P6), the Symmetries table | A5.16 | energy, momentum, angular momentum, each a law | the 4-momentum as one law; the boost charge; the Lorentz-boost row of the Symmetries table, checked by transforming forces and fields | `tier5: the laws gain the 4-momentum and the boost charge` |
| `engine/tier6_rotation/body.py` | A6.5 | ω unbounded | a rim speed ω r reaching c refused in a relativistic scene, flagged in a Newtonian one | `tier6: a rim faster than light is refused in a relativistic scene` |
| `engine/tier7_collision/solver.py` | A7.5 to A7.10 | a push crosses a rigid body at once | declared bounds (A13.14) | `tier7: a rigid body in a relativistic scene declares its size over c` |
| `engine/tier8_constraints/joints.py` | A8.5 | a rigid length kept at once | flagged (A13.15) | `tier8: a joint acts at a distance, flagged in a relativistic scene` |
| Tier 9's spring | A9.1, A9.2 | a massless spring pushes both ends at once | flagged (A13.15); the chain of masses carries the push | `tier9: a massless spring acts at a distance, flagged in a relativistic scene` |
| `engine/tier10_analytical/lagrangian.py`, `LagrangianSystem` | A10.1 | L = T − U | T = m c² (1 − √(1 − q̇ · q̇/c²)) accepted, if Tier 10 holds its kinetic term quadratic (question Q11) | `tier10: a kinetic term may be any function of the velocities` |
| `engine/tier11a_charge/lorentz.py`, `boris_step` | 11a's pusher assumption | the Boris pusher | kept as the limit γ → 1 of 13b's | `tier11a: the Boris pusher as the limit of its relativistic form` |
| 11c's grid charges, `deposition.py` | 11c's | Boris | 13b's pusher; `galilean.py` stays as the trigger's record | `tier11c: charges on the grid move by the relativistic pusher` |
| Tier 12's `temperature` | Tier 12's | kT = ⟨½ m v · v⟩ in two dimensions | kT = ⟨p · v⟩/2 (A13.17) | `tier12: temperature from ⟨p · v⟩, of which ⟨m v · v⟩ is the limit` |
| Tier 12's collisions | Tier 12's | Tier 4's elastic formula | 13b's elastic collision in relativistic scenes | `tier12: the gas collides by the 4-momentum in a relativistic scene` |
| `tests/test_architecture.py` | (the layering) | row 13: `relativi\w*\|minkowski\|navier\|stokes\|fluids?` | row 13 gains `rapidit\w*\|lightlike\|timelike\|spacelike\|juttner` | `tier13b: the architecture test reserves spacetime's words` |
| `viz/` | (spectator) | plane and line views | the spacetime diagram, the frame slider, the as-seen view, units of c and MeV in `viz/formatting.py` | 13b's sandbox commits |

What stays: the Quantity arithmetic and its proven ranges (A0.5 to A0.12); SI, with c, e and k exact; the dual-number
calculus; the environment's fields with members and formulations; the calculator idiom and validation by overlapping
ranges; determinism (A8); continuity (A6); the vector space (A1) and the stated number of axes (A2); Tier 7's
separating-axis detection; Tier 8's solver within its declared bounds; Tier 9's chain, which becomes the honest model of
a body that carries a push; 11c's fields entire; and the conservation laws as consequences of symmetry, with energy and
momentum now one law. Every Newtonian preset stays, validated within its derived domain.

## Re-openings this tier forces

Each is its own commit, prefixed with the earlier tier's number and logged in that tier's notes under "Re-openings"
(CLAUDE.md, rule 5), each opened by a failing test written before the change.

| # | Earlier tier | Commit title | The failing test or check that opens it |
|---|---|---|---|
| R1 | 0 (simulation) | `tier0: a measurement may be an upper limit` | Michelson and Morley's "less than the twentieth part" cannot be entered in `simulation.data` |
| R2 | 1 | `tier1: a vector's operations keep its kind` | a `FourVector` plus a `FourVector` returns a `Vector` |
| R3 | 1 | `tier1: the metric measures space; spacetime's interval is Tier 13b's` | the wording check of `tests/test_tier1_assumptions.py` against A1.3's new statement |
| R4 | 0 | `tier0: one clock per frame, and a proper time for each body` | A0.1's statement against `limits.clock_bound` |
| R5 | 0 (simulation) | `tier0: the Scene's clock is its frame's, and each body keeps its own` | `scene.proper_time(muon)` raises `AttributeError` |
| R6 | 0 (simulation) | `tier0: the Scene's events are points of spacetime` | an event read in a frame at 0.6 c: `readings.events(scene, frame)` raises |
| R7 | 1 | `tier1: velocities add as the limit of Lorentz's composition` | BALL_THROWN_FROM_A_FAST_TRAIN's Galilean 1.0 c lies outside `relative_velocity`'s declared domain |
| R8 | 2 | `tier2: mass is kept in Newtonian scenes` | HEAVIER_WHEN_STUCK |
| R9 | 2 | `tier2: F = m a as the limit of F = dp/dt` | the electron through a megavolt |
| R10 | 2 | `tier2: a push between two bodies acts at a distance, flagged in a relativistic scene` | ACTION_AT_A_DISTANCE_SEEN_FROM_A_TRAIN's momentum jump |
| R11 | 3 | `tier3: kinetic energy as the limit of (γ − 1) m c²` | Bertozzi's 0.5 MeV electron: ½ m v² at 0.86286 c gives 0.19022 MeV |
| R12 | 3 (simulation) | `tier3: the energy account books rest energy` | HEAVIER_WHEN_STUCK's ledger loses 0.5 c² J |
| R13 | 4 | `tier4: momentum as the limit of γ m v` | MOMENTUM_IN_TWO_FRAMES |
| R14 | 4 | `tier4: collisions keep the 4-momentum in a relativistic scene` | HEAVIER_WHEN_STUCK |
| R15 | 5 | `tier5: gravitation stays Newton's, flagged in a relativistic scene` | a relativistic scene with a planet's pull raises no flag |
| R16 | 5 (simulation) | `tier5: the laws gain the 4-momentum and the boost charge` | the Laws table of HEAVIER_WHEN_STUCK reads energy BROKEN |
| R17 | 6 | `tier6: a rim faster than light is refused in a relativistic scene` | EHRENFESTS_DISC spins past c |
| R18 | 7 | `tier7: a rigid body in a relativistic scene declares its size over c` | PUSHED_ROD's rigid rod moves its far end in the step of the push |
| R19 | 8 | `tier8: a joint acts at a distance, flagged in a relativistic scene` | a pendulum seen from 0.6 c raises no flag |
| R20 | 9 | `tier9: a massless spring acts at a distance, flagged in a relativistic scene` | a spring 1 light-second long raises no flag |
| R21 | 10 | `tier10: a kinetic term may be any function of the velocities` (if needed) | the relativistic Lagrangian refused |
| R22 | 11a | `tier11a: the Boris pusher as the limit of its relativistic form` | CYCLOTRON_FALLS_OUT_OF_STEP |
| R23 | 11c | `tier11c: charges on the grid move by the relativistic pusher` | a charge on the grid driven past c |
| R24 | 12 | `tier12: temperature from ⟨p · v⟩, of which ⟨m v · v⟩ is the limit` | Tier 12's thermometer, ⟨½ m v · v⟩, reads 0.75663 of the hot gas's temperature |
| R25 | 12 | `tier12: the gas collides by the 4-momentum in a relativistic scene` | the hot gas keeps Newton's momentum and loses the 4-momentum |

R11's numbers: at Bertozzi's 0.5 MeV Einstein's speed is 0.86286 c, and ½ m v² there is ½ × 0.51099895 MeV × 0.74453 =
0.19022 MeV, 38% of the kinetic energy the electron has.

## Older models kept as limits

Each older model is derived from 13b's law, its error bounded and declared in the ranges; a preset outside its domain
is flagged at the step where the bound passes the scene's model tolerance (the overview's §7).

| Older model | Domain | Proven bound | Where it enters | A slow preset that keeps validating | The preset where it fails |
|---|---|---|---|---|---|
| Newton's second law, F = m a | β ≪ 1 | the true acceleration within (3/2) β² \|F\|/m of F/m | each stretch's `phase.model`, each step | a 1 kg ball at 20 m/s in the Earth's pull: the bound adds 2.2 × 10⁻¹⁵ of its speed, below the printed digits | ELECTRON_THROUGH_A_MEGAVOLT, flagged at 0.0447 c with a model tolerance of 10⁻³ |
| Kinetic energy ½ m v · v | β ≪ 1 | between (3/8) m v⁴/c² and that plus (5/16) m c² β⁶/(1 − β²) | the energy law's range | the Earth's orbit: 7.51 × 10⁻⁹ of ½ m v² | Bertozzi's points |
| Momentum m v | β ≪ 1 | between ½ m v β² and ½ m v β²/(1 − β²) | the momentum law's range | every Tier 4 preset | MOMENTUM_IN_TWO_FRAMES |
| One clock for everything (A0.1, spec A4) | β ≪ 1 and v Δx/c² ≪ the window | a body's clock lags by a fraction between β²/2 and β²/(2 − β²) | each body's proper-time reading | a satellite at 7.8 km/s loses 29 μs a day, read beside the scene's clock | MUON_RACE |
| Galileo's sum of velocities (A1.13) | u v ≪ c² | collinear: (u + v) u v/c²; any directions: the bound in the mathematics | `readings.relative` widened | two cars at 30 m/s: 6.0 × 10⁻¹³ m/s | BALL_THROWN_FROM_A_FAST_TRAIN, TEN_HALF_LIGHT_BOOSTS |
| Galileo's transformation of fields (11c's `galilean.py`) | β ≪ 1 | E′⊥ off by (γ − 1)\|E + v × B\|⊥, and B′ by γ \|v × E\|/c² + (γ − 1)\|B⊥\| | the fields' ranges in a moving frame | a magnet moved at 1 m/s past a ring (11b) | MAXWELL_UNDER_LORENTZ |
| Coulomb's instantaneous field of a moving charge (11a) | β ≪ 1 | relative error at most β²/(1 − β²) (across the motion γ − 1, along it β²) | the force's range | a pith ball moved by hand | HEAVISIDES_SQUASHED_FIELD |
| Tier 4's elastic and sticking collisions | β ≪ 1 | each body's momentum within `momentum_bound` before and after; the rest mass's growth ΔK/c² | the collision's ranges | billiard balls at 2 m/s: Δm/m of 2.2 × 10⁻¹⁷ | HEAVIER_WHEN_STUCK |
| Mass kept separately (A2.1, spec A9) | ΔK ≪ m c² | Δm = ΔK/c² | the ledger's rest-energy line | a car crash at 30 m/s: Δm/m = 5.0 × 10⁻¹⁵ | HEAVIER_WHEN_STUCK, EINSTEINS_TWO_FLASHES |
| Maxwell–Boltzmann (Tier 12) | kT ≪ m c² | the fraction above c, e^(−m c²/2kT); the mean kinetic energy's relative error θ/(1 + θ), θ = kT/(m c²) | the distribution's prediction | electrons at 300 K: θ = 5.06 × 10⁻⁸ | HOT_ELECTRON_GAS |
| 11a's Boris pusher | γ → 1 | the gyrofrequency off by a factor γ | the helix's phase | 11a's CYCLOTRON at 10⁶ m/s: γ − 1 = 5.6 × 10⁻⁶ | CYCLOTRON_FALLS_OUT_OF_STEP |
| A rigid body (Tiers 6 to 8) | L/v_s ≪ dt and ω r ≪ c | the lag L/v_s when the sound speed is given; L/c as its least value | the contact's declared lag | Tier 7's three boxes | PUSHED_ROD, EHRENFESTS_DISC |

The satellite's figure: β²/2 at 7.8 km/s is 3.38 × 10⁻¹⁰, 29 μs over 86 400 s. The two cars approach each other at
30 m/s each: (u + v) u v/c² = 60 × 900/c² m/s = 6.0 × 10⁻¹³ m/s.

## Assumptions to register

Ids continue the registry pattern: engine and simulation share the tier's numbers (HANDOVER, section 7).

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A13.1 | Light's speed in vacuum is c = 299 792 458 m/s, exactly, in every inertial frame and whatever its source's motion | `lorentz.C`; `spacetime.separation_kind` for a flash's path | spec A3, A4 together |
| A13.2 | A spacetime vector is a `FourVector` (ct, x), every component of one dimension; it is measured by the Minkowski product, signature (−, +, +, +); its Euclidean `magnitude` and `dot` are refused | `spacetime.FourVector.magnitude`, `.dot`; `spacetime.minkowski` | A1.3 (spec A3) |
| A13.3 | A separation's kind (timelike, lightlike, spacelike) is decided on its range; a range holding zero is undecided and flagged, unless the scene states the pair lightlike | `spacetime.separation_kind` | |
| A13.4 | Frames are related by Lorentz transformations; a boost, or a body's speed, whose β range reaches 1 is refused | `lorentz.Boost`, `lorentz.proper_velocity` | A0.11 carried |
| A13.5 | γ and γ − 1 are computed from the proper velocity with no subtraction of nearly equal numbers; sinh, cosh, tanh, asinh and atanh carry proven ranges | `lorentz.gamma`, `lorentz.gamma_minus_one`, `functions.*` | |
| A13.6 | A body's state is its place and its proper velocity u = γ v; p = m u, E = γ m c², and E² = (pc)² + (m c²)² | `dynamics.RelativisticParticle` | A2.3, A4.1 |
| A13.7 | F = dp/dt for every force; the Lorentz force q(E + v × B) holds in this form at every speed | `dynamics.RelativisticParticle.apply_force`, `.boris_step` | A2.3 |
| A13.8 | A body's rest mass is the same in every frame; a composite's rest mass is √(E² − \|P\|² c²)/c² of its parts, its internal energy included; heat books into rest mass | `collisions.rest_mass`, `collisions.sticking` | A2.1 (spec A9) |
| A13.9 | An isolated system keeps its 4-momentum; each collision keeps it exactly, the elastic one by turning the momenta in the centre-of-momentum frame | `collisions.elastic`, `collisions.sticking` | A4.3, A4.6, A4.7 |
| A13.10 | Each body carries a proper time advanced by ∫ dt/γ: exactly for steady motion and a constant force, by a proven enclosure from the step's speed range otherwise | `dynamics.proper_time_step`, `closed_form.*.proper_time` | A0.1 (spec A4) |
| A13.11 | Velocities compose by Lorentz's rule; Galileo's u − v is its limit within a proven bound | `lorentz.relative_velocity`, `limits.galilean_addition_bound` | A1.13 |
| A13.12 | E and B transform into each other under a boost; E · B and E² − c² B² are the same in every frame | `fields.transform_fields` | 11c's Galilean transformation |
| A13.13 | Newtonian mechanics is the limit β → 0: its acceleration, momentum, kinetic energy and clock differ from relativity's by the proven bounds of `limits` | `limits.newtonian_bound` and its siblings | A2.3, A3.3, A4.1, A0.1 |
| A13.14 | A rigid body is the limit of an elastic one whose sound speed would be infinite; in a relativistic scene it declares its contraction, its lag and its rim speed, and a rim reaching c is refused | `rigid.declared_bounds` | A4.5, A4.9, A7.5 to A7.10 |
| A13.15 | A force that acts at once between separated bodies (a push pair, a joint, a massless spring) is flagged in a relativistic scene: its action and reaction are simultaneous in one frame alone | `simulation.relativity.flags` (from the engine's list of such forces) | A2.15, A8.5, Tier 9's spring |
| A13.16 | Gravitation in a relativistic scene stays Newton's, at once, and is flagged; its error is estimated at order β² + G M/(r c²) | `simulation.relativity.flags` | A5.1 (spec A5) |
| A13.17 | In equilibrium in the box's frame the gas follows Jüttner's distribution e^(−E/kT); temperature is ⟨p · v⟩/(d k) in d axes | `juttner.equipartition_temperature` | Tier 12's temperature |
| A13.18 | A flash of light carries a lightlike 4-momentum (E/c, p), \|p\| = E/c, and moves at c | `dynamics.Flash` | |

Simulation:

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A13.19 | A scene chooses Newton's or Einstein's mechanics before a run; a Newtonian scene declares the Newtonian bound each step and flags a body whose model error passes the scene's model tolerance | `Scene.set_relativity`, `Scene.set_model_tolerance`, `readings.newtonian_domain` | A2.16 (chosen before a run) |
| A13.20 | The scene's clock is the coordinate time of the scene's frame; a step is a slice of constant t; each body's proper time is read, watched and recorded | `Scene.step`, `Scene.proper_time`, `Scene.watch_proper_time` | A0.22 |
| A13.21 | An event is a point (t, x) with a proven window, read in any inertial frame by transforming the window; an event validated in one frame is validated in every frame | `readings.events` | A0.28, A0.30 |
| A13.22 | Two events keep their order in every frame when their separation is surely timelike; a spacelike pair is flagged "order depends on the frame"; an undecided pair is flagged undecided | `readings.order` | A0.38 |
| A13.23 | A scene is drawn in a moving frame from its record: each body at the event where t′ is the chosen moment, by bisection; a body with no recorded event at that t′ is left out of the drawing, and the view says so | `readings.spacetime`, `readings.frame_view` | |
| A13.24 | A scene "as seen" by an observer draws each body at its retarded event, the light arriving now | `readings.as_seen` | |
| A13.25 | A "what if" speed of light, shared with 11c (A11.41), is flagged in every reading | `Scene.set_speed_of_light` | A13.1 |
| A13.26 | In a relativistic scene a collision with restitution strictly between 0 and 1 is refused until a rule shares its heat between the two rest masses (question Q5) | `Scene.set_restitution` | A7.6, A7.14 |
| A13.27 | In a relativistic scene a body without a mass reads its given acceleration as its proper acceleration (question Q4) | `Scene.set_acceleration` | A0.15 (a given acceleration, constant through a step) |

## The Scene, the sandbox's controls and views

Every choice is a Scene call and a sandbox control (the owner's directive). Calls a scene must make before a run say
so; the rest work at any moment.

| Scene call | Sandbox control | Assumption |
|---|---|---|
| `set_relativity(on)`, before a run | Environment panel, Mechanics: "Newton's" or "Einstein's" | A13.19 |
| `set_model_tolerance(fraction)` | Assumptions panel, "Newton's domain": the tolerance, and each body's model error against it | A13.13, A13.19 |
| `set_frame(velocity)`, `frame()` | View menu: "Seen from a frame moving at", a slider in units of c from −0.99 to 0.99 along a chosen direction, its rapidity and γ shown beside it | A13.21, A13.23 |
| `boost_scene(velocity)`, at the start | Scene menu: "Re-express this scene in a frame moving at …": every starting state transformed, the new frame becoming the lab | A13.4, A0.25 |
| `set_observer(place)`, `set_view_as_seen(on)` | View menu: "As seen by an observer at", the observer a draggable marker | A13.24 |
| `proper_time(object_id)`, `watch_proper_time(object_id, tau)` | Inspector, Clock: the body's proper time beside the scene's, and its lag; Watches menu: "When this body's clock reads …" | A13.10, A13.20 |
| `set_lifetime(object_id, tau)`, `survivors(object_id)` | Inspector, Lifetime: a mean life at rest; a population's survival drawn from the scene's seeded random (A0.4) and set beside e^(−τ/τ₀) | A13.20 |
| `set_rest_mass(object_id, m)`, before a run | Inspector: "Rest mass" in a relativistic scene; its growth by heat read beside it | A13.8 |
| `set_acceleration(object_id, a)` in a relativistic scene | Inspector: "Proper acceleration", for a body without a mass | A13.27 |
| `add_light_clock(name, at, length, velocity)` | Objects panel: "Add a light clock" | A13.1 |
| `add_flash(name, at, direction, energy)` | Objects panel: "Add a flash of light"; a body's menu: "Emit two flashes" | A13.18 |
| `add_event(name, t, place)`, `events(frame=None)`, `order(first, second)` | Events panel: each event with its window in the lab and in the chosen frame; each pair's order marked "kept in every frame", "depends on the frame" or "undecided" | A13.21, A13.22 |
| `set_sound_speed(object_id, speed)` | Inspector, Material: the sound speed a rigid body's declared lag uses | A13.14 |
| `set_speed_of_light(c)` | What if group, shared with 11c, flagged | A13.25 |

### Readings

- `readings.relativity(scene)`: each body's β, γ, rapidity, proper velocity, momentum, energy, kinetic energy, rest mass,
  proper time and its lag behind the scene's clock; the system's 4-momentum, rest mass and centre of energy.
- `readings.events(scene, frame)` and `readings.order(scene, first, second)`: events and their windows in any frame;
  the order of a pair, with its interval's kind.
- `readings.newtonian_domain(scene)`: each body's accumulated model error, the bound behind it, the tolerance, and the
  step at which it was flagged "outside the Newtonian domain", naming A13.13.
- `readings.spacetime(scene, frame)`: each world line as a list of events with proper-time ticks; light cones; the
  frame's axes and its lines of simultaneity.
- `readings.fields(scene, frame)`: E, B and the invariants E · B and E² − c² B² in the chosen frame.
- `readings.laws(scene)` gains the 4-momentum and the boost charge; `readings.energy_ledger(scene)` gains rest energy;
  `readings.symmetries(scene)` gains the Lorentz boost, checked by transforming forces and fields; the flags for action
  at a distance, gravitation and rigid bodies' bounds, each naming its assumption.

### Views

- The spacetime diagram is new (the V role's main work). It sets ct up and x along; in a flat scene the axis along the frame's
  velocity, the other axis projected, the choice printed on the view. Each body's world line, with proper-time ticks at
  a chosen interval; flashes as lines at 45°; light cones at selected events; events with their windows as short
  segments. The lab's axes and the chosen frame's axes (x′ at slope β, ct′ at slope 1/β), calibrated by the invariant
  hyperbolae −(ct)² + x² = ±(one unit)², and lines of simultaneity of each frame through any selected event. The frame
  slider tilts the axes live; when the line of simultaneity sweeps past one event of a spacelike pair, the pair's order
  flips in the Events panel. A world line's start is draggable, editing the body's starting velocity, and refused at a
  speed reaching c.
- The plane view in the chosen frame draws every body at the chosen moment t′, its outline contracted along the motion,
  with the contraction's range drawn for a rigid body.
- The light clock is animated beside a moving one, each tick counted on both.
- The view "As seen" draws bodies at their retarded places for the observer (Terrell's rotation).
- The graphs plot v²/c² against kinetic energy, with Bertozzi's points and their bars, Newton's line and Einstein's curve; γ
  against time; each body's proper time against the scene's; the Newtonian model error against time with the tolerance
  line; a muon population's survival against the lab's time and against its proper time.
- Dark text on white, as every view.

## Presets

Each preset is built by the Scene's public calls alone. Every number below is computed from this plan's formulas, with
c exact, the CODATA masses (D13.14) and MuLan's lifetime (D13.9); each explainer quotes its run's own numbers.

### The acceptance scenarios

The spec's Tier 13b asks for time dilation, length contraction and relativistic momentum and energy, "each with its own
closed-form acceptance scenario against known results (e.g. a fast-moving unstable particle's measured decay time
matches the time-dilation formula)". The triggers, made to pass, join them.

| Key | Scene | What it shows, with the numbers to check |
|---|---|---|
| MUONS_IN_A_STORAGE_RING | muons at γ = 29.33 (D13.8) circling in a uniform B of 1.476 T on a radius of 7 m (chosen: the ring's own radius unverified), each with MuLan's mean life at rest | the spec's scenario: a proper-time watch at τ₀ = 2.1969803 μs fires at the lab moment γ τ₀ = 64.4374 μs; the survivors fall as e^(−t/64.4374 μs). Evidence: 64.419(58) μs (μ⁺) lies 0.32 σ away, 64.368(29) μs (μ⁻) 2.4 σ away: both agree; the verdict waits for γ's stated uncertainty |
| ELECTRONS_AT_THE_ULTIMATE_SPEED | electrons accelerated from rest to 0.5, 1.0, 1.5, 4.5 and 15 MeV, then timed over 8.4 m (D13.1) | trigger 1 made to pass: flight times 32.473, 29.774, 28.970, 28.166 and 28.035 ns; v²/c² 0.74453 to 0.99891 beside Bertozzi's points; Newton's run, beside it, passes c at 0.255499 MeV |
| MICHELSON_MORLEY | an interferometer of 11 m arms (2 × 10⁷ wavelengths) moving at 10⁻⁴ c, turned through 90° | trigger 2 made to pass: round trips equal along and across, fringe shift 0, against the limit "under 0.02" (D13.2); the "what if" Galileo moves the fringes 0.40, excluded |
| MAXWELL_UNDER_LORENTZ | 11c's plane wave boosted to 0.5 c | the Ampère–Maxwell residual agrees with zero; the wave runs at c in the new frame, its amplitude and frequency times the Doppler factor 0.577350 |
| HOT_ELECTRON_GAS | Tier 12's hard-disc gas of electrons at 10⁹ K, collisions keeping the 4-momentum | Tier 12's trigger made to pass: no electron at c; 0.0979% above 0.9 c against Maxwell–Boltzmann's 9.06%; mean kinetic energy 1.14430 kT; kT from ⟨p · v⟩/2 agreeing with the gas's temperature, where Tier 12's ⟨½ m v · v⟩ reads 0.75663 kT |
| MOUNT_WASHINGTON_MUONS | Frisch and Smith's muons (D13.6): 563 an hour at the summit, at 0.9952 c, falling 1907 m | length contraction: in the muon's frame the mountain is 186.6 m tall; time dilation in the ground's: 6.3917 μs of flight are 0.62551 μs of the muon's. Predicted at sea level: 423.5 an hour at constant speed, 404.5 at the paper's effective factor 8.8; Newton's 30.7; measured 408 or 412 (to read). The muons' slowing in the air enters as a constant force once the paper's energy loss is read, its closed form the hyperbolic motion of a constant force |
| HEAVIER_WHEN_STUCK | two 1 kg balls at ±0.6 c meet head-on and stick | E² − (pc)² = (m c²)²: the composite is at rest with M = 2.5 kg; the ledger moves 0.5 c² J = 4.49378 × 10¹⁶ J from kinetic energy to rest energy; Tier 4's sticking collision, beside it, gives 2 kg and loses that energy |

### Inventive scenarios

| Key | One line, with its numbers |
|---|---|
| TWIN_PARADOX | A twin flies to a star 4 light-years away at 0.8 c and back: 10 years at home, 6 on board. Each sends a signal a year by their own clock; the traveller's arrive every 3 years on the way out (Doppler factor √(1.8/0.2) = 3) and three to the year on the way back: 6 in all. The home twin's 10 reach the traveller one on the way out and nine on the way back. |
| LIGHT_CLOCK | Two light clocks of 1 m, one at rest and one at 0.6 c: 6.67128 ns and 8.33910 ns a tick, the light's diagonal drawn. |
| SIMULTANEITY_ON_A_TRAIN | A flash at the middle of a 300 m train at 0.6 c: both ends lit at 0.500346 μs in the train; on the ground the rear at 0.250173 μs and the front at 1.000692 μs, 0.750519 μs apart. |
| BARN_AND_POLE | A 20 m pole at 0.866025 c and a 10 m barn: both doors shut on it at once in the barn's frame; in the pole's frame the barn is 5 m long and the far door shuts 57.7750 ns before the near one. With the far door kept shut, the pole's front stops and the crush travels back through it at the speed of sound. |
| BALL_THROWN_FROM_A_FAST_TRAIN | A ball thrown forward at 0.5 c from a train at 0.5 c moves at 0.8 c; Galileo's 1.0 c beside it, flagged outside its domain. |
| TEN_HALF_LIGHT_BOOSTS | A rocket boosts by 0.5 c ten times, each from its last frame: rapidities add to 5.49306, its speed is 0.999966 c; Galileo says 5 c. |
| ELECTRON_THROUGH_A_MEGAVOLT | The same electron in a Newtonian scene and a relativistic one: Newton's leaves the 1 m field at 1.97836 c, Einstein's at 0.941079 c. With a model tolerance of 10⁻³, Newton's is flagged at 0.0447 c, 0.511 mm in, 76.23 ps after the start; it passes c at 0.2555 m. |
| CATENARY_IN_A_CAPACITOR | An electron enters a 1 MV/m field at 0.9 c across it: its path is a catenary, and its sideways speed falls to 0.5 c by the time it has gained 0.937850 MeV, with no sideways force. |
| CYCLOTRON_FALLS_OUT_OF_STEP | 11a's cyclotron driven at qB/m: at 20 MeV the proton turns 2.13% slower (γ = 1.021316), falls behind the voltage's phase and stops gaining energy; a frequency that falls with γ keeps it in step (the synchrocyclotron). |
| MAGNETISM_FROM_A_MOVING_FRAME | Purcell's wire with 10 A, an electron at 10⁶ m/s at 1 cm: 3.2044 × 10⁻¹⁷ N, magnetic in the lab and electric in the electron's frame, the two agreeing after the force's transformation. |
| HEAVISIDES_SQUASHED_FIELD | The field of a charge passing at 0.9 c, from 11c's retarded field: across its motion 2.29416 times Coulomb's, along it 0.19 times; equal within ranges to the boosted Coulomb field. |
| MR_TOMPKINS_TOWN | A "what if": c = 10 m/s. A cyclist at 5 m/s is 13.4% shorter, a ball thrown sideways in the Earth's pull falls along a catenary with its sideways speed shrinking, a runner's watch lags (Gamow, 1940). |
| ONE_G_FOR_A_YEAR | A rocket at 9.82022 m/s² by its own accelerometer for a year: 0.718733 c (Newton: 1.03372 c), 0.423960 light-years, 0.875495 years on board. |
| BELLS_SPACESHIPS | Two rockets on the same program, a thread between them that breaks at 1% strain (chosen): it breaks at β = 0.140371 after 50.09 days, though their distance in the launch frame never changed. |
| PUSHED_ROD | A 1 km steel rod as Tier 9's chain of 100 masses, sound speed 5.05 km/s (chosen figures): pushed at one end, its far end moves 0.198 s later; light would take 3.336 μs; Tier 7's rigid rod moves it in the same step, flagged. |
| EHRENFESTS_DISC | A 0.5 m disc spun up by a steady torque: the rim's contraction 1 − 1/γ grows; the spin is refused at 5.99585 × 10⁸ rad/s, where the rim would reach c. |
| ACTION_AT_A_DISTANCE_SEEN_FROM_A_TRAIN | Two 1 kg bodies 1 light-second apart get a push pair of 1 N s at one moment of the lab; from a frame at 0.6 c the far push comes 0.75 s first, and for 0.75 s the total momentum is off by 1.25 N s: the Laws table reads BROKEN and names A13.15. |
| EFFECT_BEFORE_CAUSE | A "what if": a signal at 2 c across 1 light-second; from a frame at 0.8 c it arrives 0.5 s before it is sent. |
| EINSTEINS_TWO_FLASHES | A 1 kg body emits two flashes of 4.49378 × 10¹⁵ J each (0.1 c² J in all, chosen): it stays at rest and weighs 0.9 kg; from a frame at 0.6 c the flashes carry 1.25 times the energy, and the body's kinetic energy falls by exactly the difference. |
| MOMENTUM_IN_TWO_FRAMES | 1 kg at 0.6 c hits 1 kg at rest and sticks: a composite of 2.12132 kg at c/3. γ m v reads 0.75 kg c before and after in both frames; m v reads 0.6 kg c before and 0.667 kg c after. |
| FIZEAUS_MOVING_WATER | Fizeau's tubes (1.487 m, water at 7.059 m/s, 526 nm): composition gives 0.2069 fringe, a fully dragged ether 0.4733; Fizeau saw 0.23 (D13.11). |
| THREE_EXPERIMENTS_FIX_THE_TRANSFORMATION | Michelson–Morley, Kennedy–Thorndike and Ives–Stilwell run under Galileo's transformation, contraction alone and Lorentz's: only Lorentz's passes all three. |
| CANAL_RAYS | Ives and Stilwell's H₂⁺ at 20 000 V: the forward and backward Hβ lines shifted ∓2.2441 nm, their centre moved to the red by 0.005180 nm; set beside their measured shifts once read (D13.4). |
| AROUND_THE_WORLD_CLOCKS | Clocks flown round the equator at 250 m/s ground speed (chosen): the kinematic part −263.1 ns eastward and +151.6 ns westward; beside Hafele and Keating's −184 and +96 ns for their routes, and their observed −59 ± 10 and +273 ± 7 ns with the gravitational part labelled as theirs (D13.7). |
| GPS_CLOCK | A clock on a GPS orbit (3873.83 m/s, from the unverified 26 561.75 km) loses 7.2131 μs a day to its speed; Ashby's 7 μs (D13.10). |
| TERRELL_ROTATION | A cube passing at 0.9 c, seen from far away across its path, appears turned by asin 0.9 = 64.158° with its contraction hidden; the frame view, beside it, shows the contracted cube (Terrell, 1959; Penrose, 1959). |
| RETARDED_NEWTON_ORBIT | A "what if": two stars of one solar mass each, 1 AU apart, each pulled toward the other's retarded place. The other's retarded place lags behind it, so each star is pulled forward along its motion by v/c of the attraction, and the orbit's angular momentum grows on a time scale of c d²/(G m) = 1602 years; with a "what if" c the spiral is seen in seconds. Gravity does travel at c (D13.15), and in general relativity velocity-dependent terms cancel this aberration (D13.16). |
| MUON_RACE | The classroom version (chosen numbers): a muon made 15 km up at 0.9994 c (γ = 28.8718) takes 50.0647 μs of the ground's time and 1.73403 μs of its own, surviving with probability 45.42%; without dilation it would cover 658.2 m in a mean life and survive with probability 1.27 × 10⁻¹⁰; in its frame the air is 519.5 m thick. |
| CAUSALITY_KEEPS_ITS_ORDER | Two events joined by a thrown ball and two joined by nothing: the slider reverses the second pair and leaves the first in its order at every speed. |
| MOMENTUM_OF_BETA_RAYS | Once D13.13 is read: Rogers, McReynolds and Rogers's three β groups, momentum against speed, beside γ m v and m v. |

## The lesson: a chapter of the book

The owner asks for the lesson as a chapter of a rigorous, illustrated, interactive book. `docs/tier_notes/tier13b.md`
is that chapter, in STYLE.md's structure: the story, then each law's why, what if and numbers, then the reference
material. Every figure is made from a run by a script in `tools/` and saved in the repo (assets are local files);
every figure links its preset (`[Name](preset:KEY)`) so the reader opens it in the sandbox and moves the slider; every
number is read from a run (`tools/run_preset.py`).

| § | Section | Figures (each from a run) | The reader does |
|---|---|---|---|
| 1 | The story: electrons that will not pass light, and an ether wind that never blew | Bertozzi's v²/c² against energy with Newton's line; Michelson's interferometer and its expected and observed fringes | opens ELECTRONS_AT_THE_ULTIMATE_SPEED and MICHELSON_MORLEY |
| 2 | Two principles | Galileo's cabin; Einstein's magnet and coil | runs 11b's magnet and coil |
| 3 | What three experiments force | the table of three transformations against three experiments | switches the transformation in THREE_EXPERIMENTS_FIX_THE_TRANSFORMATION |
| 4 | The light clock, and the muons | the diagonal; the CERN ring's survival curve against lab time and proper time | changes the clock's speed; watches a muon's proper time |
| 5 | Simultaneity | the train in two frames; the Minkowski diagram with its lines of simultaneity | sweeps the frame slider |
| 6 | The Lorentz transformation and the interval | the invariant hyperbolae; a boost as a hyperbolic rotation | drags an event and reads its interval in two frames |
| 7 | Causality and the light cone | cones; the reversed spacelike pair | runs EFFECT_BEFORE_CAUSE |
| 8 | Lengths: the pole in the barn, and what is seen | both frames of the barn; Terrell's turned cube | slides between the frames |
| 9 | Composition, rapidities and Fizeau's water | ten boosts on the rapidity line; Fizeau's apparatus | adds boosts |
| 10 | Proper time: the twins, the clocks round the world, GPS | the twins' world lines and their signals | changes the trip's speed |
| 11 | Momentum and energy | Lewis and Tolman's collision in two frames; the action's p = ∂L/∂v | runs MOMENTUM_IN_TWO_FRAMES |
| 12 | E = m c² | the two flashes in two frames; the 2.5 kg ball | runs EINSTEINS_TWO_FLASHES, HEAVIER_WHEN_STUCK |
| 13 | Nothing reaches c | hyperbolic motion and the catenary; one g for a year | changes the force |
| 14 | No rigid body | the pushed rod's wave; Bell's thread; Ehrenfest's rim | pushes the rod |
| 15 | The third law, and every force of the engine | the push pair in two frames; the table of forces | runs ACTION_AT_A_DISTANCE_SEEN_FROM_A_TRAIN |
| 16 | One field: Purcell's wire, Heaviside's disc, the drift's frame | the wire in two frames; the squashed field | changes the charge's speed |
| 17 | Heat at relativistic speeds | Jüttner's and Maxwell–Boltzmann's tails; two thermometers | heats the gas |
| 18 | Newton as the limit | each older preset's model error against its tolerance | runs ELECTRON_THROUGH_A_MEGAVOLT both ways |
| 19 | Reference | the assumptions table; measured results; what was left out; departures from the spec; the trigger to leave; concept to code; literature | |

Each section closes with "Try" exercises whose answers the walkthrough works. Why it must be so in each section is
the thought experiment of this plan's physics section; what if is its listed preset; the numbers are the run's.

The walkthrough, `docs/walkthrough/tier13b.md`: preset by preset, every number worked by hand beside the sandbox's,
ending on the tier's limit, GPS_CLOCK beside the trigger to leave.

The guide page, `docs/guide/pages/tier13b_spacetime.html`, "The interval every frame agrees on", for the hardest
parts: Robertson's three experiments worked as a table; the boost as a hyperbolic rotation, with a frame slider on the
diagram; rapidities; the constant force's closed form derived, the catenary drawn; the proper-time enclosure illustrated
step by step; the Newtonian bounds proven from the series of γ with their remainders, worked at 0.1 c.

### Literature

† marks what was checked while this plan was written (by search); the rest is checked when the notes
are written.

- L. Susskind, *Special Relativity and Classical Field Theory* (Stanford Continuing Studies, 2012, full video):
  Lecture 1, the Lorentz transformation †; 2, adding velocities and proper time †; 3, relativistic laws of motion and
  E = m c² †; 6, the Lorentz force law †; 8, Maxwell's equations † (the overview's confirmations). The book with
  A. Friedman (Basic Books, 2017), Lectures 1 to 3 and 6.
- A. Einstein, "Zur Elektrodynamik bewegter Körper", *Ann. Phys.* 17, 891–921 (1905), §§1 to 4 (simultaneity, the
  transformation) and §10 (the electron's dynamics); "Ist die Trägheit eines Körpers von seinem Energieinhalt
  abhängig?", *Ann. Phys.* 18, 639–641 (1905).
- E. F. Taylor and J. A. Wheeler, *Spacetime Physics*, 2nd ed. (W. H. Freeman, 1992): the interval, the twins, the
  pole and barn, momenergy, collisions (chapter numbers to confirm).
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. I ch. 15 to 17; Vol. II ch. 13-6,
  25 and 26. E. M. Purcell and D. J. Morin, *Electricity and Magnetism*, 3rd ed., ch. 5. D. J. Griffiths, *Introduction
  to Electrodynamics*, 4th ed., ch. 12. A. P. French, *Special Relativity* (MIT Introductory Physics Series, 1968). MIT
  8.033 lecture notes (notes only, as the spec records); MIT 8.20, *Introduction to Special Relativity* (IAP 2021), to
  confirm.
- The transformation from data: H. P. Robertson, "Postulate versus observation in the special theory of relativity",
  *Rev. Mod. Phys.* 21, 378 (1949); R. Mansouri and R. U. Sexl, *Gen. Rel. Grav.* 8, 497 (1977) (to verify).
- Rigidity and finite propagation: M. Born, *Ann. Phys.* 30, 1 (1909); P. Ehrenfest, *Phys. Z.* 10, 918 (1909);
  G. Herglotz, *Ann. Phys.* 31, 393 (1910); F. Noether, *Ann. Phys.* 31, 919 (1910); E. Dewan and M. Beran, *Am. J.
  Phys.* 27, 517 (1959); J. S. Bell, "How to teach special relativity", *Prog. Sci. Culture* 1 (1976), reprinted in
  *Speakable and Unspeakable in Quantum Mechanics* (1987), ch. 9; R. C. Tolman, *The Theory of the Relativity of
  Motion* (1917) (volumes and pages from memory, to check).
- Momentum, energy, mass: G. N. Lewis and R. C. Tolman, *Phil. Mag.* 18, 510 (1909); M. von Laue, *Ann. Phys.* 23, 989
  (1907) (Fizeau's coefficient); P. Langevin, *Scientia* 10, 31 (1911) (the twins); J. Terrell, *Phys. Rev.* 116, 1041
  (1959); R. Penrose, *Proc. Camb. Phil. Soc.* 55, 137 (1959); G. Gamow, *Mr Tompkins in Wonderland* (1940).
- Statistical mechanics: F. Jüttner, *Ann. Phys.* 339, 856 (1911); D. Cubero et al. (2007) †.
- Numerical methods: J. P. Boris (1970); C. K. Birdsall and A. B. Langdon, *Plasma Physics via Computer Simulation*
  (1991), §15-4; J.-L. Vay (2008).
- Gravity's speed: S. Carlip (2000) †; B. P. Abbott et al. (2017) †; N. Ashby (2003) †.
- The data: the register D13.1 to D13.19.

## Commits, in order

Each commit starts from a failing test written before the code and carries CLAUDE.md's message. Roles as in the
overview: the engine (E), the simulation (S), the sandbox (V), the presets (P), the notes, walkthrough and guide (D),
and the data (R). A re-opening of an earlier tier is its own commit (R1 to R25 above), placed before the commit that
needs it.

| # | Role | Commit title | The failing test or the check that opens it |
|---|---|---|---|
| 1 | R | `tier13b: the relativity dataset, each figure traced to its source` | `simulation/datasets/relativity.py` and `particles.py`; a test that every figure has a `Source` with its page, table or figure. D13.1's flight times and bars, D13.3, D13.6's counts and heights, D13.12, D13.13, D13.14 and D13.18 are traced first (question Q9); what cannot be traced stays out, and the notes say so |
| 2 | S | `tier0: a measurement may be an upper limit` (R1, question Q7) | Michelson and Morley's "less than the twentieth part" cannot be entered |
| 3 | E | `tier12: an electron pushed past the speed of light, the spec's trigger` | a strict expected failure, if Tier 12's last commit has not added it (question Q10) |
| 4 | E | `tier11c: an interferometer turned through a right angle, under Galileo's rule` | a strict expected failure, if 11c's last commit has not added it |
| 5 | E | `tier13b: the architecture test reserves spacetime's words` | a name `rapidity` in a Tier 1 file passes the test today; the sub-tier order (13, "b") from 11a's re-opening checked |
| 6 | E | `tier13b: sinh, cosh, tanh, asinh and atanh with proven ranges` | 0.5 c on 0.5 c composes to 0.8 c through tanh(2 atanh 0.5) |
| 7 | E | `tier1: a vector's operations keep its kind` (R2) | a `FourVector` plus a `FourVector` returns a `Vector` |
| 8 | E | `tier1: the metric measures space; spacetime's interval is Tier 13b's` (R3) | A1.3's wording test |
| 9 | E | `tier13b: events, 4-vectors and the Minkowski interval` | a flash's interval agrees with zero in two frames; `FourVector.magnitude` raises (A13.2) |
| 10 | E | `tier13b: the Lorentz boost, rapidities and the composition of velocities` | `tests/test_tier11c_michelson_morley.py` passes; its expected-failure marker is removed in this commit |
| 11 | E | `tier1: velocities add as the limit of Lorentz's composition` (R7) | Galileo's 1.0 c for the ball on the train lies outside `relative_velocity`'s declared domain |
| 12 | E | `tier13b: electric and magnetic fields seen from a moving frame` | `tests/test_tier11c_maxwell_under_galileo.py` passes, marker removed; the invariants agree in two frames |
| 13 | E | `tier2: F = m a as the limit of F = dp/dt` (R9) | A2.3's wording against `limits.newtonian_bound` |
| 14 | E | `tier13b: the relativistic particle, its proper velocity and its pushers` | trigger 1 (commit 3) passes, marker removed; the Boris phase error in a pure B equals 2 atan(θ̃/2) − θ̃ |
| 15 | E | `tier10: a kinetic term may be any function of the velocities` (R21, question Q11), then `tier13b: the action's equations of motion agree with dp/dt = F` | Tier 10's accelerations from L = −m c² √(1 − v²/c²) − U beside 13b's |
| 16 | E | `tier13b: closed forms for steady motion, a constant force, a helix and crossed fields` | Bertozzi's five speeds from one stretch; the catenary's 0.937850 MeV; the crossed fields' drift |
| 17 | E | `tier0: one clock per frame, and a proper time for each body` (R4) | A0.1's statement against `limits.clock_bound` |
| 18 | E | `tier13b: proper time, exact or in a proven enclosure` | ONE_G_FOR_A_YEAR's 0.875495 years; the enclosure's width halves with the step |
| 19 | E | `tier3: kinetic energy as the limit of (γ − 1) m c²` (R11) | ½ m v² at Bertozzi's 0.5 MeV point gives 0.19022 MeV |
| 20 | E | `tier4: momentum as the limit of γ m v` (R13) | MOMENTUM_IN_TWO_FRAMES's m v |
| 21 | E | `tier2: mass is kept in Newtonian scenes` (R8) | A2.1's wording |
| 22 | E | `tier4: collisions keep the 4-momentum in a relativistic scene` (R14) | A4.6 and A4.7's wording |
| 23 | E | `tier13b: collisions that keep the 4-momentum` | two balls at ±0.6 c stick into 2.5 kg |
| 24 | E | `tier13b: Jüttner's distribution and the relativistic thermometer` | the closed forms against numerical integration; ⟨p · v⟩/2 = kT |
| 25 | E | `tier12: temperature from ⟨p · v⟩, of which ⟨m v · v⟩ is the limit` (R24) | Tier 12's thermometer reads 0.75663 kT at 10⁹ K |
| 26 | E | `tier12: the gas collides by the 4-momentum in a relativistic scene` (R25) | `tests/test_tier12_hot_electron_gas.py` passes, marker removed |
| 27 | E | `tier11a: the Boris pusher as the limit of its relativistic form` (R22) | CYCLOTRON_FALLS_OUT_OF_STEP's 2.13% |
| 28 | E | `tier11c: charges on the grid move by the relativistic pusher` (R23) | a charge on the grid driven past c |
| 29 | E | `tier13b: the Newtonian bounds, declared in every Newtonian scene` | ELECTRON_THROUGH_A_MEGAVOLT flagged at 0.0447 c; the bounds' worked values at 0.1 c |
| 30 | E | `tier5: gravitation stays Newton's, flagged in a relativistic scene` (R15) | a relativistic scene with a planet's pull raises no flag |
| 31 | E | `tier2: a push between two bodies acts at a distance, flagged in a relativistic scene` (R10) | the push pair's momentum jump of 1.25 N s |
| 32 | E | `tier8: a joint acts at a distance, flagged in a relativistic scene` (R19) | a pendulum seen from 0.6 c raises no flag |
| 33 | E | `tier9: a massless spring acts at a distance, flagged in a relativistic scene` (R20) | a spring 1 light-second long raises no flag |
| 34 | E | `tier6: a rim faster than light is refused in a relativistic scene` (R17) | EHRENFESTS_DISC spins past 5.99585 × 10⁸ rad/s |
| 35 | E | `tier7: a rigid body in a relativistic scene declares its size over c` (R18) | PUSHED_ROD's rigid rod moves its far end in the step of the push, with no declared lag |
| 36 | E | `tier13b: a rigid body's declared bounds` | the contraction, the lag and the rim speed declared |
| 37 | E | `tier13b: a flash of light, and mass carried off as energy` | EINSTEINS_TWO_FLASHES: the body weighs 0.9 kg after |
| 38 | E | `tier13b: Newton's gravity sent at the speed of light, a what if` | RETARDED_NEWTON_ORBIT's binary gains angular momentum, each star pulled forward by v/c of the attraction |
| 39 | E | `tier13b: the engine's assumptions A13.1 to A13.18` | `tests/test_tier13b_assumptions.py`, in the form of `tests/test_tier5_assumptions.py`, finds each enforcer citing its id |
| 40 | S | `tier0: the Scene's clock is its frame's, and each body keeps its own` (R5) | `scene.proper_time(muon)` raises `AttributeError` |
| 41 | S | `tier0: the Scene's events are points of spacetime` (R6) | `readings.events(scene, frame)` raises |
| 42 | S | `tier3: the energy account books rest energy` (R12) | HEAVIER_WHEN_STUCK's ledger loses 0.5 c² J |
| 43 | S | `tier5: the laws gain the 4-momentum and the boost charge` (R16) | HEAVIER_WHEN_STUCK's Laws table reads energy BROKEN |
| 44 | S | `tier13b: relativistic scenes: mechanics, frames, proper time, flashes and light clocks` | each call of the Scene table, with A13.19 to A13.27 and the readings |
| 45 | V | `tier13b: the spacetime diagram and the frame slider` | `tools/screenshot.py sandbox` on TWIN_PARADOX and BARN_AND_POLE |
| 46 | V | `tier13b: the plane view in a moving frame, and the view as seen` | the same on TERRELL_ROTATION and BARN_AND_POLE |
| 47 | P | `tier13b: the acceptance presets` | the seven, each explainer's numbers read from runs (`tools/run_preset.py`) |
| 48 | P | `tier13b: …`, two or three inventive presets a commit | each with its explainer and evidence rows |
| 49 | D | `tier13b: the notes`, `tier13b: the walkthrough`, `tier13b: a guide to the interval every frame agrees on`, the README's status and the window's title | `tests/test_tier13b_notes.py`; `tools/style.py scan` |
| 50 | D | `tier13b: a GPS clock gains 38 μs a day, the spec's edge` (question Q13) | a strict expected failure: the trigger to leave |

## Risks

1. Run time. A boost in Quantities is a 4 × 4 matrix on a 4-vector, 16 multiplications and 12 additions, about
   45 μs at the overview's 2.03 μs a multiplication and 1.13 μs an addition (P10). Drawing 400 gas discs in a moving
   frame needs a bisection per disc of some 20 boosts: about 0.4 s a frame, too slow for a live slider. Mitigation: the
   view is a spectator, so it draws from plain floats, labelled nominal, and the readings keep their Quantities.
2. Memory. The record of every body at every step: a 10 000-step run of 400 discs is 4 × 10⁶ events of four
   numbers, 128 MB in arrays of doubles. Mitigation: record every k-th step with the integrator's polynomial between,
   which the bisection needs (question Q8).
3. Unverified data. D13.1's flight times, D13.3, D13.6's sea-level count and heights, D13.12 to D13.14 and D13.18.
   Until commit 1 traces them, the presets that would use them run on labelled figures, and no verdict is printed.
4. Bertozzi's 1 MeV point lies 0.058 below Einstein's v²/c². If the paper's bars do not cover it, the lesson says
   so and reports the paper's own account of its energies.
5. The Newtonian bound in every older scene widens ranges at about the fifteenth digit; tests that pin a range's
   radius are re-read, and explainers are regenerated where a printed digit moves (question Q1).
6. Flags crowding the Laws table. A relativistic scene with gravitation, joints and springs raises three flags;
   the table groups them under "acts at a distance" with one line each.
7. Tier 10's kinetic term may hold a quadratic form only; R21 is then needed (question Q11).
8. Crossed fields at relativistic speeds drift wrongly under Boris's pusher (question Q12).
9. The architecture test's sub-tier order comes from 11a's re-opening; if 11a's regular expression differs, 13b's
   package is invisible to the test until commit 5 checks it.
10. 11c's grid seen from a moving frame needs the grid's history: a 200 × 200 grid's three fields are about 1 MB a
    step. Frame views of grid fields are limited to the one-dimensional grid and to stored snapshots (question Q8).

## Decisions for the owner

| Id | Question | Recommendation |
|---|---|---|
| Q1 | Declare the Newtonian bound in every Newtonian scene, or only in scenes past a speed (the draft's 10⁻⁴ c) | every scene with a body that has a mass: rigour, at one multiplication a body a step, its effect below the printed digits at everyday speeds |
| Q2 | The Minkowski product in 13b's `spacetime.py`, where the overview put `MINKOWSKI` in Tier 1's `metric.py` | 13b's own module: `Metric` holds norms, its `direction` divides by a length the interval makes zero for light, and `minkowski` is a Tier 13 word; Tier 1's re-opening is A1.3's wording (rule 8: the boundary moves, said here) |
| Q3 | `FourVector(Vector)`, refusing the Euclidean `magnitude` and `dot`, with Tier 1's operations returning `type(self)` | accept: A13.2 enforced on the line of the check |
| Q4 | A body without a mass in a relativistic scene: its given acceleration read as its proper acceleration | accept: an accelerometer's reading is the physical meaning, and the calculator's closed form is hyperbolic motion |
| Q5 | Restitution strictly between 0 and 1 in a relativistic scene | refuse until a rule shares the heat between the two rest masses; Tier 12's heat capacities could supply one later |
| Q6 | Rigid bodies in a relativistic scene: admit with declared bounds, or refuse a contact whose lag exceeds a step (the draft) | admit with the contraction, the lag and the rim speed declared; refuse a rim reaching c |
| Q7 | `simulation.data.limit` for a bound, and Michelson and Morley's readings transcribed with σ computed from their scatter | both |
| Q8 | Views in other frames limited to recorded scenes, recording every k-th step with the path between; grid fields in other frames for the one-dimensional grid only | accept, k chosen so a preset's record stays under 50 MB |
| Q9 | Who traces the data no search reached: Bertozzi's figure, Frisch and Smith's tables, Kennedy and Thorndike's arms, Alväger's k, Rogers's β groups, CODATA's entries, Cockcroft and Walton | an agent with access to the AJP, Phys. Rev., Nature, Science and JOSA archives, before commit 1 |
| Q10 | The spec's own trigger, an electron pushed past c, added in Tier 12's last commit beside Tier 12's hot gas | accept: it is the spec's wording, and it sets the trigger against Bertozzi |
| Q11 | Tier 10's kinetic term generalised, and the relativistic Lagrangian as a cross-check of dp/dt = F | accept, if Tier 10's `kinetic` holds quadratic forms alone |
| Q12 | Boris's or Vay's pusher in crossed fields | Vay's where E and B are both present, checked against the closed form of the frame where E vanishes; Boris's elsewhere |
| Q13 | The GPS clock's gain of 38 μs a day as a strict expected failure beyond the spec's scope | keep it: the spec forbids opening general relativity, and the test records where 13b ends |
| Q14 | The model tolerance's default | 10⁻³ of the speed, chosen per scene |
| Q15 | Units in relativistic scenes: speeds as fractions of c, energies in MeV, beside SI | accept, in `viz/formatting.py` (P7) |

## The trigger to leave

`tests/test_tier13b_gps_clock.py::test_a_gps_clock_gains_38_microseconds_a_day`. A clock on a circular orbit of
26 561.75 km about Tier 5's Earth (G M from DATA.md's IERS 2010 figure), compared with a clock at rest on the
equator. 13b knows the speed's part alone: the orbiting clock loses v²/(2c²) of each day, 7.2131 μs, against a clock at
rest in the Earth-centred frame. The clocks gain about 38 μs a day (D13.10). The difference, about 45 μs a day, is the
clock's height in the Earth's potential: G M (1/R − 1/r)/c² of a day is 45.65 μs with R the equatorial radius, the
weak-field term of general relativity (Ashby's 45.7 uses the geoid). The spec forbids general relativity "until their
own future trigger"; this test is that trigger, written and kept as a strict expected failure (question Q13), and the
flag on gravitation in every relativistic scene (A13.16) points to it. Mercury's perihelion, 43″ a century beyond
Newton's planets (Le Verrier, 1859; Newcomb, 1882; DATA.md names it), is the second, once traced.
