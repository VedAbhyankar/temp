# Assumptions

Every assumption the engine and the simulation make is written down in a registry, with the code that enforces it and the tests that check it. The registries are `engine/tierN_*/assumptions.py` and `simulation/assumptions.py`; `readings.assumptions_held()` lists them all, and the sandbox's Assumptions panel shows them.

## How an assumption is named

Each assumption is **A&lt;tier&gt;.&lt;n&gt;**: *A* for assumption, the tier that first makes it, and its number within that tier. A tier's assumptions are numbered in one sequence, in the order they were made: the first numbers went to the engine's and then the simulation's, and later ones are appended, so a number, once given, stays with its assumption. A2.12 is the twelfth assumption Tier 2 makes, a simulation one. Where the spec's Foundational Assumptions Registry names an assumption (A1 to A9), its title says so: A0.1, *One clock for everything (spec A4)*.

Code cites an assumption by its id where it enforces it, as a whole word: `# A1.2`, `(A0.12)`. The registry checks fail the build if an entry names code that does not cite it, or a test that does not exist. The ids before 2026-10-06 were A1–A9, T&lt;tier&gt;.&lt;n&gt; for the engine and S&lt;tier&gt;.&lt;n&gt; for the simulation; the last column gives each one's former id, for reading older commits.

## Every assumption

| Id | Tier | Layer | Title | Former id |
|---|---|---|---|---|
| A0.1 | 0 | engine | One clock for everything (spec A4) | A4 |
| A0.2 | 0 | engine | Space and time are continuous (spec A6) | A6 |
| A0.3 | 0 | engine | The system is closed (spec A7) | A7 |
| A0.4 | 0 | engine | Motion is deterministic (spec A8) | A8 |
| A0.5 | 0 | engine | Dimensions are checked | T0.1 |
| A0.6 | 0 | engine | SI units | T0.2 |
| A0.7 | 0 | engine | Binary64 arithmetic | T0.3 |
| A0.8 | 0 | engine | Every range holds the truth | T0.4 |
| A0.9 | 0 | engine | Validated by overlapping ranges | T0.5 |
| A0.10 | 0 | engine | Inputs mean what they say | T0.6 |
| A0.11 | 0 | engine | No guessing | T0.7 |
| A0.12 | 0 | engine | Quantities do not change | T0.8 |
| A0.13 | 0 | engine | A point on a line | T0.9 |
| A0.14 | 0 | engine | Falling does not depend on the body | T0.10 |
| A0.15 | 0 | engine | Acceleration is constant through a step | T0.11 |
| A0.16 | 0 | engine | Forward Euler, its error declared | T0.12 |
| A0.17 | 0 | engine | Time steps forward | T0.13 |
| A0.18 | 0 | engine | The calculator is a reference | T0.14 |
| A0.19 | 0 | engine | Resting is not arriving | T0.15 |
| A0.20 | 0 | engine | One number is one number | T0.17 |
| A0.21 | 0 | engine | Continuity brackets every event | T0.16 |
| A0.22 | 0 | simulation | One clock per scene | S0.1 |
| A0.23 | 0 | simulation | Bodies never act on one another | S0.2 |
| A0.24 | 0 | simulation | Every run starts at t = 0 | S0.3 |
| A0.25 | 0 | simulation | Edits at the start set the start | S0.4 |
| A0.26 | 0 | simulation | Scheduled changes land on a step | S0.5 |
| A0.27 | 0 | simulation | Events are noticed at a step's end | S0.6 |
| A0.28 | 0 | simulation | Every event has a proven window | S0.7 |
| A0.29 | 0 | simulation | Every step is checked | S0.8 |
| A0.30 | 0 | simulation | An event is validated by its window | S0.9 |
| A0.31 | 0 | simulation | Nothing stops a body | S0.10 |
| A0.32 | 0 | simulation | The calculator follows the same history | S0.11 |
| A0.33 | 0 | simulation | A run has a limit | S0.12 |
| A0.34 | 0 | simulation | Names and colours are not physics | S0.13 |
| A0.35 | 0 | simulation | A step size is a surely positive time | S0.14 |
| A0.36 | 0 | simulation | A jump is no motion | S0.15 |
| A0.37 | 0 | simulation | What depends on a body leaves with it | S0.16 |
| A0.38 | 0 | simulation | Events pair in order | S0.17 |
| A0.39 | 0 | simulation | A refusal names the assumptions it enforces | - |
| A0.40 | 0 | simulation | Measured figures keep their uncertainty; comparisons with them are statistical | - |
| A0.41 | 0 | engine | Current is a base dimension, in amperes | - |
| A0.41 | 0 | simulation | A scene's universe: an assumption bent is bent where it is enforced | - |
| A0.42 | 0 | engine | Temperature is a base dimension, in kelvins | - |
| A1.1 | 1 | engine | Space is a vector space (spec A1) | A1 |
| A1.2 | 1 | engine | The number of axes is stated (spec A2) | A2 |
| A1.3 | 1 | engine | Lengths are measured by the scene's metric, Euclidean by default (spec A3) | A3 |
| A1.4 | 1 | engine | One dimension per vector | T1.1 |
| A1.5 | 1 | engine | The axes are independent | T1.2 |
| A1.6 | 1 | engine | Products of vectors only when needed | T1.3 |
| A1.7 | 1 | engine | Euler's error, axis by axis | T1.4 |
| A1.8 | 1 | engine | Sines and cosines with proven ranges | T1.5 |
| A1.9 | 1 | engine | Angles are plain numbers, in radians | T1.6 |
| A1.10 | 1 | engine | y is up | T1.7 |
| A1.11 | 1 | engine | Vectors never change and are never compared with == | T1.8 |
| A1.12 | 1 | engine | Telemetry only grows | T1.9 |
| A1.13 | 1 | engine | Velocities add | T1.10 |
| A1.14 | 1 | simulation | A scene states its number of axes | S1.1 |
| A1.15 | 1 | simulation | A watch names its axis | S1.2 |
| A1.16 | 1 | simulation | Every step checks every axis | S1.3 |
| A1.17 | 1 | simulation | An event's window holds every axis | S1.4 |
| A1.18 | 1 | simulation | A vector reads axis by axis | S1.5 |
| A1.19 | 1 | simulation | Relative motion is read from the engine | S1.6 |
| A2.1 | 2 | engine | Mass is conserved (spec A9) | A9 |
| A2.2 | 2 | engine | Mass is inertia, a surely positive number of kilograms | T2.1 |
| A2.3 | 2 | engine | The second law, F = ma | T2.2 |
| A2.4 | 2 | engine | Forces add as vectors | T2.3 |
| A2.5 | 2 | engine | A force acts for one step | T2.4 |
| A2.6 | 2 | engine | The first law | T2.5 |
| A2.7 | 2 | engine | Weight is mass times the field | T2.6 |
| A2.8 | 2 | engine | Acceleration comes from the net force | T2.7 |
| A2.9 | 2 | engine | Forces come from outside | T2.8 |
| A2.10 | 2 | engine | The frame is inertial | T2.9 |
| A2.11 | 2 | simulation | A body with a mass is moved by its forces | S2.1 |
| A2.12 | 2 | simulation | A force lasts until it is changed | S2.2 |
| A2.13 | 2 | simulation | The calculator follows a = F / m | S2.3 |
| A2.14 | 2 | simulation | One uniform field per scene | S2.4 |
| A2.15 | 2 | simulation | A push between two bodies is a pair | S2.5 |
| A2.16 | 2 | simulation | A mass is chosen before a run | S2.6 |
| A2.17 | 2 | simulation | A mass needs vectors | S2.7 |
| A2.18 | 2 | simulation | The third law: every interaction is a pair | - |
| A2.19 | 2 | simulation | The third law may be turned off | - |
| A2.20 | 2 | simulation | A frame that accelerates is read from the scene's own | - |
| A3.1 | 3 | engine | The dot product | T3.1 |
| A3.2 | 3 | engine | Work is force dot displacement | T3.2 |
| A3.3 | 3 | engine | Kinetic energy is half m v dot v | T3.3 |
| A3.4 | 3 | engine | A uniform field's potential energy | T3.4 |
| A3.5 | 3 | engine | Energy is a diagnostic of the motion | T3.5 |
| A3.6 | 3 | engine | Power is force dot velocity | T3.6 |
| A3.7 | 3 | engine | Joules and watts | T3.7 |
| A3.8 | 3 | simulation | Potential energy is zero at the scene's origin | S3.1 |
| A3.9 | 3 | simulation | Energy is read after each step, and nothing in a step uses it | S3.2 |
| A3.10 | 3 | simulation | Work is counted stretch by stretch | S3.3 |
| A3.11 | 3 | simulation | A velocity set by hand is no work | S3.4 |
| A4.1 | 4 | engine | Momentum is mass times velocity | T4.1 |
| A4.2 | 4 | engine | An impulse is the change of momentum | T4.2 |
| A4.3 | 4 | engine | An isolated system keeps its momentum | T4.3 |
| A4.4 | 4 | engine | A radius says only whether two bodies touch | T4.4 |
| A4.5 | 4 | engine | A collision is instant, along the line of centres | T4.5 |
| A4.6 | 4 | engine | An elastic collision keeps kinetic energy | T4.6 |
| A4.7 | 4 | engine | Bodies that stick lose kinetic energy | T4.7 |
| A4.8 | 4 | simulation | Radii and collisions are chosen before a run | S4.1 |
| A4.9 | 4 | simulation | Contacts are resolved at the end of a step | S4.2 |
| A4.10 | 4 | simulation | Every contact is checked | S4.3 |
| A4.11 | 4 | simulation | A collision's velocity is no motion for a watch | S4.4 |
| A4.12 | 4 | simulation | A scene that does not collide lets bodies pass | S4.5 |
| A5.1 | 5 | engine | Forces act instantly at a distance (spec A5) | A5 |
| A5.2 | 5 | engine | G is a measured constant | T5.1 |
| A5.3 | 5 | engine | Gravitation is G m1 m2 over r squared | T5.2 |
| A5.4 | 5 | engine | A force is the negative gradient of its potential | T5.3 |
| A5.5 | 5 | engine | Three integrators, one of them known bad | T5.4 |
| A5.6 | 5 | engine | Truncation proven where it can be, estimated where it cannot | T5.5 |
| A5.7 | 5 | simulation | An integrator is chosen before a run | S5.1 |
| A5.8 | 5 | simulation | Gravitation between bodies is a field of the environment | S5.2 |
| A5.9 | 5 | simulation | Under gravitation there is no calculator | S5.3 |
| A5.10 | 5 | simulation | The system's momentum and energy are read instead | S5.4 |
| A5.11 | 5 | engine | Fields are properties of the environment, with members | — |
| A5.12 | 5 | engine | A field is formulated as a force or as a potential | — |
| A5.13 | 5 | engine | The laws a field keeps follow from its formulation and the metric | — |
| A5.14 | 5 | simulation | The metric is the scene's, chosen before a run | — |
| A5.15 | 5 | simulation | Fields are the environment's, with members, changed at any moment | — |
| A5.16 | 5 | simulation | The laws are checked, and a broken promise is flagged | — |
| A5.17 | 5 | simulation | A law undefined at a place is flagged, and the step refused | — |
| A5.18 | 5 | engine | Vector calculus by dual numbers | — |
| A5.19 | 5 | engine | A force law with a curl has no potential | — |
| A5.20 | 5 | engine | A flat scene is a plane through space | — |
| A5.21 | 5 | engine | A uniform field stands in for a planet's pull near its surface | — |
| A5.22 | 5 | simulation | A watched law warns at once | - |
| A5.23 | 5 | engine | A World carries its inputs' ranges to first order | - |
| A5.24 | 5 | engine | The second order carried, the third bounded over every place the run can be in | - |
| A5.25 | 5 | engine | Every rounding counted, carried in a box that turns with the motion | - |
| A5.26 | 5 | simulation | The scene's measured numbers are the World's inputs | - |
| A5.27 | 5 | simulation | A scene may stand on a planet, its real pull the background | - |
| A5.28 | 5 | simulation | A closed form follows a body in a planet's pull, its error bounded | - |
| A6.1 | 6 | engine | The units of turning | T6.1 |
| A6.2 | 6 | engine | A shape gives a moment of inertia | T6.2 |
| A6.3 | 6 | engine | A torque is r cross F | T6.3 |
| A6.4 | 6 | engine | Torque turns as force moves | T6.4 |
| A6.5 | 6 | engine | A rigid body turns in a plane | T6.5 |
| A6.6 | 6 | engine | A pull from far away acts where the mass is | T6.6 |
| A6.7 | 6 | engine | Angular momentum and rotational energy | T6.7 |
| A6.8 | 6 | engine | A pulled body turns by Verlet, its error estimated | T6.8 |
| A6.9 | 6 | simulation | A rigid body is a body with a mass and a shape, in a plane | S6.1 |
| A6.10 | 6 | simulation | Torques by name | S6.2 |
| A6.11 | 6 | simulation | The turning is checked every step | S6.3 |
| A6.12 | 6 | simulation | The turning is read | S6.4 |
| A6.13 | 6 | simulation | A frame that turns with a rigid body | - |
| A6.14 | 6 | engine | A rigid body passes a push across itself at once | - |
| A7.1 | 7 | engine | A shape has an outline | - |
| A7.2 | 7 | engine | The broad phase tries every pair | - |
| A7.3 | 7 | engine | The separating axis test | - |
| A7.4 | 7 | engine | A contact manifold: a normal, a depth and up to two points | - |
| A7.5 | 7 | engine | The impulse at a point changes linear and angular velocity | - |
| A7.6 | 7 | engine | Restitution, and a contact only pushes | - |
| A7.7 | 7 | engine | Sequential impulses, a fixed number of passes | - |
| A7.8 | 7 | engine | A static body never moves | - |
| A7.9 | 7 | engine | The ranges a contact carries | - |
| A7.10 | 7 | engine | The contact lag is declared | - |
| A7.11 | 7 | engine | The penetration is left as it is | - |
| A7.12 | 7 | simulation | A static body in a scene | - |
| A7.13 | 7 | simulation | Contact is a way bodies meet, chosen before a run | - |
| A7.14 | 7 | simulation | Restitution: the scene's, and a pair's own | - |
| A7.15 | 7 | simulation | Contacts are resolved after each step | - |
| A7.16 | 7 | simulation | Which contacts can be proven | - |
| A7.17 | 7 | simulation | Every contact is logged and checked | - |
| A7.18 | 7 | simulation | The laws contacts keep | - |
| A7.19 | 7 | simulation | A contact the step cannot resolve fails it | - |
| A7.20 | 7 | simulation | The lag's acceleration through the step | - |
| A7.21 | 7 | simulation | A rigid body moves as one, the limit of a finite speed of sound | - |
<<<<<<< HEAD
| A11.1 | 11 | engine | Charge is a property of a body | - |
| A11.2 | 11 | engine | The constants of electromagnetism are written once | - |
| A11.3 | 11 | engine | Coulomb's law | - |
| A11.4 | 11 | engine | Fields superpose | - |
| A11.5 | 11 | engine | A static E is the negative gradient of a potential | - |
| A11.6 | 11 | engine | The Lorentz force | - |
| A11.7 | 11 | engine | In a flat scene B lies across the plane | - |
| A11.8 | 11 | engine | Fields are those of the sources where they are now | - |
| A11.9 | 11 | engine | B from currents by Biot-Savart | - |
| A11.10 | 11 | engine | Functions with proven ranges | - |
| A11.11 | 11 | engine | A magnet is a point dipole | - |
| A11.12 | 11 | engine | Charges are stepped by Boris | - |
| A11.13 | 11 | engine | Magnetic forces between moving charges are no equal and opposite pair | - |
| A11.14 | 11 | engine | Charges are slow | - |
| A11.15 | 11 | simulation | Charges and sources are named and changed at any moment | - |
| A11.16 | 11 | simulation | The field layers are readings, and field lines are drawing | - |
| A11.17 | 11 | simulation | The laws the charges promise | - |
| A11.18 | 11 | simulation | A what if is flagged in every reading | - |
=======
| A9.1 | 9 | engine | Hooke's law | - |
| A9.2 | 9 | engine | A spring has no mass | - |
| A9.3 | 9 | engine | Damping is linear | - |
| A9.4 | 9 | engine | A drive comes from outside | - |
| A9.5 | 9 | engine | exp and log with proven ranges | - |
| A9.6 | 9 | engine | A linear oscillator's truncation is proven; any other spring run's is estimated | - |
| A9.7 | 9 | engine | A step past the stable limit is refused | - |
| A9.12 | 9 | engine | A contact spring pushes and cannot pull | - |
| A9.13 | 9 | engine | Masses that meet stick | - |
| A9.14 | 9 | engine | A rigid body is the limit of an elastic one | - |
| A9.15 | 9 | engine | Damping's regime is decided on ranges | - |
| A9.16 | 9 | engine | A chain's normal modes are its calculator | - |
| A9.23 | 9 | engine | The linear model is the small-amplitude limit | - |
>>>>>>> origin/main
| A11.19 | 11 | engine | Flux through a ring | - |
| A11.20 | 11 | engine | Faraday's law | - |
| A11.21 | 11 | engine | Lenz's law | - |
| A11.22 | 11 | engine | A ring's resistance and self-inductance | - |
| A11.23 | 11 | engine | Mutual inductance of coaxial rings | - |
| A11.24 | 11 | engine | A ring's exact step | - |
| A11.25 | 11 | engine | The induced electric field | - |
| A11.26 | 11 | engine | The quasi-static limit | - |
| A11.27 | 11 | engine | Joule heat is booked | - |
| A11.28 | 11 | engine | A circuit is a damped oscillator | - |
| A11.29 | 11 | engine | Eddy currents as rings | - |
| A11.30 | 11 | simulation | Induction in a scene | - |
| A11.31 | 11 | simulation | The induction's energy account | - |
| A11.32 | 11 | simulation | What ifs are flagged | - |
| A11.57 | 11 | engine | Light at a flat boundary is a closed form | - |
| A11.58 | 11 | engine | Complex numbers carry a range on each part | - |
| A11.59 | 11 | engine | Rays run straight, refract by Snell's law and split by Fresnel's weights | - |
| A11.60 | 11 | engine | The ray model holds where the Fresnel number is large | - |
| A11.61 | 11 | engine | Rays in graded air follow the ray equation | - |
| A11.62 | 11 | engine | An index follows its material's dispersion formula within its fitted range | - |
| A11.67 | 11 | engine | Inverse functions are enclosed through the forward ones | - |
| A11.68 | 11 | engine | A stack of layers is exact for one plane wave | - |
| A11.69 | 11 | engine | Light that interferes is coherent and monochromatic | - |
| A11.70 | 11 | engine | Diffraction is computed by the scalar theory | - |
| A11.71 | 11 | engine | Matter's index is positive; a negative index is a what-if | - |
| A11.72 | 11 | engine | Lenses and mirrors in the paraxial limit | - |
| A11.73 | 11 | engine | A drop and a prism turn rays by Snell's law at each face | - |
| A11.74 | 11 | engine | Air scatters as independent dipoles far smaller than the wavelength | - |
| A11.75 | 11 | engine | Polarization is Jones's vector | - |
| A11.76 | 11 | engine | Guides keep light by total reflection or by conducting walls | - |
| A11.77 | 11 | simulation | Light leaves at time zero; its paths stand and its front moves at c/n | - |
| A11.78 | 11 | simulation | A medium is a dataset's or a typed index labelled chosen | - |
| A11.79 | 11 | simulation | Elements on a table do not overlap | - |
| A11.80 | 11 | simulation | Air over a hot road is layered, linear in temperature, dry | - |
| A12.1 | 12 | engine | Temperature is the mean kinetic energy per axis | - |
| A12.2 | 12 | engine | Pressure is momentum delivered to a wall | - |
| A12.3 | 12 | engine | Smooth hard discs and spheres | - |
| A12.4 | 12 | engine | Events in time order, each decided on its ranges | - |
| A12.5 | 12 | engine | A place is proven until its first undecided event | - |
| A12.6 | 12 | engine | An average over a run is a statistic | - |
| A12.7 | 12 | engine | A statistical verdict at 3 and 5 sigma | - |
| A12.8 | 12 | engine | The chi-squared test | - |
| A12.9 | 12 | engine | Equal a-priori probability and molecular chaos | - |
| A12.11 | 12 | engine | The kelvin and an exact Boltzmann constant | - |
| A12.14 | 12 | engine | Neighbours by a grid of cells | - |
| A12.17 | 12 | engine | A thermal wall re-emits at its temperature | - |
| A12.18 | 12 | engine | The engine draws nothing at random | - |
| A12.19 | 12 | engine | Equations of state and kinetic formulas are estimates | - |
| A12.27 | 12 | engine | Binary64 past the horizon of proof | - |
| A12.31 | 12 | engine | A wall that keeps the speed (a universe bent) | - |
| A12.32 | 12 | engine | Restitution in a gas (a universe bent) | - |
| A12.33 | 12 | engine | The box the centres reach | - |
| A12.61 | 12 | engine | Exponentials and logarithms with proven ranges | - |
| A12.62 | 12 | engine | A Monte Carlo average is a statistic | - |
| A12.63 | 12 | engine | The Ising lattice | - |
| A12.64 | 12 | engine | Sampling at a temperature | - |
| A12.65 | 12 | engine | The exact results a run is set against | - |
| A12.66 | 12 | simulation | Statistical systems on the scene's clock | - |
| A12.67 | 12 | simulation | Every random number from a recorded seed | - |
| A12.68 | 12 | simulation | A change starts a new stretch | - |
| A12.69 | 12 | simulation | A sweep stands for a stretch of time | - |
| A12.70 | 12 | simulation | Readings say proven or statistical | - |
| A12.71 | 12 | engine | Quasi-static processes of an ideal gas | - |
| A12.72 | 12 | engine | A cycle and its efficiency | - |
| A12.73 | 12 | engine | Molecules, a moving piston and a bath | - |
| A12.74 | 12 | engine | A gas of one axis is ideal; across it, molecules that never meet | - |
| A12.75 | 12 | simulation | A heat engine on the scene's clock | - |
| A12.76 | 12 | simulation | An engine's efficiency is a statistic of its turns | - |
| A12.77 | 12 | engine | Counted systems visit every arrangement equally often | - |
| A12.78 | 12 | engine | Kac's ring is deterministic and reversible | - |
| A12.79 | 12 | simulation | A counted system on the scene's clock | - |
| A12.80 | 12 | engine | Van der Waals's fluid | - |
| A12.81 | 12 | engine | Maxwell's equal areas, by bisection on proven brackets | - |
| A12.82 | 12 | simulation | A fluid on the scene's clock | - |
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
| A13.14 | 13 | simulation | No rigid body in a relativistic scene yet | - |
| A13.15 | 13 | simulation | No force at a distance in a relativistic scene yet | - |
| A13.16 | 13 | simulation | Gravitation stays Newton's, outside a relativistic scene | - |
| A13.18 | 13 | engine | A flash of light moves at c | - |
| A13.19 | 13 | simulation | Newton's or Einstein's mechanics, chosen before a run | - |
| A13.20 | 13 | simulation | The scene's clock is its frame's; each body keeps its own | - |
| A13.21 | 13 | simulation | An event is read in any inertial frame | - |
| A13.22 | 13 | simulation | A pair's order is kept in every frame when it is surely timelike | - |
| A13.25 | 13 | simulation | A what-if speed of light | - |
| A13.27 | 13 | simulation | A body without a mass keeps a given proper acceleration | - |
<<<<<<< HEAD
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
| A13.14 | 13 | simulation | No rigid body in a relativistic scene yet | - |
| A13.15 | 13 | simulation | No force at a distance in a relativistic scene yet | - |
| A13.16 | 13 | simulation | Gravitation stays Newton's, outside a relativistic scene | - |
| A13.18 | 13 | engine | A flash of light moves at c | - |
| A13.19 | 13 | simulation | Newton's or Einstein's mechanics, chosen before a run | - |
| A13.20 | 13 | simulation | The scene's clock is its frame's; each body keeps its own | - |
| A13.21 | 13 | simulation | An event is read in any inertial frame | - |
| A13.22 | 13 | simulation | A pair's order is kept in every frame when it is surely timelike | - |
| A13.25 | 13 | simulation | A what-if speed of light | - |
| A13.27 | 13 | simulation | A body without a mass keeps a given proper acceleration | - |
<<<<<<< HEAD
=======
| A2.20 | 2 | simulation | A frame that accelerates is read from the scene's own | - |
>>>>>>> origin/main
| A3.1 | 3 | engine | The dot product | T3.1 |
| A3.2 | 3 | engine | Work is force dot displacement | T3.2 |
| A3.3 | 3 | engine | Kinetic energy is half m v dot v | T3.3 |
| A3.4 | 3 | engine | A uniform field's potential energy | T3.4 |
| A3.5 | 3 | engine | Energy is a diagnostic of the motion | T3.5 |
| A3.6 | 3 | engine | Power is force dot velocity | T3.6 |
| A3.7 | 3 | engine | Joules and watts | T3.7 |
| A3.8 | 3 | simulation | Potential energy is zero at the scene's origin | S3.1 |
| A3.9 | 3 | simulation | Energy is read after each step, and nothing in a step uses it | S3.2 |
| A3.10 | 3 | simulation | Work is counted stretch by stretch | S3.3 |
| A3.11 | 3 | simulation | A velocity set by hand is no work | S3.4 |
| A4.1 | 4 | engine | Momentum is mass times velocity | T4.1 |
| A4.2 | 4 | engine | An impulse is the change of momentum | T4.2 |
| A4.3 | 4 | engine | An isolated system keeps its momentum | T4.3 |
| A4.4 | 4 | engine | A radius says only whether two bodies touch | T4.4 |
| A4.5 | 4 | engine | A collision is instant, along the line of centres | T4.5 |
| A4.6 | 4 | engine | An elastic collision keeps kinetic energy | T4.6 |
| A4.7 | 4 | engine | Bodies that stick lose kinetic energy | T4.7 |
| A4.8 | 4 | simulation | Radii and collisions are chosen before a run | S4.1 |
| A4.9 | 4 | simulation | Contacts are resolved at the end of a step | S4.2 |
| A4.10 | 4 | simulation | Every contact is checked | S4.3 |
| A4.11 | 4 | simulation | A collision's velocity is no motion for a watch | S4.4 |
| A4.12 | 4 | simulation | A scene that does not collide lets bodies pass | S4.5 |
| A5.1 | 5 | engine | Forces act instantly at a distance (spec A5) | A5 |
| A5.2 | 5 | engine | G is a measured constant | T5.1 |
| A5.3 | 5 | engine | Gravitation is G m1 m2 over r squared | T5.2 |
| A5.4 | 5 | engine | A force is the negative gradient of its potential | T5.3 |
| A5.5 | 5 | engine | Three integrators, one of them known bad | T5.4 |
| A5.6 | 5 | engine | Truncation proven where it can be, estimated where it cannot | T5.5 |
| A5.7 | 5 | simulation | An integrator is chosen before a run | S5.1 |
| A5.8 | 5 | simulation | Gravitation between bodies is a field of the environment | S5.2 |
| A5.9 | 5 | simulation | Under gravitation there is no calculator | S5.3 |
| A5.10 | 5 | simulation | The system's momentum and energy are read instead | S5.4 |
| A5.11 | 5 | engine | Fields are properties of the environment, with members | — |
| A5.12 | 5 | engine | A field is formulated as a force or as a potential | — |
| A5.13 | 5 | engine | The laws a field keeps follow from its formulation and the metric | — |
| A5.14 | 5 | simulation | The metric is the scene's, chosen before a run | — |
| A5.15 | 5 | simulation | Fields are the environment's, with members, changed at any moment | — |
| A5.16 | 5 | simulation | The laws are checked, and a broken promise is flagged | — |
| A5.17 | 5 | simulation | A law undefined at a place is flagged, and the step refused | — |
| A5.18 | 5 | engine | Vector calculus by dual numbers | — |
| A5.19 | 5 | engine | A force law with a curl has no potential | — |
| A5.20 | 5 | engine | A flat scene is a plane through space | — |
| A5.21 | 5 | engine | A uniform field stands in for a planet's pull near its surface | — |
| A5.22 | 5 | simulation | A watched law warns at once | - |
| A5.23 | 5 | engine | A World carries its inputs' ranges to first order | - |
| A5.24 | 5 | engine | The second order carried, the third bounded over every place the run can be in | - |
| A5.25 | 5 | engine | Every rounding counted, carried in a box that turns with the motion | - |
| A5.26 | 5 | simulation | The scene's measured numbers are the World's inputs | - |
| A5.27 | 5 | simulation | A scene may stand on a planet, its real pull the background | - |
| A5.28 | 5 | simulation | A closed form follows a body in a planet's pull, its error bounded | - |
| A6.1 | 6 | engine | The units of turning | T6.1 |
| A6.2 | 6 | engine | A shape gives a moment of inertia | T6.2 |
| A6.3 | 6 | engine | A torque is r cross F | T6.3 |
| A6.4 | 6 | engine | Torque turns as force moves | T6.4 |
| A6.5 | 6 | engine | A rigid body turns in a plane | T6.5 |
| A6.6 | 6 | engine | A pull from far away acts where the mass is | T6.6 |
| A6.7 | 6 | engine | Angular momentum and rotational energy | T6.7 |
| A6.8 | 6 | engine | A pulled body turns by Verlet, its error estimated | T6.8 |
| A6.9 | 6 | simulation | A rigid body is a body with a mass and a shape, in a plane | S6.1 |
| A6.10 | 6 | simulation | Torques by name | S6.2 |
| A6.11 | 6 | simulation | The turning is checked every step | S6.3 |
| A6.12 | 6 | simulation | The turning is read | S6.4 |
| A6.13 | 6 | simulation | A frame that turns with a rigid body | - |
| A7.1 | 7 | engine | A shape has an outline | - |
| A7.2 | 7 | engine | The broad phase tries every pair | - |
| A7.3 | 7 | engine | The separating axis test | - |
| A7.4 | 7 | engine | A contact manifold: a normal, a depth and up to two points | - |
| A7.5 | 7 | engine | The impulse at a point changes linear and angular velocity | - |
| A7.6 | 7 | engine | Restitution, and a contact only pushes | - |
| A7.7 | 7 | engine | Sequential impulses, a fixed number of passes | - |
| A7.8 | 7 | engine | A static body never moves | - |
| A7.9 | 7 | engine | The ranges a contact carries | - |
| A7.10 | 7 | engine | The contact lag is declared | - |
| A7.11 | 7 | engine | The penetration is left as it is | - |
| A7.12 | 7 | simulation | A static body in a scene | - |
| A7.13 | 7 | simulation | Contact is a way bodies meet, chosen before a run | - |
| A7.14 | 7 | simulation | Restitution: the scene's, and a pair's own | - |
| A7.15 | 7 | simulation | Contacts are resolved after each step | - |
| A7.16 | 7 | simulation | Which contacts can be proven | - |
| A7.17 | 7 | simulation | Every contact is logged and checked | - |
| A7.18 | 7 | simulation | The laws contacts keep | - |
| A7.19 | 7 | simulation | A contact the step cannot resolve fails it | - |
| A7.20 | 7 | simulation | The lag's acceleration through the step | - |
<<<<<<< HEAD
| A7.21 | 7 | simulation | A rigid body moves as one | - |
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
| A13.14 | 13 | simulation | No rigid body in a relativistic scene yet | - |
| A13.15 | 13 | simulation | No force at a distance in a relativistic scene yet | - |
| A13.16 | 13 | simulation | Gravitation stays Newton's, outside a relativistic scene | - |
| A13.18 | 13 | engine | A flash of light moves at c | - |
| A13.19 | 13 | simulation | Newton's or Einstein's mechanics, chosen before a run | - |
| A13.20 | 13 | simulation | The scene's clock is its frame's; each body keeps its own | - |
| A13.21 | 13 | simulation | An event is read in any inertial frame | - |
| A13.22 | 13 | simulation | A pair's order is kept in every frame when it is surely timelike | - |
| A13.25 | 13 | simulation | A what-if speed of light | - |
| A13.27 | 13 | simulation | A body without a mass keeps a given proper acceleration | - |
=======
| A7.21 | 7 | simulation | A rigid body moves as one, the limit of a finite speed of sound | - |
| A11.19 | 11 | engine | Flux through a ring | - |
| A11.20 | 11 | engine | Faraday's law | - |
| A11.21 | 11 | engine | Lenz's law | - |
| A11.22 | 11 | engine | A ring's resistance and self-inductance | - |
| A11.23 | 11 | engine | Mutual inductance of coaxial rings | - |
| A11.24 | 11 | engine | A ring's exact step | - |
| A11.25 | 11 | engine | The induced electric field | - |
| A11.26 | 11 | engine | The quasi-static limit | - |
| A11.27 | 11 | engine | Joule heat is booked | - |
| A11.28 | 11 | engine | A circuit is a damped oscillator | - |
| A11.29 | 11 | engine | Eddy currents as rings | - |
| A12.1 | 12 | engine | Temperature is the mean kinetic energy per axis | - |
| A12.2 | 12 | engine | Pressure is momentum delivered to a wall | - |
| A12.3 | 12 | engine | Smooth hard discs and spheres | - |
| A12.4 | 12 | engine | Events in time order, each decided on its ranges | - |
| A12.5 | 12 | engine | A place is proven until its first undecided event | - |
| A12.6 | 12 | engine | An average over a run is a statistic | - |
| A12.7 | 12 | engine | A statistical verdict at 3 and 5 sigma | - |
| A12.8 | 12 | engine | The chi-squared test | - |
| A12.9 | 12 | engine | Equal a-priori probability and molecular chaos | - |
| A12.11 | 12 | engine | The kelvin and an exact Boltzmann constant | - |
| A12.14 | 12 | engine | Neighbours by a grid of cells | - |
| A12.17 | 12 | engine | A thermal wall re-emits at its temperature | - |
| A12.18 | 12 | engine | The engine draws nothing at random | - |
| A12.19 | 12 | engine | Equations of state and kinetic formulas are estimates | - |
| A12.27 | 12 | engine | Binary64 past the horizon of proof | - |
| A12.31 | 12 | engine | A wall that keeps the speed (a universe bent) | - |
| A12.32 | 12 | engine | Restitution in a gas (a universe bent) | - |
| A12.33 | 12 | engine | The box the centres reach | - |
| A12.61 | 12 | engine | Exponentials and logarithms with proven ranges | - |
| A12.62 | 12 | engine | A Monte Carlo average is a statistic | - |
| A12.63 | 12 | engine | The Ising lattice | - |
| A12.64 | 12 | engine | Sampling at a temperature | - |
| A12.65 | 12 | engine | The exact results a run is set against | - |
| A12.66 | 12 | simulation | Statistical systems on the scene's clock | - |
| A12.67 | 12 | simulation | Every random number from a recorded seed | - |
| A12.68 | 12 | simulation | A change starts a new stretch | - |
| A12.69 | 12 | simulation | A sweep stands for a stretch of time | - |
| A12.70 | 12 | simulation | Readings say proven or statistical | - |
| A12.71 | 12 | engine | Quasi-static processes of an ideal gas | - |
| A12.72 | 12 | engine | A cycle and its efficiency | - |
| A12.73 | 12 | engine | Molecules, a moving piston and a bath | - |
| A12.74 | 12 | engine | A gas of one axis is ideal; across it, molecules that never meet | - |
| A12.75 | 12 | simulation | A heat engine on the scene's clock | - |
| A12.76 | 12 | simulation | An engine's efficiency is a statistic of its turns | - |
| A12.77 | 12 | engine | Counted systems visit every arrangement equally often | - |
| A12.78 | 12 | engine | Kac's ring is deterministic and reversible | - |
| A12.79 | 12 | simulation | A counted system on the scene's clock | - |
>>>>>>> origin/main
=======
| A12.80 | 12 | engine | Van der Waals's fluid | - |
| A12.81 | 12 | engine | Maxwell's equal areas, by bisection on proven brackets | - |
| A12.82 | 12 | simulation | A fluid on the scene's clock | - |
>>>>>>> origin/main
