# The scene language's coverage of the presets, 2026-11-29

558 presets: 186 whole, 288 partly, 59 outside the Scene, 4 does not compile, 21 writer fails, 0 timeout.

## By tier

| tier | whole | partly | outside the Scene | does not compile | writer fails | timeout |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 17 | 5 | 0 | 0 | 0 | 0 |
| 1 | 23 | 15 | 0 | 0 | 0 | 0 |
| 2 | 16 | 9 | 0 | 1 | 0 | 0 |
| 3 | 16 | 6 | 0 | 0 | 0 | 0 |
| 4 | 23 | 9 | 0 | 1 | 0 | 0 |
| 5 | 43 | 20 | 0 | 0 | 1 | 0 |
| 6 | 2 | 14 | 0 | 0 | 2 | 0 |
| 7 | 14 | 5 | 0 | 0 | 3 | 0 |
| 8 | 0 | 17 | 0 | 0 | 6 | 0 |
| 9 | 0 | 23 | 0 | 0 | 4 | 0 |
| 10 | 0 | 11 | 0 | 0 | 0 | 0 |
| 11a | 3 | 18 | 0 | 2 | 0 | 0 |
| 11b | 0 | 6 | 0 | 0 | 0 | 0 |
| 11c | 1 | 11 | 0 | 0 | 1 | 0 |
| 11d | 0 | 23 | 0 | 0 | 0 | 0 |
| 12 | 0 | 52 | 0 | 0 | 0 | 0 |
| 13a | 0 | 22 | 0 | 0 | 3 | 0 |
| 13b | 7 | 9 | 0 | 0 | 1 | 0 |
| 14a | 0 | 2 | 5 | 0 | 0 | 0 |
| 14b | 0 | 0 | 17 | 0 | 0 | 0 |
| 14c | 0 | 4 | 0 | 0 | 0 | 0 |
| 14d | 0 | 0 | 4 | 0 | 0 | 0 |
| 14e | 0 | 0 | 9 | 0 | 0 | 0 |
| 15a | 2 | 0 | 0 | 0 | 0 | 0 |
| 15b | 2 | 0 | 0 | 0 | 0 | 0 |
| 15c | 2 | 0 | 0 | 0 | 0 | 0 |
| 15d | 3 | 0 | 0 | 0 | 0 | 0 |
| 16a | 0 | 0 | 5 | 0 | 0 | 0 |
| 16b | 0 | 0 | 3 | 0 | 0 | 0 |
| 16c | 0 | 0 | 2 | 0 | 0 | 0 |
| 17a | 0 | 1 | 0 | 0 | 0 | 0 |
| 17b | 0 | 0 | 5 | 0 | 0 | 0 |
| 17c | 5 | 2 | 0 | 0 | 0 | 0 |
| 17d | 0 | 0 | 6 | 0 | 0 | 0 |
| 18a | 3 | 4 | 0 | 0 | 0 | 0 |
| 18c | 2 | 0 | 0 | 0 | 0 | 0 |
| 18d | 2 | 0 | 0 | 0 | 0 | 0 |
| 19 | 0 | 0 | 3 | 0 | 0 | 0 |

## The calls the language cannot say yet, by the presets that make them

- `add_spring`: 17
- `add_gas`: 16
- `add_flow`: 16
- `add_optical_table`: 14
- `add_path`: 14
- `add_ray`: 12
- `add_spin_lattice`: 12
- `set_friction`: 11
- `set_surface`: 11
- `set_force_pair`: 11
- `set_system_integrator`: 11
- `add_lagrangian_system`: 11
- `add_wave_bench`: 9
- `schedule_force_pair`: 9
- `set_gas_snapshots`: 8
- `add_uniform_magnetic_field`: 8
- `add_static_body`: 7
- `add_brownian_grains`: 7
- `add_probe`: 7
- `add_field_grid`: 7

## The most common errors

- 38 x placeholder: a body at rest; the preset's physics is in its build
- 21 x placeholder: a body at rest; the preset's physics is in evidence
- 5 x ValueError: the writer has no shape Ball yet
- 2 x KeyError: 'obj1'
- 2 x TypeError: float() argument must be a string or a real number, not 'method'
- 1 x ValueError: the channel's step is stable only up to h^2 / (4 nu) = 0.0078125 s (A1
- 1 x LanguageError: DIRECTIONAL_INERTIA:7:1: the engine refuses this line: a mass tensor m
- 1 x ValueError: the current's Courant number |u| dt / dx must be at most 1 (A13a.1.1),
- 1 x LanguageError: <program>:5:20: a statement ends at its line; 'that' follows.
  Remove
- 1 x LanguageError: <program>:4:16: a statement ends at its line; '1' follows.
  Remove th
- 1 x LanguageError: MASS_SPECTROMETER:12:1: the engine refuses this line: 1.43996e-09 ± 4.
- 1 x KeyError: 4374444864
- 1 x LanguageError: <program>:3:18: a statement ends at its line; 'sign' follows.
  Remove
- 1 x LanguageError: OPPOSITE_CURVES:12:1: the engine refuses this line: 1.43996e-09 ± 4.6e
- 1 x LanguageError: PASSING_THROUGH:6:1: collisions None is not built.
  Write collisions 
