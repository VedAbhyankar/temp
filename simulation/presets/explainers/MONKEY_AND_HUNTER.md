### The question

A hunter aims a dart straight at a monkey hanging 20 m away and 10 m up. The monkey lets go at the instant of the shot. The dart leaves at (20, 10) m/s, along the line of aim. Does it hit?

### The calculator's answer

The dart reaches the monkey's x at 20t = 20, t = 1 s. Without gravity it would be at (20, 10) m, where the monkey hung. With gravity both have fallen the same ½g(1 s)² = 4.91 m below where they would have been: the dart is at 10 − 4.91 = 5.09 m, and so is the monkey.

### In the scene

The Dart leaves the origin at (20, 10) m/s; the Monkey hangs at (20, 10) m and lets go. Both have the Earth's surface pull. A watch stops the run when they meet along x; no watch looks at the heights, which are the experiment. The step is 0.1 ms.

### Look

At t = 0 s, the dart leaves the origin aimed at the monkey.

At t = 0.5 s, the dart is at (10, 3.77) m and the monkey at (20, 8.77) m: each has fallen 1.23 m, and the dart is still on its line of sight to the monkey.

At t = 1 s, the dart reaches the monkey at 5.09 m up, and the run stops.

### What it shows

Seen from the monkey the dart has no acceleration, since both have the same: relative to the monkey it flies straight along the line of aim at (20, 10) m/s. Aiming at the monkey hits it at any launch speed, provided the dart arrives before the monkey reaches the ground.

### Try

Fire at (10, 5) m/s: the meeting comes at 2 s, 9.64 m below the launch, after the monkey passed the ground at 1.43 s. Aim high at (20, 12) m/s: at 1 s the dart is 2 m above the monkey, the 2 m/s its aim was off.

### Where the model stops

No air (A0.14): drag slows the dart more than the monkey, and the dart passes below it.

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
