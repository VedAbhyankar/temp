# The mathematics of the advanced tiers

Written 2026-10-12 by the coordinating session from the owner's note of that night (item 73): the advanced physics
(groups, fields, gauges, operators) is built on mathematics the project builds itself, as vectors were, complex numbers
included.

## 1. Where the code stands

Tier 1 made the vector a type: a `Vector` of `Quantity` components, each with its unit and a proven range, with the
vector operations the theory uses. The tiers from 14a onward did not do the same for their mathematics:

- complex amplitudes are Python's `complex`, a pair of binary64 numbers with no range and no unit, checked against a
  fixed tolerance (14a's wave function, 14c's spinors, 16a's Dirac spinors);
- operators are tuples of tuples (14c's Pauli matrices); there is no operator type, adjoint, commutator, tensor
  product, spectrum or exponential as named mathematics;
- Fourier transforms are written inside the tier that needs them (16a's `dft` in `dirac.py`);
- groups are absent: no SU(2) acting on spinors, no Lorentz group acting on Dirac spinors, no U(1) link variables.

The rule broken is the owner's: vectors in the theory are `Vector`s in the code, and the operators the theory uses are
named functions used everywhere once added (`docs/guides/project-style.md`, Code).

## 2. What is built, in order, each a logged re-opening of the tier that first needed it

1. Complex numbers with proven ranges (re-opening 14a). A `Complex` whose value is a disc: a centre and a radius that
   encloses the true value, with circular arithmetic (Gargantini and Henrici 1972) for +, −, ×, ÷, conjugate, modulus
   and the exponential, each rounding outward. A dimension carried as `Quantity` carries it. The trigger: a wave
   function's norm after many Crank–Nicolson steps has no proven range today. Phasors in Tiers 9, 11c and 11d are mapped
   to it later, where a test shows the gain.
2. Linear algebra over `Complex` (re-opening 14a and 14c). `ComplexVector` (a state), `Operator` (a matrix acting on
   states), the adjoint, Hermitian and unitary checks with ranges, the commutator, the tensor product, the expectation
   value, the spectrum of a Hermitian matrix with Weyl and Bauer–Fike bounds, the exponential exp(−iHt/ħ) with a
   proven bound. 14c's Pauli matrices and two-spin states become these types.
3. The Fourier transform (re-opening 14a). One named FFT with its error bound (the γ_n bound of the rounding
   analysis for a radix-2 transform), used by 14a, 16a and 17a in place of their own copies.
4. Groups (re-opening 14c, then 13b and 16a). A group element type with composition, inverse and the action on a
   representation. SU(2) with its Lie algebra spanned by the Pauli matrices and the exponential map (the trigger: a
   spinor rotated by 2π changes sign, a vector does not). The Lorentz group of 13b's boosts and rotations acting on
   4-vectors and, through SL(2, C), on 16a's spinors. U(1) for the lattice's link variables.
5. Fields on grids (unifying 11c's Yee grid, 13a's grids, 14a's and 17a's lattices where a test shows the duplicate
   failing). A field type over a grid with the named operators gradient, divergence, curl and laplacian, used by every
   grid tier.
6. Gauge mathematics on the lattice (17c's gauge slice). Link variables in U(1), the plaquette, the covariant
   difference, gauge transformations and the test that the action is invariant under them. SU(2) and SU(3) links wait
   for Phase B's size.

Each piece follows the project's rules: a failing test first, in the vocabulary of the tier that needs it. The type used
everywhere the theory uses the object once it exists. Every result a proven range or a labelled estimate.

## 3. Where it lives

Until Phase R the mathematics sits in the tier that introduces it, as `Vector` sits in Tier 1. Phase R moves it, with
the vector, into the mathematics engine (`architecture.md`), where the numerical backend gives each type a fast twin
checked against it.
