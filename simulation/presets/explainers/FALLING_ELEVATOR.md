### The question

An elevator cab hangs 100 m up a shaft, a passenger inside holding an apple at shoulder height. The cable snaps. At that instant the passenger lets go of the apple. Seen from inside the falling cab, what does the apple do?

### The calculator's answer

Every body in the cab is pulled by the Earth with a force in proportion to its mass, $F = m g$, and resists with the same mass, so all fall with the acceleration $g$, whatever their mass (A2.7). The apple's acceleration less the passenger's is zero: seen from the passenger, the apple stays where it was let go, floating, at (0.8, 1) m from the passenger's position. Nothing inside the cab tells that it is falling: it may as well be floating in empty space. This is the *equivalence principle* in its first form: inside a frame falling freely in a uniform pull, there is no pull at all. The Earth's pull is not uniform, though. It points at the Earth's centre and weakens with height, so across the cab it differs. An apple 1 m above the passenger is pulled less, and one 0.8 m to the side is pulled toward the passenger, since the two pulls point at one centre:

$$
\begin{aligned}
\frac{2 g h}{r} &= \frac{2 × 9.8199 m/s² × 1 m}{6\,371\,108.8 m} = 3.083 × 10⁻⁶ m/s²\\
\frac{g d}{r} &= \frac{9.8199 m/s² × 0.8 m}{6\,371\,108.8 m} = 1.233 × 10⁻⁶ m/s²
\end{aligned}
$$

Over 4 s these tidal accelerations move the apple $½ × 3.083 × 10⁻⁶ m/s² × (4 s)² = 24.7 µm$ up and $½ × 1.233 × 10⁻⁶ m/s² × (4 s)² = 9.86 µm$ inward.

### In the scene

A flat scene standing on the Earth, its real pull $GM/r²$ toward its centre 6 371 008.8 m below the origin (`set_planet("earth")`, A5.27), stepped every 2 ms by Störmer–Verlet on the action. The Cab (1000 kg) at (0, 100) m, the Passenger (70 kg) at (−0.5, 100) m and the Apple (0.2 kg) at (0.3, 101) m, all at rest at the start. The scene stops at 4 s. In the Relative motion tab, choose the apple seen from the passenger.

### Look

At t = 1 s, the cab, the passenger and the apple all move at (0, −9.81992 ± 8.4 × 10⁻⁸) m/s, 4.91 m below their start by the calculator. The Relative motion tab: the apple at (0.799999, 1.0000000 ± 8.2 × 10⁻⁸) m from the passenger, moving at (−1.23306 × 10⁻⁶, 3.08264 × 10⁻⁶ ± 1.7 × 10⁻⁷) m/s: the tidal accelerations of the calculator's answer, times 1 s.

At t = 4 s, the cab has fallen to 21.4404 ± 7.4 × 10⁻⁷ m, 78.5596 m below its start, moving at 39.28 m/s. The apple, seen from the passenger, is at (0.79999, 1.00002 ± 1.5 × 10⁻⁶) m, moving at (−4.93226 × 10⁻⁶ ± 7.9 × 10⁻⁷, 1.23308 × 10⁻⁵ ± 7.9 × 10⁻⁷) m/s. Sideways it has come 9.86 µm nearer and upward it has drifted 24.7 µm, the calculator's two figures, each beyond its range of 1.5 µm; the upward velocity, 12.3 µm/s, is clear of zero.

### What it shows

In a uniform pull a freely falling frame is weightless: the apple floats, water poured in the cab would hang in the air, and no experiment inside would show a pull. The equivalence holds because gravitational and inertial mass are equal, and for no other force: a wind or a push gives a heavy and a light body different accelerations. Einstein (1907) took the equivalence as a principle and built general relativity on it. The Earth's real pull shows its limit. The equivalence is local: over the cab's 1 m the pull differs by a part in 3 × 10⁶, and a long enough fall in a large enough cab shows the apple drift, upward and inward. Those tidal accelerations are what no choice of falling frame removes. The cab is also the first law's own test: seen from the passenger, the apple has no force on it and keeps its place, so the falling cab is an inertial frame for everything inside it, to within the tides.

### Try

Give the apple a named force of (0, −0.01964) N, 1% of its weight, as if its gravitational mass were 1% larger than its inertial mass: seen from the passenger it now falls at 0.0982 m/s², reading (0.79999, 0.214421 ± 1.5 × 10⁻⁶) m at 4 s, 0.785 m below where it was let go, moving at −0.392791 m/s; the cab would tell a fall from a float. Schedule the planet's pull off at 2 s (Environment panel, *on*): the three move on at (0, −19.6399) m/s, still together, the apple at (0.799993, 1.00002 ± 1.1 × 10⁻⁶) m from the passenger at 4 s, and the Laws table, counting from 2 s, reads all three laws kept.

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 7 (weight, perceived gravity, and weightlessness in free fall); A. Einstein, "Über das Relativitätsprinzip und die aus demselben gezogenen Folgerungen", *Jahrbuch der Radioaktivität und Elektronik* 4, 411 (1907), its closing part on the principle of relativity and gravitation (a uniform pull and a uniformly accelerated frame are equivalent); *Principia* (1687), Definition I.
