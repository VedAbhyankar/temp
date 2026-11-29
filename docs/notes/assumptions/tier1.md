# Assumptions of Tier 1

The assumptions the registries hold for this tier, engine and simulation, written by `tools/assumptions_table.py` from the registries (`simulation/registry.py`). Do not edit by hand.

| Id | Tier | Layer | Title | Former id |
|---|---|---|---|---|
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
| A1.14 | 1 | engine | A scene states its number of axes | S1.1 |
| A1.15 | 1 | simulation | A watch names its axis | S1.2 |
| A1.16 | 1 | simulation | Every step checks every axis | S1.3 |
| A1.17 | 1 | simulation | An event's window holds every axis | S1.4 |
| A1.18 | 1 | simulation | A vector reads axis by axis | S1.5 |
| A1.19 | 1 | simulation | Relative motion is read from the engine | S1.6 |
| A1.20 | 1 | engine | A path is prescribed in closed form | - |
| A1.21 | 1 | engine | The tangent needs a moving body | - |
| A1.22 | 1 | engine | The normal needs a turning path | - |
| A1.23 | 1 | engine | The polar split is taken in a plane, away from the pole | - |
| A1.24 | 1 | engine | Finite differences declare their truncation | - |
| A1.25 | 1 | simulation | A prescribed path is read at the scene's clock | - |
| A1.26 | 1 | engine | A vector's length is Euclid's norm | - |
| A1.27 | 1 | engine | Coordinate frames are right-handed | - |
| A1.28 | 1 | engine | A direction needs a vector surely away from zero | - |
| A1.29 | 1 | engine | A matrix is a rectangle of quantities of one dimension | - |
| A1.30 | 1 | engine | A determinant is taken of a square matrix | - |
| A1.31 | 1 | engine | A symmetric matrix is factored only where its pivots are surely positive | - |
| A1.32 | 1 | engine | A polygon of kicks stands for a circle to its model error | - |
