"""Tier 0: scalar kinematics, Galilean, along one straight line.

- quantity: the arithmetic every number goes through, with checked dimensions and error ranges.
- Particle1D: the moving point, stepped by forward Euler, which declares its own error.
- closed_form: the calculator the particle is checked against.

Derivation: docs/tier_notes/tier0.md.
"""

from engine.tier0_kinematics_scalar import closed_form, quantity
from engine.tier0_kinematics_scalar.particle import Particle1D

__all__ = ["Particle1D", "closed_form", "quantity"]
