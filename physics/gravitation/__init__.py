"""Gravitation: forces between bodies, forces from potentials, and the integrators that step them (Tier 5).

laws.py holds the Law and its makers (uniform field, fixed masses, mutual gravitation) and the
integrators' steps; the World that steps bodies under a Law with its error estimate is
simulation/world.py. The rest: potentials and fields, tides, the oblate planet, long runs.

Derivation: docs/notes/tier_notes/tier5.md.
"""
