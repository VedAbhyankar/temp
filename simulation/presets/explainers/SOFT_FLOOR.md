### The question

Tier 7's ball meets a floor and leaves it in the same instant: the impulse turns its velocity round in no time at all. A real floor gives. How long does a 1 kg ball dropped from 0.5 m stay on a floor that pushes back with 1000 N for each metre it is pressed, and what does the instant bounce miss?

### The calculator's answer

The ball reaches the floor at v = √(2 g h) = 3.13372 m/s, with g = 9.82022 m/s² at the ground, after √(2h/g) = 0.31911 s. On the floor two forces act: the floor's push k d, d the depth it is pressed, and the weight m g. Their sum vanishes at d₀ = m g/k = 9.82 mm, so the ball swings harmonically about that depth, at ω = √(k/m) = 31.6228 rad/s. It enters the floor 9.82 mm above the centre of that swing, moving down at v, and leaves at the same height moving up: the part of the swing spent below the floor's surface is half a period, π/ω = 0.0993459 s, plus the two arcs above the centre, 2 atan(g/(ω v))/ω. The contact lasts

  τ = (π + 2 atan(g/(ω v)))/ω = 0.105593 s,

6.3% longer than the half swing on the floor alone. At the bottom the ball is pressed d₀ + √(d₀² + 2 m g h/k) = 0.1094 m. The instant bounce of Tier 4 and Tier 7 is the limit τ → 0 of this contact (A4.5): during the contact the ball moves at most |v| τ, here 0.331 m, and the weight changes its velocity by at most g τ, 1.04 m/s.

### In the scene

A flat scene on the Earth, stepped every 0.5 ms by velocity Verlet. The ball, 1 kg and a point, starts at rest at y = 0.5 m. The floor is a contact spring of 1000 N/m from the ball to a fixed point 1 m below the floor's surface, with a reach of 1 m: the ball touches the floor when it is 1 m from that point, at y = 0, and the push acts along the line between them, straight up. Apart, the contact gives no force and it never pulls (A9.12). Watches ask when the ball crosses y = 0 and when its vertical velocity is zero.

### Look


At t = 0.31925 s. The ball crosses y = 0 on its way down, in the window 0.31925 ± 0.00025 s, against 0.31911 s.

At t = 0.37 s. The ball is 0.109223 m deep in the floor, moving down at 0.1896 m/s; the bottom comes at 0.37175 ± 0.00025 s. The mechanical energy, kinetic plus the planet's pull plus the floor's ½ k d², reads 4.91021 ± 0.0006 J against 4.91011 J at the start: kept.

At t = 0.42475 s. The ball crosses y = 0 on its way up, in the window 0.42475 ± 0.00025 s. The contact lasted 0.1055 ± 0.0005 s, which holds 0.105593 s.

At t = 0.74375 s. The ball stands still at the top of its bounce, near 0.5 m again. An instant bounce would have it there at 2 × 0.31911 = 0.63822 s: the soft floor's bounce is late by the whole contact time.

### What it shows

A collision is a spring that acts for a short time. The impulse model keeps the momentum and energy books right and loses the time the contact takes; the error it makes is the ball's travel in that time, |v| τ, and the outside forces' share of the velocity, |a| τ. Make the floor stiffer and both shrink: at 10⁷ N/m the contact lasts 0.994 ms.

### Try

Set the floor's stiffness to 10⁵ N/m and the step to 0.05 ms: the contact lasts about 10 ms and the bounce is late by that. Drop the ball from 2 m: it arrives faster, atan(g/(ω v)) shrinks, and the contact comes closer to the half swing π/ω.

### Build it yourself


```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0005", SECOND))
scene.set_integrator("velocity verlet")
scene.set_planet("earth")
ball = scene.add_body(
    "Ball",
    x=Vector2(0.0 * METRE, decimal("0.5", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1", KILOGRAM),
)
scene.add_contact_spring(
    "Floor",
    ball.id,
    decimal("1", METRE),
    anchor=Vector2(0.0 * METRE, decimal("-1", METRE)),
    stiffness=decimal("1000", STIFFNESS),
)
scene.watch_position(ball.id, 0.0 * METRE, axis=1)
scene.watch_velocity(ball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_at_time(decimal("0.8", SECOND))
```

### Sources

H. Hertz, "Über die Berührung fester elastischer Körper", J. reine angew. Math. 92, 156 (1882); MIT 8.01 (Walter Lewin), Lecture 10, Hooke's law; MIT 18.03 (Arthur Mattuck), Lecture 10, undamped oscillations.
