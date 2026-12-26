# worlds/parts

A part is a file of statements that programs include. It starts with `part "TITLE"`. Its params are its arguments.
`include NAME with PARAM = VALUE` puts the part in a program (`docs/language/tutorial/05_params_and_parts.md`).
`worlds/scene.lock` holds the SHA-256 hash of each part. Run `python tools/world.py pin` after you change a part.

| Part | Contents |
|---|---|
| `launch.scene` | A ball launched from the ground; params `speed` and `elevation`. |
| `lever.scene` | A weightless beam turning on a pivot at the origin with one weight on each side; params `near_mass`, `near_arm`, `far_mass`, `far_arm`. The compiler forms the Lagrangian from the two places. |
| `ideal/` | The ideal parts and their resolved forms (`docs/project/plans/action_language.md`, section 8): `atwood`, `string_pendulum`, `incline`, `spring`, `rod_pendulum`, `box`, `chain`, `table_pulley` and `double_pulley`, each with a `_resolved` form of the same params. A program includes them with no path. |
