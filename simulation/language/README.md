# The scene language

The scene language is a text form of a scene: a program names its tier, its bodies with their quantities and units,
its laws, its watches and its stop. The compiler checks the program, lowers it to an intermediate form of plain data
and makes the Scene's own public calls from it. It computes no physics. The design is
`docs/project/plans/language_spec.md`; the reader's documentation (tutorial and reference) is `docs/language/`.

Each module is one sprint's, and its docstring says what it holds; `__init__.py` lists them in the order the
sprints landed. The path of a program runs `lexer.py`, `parser.py`, `names.py`, `check.py` and the passes after it
(`stance.py` for tiers and bends, `defaults.py`, `expand.py` for params, sweeps and parts), `lower.py` to the form
(`form.py`), `action.py` to the action IR (an ActionWorld: particles, terms, constraints and the parts that are not
variational, the record every program of Tiers 0 and 1 and every world of the action's rows passes through), and
`run.py` to a Scene; `principles.py` reads a world's action into its principles report; `pipeline.py` joins them for the commands, `printer.py` writes a tree in the
canonical form, `answers.py` and `search.py` answer the questions of a run, and `scene_program.py` writes a Scene's
start state as a program (the sandbox's Save as program...). The tables are in `tables/` (TOML): the lexicon, the
units, the functions, the constructs of each tier (`tables/constructs/`) and the error codes.

The command line is `tools/world.py` (`check`, `fmt`, `lower`, `explain`, `bends`, `pin`, `run`, `ask`, `open`, `principles`;
`python tools/world.py` lists them). The programs of the presets of Tiers 0 and 1 are in `worlds/tier0/` and
`worlds/tier1/`, the examples in `worlds/examples/`, and the corpus of the migration in `tests/language/corpus/`;
`tools/language_parity.py` compares each program with its preset's calls and readings, bit for bit.
