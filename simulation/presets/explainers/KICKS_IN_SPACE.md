**The question.** Three 0.45 kg balls are kicked at 20 m/s from level ground in three directions: 30° up straight ahead, 45° up turned 30° to the side, and 60° up turned 45° the other way. How fast does each come down?

**The calculator's answer.** Each comes down at **20 m/s**. Each starts with ½ × 0.45 × 20² = **90 J**, and returns to the height it left, where the weight's work on it is zero. So each lands with 90 J, at 20 m/s. Kinetic energy is ½ m (v_x² + v_y² + v_z²), so turning to the side changes nothing. In the Earth's real pull, 9.82022 m/s² at the ground, they land at **2.03661 s**, **2.88021 s** and **3.52752 s**, at (35.275, 0, 0) m, (35.275, 0, 20.366) m and (24.943, 0, −24.943) m.

**In the scene.** A solid scene of three axes, x along, y up, z across, standing on the Earth (`set_planet("earth")`): its centre lies straight below the origin, along −y. The **Low kick**, the **Kick turned 30 degrees** and the **High kick turned back 45 degrees**, each 0.45 kg at the origin, kicked by `spherical(20 m/s, elevation, azimuth)`. They are stepped every 1 ms. Each has a watch for y = 0, and the scene stops at the last landing. The Earth does not turn here (A5.27). Its turning would add at most Ω² r + 2 Ω |v| = 0.0383 m/s² to a body's acceleration, 0.39% of its pull, at 30.1 m/s, the fastest a body moves; the ranges are the model's and leave it out.

**Look.**

*t = 1.* The three balls are 5.0948, 9.23694 and 12.4153 m up, with kinetic energies of 67.507, 49.203 and 35.157 J. Each has 90.0217 ± 0.043 J of mechanical energy, the ± being a range: the same number to 2 × 10⁻⁷ J, whatever its direction.

*t = 2.038.* The low kick lands, an event. Its window runs from 2.036 s to 2.039 s and holds 2.03661 s, so the event is **validated**: its window holds the calculator's moment for it. The calculator has it arriving at (17.3205, −10, 0) m/s: 20 m/s.

*t = 2.882.* The turned kick lands. The window, 2.880 s to 2.883 s, holds 2.88021 s: **validated**. It arrives at (12.2474, −14.1421, 7.07107) m/s: 20 m/s.

*t = 3.529.* The high kick lands. The window, 3.527 s to 3.530 s, holds 3.52752 s: **validated**. It arrives at (7.07107, −17.3205, −7.07107) m/s: 20 m/s. The scene stops.

**What it shows.** In three axes, as in two, energy has no direction. The dot product v · v adds every component's square, and the weight, along y but for its lean toward the Earth's centre, works on the vertical motion. The kick turned 30° to the side lands 40.732 m from the kicker, while the low and high kicks land 35.275 m away: complementary elevations, as at Tier 1.

**Try.** Turn the low kick 90° round, along z. It lands at (0, 0, 35.275) m at 2.03661 s, coming down at (0, −10, 17.3205) m/s: 20 m/s.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_planet("earth")
for name, up, turn in (
    ("Low kick", "30", "0"),
    ("Kick turned 30 degrees", "45", "30"),
    ("High kick turned back 45 degrees", "60", "-45"),
):
    ball = scene.add_body(
        name,
        x=Vector3(0.0 * METRE, 0.0 * METRE, 0.0 * METRE),
        v=spherical(
            decimal("20", METRE_PER_SECOND),
            degrees(decimal(up, DIMENSIONLESS)),
            degrees(decimal(turn, DIMENSIONLESS)),
        ),
        mass=decimal("0.45", KILOGRAM),
    )
    landing = scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.stop_when(landing)
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 11, "Work, Energy, and Universal Gravitation" (kinetic energy, the work of gravity); Lecture 3, "Vectors" (the dot product, in three dimensions).
