# The scene language's coverage of the presets, 2026-11-15

545 presets: 62 whole, 176 partly, 30 does not compile, 277 writer fails, 0 timeout.

## By tier

| tier | whole | partly | does not compile | writer fails | timeout |
| --- | --- | --- | --- | --- | --- |
| 0 | 0 | 1 | 0 | 21 | 0 |
| 1 | 5 | 21 | 1 | 11 | 0 |
| 2 | 6 | 4 | 0 | 16 | 0 |
| 3 | 9 | 4 | 0 | 9 | 0 |
| 4 | 10 | 6 | 7 | 10 | 0 |
| 5 | 24 | 26 | 9 | 5 | 0 |
| 6 | 0 | 14 | 0 | 4 | 0 |
| 7 | 8 | 8 | 3 | 3 | 0 |
| 8 | 0 | 12 | 7 | 4 | 0 |
| 9 | 0 | 18 | 2 | 7 | 0 |
| 10 | 0 | 10 | 1 | 0 | 0 |
| 11a | 0 | 0 | 0 | 23 | 0 |
| 11b | 0 | 0 | 0 | 6 | 0 |
| 11c | 0 | 0 | 0 | 13 | 0 |
| 11d | 0 | 0 | 0 | 23 | 0 |
| 12 | 0 | 52 | 0 | 0 | 0 |
| 13a | 0 | 0 | 0 | 12 | 0 |
| 13b | 0 | 0 | 0 | 17 | 0 |
| 14a | 0 | 0 | 0 | 7 | 0 |
| 14b | 0 | 0 | 0 | 17 | 0 |
| 14c | 0 | 0 | 0 | 4 | 0 |
| 14d | 0 | 0 | 0 | 4 | 0 |
| 14e | 0 | 0 | 0 | 9 | 0 |
| 15a | 0 | 0 | 0 | 2 | 0 |
| 15b | 0 | 0 | 0 | 2 | 0 |
| 15c | 0 | 0 | 0 | 2 | 0 |
| 15d | 0 | 0 | 0 | 3 | 0 |
| 16a | 0 | 0 | 0 | 5 | 0 |
| 16b | 0 | 0 | 0 | 3 | 0 |
| 16c | 0 | 0 | 0 | 2 | 0 |
| 17a | 0 | 0 | 0 | 1 | 0 |
| 17b | 0 | 0 | 0 | 5 | 0 |
| 17c | 0 | 0 | 0 | 7 | 0 |
| 17d | 0 | 0 | 0 | 6 | 0 |
| 18a | 0 | 0 | 0 | 7 | 0 |
| 18c | 0 | 0 | 0 | 2 | 0 |
| 18d | 0 | 0 | 0 | 2 | 0 |
| 19 | 0 | 0 | 0 | 3 | 0 |

## The calls the language cannot say yet, by the presets that make them

- `bend`: 27
- `add_rigid_body`: 20
- `add_spring`: 17
- `add_gas`: 16
- `set_friction`: 13
- `set_surface`: 13
- `add_path`: 12
- `carry_model_error`: 11
- `add_lagrangian_system`: 11
- `set_system_integrator`: 11
- `add_body`: 10
- `add_spin_lattice`: 10
- `add_static_body`: 8
- `set_gas_snapshots`: 8
- `set_pair_restitution`: 6
- `add_heat_engine`: 6
- `set_frame`: 5
- `add_contact_spring`: 5
- `watch_arrival`: 5
- `set_solver`: 5

## The most common errors

- 131 x TypeError: '>' not supported between instances of 'int' and 'str'
- 71 x TypeError: 'Quantity' object is not iterable
- 4 x LanguageError: <program>:9:11: a watch names a body and a reading, such as Ball.y rea
- 3 x KeyError: 'obj1'
- 3 x ValueError: the writer has no shape Ball yet
- 2 x TypeError: float() argument must be a string or a real number, not 'method'
- 2 x LanguageError: <program>:10:14: the character "'" is not part of the language.
  Remo
- 2 x LanguageError: <program>:16:15: a watch says reaches, max or min, not 'ball'.
  Write
- 1 x LanguageError: AMONTONS_GREASED_THIRD:5:1: the engine refuses this line: a planet's p
- 1 x LanguageError: ASTRONAUT_THROWS_A_WRENCH:22:1: the engine refuses this line: which ax
- 1 x LanguageError: A_WORLD_THAT_GRIPS_TWICE:5:1: the engine refuses this line: a planet's
- 1 x LanguageError: <program>:16:17: a watch says reaches, max or min, not 'ball'.
  Write
- 1 x LanguageError: BALL_BOUNCES_HIGHER:8:1: the engine refuses this line: a coefficient o
- 1 x LanguageError: <program>:27:15: the character "'" is not part of the language.
  Remo
- 1 x LanguageError: BLOCK_HOLDS_ON_A_SLOPE:5:1: the engine refuses this line: a planet's p
