"""Tier 19: stars, begun with a self-gravitating ball of ideal gas in hydrostatic equilibrium.

- units.py: the Sun's IAU 2015 nominal GM, R and L (exact by definition), and the Sun's mass as GM / G (Tier 5's G).
- structure.py: a polytrope of index n in hydrostatic equilibrium, its central density, pressure and temperature
  from its mass, radius and mean molecular weight (Lane's equation, Tier 14d; the ideal gas, Tier 12), with the
  uniform ball as the index n = 0, and the check of A19.1 on its line.
- assumptions.py: A19.1, the hydrostatic ideal-gas polytrope with radiation pressure bounded at the centre; A19.2 and A19.3.
- eddington.py: Eddington's limit (A19.2). saha.py: the Balmer share of hydrogen's n = 2 level, read from Tier 14d's Saha equation (note 125).
"""
