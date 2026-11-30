"""The scene language's new compiler, built beside the present one (D30, language_spec.md section 12).

The present compiler stays in simulation/language/ until the switch (M8). The stages arrive by the build sprints of
section 12.2: syntax.py, the tokens and the tree (B5); numbers.py, a range printed as decimals (K3) and its coherent
unit (K4) (B7); form.py, the intermediate form of I1 to I5 as data with its JSON, its values as binary64 numbers
written with repr (B13); the rest as their sprints land.
"""
