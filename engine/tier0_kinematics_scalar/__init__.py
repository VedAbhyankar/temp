"""Tier 0 - scalar kinematics (Galilean, 1D).

Position, velocity and constant acceleration along one straight line, held as
plain floats. Kinematics describes motion; nothing at this tier says why
anything moves (docs/tier_notes/tier0.md).
"""

from engine.tier0_kinematics_scalar.particle import Particle1D

__all__ = ["Particle1D"]
