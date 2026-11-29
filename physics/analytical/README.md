# physics/analytical

Tier 10: the Lagrangian and the Hamiltonian, and the phase space they make.

Holds, in reading order:

- `coordinates.py`, `lagrangian.py`: generalized coordinates, and the equations of motion from one function
- `hamiltonian.py`, `brackets.py`: the Legendre transform, and the Poisson bracket
- `integrators.py`, `bands.py`: steps for a system in generalized coordinates, and the band a step keeps
- `action.py`, `noether.py`, `modes.py`: the action, Noether's theorem, equilibria and normal modes
- `chaos.py`, `cloud.py`, `krawczyk.py`: sensitivity to the start, clouds in phase space, proofs of a unique solution
- `catalog.py`, `central.py`, `potentials.py`: named systems and their potentials

Ideas the package rests on:

- A system is one function, its Lagrangian; the equations follow from it.
- Liouville's theorem holds for a cloud of states.
