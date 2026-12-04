# The language of the action (owner note 170, go given 2026-12-04)

The scene language describes a world the way mechanics does: a configuration space, an action on it, and constraints.
The compiler reduces every program to that form, derives the equations of motion from Hamilton's principle, and
checks the world against physical principles. The engine's laws are already named functions; the language now
resembles the theory in the same way. Simulation, not imitation.

## 1. What a world compiles to: the action IR

A program lowers to one record, `ActionWorld` (simulation/language/action.py):

- **coordinates**: the degrees of freedom and the space they live in (a particle's place in 1, 2 or 3 axes; an angle;
  a generalized coordinate the program names).
- **kinetic terms**: `½ m |v|²` per particle (from `mass` and the axes); a term written by hand where given.
- **potential terms**: a planet's field `−G M m / |r − R|`; a uniform field `−m g·r`; a prescribed acceleration of
  Tier 0 (`a 2 m/s²` with no mass) as the uniform field per unit mass, `L = ½|v|² + a·x`; a spring `½ k (|r₁ − r₂| − ℓ)²`;
  a term written by hand.
- **constraints**: holonomic equalities `f(q, t) = 0` (a rod, a track, a prescribed path; a path that fixes q(t)
  entirely leaves zero degrees of freedom: a rider is a fully constrained body), and unilateral ones `g(q) ≥ 0`
  (the ground).
- **non-variational parts**, each labelled as such: a Rayleigh dissipation function (Lagrange–d'Alembert), a force
  given with no potential, an impact law at a unilateral constraint (restitution; `rest BODY from WATCH` is a
  perfectly inelastic impact), a body held at rest.
- **initial data, watches, stops, shows, evidence**: unchanged from today's programs.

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

- **symmetries and what they keep (Noether)**: time shift → energy (the Jacobi integral where the Lagrangian has no
  explicit t but constraints move, e.g. a bead on a turning hoop); translation → momentum; rotation → angular
  momentum. Each claimed quantity is then checked over the run with `physics.analytical.noether.verdict`.
- **the framework's invariance**: kinetic `½m|v|²` with potentials of relative places only → Galilean invariant;
  an external field held fixed breaks boosts and says so (the planet held still: an idealization, small parameter m/M).
- **well-posedness**: the kinetic term positive definite (a negative mass fails: runaway); the energy bounded below;
  for central powers, Bertrand's theorem (closed bound orbits only for 1/r and r²) and Ehrenfest's dimension argument.
- **the non-variational parts**, listed by name, with what they do to the kept quantities (dissipation lowers E).
- **the regime**: each limit's small parameter computed from the run, with the model error it implies (note 72):
  v/c (Newtonian kinematics), G M/(r c²) (weak field), m/M (fixed planet), the step's declared error.
- **the assumptions** a run relies on, grouped as principles, limits (each with its small parameter) and
  idealizations, mapped from the registry ids for the tiers covered (the registry itself is regrouped later).

## 4. The integrator follows the principle

A variational integrator discretizes the action (Marsden and West, Acta Numerica 10, 2001); Störmer–Verlet, already
`physics.analytical.integrators.stormer_verlet`, is one, and by the discrete Noether theorem it keeps the momenta of
every symmetry exactly. It is the default for action worlds; a constant acceleration (Tier 0) stays exact.

## 5. Coverage of the first milestone (A1)

- **Tiers 0 and 1, every program (94)**, lowered through the action IR with today's syntax; runs equal to today's
  within their ranges (`tools/language_parity.py`), each with a principles report.
- **Showcase worlds**, written with the new rows, in worlds/action/, each opening and playing in the sandbox:
  1. a pendulum made by a rod constraint (no angle given by hand);
  2. a bead on a hoop turning at a set rate (rheonomic: E not kept, the Jacobi integral kept);
  3. a Kepler orbit (rotation → angular momentum; Bertrand: closed);
  4. two masses on a spring in space (translation → momentum; boost invariant);
  5. a damped oscillator (Rayleigh: non-variational, E falls at the rate 2R);
  6. alternate universes: a negative mass (refused as ill-posed, or run with the runaway shown) and an
     inverse-cube attraction (Bertrand: no closed orbits; the orbit precesses or spirals).
- **Docs**: a tutorial chapter "The action", reference rows, error pages for the new refusals.

Out of this milestone: the other tiers (they follow tier by tier), fields and continua, relativity and quantum
evaluations of one action (classical stationary path now; the sum over paths later), mixing frameworks.
