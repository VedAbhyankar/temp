**The question.** The Moon circles the Earth, and the Earth circles the Sun. Drawn round the Sun, does the Moon's path loop, tracing little circles on the Earth's great one? Which pulls the Moon harder, the Sun or the Earth?

**The calculator's answer.** The calculator has no closed form for three bodies (A5.9), so the answer is worked by hand. At the start the Moon is 1.499844 × 10¹¹ m from the Sun and 3.844 × 10⁸ m from the Earth. The Sun pulls each kilogram of it with G M / r² = 6.6743 × 10⁻¹¹ × 1.989 × 10³⁰ / (1.499844 × 10¹¹)² = 0.005901 m/s², the Earth with 6.6743 × 10⁻¹¹ × 5.972 × 10²⁴ / (3.844 × 10⁸)² = 0.002697 m/s²: the Sun pulls 2.19 times as hard. At new moon, with the Moon between the Earth and the Sun, the two pull opposite ways, and the Sun still wins by 0.00326 m/s². So the Moon is pulled toward the Sun at every point of its month. Its velocity round the Sun, near 30 km/s, is far larger than its 1 km/s round the Earth, and nearly square to the line to the Sun; a pull with a part toward the Sun across such a velocity bends the path toward the Sun. The Moon's path round the Sun is everywhere concave toward it, a wavy circle with no loops.

**In the scene.** A flat scene with gravitation between its bodies and no field, stepped every hour by velocity Verlet. The Sun, 1.989 × 10³⁰ kg, starts at rest at the origin. The Earth, 5.972 × 10²⁴ kg, starts at (1.496 × 10¹¹, 0) m moving at (0, 29 780) m/s; the Moon, 7.342 × 10²² kg, starts 3.844 × 10⁸ m beyond it, full moon, moving at (0, 30 802) m/s, the Earth's speed and 1022 m/s more. The scene stops at 2 551 443 s, one synodic month, 29.53 days.

**Look.**

t = 0. The Laws table reads energy, momentum and angular momentum kept.

t = 1 278 000 s, half a month. The Earth reads (1.44791 × 10¹¹, 3.76666 × 10¹⁰) m and the Moon (1.4444 × 10¹¹, 3.75468 × 10¹⁰) m: 370.9 × 10⁶ m from the Earth, on the Sun's side. New moon.

t = 2 552 400 s, the end. The Earth reads (1.30693 × 10¹¹ ± 1.3 × 10⁶, 7.28081 × 10¹⁰ ± 2.5 × 10⁵) m, the Moon (1.31006 × 10¹¹ ± 1.6 × 10⁶, 7.30298 × 10¹⁰ ± 8 × 10⁴) m: 383.6 × 10⁶ m from the Earth, on the far side from the Sun again. Full moon, a synodic month on. The Sun reads (57 469.1, 9821.39) m, moved by its recoil from the Earth and the Moon. The system's energy, momentum and angular momentum read kept within their ranges.

**What it shows.** The Moon goes round the Sun, wobbling inward and outward of the Earth's path by 384 000 km on a circle of 150 million km; its path runs forward all the way round. Its month round the Earth is a small ripple on its year round the Sun. Seen from the Earth it circles; seen from the Sun it runs a path whose curve always faces the Sun, since the Sun pulls it harder than the Earth everywhere.

**Try.** Move the Earth and the Moon out to Jupiter's distance, 7.7857 × 10¹¹ m, with the Sun's circular speed there: the Sun's pull falls 27 times, the Earth's stays, and at new moon the Earth now pulls harder: there the Moon's path bends away from the Sun, its curve no longer facing the Sun everywhere. It still does not loop. A loop needs the Moon's speed round the Earth, 1 km/s, to pass the Earth's speed round the Sun, 13 km/s at that distance, so that the Moon at new moon moves backward.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("3600", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
for name, x, vy, mass, radius in (
    ("Sun", "0", "0", "1.989e30", "695700000"),
    ("Earth", "1.496e11", "29780", "5.972e24", "6371000"),
    ("Moon", "1.499844e11", "30802", "7.342e22", "1737400"),
):
    scene.add_body(
        name,
        x=Vector2(decimal(x, METRE), 0.0 * METRE),
        v=Vector2(0.0 * METRE_PER_SECOND, decimal(vy, METRE_PER_SECOND)),
        mass=decimal(mass, KILOGRAM),
        radius=decimal(radius, METRE),
    )
scene.stop_at_time(decimal("2551443", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 22, "Kepler's Laws - Elliptical Orbits - Satellites"; the masses, radii and distances from NASA's Sun, Earth and Moon Fact Sheets (D. R. Williams, NSSDCA), the synodic month 29.53 days from the Moon Fact Sheet; G from CODATA 2018.
