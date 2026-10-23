# Plan: a mission end to end, Apollo 11 from the pad to the Pacific

The owner's notes of 2026-10-09, item 14 (`docs/plans/owner_notes_2026-10-08.md`): a mission end to end, fully accurate
with the system's real responses, from the launch at the Earth's surface through the parking orbit, translunar
injection, lunar orbit and the return to the Earth, in whatever combination and length is chosen; Apollo 11 against
its records by preference. Written on 2026-10-09 against `main` at a84fbafc (Tiers 0 to 13b in code), and read again against `main` with the Euler
escape flag A5.32 merged. The sections follow
`docs/plans/tier13b.md`: the stages against what was measured, a register of measured data, the physics each stage
needs and the tier that owns it, the numerical methods, the re-openings, the assumptions, the Scene and its views,
the presets, the commits, risks and decisions. No code is written by this plan.

Three records carry the flight, each read for this plan on 2026-10-09 and kept as a scratch copy of the PDF's text
layer:

- S1. Saturn Flight Evaluation Working Group, *Saturn V Launch Vehicle Flight Evaluation Report, AS-506, Apollo 11
  Mission*, MPR-SAT-FE-69-9, George C. Marshall Space Flight Center, 20 September 1969
  (https://ibiblio.org/apollo/Documents/lvfea-AS506-Apollo11.pdf). The launch vehicle from ignition to the S-IVB's
  flyby: Tables 4-1 to 4-5 (trajectory events), 7-1 and 7-2 (S-IVB performance), 10-5 and 10-6 (guidance against
  the trajectory), 20-9 (mass history), Appendix A (the day's atmosphere). Its text layer is an OCR of a poor scan;
  every digit below was checked against a second statement of it in the same report or in S3, and the digits that
  have no second statement are listed in `docs/sources/TO_READ.md`.
- S2. Mission Evaluation Team, *Apollo 11 Mission Report*, MSC-00171 (NASA TM X-62633), Manned Spacecraft Center,
  November 1969 (https://www.nasa.gov/wp-content/uploads/static/apollo50th/pdf/A11_MissionReport.pdf; NTRS
  19700008096). The spacecraft: Tables 7-II to 7-VII (maneuvers, pericynthion and free-return conditions, entry),
  section 7.4 (the maneuvers' analysis), Table 5-II (descent orbit insertion residuals). The report's "miles" are
  nautical miles.
- S3. R. W. Orloff, *Apollo by the Numbers: A Statistical Reference*, NASA SP-2000-4029 (2000; 2004 printing,
  https://www.nasa.gov/wp-content/uploads/2023/04/sp-4029.pdf). The Apollo 11 chapter: the ascent, Earth orbit,
  translunar, lunar orbit and transearth tables (pp. 98 to 102 of the printing), the timeline, the ground ignition
  weights, and the entry and splashdown table. Its figures are those of S1 and S2, collected; where it and its
  sources differ, both are listed.

A fourth source is the NASA trajectory data itself: JPL's Horizons system (https://ssd.jpl.nasa.gov/api/horizons.api),
queried on 2026-10-09, gives the Moon, the Earth and the Sun from DE441 for July 1969, and the Apollo 11 S-IVB as
object -399110, "a reconstruction of the Apollo 11 S-IVB stage Earth departure trajectory developed by Daniel R. Adamo
under contract to NASA in 2012", spanning 1969-07-17 16:40 to 1969-07-28 00:06 UTC. The background text of that
Horizons record lists event times that disagree with S3 by up to twelve hours (its lunar landing at 08:17:40 on
20 July, where S3 gives 20:17:39 GMT); the plan takes its states and leaves its event list aside.

## In one paragraph

Apollo 11 left Pad 39A at 13:32:00 GMT on 16 July 1969 with a mass of 2 938 315 kg and splashed down at 13.30° N,
169.15° W at 16:50:35 GMT on 24 July, 195 h 18 min 35 s later. Between those two moments the engine already holds
most of the physics the flight obeyed: Newton's gravitation among many bodies (Tier 5's World and LongRun), the
Earth's and the Moon's real G M (A5.2, A5.43), DE441's planets from Horizons (`simulation/datasets/horizons.py`),
an oblate planet's moments from its J₂ (Tier 6's `InertiaTensor.oblate`, A6.19), the gradient as a named operator
(`engine/tier5_gravitation/calculus.py`), turning axes (Tier 6's `frames.py`, Tier 10's `turning`), RK4 and
Störmer–Verlet on a system (Tier 10). Five capabilities are missing: a body that burns its own mass (Tier 4), the
atmosphere's pull on a moving body, drag and lift in air whose density changes with height (Tiers 3 and 5), a
scene centred on a turning planet (Tiers 5 and 6), the Moon and the Sun as pulling bodies placed by an ephemeris
together with the Earth's and the Moon's oblateness (Tiers 5 and 6), and guidance, a control law that steers the
thrust (a new Scene component). Each enters as a logged re-opening of its tier, its assumption relaxed in the code
that enforces it. The presets are built smallest first: a descent orbit about a point-mass Moon, which the engine can
run today, then a coast past the Moon from Horizons' own states, a free return, a lunar orbit, a burn, the launch to
orbit, the entry, and at the end the mission whole. The records give twenty-odd numbers to meet, and two of them
are expected to fail with the simpler model and to teach why: the dynamic pressure at Max Q, which the US Standard
Atmosphere 1976 puts 12% under the record because a Florida July is warmer than the standard's year-round
mid-latitude air, and the lunar orbit's slow change of shape, which a point-mass Moon cannot give and which the
Moon's mass concentrations made.

## The stages, against what was measured

### What exists on `main`

Searched on 2026-10-09 (`grep -rliE` over `engine/` and `simulation/` for rocket, thrust, variable mass, drag,
atmosphere, the Earth's turning, J2, N-body, patched conics and guidance).

| Capability | Where | What it does today | What the mission lacks |
|---|---|---|---|
| A thrust as a named force | `simulation/presets/tier2.py`, `model_rocket` (MODEL_ROCKET); `scene.set_force`, `scene.schedule_force` (`simulation/scene.py`) | a 50 N force on a body of fixed mass, switched off at 2 s | the force's link to a burning mass, its dependence on the ambient pressure, its direction set by a law |
| A body's mass | `scene.set_mass` (`simulation/scene.py`, line 1413), A2.1 in `engine/tier2_dynamics/assumptions.py`, A2.16 | chosen before a run; a change during it is refused ("never changes during it (A2.1)") | a mass that falls as propellant leaves, and a stage dropped |
| Rocket's work and energy | `simulation/presets/tier3.py`, `rocket_work`; the test `test_a_model_rockets_thrust_and_weight_together_do_the_work_its_kinetic` | the work of a constant thrust on a fixed mass | the exhaust's share of the energy |
| Tsiolkovsky's equation | named in `docs/tier_notes/tier4.md`, "Where it holds" | a sentence: the impulse law for rocket and exhaust together gives it | the derivation and a run |
| Linear drag −b v | `scene.set_drag` (A9.3), `engine/tier9_oscillation/stepping.py` | a damper on a body | a drag that grows as v², in air whose density falls with height |
| Stokes's drag | `scene.set_stokes_drag` (A11.88) | a drop in a gas | the same |
| Quadratic drag as a bound | `simulation/presets/bounce_drag.py`, Morrison's correlation | bounds a ball's rebound in still air at one density | a drag force in the Scene |
| An atmosphere | none in `engine/`; densities of materials in `simulation/datasets/density.py`; Tier 12's gases | the gas laws in a box | a column of air in hydrostatic balance |
| A planet's pull | `scene.set_planet("earth" or "moon")`, `engine/tier5_gravitation/fields.py`, `PlanetField` (A5.27, A5.28) | G M / r² toward a centre placed straight below the origin, y the height | a scene whose origin is the planet's centre, for an orbit of the whole planet |
| The Earth's turning | `scene.set_planet(..., turning=True, latitude=...)` (A5.30); `engine/tier10_analytical/frames.py`, `on_turning_planet`; `engine/tier6_rotation/frames.py`, `forces` | turns Tier 10's systems on the ground (Foucault, the eastward fall); a body of the World under a turning planet is refused at the step | the ground, the launch pad and the air carried round in an inertial frame, the World's bodies allowed |
| Sidereal rates | `engine/tier5_gravitation/units.py`, `SIDEREAL_RATES` (IERS 2010) | the Earth's 7.292115 × 10⁻⁵ rad/s | the Earth's orientation on a date (its rotation angle) |
| J₂ | `engine/tier6_rotation/space.py`, `InertiaTensor.oblate` (A6.19); `simulation/datasets/earth_shape.py` (IERS 2010: J₂ = 1.0826359 × 10⁻³, σ 1 × 10⁻¹⁰) | an oblate planet's moments of inertia, its precession under rings | the pull of an oblate planet on a satellite |
| N bodies | `scene.set_gravitation` (A5.8); `engine/tier5_gravitation/integrators.py` (`World`); `engine/tier5_gravitation/long_run.py` (`LongRun`, binary64 floats, A5.29) | Halley's comet among the planets, Neptune, the Trojans | geocentric bodies; a spacecraft among them |
| An ephemeris | `simulation/datasets/horizons.py`; `simulation/datasets/files/horizons/` | DE441 barycentric states of the Sun and the planets, the Earth and the Moon as one barycentre (Horizons 3), for 1682 to 1850 | the Moon (301) and the Earth (399) apart, in 1969; the S-IVB (-399110) |
| The gradient | `engine/tier5_gravitation/calculus.py`, `gradient`, `partial` (dual numbers) | ∇ of a scalar field | used on the oblate potential |
| A step's turn | `engine/tier5_gravitation/integrators.py`, `pull_rate`, `unproven_orbit`, `TURN_LIMIT = 0.379` (A5.32) | bounds the step of a body about one point mass, flags an unbound or near-radial orbit | a reading for a thrusting body and for a pull that is no point mass |
| Higher-order steps | `engine/tier10_analytical/integrators.py`, `rk4`, `stormer_verlet`, `implicit_midpoint` | step a Lagrangian system | the mission's bodies, if Tier 10's RK4 is chosen (see the numerical methods) |
| A shoot for one element | A5.31 (Halley's semi-major axis chosen to meet 1607, secant steps) | one unknown met by runs | aiming a burn at a target |
| exp and log with proven ranges | `engine/tier9_oscillation/functions.py`; `engine/tier0_kinematics_scalar/rate_law.py`, `exp` | e^u and ln x as ranges | the barometric law and Tsiolkovsky's logarithm |
| Patched conics, a sphere of influence, a Hohmann transfer, guidance | none | | each, below |

### What nature did: the register of measured data

The register's ids are DM.n. "GET" is the ground elapsed time from range zero, 13:32:00 GMT on 16 July 1969 (S3,
"Ascent Phase"). The units the sources print are kept beside the SI values: 1 ft = 0.3048 m and 1 nmi = 1852 m,
both exact by definition (international agreement of 1959; the nautical mile since 1929); 1 lbm = 0.45359237 kg,
exact. Altitudes in S1 and S3's Earth tables are geodetic heights; S3's apogee and perigee are "based upon a
spherical Earth with a radius of 3,443.934 n mi" (6 378 165.8 m).

The σ column follows `docs/guides/data.md` and `docs/plans/decisions.md`, decisions 1 and 2. None of the three records
prints a standard uncertainty for a trajectory figure. Where two independent estimates of the same figure exist
(the best estimate trajectory against the launch vehicle digital computer's own reckoning, S1 Tables 10-5 and 10-6;
the recovery ship against the onboard guidance, S2 Table 7-VII), the Type B uncertainty is read from their
difference d as a rectangular half-width: σ = |d|/√3, labelled "spread of two estimates", optimistic since two
estimates are few. Where neither exists, the figure is used with caution (the owner's note of 2026-10-09, item 17):
its σ is read from the last printed digit as a stated maximum, a = half a unit, σ = a/√3, labelled "printed digits,
a lower bound on the true σ", and every verdict resting on it names that basis; the σ the record did not print stays in
`docs/sources/TO_READ.md` to be traced. "Stated" in the table marks these figures. Predicted dispersions printed by the sources (a
"predicted 3-sigma limit") are a σ of the prediction, the model side of a comparison, and are used as such.

| Id | Figure | Printed | SI | σ and its basis | Source |
|---|---|---|---|---|---|
| DM.1 | Range zero | 13:32:00 GMT, 16 July 1969 | | definition of GET | S3, Ascent Phase |
| DM.2 | Liftoff (pad) place, geocentric | 28.4470° N, −80.6041° E | | stated | S3, Ascent table, "Liftoff" row |
| DM.3 | Liftoff space-fixed speed, the pad carried by the Earth's turning | 1 340.7 ft/s | 408.65 m/s | stated | S3, Ascent table |
| DM.4 | Mass at ground ignition (GET −6.4 s) | 6 477 875 lbm | 2 938 315 kg | stated; S1 Table 20-9 gives the same, 0.50% the bound on the whole history's deviation from prediction (S1 §20.1) | S3, Ground Ignition Weights; S1 Table 20-9 |
| DM.5 | Flight azimuth after the roll | 72.058° E of N, roll 13.2 s to 31.1 s | | stated | S1 summary; S3 |
| DM.6 | Mach 1 | GET 66.3 s, 7.8 km (4.236 nmi), Earth-fixed 1 054.1 ft/s | 321.29 m/s | stated | S1 Table 4-1; S3 |
| DM.7 | Maximum dynamic pressure | GET 83.0 s, 735.2 lbf/ft² (3.52 N/cm²), 13.6 km (7.326 nmi), Earth-fixed 1 653.4 ft/s | 35.20 kPa; 503.96 m/s | stated; predicted 724.7 lbf/ft² at 81.3 s | S1 Table 4-1; S3 |
| DM.8 | S-IC centre engine cutoff | GET 135.20 s (commanded) | | stated | S1 §5.1; S3 |
| DM.9 | S-IC outboard engine cutoff | GET 161.63 s; 66.1 km (35.701 nmi); space-fixed 9 068.6 ft/s; flight-path angle 19.114° | 2 764.1 m/s | the time's prediction: 3σ ±3.74 s (σ 1.25 s, a prediction's dispersion) | S1 §5.1, Table 4-2; S3 |
| DM.10 | Maximum acceleration, each burn | S-IC 38.61 m/s² (3.94 g) at 161.7 s; S-II 17.84 m/s² at 460.70 s; S-IVB first 6.73 m/s² at 699.41 s; S-IVB second 14.23 m/s² at 10 203.11 s | | stated | S1 Table 4-1 |
| DM.11 | S-II outboard engine cutoff | GET 548.22 s; 187.3 km (101.142 nmi); space-fixed 22 690.8 ft/s; flight-path angle 0.619° (S3) or 0.608° (S1) | 6 916.2 m/s | stated; the two angles differ by 0.011° | S1 Table 4-2; S3 |
| DM.12 | S-IVB first cutoff | GET 699.33 s; 191.1 km (103.202 nmi); space-fixed 25 561.6 ft/s | 7 791.2 m/s | stated | S1 Table 4-2; S3 |
| DM.13 | Parking orbit insertion | GET 709.33 s; space-fixed 7 793.1 m/s (best estimate), 7 793.3 m/s (LVDC) | 7 793.1 m/s | 0.12 m/s, spread of two estimates | S1 Tables 4-5, 10-5 |
| DM.14 | Parking orbit | apogee 186.0 km, perigee 183.2 km (spherical Earth), period 88.18 min, inclination 32.521° (best estimate), 32.532° (LVDC) | | inclination 0.0064°, spread of two estimates; the apsides and period stated | S1 Tables 4-5, 10-5; S3 |
| DM.15 | Translunar injection burn | ignition GET 2:44:16.20, cutoff 2:50:03.03 (346.83 s); predicted 1.7 s longer | | stated | S3; S1 summary |
| DM.16 | Translunar injection (cutoff + 10 s) | GET 2:50:13.03; space-fixed 10 834.3 m/s (best estimate), 10 832.7 m/s (LVDC); 334.4 km (180.581 nmi); flight-path angle 7.367°; eccentricity 0.97696 (best estimate), 0.97670 (LVDC) | | speed 0.92 m/s, eccentricity 1.5 × 10⁻⁴, spread of two estimates | S1 Table 10-6; S3 |
| DM.17 | S-IVB second guidance cutoff | GET 10 203.0 s; 320.9 km; 10 841.0 m/s; C₃ = −1 487 528 m²/s²; e = 0.975371 | | stated | S1 Table 4-2 |
| DM.18 | S-IVB steady performance | first burn 901 223 N, 4 204 N s/kg, 214.38 kg/s; second burn 894 364 N, 4 204 N s/kg, 212.74 kg/s (at standard altitude conditions) | | stated; the predicted 899 399 N | S1 Tables 7-1, 7-2 |
| DM.19 | S-II performance at ESC + 61 s | 5 141 516 N; 1 239 kg/s; 4 150.2 N s/kg; after centre cutoff 4 093 107 N | | stated | S1 §6.3 |
| DM.20 | S-IC propellant | at holddown release LOX 1 468 594 kg, fuel 637 830 kg; residuals at outboard cutoff LOX 18 041 kg, fuel 13 954 kg; 39 374 kg burnt from ignition to release | | stated | S1 §5.2, §5.1 |
| DM.21 | Mass at events | S-IC/S-II separation 823 625 kg (1 815 783 lbm); S-IVB first cutoff 135 182 kg (298 076 lbm); S-IVB second ignition, mainstage 133 883 kg; second cutoff about 63 190 kg (139 309 lbm) | | stated; the digits from the OCR of S1 Table 20-9, each checked in kg against lbm where both are legible; the rest in TO_READ | S1 Table 20-9 |
| DM.22 | Pericynthion predicted after TLI, on a free return | 896.3 nmi at GET 75:05:21 (preflight prediction 718.9 nmi), "representative of a 1.6 ft/sec accuracy in the injection"; after the first midcourse correction 61.5 nmi | 1 659.9 km; 113.9 km | stated | S2 §7.4.1, Table 7-III |
| DM.23 | Free return after TLI | entry interface at GET 162:12:04, 36 076 ft/s, flight-path angle −64.06°, 1.93° N, 66.40° E ("an earth capture") | 10 996.0 m/s | stated | S2 Table 7-IV |
| DM.24 | S-IVB's closest approach to the Moon | 3 379 km above the surface at 78.7 h (S1); 1 825 nmi at 20:14:00 GMT, 19 July, GET 78:42:00 (S3) | | stated; Horizons -399110 (Adamo, 2012) puts the stage 5 119 km from the Moon's centre at 20:14 UTC, 3 381.5 km above a sphere of 1 737.4 km | S1 summary; S3 |
| DM.25 | Lunar orbit insertion | ignition GET 75:49:50.37 at 86.7 nmi, 8 250.0 ft/s; 357.53 s; Δv 2 917.5 ft/s; orbit 169.7 × 60.0 nmi; burn 4.5 s shorter than predicted (thrust higher) | Δv 889.25 m/s; 314.3 × 111.1 km | stated | S3, Lunar Orbit table; S2 §7.4.4, Table 7-V |
| DM.26 | Circularization | GET 80:11:36.75; 16.88 s; 158.8 ft/s; 66.1 × 54.5 nmi (S3, S2 Table 7-V) or 65.7 × 53.8 (S2 text), targeted 65.7 × 53.7 | 122.4 × 100.9 km | the apsides 0.25 nmi, spread of two estimates | S2 §7.4.4; S3 |
| DM.27 | The lunar orbit after two days | at 126 h, 62.4 × 56.6 nmi; the R2 lunar potential model had predicted 59.9 × 59.3 | | stated | S2 §7.4.4 |
| DM.28 | Descent orbit insertion | GET 101:36:14.0, 56.4 nmi, 5 364.9 ft/s; 30.0 s; 76.4 ft/s; orbit 58.5 × 7.8 nmi (S3 text); residuals within the predicted 3σ of ±0.6 ft/s; pericynthion "approximately 50 000 feet" by rendezvous radar, 52 000 ft by the landing point designator | Δv 23.29 m/s | the Δv's execution 0.2 ft/s (from the 3σ); the pericynthion's three readings, 47 400, 50 000 and 52 000 ft, spread a = 2 300 ft, σ 1 330 ft (0.41 km) | S3; S2 §5.1, Table 5-II |
| DM.29 | Powered descent and landing | ignition GET 102:33:05.01; 756.39 s; landing 102:45:39.9 at 0.67408° N, 23.47297° E | | stated | S3 |
| DM.30 | Lunar ascent | ignition GET 124:22:00.79; 434.88 s; Δv 6 070.1 ft/s; orbit 48.0 × 9.4 nmi | | stated | S3; S2 Table 7-V |
| DM.31 | Transearth injection | ignition GET 135:23:42.28 at 52.4 nmi; 151.41 s; Δv 3 279.0 ft/s; cutoff 135:26:13.69, 58.1 nmi, 8 589.0 ft/s, flight-path angle 5.13°, heading −62.60° | Δv 999.44 m/s | stated | S3; S2 Table 7-VI |
| DM.32 | Transearth midcourse correction | GET 150:29:57.4; 10.0 s; 4.8 ft/s; corrected to the predicted entry angle −6.51° | | stated | S3; S2 §7.4.9 |
| DM.33 | Entry interface (400 000 ft) | GET 195:03:05.7; 36 194.4 ft/s; flight-path angle −6.48° (−6.488° in S2's text); heading 50.18°; 3.19° S, 171.96° E | 11 032.1 m/s; 121.92 km | stated; S2 Table 7-VI's prediction after the midcourse correction, 36 194 ft/s and −6.46°, is a prediction from the same tracking | S2 Table 7-VII, §8; S3 |
| DM.34 | Entry | maximum 6.56 g; lift-to-drag ratio 0.300; range 1 497 nmi; duration 929.3 s | | stated | S3, Entry table |
| DM.35 | Splashdown | GET 195:18:35 (16:50:35 GMT, 24 July); 13.30° N, 169.15° W (onboard guidance), 13.25° N, 169.15° W (recovery ship), target 13.32° N, 169.15° W | | latitude 0.029°, spread of two estimates; longitude agrees to the printed 0.01° in both | S2 Table 7-VII; S3 |
| DM.36 | The day's atmosphere | density within 5% of the Patrick Reference Atmosphere 1963 (PRA-63) from the surface to 29.8 km, the deviation peaking at 10.3% at 46.0 km; surface density −2.1%; temperature within 3%, mostly warmer; maximum wind 18.7 knots from 297° at 37 400 ft | | stated | S1 Appendix A |

### What each model predicts beside the data

Worked while this plan was written, from the closed forms; each is read from a run once the capability exists, and
the run's number replaces it.

1. The parking orbit's period from its apsides. Kepler's third law, T = 2π √(a³/G M), with a the mean of the apsides'
   radii on S3's sphere, a = 6 378 165.8 m + (186.0 + 183.2)/2 km = 6 562 766 m, and G M = 3.986004418 × 10¹⁴ m³/s²
   (IERS 2010), gives T = 88.184 min. S3 prints 88.18 min. The closed form agrees; the run from the insertion state
   (DM.13) is the test of the dynamics.
2. The insertion speed. Vis-viva, v² = G M (2/r − 1/a), with v = 7 793.1 m/s and the a above, puts the insertion at
   r = 6 562 995 m, 184.8 km above S3's sphere, against the 191.1 km geodetic height S1 prints at 32.67° N. The
   difference, 6.3 km, is the height of the Earth's surface at that latitude above S3's sphere less the orbit's own
   departure from a circle at that point; the run states both.
3. Tsiolkovsky's equation for the S-IVB's two burns. Δv = v_e ln(m₀/m₁) with v_e = 4 204 N s/kg (DM.18) gives, on
   the first burn's masses (166 396 kg to 135 182 kg, DM.21 and TO_READ), 873.4 m/s; the record's change of
   space-fixed speed is 25 561.6 − 22 699.6 = 2 862.0 ft/s = 872.3 m/s. On the second burn (133 883 kg to 63 189 kg)
   the ideal Δv is 3 156.5 m/s; the record's change is 10 008.1 ft/s = 3 050.5 m/s. The 106 m/s between is the
   gravity loss of a burn that climbs from a flight-path angle of 0° to 7° over 347 s, plus the loss to steering;
   the run must give it from the thrust's direction and the pull.
4. TLI's energy. With C₃ = v² − 2 G M/r = −1 487 528 m²/s² and v = 10 841.0 m/s (DM.17), r = 2 G M/(v² − C₃) =
   6 698.3 km, 320.2 km above S3's sphere, against the 320.9 km printed. The ellipse it describes about a lone
   Earth has a = −G M/C₃ = 267 962 km and, with e = 0.975371, an apogee of 529 324 km, beyond the Moon's 385 000 to
   404 000 km in those days (Horizons, DE441: 403 915 km at range zero, 369 518 km on 24 July). The Moon bends the
   path long before that apogee.
5. The entry speed against the speed of escape. At 400 000 ft above the equatorial radius, r = 6 500.06 km, escape
   needs √(2 G M/r) = 11 074.5 m/s. Columbia entered at 11 032.1 m/s, 42 m/s under it: a body falling from the
   Moon's distance arrives with almost the energy of a body falling from infinity. Its specific energy,
   v²/2 − G M/r = −0.4690 MJ/kg, is that of an ellipse with a major axis of 849 900 km and an apogee near 843 400 km about a lone Earth; the
   transearth path took its energy from the Moon's pull during the 59.6 h coast, and the run shows the energy's
   change as the Moon's work.
6. Eagle's descent orbit as half a Hohmann transfer. A body at 56.4 nmi above a point-mass Moon of radius 1 737.4 km,
   moving horizontally at 5 364.9 ft/s, slowed by 76.4 ft/s, reaches its pericynthion 10.0 nmi above the sphere
   half an orbit later, after 3 423 s. The record (DM.28) has 7.8 nmi by S3 and 50 000 ft (8.2 nmi) by the
   rendezvous radar, and 3 411 s from DOI ignition to powered descent initiation. The heights disagree by about
   4 km, ten times the 0.41 km the three readings allow. Three causes are named, each set beside a run: the Apollo
   lunar altitudes are measured from the landing site's radius (TO_READ: its value, near 1 735.5 km), which lowers
   the prediction by about 2 km; the ignition's flight-path angle, unprinted; and the Moon's mass concentrations
   (S2 §7.4.4 records 2.5 nmi of their effect on the orbit in two days, DM.27).
7. The dynamic pressure at Max Q. The US Standard Atmosphere 1976 at 13 568 m gives 216.65 K, 15 165 Pa and
   0.24386 kg/m³; with the Earth-fixed 503.96 m/s of DM.7, q = ½ ρ v² = 30.97 kPa. The record is 35.20 kPa. The air
   needed is 0.2772 kg/m³, 13.7% denser. Winds of at most 18.7 knots (9.6 m/s) change ½ ρ v² by at most 2 × 9.6/504 =
   3.8%. The rest is the day's air: in a Florida July the troposphere is warmer and reaches higher than the
   standard's year-round mid-latitude air, so its pressure at 13.6 km is higher. The same holds at Mach 1: the
   standard's speed of sound at 7.8 km is 308.8 m/s, so it puts Mach 1 at 308.8 m/s; the vehicle reached Mach 1 at
   321.3 m/s Earth-fixed, a speed of sound of the air at 257 K, about 20 K warmer than the standard's 237.2 K.
   Both atmospheres run side by side: the standard, as the brief names it, and the day's profile from S1 Appendix A
   and PRA-63.
8. The pad's speed. The Earth's turning carries the pad at Ω R cos φ = 7.292115 × 10⁻⁵ × 6 378 137 m × cos 28.4470° =
   408.94 m/s eastward (on the equatorial radius; at the pad's own radius, 6 373.2 km, 408.63 m/s). S3 gives 408.65
   m/s at liftoff, with the vehicle already rising at 1.5 ft/s.
9. The node's drift in the parking orbit. An oblate Earth turns an orbit's node at
   dΩ/dt = −(3/2) n J₂ (R/a)² cos i = −7.60° per day for a = 6 562.8 km and i = 32.52°: 0.84° over the 2.64 h from
   insertion to TLI cutoff. A spherical Earth leaves it fixed. J₂'s pull is 1.53 × 10⁻³ of the central pull at
   that height.
10. The other bodies' pull on the parking orbit and on the Moon's distance. The Sun's tidal acceleration, about
    2 G M☉ r/d³, is 5.2 × 10⁻⁷ m/s² at 6 563 km and 3.0 × 10⁻⁵ m/s² at the Moon's distance; the Moon's at 6 563 km
    is 1.1 × 10⁻⁶ m/s². Over 2.64 h in Earth orbit the Moon's tide moves a body by at most ½ a t² ≈ 50 m; over the
    3-day coast the Sun's moves it by the order of 10³ km; neither is left out.

### How the figures enter

`simulation/datasets/apollo11.py`, one module, its docstring naming S1 to S3 and the Horizons queries; the figures
above as `measured(...)` where a σ is stated in the table, `stated(...)` otherwise, each with its source, table and
page. `simulation/datasets/files/horizons/` gains the geocentric states of 301 (the Moon), 10 (the Sun) and 399's
barycentric state for July 1969, and of -399110 (the S-IVB), each the whole text the API returned with its query in
the folder's README, as the existing files are kept. The three PDFs stay outside the repository (owner's directive on
assets: local files; the owner may place them in `docs/sources/`). Every figure above whose digits rest on the OCR of
S1's scan alone, and every figure the presets need that no fetch reached, is listed in `docs/sources/TO_READ.md`,
section "The mission".

## The physics each stage needs, and the tier that owns it

### Thrust with a burning mass (Tier 4)

The law. A rocket of mass m and velocity v sheds, in dt, a mass −dm (dm < 0) at the velocity v + u, u the exhaust's
velocity relative to the rocket. Tier 4's impulse law (`engine/tier4_momentum/momentum.py`, `impulse`) for the closed
system, rocket and exhaust together, over dt:

    (m + dm)(v + dv) + (−dm)(v + u) − m v = F dt,

F the external force (gravity, drag, the pressure term below). The products of two small quantities drop at first
order, leaving m dv + dm v − dm v − dm u = F dt, so

    m dv/dt = F + (dm/dt) u,

with dm/dt = −ṁ < 0, ṁ the mass flow. The thrust is T = −ṁ u, directed against the exhaust. A nozzle adds the
pressure at its exit plane p_e over its area A_e against the ambient p_a:

    T = ṁ v_e + (p_e − p_a) A_e = T_vac − p_a A_e,

so the thrust grows as the vehicle climbs out of the air (the F-1's sea-level and vacuum thrusts differ by about
15%; their figures and the exit areas are in TO_READ). With no external force and a fixed u, integrating
dv = −u dm/m from m₀ to m₁ gives Tsiolkovsky's Δv = |u| ln(m₀/m₁), which Tier 9's `log` gives as a range. The
derivation is first order in dm, exact in the limit; the ranges carry it by stepping the mass in closed form within a
step, m(t) = m₀ − ṁ t, for a flow constant over the step.

The specific impulse S1 prints in N s/kg is the thrust over the mass flow, I = T/ṁ, an effective exhaust speed
(4 204 N s/kg = 4 204 m/s for the S-IVB's J-2); in the older unit, lbf s/lbm, it reads 428.7 s.

Staging. A stage dropped is a body splitting in two at one place and one velocity: Tier 4's sticking collision
(`collisions.stuck`) run backward, momentum and the centre of mass kept, no kinetic energy changed at the instant.
The separation's own push (the S-IC's retro-rockets, the S-II's ullage motors) is a named force on each part over its
burn time (S1 Table 4-3 gives the separation events).

What it re-opens. A2.1 ("A body's mass never changes") becomes: a body's mass changes only by what it sheds to an
exhaust or a dropped part, and the system's mass is kept. The check that enforces A2.1 today, in `scene.set_mass`
("a mass is chosen before a run and never changes during it (A2.1)"), stays for a body without an engine and gains
its exception for an engine's body, the check citing the new id on its line. The energy ledger (Tier 3) books the
exhaust's kinetic energy and the propellant's chemical energy as two lines, so the account still closes.

Proven or estimated ranges. The mass in a step is exact in closed form for a constant flow. Within a step the thrust's
direction changes with the guidance law and the pressure term with height; the step's error is estimated by the
half-step comparison (A5.6). The flow's own uncertainty enters from S1's statements: the S-IC's propellant
consumption was 1.12% low against prediction, its thrust 0.62% low and its specific impulse 0.16% low (S1 §5.1),
so each run states which inputs it takes, the predicted or the reconstructed.

### The atmosphere, drag and lift (Tiers 3 and 5)

The air. The US Standard Atmosphere 1976 (NOAA, NASA and USAF, NOAA-S/T 76-1562, Washington, 1976) builds the air to
86 km from seven layers in geopotential height H, each with a linear temperature T = T_b + L (H − H_b), and
hydrostatic balance dp/dH = −ρ g₀ with the ideal gas p = ρ R* T/M₀. Dividing, dp/p = −(g₀ M₀/R* T) dH. For L ≠ 0,
substituting dH = dT/L and integrating,

    p = p_b (T/T_b)^(−g₀ M₀/(R* L)),

and for L = 0,

    p = p_b exp(−g₀ M₀ (H − H_b)/(R* T_b)).

The geopotential height is H = r₀ z/(r₀ + z), r₀ = 6 356 766 m, which makes g₀ constant in the integral. The
constants are definitions of the standard (T₀ = 288.15 K, p₀ = 101 325 Pa, g₀ = 9.80665 m/s², R* = 8.31432 J/(mol K),
M₀ = 28.9644 g/mol; layer bases at 0, 11, 20, 32, 47, 51, 71 and 84.852 km; lapse rates −6.5, 0, +1.0, +2.8, 0,
−2.8, −2.0 K/km), each to be read in the standard's own Table 4 (TO_READ: the page). Above 86 km the standard
tabulates; the entry interface is at 121.92 km, where the density is of order 2 × 10⁻⁸ kg/m³ and the drag on the
command module a few 10⁻⁴ of its weight; the plan takes the standard's table there and states the share. The day's
air (DM.36) is the second atmosphere: PRA-63's profile (TO_READ) times S1's measured deviation, Figures A-6 and A-7.

The force. A body moving at v relative to the inertial frame meets air that turns with the Earth, at w = Ω × r plus
the wind. The relative wind is v_r = v − w. Drag is −½ ρ C_D S |v_r| v_r; lift is ½ ρ C_L S |v_r|² along a unit
vector at right angles to v_r, turned about v_r by the bank angle the guidance sets. Both are Tier 3's dissipative
forces (their work booked in the ledger) and the atmosphere is a field of the environment (A5.15), so drag enters as
a re-opening of Tier 5's environment and Tier 3's ledger together. The coefficients: the Saturn V's axial force
coefficient against Mach number, and the command module's hypersonic C_D with L/D = 0.300 (DM.34), each in TO_READ
(the Saturn V's aerodynamic data book; S2's entry analysis).

Ranges. The standard's layers are closed forms, exp and the power taken through Tier 9's `exp` and `log` with
proven ranges. Its distance from the day's air is a Type B input: within 5% to 29.8 km, 10.3% at 46 km (S1
Appendix A against PRA-63, which itself departs from the 1976 standard as computed above by 13.7% at 13.6 km). The
drag coefficient's σ comes with its source.

### The Earth's turning, and a scene centred on a planet (Tiers 5 and 6)

The mission's frame is inertial and centred on the Earth: the geocentric frame of the ICRF axes (A2.10 holds; the
Earth's centre is accelerated by the Moon and the Sun, so the frame is "inertial" up to the tidal accelerations of
item 10 above, the standard treatment of a geocentric orbit, stated as an assumption with its bound). In this frame
the Earth turns about its pole at Ω and no Coriolis or centrifugal term appears in any body's step: the ground, the
launch pad, the air and the splashdown point are carried round. So A5.30's refusal ("a body of the World under a
turning planet's pull is refused at the step, since its step holds neither term") is relaxed for a scene whose
origin is the planet's centre: its bodies need neither term, and the refusal's check changes on its line to read
the frame. `set_planet` gains `centred=True`; A5.27's "its centre straight below the origin" becomes a choice.

The Earth's orientation on a date is its rotation angle, θ(t), from the IAU's Greenwich mean sidereal time of 1982
(Aoki et al., *Astron. Astrophys.* 105, 359, 1982) or the Earth rotation angle of IAU 2000; its UT1 for July 1969
from the IERS EOP C04 series (TO_READ: UT1 − UTC for 16 to 24 July 1969). One second of UT1 turns the equator by
465 m; the splashdown's longitude to 0.01° asks for UT1 to about 2 s.

The readings in the turning frame (Earth-fixed velocity, ground track, latitude and longitude, flight-path and
heading angles as S1 and S3 print them) come from Tier 6's `frames.seen` and Tier 10's turning coordinates, a view
of the inertial run. The geodetic latitude and height (S1's altitudes) need the reference ellipsoid of the records
(the Fischer ellipsoid of 1960 for Apollo, TO_READ) and the closed-form conversion from geocentric places.

### Oblateness: J₂ of the Earth, J₂ and C₂₂ of the Moon (Tiers 5 and 6)

The Earth's potential to degree 2,

    Φ(r) = −(G M/r) [1 − J₂ (R/r)² P₂(sin φ)],   P₂(s) = (3 s² − 1)/2,

φ the geocentric latitude, gives the pull as −∇Φ, the named `gradient` of Tier 5's calculus applied to Φ (the
owner's directive: an operator the theory uses is the named function used everywhere it applies). J₂ comes from
`simulation/datasets/earth_shape.py` (IERS 2010) and R = 6 378 136.6 m with it; Tier 6's `InertiaTensor.oblate`
already relates J₂ to the moments (MacCullagh's formula), so the field and the tensor share one J₂. For the Moon the
degree-2 field holds J₂ and C₂₂ in the Moon's own turning axes (values from the GRAIL gravity field, Lemoine et al.,
*Geophys. Res. Lett.* 41, 3382, 2014; TO_READ for the coefficients and their σ) and needs the Moon's orientation on
the date (DE441's lunar libration angles, TO_READ). The mass concentrations S2 records (DM.27) live in degrees
far above 2; the plan keeps them out and names their effect as the limit of the lunar presets, measured by DM.27.

Ranges. J₂'s σ, 10⁻¹⁰, is far below any effect here; the truncation at degree 2 is bounded by the next zonal term,
J₃ ≈ −2.5 × 10⁻⁶ (TO_READ), times (R/r)³: 2.3 × 10⁻⁶ of the central pull in the parking orbit, stated beside each
run.

### The Sun and the Moon from an ephemeris (Tier 5)

Two ways, both in reach. The integrated way: the Earth, the Moon and the Sun start from DE441's states at a moment
and are stepped with the spacecraft in one World, their own motion checked against DE441 over the mission (Tier 5's
pattern for Halley and Neptune). The prescribed way: the three bodies move along DE441's tabulated states, read at
the scene's clock by interpolation (`simulation/prescribed.py` holds paths read at the clock), and only the
spacecraft is stepped. The plan takes the integrated way for its runs, since the engine's law then moves every body
and the comparison with DE441 tests it, and keeps the prescribed way as the "what if" that isolates the spacecraft's
own error. The Moon's place in DE441 is known to metres; an 8-day integration of three point masses drifts from it
by an amount the run reads and states (the Earth's J₂ on the Moon, and the planets, are its named causes).

The spacecraft's mass is far below every body's, so its pull on them is left out (A5.43's G M = 0 body, "pulled and
pulls nothing"). The mission's scene has its origin at the Earth's centre while the World steps all bodies
barycentrically or geocentrically; the plan takes the geocentric form, with the indirect term of the Earth's own
acceleration subtracted from every body's, derived from the barycentric law in the tier's notes (Tier 5 re-opening).

### Guidance as a control law (a new Scene component)

A guidance law sets the thrust's direction (and, for the lunar module, its size) from the state, toward a target;
the engine steps the body under that thrust. It is a Scene component (`simulation/guidance.py`), reading the body's
state and writing its force, so the engine's packages stay free of control. Its laws:

- the S-IC's pitch program: the attitude as a tabulated function of time, the roll from 90° to 72.058° from 13.2 to
  31.1 s (DM.5) and the tilt to 160.0 s ("Pitch maneuver ended", S3 timeline). Its table is read from S1 Figures
  10-2 and 10-3 (TO_READ); a run with the table is the replay of the record.
- the iterative guidance mode of the S-II and S-IVB burns. Lawden's primer vector (D. F. Lawden, *Optimal
  Trajectories for Space Navigation*, Butterworths, 1963) gives, for a flat Earth with uniform gravity, the
  thrust's direction that reaches a given speed and height in least time: its tangent is a linear function of time,
  tan χ = a − b t (the linear tangent law). The derivation is Pontryagin's: with the costate (λ_x, λ_y, λ_u, λ_v),
  the Hamiltonian is maximized by the thrust along (λ_u, λ_v); λ_u is constant and λ_v linear in t, so
  tan χ = λ_v/λ_u is linear. Tier 10's variational calculus holds the Euler–Lagrange step; the guidance's notes
  write the costate equations from it in full. The Saturn V's IGM solves for a and b each computation cycle in the
  real pull (Chandler and Smith, "Development of the iterative guidance mode with its application to various
  vehicles and missions", *J. Spacecraft Rockets* 4, 898, 1967; TO_READ), and cuts the engine when the target
  speed and height are met (DM.12, DM.17).
- impulsive and finite burns aimed by a shoot: LOI, LOI-2, DOI, TEI and the midcourse corrections aimed at a target
  pericynthion, orbit or entry angle by secant steps on the burn's Δv or time (A5.31's shoot, re-used).
- the entry: the command module rolls its lift vector to fly a reference path to the target (the Apollo entry
  guidance; Graves and Harpold, *Apollo Experience Report: Mission Planning for Apollo Entry*, NASA TN D-6725, 1972;
  TO_READ). The first build flies the recorded result: a constant bank, then a bank chosen by a shoot to land at
  DM.35's target; the full reference-tracking law follows.

Guidance assumptions: the law sees the true state (perfect navigation, stated with its limit: the records'
navigation errors are of order 0.1 to 2 ft/s, DM.16 and DM.28); the engine's response is instantaneous (the S-IVB's
thrust buildup and tail-off are 10 s of S1's TLI, taken from S1 §7 as a ramp, TO_READ).

### Descent and ascent (optional)

The powered descent (756 s, throttled 10 to 60% of 45 kN, guided by the LM's programs P63, P64 and P66, landed by
hand 1 100 ft downrange of the target) and the ascent (434.9 s to 48.0 × 9.4 nmi) are a lunar module's burns over a
Moon without air. They need nothing beyond the capabilities above: a burning mass, a guidance law, the Moon's degree-2
field. They come last and are optional; the owner names them optional in the brief.

## Numerical methods and their declared error

| What | Method | Error declared |
|---|---|---|
| Coasts (Earth orbit, translunar, lunar orbit, transearth) | velocity Verlet (A5.5) in the World with ranges for short presets; `LongRun`'s binary64 floats for the mission whole | estimated by the same run at h/2 and h/4, Richardson's table to its second column (A5.6, decision 8); the step set so that the estimate is below a tenth of the record's σ at every compared figure |
| Burns (a thrust, a burning mass, a moving direction) | velocity Verlet with the mass in closed form within the step and the force's velocity dependence taken at the predicted velocity (a second-order predictor), each step ending at every ignition and cutoff | estimated as above; Tier 10's RK4 run beside it as the cross-check of a higher order, its difference stated |
| Stretches in air (ascent, entry) | the same, the step bounded by the drag's time scale m |v_r|/D | estimated as above |
| Events (cutoff on a guidance target, staging on a time, the entry interface on a height) | the Scene's watches: the crossing bracketed in the step and found by bisection on the integrator's path | proven bracket on that path |
| The step's turn | A5.32's h κ < 0.379 read every step | proven for one body about one point mass held still, the orbit bound and away from collision |
| Ranges of the inputs | Tier 5's sensitivity (A5.23 to A5.25) for the short presets; runs at the inputs' ends for the mission | the World's: proven to first order with the second-order term bounded; the mission's: by runs, labelled |

Step control across a burn. A step never straddles a discontinuity: an ignition, a cutoff, a staging or a change of
guidance law shortens the step before it to land on it, and the next step starts there. Within a burn the step is
bounded by three scales and the least wins: A5.32's turn, a thousandth of the mass's time scale m/ṁ (so the mass
changes by under 0.1% a step; the S-IC's m/ṁ is 228 s at ignition and about 80 s at outboard cutoff, four engines burning about 827 000 kg), and the guidance law's
cycle (the Saturn V's computer cycled about every 2 s, TO_READ). The accuracy target is the owner's: dt small
enough that the integrator's error does not affect results, read as the Richardson estimate below a tenth of the
σ of every figure compared.

The A5.32 limits, case by case (the owner's note of 2026-10-09, item 13: every simulation runs, a case outside a
proof flagged with its reason). The proof covers one body about one point mass held still, on a bound orbit away
from a near-radial collision; A5.32 reads a body among several masses by the nearest, and a pull from no point mass by
the same rate without a derived radius. The mission meets each case outside it:

| Stretch | Outside the proof because | Shown as |
|---|---|---|
| Every burn | the thrust is no point mass's pull | flagged, "a thrust: the turn's radius is not derived", the run continuing |
| The ascent and the entry | drag and lift | flagged likewise |
| The translunar coast near the Moon, the S-IVB's flyby, the transearth departure | the orbit about the Moon is unbound (a hyperbola, e > 1) | flagged "an unbound orbit", A5.32's existing text |
| Every coast | two and three masses pull; the nearest is taken | the assumption named in the readings |
| The free return after TLI (DM.23) | the entry at −64° is near radial at the Earth | flagged if e > 1 − 2 × 10⁻⁸ within E = 0.002 of the collision, else covered |

Run time. The mission whole is about 195 h. With steps of 1 s in Earth and lunar orbit, 30 s in the coasts, 0.1 s in
burns and 0.05 s in air, it takes about 2.8 × 10⁵ steps: 5 s in `LongRun`'s floats at 18 μs a step for four bodies,
16 min in the World's ranges at 3.5 ms a step. The owner's note of 2026-10-09, item 22, sets a long simulated span
above decision 6's two minutes: the whole runs in the ranges as well, profiled first (the World's cost per step is
the place to look), and its run is kept with its inputs and re-run by a test marked slow. The floats with the
Richardson estimate give the sandbox's interactive run of the whole; the short presets (the launch to orbit, 14 000
steps at 0.05 s, about 49 s) run in the ranges.

## Re-openings this work forces

Each its own commit, prefixed with the reopened tier, logged in that tier's notes under Re-openings (CLAUDE.md, rule
5), each opened by a failing test in the reopened tier's vocabulary.

| # | Tier | Commit title | The failing test that opens it | The check that changes |
|---|---|---|---|---|
| R1 | 0 (simulation) | `tier0: a record's figure may carry the spread of two estimates` | `simulation.data` has no basis "spread of two estimates" for DM.13 | `measured(..., kind=...)` gains the kind, its σ = \|d\|/√3 (decision 2's rule, named) |
| R2 | 4 | `tier4: a body sheds mass to an exhaust, the system's mass kept` | `test_a_rocket_that_burns_half_its_mass_gains_its_exhaust_speed_times_ln_2` | `scene.set_mass`'s refusal (A2.1) on its line, and A2.1's statement |
| R3 | 4 | `tier4: a stage dropped is a sticking collision run backward` | `test_a_dropped_stage_leaves_momentum_and_centre_of_mass_unchanged` | none; a new function beside `collisions.stuck` |
| R4 | 3 (simulation) | `tier3: the ledger books the exhaust and the propellant` | the ledger of MODEL_ROCKET with a burning mass fails to close | the energy law's check |
| R5 | 5 | `tier5: a scene may centre its planet, and its turning then reaches every body` | `test_a_body_in_orbit_of_a_turning_earth_runs` (refused today by A5.30) | A5.30's refusal on its line; A5.27's statement |
| R6 | 5 | `tier5: the Earth's rotation angle on a date` | `test_the_pad_at_range_zero_stands_at_its_recorded_place_in_the_inertial_frame` | none; a new function in `engine/tier5_gravitation/` |
| R7 | 5 and 6 | `tier5: an oblate planet pulls by the gradient of its degree-2 potential` | `test_a_parking_orbit_node_drifts_7_6_degrees_a_day` | A5.27's "a sphere" becomes a choice |
| R8 | 5 | `tier5: bodies placed from DE441 in a geocentric World` | `test_the_moon_integrated_for_eight_days_stays_within_its_declared_drift_of_de441` | none |
| R9 | 5 | `tier5: the atmosphere is a field of the environment` | `test_a_body_falling_through_the_standard_atmosphere_reaches_its_terminal_speed` | A5.15's list of fields |
| R10 | 3 | `tier3: drag and lift in moving air` | the same test's ledger | the dissipation line |
| R11 | 5 | `tier5: the step's turn read for a thrust and a drag` | a burn's run raises no flag | A5.32's reading, the flag's text |

## Assumptions to register

Ids are provisional, the next free in each tier (A2.21, A3.13, A4.12, A5.43 and A6.21 are the last used on `main` at the review of 2026-10-09).

| Id | Statement | Enforced at | Test |
|---|---|---|---|
| A4.13 | A body with an engine sheds mass at its flow ṁ, the exhaust leaving at u relative to it; the thrust is T_vac − p_a A_e; the system's mass is kept | the step's mass update; `set_mass`'s exception | Tsiolkovsky's Δv against a run, as a range |
| A4.14 | A stage drops at one place and velocity; momentum and the centre of mass are kept at the instant | the split | the split's momentum |
| A5.44 | The mission's frame is geocentric, its axes those of the ICRF; the Earth's centre's acceleration by the Moon and the Sun enters every body as the indirect term, so the frame's own acceleration is accounted | the World's law in a centred scene | the Moon's drift against DE441 |
| A5.45 | The Earth turns at its sidereal rate from its rotation angle at a date, UT1 from the IERS series | the pad's and the air's velocity | the pad's 408.6 m/s (DM.3) |
| A5.46 | A planet's pull to degree 2, J₂ (and C₂₂ for the Moon); the next terms bounded by J₃ (R/r)³ | the field | the node's drift |
| A5.47 | The air is the US Standard Atmosphere 1976, or the day's profile; it turns with the Earth; winds by profile or none | the atmosphere field | Max Q and Mach 1 against DM.6 and DM.7 |
| A5.48 | Drag and lift with the body's coefficients against Mach number; the body's attitude set by guidance, its turning about its centre left out (a point mass with an attitude) | the force | a ballistic entry's deceleration against the closed form of Allen and Eggers (NACA Report 1381, 1958) |
| A5.49 | Guidance sees the true state and the engine answers at once, the buildup and tail-off as ramps | `simulation/guidance.py` | the TLI cutoff's 10 s tail-off |
| A5.50 | The spacecraft pulls nothing (G M = 0) | the World's members | A5.43's test |

## The Scene, the sandbox's controls and views

Every choice is a Scene call and a sandbox control (the owner's directive).

| Scene call | Control | Choices |
|---|---|---|
| `set_planet("earth", turning=True, centred=True, date=...)` | the planet, turning, the date | still or turning; the date from a preset's record |
| `set_oblateness(planet, degree)` | J₂ on or off; the Moon's C₂₂ | 0 or 2 |
| `add_ephemeris_bodies(["moon", "sun"], source="DE441", way="integrated")` | the Moon and the Sun pulling, each on or off; integrated or prescribed | |
| `set_atmosphere("us1976" or "as506 day" or None, winds=...)` | the air | the standard, the day's, none |
| `add_vehicle(name, stages=[...])` with each stage's dry mass, propellant, thrust table, flow, exit area, coefficients | a vehicle's table, editable | Apollo 11's from S1, or chosen |
| `set_guidance(vehicle, law, target)` | the law and its target | pitch table, linear tangent, shoot on Δv, entry bank |
| `schedule_burn(vehicle, at, until)`; `schedule_staging(vehicle, at)` | the timeline beside S3's | |
| `set_frame_view("inertial" or "earth fixed" or "earth-moon turning" or "moon centred")` | the view | |

Views:

- the Earth–Moon inertial frame in three axes (Tier 6's 3D frame views): the trajectory, the Moon's orbit, the Sun's
  direction; the vehicle's velocity, thrust, drag and lift vectors, each toggled (the owner's control over vectors);
- the frame turning with the Earth–Moon line: the free return as its figure of eight, the S-IVB's flyby;
- the Earth-fixed frame: the ground track on a map, the Earth-fixed velocity S3 tabulates, the latitude and
  longitude at each event against the record;
- the Moon-centred frame and the Moon-fixed frame: the lunar orbit's apsides over two days against DM.27, the
  landing site;
- graphs against time: mass, space-fixed and Earth-fixed speed, height, dynamic pressure, acceleration in g with
  DM.10's maxima marked, flight-path angle, the orbit's apsides and period;
- an events table, each row the run's time and state beside S3's and S1's, with the comparison's verdict;
- the two atmospheres side by side (the owner's same scenario under two regimes): Max Q and Mach 1 in each;
- the point-mass Moon against the degree-2 Moon in lunar orbit, side by side.

## Presets

In build order, smallest first; each a Scene preset with its explainer, the numbers read from `tools/run_preset.py`.

| # | Key | What it shows | Needs | Data | Expected verdict |
|---|---|---|---|---|---|
| 1 | `EAGLES_DESCENT_ORBIT` | half a Hohmann transfer about a point-mass Moon: DOI's 23.29 m/s retrograde drops the pericynthion by 46 nmi half an orbit later | `set_planet("moon")`, `schedule_force` for 30.0 s; the mass's 1% change declared as a bound (A2.1 holds within it) | DM.28 | the time agrees (3 423 s against 3 411 s, the PDI starting before pericynthion); the height disagrees by about 10σ, the three causes run beside it |
| 2 | `S_IVB_PAST_THE_MOON` | the Apollo 11 S-IVB from Horizons' state at 1969-07-17 16:40 UTC, the Earth, the Moon and the Sun from DE441, to its closest approach | the World, Horizons files (R8) | DM.24; Horizons -399110 | agrees within the reconstruction's σ (TO_READ) |
| 3 | `FREE_RETURN_AFTER_TLI` | the spacecraft's path from TLI with no burn: pericynthion 896.3 nmi at 75:05:21, the Earth met at 162:12:04 at −64° | R5, R6, R8 | DM.22, DM.23 | agreement within the σ from the TLI state's printed rounding, by sensitivity runs (1.6 ft/s moves the pericynthion by 177 nmi, S2 §7.4.1) |
| 4 | `HOHMANN_FROM_THE_PARKING_ORBIT` | a two-burn Hohmann transfer from Apollo 11's parking orbit to the Moon's distance against the free return; the Moon's pull bends one and misses the other | 3 | DM.14 | a teaching preset: the Hohmann ellipse's 4.98 days against the 3.04 days the faster TLI ellipse took |
| 5 | `COLUMBIA_IN_LUNAR_ORBIT` | 46 h of lunar orbit from the circularization: a point-mass Moon, the degree-2 Moon, and the record at 126 h | R7, R8 | DM.26, DM.27 | point mass: disagrees (no change against 3.7 nmi); degree 2: to be read; the rest named as the mass concentrations |
| 6 | `LUNAR_ORBIT_INSERTION` | the SPS's 357.53 s burn with a burning mass, aimed by a shoot | R2, guidance's shoot | DM.25 | agrees within the thrust's σ (S2 §8.8, TO_READ) |
| 7 | `TRANS_EARTH_INJECTION` | TEI and the 59.6 h coast to the entry interface: 11 032 m/s at −6.48° | 6 | DM.31 to DM.33 | the speed agrees; the angle in tension until the midcourse correction is flown |
| 8 | `TRANS_LUNAR_INJECTION` | the S-IVB's second burn under the linear tangent law from the parking orbit | R2, guidance | DM.15 to DM.18 | cutoff time and speed agree within the inputs' σ |
| 9 | `SATURN_V_TO_ORBIT` | the launch to the parking orbit: pitch table, three stages, two atmospheres | R2 to R11 | DM.2 to DM.14 | event times and states agree with the day's air; Max Q with the 1976 standard disagrees |
| 10 | `COLUMBIA_ENTRY` | from 400 000 ft to the drogue: ballistic, constant bank, and the bank shot to the target | R9, R10, guidance | DM.33 to DM.35 | maximum g and splashdown agree with the guided run; the ballistic run lands short with a larger g |
| 11 | `APOLLO_11` | the mission whole, its stages chosen (with or without the descent and ascent) | all | all | each stage's verdicts as above, shown in one events table |
| 12 | `EAGLES_DESCENT` and `EAGLES_ASCENT` (optional) | the powered descent and the ascent | R2, guidance | DM.29, DM.30 | agreement in time and orbit |

Alternate universes the mission bends (the owner's directive): an Earth that does not turn (the launch needs 409 m/s
more), a Moon of point mass (DM.27 lost), no air (Max Q gone, the entry a ballistic plunge with no lift), an
inverse-cube pull (no free return closes); each a Scene switch on the assumption it bends.

## Commits in order

1. `docs: the mission's sources traced, Apollo 11's figures listed` (this plan, `docs/sources/TO_READ.md`).
2. `tier5: Apollo 11's records as a dataset` (`simulation/datasets/apollo11.py`, Horizons files for July 1969).
3. `tier0: a record's figure may carry the spread of two estimates` (R1).
4. `tier5: EAGLES_DESCENT_ORBIT, half a Hohmann transfer about the Moon` (preset 1, on today's engine).
5. `tier5: bodies placed from DE441 in a geocentric World` (R8) and preset 2.
6. `tier5: a scene may centre its planet, and its turning then reaches every body` (R5), then R6.
7. Preset 3, then preset 4.
8. `tier5: an oblate planet pulls by the gradient of its degree-2 potential` (R7), then preset 5.
9. `tier4: a body sheds mass to an exhaust, the system's mass kept` (R2), R3, R4.
10. `simulation: guidance as a Scene component` (pitch table, shoot), then presets 6 and 7.
11. The linear tangent law, then preset 8.
12. `tier5: the atmosphere is a field of the environment` (R9), R10, R11, then preset 9.
13. The entry's lift and bank, then preset 10.
14. Preset 11, its precomputed run and slow test; then the lessons, a guide page, and the book's "In the simulation"
    blocks; preset 12 if the owner keeps it.

Merges follow the tier order (decision of 2026-10-08): R1 under Tier 0, R2 to R4 under Tiers 3 and 4, R5 to R11
under Tier 5, presets after the re-openings they need.

## Risks

- The records give results, the inputs are partly in figures. The S-IC's thrust history (S1 Figure 5-3), the pitch
  program (S1 Figures 10-2, 10-3), the day's atmosphere (S1 Figures A-6, A-7) and the Saturn V's aerodynamic
  coefficients are plotted or held in other documents; a curve read from a plot carries the plot's resolution as
  its σ. Fitting an input to the record and then comparing with the same record is circular: each preset names
  which figures are inputs and which are tests, and a figure used to fit is never a test.
- S1's text is an OCR of a poor scan. Every digit used is checked against a second statement; the rest waits in
  TO_READ.
- The best estimate trajectory is itself a model: S1 builds it from telemetered guidance velocities fitted to radar
  (S1 §4.2). The run is compared with a reconstruction, and the reconstruction's σ is unstated.
- The whole mission in ranges takes about 16 min; the floats carry the interactive run with an estimate, and the
  ranged run is profiled and kept (the owner's note of 2026-10-09, item 22).
- A5.32's proof does not reach burns, drag or the hyperbolic passes; they run flagged.
- The lunar mass concentrations are outside degree 2; the lunar presets will disagree with DM.27, and their lesson
  sets the mass concentrations' 2.5 nmi in two days (S2 §7.4.4) beside the degree-2 run's drift.
- Coordinates: geodetic against geocentric latitude, the Fischer ellipsoid, the lunar altitude's reference radius,
  UT1 in 1969. A wrong convention moves a figure by kilometres; each is a named input with its source.
- The guidance laws are reconstructions: the Saturn V's IGM coefficients and the Apollo entry guidance's gains are in
  documents not yet read.

## Decisions

Taken here under `docs/plans/decisions.md`'s rule (the plan's recommendation stands unless overridden): the
geocentric inertial frame; the integrated ephemeris with the prescribed one as the "what if"; velocity Verlet with
Richardson's estimate and RK4 as cross-check; the two atmospheres side by side; the spread of two estimates as a
Type B σ (R1); the build order above; the floats for the interactive whole and the ranges for its kept run. A verdict
that changes as the step shrinks is decided by the converged run, and the text explains the coarse one (the owner's
note of 2026-10-09, item 16). The owner's own:

| # | Question | Recommendation |
|---|---|---|
| QM1 | A curve read from a plot in a scanned report (the S-IC thrust, the pitch program, the day's density deviation): may it enter the datasets, with the plot's resolution as its σ? | yes, labelled "read from a plot", with the figure's page; it is the one way to the S-IC's thrust in S1 |
| QM2 | The descent and ascent: in the first build, or after the mission whole? | after; presets 1 to 11 carry the mission, and preset 12 follows |
| QM3 | The mission's place in the merge order: its re-openings under their tiers now, or the whole after 13b? | the re-openings under their tiers as they pass review, the presets after; the mission is a composition of Tiers 0 to 10 |
