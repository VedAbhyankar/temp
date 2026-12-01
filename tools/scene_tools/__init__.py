"""The commands of tools/world_next.py, one module a command (section 12.1 of docs/project/plans/language_spec.md).

Each module has run(argv) -> int: its arguments after the command's name, its exit status (0 the work is done, 1 a
program holds an error of the person's, 2 the compiler failed or the command line is malformed). Standard library and
simulation/language_next only; the commands read programs and print, and compute no physics.
"""
