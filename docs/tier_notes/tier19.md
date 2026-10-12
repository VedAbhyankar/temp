# Tier 19: stars

Code: `engine/tier19_stars/`. Trigger: `tests/test_tier19_stars.py`. Based on `wip/tier14d`, which holds the
Lane–Emden solver (`engine/tier14d_statistics/lane_emden.py`) and the photon energy density used by A19.1.

## Literature

- Lane (1870), *American Journal of Science*: the equation of a gas sphere, the first polytrope.
- Emden (1907), *Gaskugeln*: the same equation for polytropes, its tables of index n.
- Eddington (1926), *The Internal Constitution of the Stars*: the standard model (n = 3), the radiative
  luminosity limit L_Edd.
- Chandrasekhar (1939), *An Introduction to the Study of Stellar Structure*, ch. IV: the Lane–Emden tables
  (ξ₁ and ω_n for n = 3 are the values Tier 14d reproduces).
- Bahcall, Pinsonneault and Basu (2001), *ApJ* 555, 990, arXiv:astro-ph/0010346, Table 5: the standard solar
  model's central values (read on 2026-10-12; the journal reference is unverified).
- Bahcall and Serenelli (2005), *ApJ* 621, L85, arXiv:astro-ph/0412440: read; its Table 1 prints Y_c and Z_c and
  no central temperature or density.
- Prša et al. (2016), *AJ* 152, 41, arXiv:1605.09788, Table 1: the IAU 2015 nominal solar constants (read on
  2026-10-12; the journal reference is unverified).

## Corrections to the brief

- The electron-scattering opacity is 0.2 (1 + X) cm²/g, which is 0.02 (1 + X) m²/kg in SI. The brief's
  0.2 (1 + X) m²/kg would make L_Edd ten times smaller. The code uses 0.02 (1 + X) m²/kg.
- The standard solar model's central temperature is in Bahcall, Pinsonneault and Basu (2001), Table 5. Bahcall
  and Serenelli (2005) does not print it.

## Stated choices

- The structure takes radiation pressure out and bounds it at the centre (A19.1) at 1e-2 of the gas pressure.
  The bound is a choice the tier states.
- The test's factor of 1.5 for the central temperature is a stated choice; the uniform ball lies outside it.
- X = 0.70 for the Sun in the Eddington luminosity is a round stated input.
