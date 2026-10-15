# The owner's notes of 2026-10-11

Read with `owner_notes_2026-10-09.md` (items 25 to 57). Numbered on from there.

## The simulation

58. A scheduled change adds to what the preset set; it does not replace it. A preset that gives a body −9.8 m/s² from
    t = 0, with 6 m/s² added at t = 3 s, gives the body −3.8 m/s² from t = 3 s: the added change acts on top of the
    preset's setting. The same for every scheduled cause (an acceleration, a force, a field) set in a preset or the
    sandbox: a change is a contribution that superposes on the others, with its own start and, where given, its own
    end. A logged re-opening of Tier 0 (A0.26, "from `time` on, body has acceleration a"), and of each later
    schedule that replaces; the presets that relied on replacement keep their motion through explicit ends.

## The book

59. The book knows its common themes without a fixed per-chapter form. The threads of `OUTLINE.md` are the book's
    underlying unity and are not a template: no chapter carries a set paragraph per thread, a "what we gain"
    closing, or any other formula repeated chapter by chapter; a theme is taken up where the argument reaches it,
    at the length it needs there, and the reader sees it recur because the physics recurs.
    The themes that need the most care:
    - conserved quantities and invariants: what is conserved, under what conditions, why (symmetry, Noether), and
      how each was found and argued for in its time;
    - the philosophy of physics in its treatment of them: whether a conserved quantity is discovered or defined,
      what makes a quantity physical and not bookkeeping, what an invariant tells us that a component does not;
    - the historical decisions in which a mathematical quantity was given physical standing on theoretical grounds
      (a heuristic, a pattern, beauty, an analogy with an earlier theory) before or beyond the evidence, each told
      with what was argued then and what the evidence later showed. Examples: discreteness from a mathematical
      device to physical reality (Planck's energy elements of 1900, Einstein's light quanta of 1905); relativistic
      momentum and energy defined so that conservation survives the Lorentz transformation; spin, from an
      analogy with a turning body (Uhlenbeck and Goudsmit 1925) to an intrinsic quantity with no such picture
      (Pauli, Dirac 1928); Dirac's delta function, a physicist's object before Schwartz's distributions (1945)
      made it mathematics; Maxwell's displacement current, added for consistency and symmetry; vis viva and the
      quantity of motion, each argued for as the true measure of force.

## The history of physics, the book's new form, the direction (evening)

60. A road-tree of the history of physics: a graph flowing top to bottom in time, granular and detailed and also
    organised by category, from a definite and reliable beginning to the present. Every node a paradigm, viewpoint or
    worldview with enough established, coherent literature to stand as one. Coverage: the physics before the classical
    period around the world, from antiquity to the eve of the Newtonian era; the pre-Newtonian; the Newtonian with
    kinematics; classical physics in all its branches (gravitation, forces, Lagrange, Hamilton, electrostatics,
    magnetism, Maxwell and the rest); relativity; quantum mechanics; quantum field theory; the standard model and what
    lies beyond it; the surrounding sciences (thermodynamics, statistical mechanics); cosmology (ΛCDM and its
    precursors). Each node with a detailed literature survey covering every aspect. Comprehensive and worldwide, with
    attention to definitive contributions less often mentioned because of bias: India (ancient and twentieth-century),
    China, and every other region that contributed.
61. The book becomes this whole history, told as a university physics book with its proofs, mathematics and physics.
    The project mutates into that. The engine was built from plain kinematics; the book is presented as a history of
    physics, which today begins only at Galileo's time and will begin at the reliable beginning of item 60 and run to
    modern physics.
62. Long term: an advanced engine for realistic live simulations ("like the keplar project", the owner's words),
    after the restructuring that separates the physics and the mathematics engines.
63. More and more advanced: general relativity, quantum mechanics and what follows them are the direction now.
64. Every instruction is thought through before it is characterised, divided, delegated, scheduled and executed.
65. Reports to the owner stay at the level of capabilities, tiers and plans, without the individual fixes.

## The restructuring's place, and the tiers after 15 (2026-10-12)

66. The restructuring of the architecture comes once the initial design has reached its limits for everything it can
    model; until 2026-10-12 it was
    planned for the end of the project. It brings the mathematical optimisations and numpy and the other libraries
    that pay. Plan: `tier15_onward.md` (Phases A, R and B).
67. Tiers 16 to 18 adopted (relativistic quantum mechanics; quantum fields with QED and the standard model as
    calculators; cosmology), with 14e (nuclei) and 19 (stars) added by the coordinator to cover lanes 3 and 12.
68. Sprints of 5 to 10 minutes, granular; at most seven agents at once.
69. The presets, the sandbox and the simulations are lacklustre, and the lessons are blocks of text that point to a
    preset dryly, with a thin account of the run as it unfolds. Advanced material needs more presets exploring more
    aspects, since more objects and effects interact, and meatier lessons built around them; render time does not
    matter. At the end of the project, a problem statement and objective for this, tied to the scripting language:
    the simulation as a script problem, measured by how complex a world can be expressed. Plan: `worlds.md`.
70. The threshold where a leading-order approximation is refused (15d's chirp: the first correction above 10 %) is
    put to the owner as a tolerance choice (CLAUDE.md rule 9); 10 % stands until the owner sets another.
71. The player's 3D: the coordinator's call, on the owner's request: three.js, vendored as a pinned local file in
    `viz/vendor/` with its licence and a tested checksum (`worlds.md` section 5).
72. A simplified formula's failure is expected and shown; the threshold where it is refused is the coordinator's
    judgement. Decided: no fixed percentage. A truncated theory carries its model error (the first omitted term, or a
    sourced estimate) beside its numerical range; comparisons combine it with the measured σ; refusal only where the
    expansion breaks down (`docs/DATA.md`, "A model's own error"). Item 70's 10 % is withdrawn.
73. The advanced physics (groups, fields, gauges, operators) is built on mathematics the project builds itself, as
    vectors were, complex numbers included. The tiers from 14a onward used Python's complex and ad hoc matrices; the
    plan to build the types (complex discs, linear algebra, the FFT, groups, fields, lattice gauge links) is
    `mathematics_advanced.md`.
74. Unpardonable: the advanced tiers' mathematics fell below the project's rigour. Rigour, accuracy, precision,
    error tracking, least counts and dimensional accuracy are paramount; no deviation unless explicitly approved after
    a detailed inquiry, or a source without uncertainty. Stop all other work; do the rigour sweep and fix it, then
    return to the rest. All the mathematics built (calculus, analysis, set theory, whatever is needed, Fourier however
    complex); the same for physics and its laws; historical data in the code and used; assumptions enforced in code as
    exceptions where possible; the book a complete record of all the mathematics with its proofs, rigorous,
    exhaustive, self-contained. Plan: `rigor_sweep.md`. The handover and a prompt for a brand-new session on another
    account, the open sessions and workstreams captured (`HANDOVER.md` section 8, `next_session.md`).

## The rigour sweep's first decisions (2026-10-13)

Put to the owner by the coordinating session from the Opus audit of Tier 0's `Quantity` (`docs/rigor/tier0_quantity_audit.md`,
section 4), each with its alternatives and costs; the owner chose the recommended option in each.

75. A quantity stores its nominal value and both proven ends (O7, sprint F12). The radius becomes a derived property;
    every reader of the nominal value stays bit for bit the same; a wide one-signed range such as exp(0 ± 50) keeps its
    lower end. Cost accepted: about 1.5 times the arithmetic's time and the tests that pin a radius's last digit.
76. Comparisons decide by the ranges (O1, sprint F5): true when every member stands in the relation, false when none
    does, refused (A0.11) otherwise; the midpoint comparison stays as a named, labelled estimate where the simulation
    detects events (A0.27).
77. A range is written by the GUM's convention (O5; JCGM 100:2008, 7.2.6): the uncertainty to at most two significant
    digits, the midpoint to the same decimal place, both rounded so that the written range holds the computed one.

## The owner's answers to the audit of Tiers 2 to 4 (2026-10-13, afternoon)

Put by the coordinating session from `docs/rigor/tier2_4_audit.md`, section 7.

78. A contact the ranges cannot decide (D7, Sprint 13). The owner asked first for any way to estimate before refusing.
    The coordinator's answer, recorded as the rule: the step is subdivided and the contact decided again on the
    narrower ranges of each part (the time of contact bracketed as a root, proven, no heuristic); when the inputs' own
    ranges leave it undecided at every subdivision, the step is refused naming A4.4. A midpoint decision exists only
    as a named, labelled estimate (item 76's A0.27 form); the scene's default is the subdivision, then the refusal.
79. Descartes's "equal" (D8, Sprint 14) is equality within a least count the scene states, a Scene setting with its
    unit (by default the least count of the inputs), decided by the ranges as item 76 rules: equal when both ranges
    lie within it of each other, unequal when neither can, refused otherwise. `SAME = 1e-3` and the bare floats go.
80. Frames and negative mass (D4): follow the bend. In our universe frames keep masses positive and the check raises
    under A2.2; when A2.2 is bent, frames pass the sign through, and the registry entry states both rules.
81. A creative mode ("god mode"). Beside our universe and its bends one at a time, a scene may be set to a mode in
    which the assumptions are not enforced, except the error ranges and the dimensions, which hold in every mode. The
    coordinator's reading, to build: every refusal goes through one named check that cites its assumption id (the
    sweep's "ids on every refusal" sprints route each one there); in creative mode a check that fails is recorded and
    shown (the Assumptions panel, the Laws table, the run's log, with the moment) and the run goes on, while a range or
    dimension check still raises. A Scene call and a sandbox control set the mode; presets may use it.

## The owner's answers to the audit of Tier 6 (2026-10-14)

Put by the coordinating session from `docs/rigor/tier6_audit.md`, "For the owner"; the owner chose the recommended
option in each.

82. A body in space carries its start range by Lohner's method (D2): a proven enclosure in a moving frame, on the
    machinery Tier 5 has (hardened by its Lohner audit's sprints). Grönwall's bound, e^(1000 t) for the racket, is not
    used.
83. The space body's run is rebuilt on the typed operations (Quantity, Vector, a named integrator); the private
    binary64 loop goes.
84. The tennis racket is built from a measured racket: a dataset record of its moments of inertia with source and least
    count, read by the preset; the ellipsoid stays as an idealisation with its limit named.

## The owner's notes of 2026-10-14

85. The port and the optimisation, at the end. After the restructuring (Phase R), the engine is mapped to an
    efficient compiled language such as C++, optimised hard, and kept easy for a person to read in the code itself as well as in its docstrings. Optimisation in general: the `Quantity`, the error validation and the dimension checks
    are optimised, reduced or removed as appropriate. The coordinator's reading, to plan by: a dimension check moves
    to compile time where the type system can carry it (no cost at run time); range arithmetic uses the hardware's
    directed rounding; a run-time check goes only where a proof or the type system makes it redundant, the proof
    cited where the check stood; the reference engine stays as the oracle every fast result is tested against.
    Plan: `tier15_onward.md`, "Phase R", stage 8.
86. From discrete to continuous, everywhere. The book takes up, rigorously and as part of its argument, how the
    mathematics and the physics pass from the discrete to the continuous: charge carried by discrete particles and
    treated as a continuous density and a current; time taken as continuous and the derivative that rests on it;
    sums becoming integrals, steps becoming flows, grids becoming fields, the dQ of the laws. The code enforces each
    passage by the criterion the mathematics gives for it, with its model error, and presets show the passage. Plan:
    `discrete_to_continuous.md`.
87. Watch the Haiku agents' success by kind and complexity of task. Where a kind fails often, launch, with some
    chance, a Sonnet 5.5 agent at high effort in place of Haiku for a task of that kind, and keep the record (this
    amends the rule of 2026-10-11 that no Sonnet is used; `.claude/skills/delegation/SKILL.md`, "Escalation").

## The owner's answers on the creative mode (2026-10-14)

Put by the coordinating session from `docs/plans/creative_mode.md`, "Questions for the owner".

88. The creative mode's rules. (1) From the first lifted check every law's promise is withdrawn (the laws are still
    measured and shown); each tier's audit later records which laws each assumption carries, with proof, and only
    those are withdrawn. (2) An event's post-check (A4.10's broken law) is lifted only after an earlier lift: with
    every assumption held, it marks a defect. (3) A lifted precondition marks its model error unbounded, and the
    computed first omitted term replaces that preset by preset (item 72). (4) A bend's allowed values that come from
    an assumption, a law or a model go when that assumption is lifted: in creative mode the value is set freely and
    the assumption shown as lifted. Only a limit that protects a proven range, a dimension, or a computation with no
    meaning past it (a division by a range holding zero) still holds.

## The owner's answers to the audits of Tiers 7 to 9 (2026-10-14 and 15)

Put by the coordinating session from `docs/rigor/tier7_audit.md`, `tier8_audit.md` and `tier9_audit.md`.

89. A branch the ranges leave undecided (amending item 78; the owner: "whatever preserves the rigour of the physics").
    The step is first subdivided and decided again on the narrower ranges. When the inputs' own ranges still leave
    it open (contact or none, stick or slip), the run carries every outcome the ranges allow and declares the range
    that covers them all: a proven enclosure of the true outcome, wider where the physics is undecided. A refusal
    naming the id remains only where no covering range has meaning.
90. Tier 7. (1) Every body in contact carries a material from a dataset record (density, elastic modulus), so the
    rigid-body idealisation (A7.21) has a computed criterion, the contact time against the time sound takes to cross
    the body, and a model error. (3) The ice law records that its source prints no scatter, and beside it the
    scatter read off the source's figures as a labelled estimate, with how it was read. (4) A7.5's bound on how far
    a push's line of action may move is derived from the contact model and the bodies' size, as the physics gives
    it, in place of the fixed 0.1 m. (2), several contact points at once, is open: the owner asked for the option
    of proving it now to be explained.
91. Tier 7 and Tier 8 (2026-10-15). (1) Several contacts at once are proven now: the impulses solve a linear
    complementarity problem; projected Gauss–Seidel converges for a positive definite A (Cryer 1971); Mathias and
    Pang's bound (1990) turns the natural residual into a proven error on every impulse, with a proven lower bound on
    A's least eigenvalue from an interval Cholesky factorisation; the solver runs until the bound is under the run's
    tolerance or refuses. The matrix type this needs is built first and grows into `mathematics_advanced.md` 2.2. The
    rigid model's indeterminacy at exactly simultaneous contacts is named as an assumption, with a preset beside it.
    (2) Tier 8's solve: the estimate's label sized now; joint-only islands proven after Tier 5's Lohner sprints;
    contacts and friction proven with (1). (3) Painlevé's paradox: a new assumption names it, the step is refused
    when its condition holds (a law with no outcome, so held in creative mode too), and a preset with its lesson shows
    it.
92. Tier 9 (2026-10-15). (1) A linear chain carries a proven bound mode by mode, each normal mode an exactly solvable
    oscillator; a nonlinear system keeps a labelled estimate. (2) Sphere drag carries the residual of Morrison's
    correlation fitted to Schlichting's digitised points (labelled as digitised); until then the measured C_d spread
    0.39 to 0.48 in its Reynolds range, as a labelled estimate. (3) The string at a Courant number below 1 carries
    its proven continuum error; r = 1 stays the default. (4) The small-slope flag becomes the model error
    (3/2)(du/ds)², refused at a slope of 1; a softening cubic spring is refused until its exact period is built.
