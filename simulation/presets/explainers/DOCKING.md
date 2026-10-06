**The question.** A 1000 kg spacecraft, at rest far from anything, fires its 500 N thruster for 10 s, coasts for 20 s, then turns the thruster round and fires it for 10 s more. How fast does it go, and where does it come to rest?

**The calculator's answer.** The calculator is the closed-form answer the scene works out beside the simulation, from the formulas. Here a = 500/1000 = **0.5 m/s²**: after 10 s it moves at **5 m/s**, 25 m on. Coasting with no force, it keeps 5 m/s and passes 100 m at **t = 25 s**, reaching 125 m at 30 s. The reversed thruster gives −0.5 m/s², which takes the 5 m/s away in 10 s, in another 25 m: the craft comes to rest **150 m** on at **t = 40 s**. It moves at 2.5 m/s twice: at **5 s** speeding up and at **35 s** slowing down.

**In the scene.** A flat scene seen from above, stepped every 10 ms (dt = 10 ms, the length of one step, one advance of the clock), with no field. The **Spacecraft**, 1000 kg, a body with a mass (its acceleration is the net force over its mass), starts at rest at (0, 0) m, with a force "thruster" of (500, 0) N. Three changes of that one force are scheduled: it ends at 10 s, becomes (−500, 0) N at 30 s, and ends again at 40 s. Two watches, questions the scene asks as it runs, ask when the craft reaches x = 100 m and v_x = 2.5 m/s. The scene stops at t = 40 s.

**Look.**

*t = 0.* The acceleration reads (0.5, 0) m/s².

*t = 5.01.* The first 2.5 m/s is noticed, an event. Its window, the stretch of time it surely lies in, runs from 4.99 s to 5.01 s and holds the calculator's 5 s, so the event is **validated**: its window holds the calculator's moment for it. Over it the craft is between 6.2001 and 6.275 m along, which holds 6.25 m.

*t = 10.* The thruster stops. The craft is at 24.975 ± 0.025 m, a range (the interval, value ± radius, that holds every value the number's inputs allow, rounding included), against the calculator's 25 m, moving at 5 m/s.

*t = 25.01.* The 100 m is noticed. The window, 24.99 s to 25.02 s, holds 25 s: **validated**. The craft moves at 5 m/s all through it, with no force on it.

*t = 30.* The thruster fires the other way, (−500, 0) N. The craft is at 124.975 ± 0.025 m against 125 m.

*t = 35.* The second 2.5 m/s is noticed, in the step ending at 35 s. The window, 34.99 s to 35.01 s, holds 35 s: **validated**. Over it the craft is between 143.675 and 143.8 m along, which holds 143.75 m.

*t = 40.* The thruster stops. The craft is at rest, 150 ± 0.05 m on against the calculator's 150 m. Euler lagged 0.025 m behind during the first burn and ran 0.025 m ahead during the second, and the two cancel; the declared range keeps both, 0.05 m. The scene stops.

**What it shows.** A force that changes: one named force set, ended, set the other way and ended again, each change a scheduled change (S2.2) and each a new stretch for the calculator (S2.3). Speeding up and slowing down are the same law with the force reversed, and in between, with no force, the craft coasts at constant velocity: the first law, far from any field. To stop, a body needs a force as much as to start.

**Try.** Coast twice as long: schedule the reversed burn from 50 s to 60 s and stop the scene at 60 s. The craft comes to rest 250 m on at 60 s, passing 2.5 m/s the second time at 55 s.

**Build it yourself.**

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
craft = scene.add_body(
    "Spacecraft",
    x=Vector2(0.0 * METRE, 0.0 * METRE),
    v=Vector2(0.0 * METRE_PER_SECOND, 0.0 * METRE_PER_SECOND),
    mass=decimal("1000", KILOGRAM),
)
scene.set_force(craft.id, "thruster", Vector2(decimal("500", NEWTON), 0.0 * NEWTON))
scene.schedule_force(craft.id, decimal("10", SECOND), "thruster", None)
scene.schedule_force(
    craft.id, decimal("30", SECOND), "thruster", Vector2(decimal("-500", NEWTON), 0.0 * NEWTON)
)
scene.schedule_force(craft.id, decimal("40", SECOND), "thruster", None)
scene.watch_position(craft.id, decimal("100", METRE), axis=0)
scene.watch_velocity(craft.id, decimal("2.5", METRE_PER_SECOND), axis=0)
scene.stop_at_time(decimal("40", SECOND))
```

**Sources.** Newton, *Principia* (1687), Law I and Law II (Motte's translation, 1729); MIT 8.01 Fall 1999 (Lewin), Lecture 6, "Newton's First, Second, and Third Laws".
