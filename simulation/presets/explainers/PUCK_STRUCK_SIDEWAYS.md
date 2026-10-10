**The question.** A 0.17 kg puck slides at 10 m/s. A stick strikes it sideways with 340 N for 5 ms. Which way does it go?

**The calculator's answer.** The impulse is (0, 340 × 0.005) = **(0, 1.7) N s**, all sideways. The puck's momentum, (1.7, 0) kg m/s, becomes (1.7, 1.7) kg m/s, and its velocity **(10, 10) m/s**: 14.1 m/s at 45°. The forward motion is untouched. During the strike, a_y = 340/0.17 = 2000 m/s², so v_y passes 5 m/s halfway through it, at **t = 0.1025 s**.

**In the scene.** Ice seen from above, stepped every 0.1 ms. The **Puck**, 0.17 kg, at (0, 0) m moving at (10, 0) m/s. A force "stick" of (0, 340) N begins at 0.1 s and ends at 0.105 s. A watch asks when v_y reaches 5 m/s. The scene stops at 0.3 s.

**Look.**

*t = 0.1.* The stick strikes. *t = 0.1025.* v_y = 5 m/s: **validated**.

*t = 0.105.* The strike is over: velocity (10, 10) m/s, momentum (1.7, 1.7) kg m/s. In 5 ms the puck moved only 2.5 cm sideways.

*t = 0.3.* The puck at (3, 1.9745) m, against the calculator's 1.975 m.

**What it shows.** An impulse changes momentum in its own direction only. A short, hard blow and a long, gentle push of the same impulse give the same final velocity; the blow does it before the puck has moved.

**Try.** Make the stick's force (0, −340) N: the puck leaves at 45° the other way.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.0001", SECOND))
puck = scene.add_body(
    "Puck",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(decimal("10", METRE_PER_SECOND), 0.0 * METRE_PER_SECOND),
    mass=decimal("0.17", KILOGRAM),
)
scene.schedule_force(
    puck.id, decimal("0.1", SECOND), "stick", Vector2(0.0 * NEWTON, decimal("340", NEWTON))
)
scene.schedule_force(puck.id, decimal("0.105", SECOND), "stick", None)
scene.watch_velocity(puck.id, decimal("5", METRE_PER_SECOND), axis=1)
scene.stop_at_time(decimal("0.3", SECOND))
```

**Sources.** MIT 8.01 Fall 1999 (Lewin), Lecture 17 (impulse) and Lecture 15 (momentum and its conservation).
