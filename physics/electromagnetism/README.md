# physics/electromagnetism

Electromagnetism: charge (Tier 11a), induction (Tier 11b), fields that move (Tier 11c) and optics (Tier 11d). Each subpackage holds the modules of its tier.

Holds, in reading order:

- `charge/`: Coulomb's law, the Lorentz force and the Boris step, Biot-Savart's law, and the Lagrangian of a charge in a velocity-dependent potential.
- `induction/`: flux, Faraday's and Lenz's laws, rings, eddy currents and the transformer.
- `fields_that_move/`: Maxwell's equations on a Yee grid, radiation, retarded fields and the dispersion of the grid.
- `optics/`: Snell's law and Fresnel's equations, interference, diffraction, rays, polarization and guided light.

Ideas the package rests on:

- Until Tier 11c every field is the field of its sources where they are now. From Tier 11c each interaction arrives at light's speed.
- Optics follows from the wave by the boundary conditions at a surface.
- Each subpackage carries its own assumptions in `physics/assumptions/tier11a.py` to `tier11d.py`.
