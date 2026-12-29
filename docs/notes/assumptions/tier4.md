# Assumptions of Tier 4

The assumptions the registries hold for this tier, engine and simulation, written by `tools/assumptions_table.py` from the registries (`simulation/epistemic/registry.py`). Do not edit by hand.

| Id | Tier | Layer | Title | Former id |
|---|---|---|---|---|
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
| A4.13 | 4 | engine | A body sheds mass in parcels, each leaving at the exhaust velocity | - |
| A4.14 | 4 | engine | A stage drops at one place and one velocity | - |
| A4.15 | 4 | simulation | A rocket's mass changes during a run, by its engine alone | - |
| A4.16 | 4 | simulation | The collision law: the vector momentum is kept | - |
