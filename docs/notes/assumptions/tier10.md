# Assumptions of Tier 10

The assumptions the registries hold for this tier, engine and simulation, written by `tools/assumptions_table.py` from the registries (`simulation/epistemic/registry.py`). Do not edit by hand.

| Id | Tier | Layer | Title | Former id |
|---|---|---|---|---|
| A10.1 | 10 | engine | A system is its coordinates and L = T - U | - |
| A10.2 | 10 | engine | The Euler-Lagrange equations by nested dual numbers | - |
| A10.3 | 10 | engine | The mass matrix is surely positive definite | - |
| A10.4 | 10 | engine | L is quadratic in the velocities; constraints are holonomic | - |
| A10.5 | 10 | engine | H is the Legendre transform of L | - |
| A10.6 | 10 | engine | A symmetry is promised by L's form | - |
| A10.7 | 10 | engine | A symplectic step is checked | - |
| A10.8 | 10 | engine | An implicit step is proven by Krawczyk's test | - |
| A10.9 | 10 | engine | Stormer-Verlet only for a separable H | - |
| A10.10 | 10 | engine | Truncation is estimated, and proven for a linear system | - |
| A10.11 | 10 | engine | Twins and the horizon are read from runs | - |
| A10.12 | 10 | engine | Turning coordinates are a choice of coordinates | - |
| A10.13 | 10 | engine | A bracket that holds zero is evidence at the state | - |
| A10.14 | 10 | engine | A section's crossing lies within its window | - |
| A10.15 | 10 | engine | Interactions in a Lagrangian act at once | - |
| A10.16 | 10 | engine | A pull as r^-n with n other than 2 is a what-if | - |
| A10.17 | 10 | simulation | A system lives in a scene by name, on the scene's clock | - |
| A10.18 | 10 | simulation | A system's laws come from its Lagrangian's symmetries | - |
| A10.19 | 10 | simulation | A cloud of states is stepped together and its area read with its estimate | - |
| A10.20 | 10 | simulation | A twin starts a set offset away, and the pair's separation is read every step | - |
| A10.21 | 10 | simulation | A system's start is typed or dragged, and the run begins again from it | - |
| A10.30 | 10 | engine | A grid of equal cells, its section uniform | - |
| A10.31 | 10 | engine | Any start of a field | - |
| A10.32 | 10 | engine | A density of first order in its derivatives, at most quadratic in its rates | - |
| A10.33 | 10 | engine | A field at a body by the quadratic B-spline, both ways | - |
| A10.34 | 10 | engine | The implicit midpoint rule solved to 1e-13 | - |
| A10.35 | 10 | engine | The leapfrog below its stability limit | - |
| A10.36 | 10 | engine | A spectrum from the run's autocorrelation, an estimate | - |
| A10.37 | 10 | engine | A field equation by the method of lines, central differences of second order | - |
| A10.38 | 10 | engine | The method of lines' step inside its integrator's stability | - |
| A10.39 | 10 | engine | A Euclidean action sampled by Metropolis's chain from a seed | - |
| A10.40 | 10 | engine | An ensemble's estimate carries its autocorrelation-aware error | - |
| A10.41 | 10 | engine | Equations over variables by Radau IIA and Newton's method, their error from two tolerances | - |
| A10.42 | 10 | engine | An equilibrium system ends at its end or at the zero of its until | - |
| A10.43 | 10 | engine | A least value is a minimum | - |
| A10.44 | 10 | engine | A lattice gauge field: links of a group on a periodic grid, an action of the plaquette's trace | - |
| A10.45 | 10 | engine | An integral inside a law, by adaptive Gauss-Kronrod quadrature, its error a labelled estimate | - |
| A10.46 | 10 | engine | A sum over whole numbers inside a law, to its limit or to convergence, its remainder a labelled estimate | - |
