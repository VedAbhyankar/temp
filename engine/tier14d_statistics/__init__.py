"""Tier 14d: quantum statistics, begun with the photon gas (Bose 1924; Planck's spectrum).

- units.py: Planck's h, and pi held as Tier 1 holds it. Boltzmann's k is Tier 12's, c is Tier 11a's.
- photons.py: the Bose-Einstein occupation, Planck's u(nu, T), the Rayleigh-Jeans limit, the peak
  found by Newton's method, and the total energy density a T^4 with its quadrature check.
- fermions.py: the Fermi-Dirac occupation, p_F, the degeneracy pressures, the classical pressure, Chandrasekhar's
  mass and the n = 3/2 polytrope radius of a white dwarf.
- lane_emden.py: Lane's equation for a polytrope, integrated by RK4 with a stated Richardson error.
- saha.py: Saha's equation of ionisation for hydrogen with the partition function cut at n = 10 (moved from Tier 19,
  note 125).
- assumptions.py: A14d.1, the ideal photon gas in equilibrium with no chemical potential; A14d.2, zero-temperature
  degenerate electrons with the ions supplying the mass; A19.3, the partition function's cut (held here since note 125).
"""
