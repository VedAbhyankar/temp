"""Numerical relativity: the metric evolved from its sources by Einstein's equations, and fields derived from their
actions evolved with it.

- grid.py: the stretched Cartesian grid (fine at the centre, coarse outside) and its symmetry planes.
- bssn_core.py: 3+1 BSSN moving-puncture evolution kernels in pure Python.
- punctures.py: Bowen-York puncture data, Hamiltonian constraint Newton-BiCGSTAB solver, and Poisson solver.
- diagnostics.py: Weyl tensor, Psi4 extraction, horizon metric interpolation, and grid scans.
- hydro.py: Valencia flux-conservative GRHD perfect fluid solver with MC limiter and HLLE fluxes.
- particles.py: point-body Hamiltonian evolution, kernel deposit, and adjoint force gathering.
- emit.py: a field theory's 3+1 Hamilton and Euler-Lagrange equations (physics/relativity/general/numerical) as pure Python.
- spacetime.py: the evolving spacetime: black holes and matter as sources, the RK4 run, diagnostics.
- refine.py, boxes.py: Berger-Oliger fixed and moving mesh refinement.
- waves.py: Psi4 on spheres and its spin-weighted modes, the strain and the radiated energy.
- horizon.py: apparent horizon finder by Gundlach's fast flow.
- render.py: pictures of slices and waveforms, written as PNG by the standard library.
"""
