# The language: design review (2026-12-25)

The owner wrote: "the syntax is confusing, the language does not feel rigorous at all". This review lists each
construct of the language, finds the duplicates, the constructs of one world and the names that do not agree, and
gives the decisions of the core redesign. The standard is `docs/language/specification.md`. The counts are the
programs that use a construct, in `worlds/` and `tests/language/corpus/` (948 programs).

## 1. Findings

F1. The meaning of the language was in code, not in a definition. The old specification described 18 statements and
pointed to a table of 141 kinds for the rest. No rule had a number, and no typing rule was written. An error gave a
code and no rule.

F2. One thing was said two ways:

| Construct A | Construct B | The common thing |
|---|---|---|
| `body` with `x`, `v`, `a` | `particle` with `place`, `velocity` | the place and the velocity of a point at t = 0 |
| `path`, `curve`, `rocket`, `static` with `x`, `v`, `a` | `particle`, `anchor` with `place` | the same |
| `particle` with `place_by` | `particle` with `place` | the place of the point; `place_by` was the place for all t |
| `lagrangian` (the 5 uses in the programs were kinetic terms) | the kinetic term that `mass` gives | a term T of L |
| `body` / `omega`, `body_in_space` / `omega` | `wave_function` / `omega` | one word for an angular velocity (rad/s) and for an angular frequency of a trap (1/s) |
| `moving_charge` | `driven_charge` | both make `add_driven_charge`; `driven_charge` has no program |
| `potential NAME E` (no `=`) | `let NAME = E`, `constraint NAME L = R` | a definition was written with and without `=` |
| `speed_of_light`, `hbar`, `fine_structure_constant` | `bend ASSUMPTION value` | a changed constant of nature is a bend of our universe |
| `reverse_gas`, `reverse_ring` | - | one act (reverse the velocities at t) on two kinds |
| `heat_bath` (Tier 3) | `subsystem` (Tier 10) | a lumped body that takes heat |

F3. Constructs of one world (one program or none). 41 kinds have one program or none: `curve`, `iterations`,
`rest_age`, `drive`, `charge_magnetism`, `share_charge`, `point_charge`, `magnet`, `bar_on_rails`, `lenz_sign`,
`drive_ring`, `beam`, `prism`, `hot_road`, `fermat_path`, `slit`, `double_slit`, `disc`, `gap`, `plates`, `film_wedge`,
`newtons_rings`, `coating`, `wake_charge`, `einstein_pairs`, `reverse_gas`, `reverse_ring`, `ramp_spin_field`,
`gravity_at_light_speed`, `event`, `hbar`, `spin_beam`, `spin_pairs`, `fine_structure_constant`, `atom`, `subsystem`;
and with no program: `rope`, `error_frame`, `string`, `pluck`, `system`, `twin`, `phase_cloud`, `section`,
`driven_charge`, `lagrangian` (its programs now say `kinetic`). Most are apparatus of Tier 11d and ensembles of Tier 12:
each is one experiment that the engine models as a whole.

F4. Names that do not agree:

| Name | Problem |
|---|---|
| `x`, `v`, `a` as lines | a symbol of a reading used as the word of initial data; `place`, `velocity` elsewhere |
| `place_by` | a suffix for "for all t"; no other line has it |
| `wave_plane` | "plane wave" is a different object (e^{ik·x}); the kind is ψ on a plane |
| `plane_packet`, `plane_wall` | a prefix where the line form is `packet` and the shape `barrier` |
| `charged_wire` | beside `wire` (a line current), the word does not say that it is a lattice of point charges |
| `test_charge`, `point_charge`, `moving_charge`, `wake_charge`, `charge` | five words for a point that carries a charge, in five engines |
| `contact_spring` / `dashpot` take `body` and `second` | `spring`, `pair` and `friction` take `first` and `second` |
| `gm` | a symbol, not a word |

F5. Inconsistent forms: a term was `potential NAME EXPR`; a constraint was `constraint NAME L = R`; a let was
`let NAME = E`. The reader could not tell a definition from a value.

## 2. The core

The core has seven kinds of statement. Each has a numbered rule with its syntax, its typing rule, its static checks and
its translation into the action IR (specification, section 6):

| Core | Statements | Rule |
|---|---|---|
| structure | `tier`, `let`, `param`, `include` | 6.1 |
| system | `KIND name` and a block of lines: point, rigid body, coordinate, fixed point, field on a domain, ensemble, apparatus | 6.2 |
| action | `kinetic`, `interaction`, `potential`, `constraint`, `dissipation`, `hamiltonian` | 6.3 |
| initial data | `WORD value` (at t = 0), `WORD = expr` (for all t) | 6.4 |
| theory | `theory`, `bend`, `model error`, `laws` | 6.5 |
| observations | `watch`, `stop`, `ask`, `evidence`, `compare` | 6.6 |
| presentation | `film`, `shot`, `caption`, `still` and the view lines | 6.7 |

The dimension algebra is ℤ⁷ × ℤ (the SI base exponents and the angle). The checker infers the type of each expression
bottom up (rules 5.1 to 5.4). A term is classified by its degree in the velocities (rule 6.3.3): degree 2 is
`kinetic`, degree 0 is `potential`, any other is `interaction`. Thus each term has one way to be written, and the
checker refuses the others (E451).

## 3. Decisions (item 94)

D1. One spelling convention. A word of the language is a lowercase English word or words joined by `_`. A symbol (`x`,
`v`, `a`, `p`) is a reading of the run (`Ball.x`, `Ball.v.y`), never a line of initial data. Done for `x`, `v`, `a`,
`omega` (annex A of the specification).

D2. `=` means "defined for all t". `WORD value` means "the value at t = 0", or a constant. Thus `place (1 m, 0 m)` is
the start and `place = (1 m * sin(theta), -1 m * cos(theta))` is the holonomic map r(q). `place_by` is gone. Every term
is `TERM NAME = expr`.

D3. `lagrangian` is split by rule 6.3.3 into `kinetic` and `interaction`. The 5 terms of the programs are of degree 2
and are `kinetic`. The magnetic term q A·v of the table's example is of degree 1 and is `interaction`. An interaction
between two systems has no word of its own: it is a `potential` or an `interaction` by its degree.

D4. The keys of the engine stay in the kind table (`constructs/*.toml`), since the Scene's parameters have those names
and 30 modules read them. A table of words (`tables/spelling.toml`) maps each word of the language to its key; the
parser gives the key to the later stages. A key that a program writes is refused (E226, rule A.3). Reason: the change
of the surface does not touch the lowering, so each run stays equal by construction.

D5. Renamed kinds: `charged_wire` is `lattice_wire`; `wave_plane` is `wave_function_2d`; `plane_packet` is `packet_2d`;
`plane_wall` is `barrier_2d`. The suffix `_2d` names the domain; the line is the default. Reason: a merge of
`wave_function` and `wave_plane` into one kind needs a slot type that depends on the domain (a length on a line, two on
a plane); the kind table has one type for each slot.

D6. Each error names its rule: `error E451: ... (rule 6.3.3).` `codes.toml` holds the rule of each of the 104 codes,
and the JSON form has the field `rule`.

D7. The kinds of the classes field, ensemble and apparatus stay primitives of the library (rule 7.3), with a model of
the engine as their translation. Reason: the action IR has no terms yet for a field on a grid, a statistical ensemble
or a ray model. Each becomes a derived form when the IR gets the term. The ideal parts (18 parts) are the derived forms
of today (`worlds/parts/ideal/`).

D8. Not done in this sprint, with the reason:

| Item | Reason |
|---|---|
| `test_charge`, `point_charge`, `moving_charge`, `wake_charge` as `particle` with `charge` | five engines step them (`fields_that_move`, electrostatics, the field grid, the wave bench); a merge needs one engine for charges |
| `speed_of_light`, `hbar`, `fine_structure_constant` as `bend` | the bend registry (`simulation/universe.py`) has no entry for A13.25, A14a.20, A16b.4; the Scene calls differ (`set_speed_of_light` against `bend`) |
| `body` (Tier 0 to 9) and `particle` (Tier 10) as one kind | `body` lowers to the Scene's bodies with forces; `particle` to the action world. Both are points (rule 6.2.2); one kind needs one lowering |
| remove `driven_charge`, `system`, `twin`, `phase_cloud`, `section` | no program uses them; tests of Tier 10 test them. They are listed for removal with their tests |
| `contact_spring`, `dashpot`: `body` to `first` | the forms put the slot in the phrase (`on <body> [ and <second> ]`); a rename is a change of the forms and of 14 programs |

## 4. Migration and check

`python tools/migrate.py --core` rewrote 927 programs and table examples, 33 test files and 10 language pages. Each of
the 948 programs lowers to the same Scene calls after the migration as before it: the forms (calls, arguments bit for
bit, watches, questions, film) are equal for 948 of 948. `tools/language_parity.py --short` compares the calls of each
preset with its program, by tier.

## 5. One program, before and after

Before:

```
particle Bob
  mass 1 kg
  place = (1 m * sin(theta), -1 m * cos(theta))
kinetic wheel = 1 / 2 * inertia / radius^2 * dot(Left.v, Left.v)
potential spring = 1 / 2 * 8 N/m * distance(Block, Wall)^2
body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)
  acceleration (0.0 m/s^2, -surface_pull(earth))
```

After:

```
particle Bob
  mass 1 kg
  place = (1 m * sin(theta), -1 m * cos(theta))
kinetic wheel = 1 / 2 * inertia / radius^2 * dot(Left.v, Left.v)
potential spring = 1 / 2 * 8 N/m * distance(Block, Wall)^2
body Ball
  place (0.0, 0.0) m
  velocity polar(20 m/s, 45 deg)
  acceleration (0.0 m/s^2, -surface_pull(earth))
```

## 6. Aim at the general solver (GOAL.md, 2026-12-25)

D9. The laws are the default. A world written with `particle`, `coordinate`, `anchor` and the terms of rule 6.3 goes to
the action IR and its Euler-Lagrange equations: the general path of today. The named kinds, `body` with `force` rows,
`theory newtonian | special | adaptive` and the ideal parts are the granular layer: a program chooses them, and each
names its limit (rule 7.4). The compiler never puts a named kind or a theory in place of the laws (rule 1.2a).

D10. The grammar is ready for the solver lane: `density`, `equation` and `euclidean` are rows of the table now, refused
with E224 until their lowering is built (annex C). Thus no named kind is read in their place. `theory` with no value
will name the solver (C.3).

D11. The calculator world (one body at rest, figures in closed form) and the action stated as text (A11.23, A12.4) are
withdrawn. The language has no construct for them. Their code is outside the language rows
(`simulation/language/principles.py`, `CALCULATOR_TIERS`; `principles_late.py`, `ACTIONS`); the solver lane replaces
them as each tier runs from its laws.

The kinds that exist only as named rows, and the law that writes each one (rule 7.4):

| Kinds | The law that writes them | Row |
|---|---|---|
| `body` with `force`, `pair`, `spring`, `torque`, `friction`, `joint`, `pulley`, `rope`, `chain`, `slinky`, `contact_spring`, `dashpot` | the action of points and rigid bodies with their potentials, constraints and Rayleigh functions | `particle`, `potential`, `constraint`, `dissipation` (built) |
| `planet`, `gravity`, `gravitation` | the potential −G M m / r; the metric in the matter action | `potential` (built); `density` of the metric (annex C) |
| `point_charge`, `shell`, `wire`, `loop`, `magnet`, `monopole`, `electric_field`, `magnetic_field`, `test_charge`, `lattice_wire`, `moving_charge`, `field_grid`, `field_source`, `probe` | the Maxwell density with its charged matter, both ways | `density` (annex C) |
| `ring`, `copper_tube`, `bar_on_rails`, `carry_magnet`, `drive_ring` | Maxwell with Ohm's law in the conductor | `density`, `equation` |
| `optical_table`, `ray`, `beam`, `lens`, `mirror`, `prism`, `slab`, `drop`, `hot_road`, `fermat_path`, `wave_bench` and its kinds | the Maxwell density in a medium; rays as its eikonal limit | `density` |
| `wave_function`, `wave_function_2d`, `packet`, `packet_2d`, `barrier_2d`, `atom` | the Schrodinger or Dirac density with its potential | `density` |
| `gas`, `brownian_grains`, `einstein_pairs`, `heat_engine`, `szilard_engine`, `van_der_waals` | the action of N particles with their walls; a Langevin equation | `particle`, `potential`, `equation` |
| `spin_lattice`, `kac_ring`, `urns`, `einstein_solids` | a Euclidean action or a master equation | `euclidean`, `equation` |
| `dye_grid`, `flow` | the advection-diffusion and the Navier-Stokes equations | `equation` |
| `spin_beam`, `spin_pairs`, `ghz_triples` | the state and its measurement (the Born rule) | `equation` |
| `heat_bath`, `subsystem` | a lumped body, dU = P dt | `equation` |
