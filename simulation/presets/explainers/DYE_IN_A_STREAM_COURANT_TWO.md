### The question

The same drop in the same stream, with the step doubled, so the Courant number is two. The upwind scheme is stable only up to a Courant number of one. What does the engine do with a step past that bound?

### The calculator's answer

For the upwind step on a current u with places dx and a step dt, the Courant number is C = u dt / dx. Here u = 1 mm/s, dx = 20 µm and dt = 0.04 s give C = 2. Above C = 1 the scheme amplifies the shortest waves, so the run is not a solution of the transport equation past that bound (A13a.1.1, Strang and Hancock, MIT 18.085/18.303).

### In the scene

The same stream, drop and 10 000 walkers as DYE_IN_A_STREAM, with the grid's step set to 0.04 s. The walkers take the stream's drift in one interval of 1 s and need no bound of their own; the bound is the grid's.

2D/3D: one axis, as in the base case. A solid grid would have the same bound along each axis, and tier 13a does not build it.

### Look

The Scene refuses the grid at the moment it is added, before the first step:

    ValueError: the current's Courant number |u| dt / dx must be at most 1 (A13a.1.1), not 2 for speed 0.001 m/s, dt 0.04 s, dx 2e-05 m

No moment of the run exists, since the run never starts. The walkers' part of the preset is built only after the grid's check, so the run prints no reading at all.

### What it shows

The refusal is the breakdown. The scheme does not return a wrong profile at C = 2: it returns no profile, and the message names the bound, the speed, the step and the place. The base case at C = 1 is the exact shift, and the half-step at C = 1/2 is smeared; the refusal sits at the edge between them.

### Try

[The base case at C = 1](preset:DYE_IN_A_STREAM); [the sweep at C = 1/2](preset:DYE_IN_A_STREAM_HALF_COURANT); [the channel's step past its bound](preset:CHANNEL_POISEUILLE_STEP_PAST_BOUND).

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import SECOND, decimal
from simulation.presets.tier13a_diffusion import _dye_in_a_stream

_dye_in_a_stream(scene, decimal("0.04", SECOND))  # refused: C = 2 > 1 (A13a.1.1)
```

### Sources

Strang and Hancock, MIT 18.085/18.303, for the Courant condition. Courant, Friedrichs and Lewy (1928), for the bound (the lesson's list).
