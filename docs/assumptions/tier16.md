# Assumptions of Tier 16

The assumptions the registries hold for this tier, engine and simulation, written by `tools/assumptions_table.py` from the registries (`simulation/registry.py`). Do not edit by hand.

| Id | Tier | Layer | Title | Former id |
|---|---|---|---|---|
| A16a.1 | 16a | engine | The leapfrog step is stable: (c dt/dx)^2 + (omega_C dt/2)^2 <= 1 | - |
| A16a.2 | 16a | engine | The field is a complex solution of the free Klein-Gordon equation, a packet of positive frequency | - |
| A16a.3 | 16a | engine | The Dirac packet is resolved by the periodic grid's Nyquist wavenumber | - |
| A16a.4 | 16a | engine | The step is sharp in one space dimension, and the incident wave has positive energy above the Klein threshold | - |
