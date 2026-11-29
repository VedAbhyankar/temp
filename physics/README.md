# physics

The laws, by subject. Each subject is a package. A module holds one concept and carries `TIER`, the tier that introduced it. The package imports `math`, `mathematics/` and itself, and no module of a later tier.

Subjects, in the order of the tiers:

- `kinematics/` (Tiers 0, 1): motion described before any cause.
- `dynamics/` (2): Newton's second and third laws.
- `energy/` (3): work, energy and power, read from the state.
- `momentum/` (4): momentum, impulse and collisions of point masses.
- `gravitation/` (5): forces between bodies, potentials and the tides.
- `rotation/` (6): a rigid body in a plane, then in three axes.
- `collision/` (7): contact, the broad and narrow phases, impulses.
- `constraints/` (8): joints, friction and position correction.
- `oscillation/` (9): springs, driving, chains, strings and waves.
- `analytical/` (10): Lagrangian and Hamiltonian mechanics, chaos.
- `electromagnetism/` (11a to 11d): `charge/`, `induction/`, `fields_that_move/` and `optics/`.
- `thermodynamics/` (12): gases of discs, entropy, the Ising model.
- `continuum/` (13a): fields on a grid.
- `relativity/` (13b, 15a to 15d): `special/` and `general/`.
- `quantum/` (14a to 14e, 16a to 16c): waves, atom, spin, statistics, nuclei, relativistic, fine structure and Thomas precession.
- `fields/` (17a to 17d): `qed/`, `monte_carlo/`, `lattice/` and `standard_model/`.
- `cosmology/` (18a to 18d): `expansion/`, `nucleosynthesis/`, `recombination/` and `growth/`.
- `stars/` (19): hydrostatic equilibrium, the main sequence and the lines of a stellar atmosphere.

Also: `assumptions/`, one registry module per tier (`tier0.py` to `tier19.py`), and `tiers.py`, the tiers' order.

Reading order: `kinematics/`, `dynamics/`, `gravitation/`, `analytical/`, then the package of the tier in hand.

Ideas the engine rests on:

- A result carries its range. An assumption has an id, such as A5.6, enforced on the line of its check and tested.
- A closed form is a calculator. A stepped run is checked against it.
- The engine uses the standard library only. The numerical backend of Phase R stage 2 may use numpy, behind the same functions.
