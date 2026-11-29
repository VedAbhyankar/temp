# Assumptions of Tier 0

The assumptions the registries hold for this tier, engine and simulation, written by `tools/assumptions_table.py` from the registries (`simulation/registry.py`). Do not edit by hand.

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
| A0.26 | 0 | simulation | Scheduled changes add to the acceleration and land on a step | S0.5 |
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
| A0.42 | 0 | engine | Temperature is a base dimension, in kelvins | - |
| A0.43 | 0 | simulation | A scene's universe: an assumption bent is bent where it is enforced | - |
| A0.44 | 0 | engine | A register keeps a set count of binary places | - |
| A0.45 | 0 | engine | A velocity may be given by place: the rate law v = k x | - |
| A0.46 | 0 | simulation | A clock register counts whole ticks | - |
| A0.47 | 0 | simulation | A body on a rate law moves by its law alone | - |
| A0.48 | 0 | engine | A bare number leaves a quantity only when exact | - |
| A0.49 | 0 | engine | One named check for every refusal, on one thread | - |
