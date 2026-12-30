# worlds

Each `.scene` file is one world, written in the scene language (`docs/language/`). A world is declarative data. The
compiler is `simulation/language/`. The command line is `tools/world.py`.

| Folder | Contents |
|---|---|
| `tier0/` to `tier7/` | The programs of the presets of Tiers 0 to 7. `tools/language_parity.py` compares each program with its preset, call by call and reading by reading. |
| `general/` | All general solver worlds: action, fields, equations, emergent multi-physics, frontier benchmarks, collisions, worked textbook problems, and examples. |
| `films/` | Cinema flagship worlds and multi-act film programs. `tools/world.py render FILE --out DIR` renders them. |
| `book/` | Worlds backing monograph chapters and the quantum mechanics series. |
| `library/` | Ideal-part verification worlds, benchmark pilots, and `university_lab/` grading rubrics. |
| `parts/` | Parts that programs include. `scene.lock` holds the hash of each part. Run `world.py pin` after you change a part. |
| `numrel/` | Numerical relativity scripts and diagnostic fixtures. |

Each program must pass `python tools/world.py build --no-write FILE`. The plan of the worlds is
`docs/project/plans/worlds.md`.
