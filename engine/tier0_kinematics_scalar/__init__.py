"""Tier 0 - scalar kinematics (Galilean, 1D).

Position, velocity and constant acceleration along one straight line.
Kinematics describes motion; nothing at this tier says why anything moves
(docs/tier_notes/tier0.md).

quantity is the arithmetic every number goes through: SI units whose dimensions
(length, time) are checked, and an error range around every result.
Particle1D is the moving thing, stepped by forward Euler, which declares its
own error. closed_form is the calculator it is checked against.
"""

from engine.tier0_kinematics_scalar import closed_form, quantity
from engine.tier0_kinematics_scalar.particle import Particle1D

__all__ = ["Particle1D", "closed_form", "quantity"]
