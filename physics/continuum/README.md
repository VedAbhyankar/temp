# physics/continuum

Tier 13a: a field on a grid replaces the particles, where the particles are too many to count.

Holds, in reading order:

- `diffusion.py`, `advection.py`: a dye spread by diffusion, carried by a uniform current
- `projection.py`: the pressure projection of a velocity field on a periodic grid
- `channel.py`, `cavity.py`, `cylinder.py`: Poiseuille flow, the lid-driven cavity, a cylinder's drag
- `blast.py`: the strong point blast of Taylor and Sedov

Ideas the package rests on:

- A field on a grid is stepped in place of particles.
- The pressure projection keeps the flow incompressible.
- Each scheme's error is stated with its range.
