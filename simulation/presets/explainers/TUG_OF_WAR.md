**The question.** On frictionless ice, one team pulls a 100 kg crate east with 520 N while another pulls it west with 500 N. How does it move? Beside it, an identical crate is pulled east by a single rope with 20 N.

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. The net force on the first crate is 520 − 500 = **20 N** east, so a = 20/100 = **0.2 m/s²**: 1 m/s at **t = 5 s**, 2.5 m along, and 2 m/s at **t = 10 s**, **10 m** along. The second crate has the same 20 N and the same mass: the same motion.

**In the scene.** A flat scene seen from above, stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock), with no field. The **Crate pulled both ways**, 100 kg, a body with a mass (its acceleration is the net force over its mass), starts at rest at (0, 0) m, with "east team" (520, 0) N and "west team" (−500, 0) N. The **Crate pulled by 20 N**, 100 kg, at rest at (0, 3) m, with "rope" (20, 0) N. Two watches, questions the scene asks as it runs, ask when the first crate reaches v_x = 1 m/s and when it reaches x = 10 m; the scene stops at the second.

**Look.**

*t = 0.* Both crates read a net force of (20, 0) N and an acceleration of (0.2, 0) m/s²; the first carries 1020 N of pulling to get there.

*t = 5.* The 1 m/s is noticed in the step ending at 5 s, an event. Its window, the stretch of time it surely lies in, runs from 4.99 s to 5.01 s and holds the calculator's 5 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the crate is between 2.48 and 2.51 m along, which holds 2.5 m.

*t = 10.01.* The 10 m is noticed. The window, 9.99 s to 10.02 s, holds 10 s: **validated**. Over it the crate is between 9.96 and 10.04 m along, moving between 1.998 and 2.004 m/s, which holds 2 m/s. The two crates have been level at every step, bit for bit, each position and each range. The scene stops.

**What it shows.** Only the net force accelerates a body. Two large forces that nearly cancel leave a small one, and the crate cannot tell 520 N against 500 N from 20 N alone. The engine adds the forces first and divides by the mass once (T2.2, T2.3), so the two crates are the same arithmetic to the last bit.

**Try.** Let both teams pull 1000 N harder, 1520 N against 1500 N: nothing changes, and the crates stay level bit for bit.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
crate = scene.add_body(
    "Crate pulled both ways",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("100", KILOGRAM),
)
scene.set_force(crate.id, "east team", Vector2(decimal("520", NEWTON), 0.0 * NEWTON))
scene.set_force(crate.id, "west team", Vector2(decimal("-500", NEWTON), 0.0 * NEWTON))
single = scene.add_body(
    "Crate pulled by 20 N",
    x=Vector2(0.0 * METRE, decimal("3", METRE)),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("100", KILOGRAM),
)
scene.set_force(single.id, "rope", Vector2(decimal("20", NEWTON), 0.0 * NEWTON))
scene.watch_velocity(crate.id, decimal("1", METRE_PER_SECOND), axis=0)
scene.stop_when(scene.watch_position(crate.id, decimal("10", METRE), axis=0))
```

**Sources.** Newton, *Principia* (1687), Law II and Corollary I (Motte's translation, 1729); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws".
