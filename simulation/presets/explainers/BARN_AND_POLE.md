### The question

A pole 20 m long at rest runs at 0.866025 c, where γ = 2, toward a barn 10 m long with a door at each end. In the barn's frame the pole is contracted to 10 m and fits; in the pole's frame the barn is contracted to 5 m and the pole cannot fit. Can both doors be shut on the pole at once?

### The calculator's answer

In the barn's frame the pole's front reaches the far door, 10 m in, at t = 10 m/v = 38.5167 ns, as its rear reaches the near door. Shut both doors then: two events at one time and 10 m apart, a spacelike pair. The pole's frame moves at v and reads them at t′ = γ (t − v x/c²): the near door shuts at 77.0333 ns and the far door at 19.2583 ns, γ v (10 m)/c² = 57.7750 ns earlier. Their places there are x′ = −20 m and 0, the pole's two ends: in the pole's frame each door shuts as it passes one end of the pole.

### In the scene

A relativistic scene in a plane, stepped every 1 ns, run for 60 ns. The doors are two bodies at rest at x = 0 and 10 m. The pole is its two ends, each a body moving at γ = 2, 10 m apart in the barn's frame; a rigid pole is refused in a relativistic scene (A13.14). Two named events mark the doors shutting, and a third, "Rear first hears", marks the earliest event at which the rear could learn that a front stopped at the far door. Two watches ask when the rear reaches the near door and when the front reaches the far one.

### Look

At t = 38.5 ns. Both watches fire in one step, each validated against the calculator's 38.5167 ns. The Events panel lists the doors' shutting at 38.5167 ns, and marks the pair's order "depends on the frame": the separation is spacelike (A13.22).

Move the frame slider in the Spacetime view to 0.87 c, beside the pole's 0.866 c. The two events' dots part: the far door's falls to the pole's front at 19.26 ns, and the near door's rises to the rear at 77.03 ns. Read exactly in the pole's frame, `scene.events(v)`, the two events lie 20 m apart, the pole's rest length.

### What it shows

Each frame is right about its own question. In the barn's frame the doors shut together on a 10 m pole. In the pole's frame the far door shuts on the front first; the barn, 5 m long and moving at 0.866 c, sweeps 15 m along the pole in the 57.775 ns before the near door shuts behind the rear. If the far door stays shut, it strikes the front at 19.26 ns of the pole's time. No body is rigid: the news of the blow travels back at most at c and reaches the rear 20 m/c = 66.7 ns later, at 85.97 ns, after the near door has shut behind it. The barn's frame tells the same story in its own numbers: light from the front at 38.5167 ns meets the rear, still running at 0.866 c, after 10 m/(c + v) = 17.8756 ns, at 56.3923 ns and 4.64102 m. Until then the rear runs on as if nothing had happened, so the pole, 10 m long in this frame, is squeezed to 5.35898 m at the moment the rear can first hear that the front has stopped, and shorter after. The "Rear first hears" event lies on the light cone of the far door's shutting, and the Events panel marks their order "undecided": their interval is zero within its range. In both frames the rear is inside before it can learn that the front has stopped, and the pole is crushed between the doors. A mild steel pole carries the news at its bar speed of sound, 5200 m/s with a standard uncertainty of 29 m/s (the CRC Handbook's printed figure, read as a bound of 50 m/s; the SOUND dataset, docs/guides/data.md): 3.846 ± 0.021 ms along 20 m of its own length, 57 700 times as long as light takes (Tier 9, A9.14). A rigid pole would stop its rear in the instant its front stops: a signal along it faster than light, which seen from a frame moving fast enough arrives before it is sent. The scene refuses one: `scene.add_rigid_body` in a relativistic scene raises, naming A13.14, and the pole here is two bodies, its ends.

### Try

Set the speed lower, γ = 1.5: the pole is 13.3 m in the barn's frame and no longer fits a 10 m barn. Load [Two light clocks, one moving](preset:LIGHT_CLOCK) for the length across the motion, which stays.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("1e-9", SECOND))
scene.set_relativity(True)
gamma, barn = decimal("2", DIMENSIONLESS), decimal("10", METRE)
v = velocity_of_gamma(gamma)
scene.add_object("Near door", Vector2(ZERO, ZERO), STILL, NO_ACCELERATION)
scene.add_object("Far door", Vector2(barn, ZERO), STILL, NO_ACCELERATION)
contracted = decimal("20", METRE) / gamma
rear = scene.add_object("Pole's rear", Vector2(-contracted, ZERO), v, NO_ACCELERATION)
front = scene.add_object("Pole's front", Vector2(ZERO, ZERO), v, NO_ACCELERATION)
inside = barn / v[0]
scene.add_event("Near door shuts", inside, Vector2(ZERO, ZERO))
scene.add_event("Far door shuts", inside, Vector2(barn, ZERO))
heard = barn / (C + v[0])
scene.add_event("Rear first hears", inside + heard, Vector2(heard * v[0], ZERO))
scene.watch_position(rear.id, ZERO, axis=0)
scene.watch_position(front.id, barn, axis=0)
scene.stop_at_time(decimal("60e-9", SECOND))
```

### Sources

W. Rindler, "Length contraction paradox", American Journal of Physics 29, 365 (1961); E. F. Taylor and J. A. Wheeler, Spacetime Physics, 2nd edition (1992), chapter 5; MIT 8.20, Introduction to Special Relativity, the relativity of simultaneity.
