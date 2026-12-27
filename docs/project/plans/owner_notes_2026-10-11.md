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
    expansion breaks down (`docs/guides/data.md`, "A model's own error"). Item 70's 10 % is withdrawn.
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

Put to the owner by the coordinating session from the Opus audit of Tier 0's `Quantity` (`docs/notes/rigor/tier0_quantity_audit.md`,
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

Put by the coordinating session from `docs/notes/rigor/tier2_4_audit.md`, section 7.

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

Put by the coordinating session from `docs/notes/rigor/tier6_audit.md`, "For the owner"; the owner chose the recommended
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

Put by the coordinating session from `docs/project/plans/creative_mode.md`, "Questions for the owner".

88. The creative mode's rules. (1) From the first lifted check every law's promise is withdrawn (the laws are still
    measured and shown); each tier's audit later records which laws each assumption carries, with proof, and only
    those are withdrawn. (2) An event's post-check (A4.10's broken law) is lifted only after an earlier lift: with
    every assumption held, it marks a defect. (3) A lifted precondition marks its model error unbounded, and the
    computed first omitted term replaces that preset by preset (item 72). (4) A bend's allowed values that come from
    an assumption, a law or a model go when that assumption is lifted: in creative mode the value is set freely and
    the assumption shown as lifted. Only a limit that protects a proven range, a dimension, or a computation with no
    meaning past it (a division by a range holding zero) still holds.

## The owner's answers to the audits of Tiers 7 to 9 (2026-10-14 and 15)

Put by the coordinating session from `docs/notes/rigor/tier7_audit.md`, `tier8_audit.md` and `tier9_audit.md`.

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
93. Tier 10 (2026-10-15). (1) Lohner's enclosure for the presets compared with a closed form or data, after Tier 5's
    L-sprints; chaos stays a labelled estimate with the proven horizon the enclosure gives. (2) Noether's promise
    decided both ways: from the structure of L (the straight-line condition stated in A10.6) and checked over the box
    of states the run visits. (3) A10.9 carries the proven range of M(q) − M₀ over each step as model error, refusing
    where it is surely nonzero. (4) A kept quantity shows no verdict until a proven bound exists: no "BROKEN", no
    "consistent", only the measured change and its estimate, labelled; the verdict returns with the proof.
94. The owner's standing rule (2026-10-15): from now on the coordinating session decides every question it would put
    to the owner, taking the best decision by the project's rules (rigour first, the owner's earlier answers as
    precedent), records each decision here with its reason, and proceeds without waiting. The owner may overrule any
    of them.
95. Decided by the coordinator under item 94, from the audits' "For the owner" sections (each audit's numbering):
    - Tier 10: (5) Lindstedt's single-mode term as the modes' model error, refused near internal resonances, the
      coupled term later; (6) Jupiter's eccentricity 0.0484 carried as the model error of Jacobi's integral, the
      elliptic restricted problem a later Scene switch.
    - Tier 11a: (1) an engine-side record module in Tier 0 (a logged re-opening) that `simulation/datasets/`
      re-exports; (2) Boris's runs in varying fields labelled now, proven after Tier 5's L-sprints; (3) the logarithm
      branch at δ = 1 built, so the inverse-cube universe runs; (4) Coulomb's "2 or 3 degrees" read as a 3° maximum, a
      labelled reduction beside the printed figures, the leak and the polarisation named as systematic terms; (5) γ − 1
      carried as the Newtonian model error, refused only at β ≥ 1; (6) the present-place field refused beyond
      β = 0.786, β² carried below.
    - Tier 11b: (1) the carried magnet's field corrected to −v × B; (2) the coupled loops' proven bound; (3) (3/2)ε²
      carried, refused at 1; (4) the magnet a uniformly magnetized cylinder; (5) Schottky's 1/√N now, the thermal
      term with Tier 12's temperature; (6) Rosa and Grover (1912) read first, the bound labelled until then; (7) in
      creative mode Lenz's sign any real number (item 88).
    - Tier 11c: (1) Faraday switched off: a radius that grows linearly, the run going on; (2) the truncation proven
      for linear sources of known spectrum, labelled elsewhere; (3) the layer's √R carried as model error; (4) by
      item 93's precedent the momentum account shows no verdict until the proven quadrature bound exists; (5)
      Weber and Kohlrausch's 1857 paper and Rosa and Dorsey (1907) read from the page; (6) μ₀ from CODATA 2022 in a
      record, 2018's kept as history; (7) the grid's refusal where the phase-error series' terms stop decreasing.
    - Tier 11d: (1) total internal reflection returned as a typed outcome in place of an exception; (2) rays refused below Fresnel number
      1 as a precondition (recorded in creative mode); (3) IAPWS R9-97 and Ciddor (1996) read for their conventions,
      each entered as a labelled model error; (4) one comparison per Ptolemy table, the table's arithmetic told; (5)
      plotted floats allowed for drawing only, under a label type no figure accepts; (6) Fraunhofer's and Hankel's
      regimes as model errors, refused where their terms stop decreasing; (7) A11.54 to the grid as a field, 11d's
      reservations released.
    - Tier 12: (1) A12.5's loss of proof kept with the box as the covering range, readings past it labelled ensemble
      statistics, Lohner's representation after Tier 5; (2) A12.105, the thermodynamic limit, with its criterion and
      model error; (3) the virial series' first omitted term as model error, with Kolafa, Labík and Malijevský (2004)
      as the measured check; (4) the fixed thresholds replaced by computed model errors; (5) Metropolis's acceptance
      decided exactly by ranges; (6) Boyle's 1662 table read from the facsimile; (7) Perrin's grain-radius scatter
      added to σ; (8) the dalton from CODATA 2022.
    - Tier 13a: (1) Ghia's Table I read from the paper, the cavity's verdict withheld until then, with one modern
      fine-grid solution; (2) "the source prints none" for Ghia, his grid's error a sourced model error; (3) grids of
      32, 48 and 64; (4) the Poisson tolerances kept as settings, the divergence left carried as model error; (5) the
      periodic Crank–Nicolson; (6) Poiseuille after the reading, from his 1846 memoir; (7) the cavity names its fluid.
    - Tier 13b: (1) the step under a changing pull a labelled estimate now, Lohner's delay enclosure later; (2) du/dt
      named for what it is and the proper acceleration added; (3) Rossi and Hall (1941) read, the row labelled until
      then; (4) |v_s|/c × |F| carried as the retarded pull's model error; (5) presets near c given by γ, the rapidity,
      the proper velocity or an exact decimal β.
96. Decided by the coordinator under item 94, from the audit of Tier 14a (`docs/notes/rigor/tier14a_audit.md` on
    `wip/rigor-tier14a`): (1) `ComplexDisc`, mathematics_advanced.md 2.1, is built in 14a; Tier 11d's rectangular
    `Complex` encloses the same object another way, so the two are not left side by side: when 14a merges, a sprint
    makes one complex type with its enclosures named (disc, rectangle) and maps 11d's phasors onto it; (2) a state is
    held as float components with one proven error radius in the state's norm, since per-component discs grow with
    τE; (3) the operator type is built on the matrix type item 91 builds for Tier 7; (4) the named FFT with its
    rounding bound is built in 14a; (5) the space error proven for the free packet and the box, a labelled estimate
    for the barrier until a proof exists; (6) Davisson and Germer's paper read for the voltmeter's resolution, the
    voltage's σ marked unknown until then; (7) Tonomura's paper read and recorded (his apparatus was a biprism, which the record says), the
    present geometry kept as a labelled preset with no data comparison; (8) the grid refused at k·dx ≥ π; (9) the
    refusal kinds as the audit gives them (a real potential a precondition, Im V ≤ 0 held, the starting norm an input).
97. Decided by the coordinator under item 94, from the audit of Tier 14b (`docs/notes/rigor/tier14b_audit.md` on
    `wip/rigor-tier14b`): (1) CODATA 2022 in one record shared with Tier 11a's μ₀ and the dalton (item 95); (2) the
    one-sided fine-structure shift carried as a labelled model error by `docs/guides/data.md`'s rule until Tier 16 computes
    it; (3) sprints S1 to S4 now (the Numerov first step restores order 4), S11's proven enclosures once 14a's types
    land; (4) helium's lower bound (Temple's) labelled open; (5) 14b's merge held until S1 to S10 land, then the
    hydrogen slice merges as 14b's first part, the rest of its brief (Zeeman, helium, Lyman, presets, the large-n
    correspondence) following; (6) the 14a work found on `wip/tier14b` is already on `wip/tier14a-tunnel`, which merges
    before 14b, so nothing is cherry-picked.
98. Decided by the coordinator under item 94, from the audits of Tiers 14c and 14d (on `wip/rigor-tier14c`,
    `wip/rigor-tier14d`). Tier 14c: (1) the complex type waits for 14a's disc (item 96); (2) a draw inside a
    probability's rounding range carries both outcomes (item 89); (3) the local model's tie at a zero projection gives
    +1, registered; (4) the local bound compared as the interval [−2, 2], with a labelled row for Hensen's p-value;
    (5) Aspect, Grangier and Roger (1982) read from the published paper by a reading sprint with web access, labelled
    until read; (6) Hensen's own expected S as the model error; (7) the SI's defining constants in one record, exact by
    definition; (8) SU(2) built on this branch (mathematics_advanced.md 2.4); (9) Stern–Gerlach as a world.
    Tier 14d: (1) the non-relativistic radius kept as the failure shown, with no verdict, the verdict from the
    full-pressure star; (2) M_Ch kept as the ideal limit, labelled, its Coulomb and general-relativity corrections
    quoted once the source is read; (3) the condensation built in 14d; (4) FIRAS's 43 points recorded and T fitted;
    (5) the mass per electron from m_u and a composition record, Tier 19 rebased onto it; (6) A14d.4, the sum over
    modes, with a small-cavity preset; (7) Sirius B's radius with its published systematic σ combined, the core
    temperature from a cooling model. The audit tool's id pattern misses lettered ids (A14d.1): fixed in its own sprint.
99. Decided by the coordinator under item 94, from the audit of Tier 14e (`docs/notes/rigor/tier14e_audit.md` on
    `wip/rigor-tier14e`): (1) the electrons' binding subtracted (Lunney, Pearson and Thibault 2003), read from the
    paper before it enters the code; (2) leave-one-out verdicts, so Po-210 disagrees at 7.9σ with the shell named as
    the cause; (3) A14e.2 refused where the liquid-drop expansion breaks down, its model error carried by band of A;
    (4) the fitted scatter as the WKB's model error now, the exact Coulomb penetrability after 14b's Numerov sprints;
    (5) the binding and alpha slice merges after sprints 1 to 13, decay chains and the pp-chain built as 14e's second
    part (item 97's precedent); (6) the constants from the shared CODATA 2022 record. Figures from the auditor's
    scratch runs (Lunney's formula, Perlman and Rasmussen's screening, NUBASE 2020's year) are read from the sources
    before they enter the code.
100. A sliding window (2026-10-15). The owner: the work spread too wide; increase depth and throughput, shorten the
     round trip, move forward. Every agent now works in a window of three consecutive groups of tiers, with build
     lanes resumed sprint after sprint, review lanes that judge stacks, and a pass lane that checks each entering
     group against every note, theme and complaint and writes new sprints; the window slides by one group when the
     oldest has nothing left it can do, and wraps to Tier 0 for the next round (`docs/project/plans/window.md`).
101. Decided by the coordinator under item 94, Tier 1's D7 (`nominal()` returns a vector of exact quantities, dropping
     each range across a function boundary): `nominal()` becomes a labelled estimate, the type Tier 0 re-opens for
     estimates (`tier5_calculus_audit.md` 2.0), which no consumer of a proven range accepts; each of its call sites
     then reads the ranges or takes the estimate by name. A scout's list of the call sites comes first, in the Tier 1
     audit.
102. Decided by the coordinator under item 94, from pass 1 over Tier 5 (`docs/notes/rigor/tier5_pass.md`, P11 and P12):
     Mercury keeps two rows. The first is Newton's prediction alone, 530.12″ a century against the observed
     574.095 ± 0.647″, a disagreement at 68σ: the historical anomaly Le Verrier found, and the lesson's point. The
     second carries the model error of Newtonian gravity as item 72 allows, a sourced estimate of the first omitted
     term: the post-Newtonian advance 6πGM/(c²a(1 − e²)), 42.98″ a century, cited to Einstein (1915) and computed in
     Tier 5 from Newtonian quantities and c as a record, with the forward reference to Tier 15b, where it is derived.
     No Tier 5 module imports Tier 15. Every other model error waits on Tier 0's P15 and P16 (a model error in
     `simulation.data.compare` and in the scene's readings), which go first in the Tier 0 lane.
103. Spacetime views (2026-10-15). Diagrams with light cones, events and world lines for a scene of one, two or three
     space axes: the ct–x plane for 1+1; a three-dimensional view for 2+1; for 3+1, linked panels (the space at a time
     with each light front as a sphere, the three ct–q projections, ct against the place along the boost, ct against
     the distance from an event). The coordinator's reading and placement: `docs/project/plans/spacetime_views.md`, built in
     the window as Tier 13b's group.
104. Decided by the coordinator under item 94, the written form of a point (the F12d review: a one-point range is
     written in the format's digits, so the float nearest 1/3 prints "0.333333", a text that does not hold the value):
     a point whose value the digits write exactly is written as those digits ("2", "0.5"); any other point is written
     as the shortest decimal that rounds back to it, with the two-digit radius, rounded up, that makes the written
     range hold it (F2's rule and item 77's digits), e.g. "0.3333333333333333 ± 1.9e-17".
105. Decided by the coordinator under item 94: Tier 12's dalton moves to CODATA 2022 (item 95, Tier 12 (8)). Reading it
     from the record turns two of Szilard's demon verdicts from "agrees" to "in tension"; a change of the dalton by a
     part in 10¹⁰ cannot move a sound verdict, so the verdict's sensitivity is itself a finding: the demon's runs are
     chaotic samples whose drawn path changes with any change of a float, and the verdict's σ must include the spread
     over the ensemble (or the seed's run be labelled one draw). The record is not held back to keep a verdict; the
     sensitivity goes to Tier 12's audit as a sprint.
106. Decided by the coordinator under item 94, from the Tier 0 lane's open questions: (1) an integer that binary64 cannot
     hold, such as 2⁵³ + 1, is accepted as a range that holds it, its value the nearest float and its ends rounded
     outward (an input means what it says, F8), in place of a refusal; (2) a model error beside an upper limit widens
     the prediction by the model error's size before the limit is tested; (3) a model error the source prints as a
     bound (A12.91) is carried as that bound and labelled; no σ is read from it.
107. Decided by the coordinator under item 94, the Earth's GM and its time scale. The foundations lane found the code's
     GM⊕ = 3.986004418 × 10¹⁴ m³/s² (IERS) 6.3 × 10⁶ m³/s² above JPL DE440's 3.98600435507 × 10¹⁴, about eight times
     the IERS uncertainty (8 × 10⁵). The coordinator read IERS Conventions (2010), chapter 1, Table 1.1: the IERS value
     is TCG-compatible; the TT-compatible value is 3.986004415 × 10¹⁴ (x_TT = x_TCG (1 − L_G), L_G = 6.969290134 ×
     10⁻¹⁰), and DE440's is TDB-compatible (x_TDB = x_TCB (1 − L_B), L_B = 1.550519768 × 10⁻⁸). The difference is the
     time scale each value is compatible with; neither value is wrong. Every GM record states its time scale; a geocentric scene
     uses the TT-compatible value, a heliocentric one the TDB-compatible values of one ephemeris; the conversion is a
     named function with L_G and L_B from the same table.
108. Decided by the coordinator under item 94, how item 89's subdivision is done. The Tiers 2 to 4 lane's sprint 13
     sampled eight instants inside one step's ranges, which do not narrow, so grazing and touching contacts stayed
     undecided, their covering ranges spread until the centres might coincide, and five collision presets refused.
     The subdivision re-steps the motion: the step is redone at dt/2, dt/4 and on, so the integrator's error and the
     places' ranges narrow with it, up to a cap of halvings derived from the run's tolerance; contact is decided on
     each sub-step's ranges; only past the cap does the step carry the outcomes' covering range, and it refuses
     (A4.4) only where the bodies' centres may coincide. Bodies that touch exactly (a resting contact, a billiard
     break) are decided as touching. The coordinator names this an Opus sprint.
109. Decided by the coordinator under item 94, a zero's sign. Rewriting Tier 1's presets in vector notation (a scalar
     times a basis vector) left −0.0 where the component form held +0.0, so 16 presets differ bit for bit only in the
     sign of a zero. A quantity's value and ends hold +0.0 for every zero (as F8 made every zero input +0.0): the
     constructor normalises −0.0, so readings and written ranges never show "−0", and the rewrite's presets are
     identical bit for bit. IEEE arithmetic inside an operation is untouched.
110. The owner, 2026-10-16: the tiers past 13b are to be merged into `main`, which has stood at 13b for too long.
     The coordinator's ruling on how (item 94): the freeze on branch tiers (`rigor_sweep.md` section 5) ends, and each
     branch tier merges by a gate of its own, in tier order (13a's slices 3 onward, 14a with its tunnelling, 14b to
     14e, 15a to 15d, 16a, 16b, 17a to 17d, 18a, 19), on the standard the tiers already on `main` keep. The gate:
     (1) the branch brought up to `main`, the registry rows merged and the generated tables rebuilt by their scripts;
     (2) on the merged tree the tier's tests, `test_architecture`, `test_style` and the style scan (0 hits) pass, with
     no earlier tier's test newly failing; (3) the sweep's first rule holds for every number the tier shows: a proven
     enclosure, or a value labelled an estimate where it is computed in floats (Python's `complex`, private matrices
     and transforms stay until `mathematics_advanced.md` replaces them, and each figure they give is labelled so); no
     dimension error; every historical figure in a dataset record with its source and least count; (4) the tier's
     audit (written for 14a to 14e; for a tier not yet audited, the tool's rows) merged with it, its findings open
     sprints on `main` that the window takes up in its rounds; (5) an Opus review merges it. A merge lane does this
     beside the window's lanes. The sweep's whole gate stays the measure of the sweep; it no longer holds the branches
     off `main`.
111. The owner, 2026-10-16: the agents in two speeds where it raises throughput and shortens the round, a fast front
     that moves the scope forward with no loss of rigour and a slow rear that passes over every tier from behind; the
     documents (book, guide, walkthrough, history, tier notes) cut into families that make sense; the book is
     unreadable, a set of technical explanations under chapter titles, and is to be written by someone other than the
     coordinating session's models (the owner, or another model). The coordinator's plan, judged to pay: front of four
     agents, rear of three, the rear's sprints taken by severity; the documents in five families, the walkthrough, guide
     and explainers merged into one generated lab; the book's writing handed over with a source pack per chapter and
     a trial chapter for the owner to judge (`docs/project/plans/consolidation.md`).
112. Decided by the coordinator under item 94, Tier 13b's A13.16 (a planet's pull refused in a relativistic scene)
     against Tier 15a's Pound–Rebka and GPS clocks, found preparing 15a's merge. Tier 15a is the tier that brings
     gravity into relativity, so it relaxes A13.16 in a logged re-opening of 13b: a relativistic scene takes a
     planet's field through 15a's weak-field metric, and the check on A13.16's line becomes the weak field's own,
     refusing where GM/rc² is too large for the metric's first order at the run's tolerance, the next order carried as
     the model error. The 15a presets stand.

113. The owner, 2026-10-17, overruling item 111's handing over of the book: the coordinating session keeps writing the
     book, with the same vigour and rigour as the rest, and with every fix, comment, complaint and note on the book the
     owner has given over time, in every note and in other sessions' documents; it gives its best version and the
     owner iterates on it. The book gets an Opus lane: a ledger of all the book's feedback first
     (`docs/book/FEEDBACK.md`), then the chapters rewritten against it, Chapter 1 first, each chapter one argument from
     its question to its answer (`consolidation.md` section 3).
114. Decided by the coordinator under item 94, tier order and 15d. The merges keep tier order, except that a tier not
     yet prepared does not hold back the tiers after it when none of them depends on it: 15d (gravitational waves) is
     prepared after the registry split, and 16a onward merge before it once a search shows no import of 15d in them.
     15d merges when it is ready.
115. The owner, 2026-10-17, for the end of the project: the final sandbox a world the reader roams in the first person,
     as the observer of Einstein's thought experiments (beside a ray of light, falling freely) or as a ship in space, up
     to generated worlds; the reader plays the measuring instrument. A first plan: `roam.md` (the observer as a world line
     with instruments, what the eye sees from the past light cone against what the frame says is now, the worlds W0 to
     W6 in order of build, rigour inside a game).
116. The owner, 2026-10-17, asked why the book's chapters lag the tiers built. The coordinator's answer and ruling
     (item 94): the outline was written when the scope ended at 13b and was not
     extended to 13a and 14a to 19; the book's
     session went idle on 2026-10-11 and its lane was not taken up; item 74 stopped all work but the sweep; item 111
     paused it again until item 113. Of the outline's 24 chapters, 16 exist; 12, 15, 16, 18, 20, 21, 23 and 24 and
     Interludes C and D are unwritten, and the tiers past 13b have no part. A second Opus book lane opens: first the
     outline extended to every tier built (13a and 14a to 19, in the history road-tree's order), then the missing
     chapters written against the ledger (`docs/book/FEEDBACK.md`) to Chapter 1's standard, while the first lane rewrites
     the existing chapters in order. Each tier that merges from now on brings its chapter's place in the outline.
117. The owner, 2026-10-17: tests come after the implementation, at every level. The tests are the hull of the project,
     its convex covering: they cover the minimal working version (each tier's trigger and scenarios). The substance is
     tested afterwards, being more granular and slower to test. Every preset is still to work. The measure is not to
     become the goal: once a count of passing tests, findings closed or sprints done is what the work optimises, the
     project's value and rigour are lost. The coordinator's reading: a tier's trigger test still comes first (CLAUDE.md
     rule 4, the hull); a sprint's brief names the physics, preset or text it changes and how that is checked by a run,
     and a granular test follows the substance; a failing test is fixed when it shows physics, a preset or a figure
     wrong, and a pin that is only stale is updated as part of that work; reports lead with what changed in the
     physics, the presets and the text, and give counts only as context.
118. The owner, 2026-10-17, on the book's form: a requirement that things fit "one page" is wrong. The book is one
     continuous text covering the whole arc of physics in the paradigms the project has chosen; a formulaic
     presentation of section after section and chapter after chapter is what it must avoid. The cut into chapters, the exercises, the
     mathematical notes and the appendices come after the whole text is built; since the text is written in stretches,
     each stretch is written with the whole book's long horizon in mind: what came before is taken up, what comes later
     is prepared, a thread runs on across any cut. The coordinator's reading for the book lanes: headings are
     provisional marks in one text; nothing is written to fill a chapter's form; exercises, problem sets, proofs set
     apart and appendices wait for the whole; each stretch opens by reading the text before it and ends by leaving the
     next stretch its question.
119. The owner, 2026-10-18: the book looks the same as a hundred notes ago; it has gaps; it does not follow the tiers as
     they are built; where is the text for the tiers built, and the diagrams, the better presets, the coverage, the
     style notes. The facts, checked: between 2026-10-12 and 2026-10-18 the book's text changed in Chapter 1 only (and
     one line of Chapter 6); nothing past Tier 13b has text; eight stretches of Parts I to IX are unwritten. The
     coordinator's ruling: the book becomes the largest share of the agents, four Opus lanes at once: A rewrites the
     existing text of Parts I to IV in order, B fills the gaps of Parts I to IX, C writes continua and the quanta (13a,
     14a to 14e), D writes gravitation as geometry to the stars (15a to 19); each draws its figures with its text; review
     lane A merges each stretch into main within the hour of its push, so the book changes on main many times a day.
     From now on a tier that is built brings its stretch of the book in the same round (the front), and the rear rewrite
     carries the owner's paradigm notes (items 59, 86, 113, 118) over the text already there.
120. The owner, 2026-10-17: the roaming worlds of item 115 at the depth of Kerbal Space Program, with Minecraft's
     immersion: craft built from parts, flown, docked and landed, in premade and generated worlds. Recorded in
     `roam.md` section 8: parts as records, the full n-body pull against patched conics with the plan's model error,
     atmosphere and entry heating, terrain from elevation data, the instruments as the display with ranges, levels of
     detail chosen by the declared error, a game-engine front end fed by the readings; the first world at this depth
     (a rocket, the Earth and the Moon) after Phase R.
121. The owner, 2026-10-18: the roaming plan was written around the owner's examples (Einstein's thought experiments,
     Kerbal Space Program) where it should set out the structure and the vision, with a proper plan of how the reader
     can expect it to work. `roam.md` is rewritten so: the vision; six layers (engines, world, regimes, observer,
     perception, front end), each with its job and what exists; how a reader uses any world (enter, look, inspect,
     measure, make, time, scale, keep); the kinds of world across every scale, the examples as instances; rigour
     inside the experience; what it rests on; five stages with what the reader gets at each; the open decisions and
     how each is settled.
122. The owner, 2026-10-18: the missing book chapters come first, separate from the rigour sweep and from the revision
     of the existing text under the whole-arc paradigm (item 118), whose cuts come later. The coordinator's ruling: all
     four book lanes write missing text; A takes the gaps 20, 21, 23 and 24 (after pushing Chapter 4), B the gaps 12,
     15, 16 and 18 with Interludes C and D, C the continua and the quanta (13a, 14a to 14e), D gravitation to the stars
     (15a to 19). The revision of the existing chapters waits until the missing ones exist.
123. The owner, 2026-10-19: one agent for the book, its work queued as a graph in which the missing text comes first
     and the revision after; the rest of the agents in the front and rear of item 111. The coordinator's ruling: the
     queue is `docs/book/QUEUE.md` (stage 0 the stretches waiting for the merge, stage 1 the missing text in reading
     order with each task's predecessors, stage 2 the revision, stage 3 the cuts and apparatus); the front's review
     lane merges book stretches with the rest; the front is a review lane and two builders, the rear two sweep lanes.
     Each agent starts fresh with a short brief and is replaced after a few sprints, which keeps the cost of long
     contexts down (2026-10-18, the usage spent in minutes on seven resumed agents).
124. The owner, 2026-10-19: the first films (a blast in a gas, light from a pair) took one engine class each and
     did the rest in their own scripts; a film is meant as the first form of the scripting language (item 57), so it
     should use the project's own calls. The coordinator's ruling: `docs/project/plans/films.md`. A film's script holds the
     scene's Scene calls and the shots, nothing else; the physics each film lacked goes into the engine (the
     charge-conserving deposit, a charge's cyclotron path, the Sedov-Taylor law), the readings into the simulation,
     the drawing into `viz/film/`, the recorder into `tools/film.py`; the films are made again from scripts that way.
     Films are drawn dark; the sandbox keeps dark text on white. The films and their scripts are kept in
     `~/Desktop/renderings/`, one directory each.

125. The coordinator, 2026-10-19 (item 94; CLAUDE.md rules 3 and 8): Saha's equation lived in Tier 19
     (`engine/tier19_stars/saha.py`), and recombination (slice 9, Tier 18c) needs it, which would make Tier 18 import
     a later tier. The boundary was wrong: Saha's equation is the statistical mechanics of ionisation, the subject of
     Tier 14d, and stars are one place it is used. Ruling: the law moves to `engine/tier14d_statistics/saha.py` in a
     logged re-opening of Tier 14d. Tier 19 imports it from there in a logged re-opening of its own, with its
     presets' figures unchanged to the last digit. Tier 18c imports it as well. The owner may overrule.

126. The owner, 2026-10-19: the project's sunset before the restructuring. Before Phase R begins, main's history is
     squashed into one commit. The coordinator's plan for it: (1) main's tip is tagged `archive/main-full-history`
     and the tag is never deleted, so nothing is lost; (2) the squash is a single root commit holding main's tree,
     pushed to main with the owner's explicit go at that moment, since it rewrites main and every clone and open
     branch loses its common history with it, so the review queues are drained first; (3) a separate branch
     `history/tiered` rebuilds a readable history from the archive: one commit or a few per tier, in tier order,
     each tier's capability, assumptions, presets and notes together, with no Co-Authored-By line in any message;
     its final tree equals the squashed main's, checked with `git diff`. The rebuild runs while the restructuring
     does. The rigour sweep goes on from behind on its own branches cut from the squashed main, so its fixes can be
     carried into the restructured engines later; one agent works on the book's fixes. The restructuring comes
     before any further mathematical optimisation (Phase R's stage 1, the three engines, before stage 4).

127. The owner, 2026-10-19: the falling slinky as a real example. A spring hangs from a ceiling with a weight at
     its end over a floor; it is let go at the top; the film shows the tension's change running down the coils and
     when the weight starts to fall and hits the floor, beside the same system with the change arriving at once
     (A5 relaxed and kept). The coordinator's derivation, from momentum alone (the external force is the total
     weight, and what lies below the collapse front is still at rest): for a slinky of mass m and stiffness k with
     zero natural length and an end mass M, the front reaches the weight at t_c = sqrt(m (m + 3M) / (3k (m + M))),
     the weight then moves at g t_c, and it reaches a floor h below it at sqrt(t_c^2 + 2h/g), against sqrt(2h/g)
     when the news arrives at once. For M = 0 this is sqrt(m/3k) = 0.2887 s, the run's 0.288 to 0.289 s on
     FALLING_SLINKY.

128. The owner, 2026-10-19: the switch between a plane and space (2D and 3D) is to be flawless and easy, and the
     3D view done well. The coordinator queues it in the rigour sweep's backlog: every preset family switched both
     ways (A1.14), its readings and views checked, and the 3D view's quality judged against the 2D view's.

129. The owner, 2026-10-19: the book's sources widen. The owner will provide transcripts of open lectures on
     physics, open books, and books the owner may use through their authors. The book lane uses them, with the
     whole project's notes and runs, as references for the whole book. The coordinator's rulings: sources the
     project may not publish are kept locally outside git (`docs/project/sources/library/`, ignored) and cited by locator
     (book, edition, page; lecture, minute) and quoted only briefly. A research lane first builds a reading map, by
     chapter, of where each source treats each topic, so the book lane writes from located passages.

130. The coordinator, 2026-10-19 (item 94; the rule that merges go in tier order): a branch that fails review no
     longer holds back the later tiers' branches that do not depend on it. Tier order keeps a re-opening ahead of
     the tiers that build on it; where a later branch imports nothing from the failed one and re-opens nothing it
     changes, the later branch merges on its own pass. 16c's failed review (a units defect) held 17d.2, 18b and 18c,
     which import nothing from 16c; the three merged on 2026-10-19 and 16c follows when fixed.

131. The coordinator, 2026-10-20 (item 94; ruling 130): when two branches of one tier register the same assumption
     ids, the branch merged first keeps them and the later one renumbers. 17c.3 (U(1) gauge, A17c.2 to A17c.5) passed
     and merged while 17c.2 (φ⁴) failed review, so φ⁴'s ids become A17c.6 and A17c.7 in its rework. The coordinator's
     brief had also misread the continuum criterion for φ⁴: the lattice's continuum limit is taken as κ approaches
     κ_c, where ξ grows without bound, so ξ/a falling short at a finite lattice's crossing is no failure of the
     passage; the rework measures ξ by the second moment of the connected correlator.

132. The owner, 2026-10-24: the presets, explainers, lessons, walkthroughs and the sandbox get what the book gets, a
     lane of their own that raises their quality and teaching value in every dimension, starting from the first preset
     of Tier 0 and running in tier order. The rigour sweep checked their numbers and sources but never took up the
     owner's notes on their quality, and the consolidation (section 2 of `consolidation.md`) never began; both were
     a coordinator's omission. The lane works as the book lane does: first a ledger, `docs/lab/FEEDBACK.md`, of every
     note the owner has given on presets, explainers, lessons, walkthroughs, the guide and the sandbox, and every
     learning of the sessions, each with its source and its state (met, partly, unmet); then the presets and their
     texts reworked tier by tier against it, the consolidation into the lab (`tools/build_lab.py`) done in the same
     pass. It starts with the lanes that follow the squash (`consolidation.md`, section 3a).

133. The owner, 2026-10-24: the end of the project's ideas widens to more advanced simulations, wind's dynamics and
     the like, wherever the restructured engine can reach them. Listed in `tier15_onward.md`, Phase B, "Advanced
     simulations", each with the measurement it is judged against.

134. The owner, 2026-10-24: four guides of the owner's, shared with other projects, become this project's guiding
     set: `agent-operations.md`, `agent-delegation.md`, `research-guide.md` and `style-guide.md`. Every instruction
     that binds the whole project moves to one place, `docs/guides/`, with an index (`docs/guides/README.md`);
     folders keep only notes of their own. The coordinator's rulings (item 94): `docs/STYLE.md` and `docs/DATA.md`
     move into the folder as `project-style.md` and `data.md`, every reference rewritten; `docs/project/reference/`'s
     `writing_style.md` and `delegation.md`, earlier drafts of two of the four, are removed; `CLAUDE.md` stays at
     the root and wins where a general guide differs; the conflicts between the guides are reconciled in the index
     (the number of agents, sources read in full, the memory guard, long runs as detached scripts, the status list),
     and the work they open is listed in HANDOVER, section 8.

135. The owner, 2026-11-14: the three-way split (Phase R stage 1) and the scriptification of scenes (the scene
     language, item 57; worlds, item 69) are of high importance and are to be got going within the work under way.
     The coordinator's ruling (item 94): the split moves forward to the first quiet point, right after Tier 13a's
     families merge and before Tier 13b starts, as one sprint of scripted moves checked by the suite, so every later
     sprint works on the new layout; the scene language starts now as a second lane in its own package
     (`simulation/language/`, which the split keeps under `simulation/`), building `language.md`'s compiler slice by
     slice from the examples of its section 3, with a writer that turns an existing preset into a program so the
     presets become scripts as the lane advances; the strands of `roadmap.md` section 2 otherwise keep their order.

136. The owner, 2026-11-15: the writer of programs must work for every preset, checked constantly by a lane that
     uses what it finds to refine the language, its format and its compiler; the standards of the mathematics and
     the physics, built here from nothing with their abstractions, are carried through everything; the project is
     to be optimised, consolidated and organised: more explanations, the bulky docstrings removed, the presets
     raised; it looks and feels bulky without clarity about what is happening. The coordinator is to organise its
     own way of working over all of it. The coordinator's rulings (item 94), in `roadmap.md` sections 2 and 2a: the
     work runs as three lanes, each a loop with a measure (the tier pass, visited once per tier for families, gate
     and clarity; the scene language against `tools/language_coverage.py`'s count of presets whole; structure at
     quiet points); a docstring keeps to about six lines and its proof moves whole to the tier's notes with a
     pointer, so item 74's rule that every operation carries its proof stands and only its place changes; the
     README becomes a front page; finished plans are archived.

137. The owner, 2026-11-15: every simulation lags in the sandbox, the charges, light and thermodynamics presets most;
     optimise and review properly. The coordinator's ruling (item 94): a fourth lane, speed (`roadmap.md` section 2,
     lane D): measure every preset's frame first (`tools/frame_profile.py`, stepping and drawing apart, the slowest
     profiled), then fix the largest hot spot each sprint, measured again after; no fix may drop or narrow a range a
     reader reads, so the gains come from caching what has not changed, computing fields only when their sources
     move, drawing once into an image, refreshing slow panels less often, and plain floats for what is drawn only.
     Target: 60 frames a second. The fixes start on the split's layout, after it merges.

138. The owner, 2026-11-15: documentation is tight, technical, transparent, maintainable and readable; the book, the
     lessons and everything that teaches are rich and rigorous, the book in a university book writer's voice in the
     manner of Griffiths, taken seriously by every guideline, note and criticism given so far, and the presets and
     lessons the same. Diagrams fall short: wherever an object, an elaborate example or an equation appears, a
     figure shows it (free-body diagrams, graphs); the thermodynamics figures are misaligned; quantum mechanics has
     none. The owner asked whether the slow rolling-window reviewer (item 100) still runs. The coordinator's answer
     and rulings (item 94): it does not; the sunset of 2026-11-14 folded the rear's window into the tier pass, which
     visits Tiers 0 to 12 last, so they would go unreviewed for months; the window returns as lane E, one Opus
     sprint at a time walking Tier 0 upward against the three ledgers (the book's, the lab's, the rigour gate), its
     findings filed as work orders for lane A and its small fixes made in place. Figures become lane F: a figure
     library built once (item 32, ledger L18: arrows, labels, axes, scale bars, angle arcs, free-body diagrams,
     graphs, apparatus, energy levels, cycles, wave functions), an audit of every passage with an object, example or
     equation and no figure (the measure: passages needing a figure, and how many have one), then the figures drawn
     from runs, quantum mechanics and thermodynamics first. The book's voice rule is rewritten after Griffiths
     (`docs/book/STYLE.md`); its ledger and the lab's carry the new notes; the guides name the two registers.

139. The owner, 2026-11-15: the book is to be wholly self-contained and as rigorous as possible, accessible to anyone
     who wants to build the universe from scratch, with everything explained: the world book, at full depth and with full clarity and readability; heavy but not dense, vast but not opaque. And the roadmap was a catalogue
     of bullets, with more effort in listing than in describing. The coordinator's rulings (item 94): the book's
     purpose opens `docs/book/STYLE.md` ("What the book is") and its ledger carries it as N5; the roadmap is
     rewritten as prose that describes what is being built, where it stands and how the work proceeds, the lists
     it rests on left in the ledgers, the backlog and HANDOVER.

140. The owner, 2026-11-15: the quality expected of the presets and the simulation, and of everything else, is that of
     a polished orbit lab or space game. The coordinator's ruling (item 94): lane D becomes speed and finish
     (`roadmap.md`, "How the work proceeds"): after the worst hot spots, each sprint takes one family of presets to that
     bar in look and feel (depth and light in a real 3D view, a smooth camera, interpolated motion, a clear display,
     controls that explain themselves, a first minute that teaches), judged side by side with the reference the owner
     names; the rendering stays in `viz/` on PySide6's OpenGL widgets, drawing only what the simulation reports. The
     owner's remark on the rolling window: its consolidation was acceptable so long as what it covered is done; lane E
     is that coverage. The references, confirmed by the owner the same day: Universe Sandbox, Kerbal Space Program, SpaceEngine;
     and the finish never at the cost of the rigour and the error bounds: every number on screen is a reading with
     its range, and what is drawn between steps for smoothness is drawing, with no figure taken from it.

141. The owner, 2026-11-22: the book to the highest quality now, pristine, so the owner can learn physics from the
     ground up, every concept explained and derived from first principles; minimal use of agents, the tasks taken in
     turn. The coordinator's rulings (item 94): one agent at a time, in a round robin led by the book: a chapter
     sprint by the Opus writer, its Opus review, then one sprint of another lane (the split's merge, speed, the
     language, figures, the rolling window), then the next chapter; the coordinator does merges and small jobs
     itself. The book is rewritten from Chapter 1 in reading order, each chapter mapped first
     (`docs/book/maps/chNN.md`: what each section assumes and establishes, its examples and figures) and written to
     STYLE.md and the whole ledger; Chapter 1 begins where physics begins (the quantity, measurement and the unit,
     dimensions and dimensional analysis, uncertainty as a range and its arithmetic derived, the computer as one
     more instrument with its least count), with the mathematics it needs proved where it is needed. Chapters 32 to
     46 follow the rewrite of 1 to 31.

142. The owner, 2026-11-28: (1) the code uses the mathematics built here, everywhere except the advanced methods that
     came or will come; (2) the scripting is of high importance, and its documentation is to be findable; (3) the
     `docs/` directory is a mess, too convoluted and too big; (4) each directory gets its documentation, a sitemap and
     a short explanation of each of the three engines; (5) the presets lag; rigour stays paramount; the simulations
     and the films are to be of high quality; (6) the numpy backend waits for the owner's word; (7) the sandbox, the
     god mode, is to be pristine and run smoothly; (8) the presets, lessons and guides are to be comprehensive,
     detailed and thorough. Measured that day: 1,498 calls to the standard library's `math` functions outside
     `mathematics/` (physics 507 in 122 of 341 files, simulation 409, viz 63, tools 519; most often sqrt 194, exp 56,
     cos 50, log 46, sin 37 in physics); `docs/` 438 tracked files and 22 MB in 17 places; no README in
     `mathematics/`, `physics/`, `simulation/`, `viz/`, `tests/`, `docs/` or `worlds/`. The coordinator's rulings
     (item 94), in the order of the round robin after Chapter 2's review: an audit that sorts every `math` call into
     a bound already proven by the project's outward rounding (kept, its proof named) or a bare float in physics
     (replaced by the project's own function, `mathematics/`'s sqrt, exp, sin and the rest, adding one with its proof
     where it is missing), converted tier by tier with compare_runs to show each reading's range holds or tightens;
     the docs reorganised into five places (`docs/book/`, `docs/lab/`, `docs/notes/`, `docs/project/`, with the
     guides in `docs/guides/`) by a re-runnable script with its references rewritten, and a sitemap in
     `docs/README.md`; a README in every top-level directory and every package of the three engines; the language
     gets a reader's manual (`simulation/language/MANUAL.md`, every construct with an example program); the numpy
     backend is held, and CLAUDE.md rule 1 records the hold; speed and the sandbox's finish, the films, and the lab pages
     keep their lanes.

143. The owner, 2026-11-29: the presets and simulations of the actual experiments are to be heavy, comprehensive and
     thorough: every experimentalist and every important experiment, in depth and breadth (Stern, Millikan, Michelson,
     Compton, the measurements that confirmed Planck, and the rest), told with the book's historical thread in the
     manner of the best science storytelling. Measured that day against the 558 presets: present in some form are
     Galileo, Cavendish, Michelson and Morley, Millikan, Stern and Gerlach, Davisson and Germer, Young, Foucault,
     Joule, Faraday, Oersted, Coulomb, Thomson, Pound and Rebka, Eddington, Hubble, Perrin, Kater, Boyle, Bell, Lamb,
     Zeeman, FIRAS, Cherenkov, GW150914, Hulse and Taylor, Kepler, Halley, Le Verrier, Balmer, Kusch, Shapiro, GPS,
     Casimir and Hall; absent by name are Compton, Rutherford with Geiger and Marsden, Ampère, Hertz, Chadwick, Eötvös,
     Hafele and Keating, Fizeau, Rømer, Bradley, Charles, Aspect, Franck and Hertz, Stark, Lummer and Pringsheim's
     black body, COBE, Wu, Kamerlingh Onnes, Meissner, Raman, Anderson, Hess, Reines and Cowan, Mössbauer, Torricelli,
     Pascal, Archimedes, Bernoulli, Reynolds's pipe, Stokes, Rayleigh, Tyndall, Bohr, Rowland, Kirchhoff. The
     coordinator's ruling (item 94): the master list `docs/lab/experiments.md` is a foundation of the march; each
     stop builds the experiments that belong to its tiers as historical presets with their apparatus, recorded
     numbers, sources and σ, told in the explainer, the lab page and the book. The march itself is written into
     `roadmap.md` ("How the work proceeds"), replacing the six lanes.

144. The owner, 2026-11-29: the book, and the presets above all, rely on the actual papers, the primary references or
     reproductions known to be accurate (Einstein's, Planck's, de Broglie's and the rest), and the owner is to be
     told of any that cannot be reached; physics is taught in its historical development while keeping the logical,
     conceptual divisions of the book's presentation. The coordinator's rulings (item 94): both written into
     `docs/book/STYLE.md` and the ledger (N6, N7); the master list of experiments, a foundation of the march, records
     for each experiment its primary paper and whether it was read, is reachable online, or is behind a paywall, and
     the paywalled ones are listed for the owner, who may place copies in `docs/project/sources/library/`.

145. The owner, 2026-11-29: a natural-language compiler for the scene language, built on a small language model that
     runs on a CPU, as part of containerising the project and making it an app, an API and a product: a person writes
     in plain words, and a model-based and statically rigorous compiler turns it into a proper program in the
     language. Asked: where it lies in the plan, how feasible it is, and what has been done already. The
     coordinator's answer and ruling (item 94): written into `roadmap.md` ("How the work proceeds"), after the
     language says most presets whole and beside Phase R's platforms (`platforms.md` section 2); the model proposes
     and the compiler disposes (grammar-constrained generation, the compiler's refusals fed back for repair, every
     number traced to the words or a named default, the program read back in plain words and previewed for the
     person to confirm); the presets' explainers and programs are the training pairs.

146. The owner, 2026-11-29: the plan of execution approved: the causes of the recurring thinness named and answered;
     depth defined per artifact (`docs/project/depth.md`); one procedure per stop (`docs/project/stop.md`); milestones
     M0 (foundations), M1 (the golden slice, Stop 1, signed off by the owner as the bar), M2 (Release 1, "Mechanics,
     from first principles", Stops 2 and 3 with the product's core), M3 and M4 (the classical and modern march), M5
     (beyond); the landscape surveyed and what is borrowed from it. Written into `roadmap.md`, "How the work
     proceeds". The one-agent limit is temporary; the owner sets the number of agents.

147. The owner, 2026-11-29: the language is to reach the point where school and college problems (a free-body diagram
     problem, for one) are solved by writing a program, and then by describing them in plain words; and the
     mathematics engine is to be comprehensive: abstract algebra, operators, commutators, Hamiltonians and
     Lagrangians, symmetry groups, Lie groups, wherever relevant. The coordinator's rulings (item 94), written into
     `roadmap.md`: a benchmark of standard problems of a first course in mechanics, from an openly licensed text, is
     part of Release 1, each problem written as a program that asks for its unknown and gets it back with its range
     and its free-body diagram, then posed in words to the natural-language front end (the language needs its asks,
     its solving for an unknown, and statics, which `language.md` plans as asks, compares and find); the map of the
     mathematics, every object and operation the theory uses with its module, proof and the stop that needs it, is a
     foundation of M0, and each stop's mathematics step builds what its theory uses (groups at the stops of rotation,
     analytical mechanics, special relativity, spin and the gauge fields, as `mathematics_advanced.md` plans).

148. The owner, 2026-11-29: the papers of the list of experiments are read in full by the project itself; the owner
     is told only of those that cannot be reached. Written into `docs/project/depth.md`: each reading is kept in
     `docs/lab/experiments/<KEY>.md`, done in stop order, first the experiments of Stops 1 to 3.

149. The owner, 2026-11-30: enough material on the different perspectives (Newtonian, Lagrangian, Hamiltonian, the
     state-based view, phase-space graphs, their equivalences) and, further on, on whatever they evolve into or are
     equivalent to. Written into `docs/project/depth.md` ("A topic's perspectives") and its checklist: every system
     shown in each formulation the book has reached by its stop, their agreement shown within the ranges, the limits
     between them derived and run.

150. The owner, 2026-11-30: the historical perspective has a place in academia, in literature-survey papers and papers
     on specific historical developments. Written into `roadmap.md` and `docs/project/plans/papers.md`: the readings
     of the primary papers, the re-analyses of historical data with modern uncertainty and the road-tree are listed as
     candidate papers as the stops produce them, with the software's own ideas; the owner decides which to pursue.

151. The coordinator, 2026-11-30 (item 94): the specs of Stop 1 left one decision to the owner, the alternate universe
     of the arithmetic of ranges. Decided: it is built, as a world whose arithmetic drops the outward rounding so its
     ranges can miss the true value, beside ours, with a reading where the bent world's range excludes the exact
     answer; it shows why the engine rounds every bound outward. The owner may overrule.

152. The owner, 2026-11-30: finish the project now, at full pace ("spawn as many as you need to keep up throughput";
     "by sunset I meant finish off the project, don't stop"). A wind-down sent to the Stop 1 sprints on a misreading
     of "sunset the dev part" was cancelled within minutes; the one sprint it stopped (explainers, batch A, 1 of 14
     done) restarts from its saved runs. Up to seven agents at once (CLAUDE.md), the march of `roadmap.md` in order:
     Stop 1 to the owner's sign-off, then M2 (Stops 2 and 3, the product core, the films, the free-body benchmark),
     M3, M4 and M5. The films start now, since any preset can be filmed once the generic layout lands.

153. The owner, 2026-11-30: every preset and every scene uses only the scripting language. Until now a program was
     written from its Python preset and compiled back as a check; the Python stayed the source. Written into
     `language.md` section 13 (the cutover), `stop.md` step 6 and `roadmap.md`: at each stop the program in `worlds/`
     becomes the preset, its Python build function is deleted once `compare_runs` shows every reading unchanged, and
     the header, the evidence and the loader are constructs and code of the language; Tiers 0 and 1 are cut over first.

154. The owner, 2026-11-30: build the scene language thoroughly and properly, on programming-language principles, so
     that it is useful and rigorous; go past seven agents where throughput needs it, within the rate of token use; and
     work in granular steps, since a long run's mistakes are caught only at its end and cost the whole run. Written
     into the briefs: a language design sprint (a review against the principles: grammar, static semantics with
     dimensions as types, a denotation as Scene calls, errors with spans and codes, a canonical printer, abstraction
     for the writer, tooling, testing proper to a language), then the specification, then build sprints; every
     sprint stops at a checkpoint (one result, checked) and reports before the next.

155. The owner, 2026-11-30: the assumptions by tier read as cluttered, unstandardised and scattered; they need a
     better way to be documented, enforced and explored, best through the sandbox, turning them on and off. Planned
     in `docs/project/plans/assumptions.md`: one record per assumption with a kind (idealisation, numerical, scope,
     law, convention, invariant), a short statement, its limit as a quantity the scene reads, its bend; a lint and a
     generated page; one sandbox panel with the active set, each assumption's live margin to its limit and its
     control. Built tier by tier, Tier 0 first.

156. The owner, 2026-11-30: the 2D/3D switch. The switch of axes exists (A1.14, `Scene.set_axes`; the line presets
     embed in a plane and in space) and each explainer of Stop 1 says what it means for its preset; the sandbox's
     solid view draws three axes orthographically with QPainter. The finish the owner asked for (Universe Sandbox,
     Kerbal) needs a GPU view: perspective, lit spheres, many bodies at the frame budget. A prototype sprint builds it
     in Qt Quick 3D (PySide6 6.11 has it) for one preset, measures its frame time against the solid view, and the
     decision to replace the solid view follows from the measurement.

157. The coordinator, 2026-11-30 (item 94): the language specification's part 1 (`language_spec.md` on branch
     `language/design`, 1 930 lines: the lexical and full grammar, LL(1) except the unit slash at LL(3), the static
     semantics with dimensions and angles as types, about 80 error codes) records 25 decisions; eleven change what a
     person may write: a `language 1` line opening every program; keywords, unit symbols and function names reserved
     (a quoted name lifts it); one slash in a unit, `kg/(m s)`, as the SI Brochure has it; a reciprocal unit after its
     number (`0.1 1/s`); an angle a type of its own, so `rad/s` and `1/s` differ and `/ 1 rad` drops the radian; one
     `stop` in every program (a program without one ran 2 000 000 steps); a sweep of at most 1 000 members; the tonne,
     day and dalton spelled `tonne`, `day`, `Da`; `.scene` as the extension; includes pinned. All accepted, with one
     change: a program writes `include earth` plainly, and `tools/world.py pin` keeps each include's SHA-256 in
     `worlds/scene.lock`, which the compiler checks, so no one types a hash. The owner may overrule any of them.

158. The coordinator, 2026-12-01 (item 94), four decisions the work met. (1) A planet's point-mass pull holds only
     outside its radius (Principia I, Props. 70-73): A5.47 refuses a body that may lie inside, since Newton's cannon,
     run past its stop, had sent a shot through the Earth to 519 km from its centre and the film had hidden it; a bend
     lifts the check. (2) A contact is decided inside the step, the trial step re-stepped to the moment of contact,
     so a shot lands on the Earth and stays there (an engine sprint, `docs/project/plans/contact_in_step.md`). (3) The
     arrow legend's scale is a drawing's definition, exact by choice and no reading, so it carries no range and is
     labelled "drawing scale". (4) Evidence, a measurement beside the theory's prediction, belongs to a preset that
     models a measured phenomenon; a thought experiment, an alternate universe or a method case states that no
     measurement belongs to it, with its reason, and the lab page shows the reason. The owner may overrule any.

159. The owner, 2026-12-01: the language must capture the physics. (1) What cannot be derived is a primitive: the
     fundamental types, the laws, the measured constants; what can be built from them (a gas, for one) is built in the
     language from the primitives and offered as a method of its library. (2) The defaults are explored properly.
     (3) The tier need not be enforced: where a program names a construct whose tier it does not state, a minimal
     covering is generated that fixes the program (a feature now or later). (4) Time and space are not absolute, and
     gravity goes from a force to geometry; the language must in time express both. (5) Shapes and pure mathematical
     entities can be built. (6) A free-body problem (the slider-crank of a statics text: crank, connecting rod and
     slider, a torque M and a force F, the reactions F01, F03, F32 and F21 drawn on each part) is written by stating
     the parts, their dimensions, their joints and the known loads, with unknown values the system solves for; a
     value still unassignable when the scene reaches it is a failure.

160. The coordinator, 2026-12-01 (item 94), on note 159. (1) The language gains a kernel and a prelude. The kernel
     holds what cannot be built: quantities with units and ranges, the types (number, angle, vector, frame, shape,
     function), the spacetime and its frames, the body as a worldline, each law of the ladder as a primitive bound to
     its assumption, each idealization (the rigid body, A6's infinite speed of sound) as a primitive bound to the
     assumption it makes, and each measured constant as a dataset record. The prelude, written in the language,
     builds the rest (a gas from bodies and a sampled distribution, a planet from a body, its dataset and the law of
     gravitation). The compiler may lower a prelude definition to an engine call only where a test shows the call
     and the definition's runs agree within their ranges, as a compiler's intrinsic must equal its library
     definition. (2) Every default gets its alternatives, what each changes, and a run that shows it. (3) An
     unstated tier is already the tier the program needs (S36); a covering extends this to every requirement: the
     least tier, settings and companions that make a program valid, offered as a fix (`world.py cover`) and, for a
     stated tier, as the help of E502. (4) Version 1's time is the coordinate time of one frame, with its assumption
     named; part 3 makes the frame and the clock explicit in every reading, so special relativity's proper time and
     general relativity's metric enter as a change of the scene's spacetime within the same language. (5) Shapes and
     mathematical objects are values of the kernel, with their derived properties (area, centroid, moment of
     inertia) as proven functions. (6) `unknown` declares a value the solver binds from the laws and the conditions
     (equilibrium, a given motion); an unknown unbound at its first use is refused, and conditions whose residual's
     range excludes zero are reported as inconsistent; the slider-crank is the design's worked example and a
     benchmark program. The order: the cutover of Tiers 0 and 1 on version 1 stays the critical path; part 3 of the
     specification (the kernel, the prelude, coverings, spacetime, shapes, unknowns) is designed now in parallel and
     built after B41, each tier's cutover after that written against the kernel. The owner may overrule any.

161. The owner, 2026-12-01, and the coordinator's answers (item 94). (1) A word of the language is one token: an
     integrator is `velocity_verlet`, one identifier where version 1 had the phrase `velocity verlet`; every word slot's multi-word values become one
     identifier each, in version 1, before the cutover of Tier 0 (the cheapest moment: after it every program of
     `worlds/` would need rewriting). (2) The scene.s surface is a language, with the Python library beneath it: a program is data
     a checker reads before anything runs (types, dimensions, tiers, assumptions), it carries its version and runs
     the same in any host, it can be sandboxed and packaged apart from Python, and a block editor in the manner of
     Scratch can be generated from the construct table, one block a construct. The Scene's Python methods stay the
     engine's library under the language, as a compiler's runtime does; the language's reference documents them as
     the calls each construct lowers to. (3) Version 1 to version 2 follows the model of Rust's editions: both
     versions keep running, each program states its own, and `tools/world.py upgrade FILE` rewrites a version 1
     program as version 2 (each rewrite a rule of part 3, with a diff shown and the run compared), as `cargo fix
     --edition` does. Version 2 is built after the cutover of Tier 1 (part 3's rows BK, BU, BG and BT), the upgrade
     tool with it, and the programs of `worlds/` move to version 2 tier by tier at each later cutover. (4) A program
     opens in the sandbox through the new compiler (`python tools/world_next.py open FILE.scene`), built now ahead of
     the switch. The owner may overrule any.

162. The coordinator, 2026-12-02 (item 94): the cutover of Tiers 0 and 1 runs on Stop 1's presets. The language's
     switch (B39) landed on `language/next`, whose presets are `main`'s, while Stop 1's (`stop01/integration`: fixes,
     evidence rows, `no_evidence` reasons, walkthrough stages) are the newer truth for both tiers. A branch
     `language/cutover` holds the switch and Stop 1 together; Tiers 0 and 1 are migrated again from its presets, the
     parity run gates them, and their cutover (B40, B41) is made there. Stop 1 and the language then reach `main` as
     one merge, after the review and the owner's word, as note 158's order and the owner's 2026-12-01 directive ask.
     The owner may overrule.

163. The owner, 2026-12-02: one language, with no two versions of it; more throughput across the tiers. The
     coordinator (item 94): note 161's editions and the version 2 of part 3 are withdrawn. Part 3 (the kernel, the
     prelude, unknowns, shapes, spacetime) enters the one language as it is built; a changed default migrates every
     program in its commit, gated by the parity run (`language_spec.md` section 12.5). The constructs of Tiers 2 to
     18a (section 12.3, K4 to K27) are built in parallel lanes now, each tier's cutover following its rows in the
     ladder's order, with an in-repo migration tool for the later tiers. The owner may overrule.

164. The owner, 2026-12-02, on the speed and the packaging (the coordinator's questions of that day). (1) Everything
     stays Python until Phase R: no native accelerator before it. (2) A faster backend, when it comes, is accepted
     where its ranges provably contain the reference engine's, with the check made (the parity harness or
     compare_runs), with containment as the standard in place of bit-for-bit equality; the standard methods (outward rounding, binary64) are the same in C++ or Rust, so
     the two should rarely part, and the check shows where they do. (3) Packaging serves desktops and researchers
     (the wheel, the `world` command, the sandbox app) and students in browsers (the block editor, the engine in
     Pyodide) first; the reproducible container comes later. Packaging comes at the end of the scope. The priority
     now: the language's rigour and coverage, and the project's plan across every tier.
165. The owner, 2026-12-02: no failing test stops a merge or the push of a feature, so long as the coordinator is
     confident in the logic and the implementation behind it and the project's macro signs are fine (it imports,
     programs run, presets open and play, the views and texts look right). Failing tests are fixed afterwards, on
     main; they are not blockers. The delegation skill's rule 4 carries it.
166. The owner, 2026-12-02: a preset's explanation explains what happens in that preset (the principle, the example,
     the phenomenon) and the physics behind it, read from the run. It is not written to teach: the teaching is the
     book's, and a reader learns from the preset with its explanation and the book together.
167. The owner, 2026-12-02: no full test run of any kind (the full suite, the project gate, the night suite) until
     the project is at a stage the owner likes. Each change is tested within its own scope only. The owner's
     verdict of the day: the sandbox, the presets and the films are near school-project HTML in quality; the
     product's quality is the work.
168. The coordinator, 2026-12-03 (item 94): a program states the tier its rows need, even when its preset sits in an
     earlier tier's notes. DIRECTIONAL_INERTIA states tier 5 (its Verlet is A5.7's) and JOULES_PADDLE tier 9 (its drag
     is A9.3's); both stay linked from their original notes. Reason: the owner ruled that tier enforcement need not be
     mandatory, and a stated tier that is true keeps the check honest. Tiers 2 and 3 are cut over on main (every
     preset from its program, runs equal to the old builds).
169. The owner, 2026-12-03: even once the milestone looks done, nothing goes to the owner for approval until every
     preset has been opened, played and its explanation read, every page of the milestone's book chapters read, every
     guide and lesson page read, and every film watched, one by one, with effort and thought. Each item gets its line
     in a review ledger (docs/lab/mvp_review.md): what was opened, what was seen, the verdict, and the defect fixed.
170. The owner, 2026-12-03: the scene language should resemble how mechanics is done, as the engine's interfaces
     resemble the laws (simulation, not imitation). Proposed: the compiler reduces every world to a formulation in
     terms of the action, constraints being the mechanism and not only a description; frameworks (Newtonian,
     relativistic, quantum, ...) mixed in one program as the truest god mode; a world that claims to build our
     universe validated against physical principles, not against tiers and assumption ids. The owner finds the
     assumption registry's organisation confusing. The coordinator's proposal is in the conversation of the day and
     waits for the owner's word before it changes the roadmap.
171. The owner, 2026-12-04: start the language of the action in parallel: a limited tier coverage, but a fully
     functioning, fully transformed language on the new mechanism. The plan is docs/project/plans/action_language.md
     (milestone A1: Tiers 0 and 1 through the action IR, a principles report, six showcase worlds).
172. The owner, 2026-12-04, on the lesson pages: graphs from the runs are fine, but the pages must be thorough: every
     geometric description gets a figure, and every mathematical statement is a proper math block (displayed, set as
     mathematics, not shaded differently), with the line breaks and indentation a derivation needs, in place of
     sentences that carry the mathematics in words.
173. The owner, 2026-12-05: every written Markdown file outside the book (about 900 files, 120 000 lines: preset
     explainers, tier notes, plans, lab pages' sources, guides, READMEs, agent files) is brought to an established
     standard (ASD-STE100 for prose), consolidated (superseded and duplicated documents merged or archived) and
     optimized (no filler, nothing the code or another document already says). And: once the language is fully
     implemented, show the output of each stage of the end-to-end process for one sample program.
174. The owner, 2026-12-06: go for the plan in docs/project/plans/product.md. The project becomes a physics
     compiler with its IDE, built from scratch (speed from an emit stage that generates typed Python and C per world
     behind a back-end interface; numpy and code converters are not the path). Two tracks: A, the product (every
     program works, a calm fast sandbox, the full compiler, the IDE, packaging), gating releases; B, depth (Tiers
     15 to 19, idealized parts, phase diagrams, docs, the book). Camera, frames and films are language rows.
175. The owner, 2026-12-12, on the book: Chapters 1–3 and Interlude A are unreadable (density in the wrong places,
     undefined and switching terms, lists described in words, leaked `$`, too little working, disjoint mini-essays,
     staged framing, checklist themes). Rewrite the whole book on the bones of the current one, realigned to
     ~/Desktop/book suggestions/ (the nine-period roadmap and the paper map): concepts developing in historical order
     with exact period mathematics, repainted as frameworks arrive; exhaustive and rigorous; thorough paper coverage
     including minor stepping-stone papers, above all after 1900; top-notch geometry-led visuals that use the medium;
     the book inspiring presets, primitives and derived parts. Also asked: bodies with extent and complex
     simulations; simulation of gauge theories and the Standard Model. Plan: docs/project/plans/book_rewrite.md.
176. The owner, 2026-12-25: the milestone is fine for an MVP; go hard on all gears and push. Also: the renderings
     must come from raw physics, not decoration; the syntax is confusing and the language must be rigorous (a small
     core with formal semantics, derived forms as library parts); each stage's output must be explained so a reader
     understands it; a directed phase-space diagram for every program; the book's Phase 0 begins.
177. The owner, 2026-12-25: surprised that gravity and the other theories are not fully implemented, given the
     principle of least action. Live runs may use the cheaper approximations and formulas; a compiled, precomputed
     run should compute the full theory (the full metric, and generally the deepest node the engine can compute).
     The coordinator's answer: Tiers 0–19 were built to the initial design's limits, many late tiers as calculators
     for special cases, not general solvers; that was not said clearly enough. Decision: two modes, live (the
     cheapest theory valid for the run) and offline (the deepest theory computable within a budget, with its error
     estimate), and a capability table per tier stating plainly which are general solvers and which are formulas.
     Also: the city and train in the slower-light film are tacky; replaced by Einstein's lattice of rods and clocks.

178. (2026-12-26) On the redesign's rule "the ball is told its acceleration instead of being given its mass in the
     Earth's field": "yes but doesn't mean you don't have ways to support giving direct acceleration in the general
     framework. after all for simulations we can have a scene start mid motion". Decision: laws are the default
     (mass in the planet's field). The general framework still accepts a prescribed acceleration, velocity or path
     (a prescribed force, constraint or driven coordinate, labelled as prescribed) and any initial state at any t0,
     a scene that starts mid-motion included. These are core rows on the solver path, not an opt-in kinematics layer.

179. (2026-12-27) "the presets etc are not the main point. the language, solvers etc are the main thing. the presets
     are largely part of the pedagogical aspect and for you to use them as sort of tests for your language
     expressivity, compiler etc too." Decision: the language and the solvers lead. Presets and book worlds are written
     to test the language's expressivity and the compiler (each gap found goes to the gaps lane), not as a goal in
     themselves. The owner's own plan for using the tool is the owner's; no product work is started from it.
180. (2026-12-28) "regarding the model you need to compare costs to judge how quickly you use the usage limits and
     swap models accordingly." The samples of 2026-12-27 (one task each of prose, debugging and physics, Sonnet 5.6 at
     low effort against Opus 5.5 at medium): scores 7/9/9.5 against 7.5/9/9; tokens 73k/59k/73k (205k) against
     61k/47k/69k (177k). At $2/$10 per million against $4/$20 (cache reads $0.10 against $0.20), Sonnet's runs cost
     about 0.58 of Opus's, so a usage limit carries about 1.7 times the work. Decision: engine, solver, language,
     tool, test and world lanes run on Sonnet 5.6 at low effort from their next launch; the book (prose, chapters,
     figure review) stays on Opus 5.5, where the prose sample was better; my own coordination stays on this session's
     model. A lane is moved up a rung only where a task of its kind fails review twice.
