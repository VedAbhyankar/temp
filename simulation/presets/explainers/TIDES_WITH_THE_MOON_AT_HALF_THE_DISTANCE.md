**The question.** The equilibrium tide falls as the cube of the distance. Bring the Moon in to half its distance, 192 200 km, with the law of gravitation unchanged: how high is its tide, and what is left of the Sun's share in a spring tide?

**The calculator's answer.** The range is H = (3/2)(M / M_E) R⁴ / d³ (A5.42). Halving d multiplies it by 8: the Moon's 0.535156 m becomes **4.28125 m**. The Sun's stays **0.245766 m**, now 0.0574 of the Moon's where it was 0.459. A spring tide is the sum, 4.527 m; a neap the difference, 4.035 m; spring over neap is 1.12, where with our Moon it is 2.70. The month is shorter as well. A circle of 192 200 km about the Earth and the Moon takes 2π √(d³ / G (M_E + M)) = 9.647 days, and the Sun is passed once in 1 / (1 / 9.647 − 1 / 365.25) = 9.909 days: new Moon to full Moon in 4.95 days.

**In the scene.** The Sun, the Earth and the Moon as in [Spring and neap tides](preset:SPRING_AND_NEAP_TIDES), with the Moon new at 192 200 km, stepped every half hour by *Velocity Verlet*. The scene stops at 428 400 s, 4.96 days, near the full Moon.

**Look.**

*t = 0.* The tide from the Moon: distance 1.922 × 10⁸ m, range 4.28125 ± 3.3 × 10⁻⁷ m. From the Sun: 1.496 × 10¹¹ m, 0.245754 ± 1.5 × 10⁻⁹ m. Both: cos ψ = 1.0000, a spring tide of 4.527 ± 6.7 × 10⁻⁷ m, the ranges the G M's (A5.43).

*t = 214200.* A quarter of the way round the Sun-relative month, cos ψ = 0.0002: the neap. The Moon is 1.92203 × 10⁸ m away and raises 4.28103 ± 0.0012 m, and both together 4.03526 ± 0.0028 m.

*t = 428400.* The full Moon, cos ψ = −1.0000. The Moon is 1.91646 × 10⁸ m away: the Sun's pull has disturbed the circle it started on, and it stands 554 km nearer; its tide is 4.31847 ± 0.0033 m. Both together, 4.56423 ± 0.0074 m. The ranges have grown with the World's declared error over 238 steps, most of it its estimate of the truncation (A5.6). Energy, momentum and angular momentum read *kept*.

**What it shows.** The tide's 1 / d³ is steep: half the distance gives eight times the tide. The Sun's tide, the same as ever, becomes a ripple on the Moon's, and spring and neap tides differ by 12 % in place of 170 %. The 4.3 m is still the equilibrium tide: a real ocean answering a Moon twice as near and a forcing period of 13.3 hours (half the 26.7 hour day it would bring) would resonate in its own basins, as ours do (A5.42).

**Try.** Set the Moon at a quarter of its distance, 96 100 km. Its equilibrium tide is 64 times ours, 34.25 m (from `tides.equilibrium_range`). Under it the tidal acceleration is 7.80645 × 10⁻⁵ m/s², its first term 2 G M R / d³ is 7.03902 × 10⁻⁵ m/s², and the remainder bound is 9.20981 × 10⁻⁶ m/s² (A5.41): at R / d = 0.066 the first term leaves out a tenth of the pull, inside the bound.

**Build it yourself.**

```python
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation import tides
from engine.tier5_gravitation.units import EARTH_GM, MOON_GM, SUN_GM

moon_distance = decimal("192200000", METRE)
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
scene.stop_at_time(decimal("428400", SECOND))
```

**Sources.** I. Newton, *Principia*, Book III, Prop. 36 (the force to move the sea as the inverse cube of the distance), Motte translation, ed. 1846; IERS Conventions (2010), Table 1.1.
