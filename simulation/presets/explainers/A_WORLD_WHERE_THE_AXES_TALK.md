### The question

A ball thrown at 45 degrees follows a parabola because its two axes are independent (A1.5): the horizontal motion is steady and the vertical one is a fall, and neither impedes the other. Huygens set this down as his third hypothesis (Horologium Oscillatorium, Part II): "both can be considered separately, neither being impeded by the other". What does a path look like where one axis follows the other's velocity?

### The calculator's answer

Couple them by a rate k: a_x = -k v_y. The vertical motion is ours, v_y = v_y0 - g t. The horizontal velocity follows from integrating: v_x = v_x0 - k (v_y0 t - g t^2 / 2), and the position x = v_x0 t - k (v_y0 t^2 / 2 - g t^3 / 6), a cubic in t. For 20 m/s at 45 degrees (v_x0 = v_y0 = 14.1421 m/s) in the Earth's pull (9.82022 m/s^2) the flight lasts T = 2 v_y0 / g = 2.8802 s whatever k is, and the top stays at 10.1831 m. The range is x(T) = 40.7323 - k x 19.5553 m: 40.732, 39.755, 38.777 and 36.822 m for k = 0, 0.05, 0.1 and 0.2 per second. The landing velocity is (14.142, -14.142) m/s whatever k is, since v_y0 T = g T^2 / 2.

### In the scene

A plane of two axes, stepped every 10 ms (the scene's default step), bent before the run to k = 0.1 per second (`scene.bend("A1.5", ...)`). The Ball starts at the origin at 20 m/s and 45 degrees with the Earth's pull on y, and a watch on y stops the run where it lands. Each step adds -k v_y dt to the horizontal velocity, and declares the step's own error: the jerk -k a_y gives x a third-order term |k a_y| dt^3 / 6 and v_x an error |k a_y| dt^2 / 2 a step. The calculator carries the cubic term, and a watch on the first axis is refused: the closed-form moments are worked out on y, which stays ours.

### Look

At t = 1.44 s the ball is at its top: the run reads y = 10.2538 ± 0.071 m, whose range holds the calculator's 10.1831 m, where it is in our universe: the vertical motion is untouched. Along, it reads x = 19.3872 ± 0.011 m against the calculator's 19.3871 m.

At t = 2.9 s the run stops, the first step past the landing, after 290 steps: x = 39.0365 ± 0.031 m, |y| ≤ 0.29 m, v = (14.1561 ± 0.015, -14.3365) m/s. The calculator reads x = 39.0572 m and y = -0.2818 m at that moment. The landing event is bracketed at 2.895 ± 0.016 s and validated, and the exact landing, 2.8802 s, lies inside it; the range there, 38.777 m, is 1.95 m short of our universe's 40.732 m. (Run: `python tools/run_preset.py A_WORLD_WHERE_THE_AXES_TALK --at 1.44`, 2026-12-01.)

### What it shows

The coupling costs range and nothing else. The range falls by k times (2/3) H T = 19.55 m for each unit of k, with H = 10.183 m the height and T the time; the top and the flight are the same, and the vertical motion is a parabola in time as before; only the horizontal one is bent. The phase portrait (x, v_x) drifts, where ours is a line of constant v_x. The parabola of Galileo and Huygens is a statement that the matrix of the coupling, [[0, -k], [0, 0]], is zero: in the vector form the velocity changes by a matrix acting on the velocity, which independent axes lack.

### Try

Set k to -0.1 per second: the range grows to 42.688 m. Set k to 0.2: 36.822 m. Set k above 1.39 per second (v_x0 / H, with v_x = v_x0 - k y): the horizontal velocity reverses near the top, where the ball is higher than v_x0 / k. Unbend A1.5 (k = 0, ours): the range is 40.732 m, and a call that couples the axes is refused.

### Build it yourself

```python
scene.set_axes(2)
scene.bend("A1.5", decimal("0.1", PER_SECOND))  # a_x = -k v_y, k = 0.1 per second
speed = decimal("20", METRE_PER_SECOND) * 0.5 ** 0.5
ball = scene.add_object("Ball", x=Vector2(0.0 * METRE, 0.0 * METRE), v=Vector2(speed, speed),
                        a=Vector2(0.0 * METRE_PER_SECOND_SQUARED, -surface_pull("earth")))
scene.stop_when(scene.watch_position(ball.id, 0.0 * METRE, axis=1))
```

### Sources

Huygens, *Horologium Oscillatorium* (1673), Part II, the third hypothesis (the dossier's text); Galileo, Two New Sciences, Fourth Day (the parabola); the bend is logged in `docs/notes/tier_notes/tier1.md`, entry 36.
