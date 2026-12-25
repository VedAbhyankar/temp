"""Numerical relativity: the metric evolved from its sources by Einstein's equations, and fields derived from their
actions evolved with it.

- grid.py: the stretched Cartesian grid (fine at the centre, coarse outside) and its symmetry planes.
- emit.py: a field theory's 3+1 Hamilton equations and stress-energy (physics/relativity/general/numerical) as C.
- spacetime.py: the evolving spacetime: black holes and matter as sources, the RK4 run, diagnostics.
- waves.py: Psi4 on spheres and its spin-weighted modes, the strain and the radiated energy.
- render.py: pictures of slices and waveforms, written as PNG by the standard library.

The kernels are C compiled by the system's cc (simulation/language/emit_targets.build_float_library), the engine's
route for fast float loops while the numpy backend is held (owner item 142).
"""
