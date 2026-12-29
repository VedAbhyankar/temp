# physics

Physical laws organized into twenty domain packages plus `tiers.py`. Every non-`__init__.py` module declares
top-level `TIER = (number, "letter")`, imports `math`, `mathematics/`, and `physics/` alone, and imports zero
later tiers.

Graphical concept explainer: [docs/site/physics.html](../docs/site/physics.html).

## Domain packages (in tier order)

- `kinematics/` (Tiers 0, 1): motion, curvilinear T/N frames, empirical measurement records.
- `dynamics/` (2): Newton's second and third laws, inertial mass.
- `energy/` (3): work, kinetic energy, conservative potentials, power, thermal baths.
- `momentum/` (4): linear momentum, impulse, point-mass collisions.
- `gravitation/` (5): universal gravitation, Kepler orbits, tidal fields, bendable power laws.
- `rotation/` (6): planar and 3D rigid bodies, inertia tensors, quaternions, torque.
- `collision/` (7): broad-phase AABB, narrow-phase contact manifolds, restitution impulses.
- `constraints/` (8): holonomic joints, friction, position stabilization.
- `oscillation/` (9): springs, coupled chains, normal modes, strings, waves.
- `analytical/` (10): action principles, Euler-Lagrange, Legendre/Hamilton, integrators (`forward_euler`,
  `stormer_verlet`, `implicit_midpoint`, `yoshida4`, `rk4`, `rk45`), symplectic Jacobian tests, Noether checks, chaos.
- `electromagnetism/` (11a to 11d): `charge/`, `induction/`, `fields_that_move/`, `optics/`.
- `thermodynamics/` (12): hard-disc gases, entropy, ensembles, 2D Ising model.
- `continuum/` (13a): continuum stress, elasticity, fluid balance laws.
- `relativity/` (13b, 15a to 15d): `special/` and `general/` (1PN EIH, Schwarzschild/Kerr, 3+1 ADM/BSSN).
- `quantum/` (14a to 14e, 16a to 16c): wavepackets, hydrogen atom, spin, statistics, nuclei, Dirac and fine structure.
- `fields/` (17a to 17d): `qed/`, `monte_carlo/`, `lattice/`, `standard_model/`.
- `cosmology/` (18a to 18d): `expansion/`, `nucleosynthesis/`, `recombination/`, `growth/`.
- `stars/` (19): hydrostatic equilibrium, nuclear burning main sequence, stellar atmospheres.
- `theories/`: two-axis theory tree (`tree.py`) and coarse-graining grid (`grid.py`).
- `assumptions/`: registered `A<tier>.<n>` assumption catalog (`tier0.py` to `tier19.py`).

Reading order: `kinematics/`, `dynamics/`, `gravitation/`, `analytical/`, `theories/`, then the target domain.
