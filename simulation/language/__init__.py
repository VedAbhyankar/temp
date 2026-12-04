"""The scene language's compiler. The stages are in pipeline.py (docs/language/stages.md).

Modules by stage:

- tables:  tables.py (the TOML tables in tables/), errors.py (the error record and tables/codes.toml)
- lex:     lexer.py, syntax.py (tokens and tree nodes)
- parse:   parser.py, expressions.py
- link:    expand.py (includes, parts, params, worlds/scene.lock), names.py
- check:   check.py, statements.py, stance.py (tiers, bends, axes), defaults.py (counts, default records),
           signatures.py (the construct table's forms), evaluate.py, types.py, units.py, numbers.py, records.py
- lower:   lower.py, form.py (the intermediate form), action.py (the action IR), engine_values.py (builders)
- run:     run.py, answers.py
- tools:   pipeline.py (the stages and lint), printer.py (the canonical form), toolchain.py (FILE.world),
           table.py (terse output), film.py, scene_program.py (a Scene as a program), regime.py and principles.py
           (the theory and the principles reports)
"""
