"""Tier 15d: gravitational waves, the orbit-averaged inspiral of a binary by quadrupole radiation.

- inspiral.py: the Peters-Mathews period derivative dP_b/dt, its eccentricity factor f(e), the
  chirp mass, the masses from the timing's ω̇ and γ, and the propagated range (A15d.1, A15d.2).
- PSR B1913+16's measured masses, period, eccentricity, ω̇ and γ are in the record
  simulation/datasets/hulse_taylor.py (rule 3), which the presets and tests read.
- assumptions.py: A15d.1 and A15d.2, the assumptions this tier's formulas bring.

Derivation: docs/tier_notes/tier15d.md.
"""
