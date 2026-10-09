**The question.** The tide at a harbour is largest a day or two after new and full Moon and smallest near the quarters. Newton's equilibrium tide gives the Moon a range of 0.535 m and the Sun one of 0.246 m. How do the two combine over a month, and how does the result compare with what tide gauges read?

**The calculator's answer.** Each source raises a bulge whose height round the equator is (H/2) cos 2θ, θ from its line, plus a constant (A5.42). Two sources an angle ψ apart give a bulge of range

H = √(H₁² + H₂² + 2 H₁ H₂ cos 2ψ),   cos 2ψ = 2 cos² ψ − 1.

At new and full Moon, cos ψ = ±1, the ranges add: 0.535156 + 0.245743 = **0.780899 m**, the spring tide. At the quarters, cos ψ = 0, they subtract: **0.289413 m**, the neap. Spring over neap is **2.698**. The Sun's share of a spring tide is H_sun / H_moon = 0.459, a ratio of ranges at one moment. A gauge's S2 and M2 are something else: the amplitudes of the parts of its record at 12 and at 12.42 hours, averaged over years. Like is set beside like when each source's range at its mean distance is weighted by its main line's share, X(e) cos⁴(i/2), with Hansen's X(e) = 1 − 5e²/2 + 13e⁴/16 for the orbit's eccentricity and i the Moon's 5.145° tilt to the ecliptic (`tides.main_line`, derived in `docs/tier_notes/tier5.md`, *S2 and M2, compared like with like*): S2 / M2 = 0.459242 × 0.999303 / (0.992472 × 0.995976) = **0.464271** for the equilibrium constituents. The main lines leave out the Sun's perturbation of the Moon's orbit (the variation and the evection), whose size is not bounded here; the ratio carries 1 % for it, an estimate and no bound, so it reads **0.4643 ± 0.0046** where it meets the gauges.

**In the scene.** A flat scene, stepped every half hour by *Velocity Verlet*, with gravitation between bodies. The **Sun** rests at the origin. The **Earth** and the **Moon** circle their centre of mass, 1 au from the Sun, at the speed of a circular orbit; the Moon starts new, 384 400 km from the Earth toward the Sun, at the speed of a circle about the pair's centre of mass. The scene stops after one synodic month, 29.530589 days, 2 551 443 s, after 1418 steps. The tide readings work each source's range and the two together from the bodies' places at each moment (`simulation/tide_readings.py`). The start ignores the Sun's pull on the Earth–Moon pair, so the Moon's path is a little out of round: at the daily readings its distance runs from 374 108 to 386 795 km.

The run takes past two minutes, so it ships precomputed (decision 6): `simulation/presets/runs/SPRING_AND_NEAP_TIDES.json`, written by `python tools/precompute_tides.py SPRING_AND_NEAP_TIDES --every 48`, holds its seed (the step, the integrator, the stop, each body's start; the scene draws no random numbers) and the readings once a day. A test marked slow runs it again and checks every reading.

**Look.** The moments are the record's rows, one a day.

*t = 0.* The Moon is new: cos ψ = 1.0000. The Moon's tide, 0.535156 ± 4.1 × 10⁻⁸ m; the Sun's, 0.245743 ± 1.5 × 10⁻⁹ m; both, **0.780899 ± 9.2 × 10⁻⁸ m**, the spring tide. The ranges are the G M's (A5.43).

*t = 604800* (7 days, near the first quarter). cos ψ = 0.0916. The Moon is 3.845405 × 10⁸ m away and raises 0.534570 ± 2.0 × 10⁻⁵ m; both together, **0.296337 ± 0.00010 m**, near the neap.

*t = 1296000* (15 days, just past full Moon). cos ψ = −0.9957. The Moon has come in to 3.742194 × 10⁸ m, so its own tide is 0.580032 ± 0.00010 m, and both together **0.822846 ± 0.00032 m**: a spring tide raised further by the nearer Moon.

*t = 1900800* (22 days, near the last quarter). cos ψ = 0.0450. The Moon is 3.858577 × 10⁸ m away, its tide 0.529114 ± 0.00015 m; both, **0.285197 ± 0.00081 m**, the neap.

*t = 2552400* (29.54 days). The Moon is new again, cos ψ = 0.9981, 3.837998 × 10⁸ m away. Both tides, **0.782106 ± 0.00053 m**. Energy, momentum and angular momentum read *kept*.

**The error in these numbers.** The same run at a step of an hour (`--step 3600`) gives the same readings within 8.7 × 10⁻⁵ m at every row (0.425128 m against 0.425215 m at 24 days). Verlet's error goes as the square of the step, so Richardson's extrapolation puts the half-hour run about a third of that, 2.9 × 10⁻⁵ m, from the run with no step error. That figure is an estimate and no bound: it assumes the error's leading power has taken over, and the World declares it as such (A5.6, decision 8 of `docs/plans/decisions.md`). The ranges are the World's declared error: its estimate of the truncation, the carried ranges of the inputs, and the rounding. They reach 0.00084 m at the widest, 0.00053 m at the end, and in the hour-step run 0.0034 m, four times wider for twice the step, so most of each range is the truncation estimate. The inputs are the three bodies' G M, measured to parts in 10¹⁰ to 10⁸, and their starting places (A5.43). Before re-opening 15 each body was given as a mass G M / G, and G's 67 parts per million entered every pull twice, as the mass and as the factor G; the range at the end was then ± 0.17 m, an artefact of carrying G and the mass as two independent inputs.

The evidence rows, each gauge's S2 over M2 beside the equilibrium constituents' 0.4643 ± 0.0046, and each NOAA gauge's mean range beside the Moon's range at its latitude, H cos² φ (`tides.local_range`, A5.42), with the end's 0.537671 m:

| Equilibrium tide | NOAA gauge | Measured | Measured over equilibrium |
|---|---|---|---|
| constituents S2 over M2, 0.4643 ± 0.0046 | Honolulu | 0.056 m / 0.171 m = 0.327 | 0.71 |
| constituents S2 over M2, 0.4643 ± 0.0046 | Midway | 0.021 m / 0.119 m = 0.176 | 0.38 |
| constituents S2 over M2, 0.4643 ± 0.0046 | Eastport | 0.415 m / 2.648 m = 0.157 | 0.34 |
| the Moon's range at 21.3033° N, 0.4667 m | Honolulu, mean range | 0.389 m | 0.83 |
| the Moon's range at 28.2117° N, 0.4175 m | Midway, mean range | 0.263 m | 0.63 |
| the Moon's range at 44.9046° N, 0.2697 m | Eastport, mean range | 5.593 m | 20.7 |

Each verdict reads *undecided*: NOAA prints its datums and constants with no uncertainty (DATA.md). At the start, with the Moon's 0.535156 m, the three ratios are 0.84, 0.63 and 20.8.

**What it shows.** The month's rhythm comes out of the geometry: spring tides when the Sun and the Moon stand on one line, neap tides when they stand at right angles, the range changing by a factor near 2.7 between them. In the open Pacific the equilibrium tide is the right size: Honolulu's mean range is 0.83 of the equilibrium range at its latitude and Midway's 0.63. At the mouth of the Bay of Fundy the range is 20.7 times larger, and everywhere the Sun's share is smaller than the equilibrium constituents' 0.464. The equilibrium tide assumes a sea that stands level on the tidal potential at every moment (A5.42); a real sea is a body of water with its own periods of motion, which cannot keep up with a bulge that sweeps the equator at 448 m/s and which resonates in basins whose period lies near 12.4 hours. Those dynamics are later work.

**Try.** Load [The Moon at half the distance](preset:TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE): the Moon's tide is eight times larger and spring over neap falls to 1.12. Or load [Tides under an inverse cube](preset:TIDES_IN_AN_INVERSE_CUBE_UNIVERSE), where the Sun's tide is 0.00118 of the Moon's and the month has no spring and no neap.

**Build it yourself.**

```python
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation import tides
from engine.tier5_gravitation.units import EARTH_GM, MOON_GM, SUN_GM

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
scene.add_body("Sun", x=Vector2(zero, zero), v=Vector2(still, still), gm=SUN_GM)
scene.add_body("Earth", x=centre - share * apart, v=centre_v - share * apart_v, gm=EARTH_GM)
scene.add_body(
    "Moon", x=centre + (1.0 - share) * apart, v=centre_v + (1.0 - share) * apart_v,
    gm=MOON_GM,
)
scene.stop_at_time(decimal("29.530589", DIMENSIONLESS) * decimal("86400", SECOND))
```

**Sources.** I. Newton, *Principia*, Book III, Props. 24 and 36–37, Motte translation, ed. 1846; NOAA CO-OPS tidal datums (epoch 1983–2001) and harmonic constants for stations 1612340, 1619910 and 8410140, retrieved 2026-10-07 (`simulation/datasets/files/noaa_tides/`); IERS Conventions (2010), Table 1.1.
