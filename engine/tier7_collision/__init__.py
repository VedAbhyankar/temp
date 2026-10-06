"""Tier 7: where two shapes touch, and the impulses that push them apart.

A body's outline in the plane (outline.py) gives a bounding box for the broad
phase (broad.py) and, for the narrow phase, the separating axis test of two
convex polygons, with a disc against a disc and a disc against a polygon as its
special cases (narrow.py). Shapes that touch give a contact manifold: a normal,
a depth and up to two points. A sequential impulse solver (solver.py) applies,
at each point, the impulse that turns the closing speed into its share of
restitution, to both the linear and the angular velocity of both bodies, for a
fixed number of passes a step, and declares the ranges the result carries. A
static body (static.py) never moves: its inverse mass and inverse moment of
inertia are zero.
"""
