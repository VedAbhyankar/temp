# physics/gravitation

Tier 5: forces between bodies, forces from potentials, and the integrators that step them.

Holds, in reading order:

- `gravity.py`: Newton's law of universal gravitation
- `potential.py`: forces from potentials, by exact derivatives (A5.4, A5.18)
- `fields.py`: the environment, space with its metric and the fields that act on registered bodies
- `laws.py`: the bodies whose forces depend on where they all are (A5.5, A5.6)
- `tides.py`, `oblate.py`, `long_run.py`: the tides, an oblate planet, and runs of decades and centuries
- `units.py`: G and the planets a scene may stand on

Ideas the package rests on:

- A world steps its bodies under one law.
- Near the ground the planet's real pull is used, through `scene.set_planet`.
- A tide is the difference between a pull at a point and at the centre.
