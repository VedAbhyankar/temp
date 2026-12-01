"""The scene language's compiler (D30, docs/project/plans/language_spec.md section 12), in place since the switch (M8).

The first compiler, of the dialect before language 1, was deleted by the switch. Each module is its build sprint's (section
12.2), and every sprint that adds a module adds its line here:

- tables.py (B1): the lexicon, units and functions of version 1, read from tables/ (TOML);
- errors.py (B2): the error record of E1 and the 87 codes of tables/codes.toml;
- syntax.py (B5): the tokens and the tree, one node a production, comments on their nodes;
- numbers.py (B7): a range printed as its shortest decimals (K3) and its coherent unit (K4);
- explain.py (B27): a checked program read back in sentences, one a line from its rows' say and slot_say, the statements' sentences, the defaults, the questions and the tier (explain);
- form.py (B13): the intermediate form of I1 to I5 and its JSON;
- units.py (B14): the unit table's rows as dimensions, angle exponents and scales (L12, L13);
- types.py (B14): the types of quantities and vectors and the operations of S11 and S13;
- signatures.py (B17): the form reader and the matcher of the construct table (section 2.8, I6), with E220 to E222;
- lexer.py (B9): the tokens, spans and comment trivia of L1 to L11, and the lexical errors E101 to E106, E108, E109;
- records.py (B15c): the dataset records of D13, `dataset KEY "label"` and its 3σ range, with E711 to E714;
- evaluate.py (B15a): the literals, the scale applied once (L13), +- and (quoted) (L15), the ends form and (exactly) (K3), with E107, E402 and E424;
- expressions.py (B10): the expressions and units of sections 2.5 and 2.6, with E214, E215, E217 and E218 at their spans;
- parser.py (B11): the statements of sections 2.2 to 2.4 and 2.7 and the generic construct, with E200 to E204, E210 and E216 at their spans (parse_program, parse);
- names.py (B16): the names of S2 to S8, one namespace and the per-body ones of S4, the lets ordered by their uses, with E301 to E310 (resolve);
- check.py (B18a): the types of the slots of S14, S15, S17 and S18 and the block's properties against the owner's slots, with E401, E412, E413 and E418 at their spans (check); the call counts are reported undecided;
- statements.py (B18b): the statements typed, S20 to S29 (check), with E401 at a watch's target and a stop's time, E407, E408, E409, E413 to E417 at their spans; the readings of S6 typed from tables/readings.toml (load_readings);
- expand.py (B21): the params and the sweeps of S40 to S43 with E731, E732, E733 to E736, the parts of S44 to S46 read;
- defaults.py (B20): the counts of S50 to S56 and S28 with E601 to E608 and E610 at their spans, and E605 (counts); the default records of S35 and S36 read from the construct table (defaults_of); the forces of S56 with their starts' ranges (force_spans);
- printer.py (B22): the canonical printer of K1 to K9, a checked tree written as the program's text in K5's order;
- stance.py (B19): the tiers, the bends and the axes of S30 to S34: the tier a program needs (E501, E502), the bends against simulation.universe.BENDS (E503, E504), the program-wide axes (E419, E420, E422) (check);
- lower.py (B23): the lowering of W2 and W3 to the intermediate form of I1 to I3, with the six phases, the K5 groups and the stable order, and E224 for a row not built (lower), and B23b's tier letters, bend ranges, includes (W1, flattened in place) and sweeps (lower_family, one form per member);
- run.py (B24): the run of W5, a Scene made from the form with its calls in order and each reference turned into its id, E801 at the argument's span naming the assumption (A0.39), E901 for any other exception (run);
- pipeline.py (B26): the commands' pipeline: check (the errors of the parse, the checks and the expansion, then the form or the reason it waits), format_text (the printer's canonical text or None on a phase 1 or 2 error), and the report's text and summary;
- answers.py (B25): the answers of W6 to W9 read from a run's record: a reading inside a step by the step's quadratic (A0.15), at an event by its window's hull, `at each`, max and min, the variants of W7, compare and evidence through simulation.data.compare, E802 at a question the run cannot answer (answer, variant);
- search.py (B37): the search of W10, `find P where E = T within TOL`: the bisection of P's range on cells whose ends the program's runs give (find, report_lines), at most 1000 programs (D21), each cell meets, is excluded, is halved or stays open;
- scene_program.py (B39): a Scene's start state as a program, the sandbox's Save as program... (K3): the text built from the Scene's state with its values printed as K3 and K4 give them, read by the parser and printed by the printer (scene_program);
"""
