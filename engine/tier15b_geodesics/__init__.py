"""Tier 15b: geodesics in the Schwarzschild metric, the equatorial timelike orbit and its perihelion.

- orbit.py: the orbit equation u'' + u = GM/L^2 + 3GM u^2/c^2 with u = 1/r as a function of φ,
  its first integral, the perihelion's initial state, and one Runge-Kutta step (A15b.1, A15b.2).
- perihelion.py: the perihelia of a run, the advance per orbit and per century, the closed form
  6πGM/(c^2 a(1-e^2)), and the step-doubling estimate of the integrator's error (A15b.4).
- assumptions.py: A15b.1 to A15b.4, those the engine enforces.

Derivation: docs/tier_notes/tier15b.md.
"""
