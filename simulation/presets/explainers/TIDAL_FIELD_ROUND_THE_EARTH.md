**The question.** The Moon pulls the whole Earth toward it, at 3.3180 × 10⁻⁵ m/s² at the centre. A pull toward the Moon would heap the sea on the near side alone. Yet the sea rises on both sides, twice a day. Set four drops of water on a ring of the Earth's radius and let them fall with the Earth toward the Moon: where do they go?

**The calculator's answer.** In the frame of the Earth's centre, which falls freely toward the Moon, each drop moves by the Moon's pull at the drop less its pull at the centre (A5.41):

a_tide = a(D + r) − a(D),   a(x) = −G M x / |x|³.

Its first term in r / d is (G M / d³)(3 (u · r) u − r): 2 G M R / d³ = 1.09985 × 10⁻⁶ m/s² outward along the line, on both sides, and G M R / d³ = 5.49923 × 10⁻⁷ m/s² inward across it. Worked whole from `gravity.acceleration`, the tide is 1.12781 × 10⁻⁶ m/s² under the Moon, 1.0731 × 10⁻⁶ m/s² on the far side and (−1.36669 × 10⁻⁸, −5.49697 × 10⁻⁷) m/s² at the top of the ring; the first term leaves out at most 2.92335 × 10⁻⁸ m/s² (`tides.remainder_bound`), and every difference lies inside it. Over 6 hours a drop that keeps its acceleration moves ½ a t²: 263.1 m outward under the Moon, 250.3 m on the far side, 128.2 m inward across.

**In the scene.** A flat scene, x toward the Moon, stepped every 600 s by *Velocity Verlet*, with gravitation between bodies. The **Moon**, given by its G M, 4.9028001 × 10¹² m³/s² (A5.43; its mass G M / G = 7.346 × 10²² kg), rests at (384 400 km, 0). The scene is set in the frame of the Earth's centre, which falls toward the Moon; in that frame the fall, reversed, is a uniform field, −a(D) = (−3.3180 × 10⁻⁵, 0) m/s², and it acts on every body but the Moon. A 1 kg marker, **Earth's centre**, sits at the origin. Four 1 kg drops, **Drop 0 deg** to **Drop 270 deg**, sit on a ring of radius 6371.0088 km, the Earth's mean radius, at rest. The Earth's own pull is left out of the scene, so that the tide alone moves the drops; the Earth's pull is the same at every point of the ring, toward the centre, and holds the sea to the ground (see *What it shows*). The scene stops at 6 hours.

**Look.**

*t = 0.* Every body is at rest. The system's momentum is zero; its energy, −63 775.6 ± 0.0039 J, is the drops' and the marker's potential in the Moon's pull and in the uniform field.

*t = 3600.* **Drop 0 deg**, under the Moon, moves outward at 0.00406011 ± 1.5 × 10⁻⁸ m/s: 1.1278 × 10⁻⁶ m/s² for an hour. **Drop 180 deg** moves the other way at 0.00386315 m/s, 1.0731 × 10⁻⁶ m/s². **Drop 90 deg** and **Drop 270 deg** move inward at 0.00197891 ± 1.3 × 10⁻¹⁰ m/s, 5.497 × 10⁻⁷ m/s², and both drift 4.92 × 10⁻⁵ m/s away from the Moon, the −1.367 × 10⁻⁸ m/s² of the exact tide across. **Earth's centre** stays, its velocity 0 ± 1.5 × 10⁻⁸ m/s. The Laws table reads momentum *changes, as the environment allows*: the uniform field pulls from outside the bodies.

*t = 21600.* The scene stops at 6 hours. Read at full precision, **Drop 0 deg** is at x = 6 371 271.897 ± 0.00096 m, 263.097 m beyond its start, moving outward at 0.024361 ± 8.9 × 10⁻⁸ m/s, 1.1278 × 10⁻⁶ m/s² × 21 600 s. **Drop 180 deg** is at x = −6 371 259.133 m, 250.333 m beyond its start the other way, moving at −0.0231792 m/s. **Drop 90 deg** and **Drop 270 deg** are at y = ±6 370 880.567 ± 8.2 × 10⁻⁶ m, 128.233 m in, moving inward at 0.0118734 ± 7.6 × 10⁻¹⁰ m/s, and each has drifted 3.188 ± 0.00095 m away from the Moon, ½ × 1.367 × 10⁻⁸ m/s² × (21 600 s)². The ring is now an oval: its diameter along the line has grown by 513.430 m, by hand ½ (1.12781 + 1.0731) × 10⁻⁶ m/s² × (21 600 s)² = 513.4 m, and across it has shrunk by 256.466 m. **Earth's centre** is at 0 ± 0.00095 m. Energy and angular momentum read *kept*; the momentum has changed by the uniform field's push on the five 1 kg bodies, 5 × 3.3180 × 10⁻⁵ m/s² × 21 600 s, (−3.58345 ± 0.00048, 0) kg m/s, as the environment allows.

**What it shows.** The tide is the difference between two pulls. The Moon pulls the near drop harder than the centre and the centre harder than the far drop, so both drops leave the centre along the line, and the ring stretches into two bulges; across the line the pulls converge on the Moon and squeeze the ring. On the Earth the sea does not fly off: the Earth's own pull, 9.82 m/s², holds it, and the tide shifts the level where it rests by a part in ten million of that pull. Newton's equilibrium tide finds that level ([Spring and neap tides](preset:SPRING_AND_NEAP_TIDES)).

**Try.** Put the drops at 45° as well. At 45° the first term is (G M R / d³)(3 cos 45° u − r̂) at the drop: 5.49923 × 10⁻⁷ × (3/√2 − 1/√2, −1/√2) → (7.777 × 10⁻⁷, −3.888 × 10⁻⁷) m/s², a push outward and toward the line. Between the line and 54.7° from it the tide pushes outward; beyond, inward, where 3 cos² θ = 1.

**Build it yourself.**

```python
from engine.tier1_vectors.angles import PI, polar
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier5_gravitation import tides
from engine.tier5_gravitation.units import EARTH_RADIUS, MOON_GM

still = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
moon_at = Vector2(decimal("384400000", METRE), 0.0 * METRE)
centre = Vector2(0.0 * METRE, 0.0 * METRE)
scene.set_axes(2)
scene.set_step_size(decimal("600", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.set_gravity(-tides.pull(MOON_GM, moon_at, centre))
moon = scene.add_body("Moon", x=moon_at, v=still, gm=MOON_GM)
scene.unregister("uniform field", moon.id)
scene.add_body("Earth's centre", x=centre, v=still, mass=decimal("1", KILOGRAM))
for k in range(4):
    angle = 2.0 * PI * k / 4.0
    scene.add_body(f"Drop {k * 90} deg", x=polar(EARTH_RADIUS, angle), v=still,
                   mass=decimal("1", KILOGRAM))
scene.stop_at_time(decimal("21600", SECOND))
```

**Sources.** I. Newton, *Principia*, Book I, Prop. 66 and its corollaries (the Sun's disturbing force on a body near a planet, the tidal force), and Book III, Prop. 24 (the tides from the Sun's and Moon's actions), Motte translation, ed. 1846; IERS Conventions (2010), Table 1.1 (the Moon's G M); MIT 18.01 Fall 2006 (Jerison), Lecture 38 (Taylor's series).
