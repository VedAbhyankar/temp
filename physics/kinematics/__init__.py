"""Kinematics: a point's motion described, before any cause (Tiers 0 and 1).

Tier 0 moves a point along one straight line (line_particle.Particle1D, stepped by forward Euler with
its declared error, and line_closed_form, the calculator it is checked against), with the rate law
v = k x (rate_law) and the records of measured figures (records). Tier 1 moves it in two or three axes
as a Vector (vector_particle, vector_closed_form), with the Galilean change of frame (galilean),
curvilinear coordinates (curvilinear), the helix and the polygon paths, and the telemetry registry
(telemetry). The numbers and vectors themselves are in mathematics/
(quantity, vector).

Derivation: docs/notes/tier_notes/tier0.md and docs/notes/tier_notes/tier1.md.
"""
