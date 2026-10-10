# The owner's notes of 2026-10-09 (evening)

Read with `owner_notes_2026-10-08.md` (items 1 to 24). Numbered on from there. The plan that carries them out is
`docs/plans/roadmap.md`.

## History and words

25. Old commit messages that break the word style are rewritten once, at the end of the project, in one
    coordinated pass (a message filter over the whole history) when no branch is open; from 2026-10-09 every new
    commit message follows `docs/STYLE.md`.

## Capabilities and scenarios

26. A scenario's physics comes from several tiers, each at its own time: a preset names the tiers it draws on, and a
    capability is built in the tier that owns it, whichever scenario first needs it.
27. Presets that show one part of a larger solution as a complete scenario of its own (the gravity turn alone, the
    Hohmann transfer alone, the entry corridor alone), related to the larger one or chosen from everyday life.
28. The discrete and the continuous with full rigour at every level (mathematics, physics, code). The engine's
    matter has a least object (a body, a cell, a particle), so every integral the engine evaluates over matter is a
    model: a continuous density standing for discrete bodies, or a quadrature standing for an integral. Each use says
    which, states the scale at which the continuum holds, and bounds the error of the replacement (Newton's mountain
    summed from 3604 cubes: the quadrature error bounded; a mountain of rock grains: the granularity's effect bounded).
29. The right-hand rule and the orientation of coordinate systems in the first tiers (Tier 1: handedness, the cross
    product's direction, what a reflection does), drawn and live in the sandbox.

## Views

30. Colour is magnitude: a vector's length and a scalar field's value are shown by colour wherever the view's
    dimension equals the space's.
31. A height view for every field: for any 2D scene, a 3D viewer in which a scalar field or potential is height and
    each vector's magnitude rises from its base point; for any 3D scene, the projections onto the three coordinate
    planes, each with its own height view.
32. Diagrams that teach: the figure of Newton's mountain shown by the owner (overlapping labels, an arrow pair with
    no clear origin, an exaggeration stated only in a footnote) is the example of what a figure must not be. A
    graphics library of shapes and conventions (arrows, labels, scale bars, exaggeration marks, dimension lines,
    angle arcs, axes) built once and used by every figure; each figure generated from a sandbox run by a script in
    a directory of its own, as a still, an animation, and with sound where the phenomenon has one.

## The book

33. Every section of a chapter motivated in place: the problem or sub-problem first, its history where relevant,
    then the mathematics, with no loss of rigour.
34. Each chapter gains a mathematics section of its own (separate from the interludes) holding every proof and
    explanation the chapter's mathematics needs, with diagrams, interactive in 2D or 3D where that helps. The
    mathematics is built alongside the physics, for a reader at the start of an undergraduate course: every named
    result (Lagrange's form of the remainder, a Jacobian, dual numbers) introduced and proved before use, every
    symbol named ("the quotient", "the slope" said of what), every step written.
35. Defects to fix wherever they occur: a cross product written equal to a scalar (in 2D, r × F is a vector along
    the third axis; its single component r_x F_y − r_y F_x is a scalar, and the text says which is meant); fields
    and potentials introduced without their structure (a field is reasoned to from the force law and its structure shown);
    dual numbers unexplained.
36. Chapter 10 (rotation) much expanded: diagrams for every vector operation and every change of axes; moments and
    the moment of inertia reinforced as concepts; many more equations with their intermediate steps.
37. Figures of physical phenomena come from the sandbox by preference, built by scripts per preset into a directory
    of their own (stills, animations, sound), embedded in the book.
38. A review of every source: additions, corrections, and no Wikipedia or Wikipedia-derived sources.
39. Inline code in the book: the first time a term with a code representation appears (velocity, a quantity, a
    field, an integrator), the word itself opens a small inline box showing how the code represents it (the class
    or function and its few lines); the box recurs only where the context or the representation changes. The same
    for larger entities (a constraint row, a scene component).
40. The book is the proxy for the engine's quality: the codebase (architecture, physics engine, mathematics library,
    simulations, presets) is to an AI what a reference book is to a human; written so that any AI could build its
    own universe from it alone. The aim beyond the project: natural language to a scene, rendered by a small local
    action model through the APIs the codebase exposes.
41. Book work by an Opus agent at high effort: first a restructured, sharpened specification of every book note
    (`docs/book/SPEC.md`), then the rework of the chapters whose tiers are stable (untouched for a while), then each
    new chapter written to the specification.
42. Numbers whose range dwarfs their midpoint are shown as what they are: "1.38778e-17 ± 1.2e-05" is printed as
    |x| ≤ 1.2e-05; a test that a value is zero states the bound it proves and checks that bound against the scale of
    the problem, so a loose range cannot pass as a zero.

## The browser

43. The guide's JavaScript port of the engine is replaced, if feasible, by the Python engine itself running in the
    browser (Pyodide, the CPython interpreter compiled to WebAssembly; the engine uses the standard library only), so
    one implementation serves the sandbox, the book and the guide.

## At the end of the project

44. A map of the physics behind great achievements of physics and engineering (a moon landing, GPS, a suspension
    bridge, a jet engine), traced back to fundamental physics as a dependency graph of concepts by tier, in the
    manner of an engineering bill of materials or a course prerequisite graph; each node demonstrated by a preset.
45. Presets composable and editable live ("god mode", the wacky worlds of the first notes): every cause in a scene
    (a body's mass, a charge, a field's strength, a force law, the norm of distance) is a value that can be set at
    any moment while the scene runs, from the general setter of the cause, with no control written for one case;
    states that are effects (a velocity, a position) follow from the causes and are not set mid-run. Example: a
    charged body falling onto an oppositely charged one, its mass set to zero mid-fall.
46. The engines separated (physics, mathematics, simulation), the mathematics library standing alone with presets of
    its own (matrices, eigenvalues and eigenvectors in 3D, vector spaces).
47. Models: Opus 5.5 and Haiku 5.5 only, Haiku at graded efforts for the lower rungs, Opus for building physics,
    the book and all reviews; no Sonnet and no random draw. A sub-agent's output stays under about 300k tokens per
    request.
48. A handover asset for a fresh cloud session on another account: `HANDOVER.md` section 8 current and the prompt in
    `docs/plans/next_session.md`.
