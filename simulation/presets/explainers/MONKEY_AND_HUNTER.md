### The question

A hunter aims a dart straight at a monkey hanging from a branch 20 m away and 10 m up. The monkey lets go at the instant of the shot. The dart leaves at (20, 10) m/s, along the line of aim. Does it hit?

### The calculator's answer

The dart reaches the monkey's x when 20t = 20: at t = 1 s. By then the dart is at 10 × 1 − 4.910112 × 1² = 5.0899 m up, and the monkey at 10 − 4.910112 = 5.0899 m: they meet, 5.0899 m up. Without gravity the dart would have reached (20, 10), where the monkey was; with it, both have fallen the same 4.910112 m below where they would have been.

### In the scene

A flat scene. The Dart starts at (0, 0) m, moving at (20, 10) m/s, and the Monkey at (20, 10) m, at rest. Both have a = (0, −9.820223) m/s², and both are stepped every 0.1 ms. A watch asks when they meet along x, and the scene stops there. No watch looks at the heights: whether they agree at that moment is the experiment.

### Look

At t = 0 s, the dart is at (0, 0) m, moving at (20, 10) m/s, and the monkey is at (20, 10) m, at rest.

At t = 0.5 s, the dart is at (10, 3.77272 ± 0.00025) m, where ± 0.00025 m is its range (the calculator: (10, 3.77247) m). The monkey, which has dropped from (20, 10) m, is at (20, 8.77272 ± 0.00025) m (the calculator: 8.77247 m). Both fall alike: each has lost 1.22753 m, and the dart sits 1.23 m below its line of sight to the monkey.

At t = 1 s, the meeting along x is noticed. Its window runs from 0.99989 s to 1.00011 s, 1 ± 0.00011 s, and holds the calculator's 1 s, so the event is validated. At the stop the dart is at (20.002, 5.0904 ± 0.0005) m and the monkey at (20, 5.0894 ± 0.0005) m: both at 5.09 m up, the monkey's place and the dart's place the same to within the ranges. The calculator gives 5.0899 m for both.

### What it shows

Seen from the monkey, the dart has no acceleration at all: both have the same acceleration, so their difference, the dart's motion relative to the monkey, is a straight line at the launch velocity (20, 10) m/s, aimed at the monkey. The relative velocity reads (20, 10) m/s at every moment of the run. Aiming straight at the monkey hits it at any launch speed, if the dart arrives before the monkey reaches the ground.

The 2D/3D switch: the scene is a plane, and a line refuses it, because the dart's velocity has a part off the x axis. Set to space, both keep z = 0, the sandbox adds that zero to its readings, and the numbers do not change.

### Try

Fire at half the speed, (10, 5) m/s, along the same line. The prediction is that the dart still meets the monkey along x, at 2 s, but 9.64 m below the launch. The run's window is 2 ± 0.00011 s, validated, and the dart reads −9.63946 ± 0.00099 m there. A watch for the monkey's y = 0 finds that it reaches the ground at 1.4271 ± 0.00011 s, before the meeting, and the event is validated. The ground stops nothing, and the dart still meets the monkey at 2 s.

Aim high instead, at (20, 12) m/s. The prediction is that at 1 s the dart is 7.09 m up and the monkey 5.09 m. The run gives the dart at 7.0906 ± 0.0005 m and the monkey at 5.0894 ± 0.0005 m, with the meeting along x at the window 1 ± 0.00011 s. The dart misses by 2 m, exactly the 2 m per second its aim was off.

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
