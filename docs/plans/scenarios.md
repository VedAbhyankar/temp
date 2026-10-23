# Scenarios: the historical, the everyday, the wacky, and other universes

The owner's directive (2026-10-07): the physical scenarios of Newton's time and after are modelled and simulated
thoroughly, each compared with the data of its time and of ours: Kepler's data, the predictions of other planets, and
the same for every tier at every level. Every scenario, popular or little known, wacky or unexpected, in this universe
and in others, is a preset with an explainer read from its runs; collisions above all: rigid and deformable bodies,
elastic and inelastic. This file is the catalogue each tier's agents build from; a row is done when its preset is on
`main`, linked from its lesson, with its evidence rows traced per `docs/guides/data.md` (or labelled undecided).

The figures quoted below are the targets each agent traces to its source before a row enters a dataset; until
traced, a figure is a pointer, and no comparison uses it.

## How a scenario is built

Each scenario is a preset with: the scene; an explainer whose numbers come from `tools/run_preset.py`; evidence rows
where a measurement exists, each theory's prediction beside the data in standard uncertainties (`simulation.data`);
where history matters, the theory of the time beside the modern one (Ptolemy and Copernicus beside Kepler, Descartes
beside Newton, Newton beside Einstein); and, where a law can bend, its alternate universe through `scene.bend`. A
prediction the past made (Halley's comet, Neptune) is run as it was made: from the data then available, forward to
the date, against what was then observed.

## Tiers 2 to 7: Newton's world

| Scenario | Data and comparison |
| --- | --- |
| Kepler's three laws from Tycho's Mars | Tycho's oppositions of Mars as Kepler used them (Astronomia nova, 1609): the circle with an equant missing by 8 arcminutes, the ellipse fitting |
| Kepler's third law for the six planets known to him | Kepler's table in Harmonices mundi (1619) beside modern elements (JPL): a³/T² across the planets |
| The Galilean moons obey Kepler's third law | Galileo's and later periods and distances of Io, Europa, Ganymede, Callisto; Jupiter's mass from them |
| Newton's Moon test | the 1/3600 from the Moon's distance and period against the apple's g |
| Rømer and the speed of light from Io | the 1676 delay of Io's eclipses (about 22 minutes across the orbit, Rømer's figure) against today's light time (about 16.6 minutes) |
| Halley's comet returns | Halley's 1705 prediction of a 1758 return; Clairaut's 1759 correction for Jupiter and Saturn (perihelion within a month); the simulation run from the 1682 orbit with and without the giant planets |
| Uranus wanders, Neptune predicted | Uranus's residuals by 1845 (about two arcminutes); Le Verrier's 1846 prediction of Neptune's place, found by Galle within one degree; Adams's; the simulation with and without Neptune, and the inverse problem solved; built: `UNSEEN_PLANET_FOUND`, `LE_VERRIERS_PLANET`, `ADAMS_PLANET`, `NEPTUNE_INVERSE_PROBLEM` (Tier 5) |
| The precession of the equinoxes | Hipparchus's and modern rates (50.3 arcseconds a year) from the Sun's and Moon's torque on the Earth's bulge |
| The tides | two bulges, spring and neap tides; Newton's estimate beside measured ranges |
| The Earth's shape | Newton's 1/230 flattening beside Maupertuis's Lapland arc and the modern 1/298.257 |
| Cavendish weighs the Earth | his density 5.48 beside 5.513 g/cm³ |
| Mercury's perihelion, the first hint | the Newtonian advance from the planets (531 arcseconds a century) beside the observed 574: the 43 left over, opening Tier 15b |
| Projectiles before and after Newton | Tartaglia's and Galileo's trajectories; cannon range tables beside the drag-free parabola and a drag model |

Capture into orbit (Tiers 5 and 10, the owner 2026-10-08): a two-body flyby that cannot be captured (energy and
angular momentum fix the hyperbola); capture by a third body (Triton and Neptune; 2020 CD3, the Earth's temporary
moon of 2019-2020); capture by drag; tidal circularization toward e = 0 with its time scale (Triton's e ≈ 0.00002);
the circular orbit as the single value e = 0, reached only by exact tuning without dissipation.

## Collisions (Tiers 4, 7, 8, 9)

| Scenario | What it shows |
| --- | --- |
| Newton's collision experiments | the Principia's pendulum collisions (Scholium to the laws) and his ratios of restitution for wool, steel, cork and glass |
| Huygens and Wren | the 1668 Royal Society papers: elastic collisions, momentum and vis viva |
| Rigid against deformable | the same collision with rigid bodies (an impulse, at once) and with deformable ones (Hertz contact, a chain of masses: the impulse spread over the contact time, the wave crossing the body); the rigid limit with its bound |
| Elastic, inelastic, perfectly inelastic | restitution 1, between, and 0; kinetic energy lost to heat and to vibration counted |
| Newton's cradle | rigid balls (the textbook answer) against balls with Hertz contact and small gaps (the real cradle's spread) against a measured cradle |
| The superball and the basketball stack | the small ball's rebound height, rigid and deformable, against measured drops |
| Billiards and the break | rolling, sliding and spin; the break's energy shared |
| A car's crumple zone | a deformable front against a rigid one: the peak force and the passengers' deceleration |
| Ballistic pendulum | Robins's 1742 bullet speeds |
| Alternate universes | restitution above 1; negative mass; momentum not conserved; collisions that keep momentum and lose angular momentum; a speed of sound faster than light in a rigid body |

## Later tiers, the same at every level

Each later tier's plan lists its scenarios; this catalogue adds, for each, the historical prediction and the wacky
case: Tier 9, the Millennium Bridge and Tacoma; Tier 10, the restricted three-body problem and the Trojans, the
Kirkwood gaps against asteroid counts; Tier 11, Faraday's ring, Hertz's 1887 waves, Arago's spot predicted by
Poisson to refute Fresnel; Tier 12, the age of the Earth by Kelvin's cooling against radioactivity, Maxwell's demon;
Tier 13b, the muons, the twins, GPS; Tiers 14 to 16, the predictions that came true (Dirac's positron, the Lamb
shift, the W and Z, the Higgs) and those that did not (Bohr's model of helium, the steady-state hydrogen atom).

## Ownership

Each row belongs to the workstream of its tier (`HANDOVER.md` section 8); the Tier 2 to 7 rows that no workstream
owns go to the coordinating session as a "Newton's world" workstream, built by builders (rung 3) with data traced by
worker-high agents (rung 2), each reviewed before `main`.
