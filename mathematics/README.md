# mathematics

Pure mathematical primitives independent of specific physical laws. Imports only Python's standard `math` module
and itself. Every module declares top-level `TIER = (number, "letter")` and imports zero later tiers.

Graphical concept explainer: [docs/site/mathematics.html](../docs/site/mathematics.html).
Theorem-level map: [docs/project/mathematics_map.md](../docs/project/mathematics_map.md).

## Subpackages

- `core/`: outward-rounded binary64 intervals (`quantity.py`, `rounding.py`, `enclosure.py`), proven/float arithmetic
  switching (`numbers.py`, `arithmetic.py`), 6D SI unit registries (`units_*.py`), grid error bounds
  (`grid_errors.py`), and `enforce()` assumption gates (`enforcement.py`, `A0.49`).
- `geometry/`: dimensional vectors (`vector.py`, `complex_vector.py`), metric tensors (`metric.py`), Minkowski
  spacetime intervals (`spacetime.py`), and frame handedness (`handedness.py`).
- `linalg/`: dense and sparse linear solvers (`linear.py`, `matrix.py`), linear operators (`operators.py`),
  eigensolvers (`spectrum.py`), periodic grids (`lattice.py`), and priority queues (`heap.py`).
- `special/`: interval-enclosed elementary and special functions (`angles.py`, `elementary.py`, `functions.py`,
  `trigonometric.py`, `exponential.py`, `hyperbolic.py`, `bessel.py`, `bessel_i.py`, `elliptic.py`,
  `elliptic_integrals.py`, `elliptic_period.py`, `zeta.py`).
- `analysis/`: nested forward-mode `Dual` AD (`calculus.py`, `slopes.py`), symbolic ASTs (`symbolic.py`),
  Gauss-Kronrod quadrature (`quadrature.py`, `kronrod.py`), stiff Radau IIA ODEs (`odes.py`), Lohner QR box
  enclosures (`lohner.py`), and power series (`series.py`).
- `spectral/`: radix-2/Bluestein FFT (`fft.py`), weighted statistics and resampling (`statistics.py`), Markov-chain
  Monte Carlo (`montecarlo.py`), and sensitivity analysis (`sensitivity.py`).

Reading order: `core/quantity.py`, `core/numbers.py`, `geometry/vector.py`, `linalg/matrix.py`,
`analysis/calculus.py`, `analysis/symbolic.py`.
