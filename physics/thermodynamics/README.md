# physics/thermodynamics

Tier 12: thermodynamics and statistical mechanics, many bodies read statistically.

Holds, in reading order:

- `gas.py`, `meeting.py`, `cells.py`: a gas of hard discs, stepped from collision to collision
- `diagnostics.py`, `equations_of_state.py`: temperature and pressure, read from the bodies and the walls
- `distributions.py`, `counting.py`, `cycles.py`: speed distributions, entropy by counting, the engines' cycles
- `van_der_waals.py`, `brownian.py`, `einstein.py`: a liquid and vapour, Brownian motion, Einstein's relation
- `ising.py`, `ising_exact.py`: the Ising model and its exact results
- `units.py`, `walls.py`, `piston.py`, `transport.py`: units and the engine's parts

Ideas the package rests on:

- Temperature is the mean kinetic energy per quadratic term.
- Entropy is the logarithm of a count of arrangements.
- A Monte Carlo run is set against the exact result where one exists.
