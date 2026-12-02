### The question

The equations of kinematics hold for a negative time step as for a positive one: x(t + h) = x + vh + ½ah² for every real h. Does the Euler step, run backward, return a thrown ball to where it began? This world bends A0.17 ("time steps forward") to a universe whose step is negative, and runs a throw back from its end.

### The calculator's answer

Our universe's forward run throws a ball up at 20 m/s and steps it 2000 times by 1 ms, ending at x = 20.3694 m, v = 0.3596 m/s; the exact motion is at 20.3596 m at 2 s, so Euler overshot by ½ g T h = 0.0098 m. Stepping back 2000 times by −1 ms, Euler errs by the same amount in the same direction again: it returns the ball to 0.0196 m, missing the ground by g T h, twice one leg's error. The velocity comes back to exactly 20 m/s, since the acceleration is constant.

### In the scene

One axis with A0.17 bent backward and a step of −1 ms. The Ball starts at the forward run's end, 20.3694 m and 0.3596 m/s, with the Earth's surface pull. The run stops at t = −2 s.

### Look

At t = 0 s, the ball is at 20.37 m, moving up at 0.36 m/s, near its top.

At t = −1 s, it is back at 15.10 m, moving at 10.18 m/s, a second earlier along the throw.

At t = −2 s, the run stops with the ball at 0.0196 m and 20 m/s. The calculator's backward motion ends at 0.0098 m: the loop in the phase portrait fails to close by 2 cm.

### What it shows

The equations are reversible; forward Euler is not. It takes the slope at the start of each step, which run backward is the other end of the forward step, so the errors of the two legs add. A method that is its own reverse, velocity Verlet (Tier 5), retraces the throw.

### Try

Halve the step to −0.5 ms: the return misses by 0.0098 m, half as much. Unbend A0.17: a negative step is refused, "time only steps forward".

### Where the model stops

An alternate universe (A0.17 bent); the reversibility of mechanics belongs to the equations, and Tier 12 asks why the world's processes still run one way.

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
