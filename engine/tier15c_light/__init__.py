"""Tier 15c: light. Null geodesics of the Schwarzschild metric and the deflection of a ray grazing the Sun.

- deflection.py: the null orbit d²u/dφ² + u = 3GM u²/c² integrated by Tier 15b's Runge-Kutta step,
  the deflection for an impact parameter b, the first-order closed form 4GM/(c² b), the second-order
  term, and Soldner's Newtonian value 2GM/(c² b) for a massive particle at speed c.
- shapiro.py: the Shapiro delay of a radar round trip past the Sun, integrated along the null geodesic and set
  against the chord between the endpoints in isotropic coordinates; the metric's PPN γ.

Derivation: docs/tier_notes/tier15c.md.
"""
