"""Tier 9: springs, damping, driving, chains of masses, and waves.

- units.py: the stiffness, the damping coefficient, the frequency.
- functions.py: exp and log with proven ranges.
- elliptic.py: the arithmetic-geometric mean, and the periods it gives exactly.
- closed_form.py: the oscillator's motion in closed form, every regime.
- spring.py: Hooke's law between two ends, a dashpot, drag, a contact spring.
- driving.py: a force that depends on time, from outside.
- system.py: bodies joined by springs and dashpots, and the forces between them.
- stepping.py: such a system stepped by Tier 5's three integrators, its error declared.
- linear.py: the proven bound for a linear system.
- chain.py: a chain of masses: its normal modes, its dispersion, its impedance.
- string.py: a string on a grid, a field with a state of its own.
- rigid_limit.py: the rigid body as the limit of an elastic one.

Derivation: docs/notes/tier_notes/tier9.md.
"""
