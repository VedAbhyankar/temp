# The audit of vectors and operators in the code (2026-10-08)

Row #25 of HANDOVER.md section 8. The owner's rule (docs/guides/project-style.md, Code): vectors in the theory are `Vector`s in the
code with vector operations; operators the theory uses are named functions used wherever they apply. A read-only
sweep of `engine/` and `simulation/` on main (2026-10-08, ~17:00 UTC) by grep; `viz/` not checked; the vector
operations' own definitions (engine/tier1_vectors, Tier 5's calculus.py, Tier 13b's Minkowski product) excluded.

Severity: H, components cast back into a Vector, a hand-written operator, or a duplicate vector type; M, a hand norm,
dot or difference a Vector operation covers; L, cosmetic, or a helper that could share the Vector operation.

Each fix keeps every range: a rewrite through Vector operations must give midpoints and radii no wider than before
(the tests of the touched module show it). Fixes go breadth first in tier order, each tier's rows in one task.

| # | Place | Pattern | Fix | Sev |
| --- | --- | --- | --- | --- |
| 1 | engine/tier5_gravitation/slopes.py:95 | per-component perturbation cast into a Vector | place + eps times a unit axis vector | M |
| 2 | engine/tier5_gravitation/enclosure.py:24-29 | `_dot`, `_length` on float lists | Vector dot and magnitude | M |
| 3 | engine/tier5_gravitation/sensitivity.py:44-54 | `_dot`, `_add`, `_mv` on lists | Vector operations | L |
| 4 | engine/tier5_gravitation/fields.py:145 | Vector rebuilt from components substituted by id | a `Vector.map` in Tier 1 (a re-opening) | L |
| 5 | engine/tier5_gravitation/integrators.py:160 | the same rebuild by id | the same `Vector.map` | L |
| 6 | engine/tier7_collision/solver.py:294, 298 | Vector built per axis from widths and reach | reach as a Vector scaled by dt.upper | M |
| 7 | engine/tier8_constraints/lohner.py:343-345, 369-370 | math.hypot over flat index pairs | each body's vector a Vector, its magnitude | H |
| 8 | engine/tier8_constraints/lohner.py:375 | component sums, then math.hypot | a Vector sum of scaled vectors, its magnitude | H |
| 9 | engine/tier8_constraints/joints.py:281 | math.hypot(*centre) | centre.magnitude() | L |
| 10 | engine/tier8_constraints/declared.py:170-171 | `_dot` | Vector.dot | L |
| 11 | engine/tier9_oscillation/string.py:145 | a hand backward difference and squared norm | the named derivative and dot | M |
| 12 | engine/tier9_oscillation/linear.py:142 | sqrt(a*a + b*b) | a Vector's magnitude | L |
| 13 | engine/tier10_analytical/numbers.py:116-186 | class Arrow duplicates Vector for floats and Jets | Vector over floats and Jets; Arrow removed | H |
| 14 | engine/tier10_analytical/cloud.py:84 | a hand Euclidean distance | the metric's distance | M |
| 15 | engine/tier10_analytical/catalog.py:201 | sqrt(run*run + drop*drop) | a Vector's magnitude | L |
| 16 | engine/tier10_analytical/chaos.py:60 | scaled separation by hand | a Vector of scaled differences, its magnitude | L |
| 17 | engine/tier10_analytical/integrators.py:37 | `_add` on float lists | Vector add and scale | L |
| 18 | engine/tier11a_charge/magnetic.py:74 | sqrt(squared + l*l) | a Vector's magnitude | L |
| 19 | engine/tier11a_charge/closed_form.py:146 | sqrt(length² + distance²) | a Vector's magnitude | L |
| 20 | engine/tier11b_induction/circuit.py:60; motional.py:170; transformer.py:68, 73 | impedance magnitude by hand | one phasor helper | L |
| 21 | engine/tier11c_fields_that_move/retarded.py:34-66 | tuple helpers `_sub`, `_add`, `_scale`, `_dot`, `_cross` | Vector operations | H |
| 22 | engine/tier11c_fields_that_move/propagation.py:91-94 | components taken, then cast back | d times 1/r³ by Vector operations | H |
| 23 | engine/tier11c_fields_that_move/field_momentum.py:195 | a hand central difference | the named derivative | M |
| 24 | engine/tier11c_fields_that_move/retarded.py:116, 154, 189 | hand norms | Vector magnitude | M |
| 25 | engine/tier11c_fields_that_move/field_momentum.py:39-50 | `_cross`, `_dot` | Vector cross and dot | M |
| 26 | engine/tier11c_fields_that_move/field_momentum.py:178, 198 | hand norms of a vector and a difference | magnitudes | L |
| 27 | engine/tier11c_fields_that_move/propagation.py:105 | math.hypot(*velocities[0]) | magnitude | L |
| 28 | engine/tier11d_optics/indices.py:95-96 | hand central differences for dn/dλ | the named derivative | H |
| 29 | engine/tier11d_optics/polarization.py:57 | a Jones matrix applied per component, cast back | a named matrix-vector operation | M |
| 30 | engine/tier11d_optics/diffraction.py:183, 241 | hand distances | difference and magnitude | L |
| 31 | engine/tier12_thermodynamics/equations_of_state.py:213-214 | a hand central difference | the named derivative | M |
| 32 | engine/tier12_thermodynamics/diagnostics.py:50 | sum(c*c for c in v) | v.dot(v) | L |
| 33 | simulation/constraints.py:464 | two axes hard-coded, components scaled and cast back | the velocity change as a Vector, scaled by m/dt | H |
| 34 | simulation/constraints.py:605 | a scalar applied per component | the scalar times the Vector | M |
| 35 | simulation/propagation.py:168-171 | centre-of-mass velocity per component, then hypot | Σ m v / M by Vector operations, its magnitude | H |
| 36 | simulation/propagation.py:81 | math.hypot over a velocity's floats | magnitude | M |
| 37 | simulation/lagrangian_systems.py:659-660 | the eccentricity's change by hand | the eccentricity a Vector, (now − start).magnitude() | H |
| 38 | simulation/lagrangian_systems.py:606-607 | the eccentricity as a tuple | a Vector | M |
| 39 | simulation/gas_readings.py:108 | a hand central difference | the named derivative | M |
| 40 | simulation/piston_readings.py:176-178 | a hand central difference | the named derivative | M |
| 41 | simulation/brownian.py:100 | a squared norm by components | p.dot(p) | M |
| 42 | simulation/relativity.py:585 | a dot product by hand | Vector.dot (or the Minkowski product where meant) | M |
| 43 | simulation/bodies_in_space.py:185-194 | `_unit`, `_dot`, `_cross` on lists | Vector operations | M |
| 44 | simulation/charge_drawing.py:216, 269-274 | hand norms, `_cross`, `_unit` | Vector operations | M |
| 45 | simulation/fields_that_move.py:449 | math.hypot on arrow tuples | magnitude | M |
| 46 | simulation/fields_that_move.py:492 | a squared distance by components | the difference dotted with itself | L |
| 47 | simulation/inputs.py:123-125 | one component replaced, cast back | a Vector operation replacing one axis, or a declared exception | M |
| 48 | simulation/einstein.py:116 | an impulse built per component | (force × step) times the unit vector along x | M |
| 49 | simulation/scene.py:524-537 | split and rebuild; projection by slicing components | a Vector.project in Tier 1, used everywhere | L |
| 50 | simulation/induction.py:511 | a per-component unit retag | a Vector-level unit helper | L |
| 51 | simulation/gases.py:209 | a squared distance by components | difference, then dot | L |
| 52 | simulation/rigidity.py:44 | sqrt(w*w + h*h) | a Vector's magnitude | L |
| 53 | simulation/readings.py:1508 | each coordinate times METRE, cast back | the Vector scaled by METRE | L |
| 54 | simulation/constraints.py:359-361 | hull components rebuilt per axis | the interval-box exception declared, or a constructor from a box | L |

The derivative is defined four times: engine/tier5_gravitation/calculus.py, engine/tier7_collision/declared.py:141,
engine/tier8_constraints/declared.py:128, engine/tier12_thermodynamics/exponential.py:143. One shared operator makes
rows 23, 28, 31, 39 and 40 direct replacements. Tier 11c's grid divergence (yee.py) is a discrete form beside
calculus.divergence; the two are to be reconciled or told apart by name. Tiers 0 to 4, 6 and 13b had no hits.
