# mathematics

What is true of numbers, vectors and functions, whatever they measure. It imports the standard library's `math` and itself, and no other package of the project.

Holds, by module:

- Quantities and arithmetic: `quantity.py` (a number with its dimension and its range), `numbers.py` and `arithmetic.py` (the two arithmetics, proven ranges and binary64), `register.py`, `rounding.py`, `enclosure.py`, `grid_errors.py`, `enforcement.py` (the one check every refusal goes through, with its assumption's id, A0.49).
- Vectors and matrices: `vector.py`, `matrix.py`, `linear.py`, `complex_vector.py`, `operators.py`, `spectrum.py`, `metric.py`, `spacetime.py`, `handedness.py`, `angles.py`.
- Functions: `elementary.py`, `functions.py`, `exponential.py`, `trigonometric.py`, `hyperbolic.py`, `bessel.py`, `bessel_i.py`, `elliptic.py`, `elliptic_integrals.py`, `elliptic_period.py`, `zeta.py`.
- Calculus and statistics: `calculus.py` and `slopes.py` (derivatives by dual numbers), `quadrature.py`, `lohner.py` (enclosures of a box), `fft.py`, `statistics.py`, `montecarlo.py`, `sensitivity.py`.
- Units of each tier: `units_*.py`, one module per tier.

Reading order: `quantity.py`, `numbers.py`, `vector.py`, `matrix.py`, `calculus.py`, `elementary.py`.

Ideas the package rests on:

- A quantity carries its dimension and its range. An operation on quantities returns a range that holds the exact value.
- A vector holds one quantity per axis, all of one dimension. Scalar times vector is a product of a scalar and a vector.
- The arithmetic is chosen per run: proven ranges where the run needs a proof, binary64 past the horizon of the proof.

## The map of the mathematics

What each object and operation the book uses is, which module builds it and where its proof lives: [docs/project/mathematics_map.md](../docs/project/mathematics_map.md).
