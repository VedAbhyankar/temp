# The owner's notes of 2026-10-07, and who builds each

The owner reads whatever `main` holds when they pull, so a note may already be in hand by the time it arrives; each
row is checked against `main` first. Work merges as it passes review, in dependency order (a branch that builds on
another merges after it).

The owner read the book and the simulation and gave these notes. Each is a workstream row in `HANDOVER.md` section 8,
built under the ladder (`.claude/skills/delegation/SKILL.md`) and reviewed before `main`. The style rules they add
are in `docs/guides/project-style.md` (word style: no staged framing) and `docs/book/STYLE.md` (a physics book; method choices
justified; representations told apart; history mapped to modern form; paradigm changes made explicit).

## The book (book session, session_014Z4Ea87WCGPedjh4JR8MVP)

1. A physics book. The main text stops narrating the project ("the engine", "the tier", "the code"). Each place the
   simulation implements a passage gets a collapsed "In the simulation" block (`{{sim:...}}`, a closed `<details>`):
   module and function, assumption ids, preset, run numbers. The freed space goes to history, physics and
   mathematics, in more depth and rigour, with worked numerical examples and no padding. Every chapter, starting
   with Chapter 1 and Interlude A, which the owner found hard to follow.
2. Chapter 1 and Interlude A rebuilt around pictures and worked numbers:
   - the number line with a range drawn on it; fractions and spacings shown as tick marks; a logarithmic scale
     drawn and read; the binary world of base 2 shown on a ruler whose ticks halve;
   - exact real, written decimal, binary64 float (its bits, for one example) and quantity (a float range with a
     unit) told apart with the same number carried through all four, before any is used;
   - ulp and fl(x) each introduced on a number they act on;
   - why IEEE 754 binary64 (what the standard fixes that "floats in binary" leaves open: widths, rounding to nearest
     with ties to even, subnormals, the same result on every conforming machine), with a worked example; likewise
     for every numerical method and algorithmic choice in the book;
   - where scalars sit when they later multiply vectors;
   - error propagation animated: the intervals growing through a computation, step by step (an applet);
   - the history of ranges connected to the representation of the real numbers: Eudoxus and Archimedes's bounds,
     Dedekind's cuts, Cantor's and Weierstrass's nested intervals (the owner's "Dirichlet?" points here; the book
     says who did what), and interval arithmetic (Sunaga 1958, Moore 1966) as the computational form of the same idea.
3. Historical statements displayed in their own form and geometry beside the modern equation, mapped term by term
   (what carries over, what was reinterpreted, what was added): Kepler, Galileo, Huygens, Newton and the rest.
4. Chapter 3 (space) and onward richer on vectors:
   - why position is a vector, and what that implies (an origin; a displacement needs none); why velocity is one;
     Newtonian addition of velocities and its failure in relativity (forward pointer to Part X);
   - the kinematic equations in vector form, mapped from their Cartesian components; standard vector notation;
   - 1D, 2D and 3D motion and how each is represented;
   - an x-t graph against an x-y path: the path hides its time parameter, which the x-t graph puts on an axis;
     every change of representation said in words;
   - frames drawn, in 3D where the perspective helps;
   - why the length of a vector is the Euclidean norm (the Pythagorean theorem; the norm that is unchanged by
     rotation), and what other norms (Manhattan, the max norm) would do, with the wacky world below.

5. Circular and curvilinear motion, after vectors and before forces (a later note the same day): the general
   acceleration a = (dv/dt) T + (v²/ρ) N with the tangent, the normal and the radius of curvature, the polar
   components, uniform circular motion as the special case, Huygens's v²/r and his evolutes mapped to the modern
   form. A section of Chapter 3 (or a chapter of its own between space and force), written from the Tier 1 lesson.

## Circular and curvilinear motion (this session, wip/tier1-curvilinear)

A logged re-opening of Tier 1: a prescribed path r(t) with exact derivatives, the intrinsic (tangent and normal) and
polar decompositions with proven ranges, the same from a sampled path by finite differences; presets (uniform circular
motion, a wheel spun up, a car speeding through a bend, the projectile decomposed, the cycloid's cusp, the Moon's
centripetal acceleration, Huygens's De vi centrifuga, an S-bend); sandbox toggles for T, N and the two components
with the osculating circle; lesson, walkthrough and guide page. Kinematics only: nothing from Tier 2 on.

## The guide (book session, with the book)

The guide (`docs/lab/guide/pages/`) becomes the project-specific companion: granular, code-level, the place for what the
book's "In the simulation" blocks point to, keeping the physics, mathematics and history context each page needs.

## The simulation (wave 2 session, session_01FJHgC4uHzZd1Ef3ni2vaCc)

1. Vector views, tier-appropriate: toggles to show and hide each vector (position from the origin, displacement,
   velocity, acceleration, force), a vector view beside a Cartesian-component view of the same motion, and x-t,
   y-t graphs beside the x-y path. Presets that use them.
2. A 3D view for frame changes where it helps (Tier 3 frames, Tier 6 and 7 rotating frames).
3. The norm as a Scene choice, live: the length of a vector by Euclidean, Manhattan or max norm, separately from
   the distance between bodies (already a choice), registered as an assumption and bent through `scene.bend`. The
   wacky world: distances Euclidean, vector lengths Manhattan; run, shown changing live in the sandbox, explained
   (what breaks: rotation changes a speed; energy depends on direction). Every metric control in the sandbox.

## Measurement (speed session, session_01Ejy1kYSwSnQj9oBX1i5Yt3)

How much of a run's time goes to checking, validating and representing quantities (unit checks, range arithmetic,
outward rounding, assumption checks) against the arithmetic of the physics itself: a profile of representative
presets, reported as a table per tier, kept as a tool (`tools/` or the benchmark), and a short section in the book's
Appendix A with the numbers.

## The delegation rules, for other sessions

The ladder, its starting rungs, the review gate and the record are in `.claude/skills/delegation/SKILL.md`; the
agent types are in `.claude/agents/*.md` (worker, worker-high, builder, builder-high, reviewer) and the sub-agent
default in `.claude/settings.json`. Copying those three into another repository's `.claude/` gives a new session the
same structure; the coordinator runs on the strongest model at high effort (`/model`, `/effort high`).

## Later the same day: work and energy, the mathematics, the layout

### The book (book session)

6. Work and energy reworked (Chapters 4 to 7, with Tier 3 to 5's lessons). The general law first, then its
   instances: work as the line integral of a force along a path, ∫ F · dr, its meaning for a force along a curved
   path and for one at an angle to the motion; the work–energy theorem derived from Newton's second law for any
   force; conservative forces defined by path independence, shown equivalent to a force that is minus the gradient
   of a potential (and, in a simply connected region, to zero curl); the potential energy U defined from that work, so
   that K + U is conserved as a theorem, with its conditions; non-conservative forces (friction, drag) and where
   their work goes. Fields and potentials introduced as the general frame, with weight one instance among springs,
   gravitation between bodies, the electric force. The history of momentum and of vis viva: Descartes's quantity of
   motion, Huygens, Wallis and Wren (1668), Newton, Leibniz's vis viva and the controversy, 's Gravesande's and
   du Châtelet's experiments, Coriolis's "travail" (1829), Helmholtz (1847). Either order serves (history first and
   then the general, organised account; or the general law first and then each historical instance mapped to it);
   each chapter says which it follows.
7. Fewer forward references. Each chapter is complete in itself; "a later chapter will show" appears only where a
   later chapter carries a result this one uses, and then once, with the chapter named.
8. The calculus done with rigour, in an interlude or in the chapters where it is first used: the derivative as a
   limit; what v dv means (the chain rule, dv/dt = v dv/dx, and the change of variable it licenses); the definite
   integral as a limit of sums, the indefinite integral as an antiderivative, the fundamental theorem joining them,
   and where the text passes from one to the other, said each time; vectors inside integrals (componentwise in a
   fixed basis; a moving basis differentiated); the line integral, parameterised, with a worked example along two
   paths. Each with numbers.
9. Graphics, design and layout: better figures; the layout bugs throughout the chapters found and fixed (each
   chapter rendered and checked at desktop and phone widths, every figure, table, equation and applet).
11. Once vectors are introduced, the mathematical terms stay consistent with the vector model (`docs/book/STYLE.md`),
    in the book, the lessons and the guide.
10. The book reads as a book throughout; the guide is the project-specific, implementation-level companion.

### The lessons and presets (wave 2 session, after its lessons 2 to 6 row)

Tier 3 to 5's lessons follow the same general-then-specific order, with presets that go past weight: work along a
curved path, two paths between the same points (a conservative force and friction), a spring, a general potential,
a force field whose curl is non-zero, the line integral computed from a run with its bound.

## The nature of interactions: forces and potentials, both views (book session; Tier 2 and 5 lessons, wave 2)

The owner asked for the two descriptions of an interaction presented side by side, as momentum conservation is
(Newton's third law beside the symmetry of space), rigorous and accurate:

1. Force as the cause of change of motion (Newton): the second law m a = F, the third law, the usual derivations
   (the work–energy theorem, impulse and momentum), with the force given by a law of interaction between bodies.
2. Interaction through a scalar potential: for a conservative force, F = −∇U, the force on a body points along the
   steepest descent of the potential energy U at its place, with magnitude the slope there. The force is a field
   of that landscape; the body feels the slope where it is. Equivalences to prove: path independence of work ⇔
   F = −∇U ⇔ zero curl in a simply connected region; a pair potential U(|r₁ − r₂|) gives equal and opposite central
   forces, so the third law and the conservation of momentum and angular momentum follow from the potential's
   symmetries (translation, rotation), which is the bridge to the Lagrangian and Hamiltonian view and Noether's
   theorem (1918).
3. The correction to state plainly: a body under F = −∇U does not move by gradient descent. Gradient descent,
   dx/dt = −∇U, is a first-order law (the overdamped limit, a body in a very viscous fluid, Stokes drag; close to
   Aristotle's physics, velocity proportional to force). Newton's law is second order, m d²x/dt² = −∇U: the slope sets
   the acceleration, so a ball rolls through the bottom of a bowl and up the other side, and energy K + U is
   conserved. Both shown in the simulation, side by side on the same landscape (a preset: the same bowl, Newton's
   ball oscillating and the overdamped ball sliding to the bottom), with the overdamped limit derived from a drag
   term.
4. The limits of the potential view: friction and drag have no potential; the magnetic force depends on velocity,
   does no work and has no U, though it has a generalised (velocity-dependent) potential in the Lagrangian; time-
   dependent potentials do not conserve energy; fields that carry energy and momentum (Tier 11c) make the
   instantaneous potential an approximation (spec A5).
5. History: Newton's forces (Principia, 1687); Lagrange's potential function for gravitation (1773–1777), Laplace's
   equation (1782), Green's "potential function" (1828), Gauss (1840); Hamilton (1834–35); Noether (1918).

## Every historical example a preset; the book illustrated from the simulation

1. Every historical example in the book and the lessons has a preset that shows that example as it was: its
   apparatus, its numbers, its dates (Galileo's inclined plane and folio 116v, Huygens's pendulum clock, Newton's
   cannonball and Moon test, Cavendish's balance, Foucault's pendulum, Atwood's machine, Robins's ballistic pendulum,
   and every other). The audit is `docs/project/plans/historical_presets.md` (this session): each example, where the text
   cites it, its preset if one exists, and what a missing one needs; the missing ones are built by tier.
2. The book carries screenshots of the simulation at chosen moments, each illustrating the point its passage makes
   (the ball at the top of its arc with its velocity and acceleration vectors drawn; the Euler orbit after one turn
   beside the true one). Built by a script from the preset at the stated time, rendered headless, stored as local
   files in the repository, captioned with the preset's name, the time and the numbers the run gives (book session).

