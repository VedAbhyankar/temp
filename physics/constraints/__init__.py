"""Tier 8: constraints, joints, friction, and the memory that lets a stack rest.

- rows.py: a constraint's row, the direction an impulse keeps two bodies' velocities along.
- friction.py: Coulomb's law, a static and a kinetic coefficient, sticking or sliding.
- contact.py: Tier 7's contact as a constraint, with friction and a memory.
- joints.py: a distance joint, a rope and a revolute joint.
- constraint.py: the base, the islands, and the solve with warm starting.
- declared.py: the ranges a solve's result carries.
- budget.py: a place's range through a run, derived from its terms step by step.
- correction.py: moving bodies back onto their constraints, declared.
- elliptic.py, pendulum.py: a pendulum's period by Gauss's arithmetic-geometric mean.

Derivation: docs/notes/tier_notes/tier8.md.
"""
