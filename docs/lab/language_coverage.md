# The scene language's coverage of the presets, 2026-12-02

567 presets: 137 whole, 173 partly, 237 does not check, 20 no program.

## By tier

| tier | whole | partly | does not check | no program |
| --- | --- | --- | --- | --- |
| 0 | 29 | 0 | 0 | 0 |
| 1 | 40 | 0 | 0 | 0 |
| 2 | 5 | 6 | 15 | 0 |
| 3 | 9 | 5 | 8 | 0 |
| 4 | 0 | 6 | 27 | 0 |
| 5 | 0 | 14 | 50 | 0 |
| 6 | 0 | 5 | 11 | 2 |
| 7 | 0 | 0 | 19 | 3 |
| 8 | 0 | 0 | 17 | 6 |
| 9 | 0 | 19 | 4 | 4 |
| 10 | 0 | 11 | 0 | 0 |
| 11a | 0 | 2 | 21 | 0 |
| 11b | 0 | 6 | 0 | 0 |
| 11c | 0 | 11 | 1 | 1 |
| 11d | 0 | 0 | 23 | 0 |
| 12 | 0 | 52 | 0 | 0 |
| 13a | 0 | 22 | 0 | 3 |
| 13b | 0 | 1 | 15 | 1 |
| 14a | 5 | 2 | 0 | 0 |
| 14b | 17 | 0 | 0 | 0 |
| 14c | 0 | 4 | 0 | 0 |
| 14d | 0 | 0 | 4 | 0 |
| 14e | 9 | 0 | 0 | 0 |
| 15a | 0 | 0 | 2 | 0 |
| 15b | 0 | 0 | 2 | 0 |
| 15c | 0 | 0 | 2 | 0 |
| 15d | 0 | 0 | 3 | 0 |
| 16a | 5 | 0 | 0 | 0 |
| 16b | 3 | 0 | 0 | 0 |
| 16c | 2 | 0 | 0 | 0 |
| 17a | 0 | 1 | 0 | 0 |
| 17b | 5 | 0 | 0 | 0 |
| 17c | 5 | 2 | 0 | 0 |
| 17d | 0 | 0 | 6 | 0 |
| 18a | 0 | 4 | 3 | 0 |
| 18c | 0 | 0 | 2 | 0 |
| 18d | 0 | 0 | 2 | 0 |
| 19 | 3 | 0 | 0 | 0 |

## The calls the language cannot say yet, by the presets that make them

- `add_spring`: 17
- `add_gas`: 16
- `add_flow`: 16
- `add_optical_table`: 14
- `add_ray`: 12
- `add_spin_lattice`: 12
- `set_surface`: 11
- `set_friction`: 11
- `set_force_pair`: 11
- `set_system_integrator`: 11
- `add_lagrangian_system`: 11
- `add_wave_bench`: 9
- `schedule_force_pair`: 9
- `set_gas_snapshots`: 8
- `add_uniform_magnetic_field`: 8
- `add_static_body`: 7
- `add_brownian_grains`: 7
- `add_field_grid`: 7
- `add_probe`: 7
- `watch_arrival`: 7

## The most common errors

- 59 x E221: collisions is no construct of the language
- 58 x E221: gravitation is no construct of the language
- 29 x E221: force is no construct of the language
- 23 x E501: 11day is no tier of the ladder.
- 14 x E222: a body has no property shape
- 14 x E222: a body has no property charge
- 14 x E221: relativity is no construct of the language
- 7 x E221: electrostatics is no construct of the language
- 6 x E501: 17day is no tier of the ladder.
- 4 x E501: 14day is no tier of the ladder.
- 4 x E604: the program has no stop, so its run would go on to the run's limit of 2 000 000 steps (A0.33).
- 3 x E501: 15day is no tier of the ladder.
- 2 x E501: 18day is no tier of the ladder.
