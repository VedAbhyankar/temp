**The question.** Three 0.45 kg balls are kicked at 20 m/s from level ground in three directions: 30° up straight ahead, 45° up turned 30° to the side, and 60° up turned 45° the other way. How fast does each come down?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Each comes down at **20 m/s**. Each starts with ½ × 0.45 × 20² = **90 J**, and returns to the height it left, where the weight's work on it is zero. So each lands with 90 J, at 20 m/s. Kinetic energy is ½ m (v_x² + v_y² + v_z²), so turning to the side changes nothing. They land at **2.040816 s**, **2.886150 s** and **3.534798 s**, at (35.348, 0, 0) m, (35.348, 0, 20.408) m and (24.995, 0, −24.995) m.

**In the scene.** A solid scene of three axes, x along, y up, z across, with Earth's field, (0, −9.8, 0) m/s². The **Low kick**, the **Kick turned 30 degrees** and the **High kick turned back 45 degrees**, each 0.45 kg (a body with a mass, whose acceleration is the net force over its mass) at the origin, kicked by `spherical(20 m/s, elevation, azimuth)`. They are stepped every 1 ms (dt = 1 ms, the length of one step, one advance of the clock). Each has a watch, a question the scene asks as it runs, for y = 0, and the scene stops at the last landing.

**Look.**

*t = 1.* The three balls are 5.1049, 9.24704 and 12.4254 m up, with kinetic energies of 67.509, 49.242 and 35.226 J. Each has 90.0216 ± 0.0216 J of mechanical energy, the ± being a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included): the same number, to the last digit printed, whatever its direction.

*t = 2.042.* The low kick lands, an event. Its window, the stretch of time it surely lies in, runs from 2.040 s to 2.043 s and holds 2.040816 s, so the event is **validated**: its window holds the calculator's moment for it. The calculator has it arriving at (17.3205, −10, 0) m/s: 20 m/s.

*t = 2.888.* The turned kick lands. The window, 2.886 s to 2.889 s, holds 2.886150 s: **validated**. It arrives at (12.2474, −14.1421, 7.07107) m/s: 20 m/s.

*t = 3.536.* The high kick lands. The window, 3.534 s to 3.537 s, holds 3.534798 s: **validated**. It arrives at (7.07107, −17.3205, −7.07107) m/s: 20 m/s. The scene stops.

**What it shows.** In three axes, as in two, energy has no direction. The dot product v · v adds every component's square, and the weight, along y alone, works only on the vertical motion. The kick turned 30° to the side lands 40.816 m from the kicker, while the low and high kicks land 35.348 m away: complementary elevations, as at Tier 1.

**Try.** Turn the low kick 90° round, along z. It lands at (0, 0, 35.348) m at 2.040816 s, coming down at (0, −10, 17.3205) m/s: 20 m/s.

**Build it yourself.**

```python
scene.set_axes(3)
scene.set_step_size(decimal("0.001", SECOND))
scene.set_gravity(
    Vector3(
        0.0 * METRE_PER_SECOND_SQUARED,
        decimal("-9.8", METRE_PER_SECOND_SQUARED),
        0.0 * METRE_PER_SECOND_SQUARED,
    )
)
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
