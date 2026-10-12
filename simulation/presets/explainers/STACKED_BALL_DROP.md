### The question

Hold a ping-pong ball on top of a basketball and drop the two together from a metre up. The basketball bounces off the floor, and the ping-pong ball flies up far higher than it fell. How fast does it leave, and how high does it go?

### The calculator's answer

Both balls fall 1 m in the Earth's real pull, g = 9.82022 m/s² at the ground, and reach v = √(2 g × 1 m) = 4.4318 m/s after √(2 × 1 m / g) = 0.4513 s. The basketball, 0.6 kg, strikes a body so heavy that it comes back at the same 4.4318 m/s, and meets the ping-pong ball, 0.0027 kg, still falling at 4.4318 m/s. In the elastic collision of a body of mass M at velocity +v with one of mass m at −v, the light one leaves at

u′ = ((m − M)(−v) + 2 M v)/(M + m) = v (3M − m)/(M + m) = 2.98208 v,

so the ping-pong ball leaves at 13.216 m/s, and the basketball goes on at v (M − 3m)/(M + m) = 0.98208 v = 4.3524 m/s. A ping-pong ball of no mass at all would leave at 3v: in the basketball's frame it arrives at 2v and leaves at 2v, and the basketball itself moves at v. Leaving at 2.98 times the speed, it climbs 2.98² = 8.89 times as high, u′²/2g = 8.89 m above the place of the collision.

### In the scene

A flat scene in the Earth's real pull, stepped every tenth of a millisecond, its collisions elastic. The Heavy body, 10⁹ kg and radius 10 m, its centre at (0, −10) m, is taken out of the planet's pull, so it stays put as a floor with its top at y = 0. The Basketball, 0.6 kg and radius 0.12 m, rests with its centre at 1.12 m, its bottom 1 m above the floor; the Ping-pong ball, 0.0027 kg and radius 0.02 m, rests on it, centre at 1.26 m. The scene watches the basketball's vertical velocity pass zero and stops when the ping-pong ball's does, at the top of its climb.

### Look

At t = 0.4514 s, the basketball strikes the floor one step after the 0.4513 s worked by hand, moving at −4.43285 m/s: forward Euler finds the contact where the step ends, 0.1 ms after first touch, at g × 0.4514 s. It leaves at +4.43285 ± 2.5 × 10⁻⁷ m/s. The Collisions tab reads momentum and kinetic energy kept.

At t = 0.4515 s, the basketball, at 4.43187 ± 2.5 × 10⁻⁷ m/s, meets the ping-pong ball falling at 4.43383 m/s. The ping-pong ball leaves at 13.2181 ± 7.4 × 10⁻⁷ m/s, as the formula gives for these two speeds: ((0.0027 − 0.6) × (−4.43383) + 2 × 0.6 × 4.43187)/0.6027 = 13.2181. The basketball goes on at 4.35243 ± 2.5 × 10⁻⁷ m/s. The positions reach the collision with 0.22 mm of Euler's declared error (A1.7), and the speeds do not widen with it: the collision acts along n, the unit vector of the line of centres, ((v₁ − v₂) · n) n, and n is straight up whatever the line's length (A4.5). At a step of 0.05 ms the speed moves by 0.0009 m/s, to 13.2172 m/s, about g × 0.1 ms: forward Euler notices the contact at the end of a step, so the speeds at contact change with the step. The range holds the collision as the run found it.

At t = 0.8948 s, the basketball tops out, the event's window 0.8947 to 0.8948 s holding the calculator's 0.89471 s, validated. It falls back and strikes the floor again at 1.3381 s.

At t = 1.7976 s, the scene stops: the ping-pong ball reaches the top of its climb at (0, 9.15583 ± 0.00088) m, the window 1.7975 to 1.7976 s holding the calculator's 1.79751 s, validated. By hand the ball left from about 0.26 m and climbed 13.2181²/(2 × 9.82) = 8.90 m, to 9.16 m.

### What it shows

A light body struck by a heavy one leaves with close to twice the heavy one's speed plus its own speed of approach: here nearly three times the speed of the fall, nearly nine times its height. Momentum and kinetic energy together fix it, and the energy comes from the basketball, which leaves with 4.35 m/s where it came with 4.43. A spacecraft swinging round a planet that moves toward it uses the same arithmetic, the pull standing in for the collision: it leaves with twice the planet's speed added (Tier 5's gravitational slingshot).

### Try

Make the ping-pong ball 0.06 kg, a tennis ball: the factor (3M − m)/(M + m) falls to 2.64, and the tennis ball leaves at about 11.7 m/s.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
scene.set_planet("earth")
scene.set_collisions("elastic")
at_rest = Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND)
ground = scene.add_body(
    "Heavy body",
    x=Vector2(0.0 * METRE, decimal("-10", METRE)),
    v=at_rest,
    mass=decimal("1e9", KILOGRAM),
    radius=decimal("10", METRE),
)
basketball = scene.add_body(
    "Basketball",
    x=Vector2(0.0 * METRE, decimal("1.12", METRE)),
    v=at_rest,
    mass=decimal("0.6", KILOGRAM),
    radius=decimal("0.12", METRE),
)
ping_pong = scene.add_body(
    "Ping-pong ball",
    x=Vector2(0.0 * METRE, decimal("1.26", METRE)),
    v=at_rest,
    mass=decimal("0.0027", KILOGRAM),
    radius=decimal("0.02", METRE),
)
scene.unregister("planet", ground.id)
scene.watch_velocity(basketball.id, 0.0 * METRE_PER_SECOND, axis=1)
scene.stop_when(scene.watch_velocity(ping_pong.id, 0.0 * METRE_PER_SECOND, axis=1))
```

### Sources

MIT 8.01 Fall 1999 (Lewin), Lecture 16 (elastic collisions; the centre-of-mass frame); W. G. Harter, "Velocity amplification in collision experiments involving superballs", *Am. J. Phys.* 39(6), 656–663 (1971).
