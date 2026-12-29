# Assumptions of Tier 5

The assumptions the registries hold for this tier, engine and simulation, written by `tools/assumptions_table.py` from the registries (`simulation/epistemic/registry.py`). Do not edit by hand.

| Id | Tier | Layer | Title | Former id |
|---|---|---|---|---|
| A5.1 | 5 | engine | Gravitation acts instantly at a distance (spec A5) | A5 |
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
| A5.29 | 5 | engine | A long run is one nominal run in floats, its truncation estimated by halving the step | - |
| A5.30 | 5 | simulation | A planet may turn, when the scene makes it turn | - |
| A5.31 | 5 | simulation | Halley's comet as Clairaut made it: one element chosen to meet the return before | - |
| A5.32 | 5 | engine | A step turns the motion by strictly less than half the radius of its expansion in h | - |
| A5.41 | 5 | engine | The tide is the difference of two pulls, its leading term bounded | - |
| A5.42 | 5 | engine | The equilibrium tide: the sea stands level on the tidal potential at every moment | - |
| A5.43 | 5 | engine | A pull is given by its G M where G M is what is measured | - |
| A5.44 | 5 | simulation | A phase patch is carried by its body's springs alone, along one axis | - |
| A5.45 | 5 | engine | A centred planet may turn, and its frame is read by the change of frame | - |
| A5.46 | 5 | engine | A centred planet's field may hold its oblateness to degree 2 | - |
| A5.47 | 5 | engine | A body's pull from a body with a radius is the point mass's only outside its surface | - |
| A5.48 | 5 | engine | A body's gravitational mass is its inertial mass | - |
| A5.51 | 5 | simulation | A body's orbit about another is read as the two bodies alone, bound by its energy's sign | - |
