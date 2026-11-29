### The question

The Earth turns once in 86 164 s. Its equator is carried round at 465 m/s, and the water and rock there are pulled outward, in the turning frame, by a centrifugal force. A fluid Earth would bulge at the equator and flatten at the poles. By how much? Huygens answered in 1690, Newton in 1687 and 1713, Clairaut in 1743, and each answer rests on a different picture of where gravity comes from. Maupertuis went to Lapland in 1736 to measure it.

### The calculator's answer

The size of the effect is one number, the ratio of the centrifugal pull at the equator to gravity there:

m = ω² a / (G M / a²) = ω² a³ / G M.

A body skimming the equator in a circular orbit has the period T = 2π √(a³ / G M), so m = (ω T / 2π)² = (T / T_day)², the square of the skimmer's period over the day. With the IERS figures, a = 6 378 136.6 m and G M = 3.986004418 × 10¹⁴ m³/s², T = 5069.34 s, and with ω = 7.292115 × 10⁻⁵ rad/s, m = 1/288.90. Huygens and Newton both used 1/289.

The shape follows from one condition: the surface of a fluid at rest in the turning frame has the same potential everywhere, gravity's plus the centrifugal −½ ω² s², s the distance from the axis. Outside the Earth gravity's potential is

φ = −(G M / r) [1 − J2 (a / r)² P₂(sin φ_lat)], P₂(x) = (3x² − 1) / 2,

where J2 measures how much more mass lies round the equator than a sphere would put there. On the equator, r = a and P₂ = −1/2; at the pole, r = c = a (1 − f) and P₂ = 1. Setting the two potentials equal and keeping first order in f, J2 and m:

(G M / a)(1 + J2/2) + ½ ω² a² = (G M / a)(1 + f − J2), so f = (3 J2 + m) / 2.

This is Clairaut's relation (1743). Each picture of gravity supplies its own J2:

- Huygens took every part of the Earth to weigh toward the centre alone, as if all the mass sat there: J2 = 0, so f = m / 2 = 1/577.8. Huygens printed "578 à 577".
- Newton took every particle to pull every other, in an Earth of one density. A uniform spheroid of flattening f has J2 = 2f/5 to first order (its moments of inertia differ by M (a² − c²) / 5). Then f = (6f/5 + m)/2, so f = 5m/4 = 1/231.1. Newton printed "230 to 229".
- Today J2 is measured from satellites' orbits, 1.0826359 × 10⁻³ (IERS 2010), and Clairaut's relation gives f = 1/298.09.

Each formula leaves out terms of second order, of the size f² = 1.1 × 10⁻⁵: an estimate of the error, added to each range. IERS measures 1/f = 298.25642 ± 0.00001.

### In the scene

The Earth as a point of 5.972168 × 10²⁴ kg (G M over G) and a 1 kg skimmer on the equator's circle, 6 378 136.6 m out at √(G M / a) = 7905.366 m/s, stepped by velocity Verlet every 5 s for 5070 s. The Earth's own turning does not enter the scene: the skimmer's period is the clock the centrifugal ratio is read from.

### Look

At t = 1270 s. The skimmer is at (−21 054.7 ± 500, 6 378 160 ± 490) m, a quarter of the way round.

At t = 2535 s. It is at (−6 378 260 ± 980, −2335.5 ± 3000) m, halfway: half the period, 2534.67 s, has passed.

At t = 5070 s. It is back at (6 378 130 ± 7.4, 4671 ± 5900) m, 0.66 s past one period of 5069.34 s, in which it moves 5219 m along its circle; the range holds that. The system's energy, −3.12474 × 10⁷ J, and angular momentum are kept. The Earth turns once while the skimmer goes round 86 164.1 / 5069.34 = 17.00 times, and m = 1/17.00² = 1/288.9.

The evidence table sets each theory beside IERS's flattening:

| Theory | Flattening | Beside 1/298.25642 |
|---|---|---|
| Huygens, from today's m: m / 2 | 1/577.80 | disagrees |
| Huygens, as printed, 578 to 577 | 1/578 | disagrees |
| Newton, from today's m: 5m/4 | 1/231.12 | disagrees |
| Newton, as printed, 230 to 229 | 1/230 | disagrees |
| Clairaut, (3 J2 + m)/2 | 1/298.09 | agrees within its f² |

IERS's σ is 1.1 × 10⁻¹⁰ in f, so Huygens's and Newton's figures lie millions of σ away: the verdict is a statement about their pictures of the Earth, and not about their arithmetic, which is right for each picture.

### What it shows

Both of the old answers are right about their own Earth. Huygens's Earth, all pull from the centre, is half as flat as the real one; Newton's uniform Earth is a third flatter. The real Earth lies between, because its density rises toward the centre: its J2 is 1.0826 × 10⁻³, where a uniform Earth of the same flattening would have 2f/5 = 1.341 × 10⁻³. The flattening measures how the mass inside is arranged, which Clairaut saw first.

Maupertuis's expedition settled the older quarrel. Cassini's measures across France, a degree of 57 097 toises south of Paris and of 56 960 toises north of it (Maupertuis's preface), had made the Earth long at the poles; Maupertuis found the degree of the meridian at the polar circle, 57 437.9 toises, longer by 377.9 toises than Picard's degree in France, 57 060 toises: "la Terre est un Sphéroïde applati vers les Pôles" (La figure de la terre, 1738, p. 127). A longer degree near the pole means a flatter curve there, so the Earth is oblate, as Huygens and Newton had both said. The flattening those two degrees give is left out here: Picard's latitudes are not printed in the pages read (docs/project/sources/TO_READ.md).

### Try

Turn the Earth twice as fast in thought: halve the day, and m grows four times, to 1/72.2; read it from the skimmer as (T / T_day)². Huygens's Earth would then be flattened by 1/144, and the first-order formulas begin to fail, since f² is no longer small beside f. Move the skimmer out to 42 164 km and it keeps pace with the turning Earth: m = 1 there, the geostationary orbit.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("5", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Earth",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("5.972168e24", KILOGRAM),
    radius=decimal("6371008.8", METRE),
)
scene.add_body(
    "Skimmer",
    x=Vector2(decimal("6378136.6", METRE), 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, decimal("7905.366", METRE_PER_SECOND)),
    mass=decimal("1", KILOGRAM),
)
scene.stop_at_time(decimal("5070", SECOND))
```

### Sources

C. Huygens, Discours de la cause de la pesanteur (Leiden, 1690), p. 156; I. Newton, Principia, Book III, Prop. XIX (Motte's translation, 1846, p. 407); A.-C. Clairaut, Théorie de la figure de la terre (Paris, 1743); P.-L. M. de Maupertuis, La figure de la terre (Paris, 1738), pp. 115-127; IERS Conventions (2010), Tables 1.1 and 1.2; MIT 8.01 Fall 1999 (Lewin), Lecture 14; simulation/datasets/earth_shape.py.
