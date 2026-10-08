**The question.** The Sun pulls the Earth 178 times harder than the Moon does, yet the Moon raises the larger tide. A tide is the difference between a pull at the near side and at the centre, so it depends on how fast the pull falls with distance. Bend gravitation to fall as 1 / r³ (A5.3): what becomes of the tides?

**The calculator's answer.** Under a pull k / rⁿ, with k = G M (1 m)ⁿ⁻², the tidal acceleration's first term is n k R / dⁿ⁺¹ outward along the line and k R / dⁿ⁺¹ inward across it (A5.41), so it falls one power faster than the pull. The equilibrium range is (n + 1) k R² / (2 g dⁿ⁺¹), with the Earth's own surface pull g = k_E / Rⁿ (A5.42). For n = 3:

H = 2 (M / M_E) R⁵ / d⁴.

For the Moon, M / M_E = 1/81.3006 and R⁵ / d⁴ = 0.481 m, so H = **0.0118262 m**, 1.18 cm. For the Sun, 333 000 Earth masses at 389 times the Moon's distance, H = **1.39537 × 10⁻⁵ m**, 14 µm. The Sun's tide is 0.00118 of the Moon's, where in our universe it is 0.46. Spring and neap tides differ by 28 µm in 1.2 cm.

The Earth's own pull at its surface, G M_E (1 m) / R³, is 1.541 × 10⁻⁶ m/s², and the Moon's tidal pull along the line 3 G M (1 m) R / d⁴ is 4.29181 × 10⁻¹⁵ m/s². Each pull equals Newton's at 1 m, so at planetary distances every pull is millions of times weaker; the tide's height is the ratio of two weak pulls.

**In the scene.** The scene bends A5.3 to the power 3 before anything is added, and then builds the Sun, the Earth and the Moon as in [Newton's Sun and Moon](preset:NEWTONS_SUN_TO_MOON): a flat scene, stepped every hour by *Velocity Verlet*, the Moon new between the Earth and the Sun. The speeds are those of circular orbits under the inverse square. Under 1 / r³ each pull is Newton's times 1 m / d, 2.6 × 10⁻⁹ between the Earth and the Moon and 6.7 × 10⁻¹² between the Earth and the Sun, so in the hour the scene runs each body moves on a straight line. The tide readings work the equilibrium range with the scene's own power.

**Look.**

*t = 0.* The tide from the Moon, distance 3.844 × 10⁸ m, has range 0.0118262 ± 9.5 × 10⁻¹⁰ m; from the Sun, distance 1.49603 × 10¹¹ m, 1.39537 × 10⁻⁵ ± 8.7 × 10⁻¹⁴ m; both, cos ψ = 1.0000, 0.0118401 ± 1.9 × 10⁻⁹ m, each body given by its G M (A5.43). The laws read *kept*: under any power the pulls come in equal and opposite pairs along the line between the bodies.

*t = 3600.* The Earth has moved 1.0727 × 10⁸ m along y and the Moon 1.03582 × 10⁸ m, each at its starting speed: the Earth's velocity has turned by 4.5 × 10⁻¹⁰ m/s across its 29 797.2 m/s. The Moon is now 3.84418 × 10⁸ m away and raises 0.011824 m.

**What it shows.** A steeper law makes tides a near-field effect. Under 1 / r² the tide falls as 1 / d³ and the Sun and Moon raise comparable tides, because the Sun's mass and distance happen to match the Moon's angular size: (M / d³) is the density times the cube of the angular size. Under 1 / r³ the tide falls as 1 / d⁴, the extra power of the Sun's 389-fold distance wins, and the month's spring and neap tides vanish. The same scene shows that under 1 / r³ no orbit near a circle is stable ([Inverse-cube gravity: the orbit spirals in](preset:INVERSE_CUBE_SPIRAL)).

**Try.** Bend the power to 4 in place of 3. The range is (5/2)(M / M_E) R⁶ / d⁵: `tides.equilibrium_range` gives the Moon 0.000245007 m and the Sun 7.4291 × 10⁻¹⁰ m, its share 3.03 × 10⁻⁶ of the Moon's, smaller by another factor of 389.

**Build it yourself.**

```python
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation import tides
from engine.tier5_gravitation.units import EARTH_GM, MOON_GM, SUN_GM

scene.bend("A5.3", 3)
moon_distance = decimal("384400000", METRE)
sun_distance = decimal("149597870700", METRE)
scene.set_axes(2)
scene.set_step_size(decimal("3600", SECOND))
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
scene.stop_at_time(decimal("3600", SECOND))
```

**Sources.** I. Newton, *Principia*, Book I, Prop. 66, Cor. 14 (the force to move the sea as the density and the cube of the apparent diameter), in the Motte translation, ed. 1846; IERS Conventions (2010), Table 1.1.
