### The question

The equations of kinematics hold for a negative time step as they do for a positive one: x(t + h) = x + v h + a h² / 2 for every real h. Nothing in them points the arrow of time. Does the Euler step, run backward, return a body to where it began? This world bends A0.17 ("time steps forward") to a universe whose step is surely negative, and runs a throw back from its end.

### The calculator's answer

Our universe's forward run: a ball thrown up at 20 m/s in the Earth's pull (9.82022 m/s²), stepped 2000 times by 1 ms, ends at x = 20.369380 m, v = 0.359560 m/s. The exact motion gives x = 20.35956 m at 2 s: the Euler step has gone half a g h T = 0.00982 m past it. Run backward from that state by 2000 steps of -1 ms, the Euler recurrence gives x = 0.0196 m and v = 20 m/s exactly: x_back minus x_0 = -a n h², so the round trip misses by a T h = 0.01964 m, twice the forward truncation. The velocity returns to the throw's 20 m/s exactly because a is constant.

### In the scene

One axis, bent to A0.17 backward, stepped every -1 ms (the scene takes the sign of the universe: `set_step_size` of a positive time is refused here). Ball at x = 20.36938 m, v = 0.35956 m/s, a = -surface_pull(earth). The scene stops at t = -2 s. The particle's step reads A0.17 on its own line: a step is surely negative, and its declared error, |a| dt² / 2 per step, is the same as forward. A watch is refused (a window brackets an event from before to after), and so is a body of more than one axis or with a mass.

### Look

At t = 0 the ball is at 20.3694 m moving up at 0.35956 m/s, near the apex, which the exact motion reaches at 2.0366 s.

At t = -1 s the ball is at 15.1046 ± 0.005 m moving at 10.1798 m/s, a second back along the throw.

At t = -2 s the run stops: x = 0.0196 ± 0.0099 m, v = 20 ± 1.2e-7 m/s, against the calculator's 0.0098 ± 1.2e-7 m. The loop in the phase portrait fails to close by 0.0196 m.

### What it shows

The two runs are one motion told in two directions, and the step does not undo itself: forward Euler uses the slope at the start of each step, and run backward it uses the slope at the other end, so each leg errs by the same amount in the same direction and the errors add to twice one leg's. Time-reversal symmetry belongs to the equations and to a method that is its own reverse (velocity Verlet, Tier 5). Euler's step is neither. Halving the step halves the gap, and the gap is a T h, first order.

### Try

Halve the step to -0.5 ms: the return misses by 0.0098 m. Set the step to +1 ms with A0.17 bent: refused, a step is surely negative. Unbend A0.17: a negative step is refused again, "time only steps forward".

### Build it yourself

```python
from simulation.uniform_field import surface_pull

scene.bend("A0.17", "backward")
scene.set_step_size(decimal("-0.001", SECOND))
scene.add_object("Ball", x=decimal("20.36938", METRE), v=decimal("0.35956", METRE_PER_SECOND),
                 a=-surface_pull("earth"))
scene.stop_at_time(decimal("-2", SECOND))
```

### Sources

Newton, *Principia* Corollary to the Laws (the equations hold for time reversed is the later reading, Tier 5's time-reversal); forward Euler and its declared error, `docs/notes/tier_notes/tier0.md`; this bend, entry 38.
