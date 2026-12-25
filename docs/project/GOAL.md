# The goal: a general physics solver from first principles

Written 2026-12-25 at the owner's word. This file binds every session that works on this repository, the owner's own
Claude Code session on the Mac included. Where an older rule, plan, decision or habit of the project differs from it,
this file wins. The owner may overrule it.

## The goal, in the owner's words

> "goal isn't to replicate known experiments or to implement just enough to simulate known phenomenon. it's a general
> physics solver or simulator from first principles evolved to include numerical methods"

> "rework existing project as needed if needed but the general physics world simulation and solver is the goal. i
> thought that was abundantly clear. are you telling me the language is basically a big if else with different cases
> and experiments pre defined"

> "if physics defines it and is known then you implement it"

> "the plug and play physics is fine. it gives a control over granularity especially if its to be dual used as a
> pedagogical tool. but the default most general system or setting has to be the physics solver if that makes sense.
> work accordingly"

> "what. not (just?) the presets but the theories and heirarchies."
>
> "the general solver is the general solver. that shouldn't default to predefined theories etc"

Read plainly: the engine takes a world (its bodies, fields and matter, their starting state, and the laws that hold
in it) and computes what that world does. It does this for worlds nobody has run before, with any number of bodies
and fields, from the laws themselves. Known experiments are how the engine is checked. They do not decide what it is built to do.

The engine has two layers. The general solver is the base and the default, always: a world is computed from its
laws by the general path, and the solver never falls back to a predefined theory, rung or case on its own. Over it
sits the opt-in granular layer. That layer holds the tree of theories and its hierarchies (`physics/theories/tree.py`:
Newtonian, post-Newtonian, special-relativistic, rigid, quantum mechanics, thermodynamics, each with its limit and
model error), the machinery that hands a world between chosen rungs by their errors (`theory adaptive`,
`simulation/handover.py`), the named constructs and systems (`system Pendulum pendulum`, `add_gas`, a planet's
field), and the presets. That layer stays. It gives control over the level of detail and serves the book and the
sandbox as a teaching tool. It is used only when a program chooses it explicitly, and it reports the limit it takes
and the error that limit accepts against the solver.

## What the goal rules out

- A capability that exists only as a preset, a named case or a calculator for one known result. A world kind that
  can only be picked from a list (`system Pendulum pendulum`, `add_spin_lattice`, `add_universe`) is welcome as a
  plug-and-play piece, but the same world must also be writable from its laws and computed by the solver.
- A plug-and-play piece as the default. Where a world states its laws and chooses no construct, the solver runs it.
- A "calculator world": a marker body at rest whose figures are closed forms of the expected result
  (decisions A11.23 and A12.4 of `plans/action_language.md`).
- A theory whose action or field equations are written down as text and then not used. The rule "the world's own
  theory states the tier's action, or the reason for no action" (A11.23, A12.4; `simulation/language/principles.py`,
  `CALCULATOR_TIERS`; `simulation/language/principles_late.py`, `ACTIONS`) is withdrawn. Where physics defines a
  theory's action or equations and they are known, the engine implements them and evolves them.
- Building just enough of a law to reproduce one figure, and calling the tier done because the figure agrees.
- Letting the test count, or a list of scenarios to pass, drive what gets built.

## Working principles

1. Theories enter as actions or field equations. A theory is given to the engine as a Lagrangian, a Lagrangian
   density, a Hamiltonian, a Euclidean action, or its field equations where no action exists (a dissipative or
   stochastic law, a rate equation, a master equation). The engine derives the equations of motion itself, by
   symbolic or automatic differentiation, and does not hold a hand-written copy of them as the main path.
2. Arbitrary worlds. The engine evolves those equations for arbitrary initial and boundary conditions and for
   arbitrary numbers of bodies, fields and species. Nothing in the core knows the name of an experiment.
3. Matter and fields couple both ways. A charge sources the field that pushes it and other charges; a mass sources
   the geometry it moves in; a fluid's pressure and the body it pushes act on each other. One-way couplings (test
   particles in a given field, sources on given paths) are labelled limits of the two-way theory, chosen by the world,
   with their model error.
4. Numerical methods are the general path. Discretization (finite differences, finite volumes, spectral, lattice),
   time integration (symplectic and variational integrators, implicit schemes, adaptive steps), constraint solving,
   linear and nonlinear solvers, Monte Carlo for Euclidean actions and ensembles: these are the engine. Closed-form
   solutions are special cases and checks against the numerical path. They do not stand in for it.
5. One state, one step. A world is one state (particles, fields on grids, internal degrees of freedom) with one
   right-hand side assembled from its terms, stepped by one integrator chosen for the world. Subsystems that need
   different steps (a stiff field and slow bodies) are split by a named, analysed operator splitting. A separate
   hard-wired stepper for each kind of thing is not the design.
6. The solver is the default; the granular layer is opt-in. A theory of the tree, a rung of a hierarchy, a named
   construct, system or preset specialises the solver to a level of detail the program chooses explicitly (Newton's
   gravity, a rigid body, a uniform field, a lumped circuit, a named potential), for control and for teaching. The
   solver never picks one of them by itself. Each states the limit it takes and its model error against the solver, and where it
   can, it expands to the solver's own rows. A preset is a world written in the language, with its own initial
   conditions, that runs through the general path, with or without such pieces. Its closed form or historical figure is a check printed beside the run. A preset never
   holds physics the engine does not have.
7. Known experiments are checks. They are not targets. An experiment the engine reproduces from the laws is evidence that
   the laws are implemented right. Its numbers are compared in standard uncertainties, as the project already does.
   It does not decide what to build.
8. If physics defines it and it is known, implement it. For each theory in the scope, the action or equations
   are implemented in the engine and evolved. A theory whose numerical solution is hard (3+1 general relativity,
   lattice QCD, the full Standard Model) is a staged piece of engine work with its plan. A sentence of text does not implement it. A
   law with no action in time (equilibrium as least free energy, a rate law, a Markov process) is implemented as what
   it is: a minimizer, a rate equation, a sampler. "No action" is never a reason to implement nothing.
9. Tests are lean and serve the physics. A test checks a law, a conservation, a convergence order or an agreement
   with a measurement. Keep only the tests that would catch a real fault. Do not add tests to raise a count, and do
   not let a failing scenario test be the reason a narrow special case gets written.
10. Keep the project's rigour. Every number a proven range or a labelled estimate, every assumption checked on its
    line, units and dimensions checked, model errors carried, the standard library in the reference engine (numpy
    only in the Phase R backend, on the owner's word). Rigour applies to the general solver; it does not shrink the
    solver to what is easy to prove.

## What this means for the existing rules

The tiers, the book, the rigour sweep, the language and the sandbox stay. What changes:

- A tier adds a theory to the general solver. It is opened by a world the solver cannot yet compute, and it
  closes when the theory's action or equations run through the general path for arbitrary worlds, with the trigger
  scenario among its checks. "The minimum code to pass the trigger" means the minimum general code. A special case does not count.
- "No abstraction before its triggering failure" (CLAUDE.md rule 2) still forbids decoration. It does not forbid
  the general structures the goal needs: a world state of particles and fields, a term interface, a discretizer, an
  integrator interface. The goal is their triggering failure.
- "Every tier starts with a failing test" (CLAUDE.md rule 4) becomes: every tier starts from a world the solver
  cannot compute, written down, and ends with the general path computing it. A test that encodes it is welcome; the
  test is not the deliverable.
- Presets for every scenario stays, as opt-in specialisations over the solver and for the reader's sake
  (principle 6).
- The action is stated or the reason for none (A11.23, A12.4) is withdrawn (principle 8).

## How to tell whether a change serves the goal

Ask of each change:

- Could a user write a world that nobody has written before, and would this change compute it?
- Does the physics come from the law (an action, a density, an equation), or from a formula for one known answer?
- Does matter act on the field and the field on matter?
- If the preset's closed form were deleted, would the run still produce its numbers?

A change that answers no to all four is a special case. It may still be worth having as a check or a lesson; it is
not progress on the engine.

The plan that maps the existing engine onto this goal is `plans/general_solver_rework.md`.
