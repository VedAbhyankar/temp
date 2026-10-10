**The question.** A 20 kg sled at rest is pushed with 200 N for 2 s and then let go on frictionless ice. How fast does it go on?

**The calculator's answer.** A force acting for a time gives an impulse, J = F Δt = 200 × 2 = **400 N s**, and the impulse is the change of momentum (A4.2): the sled gains 400 kg m/s, so it moves at 400/20 = **20 m/s**. On the way, a = 10 m/s², so it reaches 10 m/s at **t = 1 s** and 20 m at 2 s; coasting, it covers 20 m more by 3 s, **40 m** in all.

**In the scene.** Ice seen from above, stepped every 1 ms, no field. The **Sled**, 20 kg, at rest at (0, 0) m, with a force "push" of (200, 0) N, scheduled to end at 2 s. A watch asks when v_x reaches 10 m/s. The scene stops at 3 s.

**Look.**

*t = 1.001.* v_x = 10 m/s is noticed: **validated**. The momentum reads (200, 0) kg m/s: half the impulse, half the time.

*t = 2.* The push ends; the momentum reads (400, 0) kg m/s, which is F Δt.

*t = 3.* The sled at 39.99 ± 0.01 m, against the calculator's 40 m (Euler's declared lag, ½ a t dt over the push), moving at 20 m/s.

**What it shows.** Impulse and momentum are the same kind of quantity, newton seconds and kilogram metres per second: the impulse measures what a force does over a time, the momentum what the body carries. A smaller force for longer gives the same impulse: 100 N for 4 s ends at 20 m/s too.

**Try.** Schedule the push's end at 4 s and make it 100 N: the same 400 N s, the same 20 m/s, reached later.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.001", SECOND))
sled = scene.add_body(
    "Sled",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("20", KILOGRAM),
)
scene.set_force(sled.id, "push", Vector2(decimal("200", NEWTON), 0.0 * NEWTON))
scene.schedule_force(sled.id, decimal("2", SECOND), "push", None)
scene.watch_velocity(sled.id, decimal("10", METRE_PER_SECOND), axis=0)
scene.stop_at_time(decimal("3", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 17 (impulse) and Lecture 15 (momentum and its conservation).
