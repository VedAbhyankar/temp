**The question.** Newton imagined a cannon on a mountain so high that the air no longer slows its shot, fired level. A slow shot falls to the ground near the mountain; a faster one lands farther off. How fast must it go so that the ground curves away beneath it as fast as it falls, and it never lands? And how fast to leave the Earth for good?

**The calculator's answer.** The calculator has no closed form for bodies pulling on each other (A5.9), so the answer is worked by hand from Kepler's laws, which Newton's law gives for two bodies. With G M = 6.67430 × 10⁻¹¹ × 5.972 × 10²⁴ = 3.98589 × 10¹⁴ m³/s² and the muzzle at r₀ = 6371 km + 100 km = 6471 km from the Earth's centre, a shot fired level at v₀ is at an end of an ellipse with p = (r₀ v₀)² / G M and eccentricity e = |1 − p / r₀|. A shot slower than the circular speed √(G M / r₀) = 7848.3 m/s is at its farthest point, and meets the ground where its ellipse reaches r = 6371 km: cos φ = (p / R − 1) / e, φ measured from the nearest point. At 3000 m/s that is 467.0 km of ground away, after 156.49 s, Kepler's equation giving the time; at 6000 m/s, 1341.2 km, after 224.69 s. At 7900 m/s the shot is at the nearest point of an ellipse with e = 0.0132 that never comes nearer: it falls round the Earth for good. Escape needs zero energy, ½ v² = G M / r₀, a speed of √(2 G M / r₀) = 11 099.2 m/s; at 11 200 m/s the energy is +1.12 MJ per kilogram and the path is a hyperbola, e = 1.036.

**In the scene.** A flat scene with gravitation between its bodies, stepped every 0.5 s by velocity Verlet. The Earth, 5.972 × 10²⁴ kg and 6371 km in radius, is a body centred at (0, −6 371 000) m, so the ground below the mountain is at y = 0. Four 1 kg shots leave the mountain top at (0, 100 000) m, each 10 m above the last so that none starts on another, level at 3000, 6000, 7900 and 11 200 m/s. A watch marks where the 3000 m/s shot reaches y = −17 111.5 m, the ground's height 467 km round the Earth; the scene stops when the 6000 m/s shot reaches y = −140 660.3 m, the ground's height 1341 km round.

**Look.**

t = 0. The Laws table reads energy, momentum and angular momentum kept, each with its reason: every pull is along the line between two bodies.

t = 156.25 ± 0.25 s. The 3000 m/s shot reaches the ground: its event's window holds the 156.49 s worked by hand.

t = 225. The scene stops: the 6000 m/s shot's window is 224.75 ± 0.25 s, holding 224.69 s. It reads (1.33307 × 10⁶ ± 1.3, −141 298 ± 16) m, moving at (5772.73, −2148.16) m/s. The 7900 m/s shot reads (1.75553 × 10⁶, −139 374) m, 6474.2 km from the Earth's centre: it has fallen 139 km below the mountain's level and risen 3 km above its own start, since the ground curved away beneath it faster than it fell. The 11 200 m/s shot reads (2.48987 × 10⁶, −135 029) m, 6714.7 km from the centre, moving at 10 807.9 m/s and climbing away. The 6000 m/s shot is 6370.7 km from the centre, on the ground. The system's energy, momentum and angular momentum read kept; the Earth itself moves at 1.4 × 10⁻²¹ m/s, the recoil of 4 kg of shot.

**What it shows.** Falling and orbiting are one motion. Every shot falls toward the Earth's centre with the same pull; the faster ones travel so far sideways while they fall that the ground curves away beneath them. At 7.85 km/s the fall and the curve match at 100 km up, and the shot circles; at 11.1 km/s its kinetic energy pays the whole climb out of the Earth's potential, and it does not return. Newton drew this mountain in his *A Treatise of the System of the World* (1728), to show that the Moon is a shot that never lands.

**Try.** Fire a fifth shot at 7848 m/s: it circles at 100 km, its distance from the Earth's centre steady at 6471 km. Or switch the integrator to forward Euler: the 7900 m/s shot spirals outward, gaining energy every turn, Tier 3's drift.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.5", SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(True)
scene.add_body(
    "Earth",
    x=Vector2(0.0 * METRE, decimal("-6371000", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("5.972e24", KILOGRAM),
    radius=decimal("6371000", METRE),
)
balls = []
for speed, height in (
    ("3000", "100000"),
    ("6000", "100010"),
    ("7900", "100020"),
    ("11200", "100030"),
):
    balls.append(
        scene.add_body(
            f"Shot at {speed} m/s",
            x=Vector2(0.0 * METRE, decimal(height, METRE)),
            v=Vector2(decimal(speed, METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
            mass=decimal("1", KILOGRAM),
        )
    )
scene.watch_position(balls[0].id, decimal("-17111.5", METRE), axis=1)
scene.stop_when(scene.watch_position(balls[1].id, decimal("-140660.3", METRE), axis=1))
```

**Sources.** I. Newton, *A Treatise of the System of the World* (London, 1728), its figure of the mountain; MIT 8.01 Fall 1999 (Lewin), Lecture 14, "Escape Velocities - Bound and Unbound Orbits - Circular Orbits"; Lecture 22, "Kepler's Laws - Elliptical Orbits - Satellites". The Earth's mass and radius as Tier 5's presets take them (NASA, Earth Fact Sheet), G from CODATA 2018.
