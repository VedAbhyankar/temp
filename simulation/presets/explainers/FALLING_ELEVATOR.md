**The question.** An elevator cab hangs 100 m up a shaft, a passenger inside holding an apple at shoulder height. The cable snaps. At that instant the passenger lets go of the apple. Seen from inside the falling cab, what does the apple do? Einstein called the answer the happiest thought of his life.

**The calculator's answer.** Every body in the cab is pulled by the Earth with a force in proportion to its mass, F = m g, and resists with the same mass, so all fall with the acceleration g, whatever their mass (Tier 2's A2.7). The apple's acceleration less the passenger's is zero: seen from the passenger, the apple stays where it was let go, **floating**, at (0.8, 1) m from the passenger's position. Nothing inside the cab tells that it is falling: an observer in it may as well be floating in empty space. This is the *equivalence principle*, in its first form: a frame falling freely in a uniform pull is, inside it, a frame with no pull at all. The Earth's pull is not uniform, though. It points at the Earth's centre and weakens with height, so across the cab it differs: an apple 1 m above the passenger is pulled less by 2gh/r = 2 × 9.82 × 1/6 371 109 = **3.083 × 10⁻⁶ m/s²**, and one 0.8 m to the side is pulled toward the passenger by g d/r = **1.233 × 10⁻⁶ m/s²**, since the two pulls point at one centre. Over 4 s these *tidal* accelerations move the apple ½ × 3.083 × 10⁻⁶ × 4² = **25 µm** up and ½ × 1.233 × 10⁻⁶ × 4² = **9.9 µm** inward.

**In the scene.** A flat scene standing on the Earth, its real pull G M / r² toward its centre 6371 km below the origin (`set_planet("earth")`, A5.27), stepped every 2 ms by forward Euler. The **Cab** (1000 kg) at (0, 100) m, the **Passenger** (70 kg) at (−0.5, 100) m and the **Apple** (0.2 kg) at (0.3, 101) m, all at rest at the start. The scene stops at 4 s. In the Relative motion tab, choose the apple seen from the passenger.

**Look.**

*t = 1.* The cab, the passenger and the apple all move at (·, −9.81992 ± 3.2 × 10⁻⁷) m/s: 9.82 m fallen in the first second. The Relative motion tab: the apple at (0.799999385 ± 1.2 × 10⁻⁹, 1.00000154 ± 0.02) m from the passenger, moving at (−1.23305612 × 10⁻⁶ ± 4 × 10⁻¹⁴, 3.08264 × 10⁻⁶ ± 6.3 × 10⁻⁷) m/s: the tidal accelerations of the calculator's answer, times 1 s.

*t = 4.* The cab has fallen to 21.4796 ± 0.039 m (the calculator: 21.4407 m), 78.56 m below its start, moving at 39.28 m/s. The apple, seen from the passenger, is at (0.79999014 ± 4.9 × 10⁻⁹, 1.00002465 ± 0.079) m, moving at (−4.93226 × 10⁻⁶ ± 5.5 × 10⁻¹³, 1.2331 × 10⁻⁵ ± 8.7 × 10⁻⁶) m/s. Sideways it has come 9.86 µm nearer, its range a few nanometres; upward its nominal drift is 25 µm, inside a range of ± 0.079 m that is Euler's declared error on each height, but its upward velocity, 12.3 ± 8.7 µm/s, is clear of zero.

**What it shows.** In a uniform pull a freely falling frame is perfectly weightless: the apple floats, a cup of water poured in the cab would hang in the air, and no experiment inside would show a pull. The equivalence holds because gravitational and inertial mass are equal, and for no other force: a wind or a push gives a heavy and a light body different accelerations. Einstein (1907) took the equivalence as a principle and built general relativity on it. The Earth's real pull shows its limit. The equivalence is local: over the cab's 1 m, the pull differs by a part in 3 × 10⁶, and a long enough fall in a large enough cab would show the apple drift, upward and inward. Those tidal accelerations are what no choice of falling frame removes.

**Try.** Give the apple a named force of (0, −0.01964) N, 1% of its weight, as if its gravitational mass were 1% larger than its inertial mass: seen from the passenger it now falls at 0.0982 m/s², 0.786 m in 4 s, and the cab would tell a fall from a float. Turn the planet's pull off at 2 s (Environment panel, *on*): the three move on at their velocities, still together.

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

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 7 (weight, perceived gravity, and weightlessness in free fall); A. Einstein, "Über das Relativitätsprinzip und die aus demselben gezogenen Folgerungen", *Jahrbuch der Radioaktivität und Elektronik* 4 (1907), §17 (the equivalence of a uniform pull and an accelerated frame); *Principia* (1687), Definition I.
