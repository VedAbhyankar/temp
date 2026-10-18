### The question

Levin and colleagues timed one magnet, two stuck together, and three stuck together down the same copper pipe: 22.9 s, 26.7 s and 23.7 s (the record `INDUCTION`). Two magnets weigh twice as much as one and carry twice the moment. Should the stack fall faster or slower, and by how much?

### The calculator's answer

Treat a stack of n magnets as one point dipole of moment n m and mass n M. The brake's coefficient goes as the square of the moment, k_n = n² k_1, and the weight as n, so the terminal speed n M g / (n² k_1) = v_1 / n falls as 1/n. The time of passage then grows as n: one, two, three times the single magnet's.

The measured times do not follow that rule. Two magnets take only 17 % longer than one, and three take about as long as one. The point-dipole picture breaks down for a stack: a stack of n magnets is n times as tall, its field is that of a short bar and not of a point, and the wall's rings feel a flux that changes over a longer stretch of the fall.

### In the scene

Three pipes stand side by side on the Earth, each the size of Levin's, and each holds its own stack: one magnet, two, and three, with n times the mass and n times the moment of one (moment B_r V / μ₀ at an assumed 1.3 T, as in [the copper pipe brake](preset:COPPER_PIPE_BRAKE)). Each falls from rest under the Earth's pull. The step is 2 ms and the run stops at 3 s, long after every stack has reached its terminal speed. Each stack's time of passage is read as the pipe's length over its speed at the end of the run.

### Look

Every figure below is read from the run.

At 3 s the terminal speeds are 0.065296 m/s for one magnet, 0.032648 m/s for two and 0.021765 m/s for three: in the ratio 1 : ½ : ⅓, as the point dipole says.

The times of passage are 26.04 s, 52.07 s and 78.11 s. Levin measured 22.9 s, 26.7 s and 23.7 s. The evidence rows give no verdict, because the measurements are statements with no σ (A0.40). The trend is the result: the model's time triples, and the measured time barely moves.

### What it shows

This is the breakdown preset of the family. The pipe and the brake are right for one small magnet, and the point dipole is wrong for a stack. A model of the stack as a uniformly magnetised cylinder, its field taken over the stack's length, is the next step, and the measured trend is its test.

### Try

[A magnet in a copper pipe](preset:COPPER_PIPE_BRAKE); [a magnet through a ring](preset:MAGNET_THROUGH_A_RING).

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.002", SECOND))
scene.set_planet("earth")
for n, x in ((1, "-0.05"), (2, "0"), (3, "0.05")):
    label = f"{n} magnet" + ("s" if n > 1 else "")
    body = scene.add_body(label, Vector2(decimal(x, METRE), PIPE_LENGTH),
                          Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
                          MAGNET_MASS * decimal(str(n), DIMENSIONLESS))
    scene.carry_magnet(f"{label}'s moment", ONE_MOMENT * decimal(str(n), DIMENSIONLESS), body.id)
    scene.add_copper_tube(f"{label}'s pipe", f"{label}'s moment", PIPE_INNER, PIPE_OUTER,
                          conductivity=PIPE_CONDUCTIVITY, axis=Vector2(0.0 * METRE, 1.0 * METRE))
scene.stop_at_time(decimal("3", SECOND))
```

### Sources

Levin, Y., da Silveira, F. L. and Rizzato, F. B., 2006, American Journal of Physics 74, 815–817, arXiv physics/0603270. The three times were read from search summaries of the arXiv text and are held as statements in the record `INDUCTION`.
