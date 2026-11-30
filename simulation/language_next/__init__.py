"""The scene language's new compiler, built beside the present one (D30, docs/project/plans/language_spec.md section 12).

The present compiler stays in simulation/language/ until the switch (M8). Each module is its build sprint's (section
12.2), and every sprint that adds a module adds its line here:

- tables.py (B1): the lexicon, units and functions of version 1, read from tables/ (TOML);
- errors.py (B2): the error record of E1 and the 87 codes of tables/codes.toml;
- syntax.py (B5): the tokens and the tree, one node a production, comments on their nodes;
- numbers.py (B7): a range printed as its shortest decimals (K3) and its coherent unit (K4);
- lexer.py (B9): the tokens, spans and comment trivia of L1 to L11, and the lexical errors E101 to E106, E108, E109;
- form.py (B13): the intermediate form of I1 to I5 and its JSON.
"""
