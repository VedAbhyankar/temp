"""Gauge fields on the lattice (Tier 17c), the local symmetries.

- u1_lattice.py: U(1) link variables on a periodic lattice, Wilson's action, gauge transformations,
  a Metropolis update, the topological charge and the mean plaquette against I_1/I_0 and its
  finite-volume form (17c.3, A17c.2, A17c.3, A17c.5); I_n is mathematics/special/bessel_i.py (A17c.4).
- higgs.py: a unit-length scalar on the sites coupled to the links by the gauge-covariant hop,
  Elitzur's zero, the Wilson line's correlator and its screening length (A17c.8 to A17c.12).

The registry is physics/assumptions/tier17c.py. Derivation: docs/notes/tier_notes/tier17c.md.
"""
