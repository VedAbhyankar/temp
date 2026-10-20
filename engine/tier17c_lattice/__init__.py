"""Tier 17c: lattice Monte Carlo at small sizes, the two-dimensional Ising model's critical point
and exponent.

- criticality.py: Metropolis chains on Tier 12's periodic lattice, Binder's cumulant, its
  crossing for two sizes, and beta/nu from the finite-size scaling of <|m|> at T_c.
- assumptions.py: A17c.1 to A17c.5, equilibrium sampling of finite lattices and the gauge slice;
  A17c.8 to A17c.12, the abelian Higgs slice (A17c.6 and A17c.7 are reserved for the phi^4 rework).
- bessel.py: I_n(x) by its power series with a bounded tail, as ranges (A17c.4).
- u1_lattice.py: U(1) link variables on a periodic lattice, Wilson's action, gauge
  transformations, a Metropolis update, the topological charge and the mean plaquette
  against I_1/I_0 and its finite-volume form (17c.3, A17c.2, A17c.3, A17c.5).
- higgs.py: a unit-length scalar on the sites coupled to the links by the gauge-covariant hop, Elitzur's
  zero, the Wilson line's correlator and its screening length (slice 27, A17c.8 to A17c.12).

Derivation: docs/tier_notes/tier17c.md (not yet written for this sprint).
"""
