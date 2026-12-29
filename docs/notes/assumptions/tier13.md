# Assumptions of Tier 13

The assumptions the registries hold for this tier, engine and simulation, written by `tools/assumptions_table.py` from the registries (`simulation/epistemic/registry.py`). Do not edit by hand.

| Id | Tier | Layer | Title | Former id |
|---|---|---|---|---|
| A13.1 | 13 | engine | Light's speed is the same in every frame | - |
| A13.2 | 13 | engine | A 4-vector is measured by the Minkowski product | - |
| A13.3 | 13 | engine | A separation's kind is decided on its range | - |
| A13.4 | 13 | engine | Frames are related by Lorentz's transformation, below c | - |
| A13.5 | 13 | engine | γ and the hyperbolic functions carry proven ranges | - |
| A13.6 | 13 | engine | A body's state is its place and proper velocity | - |
| A13.7 | 13 | engine | A force is the rate of change of momentum | - |
| A13.8 | 13 | engine | Rest mass includes internal energy | - |
| A13.9 | 13 | engine | Collisions keep the 4-momentum | - |
| A13.10 | 13 | engine | Each body carries a proper time | - |
| A13.11 | 13 | engine | Velocities compose by Lorentz's rule | - |
| A13.13 | 13 | engine | Newton's mechanics is the slow limit | - |
| A13.14 | 13 | simulation | No rigid body in a relativistic scene: it is the limit of infinite sound speed | - |
| A13.15 | 13 | simulation | No spring at once in a relativistic scene | - |
| A13.16 | 13 | simulation | No gravitation at once in a relativistic scene | - |
| A13.18 | 13 | engine | A flash of light moves at c | - |
| A13.19 | 13 | simulation | Newton's or Einstein's mechanics, chosen before a run | - |
| A13.20 | 13 | simulation | The scene's clock is its frame's; each body keeps its own | - |
| A13.21 | 13 | simulation | An event is read in any inertial frame | - |
| A13.22 | 13 | simulation | A pair's order is kept in every frame when it is surely timelike | - |
| A13.25 | 13 | simulation | A what-if speed of light | - |
| A13.27 | 13 | simulation | A body without a mass keeps a given proper acceleration | - |
| A13.28 | 13 | engine | A light clock's mirrors move together, at any angle to the motion | - |
| A13.29 | 13 | simulation | A clock's rate is set by its speed alone | - |
| A13.30 | 13 | simulation | Gravity's change travels at c, a what if of its direction | - |
| A13.31 | 13 | simulation | A test charge is pushed and pushes nothing back | - |
| A13a.0.1 | 13 | engine | The dye is a field on a uniform grid, and its ends pass no dye | - |
| A13a.0.2 | 13 | engine | Fick's law with a constant diffusivity gives the diffusion equation | - |
| A13a.0.3 | 13 | engine | The explicit scheme is stable only for r at most one half | - |
| A13a.0.4 | 13 | engine | Crank-Nicolson is stable for every diffusion number | - |
| A13a.0.5 | 13 | engine | The truncation error is second order in dx at a fixed diffusion number | - |
| A13a.1.1 | 13 | engine | The current carries the dye by the upwind flux form, and the Courant number is at most one | - |
| A13a.1.2 | 13 | engine | The grid of the current is periodic: the dye leaving one end enters the other | - |
| A13a.1.3 | 13 | engine | Advection and diffusion are split: one step of each in turn, labelled first order | - |
| A13a.2.1 | 13 | engine | The velocity is incompressible, periodic and of constant density, and the projection removes its divergence | - |
| A13a.2.2 | 13 | engine | The walled cavity: a staggered grid, no slip by ghost cells, and the pressure's Neumann condition at each wall | - |
| A13a.3.1 | 13 | engine | The channel has an inflow at x = 0 and an outflow at x = L, and its walls pass no fluid | - |
| A13a.3.2 | 13 | engine | The body force G drives the flow as the pressure gradient's per-unit-mass equivalent | - |
| A13a.3.3 | 13 | engine | The steady profile of the one-dimensional scheme is a discrete parabola, second order from the continuum one | - |
| A13a.3.4 | 13 | engine | The explicit steps are bounded by the diffusion number and the advection number, with a safety factor | - |
| A13a.4.1 | 13 | engine | The strong blast: a point release whose shock is far stronger than the gas's pressure | - |
| A13a.5.1 | 13 | engine | A solid cylinder is a staircase of masked cells, with no slip at its surface by ghost cells | - |
| A13a.5.2 | 13 | engine | The drag is the momentum balance on a control box around the cylinder, with C_D = F / (1/2 U^2 D) | - |
| A13a.5.3 | 13 | engine | Lamb's formula gives the drag of a cylinder in an unbounded flow at low Reynolds number, with gamma computed | - |
| A13a.5.4 | 13 | engine | A step past the cylinder is refused above the explicit diffusion bound h^2 / (4 nu) | - |
| A13a.5.5 | 13 | engine | The pressure solve on the masked cells is conjugate gradient, to the residual tolerance | - |
| A13a.5.6 | 13 | engine | The grid limit of the body's drag: Richardson's estimate from two grids, the order assumed | - |
| A13a.5.7 | 13 | engine | The blockage's extrapolation to zero is a polynomial through the sweep's points: a labelled illustration that tests nothing | - |
