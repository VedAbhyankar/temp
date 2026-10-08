**The question.** The tide at a harbour is largest a day or two after new and full Moon and smallest near the quarters. Newton's equilibrium tide gives the Moon a range of 0.535 m and the Sun one of 0.246 m. How do the two combine over a month, and how does the result compare with what tide gauges read?

**The calculator's answer.** Each source raises a bulge whose height round the equator is (H/2) cos 2θ, θ from its line, plus a constant (A5.42). Two sources an angle ψ apart give a bulge of range

H = √(H₁² + H₂² + 2 H₁ H₂ cos 2ψ),   cos 2ψ = 2 cos² ψ − 1.

At new and full Moon, cos ψ = ±1, the ranges add: 0.535156 + 0.245743 = **0.780899 m**, the spring tide. At the quarters, cos ψ = 0, they subtract: **0.289413 m**, the neap. Spring over neap is **2.698**. The Sun's share, H_sun / H_moon = 0.459, is also the equilibrium ratio of the solar semidiurnal tide S2 to the lunar M2.

**In the scene.** A flat scene, stepped every hour by *Velocity Verlet*, with gravitation between bodies. The **Sun** rests at the origin. The **Earth** and the **Moon** circle their centre of mass, 1 au from the Sun, at the speed of a circular orbit; the Moon starts new, 384 400 km from the Earth toward the Sun, at the speed of a circle about the pair's centre of mass. The scene stops after one synodic month, 29.530589 days, 2 551 443 s. The tide readings work each source's range and the two together from the bodies' places at each moment (`simulation/tide_readings.py`). The start ignores the Sun's pull on the Earth–Moon pair, so the Moon's path is a little out of round: its distance swings between 374 000 and 386 000 km over the month.

**Look.**

*t = 0.* The Moon is new: cos ψ = 1.0000. The Moon's tide, 0.535156 ± 0.00014 m; the Sun's, 0.245743 ± 6.6 × 10⁻⁵ m; both, **0.780899 ± 0.00042 m**, the spring tide.

*t = 640800* (7.42 days, the first quarter). cos ψ = 0.0037. The Moon is 3.84092 × 10⁸ m away and raises 0.536446 ± 0.0012 m; both together, **0.290693 ± 0.0069 m**, the neap.

*t = 1278000* (14.79 days, full Moon). cos ψ = −0.9989. The Moon has come in to 3.74145 × 10⁸ m, so its tide is 0.58038 ± 0.016 m, and both together **0.825486 ± 0.05 m**: a spring tide raised further by the nearer Moon.

*t = 1915200* (22.17 days, the last quarter). cos ψ = 0.0796. The Moon is 3.86026 × 10⁸ m away, its tide 0.528423 ± 0.02 m; both, **0.28842 ± 0.11 m**, the neap.

*t = 2552400* (29.54 days). The Moon is new again, cos ψ = 0.9981, 3.838 × 10⁸ m away. Both tides, **0.78211 ± 0.17 m**. The ranges have grown with the World's declared error over 709 steps, most of it the Moon's place. Energy, momentum and angular momentum read *kept*. The evidence rows:

| Equilibrium tide | NOAA gauge | Measured | Measured over equilibrium |
|---|---|---|---|
| S2 over M2, 0.457 | Honolulu | 0.056 m / 0.171 m = 0.327 | 0.72 |
| S2 over M2, 0.457 | Midway | 0.021 m / 0.119 m = 0.176 | 0.39 |
| S2 over M2, 0.457 | Eastport | 0.415 m / 2.648 m = 0.157 | 0.34 |
| the Moon's range, 0.538 m | Honolulu, mean range | 0.389 m | 0.72 |
| the Moon's range, 0.538 m | Midway, mean range | 0.263 m | 0.49 |
| the Moon's range, 0.538 m | Eastport, mean range | 5.593 m | 10.4 |

Each verdict reads *undecided*: NOAA prints its datums and constants with no uncertainty (DATA.md).

**What it shows.** The month's rhythm comes out of the geometry: spring tides when the Sun and the Moon stand on one line, neap tides when they stand at right angles, the range changing by a factor near 2.7 between them. In the open Pacific the equilibrium tide is the right size: Honolulu's mean range is 0.72 of the Moon's 0.538 m and Midway's 0.49. At the mouth of the Bay of Fundy the range is ten times larger, and everywhere the Sun's share is smaller than 0.46. The equilibrium tide assumes a sea that stands level on the tidal potential at every moment (A5.42); a real sea is a body of water with its own periods of motion, which cannot keep up with a bulge that sweeps the equator at 448 m/s and which resonates in basins whose period lies near 12.4 hours. Those dynamics are later work.

**Try.** Load [The Moon at half the distance](preset:TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE): the Moon's tide is eight times larger and spring over neap falls to 1.12. Or load [Tides under an inverse cube](preset:TIDES_IN_AN_INVERSE_CUBE_UNIVERSE), where the Sun's tide is 0.00118 of the Moon's and the month has no spring and no neap.

**Build it yourself.**

```python
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation import tides
from engine.tier5_gravitation.units import EARTH_GM, G, MOON_GM, SUN_GM

moon_distance = decimal("384400000", METRE)
sun_distance = decimal("149597870700", METRE)
scene.set_axes(2)
scene.set_step_size(decimal("1800", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
zero, still = 0.0 * METRE, 0.0 * METRE_PER_SECOND
pair_gm = EARTH_GM + MOON_GM
share = MOON_GM / pair_gm
centre = Vector2(sun_distance, zero)
centre_v = Vector2(still, tides.orbital_speed(SUN_GM + pair_gm, sun_distance))
apart = Vector2(-moon_distance, zero)
apart_v = Vector2(still, -tides.orbital_speed(pair_gm, moon_distance))
scene.add_body("Sun", x=Vector2(zero, zero), v=Vector2(still, still), mass=SUN_GM / G)
scene.add_body("Earth", x=centre - share * apart, v=centre_v - share * apart_v, mass=EARTH_GM / G)
scene.add_body(
    "Moon", x=centre + (1.0 - share) * apart, v=centre_v + (1.0 - share) * apart_v,
    mass=MOON_GM / G,
)
scene.stop_at_time(decimal("29.530589", DIMENSIONLESS) * decimal("86400", SECOND))
```

**Sources.** I. Newton, *Principia*, Book III, Props. 24 and 36–37, Motte translation, ed. 1846; NOAA CO-OPS tidal datums (epoch 1983–2001) and harmonic constants for stations 1612340, 1619910 and 8410140, retrieved 2026-10-07 (`simulation/datasets/files/noaa_tides/`); IERS Conventions (2010), Table 1.1.
