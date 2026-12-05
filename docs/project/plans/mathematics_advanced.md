# The mathematics of the advanced tiers

The coordinating session wrote this plan on 2026-10-12 from the owner's note of that night (item 73). The project builds
the mathematics of the advanced physics itself, as it built the vectors. This includes groups, fields, gauges, operators
and the complex numbers.

## 1. Where the code stands

Tier 1 made the vector a type: a `Vector` of `Quantity` components, each with its unit and a proven range. It has the
vector operations of the theory. The tiers from 14a onward did not do the same for their mathematics:

- complex amplitudes are Python's `complex`, a pair of binary64 numbers with no range and no unit. A fixed tolerance
  checks them (the wave function of 14a, the spinors of 14c and 16a);
- operators are tuples of tuples (14c's Pauli matrices); there is no operator type, adjoint, commutator, tensor
  product, spectrum or exponential as named mathematics;
- each tier that needs a Fourier transform writes its own (the `dft` of 16a in `dirac.py`);
- groups are absent: no SU(2) acting on spinors, no Lorentz group acting on Dirac spinors, no U(1) link variables.

This breaks the owner's rule. Vectors in the theory are `Vector`s in the code. The operators of the theory are named
functions, used everywhere once they exist (`docs/guides/project-style.md`, Code).

## 2. What is built, in order, each a logged re-opening of the tier that first needed it

1. Complex numbers with proven ranges (re-opening 14a). A `Complex` whose value is a disc: a centre and a radius that
   encloses the true value. Circular arithmetic (Gargantini and Henrici 1972) gives +, −, ×, ÷, the conjugate, the
   modulus and the exponential, each with outward rounding. A dimension carried as `Quantity` carries it. The trigger: a
   wave function's norm after many Crank–Nicolson steps has no proven range today. The phasors of Tiers 9, 11c and 11d
   move to it later, where a test shows the gain.
2. Linear algebra over `Complex` (re-opening 14a and 14c). `ComplexVector` (a state) and `Operator` (a matrix that acts
   on states). The adjoint, and the Hermitian and unitary checks with ranges. The commutator, the tensor product and the
   expectation value. The spectrum of a Hermitian matrix with the bounds of Weyl and Bauer–Fike. The exponential
   exp(−iHt/ħ) with a proven bound. 14c's Pauli matrices and two-spin states become these types.
3. The Fourier transform (re-opening 14a). One named FFT with its error bound (the γ_n bound of the rounding analysis
   for a radix-2 transform). Tiers 14a, 16a and 17a use it in place of their own copies.
4. Groups (re-opening 14c, then 13b and 16a). A group element type with composition, inverse and the action on a
   representation. SU(2), with the Pauli matrices as the basis of its Lie algebra, and the exponential map. The trigger:
   a spinor that turns by 2π changes sign, but a vector does not. The Lorentz group of 13b's boosts and rotations acting
   on 4-vectors and, through SL(2, C), on 16a's spinors. U(1) for the lattice's link variables.
5. Fields on grids (unifying 11c's Yee grid, 13a's grids, 14a's and 17a's lattices where a test shows the duplicate
   failing). A field type over a grid with the named operators gradient, divergence, curl and laplacian, used by every
   grid tier.
6. Gauge mathematics on the lattice (17c's gauge slice). Link variables in U(1), the plaquette, the covariant difference
   and gauge transformations. A test shows that the action does not change under them. SU(2) and SU(3) links wait for
   Phase B's size.

Each piece follows the project's rules: a failing test first, in the vocabulary of the tier that needs it. The type used
everywhere the theory uses the object once it exists. Every result a proven range or a labelled estimate.

## 3. Where it lives

Until Phase R the mathematics sits in the tier that introduces it, as `Vector` sits in Tier 1. Phase R moves it, with
the vector, into the mathematics engine (`architecture.md`), where the numerical backend gives each type a fast twin
checked against it.
