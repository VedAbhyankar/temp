# Specification: the scene language, part 3 (the kernel, the prelude, the defaults and coverings)

Written 2026-12-01 on branch `language/part3-kernel`, from `language/design` at the specification of parts 1, 2a and 2b
(`docs/project/plans/language_spec.md`). The owner's note 159 and the coordinator's note 160
(`docs/project/plans/owner_notes_2026-10-11.md` on `main`) ask for it. This file holds four of part 3's topics: the
kernel (section P1), the prelude and the form that defines a compound (section P2), the defaults explored with runs
(section P3) and coverings (section P4), with the build rows (section P5) and the decisions left to the owner (section
P6). The other topics of part 3, the spacetime and its frames, the body as a worldline, shapes, mathematical objects and
unknowns, are designed in `docs/project/plans/language_part3_solving.md`. This file refers to it as "the solving part"
where it needs one of them.

Rules carry the ids K-1, K-2, ... with a hyphen. The printer's rules of part 2a are K1 to K9 and the construct sprints
of section 12.3 are K1 to K27, both without one. The build rows of section P5 carry the ids BK1, BK2, ..., which the
coordinator renumbers into section 12 on merging. An error code new here is listed in section P7. This part's sections
are numbered P1 to P7. A section named by a number alone is the specification's (section 2.8 is the construct table,
section 2.1 its notation).

The sources read for this part: notes 159 and 160; the specification's sections 0, 2.8, 2.9, 3.3, 3.4, 3.6, 5, 6 and 7;
`docs/project/plans/archive/language.md`; `physics/tiers.py`. The registries `physics/assumptions/tier*.py` and
`simulation/tier_assumptions/` (625 assumptions, listed on 2026-12-01). And the Scene's 174 building calls named `add_*`
and `set_*` with the four `schedule_*` calls, read from `simulation/scene.py` and its mixins by `inspect` on
`language/design` at `9ffa8b65`. The runs of section P3 are scratch scripts that build a Scene through its public calls.
Each run is described with its inputs where its number is given, so a reader can repeat it.

## P1. The kernel

### P1.1 The rule

K-1. A primitive is a construct whose meaning no program of the language can state with other primitives. A
buildable construct is one whose meaning a definition states with primitives and other buildable constructs (section
2), and whose run agrees with the definition's run within their ranges (K-21).

K-2. The kernel holds the primitives, in seven kinds:

| Kind | What it holds | Bound to | Example |
|---|---|---|---|
| type | a value's kind: quantity (a range with a dimension and an angle exponent, S10), count, switch, word, text, vector, record, event, frame, shape, function, and the spacetime's axes and metric | the type's rules (S10 to S19); the solving part for frames, shapes, functions and the spacetime | `(3, 4) m`, `shape disc 0.1 m` |
| body | a worldline: a place and a velocity at each moment, with the properties the laws read (mass, G M, radius, charge, a turning state) | A0.13, A2.2, A1.20 | `body Ball` |
| law | a law of the ladder, acting on bodies or on a field, with its parameters | the assumption that states it (A5.3 for gravitation) | `law hooke Leash between A and B` |
| idealization | a limit the model takes, named with the model it is the limit of | the assumption that makes it (A6.14 for the rigid body: a push crosses it at once, the limit of infinite speed of sound) | `ideal rigid Plank` |
| record | a measured constant of `simulation/datasets`, with its σ | A0.40, D13 | `dataset CODATA_2022 "electron mass"` |
| method | a choice of the computation: the step, the integrator, the solver, a grid's Courant number | the assumption that declares its error (A0.16, A5.5, A7.7) | `step 1 ms` |
| clause | a part of a law's statement: its window in time, its members, a bend of its assumption | A5.15 (a field changed at any moment), A0.43 (a bend) | `from 2 s to 4 s` |

A name or a colour is no part of the kernel. It is a presentation (A0.34: names and colours are not physics), kept as
a property with no physics.

K-3. A construct that renames one kernel item and passes each of its parameters through with the same defaults is
an alias. An alias counts as a primitive: it is the kernel item's own spelling, and the manual lists both spellings.
`gravitation on` is the law of gravitation among every body with a mass; `force push on Cart = (200, 0) N` is the
applied force. A construct that fixes a parameter of a kernel item, or joins two or more kernel items, is buildable.

K-4. Each law, idealization and method stands in a table of version 2 (`next/tables/laws.toml`,
`next/tables/ideals.toml`, `next/tables/methods.toml`), one row an item, with the fields of the construct table (I6:
forms, slots, phase, tier, assumption, calls) and three more:

- `limit`, for an idealization: the model it is the limit of, with the tier and the assumption where the model
  stands. The rigid body's is "an elastic body of finite speed of sound, Tier 9 (A9.14, A7.21)".
- `needs` and `excludes`, the requirement clauses of section P4.2. The massless spring's `excludes` holds
  `relativity on` (A13.15: a massless spring pushes both its ends at once).
- `kernel`, on each row of the construct table: the kernel items the construct rests on, or `prelude` with the
  definition's name.

The tier of a kernel item is the tier of its assumption's registry (`physics/assumptions/tierN.py`, or the simulation
half where the id stands there). Hooke's law is A9.1, so `law hooke` needs Tier 9.

### P1.2 The kernel's statements

Version 1 has the body, the types, the records, the methods (as settings) and the clauses (as `from`, `to`,
`unregister`, `bend`). Part 3 adds three statements, so every law and every idealization has one form. A program that
uses them states `language 2` (D1); section P2.1 gives their grammar.

K-5. `law L NAME PLACE [= VALUE] [from T [to T2]]` with a block of the law's parameters states that the law L acts.
PLACE is `on B, C`, `between A and B`, `among every body` or `among every body with mass`, or `from S on ...` for a
source and its members; L's row lists the places it takes. The statement lowers by L's row, as a construct lowers by
its own (W2).

```
...
axes 1
body Left
  mass 1 kg
body Right
  mass 2 kg
  x 1 m
law hooke Link between Left and Right
  stiffness 20 N/m
  rest_length 1 m
```

accepted at Tier 9 (A9.1). Refused, a law the table does not hold:

```
...
law hookes Link between Left and Right
```

```
link.scene:7:5-10: error E221: hookes is no law of the language.
  help: the nearest law is hooke; python tools/world.py laws lists every law with its assumption.
```

K-6. `ideal I TARGET` states that the idealization I holds of TARGET (a body, a law's name or the scene). It lowers by
I's row. Where the Scene makes the idealization part of a call (a static body is fixed by `add_static_body`), the row's
template names that call and the statement adds no call of its own. An idealization's record in the run names its limit
(K-4), so a reader sees the model it stands for and where that model is built.

K-7. `jump READING = VALUE at T` sets a body's place, velocity or charge, or a field's state, to VALUE at the moment
T. A jump is no motion: it does no work and leaves no trace between its two states (A0.36, A3.11). It lowers to the
Scene's call for that reading (`set_position`, `set_velocity`, `set_charge` at T by the run-then-call lowering of
section 2.8's actions). A jump at 0 s on a body's place is the body's `x` property.

### P1.3 The constructs of section 2.8, classified

Section 2.8 lists 122 construct words, with 16 properties of `body` beside `shape`. Each row below gives the class
(primitive with its kind, or buildable), the kernel items, and the one-line reason. A buildable row gives its definition
from primitives, written in the definition form of section P2 in short. A word in `code` in the kernel column is a row
of the law, idealization or method table (K-4).

Tiers 0 to 2:

| Word | Class | Kernel items | Reason, or the definition |
|---|---|---|---|
| axes | primitive, type | the spacetime's count of axes (A1.2, A1.14) | the dimension of space is a property of the spacetime, which no statement builds (the solving part) |
| step | primitive, method | `step` (A0.15, A0.16) | the length of one advance of the clock is a choice of the computation, with its declared error |
| integrator | primitive, method | `integrator` (A5.5, A5.7) | a rule of the step, with its declared or estimated error |
| planet | buildable | body, record, `fixed_background`, `point_pull`, `oblate_pull`, `sidereal_turn`, `still_planet` | a body with the planet's G M and radius from its record, fixed (A5.27), pulling every body with a mass by G M/r² outside its radius (A5.3, A5.47); section P2.8 gives the text |
| body | primitive, body | the worldline (A0.13, A2.2) | a body is the kernel's object; every law acts on bodies or fields |
| static | buildable | body, shape, `fixed` (A7.8) | `body N` with its shape and `ideal fixed N`: a body that never moves and stands outside the system |
| shape | primitive, type | a shape value (A6.1, A6.2) | an outline with its derived area, centroid and moment of inertia, a value of the kernel (the solving part) |
| accelerate | primitive, alias | `given_acceleration` with a window (A0.15, A0.26) | the Tier 0 law: a body's acceleration given, added from a moment |
| clock | primitive, method | `register` (A0.44, A0.46) | the arithmetic of a historical register, a whole count of ticks |
| path | buildable | body `follows` a function of time (A1.20) | `body N` with `follows circle(centre, radius, phase, rate)`; each kind is a function of the prelude (circle, cycloid, sine, helix, polygon, constant_acceleration) |
| metric | primitive, type | the spacetime's metric (A1.3, A1.26) | the measure of length is the spacetime's (the solving part) |
| force | primitive, alias | `applied_force` (A2.9, A2.12) | a force from outside the system, with its window |
| pair | primitive, alias | `applied_pair` (A2.15, A2.18) | a push between two bodies, equal and opposite |
| third_law | primitive, clause | `bend A2.19` | `third_law off` is the bend of A2.19 |
| frame | primitive, type | a frame (A2.20) | a frame is a type of the kernel (the solving part) |

Tiers 3 to 7:

| Word | Class | Kernel items | Reason, or the definition |
|---|---|---|---|
| gravity | primitive, alias | `uniform_field` (A2.7, A2.14) | a field of one value at every place; the planet's near-surface pull is its idealization (A5.21), stated by the prelude function `surface_pull(planet)` |
| switch | primitive, clause | a law's window (A5.15) | `switch F off from 3 s` ends the law F's window at 3 s |
| unregister | primitive, clause | a law's members (A5.11) | the members of a field's law, less one body |
| heat_bath | primitive, idealization | `bath` (A3.12, A3.13) | a closed bath warmed at its heat capacity; no body of the kernel holds heat before Tier 12's matter |
| collisions | primitive, law | `elastic_collision`, `sticking_collision` (A4.5 to A4.7), `contact` (A7.5, A7.6, A7.13) | each word is one law of meeting; `none` states none (A4.12) |
| restitution | primitive, clause | the parameter e of `contact` and of `elastic_collision` for a pair (A7.6, A7.14) | a parameter of the law of contact, scene-wide or for a pair |
| gravitation | primitive, alias | `gravitation` (A5.1, A5.3) | Newton's pull among every body with a mass, at once |
| rocket | buildable | body, `thrust` (A4.13), `stage_drop` (A4.14) | `body N` with its payload; for each stage, `law thrust N` with its flow and exhaust speed over its burn, `burn = propellant / flow`, and `law stage_drop N` at the burn's end |
| spring | buildable | `hooke` (A9.1), `massless_spring` (A9.2) | `law hooke N between A and B` and `ideal massless_spring N`; section P2.8 gives the text |
| remove_spring | primitive, clause | a law's window (A9.17) | the end of a spring's law |
| formulation | primitive, method | `formulation` (A5.12) | one field computed as a force or as a potential |
| body_in_space | buildable | body, shape or principal moments (A6.15), `rigid` (A6.14), `sub_step` (A6.18) | a body in three axes with its inertia tensor and the rigid idealization; Euler's equations follow from the second law and rigidity (A6.16), a proven function of the book |
| torque | primitive, alias | `applied_torque` (A6.3, A6.10) | a torque from outside, by name |
| friction | primitive, alias | `coulomb_friction` (A8.1, A8.3) | Coulomb's friction between two surfaces, with its coefficients as records or chosen |
| solver | primitive, method | `solver` (A7.7) | the rule that resolves the contacts |

Tiers 8 to 10:

| Word | Class | Kernel items | Reason, or the definition |
|---|---|---|---|
| joint | buildable | `constraint` (A8.4), `ideal_joint` (A8.5) | `law constraint N between A and B` with g = \|p_A − p_B\| − L (distance) or g = p_A − p_B (hinge), and `ideal ideal_joint N`: a stiff link's limit, doing no work |
| rope | buildable | `constraint` with g ≤ 0 (A8.13), `ideal_joint`, `massless_string` (A8.28) | a distance constraint that pulls and cannot push |
| pulley | buildable | `constraint` (A8.26), `massless_string` (A8.28), `frictionless_axle` (A8.29), a wheel body where it has a mass (A8.27) | g = \|p_A − a_A\| + \|p_B − a_B\| + the arc over the wheel − L |
| iterations | primitive, method | `iterations` (A7.7) | the count of passes of the sequential impulses |
| warm_starting | primitive, method | `warm_starting` (A8.6) | the solve's memory between steps |
| position_correction | primitive, method | `position_correction` (A8.7) | the rule that moves bodies back onto their constraints |
| rest_age | primitive, clause | the state of `coulomb_friction`'s growth at rest (A8.24) | the start of the law's own state, the time a pair has rested |
| error_frame | primitive, method | `error_frame` (A8.22) | the frame in which a joint island's error is carried |
| chain | buildable | body, `hooke`, `massless_spring`, repetition (section P2.4) | `repeat i in 1 to count`: a body `N[i]` and, for i above 1, a spring between `N[i-1]` and `N[i]` (A9.16, A9.32) |
| slinky | buildable | chain, `uniform_field` or planet (A9.29, A9.30) | a chain of springs of zero rest length hung from a fixed top |
| contact_spring | buildable | `hooke` or `hertz` with the clause `pushes only` (A9.12) | a fixed parameter of the law (one-sided) makes it buildable (K-3) |
| dashpot | primitive, alias | `linear_damping` (A9.3) | a force against the relative velocity, b in kg/s |
| drive | buildable | `applied_force` with a function of time (A9.4) | `law applied_force N on B = amplitude * cos(angular_frequency * t + phase)`, a function value of the kernel |
| string | primitive, law | `wave_equation` on a field (A9.8), method `courant` (A9.9) | a field with a state of its own; a chain of masses approaches it with a model error (A9.32), so the chain does not define it |
| pluck | buildable | `jump` of the string's field (K-7) | `jump S.y = triangle(place, width, height) at 0 s`, a function of the prelude |
| system | buildable | `euler_lagrange` (A10.1, A10.2) | each kind of the catalogue (`physics.analytical.catalog.KINDS`) is a definition giving its T and U; `add_typed_system`, the law with T and U typed, is the primitive |
| twin | buildable | the system's definition, a start offset (A10.20) | a second use of the system's definition, its start moved by the offset |
| phase_cloud | buildable | the system's definition, repetition (A10.19) | `repeat` count systems, their starts spread over the given widths |
| section | buildable | a watch (A10.14) | `watch N: S.q[k] reaches value` read `at each N` |

Tiers 11a to 11d:

| Word | Class | Kernel items | Reason, or the definition |
|---|---|---|---|
| electrostatics | primitive, alias | `coulomb` (A11.3) | Coulomb's law among every charged body |
| charge_magnetism | primitive, alias | `magnetism_between_charges` (A11.13) | the magnetic force between moving charges |
| share_charge | buildable | two jumps (K-7), `equal_spheres` (A11.89) | `jump A.charge = (A.charge + B.charge) / 2 at T` and the same for B, with `ideal equal_spheres` |
| electric_field | primitive, alias | `lorentz` with a uniform E (A11.4, A11.6) | the electric part of the Lorentz force in a given field |
| magnetic_field | primitive, alias | `lorentz` with a uniform B (A11.6, A11.7) | the magnetic part of the Lorentz force in a given field |
| point_charge | buildable | body, charge, `fixed`, `coulomb` | a fixed body with a charge, a source of Coulomb's law |
| shell | buildable | a sphere shape with a surface charge, `coulomb` integrated over it | the shell theorem, a proven function of the shape (the solving part's integrals) |
| wire | buildable | a segment shape with a current, `biot_savart` (A11.9) integrated along it | Biot and Savart's law over a segment |
| loop | buildable | a circle shape with a current, `biot_savart` | Biot and Savart's law over a circle |
| magnet | primitive, idealization | `point_dipole` (A11.11) | a magnet as a point dipole; its limit is a loop of current of finite size |
| monopole | primitive, law | `magnetic_charge` (A11.18) | a law of an alternate universe, the bend of Gauss's law for B |
| bar_on_rails | buildable | body, a circuit's resistance, `faraday` (A11.20), `lorentz` | a bar body closing a circuit; the flux through the swept area drives a current, and the field pushes the current |
| copper_tube | buildable | repetition of rings (A11.29) | eddy currents as a stack of rings |
| ring | buildable | a circle shape, a resistivity record, `faraday`, `self_inductance` (A11.22) | a closed wire of round section |
| carry_magnet | buildable | magnet, `follows` (A1.20) | a magnet whose place follows a body's |
| lenz_sign | primitive, clause | `bend A11.21` | the sign of Lenz's law, bent |
| field_grid | primitive, law | `maxwell` on a grid field (A11.33, A11.35), methods `courant` and `boundary` | Maxwell's equations with a field of its own |
| field_source | primitive, clause | the source term of `maxwell` | a current density given as a function of time and place |
| probe | buildable | an `ask` of the field at a place | a reading of the grid at a place, each step |
| moving_charge | buildable | body, charge, the current density of a point charge (A11.43) | a charge that sources the grid's field from its own past |
| driven_charge | buildable | body `follows` a function, charge (A11.53) | a charge on a prescribed path |
| field_formulation | primitive, idealization | `instant_field` (A11.48) | the field of the sources where they are now, the limit of the retarded field |
| speed_of_light | primitive, clause | `bend A13.25` | a what-if value of c |
| optical_table | buildable | a region, an ambient medium record (A11.78), `snell_fresnel` (A11.59) | a region whose rays obey Snell's and Fresnel's laws |
| ray | primitive, body | a ray of light, a worldline at c/n (A11.77) | light is a body of the kernel with its own law of motion |
| beam | buildable | repetition of rays | `repeat` count rays across the beam's width |
| lens | buildable | a shape of two spherical caps and a thickness, a medium record (A11.62) | a solid of glass on the table |
| mirror | buildable | a segment or arc shape, `reflection` | a surface that reflects every ray |
| prism | buildable | a triangle shape, a medium record | a solid of glass |
| slab | buildable | a box shape, a medium record | a solid of glass |
| drop | buildable | a disc shape, a medium record (water) | a drop of water |
| hot_road | buildable | repetition of layers, each a slab with an index from its temperature (A11.80) | a graded index by stacked layers |
| fermat_path | buildable | an unknown solved to make the time least (A11.86) | the crossing point is the unknown of the solving part |
| what_if | primitive, clause | a bend of an optics law (A11.71, A11.84) | each what-if is a bend |
| wave_bench | buildable | a region, `scalar_diffraction` (A11.70) | a bench whose patterns follow the scalar theory |
| slit, double_slit, disc, gap, plates | buildable | aperture shapes, `scalar_diffraction`; plates a guide (A11.76) | each an aperture's shape under the scalar theory |
| film_wedge, newtons_rings, coating | buildable | layer shapes, `thin_film` (A11.68) | each a stack of layers at normal incidence |

Tiers 12 to 18a:

| Word | Class | Kernel items | Reason, or the definition |
|---|---|---|---|
| gas | buildable | body, record, `hard_discs` (A12.3), `box_walls` (A12.33), draws from a seed (A12.67) | section P2.8 gives the text |
| brownian_grains | buildable | bodies, `stokes_drag` (A12.85), `thermal_kicks` with a seed (A12.86, A12.90) | grains under Stokes's drag and the liquid's kicks |
| einstein_pairs | buildable | gas, a heavy body, `applied_force` (A12.101, A12.103) | a heavy disc among light ones, pushed |
| einstein_solids | primitive, law | `einstein_solid` (A12.77) | the state is a count of quanta among oscillators; the kernel holds no state of counts (decided in section P1.5) |
| heat_engine | buildable | gas of one axis, a piston (a wall that `follows` a function, A12.94), thermal walls (A12.17) | a cylinder worked round its cycle |
| kac_ring | primitive, law | `kac_ring` (A12.78) | a state of counts; as einstein_solids |
| spin_lattice | primitive, law | `ising` (A12.63), method `metropolis` (A12.64) | a lattice of spins, sampled at a temperature |
| szilard_engine | buildable | gas of one, a partition, a piston, `landauer` (A12.83) | one molecule worked by a demon |
| urns | primitive, law | `ehrenfest_urns` (A12.77) | a state of counts; as einstein_solids |
| van_der_waals | primitive, law | `van_der_waals` (A12.80) | an equation of state with its fitted constants |
| reverse_gas | buildable | repetition of jumps | `jump N[i].v = -(N[i].v) at T` for each disc |
| reverse_ring, drive_ring | primitive, clause | the time reversal of `kac_ring` (A12.78); a source of `self_inductance` (A11.24) | a clause of the law's own state |
| release_field, paint_field | buildable | `jump` of the grid's field (A11.38, A11.50) | a field's state set at a moment, a Gaussian bump that keeps Gauss's law |
| ramp_spin_field | primitive, clause | the field parameter of `ising` over a window (A12.68) | the law's parameter, changed in equal steps |
| show_phase_patch | buildable | repetition of bodies, a reading (A5.44) | a square of starts carried by the springs alone |
| start_packet | buildable | `jump` of the wave function (A14a.1) | a Gaussian packet set as the field's state |
| grid_field | primitive, law | `diffusion`, `advection` (A13a.0.2, A13a.1.1), method `scheme` | a dye field and its transport |
| flow | primitive, law | `navier_stokes` (A13a.2.1), method | the incompressible flow on a grid |
| relativity | primitive, type | the spacetime's kind, Galilean or Minkowski (A13.19) | the spacetime is the kernel's (the solving part) |
| gravity_at_light_speed | primitive, law | `retarded_gravitation` (A13.30) | the pull from the source's past position |
| event | primitive, type | a point of spacetime (A13.21) | a type of the kernel (the solving part) |
| light_clock | buildable | two mirror bodies, a flash (A13.18, A13.28) | mirrors `across` apart moving at the velocity, a flash between them |
| wave_function | primitive, law | `schrodinger` on a grid (A14a.1, A14a.2) | a field obeying Schrödinger's equation; its start is a function |
| ghz_triples, spin_beam, spin_pairs | primitive, law | `born_rule` drawn with a seed (A14c.1 to A14c.5) | the kernel holds no spinor until Stop 14 (section 2.9) |
| universe | primitive, law | `friedmann` (A18.1), records | the expansion of a flat universe |
| comoving_galaxy | buildable | body `follows` a(t) x_c (A18.1) | a body on the expansion's flow |

The properties of `body`:

| Property | Class | Kernel items | Reason |
|---|---|---|---|
| x, v | primitive, body | the worldline's start | the state of the body at 0 s |
| a | primitive, alias | `given_acceleration` from 0 s (A0.15) | the Tier 0 law on a body without a mass |
| mass | primitive, body | A2.2 | inertia, read by the second law |
| gm | primitive, body | A5.43 | the measured G M of a pulling body |
| radius | primitive, body | A4.4 | whether two bodies touch |
| rate | primitive, alias | `rate_law` v = k x (A0.45) | the Tier 0 law of a velocity given by place |
| charge | primitive, body | A11.1 | the property Coulomb's and Lorentz's laws read |
| angle, omega | primitive, body | the turning state (A6.9) | a rigid body's start |
| lifetime | primitive, alias | `decay` (A13.20) | a population's mean life at rest |
| surface | primitive, record | a surface of the friction table (A8.16) | the record the friction law reads |
| drag | primitive, alias | `linear_damping` to the ground (A9.3) | |
| air_drag | primitive, alias | `quadratic_drag` (A9.27) | |
| stokes_drag | primitive, alias | `stokes_drag` (A11.88) | |
| colour | presentation | A0.34 | no physics |

### P1.4 The Scene's calls, classified

The Scene has 174 building calls named `add_*` and `set_*` and four named `schedule_*`. Each is classified below. A call
that is the lowering of one construct of section P1.3 takes that construct's class, and its reason reads "as the word
W". A call with no row in section 2.8 has its own reason. Three calls change a body made earlier (`set_mass`,
`set_position`, `set_velocity`, section 2.8's note). A program states the body's property once, and the calls stand as
the lowering of a jump (K-7).

| Call | Construct | Class | Reason, or the definition |
|---|---|---|---|
| `add_bar_on_rails` | bar_on_rails | buildable | as the word bar_on_rails |
| `add_beam` | beam | buildable | as the word beam |
| `add_body` | body | primitive, body | as the word body, a body with a mass or a G M |
| `add_body_in_space` | body_in_space | buildable | as the word body_in_space |
| `add_brownian_grains` | brownian_grains | buildable | as the word brownian_grains |
| `add_chain` | chain | buildable | as the word chain |
| `add_charge` (wave bench) | the bench's moving charge | buildable | a body moving at a constant speed through a medium (A11.87), its Cherenkov cone the bench's closed form |
| `add_coating` | coating | buildable | as the word coating |
| `add_coil` | none | primitive, law | a lumped circuit of L, R and C (A11.28), the oscillator in L, R and 1/C; it couples to nothing and has no shape to build it from |
| `add_comoving_galaxy` | comoving_galaxy | buildable | as the word comoving_galaxy |
| `add_contact_spring` | contact_spring | buildable | as the word contact_spring |
| `add_copper_tube` | copper_tube | buildable | as the word copper_tube |
| `add_dashpot` | dashpot | primitive, alias | as the word dashpot |
| `add_disc` | disc | buildable | as the word disc |
| `add_distance_joint` | joint distance | buildable | as the word joint |
| `add_double_slit` | double_slit | buildable | as the word double_slit |
| `add_driven_charge` | driven_charge | buildable | as the word driven_charge |
| `add_drop` | drop | buildable | as the word drop |
| `add_einstein_pairs` | einstein_pairs | buildable | as the word einstein_pairs |
| `add_einstein_solids` | einstein_solids | primitive, law | as the word einstein_solids |
| `add_event` | event | primitive, type | as the word event |
| `add_fermat_path` | fermat_path | buildable | as the word fermat_path |
| `add_field` | grid_field | primitive, law | as the word grid_field |
| `add_field_grid` | field_grid | primitive, law | as the word field_grid |
| `add_field_source` | field_source | primitive, clause | as the word field_source |
| `add_film_wedge` | film_wedge | buildable | as the word film_wedge |
| `add_flash` | none | primitive, body | a flash of light at c (A13.18), the body of light of Tier 13b, as `ray` is Tier 11d's |
| `add_flow` | flow | primitive, law | as the word flow |
| `add_gap` | gap | buildable | as the word gap |
| `add_gas` | gas | buildable | as the word gas |
| `add_ghz_triples` | ghz_triples | primitive, law | as the word ghz_triples |
| `add_heat_engine` | heat_engine | buildable | as the word heat_engine |
| `add_hot_road` | hot_road | buildable | as the word hot_road |
| `add_kac_ring` | kac_ring | primitive, law | as the word kac_ring |
| `add_lagrangian_system` | system | buildable | as the word system, a kind of the catalogue |
| `add_lens` | lens | buildable | as the word lens |
| `add_light_clock` | light_clock | buildable | as the word light_clock |
| `add_loop` | loop | buildable | as the word loop |
| `add_magnet` | magnet | primitive, idealization | as the word magnet |
| `add_mirror` | mirror | buildable | as the word mirror |
| `add_monopole` | monopole | primitive, law | as the word monopole |
| `add_newtons_rings` | newtons_rings | buildable | as the word newtons_rings |
| `add_object` | body | primitive, body | as the word body, a body without a mass moved by its given acceleration |
| `add_optical_table` | optical_table | buildable | as the word optical_table |
| `add_path` | path | buildable | as the word path |
| `add_phase_cloud` | phase_cloud | buildable | as the word phase_cloud |
| `add_plates` | plates | buildable | as the word plates |
| `add_point_charge` | point_charge | buildable | as the word point_charge |
| `add_prism` | prism | buildable | as the word prism |
| `add_probe` | probe | buildable | as the word probe |
| `add_pulley` | pulley | buildable | as the word pulley |
| `add_rate_object` | body with `rate` | primitive, alias | as the property rate |
| `add_ray` | ray | primitive, body | as the word ray |
| `add_revolute_joint` | joint hinge | buildable | as the word joint |
| `add_rigid_body` | body with `shape` | buildable | `body N` with a mass and a shape, and `ideal rigid N` (A6.14): the push crosses the body at once, the limit of an elastic body of finite speed of sound (A9.14, A7.21) |
| `add_ring` | ring | buildable | as the word ring |
| `add_rocket` | rocket | buildable | as the word rocket |
| `add_rope` | rope | buildable | as the word rope |
| `add_screen` | none | buildable | a segment shape on the table that stops every ray it meets, a mirror whose reflectance is zero |
| `add_section` | section | buildable | as the word section |
| `add_shell` | shell | buildable | as the word shell |
| `add_slab` | slab | buildable | as the word slab |
| `add_slinky` | slinky | buildable | as the word slinky |
| `add_slit` | slit | buildable | as the word slit |
| `add_spin_beam` | spin_beam | primitive, law | as the word spin_beam |
| `add_spin_lattice` | spin_lattice | primitive, law | as the word spin_lattice |
| `add_spin_pairs` | spin_pairs | primitive, law | as the word spin_pairs |
| `add_spring` | spring | buildable | as the word spring |
| `add_stage` | rocket's stage | buildable | a stage of the rocket's definition: `law thrust` over its burn and `law stage_drop` at its end |
| `add_static_body` | static | buildable | as the word static |
| `add_string` | string | primitive, law | as the word string |
| `add_system` | none | primitive, law | the holder of a built statistical system on the scene's clock (A12.66); each system it holds is classified by its own word |
| `add_szilard_engine` | szilard_engine | buildable | as the word szilard_engine |
| `add_twin` | twin | buildable | as the word twin |
| `add_typed_system` | system typed | primitive, law | `euler_lagrange` with T and U given as functions (A10.1, A10.2), the law itself |
| `add_uniform_electric_field` | electric_field | primitive, alias | as the word electric_field |
| `add_uniform_magnetic_field` | magnetic_field | primitive, alias | as the word magnetic_field |
| `add_universe` | universe | primitive, law | as the word universe |
| `add_urns` | urns | primitive, law | as the word urns |
| `add_van_der_waals` | van_der_waals | primitive, law | as the word van_der_waals |
| `add_wave_bench` | wave_bench | buildable | as the word wave_bench |
| `add_wave_function` | wave_function | primitive, law | as the word wave_function |
| `add_wire` | wire | buildable | as the word wire |
| `set_acceleration` | body's `a` | primitive, alias | the given acceleration of a body without a mass, set before the run (A0.25) |
| `set_air_drag` | air_drag | primitive, alias | as the property air_drag |
| `set_axes` | axes | primitive, type | as the word axes |
| `set_beam_axis` | spin_beam's magnet axis | primitive, clause | a parameter of `born_rule`'s measurement (A14c.1) |
| `set_bench_what_if` | what_if | primitive, clause | a bend of a bench's law (A11.84) |
| `set_charge` | charge | primitive, body | as the property charge |
| `set_clock_register` | clock | primitive, method | as the word clock |
| `set_collisions` | collisions | primitive, law | as the word collisions |
| `set_color` | colour | presentation | A0.34 |
| `set_coulomb_exponent` | none | primitive, clause | the bend of A11.3 to 1/r^n (A11.18) |
| `set_descartes_least_count` | none | primitive, method | the least counts of "equal" in Descartes's rules (A4.16), a choice of the historical computation |
| `set_displacement_current` | none | primitive, clause | the bend of A11.33 that removes ε₀ ∂E/∂t |
| `set_drag` | drag | primitive, alias | as the property drag |
| `set_driving_force` | drive | buildable | as the word drive |
| `set_electrostatics` | electrostatics | primitive, alias | as the word electrostatics |
| `set_element_medium` | the medium of a table's element | primitive, record | a medium of the dataset (A11.78) filling a shape |
| `set_error_frame` | error_frame | primitive, method | as the word error_frame |
| `set_faraday` | none | primitive, clause | the bend of A11.33 that removes Faraday's law |
| `set_fictitious_forces` | frame's forces | primitive, clause | whether the frame's own forces, −m A, are counted (A2.20), a clause of the frame |
| `set_field_formulation` | field_formulation | primitive, idealization | as the word field_formulation |
| `set_field_on` | switch | primitive, clause | as the word switch |
| `set_field_speed` | grid_field's current | primitive, clause | the advection law's speed from now (A13a.1.1) |
| `set_force` | force | primitive, alias | as the word force |
| `set_force_pair` | pair | primitive, alias | as the word pair |
| `set_formulation` | formulation | primitive, method | as the word formulation |
| `set_frame` | frame | primitive, type | as the word frame |
| `set_friction` | friction | primitive, alias | as the word friction |
| `set_gas_arithmetic` | gas's arithmetic | primitive, method | binary64 or ranges for the gas's run (A12.27) |
| `set_gas_blast` | none | buildable | a point blast: jumps of the velocities of the discs nearest the centre at T (A12.105), each of the share of the energy |
| `set_gas_hole` | gas's hole | buildable | a clause of `box_walls`: an opening in a wall (A12.34) |
| `set_gas_piston` | gas's piston | buildable | a wall of the box that `follows` a function of time (A12.94) |
| `set_gas_snapshots` | gas's snapshots | presentation | how often the gas is drawn; the readings of A12.6 do not depend on it |
| `set_gas_wall` | gas's wall | primitive, clause | a wall's law, specular, thermal or speed-keeping (A12.17, A12.31) |
| `set_gas_walls` | gas's walls | primitive, clause | every wall's law at once, as set_gas_wall |
| `set_gravitation` | gravitation | primitive, alias | as the word gravitation |
| `set_gravity` | gravity | primitive, alias | as the word gravity |
| `set_gravity_at_light_speed` | gravity_at_light_speed | primitive, law | as the word gravity_at_light_speed |
| `set_heat_bath` | heat_bath | primitive, idealization | as the word heat_bath |
| `set_inductance_what_if` | none | primitive, clause | the bend of A11.22 that drops each ring's inductance (A11.32) |
| `set_induction` | none | primitive, clause | the bend that turns induction off (A11.32) |
| `set_inertial_frame` | none | primitive, type | the inertial frame the events are read in (A13.21), a frame of the kernel |
| `set_integrator` | integrator | primitive, method | as the word integrator |
| `set_iterations` | iterations | primitive, method | as the word iterations |
| `set_lagrangian_sign` | none | primitive, clause | the bend of A10.1 to L = T + U |
| `set_law_check` | the statement `laws` | primitive, method | a check of the run (A5.16, A5.22); it changes no motion |
| `set_leak` | none | primitive, law | a charge that leaks as exp(−k t) where A11.1 is bent (A11.18), a law of its own |
| `set_lenz_sign` | lenz_sign | primitive, clause | as the word lenz_sign |
| `set_lifetime` | lifetime | primitive, alias | as the property lifetime |
| `set_like_charges_attract` | none | primitive, clause | the bend of A11.81 |
| `set_lorentz_what_if` | none | primitive, clause | the bend of A11.6 that turns part of the magnetic force along v |
| `set_magnetism_between_charges` | charge_magnetism | primitive, alias | as the word charge_magnetism |
| `set_mass` | body's mass | primitive, body | the lowering of a jump of the mass before the run (A2.16) |
| `set_material` | none | primitive, record | a body's material from the dataset, for its bar speed of sound (A9.20) |
| `set_metric` | metric | primitive, type | as the word metric |
| `set_model_tolerance` | none | primitive, method | the share of Newton's model error past which a body is flagged (A13.13), a threshold of the check |
| `set_name` | none | presentation | A0.34 |
| `set_norm` | none | primitive, clause | the bend of A1.26 to another norm (A0.43) |
| `set_oblateness` | planet's oblateness | buildable | `law oblate_pull` of degree 2 (A5.46) in the planet's definition |
| `set_omega` | omega | primitive, body | as the property omega |
| `set_optics_what_if` | what_if | primitive, clause | as the word what_if |
| `set_orientation` | angle | primitive, body | as the property angle |
| `set_pair_angles` | spin_pairs's settings | primitive, clause | parameters of `born_rule`'s measurement (A14c.2) |
| `set_pair_model` | spin_pairs's model | primitive, clause | the singlet's law or a local model's (A14c.2), a choice of the law |
| `set_pair_restitution` | restitution between | primitive, clause | as the word restitution |
| `set_planet` | planet | buildable | as the word planet |
| `set_position` | body's x | primitive, body | the lowering of a jump of the place (K-7) |
| `set_position_correction` | position_correction | primitive, method | as the word position_correction |
| `set_quasi_static_tolerance` | none | primitive, method | the ratio l/(c T) past which a run is flagged (A11.26), a threshold of the check |
| `set_radius` | radius | primitive, body | as the property radius |
| `set_ray_direction` | ray's direction | primitive, body | the start of a ray's worldline |
| `set_ray_wavelengths` | ray's wavelengths | primitive, body | a property of the body of light |
| `set_relativity` | relativity | primitive, type | as the word relativity |
| `set_rest_age` | rest_age | primitive, clause | as the word rest_age |
| `set_restitution` | restitution | primitive, clause | as the word restitution |
| `set_solver` | solver | primitive, method | as the word solver |
| `set_speed_of_light` | speed_of_light | primitive, clause | as the word speed_of_light |
| `set_spin_algorithm` | spin_lattice's algorithm | primitive, method | Metropolis or another sampler (A12.64) |
| `set_spin_field` | spin_lattice's field | primitive, clause | a parameter of `ising` from a moment (A12.68) |
| `set_spin_temperature` | spin_lattice's temperature | primitive, clause | a parameter of the sampling from a moment (A12.68) |
| `set_step_size` | step | primitive, method | as the word step |
| `set_stokes_drag` | stokes_drag | primitive, alias | as the property stokes_drag |
| `set_superconducting` | none | primitive, idealization | a ring of zero resistance keeps its flux (A11.22) |
| `set_surface` | surface | primitive, record | as the property surface |
| `set_system_integrator` | system's integrator | primitive, method | the integrator of a system (A10.7) |
| `set_system_start` | system's start | primitive, clause | the start of the Euler–Lagrange law's state (A10.21) |
| `set_third_law` | third_law | primitive, clause | as the word third_law |
| `set_thrust_direction` | rocket's direction | buildable | a parameter of the rocket's `thrust` law, set by its definition |
| `set_thrust_turning` | rocket's thrust_turning | buildable | the thrust's direction as a function of time, in the rocket's definition |
| `set_torque` | torque | primitive, alias | as the word torque |
| `set_velocity` | body's v | primitive, body | the lowering of a jump of the velocity (K-7) |
| `set_warm_starting` | warm_starting | primitive, method | as the word warm_starting |
| `schedule_acceleration` | accelerate | primitive, alias | as the word accelerate |
| `schedule_field` | switch | primitive, clause | as the word switch |
| `schedule_force` | force with `from` | primitive, alias | as the word force |
| `schedule_force_pair` | pair with `from` | primitive, alias | as the word pair |

### P1.5 The ambiguous cases, decided

K-8. A state of counts is primitive in version 2. Ehrenfest's urns, Kac's ring and the Einstein solids hold a count
of balls, of marked sites or of quanta, changed by a random or a fixed rule on the scene's clock (A12.77, A12.78). A
definition of them would need a state of counts and a rule that steps it, and the kernel's state is bodies and fields.
A later version that adds a finite state with a stepping rule (a Markov chain, its transition a function of the
kernel) makes the three buildable from it. Recorded under the decision rule (item 94).

K-9. A spring's law is Tier 9. The construct table gives `spring` Tier 5, the earliest preset that calls `add_spring`
(`simulation/presets/tier5_phase.py`, the phase patch of A5.44; `tier6.py` calls it too). Hooke's law is A9.1 in
`physics/assumptions/tier9.py`, and `physics/oscillation` declares `TIER = (9, "")`. By K-4 a definition needs the
latest tier of what it uses, so `spring` needs Tier 9, and the two presets of Tiers 5 and 6 that use springs stand on
Tier 9 by the language's rule.

This is a forward use of a later tier's law (CLAUDE.md rule 3). Section P6 asks the owner whether those presets move, or
whether the spring's law enters at Tier 5 by a logged re-opening.

K-10. A law stated by its own word stays a construct of the table (an alias, K-3), and the `law` statement is its
second spelling. A program may write `gravitation on` or `law gravitation among every body with mass`; the printer
writes the construct's word (K5 of part 2a), so a program round-trips to one text.

K-11. The planet, the static body and the rigid body are buildable, and each needs an engine call of its own for its
expansion's run: a fixed body with a G M that pulls the members of its law (the planet's `fixed_background` with
`point_pull`) has no Scene call outside `set_planet`, and Tier 4's elastic discs have no wall to meet outside the
gas (`box_walls`). Section 5's rows BK8 and BK9 make these calls, each a logged re-opening of its tier (CLAUDE.md rule
5). Until a definition's expansion runs and its intrinsic's test passes (K-21), the construct stays a row of the
construct table with its version 1 lowering (K-23).

K-12. The laws of the calculators (section 2.9: the hydrogen levels, the polytrope, the running coupling) are
primitive laws of the law table read as functions. The kernel holds them as laws whose place is none: they act on
no body and give a value of their arguments. A law that a later stop derives from another (the Balmer series from the
Bohr levels) becomes a prelude function with its intrinsic test.

### P1.6 The counts

| Set | Primitive | Buildable | Presentation | All |
|---|---|---|---|---|
| the words of section 2.8 | 62 | 60 | 0 | 122 |
| the properties of `body` | 15 | 0 | 1 | 16 |
| the Scene's calls (`add_*`, `set_*`, `schedule_*`) | 113 | 62 | 3 | 178 |

Among the 62 primitive words of section 2.8, 17 are laws, 13 clauses, 12 aliases, 9 methods, 6 types, 3
idealizations and 2 bodies (the body and the ray of light). The kernel items under them, counted by the tables of
K-4 once BK1 and its successors write them, are fewer than the words, since several words spell one item.

## P2. The prelude and the definition form

The prelude is the library of buildable constructs, written in the language from the kernel. A program may define
compounds of its own in the same form. A definition is a template with typed slots: a use matches its form as a
construct of the table does (section 2.8), and the use is replaced by the definition's body with each slot's value in
place. The form is total (S47 holds of it, K-19): it has a bounded repetition and a guard on a slot's value known
before the run, and no recursion.

### P2.1 The grammar

The grammar extends section 2.2 in the EBNF of section 2.1. The keywords new in version 2 are `define`, `slot`,
`default`, `when`, `repeat`, `law`, `ideal`, `jump` and `prelude` (rule L9 reserves them, D3); `as` is version 1's.
The words `is`, `or` and `every` are names the grammar expects at their places, left unreserved (section 2.1's single
quotes).

```ebnf
file          = version ( scene_file | part_file | prelude_file ) EOF ;
prelude_file  = "prelude" STRING NEWLINE { definition } ;
statement     = ... | definition | law_stmt | ideal_stmt | jump ;      (* section 2.2's list, with four more *)

definition    = "define" NAME STRING NEWLINE INDENT { slot } "as" NEWLINE def_block DEDENT ;
slot          = "slot" NAME ":" slot_type [ "default" expr "by" ASSUMPTION STRING ] NEWLINE ;
slot_type     = NAME { NAME | UNIT } ;                       (* the type text of I6: quantity N/m, ref body 'or' place *)
def_block     = INDENT def_stmt { def_stmt } DEDENT ;
def_stmt      = statement | repeat | when ;
repeat        = "repeat" NAME "in" expr "to" expr NEWLINE def_block ;
when          = "when" NAME [ 'is' ( NAME | INTEGER ) ] NEWLINE def_block ;

law_stmt      = "law" NAME decl_name place [ "=" expr ] [ "from" expr [ "to" expr ] ] NEWLINE [ block ] ;
decl_name     = NAME { "." NAME } [ index ] ;                (* a member of a use's name, K-18 *)
index         = "[" expr "]" ;                               (* inside a definition: a repeat's name, or an expression of it *)
place         = "on" targets | "between" target "and" target | "among" targets
              | "from" target "on" targets ;
targets       = 'every' NAME [ "with" NAME ] | target { "," target } ;
target        = decl_name | STRING ;
ideal_stmt    = "ideal" NAME target NEWLINE ;
jump          = "jump" NAME reading_tail "=" expr "at" expr NEWLINE ;
```

K-13. A definition stands at the top level of a prelude file, a part or a scene file. One inside a block is refused
(E225). Its NAME is the construct's word. Its STRING is the form, in the notation of section 2.8 (`"spring <name>
between <first> and <second>"`), parsed by the matcher of B17 into words and holes (E226 where the form does not parse).

Each hole names a slot. A slot not named by a hole is a property of the use's block. The lexer is unchanged: a form is a
string, as the construct table writes its forms (I6).

```
define tether "tether <name> between <first> and <second>"
  slot name: name law
  slot first: ref body
  slot second: ref body
  slot stiffness: quantity N/m
  as
    law hooke name between first and second
      stiffness stiffness
```

accepted. Refused, a definition inside a body's block:

```
...
body Ball
  define tether "tether <name>"
```

```
ball.scene:4:3-8: error E225: a definition stands at the top level of its file.
  help: move define tether to the start of a line, outside every block.
```

### P2.2 The slots

K-14. A slot has a name, a type and an optional default. The type is a type of S10 written as I6's type text:
`quantity N/m`, `vector m`, `count`, `switch`, `word: earth moon jupiter`, `ref body`, `ref body or place`, `name
spring`, `record kg`, `function of time to vector m`, `shape`. A slot's type is monomorphic: `quantity any` is refused
in a definition (E428), so a definition's body is checked once at its own types (K-16).

K-15. A default is an expression of the slot's type (E427), followed by `by` and the assumption that licenses it and
the sentence of its default record (S35): `default 0 by A5.46 "the pull of a sphere, degree 0"`. The expression may
use the slots written before it, so a spring's rest length defaults to the distance between its two ends at the start.
A slot with no default and no value at a use is refused at the use (E605, with the slot's name and type). A use
writes a slot's value by the hole's place in the phrase or by a property of the block, as a construct of the table
takes its slots.

### P2.3 Typing and the tier

K-16. A definition is checked twice. At its own place, its body is checked with each slot at its declared type: the
names (S2 to S8), the types (S10 to S18) and the counts (S50 to S56), the scene's axis count held as a variable n
that only the vector slots fix. A fault found here is the definition's, reported at the definition's line. At each
use, the use's slot values are checked against the slot types (E401 at the value, as S18), and the expanded statements
are checked again by the ordinary passes (S1), which find the faults that depend on values: a range that holds zero
under a division (E406), a tier above the stated one (E502), a value the Scene refuses (E801). By the first check, a
definition that passes cannot give a fault of type, name or dimension at any use whose slots pass theirs: the types
of the expansion are fixed by the slot types, since every type in the body is synthesised bottom-up from its leaves
(S10) and the leaves are slot values of declared types or constants.

K-17. A use needs the latest tier of the kernel items its expansion holds, by the ladder's order (`physics/tiers.py`,
`position`). The tier depends on the slot values where a `when` chooses on them: a planet with `oblateness 2` needs
Tier 5 (A5.46), one with `oblateness 0` Tier 0 (A5.27). The manual lists the tier of a definition with every optional
slot left out, and beside each slot the tier its value can raise the use to. The construct table's tier column for a
prelude word is read from this list, so the estimate of section 2.8 is replaced by a computed tier (K-9).

### P2.4 The expansion

K-18. The expansion runs after W1 and before the checker's passes of S1, in five steps:

1. W1 expands the includes and the sweeps, so each member of a family is one program.
2. Each construct whose word is a definition's is matched against the definition's form (B17's matcher), its holes
   bound to slots, its block's properties to the other slots (E222 for a property the definition lacks).
3. Each slot value is evaluated by the engine's arithmetic (S19), so a count used by `repeat` and a word used by
   `when` are known.
4. The use is replaced by the definition's body. Each slot's name stands for its value, with the value's cause (I2)
   kept: a spring's stiffness written `40 N/m` at the use keeps the cause `40 N/m` in the expanded `law hooke`. A
   `repeat i in A to B` gives its block B − A + 1 times, i bound to A, A + 1, ..., B, each an exact count. A `when S`
   block stands where the slot S is given, and `when S is W` where S holds the word W. Otherwise it is left out.

   A `{S}` in a string stands for the slot's word, so `dataset PLANETS "{which} G M"` reads the record of the planet
   named. An index `[i]` or `[i - 1]` in a name is an exact count after this step, so a reading tail holds an integer
   index as G14 asks.
5. A use inside the body is expanded in turn, by steps 2 to 4. The definitions' graph has no cycle (K-19), so the
   expansion ends.

The names a body declares are members of the use's name. A gas named `Air` declares the bodies `Air[1]` to `Air[400]`
and the law `Air.walls`. A reading `Air[3].v` or `Air.walls.pressure` reaches them by the reading tail of G14. Where a
law's place names a compound, the name stands for the compound's bodies: `among Air` is among `Air[1]` to `Air[400]`. A
body declares no name outside its use's members (E312), so two uses never collide and a definition captures no name of
the program. The printer prints the use (K5), and `world.py lower --expand` prints the expansion.

K-19. Recursion is refused. The definitions of a program, its parts and the prelude form a graph, an edge from D to E
where D's body uses E. A cycle is refused at the definitions' load, each definition of the cycle named (E311). The
expansion is finite: its depth is at most the count of definitions, and each step multiplies the statements by at most
the body's size times the product of its repeats' counts.

The product of the counts of nested repeats in one expansion is at most 100 000 (E737; `add_gas` holds at most 20 000
discs, A12.23), and a repeat's ends must be counts known at step 3 (E738). With S47, every program of version 2 lowers
to a finite list of calls in a bounded number of steps. A recursive definition with a decreasing count would also be
total, and it adds nothing the bounded repeat lacks for the constructs of section P1.3 (a chain is a repeat over its
links). A later version may add it where a construct needs it.

### P2.5 Spans

K-20. An error inside an expansion has the use's span as its primary span, and each definition's line on the path
from the use to the fault as a secondary span, outermost first, as an include's error carries the include (W1).

```
rope.scene:6:1-10: error E406: the expansion of chain divides by count - 1, whose range, 0 to 0, holds zero.
  6 | chain Rope
    | ---------- this use of chain
  next/prelude/tier09.scene:22:9-46: in the expansion of chain, this division
  help: give the chain a count of 2 or more.
```

A fault two definitions deep (a use of `chain`, whose body uses `spring`, whose body holds the fault) carries two
secondary lines, the chain's use of the spring and then the spring's line.

A fault of the prelude found at its own check (K-16) is a fault of the compiler (E901), and the conformance test
(BK7) loads the prelude and refuses a merge that breaks it.

### P2.6 Intrinsics

K-21. An intrinsic is the lowering of a use of a definition to one or more Scene calls of its own, in place of the
lowering of its expansion. The compiler lowers a use by an intrinsic only where the intrinsic's row in
`next/tables/intrinsics.toml` names a test, and the test passes: on each probe program of the row, the run lowered by
the intrinsic and the run lowered by the expansion agree on each reading the row lists. Two readings agree when:

- both are proven ranges, and the ranges overlap (W8);
- both are statistics (A12.6), and they lie within 3 of their combined standard uncertainties (A12.7);
- either is estimated (A5.6), and they agree as estimates, each with its estimate's width, the record labelling the
  verdict "estimated".

An intrinsic is exact where its calls equal, argument for argument and bit for bit, the calls the expansion lowers to.
Its test then compares the two forms (I5) and needs no run.

K-22. The intrinsic's test is a function of `tests/language/test_intrinsics.py`, named
`test_<definition>_lowers_as_<call>` for an exact intrinsic and `test_<definition>_agrees_with_<call>` for one
compared by runs; `<call>` is the first Scene call of the intrinsic. The row names it
(`test = "tests/language/test_intrinsics.py::test_spring_lowers_as_add_spring"`), and the tables' loader refuses a row
whose test is not a function of that module (E902). The probes are programs in
`tests/language/intrinsics/<definition>/`, at least one with each slot at its default, one with each optional slot
given, and one at each end of each slot's stated range where the slot has one. A run longer than a minute runs
detached through `tools/queue_run.py`, as every long run.

```toml
[[intrinsic]]
definition = "spring"
calls = [ { method = "add_spring", args = { name = "name", first_id = "first", second_id = "second",
            stiffness = "stiffness", rest_length = "rest_length" } } ]
kind = "exact"
test = "tests/language/test_intrinsics.py::test_spring_lowers_as_add_spring"
readings = []
since = 2
```

K-23. A construct of version 1 that becomes a prelude definition keeps its version 1 lowering as its intrinsic, the
row's call templates (I6) taken over verbatim, so a program written in version 1 lowers to the same calls under the
version 2 compiler. The word stays a row of the construct table until its definition's expansion runs and the
intrinsic's test passes. Only then does the row's `kernel` field name the definition (K-4). Where the test fails, the
two runs disagree, and one of them is wrong: the finding is reported with both runs, and the word stays a row until it
is resolved.

K-24. The parity of Tiers 0 and 1 stays bit for bit. Every construct the corpus of Tiers 0 and 1 uses that becomes a
definition (`planet`, `path`, `static` where it appears) is lowered by its intrinsic, which by K-23 emits the version 1
calls. The gate of M12 runs the parity with the intrinsics on and gives "equal" as before. The run of the expansion is
compared by the agreement test alone, and the gate runs the intrinsics. A sprint that adds a definition for a word the
corpus of Tiers 0 and 1 uses runs `tools/language_parity.py --tier 0` and `--tier 1` before its merge (BK7).

K-25. The record of a run names, for each use lowered by an intrinsic, the intrinsic and its test (I1's `calls` carry
the use's span and the field `intrinsic`), so a reader sees which compounds ran as engine calls and which test
licenses each.

### P2.7 Why a definition and an intrinsic both

A definition states what a compound is: a spring is Hooke's law between two bodies with the spring's mass left out
(A9.1, A9.2). An intrinsic runs it fast: a gas of 400 discs runs by the engine's event-driven hard discs (A12.4) at the
cost of the collisions it meets, while its expansion, 400 bodies under Tier 4's collisions resolved at each step's end
(A4.9), tries every pair each step (A7.2), 79 800 pairs. The agreement test is the bridge between the two: the
definition is the meaning, the intrinsic is a faster run of it, and the test is the evidence that the two agree within
their ranges. A compiler's intrinsic stands to its library definition the same way (the C standard's `memcpy`, which a
compiler may replace by inline code with the same effect: ISO/IEC 9899:2018, section 5.1.2.3, the "as if" rule).

### P2.8 The prelude's text

The prelude stands in `next/prelude/`, one file a tier (`tier00.scene`, `tier09.scene`), each definition in the file of
its tier (K-17), and each file pinned in `worlds/scene.lock` (D20), so a change to the prelude changes no program
unseen. Three definitions follow in full. The rest follow the definitions of section P1.3.

The spring (Tier 9, A9.1 and A9.2):

```
language 2
prelude "Tier 9: springs, chains and drives"

define spring "spring <name> between <first> and <second>"
  slot name: name law
  slot first: ref body
  slot second: ref body or place
  slot stiffness: quantity N/m
  slot rest_length: quantity m default distance(first, second) by A9.17 "the spring rests at the length it starts with"
  slot cubic: quantity N/m^3
  slot meets: switch default off by A9.13 "the two bodies pass through each other"
  as
    law hooke name between first and second
      stiffness stiffness
      rest_length rest_length
      when cubic
        cubic cubic
      when meets is on
        sticks_on_meeting on
    ideal massless_spring name
```

`distance(first, second)` is the kernel's function of two places, or of a body's place at 0 s, measured by the scene's
metric (A1.3, A1.26). `ideal massless_spring` names its limit, Tier 9's chain (A9.32), whose push crosses it at
a√(k/m), and its exclusion: a scene with `relativity on` refuses it (A13.15). The intrinsic is exact (K-21):
`law hooke` lowers to `add_spring`, and the idealization adds no call.

The planet (Tier 0 with a still sphere; Tier 5 with its oblateness):

```
language 2
prelude "Tier 0: the ground every tier stands on"

define planet "planet <which>"
  slot which: word: earth moon jupiter
  slot centred: switch default off by A5.27 "the planet's centre lies straight below the origin, and y is the height above its surface"
  slot turning: switch default off by A5.27 "a still planet; the turning left out is bounded beside every run"
  slot latitude: quantity rad
  slot oblateness: count default 0 by A5.46 "the pull of a sphere, degree 0"
  as
    body which
      gm dataset PLANETS "{which} G M"
      radius dataset PLANETS "{which} mean radius"
      when centred is off
        x down(dataset PLANETS "{which} mean radius")
    ideal fixed_background which
    law point_pull which.pull from which on every body with mass
      outside which.radius
    when oblateness is 2
      law oblate_pull which.j2 from which on every body with mass
        j2 dataset PLANETS "{which} J2"
        reference_radius dataset PLANETS "{which} equatorial radius"
    when turning is on
      law sidereal_turn which.turn on which
        rate dataset PLANETS "{which} sidereal rate"
        latitude latitude
    when turning is off
      ideal still_planet which
```

`point_pull`, `fixed_background` and `still_planet` carry Tier 0, the planet's exemption of S31 (A5.27: the planet's
pull is the ground every tier stands on); `oblate_pull` carries Tier 5 (A5.46). `down(R)` is the vector of length R
along −y in the scene's axes, along the line's own axis on a line (A1.10). The dataset `PLANETS` is the table of
`physics/gravitation/units.py` (`PLANETS`, `SIDEREAL_RATES`, J2 and a_E of the IERS Conventions 2010, Table 1.1) written
as records with their σ. Build row BK6 writes it. `point_pull` acts outside the radius alone (A5.47: Principia I,
Propositions 70 to 73) and refuses a body that may lie inside. `ideal fixed_background` holds the planet still against
every pull on it, the limit of a planet of infinite mass. Its record gives the share left out, m/M for each body, 1.7 ×
10⁻²⁵ for a 1 kg ball on the Earth (M = 5.972 × 10²⁴ kg). `ideal still_planet` carries the turning's model error that
`set_planet` carries today (A5.27, `turning_model_error`). The intrinsic is `set_planet(which, turning, latitude,
centred)` with `set_oblateness(2)` where the oblateness is 2, the version 1 lowering of the word (K-23). It is compared
by runs (K-21), since the expansion's run steps a pull from a fixed body and the call's run steps the planet's field
with its closed form beside it (A5.28).

The gas (Tier 12, A12.3, A12.23, A12.33):

```
language 2
prelude "Tier 12: matter in bulk"

define gas "gas <name>"
  slot name: name gas
  slot count: count
  slot size: vector m
  slot low: vector m default zero by A12.33 "the box's corner at the origin"
  slot temperature: quantity K
  slot mass: quantity kg
  slot diameter: quantity m
  slot seed: count
  slot start: word: maxwellian one_speed default maxwellian by A12.23 "speeds drawn from Maxwell's distribution, scaled to the temperature exactly"
  slot walls: word: specular thermal speed_keeping default specular by A12.3 "smooth walls that keep each disc's speed"
  as
    law box_walls name.walls on name
      low low
      size size
      kind walls
    repeat i in 1 to count
      body name[i]
        mass mass
        radius diameter / 2
        x low + draw(non_overlapping(size, diameter / 2, count), seed, i)
        v draw(velocity_shape(start), seed, i)
    when start is maxwellian
      repeat i in 1 to count
        jump name[i].v = energy_scale(name, temperature) * name[i].v at 0 s
    law hard_discs name.meetings among name
```

`draw(D, seed, i)` is the i-th draw of the distribution D from the stream of `seed`: the kernel's one source of chance,
a function of its three arguments, so a program and its seed fix every draw (A12.18, A12.67). Its streams are the
engine's (`random.Random(f"{seed} velocities")` and the places' stream in `simulation/gases.py`), so the expansion and
the intrinsic start from the same discs. `energy_scale(name, T)` is the factor √(N d k_B T / Σ m v·v) that makes the
drawn kinetic energy equal N d k_B T / 2 exactly, d the axes and N the count (A12.1), as `SceneGas.build` scales it.
`law hard_discs` is the elastic meeting of smooth discs along their line of centres (A4.5, A4.6, A12.3), and `law
box_walls` the box the centres reach (A12.33), with a wall's law by its kind (A12.17, A12.31). A seed has no default
(E605): a program that draws states its seed (S36, A12.67). The intrinsic is `add_gas` with the slots by name. It is
compared by runs, on 50 discs over 20 mean free times, by the temperature (proven from the energy, A12.1), the pressure
on each wall (a statistic, A12.2, A12.6) and the χ² of the speed histogram against Maxwell's (A12.8), each agreeing by
K-21.

## P3. The defaults explored

### P3.1 The runs

Each number below comes from a run of the engine on `language/design` at `9ffa8b65`, built through the Scene's public
calls, or from a closed form where the number is the closed form's; each is labelled. Three runs:

- The drop. A 1 kg body let go from rest 20 m above the Earth's surface (`set_planet("earth")`, two axes, the body
  at (0, 20) m), watched to y = 0 m. The calculator gives 2.01823 s ± 2.4 µs (`BALL_DROP`'s explainer: the exact
  radial fall from R + h takes 2.0182290 s).
- The orbit. A 1 kg body about the centred Earth (`set_planet("earth", centred=True)`), started at r₀ = 7 000 km with
  the circular speed √(G M/r₀) = 7 546.05 m/s, G M = 3.986004418 × 10¹⁴ m³/s², stopped after one period T = 2π √(r₀³/G
  M) = 5 828.517 s. The reading is the distance from the centre at the stop less r₀.
- The universe. The age and the cosmic time at a redshift, from `physics.cosmology.expansion` with Planck 2018's H₀ =
  67.36 km/s/Mpc and Ω_m = 0.3153 (Table 2, TT,TE,EE+lowE+lensing; `simulation/datasets/cosmology.py`), Ω_Λ = 1 − Ω_m
  − Ω_r, and Ω_r either 0 or 9.22 × 10⁻⁵, the photons at T = 2.7255 K (D. J. Fixsen, "The temperature of the cosmic
  microwave background", ApJ 707, 916, 2009: Ω_γ h² = 2.473 × 10⁻⁵) with three neutrinos, N_eff = 3.046 (Ω_r = Ω_γ (1
  + 0.2271 N_eff)). The radiation density is computed from these two figures and is an estimate; Planck's own Ω_r is a
  derived figure the dataset does not hold.

The drop's landing, each event's window (the stretch of time the landing surely lies in) and the time the run took:

| Integrator | Step | Window | Width over the calculator's | Run |
|---|---|---|---|---|
| explicit euler | 0.01 s | 2.02 s ± 0.011 s | 4 600 | 0.29 s |
| explicit euler | 1 ms | 2.019 s ± 1.1 ms | 460 | 2.85 s |
| explicit euler | 0.1 ms | noticed at 2.0183 s | | 28.3 s |
| velocity verlet | 0.01 s | 2.015 s ± 5.1 ms | 2 100 | 3.44 s |
| velocity verlet | 1 ms | noticed at 2.019 s | | 36.8 s |
| velocity verlet | 0.1 ms | noticed at 2.0183 s | | 454 s |

Every window holds the calculator's 2.01823 s, so every event is validated (A0.30): the declared error (A0.16) keeps
each range true at every step size. The step sets the width. At the Scene's default of 0.01 s the landing is known to
22 ms, 4 600 times the calculator's 4.8 µs; at 1 ms, to 2.2 ms.

The orbit, the distance from the centre after one period less r₀:

| Integrator | Step 10 s | Step 1 s |
|---|---|---|
| explicit euler | +912.5 km (13 % of r₀) | +94.3 km (1.35 %) |
| symplectic euler | −47.7 m | −1.95 m |
| velocity verlet | +0.24 mm | +0.31 µm |

Explicit Euler's orbit spirals outward, by a share that falls as the step (13 % at 10 s, 1.35 % at 1 s), the first order
of its truncation. The two symplectic rules keep the orbit's size (A5.5). The scene's World ranges carry the truncation
as an estimate for each (A5.6). The nominal figures above are the runs' centres.

The universe, with Ω_r = 0 and with Ω_r = 9.22 × 10⁻⁵:

| Reading | Ω_r = 0 | Ω_r = 9.22 × 10⁻⁵ | Change |
|---|---|---|---|
| age now | 13.8007 Gyr | 13.7963 Gyr | −4.4 Myr, −0.03 % |
| cosmic time at z = 1089.92 (Planck's z_*, the last scattering) | 478.3 kyr | 371.2 kyr | −22 % |
| cosmic time at z = 3400 (near matter and radiation's equality) | 86.9 kyr | 51.0 kyr | −41 % |

Planck 2018's age is 13.797 ± 0.023 Gyr (the dataset's record), and both runs lie within 1σ of it. The two models
differ by a share (Ω_r/Ω_m)(1 + z) of the matter's density, 2.9 × 10⁻⁴ (1 + z): 0.3 at z = 1090, 1.0 at z = 3400.

### P3.2 The defaults of S36

| Default | Alternatives | What each changes, with a number | Assumption | Stays? |
|---|---|---|---|---|
| tier: the tier needed | a tier stated; a stated tier below the needed one, refused (E502) | none of the run: the tier refuses constructs, and a program at the tier it needs runs as at any later tier | S30, K-17 | stays; coverings extend it (section P4) |
| axes: N from the vectors, 1 with none | a stated count; 4 by the bend of A1.14 | a stated count equal to N changes nothing; a scene of two axes reads a scalar as the place along x (S18) | A1.2, A1.14 | stays |
| step: 0.01 s | any step surely above zero (A0.35); 1 ms, 0.1 ms | the drop's landing window: ± 11 ms at 0.01 s, ± 1.1 ms at 1 ms; the orbit by explicit Euler: 13 % at 10 s, 1.35 % at 1 s | A0.15, A0.16, A5.6 | changes (K-26) |
| integrator: explicit euler | symplectic euler, velocity verlet (Tier 5, A5.7) | the orbit: +912 km, −48 m and +0.24 mm after one period at 10 s; the drop at 0.01 s: ± 11 ms and ± 5.1 ms, at twelve times the run's cost | A0.16, A5.5, A5.7 | changes from Tier 5 (K-27) |
| metric: euclidean | manhattan, chebyshev (the bend of A1.26) | the length of (3, 4) m: 5 m, 7 m, 4 m | A1.3, A1.26 | stays: Euclid's norm is our space's; the others are worlds of the bend |
| collisions: none | elastic, stick (Tier 4), contact (Tier 7) | two bodies with radii on a head-on course pass through each other (A4.12), or meet | A4.8, A4.12 | stays, with the default record naming each pair of bodies with radii that the run lets pass (K-28) |
| restitution: 1 | a number in [0, 1]; above 1 by the bend of A7.6; a law of the impact speed (A7.23) | a ball dropped onto a floor from 1 m rises to e² × 1 m: 1 m at e = 1, 0.56 m at e = 0.75 (closed form) | A7.6, A7.14 | changes under contact (K-29) |
| gravitation: off | on (A5.1, Tier 5) | two 1 kg bodies 1 m apart pull each other with G m²/r² = 6.674 × 10⁻¹¹ N, and in 10 s from rest each moves 3.3 × 10⁻⁹ m toward the other (closed form, G = 6.674 30(15) × 10⁻¹¹ m³ kg⁻¹ s⁻², CODATA 2018) | A5.1, A5.3 | stays, with the pull left out in the record (K-28) |
| planet: none | earth, moon, jupiter | a 1 kg body with no planet stays at rest; on the Earth it falls 20 m in 2.018 s | A5.27 | stays: the ground is a fact of the world the program states, and the owner's rule asks for the planet's real pull, stated |
| relativity: off | on (A13.19) | a speed of 0.1 c gives γ − 1 = 0.005 03; a muon at 0.998 c has γ = 15.8 and lives 15.8 times longer in the ground's frame (closed form) | A13.13, A13.19 | stays, with Newton's model error in the record (K-28) |
| electrostatics: on | off, a what-if (A11.18) | two charges of 1 µC 1 m apart push with k q²/r² = 8.99 × 10⁻³ N; off, with none | A11.3 | stays: Coulomb's law is our universe's |
| a body's x, v: zero | a stated place and velocity | the body starts at the origin, at rest | the program's choice of origin and rest, reported | stays |
| a body's a, without a mass: zero | a stated acceleration | the body moves at its starting velocity | the program's choice, reported | stays |
| an annotation: the `Preset`'s default; the view from N | a stated annotation | the drawing; no reading | D11 | stays |

### P3.3 The defaults of the Scene's calls

The Scene's building calls and its four watches carry 184 defaults (`inspect.signature`, read on 2026-12-01): 118
are `None`, `()` or `False`, and 66 are a word or a number. They fall in three classes.

An absent part. Most of the 118 leave a part out of the construct: a second body (`second_id`, `anchor`,
`anchor_second` of the springs, dashpots and joints), a colour (A0.34), an axis that defaults to the scene's own (the
watches, `add_loop`, `add_ring`, `add_bar_on_rails`, `add_copper_tube`), an optional part (`orbiters`, `load`,
`carried_by`, `stored`, `drift`, `field`, `period`, `start`, `direction`, `capacitance`, `charge`, `delay`, `width`,
`angular_frequency`, `until`, `at`), or a form of the construct (a body's `mass`, `gm` and `radius`, a mirror's
`radius` for a flat one). In the language each is an optional slot whose absence is the construct's other form, and
no default record is written for it. They stay.

A value the call computes. Some of the 118 stand for a value the call derives from the scene: a spring's or a joint's
length from the distance between its ends now (`rest_length`, `length`). An orientation or a turning rate of zero. A
system's step from the scene's (`dt`). The drag's area and length from the body's radius (`set_air_drag`).

A grid's step from its Courant bound (`add_flow`'s `dt`). A counted system's tick (`tick_time`). Each stays, and each
writes a default record with the value it computed, as K-15 makes the slot's default expression. The others of the 118
choose a model or a matter, and stand in the table below.

A word or a number that is a choice of the model. Each is listed below with its alternatives and whether it stays.

| Call, default | Alternatives | What it changes | Assumption | Stays? |
|---|---|---|---|---|
| eight calls, `seed=1` (`add_brownian_grains`, `add_einstein_pairs`, `add_einstein_solids`, `add_heat_engine`, `add_kac_ring`, `add_spin_lattice`, `add_szilard_engine`, `add_urns`) | any count | every draw of the run; two programs that leave the seed out draw the same stream, so their statistics are one sample | A12.18, A12.67 | changes: no default (K-30) |
| `add_universe`, `Omega_r=0.0` | the radiation's density, 9.22 × 10⁻⁵ | the time at the last scattering by 22 %, at z = 3400 by 41 %; the age by 0.03 % (section P3.1) | A18.1 | changes (K-31) |
| `add_universe`, `start_redshift=0.0` | any z ≥ 0 | where the scene's clock starts | A18.1 | stays |
| `set_planet`, `turning=False` | True, at a latitude | a 20 m drop at latitude 45° lands 1.39 mm east of the plumb line, ⅓ ω g t³ cos λ with ω = 7.292115 × 10⁻⁵ rad/s, g = 9.82022 m/s², t = 2.01823 s (closed form, the eastward deflection of a falling body; J. R. Taylor, *Classical Mechanics*, 2005, chapter 9) | A5.27, A5.30 | stays: its model error stands beside every run on a still planet (A5.27) |
| `set_planet`, `centred=False` | True | where the origin stands: on the ground, or at the centre | A5.27 | stays |
| `add_pulley`, `wheel_mass=None` (a massless wheel) | a wheel's mass | an Atwood machine of 2 kg and 1 kg accelerates at (m₁ − m₂) g/(m₁ + m₂ + I/r²): 3.27 m/s² with a massless wheel, 2.80 m/s² with a uniform disc wheel of 1 kg (I/r² = 0.5 kg; closed form, g = 9.81 m/s²) | A8.27, A8.28 | stays, as `ideal massless_wheel`, its record giving the share I/(r² (m₁ + m₂)) it leaves out |
| `add_spring`, `cubic=None` | a cubic term in N/m³ | Hooke's law at every stretch, the small-amplitude limit (A9.23) | A9.1, A9.23 | stays |
| `add_spring`, `add_chain`, `meets=False` | True | the two bodies pass through each other, or stick (A9.13) | A9.13 | stays |
| `add_contact_spring`, `law='hooke'` | `hertz`, with a modulus | the force grows as the overlap δ, or as δ^(3/2) for elastic spheres | A9.12 | stays, with the idealization named |
| `add_chain`, `ends='free'`; `add_string`, `ends=('fixed', 'fixed')` | fixed, free, joined (A9.10) | the modes: a string fixed at both ends has λₙ = 2L/n | A9.10 | stays |
| `add_string`, `courant=1.0` | any S at most 1 (A9.9) | at S = 1 the scheme is exact on its nodes on a line (A11.37); below 1 it disperses | A9.9, A11.37 | stays |
| `add_field_grid`, `courant=0.5` | up to 1/√d in d axes (A11.36) | the phase error per cell of the dispersion relation (A11.38), carried in the record | A11.36, A11.38 | stays |
| `add_field_grid`, `boundary='periodic'` | conducting, absorbing (A11.41) | a pulse that leaves one edge enters at the other; a conducting edge reflects it; an absorbing one takes it | A11.41 | asked of the owner (section P6) |
| `add_field_grid`, `layer=12`, `loss=0.5`, `matched_layer=True` | other depths and losses | the absorbing edge's reflection, measured by `readings.layer_reflection` | A11.41 | stays, with the reflection in the record |
| `add_field_grid`, `polarization='in plane'` | out of plane | which field components a flat grid holds (A11.42) | A11.42 | stays |
| `add_gas`, `start='maxwellian'` | `one speed` | the start: Maxwell's distribution scaled to T exactly, or every disc at one speed, which relaxes to Maxwell's in about five collisions a disc | A12.9, A12.23 | stays |
| `add_gas`, `walls_kind='specular'` | thermal, speed-keeping (A12.17, A12.31) | smooth walls keep each disc's speed; a thermal wall re-emits at its temperature | A12.3, A12.17 | stays |
| `add_gas`, `arithmetic='binary64'` | ranges (A12.27) | the readings are labelled statistical past the horizon of proof, or proven up to the first undecided event (A12.5) | A12.27 | stays |
| `add_heat_engine`, `count=400`, `axes=1`; `add_brownian_grains`, `axes=2`; `add_spin_lattice`, `axes=2`; `add_optical_table`, `axes=2` | the scene's axes | a construct's axes may differ from the scene's | A1.14 | changes: the scene's axes (K-32) |
| `add_spin_lattice`, `algorithm='metropolis'`, `start='random'`, `settle=200` | heat bath, an ordered start, other settling | the sweeps thrown away before the readings average | A12.64 | stays, with the settling in the record |
| `add_ghz_triples`, `add_spin_beam`, `add_spin_pairs`, `batch=100` | any count | how many draws a step takes; the draws themselves are the seed's | A14c.3 | stays |
| `add_ghz_triples`, `model='ghz'`; `add_spin_pairs`, `model='singlet'` | `local` (A14c.4) | quantum mechanics, or a local model of hidden variables | A14c.2, A14c.4 | stays: quantum mechanics is our universe's |
| `add_spin_beam`, `state='unpolarised'` | a polarised state | the beam's starting state | A14c.1 | stays |
| `add_flow`, `kind='taylor_green'`, `n=32`, the lid at 1 m/s when `lid=None` | `cavity`; another n; another lid speed | the flow itself, and the grid's truncation (A13a.5.6, Richardson's estimate from two grids) | A13a.2.1 | the kind changes: no default, since a flow's kind is the flow (K-30); n stays, with its truncation in the record |
| `add_field`, `scheme='crank_nicolson'` | explicit (r ≤ ½, A13a.0.3) | Crank and Nicolson's scheme is stable at every diffusion number (A13a.0.4) | A13a.0.4 | stays |
| `add_hot_road`, `layers=8` | any count | the graded air is cut into 8 layers of one index each, a staircase model of the gradient | A11.80 | stays, with the staircase's model error measured by a run at 16 layers and written in the record |
| `add_newtons_rings`, `count=6`; `add_section`, `value=0.0`, `upward=True`, `coordinate=0`; `add_phase_cloud`, `coordinate=0` | other values | which rings or which crossings are read | A10.14, A11.85 | stays |
| `add_beam`, `add_ray`, `wavelengths` = the sodium D line, 589.3 nm | any lines | the colour the rays carry, and with it each index (A11.62) | A11.62 | stays, a record with its range |
| `add_beam`, `add_ray`, `split=False` | True | a ray refracts alone, or splits by Fresnel's weights (A11.59) | A11.59 | stays |
| `add_lens`, `add_prism`, `add_slab`, `medium_='N-BK7'`; `add_drop`, `add_charge`, `medium_='water'`; `add_optical_table`, `ambient='air'`; `add_film_wedge`, `add_coating`, `incident='air'`, `substrate='air'`; `add_newtons_rings`, `glass='N-BK7'` | another medium of the dataset | each index, from its dispersion formula (A11.62) | A11.62, A11.78 | stays, each a record |
| `add_ring`, `turns=1`, `surface=False` | more turns; a surface ring | a coil of bunched turns | A11.22 | stays |
| `add_einstein_solids`, `hops=1`; `add_urns`, `moves=1` | other counts | the offers each tick | A12.77 | stays |
| `add_szilard_engine`, `erase=True` | False | Landauer's erasure, k T ln 2 a turn, counted or left out (A12.83) | A12.83 | stays: the second law's book holds the erasure |
| `add_wave_function`, `shape='free'` | the other shapes | the potential the packet moves in | A14a.1 | stays |
| `add_body_in_space`, `watch='flip'` | other readings | which event the body's turning is watched for | A6.21 | stays |
| `add_field_source`, `phase=0.0` | any phase | the source's phase at 0 s | A11.35 | stays |
| `set_bench_what_if`, `set_optics_what_if`, `on=True` | False | the bend turned on or back off | A0.43 | stays |
| `set_position_correction`, `fraction` 0.2 and `slop` 0.01 mm when `None` | other values | how fast a joint's drift is corrected, and the overlap a contact keeps | A8.7 | stays, each value in the record |
| `set_friction`, `repose=None` | Dieterich's growth with the time at rest (A8.24) | a static coefficient that stays, or grows as μ₀ + b ln(1 + t/c) | A8.3, A8.24 | stays |
| `set_driving_force`, `phase=None` (zero) | any phase | the drive's phase at 0 s | A9.4 | stays |
| `add_lagrangian_system`, `parameters=None` (the catalogue's) | given parameters | the masses and lengths of the kind | A10.17 | changes: the kinds become prelude definitions (section P1.3), each parameter a slot with its default and its record (K-15) |
| `add_heat_engine`, `add_szilard_engine`, `mass=None` (argon); `add_brownian_grains`, `density=None` (gamboge, 1200 kg/m³), `liquid_density=None` (water); `add_ring`, `resistivity=None` (copper) | another record | the matter the construct is made of | A9.21, A12.75 | changes: each becomes a record slot whose default names the dataset's record (K-33) |
| `set_stokes_drag`, `slip=None` (zero) | Cunningham's A l/a | the drag on a drop as small as the gas's free path | A11.88 | stays |

### P3.4 The changes

K-26. The step is derived. A program with no `step` line runs its questions at 10⁻² s, then at 10⁻³ s, at 10⁻⁴ s and at
10⁻⁵ s, and takes the largest of these steps at which each asked reading's range is no wider than 10⁻³ of its magnitude,
or than the reading's stated tolerance where an `ask ... within` gives one (archive/language.md 7.3). The search stops
at the first step that meets the bound, at 10⁻⁵ s, or where the next run would pass `RUN_STEP_LIMIT` (A0.33). The
default record gives the step, the widths at each step tried, and the bound.

The drop's landing at 0.01 s has a relative width of 5.4 × 10⁻³ and at 1 ms of 5.4 × 10⁻⁴, so the derived step is 1 ms,
`BALL_DROP`'s own step. A decade is a power of ten, so the step is an exact decimal (L13) and the clock's sums carry no
new rounding of the step. The bound 10⁻³ makes the step's share of every answer smaller than the third significant
figure, the figures the lessons print. It is a choice of this specification, and section P6 asks the owner to confirm
it. The rule meets the owner's: the integrator's error moves no printed figure of the answer.

K-27. The integrator is chosen by the laws. A program with no `integrator` line runs explicit Euler where the program
needs a tier below 5, and velocity Verlet where it needs Tier 5 or above and holds a law whose force depends on the
place (gravitation, a planet with `centred on`, a spring, Coulomb's law). The orbit after one period at 10 s gives
explicit Euler an error of 13 % and velocity Verlet one of 3 × 10⁻¹¹. The choice cannot raise the tier: velocity Verlet
needs Tier 5 (A5.7), and the rule makes it only where Tier 5 is already needed.

The record's sentence names the law that chose it: "integrator velocity verlet, since gravitation acts". A program below
Tier 5 whose force depends on the place (an orbit about a centred planet, which S31 lets stand on Tier 0) keeps explicit
Euler. Its record carries the World's estimate of the truncation (A5.6), and the derived step of K-26 shrinks the step
until each answer's width meets the bound.

K-28. A default that leaves a law out writes its size into its record. `gravitation off` records the largest pull
between two bodies of the scene at the start, G m₁ m₂/r², with its share of the largest net force; `relativity off`
records the largest v²/c² of the run, the first omitted term of Newton's mechanics (A13.13, owner item 72); `collisions
none` records each pair of bodies with radii whose paths cross. The run is unchanged. The record names what the default
left out, with its size, and the lesson reads it.

K-29. Under `collisions contact`, the restitution has no default (E605); under `collisions elastic` it is 1 by the
word's meaning (A4.6). A ball that keeps its height bounce after bounce is an idealization a program states. The help
of E605 lists the restitutions measured in the datasets (the bounce rows of A7.22, the ice law of A7.23).

K-30. A seed has no default anywhere (A12.67), and a construct whose kind is the whole of what it is (`add_flow`'s
`kind`) has no default kind. The eight calls of section P3.3 that default to `seed=1` take the seed as a required slot.

K-31. A universe's radiation density has no default of zero. The slot `Omega_r` defaults to the radiation density of
the record (the photons at T_CMB and three neutrinos, section P3.1), and a program that sets it to 0 writes `Omega_r 0`
and receives the model error (Ω_r/Ω_m)(1 + z) at its start redshift in its record, the first omitted term (owner item
72). A start redshift where that share passes 0.1, z above about 340, is refused with Ω_r = 0, since the matter-and-Λ
model's error there passes a tenth of the matter's density.

K-32. A construct's axes are the scene's (S34). A construct that takes its own count of axes (`add_heat_engine`,
`add_brownian_grains`, `add_spin_lattice`, `add_optical_table`) takes the scene's N, and a count stated on the
construct that differs from N is refused (E420).

K-33. A matter's default is a record slot. A construct made of a default material (argon, gamboge, water, copper)
takes a slot of type `record` whose default names the dataset and the label, so the default record holds the matter's
figures with their σ, and the lesson reads them.

The migration writes every default these rules change into the program as a stated line, with the value the preset
ran with (`step 0.01 s`, `integrator explicit euler`, `seed 1`, `restitution 1`, `Omega_r 0`), so each preset's
program runs as its preset did and the parity of M12 holds. A preset that relied on a changed default shows the line
in its program, where the reader sees it.

## P4. Coverings

### P4.1 The covering of a program

S36 fills an unstated tier with the tier the program needs. A covering extends the rule to every requirement of a
program's constructs: the tier, the settings, the bends and the companion statements that make the program valid.

K-34. A program P is valid when the checker accepts it (sections 3 and 4 of part 1) and every requirement clause of its
statements holds (K-35). A covering of P is a set C of statements such that P ∪ C is valid, where C holds at most a tier
line, settings P leaves unstated, bends, companion statements and properties of P's bodies, and changes no statement P
states. The covering of P is the least covering by K-37's order, found by K-36. A covering may hold a hole, a value with
no default that only the person can give (a seed, a stop, a restitution under contact). A covering with a hole is
offered and is never written into a file (K-40).

### P4.2 The requirements

K-35. Each row of the construct, law, idealization and method tables holds its requirement clauses in its `needs` and
`excludes` fields (K-4). Each kernel item a definition expands to brings its own, so a use of a definition requires the
union of its expansion's clauses. A clause is one of seven kinds:

| Clause | Holds when | Example, with its assumption |
|---|---|---|
| `tier T` | the program's tier is T or later | `collisions contact` needs Tier 7 (A7.13) |
| `axes N` | the scene has N axes | a static body lies in a plane, N = 2 (A7.12) |
| `setting W in V` | the once-setting W (S53) holds a word of the set V | a static body is met only under `collisions contact` (A7.13; under `none` every body passes it, A4.12) |
| `companion S` | the program holds a statement of S's form, filled with its defaults | an `evidence ... with model M` needs the `model error` line M (S25) |
| `property P of B` | the body B states P, or P's default applies | under `collisions elastic` each body that is to meet another has a radius (A4.4) |
| `bend A R` | a value of the program lies outside the range of the assumption A, and A is bent to R | `restitution 1.2` needs `bend A7.6 0 to 2` (A7.6, S33) |
| `excludes X` | the program holds no statement of the form X | `ideal massless_spring` excludes `relativity on` (A13.15); `ideal rigid` excludes it too (A13.14) |

A clause is a fact of the physics or of the engine, each with the assumption that states it. The build sprint of a row
writes its clauses and checks each against the registry (BK11), as the construct sprints check the tiers.

### P4.3 The algorithm

K-36. The covering is the least fixed point of the requirement clauses over the program's statements. In two lines:
start from the program's statements and its stated values. Repeatedly add, for each clause that fails, the least
statement that makes it hold (the latest tier needed, the setting's preferred word, the companion with its defaults, a
hole where no default exists), until no clause fails or two clauses conflict.

In full, with S the statements, T the tier, and C the covering:

1. S := P's statements; T := the tier P states, or Tier 0; C := ∅.
2. For each statement s of S and each clause c of s's rows not yet holding in S:
   - `tier U`: T := the later of T and U.
   - `axes N`: where S states no `axes` and its vectors give none, add `axes N` to C; where S's axes differ from N,
     a conflict.
   - `setting W in V`: where S states W with a word of V, it holds. Where S states W outside V, a conflict. Where S
     leaves W unstated, add `W v` to C, v the preferred word of V (K-38).
   - `companion S'`: add S' to C with each slot at its default and a hole where a slot has none.
   - `property P of B`: add P to B's block in C with its default, or a hole.
   - `bend A R`: add `bend A R` to C, marked as a bend (K-40).
   - `excludes X`: where S holds X, a conflict.
3. S := S ∪ C, and the added statements' own clauses join the next pass. Repeat 2 until a pass adds nothing.
4. Where a conflict was found, the program has no covering (E505, both clauses and their assumptions named).
   Otherwise, where T is later than the tier P states, or P states none, add `tier T` to C.

The passes end: each statement of C is keyed by its clause and the statement that raised it, and the tables and the
program are finite, so at most |rows| × |statements| statements can be added, and each pass adds at least one or
stops. Each pass reads each clause once, so the work is bounded by that product times the clauses a row holds.

### P4.4 Minimality

K-37. Where no clause offers a choice (each `setting` clause's set V has one word, and each companion one form), the
covering of K-36 is the least covering: every covering C' of P contains C, and T is the earliest tier of any covering.

The argument. A clause without a choice is a definite Horn clause: "if s is in the program, then the statement t is in
it" (a tier clause reads "then the tier is at least U"). The program valid with a covering is a model of these clauses
that contains P. The least model of a set of definite Horn clauses that contains a set of facts is unique. It is the
least fixed point of the step that adds every consequence of the statements so far, reached by iterating that step from
the facts (M.

H. van Emden and R. A. Kowalski, "The semantics of predicate logic as a programming language", Journal of the ACM 23,
733, 1976, Theorems 5.2 and 6.3). K-36's passes are that iteration, so C is contained in every covering: by induction
over the passes, each statement added by pass k is forced by a clause of a statement that every covering holds by pass k
− 1. For the tier, each `tier U` clause is a lower bound.

S30 admits a construct at every tier from its own on, so the admitted constructs only grow along the ladder, and the
latest of the lower bounds is the earliest tier that admits them all. A conflict means no model contains P: two clauses
force two values of one setting, or force a statement that a third excludes.

### P4.5 Ties

K-38. A clause with a choice (a `setting` clause with two or more words, a companion of two forms) makes the problem
one of choosing a least hitting set, which is NP-hard in general (R. M. Karp, "Reducibility among combinatorial
problems", 1972: the hitting set is among his 21 problems). The coverer resolves a choice by a fixed order:

1. the alternative whose clauses need the earliest tier;
2. among those, the alternative whose least fixed point adds the fewest statements, found by running K-36 on each;
3. among those, the alternative listed first in the row's `needs`.

Where the product of the choices' alternatives in one program is 64 or fewer, the coverer runs K-36 on every combination
and the order picks among the least coverings, so the result is a covering of least tier and, at that tier, of fewest
statements. Above 64, it resolves the choices one at a time in the program's order, which gives a minimal covering (no
statement can be removed from it) that may hold more statements than the least. The record says "minimal, by the order
of K-38". The help of the offer lists the other alternatives of each choice. Two coverings of equal tier and size that
differ only in a word are a tie decided by rule 3, so the coverer's result is a function of the program and the tables.

### P4.6 The offer

K-39. `python tools/world.py cover FILE` prints the program's covering, each added statement with the clause that
forced it and its assumption, and with `--write` writes P ∪ C to FILE in canonical form (K5 of part 2a), each added
line followed by a comment naming its clause (`collisions contact  # needed by static Floor (A7.13)`). E502's help
carries the covering of the program at its stated tier: the tier to write, the companions the raised tier brings,
and the alternative of leaving the construct out.

K-40. `cover --write` refuses (E506) a covering that holds a hole, and prints each hole as E605 prints a slot with no
value: a seed, a stop (D19, D31), a restitution under contact (K-29) are facts only the person can state. A bend changes
the universe the program describes (A0.43), so `cover --write` writes a bend only with `--bend`. Without it, the bend is
printed as an option and the file is left as it was.

K-41. A covering is recorded. Each statement the coverer added, whether written by `cover --write` or taken from the
help, carries its clause into the program's record as a default record does (S35): the statement, the clause, the
statement that raised it, the assumption. The record of a program whose tier came from the covering reads "tier 7,
needed by static Floor at line 5 (A7.13)", as S36's tier record reads.

### P4.7 Three worked examples

The first example raises the tier and adds a setting. The program in:

```
language 2
scene "A tennis ball on a floor"
axes 2
planet earth
static Floor
  x (0, -0.1) m
  shape box 4 m by 0.2 m
body Ball
  mass 0.057 kg
  x (0, 1) m
  shape disc 0.033 m
restitution 0.75
stop at 2 s
```

The clauses: `static` needs Tier 7 (A7.1), two axes (A7.12, stated) and `setting collisions in {contact}` (A7.13). A
body with a shape needs Tier 6 (A6.9); `restitution` needs Tier 7 (A7.14); `planet earth` needs Tier 0 (S31). The first
pass adds `collisions contact` (one word in V, no choice). Its row needs Tier 7, which T already holds. The second pass
adds nothing.

T = 7. The program out:

```
language 2
scene "A tennis ball on a floor"
tier 7  # needed by static Floor at line 5 (A7.1)
axes 2
planet earth
collisions contact  # needed by static Floor at line 5 (A7.13)
restitution 0.75
static Floor
  x (0, -0.1) m
  shape box 4 m by 0.2 m
body Ball
  mass 0.057 kg
  x (0, 1) m
  shape disc 0.033 m
stop at 2 s
```

The second example has a stated tier below the one needed, and a hole. The program in:

```
language 2
scene "Two carts and a link"
tier 2
axes 1
body Left
  mass 1 kg
  v 0.5 m/s
body Right
  mass 2 kg
  x 1 m
spring Link between Left and Right
  stiffness 20 N/m
gas Air
  count 50
  size (1, 1) m
  temperature 300 K
  mass 6.6335e-26 kg
  diameter 0.36 nm
stop at 10 s
```

The checker reports E502 at the spring (Tier 9, K-9) and at the gas (Tier 12), and E420 at the gas's `size`, a vector
of two in a scene of one axis. The covering: `tier 12`, the latest of 9 and 12; `axes 2` conflicts with the stated
`axes 1` (the gas fills a plane or space, A12.30), so the program has no covering, E505:

```
carts.scene:13:1-7: error E505: no covering: gas Air needs 2 or 3 axes (A12.30), and the program states axes 1.
  4 | axes 1
    | ------ the axes stated
  help: leave the gas out, or state axes 2 and write each body's place as a vector of two.
```

With the gas left out, the covering is `tier 9` alone, and E502's help reads:

```
carts.scene:11:1-6: error E502: this scene stands on Tier 2, and spring needs Tier 9 (Hooke's law, A9.1).
  help: the covering is tier 9 (python tools/world.py cover carts.scene --write); or leave the spring out.
```

With the gas kept, `axes 2` stated and the places written as vectors of two, the covering is `tier 12` and a hole:
the gas's `seed` has no default (K-30). `cover --write` refuses with E506 and prints:

```
carts.scene:13:1-7: error E605: the gas Air's seed has no value and no default (A12.67).
  help: give the gas a seed, a whole number: seed 1. A seed fixes every draw, so a run with it repeats bit for bit.
```

The third example needs a bend, then meets an exclusion. The program in:

```
language 2
scene "A ball that gains height"
axes 2
planet earth
static Floor
  x (0, -0.1) m
  shape box 4 m by 0.2 m
body Ball
  mass 0.057 kg
  x (0, 1) m
  shape disc 0.033 m
restitution 1.2
stop at 5 s
```

The restitution 1.2 lies outside A7.6's range [0, 1], and A7.6 is bendable (S33), so the clause `bend A7.6 R` fails
until a bend holds it. The coverer writes the range of A7.6's registered form of S33, `0 to 2`, which holds 1.2. The
covering: `tier 7`, `collisions contact` and `bend A7.6 0 to 2`. `cover --write` writes the first two and prints the
bend as an option; `cover --write --bend` writes all three:

```
language 2
scene "A ball that gains height"
tier 7  # needed by static Floor at line 5 (A7.1)
bend A7.6 0 to 2  # needed by restitution 1.2 at line 12: an alternate universe, a bounce that gains energy (A7.6)
axes 2
planet earth
collisions contact  # needed by static Floor at line 5 (A7.13)
restitution 1.2
static Floor
  x (0, -0.1) m
  shape box 4 m by 0.2 m
body Ball
  mass 0.057 kg
  x (0, 1) m
  shape disc 0.033 m
stop at 5 s
```

Add the line `relativity on` after `axes 2`, as line 4, and the ball's shape at line 12 makes it a rigid body,
`ideal rigid` (A6.14), which excludes `relativity on` (A13.14: a rigid body is the limit of infinite speed of sound,
and no signal outruns light). The program has no covering:

```
ball.scene:12:3-20: error E505: no covering: the rigid body Ball (A6.14) excludes relativity on (A13.14).
  4 | relativity on
    | ------------- the relativity stated
  help: leave relativity off, or give the ball a material so it is an elastic body of finite speed of sound (A9.20,
  A7.21).
```

## P5. The build rows

The rows run after B41, the cutover of Tier 1, in the order below. Each is a sprint of 30 to 45 minutes for one builder,
with one checkable result (owner note of 2026-12-01 on sprints: build first, check the pieces on real input, run the
touched tests once at the end). The files are those of section 12.2 (`next/` is `simulation/language_next/` until the
switch, and `simulation/language/` after it). The rows of the solving part (spacetime, shapes, unknowns) are that
file's. BK4 and BK9 read the shapes' types where they exist and refuse the definitions that need them (E224) until they
land.

| Id | Result, the check that closes it | Files | Tests | Programs | After |
|---|---|---|---|---|---|
| BK1 | the kernel's tables of K-4: `laws.toml`, `ideals.toml`, `methods.toml` with the rows of Tiers 0 to 5 (given_acceleration, rate_law, applied_force, applied_pair, uniform_field, the three collision laws, gravitation, point_pull, oblate_pull, sidereal_turn; fixed, fixed_background, still_planet, rigid, massless_spring; step, integrator, register, formulation), each with its assumption read against the registry, its tier from the registry's file, its `limit`, `needs` and `excludes`; the construct rows gain `kernel`; the loader refuses a row whose assumption is missing from the registry | `next/tables/laws.toml`, `ideals.toml`, `methods.toml`, `next/tables.py` | `tests/test_language_kernel_tables.py` | none | B41 |
| BK2 | version 2's lexicon: the nine keywords of section P2.1 reserved (L9) in version 2 alone, so a version 1 program naming `slot` or `law` reads as before; E109 lists versions 1 and 2; the grammar file holds section P2.1's productions (Q9) | `next/tables/lexicon.toml`, `next/tables/grammar.ebnf` | `tests/test_language_lexer.py`, `tests/test_language_conformance.py` | accepted | B41 |
| BK3 | the parser of section P2.1: `define` with its slots and its body, `repeat`, `when`, `law`, `ideal`, `jump`, `prelude`; E225, E226; the examples of K-5, K-13 and section P2.8 parse, and print back by the printer (K1 of part 2a) | `next/parser.py`, `next/syntax.py`, `next/printer.py` | `tests/test_language_parser.py` (definitions) | the prelude texts of section P2.8 | BK2 |
| BK4 | the definitions' names and types (K-14 to K-16): slot types read as I6's type text, defaults typed (E427), `quantity any` refused (E428), the body checked once at the slot types, the graph acyclic (E311), the body's names inside its use's members (E312) | `next/definitions.py` | `tests/test_language_definitions.py` | golden cases of E311, E312, E427, E428 | BK3, BK1 |
| BK5 | the expansion of K-18 with the spans of K-20: the five steps, causes kept through slots, `repeat` exact and bounded (E737, E738), `when` on a slot's word, `{S}` in a string; the tier of a use (K-17); the error of section P2.5 printed exactly | `next/expand.py` | `tests/test_language_expand.py` | the chain of section P2.5, the spring of K-13 | BK4 |
| BK6 | the prelude of Tiers 0 and 1: `planet`, `path` with its six kind functions, `static`, each with K-23's intrinsic taken from its version 1 row; the dataset `PLANETS` written as records from `physics/gravitation/units.py` with their σ (labels "earth G M", "earth mean radius", "earth sidereal rate", "earth J2", "earth equatorial radius", and the moon's and Jupiter's); the files pinned in `worlds/scene.lock` | `next/prelude/tier00.scene`, `tier01.scene`, `simulation/datasets/planets_record.py`, `worlds/scene.lock` | `tests/test_language_prelude.py` | the corpus of Tiers 0 and 1 | BK5 |
| BK7 | the intrinsics of K-21 to K-25: `intrinsics.toml`, its loader (E902 for a named test that does not exist), the harness of `tests/language/test_intrinsics.py`, the exact tests of `path` and `static`; `tools/language_parity.py --tier 0` and `--tier 1` give "equal" with the intrinsics on (K-24) | `next/tables/intrinsics.toml`, `next/lower.py`, `tests/language/test_intrinsics.py`, `tests/language/intrinsics/` | `tests/language/test_intrinsics.py` | the corpus of Tiers 0 and 1 | BK6, B35 |
| BK8 | the planet's expansion runs: the logged re-opening of Tier 5 that adds `Scene.add_fixed_source(name, x, gm, radius)`, a body fixed against every pull, whose point pull acts on the members of its law outside its radius (A5.27, A5.47), with its assumption cited on the line of each check; `law point_pull` lowers to it; the agreement test `test_planet_agrees_with_set_planet` on `BALL_DROP`'s program and a centred orbit, by the landing time and the radius after one period | `simulation/scene.py` (one method), `simulation/tier_assumptions` (no new id: A5.27's enforcement gains the call), `next/tables/laws.toml`, `tests/language/test_intrinsics.py` | the Tier 5 test module of the planet (the call), `tests/language/test_intrinsics.py` | `worlds/tier0/BALL_DROP.scene`, a centred orbit | BK7 |
| BK9 | the prelude of Tiers 2 to 9's compounds: `spring`, `chain`, `slinky`, `rocket`, `body_in_space`, `joint`, `rope`, `pulley`, `contact_spring`, `drive`, with their intrinsics; the exact test of `spring` (`test_spring_lowers_as_add_spring`) and the agreement test of `chain` (by its normal modes, A9.16) | `next/prelude/tier04.scene` to `tier09.scene`, `intrinsics.toml` | `tests/language/test_intrinsics.py` | the corpus of the tiers whose cutover has landed | BK7 |
| BK10 | the gas's expansion runs: the logged re-opening of Tier 4 that adds `Scene.add_wall(name, normal, place, kind)`, a fixed plane that bodies with a radius meet elastically (A4.5, A4.6, A12.33); `law box_walls` and `law hard_discs` lower to it and to `set_collisions("elastic")`; `draw` with the gas's streams; `test_gas_agrees_with_add_gas` on 50 discs over 20 mean free times, by the temperature, each wall's pressure and the speed histogram's χ² (K-21), run detached | `simulation/scene.py` (one method), `next/prelude/tier12.scene`, `intrinsics.toml` | `tests/test_tier4_walls.py`, `tests/language/test_intrinsics.py` | `MAXWELL_BOLTZMANN_FROM_ONE_SPEED`'s program at 50 discs | BK9 |
| BK11 | the requirement clauses (K-35) on the rows of Tiers 0 to 7, each checked against its assumption in the registry, and the coverer of K-36 to K-38: the least fixed point, the ties by K-38's order with the exhaustive search up to 64 combinations, the conflicts (E505); the three examples of section P4.7 give their outputs exactly | `next/cover.py`, `next/tables/constructs/tier00.toml` to `tier07.toml` (the `needs` and `excludes` fields) | `tests/test_language_cover.py` | the examples of section P4.7 | BK5 |
| BK12 | the command `cover` (K-39 to K-41): `--write`, `--bend`, E506 on a hole; E502's help carries the covering; the covering's clauses in the record | `tools/scene_tools/cover.py`, `next/stance.py`, `next/form.py` | `tests/test_language_tools.py` (cover) | the examples of section P4.7, the golden cases of E502 | BK11, B26 |
| BK13 | the defaults of K-26 to K-33: the derived step by decades with its record, the integrator by the laws, no default seed (the eight calls' slots required), `Omega_r` from the record with K-31's model error and refusal, a construct's axes from the scene, the matters as record slots; the migration writes each changed default as a stated line (section P3.4), and the parity of every tier cut over gives "equal" | `next/defaults.py`, `next/tables/constructs/`, `tools/migrate_language.py` | `tests/test_language_defaults.py`, `tools/language_parity.py --tier 0` and `--tier 1` | the corpus | BK7 |
| BK14 | the runs of section P3.1 as a script, `tools/defaults_runs.py`, run detached, writing `docs/lab/defaults.md` with each default's alternatives and the numbers of its run (note 160, item 2); the numbers of section P3.1 reproduced to their printed figures | `tools/defaults_runs.py`, `docs/lab/defaults.md` | the script's own check of section P3.1's figures | the drop, the orbit, the universe | BK13 |
| BK15 | the classification as data: each construct row's `kernel` field, and a conformance test that every word of section 2.8 and every `add_*`, `set_*` and `schedule_*` call of the Scene appears in the classification of sections P1.3 and P1.4, read from this file (as Q9 reads section 2) | `tests/test_language_conformance.py` (kernel) | the module itself | none | BK1 |

## P6. The open decisions for the owner

Each is recorded under the decision rule (item 94) with the choice this part makes; the owner may overrule any.

1. Version 2. The kernel's statements and the definition form reserve nine words (section P2.1), so they come as version
   2 of the language (D1). A version 1 program keeps its meaning. Owner-level, as D1 was.
2. The spring's tier (K-9). Hooke's law is Tier 9 by its registry. The presets of Tiers 5 and 6 that call `add_spring`
   stand on Tier 9 by the language's rule. The choice made: the law's tier is its registry's. The two presets' programs
   state `tier 9`, or a logged re-opening moves Hooke's law to Tier 5.
3. The derived step (K-26), with the bound 10⁻³ of an answer's magnitude. The bound is a choice of this part.
4. The integrator by the laws from Tier 5 (K-27).
5. No default restitution under contact (K-29), and no default seed in the eight calls that carry one (K-30).
6. The radiation density of a universe from the record, with Ω_r = 0 refused above z ≈ 340 (K-31).
7. The field grid's boundary. `periodic` wraps a pulse round to the far edge; `absorbing` lets it leave, as an open
   space does. This part keeps `periodic` and asks.
8. States of counts (K-8) and the quantum draws stay primitive until the kernel holds a finite state with a stepping
   rule and the spinors of Stop 14.
9. Intrinsics by default (K-21): a use runs by its engine call, and `world.py lower --expand` runs the definition.
10. A covering writes a bend only with `--bend` (K-40), and a hole is never written.
11. Two engine re-openings (K-11): Tier 5's `add_fixed_source` (BK8) and Tier 4's `add_wall` (BK10), so the planet's
    and the gas's definitions run.

## P7. The codes new in this part

| Code | Phase | Rule | Message (the template) | Help |
|---|---|---|---|---|
| E225 | syntax | K-13 | a definition stands at the top level of its file | move define D outside every block |
| E226 | syntax | K-13 | the form of D does not parse as a signature: the reason | the notation of section 2.8 |
| E311 | names | K-19 | the definitions D1 ... Dn use one another in a cycle | a repeat where a chain of uses was meant |
| E312 | names | K-18 | the definition D declares N, which is no member of its use's name | declare it as a member: `name[i]` or `name.part` |
| E427 | types | K-15 | the default of the slot S is in U', and S is in U | a default of the slot's type |
| E428 | types | K-14 | the slot S of a definition takes a quantity of any dimension | the slot's dimension |
| E505 | tiers | K-36 | no covering: the clause C of X conflicts with the clause C' of Y (the assumptions) | leave one of them out |
| E506 | tiers | K-40 | the covering holds a hole: S has no value and no default | the value, as E605 gives it |
| E737 | params | K-19 | the repeats of this expansion give N statements, above 100 000 | fewer members |
| E738 | params | K-19 | a repeat's end is no count known before the run | a count, or a param whose value is a count |
| E902 | compiler | K-22 | the intrinsic of D names the test T, which is no function of tests/language/test_intrinsics.py | write the test, or remove the row |
