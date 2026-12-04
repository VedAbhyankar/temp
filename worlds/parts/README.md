# worlds/parts

A part is a file of statements that programs include. It starts with `part "TITLE"`. Its params are its arguments.
`include NAME with PARAM = VALUE` puts the part in a program (`docs/language/tutorial/05_params_and_parts.md`).
`worlds/scene.lock` holds the SHA-256 hash of each part. Run `python tools/world.py pin` after you change a part.

| Part | Contents |
|---|---|
| `launch.scene` | A ball launched from the ground; params `speed` and `elevation`. |
