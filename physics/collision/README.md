# physics/collision

Tier 7: where two shapes touch, and the impulses that push them apart.

Holds, in reading order:

- `outline.py`: where a body's shape lies now (A7.1)
- `broad.py`, `narrow.py`: which pairs might touch, and whether and where two outlines touch
- `impulse.py`, `solver.py`: the impulse at a contact, and sequential impulses (A7.5 to A7.11)
- `restitution.py`, `static.py`: a coefficient of restitution, and static bodies such as floors
- `declared.py`: the ranges a contact's result carries

Ideas the package rests on:

- Contact is found in two phases: a broad test, then a narrow one.
- Impulses act along the contact normal, one contact after another.
