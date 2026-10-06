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

**Trigger 1, the spec's: a particle pushed past c.** The spec ends Tier 12 with "a charged particle accelerated by a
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

**Trigger 1, in Tier 12's form: the hot gas.**
`tests/test_tier12_hot_electron_gas.py::test_no_electron_in_a_hot_gas_moves_faster_than_light` (Tier 12's plan,
commit 10). An electron gas at 10⁹ K: Tier 12's two-dimensional Maxwell–Boltzmann distribution puts a fraction
e^(−m c²/2kT) = e^(−5.92990 × 10⁹ K/(2 × 10⁹ K)) = 5.156% of the electrons above c. The test asserts none, and fails.

**Trigger 2, Maxwell's: the wave under Galileo.**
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
| D13.1 | Electrons of kinetic energy 0.5, 1.0 and 1.5 MeV (a Van de Graaff generator) and 4.5 and 15 MeV (a linear accelerator), timed over a flight path of 8.4 m; v²/c² = 0.752, 0.828, 0.922, 0.974 and 1.0; the kinetic energy checked by calorimetry, the heat in an aluminium target divided by the electrons counted from the charge it collected. Flight times 3.23, 3.08, 2.92, 2.84 and 2.80 × 10⁻⁸ s | W. Bertozzi, "Speed and kinetic energy of relativistic electrons", *Am. J. Phys.* 32(7), 551–555 (1964), doi 10.1119/1.1970770; the film *The Ultimate Speed* (Educational Services Inc., 1962) | error bars in the paper's figure, to read | the paper, its pages, the energies, the 8.4 m, the method and the five v²/c², from search summaries; the flight times are **unverified** (from memory; they agree with the v²/c² to the printed digits); the calorimetric figure is to read | ELECTRONS_AT_THE_ULTIMATE_SPEED; trigger 1 |
| D13.2 | A light path of about 11 m, "2 × 10⁷ wave-lengths of yellow light", so "the displacement to be expected was 0.4 fringe"; "the actual displacement was certainly less than the twentieth part of this, and probably less than the fortieth part" | A. A. Michelson and E. W. Morley, "On the relative motion of the Earth and the luminiferous ether", *Am. J. Sci.* (3rd series) 34(203), 333–345 (November 1887) | an upper limit (question Q7); the readings at sixteen azimuths, noon and evening, printed in the paper, to transcribe | the journal, volume, pages, the 11 m, the 2 × 10⁷, the 0.4 and both quoted limits, from search summaries | MICHELSON_MORLEY; trigger 2; THREE_EXPERIMENTS_FIX_THE_TRANSFORMATION |
| D13.3 | An interferometer with arms of unequal length, watched for months while the Earth's velocity changed: no significant shift | R. J. Kennedy and E. M. Thorndike, "Experimental establishment of the relativity of time", *Phys. Rev.* 42, 400–418 (1932), doi 10.1103/PhysRev.42.400 | to read | the paper and its null result, from search summaries; the arms' difference (16 cm is quoted by some summaries, a path difference of 31.8 cm by another) and the velocity bound the authors draw are **unverified** | THREE_EXPERIMENTS_FIX_THE_TRANSFORMATION |
| D13.4 | The Hβ line (486.1 nm) of hydrogen canal rays from H₂⁺ and H₃⁺ ions accelerated through about 6700 to 20 755 V, seen forward and backward at once: the centre of gravity of the two Doppler-shifted lines moves to the red by λβ²/2 | H. E. Ives and G. R. Stilwell, "An experimental study of the rate of a moving atomic clock", *J. Opt. Soc. Am.* 28(7), 215–226 (1938) | per voltage, in the paper's table, to read | the paper, the ions, the line, the voltages' range and the method, from search summaries; the measured shifts are to read | CANAL_RAYS; THREE_EXPERIMENTS_FIX_THE_TRANSFORMATION |
| D13.5 | Mesotrons (muons) counted at Denver and at Echo Lake, about thirty miles west and higher; the softer group decays about three times faster than the more penetrating one; proper lifetime (2.4 ± 0.3) × 10⁻⁶ s | B. Rossi and D. B. Hall, "Variation of the rate of decay of mesotrons with momentum", *Phys. Rev.* 59, 223–228 (1941) | ± 0.3 μs | the paper, the two sites, the factor of three and the lifetime, from search summaries; the sites' altitudes (1616 m and 3240 m) are **unverified** | the lesson's history |
| D13.6 | Muons of 0.9950 to 0.9954 c counted on Mount Washington, 563 an hour over six runs, and at sea level in Cambridge, Massachusetts; about 27 an hour expected at sea level without time dilation; observed dilation factor 8.8 ± 0.8, against the effective factor 8.4 ± 2 calculated for the detection's geometry and the muons' slowing in the air | D. H. Frisch and J. H. Smith, "Measurement of the relativistic time dilation using μ-mesons", *Am. J. Phys.* 31, 342–355 (1963) | 8.8 ± 0.8; 8.4 ± 2; the counts' uncertainties to read | the paper, the speeds, the 563, the 27 and both factors, from search summaries. The sea-level count is given as 408 an hour by one summary and 412 by another; the height of the summit above the lower station as 1907 m by one and 1917 m above sea level by another: **unverified** until read | MOUNT_WASHINGTON_MUONS |
| D13.7 | Caesium clocks flown round the world on airliners in October 1971. Predicted gain over the ground clocks at the Naval Observatory: eastward −40 ± 23 ns, westward +275 ± 21 ns, of which the gravitational part 144 and 179 ns and the kinematic part −184 and +96 ns. Observed: −59 ± 10 ns and +273 ± 7 ns | J. C. Hafele and R. E. Keating, "Around-the-world atomic clocks: predicted relativistic time gains" and "…: observed relativistic time gains", *Science* 177, 166–168 and 168–170 (1972) | as printed; the parts' own uncertainties to read | the totals, the parts and the flights, from search summaries | AROUND_THE_WORLD_CLOCKS |
| D13.8 | Muons stored in a ring at γ = 29.33: mean lives τ⁺ = 64.419(58) μs and τ⁻ = 64.368(29) μs; the time dilation factor agrees with experiment to a fractional 2 × 10⁻³ at 95% confidence; assuming special relativity, τ₀⁻ = 2.1948(10) μs | J. Bailey, K. Borer, F. Combley, H. Drumm, F. Krienen, F. Lange, E. Picasso, W. von Ruden, F. J. M. Farley, J. H. Field, W. Flegel and P. M. Hattersley, "Measurements of relativistic time dilatation for positive and negative muons in a circular orbit", *Nature* 268, 301–305 (1977) | as printed | the figures, from search summaries; the author list from memory, to check; the ring's size and momentum (14 m, 3.094 GeV/c) are **unverified** | MUONS_IN_A_STORAGE_RING |
| D13.9 | Positive muon's mean life at rest 2 196 980.3(2.2) ps | MuLan collaboration (D. M. Webber et al.), "Detailed report of the MuLan measurement of the positive muon lifetime and determination of the Fermi constant", *Phys. Rev. D* 87, 052003 (2013) | 2.2 ps | the figure and the journal, from search summaries | every muon preset |
| D13.10 | A GPS satellite's clock loses about 7 μs a day by its speed and gains about 45 μs a day by its height in the Earth's potential, about 38 μs a day in all; before launch its frequency is set to 10.22999999543 MHz, below the nominal 10.23 MHz | N. Ashby, "Relativity in the Global Positioning System", *Living Rev. Relativity* 6, 1 (2003); the frequency also from *GPS World*, "Inside the box: GPS and relativity" | none printed in the summaries | the three rates and the frequency, from search summaries; the orbit's semi-major axis 26 561.75 km, used below, is **unverified** | GPS_CLOCK; the trigger to leave |
| D13.11 | Water at 7.059 m/s in two tubes of 1.487 m, light of 526 nm: the fringes moved 0.23 when the flow reversed; repeated in 1886 with the drag coefficient found 0.434 ± 0.02 | H. Fizeau, *Comptes Rendus* 33, 349–355 (1851); A. A. Michelson and E. W. Morley, "Influence of motion of the medium on the velocity of light", *Am. J. Sci.* 31, 377–386 (1886) | 1886: ± 0.02; 1851: to read | the figures, from search summaries (K. Brown's *MathPages*, "Fresnel's drag coefficient and dispersion"); the two papers' volumes and pages are from memory, to check | FIZEAUS_MOVING_WATER |
| D13.12 | γ-rays from neutral pions moving at 0.99975 c, timed over a known path: their speed is c whatever the source's; in c′ = c + k v, k = (−3 ± 13) × 10⁻⁵ | T. Alväger, F. J. M. Farley, J. Kjellman and I. Wallin, "Test of the second postulate of special relativity in the GeV region", *Phys. Lett.* 12, 260 (1964) | ± 13 × 10⁻⁵ | the paper, the pions' speed and the method, from search summaries; the value of k is **unverified** | the lesson: the second postulate |
| D13.13 | Momentum and speed of three groups of β-particles from radium B, each measured, against γ m v | M. M. Rogers, A. W. McReynolds and F. T. Rogers Jr., "A determination of the masses and velocities of three radium B beta-particles: the relativistic mass of the electron", *Phys. Rev.* 57, 379 (1940) | to read | the paper exists; its figures are to read | MOMENTUM_OF_BETA_RAYS, once read |
| D13.14 | m_e c² = 0.51099895000(15) MeV; m_μ c² = 105.6583755(23) MeV; m_p c² = 938.27208816(29) MeV; c, e and k exact | CODATA 2018: E. Tiesinga, P. J. Mohr, D. B. Newell and B. N. Taylor, *Rev. Mod. Phys.* 93, 025010 (2021) | as printed | **unverified** in this session (from memory); CODATA 2018 is the source DATA.md already uses for G | every preset with a particle |
| D13.15 | GRB 170817A arrived 1.74 ± 0.05 s after the gravitational wave GW170817; the speed of gravity differs from c by between −3 × 10⁻¹⁵ and +7 × 10⁻¹⁶ of c | B. P. Abbott et al. (LIGO, Virgo, Fermi GBM and INTEGRAL), *Astrophys. J. Lett.* 848, L13 (2017) | as printed | from search summaries | the lesson: gravity travels at c; A13.16 |
| D13.16 | Without aberration, Newton's gravity would need to travel faster than 2 × 10¹⁰ c; in general relativity aberration is cancelled by velocity-dependent terms | S. Carlip, "Aberration and the speed of gravity", *Phys. Lett. A* 267, 81–87 (2000) | (a theory) | from search summaries | RETARDED_NEWTON_ORBIT |
| D13.17 | One-dimensional molecular dynamics of a relativistic gas settles to Jüttner's distribution | D. Cubero, J. Casado-Pascual, J. Dunkel, P. Talkner and P. Hänggi, "Thermal equilibrium and statistical thermometers in special relativity", *Phys. Rev. Lett.* 99, 170601 (2007) | (a simulation) | from search summaries | HOT_ELECTRON_GAS |
| D13.18 | Lithium-7 struck by protons splits into two α-particles carrying about 17 MeV, the mass lost times c²; a direct test of E = m c² from γ-ray wavelengths and ion masses to about 4 × 10⁻⁷ | J. D. Cockcroft and E. T. S. Walton, *Proc. R. Soc. A* 137, 229 (1932); S. Rainville et al., "A direct test of E = mc²", *Nature* 438, 1096 (2005) | to read | **unverified** (from memory; the search budget ran out) | the lesson on A9, once read |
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

### How the figures enter

A dataset `simulation/datasets/relativity.py`, `RELATIVITY`, holds each verified figure as `measured(label, value,
uncertainty, dimension, source)` with its `Source` (citation, table or page, URL), and a second,
`simulation/datasets/particles.py`, `PARTICLES`, the CODATA masses and MuLan's lifetime once checked. Three kinds of
figure need care:

- **A limit.** Michelson and Morley print a bound, "less than the twentieth part", and no standard uncertainty.
  `simulation.data` holds no such kind. Question Q7 proposes `limit(label, bound, dimension, source)` with the verdicts
  "allowed" and "excluded", a logged re-opening of A0.40; and, beside it, the readings at sixteen azimuths transcribed
  from the paper, with the amplitude of their second harmonic and its standard uncertainty computed in code from the
  scatter, where the reader can check it.
- **A figure read from a graph.** Bertozzi's error bars and Frisch and Smith's counts' spreads are read from the
  printed figures, and the `Source` names the figure and the reading's method.
- **A prediction from a source.** Hafele and Keating's gravitational terms are general relativity's, outside the
  spec. A preset adds the engine's kinematic term to the authors' gravitational prediction and compares the sum with
  the observed total; the row is labelled "gravitational part from Hafele and Keating (general relativity, outside
  the engine)".

A figure with no uncertainty is a definition and enters through `decimal()`: c = 299 792 458 m/s, e and k exactly.
