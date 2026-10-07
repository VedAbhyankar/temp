# Historical examples and their presets: an audit

The owner's directive (2026-10-07): "all the historical examples should have their presets, preferably to exactly show
that example". This file lists every historical example the book chapters on `main` (`docs/book/src/*.md`), the tier
notes (`docs/tier_notes/tier*.md`) and the plans' registers cite, the preset that shows it, and for each missing or
approximate one what an exact preset needs. It builds nothing and edits no text.

## How to read it

Audited on 2026-10-07 at `main` (89db905): 208 registered presets (`python tools/run_preset.py --list`), 280
explainers, the datasets in `simulation/datasets/`, and the presets of the open branches named below.

**Status.**

- **exact**: the preset reproduces the historical setup and its numbers (the apparatus, the dates, the figures the
  source prints). A modern ephemeris or constant used only to start the run is noted.
- **approximate**: the preset shows the physics with chosen or modern numbers (a ball dropped from 20 m for Galileo's
  law of fall), or sets the historical measurement beside a scene that is not the historical apparatus. The
  difference is stated.
- **missing**: no preset shows the example.

A source that gives no figures (Zeno's argument, Mach's definition of mass) has no numbers to match. Its preset is
approximate by nature and needs nothing further; the row says so.

**Branch tags.** A preset that exists only on an open branch is tagged and counted apart:
`[kepler]` = `wip/newtons-world-kepler` (`tier5_newton.py`), `[predictions]` = `wip/newtons-world-predictions`
(`tier5_predictions.py`; `wip/neptune` is the same lineage and also carries Cavendish), `[collisions]` =
`wip/collision-scenarios`, `[curvilinear]` = `wip/tier1-curvilinear`, `[11b]` = `wip/tier11b` (Tier 11b's presets; the
brief's list omits it, and it is the only home of Faraday's ring), `[lessons]` = `wip/lessons-2-6-final` (failed
review, listed for completeness). `wip/tides` holds the NOAA data files only (three stations' constituents and
datums) and no preset. A branch preset's status is the status it will have once merged.

**Citations** are `file:line` at `main`. `notes/` = `docs/tier_notes/`, `book/` = `docs/book/src/`, `plans/` =
`docs/plans/`. Chapters 12 to 16, 18, 20 to 24 and the epilogue are not on `main`; their history is cited where the
tier notes or plans carry it.

**Engine owner** names the tier whose package would carry a missing capability, per CLAUDE.md rule 3 (a tier never
imports a later one). A capability added to a closed tier is a logged re-opening (rule 5).

## Tier 0: scalar kinematics, and the book's first chapter

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Zeno's Achilles and the tortoise (Zeno of Elea, 5th century BC; Aristotle, *Physics* VI 9) | notes/tier0.md:9, 21, 33; book/02-falling.md:168 | `ACHILLES_AND_THE_TORTOISE` | approximate by nature: Zeno gives no figures; 10 m/s, 1 m/s and a 100 m start are the retelling's | nothing |
| Galileo's law of fall, folio 107v: eight distances a ball rolled in equal times, in punti (Ms. Gal. 72, c. 1604 to 1609) | notes/tier0.md:46, 71; book/02-falling.md:3, 9, 51 | `TIMES_SQUARED`, `ODD_NUMBERS` | approximate: free fall from 4.9, 19.6, 44.1 m under 9.8 m/s²; the folio's ball rolls down a plane and its table is in punti | the eight rows of `datasets/galileo.py` as the evidence rows; a scene in punti with the acceleration k fitted to the table (Drake's power 2.0024 ± 0.0034); a punto and the folio's time unit as units. Tier 0, no new capability |
| Galileo refutes a speed in proportion to the distance fallen (*Two New Sciences*, Third Day, 1638; Simplicio's rule x' = κx) | notes/tier0.md:71, 75; book/02-falling.md:80, 84, 197 | none | missing | a first-order rate law: a body whose velocity is κ times its place stays at zero for ever. Tier 0 gives acceleration outright (A0.14); this is a velocity law, a Tier 0 re-opening |
| The Leaning Tower story (Galileo, Pisa, c. 1590) | book/02-falling.md:96 | none | the book calls it a story; no experiment on record | nothing to match; `MASSES_FALL_TOGETHER` is the nearest |
| Galileo's ship below decks (*Dialogue*, 1632) in one axis | notes/tier0.md:83; book/03-space.md:87 | `CHASE_ON_A_MOVING_DECK` | approximate: a cat and a mouse on a deck at 5 m/s; Galileo's flies, fish and dripping bottle have no figures | nothing |
| Euler's method, *Institutiones calculi integralis* (1768) | book/appendix-b-numerical-methods-a-compendium.md:3, 27, 400 | `EULER_ERROR_GROWS`, `HALVING_THE_STEP`, `BALL_DROP` | approximate: the engine's own examples; Euler's 1768 worked examples are not run | Euler's own sample equation from the *Institutiones* (vol. 1, sect. II), run at his step sizes beside the calculator. Tier 0 |
| The Patriot battery at Dhahran, 25 February 1991 (GAO 1992; Skeel 1992): a 0.1 s clock in a 24-bit chopped register drifts 0.34 s in 100 hours, a range gate 687 m off after 100 hours | book/01-numbers.md:3, 64, 285 | none | missing (the book draws it as a figure) | the clock as a chopped fixed-point register: a `Scene` clock model that truncates to 24 bits, so the 0.1 s tick loses 9.54e-8 s a tick (0.1 × 2⁻²⁰); a Scud and the tracking gate sized from GAO's report (687 m after 100 hours); GAO's figures as evidence. Tier 0 (arithmetic) |
| Mars Climate Orbiter, 23 September 1999 (Mishap Investigation Board): thruster impulse in pound-force seconds read as newton seconds, a factor 4.448 | book/01-numbers.md:153, 286 | none | missing | a Tier 2 scene whose thruster file is in lbf s: the dimension check refuses the mix, and a deliberate cast shows the 4.448 error in the periapsis (the board's 57 km closest approach against the 80 km the craft could survive). Tier 2, units and dimensions already exist |
| Boyle's table of 1662 read as though each figure were good to half a unit (the unknown-σ case) | book/01-numbers.md:183 | `BOYLES_J_TUBE` (Tier 12) | see Tier 12 | see Tier 12 |

## Tier 1: vectors and the plane

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Galileo's semi-parabola (*Two New Sciences*, Fourth Day, Theorem I, 1638) | notes/tier1.md:80, 234, 305; book/03-space.md:46 | `SEMI_PARABOLA` | approximate: 10 m/s level from 44.1 m | folio 116v's setup (next row) |
| Galileo's folio 116v: a ball rolled from five heights (300 to 1000 punti) down a ramp, off a table; it landed 800, 1172, 1328, 1340, 1500 punti out | book/03-space.md:66 to 83, 199; notes/tier3.md:160; book/appendix-c-data-and-its-uncertainty.md:224 | none; `DROP_ENERGY` carries the data as evidence only | missing (the data stand beside a 2 kg ball dropped from 20 m) | a rolling ball: the ramp, the shelf and the table edge in punti, the five releases, the landing points beside `datasets/galileo.py` (power 0.5152 ± 0.0148). Rolling without slipping needs Tier 6 inertia and Tier 8 contact friction; Tier 7 supplies the table edge |
| Galileo's complementary angles and the maximum at 45° (Fourth Day, 1638) | notes/tier1.md:232; book/03-space.md:42 | `COMPLEMENTARY_ANGLES` | approximate: 20 m/s at 15°, 75°, 30°, 60°, 45° | nothing the source states; Galileo's range tables were by geometry |
| Galileo's chords, equal times down chords of a vertical circle (Third Day, Theorem VI, 1638) | notes/tier1.md:255 to 263, 410 | `GALILEOS_CHORDS` | approximate: a circle 19.6 m across | nothing new; the theorem carries no figures |
| Galileo's ship and the stone from the mast (*Dialogue*, 1632; Simplicio's expectation that it falls behind) | notes/tier1.md:3, 98, 123; book/03-space.md:3, 85 to 117 | `CATCH_ON_A_TRAIN`, `BALL_FROM_A_MOVING_CART`, `FIRED_BACKWARDS_FROM_A_TRAIN`, `ONE_BALL_TWO_TRAINS` | approximate: trains and carts; no preset drops a stone from a mast | a ship at a steady speed and a stone released at the masthead, landing at the mast's foot; Galileo gives no heights, so the mast height and the speed stay chosen and the preset approximate. Tier 1 |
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
| Leibniz's challenge to the Cartesians (1686): one pound fallen four feet against four pounds fallen one foot; m v against m v² | book/05-work-and-energy.md:3 to 22, 169 | none | missing (the book works it in a figure) | two bodies of 0.4536 kg and 1.8144 kg released from 1.2192 m and 0.3048 m, reading m v and m v² on landing. Tier 3 as it stands; the numbers are in the chapter |
| Descartes's quantity of motion m v and d'Alembert's resolution (1743) | book/05-work-and-energy.md:3, 22 | none | missing | the same preset; d'Alembert's "dispute de mots" needs no run |
| Huygens's rules of collision and m v² (1668) | book/05-work-and-energy.md:18; book/06-momentum.md:79 | `GLIDERS_EXCHANGE` (Tier 4) | see Tier 4 | see Tier 4 |
| Joule's paddle-wheel: falling weights of about 29 and 10 lb stir water; the mechanical equivalent of heat (1845 to 1850; Table IX of 1849: 6067 ft lb for 0.563 °F) | book/05-work-and-energy.md:133 to 150, 191 to 197 | none | missing | two lead weights on strings and rollers driving a paddle in 13.92 lb of water; a temperature rise 0.563 °F; Joule's five series of 1849 as evidence (a dataset to add, `simulation/datasets/joule.py`). Needs a dissipation account: work lost to a fluid warms it at the water's heat capacity (4186 J/kg/K). Engine owner: Tier 3 re-opened for the account, with Tier 9 drag for the paddle; Tier 12 for temperature proper |
| Galileo's folio 116v against energy kept (h^1/2 against h^1) | notes/tier3.md:160, 162 | `DROP_ENERGY` (evidence only) | approximate | see Tier 1, folio 116v |
| Noether's theorem (1918) | book/05-work-and-energy.md:94, 96 | `NOETHER_WITH_A_BENT_LAW` (Tier 10) | see Tier 10 | see Tier 10 |

## Tier 4: momentum and collisions

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Newton's pendulum collisions (Scholium after the Laws, 1687): ten-foot threads, descents of 8, 12 and 16 ft, changes of motion equal "without an error of 3 inches"; restitution 5/9 for wool, near 1 for steel, 15/16 for glass | notes/tier4.md:158 to 160; book/06-momentum.md:3, 109, 125 to 148; plans/scenarios.md:44 | `STOP_SHOT`, `GLIDERS_EXCHANGE`, `GLIDERS_STICK` (evidence from `datasets/collisions.py`) | approximate: a billiard stop shot and two glider runs, set beside Newton's imbalance and ratios | `NEWTONS_PENDULUMS` [collisions] is exact: the pendulum geometry and ratios (see Tier 7). On `main`: pendulum bobs on 10 ft threads, a Tier 10 system |
| Huygens and Wren to the Royal Society (1668, 1669): equal bodies exchange speeds on the shore and in a boat; inverse speeds rebound with their own | notes/tier4.md:160; book/06-momentum.md:79; plans/scenarios.md:45 | `HUYGENS_AND_WREN` [collisions] | exact for the rules (they carry no figures); masses and speeds are chosen | nothing |
| Descartes's rules of impact (*Principia philosophiae*, 1644) | book/05-work-and-energy.md:3, 5 | none | missing | Descartes's seven rules as a collision law the Scene can switch to, beside Newton's (plans/scenarios.md "Descartes beside Newton"): a bend on the collision law, in the manner of `scene.bend`. Engine owner: Tier 4 re-opened |
| Robins's ballistic pendulum (1742) | plans/scenarios.md:52 | `ROBINS_PENDULUM` [collisions] | approximate: a 30 g ball at 500 m/s into a 20 kg block | Robins's musket ball (about 3/4 oz at 1700 ft/s) and block; the figures to trace (`docs/sources/TO_READ.md`) |
| Mach's mass from collisions; Wallis's and Wren's papers (1668) | book/04-force-and-mass.md:47 | `SKATERS_PUSH_APART`, `GLIDERS_PUSHED_APART` | approximate by nature | nothing |
| Momentum not conserved (an alternate universe) | plans/scenarios.md:53; notes/tier4.md | `MOMENTUM_FROM_NOWHERE` | not a historical example | n/a |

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
| The third law of other universes: Newton's theorem on revolving orbits (Prop. 44 to 45), inverse-cube gravity | notes/tier10.md (D10.14 in plans/tier10.md:84) | `INVERSE_CUBE_SPIRAL`, `THIRD_LAW_INVERSE_CUBE` [kepler] | not a historical example; an alternate universe | n/a |
| Newton's cannonball (*System of the World*, 1728) and the orbital speed | not cited in main's text | `NEWTONS_CANNON` [lessons] | approximate (mountain top, no air) | a mountain 100 km up, the speed 7.9 km/s; 11.2 km/s for escape. Tier 5, the preset exists |
| Richardson's deferred approach to the limit (1911, 1927) | book/08-the-long-run.md:104; notes/tier5.md:397 | the World's estimate in every Tier 5 orbit preset | approximate by nature (a method) | Richardson's own example (his 1910 stress analysis of a masonry dam) is not run; skip or add as a numerical-history preset in Tier 0 |
| Velocity Verlet (Verlet 1967, argon at 864 particles) | book/08-the-long-run.md; notes/tier5.md:386 | `SATELLITE_VERLET` | approximate: a single satellite | Verlet's 864 Lennard-Jones atoms need a pair potential and a periodic box. Engine owner: Tier 12 (the gas core), `tier12_gas`: the discs are hard, not Lennard-Jones, so a soft pair force is a Tier 12 addition |

## Tier 6: rotation

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Foucault's pendulum at the Paris Observatory, February 1851 (11 m wire, 48° 50′ 11″ N; his bound of less than one turn in 24 hours) | notes/tier6.md:113, 130, 131; notes/tier10.md:206 | `FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE` | exact: his wire, his latitude, his bound beside the sine law | nothing |
| Foucault's cellar pendulum (5 kg brass sphere on a 2 m wire; plane drifting left; *C. R.* 32, p. 137) | notes/tier6.md:113; datasets/foucault_1851.py | none | missing | the Observatoire preset's code with 2 m and 5 kg: the numbers are in the dataset. Tier 6 and Tier 10, no new capability |
| Foucault's pendulum in the Panthéon, 31 March 1851 (28 kg on 67 m, 11.3° an hour) | notes/tier10.md:43, 153; plans/tier10.md:71 | `FOUCAULT_PANTHEON` (Tier 10) | approximate: the figures are "usually given", untraced to a primary source (D10.1) | tracing 28 kg, 67 m and 31 March from a primary source; the sine law is Foucault's own |
| Foucault's pendulum, a short driven one at 26.9° S (Blumenau; 6.8 ± 0.3 ° an hour) | notes/tier6.md:130 | `FOUCAULT_PENDULUM_AT_BLUMENAU` | exact: its length, latitude and measured rate (a modern measurement, D10.4) | nothing |
| Kamerlingh Onnes's 1.5 m pendulum (1879, turning measured to 1%) | plans/tier10.md:73 (D10.3) | none | missing; in the plan only | the dissertation's pendulum and Airy's precession (D10.7); Tier 10 |
| Coriolis, "Sur les équations du mouvement relatif" (1835) | notes/tier6.md:104, 202 | `BALL_ACROSS_A_MERRY_GO_ROUND` | approximate by nature: his memoir treats waterwheels and has no experiment | nothing |
| Newton's bucket (Scholium to the Definitions) | book/04-force-and-mass.md:154 | none | missing | see Tier 2 |
| Archimedes on the lever (*On the Equilibrium of Planes*, Book I) | book/10-rotation.md:26 | `ONE_TORQUE_THREE_SHAPES` (torque only) | approximate | a pivot: two weights at distances inversely as their sizes balance. A pivot or hinge is a joint. Engine owner: Tier 8 (joints) |
| Euler's equations for a free rigid body (*Mém. Berlin*, 1765), Poinsot's construction (1834), the intermediate-axis flip | book/10-rotation.md:144, 154, 170 to 185 | none | missing | a body of three unequal moments turning in three axes: the engine's Tier 6 body turns in a plane (A6.5). Capability: three-axis rotation (inertia tensor, body-frame Euler equations, a state in angular momentum). Engine owner: Tier 6 re-opened |
| Toutatis, radar of December 1992 (Hudson and Ostro 1995): a body 4.60 by 2.40 by 1.92 km turning about its long axis in 5.41 d while that axis circles the angular momentum in 7.35 d | book/10-rotation.md:3, 5 | none | missing | the same 3D rigid body with the moments of a 4.60 × 2.40 × 1.92 km ellipsoid and its non-principal-axis rotation; the 5.41 d and 7.35 d periods as evidence |
| The Moon's libration and locked face (Rambaux and Williams, free libration 1056.13 d against the simple model's 1045.29 d) | book/10-rotation.md:189 to 220, 273 | none | missing | a dumbbell, then a three-moment body, in the planet's gravity-gradient torque (γ = (B − A)/C = 227.7317e-6); Tier 5 gravity on an extended body plus 3D rotation. Engine owner: Tier 6 re-opened with Tier 5's field gradient |
| Hipparchus's precession | plans/scenarios.md:33 | none | missing | see Tier 5 |

## Tier 7: collision detection and impulse

| Example | Cited at | Preset | Status and difference | What an exact preset needs |
| --- | --- | --- | --- | --- |
| Newton's coefficient of restitution (Scholium, 1687): wool 5/9, steel almost 1, cork, glass 15/16 | notes/tier7.md:49, 215, 262; book/11-contact.md:3, 54, 100 | `BALL_BOUNCES_LOWER` (e = 0.5), `BALL_OFF_A_WALL` (e = 0.5); `NEWTONS_PENDULUMS` [collisions] | `NEWTONS_PENDULUMS` is exact (chords of 8 ft, wool 5/9, glass 15/16); the main presets are approximate (e = 0.5, 1 chosen) | nothing once merged; the cork row of Newton's list is missing from the dataset |
| Hertz's contact of elastic spheres (1881, 1882): the duration 77 μs of two 25 mm steel balls at 1 m/s, a force of 1.54 kN | book/11-contact.md:143 to 149; notes/tier7.md:264 | `RIGID_AGAINST_DEFORMABLE` [collisions]; `SPRINGY_NEWTONS_CRADLE`, `SOFT_FLOOR` (Tier 9) | approximate: Hertz's theory run, with no measurement of his beside it | Hertz's own experiment (glass lenses pressed together, the contact area read by Newton's rings, 1881); a measured duration of impact between steel balls, to trace |
| The real Newton's cradle: Herrmann and Seitz (1982), the blow dispersed | notes/tier7.md:265; plans/scenarios.md:48 | `NEWTONS_CRADLE` (rigid discs); `STEEL_CRADLE` [collisions]; `SPRINGY_NEWTONS_CRADLE` (Tier 9) | approximate: five 25 mm steel balls at 0.5 m/s with Hertz contacts and 0.1 mm gaps; no measured cradle beside it | the measured exit speeds of a cradle (Herrmann and Seitz 1982), to trace |
| Restitution depends on speed: Bridges, Hatzes and Lin (1984), ice spheres | book/11-contact.md:108 | none | missing | a Scene law e(v) for a pair (e near 1 below a millimetre a second, falling as the speed rises to a couple of centimetres a second), their table as evidence (to trace). Engine owner: Tier 7 re-opened (a velocity-dependent restitution) |
| Superball and the basketball stack | plans/scenarios.md:49 | `SUPERBALL_IN_A_BOX`; `BALL_STACK` [collisions] | approximate: e = 1 in a box; 6.04 m for the stack | a measured rebound height of a stacked tennis ball on a basketball, to trace |
| A car's crumple zone | plans/scenarios.md:51 | `CRUMPLE_ZONE` [collisions] | approximate: 1500 kg at 56 km/h, stiff and soft fronts (245 g, 41 g) | a crash test record (NHTSA 56 km/h frontal) to trace |
| Billiards and the break (Coriolis, *Théorie mathématique du jeu de billard*, 1835) | plans/scenarios.md:50 | `STOP_SHOT`, `CUT_SHOT` (Tier 4) | approximate | rolling, sliding and spin: friction at the cloth (Tier 8) and a rolling ball (Tier 6); Coriolis's 1835 table of cushions to trace |

## Not yet covered in this draft

Tiers 8 to 13b, the summary counts and the build tasks.
