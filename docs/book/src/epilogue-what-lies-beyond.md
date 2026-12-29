# Epilogue: What lies beyond

We began with a clay tablet from Larsa carrying √2 to six sexagesimal places and a geometric proof that no ratio of whole numbers can ever equal it. Thirty-seven chapters later, the same discipline has carried us across Newtonian orbits, Eulerian fluids, Maxwell's waves, curved spacetime, Schrödinger's atoms, Dirac's spinors, running gauge couplings, and the expanding universe: every physical law lives inside a bounded domain of validity, every computed number carries an honest error bar, and every experiment states the uncertainty of its apparatus.

## The two-axis map of physical theory {#sec:two-axes}

Every framework developed in this book sits on a single map organized along two independent axes:

1. The fundamental-constants axis (1/c, G, ħ): sending ħ → 0 collapses quantum field theory and wave mechanics to classical fields and rays; sending 1/c → 0 collapses Lorentz invariance and Maxwell–Dirac dynamics to Galilean mechanics; sending G → 0 flattens curved spacetime back to Minkowski space. Each limit is controlled by a dimensionless ratio—v/c, G M / (r c²), or action S / ħ—that can be evaluated directly along any trajectory.
2. The coarse-graining axis (N → ∞, λ_mfp / L → 0): averaging microscopic particles yields Boltzmann kinetics, continuum Navier–Stokes fluids, equilibrium thermodynamics, and lumped circuit or rigid-body laws. Each step trades microscopic state variables for dissipative transport coefficients and explicit model errors.

## Where the map ends today {#sec:open-frontiers}

Honesty requires marking the blank edges of the chart with the same clarity as its proved theorems:

- Quantum gravity: our best theories of gravity (general relativity, classical geometry) and of matter (quantum field theory, fixed causal structure) collide at the Planck scale l_P = √(ħ G / c³) ≈ 1.616 × 10⁻³⁵ m, where metric fluctuations can no longer be separated from the background on which commutators are defined.
- Dark matter and dark energy: cosmic microwave background anisotropies, galaxy rotation curves, and supernova luminosity distances require ~27 per cent non-baryonic cold dark matter and ~68 per cent vacuum-like dark energy whose microscopic identity remains unmeasured.
- Strong-coupling non-perturbative dynamics: while lattice gauge theory extracts hadron masses and α_s(M_Z) numerically in Euclidean time, an analytic proof of confinement and the Yang–Mills mass gap—alongside global smoothness of three-dimensional Navier–Stokes flows—remains open.
- Measurement and the classical boundary: unitary evolution governs isolated quantum systems to every tested decimal place, yet connecting microscopic superposition to macroscopic definite outcomes without extra postulates remains a subject of active experimental and foundational investigation.

What endures across every future revision of those frontiers is the method practiced throughout these pages: state every assumption explicitly, derive the consequences without hidden sleight of hand, bound every approximation honestly, and submit every prediction to the verdict of measurement.

::: sim
The full dual-check suite across the monograph's chronological presets runs via `python3 tools/book/verify_book_presets.py`, confirming agreement between general first-principles `.scene` / pure-Python solvers and specialized analytical or primary-source empirical figures from Chapter 8 through Chapter 37. The complete 663-entry assumption registry and interactive universe-bending explorer live in `docs/site/assumptions.html` and `world serve`.
:::
