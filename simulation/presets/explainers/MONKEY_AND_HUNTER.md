### The question

A hunter aims a dart straight at a monkey hanging from a branch 20 m away and 10 m up. The monkey lets go at the instant of the shot. The dart leaves at (20, 10) m/s, along the line of aim. Does it hit?

### The calculator's answer

The dart reaches the monkey's x when 20t = 20: at t = 1 s. By then the dart is at 10 × 1 − 4.9 × 1² = 5.1 m up, and the monkey at 10 − 4.9 = 5.1 m: they meet, 5.1 m up. Without gravity the dart would have reached (20, 10), where the monkey was; with it, both have fallen the same 4.9 m below where they would have been.

### In the scene

A flat scene. The Dart starts at (0, 0) m, moving at (20, 10) m/s, and the Monkey at (20, 10) m, at rest. Both have a = (0, −9.8) m/s², and both are stepped every 0.1 ms. A watch asks when they meet along x, and the scene stops there. No watch looks at the heights: whether they agree at that moment is the experiment.

### Look

At t = 0.5 s, the dart is at (10, 3.775245 ± 0.00025) m, where ± 0.00025 m is its range (the calculator: (10, 3.775) m), 1.225 m below its line of aim, which is 5 m up there. The monkey is at (20, 8.775245 ± 0.00025) m, 1.225 m below its branch. Each has fallen the same distance from where it would be without gravity.

At t = 1.0001 s, the meeting along x is noticed, an event. Its window runs from 0.9999 s to 1.0001 s and holds the calculator's 1 s, so the event is validated: its window holds the calculator's moment for it. Over it the dart is between 5.09998 and 5.10100 m up and the monkey between 5.09902 and 5.10196 m: both hold 5.1 m, and each other. The dart is still rising, at 0.2 m/s; the monkey falls at 9.8 m/s. The scene stops.

### What it shows

Seen from the monkey, the dart has no acceleration at all: both have the same acceleration, so their difference, the dart's motion relative to the monkey, is a straight line at the launch velocity (20, 10) m/s, aimed at the monkey. The relative velocity reads (20, 10) m/s at every moment of the run. Aiming straight at the monkey hits it at any launch speed, if the dart arrives before the monkey reaches the ground.

### Try

Fire at half the speed, (10, 5) m/s, along the same line: the dart still meets the monkey along x, at 2 s, but 9.6 m below the launch. Add a watch for the monkey's y = 0: it passes the ground at 1.4286 s, and only a ground, which Tier 1 does not have, would have stopped it there. Aim high instead, at (20, 12) m/s: at 1 s the dart is 7.1 m up and the monkey 5.1 m. The dart misses by 2 m, exactly the 2 m per second its aim was off.

### Build it yourself

```python
from simulation.uniform_field import surface_pull, turning_model_error, uniform_field_model_error
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
pull = -surface_pull("earth")  # the Earth's pull at its surface, one scalar per scene (A5.27, A0.20); the spans below are upper bounds on the flight (its top, its reach), rounded up (A0.14)
scene.carry_model_error(
    "the uniform field over the flight",
    uniform_field_model_error(decimal("15.1", METRE), "earth"),
    "first omitted term",
    "2 g_R dh / R, the planet's pull expanded about its surface (simulation/uniform_field.py)",
)
scene.carry_model_error(
    "the field's turning over the flight",
    turning_model_error(decimal("20.0", METRE), "earth"),
    "first omitted term",
    "g_R d / R, the pull's direction turning over the distance d (simulation/uniform_field.py)",
)
dart = scene.add_object(
    "Dart",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("20", METRE_PER_SECOND), decimal("10", METRE_PER_SECOND)),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
monkey = scene.add_object(
    "Monkey",
    x=Vector2(decimal("20", METRE), decimal("10", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, pull),
)
scene.stop_when(scene.watch_meeting(dart.id, monkey.id, axis=0))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lec. 4, "The Motion of Projectiles" (the monkey and the hunter, shown in the lecture hall).
