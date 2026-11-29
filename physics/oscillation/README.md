# physics/oscillation

Tier 9: springs, damping, driving, chains of masses, and waves.

Holds, in reading order:

- `spring.py`, `system.py`: Hooke's law between two ends, and bodies joined by springs
- `driving.py`, `air_drag.py`: a driving force, and drag that grows with the square of the speed
- `linear.py`, `closed_form.py`: the proven error of a linear run, and the oscillator in closed form
- `chain.py`, `string.py`: normal modes of a chain, a string on a grid
- `rigid_limit.py`, `falling_slinky.py`: the rigid body as the limit of an elastic one, the falling slinky
- `stepping.py`: a spring system stepped by one of Tier 5's integrators

Ideas the package rests on:

- A chain carries a push at a finite speed.
- A rigid body is the limit of an elastic one, and the error of the limit is proven.
