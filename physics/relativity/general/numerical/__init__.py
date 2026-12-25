"""Fields and gravity from their actions, in the 3+1 split of spacetime, as evolution equations.

- action.py: a field theory given by its Lagrangian density in 4D covariant form; the engine writes it in the 3+1
  variables (lapse, shift, spatial metric), takes the Legendre transform to the Hamiltonian density, and derives
  Hamilton's equations and the field's energy density, momentum density and stress, which source gravity.
- theories.py: Lagrangians: the Klein-Gordon scalar with any potential, several scalars, the complex scalar.
- gravity.py: the Einstein-Hilbert action in the 3+1 split (ADM), and the BSSN form evolved by the engine, with the
  gauge conditions; the equations the C kernels implement, each term derived.
- initial_data.py: the constraints and their solution for black holes (punctures, Bowen-York) and fields.

Derivation: docs/notes/tier_notes/tier15d.md, "Numerical relativity", and the module docstrings.
"""

TIER = (15, "d")  # the tier that introduced this package
