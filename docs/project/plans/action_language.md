# The language of the action (owner note 170, go given 2026-12-04)

> The goal (2026-12-25, the owner's word): a general physics world simulator and solver from first principles,
> evolved to include numerical methods; not replicating known experiments or implementing just enough for known
> phenomena. It binds this file and every plan: `docs/project/GOAL.md`. The engine is mapped onto it in
> `docs/project/plans/general_solver_rework.md`. Where this file differs, the goal wins.

The scene language describes a world the way mechanics does: a configuration space, an action on it, and constraints.
The compiler reduces every program to that form, derives the equations of motion from Hamilton's principle, and
checks the world against physical principles. The engine's laws are already named functions; the language now
resembles the theory in the same way, simulating the laws directly.

## 1. What a world compiles to: the action IR

A program lowers to one record, `ActionWorld` (simulation/language/action.py):

- Coordinates hold the degrees of freedom and the space they live in (a particle's place in 1, 2 or 3 axes; an angle;
  a generalized coordinate the program names).
- Kinetic terms give `½ m |v|²` per particle (from `mass` and the axes), or a term written by hand where given.
- Potential terms hold a planet's field `−G M m / |r − R|`. A uniform field `−m g·r`. A prescribed acceleration of Tier
  0 (`a 2 m/s²` with no mass) as the uniform field per unit mass, `L = ½|v|² + a·x`. A spring `½ k (|r₁ − r₂| − ℓ)²`. A
  term written by hand.
- Constraints hold holonomic equalities `f(q, t) = 0` (a rod, a track, a prescribed path; a path that fixes q(t)
  entirely leaves zero degrees of freedom: a rider is a fully constrained body), and unilateral ones `g(q) ≥ 0`
  (the ground).
- Non-variational parts, each labelled as such, hold a Rayleigh dissipation function (Lagrange–d'Alembert), a force
  given with no potential, an impact law at a unilateral constraint (restitution; `rest BODY from WATCH` is a
  perfectly inelastic impact), and a body held at rest.
- Initial data, watches, stops, shows and evidence stay unchanged from today's programs.

The equations come from `physics.analytical.lagrangian.LagrangianSystem` (A10.1), which already takes places and a
potential as functions and differentiates them with `mathematics.calculus.Dual` and `mathematics.numbers.Jet`. The
compiler builds those functions from the program's terms. Holonomic constraints are eliminated by generalized
coordinates where the program or a rule gives them (a rod of length ℓ gives an angle), else handled by Lagrange
multipliers. Every number stays a proven enclosure, as today.

## 2. The surface: one language

Today's rows stay valid and lower to action terms: `body` with `x`, `v`, `a` becomes a particle with a uniform-field
potential; `planet` becomes a field term; paths become constraints. New rows:

```
theory newtonian                    # its principles: Galilean relativity, absolute time, action at a distance (A5)
particle Bob
  mass 1 kg
  place (0.8 m, -0.6 m)
  velocity (0 m/s, 0 m/s)
anchor Pivot at (0 m, 0 m)
constraint rod: |Bob - Pivot| = 1 m
potential spring: 1/2 * 40 N/m * (|Bob - Pivot| - 1 m)^2
lagrangian extra: ...               # a term by hand, of the coordinates, their rates and t
dissipation 1/2 * 0.3 kg/s * |Bob.v|^2    # Rayleigh; non-variational, labelled
```

Exact spellings follow the existing grammar (simulation/language/tables/functions.toml, parser.py); this block is the
intent, the lane fixes the forms and records each in docs/language.

## 3. The principles report (the validation)

`python tools/world.py principles FILE` and a "Principles" section in the sandbox Guide, read from the action:

- Symmetries and what they keep (Noether): time shift → energy (the Jacobi integral where the Lagrangian has no
  explicit t but constraints move, e.g. a bead on a turning hoop); translation → momentum; rotation → angular
  momentum. Each claimed quantity is then checked over the run with `physics.analytical.noether.verdict`.
- The framework's invariance: kinetic `½m|v|²` with potentials of relative places only gives Galilean invariance. An
  external field held fixed breaks boosts and reports that break (the planet held still: an idealization, small parameter m/M).
- Well-posedness checks that the kinetic term is positive definite (a negative mass fails: runaway) and the energy is bounded below. For
  central powers, it reports Bertrand's theorem (closed bound orbits only for 1/r and r²) and Ehrenfest's dimension argument.
- The non-variational parts appear by name with their effect on the kept quantities (dissipation lowers E).
- The regime computes each limit's small parameter from the run with the model error it implies (note 72):
  v/c (Newtonian kinematics), G M/(r c²) (weak field), m/M (fixed planet), and the step's declared error.
- The assumptions a run relies on group into principles, limits (each with its small parameter) and idealizations. They
  map from the registry ids for the tiers covered (the registry itself is regrouped later).

## 4. The integrator follows the principle

A variational integrator discretizes the action (Marsden and West, Acta Numerica 10, 2001). Störmer–Verlet, already
`physics.analytical.integrators.stormer_verlet`, is one, and by the discrete Noether theorem it keeps the momenta of
every symmetry exactly. It is the default for action worlds. A constant acceleration (Tier 0) stays exact.

## 5. Coverage of the first milestone (A1)

- Every program of Tiers 0 and 1 (94) lowers through the action IR with today's syntax, with runs equal to today's
  within their ranges (`tools/language_parity.py`) and a principles report for each.
- Showcase worlds, written with the new rows in worlds/action/, each open and play in the sandbox:
  1. a pendulum made by a rod constraint (no angle given by hand);
  2. a bead on a hoop turning at a set rate (rheonomic: E not kept, the Jacobi integral kept);
  3. a Kepler orbit (rotation → angular momentum; Bertrand: closed);
  4. two masses on a spring in space (translation → momentum; boost invariant);
  5. a damped oscillator (Rayleigh: non-variational, E falls at the rate 2R);
  6. alternate universes: a negative mass (refused as ill-posed, or run with the runaway shown) and an
     inverse-cube attraction (Bertrand: no closed orbits; the orbit precesses or spirals).
- Docs add a tutorial chapter "The action", reference rows, and error pages for the new refusals.

Out of this milestone: the other tiers (they follow tier by tier), fields and continua, relativity and quantum
evaluations of one action (classical stationary path now; the sum over paths later), mixing frameworks.

## Decisions (milestone A1, 2026-12-04, item 94)

Each choice the plan left open, taken by the lane with its reason; the owner may overrule any of them.

1. Tiers 0 and 1 keep the engine's exact steppers. A term the Scene already steps exactly (a uniform field in closed
   form, the planet's field by its own law) lowers from the ActionWorld to the Scene's call with the term's data, and
   the Euler-Lagrange accelerations of LagrangianSystem are checked against the Scene's at the start (they agree within
   their ranges in all 94). Reason: parity is bit for bit, and a second integrator would differ in the last bit. The
   closed form is the exact solution of the Euler-Lagrange equations of L = 1/2 |v|^2 + a . x.
2. A world written with the action's rows lowers to one Scene call, `add_action_system`, whose system the run builds
   from the ActionWorld's JSON (`simulation/action_world.py`, a W1 `build`), and the Scene steps it as a Tier 10 system.
   Reason: the form stays plain data, and Tier 10's integrators, readings and phase view serve it at once.
3. The surface: `constraint NAME LEFT = RIGHT`, `potential NAME EXPR`, `lagrangian NAME EXPR`, `dissipation NAME EXPR`,
   with `distance(P, Q)` and `dot(a, b)` in place of `|P - Q|` and `|v|^2`. An anchor's place in its block. Reason: the
   grammar has no `|...|` and no `:` in a phrase, and `at` begins a sample.
4. Elimination: A1 eliminates `distance(P, A) = l` (a particle and an anchor in a plane) by the angle from straight
   down. Any other constraint is E445, and the program names a `coordinate` and writes the particle's `place_by` instead
   (the turning hoop). Lagrange multipliers wait for a world that needs them.
5. Rows live in tier10.toml (the Lagrangian is Tier 10, D28). The codes are E440 to E447, phase types (E2's family rule
   puts E2xx in syntax).
6. A Rayleigh function makes the system step by RK4, and an indefinite M (a negative mass, A2.2 bent) is solved by
   elimination and stepped by RK4: a variational step drops the force or needs a positive M (A10.9).
7. A negative mass is refused (E446) unless the program bends A2.2. The bent world runs and the report calls it
   ill-posed. Reason: the registry's A2.2 is the switch for negative mass already.
8. The principles report judges each symmetry at states of the run and at a generic probe beside the start (and, for a
   scheduled field, while it acts), so a symmetry the start holds by its place alone is not taken for L's own. The
   sandbox's Guide shows the report judged at the start, `tools/world.py principles` checks it over the run. A world's
   promises in the Systems panel are judged at the same probe.
9. Tiers 0 and 1 readings are compared as quantities with their ranges (E at the start against E at the stop). A body's
   state after an impact at its watch is not compared.

## Decisions (milestone A1, part B, 2026-12-04, item 94)

10. Decision 1 is replaced: a body with a mass in Tiers 0 and 1 steps by Störmer–Verlet on its action (`step_by_action`,
    A10.9), the accelerations from `action_world.particle_system`'s Euler-Lagrange equations in the proven arithmetic. A
    body with no mass and a given a(t), and a prescribed path, keep the exact closed form: each is a constraint that
    leaves zero degrees of freedom, so nothing is left for an integrator to find. Reason: the action drives the motion
    wherever there is motion to find. Where the motion is given, the closed form is the exact solution.
11. The Verlet body stays a Scene body (watches, readings, evidence and the calculator's check unchanged) in place of a
    Tier 10 system in the Lagrangian component. Reason: the watches and the evidence read bodies. The step costs one
    proven Euler-Lagrange evaluation (0.4 ms), against 20 ms a step for the Scene's World with velocity Verlet, which
    carries its ranges by sensitivities.
12. The truncation of each Verlet step is an estimate added to the ranges, h^2/6 |a1 - a0| in place and h/6 |a1 - a0| in
    velocity (A5.6); the bound is unproven. Reason: Verlet's local error is O(h^3) times the change of the pull, and these
    overstate it. The calculator's proven A5.28 bound checks the body every step.
13. Parity under `--action` is "equal run within ranges" (`compare_readings_within`): the preset side runs with
    `action.STEP_BY_ACTION` off, the program side with it on.
14. The principles report derives its assumptions from the world (particles and axes, fields, constraints moving or
    fixed, the integrator the run used, the non-variational parts). A0.3 is listed only for a world nothing outside
    drives, and an open system names what does work on it.
15. A watch on an action world's particle (`Bob.x`, `Bob.v.x`) or a rod's angle (`Bob.theta`) makes the same call as a
    body's, watch_position or watch_velocity, with an ActionPart for the body (simulation/action_watches.py). Its event
    is found on each substep's quintic of Hermite's form. Its window is Richardson's estimate from runs at h, h/2 and
    h/4 (decision C1), labelled an estimate (A10.10, A10.14).
16. ROD_PENDULUM watches `Bob.v.x reaches 0 m/s`, not `Bob.x reaches -0.6 m`: at its turning point x touches -0.6 m
    without crossing it, and the step's error decides whether the run reaches it at all (it does not, by 1e-7 m). The
    velocity crosses zero there, cleanly. Its window, 1.02908951280 to 1.02908951330 s, holds the half period of its own
    L (the radial pull: 1.0290895130421 s, RK4 at 1e-3 and 5e-4 s agreeing to 7e-13 s). A uniform pull's 1.0290897 s is
    another L and lies outside it.
17. `world.py check` on an action world names its own integrator in place of the Scene's default (A10.9). The principles
    report lists constraints under their own heading: ideal, they are variational (d'Alembert).


## 6. Milestones A2 and A3 (owner, 2026-12-04: focus on the language and get it done)

### A2, phase space in the language

The principles report gives the Hamiltonian (Legendre transform,
physics/analytical/hamiltonian.py) and whether H equals E (the turning hoop: H is the Jacobi integral, E is not kept).
The step's symplectic defect measured (integrators.symplectic_defect). Liouville's theorem shown on a small cloud
(cloud.py). New rows: `hamiltonian` (a world written as H(q, p)), `show phase_portrait` (q–p, with the separatrix where
one exists), `show section` (a Poincaré section, section.py). A world: the driven pendulum, its section showing the
passage to chaos.

### A3, the tree of theories

The root is the Core Theory, the Standard Model coupled to general relativity as an
effective field theory, its action S = ∫ d⁴x √−g [R/16πG − ¼F² + ψ̄iD̸ψ + |Dφ|² − V(φ) + Yukawa terms], evaluated by the
path integral. Classical least action is its limit ħ → 0. Named gaps beside it: neutrino masses, dark matter, the
matter–antimatter asymmetry, dark energy as an unexplained constant. The tree (data, with sources): each node a theory
and its action. Each edge a limit with its small parameter and first omitted term (S/ħ ≫ 1 to classical fields; GM/rc²
to weak-field gravity with post-Newtonian corrections; v/c to Newtonian mechanics; idealizations to rigid bodies and
contact; coarse-graining to thermodynamics).

Fitted laws (restitution, friction, drag) marked as not derived from the root. `theory` names a node (inferred where the
program names none). The principles report walks from the node to the root, computing each edge's small parameter from
the run with its leading correction, and refuses where a parameter is not small. The assumption registry's ids map onto
the edges and idealizations. The engine steps only the nodes it implements; the root stays a stated reference node.

## Decisions (milestone A3, 2026-12-04, item 94)

1. Where the tree lives: `physics/theories/` (tree.py, mapping.py), declared Tier 19, the top of the ladder, since its
   nodes name every tier up to the Core Theory. The run's readings and the inference are
   `simulation/language/regime.py`, the command `tools/world.py theory FILE`. Reason: the layers (physics reads no run;
   the simulation reads both).
2. The refusal rule is the model error's (docs/guides/data.md, item 72). No threshold enters it: a limit is refused
   where its parameter reaches the radius of its expansion, where the terms stop decreasing (v/c at 1; |U|/(m c^2) at
   1/2, the horizon of A15a.1; the rest at 1), on the line of the new A19.7. Below it the walk reports the leading
   correction. So a Newtonian particle at 0.5 c is reported with its (v/c)^2/4 = 6 % correction, and one past c is
   refused.
3. Which theory a run needs is infer's question: the cheapest node (Newtonian, post-Newtonian, special-relativistic,
   quantum mechanics, classical fields, the Core Theory) whose every term to the root has its correction, times the
   motion's extent, below the run's precision. The precision: the widest range of a body's place at the stop. Else the
   step's reach, the largest |a| dt^2/2. Else the binary64 resolution of the extent. `--precision` overrides it.
4. The weak-field parameter is |U|/(m c^2), the binding energy over the rest energy, read from the system's potential.
   It is G M/(r c^2) for gravity and needs no reading of G M from a term written by hand.
5. The classical limit's parameter is hbar t/(m L^2), a wave packet as wide as the motion's extent L spreading over the
   run (Feynman and Hibbs 1965, problem 3-1). Hbar/S with S = m v L vanishes at rest and fails at a turning point.
6. The parameters and corrections are labelled estimates in binary64 at nominal values. A coefficient of order one where
   no source computes it is printed "of order". The tree judges the regime. The run's own ranges stay proven.
7. Mapping: an assumption is a limit (an edge), an idealization, a principle, or the engine's method (arithmetic, units,
   steps, conventions: no claim about nature). Fitted laws (A0.45, A0.50, A7.6, A7.23, A8.1, A8.3, A8.24, A9.27) are
   marked not derived from the root. m/M is read only where the source is a planet of the registry.

## 7. Milestone A4: mixed worlds and the map of validity (owner, 2026-12-04)

A node's domain of validity is the region of state space where every edge above it has its leading correction below
the run's precision: D(node) = { state : ε_e(state) < precision for each edge e from the node up }. The domains and
their boundaries (the edges of validity) make a map over state space. A world's run traces a path through it.

- Subsystems live at their own nodes. A mixed world declares subsystems (bodies, a gas, a floor, a field). The compiler
  places each at the lowest node whose domain holds its states, on both axes (fundamental limits; coarse-graining).
- A subsystem can cross an edge mid-run. The runtime watches each subsystem's small parameters. When one nears its edge the
  subsystem hands over to the node above, by a stated state map (Newtonian momentum to relativistic momentum; a
  continuum cell to particles by sampling, lossy and labelled), with hysteresis so it does not flap. It may hand back
  down when the parameter falls. Precedent: adaptive resolution in molecular dynamics (AdResS, Praprotnik, Delle Site
  and Kremer 2005), hybrid DSMC–Navier–Stokes solvers, the heterogeneous multiscale method (E and Engquist 2003).
- A coupling between subsystems at different nodes takes the theory of their lowest common ancestor in
  the tree and conserves energy and momentum across the interface. Where no ancestor gives the coupling derivably
  (classical with quantum: QM/MM, Warshel and Levitt 1976, couples them by an approximation), it is labelled an
  approximation with its own model error.
- A program may force a node out of domain (god mode). The compiler reports the intervals of the run that lie
  outside that node's domain and the error accepted there.
- Each run produces a validity map: for each subsystem, its node over time, each edge crossed and its margin, as a
  terse table from `world.py theory --map` and a band under the sandbox's time bar.

## Decisions (milestone A, part C, 2026-12-04, item 94)

C1. The doubled Richardson estimate of an action watch's event (decision 15) is replaced. The undoubled window was
centred at the main run's time with half-width the estimated error, which puts the truth on the window's edge, so any
higher term put it outside (5e-10 s on ROD_PENDULUM). Now the system also runs at h/4 (the quarter run, kept only for an
action world). Each run's event time t1, t2, t4 is found on its own substep's quintic.

The order-p term is eliminated twice, R_a from (t1, t2) and R_b from (t2, t4). The event is reported at R_b with the
window
    |R_a - R_b| plus the widest interpolation estimate. Derivation: with e_a - e_b = R_a - R_b and |e_b| <= |e_a|/2
    (the order-r term, r = p + 2 for a symmetric step, falls by 2^r), |e_b| <= |R_a - R_b|. The asymptotic range is
    checked on the leading term, (t2 - t1)/(t4 - t2) >= 2, else the window is infinite. No factor. A proven bound
    (Verlet's local truncation by interval Taylor remainders, accumulated by the step map's Lipschitz constant) was
    weighed and left: its growth factor exp(L t) widens ROD_PENDULUM's window to about 1e-5 s, and the a priori
    enclosure of each step for a general action world is a sprint of its own; it stays open.
C2. The two axes live in `physics/theories/grid.py` beside the tree: axis one is the tree read as a graph (Newtonian has
two parents, post-Newtonian and, gravity off, special-relativistic, by (v/c)^2/4), axis two the grain (particles;
continuum by Kn^2 and 1/sqrt(N); lumped by tau/t, Incropera's lumped capacitance). A place is a pair. Its domain of
validity is every term above it on both axes, its margin the precision share over the largest correction (A4's
predicate). A coupling lives at the lowest common ancestor, and one that meets only at the Core Theory (classical with
quantum) is flagged not derivable.

STATE_MAPS hold the map across Newtonian <-> special for A4's handover. The tree's own infer is unchanged. Reason: A4's
runtime needs a predicate per place and a lowest common ancestor. The tree's single parent could not give Newtonian ->
special. C3.

Surface: `subsystem NAME` (capacity, temperature, relaxation, grain lumped) and a `dissipation`'s block slot `into
NAME`. The motion is the implicit subsystem at (theory, particles). Reason: no new grammar; a block slot. C4. The energy
a dissipation takes, P = q_dot . dR/dq_dot by one dual, is integrated per run (h, h/2, h/4) by the trapezoid with
Euler-Maclaurin's end correction (order four, as RK4).

T = T0 + U/C. P >= 0 checked on A19.8's line every substep. The balance E0 - E - U closes by C1's Richardson rule.
(FRICTION_HEATS_FLOOR stopped at 0.4 s, before the first turn; D3 lifts it.)

## Decisions (milestone A4, 2026-12-04, item 94)

A4.1. `theory adaptive` with a block `precision SHARE` builds the world in each stepped theory of axis one (Newtonian,
special-relativistic: action_world.VARIANTS), starts it in the cheapest whose domain holds its start, and after each
Scene step reads its margin (simulation/handover.py). The share is the program's, as a relative precision, since the
precision of a run is not known before it runs. A4.2. Hand up where the margin falls to 1, along a binding edge whose
parent the engine steps (a term that binds on two edges, Newtonian -> post-Newtonian and -> special, goes to special;
post-Newtonian is not stepped by the action). Hand down where the theory below holds again with its correction falling
over the step: the falling condition is the hysteresis, no band enters.

The crossing time is the margin's linear interpolation over the step, an estimate. The handover itself acts at the
step's end. A4.3. (Replaced by D1.) The state map kept x and v and recomputed p, so p jumped by gamma (x 1.02065 at v/c
= 0.2). A4.4.

The special-relativistic kinetic term is m c^2 beta^2/(1 + sqrt(1 - beta^2)) (no cancellation at small v). Its Legendre
transform is inverted in closed form, v = p/sqrt(m^2 + p^2/c^2), so special stepping holds free particles alone in
Cartesian coordinates (a constraint or a coordinate is refused). It steps by the implicit midpoint rule (A10.9: M moves
with v). A4.5. `world.py theory --map FILE` prints the stretches (subsystem, theory, from, to, margin at the end) and
each crossing (time, step, edge, parameter, correction, share, margins, map). A world in one theory prints its
subsystems' places, couplings and the energy balance.

C5. `world.py theory --verify` runs an action world in each theory the engine steps it in (Newtonian, special) by
replacing its JSON's theory, measures each neighbour pair's largest distance apart over the run, and picks the lowest
theory whose measured difference is within the precision. A Scene body (Tiers 0 and 1) is stepped in Newtonian alone, so
it is chosen by its estimate. The observable is the particles' places, so FAST_PARTICLE, coasting at c/2, measures 0 m
against an estimate of 9.37 m: the estimate bounds the kinetic energy's correction, which a coasting place never feels.
C6. The 12 corpus programs of Tiers 5, 8, 13b and 15a that failed print-and-relower were not in canonical order: the
printer moves settings of one phase (planet before relativity, restitution after the bodies) and the form keeps the
source's order of its constructs and of one phase's calls, which carry no meaning between independent settings.

The programs are written in canonical form (fmt), so printing them is the identity. The printer is unchanged. Left open:
the printer folds a trailing `# not yet` comment into the body block above it.

## Decisions (milestone A4, part B, 2026-12-04, item 94)

D1. The handover maps phase space: each run's (q, p) carries over and the new theory derives v (grid.STATE_MAPS).
Reason: the canonical momentum is continuous. Under one force both theories obey dp/dt = F, so p = F t in each. Up the
edge v = p/sqrt(m^2 + p^2/c^2), so v drops by 1/sqrt(1 + beta^2): x 0.980555 at v/c = 0.2001 on
PROBE_PAST_POINT_THREE_C.

Its final v/c is 0.707351, within 8e-6 m/s of the exact v = F t/sqrt(m^2 + (F t/c)^2). The window is Richardson's |R_a -
R_b| (0 here: implicit midpoint is exact for p under a constant force) plus the rounding of n steps, n eps |v| (1.4e-4
m/s). The Newtonian stretch has no error in p, so the map loses nothing. D2. The top stretch's margin is read against
the edges above it: special -> classical fields by |U|/(m c^2), and classical fields -> Core Theory by hbar t/(m L^2).

U is the planet's pull from its centre, G M/(R + h). It is the only potential the rows mark as gravity. A `potential`
row's zero is the program's, so its |U|/m measures nothing and reads 0. The quantum term takes the lightest mass, the
time since the start and L the farthest displacement from the start. The map names the binding term:
PROBE_PAST_POINT_THREE_C ends at 8.79e+51 (hbar t/(m L^2)).

D3. Coulomb's friction is set-valued at rest (A19.10), with event-driven steps and no smoothing. A regularization
(tanh(v/eps)) is stiff at small eps and leaves creep of order eps. The event-driven solution is the exact solution of
the set-valued law (Moreau's sweeping process in one dimension; Pfeiffer and Glocker, Multibody Dynamics with Unilateral
Contacts, 1996, chapter 7). Within a slip RK4 steps the smooth force.

Where q_dot . d falls to zero, bisection on the step's length finds the stop to float spacing. Q_dot is set to 0. The
stick test is f . w <= R(w). Each run (h, h/2, h/4) finds its own stops, and the ledger integrates each piece with the
force held through the stop, so the balance keeps order four. FRICTION_HEATS_FLOOR (spring now 50 N/m, run to 2 s) turns
four times and sticks at x = 0.00406651 m at 1.0849 s, 7.5e-13 m from the closed form.

The sheet's U is the mechanical loss to 6.4e-11 J. The balance closes: 6.1e-14 +- 1.8e-13 J, ratio 15.3 (order 4: 16).
D4. Special-relativistic stepping holds any potential of the rows. The defect was in the implicit midpoint's stop test.

It compared each Newton correction to the largest |z| over q and p together, so a momentum of 1e6 kg m/s beside a place
of 1 m was held to the place's rounding and failed to converge. The test is now relative within each block, q and p.
SPRING_PAST_POINT_THREE_C (1 kg, 1e17 N/m, A = 1 m) hands up at v/c = 0.2, down near the turn and up again, with its
force kept. Its peak 0.766253 c matches gamma = 1 + E/(m c^2) from the handover's (q, p) to 1e-6. Against the exact
start it differs by 7e-5: the Newtonian stretch's model error, within the share.

## Decisions (milestone A4, part C, 2026-12-05, item 94)

A4.6. Out of domain (god mode). A program that names `theory newtonian` or `theory special` forces that node. After the
run, each particle's margin in the forced node's domain is read at every step (handover.readings: the particle's own
speed, mass, reach and pull), at the program's `precision` where it states one, else at the share 1e-3, labelled
"default". A stretch is a run of steps with margin <= 1.

Where a stretch exists, the same program runs as `theory adaptive` at the same share, and the error accepted is the
largest distance apart of the particle's places and of its speeds, sample by sample, within the stretch, a measurement.
`world.py theory --map` and `world.py run` print it. PROBE_FORCED_NEWTONIAN: outside from 0.6 s to 3 s, 7.71e7 m and
8.79e7 m/s apart at the end (Newton's v passes c at 3 s, where the margin reads 0). A4.7. Each particle of an adaptive
world is a subsystem of its own on axis one and crosses alone; no new grammar. The world holds one system per tuple of
the particles' theories (action_world.Variants, built when a handover first needs it).

Its kinetic term is each particle's own, 1/2 m v^2 or m c^2 beta^2/(1 + sqrt(1 - beta^2)), and the inverse Legendre map
is each particle's own (v = p/m, or v = p/sqrt(m^2 + p^2/c^2)). A row that joins particles is a coupling. It lives at
the lowest common ancestor of the highest place each particle reached (grid.lca), special relativity for Newtonian with
special, where a potential row is the instantaneous action at a distance of spec A5. The balance across it, read from
the Scene's steps: the third law (the row's forces summed over the particles, a share of its largest), each particle's
impulse through it by the trapezoid, the total momentum against the outside rows' impulse, H within each stretch on the
scale of the largest p^2/2m, and H's jump at each crossing as a share of p^2/2m (the edge's model error, (v/c)^2/4 at
the crossing). PROBES_ON_A_SPRING (1000 kg each, 1 N/m, the lead pushed by 1e11 N): the lead hands up at 0.5996 s, the
trailer stays Newtonian to 3 s (margin 2.3e4); third law 0.

Sum p - F t = 0.0059 kg m/s of 3e11. H drifts 2.5e-10 and 5.5e-9 of p^2/2m in the two stretches and jumps 0.0098 of
p^2/2m at the crossing. A4.8. A handover rebases the kept quantities' start at the crossing: each theory keeps its own
H, so the Noether table judges each stretch from its crossing on, and H's jump there, the edge's model error, is logged
with the handover and shown in the map. Before, the jump (1.77e16 J on PROBES_ON_A_SPRING, 0.0098 of p^2/2m) flagged the
energy as broken in the sandbox.

A4.9. The sandbox's band (viz/theory_band.py) sits under the run bar, one 12 px row a subsystem, Newtonian pale blue,
special relativity orange, the run's end (its stop time) at the right, each crossing a red tick. Hovering a tick shows
the edge, the parameter's value, the correction against the share and the margin across the step. Hovering a stretch
shows its theory and its margin at its end. It reads simulation.handover.band(scene) and hides where no system hands
over.

A4.10. ROD_PENDULUM's watch test failed on main from a defect in the code; the expectation holds. The stage split
(pipeline's lower_stage) dropped action.with_its_integrator, so a world of the action's rows kept the Scene's default
integrator name (explicit Euler) in its form while the world was stepped by its own. Restored in lower_stage. The
watch's window holds the world's own half period, 1.0290895130 s, and is under 1e-9 s wide.

A4.11. The reference's entries for `theory`, `dissipation` and `subsystem` carry prose: a construct row may hold
`semantics` and `constraints` texts (simulation/language/tables.py), printed by tools/language_docs.py under its
headings, written in ASD-STE100 sentences. The specification gives 5.15 to 5.17 in its own form. Left open: E447 is
emitted for an adaptive world with no precision, and the error table names E447 for another refusal (an expression the
action cannot hold). One of them needs its own code.

## Decisions (milestone A2, 2026-12-05, item 94)

A2.1. The principles report has a section "Phase space (Hamilton)". It gives H = p . q_dot - L at p = dL/dq_dot and says
whether H = E: H = E where the places hold no t. On a moving constraint H is the Jacobi integral and E is not kept
(TURNING_HOOP: H = -0.1091654544 J kept to 3.6e-10, E from -0.0632 J to -0.0610 J). After a run of a world of the
action's rows it measures, at the start, the Scene's substep map: max |Phi^T Omega Phi - Omega| against a labelled
rounding estimate 4 (2n)^2 EPS max(1, |Phi|)^2, and det Phi - 1.

Liouville: a loop of 32 states about the start (half-axes 1e-3 of the start's scale in q1 and p1, the p scale at least
sqrt(2 M11 |H|)), carried 200 substeps or the run's count. The polygon's own area moves by O(N^-2) as the loop bends, so
the report gives the change of the curve's area by Richardson's rule on the change itself (loops of every point, every
2nd and every 4th) and bounds it by that rule's own error plus count x 16 EPS of the area, an estimate. Hoop: change
-1e-9 of the area, bound 1.5e-8. The damped oscillator (RK4): -0.15, "falls". The Guide (no run) gives H and H = E and
points to tools/world.py principles for the rest.

A2.2. The report's figures go through table.num and table.span: a quantity with a range prints "value [low, high]" to
the range's leading figure. One with no width and a float print 10 significant digits with no exponent padding. The
Guide's "-1e+11 (+- 0)" is gone. A2.3.

A `hamiltonian NAME expr` row writes the kinetic part as H(q, p, t); `p(q)` is the momentum conjugate to a `coordinate`
row's q, in J s (a coordinate is of dimension 1). The particles' masses then add no 1/2 m |v|^2. The potential rows and
the planet's pull add to H as to any world. The compiler takes H0, g = dH/dp and K = d2H/dp2 at p = 0 by nested duals
and steps L = 1/2 q_dot.K^-1 q_dot - g.K^-1 q_dot + 1/2 g.K^-1 g - H0, H's Legendre transform, so the integrators, the
report and the watches need nothing new. Reason: one machine for both forms, and Hamilton's equations of the H written
are those of its L.

A10.4 on the line: K positive definite (Cholesky) and H at a probe p = K^-1/2 equal to its quadratic form to 1e-9 of H's
scale, at the start. A failing world stops with E801. A coordinate starts from `start` and `rate`; p follows. The report
compares dH/dp and -dH/dq of the H written with the compiler's at the start (PENDULUM_BY_HAMILTONIAN: 0 and 0). That
world turns back in [1.0290895128, 1.0290895133] s, the window of ROD_PENDULUM.

A2.4. A world of a `hamiltonian` row steps Hamilton's equations from H itself (ActionSystem.hamiltonian, velocities,
phase_velocity: one seed a component). The Legendre transform to L stays for the momenta at the start and for the
report. Reason: the run logs H every step, and through L it cost 21 ms a step on DRIVEN_PENDULUM. Direct, 2.6 ms (1.8 ms
with the masses' own T). d2H/dp_i dp_j is taken only where one additive term holds both momenta.

A2.5. `show phase_portrait` and `show section` are header words (Preset.SHOWS; a program that is no preset reads them
from its header, viz/programs.py). Each gives the one panel the phase view's whole area. The portrait's grid and the
separatrix are simulation.action_world.portrait: the saddles are sought on the curve q_dot = 0 within 2 pi of the path
for an angle (three widths of it otherwise), where p_dot passes from - to +, each by 60 bisections. The nearest on each
side of the path and any inside it are kept, the range widened to hold them and the separatrix's widest p (H quadratic
about p*). The section is simulation.action_world.section_points: the stroboscopic map of a world whose every cos(omega
t) or sin(omega t) has one omega, the run's own states at t = k T where T is a whole number of steps to 1e-6 (else
refused with the reason).

An angle wrapped to [-pi, pi). Both are read in simulation/, drawn in viz/. These sit in action_world.py, inside this
lane's files. Lagrangian_systems.phase keeps its own grid. Screenshots:
docs/language/screenshots/show_phase_portrait.png (ROD_PENDULUM: separatrix H = 9.82202 J through +-pi),
show_section.png.

A2.6. worlds/action/DRIVEN_PENDULUM.scene: three 1 m pendulums, each pivot moved as X = -A cos(pi rad/s t) (T = 2 s,
near the free period), A = 5 mm, 6 cm, 30 cm, written as one `hamiltonian` row in the pivot's frame, the shaking a
potential m A omega^2 cos(omega t) x. Start 2.5 rad at rest. Step 5 ms (T = 400 steps; omega h = 0.016, Stormer-Verlet's
energy error ~ (omega h)^2/24 = 1e-5 of E, below the structures shown), 60 periods. From the run: each energy at the
section spreads by 0.11 J, 1.5 J and 24 J. The third passes the separatrix m g l = 9.82 J (from -4.2 J to 19.5 J) and
turns over.

The sign sits in the drive's phase since a phrase does not open with a negated factor. Screenshot:
docs/language/screenshots/DRIVEN_PENDULUM.png. A2.7. E447 keeps the expression the action cannot hold (a sample, a
record, a member other than v and the axes, more than one expression). An adaptive world with no `precision` is E448
(types, action A4), with its row in codes.toml and language_spec.md 4.4 and the golden
tests/language/golden/E448_adaptive_without_precision.

The specification's 5.15 names E448. The table holds 100 codes.

## Decisions (milestone A5, Tier 2 through the action, 2026-12-05, item 94)

A5.1. An action watch has no object ids: it names an ActionPart. `readings.watch_label` reads the part's name and gives
the unit from the kind (m, m/s; a coordinate has dimension 1). Before, a world with an action watch (ROD_PENDULUM)
stopped the sandbox with an IndexError. Now 14 of 14 action worlds open (tools/screenshot.py sandbox FILE stop). A5.2.
`pi` is a constant: a row of functions.toml with no arguments, `constant = true` and a `source` (binary64 math.pi, +-
half an ulp, mathematics.angles.PI).

The parser reads a bare constant as a call with no arguments, so the checker's names and types need no change (names.py
and check.py are another lane's), and the printer writes it bare. A unit follows a number only: `pi * 1 rad/s`. The
reference has a table "Constants". The specification gives it under S17. A5.3.

A reusable expression is a `let`: a let of the program's own numbers (`let omega = pi * 1 rad/s`, `let inertia = bob *
length^2`) serves in every action row, and a let's name alone fills a block slot (`mass bob`; action.py read only an
expression there before). A let that names t or a particle is refused (E305) by names.py, which this lane does not edit.
DRIVEN_PENDULUM's three shaking rows are one row, `pull * cos(omega * t) * (0.005 m * Small.x + 0.06 m * Middle.x + 0.3
m * Large.x)`, the same field summed. Its run differs from the old program in the last bit (5e-14 in p at 10 s, the sum
reassociated). The section's spreads read 0.113 J, 1.52 J and 23.7 J (from -4.22 J to 19.5 J), as the description
states.

Left open for the checker's lane: a let of t and the places. A5.4. Machine-printed pi: DRIVEN_PENDULUM and the
tutorial's 02_angle_radians (`pi * 0.25 rad`) are rewritten. MOON_LIBRATION's `tilt 6.283185307179587e-06 rad (exactly)`
and the frozen corpus copies stay: they are the preset's own binary64 values, printed by the translator, and `exactly`
is their contract with the preset's parity; `pi` carries a range. A5.5.

Tier 2 lowers through the IR (ACTION_TIERS 0 to 2). A force given as a vector is uniform in space, so it is the gradient
of U = -F . x: a potential term. A scheduled force is the same term with t in L (A0.26): Lagrange's equations of L(q,
q_dot, t) give m a = F(t), so the push in time is variational too. The report gives the time shift as broken. Reason: a
force is non-variational only where no U(q, t) gives it (drag, a force of the velocity).

Tier 2's programs hold no such force, so no Rayleigh or Lagrange–d'Alembert term enters yet. A pair is U = -F . (x1 -
x2), of the relative place. With the third law off (A2.19) it is -F . x1. A5.6.

The Scene steps a body by its action with f, the sum of its named forces, read at the step's start and held over it
(A0.26), as -f . x in its particle system (`particle_system(..., forced=True)`). A change of f makes the system again.
The Scene keeps the bookkeeping of forces (names, schedules, pairs, the third law). The IR's terms give the report's
systems (`action_world.forced_system`) and the check of the accelerations at the start. A constraint's force on such a
body is refused (A10.9).

A5.7. A2.3 (Aristotle's v = F/k) and A2.21 (a directional inertia) bent leave the bodies to the engine's step: the first
is a first-order law with no L = T - U, the second a tensor T the IR does not hold yet. Each is a labelled part, and the
report says the bodies follow no stationary action. A defect on the way: the IR read a bend's id from `assumption`, and
the bend call names it `assumption_id`, so every bend read "a bend". A5.8.

Parity: 25 presets, 18 equal, 7 "readings differ". Each difference is explained in docs/lab/language_cutover.md (five
are one step of motion at a watch the preset's wider range fires one step later; two are evidence figures that the
action's narrower ranges move in the last bits). A5.9. The presets of Tier 2 step their bodies with a mass by the
action, so their figures move to the exact ones under a force constant over a step (Euler's lag 1/2 a h t is gone;
docs/lab/language_cutover.md lists them). The tests' expectations that held Euler's figures are updated, each with the
reason on its line.

The thirteen explainers that name Euler are left to the explainers' lane.

## Decisions (milestone A6, Tier 3 through the action, 2026-12-05, item 94)

A6.1. Tier 3 lowers through the IR (ACTION_TIERS 0 to 3). `set_gravity` is U = -m g . x on each body with a mass
(A2.14). A field switched at a moment (`set_field_on`, `schedule_field`; the planet or the uniform field) is its term
within a window of t (params pull_from, pull_until; a_from, a_until), so L holds t and dH/dt = -dL/dt is the work of the
switch (A5.15). A field on in two windows is NotAction: no program of Tiers 0 to 3 needs it. The Scene's action step
reads the uniform field each step, beside the planet and the given forces.

A body in a uniform field is no longer refused by `step_by_action`. The tests' figures that were Euler's lag carry the
tag A6.1 on their lines. Where a run stops at a watch, the action's narrow range no longer holds the figure at the
crossing, so those tests compare the weight's work with the change of T at the stop (A3.11). A6.2. A program that names
its integrator (`integrator explicit_euler`) keeps the engine's step for its bodies.

The action gives its equations and its report. Reason: EULER_ENERGY_DRIFT's subject is forward Euler's drift, which the
action's step does not have. The program now states the integrator it shows. A6.3. The principles report has a section
"Work and energy" for a program of today's rows with a body with a mass: the terms of L that hold t and their windows, E
of each group at the start and the stop with the cause of its change, and each body's work by each force against its
change of T (readings.work_done, A3.11).

A field switch is a driver of the open system and breaks the time shift. The report named a uniform field "an anchor".
It names it a uniform field now. A6.4. Parity: 21 presets, 13 equal, 8 "readings differ", each the event step of A5.8
(docs/lab/language_cutover.md).

## Decisions (milestone A6, Tier 4 and the let, 2026-12-05, item 94)

A6.5. Tier 4 lowers through the IR (ACTION_TIERS 0 to 4). An impact is a unilateral constraint |x1 - x2| >= r1 + r2 with
Newton's law of impact (`set_collisions elastic` e = 1, `stick` e = 0), a non-variational part. Both values of e are
fitted laws that the root does not derive: physics/theories/mapping.py places A4.1 to A4.7, A4.13 and A4.14, and lists
A4.6 and A4.7 among FITTED_LAWS (e = 1 is also the limit of a stiff repulsion). Reason: Newton read e from his
pendulums.

No node of the tree gives its value. Shapes in contact (`collisions contact`, Tier 7) stay NotAction. A6.6. The
principles report has a section "Impacts and momentum" for a world with an impact law, a rocket or a pair: the law and
its e. The total momentum kept across each impact by translation symmetry (the impulse equal and opposite, A4.3, A4.5)
and T lost by (1 - e^2) mu |v_n|^2 / 2.

Each pair's third law and recoil. After a run, each impact of the Scene's log and the total momentum and P/M at the
start and the stop. A4.16 and A4.3 bent are reported as breaking the momentum's conservation at an impact. A6.7. A
rocket (`add_rocket`) is a particle held "rocket": its mass falls as it burns and the exhaust takes momentum away
(A4.13), so the engine steps it, labelled non-variational.

A body with a negative mass (A2.2 bent) has no positive M for the action's step. The engine steps it, and the report
calls the world ill-posed. A body taken out of a field (`unregister`) has no term of it in U. A6.8. A `let` in a world
of the action's rows whose value names t, a particle, an anchor or a coordinate (at once, or through another such let)
is a term of the action: names.action_lets finds it, the checker leaves it out of the lets it evaluates and names.py
does not resolve its names, and action.py compiles its expression where a row names it (an unknown name is E440 there).

A let of the program's numbers is as before. In a program with no action row a let of t is still E305. DRIVEN_PENDULUM
writes `let drive = pull * cos(omega * t)` and `let sway = ...` and `potential shake drive * sway`. Its system's JSON is
unchanged byte for byte. A6.9.

The action's step gives the Scene's contact plan (A4.4) the hull of a0 and a1 as the body's acceleration over the step.
Parity of Tier 4: 31 presets, 29 equal, 2 "readings differ" (THROWN_AT_EACH_OTHER, the event step; STACKED_BALL_DROP,
where the action's 1.7809 s is the closed form's and Euler's bounce lags by 0.6 ms).

## Decisions (milestone A7, Tiers 5 and 6 through the action, 2026-12-06, item 94)

A7.1. Tier 5 lowers through the IR (ACTION_TIERS 0 to 5). Gravitation between bodies (`set_gravitation on`) is one
      pair potential -G m_i m_j / r for each pair in its field; a body given by its G M (A5.43) gives k_j m_i, and its
      mass is G M / G, as the Scene takes it. The term holds the bends: the power of distance (A5.3, U = -S/r (R/r)^(n-2)
      / (n - 1), R = 1 m), four axes (A1.14, n = d - 1), G that grows (A5.2, S exp(rate t), L holds t) and the metric
      (A1.3). A centred planet is U = -G M m / |x|. `unregister` takes a body out of the planet, the uniform field or
      gravitation. Not held yet (NotAction): a turning planet, an oblate one (A5.46, J2), a speed by a norm other than
      Euclid's (A1.26). Every Tier 5 program names velocity_verlet but four; velocity Verlet is Stormer-Verlet, the
      variational step of this L, so the World keeps the step of the bodies in gravitation or round a centred planet,
      and the report names that step. Reason: the World's step is already the action's discrete equations; a second N-body
      step would give the same figures.
A7.2. Gravitation given as a force (`formulation gravitation force`) in a metric other than Euclid's points along
      the metric's unit direction, which is not -grad of -G m1 m2 / r: no U gives it. It is a labelled non-variational
      part and the IR gives no system for its bodies (TAXICAB_ORBIT_BY_FORCE). By potential, the same world is
      variational (TAXICAB_ORBIT_BY_POTENTIAL).
A7.3. The principles report has a section "Orbits (Kepler)": the law and its power; Bertrand's verdict (r^-1:
      closed; r^-2: Cotes's spirals; another power: the pericentre precesses; a metric other than Euclid's: no turn
      symmetry); the total angular momentum at the start and the stop; for U ~ 1/r in Euclid's metric, the Runge-Lenz
      vector over mu k of each body about the heaviest (its length the eccentricity, the turn of its direction where
      e > 1e-3), kept for two bodies and perturbed for more; the weak-field edge G M/(r c^2) and v/c at the start, and
      Einstein's pericentre advance 6 pi G M/(c^2 a (1 - e^2)) as the Newtonian orbit's model error (note 72). The
      regime's |U|/(m c^2) now reads the pull of the other bodies (it read 0). A Noether kept quantity skips a
      coordinate the change does not move (an exact zero of another dimension).
A7.4. Tier 6 lowers through the IR (ACTION_TIERS 0 to 6). A rigid body in a plane (`add_rigid_body`) has q = (x, y,
      theta) and T = 1/2 m |v|^2 + 1/2 I theta_dot^2, I from its shape (A6.2). A torque about the fixed axis normal to
      the plane is the gradient of U = -tau theta, so it is variational (A6.10). The engine's turning calculator keeps
      the step: under a constant torque its closed form is exact, as Stormer-Verlet is. The check at the start compares
      theta_ddot with the Scene's alpha beside the place's acceleration; a turn about the origin moves theta with the
      places, so its kept quantity is m x x v + I w.
A7.5. A body turning in space (`add_body_in_space`) has its orientation in SO(3) and T = 1/2 Omega . I Omega. The
      report derives Euler's equations from the action: Lagrange's equations in the chart R = R0 exp([phi]x), Omega =
      J(phi) phi_dot, J = 1 - 1/2 [phi]x + 1/6 [phi]x^2, by nested duals at phi = 0 (Euler-Poincare), beside Euler's
      I Omega_dot = -Omega x I Omega. The engine's RK4 sub-step keeps the run (A6.18). The report gives L in space and E
      from the run's record, kept for a free body and not kept under the orbiters' gravity gradient, and the axis
      verdict: the middle moment unstable with sigma = Omega sqrt((I2 - I1)(I3 - I2)/(I1 I3)) and the run's flips;
      the smallest or largest stable with its nutation rate. The Foucault pendulums (stated Tier 9) keep today's path.

## Decisions (milestone A7, Tier 7 through the action, 2026-12-06, item 94)

A7.6. Tier 7 lowers through the IR (ACTION_TIERS 0 to 7). `collisions contact` is a unilateral constraint g(q) >= 0,
      the gap between two outlines (A7.1, A7.3), with an impulse along the normal at the contact point (A7.5) by
      Newton's restitution, a fitted law (A7.6), solved by sequential impulses (A7.7, a method): a labelled
      non-variational part. `restitution` and `restitution between` are its e, each read by the report; e > 1 (A7.6
      bent) is said to add energy. A static body is a particle held "static" with a constraint that fixes it (A7.8);
      a contact with it takes momentum out of the bodies. No Tier 7 program has friction: the impulse has no
      tangential part. Coulomb's set-valued law, event-driven (A19.10, D3, FRICTION_HEATS_FLOOR), is the law the
      action holds for friction, and it enters with Tier 8. The rigid bodies keep the engine's step (A7.4) and its
      contact solve. The principles report has a section "Contacts (unilateral constraints)": the constraint, each e
      with what it does to T, what keeps or breaks P, the friction, the idealizations, and the Scene's contact log
      (A7.17), the first ten islands with P and T before and after and the laws each kept; a body a contact took has
      its Noether lines "kept between contacts", as Tier 4's impacts.

## Decisions (milestone A8, the action stage, 2026-12-06, item 94)

A8.1. The action form is now a stage between check and lower. `world.py stage action FILE` prints the ActionWorld as
tables (simulation/language/action_view.py). The tables give the theory's node and its action, and the coordinates.
They give the generalized coordinates that stay after the holonomic constraints go. They give the terms of L as expressions, the
constraints and how the compiler handles each, and the non-variational parts. They give the Euler-Lagrange equations,
the integrator with its reason, and the subsystems.

Reason: the design rests on the action form, and lower hid it in
the text of one call.

The stage writes an equation out where the terms have a known form. A rod in the planet's pull gives theta'' = -(g/l)
sin theta, with g = G M/(R + y_A)^2 at the pivot. The stage compares this equation with the compiler's theta'' at the
start. The gap comes from the change of the pull over the swing, of order 2 l / R. A form of today's rows gives m x''
as the sum of its forces of known form. Every world gives M_ii, Q_U = -dU/dq, Q_R = -dR/dq_dot and q'' at the start,
q'' in the proven arithmetic.

## Decisions (milestone A8, Tiers 8 and 9 through the action, 2026-12-06, item 94)

A8.2. Tier 8 lowers through the IR (ACTION_TIERS 0 to 9). A distance joint and a hinge are holonomic constraints
between points of two bodies.

A rope and a pulley's string are unilateral constraints. The engine solves each by
impulses, which act as Lagrange's multipliers (A7.7). Friction is Coulomb's set-valued law (A8.3, A19.10), a labelled
non-variational part. The report's Contacts section reads it. The solver's rows, `rest_age` and the surfaces are
apparatus. The rigid bodies keep the engine's step (A7.4).

A8.3. Tier 9 lowers through the IR. A spring and a contact spring are potentials of the places. A drive is a potential
of the place and t, so it does work. A dashpot and a linear drag are Rayleigh functions, labelled non-variational. Air
drag, the engine's chains and a heat bath are labelled.

A body that an element of Tier 8 or 9 names keeps the engine's
step. Reason: the engine's spring world steps such a body with its elements, and a step by the action of the body alone
would drop them. 
`action.systems` builds one system for each group that springs join (action_world.element_system).
The Noether section says that a Rayleigh force breaks the time shift, and it does not judge E across the run.

A8.4. Parity. `tools/migrate.py --tier 9` writes the rows of K12 and K13. The Tier 8 and Tier 9 corpus has the new
programs, and the test's list of waiting calls follows them. `language_parity.py --short` compares the calls and 20
steps alone, for presets whose full runs are slow.

Tier 8: 3 presets, the runs equal. Tier 9: 23 presets, 19 equal, 3
equal in another order of calls, and 1 with equal runs and other calls (TACOMA_TWIST, the drive's phase). The
Euler-Lagrange accelerations agree with the Scene's at the start in all 26 (docs/lab/language_cutover.md).

## Decisions (milestone A8, the rows of Tier 8, 2026-12-06, item 94)

A8.5. Three rows complete Tier 8.

1. `joint <name> distance from <body>` with `anchor` is a joint to a fixed point. Its constraint is holonomic,
   |a1 - anchor| = l. The contact spring and the dashpot name a fixed point the same way.
2. `pulley` takes `wheel_mass`. The wheel is a disc of that mass, pinned at the axle (A8.27). The action adds
   1/2 I omega^2 to T, with I = 1/2 M R^2. The string rolls on the wheel with no slip.
3. `surface <name>` is a property of a body and of a static body (A8.16). `friction between` names two surfaces.
   Reason: the Scene keeps friction in a table of pairs of surfaces. The old row gave the Scene the
   names of bodies, and no body had these surfaces. `repose_from`, `repose_to` and `repose_time` give Coulomb's
   saturating law at rest (A8.24) as plain numbers, as SaturatingRepose takes them. Dieterich's law has no slots yet.

A text slot other than a name is a word. It is no reference to a declared name. A static body's property names it as a
body. A program writes a bend word with spaces with underscores (`friction_that_pushes`). The lowering gives the
Scene the word with spaces.

`tools/migrate.py` reads an anchor back. The offset is the anchor less the body's place as made. An anchor at the
place writes no offset, so the run gives the place bit for bit. A dataset's coefficient enters the program as the
range that the Scene takes from it. Reason: the language has no dataset record in a slot yet (records.py, E713).

Parity: 23 Tier 8 presets, all runs equal for 20 steps, all calls differ (docs/lab/language_cutover.md gives each
difference). The Euler-Lagrange accelerations agree at the start in all 23.

A8.6. `world.py run` gives the verdicts of a preset's kept evidence (evidence_kept.found_by, M14). It does this for a
program with no `evidence` line and no `no_evidence` line, whose key has a kept function. Reason: the program and the
preset then give the same verdicts, and the evidence stays in one place. Of the 10 new Tier 9 programs, three keep a
function (JOULES_PADDLE and two Foucault pendulums), and seven presets have no evidence. The verdicts of the three
agree with the preset's.

A8.7. Programs of the action's rows now write the catalogue of Tier 10 (`worlds/action/catalog/`, 10 of 12 systems).
`tools/catalog_parity.py` compares each program with the catalogue's run of the same kind. All 10 are equal bit for
bit in q and p at the stop.

A coordinate takes the unit of its start (rad or m), and its rate is in that unit per
second (E449). Reason: the spring pendulum, the bead on a line, the central power and the thrown ball have lengths as
coordinates. The Foucault pendulum and the eastward fall wait on a row for the ground of a turning planet.

A8.8. Four Tier 0 programs of the corpus were stale: CLOCK_THAT_ROUNDS, CLOCK_WITHOUT_A_LEAST_COUNT, DECK_SPEED_SWEEP
and GALILEOS_TRUNCATED_ROOTS. The build makes the presets from `worlds/tier0/`. Those programs changed after
the corpus (a `let`, a `colour`, the speed of the gate as an expression). `tools/migrate.py` was correct. The corpus now
holds the text of `worlds/tier0/` for these four, and the test of the calls bit for bit passes.

## Decisions (milestone A9, turning frames, 2026-12-06, item 94)

A9.1. The row `frame turning` gives the axes of a world of the action's rows that turn at Omega. Its block has `rate`
(rad/s) and `latitude` (the plumb line's, rad). With a latitude, the axes are the ground of the planet (x east, y up,
z north) in three axes (A10.12). With no latitude, the axes turn in a plane. With no rate, Omega is the sidereal rate
of the planet (A5.30).

The checker refuses other forms (E450).

The places of the rows are places in the turning axes. The build reads T from the places in the frame of the stars,
x = R(t) y. Thus T = 1/2 m |v + Omega x r|^2, and the Euler-Lagrange equations give the Coriolis force and the
centrifugal force. The program types no force. U and the expressions of the rows read the places in the turning axes.

Reason: the catalogue's Foucault pendulum and eastward fall had no program (A8.7). The form `frame <body>` of Tier 2
stays the frame of a rider (A2.20). A phrase that is the word `turning` alone is the new form.

The row `theory` takes `integrator` (rk4, stormer_verlet, implicit_midpoint, forward_euler). Reason: an action world is
one system, and the preset FOUCAULT_PANTHEON steps its system by RK4.

The principles report reads the turning axes. The time shift keeps Jacobi's h = E - Omega . J, because L has no t in
the turning axes. The report does not say that a constraint moves.

The row "E = T + U (stars)" gives the drift of E in
the frame of the stars. E stays constant only where U and the constraints are symmetric about the axis of Omega. The
eastward fall keeps E (drift 4.6e-16). The Foucault pendulum does not keep E, because the pivot turns with the Earth.
SUN_AND_JUPITER does not keep E, because the Sun and Jupiter turn with the axes. SUN_AND_JUPITER now uses the row with
`rate spin`.

Parity (`tools/catalog_parity.py`): 12 of 12 catalogue systems equal bit for bit in q and p at the stop. The program of
FOUCAULT_PANTHEON (tests/language/corpus/tier10) is equal bit for bit to the preset's own run at 70 s (the tool's
PRESETS). The three Foucault presets of Tier 9 keep the frame of a rider (a spring over a turning floor). Their runs stay
equal (`language_parity.py --tier 9 --short`). No preset of these needs the slots of Dieterich's law, so the slots
wait for a preset that needs them.

## Decisions (milestone A9, Tier 11a through the action, 2026-12-06, item 94)

A9.2. Tier 11a lowers through the IR (ACTION_TIERS 0 to 9 and 11a). A charge q in given fields has
L = 1/2 m |v|^2 - q phi + q A . v, in SI units, as the engine uses. Each fixed source is a term of phi or of A.

The uniform E gives phi = -E . x. A point charge and a shell give phi by Coulomb's law. The uniform B gives
A = 1/2 B x r, the symmetric gauge. A wire gives A along the wire, and a magnet gives the dipole's A. The charges'
Coulomb pairs are a pair potential.

The term q A . v holds the velocity, so the Euler-Lagrange equations give the Lorentz force q (E + v x B). The
compiler types no force. `action_world.charged_system` builds this L.

Some parts have no term of L. The report labels each as non-variational:

- the exchange of charge (A11.89);
- Stokes's drag (A11.88);
- the slow-speed magnetism between charges, where the third law fails (A11.13);
- a magnetic force bent to do work (A11.6).

The report names the A of a loop (elliptic integrals) and of a monopole (a chart with a Dirac string). The action does
not evaluate these two yet.

The engine steps the charged bodies by Boris (A11.12). The report names Boris as it is: second order,
time-reversible and volume-preserving (Qin et al. 2013). It is not variational for a general field (Ellison, Burby
and Qin 2015).

The report has a section "Charges in fields (Lorentz)". It gives L by source and the Euler-Lagrange equation. It gives
the canonical momentum p = m v + q A beside m v at the last state of the run.

The section names the gauge symmetry: A -> A + grad chi, phi -> phi - d chi/dt changes L by q d chi/dt, a total
derivative. It checks the symmetry in a second gauge, chi = (1 T) x y. The accelerations stay the same, and p changes
by q grad chi. E is h = 1/2 m |v|^2 + q phi, because q A . v is linear in v.

The corpus of Tier 11a comes again from `tools/migrate.py --tier 11a`. The old corpus had no rows of the sources. The
preset MAGNETIC_BOTTLE now gives the axis of a loop as a direction with no unit (E401 before). The runs do not change.
Five presets keep their evidence in functions (`KEPT_TIER11A`). 18 presets have no evidence (LACKING).

Parity (`language_parity.py --tier 11a --action`, full runs), 23 presets:

- 20 equal, 9 of them in another order of calls;
- 2 with equal runs and other calls (the bend comes before the axes);
- MILLIKANS_DROP_FALLING_AND_RISING waits for rows of `set_stokes_drag` and `watch_arrival`.

The Euler-Lagrange accelerations agree with the Scene's at the start in the 22 programs that lower. Of these, 20 have
charges. The compiler builds the system of the charges in 14. In 6, the action does not evaluate one part, so the
run has no check. The parts are a loop, a monopole, an exchange of charge, a shell under a bent law and a force
with no potential.

## Decisions (milestone A10, Tier 11a complete, 2026-12-06, item 94)

A10.1. Two rows complete Tier 11a.

1. `stokes_drag <radius> in <viscosity> [ slip <slip> ]` is a property of a body (A11.88). The slip is Cunningham's
   term A l / a. The action holds the drag as a Rayleigh function, R = 1/2 zeta |v|^2 with
   zeta = 6 pi eta a / (1 + slip). It is a labelled non-variational part.
2. `watch W: B.displacement.y reaches D` is the call `watch_arrival` (A9.22). The reading `displacement` had a
   lowering. `tools/migrate.py` now writes it.

MILLIKANS_DROP_FALLING_AND_RISING now lowers. Its run is equal to the preset's run (calls in another order).

A10.2. The action builds the system of the charges in all 22 programs of Tier 11a that have charges.

- The loop. A = 2 (mu0 / 4 pi) I beta [(1 - m/2) K(m) - E(m)] / rho^2 (n x d), with m = 4 a rho / beta^2 as the
  engine's `magnetic.Loop`. K and E come from Gauss's AGM. In the proven arithmetic they come from
  `mathematics.elliptic_integrals`, which gives nested duals by its slopes. A Jet takes the same slopes. Far from
  the loop, A becomes the dipole's A with m = I pi a^2.
- The monopole. No A is correct everywhere, because div B is not zero. We use Wu and Yang's two charts (Phys. Rev. D
  12, 3845, 1975).

  For z >= 0, A = (mu0 g / 4 pi) (z x d) / (r (r + z)), with its Dirac string along -z. For z < 0,
  A = -(mu0 g / 4 pi) (z x d) / (r (r - z)), with its string along +z.

  The two charts differ by a gauge, so the accelerations are the same. The canonical momentum changes where the chart changes.

  Reason: a single string can cross the path of the charge. Two charts keep each string away from the charge, and
  neither chart cancels digits.
- A shell under a bent exponent. The action uses the closed form of `electrostatics.Shell`, with
  P(l) = l (l / r0)^(-delta):

      phi = sign k Q [P(R + r) - P(|R - r|)] / (2 R r (1 + delta)(1 - delta))
- The exchange of charge. The balls touch before the run starts. Thus the start holds the shared charges. The
  exchange stays a labelled event outside L.
- Forces with no potential. Two forces have no term of L: the slow-speed magnetism between charges (A11.13) and the
  magnetic force bent to do work (A11.6). Each is a generalized force Q of Lagrange-d'Alembert:
  d/dt dL/dq_dot - dL/dq = Q. `ActionSystem.generalized` adds Q to the right side.

  Q = q v x B_slow for A11.13. Q = share |q v x B| v / |v| for A11.6, with B = curl A by
  seeded duals. The report says that Q breaks each symmetry of L that it breaks. A11.13 breaks the translations and
  the turn (no third law). It keeps E, because q v x B is normal to v. A11.6 breaks E as well.
- A given force on a charge is U = -F . x in the charges' system.

Parity (`language_parity.py --tier 11a --action --short`), 23 programs: 11 equal, 10 equal in another order of
calls, 2 with equal runs and other calls. The Euler-Lagrange accelerations agree with the Scene's at the start in all
23. The two programs with no charges (OERSTEDS_NEEDLE, WIRE_FIELD_FALLS_AS_ONE_OVER_R) have no system of charges.

A10.3. Tier 11b lowers through the IR (ACTION_TIERS 0 to 9, 11a and 11b). A ring is a circuit. Its charge Q is a
coordinate, and Q_dot = I. On a line, a ring and the magnets that the bodies carry have

    L = sum_k 1/2 m_k |v_k|^2 + sum_i [1/2 L_i Q_dot_i^2 + Q_dot_i Phi_i(x)],   R = sum_i 1/2 s R_i Q_dot_i^2

Phi_i is the flux of the magnets through ring i, mu0 p a^2 / (2 (a^2 + z^2)^(3/2)) (A11.19). The Euler-Lagrange
equations give Faraday's law, L_i I_dot_i + s R_i I_i = -dPhi_i/dt (A11.20). They also give the push on the magnet,
m x_ddot = I dPhi/dx (A11.30). Q is cyclic, so L keeps the flux linkage p_Q = L_i I_i + Phi_i. The resistance takes it.

- A bar on rails is the limit L_s -> 0 of its circuit: the Rayleigh function 1/2 (B l)^2 / R v^2 (A11.20).
- Lenz's law reversed (A11.21) sets s = -1. The Rayleigh function then feeds energy in, and the current runs away.
- A magnet on a body with no mass moves on its given path, so L holds t.
- A coil, a drive, a tube, a solenoid and a ring off a line keep the engine's step with no system. They wait for
  their programs (FARADAYS_RING_1831, COPPER_PIPE_BRAKE and COPPER_PIPE_STACKS still have `# not yet:` lines).

`action.circuit_system` builds this L. The engine's push on a body starts at the first step (A11.30). Thus the
Euler-Lagrange check reads the state after the first step.

The principles report has a section "Circuits (Faraday)". A Rayleigh force now breaks each momentum that it moves.
The report computes the part of -dR/dq_dot along the shift at the start and at the stop. A drag breaks p_x. A dashpot
between two bodies does not.

`tools/migrate.py --tier 11b` now writes four programs: BAR_ON_RAILS, LENZ_REVERSED, MAGNET_THROUGH_A_RING and
FARADAYS_RING_1831 (with one `# not yet:` line). The four presets have no evidence (LACKING).

Parity (`language_parity.py --tier 11b --action`, full runs), 3 whole programs: 2 equal, 1 with equal runs and
other calls (LENZ_REVERSED: the sign comes before the body). The Euler-Lagrange accelerations agree in BAR_ON_RAILS.
The two programs of a ring have no body with a mass, so the check has no acceleration to compare.

A10.4. Tier 11c lowers through the IR. The field itself is a coordinate of the action.

The density is L = -1/4 F_munu F^munu + J . A = eps0/2 |E|^2 - 1/(2 mu0) |B|^2 + J . A - rho phi. We use the temporal
gauge, phi = 0. Thus the coordinates are the values of A on the nodes of the grid, with E = -A_dot and B = curl A.
The sum over the cells gives the discrete Lagrangian:

    L = sum ds^d [eps0/2 |A_dot|^2 - 1/(2 mu0) |curl_h A|^2] + sum ds^d J . A

curl_h is the difference across one cell. The Euler-Lagrange equations are Ampere-Maxwell's law,
eps0 A_ddot = -(1/mu0) curl_h^T curl_h A + J. Faraday's law is B = curl A itself.

The Yee grid is a direct discretization of this action. Its step is the Stormer-Verlet step of the discrete L.
The drift of A is Faraday's half-step, and the kick of p = eps0 ds A_dot is Ampere-Maxwell's half-step (Stern, Tong,
Desbrun and Marsden, 2015).

`action_world.MaxwellLine` makes this step from L. It takes each slope -dU/dA_i by a Jet
on the two terms of L that hold A_i. `action_world.yee_against_the_action` starts the engine's `YeeGrid` and
MaxwellLine from the same E. After 100 steps the two agree to rounding: 1.5e-14 of the largest |E| on 490 cells at
S = 1, and 4.6e-15 on 64 cells at S = 0.5.

A field source is the term J . A. A charge on a given path is a source too. Its field by Lienard and Wiechert solves
the Euler-Lagrange equations of the field along a prescribed path held fixed in the variation. A probe, a painted field and its release
are apparatus and initial data. The residual gauge (chi constant in t) gives Gauss's law as its Noether charge.

The principles report has a section "Fields (Maxwell)". It gives the density, the gauge, the discrete L, the
equations, the symmetries and the check on each line grid of the program. The check uses a periodic line with the
cells and the Courant number of the program.

`tools/migrate.py` now writes a grid, a source and a probe on a line. A grid of two or three axes needs a count for
each axis, and the slot holds one. Thus FLASH_IN_FLATLAND, PAINT_B_WATCH_E and RADIO_ANTENNA_RADIATES wait. The
programs that `migrate.py` cannot write (a moving charge's object, by hand) keep their old text.

Parity (`language_parity.py --tier 11c --action --short`): 4 whole programs. GRAVITY_AT_LIGHT_SPEED is equal. Three
programs have equal runs and other calls: CAVITY_STANDING_WAVE, SHEETS_IN_ONE_DIMENSION and SLOW_LIGHT_UNIVERSE. The
preset gives a place on the grid as plain floats, and the program gives it as quantities in metres. The
Euler-Lagrange accelerations agree in all 4.

A10.5. Tier 11d lowers through the IR. Fermat's principle is an action principle for rays.

The action of a ray is its optical length, S = integral n(x) |dx|. S is stationary for the true ray, with the ends
held. S is homogeneous of degree one in the rate, so its Hessian is singular. The regular form is
L = 1/2 n(x)^2 |x'|^2 in a parameter sigma with ds = n dsigma. It gives the same rays, the geodesics of the metric
n^2 |dx|^2 (Jacobi). The Euler-Lagrange equation is d/ds (n dx/ds) = grad n.

- Where n does not change along a surface, the translation along it is a symmetry. L keeps its Noether momentum n dx/ds
  along the surface: Snell's law, n1 sin(theta1) = n2 sin(theta2). A mirror keeps the angle.
- A table's media are the terms of n(x). A ray is a stationary path of S. A Fermat path (A11.86) is the action
  S = |P - A| / v1 + |B - P| / v2 with P on the boundary.
- The wave bench is the sum over paths of exp(i k S) (Huygens and Fresnel). Its stationary paths are the rays.

`action_world.fermat_corners` checks each corner of each traced ray. It moves the corner P along the surface,
P + xi t, and takes dS/dxi by a dual in the proven arithmetic. `action_world.fermat_crossing_check` takes dS/dxi and
d2S/dxi2 of a Fermat path at the engine's crossing by nested duals. The principles report has a section
"Rays (Fermat)" with these checks.

Results: in each of the 67 corners of the five programs with traced rays, the range of dS/dxi holds 0. The largest
|dS/dxi| / n is 3.9e-8 (KEPLERS_TELESCOPE, the ranges of its lenses). For LIFEGUARD_FERMAT, |dS/dxi| <= 3.3e-16 s/m
and d2S/dxi2 = 0.0475 s/m^2 > 0, so the crossing is the least time. The check does not read the strata of the hot road yet.

The language changed in three places.

1. A scene with no body takes the axes of its optical table, or 2 for a wave bench.
   Before, the scene kept 1 axis, and the checker refused the vectors of the table's rows (E420).
2. The optical table and the wave bench are named by their names (`run.NAMED_BY_THEIR_NAME`), as a grid is.
3. The temperatures of the hot road are `quantity 1`, as the Scene takes them. Before, the slot was a number.

`tools/migrate.py --tier 11d` writes 9 programs whole. The checker refuses OPTICAL_FIBRE (E301).

11 programs wait. The row of `add_ray` has no slot for `wavelengths`. The interference rows (a gap, plates, a film
wedge, Newton's rings, a double slit) have no recorded form yet. Two programs need a person: an index given as a
figure where the slot takes a word.

Parity (`language_parity.py --tier 11d --action --short`): the 9 programs of the corpus have equal runs and other
calls. The program states `axes 2`, and the preset gets its axes from the table.

## Decisions (milestone A11, the waiting programs of Tier 11, 2026-12-06, item 94)

A11.1. A slot of type `list UNIT` holds one or more quantities of one unit. The program writes them with `and`
between them, as `wavelengths 4e-07 m and 5.893e-07 m and 7e-07 m`. The lowering gives the tuple that the Scene takes
(`engine_values.quantity_list`).

Seven slots use the type. Five are `wavelengths`: of a ray, a beam, a double slit, a film wedge and Newton's
rings. The other two are the `gaps` of a gap and the `frequencies` of plates. Before, a row stated one value, and the builder
`one_list` made a tuple of one. The slot names are now plural, as the Scene's parameters are.

Reason: a ray with three wavelengths shows the dispersion n(lambda). One value cannot show it.

A11.2. The name of an element is in the namespace of its table or its bench. The slot type is
`name element per owner`. Two tables can each hold a "Glass rod", as the Scene keeps them. Before, the checker
refused OPTICAL_FIBRE with E301.

A11.3. The Fermat check now reads the strata of the hot road. In the strata, n changes with y alone. Thus the shift
along x is a symmetry of L = 1/2 n^2 |x'|^2. Its Noether momentum p_x = n cos(theta) stays constant along the ray.

In a stratum the parabola keeps p_x (its Euler-Lagrange equation). At a boundary, p_x is Snell's law. The check
takes n(y) cos(theta) - beta at each corner of the trace in the proven arithmetic. beta is the value at the start.

The gap's angle is now `quantity 1`, as the Scene takes it. Before, the slot was a number.

A11.4. A moving charge states its given motion in its row. The slot `motion` is one of rest, uniform, oscillating,
starting and stopping. The slots `place`, `velocity`, `amplitude`, `angular_frequency`, `phase`, `duration` and `since`
give the path. The builder `engine_values.charge_path` makes the retarded path that the Scene takes. A `path` ref
stays for a path of its own.

The parity tool compares a retarded path by its class and its fields, bit for bit. Before, it compared the class
alone.

A11.5. The field of a driven charge is the retarded solution of the Euler-Lagrange equations of the field action, with
J and rho as given sources. That solution is the Lienard-Wiechert potentials:

    phi = k q / (R - R . v / c),  A = phi v / c^2,  R = x - r(t_r),  c (t - t_r) = |R|

The engine evaluates E directly by its closed form (`retarded.lienard_wiechert`). The report checks E against
-grad phi - dA/dt of the potentials (`action_world.lienard_wiechert_check`). It takes the slopes by Jets on x and on t.
One Newton step of g = c (t - t_r) - |x - r(t_r)| from the engine's root gives the slopes of t_r. The arithmetic is
binary64, so the check is a labelled estimate.

The principles report has a section "Moving charges (Lienard-Wiechert)". It checks each charge's field at each other
charge, at half the stop and at the stop. A watcher is a given path, so the report states its L,
-m c^2 / gamma - q phi + q A . v, and does not vary it.

A11.6. A slot of type `counts` holds one or more whole numbers, as `cells 60 and 60`. The grid's cells use it, one
count for each axis. The grid's polarization is a word, in_plane or across. A source on a plane states its `current`
in A, and a source in space states its `moment` in A m. On a line the source states its `amplitude` in A/m, as before.

Two new rows give the field's initial data: `paint_field <grid>` (A11.50) and `release_field <grid>` (A11.38).

A11.7. The Yee step of a plane is the Stormer-Verlet step of the discrete Maxwell action on the plane
(`action_world.MaxwellPlane`). For the polarization across (E_z, B_x, B_y), A_z is on the nodes of E_z. For the
polarization in plane (E_x, E_y, B_z), A_x and A_y are on the half nodes of E_x and E_y. B = curl_h A is on the half
nodes of B.

The kick takes each slope -dU/dA by a Jet on the cells of B that hold that A. The check starts the engine's YeeGrid and
MaxwellPlane from the same E on a periodic plane with the program's cells and Courant number. After 20 steps the two
agree to rounding.

A11.8. Three changes complete Tier 11b.

1. The row `drive_ring <ring>` states a steady EMF in a ring, with the times `on` and `off` (A11.24).
2. `tools/migrate.py` names a carried magnet and a ring by their names, as the run does (`run.NAMED_BY_THEIR_NAME`).
   It writes a pair slot as `a and b`.
3. The two presets of the copper pipe gave the tube's axis in metres. The engine makes the axis a unit vector, so
   the run does not change. The slot is `vector 1`, so the presets now give a direction with no unit.

The tube's eddy rings are the Rayleigh function 1/2 k v^2 on the body that carries the magnet. The report now says
that this Rayleigh force breaks the time shift of that body. Before, the report compared E at the start and at the
stop and said "DISAGREE".

A11.9. A medium can be given by its index, a figure in place of a word (A11.71). A slab and a wake charge take
`index`, and a coating takes `layer_index`. The new row `wake_charge <name> on <bench>` is the charge on a wave bench
that leaves a Cherenkov cone (A11.87). The action holds it as a part of the sum over paths of the bench.

A11.10. `tools/migrate.py` writes `watch W: B.proper_time reaches TAU`, the call `watch_proper_time` (A13.20). The
lowering had this reading before.

LIGHT_CLOCK keeps its old program. Its watch reads a mirror that the light clock makes, and the program does not
declare the mirrors.

A11.11. Tier 13b lowers through the IR (ACTION_TIERS 0 to 9, 11a to 11d and 13b). The action of a free particle is
its proper time:

    S = -m c^2 integral d tau = integral -m c^2 sqrt(1 - |v|^2 / c^2) dt,   d tau^2 = dt^2 - |dx|^2 / c^2

`action_world.relativistic` gives each group of a relativistic world this kinetic term in place of 1/2 m |v|^2. The
places, the masses and U stay. The Euler-Lagrange equations are d/dt (gamma m v) = -grad U, by nested duals. The
Legendre transform inverts p = gamma m v exactly: v = u / sqrt(1 + |u|^2 / c^2) with u = p / m. Thus
H = gamma m c^2 + U = E. The speed of light is the program's `speed_of_light` where it states one (A13.25).

- The symmetry. d tau is the interval, a Lorentz scalar. A boost keeps d tau, and thus S. A Galilean boost changes
  d tau, so it is no symmetry of this L. With the translations and the turns, the group is the Poincare group.
- The step. The engine steps a relativistic body by d(gamma m v)/dt = F. The action checks the Euler-Lagrange
  accelerations at the start. The action's own Stormer-Verlet step stays for Newton's L.
- The report. The section "The theory" names Einstein's relativity. The section "The framework's invariance" says
  "Lorentz: yes" and "Galilean boosts" broken. E and H are gamma m c^2 + U. A section "Relativity (Lorentz)" replaces
  the Newtonian section "Work and energy".

The new section checks the interval of each body. It takes the start and stop events (t, x) of the body, and
d tau^2 between them. It takes d tau^2 again in a frame boosted by 0.6 c along x (gamma = 1.25). The arithmetic is
proven, and the check says "kept" where the range of the difference holds 0.

Where the scene keeps the body's own
clock, the section shows that clock beside the tau of the interval. For a body in uniform motion the two agree. For a
body that turns back (the twins) the clock reads less.

A11.12. `tools/migrate.py --tier 12` writes 44 of 52 programs whole. Before, it wrote 28.

- The row `gas` has the slots `start` (maxwellian or one_speed), `settle`, `walls`, `wall_temperature` and
  `arithmetic` (binary64 or ranges). The row `brownian_grains` has the slot `axes`.
- A gas is named by its name, so its walls, pistons, holes and snapshots are lines of its block.
- `migrate.py` writes a slot of type `tuples` as `(1.0 s, 20.0 m/s) and (2.0 s, 0.0 m/s)`.
- A slot of type `components UNIT` holds one or more quantities, and the lowering makes a vector of that count
  (`engine_values.vector_of`). The corner of a hole uses it: a wall of a plane has one other axis, and a wall of space
  has two. The Scene checks the count (A12.34).
- The temperature and the field of a spin lattice are `quantity 1`, as the Scene takes them.

Five programs wait: `reverse_gas`, `reverse_ring`, `ramp_spin_field`, `add_heat_engine` with `axes` and
`add_van_der_waals` have no rows yet. Three programs of a van der Waals fluid are by hand.

A11.13. Tier 12 lowers through the IR (ACTION_TIERS 0 to 9, 11a to 11d, 12 and 13b). Tier 12 is statistical. The
action holds each part as follows.

- A gas of hard discs is billiards: L = sum 1/2 m |v|^2, with each contact and each still wall a unilateral
  constraint. The dynamics is variational. The statistics come from the seeded start (A12.23).
- A thermal wall and a speed-keeping wall draw a speed from the seeded generator (A12.17, A12.31). This noise is
  non-variational. A piston is a wall on a given path: a constraint that holds t and does work (A12.94).
- Brownian grains in the limit of the walk (A12.87) follow dx = sqrt(2 D) dW. The kicks are non-variational, and
  their source is the seeded generator (A12.67). The path has the Onsager-Machlup action
  S = integral |x_dot|^2 / (4 D) dt: the probability of a path is proportional to exp(-S). A step dx in dt has
  S = |dx|^2 / (4 D dt) on each axis. For the engine's Gaussian step, the mean of S is 1/2.
- The spins, the urns, the Einstein solids, Szilard's engine and the heat engines are Markov chains of the seeded
  generator. Kac's ring is a discrete map. The van der Waals fluid is an equation of state. None of them has an L.
  The report labels each one with its source.

The principles report has a section "Statistics (Onsager-Machlup)". For each system of grains it reads the mean S from
the run, with its standard error. It compares this mean with 1/2 (3 sigma agree, 5 sigma disagree).

For each gas the section reads the place on the tree's grain axis from the run. The columns are N, the free path
lambda, Kn = lambda / L, Kn^2 and 1/sqrt(N). L is the shortest side of the box. Where Kn or 1/sqrt(N) is above 0.1, the gas is at the grain
"particles". Otherwise the continuum holds within Kn^2 and 1/sqrt(N).

A11.14. Tier 12 gets three new rows and two new slot sets. Now `tools/migrate.py --tier 12` writes 52 of 52 programs whole.

- `reverse_gas <gas>` turns every velocity of a gas, now or at `at` (A12.3).
- `reverse_ring <ring>` turns Kac's ring, now or at `at` (A12.78).
- `ramp_spin_field <lattice>` ramps the field of a spin lattice from `field_from` at `start` to `field_to` at `end`
  (A12.68).
- `heat_engine` has the slot `axes`, with the default 1.
- `van_der_waals` has the slots `critical_temperature` in K and `critical_pressure` in Pa. The builder
  `engine_values.si_pair` makes the pair (T_c, P_c) of SI numbers that the Scene takes.

A gas, a ring and a lattice are named by their names (`run.NAMED_BY_THEIR_NAME`). `migrate.py` writes a slot of type
`floats` as `(100.0 s, 0.9, 0.5)`. The three van der Waals programs that were by hand are now written by the tool.

A11.15. A strike gives one mass of a chain a velocity at the start. The row is `strike <chain>` with the slots
`number` (from 1 at the chain's start, default 1) and `velocity`. The call is `set_velocity`. The builder
`engine_values.member` takes the id of the mass from the chain's ids. The run names a chain by its ids, in order.

The action holds a strike as initial data. The chain stays a part that the engine steps (decision A8.3). The row is
in the file of Tier 9, the first tier that it needs (D28).

PUSH_A_LONG_ROD (Tier 11c) and PUSHED_STEEL_ROD (Tier 13b) use it.

A11.16. A light clock is named as a body by its first mirror. The two mirrors move together, so the clock's proper
time is the proper time of each mirror. The row `light_clock` has `declares = "body"`. Thus LIGHT_CLOCK writes
`watch w1: "At 0.6 c".proper_time reaches 4.0027691423778243e-08 s`.

The preset reads `scene.objects()` to find the mirror. This read has no line in the program, so the calls differ by
that read alone, and the runs are equal.

A11.17. The presets of Tier 12 state their evidence through `evidence_kept`. `KEPT_TIER12` holds the 11 evidence
functions by the key, and `LACKING` holds the 41 presets with no evidence function. Each function reads the run of
the scene, for example the fit of Perrin's rings or the efficiency of each power station. The lines of a program
cannot state these yet. Thus a run to the stop compares the evidence of the preset and of the program, and the
evidence is equal.

A11.18. The Yee step in space is the Stormer-Verlet step of the discrete Maxwell action in space
(`action_world.MaxwellSpace`). A_a is on the node of E_a, half a cell along a. B = curl_h A by forward differences is
on the half nodes of B. A_c enters B_k for each k other than c, by the difference along the third axis. Thus four cells
of B hold each A, and a Jet on these four cells gives the slope -dU/dA.

The check starts the engine's YeeGrid and MaxwellSpace from the same E with no B, on a periodic box. E is the sum of
two swirls. Thus all three components have a value, and div E = 0. After 20 steps the two agree to rounding (7.4e-16 in E
on 12 x 12 x 12 cells). The stencil is local. Thus for a grid of more than 4096 cells, the check uses a box of at most 16
cells a side with the program's Courant number.

## Decisions (milestone A12, Tier 13a through the action, 2026-12-06, item 94)

A11.19. Tier 13a has a file of rows (`tier13a.toml`), with two rows.

- `dye_grid <name>` is the dye grid of 13a.0 and 13a.1 (`add_field`). Its start is a point release. The release is
  1 kg/m^2 at the origin, `released` seconds before the start, with the spread `release_diffusivity`. The builder
  `engine_values.point_release` makes the profile from these slots, `cells`, `cell` and `centre`. Thus the program
  states four figures, and the Scene gets a list of up to 1000 concentrations.
- `flow <name>` is a flow of 13a.2 to 13a.5 (`add_flow`). The Reynolds number, the viscosity, the diameter and the
  tolerance are plain numbers, as the Scene takes them.

`brownian_grains` has the slot `drift` (A13a.1.1). `migrate.py` reads a profile back as a point release. It takes
v = 4 D t from two places of the profile: v = (x2^2 - x1^2) / ln(c1 / c2). D is |D| of the grid. The tool keeps the
shortest decimal t that gives the profile bit for bit.

`tools/migrate.py --tier 13a` writes 22 of 25 programs whole. The Scene refuses the other three by design. Two
have a Courant number of 2, and one has a channel step past its bound. These presets are
breakdowns, and their programs stay unwritten.

A11.20. Tier 13a lowers through the IR (ACTION_TIERS 0 to 9, 11a to 11d, 12, 13a and 13b). The action holds each part
as follows.

- An ideal fluid has Hamilton's principle in the labels a of its parcels, x(a, t):

      L = integral [1/2 rho |x_dot(a, t)|^2 - rho e(rho)] da

  Incompressibility, det(dx/da) = 1, is a holonomic constraint, and the pressure p is its multiplier (Arnold 1966).
  The Euler-Lagrange equations are Euler's, rho (u_t + u . grad u) = -grad p. The projection step is the constraint.
  The Taylor-Green vortex is this fluid.
- A vortex with the projection bent off (A13a.2.1) has the same L and no constraint. Each parcel flies free.
- Viscosity is the Rayleigh density F = integral (rho nu / 2) |grad u|^2 dA, a non-variational part. The cavity, the
  channel and the cylinder have it. The lid is a wall on a given path. The drive G of the channel is the potential
  -rho G x. The cylinder is a still wall.
- Diffusion is first order in t and has no L. The law is c_t + u c_x = D c_xx. It is a gradient flow of
  integral c ln c dx (Jordan, Kinderlehrer and Otto 1998). Its walkers have the Onsager-Machlup action
  S = integral |x_dot - u|^2 / (4 D) dt. The engine stores the kicks without the drift, so the check of decision
  A11.13 holds with a current.

The principles report has a section "Continuum (the density of L)". It reads these figures from the run:

- For each dye grid: r = D dt / dx^2, C = u dt / dx, Pe = u dx / D and the spread sqrt(2 D t) / dx. The dye
  integral c dx at the start and now is also shown.
- For each flow: Re and the tree's edge to the ideal fluid, 1/Re. The edge also has the constraint's residual
  max div u and the kinetic energy per unit density at the start and now.

The vortex has no viscous term, so the exact flow keeps its energy (Noether's theorem for the time shift). The upwind
step is first order and adds a viscosity of its own. The vortex loses energy as exp(-4 nu t). Thus the report reads
the step's own 1/Re = ln(T_0 / T) / (4 t) from the run, with U = 1 m/s and the vortex's length 1 m.

## Decisions (milestone A12, Tiers 14a to 14e through the action, 2026-12-06, item 94)

A11.21. Tier 14a has two rows (`tier14a.toml`).

- `wave_function <name>` is a particle's wave function on a grid. Its step is the slot `tick`, because the word
  `step` is a top-level construct. The shape of the potential is a word, and each shape has its own template with
  the parameters that `SHAPE_PARAMETERS` gives.
- `packet <wave>` is the Gaussian packet at the start (A14a.1).

The Scene's `add_wave_function` takes the parameters of a shape as `**parameters`. The parity tool's `_bind` now gives
these by their own names, so `migrate.py` matches them to the slots. A wave function is named by its name.

A11.22. Tier 14a lowers through the IR. A wave function is a field with Schrodinger's Lagrangian density:

    L = integral [i hbar / 2 (psi* psi_t - psi psi*_t) - hbar^2 / (2 m) |psi_x|^2 - V |psi|^2] dx

psi and i hbar psi* are conjugate, so the action is first order in t. The Euler-Lagrange equation in psi* is
Schrodinger's equation. The phase psi -> exp(i a) psi keeps L, and its Noether charge is the norm. The time shift keeps
<H>. Crank-Nicolson is the implicit midpoint rule of this L. Thus it keeps each quadratic invariant to rounding: the
norm and the discrete <H>. The world's theory is the node `quantum_mechanics` of the tree.

The principles report has a section "Waves of matter (Schrodinger)". For each wave function it reads the norm and <H>
at the start and now, in the discrete H of the grid. It also reads the place on the tree's edge to the classical
particle: k0 sigma = <p> sigma_x / hbar, and sigma_x sigma_p / hbar.

A11.23. The worlds of Tiers 14b, 14d and 14e hold one body at rest. The figures are closed forms of the evidence, so
these tiers lower through the IR with the action of the body alone. The report has a section "The world's own theory"
that states the action of each tier, or the reason for no action. (Withdrawn 2026-12-25: a stated action is now work to implement and evolve; see `docs/project/GOAL.md`, principle 8, and `general_solver_rework.md`, section 2.) The text as written:

- 14b: the electron's Schrodinger action in V = -k e^2 / r. Its stationary states are the levels.
- 14d: no action in t. An ensemble at equilibrium has the least free energy F = E - T S (Gibbs).
- 14e: no action. A decay is a first-order rate law, a Markov process. A binding energy is a fitted model.

The six orbital presets of Tier 14b set `view plane` with one axis, and the checker refused them (E422, S34). Now
these presets set two axes. The sandbox draws the cloud on a plane.

A11.24. Tier 14c has three rows (`tier14c.toml`): `spin_beam`, `spin_pairs` and `ghz_triples`. Each row states its
seed. The settings and the magnet's axis are of type `components 1`, three numbers with no unit, written as
`1.0 and 0.0 and 0.0`. Each measurement is a draw of Born's rule from the seeded generator. A draw has no L. The
report gives each draw the kind `born`.

For each run of pairs, the section "Statistics" reads the CHSH value S from the run, with its standard error. The
value is S = E(a,b) - E(a,b') + E(a',b) + E(a',b'). It compares S with 2, the bound of every local model (3 sigma, 5 sigma). This is the
tree's edge of local realism.

A11.25. The presets of Tiers 13a to 14e state their evidence through `evidence_kept`, as in decision A11.17. The
table keeps 18 functions by the key. 65 presets have no evidence function. Thus a run to the stop compares the evidence.

A11.26. Tier 15a lowers through the IR. Each body follows a geodesic of the metric:

    S = -m c integral sqrt(-g_mu_nu dx^mu dx^nu)

The metric itself has the Einstein-Hilbert action S_EH = c^4 / (16 pi G) integral R sqrt(-g) d^4x. The engine holds
no metric. In the weak field, g_00 = -(1 + 2 Phi / c^2), and the geodesic's L is -m c^2 + 1/2 m |v|^2 - m Phi plus
terms of order c^-2. Newton's L is the leading term, and the engine steps it. The first omitted term (1PN) is the
model error (item 72). Its share is GM / (r c^2) + v^2 / c^2.

The principles report of Tiers 15a to 15d has a section "Gravity (the geodesic action)". It reads GM / (r c^2) and
v^2 / c^2 from the run, at the start and now. It reads them for each body in the field of a body or of the planet. These are
the tree's edge between Newton and post-Newtonian gravity. The expansion fails at GM / (r c^2) = 1/2, the horizon.

This change also repairs two defects. First, the section "Orbits" skipped no body without a mass, so a clock on the ground stopped
the report. Now such a body pulls nothing.

Second, Tier 15d stays out of the IR. Its run of 27907 s in proven ranges
gives a range of r^2 that crosses zero, and the Noether check refuses it (A0.11). Tiers 15b and 15c have no stop. Thus the
checker refuses their programs (E604, D31).

## 8. Ideal parts: derived parts made from core rows (2026-12-06)

A core row is a row that the engine steps. The core rows are `particle`, `anchor`, `coordinate` with `place_by`,
`constraint`, `potential`, `lagrangian`, `hamiltonian`, `dissipation`, `subsystem` and `planet`. A derived part is a part
that holds only core rows. A derived part has no engine code. The engine gets new code only where a core row is
missing.

An ideal part is a derived part that idealizes a real object. Each ideal part has two forms:

- The ideal form. It uses constraints in place of a real body (a string that does not stretch, a wheel with no mass).
- The resolved form. It gives the real body its mass, its stiffness or its friction, again with core rows only.

The two forms have the same params. The ideal form holds one `idealization` row for each idealization. The row names
the edge of the tree, the small parameter and the resolved part. All the edges go from the rigid node to the Newtonian
node, because a constraint is a rigid idealization of a stiff body.

The library is in `worlds/parts/ideal/`:

| Ideal part | Ideal form | Resolved form | Edge and small parameter |
|---|---|---|---|
| `atwood` | two loads on one coordinate: x1 + x2 = const | `atwood_resolved`: the string's mass along its path, the wheel's I | `string_mass` m_s/m, `pulley_inertia` I/(m r^2) |
| `string_pendulum` | a unilateral constraint, distance at most L | `string_pendulum_resolved`: two beads, springs that only pull | `string_mass` m_s/m, `string_stretch` sqrt(m/k)/t |
| `rod_pendulum` | a holonomic constraint, eliminated by an angle; the rod's mass in two beads | `rod_pendulum_resolved`: two beads on stiff springs, with springs that hold them on a line | `sound` v/c_s |
| `chain` | four links on the table's path, one coordinate | `chain_resolved`: four links on springs that only pull, the table a unilateral constraint | `chain_links` 1/N |
| `incline` | a unilateral plane | `incline_resolved`: the same plane with Coulomb's friction | `friction` mu cot(theta) |
| `box` | a block: one coordinate on a face carries its four corners | `box_resolved`: four particles on six stiff springs | `sound` v/c_s |
| `spring` | a massless linear spring | `spring_resolved`: two beads and a cubic term | `spring_mass` m_s/m, `spring_cubic` k3 A^2/k |
| `table_pulley` | a block on a table and a hanging load on one coordinate | `table_pulley_resolved`: the string's mass along its path, the wheel's I | `string_mass` m_s/m, `pulley_inertia` I/(m r^2) |
| `double_pulley` | a load on a movable pulley and a counterweight on one coordinate: 2 d + c = const | `double_pulley_resolved`: both wheels' I | `pulley_inertia` 5 I/(r^2 (m_l + 4 m_c)) |

`world.py theory` reads each small parameter from the run and gives the error that it causes: the leading correction
times the motion's extent. `world.py theory --verify` runs the resolved form with the same bindings and measures the
largest distance apart of each particle that both forms hold. The programs in `worlds/ideal/` give, by `--verify`:

| Program | Estimated m | Measured m | Ratio |
|---|---|---|---|
| `ATWOOD_IDEAL_STRING` | 0.0457 | 0.00781 | 0.17 |
| `SLACK_STRING_PENDULUM` | 0.141 | 1.2 (0.151 up to the impact) | 8.5 (1.07) |
| `INCLINE_FRICTIONLESS` | 0.601 | 0.472 | 0.79 |
| `SPRING_IDEAL` | 0.00917 | 0.0138 | 1.5 |
| `ROD_PENDULUM_IDEAL` | 0.034 | 0.00753 | 0.22 |
| `ROD_PENDULUM_STIFF_ROD` | 0.0107 | 0.000756 | 0.07 |
| `BOX_RIGID` | 0.38 | 0.000323 | 8.5e-4 |
| `CHAIN_IDEAL` | 0.252 | 0.224 | 0.89 |
| `TABLE_PULLEY_IDEAL` | 0.0738 | 0.0147 | 0.20 |
| `DOUBLE_PULLEY_IDEAL` | 0.0351 | 0.0321 | 0.91 |

## Decisions (ideal parts, 2026-12-06, item 94)

I1. Two core rows were missing, and the engine has them now. A constraint that no rule eliminates is held by a
Lagrange multiplier: `constraint NAME LEFT = RIGHT` gives g = LEFT - RIGHT = 0 (a joint). `constraint NAME LEFT at_most
RIGHT` and `at_least` give a unilateral constraint g >= 0. The words `at_most` and `at_least` are words of the form, so
the grammar does not change.

The run solves M a = f + G^T lambda with G a = -q_dot . H q_dot on the active constraints, for each stage of RK4. After
each step it projects q and q_dot back onto the active constraints (by Newton's steps along M^-1 G^T, then the least
change in the kinetic metric). The active set holds every joint and each unilateral constraint that is closed and not
opening. A unilateral constraint lets go where its multiplier falls below 0. Where one closes, the impact is perfectly
inelastic: the closing speed goes to 0 (Moreau's sweeping process; Pfeiffer and Glocker 1996, chapter 7). Bisection on
the step's length finds each event to 1e-12 of the step, as for Coulomb's stops (A19.10).

The impact is not variational. The run records the energy that each impact takes, and the principles report gives the
balance E0 - E - (the impacts). The expressions of the rows also have `max` and `min`. A table with an edge is the set
max(y, x) >= 0.

I2. The `idealization` row is a core row with no physics: `edge` names a term of `physics.theories.tree.IDEAL`, `small`
writes the small parameter, and `resolved` names the resolved part. The tree's eight new terms are edges from the rigid
node to the Newtonian node. Each term has the power and the coefficient of its first omitted term and a source. The
run reads the small parameter at each sample under the key `ideal.EDGE`.

Reason: the tree already has a term for each limit. A part-specific term with a reading from the run uses the same
walk, the same refusal (A19.7) and the same error in metres.

I3. The compiler finds a part in the program's folder, then in `worlds/parts/`, then in `worlds/parts/ideal/`. Thus a
program writes `include atwood` with no path. The lock pins the parts of the library as any other part.

I4. A part's names are fixed: a part declares its own bodies (`Left`, `Right`, `Load`, `Pivot`). Reason: a param holds a
value in place of an identifier, and the include graph has a depth of one. Two copies of one ideal part in a program are not
possible. A param of type name is left open.

I5. The resolved string of the Atwood machine is the continuum limit of the beads. It is not N beads on springs. The
string's mass is spread along its path, and each piece moves at the loads' speed. Reason: beads over a wheel need a
contact with friction between each bead and the wheel. Also, the step cost grows as n^3 with the count of coordinates
(the mass matrix by nested duals): 10 free particles take 65 ms a step. The stretch edge (`string_transit`) is
measured on the string pendulum, which has two beads.

I6. The ideal part's params include the real body's numbers (m_string, inertia, mu). The ideal form reads them only
for its small parameters. Reason: `--verify` gives the same bindings to the resolved part, so one program states one
real world.

I7. The estimate of an edge is the leading correction times the motion's extent. It stands as an order of magnitude where
the term omits a coefficient. For the Atwood machine with a string of 5% of the loads' mass, the estimate is larger than the
measured error by a factor of about six: the string's inertia and its shifting weight act in opposite directions,
and the extent holds the distance between the two loads.

I8. `theory --verify` measures the distance apart over the whole run, and again up to the ideal run's first impact.
An impact breaks the expansion: the ideal string snaps taut at once, and the resolved string stretches and rings, so
the two runs part by more than any edge's correction after it. The slack string pendulum's edges estimate 0.141 m; the
runs part by 1.2 m over 2 s and by 0.151 m up to the impact at 1.196 s (a ratio of 1.07).

I9. A watch whose runs at h, h/2 and h/4 agree to 4096 units in the last place of the time takes its window from the
spread of the three runs and the cubic's distance from the quintic's root (A10.14). Richardson's ratio needs a step
error to divide, and a box under a constant force has none in RK4.

## Decisions (ideal parts, steps 4 to 7, 2026-12-12, item 94)

I10. The spring's load slides on a frictionless table along the spring's line, on one coordinate, so the planet's pull
does no work and the spring's own two edges alone part the forms. The two edges act in opposite directions: the cubic
term of 400 N/m^3 at 0.1 m raises the frequency by 3 k3 A^2/(8 k) = 3.75%, and the spring's 0.05 kg lowers it by about
m_s/(6 m) = 0.83% (two beads at a third and two thirds of the length move a share 5/18 of the spring's mass, against
Rayleigh's third for the continuum). Over one period (1 s) the edges estimate 0.0092 m and verify measures 0.0138 m
(1.5). The phase error grows with the time, so the estimate holds for about one period. Each edge alone, by the same
program with `include spring with cubic = 0 N/m^3` or with `m_spring = 0.005 kg`: the mass estimates 0.00167 m and
measures 0.00335 m (2.0); the cubic term estimates 0.00767 m and measures 0.0167 m (2.2). Together they measure less
than the cubic term alone, since the two shifts of the frequency cancel in part. The beads' own frequency grows as
the spring's mass falls, sqrt(6 k/m_s) per bead: at m_spring = 1e-4 kg it is 2190 rad/s, and the step of 1 ms
diverges, so a lighter spring needs a shorter step.

I11. The rigid rod's mass is in both forms: in the ideal form two beads turn with the bob, so the edge `sound` alone
parts the forms. Springs along the rod alone make a string of beads, free to bend: a first resolved rod of three
segments measured 0.074 m at the first bead, which lagged sideways as a string's bead does. Each bead now has a spring
of length zero to the midpoint of its neighbours, a discrete second difference that holds the beads on a line. The
pendulum released at 60 degrees: estimated 0.034 m, measured 0.0075 m (0.22). The swing stretches the rod by 2.8 mm at
the bottom, the longer rod swings slower, and the phase error grows over the run.

I12. The ideal box carries its four corners by `place_by` from one coordinate along the slope. This is the block as
one particle on the face with its corners drawn, and `--verify` compares each corner; a single particle shares no name
with the resolved form's corners. The edge `sound` stays as the tree writes it, first order in v/c_s: the error of a
push that crosses the body in L/c_s (Timoshenko and Goodier, chapter 15), the case of an impact. A body that moves with
no impact deforms only by its loads, a strain of order a L/c_s^2, second order. A uniform pull deforms nothing: speed
alone deforms no body (Galilean invariance). On the incline the box measures 0.00032 m against an estimate of 0.38 m
(8.5e-4): the weight across the face squeezes it by 0.32 mm. The estimate is an upper bound there, loose by about
c_s/v. The rod pendulum lies between (0.22): its load, m (g cos theta + v^2/L), changes with the swing. A rod ten
times stiffer (`ROD_PENDULUM_STIFF_ROD`, 10^5 N/m, a step of 0.25 ms) shows the order: the estimate falls by sqrt(10),
to 0.0107 m, and the measured error by 10, to 0.00076 m (0.07), the square of v/c_s.

I13. A held unilateral constraint with a corner opens where the motion passes the corner. On a table's top, max(y, x)
>= 0 is held along y = 0; past the edge its value is x, above 0, with no multiplier below 0. The run projected the
state back onto the set, which put the bead back on the edge and took its speed along x, with no impact recorded. The
substep now treats a held constraint whose g rises above 1e-9 as an event: bisection finds the corner, and the
constraint lets go there, unprojected (`unilateral_substep` in `simulation/action_world.py`). A held constraint of a
smooth set stays within 1e-13 of 0 by the projection, so no other world changes: the slack string pendulum's track is
the same to the last digit.

I14. The ideal chain is four links on the table's path, the links a quarter of the length apart along it: the chain
turns the corner at once, link by link, and its pull steps up by g/4 as each link passes the edge. The continuous
chain (s'' = g s/L) needs a potential for the hanging part and links of no mass, which no part holds. Both forms start
with every link on the table, moving at 0.5 m/s, the leading one 0.05 m from the edge, so they start in one state. The
resolved links are joined by springs that pull and do not push: a chain folds. The edge `chain_links` 1/N = 0.25
estimates 0.25 m over the extent of 1.01 m, and verify measures 0.224 m at 0.6 s (0.89). The leading real link leaves
the edge along the top, flies out from the face and strikes it, so less of the chain hangs below the edge and the real
chain falls behind the ideal one. The ideal chain's pull steps as each link passes the edge, and the step's error at a
jump of the force is of order h, past the precision line's max |a| dt^2/2: at 0.6 s the leading link hangs 0.61424 m
at dt = 0.001 s, 0.61369 m at dt = 6.25e-5 s, and the closed form, phase by phase, gives 0.61362 m. The ideal run
errs by 0.6 mm, a share 0.003 of the 0.224 m that verify measures.

I15. The table pulley is the Atwood machine with one load on the table: the same two edges and the same resolved
string, spread along its path with the hanging piece's weight. The quarter of the wheel that the string wraps is left
out of the string's weight, a share of order r/(0.3 m) of the hanging piece's change of energy. Its edges estimate
0.074 m and verify measures 0.0147 m (0.20); the extent of 1.23 m holds the distance between the block and the load, as
for the Atwood machine (I7).

I16. The movable pulley's load holds the movable wheel's mass in both forms, so its weight and its inertia in
translation part neither form from the other; the resolved form adds the two wheels' turning. The movable wheel rolls
up the string's piece at rest beside it (omega = v/r), and the fixed wheel carries the string at 2 v (omega = 2 v/r):
5 I/r^2 at the load's speed, against the moving mass m_l + 4 m_c of the load's coordinate. The `small` row writes that
share, so the term's coefficient of 1 holds. The string's mass is left ideal in both forms: its pieces move at 0, v
and 2 v, and a resolved string would need each piece's speed. The edge estimates 0.035 m and verify measures 0.032 m
(0.91).

I17. `theory --verify` warns where the resolved run leaves the motion: its particles more than 100 times the extent
(or the estimate, the larger) from the ideal run's. The resolved forms hold stiff springs on light beads, and a step
past their limit of stability diverges without a refusal from the run: the spring with m_spring = 1e-4 kg measured
2.47e+100 m at dt = 1 ms. The warning names the step as the likely cause; the measured figure stays in the report.

## 9. The emit stage: from source to native code (owner, 2026-12-06)

The compiler knows the equations, the types and the units of each world before the run. The emit stage uses this
knowledge. It does not convert Python to C. It writes a new program for each world: one step of the world's
integrator, as straight-line interval code. The stage comes after `action` and before `lower`.

The chain of the compiler is now:

| Stage | Input | Output |
|---|---|---|
| lex, parse, link | the source text | the syntax tree, with each name resolved |
| check | the syntax tree | each value with its type and unit, proven |
| action | the checked program | the action IR: coordinates, the terms of L, constraints |
| emit | the action IR | the equations as exact expressions, then the step as interval operations (the emit IR) |
| back end | the emit IR | Python or C source, then a function the run calls |

The parts:

- `mathematics/symbolic.py`. Exact expressions: sums of monomials, rational coefficients, rational exponents, sin
  and cos. The derivative by rule. The proofs of each rule are in the module's text.
- `simulation/language/emit.py`. The model of a world, the equations, and the step as a `Program` of interval
  operations (the emit IR). Each shared subexpression is made once.
- `simulation/language/emit_targets.py`. The back ends and the run. `simulation/language/emit_runtime.py` is the
  run-time of the Python back end.
- `tools/emit_check.py`. The comparison with the reference engine.

The commands:

- `world.py stage emit FILE` prints the equations in the world's named constants, the table of the constants, and the
  code. `--target c` prints the C.
- `world.py run --backend reference|emitted-py|emitted-c FILE` selects the engine that steps the world.

### 9.1 The equations

The model gives the places of the particles as functions of q and t, U, and T (or the kinetic part of H). The stage
differentiates them exactly:

- the forces Q_i = -dU/dq_i;
- the mass matrix M = d2T/dv2. If M is constant, the stage inverts it in exact rationals;
- for RK4, the accelerations q'' = M(q)^-1 (dL/dq - (d2L/dv dq) v - d2L/dv dt). If M changes with q, the stage
  inverts it by its adjugate for up to three coordinates.

The rule of Pythagoras (sin^2 + cos^2 = 1) is in the simplifier, so a rod gives M = m l^2 as a constant. The stage
proves that M is constant from the expression. The reference engine tests M at one state only (A10.9).

### 9.2 The emit IR

A `Program` is a list of instructions. Each instruction makes one interval:

`in NAME`, `k LO HI`, `add`, `sub`, `mul`, `div`, `neg`, `sqr`, `sqrt`, `sin`, `cos`.

A world has three programs: `init` (the start's numbers to the state), `step` (the state to the state one step
later) and `observe` (the state to the watched quantities). The state is a list of intervals. The last interval is t.

### 9.3 The back-end interface

A back end must give three things:

1. `source(emitted)`: the text of the three programs in its language.
2. `load(emitted)`: a runner. The back end can build the runner once and keep it in a cache.
3. The runner's `init(start)` and `steps(state, n)`. `steps` gives the state and the watched quantities after each of
   n steps. Each number is a pair (lo, hi) that encloses the exact value of the integrator's step.

`emit_targets.BACKENDS` holds the back ends by name. The run (`emit_targets.run`) is the same for all back ends: it
calls `steps` in blocks of 512 and reads the watches. To add a back end (WebAssembly, a GPU), write the three things
and add one line to `BACKENDS`. The back end must round outward: the rule for each instruction is in 9.4.

### 9.4 The two back ends

- Python (`emitted-py`). Each value is two floats. IEEE 754 rounds + - * / and sqrt to the nearest float. One step
  of `math.nextafter` down and up encloses the exact result. A product with a constant point uses the sign of the
  constant and needs two products in place of four.
- C (`emitted-c`). The same program in C99. The system `cc` compiles it with `-O2 -frounding-math -fno-fast-math
  -ffp-contract=off`. ctypes loads it. The step runs with `fesetround(FE_UPWARD)`. An upper end is `a op b`. A lower
  end is `-((-a) op b)`, which rounds down. The library is kept in the system's temporary folder, by the SHA-256 of its
  source and flags.

sin and cos are not correctly rounded in a libm. Both run-times prove them: the argument minus k pi/2 (pi/2 between
two floats, checked against pi in integer arithmetic by Machin's formula when the module loads), then the Taylor
series to degree 17 or 18 in interval arithmetic, and Lagrange's bound on the rest. On an interval, the ends give the
result, and a maximum or a minimum inside the interval sets the end to 1 or -1.

### 9.5 The check against the reference

`tools/emit_check.py` runs each world with the reference engine and with each back end. After each step, the
reference engine's state must be in the back end's enclosure. Each watch of the reference must be in the back end's
window.

Measured on 2026-12-07 (Apple silicon; CPython 3.13.9 and PyPy 3.12.15). The wall time is the run alone: the
reference engine's run (with its half step and quarter step runs, A10.10), or the emitted run. The C build is outside
the clock. "Outside" counts the reference values out of the enclosure, over every step and every coordinate.

| World | Steps | Reference s (CPython / PyPy) | emitted-py s (speed-up) | emitted-c s (speed-up) | Outside | Widest enclosure at the stop (C), share of the scale |
|---|---|---|---|---|---|---|
| ROD_PENDULUM | 1030 | 0.49 / 0.24 | 0.13 (3.9) / 0.20 (1.2) | 0.007 (75) / 0.015 (16) | 0 | 9.9e-13 |
| KEPLER_ORBIT | 16000 | 4.75 / 1.00 | 0.079 (60) / 0.10 (9.9) | 0.042 (113) / 0.047 (21) | 0 | 0.035 |
| DRIVEN_PENDULUM | 24000 | 58.2 / 12.0 | 1.89 (31) / 1.47 (8.2) | 0.15 (382) / 0.093 (128) | 0 | 7e-3 rad at 10 s; no bound by 30 s |
| DRIFT_PROTON_AND_ALPHA | 400 | 1.05 / 0.43 | 0.008 (135) / 0.022 (20) | 0.003 (401) / 0.007 (62) | 0 | 1.4e-4 |

The watch `turn` of ROD_PENDULUM fires in [1.029, 1.030] s in both back ends. The reference's window,
[1.0290895128, 1.0290895133] s, is in it.

The widths follow E4. The rod stays narrow (1e-12 of the scale). The orbit's box grows by the wrapping effect to 3.5%
of the radius after 2.6 turns. The three driven pendulums start at 2.5 rad, near the top, where the period changes fast with the
energy. Each box grows by the wrapping effect and this shear: 4e-4 to 7e-3 rad at 10 s, then without bound once sin and
cos of the box reach -1 and 1 (by 30 s). The 30 cm pendulum is chaotic, and no narrow enclosure of it can exist. The cycloids of the drift turn 4 times; the box grows to
1.4e-4 of the speed. The Python back end on PyPy is slower than on CPython for the rod: the trace of sin and cos does
not warm up in 1030 steps.

### 9.6 Tight enclosures: Lohner's method

The box of 9.5 grows by the wrapping effect (E4). The emitted run now keeps the state as a set
{x + A r : r in a box}: x is a point, A is a matrix of floats, r is one interval for each axis of A. One step:

1. The `step` program steps the point x. The result m encloses the step of x.
2. The `jacobian` program gives J, the step's Jacobian over the hull of the set. The stage makes it from the
   symbolic derivatives of the forces, the drift, the accelerations or the field (mathematics/symbolic.py), by the
   chain rule through the stages of the integrator.
3. The new point is the middle of m. The new axes A' are Q of the QR factors of mid(J A), with the columns in the
   order of their reach. The new box is r' = [A'^-1] (J A) r + [A'^-1] (m - x').
4. [A'^-1] holds the exact inverse of A': with C = Q^T and e = ||I - C Q|| (enclosed), A'^-1 = C + F C, and
   ||F|| <= e / (1 - e).

By the mean value theorem, each true state after the step is in the new set. The run reports the hull of the set,
intersected with the plain box step of the last enclosure. Both back ends do the same steps: the Python run-time
(`emit_runtime.Lohner`) and the C prelude (`advance`, `lsteps`).

Groups. The coordinates that do not act on one another (the exact zeros of J) are in separate groups. Each group has
its own frame. The three driven pendulums are three groups, so the chaotic one does not widen the other two.

The lost frame. If the hull of a group's frame is wider than 1000 times the plain box (plus 2^-40 of its size), the
frame is lost: the group begins again from the plain box. The time of the first loss is kept.

Lyapunov growth. Each group carries a unit tangent u, stepped by mid(J). The sum of ln |J u| up to the loss, divided
by the time, is the largest Lyapunov exponent of the group, measured. `world.py run --backend emitted-c` prints a
row for each group: the exponent and "held to the stop" or "lost at T s: chaotic, no narrow enclosure past it".

Widths at the stop, the widest coordinate, emitted-c, measured on 2026-12-12 (0 reference values outside in all four
worlds, both back ends):

| World | Box (E4) | Lohner | Share of the scale, box / Lohner | Lyapunov exponent, /s |
|---|---|---|---|---|
| ROD_PENDULUM, 1.03 s | 1.9e-12 | 4.2e-13 | 9.9e-13 / 5.2e-13 | 0.73 (1 s: regular shear) |
| KEPLER_ORBIT, 2.6 turns | 2.8e5 m | 7.1e-3 m | 0.035 / 8.1e-10 | 2.7e-4 |
| DRIFT_PROTON_AND_ALPHA | 14 m/s | 3.8e-8 m/s | 1.4e-4 / 3.4e-13 | 1.7e-3 |
| DRIVEN_PENDULUM 5 mm, 120 s | 1.1e5 rad | 5.0e-8 | no bound / narrow | 0.050 |
| DRIVEN_PENDULUM 6 cm, 120 s | 1.2e5 rad | 3.4e-7 | no bound / narrow | 0.048 |
| DRIVEN_PENDULUM 30 cm | 0.021 rad at 10 s | 7.7e-10 at 10 s, 0.038 at 30 s, lost at 33.5 s | no bound past 33.5 s | 0.70 |

The 30 cm pendulum is chaotic: a width doubles in 1.0 s. From 7.7e-10 rad at 10 s to 0.038 rad at 30 s is a growth
of e^0.89 each second. No method encloses it narrowly for long: the width at the start (2^-53 of 2.5 rad) reaches
1 rad after about 40 s.

Cost. The C run of the frame is 1.1 to 1.5 times the box run (Kepler 0.057 s, the driven pendulums 0.40 s). The
Python run of the frame is 4 to 30 times slower than its box run (Kepler 2.2 s).

### 9.7 The implicit midpoint rule: Newton, then Krawczyk

A world whose mass matrix moves with q (a bead on a hoop, a double pendulum) steps by the implicit midpoint rule:
z1 = z0 + h X((z0 + z1) / 2, t + h/2), with z = (q, p) and X Hamilton's field. The step is not straight-line code.
The stage emits two programs: `field` (z, t to X) and `fjac` (z, t to dX/dz, by symbolic differentiation). The
run-time of each back end does the rest:

1. Newton's method in floats finds z, an approximate z1, from the middle of the box of z0.
2. Y is the float inverse of I - (h/2) dX/dz at z.
3. Krawczyk's operator K(Z) = z - Y g(z) + (I - Y g'(Z)) (Z - z), with g(z1) = z1 - z0 - h X((z0 + z1)/2, tm),
   is taken over the whole box of z0. If K(Z) is inside Z, each z0 of the box has exactly one solution in Z, and it
   is in K(Z). Z grows from a small box around z until the test holds (at most 30 tries). If the test does not hold,
   the run stops with its reason.
4. For Lohner's frame, the step's Jacobian over the hull is (I - (h/2) A)^-1 (I + (h/2) A), A = dX/dz over the
   midpoints. The inverse is enclosed for every A in its range: with E = I - Y M, M^-1 = Y + F Y, ||F|| <= e/(1 - e).

X comes from the model: from a Lagrangian with T quadratic in v, p = M(q, t) v + b(q, t), so v = M^-1 (p - b) (the
adjugate for up to three coordinates) and p' = dL/dq at that v. From a hamiltonian row quadratic in p, X = (dH/dp,
-dH/dq). A T that is not quadratic in v (a relativistic particle) is refused with its reason.

## Decisions (the emit stage, 2026-12-07, item 94)

E1. Each constant is the binary64 float that the reference engine uses, as the exact rational that it is. The
symbolic stage does not round. The emit stage encloses each folded number in the smallest pair of floats.

Reason: the check compares the back end with the reference run, which uses these floats. The measured range of a
constant (G M of the Earth) is the work of the proven path of the reference engine. A later option can give a
constant as an interval.

E2. The enclosure is of the exact integrator step (Stormer-Verlet, RK4 or Boris) from the reference's start. It does
not enclose the error of the integrator against the exact flow. The reference engine estimates that error with its
half step and quarter step runs (A10.10), and the emitted run does not do these runs.

Reason: the owner asked for the step of the integrator. The truncation estimate is a separate run of the same code
at h/2.

E3. The emitted step holds Stormer-Verlet, RK4 and Boris. It refuses the implicit midpoint rule with its reason.
(Done on 2026-12-12: see 9.7 and E10.) The
enclosure of an implicit step needs an interval Newton operator (Krawczyk), and the stage has the Jacobian for it by
symbolic differentiation. That is the next step.

E4. The state is a box: one interval for each coordinate. A box grows by the wrapping effect: a step that turns the
state (a pendulum, an orbit, a gyration) turns the box, and the next box must hold the turned box. In a regular
motion the width grows slowly. In a chaotic motion it grows as the motion separates nearby states, and then no
enclosure of the exact step can be narrow. The remedy for the regular case is Lohner's method (a box in turning
axes, mathematics/lohner.py). That is the next step after E3.

E5. A watch "X reaches v" fires in the window [t_a, t_b]: t_a is the last time at which X - v is surely on its
first side, and t_b is the first later time at which it is surely on the other side. The reference's time must be
in this window. The window is one step wide where the enclosure is narrow.

E6. A stop at a time T stops after round(T / h) steps. A stop at a watch stops at the end of the watch's window.

E7. The equations print in named constants: the planet's G M and R, the mass m_NAME of each particle, the length
l_NAME of a rod, and c0, c1, ... for the other constants of the trees. Two constants with the same unit and the same
value (or its negative) have one name. A sum under a root or a reciprocal is written once, as s1, s2, ..., with its
definition. The code holds the exact rationals.

E8. The C build is cached by the SHA-256 of its source and flags, in the system's temporary folder. The build time
is not in the wall time of a run. The emit stage itself takes less than 0.1 s for each of the four worlds.

E9. The emitted run carries Lohner's frame by default (`enclosure="lohner"`); `enclosure="box"` gives the box of E4.
The frame is per group of coordinates that do not act on one another. A frame is lost when its hull is wider than
1000 times the plain box plus 2^-40 of the box's size; the group then begins again from the plain box. The reported
state is the frame's hull intersected with the plain box. The frame's Jacobian belongs to the discrete step itself (the chain rule
through the integrator's stages on the symbolic derivatives) in place of the continuous flow.

Reason: the frame is never wider than the box by more than the factor, so it cannot make an answer worse than E4.
The factor 1000 and the floor 2^-40 keep a frame at the start, where the box can have width 0 on a coordinate. The
exponent is measured only while the frame holds: after the loss the hull is the plain box, and mid(J) over it does
not follow one motion.

E10. The implicit midpoint rule is emitted as the field X and its Jacobian; the back end's run-time solves and
encloses the step (9.7). Newton's iteration stops at a correction of 4e-16 of the value, or where the correction
stops falling below 1e-10. Krawczyk's box starts at the Newton point plus twice the size of Y g(z), and grows by half
its width at each failed test.

Reason: the enclosure comes from Krawczyk's test alone, so Newton's accuracy only sets the width of K. A failed
test means that the box of z0 is too wide for one Newton matrix; the run then stops with its reason, and does not
give a number it cannot prove.

E11. The C build uses -O2 up to 8000 interval operations, -O1 up to 30000, and -O0 above. The triple pendulum's
field and Jacobian (the adjugate of a 3 by 3 mass matrix that moves with q) are 70000 lines of C; cc -O2 takes more
than 3 minutes on them.

Reason: the build is once for each world (E8), but a build of minutes blocks the sandbox. The next remedy is an
interval linear solve in the IR, in place of the symbolic adjugate.

## 10. The emit stage: a world's step as straight-line interval code (2026-12-12)

A second lane wrote this section beside section 9, from the same start. Section 9 holds the emit IR, the back
ends, Lohner's frame and the implicit midpoint rule; this section adds the Scene's own bodies (10.5), the Rayleigh
function under RK4, scheduled forces as phases of the step, and the coverage. Its decisions are E12 to E18; where one
repeats a decision of section 9 (E12 and E1, E13 and E2, E16 and E5), section 9's governs.

The compiler knows the equations, the types and the units of each world before a run. The emit stage
(`simulation/language/emit.py`) uses this knowledge. It writes one step of the world's integrator as a program of
interval operations, specialized to the world. A back end prints the program in its language and runs it. The run
holds no object and no unit, because the check stage has proven the units.

The stage sits between the action stage and the lower stage. `world.py stage emit FILE` prints the equations and the
program. `world.py run --backend emitted-py|emitted-c FILE` runs the world on a back end.

### 10.1 The model

The model of a world is a set of exact expressions (`mathematics/symbolic.py`). An expression is a sum of monomials.
A monomial is an exact rational times a product of bases, and each base has a rational exponent. A base is a
variable, `sin` or `cos` of an expression, or a sum under a root or a reciprocal.

A world of the action's rows gives these expressions:

- the coordinates q0, q1, ... (an axis of a free particle, the angle of a rod, a coordinate that the program names);
- the place of each particle as a function of the coordinates and t;
- U, the sum of the potential rows and the planet's pull;
- T(q, v, t) = sum of 1/2 m |x_dot|^2 and the lagrangian rows, or the kinetic part of H where the world gives H.

The velocity of a place comes from the chain rule:

```
x_dot = sum_j (dx/dq_j) v_j + dx/dt
```

The stage writes the planet's pull as the reference writes it (`physics.analytical.potentials.planet_pull`), with
rise = |x|^2 + 2 R y and r = sqrt(rise + R^2):

```
U = G M m rise / (R r (r + R))
```

The listing names each constant of the world (`m_Bob`, `l_Bob`, `GM`, `R`) and prints the equations in these names,
with a table of values. The step holds the exact value of each constant.

### 10.2 The equations

The rules of `mathematics/symbolic.py` differentiate the model: the sum rule, Leibniz's rule, the power rule, the
derivatives of `sin` and `cos`, and Pythagoras (sin^2 + cos^2 = 1). Each rule has its proof in the module's
docstring. The root of a square stays a base of its own: sqrt(x^2) = |x|, and the stage does not fold it to x.

The forces are Q_i = -dU/dq_i, and the mass matrix is M = d2T/dv2. For Stormer-Verlet, M must be constant. The
stage inverts it in exact rationals by Gauss and Jordan. The drift is q_dot = M^-1 p. Where the world gives H, the
drift is q_dot = dH/dp, and d2H/dp2 must be constant.

For RK4, the accelerations are those of Euler and Lagrange:

```
q'' = M(q)^-1 (dL/dq - (d2L/dv dq) v - d2L/dv dt)
```

A Rayleigh function R(q, v, t) adds the generalized force -dR/dv_i to the right side (Lagrange and d'Alembert).
The reference steps such a world by RK4 (A10.9). The stage refuses an R of degree one in v (Coulomb's friction),
which the reference steps by events. For an RK4 world, the reference reports the momenta p, the derivatives of T by v. So the observe
program gives p from (q, v, t), and the check compares p.

The stage inverts a constant M in exact rationals. It inverts a moving M of one, two or three coordinates by its
adjugate over its determinant, as expressions.

### 10.3 The step

The step is the world's own integrator, the one that the reference runs (A10.9): Stormer-Verlet, RK4 or Boris. A
`Program` holds the step as straight-line code. Each instruction makes one value, a pair (lo, hi) of floats:

```
in NAME | k LO HI | add A B | sub A B | mul A B | div A B
neg A | sqr A | sqrt A | sin A | cos A
```

The program makes each subexpression once. Three programs make an emitted world:

- `init` takes the start's numbers to the state;
- `step` takes the state to the state one step on;
- `observe` takes the state to the places and velocities that the watches read.

Stormer-Verlet, with the state (q, p, t):

```
p_half = p + h/2 Q(q, t)
q1 = q + h q_dot(p_half)
p1 = p_half + h/2 Q(q1, t + h)
```

RK4 has the state (q, v, t) and four stages of q'' at t, t + h/2, t + h/2 and t + h.

Boris steps charges in uniform E and B and in the Coulomb field of each other charge, as the reference does
(`simulation/charges.py`, A11.12). The state is each charge's place x, its velocity w half a step back, and t. With
c = q h / (2 m), t_B = c B and s = 2 t_B / (1 + t_B^2), each an exact rational:

```
x1 = x + h w
w- = w + c E(x1);  w* = w- + w- x t_B;  w1 = w- + w* x s + c E(x1)
```

### 10.4 The back ends

A back end (`simulation/language/emit_targets.py`) gives three things: `source(emitted)`, the text of the program;
`load(emitted)`, a runner made once; and the runner's `init(start)` and `steps(state, n)`. Every number that the
runner gives is a pair (lo, hi) that holds the exact value.

- `emitted-py`: plain floats in pairs. IEEE 754 rounds `+ - * /` and `sqrt` correctly to the nearest float, so one
  step of `math.nextafter` down and one step up hold the exact result (`simulation/language/emit_runtime.py`).
- `emitted-c`: the same program in C99, built by the system's `cc` with `-frounding-math -fno-fast-math
  -ffp-contract=off`, and loaded by `ctypes`. The step runs with the rounding mode upward. A lower end is
  -((-a) op b), which rounds down. The back end widens `sqrt` by one step each way, whatever the libm does with the mode.
  A cache keeps each build by the hash of its source and its flags.

No libm rounds `sin` and `cos` correctly, so both back ends prove them. The argument less k pi/2 comes first, with
pi/2 held by two floats. An import checks the two floats against pi, which Machin's formula gives in integers to 40
digits. Then the Taylor series runs to degree 17 (sin) or 18 (cos) in interval arithmetic, and Lagrange's bound,
|f^(m)| <= 1, gives the tail.

A third back end (WebAssembly, a GPU) gives the same three things, and `BACKENDS` names it.

`tools/emit_check.py` runs a world on the reference and on each back end. The reference's state after every step must
lie inside each back end's enclosure. `tools/emit_coverage.py` does this for every program, and
`docs/lab/emit_coverage.md` gives the table and the counts by reason.

### 10.5 The Scene's own bodies

A program of Tiers 0 to 5 with no rows of the action lowers to the Scene's calls (`action.calls`). The stage writes
the step of three kinds of body there (`simulation/language/emit_scene.py`):

- A body with no mass and a given acceleration a steps by forward Euler (A0.16, A1.7): x1 = x + v h, v1 = v + a h.
- A body with a mass that steps by its action (`step_by_action`, A10.9) steps by Stormer-Verlet in its velocity form,
  with a = -grad U / m:

  ```
  x1 = x + h v + (h^2 / 2) a(x)
  v1 = v + (h / 2) (a(x) + a(x1))
  ```

  U is the planet's pull in the ground's coordinates (A5.27), -m g . x for the uniform field (A2.14), -F . x for
  each given force (A2.12), and -F . (x1 - x2) for a pair of forces (A2.15).
- The other bodies with a mass step together in Tier 5's World (A5.5, A5.7): the bodies in gravitation, and the
  bodies of a scene that names its integrator. The scene's integrator steps them: explicit Euler, symplectic Euler
  or velocity Verlet. The acceleration of body i is the uniform field's g (A2.7) and a sum over the other bodies j:

  ```
  a_i = g - sum_j G m_j (x_i - x_j) / |x_i - x_j|^3 (REACH / |x_i - x_j|)^(n - 2)
  ```

  G m_j is the exact product of the two floats, or the body's own G M where the program gives it (A5.43). REACH is
  1 m. The power n is 2 in our universe, the value of A5.3 where a program bends it, and d - 1 in d > 3 axes
  (A1.14). The World's Richardson table and its sensitivity move no midpoint, so the emitted step leaves them out
  (E13). A pair of bodies with a radius carries a guard. The run fails where a body may lie inside the other's
  radius, because the reference refuses that place (A5.47).

A force can begin or end at a moment (A0.26). The change is in force after the first step at which the clock's
range reaches the moment. The stage finds that step with the Scene's own arithmetic. The emitted world then
holds one step program for each phase, and each back end changes the program at the first step of each phase.

An acceleration added to a body with no mass from a moment (`accelerate`) is a change of the same kind. The
emitted step adds the given acceleration and each one in force, earliest moment first, as the Scene does. Each sum
has one rounding, so the reference's float lies inside (E13).
The planet switched on or off at a moment (`switch planet`) begins a phase too, and the action's step holds the
planet's pull only in the phases where the planet is on (A5.15).

A charge goes to the Boris step. The stage refuses these worlds, and the reason names the part:

- a world with a bend or a constraint;
- a world with a non-variational part;
- a world with a body of a size.

### 10.6 Refusals

A world that the stage does not hold raises `NotEmitted`, and the reason names the part. The reference engine runs
that world. The stage refuses the implicit midpoint rule, because an enclosure of its solution needs an interval Newton
operator.

## Decisions (the emit stage, 2026-12-12, item 94)

E12. Every constant of a world is the binary64 float that the reference runs with, taken as the exact rational that
it is. Every fold of constants in `mathematics/symbolic.py` is exact. The stage rounds only when it writes a constant
into the program, as an enclosure of two floats (`emit.enclose`).

Reason: the back end must hold the reference's values, and the reference runs with these floats. A range on an input
(9.8 m/s +- one step) is the reference's own business. The midpoint is the float of the computation.

E13. An emitted enclosure holds the exact value of the integrator's step from the enclosure of the state before it.

The reference computes the same step in floats. Each correctly rounded operation is monotone, so where the reference
takes the same operations in the same order, its float lies inside the enclosure. Where its order differs (the nested
duals of the action), the check of `tools/emit_check.py` measures the containment at every step. The declared error
of the integrator (A0.16, A5.6) moves no midpoint, so the emitted step leaves it out. The enclosure holds the
integrator's motion. The reference's ranges hold the true motion.

E14. A coefficient 1/q is one division by q. This division gives a narrower range than a product with 1/q. A product or a
quotient with a point constant takes one multiplication per end.

E15. The proven `sin` and `cos` are part of each back end's run-time, with the check of pi/2 at import. A wider
argument than 6 gives [-1, 1]. A range that may hold a maximum or a minimum gives 1 or -1 at that end.

E16. A watch `X reaches v` fires in the window [t_a, t_b]. At t_a, X - v is last surely on its first side. At t_b, X - v
is first surely on the other side. The reference's window must lie inside the back end's window, or hold it. The
reference's window can be the wider one, because the reference adds the declared error of its integrator to its
ranges (E13).

E17. A program with no rows of the action and with a charge goes to the Boris step. Any other program with no rows goes
to the step of the Scene's bodies (section 10.5). Reason: before E17, every such program went to Boris, and the reasons of its
refusals named charges where the program had none.

E18. The World's reference computes each pull in another order than the emitted expression. With a step of 1e-14 m in
width, the reference's float can lie outside the emitted enclosure (`FOUR_AXES_ORBITS` in C, at its second step). So
the emitted step widens each pull by gamma_K times the sum of the sizes of its terms.

Take u = 2^-53. Then gamma_K = K u / (1 - K u)
bounds the relative error of a chain of K correctly rounded operations (Higham, *Accuracy and Stability of
Numerical Algorithms*, section 3.1). K is 64 + 2 (n + d) + N for N bodies, which is more than the reference's count.
The wider enclosure still holds the exact value. With it, the monotone rounding of E13 puts each float of the
reference inside, at every step.

A body that steps by its action takes its acceleration from the reference's nested duals, which divide m g by m.
So the emitted step widens that acceleration by gamma_64 times its own size, for the same reason.

## Decisions (showcase worlds, 2026-12-12, item 94)

Two flagship worlds in `worlds/showcase/`: a probe that takes three gravity assists and is handed from Newtonian to
post-Newtonian gravity at a pulsar (SLINGSHOT_TO_LICH), and the same planets in a space of four axes (FOUR_AXES_LICH),
each with a twin that bends one assumption.

S1. `gravitation on` in a world of the action's rows is Tier 5's mutual pull among the particles with a mass: one
`gravitation` term over them, U = -G m_a m_b / r for each pair, bent as Tier 5 bends it (A5.3 the power, A1.14 four
axes, where the power is d - 1). Before, the row was read and dropped: Q_U was zero. A held particle (`place_by`)
pulls and is not pulled. Reason: the row means the same thing at every tier; a world of particles is the natural home
of a pull among particles.

S2. A fourth theory, `post_newtonian`, is a variant of an action world: the Einstein-Infeld-Hoffmann Lagrangian to
order 1/c^2 (the tree's POST_NEWTONIAN node), its kinetic term v^4 / 8c^2 for each post-Newtonian particle, its pair
term G m_a m_b / (2 r c^2) [3 (v_a^2 + v_b^2) - 7 v_a.v_b - (v_a.n)(v_b.n)] for each pair with a post-Newtonian member,
and its three-body term -G^2 m_a m_b m_c / (2 c^2 r_ab r_ac). It is refused without gravitation of power 2.
`theory adaptive` hands a particle up from newtonian to post_newtonian where its margin, the share over GM/(r c^2)
(the edge's PHI_OVER_C2 term), falls past 1, and back down where it recovers; the parent is post_newtonian where the
world holds an unbent pull in three axes, special where it holds none, and none where the pull is bent (an inverse-cube
law has no post-Newtonian expansion in the tree). The state map carries q and p; v is found from p = dL/dv by Newton's
method from the Newtonian guess, its Jacobian the mass matrix by nested duals. The step is the implicit midpoint rule
(the Lagrangian is not separable). Reason: the hand-over from Newton to the first post-Newtonian order is the
cheapest real jump of the theory tree that a gravitating world meets, and the EIH Lagrangian is the textbook form
(Landau and Lifshitz, The Classical Theory of Fields, section 106).

S3. The gravitation row takes an optional `reach R` (a length) for a bent power: U = -G m_a m_b / r (R / r)^(n-2) /
(n - 1), so at r = R the bent pull equals Newton's. R was fixed at 1 m (fields.REACH), which makes a bent pull vanish at
astronomical distances (by (1 m / 5e10 m)^1 = 2e-11 for n = 3). The default stays 1 m. Recorded as a re-opening of
A5.3 in docs/notes/tier_notes/tier5.md (item 23). Reason: the reach is the scale at which the two laws are compared; a
world must choose it, as it chooses G.

S4. A `space` shot of a scene with no wire is drawn by viz/film/bodies.py: the particles of the action world as lit
spheres with their trails, under the same camera lines (orbit, follow, look_at, ease) with particles as targets, and a
badge read from the run (the time, each moving particle's speed, its distance from the heaviest particle, its theory
and margin). A world of four axes is drawn as a projection: the x-w plane turns once in 40 film seconds and w is
dropped. No grammar changed: the shot's rows are the space layout's. Reason: the space layout already says "a 3D
film"; the back end for particles is its second case. The sizes of the spheres are pictures.

S5. Störmer-Verlet is chosen when M does not depend on q. The test was T0 = 0 (T's part with no velocity), which
refuses a world with a held particle that moves (its place_by makes T0 a function of t alone). The test is now
dT0/dq_k = 0 for each coordinate, by one dual each. Recorded as a re-opening of A10.9 in
docs/notes/tier_notes/tier10.md. Reason: a held particle's kinetic energy is a function of time; it does not touch
the equations of motion, and the implicit midpoint rule cost ten times the step.

S6. The planets of the showcase are held on circles (`place_by`), at the periods and masses of PSR B1257+12
(simulation/datasets/psr_b1257.py, Konacki and Wolszczan 2003), the radii by Kepler's third law from the periods and
the pulsar's canonical 1.4 M_sun. The eccentricities (0.0186, 0.0252) and the planets' pulls on the pulsar are left
out: the largest m/M is 2.8e-5. The masses are written as nominal lets with the dataset named; the phases and the
probe are the scenario's own.

S7. The twins. SLINGSHOT_TO_LICH_TWIN_INVERSE_CUBE bends gravitation to 1/r^3 with R = aB (Poltergeist's circle), the
planets on circles at the bent law's rates, the probe started as in the original. FOUR_AXES_LICH puts the planets in
four axes at the speeds that hold them in three; its twin uses 1/r^3 in three axes (Gauss's law A1.14 refuses 1/r^2 in
four axes), so the twin shows that the inverse-cube law itself takes the orbits away.

S8. Known issues left open. (a) The handover log's share of p^2/2m (handover.py, entry["kinetic"]) counts the axes as
len(p) // len(names), wrong when held particles have no coordinates; it labels a display number only. (b) The theory
map's crossing line prints the parameter value beside the symbol of the term whose margin crossed, which reads as v/c
where it is GM/(r c^2). (c) At a step of 10 s the integrator's error near periapsis, about (h/tau)^2/24 with tau = r/v
of 900 s, is 5e-6, the size of the post-Newtonian terms (3e-6): the run reports Richardson's estimate beside the
shift, and resolving the shift needs an adaptive step that the action's rows still lack.

## Decisions (showcase: the magnetic bottle, 2026-12-12, item 94)

The owner asked for more complex worlds in the language, with jumps in the tree of theories and more fundamental
bends. The magnetic bottle and its twin with a magnetic pole are two of them: `worlds/showcase/MAGNETIC_BOTTLE.scene`
and `worlds/showcase/MAGNETIC_BOTTLE_MONOPOLE.scene`. They use the general rows `loop`, `monopole`, `body` and
`bend`. They add no row of their own. The capabilities that were missing are general, and each is below.

B1. The engine keeps the path of each charge. `Charges.paths` holds (t, x, v, B at x) at the end of each step, as
binary64 middles. Past 40000 samples, every second sample goes and the stride doubles. Reason: a turning point, the
swing of mu and a film's trail are readings of the whole path. The end state alone cannot show them.

B2. The guiding centre is a level of theory below the Lorentz force. The principles report reads it from the run in
the section "The guiding centre (adiabatic invariants)" (`simulation/gyration_readings.py`,
`simulation/language/principles_magnetic.py`). For each charge it gives:

- the pitch angle, r_L and the least scale length L_B = |B| / |grad |B|| at the guiding centres that the charge
  visits (a pole or coil that it never nears does not shorten L_B);
- the mirror ratio B_m / B_0 of the weaker side, and the loss cone asin(sqrt(B_0 / B_m));
- the fate that the guiding centre predicts: trapped where sin^2(alpha_0) > B_0 / B_m;
- the fate of the run: lost where the guiding centre lies past a mirror's place along the line;
- the turning points, and mu: its swing within a gyration and its spread over the turning points.

At a turning point v_perp = |v|. Thus mu = m |v|^2 / (2 B) there has no swing from the gyration. Its spread from one
turn to the next is the drift of the invariant. A charge with r_L / L_B above 0.3 is outside the regime of the
guiding centre.

Each figure is a binary64 estimate, labelled. The proven step's ranges hold the path. A line of force
traced by the midpoint rule is a drawing (A11.16), so the mirror's figures are estimates.

B3. A world with a magnetic pole (A11.9 bent) has the section "Magnetic charge (Poincare)". The torque of the pole is
r x (q v x B) = (q mu0 g / 4 pi) d r_hat / dt. Thus m r x v alone changes. The sum J = m r x v - (q mu0 g / 4 pi)
r_hat stays constant (Poincare 1896; Thomson 1904, the field's own angular momentum).

Other sources can be symmetric about an axis n through the pole. Then n . J + q n . (r x A_other) stays constant. The
second term is the flux of the other sources through the charge's circle about the axis, over 2 pi. The report reads
each part over the whole path.

Reason: the Noether row of the action (a turn about the origin) reads the canonical momentum in Wu and Yang's chart.
That momentum jumps by 2 q mu0 g / 4 pi where the charge crosses the plane between the charts (MONOPOLE_CONE reads
"DISAGREE"). J has no gauge and no jump.

B4. The Noether verdict leaves out a state of the run whose ranges are too wide for L in the proven arithmetic. An
example is a square root of a range that reaches below zero (A0.11). The kept quantity at that state comes from its
middles. Before, the report stopped with an error at an electron far past a coil, whose place range had grown to
centimetres.

B5. The 3D film draws charges in fixed sources (`viz/film/bodies_space.py`). It is the back end of a space film whose
program has no charged wire and no test charge. It draws the lab frame alone and refuses a rest frame and a split. A
charge's colour is its fate: held, lost past a mirror, or outside the regime of the guiding centre. The badge counts
the charges inside the mirrors at the clock.

B6. A shot's line `plot READING over READING` draws an inset of each charge's first reading over the second, up to the
clock. The readings are t, x, y, z, v_parallel, v_perp, mu, mu_ratio, B, pitch, speed and r_L. The word is `over`, a
connective of the grammar. The word `against` is a keyword, and a phrase takes no keyword. No grammar table changed.

B7. A caption quotes a body whose name has spaces or marks in single quotes: `{'Electron, 55°'.mu}`. The caption is in
double quotes, so the single quote needs no escape. A charge has the quotes mu, v_parallel, v_perp, pitch, B, r_L,
speed, turns, mu_ratio, mu_drift, loss_cone, mirror_ratio, fate, L_swing and J_drift.

B8. The apparatus is scaled. Two coils of 0.5 m carry 1000 A each, 1.7154 m apart, and give 3.2e-4 T in the middle and
a mirror ratio of 4.00 on the axis. The electrons have 20 eV, so r_L is near 1/12 of the coil's radius and the helix
shows in the film.

The physics of the guiding centre depends on r_L / L_B alone. A laboratory mirror (0.1 T to 1 T,
keV electrons) has r_L near 1 mm and thousands of turns of the helix in each bounce. The reference engine's proven
step cannot run that in a sprint.

For the Van Allen belts, take a dipole's line at L = 4 with its mirror point at 100 km. It has
B_m / B_0 = sqrt(1 + 3 sin^2(lambda)) / cos^6(lambda) = 110 and a loss cone of 5.5 degrees. This is a figure of the
dipole model, with the Earth's mean radius of 6371 km. No measured figure enters the worlds, so they have no dataset
record.

B9. Both worlds step by 1.25e-9 s to 2 microseconds. At 2.5e-9 s the twin stopped at 0.69 microseconds with E801. A
charge's place range had grown, and the elliptic parameter m of a loop could reach 1 (A11.10). Half the step
gives a quarter of Boris's second-order estimate.

B10. The twin's pole has g = -9000 A m, on the axis 0.54 m past Coil 2. This is about 2.7e12 Dirac poles
(g_D = h / (mu0 e) = 3.29e-9 A m). The sign puts the pole's field along the coils' field between them. Thus the far
mirror becomes stronger and the near one weaker.

The pole's strength sets the mirror at Coil 1 near 2, a loss cone
near 45 degrees. In the run no electron comes nearer than 0.89 m to the pole. The field at the electrons stays below
1.9e-3 T, where the step resolves the gyration (q B dt / m below 0.42).

B11. A film renders on a Linux machine under Xvfb: `xvfb-run -a -s "-screen 0 1920x1080x24" env
QT_QPA_PLATFORM=offscreen python3 tools/world.py render FILE --out DIR`. The offscreen plugin alone makes no OpenGL
context there. Under Xvfb it gets an OpenGL 4.1 context from Mesa.

## Decisions (milestone A13, Tiers 15b to 19 through the action, 2026-12-15, item 94)

A12.1. The presets of Tiers 15b and 15c get a stop that the physics names. Before, they had no stop, and the checker
refused their programs (E604).

- MERCURY_PERIHELION and BLACK_HOLE_ORBITS run one revolution of Newton's ellipse. Kepler's third law gives the
  period, T = 2 pi sqrt(a^3 / (G (M + m))). The step is T / 1000. At periapsis h omega is 0.05 or less.
- SUN_BENDS_LIGHT and SHAPIRO_DELAY_CASSINI run the ray's crossing, the light time d / c. For the first, d is the
  60 R_sun from the start to the same distance past the Sun. For the second, d is Earth's 1 AU plus the probe's 6 AU.
  The step is the time / 500.
- The four presets now set `gravitation on` and the velocity Verlet step. Before, the Scene had no pull between the
  bodies. Mercury and the ray moved in straight lines, and the twin of the GR run was not Newton's orbit.

The Scene's twin is not the evidence. The evidence comes from the RK4 runs of physics/relativity/general. In the
Scene, the Verlet step turns Mercury's Runge-Lenz vector by -14.71 arcseconds in one revolution. This is the step's
own turn, and the report reads it. Einstein's advance is 0.10 arcseconds a revolution.

The tree's edge of a ray at c is "a null ray". There v^2 / c^2 = 1, so the expansion in v^2 / c^2 fails. Before, the
report called it "the strong field", which is false: GM / (r c^2) is 7.1e-8 at the ray.

A12.2. The presets of Tiers 15a to 19 keep their Python build and their evidence function. `evidence_kept.found_by`
finds the function through the preset of the same key (LATE_TIERS). Thus a run of the program to the stop compares
the evidence, as decision A11.25 does for Tiers 13a to 14e. No table of 60 keys is necessary.

A12.3. The Noether check of a long run. The run of HULSE_TAYLOR_DECAY lasts 27907 s in proven ranges. At the stop the
widest place range is 1.1e11 m, and the separation is 7.5e8 m.

Thus the range of r^2 holds zero, and the engine cannot evaluate L there (A0.11). The report then reads each kept
quantity from the middles of the ranges. Before this decision it showed the drift with no judgement.

Now the report judges a momentum or the angular momentum from the middles against the rounding bound of the steps:

    |K(stop) - K(start)| <= N u S

N is the count of steps, t / h. u = 2^-53 is the unit roundoff of binary64. S = sum |p_i dq_i| at the stop is the
scale of the terms whose sum cancels. The bound has one rounding for each term and step (Higham 2002, section 3.1).
The variational step keeps these quantities exactly in real arithmetic (Marsden and West 2001), so a drift is
rounding alone. The report shows a drift past the bound as BEYOND. It does not judge E so: the step's own error in E is
of order (h omega)^2, and the section "Phase space" reads it.

| program | quantity | drift | N u S | verdict |
|---|---|---|---|---|
| HULSE_TAYLOR_DECAY | p_x | 2.2e20 | 1.1e22 | within |
| HULSE_TAYLOR_DECAY | p_y | 1.5e21 | 6.4e22 | within |
| HULSE_TAYLOR_DECAY | J | 3.2e29 | 2.4e31 | within |

Tier 15d lowers through the IR (ACTION_TIERS has 15b, 15c and 15d).

A12.4. Tier 16a lowers through the IR. Each world holds one body at rest that marks the particle, as in decision
A11.23. The new module `simulation/language/principles_late.py` holds the sections of Tiers 16a to 19:

- "The world's own theory" states the tier's action, or the reason for no action. (Withdrawn 2026-12-25: a stated action is now work to implement and evolve; see `docs/project/GOAL.md`, principle 8, and `general_solver_rework.md`, section 2.)
- "The tree's edges, read from the run" reads, for each marker body, the parameter that puts the world on the tree.
  The engine's functions that make the preset's figures also make these figures.

Tier 16a has two Lagrangian densities. Dirac's density is L = psi-bar (i hbar c gamma^mu d_mu - m c^2) psi. It is first
order in t. Its phase symmetry keeps the charge, the integral of psi+ psi dx. The Klein-Gordon density is
L = 1/2 [(d_t phi)^2 / c^2 - (d_x phi)^2 - (m c / hbar)^2 phi^2]. The lattice steps its discrete action by the
leapfrog, the variational step.

The edges are as follows. The trembling has the frequency 2 m c^2 / hbar and mixes the
two signs of the energy, and a packet of one sign does not tremble. The Klein step past E + m c^2 makes pairs, so the
one-particle theory breaks. On the lattice, k dx must be small.

A12.5. Tier 16c lowers through the IR. The spin-orbit term is the Pauli limit of Dirac's density to order (v/c)^2:
H = (1/2) (g - 1) (Z alpha hbar c / (m^2 c^2 r^3)) L . S. The factor (g - 1) holds the Thomas half. The Wigner rotation
has no action.

Two boosts compose to a boost and a rotation, and this is a fact of the Lorentz group. The edges are
the doublet in sigma of NIST's figure, before the model error, and the Wigner angle against its small-beta limit
beta^2 / 2.

A12.6. Tier 17a lowers through the IR. The field is a free massless scalar between two plates:
L = integral 1/2 [(d_t phi)^2 / c^2 - |grad phi|^2] dx. On a lattice of spacing a, this L is a chain of masses and
springs (Tier 9), and the chain's normal modes are the field's. In its ground state, each mode has the energy hbar omega / 2. The
edge to the continuum is the lattice's term pi^2 / (240 M^2) in the Casimir energy, of order (a / L)^2.

A12.7. Tier 17b lowers through the IR. Its action is the QED density:

    L = psi-bar (i hbar c gamma^mu D_mu - m c^2) psi - F_mu_nu F^mu_nu / (4 mu0),  D_mu = d_mu + i e A_mu / hbar

The
tier uses it as a calculator, with no run in t. The calculators are the series in alpha / pi for a_e and the
tree-level cross-section of Klein and Nishina. The edges are the first omitted term of each order, and E / (m c^2) for
the photon, where Thomson's limit holds within 1e-2 only below 0.002.

A12.8. Tier 17c lowers through the IR. Each run is a Markov chain that samples exp(-S), with no motion in t. S is the
Euclidean action:

- the gauge field and the Higgs: Wilson's action, S = beta sum_P (1 - cos theta_P) - kappa sum Re(phi_x* U phi_(x+mu));
- the scalar: S = sum_x [-2 kappa sum_mu phi_x phi_(x+mu) + phi_x^2 + lambda (phi_x^2 - 1)^2];
- the Ising spins: H / kT, with H = -J sum s_i s_j.

The tree's edges of a world with no marker body come from the preset's evidence, read at the run. The report finds the
preset by the program's title. It shows each row of theory against measurement in standard uncertainties, with the
model error combined (A0.40: 3 sigma agree, 5 sigma disagree).

This change also repairs a defect. The Higgs and phi^4 presets read their saved runs from simulation/runs, a folder
that does not exist. Now they read simulation/presets/runs, and their evidence works.

A12.9. Tier 17d lowers through the IR. Its action is the density of the Standard Model, with the gauge group
SU(3) x SU(2) x U(1). The tier uses its tree-level relations as calculators. 

The running of alpha_s is a flow in the
scale by the renormalization group, and it has no action in t. The model error is the first omitted order, the loop
corrections. The edges come from the preset's evidence, as in decision A12.8.

A12.10. Tier 18a has a file of rows (`tier18a.toml`), with two rows. `universe <name>` is the flat universe of A18.1
(`add_universe`). Its H0 in km/s/Mpc and its densities are plain numbers, as the Scene takes them.

`comoving_galaxy <name>` is a galaxy at its comoving place (`add_comoving_galaxy`). `tools/migrate.py` now writes
the 7 programs whole. Before, 4 of them waited.

Tier 18a lowers through the IR. The universe has the minisuperspace action of the Einstein-Hilbert action in the flat
Robertson-Walker metric, per unit comoving volume:

    S = (3 c^2 / 8 pi G) integral (-a a_dot^2 / N - N a^3 rho(a) 8 pi G / (3 c^2)) dt

The scale factor a is the coordinate, and the lapse N is a multiplier. The variation in N gives Friedmann's first
equation, a constraint like E = 0. The Euler-Lagrange equation in a gives
a_ddot / a = -H0^2 / 2 (Omega_m a^-3 + 2 Omega_r a^-4 - 2 Omega_Lambda). A comoving galaxy is a given path,
x = a(t) chi. A free host has L = 1/2 m |v|^2, the flow of the empty universe.

The report reads a, z and q at the stop. It checks the Euler-Lagrange equation in a against the second differences of
the engine's a(t). The edges are Omega_Lambda / (Omega_m a^-3), with the turn to acceleration at 1/2, and v / c of
each galaxy or host.

A12.11. Tiers 18c and 18d lower through the IR. Their worlds are two free hosts of the Hubble flow, run to an epoch.

- 18c has no action in t. Ionization at equilibrium is the least free energy F = E - T S, with the chemical potentials
  balanced (Saha 1920). Past equilibrium, recombination is a rate law (Peebles), a Markov process with no L.
- 18d: a pressureless fluid in the expanding background has L = a^3 [1/2 rho a^2 |x_dot|^2 - rho Phi] per comoving
  volume, with Poisson's equation for Phi. Its linear equation is delta_ddot + 2 H delta_dot = 4 pi G rho delta. With
  pressure, the term -c_s^2 k^2 delta / a^2 enters, and scales below the Jeans length oscillate.

These presets have no evidence function. Thus the report reads their edges by the preset's key (KEY_EDGES), from the
engine's functions that make the explainers' figures. Tier 18b has no presets, so it has no programs.

A12.12. Tier 19 lowers through the IR. Hydrostatic structure is a variational principle. The energy E = Omega + U of
the gas ball is stationary under the variations that keep the mass of each shell (Chandrasekhar 1939). The Euler
equation is dP/dr = -G m rho / r^2. For a polytrope, Lane-Emden's equation is the Euler-Lagrange equation of
L = xi^2 [1/2 theta'^2 - theta^(n+1) / (n + 1)].

The Eddington limit has no action. It is a balance of the radiation force on the electrons against gravity. The
atmosphere's levels have no action in t. They are Saha's and Boltzmann's equilibrium, the least free energy.

## Decisions (the theory of gravity from the sources, 2026-12-25, item 94)

A12.13. A program gives the masses, and the compiler makes the geometry. Four rows of Tier 15b do this
(`constructs/tier15b.toml`):

- `spacetime` states `theory general_relativity` and the tolerance of a step;
- `source` gives a mass with an optional spin, charge and radius;
- `geodesic` gives a free body by its place and velocity;
- `light_ray` gives light by its place and direction.

At the first reading, the Scene infers the metric by the tree (`weak_field.infer`). One source gives Kerr-Newman in
Kerr-Schild coordinates. Several sources give the weak field, or its post-Newtonian g_00, or a refusal (E807). The
emit stage derives Hamilton's equations of H = 1/2 g^mu_nu p_mu p_nu from the metric by symbolic differentiation and
writes them as C (`emit.hamilton_program`, `emit_targets.c_float_function`). Dormand-Prince 5(4) steps them. Each
body is a prescribed path of the Scene at its clock t = x^0 / c, and the answers read its state at t. A reading of a
geodesic is labelled "estimated": the float run has no enclosure.

The rows did not join the `theory` row of the action's rows (Tier 10). That row lowers into one ActionWorld, which
steps particles by a Lagrangian in Cartesian places. A geodesic world has no such Lagrangian with a constant mass
matrix: its kinetic term is g_mu_nu(x) v^mu v^nu in four coordinates. The `spacetime` row keeps the word `theory`
with its own word set, `general_relativity`.

A12.14. The emit stage holds geodesics of any metric. `emit_geodesic` writes the RK4 step in interval arithmetic with
Lohner's frame. `geodesic_rates_program` and `hamilton_program` write the rates for the float kernels: RK4, and
Dormand-Prince 5(4) with the embedded error. The interval run does not hold a long orbit. After one revolution of
Mercury, its enclosure of phi is 3e-6 rad wide, because the frame does not follow the shear between phi and r. Thus
the checks (`simulation/gr_checks.py`) read the float runs with their step-doubling or tolerance estimates. A tighter
enclosure of long orbits (a QR frame with a Taylor model) stays open.
