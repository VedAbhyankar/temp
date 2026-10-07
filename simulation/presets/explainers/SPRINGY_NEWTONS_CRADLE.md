### The question

Tier 7's rigid balls pass a push along a row in one instant, and a Newton's cradle sends out exactly one ball. Real steel balls are springs. What leaves the row when the push has to travel through the balls?

### The calculator's answer

Two equal balls on a contact spring that pushes and cannot pull (A9.12) exchange their velocities exactly: the contact is half a swing of the pair's relative motion, at ω = √(k/μ) with μ = m/2, after which the relative velocity has turned round and the centre of mass has kept its own. Three balls have no such closed form. While the first pair is pressed, the middle ball already presses the third and begins to pass the push on; the first contact ends with the middle ball still moving, and it strikes the third again. A row of springs carries the push as a wave, and part of it comes back. The outgoing velocities depend on the law alone, whatever the stiffness, the mass or the speed: under Hooke's law, scaling the stiffness only rescales time, and under Hertz's law F = (4/3) E √(R d) d a change of E, R or v scales time and depth together. Momentum, 0.3 kg m/s for three rows each sending one ball at 1 m/s, and energy are kept through every contact.

### In the scene

A flat scene with no pull, stepped every 5 µs by velocity Verlet. Three rows of 0.1 kg point balls 2 cm apart, the reach of each contact: a pair, and two rows of three. The first ball of each row starts 0.2 mm short of touching, moving at 1 m/s. The pair and the first row of three touch by Hooke's law at 10⁶ N/m; the last row by Hertz's law with E = 10⁹ Pa and R = 5 mm. Each figure is chosen: steel's E* is near 10¹¹ Pa, which shortens the contact a few times and changes no outgoing velocity.

### Look


At t = 0.0006 s. Every row is mid-contact. The pair's balls move at 0.391815 and 0.608185 m/s. The mechanical energy, kinetic plus every contact's stored ½ k d² or (8/15) E √(R d) d², reads 0.15 J, as at the start.

At t = 0.001 s. The pair has finished: −3 × 10⁻⁵ ± 7.2 × 10⁻⁵ m/s and 1.00003 ± 0.000072 m/s, an exchange within the ranges. The Hooke row is still in contact: the first ball has rebounded at −0.130 m/s, and the middle one moves at 0.441 m/s.

At t = 0.003 s. Every contact has ended. The Hooke row leaves at (−0.130264, 0.150201, 0.980063) m/s, the Hertz row at (−0.0709313, 0.0763774, 0.994554) m/s, each with a range of a few times 10⁻⁵ m/s. Momentum 0.3 kg m/s and energy 0.150006 ± 0.000014 J are kept.

### What it shows

A rigid row is the limit in which the push crosses the balls in no time. With a finite speed of sound the push spreads and the row breaks up: a real cradle's balls separate a little at every swing, and Hertz's law, stiffer as it is pressed, keeps the breakup smaller than Hooke's. The middle ball's 0.15 m/s under Hooke's law and 0.076 m/s under Hertz's is the share of the push the row fails to pass on cleanly.

### Try

Make five balls in a row: under Hooke's law they leave at (−0.1323, −0.0753, −0.0310, 0.2962, 0.9424) v, and under Hertz's at (−0.0711, −0.0303, −0.0145, 0.1270, 0.9888) v, each within 10⁻⁴ v (engine runs of the same rows, 4.5 ms at 5 µs). Double the stiffness: every contact is shorter by √2, and the velocities do not change.

### Build it yourself


```python
scene.set_axes(2)
scene.set_step_size(decimal("0.000005", SECOND))
scene.set_integrator("velocity verlet")
reach = decimal("0.02", METRE)
for row, count, law, height in (
    ("Pair", 2, "hooke", "0.1"),
    ("Hooke", 3, "hooke", "0"),
    ("Hertz", 3, "hertz", "-0.1"),
):
    ids = []
    for j in range(count):
        gap = decimal("-0.0002", METRE) if j == 0 else 0.0 * METRE
        speed = decimal("1", METRE_PER_SECOND) if j == 0 else 0.0 * METRE_PER_SECOND
        ball = scene.add_body(
            f"{row} {j + 1}",
            x=Vector2(reach * float(j) + gap, decimal(height, METRE)),
            v=Vector2(speed, 0.0 * METRE_PER_SECOND),
            mass=decimal("0.1", KILOGRAM),
        )
        ids.append(ball.id)
    for j in range(count - 1):
        scene.add_contact_spring(
            f"{row} contact {j + 1}",
            ids[j],
            reach,
            second_id=ids[j + 1],
            law=law,
            stiffness=decimal("1000000", STIFFNESS),
            modulus=decimal("1000000000", NEWTON / (METRE * METRE)),
            radius=decimal("0.005", METRE),
        )
scene.stop_at_time(decimal("0.003", SECOND))
```

### Sources

S. Hutzler, G. Delaney, D. Weaire and F. MacLeod, "Rocking Newton's cradle", Am. J. Phys. 72, 1508 (2004); H. Hertz, J. reine angew. Math. 92, 156 (1882); MIT 8.03 (Walter Lewin), Lecture 7, traveling pulses.
