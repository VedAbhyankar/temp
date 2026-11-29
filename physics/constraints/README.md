# physics/constraints

Tier 8: constraints, joints, friction, and the memory that lets a stack rest.

Holds, in reading order:

- `rows.py`, `constraint.py`: a constraint as one direction along which impulses keep velocities
- `contact.py`: Tier 7's contact as a constraint, with a memory
- `joints.py`: a distance joint, a rope and a revolute joint
- `friction.py`: Coulomb's law, with static and kinetic coefficients
- `correction.py`, `within.py`: position correction, and a row's turn within a step
- `pendulum.py`: a pendulum's period, exact for any amplitude
- `budget.py`, `declared.py`: the range a body's place carries through a run

Ideas the package rests on:

- A constraint keeps velocities by impulses along its row.
- Joints are constraints, and each carries its declared range.
