# Historical examples and their presets: an audit

The owner's directive (2026-10-07): "all the historical examples should have their presets, preferably to exactly show
that example". This file lists every historical example the book chapters on `main` (`docs/book/src/*.md`), the tier
notes (`docs/notes/tier_notes/tier*.md`) and the plans' registers cite, the preset that shows it, and for each missing or
approximate one what an exact preset needs. It builds nothing and edits no text.

## How to read it

Audited on 2026-10-07 at `main` (89db905): 208 registered presets (`python tools/run_preset.py --list`), 280
explainers, the datasets in `simulation/datasets/`, and the presets of the open branches named below.

### Status

- exact: the preset reproduces the historical setup and its numbers (the apparatus, the dates, the figures the
  source prints). A modern ephemeris or constant used only to start the run is noted.
- approximate: the preset shows the physics with chosen or modern numbers (a ball dropped from 20 m for Galileo's
  law of fall), or sets the historical measurement beside a scene that is not the historical apparatus. The
  difference is stated.
- missing: no preset shows the example.

A source that gives no figures (Zeno's argument, Mach's definition of mass) has no numbers to match. Its preset is
approximate by nature and needs nothing further; the row records it as approximate.

### Branch tags

A preset that exists only on an open branch is tagged and counted apart:
`[kepler]` = `wip/newtons-world-kepler` (`tier5_newton.py`), `[predictions]` = `wip/newtons-world-predictions`
(`tier5_predictions.py`; `wip/neptune` is the same lineage and also carries Cavendish), `[collisions]` =
`wip/collision-scenarios`, `[curvilinear]` = `wip/tier1-curvilinear`, `[11b]` = `wip/tier11b` (Tier 11b's presets; the
brief's list omits it, and it is the only home of Faraday's ring), `[lessons]` = `wip/lessons-2-6-final` (failed
review, listed for completeness). `wip/tides` holds the NOAA data files only (three stations' constituents and
datums) and no preset. A branch preset's status is the status it will have once merged.

Citations are `file:line` at `main`. `notes/` = `docs/notes/tier_notes/`, `book/` = `docs/book/src/`, `plans/` =
`docs/project/plans/`. Chapters 12 to 16, 18, 20 to 24 and the epilogue are not on `main`; their history is cited where the
tier notes or plans carry it.

Engine owner names the tier whose package would carry a missing capability, per CLAUDE.md rule 3 (a tier never
imports a later one). A capability added to a closed tier is a logged re-opening (rule 5).

## Tier 0: scalar kinematics, and the book's first chapter

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Zeno's Achilles and the tortoise (Zeno of Elea, 5th century BC; Aristotle, *Physics* VI 9) | notes/tier0.md:9, 21, 33; book/02-falling.md:168 | `ACHILLES_AND_THE_TORTOISE` | approximate by nature: Zeno gives no figures; 10 m/s, 1 m/s and a 100 m start are the retelling's | nothing |
| Galileo's law of fall, folio 107v: eight distances a ball rolled in equal times, in punti (Ms. Gal. 72, c. 1604 to 1609) | notes/tier0.md:46, 71; book/02-falling.md:3, 9, 51 | `GALILEOS_FOLIO_107V` (B1, `wip/hist-b1`); `TIMES_SQUARED`, `ODD_NUMBERS` | exact: a scene in punti and beats of 0.55 s, k = 65.94 punti per beat squared fitted to the folio; the eight rows of `datasets/galileo.py` as evidence (32.97 against 32 ... 2109.97 against 2104, undecided, no σ printed); the power of the time 2.01414 ± 0.00365 (scatter) against 2: 3.88σ, in tension, against 1: 278σ, disagrees | built. Tier 0, no new capability |
| Galileo refutes a speed in proportion to the distance fallen (*Two New Sciences*, Third Day, 1638; the rule v ∝ x is Sagredo's, refuted by Salviati) | notes/tier0.md:71, 75; book/02-falling.md:80, 84, 197 | `SPEED_PROPORTIONAL_TO_DISTANCE` (B1, `wip/hist-b1`) | approximate by nature: the dialogue gives no figures, k is chosen; a ball let go from rest under v = k x never moves, one nudged 1 mm grows as e^(k t), checked every step against x₀ e^(k t) | built: a first-order rate law v = k x, a Tier 0 re-opening of A0.14 |
| The Leaning Tower story (Galileo, Pisa, c. 1590) | book/02-falling.md:96 | none | n/a: the book calls it a story, and no experiment is on record | nothing to match; `MASSES_FALL_TOGETHER` is the nearest |
| Galileo's ship below decks (*Dialogue*, 1632) in one axis | notes/tier0.md:83; book/03-space.md:87 | `CHASE_ON_A_MOVING_DECK` | approximate: a cat and a mouse on a deck at 5 m/s; Galileo's flies, fish and dripping bottle have no figures | nothing |
| Euler's method, *Institutiones calculi integralis* (1768) | book/appendix-b-numerical-methods-a-compendium.md:3, 27, 400 | `EULER_ERROR_GROWS`, `HALVING_THE_STEP`, `BALL_DROP` | approximate by nature: Euler's examples (vol. 1, sect. II, chap. 7, §§661–662: dy = dx(xⁿ + cy), dy = dx(xx + yy)) give no figures and no step sizes | nothing; `EULERS_1768_EXAMPLE` is not built (decision of 2026-10-08) |
| The Patriot battery at Dhahran, 25 February 1991 (GAO 1992; Skeel 1992): a 0.1 s clock held in a chopped register drifts 0.3433 s in 100 hours, a range gate 687 m off after 100 hours | book/01-numbers.md:3, 64, 285 | `PATRIOT_CLOCK` (B1, `wip/hist-b1`) | exact: 1/10 cut after 23 binary places loses 0.1 × 2⁻²⁰ s a tick; the lag after 1, 8, 20, 48, 72 and 100 h (0.00343 to 0.343323 s) matches every row of the GAO's Appendix II to the digit printed (undecided, no σ); the gate's shift at the GAO's 3750 mph is 575.5 m against its 687 m, whose column stands at about 2000 m/s times the lag | built: a chopped clock register, a Tier 0 re-opening (A0.44, A0.46) |
| Mars Climate Orbiter, 23 September 1999 (Mishap Investigation Board): thruster impulse in pound-force seconds read as newton seconds, a factor 4.448 | book/01-numbers.md:153, 286 | `MARS_CLIMATE_ORBITER` (B1, `wip/hist-b1`, Tier 2) | approximate: the scale is exact and the rest chosen; Tier 0's dimension check (A0.5) passes lbf s for N s, both kg m/s; two 1000 kg craft fed the same four file figures move at 0.0177929 and 0.004 m/s, 4.44822 to 1, the exact factor beside the board's printed 4.45 (undecided, no σ). The board's 226, 110, 80 and 57 km and "approximately 170" km are traced to pp. 7, 13 and 14 of the report and held as statements; the count and size of the AMD events and the craft's mass are not in the report and are chosen and labelled. Decided: a unit's scale catches the mix, a dimension cannot (notes/tier0.md, "A dimension is not a unit") | built. Tier 2, no new capability; no orbit around Mars |
| Boyle's table of 1662 read as though each figure were good to half a unit (the unknown-σ case) | book/01-numbers.md:183 | `BOYLES_J_TUBE` (Tier 12) | n/a: counted under Tier 12 | n/a |

## Tier 1: vectors and the plane

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Galileo's semi-parabola (*Two New Sciences*, Fourth Day, Theorem I, 1638) | notes/tier1.md:80, 234, 305; book/03-space.md:46 | `SEMI_PARABOLA` | approximate: 10 m/s level from 44.1 m | folio 116v's setup (next row) |
| Galileo's folio 116v: a ball rolled from five heights (300 to 1000 punti) down a ramp, off a table; it landed 800, 1172, 1328, 1340, 1500 punti out | book/03-space.md:66 to 83, 199; notes/tier3.md:160; book/appendix-c-data-and-its-uncertainty.md:224 | `GALILEOS_FOLIO_116V` (Tier 8); `DROP_ENERGY` carries the power as evidence | exact in punti: the shelf at the ramp's foot speed √(10 g h / 7), the table 828 punti (Drake's reading, quoted and unverified), the landings 843.30 to 1539.46 punti beside √(20 h H / 7) (1.18 to 3.77σ, σ from the scatter about c h^½) and a sliding ball's √(4 h H) (14.4 to 17.5σ) | built, but the ramp and its kink into the shelf are not modelled; H to verify against Drake (1979), Naylor or Hill |
| Galileo's complementary angles and the maximum at 45° (Fourth Day, 1638) | notes/tier1.md:232; book/03-space.md:42 | `COMPLEMENTARY_ANGLES` | approximate: 20 m/s at 15°, 75°, 30°, 60°, 45° | nothing the source states; Galileo's range tables were by geometry |
| Galileo's chords, equal times down chords of a vertical circle (Third Day, Theorem VI, 1638) | notes/tier1.md:255 to 263, 410 | `GALILEOS_CHORDS` | approximate: a circle 19.6 m across | nothing new; the theorem carries no figures |
| Galileo's ship and the stone from the mast (*Dialogue*, 1632; Simplicio's expectation that it falls behind) | notes/tier1.md:3, 98, 123; book/03-space.md:3, 85 to 117 | `CATCH_ON_A_TRAIN`, `BALL_FROM_A_MOVING_CART`, `FIRED_BACKWARDS_FROM_A_TRAIN`, `ONE_BALL_TWO_TRAINS` | approximate: trains and carts; `STONE_FROM_THE_MAST` (Tier 1, P5) drops a stone from a mast, its figures chosen | a ship at a steady speed and a stone released at the masthead, landing at the mast's foot; Galileo gives no heights, so the mast height and the speed stay chosen and the preset approximate. Tier 1 |
| Huygens, *De vi centrifuga* (1659; published 1703): the speed from a fall through r/2 gives a pull equal to the weight | owner_notes_2026-10-07.md (item 5); [curvilinear] explainer `HUYGENS_CENTRIFUGA.md:1` | `HUYGENS_CENTRIFUGA` [curvilinear] | exact: his proposition with a 1 m circle and a stone let fall r/2 | nothing |
| Huygens's evolutes and the cycloid; Roberval's cycloid (1630s) | owner_notes_2026-10-07.md (item 5) | `CYCLOID_CUSP` [curvilinear] | approximate: a valve on a 0.336 m wheel; the evolute is not drawn | the cycloid's evolute and Huygens's cycloidal cheeks (see Tier 10, tautochrone) |
| Newton's centripetal test: the Moon falls away from its straight line (*Principia* III, Prop. IV) | book/07-universal-gravitation.md:13 to 19 | `MOON_CENTRIPETAL` [curvilinear] | approximate: modern 384 399 km and 27.321661 d | see Tier 5, the Moon test |
| Rain seen from a moving car and the boat in a current (the addition of velocities) | notes/tier1.md:276 | `RAIN_AND_CAR`, `RIVER_CROSSING`, `CROSSING_STRAIGHT_OVER` | approximate by nature: everyday cases with no historical source cited | nothing |
| Tartaglia's and Galileo's trajectories; cannon range tables (plans/scenarios.md:38) | plans/scenarios.md:38 | none | missing (a catalogue row that no lesson cites yet) | Tartaglia's 45° (1537, *Nova scientia*) beside a drag-free parabola and a drag model; the drag model is Tier 9's dashpot (linear) or a quadratic drag law, a Tier 9 re-opening; range tables to trace |

## Tier 2: dynamics

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Newton's pendulum test that weight is proportional to mass (*Principia* III, Prop. VI; two round boxes on 11 ft threads, nine substances) | book/04-force-and-mass.md:3, 84 to 102, 213; notes/tier2.md:225 | `MASSES_FALL_TOGETHER` (evidence from `datasets/falling.py`) | approximate: 10 g, 2 kg, 10 kg dropped 20 m; Newton's pendulums appear as the evidence row | two equal boxes on 11 ft (3.3528 m) threads, period 3.671 s, swung together with air drag; a pendulum is a constraint, so the Tier 10 pendulum system (`add_lagrangian_system`) plus a drag law. Engine owner: Tier 10 with Tier 9's dashpot |
| Eötvös and Pekár and Fekete, torsion balance (1889, 1908); MICROSCOPE (2022, η < 2.7e-15) | book/04-force-and-mass.md:105 to 113; notes/tier2.md:225 | `MASSES_FALL_TOGETHER` (evidence) | approximate | a torsion balance of two masses: Tier 9 torsion spring and Tier 6 bodies; the signal is far below a step's range, so the run shows the null and the bound only |
| Einstein's lift and the equivalence principle (1907) | book/04-force-and-mass.md:144, 146; notes/tier2.md:104, 118 | `APPLE_IN_A_FALLING_ELEVATOR` | approximate by nature: 1000 kg elevator, 0.2 kg apple from 100 m | nothing; the 1907 thought experiment gives no figures |
| Mach's definition of mass by mutual accelerations (*Die Mechanik*, 1883) | book/04-force-and-mass.md:47, 57 | `SKATERS_PUSH_APART` | approximate by nature | nothing |
| Newton's bucket (Scholium to the Definitions, 1687) | book/04-force-and-mass.md:154 | none | missing | a water surface in a turning bucket: the parabola z = ω²r²/2g. Needs Tier 6's turning frame and a liquid: Tier 12 discs as a fluid (`tier12_fluids`) or an analytic free surface in the Scene. Engine owner: Tier 12 |
| Newton's third law: a finger pressing a stone, a horse drawing a stone (Scholium) | book/06-momentum.md:17 | `SKATERS_PUSH_APART`, `PULLED_TOGETHER`, `TUG_OF_WAR` | approximate by nature | nothing |
| Apollo 15, hammer and feather, 2 August 1971 (Scott) | not cited in main's text | `HAMMER_AND_FEATHER` [lessons] | approximate (a 6 t elephant added); on the failed-review branch | the film's timing: fall height about 1.6 m, 1.3 s; a Moon scene exists (`CRATE_ON_THE_MOON`). Tier 2 |

## Tier 3: work and energy

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Leibniz's challenge to the Cartesians (1686): one pound fallen four feet against four pounds fallen one foot; m v against m v²; Descartes's quantity of motion and d'Alembert's resolution (1743) | book/05-work-and-energy.md:3 to 22, 169 | `LEIBNIZ_LIVING_FORCE` (B1, `wip/hist-b1`, Tier 3) | exact: 0.45359237 kg from 4 ft and 1.81436948 kg from 1 ft in the Earth's pull; on landing m v stand as 1 : 2 and m v² are equal, 10.8616 and 10.8616 kg m²/s² | built. Tier 3 as it stands |
| Huygens's rules of collision and m v² (1668) | book/05-work-and-energy.md:18; book/06-momentum.md:79 | `GLIDERS_EXCHANGE` (Tier 4) | n/a: counted under Tier 4 | n/a |
| Joule's paddle-wheel: falling weights of about 29 and 10 lb stir water; the mechanical equivalent of heat (1845 to 1850; Table IX of 1849: 6067 ft lb for 0.563 °F) | book/05-work-and-energy.md:133 to 150, 191 to 197 | none | missing | two lead weights on strings and rollers driving a paddle in 13.92 lb of water; a temperature rise 0.563 °F; Joule's five series of 1849 as evidence (a dataset to add, `simulation/datasets/joule.py`). Needs a dissipation account: work lost to a fluid warms it at the water's heat capacity (4186 J/kg/K). Engine owner: Tier 3 re-opened for the account, with Tier 9 drag for the paddle; Tier 12 for temperature proper |
| Galileo's folio 116v against energy kept (h^1/2 against h^1) | notes/tier3.md:160, 162 | `DROP_ENERGY` (evidence only) | n/a: counted under Tier 1 | n/a |
| Noether's theorem (1918) | book/05-work-and-energy.md:94, 96 | `NOETHER_WITH_A_BENT_LAW` (Tier 10) | n/a: counted under Tier 10 | n/a |

## Tier 4: momentum and collisions

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Newton's pendulum collisions (Scholium after the Laws, 1687): ten-foot threads, descents of 8, 12 and 16 ft, changes of motion equal "without an error of 3 inches"; restitution 5/9 for wool, near 1 for steel, 15/16 for glass | notes/tier4.md:158 to 160; book/06-momentum.md:3, 109, 125 to 148; plans/scenarios.md:44 | `STOP_SHOT`, `GLIDERS_EXCHANGE`, `GLIDERS_STICK` (evidence from `datasets/collisions.py`) | approximate: a billiard stop shot and two glider runs, set beside Newton's imbalance and ratios | `NEWTONS_PENDULUMS` [collisions] is exact: the pendulum geometry and ratios (see Tier 7). On `main`: pendulum bobs on 10 ft threads, a Tier 10 system |
| Huygens and Wren to the Royal Society (1668, 1669): equal bodies exchange speeds on the shore and in a boat; inverse speeds rebound with their own | notes/tier4.md:160; book/06-momentum.md:79; plans/scenarios.md:45 | `HUYGENS_AND_WREN` [collisions] | exact for the rules (they carry no figures); masses and speeds are chosen | nothing |
| Descartes's rules of impact (*Principia philosophiae*, 1644) | book/05-work-and-energy.md:3, 5 | none | missing | Descartes's seven rules as a collision law the Scene can switch to, beside Newton's (plans/scenarios.md "Descartes beside Newton"): a bend on the collision law, in the manner of `scene.bend`. Engine owner: Tier 4 re-opened |
| Robins's ballistic pendulum (1742) | plans/scenarios.md:52 | `ROBINS_PENDULUM` [collisions] | approximate: a 30 g ball at 500 m/s into a 20 kg block | Robins's musket ball (about 3/4 oz at 1700 ft/s) and block; the figures to trace (`docs/project/sources/TO_READ.md`) |
| Momentum not conserved (an alternate universe) | plans/scenarios.md:53; notes/tier4.md | `MOMENTUM_FROM_NOWHERE` | n/a: an alternate universe | n/a |

## Tier 5: gravitation (Newton's world)

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Newton's Moon test (*Principia* III, Prop. IV): the Moon at 60 Earth radii falls 1/3600 as far as a stone; Picard's Earth of 123 249 600 Paris feet round (19 615 800 to the radius), the Moon's month of 27 d 7 h 43 min, Huygens's seconds pendulum 3 ft 8½ lines | book/07-universal-gravitation.md:3 to 36, 206; plans/scenarios.md:29 | `EARTH_AND_MOON`, `FALL_FROM_THE_MOONS_DISTANCE`; `MOON_CENTRIPETAL` [curvilinear] | approximate: modern Earth and Moon masses, 384 400 km, 27.28 d | Newton's inputs as a dataset (the Paris foot and line; the Moon at 59, 60, 60⅓, 60⅖ and 56½ radii by Ptolemy, Vendelin and Huygens, Copernicus, Street, Tycho), the fall of 15 1/12 Paris feet in the first minute against the pendulum's, with the Sun's correction 178 29/40 to 177 29/40; units: the Paris foot. Tier 5, no new capability |
| Kepler's three laws from Tycho's Mars (*Astronomia nova*, 1609): the circle with an equant misses by 8 arcminutes | book/07-universal-gravitation.md:58; notes/tier5.md:198 to 203; plans/scenarios.md:26 | `MARS_ELLIPSE_AND_EQUANT` [kepler]; `MERCURY_ELLIPSE` (main) | exact [kepler]: Mars from Tycho's opposition of November 1580 for one Martian year beside his twelve oppositions (3.2′ scatter), Ptolemy's equant model missing the ellipse by 9′ at the octants. `MERCURY_ELLIPSE` is approximate: modern perihelion 46.0 million km at 58.98 km/s | nothing once merged. Orbit start is JPL's; Tycho gives directions only |
| Kepler's third law for the six planets (*Harmonices mundi*, 1619) and Newton's Phenomenon IV (the periods in days, Kepler's and Boulliau's distances) | book/07-universal-gravitation.md:102 to 111, 228; plans/scenarios.md:27 | `KEPLER_THIRD_LAW` [kepler] | approximate: the six planets start from JPL's mean elements; Kepler's 1619 table and Newton's columns stand as evidence | none beyond the branch; Newton's third column (Boulliau's distances) is an evidence row to add |
| The Galilean moons (Galileo, *Sidereus nuncius*, January 1610) and Newton's table of their periods and distances | plans/scenarios.md:28 | `GALILEAN_MOONS` [kepler] | approximate: periods 1.77, 3.55, 7.15, 16.69 d and modern distances; each moon weighs Jupiter at 1/1047 (Newton 1/1067) | Galileo's own observations of 7 to 15 January 1610 (positions along the line in Jupiter diameters, by night) as an observer's view: a sky projection from the Earth in the readings. Capability: an observer view (angle on the sky against time). Engine owner: Tier 5 readings |
| Rømer's Io eclipses (1676): about 10 minutes late between 1 August and 9 November, predicted by Rømer; 22 minutes across the orbit | plans/scenarios.md:30; notes/tier11c.md:21, 448; book/19-maxwells-equations-and-light.md:15, 66 | `ROEMER_LIGHT_TIME` [kepler] | exact for the dates and the prediction; the Earth's and Jupiter's 1676 positions come from a modern ephemeris | nothing once merged |
| Halley's comet: the orbit fitted to 1682, run to the 1759 return; Halley's 1705 prediction, Clairaut's 1759 correction by Jupiter and Saturn | plans/scenarios.md:31 | `HALLEYS_COMET_RETURNS` [predictions] | exact: from the 1682 orbit forward with the Sun alone (1760 February), with Jupiter and Saturn (1759 March 23.6), with every planet (March 10.4), beside the observed March 13.06 | nothing once merged |
| Uranus wanders, Neptune predicted (Bouvard 1821; Adams and Le Verrier 1845 to 1846; Galle, 23 September 1846) | plans/scenarios.md:32 | `UNSEEN_PLANET_FOUND` [predictions] | exact: Uranus fitted to 1820 strays 158″ by 1845; the unseen planet on a 30 AU circle lies 1.2° from Galle's Neptune, Le Verrier's 36.154 AU circle 12.5° | the inverse problem on Adams's and Le Verrier's own elements (Le Verrier's mass and longitude) as a second row |
| Cavendish weighs the Earth (*Phil. Trans.* 1798): 158 kg lead weights, a torsion rod, 29 determinations, 5.448 | book/07-universal-gravitation.md:127 to 158; plans/scenarios.md:36 | `CAVENDISH_WEIGHS_THE_EARTH` [predictions] | exact: a 1 kg ball 8.85 in. from the 158 kg weight, pull 2.09e-7 m/s², density 5.48 against today's 5.513 | the torsion balance itself (the rod's twist and period) needs Tier 9's torsion spring; the branch preset takes the pull alone. An exact apparatus: Tier 9 torsion, Tier 6 rod |
| Maskelyne at Schiehallion, 1774 (two plumb lines pulled 11.6″ in all; Hutton's density 4500 kg/m³ in 1778, 4950 in 1821) | book/09-fields-and-potentials.md:3 to 24, 148, 181 | none | missing | a mountain as a sum of point masses on a grid from Hutton's survey of contours, the plumb line at Maskelyne's two stations on the north and south flanks, the deflection 11.6″ against the sum at the Earth's mean density. Capability: a gravitating extended body by quadrature over cells. Engine owner: Tier 5 field of many sources (the engine sums bodies; a mesh of 10⁴ masses) and Tier 7 shapes for the cell volumes |
| Newton's hemispherical mountain, three miles high and six broad (Maskelyne's proposal of 1772) | book/09-fields-and-potentials.md:17, 21, 148 | none (the book's figure is the engine's sum, 77″) | missing | the same preset with the hemisphere's shape |
| Figure-eight orbit (Moore 1993; Chenciner and Montgomery 2000) and Bruns 1887 | book/08-the-long-run.md:156 to 160; notes/tier5.md:387 | `FIGURE_EIGHT` | exact: their initial conditions; the period 6.33 s in G = m = 1 units | nothing |
| Mercury's perihelion: Le Verrier (1859), Newcomb (1882); planets give 530.1″ a century (Clemence 531.5″), 44″ left of the observed 5599.7″ | plans/scenarios.md:37; notes/tier5.md:346; notes/tier13b.md:422; plans/beyond_tier_13.md:230 | `MERCURYS_PERIHELION` [predictions] | exact: 1850 state, the Sun with Venus, Jupiter and Mercury, one turn; 68 standard uncertainties out | the trigger to Tier 15b; nothing once merged |
| Precession of the equinoxes (Hipparchus c. 130 BC; modern 50.3″ a year from the Sun's and Moon's torque on the Earth's bulge) | plans/scenarios.md:33 | none | missing | an oblate Earth spinning in three axes under the torque of two distant bodies. Capabilities: three-axis rigid rotation (quaternion state, inertia tensor) and an oblate body's shape (J₂). Engine owner: Tier 6 re-opened (the spec's rule: "3D rotation stays out until a 3D scenario is written", this is it) |
| The tides: two bulges, spring and neap, Newton's estimate beside measured ranges | plans/scenarios.md:34; notes/tier5.md:346 | none (`wip/tides` holds NOAA constituent and datum files for stations 1612340, 1619910, 8410140) | missing | the Moon's and Sun's differential pull on a ground point of a turning Earth (A5.27 re-opening 13, the planet may turn), the equilibrium tide M2 and S2, spring and neap beats; NOAA harmonic constants as evidence. A tide-raising potential is Tier 5 fields of two bodies; an ocean that responds is Tier 12 fluids |
| The Earth's flattening: Huygens 1/578, Newton 1/230, Clairaut 1/298.1, Maupertuis's Lapland arc (1736), IERS 1/298.257 | plans/scenarios.md:35; notes/tier10.md:53 | `EARTH_FLATTENED` [kepler] | approximate: the equator-skimming body and the centrifugal share 1/288.9; the three theories as evidence | Maupertuis's and Clairaut's arcs (the degree of latitude at 66° and at Paris) from `datasets/earth_shape.py`; a body with a shape to compute the arc. Engine owner: Tier 5 with a figure-of-the-Earth module |
| The third law of other universes: Newton's theorem on revolving orbits (Prop. 44 to 45), inverse-cube gravity | notes/tier10.md (D10.14 in plans/tier10.md:84) | `INVERSE_CUBE_SPIRAL`, `THIRD_LAW_INVERSE_CUBE` [kepler] | n/a: an alternate universe | n/a |
| Newton's cannonball (*System of the World*, 1728) and the orbital speed | not cited in main's text | `NEWTONS_CANNON` [lessons] | approximate (mountain top, no air) | a mountain 100 km up, the speed 7.9 km/s; 11.2 km/s for escape. Tier 5, the preset exists |
| Richardson's deferred approach to the limit (1911, 1927) | book/08-the-long-run.md:104; notes/tier5.md:397 | the World's estimate in every Tier 5 orbit preset | approximate by nature (a method) | Richardson's own example (his 1910 stress analysis of a masonry dam) is not run; skip or add as a numerical-history preset in Tier 0 |
| Velocity Verlet (Verlet 1967, argon at 864 particles) | book/08-the-long-run.md; notes/tier5.md:386 | `SATELLITE_VERLET` | approximate: a single satellite | Verlet's 864 Lennard-Jones atoms need a pair potential and a periodic box. Engine owner: Tier 12 (the gas core), `tier12_gas`: the discs are hard, not Lennard-Jones, so a soft pair force is a Tier 12 addition |

## Tier 6: rotation

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Foucault's pendulum at the Paris Observatory, February 1851 (11 m wire, 48° 50′ 11″ N; his bound of less than one turn in 24 hours) | notes/tier6.md:113, 130, 131; notes/tier10.md:206 | `FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE` | exact: his wire, his latitude, his bound beside the sine law | nothing |
| Foucault's cellar pendulum (5 kg brass sphere on a 2 m wire; plane drifting left; *C. R.* 32, p. 137) | notes/tier6.md:113; datasets/foucault_1851.py | none | missing | the Observatoire preset's code with 2 m and 5 kg: the numbers are in the dataset. Tier 6 and Tier 10, no new capability |
| Foucault's pendulum, a short driven one at 26.9° S (Blumenau; 6.8 ± 0.3 ° an hour) | notes/tier6.md:130 | `FOUCAULT_PENDULUM_AT_BLUMENAU` | exact: its length, latitude and measured rate (a modern measurement, D10.4) | nothing |
| Kamerlingh Onnes's 1.5 m pendulum (1879, turning measured to 1%) | plans/tier10.md:73 (D10.3) | none | missing; in the plan only | the dissertation's pendulum and Airy's precession (D10.7); Tier 10 |
| Coriolis, "Sur les équations du mouvement relatif" (1835) | notes/tier6.md:104, 202 | `BALL_ACROSS_A_MERRY_GO_ROUND` | approximate by nature: his memoir treats waterwheels and has no experiment | nothing |
| Newton's bucket (Scholium to the Definitions) | book/04-force-and-mass.md:154 | none | n/a: counted under Tier 2 | see Tier 2 |
| Archimedes on the lever (*On the Equilibrium of Planes*, Book I) | book/10-rotation.md:26 | `ONE_TORQUE_THREE_SHAPES` (torque only) | approximate | a pivot: two weights at distances inversely as their sizes balance. A pivot or hinge is a joint. Engine owner: Tier 8 (joints) |
| Euler's equations for a free rigid body (*Mém. Berlin*, 1765), Poinsot's construction (1834), the intermediate-axis flip | book/10-rotation.md:144, 154, 170 to 185 | none | missing | a body of three unequal moments turning in three axes: the engine's Tier 6 body turns in a plane (A6.5). Capability: three-axis rotation (inertia tensor, body-frame Euler equations, a state in angular momentum). Engine owner: Tier 6 re-opened |
| Toutatis, radar of December 1992 (Hudson and Ostro 1995): a body 4.60 by 2.40 by 1.92 km turning about its long axis in 5.41 d while that axis circles the angular momentum in 7.35 d | book/10-rotation.md:3, 5 | none | missing | the same 3D rigid body with the moments of a 4.60 × 2.40 × 1.92 km ellipsoid and its non-principal-axis rotation; the 5.41 d and 7.35 d periods as evidence |
| The Moon's libration and locked face (Rambaux and Williams, free libration 1056.13 d against the simple model's 1045.29 d) | book/10-rotation.md:189 to 220, 273 | none | missing | a dumbbell, then a three-moment body, in the planet's gravity-gradient torque (γ = (B − A)/C = 227.7317e-6); Tier 5 gravity on an extended body plus 3D rotation. Engine owner: Tier 6 re-opened with Tier 5's field gradient |
| Hipparchus's precession | plans/scenarios.md:33 | none | n/a: counted under Tier 5 | see Tier 5 |

## Tier 7: collision detection and impulse

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Newton's coefficient of restitution (Scholium, 1687): wool 5/9, steel almost 1, cork, glass 15/16 | notes/tier7.md:49, 215, 262; book/11-contact.md:3, 54, 100 | `BALL_BOUNCES_LOWER` (e = 0.5), `BALL_OFF_A_WALL` (e = 0.5); `NEWTONS_PENDULUMS` [collisions] | exact for `NEWTONS_PENDULUMS` [collisions] (chords of 8 ft, wool 5/9, glass 15/16); the main presets are approximate (e = 0.5, 1 chosen) | nothing once merged; the cork row of Newton's list is missing from the dataset |
| Hertz's contact of elastic spheres (1881, 1882): the duration 77 μs of two 25 mm steel balls at 1 m/s, a force of 1.54 kN | book/11-contact.md:143 to 149; notes/tier7.md:264 | `RIGID_AGAINST_DEFORMABLE` [collisions]; `SPRINGY_NEWTONS_CRADLE`, `SOFT_FLOOR` (Tier 9) | approximate: Hertz's theory run, with no measurement of his beside it | Hertz's own experiment (glass lenses pressed together, the contact area read by Newton's rings, 1881); a measured duration of impact between steel balls, to trace |
| The real Newton's cradle: Herrmann and Seitz (1982), the blow dispersed | notes/tier7.md:265; plans/scenarios.md:48 | `NEWTONS_CRADLE` (rigid discs); `STEEL_CRADLE` [collisions]; `SPRINGY_NEWTONS_CRADLE` (Tier 9) | approximate: five 25 mm steel balls at 0.5 m/s with Hertz contacts and 0.1 mm gaps; no measured cradle beside it | the measured exit speeds of a cradle (Herrmann and Seitz 1982), to trace |
| Restitution depends on speed: Bridges, Hatzes and Lin (1984), ice spheres | book/11-contact.md:108 | none | missing | a Scene law e(v) for a pair (e near 1 below a millimetre a second, falling as the speed rises to a couple of centimetres a second), their table as evidence (to trace). Engine owner: Tier 7 re-opened (a velocity-dependent restitution) |
| Superball and the basketball stack | plans/scenarios.md:49 | `SUPERBALL_IN_A_BOX`; `BALL_STACK` [collisions] | approximate: e = 1 in a box; 6.04 m for the stack | a measured rebound height of a stacked tennis ball on a basketball, to trace |
| A car's crumple zone | plans/scenarios.md:51 | `CRUMPLE_ZONE` [collisions] | approximate: 1500 kg at 56 km/h, stiff and soft fronts (245 g, 41 g) | a crash test record (NHTSA 56 km/h frontal) to trace |
| Billiards and the break (Coriolis, *Théorie mathématique du jeu de billard*, 1835) | plans/scenarios.md:50 | `STOP_SHOT`, `CUT_SHOT` (Tier 4) | approximate | rolling, sliding and spin: friction at the cloth (Tier 8) and a rolling ball (Tier 6); Coriolis's 1835 table of cushions to trace |

## Tier 8: friction

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Amontons's laws of friction (read to the Académie, December 1699): greased iron, copper, lead and wood rub with about a third of their load, whatever the area | notes/tier8.md:111 to 115, 183 | `AMONTONS_GREASED_THIRD` | approximate: a 1 kg steel block on a 30° slope with μ = 1/3; Amontons loaded blocks dragged by a string over a table | his table-and-string apparatus: a block pulled by a hanging weight (Tier 2 force from a mass on a string needs a pulley: a joint, Tier 8), the loads and the area varied; the third is a statement, so the run reads the pulling weight against the load. Tier 8 |
| Coulomb's friction memoir (prize of 1781, printed 1785, the arsenal at Rochefort): woods rubbed after rest, the static coefficient growing with the time of repose, kinetic below static | notes/tier8.md:116 to 118, 190, 284 | none | missing (its figures stay out of the dataset, untraced) | a static coefficient that grows with the time at rest (a Scene law μ_s(t_rest), the Dieterich form); Coulomb's table of woods to trace (`docs/project/sources/TO_READ.md`). Engine owner: Tier 8 re-opened |
| Euler on the angle of slip (1748, printed 1750): the angle where a body begins to slide gives the coefficient as its tangent | notes/tier8.md:141, 142, 321 | `BLOCK_HOLDS_ON_A_SLOPE`, `BLOCK_SLIDES_DOWN_A_SLOPE` | approximate: mild steel on steel, μ_s 0.74, slip at 36.5°; Euler gives no pair of materials | an inclined plane tilted slowly until the block slips (a ramp whose angle rises with time: a Scene schedule on the tilt), reading the angle at slip |
| Leonardo's rule that friction is a quarter of the weight | notes/tier8.md:190 | none | missing (untraced) | the source in his notebooks (Codex Atlanticus, Madrid Codex) and a block-and-weight run at 1/4; Tier 8 |
| Speed skates on ice (de Koning, de Groot and van Ingen Schenau 1992): μ 0.0046 on the straights, 0.0059 in the curves | notes/tier8.md:185 | `SKATE_ON_AN_ICY_SLOPE` | approximate: their μ on a 30° slope; the skater on a straight and a curve is not run | a skater gliding a straight at the measured speed, slowing by μ g, then a bend (Tier 1 curvilinear path, Tier 8 friction); the 1992 speeds to trace |
| Bowden and Tabor on the true area of contact (1950) | notes/tier8.md:134, 321 | none | missing | surfaces touching at asperity tips whose area grows with the load: μ independent of the apparent area. A contact model with a tip area; no Tier 8 plan covers it; Tier 8 re-opened |

## Tier 9: oscillation, waves and the speed of a push

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Hooke's law, "ut tensio sic vis" (1678, *De potentia restitutiva*) | notes/tier9.md:17, 198 | `SPRING_AND_MASS` | approximate: 1 kg on 100 N/m | Hooke's springs of wire and his clock-spring experiments (stretch against weight, lengths in inches) to trace |
| Galileo on the pendulum's isochronism, 80° and a few degrees (*Discorsi*, First Day, 1638; Drake, *Isis* 1975) | notes/tier9.md:63, 199 | `GALILEO_AT_EIGHTY_DEGREES` | approximate: 1 m pendulums at 80° and 2°; Galileo gives no length. Exact period by the arithmetic-geometric mean, 2.28070 s | Fulcher and Davis (1976) measured periods at large amplitudes (D10.23) as evidence rows; Galileo's lead and cork bobs on equal threads. Tier 9 |
| The Millennium Bridge, 10 June 2000 (Dallard et al. 2001; Strogatz et al. 2005) | notes/tier9.md:45, 152, 191 | `MILLENNIUM_BRIDGE_CROWD` | approximate: south span's lateral mode at 0.77 Hz, a walker's negative damping of −300 N s/m chosen, the threshold between 120 and 200 walkers | Dallard's critical number and the swaying amplitude against the crowd; walkers as phase oscillators that lock to the deck (Strogatz's synchrony). Tier 9 with many oscillators (a Kuramoto crowd) |
| The Tacoma Narrows Bridge, 7 November 1940 (Farquharson; Billah and Scanlan 1991): a twist at 12 cycles a minute, 0.2 Hz | notes/tier9.md:47, 154, 191 | `TACOMA_TWIST` | approximate: a twisting mode at 0.2 Hz fed by a wind force in step with its own motion | the deck's torsional stiffness and inertia, the wind speed (about 19 m/s) and an aerodynamic torque that depends on the twist angle and rate (flutter). Engine owner: Tier 9 re-opened for a wind-torque law |
| The falling slinky (Cross and Wheatland 2012; Calkin 1993): slinky B of 48.7 g, period 1.77 s, collapse time 0.27 ± 0.01 s | notes/tier9.md:87, 151, 201; plans/tier10.md:92 | `FALLING_SLINKY` (0.25 kg, 1 N/m chosen); `SLINKY_ON_THE_MOON` | approximate: the Moon case uses their slinky; the Earth case that they filmed at 300 frames a second is not run | `FALLING_SLINKY` built with their slinky (48.7 g, 1.77 s) on the Earth beside `datasets/pendulums.py`: numbers in the repository, no new capability. Tier 9 |
| Hertz's contact between elastic spheres (1882) | notes/tier9.md:101, 204 | `SPRINGY_NEWTONS_CRADLE`, `SOFT_FLOOR` | n/a: counted under Tier 7 | see Tier 7 |
| Tolman 1917, a signal faster than light (rigid bodies) | notes/tier9.md:97, 205 | `SOUND_FASTER_THAN_LIGHT` | n/a: an alternate universe | n/a |

## Tier 10: analytical mechanics

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Foucault in the Panthéon, 31 March 1851 (28 kg on 67 m, a full turn in about 32 hours) | notes/tier10.md:43, 153; plans/tier10.md:71, 76 | `FOUCAULT_PANTHEON` | approximate: 28 kg, 67 m and 48.8462° N are the figures "usually given", untraced (D10.1); his note prints none of them | tracing 28 kg, 67 m and the date from a primary source (the sine law is Foucault's own, and the plane's 11.3° an hour follows from it) |
| Lagrange's equilateral solution (1772) and the Trojans: (588) Achilles found by Max Wolf, 1906; 10 633 numbered Trojans in the JPL catalogue | notes/tier10.md:97 to 101, 159, 194, 207 | `LAGRANGE_POINTS` (evidence from `datasets/trojans.py`) | approximate: Sun, Jupiter and test bodies in a circular restricted problem, set beside the catalogue's 63.266° ± 0.149° and 62.191° ± 0.192° | Jupiter's eccentricity (0.0489) and the Sun-Jupiter-Achilles real orbit from JPL elements, Achilles's libration of 150 years. Tier 10 and Tier 5's LongRun |
| The brachistochrone (Johann Bernoulli's challenge of 1696; five solutions in *Acta Eruditorum*, May 1697) and Galileo's mistaken circle (1638) | plans/tier10.md:79 (D10.9); notes/tier10.md:55 | `BRACHISTOCHRONE_RACE` | approximate: the cycloid, a line and other curves, no data | a billiard ball rolled down eight grooved tracks, 73.4 cm lower, the cycloid fastest (`datasets/descents.py`, D10.11); needs a rolling ball (the Tier 6 inertia and a rolling constraint) |
| Huygens's tautochrone and the cycloidal pendulum clock (1659; *Horologium oscillatorium*, 1673) | notes/tier10.md:55; plans/tier10.md:82 (D10.12) | `BRACHISTOCHRONE_RACE` (a cycloid bead reaches the bottom in π √(R/g) = 0.708885 s for R = 0.5 m) | approximate: R = 0.5 m, no clock | a pendulum with cycloidal cheeks beside a plain pendulum, both at several amplitudes: only the bead on a cycloid exists, so the cheeks (a string wrapping a cycloid) need the Tier 10 catalogue to gain a "pendulum on cheeks" kind |
| Chaos in the double pendulum (Shinbrot, Grebogi, Wisdom and Yorke 1992): releases from 140° and 170°, divergence e^(λt), λ = 7.5 ± 1.5 s⁻¹ | plans/tier10.md:78 (D10.8); `datasets/chaos.py` | `DOUBLE_PENDULUM_TWINS`, `DOUBLE_PENDULUM_SECTIONS` | approximate: the dataset exists and the presets do not use it | their pendulum (arm lengths and masses from the paper) released from 140° and 170°, twins parting at e^(λt), λ beside 7.5 ± 1.5 s⁻¹ in the Evidence panel. Tier 10, no new capability |
| Poincaré's sections (*Les méthodes nouvelles*, 1892 to 1899) and Hénon and Heiles (1964) | notes/tier10.md:91, 207; plans/tier10.md:96 | `DOUBLE_PENDULUM_SECTIONS` | approximate (Poincaré); Hénon and Heiles missing | the Hénon-Heiles potential U = ½(x² + y²) + x²y − y³/3 as a Lagrangian system with its section at x = 0 and energies from 1/12 to 1/6 (regular below about 1/8, chaotic above); a potential kind in `add_lagrangian_system`. Tier 10 |
| Bertrand's theorem (1873): only the inverse square and Hooke's law close every bounded orbit | plans/tier10.md:86 (D10.16); notes/tier10.md:95, 208 | `INVERSE_CUBE_UNIVERSE` | approximate (an alternate universe with force r⁻ⁿ) | a run at n = 2 and n = 1 (Hooke) closing, n = 2.5 not |
| Newton on the Moon's apsides (*Principia* I, Prop. 45, Cor. 2): a force as r^-(2 + 4/243) turns the apse 3°3′ a revolution | plans/tier10.md:84 (D10.14) | none | missing | a body about a centre pulling as r^-(2 + 4/243) (the catalogue's `r⁻ⁿ` kind) over many revolutions, the apse advancing 3°3′ per turn; Newton's own text gives the exponent. Tier 10, no new capability |
| Noether's theorem (1918) | book/05-work-and-energy.md:94; plans/tier10.md:88 (D10.18) | `NOETHER_WITH_A_BENT_LAW` | approximate by nature | nothing |
| Stephenson (1908) and Kapitza (1951): a pendulum with a fast-shaken pivot stands up | plans/tier10.md:89 (D10.19) | none (`BEAD_ON_A_SPINNING_HOOP` is the nearest) | missing | a pendulum whose pivot moves y = a cos Ωt, the explicit time dependence U(q, t) (Tier 10 has it), stable above a Ω > √(2 g l) |
| Hyperion's chaotic tumble (Wisdom, Peale and Mignard 1984) | plans/tier10.md:90 (D10.20) | none | missing | the planar spin-orbit model: an elongated body on an eccentric orbit (e ≈ 0.1) turning in the plane under the planet's gravity-gradient torque; needs a Tier 6 body and Tier 5's extended-body pull (A6.6 lumps a body's pull, so a dumbbell stands in). The 3D tumble needs Tier 6's three-axis rotation |
| The Kirkwood gaps (1866 to 1867) against the asteroid counts by semi-major axis | plans/scenarios.md:58 | none | missing | asteroids as test bodies of the Sun-Jupiter problem, started across 2.0 to 3.5 AU, run for 10⁵ to 10⁶ years; the resonances 3:1, 5:2, 7:3, 2:1 emptied, the counts from the JPL small-body catalogue beside the run. Capabilities: a long restricted three-body run for many bodies (Tier 5's `LongRun` in floats, Tier 10's restricted problem) and a retrieved catalogue like `datasets/trojans.py`. Engine owner: Tier 10 |
| Laskar's chaotic solar system (1989), Lyapunov time about 5 million years | plans/tier10.md:91 (D10.21) | none | missing | the eight planets from JPL elements run for millions of years (Tier 5's `LongRun` in floats) and two twin runs; compute-bound, so a precomputed run like `predictions.precomputed` |
| The mine-shaft deflection (Reich, Freiberg 1831; E. H. Hall 1903) | plans/tier10.md:94 (D10.24, unverified) | none | missing | a body dropped down a shaft deflecting east of the plumb line by the Coriolis force (the planet may turn, A5.27 re-opening 13); depth and deflection of both experiments to trace |

## Tier 11a: charge and the Lorentz force

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Coulomb's torsion balance, 1785: pith balls on a needle, separations 36°, 18°, 8½°, torsion 36°, 144°, 575½° | notes/tier11a.md:31 to 55, 240; book/17-charges-at-rest-and-in-motion.md:9 to 62, 110, 332, 350 | none (`LIKE_AND_UNLIKE` is two bodies of 1 μC) | missing (the dataset `electrostatics.py` and the book's figure exist) | the balance: a needle on a torsion wire (a Tier 9 torsion spring, a Tier 6 needle), one ball fixed and one on the needle, charge shared by contact (each ball takes half), the micrometer turned to bring the balls closer, the three trials read against the chord-and-arm law (145.89°, 656.34°). Capability: charge division on contact. Engine owner: Tier 11a with Tier 9 |
| Cavendish's null test, 1772 to 1773 (δ < 1/50), Maxwell and MacAlister 1877 (1/21600), Plimpton and Lawton 1936 (2e-9), Williams, Faller and Hill 1971 | notes/tier11a.md:63 to 70, 237 to 239; book/17-charges-at-rest-and-in-motion.md:77 to 89 | `CAVENDISHS_SHELL`, `COULOMB_EXPONENT_BENT` | approximate: a 0.1 m shell of +1 μC; the four bounds as evidence rows | Cavendish's globe and hemispheres (dimensions to trace in Maxwell's 1879 edition) and Maxwell's electrometer bound; the shell's size changes nothing in the verdicts, so the gain is the apparatus alone |
| Ørsted's needle, July 1820: a compass beside a wire swings to about 45° at three quarters of an inch | notes/tier11a.md:107, 113; plans/tier11a.md:63 (D11a.7) | `OERSTEDS_NEEDLE` | approximate: the wire's 1.619 A is solved for 45° at 0.01905 m, the Earth's 17 μT is chosen, since the Copenhagen field of 1820 is unread (D11a.14) | the 1820 horizontal field from gufm1 (Jackson, Jonkers and Walker) and Ørsted's battery and wire; Tier 11a |
| Biot and Savart (1820): the push on a pole falls as 1/d from a long wire | notes/tier11a.md:107, 111; plans/tier11a.md:64 (D11a.8) | `WIRE_FIELD_FALLS_AS_ONE_OVER_R` | approximate: a 200 m wire of 10 A, seven probes | their oscillating needle at several distances, period against d, and their table of periods; to trace |
| Ampère's parallel currents (1820 to 1826) | notes/tier11a.md:107, 115; book/17-charges-at-rest-and-in-motion.md:195; plans/tier11a.md:65 (D11a.9) | `PARALLEL_CURRENTS_ATTRACT` | approximate: a proton at 1000 m/s beside a 1000 A wire; two wires are not run | two parallel wires as bodies carrying currents, the force per length μ₀ I₁ I₂/2π d and Ampère's null experiments. Capability: a current-carrying body in the Scene (a wire segment with a mass). Engine owner: Tier 11a |
| J. J. Thomson's balance of E and B (1897): m/e the same for every gas and cathode | notes/tier11a.md:163, 244; plans/tier11a.md:66 (D11a.10) | `THOMSONS_TUBE` | approximate: 10⁴ V/m and 1 mT across an electron at 10⁷ m/s; his tables are unread | his tube: cathode rays through plates and coils, the spot's deflection on the glass; the 1897 tables to read |
| Millikan's oil drop (1909, 1913): e = (4.774 ± 0.009) × 10⁻¹⁰ esu | notes/tier11a.md:165, 236; book/17-charges-at-rest-and-in-motion.md:302; plans/tier11a.md:67 (D11a.11) | `MILLIKANS_DROP` (evidence from `datasets/electron.py`) | approximate: a drop of 1 μm and 900 kg/m³ chosen, carrying 3 e, held still | a drop that falls and rises: Stokes drag with the viscosity of air at the chamber's temperature (D11a.15, to source), fall and rise times at a changing charge; Tier 9's dashpot for a linear drag and a Tier 12 viscosity. Engine owner: Tier 11a with Tier 9 |
| Geiger and Marsden's scattering (1909, 1913): N sin⁴(φ/2) constant for gold | notes/tier11a.md:244; plans/tier11a.md:68 (D11a.12) | none | missing (Table II unread) | alpha particles aimed at a gold nucleus with a spread of impact parameters, deflections counted by angle, N sin⁴(φ/2) flat. Capability: a beam of many particles with a binning of deflections (a histogram reading). Engine owner: Tier 11a, with the Scene's batch readings from Tier 12 |
| Neon's two isotopes (Thomson 1912; Aston 1919) | notes/tier11a.md:161 | `MASS_SPECTROMETER` | approximate: 20 u and 22 u at 10⁵ m/s across 0.1 T; no person is named in the text | Thomson's parabolas or Aston's mass spectrograph with its photographic plate and the line positions; to trace |
| The aurora (Birkeland and Størmer, 1896 to 1913; Van Allen 1958) | notes/tier11a.md:169; book/17-charges-at-rest-and-in-motion.md:286, 385 | `AURORA` | approximate: a proton at 5e4 m/s in a dipole of 2.2e5 A m² (scaled) | the Earth's dipole (8e22 A m²) and a solar-wind proton at 1 keV to 1 MeV, bounce period against the guiding-centre estimate; Størmer's allowed-region drawings. A scale problem for the step: dt of nanoseconds over minutes |
| Earnshaw's theorem (1842) | notes/tier11a.md:249; book/17-charges-at-rest-and-in-motion.md:140 | `EARNSHAWS_SADDLE` | approximate by nature | nothing |

## Tier 11b: induction (branch `wip/tier11b`; engine and datasets on `main`, no preset or lesson yet)

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Faraday's iron ring, 29 August 1831: a battery's circuit made and broken, a current pulsing in the second coil | plans/tier11b.md:48 (D11b.1); datasets/induction.py | `FARADAYS_RING` [11b] | approximate: "in air" (no iron) | the iron ring about 6 inches across, wound on its halves: a linear magnetic material (relative permeability) so that the ring carries the flux. Capability: a magnetizable medium. Engine owner: Tier 11b re-opened |
| Faraday's disc (autumn 1831) | plans/tier11b.md:49 (D11b.2) | none (`FARADAY_DISC` planned) | missing | a copper disc turned between magnet poles with sliding contacts at axle and rim, EMF = ½ B ω r²; Tier 11b with Tier 6 |
| Lenz's law (1834) | plans/tier11b.md:50 (D11b.3) | `MAGNET_INTO_A_RING`, `LENZ_REVERSED` [11b] | approximate: a 1 A m² magnet at 1 m/s into a 5 cm ring; the second is an alternate universe | Lenz's coils and galvanometer; his statement carries no figures |
| Henry's self-induction (1832): a long coil broken sparks more | plans/tier11b.md:51 (D11b.4) | none | missing | an inductor on a battery with a switch that breaks: the voltage L dI/dt across the gap; a switch with a gap capacitance or arc. Engine owner: Tier 11b circuit |
| E. Thomson's jumping ring (1887) | plans/tier11b.md:55 (D11b.8) | none (`JUMPING_RING` planned) | missing | an aluminium ring above a coil on alternating current: the ring leaps (a force from the induced current in the coil's field); Tier 11b |
| Magnet down a copper pipe (MacLatchy, Backman and Bogan 1993; Levin, da Silveira and Rizzato) | plans/tier11b.md:54 (D11b.7) | `MAGNET_DOWN_A_COPPER_PIPE` [11b] | exact for Levin, da Silveira and Rizzato's pipe: a 6 g magnet held to a few centimetres a second | nothing once merged |
| Kerst's betatron (1940, 2.3 MeV) | plans/tier11b.md:56 (D11b.9) | `BETATRON` [11b] | approximate: Kerst's 7.5 cm orbit, a proton and a chosen ramp (100 T/s) | Kerst's electron at 2.3 MeV on a 7.5 cm orbit with the field of the 1940 paper (to read) |
| Kohlrausch and Weber's discharges (1855 to 1856): the ratio of units, 3.107e8 m/s | plans/tier11b.md:52 (D11b.5); see Tier 11c | none | n/a: counted under Tier 11c | see Tier 11c |

## Tier 11c: fields that move

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Weber and Kohlrausch's Leyden-jar discharges (1856): the ratio of units 310 740 km/s; Maxwell's 1865 step to light | notes/tier11c.md:13 to 27; book/19-maxwells-equations-and-light.md:13, 15, 46 to 61, 384 | `SHEETS_IN_ONE_DIMENSION` (evidence: the speeds measured beside 1/√(μ₀ε₀)) | approximate: the run is a sheet's field at c; the discharges are evidence rows | the five discharges: a Leyden jar of known capacity discharged through a galvanometer, the ratio E/2τ read five times (the ballistic swing and its period): a capacitor and a galvanometer in Tier 11b's circuit with a ballistic reading |
| Fizeau's toothed wheel, 1849 (314 858 km/s, as Maxwell quoted it) | notes/tier11c.md:22, 32; book/19-maxwells-equations-and-light.md:57, 66 | none | missing | a wheel of 720 teeth turning fast enough to close the gap between the light's departure and return over 8633 m (the apparatus is in `LIGHT_SPEED_APPARATUS`); a pulse in the Scene crossing a path and meeting a Tier 6 wheel. Capability: a light pulse as a body crossing a path (Tier 11d rays with timing). Engine owner: Tier 11d, with Tier 6 |
| Foucault's turning mirror, 1862 (298 000 km/s) | notes/tier11c.md:24 to 40; book/19-maxwells-equations-and-light.md:57 | `FOUCAULT_SPEED_OF_LIGHT_1862` (Tier 11d) | exact for the geometry: a pulse over 20 m of air to a mirror and back, 133.5 ns, the mirror's turn read as an angle | the mirror's turning speed and the displacement of the returned image from *C. R.* 55, p. 501 (the line of experiment was 4 to 20 m, the bound on corrections 500 000 m/s); nothing else |
| Rømer, 1676 | notes/tier11c.md:21, 448; book/19-maxwells-equations-and-light.md:15 | `ROEMER_LIGHT_TIME` [kepler] | n/a: counted under Tier 5 | see Tier 5 |
| Hertz's waves, 1887 to 1888: oscillations of the order of a hundred-millionth of a second in an open wire circuit; waves along a wire reflected from a wall; 320 000 km/s | book/19-maxwells-equations-and-light.md:145 to 155, 390; notes/tier11c.md:448; plans/scenarios.md:59 | none (`CAVITY_STANDING_WAVE` is a 2.447 GHz oven cavity, a different apparatus) | missing (named in the notes as a next commit) | a spark-gap oscillator (a damped LC pulse) driving a wire, a reflecting wall, nodes found by a resonator; the standing wave's node spacing gives λ/2 and the speed λ/T. Capability: a circuit-driven current source on the grid (Tier 11b's LC coupled to Tier 11c's grid). Engine owner: Tier 11c |
| Maxwell's displacement current (1861 to 1865): the charging capacitor | book/19-maxwells-equations-and-light.md:79 to 99, 354 | `WITHOUT_DISPLACEMENT_CURRENT` (an alternate universe) | missing: the capacitor case itself | a wire charging a pair of plates on the grid: the loop integral of B over a flat surface and over a bulging one gives one value only with ε₀ ∂E/∂t. Tier 11c |
| Laplace on the speed of gravitation (1805; lower limit 7 × 10⁶ c) and GW170817 (2017, 1.74 ± 0.05 s after the gamma rays) | notes/tier11c.md:322 to 345, 361, 386 to 388; notes/tier13b.md:301 | `GRAVITY_AT_LIGHT_SPEED` (evidence from `datasets/gravity_speed.py`) | approximate: two Suns 1.5e11 m apart; Laplace's binaries and gravific fluid are not run | Laplace's own model (the gravific fluid at speed c_g streaming through the moving body, aberrated) in `retarded`; his three binaries (the notes' next commit) |
| Heaviside (1888), Liénard (1898), Wiechert (1900), Larmor (1897) | notes/tier11c.md:194 to 229 | `RETARDED_NEWS`, `DIPOLE_RADIATES`, `RADIO_ANTENNA_RADIATES` | approximate by nature | nothing |
| Yee (1966) and the Courant limit (Courant, Friedrichs and Lewy, 1928) | book/interlude-e-fields-on-a-grid.md:12, 102, 242, 302 | `PULSE_CROSSES_THE_GRID` | missing: the Courant blow-up above S = 1/√d | a run at S = 1.1 that grows without bound beside S = 0.99; the engine refuses a larger S (A11.36), so a Scene `bend` on that check, in a logged re-opening. Tier 11c |

## Tier 11d: optics (no tier note on `main`; the register is `plans/tier11d.md`)

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Newton's prism (1666; *Opticks* 1704): white light spread into a spectrum | plans/tier11d.md:11 to 20 | `NEWTONS_PRISM` | approximate: an equilateral N-BK7 prism near least deviation, violet 39.85°, red 38.28° | Newton's own prism angle and distances (the experiment of the 1672 letter), his glass's dispersion; to trace in the *Opticks* |
| Descartes's rainbow (*Les Météores*, 1637): refraction 187 to 250, bows 41°30′ and 51°54′, with the Sun's 17′ at 41°47′ and 51°37′ | plans/tier11d.md:46 (D11d.5), 104 | `RAINBOW_FROM_A_DROP` | approximate: IAPWS water, the bow at 42.08°; Descartes is evidence | the same scene with n = 250/187 = 1.3369 and the Sun's 17′ half-width reproduces his 41°47′: a second preset, no new capability (`scene.set_index` exists) |
| Ptolemy's table of refraction (*Optics* Book V, second century): air into water 10° to 80° | plans/tier11d.md:42 (D11d.1), 56 to 76 | `PTOLEMY_AGAINST_SNELL` | exact: the eight rays against his table | nothing |
| Kepler's telescope (*Dioptrice*, 1611) and the compound microscope (Hooke's *Micrographia*, 1665) | plans/tier11d.md; presets `KEPLERS_TELESCOPE`, `COMPOUND_MICROSCOPE` | `KEPLERS_TELESCOPE`, `COMPOUND_MICROSCOPE` | approximate: 0.5 m and 0.05 m lenses; an objective of 10.7 mm and an eyepiece of 26 mm | Kepler's lens focal lengths from the *Dioptrice* and Hooke's instrument from the *Micrographia*; to trace |
| Brewster (1815): "the index of refraction is the tangent of the angle of polarisation"; water 53°11′ calculated, 52°45′ observed | plans/tier11d.md:49 (D11d.8) | `BREWSTERS_ANGLE` | approximate: water at 40°, 53.12°, 70°; Brewster is the evidence | his seventeen bodies' indices (a table in the 1815 paper) run one at a time |
| Foucault, 6 May 1850: light slower in water than in air (deviation observable to 1/30) | plans/tier11d.md:51 (D11d.10) | `LIGHT_SLOWER_IN_WATER` | exact for the comparison of 3 m of water with 3 m of air; the turning mirror's speed is not run | the mirror's rotation (Tier 6) and the tube's length from *C. R.* 30, 551 (D11d.10) |
| Michelson and Morley (1887): paths of 11 m, 2 × 10⁷ wavelengths, 0.4 fringe expected, under 0.02 seen | notes/tier13b.md:15, 347; plans/tier13b.md:82 (D13.2) | `MICHELSON_ON_A_MOVING_EARTH` (Tier 11d), `GALILEOS_UNIVERSE` (evidence) | exact: 11 m arms, the still ether at 30 km/s, turning through a right angle | nothing |
| Young's double slit (1801; wavelengths, Bakerian Lecture 1802) and Newton's rings (*Opticks* II) | plans/tier11d.md:43 to 44 (D11d.2, D11d.3), 79 to 96 | none (`YOUNGS_DOUBLE_SLIT` and `NEWTONS_RINGS` planned) | missing | scalar waves through two slits and a film of air between a lens and a plate: the fringes and rings counted against Young's table of wavelengths (red 0.0000266 inch to violet 0.0000167 inch). Capability: the wave bench (Airy's sum for films, the Fresnel-Kirchhoff integral). Engine owner: Tier 11d, `wip/tier11d-scene` unfinished |
| Arago's bright spot (1819): Poisson's refutation turned into Fresnel's proof, the shadow of a 2 mm disc | plans/tier11d.md:45 (D11d.4), 94 to 96 | none (`ARAGOS_SPOT` planned) | missing | the shadow of a 2 mm disc by the Fresnel-Kirchhoff integral, the centre bright at every distance where the Fresnel approximation holds; the same wave bench |
| Airy's supernumerary bows (1838) | plans/tier11d.md:106 | none | missing | the rainbow by waves (Airy's integral) beside the ray bow; the same wave bench |
| Anti-reflection coating (Dodge's index of magnesium fluoride, 1.37771) | plans/tier11d.md:52 (D11d.11) | none (`ANTI_REFLECT` planned) | missing; not a historical example by date | a quarter-wave film on glass: Airy's sum; the wave bench |

## Tier 12: many bodies

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Boyle's J-tube (1662): air shut at 48, 24 and 12 spaces bears 29 2/16, 58 13/16 and 117 9/16 inches of mercury | notes/tier12.md:3, 37, 623; book/01-numbers.md:183 | `BOYLES_J_TUBE` (evidence from `datasets/thermal.py`) | approximate: 200 hard discs at 288.15 K in tubes of 48, 36, 24, 16, 12 spaces of 8 nm; Boyle's column D stands beside the run | the engine's discs carry no atmosphere or mercury; the comparison is of pressure ratios, which the evidence panel gives. An exact scene is the tube with a mercury column (Tier 9 or Tier 12 with a weight on a piston); the ratios are the test |
| Maxwell (1860) and Boltzmann (1872): the distribution of speeds | notes/tier12.md:77 to 83 | `MAXWELL_BOLTZMANN_FROM_ONE_SPEED` | approximate by nature | nothing |
| Miller and Kusch (1955): thallium atoms through a slit and a velocity selector | notes/tier12.md:85 to 97, 671 | `MILLER_KUSCH_1955`, `MILLER_KUSCH_BEAM` | approximate: 400 atoms, an oven at 870 K chosen, a slit 4 nm wide; the points are read from a scan in a secondary paper | the primary figure, the oven temperature and the selector's slot geometry from *Phys. Rev.* 99, 1314 |
| Carnot's engine (*Réflexions*, 1824) and Clausius (1854); the heat-engine bound | notes/tier12.md:103 to 140, 660 | `CARNOT_ENGINE`, `CARNOT_SLOW_AND_FAST` | approximate: 600 K and 300 K, a piston at 1.75 m/s | Carnot's own steam engine has no figures to match |
| Stirling's regenerator (1816) and Otto's cycle (1876) | notes/tier12.md:166 to 174 | `STIRLING_ENGINE`, `OTTO_ENGINE` | approximate: compression ratio r = 2; molecules | a preset at a real engine's compression ratio with diatomic molecules (five degrees of freedom, γ = 1.4) and that engine's measured efficiency beside it, to trace |
| Curzon and Ahlborn (1975): three power stations, Carnot's bound and the efficiency at greatest power | notes/tier12.md:152 to 164, 661 | `POWER_STATIONS` (evidence from `datasets/engines.py`) | exact: the plants' temperatures and efficiencies from their Table I | nothing |
| Andrews's carbon dioxide (1869): gas to liquid without boiling above 31 °C; van der Waals's equation (1873) | notes/tier12.md:234 to 266, 659 | `ANDREWS_CARBON_DIOXIDE`, `CONTINUITY_OF_STATES`, `VAN_DER_WAALS_ISOTHERM`, `CRITICAL_ISOTHERM` | approximate: carbon dioxide at 0 °C with Span and Wagner's modern critical constants; Andrews's own isotherms are not run | Andrews's table of volumes against pressure on his isotherms (13.1 °C to 48.1 °C, 1869) to trace in the *Phil. Trans.* paper |
| Maxwell's demon (1867), Szilard's engine (1929), Landauer's erasure (1961), Bennett | notes/tier12.md:268 to 288, 529, 658 | `DEMON_WHO_NEVER_FORGETS`, `SZILARD_ENGINE`, `SZILARD_IN_A_HURRY`, `DEMON_PAID_NOTHING` | approximate by nature: an argon atom at 300 K, k T ln 2 = 2.871e-21 J; Maxwell's door between two boxes is not run | Maxwell's two boxes with a door and a demon sorting fast from slow (a hot box and a cold box from one); Tier 12, the demon module exists |
| Ehrenfest's urns (1907), the recurrence (Poincaré 1890, Zermelo 1896), Loschmidt's reversal (1876), Kac's ring (1947) | notes/tier12.md:208 to 226, 655 | `EHRENFEST_URNS`, `EHRENFEST_RECURRENCE`, `KAC_RING`, `KAC_RING_BACKWARDS` | approximate: 100 balls in the urns and a ring of chosen size; none of the three papers sets a size | nothing |
| Brown (1827), Einstein (1905), Ornstein (1917): the jitter of grains in water | notes/tier12.md:294 to 316, 664 | `BROWNIAN_GRAINS_IN_SPACE`, `GRAINS_NO_MOLECULE_KICKS` | approximate by nature | Brown's pollen grains of *Clarkia pulchella*, with sizes to trace |
| Perrin's grains (1908 to 1916): 500 displacements of 30 s, gamboge of radius 0.367 μm, rings of 7.84 μm, N = 6.88 × 10²³ | notes/tier12.md:331 to 346, 639 | `PERRINS_RINGS` (evidence from `datasets/brownian.py`) | approximate: his grain size and 500 displacements; water at 1.0 mPa s and 293.15 K chosen | Perrin's own temperature and viscosity (the 1909 memoir) |
| Chaudesaigues's grains (1908; radius 0.212 μm, 17 °C, ξ² = 50.2 μm² at 30 s) | notes/tier12.md:344 | `CHAUDESAIGUES_ON_A_LINE` | approximate: the radius and temperature his; the viscosity (0.011 poise) to check | nothing once the viscosity is set from Perrin 1909, p. 60 |
| Perrin's atmosphere of grains: the count falls by e over k T/(m′ g) (sedimentation equilibrium) | notes/tier12.md:603 (A12.88) | none (the assumption is registered, no preset) | missing | grains in a column of water under gravity and buoyancy, the number against height, a gravity field on the Tier 12 gas and a buoyant mass m′. Tier 12 |
| Maxwell's viscosity of air (Bakerian Lecture 1866, Table IV): independent of the pressure over a hundredfold range; η ∝ T (ratio 1.2624 against 1.2605) | notes/tier12.md:356 to 397, 642 | `FOURIERS_LAW` (evidence from `datasets/transport.py`) | approximate: heat across a gas; the viscosity is evidence only | viscosity run in the gas: a sheared gas between a moving and a fixed wall (Couette), the force read at two densities; Maxwell's oscillating disc is a Tier 6 body in a Tier 12 gas. Tier 12 transport |
| Fourier's law of heat (1822) | notes/tier12.md:378 | `FOURIERS_LAW` | approximate: argon between 450 K and 150 K walls 150 nm apart | nothing |
| Newton's speed of sound (1687, 979 ft/s), Laplace's adiabatic correction (1816), Moll and van Beek (1822 to 1823, 332.05 ± 0.33 m/s); Derham (1708) | notes/tier12.md:405 to 452, 647 | `NEWTON_AGAINST_LAPLACE`, `SOUND_IN_A_NARROW_TUBE`, `SOUND_WITHOUT_MEETINGS` | approximate: argon in channels of 264 discs; the two measurements are evidence for air | the speed in air from a gas of diatomic molecules (five degrees of freedom) at 0 °C, or Newton's and Laplace's γ as inputs to the estimate; Derham's figures to trace |
| Rankine (1870) and Hugoniot (1887): the shock front | notes/tier12.md:433 | `PISTON_SLOW_AND_SLAMMED` | approximate by nature | nothing |
| The Ising model (1925), Curie's iron (1895), Onsager (1944), Kaufman (1949), Yang (1952), Metropolis (1953) | notes/tier12.md:491 to 521 | `ISING_ORDER_AND_DISORDER`, `ISING_ONSAGERS_TEMPERATURE`, `ISING_SPONTANEOUS_MAGNETIZATION`, `ISING_EVERY_STATE_COUNTED`, `ISING_HYSTERESIS`, `ISING_CHAIN_NEVER_ORDERS` | exact for the model: kT_c/J = 2/ln(1 + √2) = 2.269185, Yang's m = [1 − sinh⁻⁴(2J/kT)]^(1/8) | Curie's iron: the transition at 770 °C is not an Ising lattice; the real magnets' exponents are evidence in `datasets/ising.py` |
| Alder and Wainwright (1957 to 1959): hard spheres and discs freeze | notes/tier12.md:662 | none (`CROWDED_WALLS`, `IDEAL_GAS_LAW` are dilute and dense gases) | missing | hard discs at a packing fraction near 0.70 (disc fluid to solid); the pressure against density showing the transition. Tier 12 core: the gas runs 200 to 400 discs; a few thousand are needed |
| Kelvin's age of the Earth (1862, 20 to 100 million years) against radioactivity (Rutherford 1904) | plans/scenarios.md:60 | none | missing | conduction in a cooling sphere (Fourier's law for a solid, the heat equation by the engine's transport or a lattice of cells), Kelvin's 98 My, then a radioactive heat source; an exponential decay law and a conduction run. Engine owner: Tier 12 transport for the solid, with a decay law that Tier 14 would own |

## Tier 13b: special relativity

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Michelson and Morley (1887) | notes/tier13b.md:15, 335, 347; plans/tier13b.md:82 | `MICHELSON_ON_A_MOVING_EARTH` (Tier 11d), `GALILEOS_UNIVERSE` (evidence) | n/a: counted under Tier 11d | see Tier 11d |
| Bertozzi's electrons (1964; the run of 1962): 0.5, 1, 1.5, 4.5, 15 MeV over 8.4 m | notes/tier13b.md:11 to 13, 235 to 248, 402 | `ELECTRONS_AT_THE_ULTIMATE_SPEED`, `ELECTRON_THROUGH_A_MEGAVOLT` | exact: his five energies and flight path; the error bars are still to be read from his figure, so the verdicts are undecided | the bars (D13.1) |
| The CERN muon storage ring (Bailey et al. 1977): γ = 29.33, τ⁺ = 64.419 ± 0.058 μs, τ⁻ = 64.368 ± 0.029 μs | notes/tier13b.md:75 to 80, 348 | `MUONS_AT_GAMMA_29` | exact | nothing |
| Muons on Mount Washington (Frisch and Smith 1963): 563 an hour at 0.9952 c, 1907 m up, dilation factor 8.8 ± 0.8 | notes/tier13b.md:83 to 91, 349, 402 | `MOUNT_WASHINGTON_MUONS` | exact for the fall and the clocks; the sea-level count is to be read | Frisch and Smith's sea-level count (D13.6) |
| Rossi and Hall's muons at Denver and Echo Lake (1941) | plans/tier13b.md:85 (D13.5) | none | missing | muons counted at two altitudes, the softer group decaying about three times faster; the same Scene as Mount Washington with Denver's and Echo Lake's heights (to trace) |
| Hafele and Keating (1971): caesium clocks flown round the world, −59 ± 10 ns eastward and +273 ± 7 ns westward | plans/tier13b.md:87 (D13.7) | none (`AROUND_THE_WORLD_CLOCKS` planned) | missing | the kinematic part (−184 ns, +96 ns) needs the turning Earth's frame (A5.27 re-opening 13) and the flight speeds, Tier 13b; the gravitational part (144 ns, 179 ns) is general relativity (weak field), owned by the Tier 15 plans |
| GPS clocks (Ashby 2003): 7.2 μs a day lost to speed, 45 μs gained from height, 38 μs net | notes/tier13b.md:322 to 327, 351, 416 | `GPS_CLOCK` | exact for the speed part: orbit of semi-major axis 26 561.75 km; the height part is general relativity | the gravitational share, from Tier 15's weak-field clock |
| Ives and Stilwell (1938) and Kennedy and Thorndike (1932): the three tests Robertson (1949) used to fix the Lorentz transformation | notes/tier13b.md:190 to 193, 402; plans/tier13b.md:83 to 84 (D13.3, D13.4) | none | missing | Ives-Stilwell: hydrogen canal rays at 6700 to 20 755 V seen forward and backward, the line's shift λβ²/2 (the engine has the Doppler formula in `lorentz.py`: a preset reading forward and backward lines); Kennedy-Thorndike: a Michelson interferometer with unequal arms watched over months as the Earth's velocity changes (Tier 11d's wave bench with a time-varying velocity) |
| Fizeau's moving water (1851; repeated by Michelson and Morley in 1886): fringes moved 0.23 | plans/tier13b.md:91 (D13.11) | none | missing | light along tubes of 1.487 m with water at 7.059 m/s: Fresnel's drag coefficient 1 − 1/n² against the relativistic composition of velocities; a moving medium in the optics Scene. Engine owner: Tier 11d with Tier 13b composition |
| Alväger and others (1964): gamma rays of pions at 0.99975 c travel at c | notes/tier13b.md:27; plans/tier13b.md:92 (D13.12) | none | missing | the source moving at 0.99975 c emitting a pulse: the pulse's speed measured over a known path, 2.9977 ± 0.0004 × 10⁸ m/s, against Galileo's sum (≈2 c). Tier 13b, no new capability |
| Rogers, McReynolds and Rogers (1940): β-particles of radium B, momentum and speed against γ m v | plans/tier13b.md:93 (D13.13) | none | missing | the same scene as Bertozzi with their three groups; to trace |
| Cockcroft and Walton (1932): lithium-7 struck by protons splits into two alpha particles carrying about 17 MeV | plans/tier13b.md:98 (D13.18); notes/tier13b.md:287 | none (`collisions.emit` is the mechanism) | missing | the rest-mass loss times c² shared by two alphas; atomic masses in `datasets/particles.py` (to add 7Li, 4He). Tier 13b |
| Einstein's twins as Langevin posed them (1911) | notes/tier13b.md | `TWIN_PARADOX` | approximate: 10 years at home, 6 on board | Langevin's journey (a speed near c; γ about 100 000 is the usual retelling), to trace |
| Gamow's Mr Tompkins (1940) | notes/tier13b.md:337 | `MR_TOMPKINS_TOWN` | approximate: light at 10 m/s; Gamow's speed to trace | the book's light speed and the town's street lengths |
| The rod in a shorter barn (Rindler's ladder paradox, 1961) | notes/tier13b.md:402 | `BARN_AND_POLE` | approximate by nature: a 20 m pole and a 10 m barn | the crushed pole simulated as pieces joined at their speed of sound (named in the notes as planned) |
| Galileo's sum of velocities against Einstein's | notes/tier13b.md:30, 214 | `GALILEOS_UNIVERSE`, `HEAVIER_WHEN_STUCK` | approximate by nature | nothing |

## Summary: counts per tier

One row per historical example; a row that another tier already counts (Boyle in Tiers 0 and 12, Michelson and Morley in Tiers 11d and 13b, Rømer in Tiers 5 and 11c) is marked "n/a: counted under Tier N" and left out. Alternate universes are left out. "b" columns count the examples whose best preset exists only on an open branch.

| Tier | Exact | Exact, on a branch | Approximate | Approximate, on a branch | Missing | Examples |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 4 | 0 | 3 | 7 |
| 1 | 0 | 1 | 5 | 2 | 2 | 10 |
| 2 | 0 | 0 | 5 | 1 | 1 | 7 |
| 3 | 0 | 0 | 0 | 0 | 2 | 2 |
| 4 | 0 | 1 | 1 | 1 | 1 | 4 |
| 5 | 1 | 6 | 3 | 4 | 4 | 18 |
| 6 | 2 | 0 | 2 | 0 | 5 | 9 |
| 7 | 0 | 1 | 4 | 1 | 1 | 7 |
| 8 | 0 | 0 | 3 | 0 | 3 | 6 |
| 9 | 0 | 0 | 5 | 0 | 0 | 5 |
| 10 | 0 | 0 | 8 | 0 | 6 | 14 |
| 11a | 0 | 0 | 9 | 0 | 2 | 11 |
| 11b | 0 | 1 | 1 | 2 | 3 | 7 |
| 11c | 1 | 0 | 3 | 0 | 4 | 8 |
| 11d | 3 | 0 | 4 | 0 | 4 | 11 |
| 12 | 2 | 0 | 15 | 0 | 3 | 20 |
| 13b | 4 | 0 | 4 | 0 | 7 | 15 |
| All | 13 | 10 | 76 | 11 | 51 | 161 |

Reading the counts. Of 161 examples, 23 have an exact preset (13 on `main`, 10 only on an open branch), 87 an
approximate one (76 on `main`, 11 on a branch) and 51 none. Exact presets cluster where a dataset and a branch exist:
Tier 5 on the three Newton's-world branches (six), Tier 13b (four), Tier 11d (three). Tiers 0 to 4 have no exact
preset on `main`: their examples (Galileo, Zeno, Leibniz, Newton's pendulums) are shown with chosen numbers.
Approximate presets that need no new engine capability (a second scene with the historical figures) are the cheapest
route to "exactly that example": the Descartes rainbow at n = 250/187, Slinky B on the Earth, Foucault's cellar
pendulum, the double pendulum against Shinbrot's lambda, Chaudesaigues's viscosity, Perrin's own temperature.

## Merge first

Twenty-one examples have their best preset only on an open branch (10 exact, 11 approximate). Merging the branches
in this order puts those presets on `main` with no new work: `wip/newtons-world-kepler` (Mars, Rømer, the third law,
the moons, the Earth's flattening), `wip/newtons-world-predictions` with `wip/neptune` (Halley, Neptune, Cavendish,
Mercury), `wip/collision-scenarios` (Huygens and Wren, Newton's pendulums, Robins, the cradle, the stack, the crumple
zone), `wip/tier1-curvilinear` (Huygens's *De vi centrifuga*, the Moon's centripetal acceleration), `wip/tier11b`
(the pipe, Lenz, Faraday's ring in air, the betatron). `wip/tides` holds data files only. `wip/lessons-2-6-final`
failed its review and holds `HAMMER_AND_FEATHER` and `NEWTONS_CANNON`.

## Proposed build tasks

Each task is bounded to about 4 to 6 presets in one file, with the explainers, the evidence rows and the dataset
modules they need. A task that adds an engine capability is a logged re-opening of the tier named (CLAUDE.md rule 5)
and starts with its failing test (rule 4). Rungs follow `.claude/skills/delegation/SKILL.md`: a task with a Scene or
engine capability starts at rung 3, a preset on an existing engine at rung 2. Every figure is traced to its source
before a preset uses it (`docs/guides/data.md`), and a figure that stays untraced is labelled undecided.

### Tiers 0 to 8

B1. The history of numbers and small mechanics (`simulation/presets/tier0_history.py`, rung 3). Presets:
`PATRIOT_CLOCK` (Dhahran 1991), `MARS_CLIMATE_ORBITER` (the lbf s mix, Tier 2), `SPEED_PROPORTIONAL_TO_DISTANCE`
(Galileo refutes Sagredo's rule), `GALILEOS_FOLIO_107V` (the eight distances in punti, exact), `LEIBNIZ_LIVING_FORCE` (Tier 3); all five built on
`wip/hist-b1`. `EULERS_1768_EXAMPLE` is not built: Euler's examples give no figures and no step sizes (decision of
2026-10-08). Capabilities: a clock register that chops to 24 fractional bits (Tier 0
re-opening, with its declared drift of 0.1 × 2⁻²⁰ s a tick); a first-order rate law v = κx for a body without a mass
(Tier 0 re-opening of A0.14); the punto and Galileo's time unit as units. Data: GAO 1992 and Skeel 1992, the
Mishap Investigation Board, `datasets/galileo.py`.

B2. Rolling and dissipation (`simulation/presets/tier3_history.py`, rung 3). Presets: `GALILEOS_FOLIO_116V`
(the ramp, the shelf and the table, five heights), `JOULES_PADDLE` (Table IX of 1849), `NEWTONS_BUCKET`,
`TARTAGLIA_AND_DRAG` (range tables beside a drag model), `BRACHISTOCHRONE_ON_A_BENCH` (eight tracks, Tier 10).
Capabilities: a rolling constraint for a ball (Tier 6 inertia with Tier 8 contact friction); an account of work
dissipated into a fluid that warms at its heat capacity (Tier 3 re-opening, with Tier 9's dashpot for the paddle); a
free surface of water in a turning frame (Tier 12 discs as a fluid or an analytic surface); a quadratic drag law
(Tier 9 re-opening). Data: Joule's five series (new module `datasets/joule.py`), `datasets/descents.py`.

B3. Newton's world, the rest (`simulation/presets/tier5_newton_2.py`, rung 3). Presets: `NEWTONS_MOON_TEST`
(his Paris feet, 59 to 60⅓ radii, 15 1/12 feet a minute), `SCHIEHALLION` (Maskelyne and Hutton), `NEWTONS_MOUNTAIN`
(77″), `TIDES_OF_THE_MOON_AND_SUN` (M2, S2, spring and neap, NOAA constituents from `wip/tides`),
`GALILEOS_MOONS_JANUARY_1610` (the *Sidereus nuncius* nights, as seen from the Earth), `MAUPERTUIS_ARC`
(Lapland and Peru). Capabilities: gravitation from an extended body by quadrature over cells (Tier 5 re-opening); an
observer's sky view in the readings (angle against time); the tide-raising field on a turning planet (A5.27
re-opening 13). Depends on merging `wip/newtons-world-kepler` for the moons and the Earth's figure.

B4. Three-axis rotation (`simulation/presets/tier6_3d.py`, rung 4). Presets: `TENNIS_RACKET_FLIP` (Euler's
equations and the intermediate axis), `POINSOT_CONSTRUCTION`, `TOUTATIS_TUMBLES` (4.60 × 2.40 × 1.92 km, 5.41 d and
7.35 d), `MOON_LIBRATION` (free libration 1056.13 d against the model's 1045.29 d), `PRECESSION_OF_THE_EQUINOXES`
(50.3″ a year from the Sun's and Moon's torque on the bulge). Capabilities: a body turning in three axes (inertia
tensor, quaternion state, body-frame Euler equations, ranges proven), the gravity-gradient torque on a body with a
shape, an oblate body's J₂ (Tier 6 re-opening; the spec's "3D rotation stays out until a 3D scenario is written"
is met here by Toutatis).

B5. Contact and friction history (`simulation/presets/tier8_history.py`, rung 3). Presets:
`AMONTONS_STRING_AND_WEIGHT` (his apparatus, exact), `COULOMBS_REPOSE` (static friction growing with the time at
rest), `EULERS_SLOWLY_TILTED_PLANE`, `LEONARDOS_QUARTER`, `BOWDEN_AND_TABOR_ASPERITIES`,
`ICE_SPHERES_AND_SATURNS_RINGS` (restitution falling with speed, Bridges, Hatzes and Lin), `DESCARTES_RULES_OF_IMPACT`
(Tier 4). Capabilities: a pulley as a joint (Tier 8); a static coefficient that is a function of the rest time
(Tier 8 re-opening); a velocity-dependent restitution (Tier 7 re-opening); a collision law switch to Descartes's
rules (Tier 4 re-opening, through `scene.bend`). Data: Coulomb's woods, Leonardo's rule and the ice experiment's
table to trace first.

### Tiers 9 and 10

B6. Pendulums, frames and chaos (`simulation/presets/tier10_history.py`, rung 2). Presets: `FOUCAULTS_CELLAR`
(2 m, 5 kg), `KAMERLINGH_ONNES_1879` (1.5 m and Airy's precession), `NEWTONS_WEIGHT_AND_MASS_BOXES` (11 ft threads),
`SHINBROTS_DOUBLE_PENDULUM` (140° and 170° beside lambda = 7.5 ± 1.5 per second), `CYCLOIDAL_CHEEKS` (Huygens),
`REICH_MINE_SHAFT`. Capabilities: a pendulum on cheeks as a Tier 10 kind; a linear drag law on a Lagrangian system
(Tier 9 dashpot); a dropped body on the turning planet (A5.27 re-opening 13). Data exists for the cellar
(`foucault_1851.py`) and Shinbrot (`chaos.py`); Reich and Hall to trace.

B7. Orbits, stability and the planets (`simulation/presets/tier10_orbits.py`, rung 3). Presets:
`HENON_HEILES_SECTIONS` (regular below about 1/8, chaotic above), `NEWTONS_APSIDAL_ADVANCE` (the exponent
2 4/243, 3°3′ a turn), `STEPHENSON_KAPITZA_PENDULUM`, `HYPERION_TUMBLES` (planar spin-orbit, Wisdom, Peale and
Mignard), `LASKAR_LYAPUNOV` (the eight planets, twin runs, a precomputed long run), `KIRKWOOD_GAPS` (the asteroid counts against the 3:1, 5:2 and 2:1 resonances).
Capabilities: a potential kind in `add_lagrangian_system`; the planar spin-orbit torque on a dumbbell (A6.6 lumps a
body's pull, so the torque on two lumps stands in); Tier 5's `LongRun` for the planets.

### Tier 11

B8. Charges and the first measurements (`simulation/presets/tier11a_history.py`, rung 3). Presets:
`COULOMBS_BALANCE` (three trials, 36°, 18°, 8½°), `GEIGER_MARSDEN_SCATTERING` (N sin⁴(φ/2) for gold),
`AMPERES_TWO_WIRES`, `MILLIKANS_DROP_FALLING_AND_RISING` (Stokes drag, the air's viscosity), `THOMSON_NEON_PARABOLAS`
(Thomson 1912, Aston 1919), `CAVENDISHS_GLOBE` (his hemispheres). Capabilities: charge division on contact; a
torsion spring (Tier 9) on a needle (Tier 6); a beam of many particles with a histogram of deflections; a
current-carrying body in the Scene (Tier 11a); Stokes drag with Cunningham slip. Data: `electrostatics.py` exists;
Geiger and Marsden's Table II, Millikan's runs and Thomson's tables are unread (`docs/project/sources/TO_READ.md`).

B9. Induction, finished (`simulation/presets/tier11b.py` on `wip/tier11b`, rung 3). Presets: `FARADAY_DISC`,
`HENRYS_SPARK`, `JUMPING_RING` (Thomson 1887), `FARADAYS_IRON_RING` (the ring with iron, upgrading the air case),
`WEBER_KOHLRAUSCH_DISCHARGES` (the five Leyden-jar discharges and a ballistic galvanometer). Capabilities: a linear
magnetizable medium (Tier 11b re-opening); a switch with a gap capacitance for the break; a ballistic galvanometer
reading. Merge `wip/tier11b` before starting.

B10. The wave bench (`simulation/presets/tier11d_waves.py`, rung 4). Presets: `YOUNGS_DOUBLE_SLIT` (the table
of wavelengths), `NEWTONS_RINGS`, `ARAGOS_SPOT` (a 2 mm disc), `AIRYS_RAINBOW_BOWS`, `ANTI_REFLECT`,
`DESCARTES_RAINBOW` (n = 250/187, 17′ Sun, no new capability). Capabilities: Airy's sum for films and the
Fresnel-Kirchhoff integral by Gauss-Legendre quadrature with proven ranges (the unfinished `wip/tier11d-scene`).

B11. Light's speed and the grid (`simulation/presets/tier11c_history.py`, rung 3). Presets: `FIZEAUS_WHEEL`
(720 teeth, 8633 m), `HERTZS_STANDING_WAVES`, `THE_CHARGING_CAPACITOR` (Ampère with and without Maxwell's term),
`COURANT_BLOWS_UP` (S above 1/√d), `KENNEDY_THORNDIKE` (unequal arms over months), `FIZEAUS_MOVING_WATER` (fringes
0.23, Fresnel's drag against velocity composition). Capabilities: a light pulse as a body crossing a path and
meeting a Tier 6 wheel; a circuit-driven current source on the grid (Tier 11b's LC with Tier 11c's grid); a `bend` on
the Courant check (A11.36); a moving medium in the optics Scene (Tier 11d with Tier 13b composition).

### Tiers 12 and 13b

B12. Many bodies, the rest (`simulation/presets/tier12_history.py`, rung 3). Presets: `PERRINS_ATMOSPHERE`
(grains in a column), `ALDER_WAINWRIGHT_FREEZING` (hard discs near a packing fraction of 0.70), `KELVINS_COOLING_EARTH`
(98 million years against a radioactive source), `MAXWELLS_SHEARED_GAS` (viscosity at two densities, Table IV),
`MAXWELLS_TWO_BOXES` (the demon sorting fast from slow), `ANDREWS_ISOTHERMS_1869`. Capabilities: gravity and
buoyancy on the Tier 12 gas; a few thousand discs at an acceptable speed (the speed session's profile); conduction in
a solid sphere; a sheared gas between two walls; a decay law (Tier 14's, so a stand-in exponential until then).

B13. Special relativity, the experiments (`simulation/presets/tier13b_history.py`, rung 2). Presets:
`ROSSI_HALL_MUONS` (Denver and Echo Lake), `HAFELE_KEATING_KINEMATIC` (the kinematic part, −184 ns and +96 ns),
`IVES_STILWELL`, `ALVAGER_PION_GAMMA_RAYS` (c from a source at 0.99975 c), `ROGERS_BETA_PARTICLES`,
`COCKCROFT_WALTON` (lithium and the 17 MeV). Capabilities: none new in Tier 13b; Hafele and Keating's flights need the
turning planet's frame (A5.27 re-opening 13), and their gravitational part waits for the general-relativity tier.
Data: Rossi and Hall's counts, Rogers's three groups and the atomic masses of 7Li and 4He to read or add.

## Not audited

- Chapters 12 to 16, 18, 20 to 24 and the epilogue are not on `main`; their branches (`wip/book-ch22`,
  `wip/book-part*`) may cite further examples. Re-run the search on `main` after they merge.
- `wip/tier8`, `wip/tier11d-lesson`, `wip/tier11d-scene`, `wip/universes-batch1` and `wip/evidence-2` were read for
  their file lists only. Tier 8's branch adds ladders, a chain of joints and a stack of ten, none historical.
- Examples cited only in the spec (`Physics Engine From Scratch — Tiered Build Specification.md`) and not in the
  notes, the book or the plans are not listed.
- Dates and figures in the "what an exact preset needs" column come from the cited line, the plans' registers or the
  datasets (Hutton's densities are in the book; Fizeau's 720 teeth and 8633 m are in `datasets/light_speed.py`). A
  figure marked "to trace" is a pointer, and no comparison uses it.
