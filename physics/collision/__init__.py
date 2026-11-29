"""Tier 7: where two shapes touch, and the impulses that push them apart.

- outline.py: where a body's shape lies now, and its bounding box.
- broad.py: the pairs whose boxes may overlap.
- narrow.py: the separating axis test, and the contact manifold.
- impulse.py: the impulse at one point.
- solver.py: sequential impulses over every point of an island.
- declared.py: the ranges the result carries.
- static.py: a body that never moves.

Derivation: docs/notes/tier_notes/tier7.md.
"""
