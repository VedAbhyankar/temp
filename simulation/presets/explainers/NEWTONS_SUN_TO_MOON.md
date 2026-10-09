**The question.** In 1687 nobody had weighed the Moon. Newton weighed it by the sea. Book III of the *Principia*, Proposition 36, works out the Sun's force to move the sea from the Sun's mass and distance, both known from the planets. Proposition 37 takes the Moon's force from the tides themselves: at the mouth of the Avon, three miles below Bristol, Samuel Sturmy saw the water rise "about 45 feet" at new and full Moon and "25 only" at the quarters. If the spring tide is the sum of the two forces and the neap their difference, how strong is the Moon, and how heavy?

**The calculator's answer.** A source of G M at distance d pulls a point of the Earth's surface outward along the line by 2 G M R / d³ and inward across it by G M R / d³, to first order in R / d (A5.41). Newton added the two: the force that raises the sea under the source and the force that lowers it 90° away work on the same water, so his "force to move the sea" is 3 G M R / d³. Over the Earth's own pull g = G M_E / R² it is

F / g = 3 (M / M_E) (R / d)³.

For the Sun, G M = 1.32712440041 × 10²⁰ m³/s² and d = 1 au = 149 597 870 700 m, this is 1 to **1.29615 × 10⁷**. Newton's figure is 1 to **12 868 200**: his Sun is right within 0.72 %. For the Moon, G M = 4.9028001 × 10¹² m³/s² at 384 400 km, it is 1 to **5.95248 × 10⁶**. Newton's figure is 1 to **2 871 400**: his Moon is 2.07 times too strong.

The same forces, set against the Earth's gravity, raise Newton's equilibrium tide (A5.42). The sea stands where g h plus the tide's potential is the same everywhere, so the range from high water under the source to low water across it is

H = (3/2) (M / M_E) R⁴ / d³:

**0.535156 ± 3.6 × 10⁻⁸ m** for the Moon and **0.245766 ± 1.5 × 10⁻⁹ m** for the Sun, each range the G M's alone. The Moon's tide is **2.1775** times the Sun's. Newton's proportion is **4.4815** to 1.

**In the scene.** A flat scene, stepped every hour by *Velocity Verlet*, with gravitation between bodies. The **Sun**, given by its G M, 1.32712440041 × 10²⁰ m³/s² (A5.43), rests at the origin; the Earth and the Moon are given by theirs. The **Earth** and the **Moon** circle their centre of mass, which lies 1 au from the Sun and moves at the speed of a circular orbit. The Moon is new: it stands on the line between the Earth and the Sun, 384 400 km from the Earth. The scene runs one step, one hour. The tide readings are worked from the bodies' places at each moment (`simulation/tide_readings.py`), and the evidence rows set them beside Newton's figures.

**Look.**

*t = 0.* The readings give the tide from the Moon, distance 3.844 × 10⁸ m, range 0.535156 ± 4.1 × 10⁻⁸ m; from the Sun, distance 1.49603 × 10¹¹ m, range 0.245743 ± 1.5 × 10⁻⁹ m; and both together, cos ψ = 1.0000, a spring tide of 0.780899 ± 9.2 × 10⁻⁸ m. Each body is given by its G M, so the ranges are the G M's and the places', and G's 67 parts per million are in none of them (A5.43).

The Earth stands 4671 km beyond the pair's centre of mass, so the Sun is 1.49603 × 10¹¹ m from it and its tide 0.245743 m, the ratio 2.1777.

*t = 3600.* The Moon has moved 103 500 km along its orbit about the Sun and turned 0.55° about the Earth; the readings move in the sixth digit. The evidence rows:

| Newton's figure | Modern masses | Ratio |
|---|---|---|
| the Moon's force to the Sun's, 4.4815 | 2.1777 | 2.058 |
| gravity to the Sun's force, 12 868 200 | 1.29615 × 10⁷ | 1.0072 |
| gravity to the Moon's force, 2 871 400 | 5.95248 × 10⁶ | 2.07 |
| Sturmy's spring over neap, 45 / 25 = 1.8 | 2.69822 | 0.667 |

Each verdict reads *undecided*: Newton printed his figures as exact deductions, with no uncertainty (DATA.md).

**What it shows.** Newton's method is sound and his Sun is right. His Moon is wrong because Bristol's tide is far from the equilibrium tide. At Bristol, spring over neap is 1.8, so the Sun's share is (1.8 − 1)/(1.8 + 1) = 0.29 of the Moon's, where the equilibrium tide gives 0.46. The Bristol Channel answers the Moon's 12.42 hour pull more strongly than the Sun's 12 hour pull: it is a basin with a period of its own near the lunar one. The same unequal answer shows at Eastport, at the mouth of the Bay of Fundy, where NOAA's harmonic constants give S2 over M2 as 0.415 m / 2.648 m = 0.157. From his 4.4815 Newton took the Moon's mass as 1/39.788 of the Earth's (Prop. 37, Cor. 4). The modern G M ratio gives 1/81.3006. The equilibrium tide rests on a sea that keeps up with the pull at every moment, with no motion and no resonance of its own (A5.42), and a coastal channel breaks that assumption.

**Try.** Put Plymouth's figures in for Sturmy's: Newton gives L + S to L − S as 41 to 23, from Samuel Colepress's 20½ and 11½ feet. Then S / L = 18 / 64 = 0.28, close to Bristol's 0.29 and as far from the equilibrium 0.46: both harbours answer the lunar period more strongly.

**Build it yourself.**

```python
from engine.tier1_vectors.vector import Vector2
from engine.tier5_gravitation import tides
from engine.tier5_gravitation.units import EARTH_GM, MOON_GM, SUN_GM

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

**Sources.** I. Newton, *The Mathematical Principles of Natural Philosophy*, tr. A. Motte (1729), ed. N. W. Chittenden (New York, 1846), Book III, Props. 36 and 37, pp. 449–452 (`simulation/datasets/files/principia_book3_props36_37_motte1846.txt`); NOAA CO-OPS harmonic constants, station 8410140, Eastport (retrieved 2026-10-07); IERS Conventions (2010), Table 1.1 (the G M of the Sun and the Moon); IAU 2012 Resolution B2 (the astronomical unit).
