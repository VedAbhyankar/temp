**The question.** An elevator cab hangs 100 m up a shaft, a passenger inside holding an apple at shoulder height. The cable snaps. At that instant the passenger lets go of the apple. Seen from inside the falling cab, what does the apple do?

**The calculator's answer.** Every body in the cab is pulled by the Earth with a force in proportion to its mass, F = m g, and resists with the same mass, so all fall with the acceleration g, whatever their mass (A2.7). The apple's acceleration less the passenger's is zero: seen from the passenger, the apple stays where it was let go, **floating**, at (0.8, 1) m from the passenger's position. Nothing inside the cab tells that it is falling: it may as well be floating in empty space. This is the *equivalence principle* in its first form: inside a frame falling freely in a uniform pull, there is no pull at all. The Earth's pull is not uniform, though. It points at the Earth's centre and weakens with height, so across the cab it differs. An apple 1 m above the passenger is pulled less, by 2gh/r = 2 × 9.8199 × 1 / 6 371 108.8 = **3.083 × 10⁻⁶ m/s²**; one 0.8 m to the side is pulled toward the passenger by g d/r = **1.233 × 10⁻⁶ m/s²**, since the two pulls point at one centre. Over 4 s these *tidal* accelerations move the apple ½ × 3.083 × 10⁻⁶ × 4² = **24.7 µm** up and ½ × 1.233 × 10⁻⁶ × 4² = **9.86 µm** inward.

**In the scene.** A flat scene standing on the Earth, its real pull G M / r² toward its centre 6 371 008.8 m below the origin (`set_planet("earth")`, A5.27), stepped every 2 ms by forward Euler. The **Cab** (1000 kg) at (0, 100) m, the **Passenger** (70 kg) at (−0.5, 100) m and the **Apple** (0.2 kg) at (0.3, 101) m, all at rest at the start. The scene stops at 4 s. In the Relative motion tab, choose the apple seen from the passenger.

**Look.**

*t = 1.* The cab, the passenger and the apple all move at (0, −9.81992 ± 4.3 × 10⁻⁷) m/s, 4.91 m below their start by the calculator. The Relative motion tab: the apple at (0.799999385 ± 1.2 × 10⁻⁹, 1.00000154 ± 0.020) m from the passenger, moving at (−1.23305612 × 10⁻⁶ ± 5.5 × 10⁻¹⁴, 3.08264 × 10⁻⁶ ± 8.7 × 10⁻⁷) m/s: the tidal accelerations of the calculator's answer, times 1 s.

*t = 4.* The cab has fallen to 21.4796 ± 0.039 m (the calculator: 21.4407 m), 78.56 m below its start, moving at 39.28 m/s. The apple, seen from the passenger, is at (0.79999014 ± 4.9 × 10⁻⁹, 1.00002465 ± 0.079) m, moving at (−4.93226 × 10⁻⁶ ± 6.1 × 10⁻¹³, 1.2331 × 10⁻⁵ ± 9.7 × 10⁻⁶) m/s. Sideways it has come 9.86 µm nearer, its range a few nanometres. Upward its nominal drift is 25 µm, inside a range of ± 0.079 m that is Euler's declared error on each height, but its upward velocity, 12.3 ± 9.7 µm/s, is clear of zero.

**What it shows.** In a uniform pull a freely falling frame is weightless: the apple floats, water poured in the cab would hang in the air, and no experiment inside would show a pull. The equivalence holds because gravitational and inertial mass are equal, and for no other force: a wind or a push gives a heavy and a light body different accelerations. Einstein (1907) took the equivalence as a principle and built general relativity on it. The Earth's real pull shows its limit. The equivalence is local: over the cab's 1 m the pull differs by a part in 3 × 10⁶, and a long enough fall in a large enough cab shows the apple drift, upward and inward. Those tidal accelerations are what no choice of falling frame removes. The cab is also the first law's own test: seen from the passenger, the apple has no force on it and keeps its place, so the falling cab is an inertial frame for everything inside it, to within the tides.

**Try.** Give the apple a named force of (0, −0.01964) N, 1% of its weight, as if its gravitational mass were 1% larger than its inertial mass: seen from the passenger it now falls at 0.0982 m/s², reading (0.79999014, 0.21481 ± 0.079) m at 4 s, 0.785 m below where it was let go, moving at −0.39279 m/s; the cab would tell a fall from a float. Schedule the planet's pull off at 2 s (Environment panel, *on*): the three move on at (0, −19.6399) m/s, still together, the apple at (0.799992604, 1.0000185 ± 0.039) m from the passenger at 4 s, and the Laws table, counting from 2 s, reads all three laws kept.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.002", SECOND))
scene.set_planet("earth")
at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
scene.add_body(
    "Cab",
    x=Vector2(0.0 * METRE, decimal("100", METRE)),
    v=at_rest,
    mass=decimal("1000", KILOGRAM),
)
scene.add_body(
    "Passenger",
    x=Vector2(decimal("-0.5", METRE), decimal("100", METRE)),
    v=at_rest,
    mass=decimal("70", KILOGRAM),
)
scene.add_body(
    "Apple",
    x=Vector2(decimal("0.3", METRE), decimal("101", METRE)),
    v=at_rest,
    mass=decimal("0.2", KILOGRAM),
)
scene.stop_at_time(decimal("4", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 7 (weight, perceived gravity, and weightlessness in free fall); A. Einstein, "Über das Relativitätsprinzip und die aus demselben gezogenen Folgerungen", *Jahrbuch der Radioaktivität und Elektronik* 4, 411 (1907), its closing part on the principle of relativity and gravitation (a uniform pull and a uniformly accelerated frame are equivalent); *Principia* (1687), Definition I.
