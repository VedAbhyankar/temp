# Creative mode: the plan

The owner's item 81 (`owner_notes_2026-10-11.md`): beside our universe and its bends one at a time, a scene may be
set to a mode in which the assumptions are lifted, except the error ranges and the dimensions, which hold in every
mode. The coordinator's reading, which this plan builds: every refusal goes through one named check that cites its
assumption id; in creative mode a check that fails is recorded and shown (the Assumptions panel, the Laws table, the
run's log, with the moment) and the run goes on, while a range or dimension check still raises. A Scene call and a
sandbox control set the mode, and presets may use it.

Written 2026-10-14 from `main` at 757af9c2. Line numbers are that commit's. Section 6 lists the sprints, each 5 to 10
minutes with one failing test; sections 1 to 5 give the decisions they rest on, with their reasons from the code.

## 1. The named check

### Name, module and signature

The check is `enforce`, in a new module `engine/tier0_kinematics_scalar/enforcement.py`: a logged re-opening of
Tier 0 (its notes' "Re-openings", commit `tier0: one named check for every refusal`). Tier 0 is the one place every
tier can import without importing a later tier (`tests/test_architecture.py`, `test_no_tier_imports_a_later_tier`).

```python
INPUT, PRECONDITION, EVENT, HELD = "input", "precondition", "event", "held"  # HELD: in every mode
UNDECIDED = Undecided()          # the third answer of a decision by ranges (item 76)

def enforce(assumption_id, holds, message, error=ValueError, *, lift=HELD):
    """The one check every refusal goes through (A0.49).

    holds: True, False or UNDECIDED, the assumption's condition decided by the ranges.
    True: returns True. UNDECIDED: raises IndeterminateError naming the id and A0.11, in
    every mode. False: in our universe raises error(f"{message} ({assumption_id})") with
    failure.assumption_ids = (assumption_id,); in creative mode, where `lift` is a kind
    and the ledger lifts the id, records it and returns False."""
```

The module holds, besides `enforce`:

- `DimensionError` and `IndeterminateError`, moved from `quantity.py:58-63`; `quantity.py` imports them back, so
  `quantity.IndeterminateError is enforcement.IndeterminateError` and every existing `except` and import keeps
  working. `enforcement.py` imports nothing, and `quantity.py` imports it, so the dependency runs one way.
- `decide(a, relation, b)`, relation one of `<`, `<=`, `>`, `>=`, `!=`: True, False or `UNDECIDED`, read from the
  proven ends `lower` and `upper` alone (item 75 keeps both ends), the dimensions checked first under A0.5. A plain
  number b enters as the exact point b. Rigour sweep sprint F5 builds the comparison operators on `decide` (they
  return its True and False and raise `IndeterminateError` on `UNDECIDED`), so the decision by ranges is one named
  function used everywhere.
- `lifting(ledger)`, a context manager written as a class (`__enter__` pushes the ledger on a module list,
  `__exit__` pops it, on a raise as well); `lifting(None)` pushes our universe.

The proof of `decide`, extending F5's (`docs/rigor/tier0_quantity_audit.md`, F5). Every member a' of a lies in
[a.lower, a.upper], every member b' of b in [b.lower, b.upper] (A0.8). For `<`: if a.upper < b.lower, every a' ≤
a.upper < b.lower ≤ b', so a' < b' for every pair: True. If a.lower ≥ b.upper, every a' ≥ a.lower ≥ b.upper ≥ b', so
no pair has a' < b': False. Otherwise a.lower < b.upper and a.upper ≥ b.lower, and both a pair with a' < b' (a.lower
and b.upper) and a pair with a' ≥ b' (a.upper and b.lower) lie in the ranges: `UNDECIDED`. The other three orders
follow by swapping the operands and the strictness. For `!=`: if a.upper < b.lower or b.upper < a.lower, the ranges
share no member: True. If a.lower = a.upper = b.lower = b.upper, each range is one point and the two points are
equal: False. Otherwise the ranges share a member and one of them holds a second member: `UNDECIDED`.

### How the check learns the mode

Two ways were weighed.

| | A context the Scene sets (`with lifting(ledger):`) | A mode argument threaded through every call |
|---|---|---|
| Architecture test | passes: the module list is plain Python; `contextvars` and `threading` would fail `test_the_engine_runs_on_the_math_module_alone` (`tests/test_architecture.py:187-190`), and neither is needed | passes |
| Reach | every check under the `with`, at any depth: `tides.py:194` is reached from the World's step through four calls | every function between the Scene and each check gains a parameter: several hundred signatures across 13 tiers |
| A missed path | none: the regime is read by `enforce` itself | a function that forgets to pass the mode enforces our rule in creative mode with no sign of it, the silent enforcement the owner's directive on bends forbids |
| Precedent | none in the engine | the bends: `impulse.OURS` and its kin (`docs/UNIVERSES.md`, "The check") |
| A0.4 (no hidden state) | the regime is engine state; the statement is amended (below) and the amendment tested | untouched |

The decision: the context. A bend is one parameter of one law, read where the law reads it, so an argument suits
it. The mode is one rule over every check, and an argument would leave each forgotten path enforcing the old rule
silently. The cost is A0.4's statement, which gains: "The one state the engine keeps between calls is the enforcement
regime: set only by a `with lifting(...)` block its caller writes, restored when the block ends, our universe outside
every block. A run that no check refuses gives the same numbers, bit for bit, in either mode." The last sentence is
the conservative-extension property, tested in sprint C7 over the presets.

A0.49 states one further assumption with its check: the engine runs on one thread, so the module list is read by
the thread that pushed it. Its check is a test in `tests/test_architecture.py` that no module of `engine/` or
`simulation/` imports `threading`, `concurrent`, `asyncio` or `multiprocessing` (none does today).

The Scene opens the regime. A class decorator in `simulation/creative.py` wraps every public method of `Scene` in
`with lifting(self._ledger if self.mode == CREATIVE else None)`, and a loop at the end of `simulation/readings.py`
wraps each public function whose first parameter is `scene`. A scene in our universe pushes `None`, so a strict
scene called from inside a creative one (the lookahead copy, `scene._lookahead`) is strict.

## 2. What is never lifted

`enforce` raises in every mode in four cases.

1. `holds` is `UNDECIDED`: the ranges cannot decide the condition (item 76; A0.11). The run cannot go on without a
   guess, and A0.11 forbids the guess. An undecided branch of the physics (contact or none, stick or slip) does not
   reach this case: by item 89 its caller subdivides the step and decides again on the narrower ranges, and where
   the inputs' own ranges still leave it open it carries every outcome the ranges allow under a range that covers
   them all, a proven enclosure of the true outcome, in every mode. `enforce` receives `UNDECIDED` only where no
   covering range has meaning.
2. The call's `lift` is `HELD`, the default, so a call written without a kind keeps our rule.
3. The id's registry record has `liftable` False. The `Assumption` record (`engine/tier0_kinematics_scalar/
   assumptions.py:10-23`) gains a slot `liftable`, default False: an assumption is lifted only once a sprint has
   classified it, with its reason in the statement. The ledger reads the merged registry, so Tier 0 never imports a
   later tier's record.
4. The check is a post-check of an event (kind `EVENT`, below) and nothing lifted earlier in the run has withdrawn
   the law it checks.

The criterion a worker applies to each check line, in order; the first that applies gives `HELD`:

- the check protects a dimension, or the vector shape that carries one (adding a 2-axis vector to a 3-axis one);
- the proof of a range computed past the line uses the condition: a series that converges, a tail bound, Euler's
  bound, Lohner's enclosure, the bound of an inverse;
- the computation past the line has no meaning for a value the check refuses: a division by exact zero, a square
  root of a range surely negative, a law that gives no outcome (Descartes's `NotInTheRules`, `descartes.py:58, 68`).

### The ids never lifted

Tier 0's engine registry (`engine/tier0_kinematics_scalar/assumptions.py`):

| Id | What it protects |
|---|---|
| A0.2 | finite values: a range of binary64 cannot hold an infinity, and overflow leaves no range |
| A0.4 | determinism: the same start gives the same numbers; the conservative-extension test rests on it |
| A0.5, A0.6, A0.41, A0.42 | the dimensions and their SI units, current and temperature among the base dimensions |
| A0.7 | binary64 with rounding to nearest: every bound in the engine is proven for that arithmetic |
| A0.8 | every range holds the truth |
| A0.9 | agreement by overlapping ranges; `==` on quantities stays refused |
| A0.10 | an input's range: an exact decimal's gap, a measured figure's half unit |
| A0.11 | no guessing: the undecided case of every check |
| A0.12 | quantities do not change: a quantity shared by two ranges, changed in one, breaks the other's proof |
| A0.15, A0.16 | a step's constant acceleration and Euler's declared error, the bound the position's range carries |
| A0.20 | one number is one number: x - x is exactly zero, a dependency the range arithmetic proves |
| A0.21 | continuity brackets every event: the window an event's range is set against |
| A0.44 | a register's binary places: a range that spans a tick has two cuts, the undecided case |
| A0.51 | exp's argument radius below 1/2 (functions sprint S7): the bound of the exponential's range uses it |

The simulation's A0 ids that are never lifted: A0.27 (the midpoint comparison is a labelled estimate, kept labelled),
A0.29 (every body's ranges overlap the calculator's: `Scene._validate`, `scene.py:4400-4426`, the check that the
declared bounds hold), A0.39 (a refusal names its ids), and the two new ones, A0.49 and A0.50. A0.43 (a bend lies within its allowed
range) is classified limit by limit, by item 88 (4): a limit that comes from an assumption, a law or a model goes when
that assumption is lifted, so in creative mode the value is set freely and the assumption shown as lifted; a limit
that protects a proven range, a dimension or a computation with no meaning past it holds, as `HELD`. Each bend's
check is split into one call per limit: A2.21's anisotropy keeps δ ≠ −1 (`HELD`, M singular) and frees δ > −1 and
the chosen −0.5 < δ ≤ 1 (`INPUT`); A2.3's medium keeps R ≠ 0 and frees R > 0 and R ≤ 10⁶ kg/s
(`tier2_4_audit.md`, Sprint 1). A0.1 and A0.3 (one clock, a closed system) have no refusal site; they are
structure, and nothing in creative mode changes them.

Later tiers, by the criterion, from the lines read for this plan; each tier's classification sprint (C14) completes
its list: A1.2 (axis counts), A4.4's contact where no range covering contact and no contact has meaning
(item 89), A4.16 at `scene.py:382` (two
centres at one place have no line between them) and Descartes's rules where they give no outcome, A5.6 and A5.32
(the expansion's radius in the Taylor integrators), A5.17 (a force where the metric has a kink: no slope), A5.25 (Q
near orthonormal, the bound of its inverse), A5.29 (two bodies at one place; the proven gap of the long run), A5.41
(the tidal series in r / d converges for r < d), A5.42 (the main line's series in e, its tail bound e⁶ proven for e
below 0.1), A6.20 (Jacobi's case: K(k) is defined for moments that surely rise), A8.11 (a pendulum's amplitude below
π: K(sin(θ₀/2)) diverges at π), A8.21 (Lohner's turned frame keeps its right angles), A13.10 (the relativistic
validation). A2.2 has a liftable line and two never-lifted lines (section 3, example 1): `liftable` is set per id,
and the kind per line decides the rest.

## 3. What "the run goes on" means

| Kind | The check | In creative mode, when it fails |
|---|---|---|
| `INPUT` | a value a call or a law receives | the value is used as given; every range past it is proven as before, since the criterion of section 2 leaves only checks whose ranges do not rest on the condition |
| `PRECONDITION` | the domain of a law or a model: the frame it holds in, the regime it describes | the law is applied outside its domain; its numerical range stays proven for the model as computed, and its model error against our universe is marked unbounded from that moment (item 72's model error, `docs/guides/data.md`) |
| `EVENT` | an event's outcome set against the rule it must keep | the outcome is applied as computed and recorded, once an earlier lift has withdrawn the law the check guards; with nothing lifted before it, the check raises, since a broken promise with every assumption held is A5.16's flag of a defect |
| a branch the ranges leave undecided (contact or none, stick or slip) | the caller subdivides the step and decides again (item 89) | in every mode the run carries every outcome under the range that covers them all; `enforce` raises naming the id and A0.11 only where no covering range has meaning |

### Example 1, an input (Tier 2): a mass of either sign without the bend

`engine/tier2_dynamics/closed_form.py:116-122`, `checked_mass(mass, signs, meaning)`:

```python
if checked_signs(signs) == POSITIVE and mass.lower <= 0.0:  # A2.2, as the universe has it
    raise ValueError(f"a mass is surely positive, not {mass!r}")
if mass.lower <= 0.0 <= mass.upper:  # A2.2: 1/m exists in every universe
    raise ValueError(f"a mass is surely nonzero, of either sign, not {mass!r} (A2.2)")
if meaning is not None and mass.lower < 0.0:  # A2.2 bent: no meaning below zero
    raise ValueError(f"{meaning}, so the negative mass {mass!r} is refused (A2.2)")
```

Today line 117 runs two cases together: a mass surely at or below zero, and a mass whose range straddles zero. As
three `enforce` calls:

```python
if checked_signs(signs) == POSITIVE:
    enforce("A2.2", decide(mass, ">", ZERO_KG), f"a mass is surely positive, not {mass!r}", lift=INPUT)
enforce("A2.2", decide(mass, "!=", ZERO_KG), f"a mass is surely nonzero, so that 1/m exists, not {mass!r}")
if meaning is not None:
    enforce("A2.2", decide(mass, ">", ZERO_KG), f"{meaning}, so the negative mass {mass!r} is refused")
```

A mass of −1 kg ± 0 in a creative scene with A2.2 unbent: the first call decides False and is lifted, the record
reading "A2.2 lifted: a mass is surely positive, not −1 kg"; the second decides True; the scene then runs the world
of `NEGATIVE_MASS_COLLISION` with its universe unbent. A mass of 0 ± 0.1 kg: the first call decides `UNDECIDED` and
raises naming A2.2 and A0.11. A mass of exactly 0 kg: the first call decides False and is lifted, the second decides
False with kind `HELD` and raises, since a = F / m has no meaning. The third call keeps `HELD`: its caller states
that the formula has no meaning below zero.

### Example 2, a law's precondition (Tier 5): a turning ground without Coriolis's term

`simulation/scene.py:4222-4231`, in `Scene.step`:

```python
planet_bodies = [o for o in self._world_bodies() if self._acts_on("planet", o)]
ground_turns = self.planet_turning is not None and not self._fields["planet"].centred
if planet_bodies and ground_turns:  # A5.30, A5.45: ...
    raise ValueError(f"{planet_bodies[0].id} feels a turning planet's pull, and the World's step holds "
                     "no Coriolis or centrifugal term: ...")
```

As `enforce("A5.30", not (planet_bodies and ground_turns), ..., lift=PRECONDITION)`, the message naming A5.45 beside
it. In creative mode the World steps the bodies in the turning ground's coordinates with x″ = g(x) alone: Newton's
second law applied in a frame where it does not hold. Each step's ranges are proven for that equation, as in any run.
The model error against our universe, the omitted Coriolis acceleration −2 Ω × v and centrifugal −Ω × (Ω × r), is
marked unbounded from the step's moment. For scale, on the Earth Ω = 7.292115 × 10⁻⁵ rad/s (IERS Conventions 2010,
Table 1.1, a defined value with no uncertainty), and the Coriolis term on a body at 10 m/s is at most 2 Ω v = 1.46 ×
10⁻³ m/s²; the preset of sprint C13 sets the run beside the ground system that carries both terms (Tier 10, A5.30's
alternative) and reads the drift from the two runs.

### Example 3, an event (Tier 4): a collision's outcome, and a contact the ranges leave open

`simulation/scene.py:3154-3155`, at the end of a collision's resolution:

```python
if broken:
    raise ValidationError(f"{found} broke a conservation law")
```

With `kept` the negation of `broken`, the check becomes `enforce("A4.10", kept, f"{found} broke a conservation law", ValidationError, lift=EVENT)`. In a creative
scene where a −1 kg mass was lifted earlier (example 1), the laws are withdrawn from that moment (section 4), and a
collision whose momentum check fails is applied as computed, its record holding the moment and the collision. In a
creative scene where nothing was lifted before the collision, the same failure raises: every assumption held, so the
broken law is a defect in the engine, and A5.16 flags it.

The undecided event: `engine/tier4_momentum/collisions.py:39-49`, `touching`, after item 78's sprint 13 decides the
contact by the ranges and subdivides the step. Where the inputs' ranges leave it undecided at every subdivision, item
89 rules: the step is resolved both ways, contact and no contact, and the bodies carry the range that covers both
outcomes, in either mode, with nothing lifted or recorded. `enforce("A4.4", UNDECIDED, ...)` raises, naming A4.4 and
A0.11, only where no covering range has meaning, as where one alternative's own resolution refuses. Item 78's
midpoint decision, a named and labelled estimate under A0.27, is a separate Scene setting, outside creative mode.

### A fourth, the first conversion (Tier 0)

`engine/tier0_kinematics_scalar/particle.py:67-68`, A0.17: `if dt.lower <= 0.0: raise ValueError(...)` becomes
`enforce("A0.17", decide(dt, ">", ZERO_S), ..., lift=INPUT)`. Lifted, a step surely negative runs Euler's step
backward. Euler's bound holds for either sign of dt: for a constant a, x(t + h) = x + v h + ½ a h² for every real h,
so the truncation ½ |a| h² of A0.16 encloses the step for h < 0 as for h > 0. A0.17 is liftable on that proof. A dt
that may be zero or either sign is `UNDECIDED` and raises.

## 4. The record and how it is shown

### The ledger

`simulation/creative.py` holds `Ledger`, owned by the Scene, built when the mode is set:

```python
class Lifted:   # one row per (assumption id, kind, message's first 60 characters)
    assumption_id, kind, message, first, last, count
```

`first` and `last` are the moments of the first and last lift: the step's window `between(t, t + dt)` (A0.21) when
the lift happens inside `Scene.step`, the scene's time for a Scene call between steps. `Ledger.lifts(id, kind)` reads
the merged registry's `liftable` and, for `EVENT`, whether an earlier row exists. `Ledger.record(id, kind, message)`
adds or updates the row. A check that fails every step is one row with its count.

### The mode on the Scene

- `scene.set_mode(name)`, name `"ours"` or `"creative"`, before a run (A0.50); `scene.mode` reads it; `scene.reset()`
  empties the ledger. `simulation/universe.py`'s `Universe` keeps the mode beside its bends, so the Universe panel
  and the presets read both from one place.
- `scene.lifted()`: the ledger's rows in order of first moment.
- `scene.laws()`: in a creative scene with at least one row, every law's promise is withdrawn from the first row's
  moment, its reason "creative mode: A2.2 lifted at t = 0 s (A0.50)". The laws are still observed, kept or changing,
  and the Laws table still reads them; only the promise goes. A per-law withdrawal (a bend's `withholds`) needs to
  know which laws an assumption carries, and the registry does not record that today (question 1 for the owner).

### The readings and the sandbox

- `readings.lifted(scene)`: plain rows `{"id", "title", "kind", "first", "last", "count", "message",
  "model_error"}`, the moments as figures, `"model_error"` `"unbounded"` for a `PRECONDITION` row.
- `readings.laws(scene)`: each row gains `"lifted"`, the ids whose rows withdrew the law, beside `"bent"`.
- `readings.universe(scene)` gains the mode.
- `readings.assumptions_behind(failure)` (`simulation/readings.py:742`) reads `failure.assumption_ids` first. The
  raise now sits inside `enforce`, so the line scan of `_cited_at_raise` would find `enforcement.py`'s own line; the
  attribute carries the id from the call site.
- The Universe panel gains a mode control of two choices, greyed out once the run has begun, like a bend chosen
  before a run. In creative mode a bend's control drops each limit that comes from an assumption, a law or a model
  and keeps each `HELD` limit (item 88 (4)); a value past a dropped limit is set, and its assumption shown as
  lifted.
- The Assumptions panel (`viz/assumptions_panel.py`) gains `mark_lifted(rows)`: a lifted assumption in amber, its
  tooltip leading with "Lifted at t = …, n times: message"; a group "Lifted" at the top beside "Flagged". A bent and
  lifted assumption shows both in its tooltip, amber first.
- The Laws table colours a withdrawn law amber and names the ids; a precondition row puts "model error unbounded
  since t = …" under the figures it touches.
- The run's log: each new row is written once to `logs/sandbox.log` at WARNING by `viz/app.py`, and
  `tools/run_preset.py` prints the rows after the run, so an explainer reads its numbers and its lifted checks from
  one output.

### A preset in creative mode

The preset function calls `scene.set_mode("creative")` first, then builds its world. The gallery tags it
"creative"; its explainer names each lifted check with the moment and count `tools/run_preset.py` printed, and says
what our universe's check protects. Item 69's families apply: each creative preset sits beside its base case in our
universe, run on the same inputs, where the check refuses.

## 5. The sweep's "ids on every refusal" sprints

The sweep plans eight sprints that put an id on each refusal line and in its message. Each is amended to write the
refusal as an `enforce` call, so the migration happens once (sprint C0, 2026-10-15, wrote each in this form, with
the kind named per line and "Waits for C1 and C2"):

| Sprint | Lines | Amendment |
|---|---|---|
| Tier 1, Sprint 9 (`docs/rigor/tier1_vectors_audit.md`, D5) | vector.py, metric.py, closed_form.py, particle.py, handedness.py, curvilinear.py | each `raise` becomes `enforce(id, decide(...) or the boolean, message, error, lift=kind)`; `AxisCountError` keeps its class as `error`; every A1.2 line is `HELD` |
| Tiers 2 to 4, Sprint 1 (`tier2_4_audit.md`, D9) | closed_form.py:35, 57, 70, 118; `checked_vector`'s callers; particle.py, frames.py, pairs.py, momentum.py, descartes.py; scene.py:383, 3155 | the same; `checked_vector(..., assumption)` passes the id to `enforce`; scene.py:3155 is example 3 |
| Tier 6, Sprint 2 (`tier6_audit.md`, D9) | shapes.py, closed_form.py, body.py, turning.py, space.py, closed_form_space.py, scene.py:4418 | the same; A6.20's lines are `HELD` |
| Functions S7 (`elementary_functions_audit.md`) | `quantity.sqrt`, rate_law.py:31, 37 | `sqrt`'s two lines become one call, `enforce("A0.11", decide(q, ">=", zero), ..., ValueError)`, `zero` the exact zero of q's dimension: `UNDECIDED` raises `IndeterminateError` inside `enforce`, False raises `ValueError`; `HELD`; `rate_law` the same with A0.2 (`OverflowError`) and A0.48 |
| Functions S8 | `oblate.asin`, dispersion.py, Tiers 11a, 11d, 12, 13b | the same, every line `HELD` |
| Tier 7, Sprint 1 (`tier7_audit.md`, D11) | restitution.py:58, 60; static.py:32 | the same; restitution.py:60 decided on the ranges in place of `.value` |
| Tier 8, Sprint 1 (`tier8_audit.md`, D11) | friction.py, constraint.py, joints.py, within.py, elliptic.py, pendulum.py, simulation/constraints.py | the same, every line `HELD` |
| Tier 9, Sprint 3 (`tier9_audit.md`, D9) | driving.py, elliptic.py, air_drag.py, spring.py, chain.py, string.py, simulation/oscillator.py, oscillation.py, scene.py:1521, 1523 | the same; A9.25's anchor is a `PRECONDITION` |

S7's architecture test, `test_function_refusals_cite_an_id`, becomes `test_every_refusal_goes_through_enforce`:
every `raise` of `ValueError`, `IndeterminateError`, `DimensionError` or a subclass in the files it lists lies inside
`enforcement.py`, and every `enforce` call's first argument is a string literal naming a registered id. Its file list
grows with each sprint, as S8's does today. The test's message tells the worker the form to write.

The order: sprints C1 to C4 below land before any of these eight, so each writes `enforce` from its start; each
sprint's text names the two it cannot start without, C1 and C2. A sweep
sprint that lands earlier is converted by a follow-up sprint on its own lines; the conversion is one call per line,
since the id and the message are already in place. The tier audits still to come (Tiers 10 to 19) write their "ids
on every refusal" sprints in the `enforce` form from the start (`rigor_sweep.md`, section 4).

Each sprint chooses the kind of each line by section 2's criterion and states it on the line; the Opus review checks
each kind against the criterion, as it checks each id against its registry statement. The `liftable` slot of each id
is set by that tier's classification sprint (C14), after its refusals are routed.

## 6. The sprints

Each is 5 to 10 minutes, a Haiku worker at high effort unless named, its failing test written first, committed and
pushed on its own `wip/` branch, judged by the Opus reviewer. C1 waits for F12 to merge, since both touch
`quantity.py` (`rigor_sweep.md`, "Parallel work"); the rest follow in order unless marked parallel.

| Sprint | What it builds | Failing test |
|---|---|---|
| C0 (Opus, docs) | amends `rigor_sweep.md` and the eight sweep sprints of section 5 to the `enforce` form (done 2026-10-15); registers A0.49 and A0.50 in `docs/ASSUMPTIONS.md` through `tools/assumptions_table.py` once C2 lands | none: the review reads the eight amended sprint texts against section 5 |
| C1 | `enforcement.py`: the two error classes moved and re-exported by `quantity.py`, `UNDECIDED`, the four kinds, `enforce`, `lifting` | `tests/test_tier0_enforcement.py`: `enforce("A0.17", False, "m")` raises `ValueError` whose message ends "(A0.17)" and whose `assumption_ids` is `("A0.17",)`; `UNDECIDED` raises `IndeterminateError` naming A0.17 and A0.11; inside `lifting(ledger)` with a stub ledger that lifts A0.17, `lift=INPUT` returns False and the stub holds one row, `lift=HELD` raises, `UNDECIDED` raises; after the block, and after a block left by a raise, False raises again; `quantity.IndeterminateError is enforcement.IndeterminateError` |
| C2 | `decide(a, relation, b)` with the proof of section 1 in its docstring | `decide(Quantity(1.0, radius=1.0), "<", Quantity(1.5))` is `UNDECIDED`; with radius 0.1 it is True; `decide(x, "<", y)` with x in metres and y in seconds raises `DimensionError`; `decide(Quantity(0.0), "!=", 0.0)` is False; a 2 ± 1 against a 5 ± 1 under `!=` is True |
| C3 | `Assumption.liftable`, default False; A0.49 in Tier 0's engine registry (one named check; one thread), A0.4's amended statement | `tests/test_tier0_assumptions.py`: every id of section 2's Tier 0 table has `liftable` False; A0.49 names `enforcement.enforce` and its tests; `tests/test_architecture.py`: no module of `engine/` or `simulation/` imports `threading`, `concurrent`, `asyncio` or `multiprocessing` |
| C4 | `assumptions_behind` reads `failure.assumption_ids` first | a refusal raised by `enforce` from a two-line function in the test module is read as that id, and the existing A0.39 tests pass |
| C5 | A0.17 at `particle.py:67-68` through `enforce` and `decide`; A0.17 `liftable` True, its statement giving the proof of section 3 | `Particle1D.step(-0.1 s)` raises naming A0.17 in our universe; inside `lifting` with a ledger lifting A0.17 it moves the particle back, its range holding the closed form x0 + v0 h + ½ a h² at h = −0.1 s; a dt of 0 ± 0.1 s raises `IndeterminateError` in both |
| C6 | `simulation/creative.py`: `Lifted`, `Ledger`; `Universe.mode`; `scene.set_mode`, `scene.mode`, `scene.lifted()`; A0.50 in the simulation registry | `set_mode("creative")` after a step raises naming A0.50; `set_mode("god")` raises listing the two modes; a fresh scene's mode is "ours" and `lifted()` is [] |
| C7 | the class decorator on `Scene` and the wrapping loop in `readings.py` | the conservative extension: twelve presets, one per tier 0 to 11a, each run to its stop in both modes, give the same readings bit for bit and an empty ledger (`tests/test_creative_mode.py`) |
| C8 | `scene.laws()` withdrawal; `readings.lifted`; `readings.laws`'s `"lifted"`; the mode in `readings.universe` | a creative scene holding a particle stepped by −0.1 s through the scene's own check has one row with its moment; `scene.laws()` withdraws all three laws from that moment, the reason naming A0.17 and A0.50 |
| C9 (parallel with C10) | the sandbox: the Universe panel's mode control, `mark_lifted`, the Laws table's amber, the log line | `tests/test_viz_*` offscreen: after the C8 scene loads, the Assumptions panel's "Lifted" group has one row naming A0.17 and the moment; the mode control is disabled after one step |
| C10 (parallel with C9) | `tools/run_preset.py` prints the ledger's rows; the S7 architecture test reworded as `test_every_refusal_goes_through_enforce` over the files converted so far, and the literal-id rule | the test fails on a fixture file holding a bare `raise ValueError` and on `enforce(name, ...)` with a variable id |
| C11 | example 1: `checked_mass`'s three calls; A2.2 `liftable` True with the statement's new sentence | a creative scene takes a −1 kg body with A2.2 unbent, one row "A2.2"; 0 ± 0.1 kg raises naming A2.2 and A0.11; exactly 0 kg raises in both modes; the bent universe's tests in `tests/test_universes_batch2.py` pass |
| C12 | example 3: scene.py:3154-3155 through `enforce(..., lift=EVENT)`; `Ledger.lifts` for `EVENT` | the C11 scene with a collision whose check is forced to fail (a stub on `found.momentum_kept`) records A4.10; the same stub in a creative scene with no earlier row raises `ValidationError` naming A4.10 |
| C13 | example 2: scene.py:4224 through `enforce(..., lift=PRECONDITION)`; A5.30 `liftable` True; preset `TURNING_GROUND_WITHOUT_CORIOLIS` beside its ground system, explainer read from `tools/run_preset.py` | the preset's run records A5.30 with `model_error` "unbounded"; in our universe the same scene raises naming A5.30 |
| C14, one per tier | the tier's classification: each id's `liftable` with its reason in the statement, after the tier's "ids on every refusal" sprint lands | the tier's registry test: every id named by a `HELD` line alone has `liftable` False, and every id set liftable names the line whose kind is not `HELD` |
| C15 (after F12 and F5) | `_same_dimension`, `require` and the operators' refusals through `enforce` with `HELD` (A0.5, A0.11) | the S7 test's list gains `quantity.py`; the Tier 0 arithmetic tests pass unchanged, and a new timing of a million additions stays within 1.2 times the time before the change |
| C16 (Opus, docs) | `docs/UNIVERSES.md` gains "Creative mode"; Tier 0's notes log the re-opening; the guide page on bends gains the mode | `python3 tools/style.py scan` prints 0 hits |

C14 and C15 run as the sweep reaches each tier; C1 to C13 make the mode work end to end on four examples.

## Questions for the owner

1. The laws in creative mode. The plan withdraws every law's promise from the first lifted check (the laws are
   still observed and shown). A finer rule withdraws only the laws a lifted assumption carries; it needs a new
   field in every registry record, set per assumption with its proof. Recommended: the coarse rule now, the fine one
   with each tier's classification sprint.
2. An event's post-check (A4.10's broken law) lifts only after an earlier lift. Recommended, since with every
   assumption held the broken law marks a defect.
3. A precondition lifted marks the model error unbounded. Where the first omitted term can be computed with a proof
   (Coriolis's 2 Ω × v in example 2), the model error could be that term, under item 72's rule. Recommended: unbounded
   in the first build, the computed term added preset by preset.
4. A bend's allowed range (A0.43) holds in creative mode: a value past it is set directly, with the assumption
   lifted. Recommended, so that the Universe panel's controls keep their ranges and a bent rule always names its
   allowed values.

The owner's answers (2026-10-14, item 88): questions 1 to 3 as recommended. Question 4 otherwise: a bend's allowed
values that come from an assumption, a law or a model go when the assumption is lifted, so in creative mode the
value is set freely, with the assumption shown as lifted; only a limit that protects a proven range, a dimension or a
computation with meaning still holds. The sprints that build the Universe panel's controls in creative mode follow
this.
