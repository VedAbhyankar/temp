### The question

Levin and colleagues timed one magnet, two stuck together, and three stuck together down the same copper pipe: 22.9 s, 26.7 s and 23.7 s (the record `INDUCTION`). Two magnets weigh twice as much as one and carry about twice the moment. Should the stack fall faster or slower, and by how much?

### The calculator's answer

Treat a stack of n magnets as one point dipole of mass n M. Under a uniform magnetization its moment is n times one magnet's; the brake's coefficient goes as the square of the moment, k_n = n² k_1, and the weight as n, so the terminal speed n M g / (n² k_1) = v_1 / n falls as 1/n. The time of passage then grows as n: one, two, three times the single magnet's. The scene takes each stack's moment from its own measured face field, 393, 501 and 516 mT (Levin's Table I), by his eq. (12) with the height h = n d: 0.7115, 1.4342 and 2.0890 A m², nearly in the ratio 1 : 2 : 3.

The measured times do not follow that rule. Two magnets take only 17 % longer than one, and three take about as long as one. The point-dipole picture breaks down for a stack: a stack of n magnets is n times as tall, its field is that of a bar and not of a point, and the wall's rings feel a flux that changes over a longer stretch of the fall. Levin's paper replaces the stack by two point poles a height h apart (its eqs. (2) to (13)), and its model gives 23.3, 29.2 and 24.5 s, the stack of two slowest, as measured.

### In the scene

Three pipes stand side by side on the Earth, each the size of Levin's, and each holds its own stack: one magnet, two, and three, with n times the mass of one and the moment of its own measured face field (`stack_moment(n)`, as in [the copper pipe brake](preset:COPPER_PIPE_BRAKE)). Each falls from rest under the Earth's pull. The step is 2 ms and the run stops at 3 s, long after every stack has reached its terminal speed. Each stack's time of passage is read as the pipe's length over its speed at the end of the run.

### Look

Every figure below is read from the run.

At 3 s the terminal speeds are 0.089310 m/s for one magnet, 0.043964 m/s for two and 0.031084 m/s for three: in the ratio 1 : 0.4923 : 0.3480, near the point dipole's 1 : ½ : ⅓, the gap from the moments' departure from 1 : 2 : 3.

The times of passage are 19.03 s, 38.67 s and 54.69 s. Levin measured 22.9 s, 26.7 s and 23.7 s. The evidence rows give no verdict, because the measurements are statements with no σ (A0.40). The trend is the result: the model's time nearly triples, and the measured time rises and falls again.

### What it shows

This is the breakdown preset of the family. The pipe and the brake are right for one small magnet, and the point dipole is wrong for a stack. Levin's model of the stack as a uniformly magnetised cylinder, its two faces two poles a height h apart, is the next step; it lives in the book's Chapter 18 (`tools/book_figures/ch18.py`), and the engine's brake stays the point dipole's.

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
    scene.carry_magnet(f"{label}'s moment", stack_moment(n), body.id)  # Levin's eq. (12), the stack's own face field
    scene.add_copper_tube(f"{label}'s pipe", f"{label}'s moment", PIPE_INNER, PIPE_OUTER,
                          conductivity=PIPE_CONDUCTIVITY, axis=Vector2(0.0 * METRE, 1.0 * METRE))
scene.stop_at_time(decimal("3", SECOND))
```

### Sources

Levin, Y., da Silveira, F. L. and Rizzato, F. B., 2006, American Journal of Physics 74, 815–817, arXiv physics/0603270v2, section III and Table I, read in its LaTeX source. The three times and the three face fields are held as statements in the record `INDUCTION`, each with its least count; the paper gives no uncertainty.
