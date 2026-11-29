# physics/fields

Tiers 17a to 17d: quantum fields and their calculators.

Holds, in reading order:

- `casimir.py`, `massive.py`, `sphere_plate.py`: a scalar field on a 1+1 lattice, its zero-point energy and the Casimir energy
- `qed/`: the electron's anomaly, Bethe's estimate of the Lamb shift, Klein-Nishina, the running of alpha
- `monte_carlo/`: the Ising critical point and phi^4 theory on the lattice
- `lattice/`: U(1) lattice gauge theory and the abelian Higgs model
- `standard_model/`: the Z widths, the CKM matrix, neutrino oscillation, the baryon octet, the running of alpha_s
- `units.py`: the units Tier 17a names

Ideas the package rests on:

- A field on a lattice is a set of modes.
- The constants carry their source, such as CODATA in `qed/constants.py`.
- Monte Carlo errors are statistical and are stated as such.
