"""Tier 12: thermodynamics and statistical mechanics, many bodies read statistically.

The core, the gas stepped from collision to collision:

- units.py: the kelvin, Boltzmann's and Avogadro's numbers.
- arithmetic.py: the two arithmetics a gas runs in, proven ranges and binary64.
- heap.py: the events in time order.
- meeting.py: when two discs meet, and when a disc reaches a wall or a cell's edge.
- walls.py: the planes that hold a gas: specular, thermal, with holes and doors.
- cells.py: the grid that finds each disc's neighbours.
- gas.py: the hard-disc gas, stepped event by event.
- diagnostics.py: temperature and pressure, read from any bodies and any wall's kicks.
- statistics.py: means, block averages, the chi-squared test and the verdicts at 3 and 5 sigma.
- distributions.py: Maxwell and Boltzmann's speeds, and the finite gas's shell.
- equations_of_state.py: the ideal gas, and hard discs and spheres at a finite density.
- entropy.py: entropy by counting arrangements on a coarse grid.
- kinetic.py: the free path, the collision rate, the drag and the horizon of proof.

Built on the core:

- statistical_assumptions.py: the assumptions of the statistical tier beyond the core's.
- exponential.py: exp and log with proven ranges.
- montecarlo.py: Markov chains of states, their correlation times and standard errors.
- ising.py, ising_exact.py: the Ising model sampled, and its exact results.

Derivation: docs/notes/tier_notes/tier12.md.
"""
