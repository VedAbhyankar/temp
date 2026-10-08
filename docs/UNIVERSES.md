# Alternate universes

Every rule the engine keeps is an assumption in the registry (`simulation/assumptions.py`, the engine's
`engine/tierN_*/assumptions.py`), and every assumption is enforced on the line of a check that cites its id. An
alternate universe changes one such rule. The scene bends the assumption to a value, and the check that enforced
our universe's rule applies the bent one. A ball over a floor shows it. In our universe a coefficient of restitution
of 1.5 is refused (A7.6). In a universe that bends A7.6 to the range -1 to 2 the same check takes it, and the ball
leaves the floor at 1.5 times the speed it struck at.

```python
scene.bend("A7.6", (decimal("-1", DIMENSIONLESS), decimal("2", DIMENSIONLESS)))
scene.set_restitution(decimal("1.5", DIMENSIONLESS))
```

A bend is a Scene call and a sandbox control. It is shown wherever the rule it bends is shown, and every law it
withdraws is named. A preset runs each universe, and its explainer says what goes wrong there and why our universe's
law is the one it is (A0.43).

## The calls

| Call | What it does |
|---|---|
| `scene.bend(id, value)` | bends the assumption to `value`, within its allowed range, before a run unless its bend allows any moment |
| `scene.unbend(id)` | gives the assumption our universe's rule again; bending to our value does the same |
| `scene.rule(id)` | the parameter's value in the scene's universe: its bend, or ours |
| `scene.bends()` | `{id: value}` for every assumption the scene bends |
| `scene.law_bends()` | `{law: [ids]}`: the bent assumptions that withdraw each conservation law |
| `readings.universe(scene)` | every bendable assumption as a plain row: our rule, the parameter, its allowed range, its value here, whether it is bent, this universe's rule |

A bend is refused in four cases, each refusal naming A0.43 or the bent assumption:

- the assumption is not registered as bendable;
- the value lies outside the bend's allowed range;
- the run has begun and the bend is chosen before a run;
- the scene already holds something the bent rule would refuse (a restitution of 1.5, when A7.6 goes back to 0 to 1).

## How a tier makes an assumption bendable

Five parts, all in one logged re-opening of the tier that owns the assumption.

1. The registration. The module that enforces the assumption registers its bend with
   `simulation.universe.register_bend`, once. Tiers 0 to 6 register theirs in `simulation/bends.py`; Tier 7 and later
   register beside the code they bend (`simulation/contacts.py` for A7.6). A later tier's module never registers a
   bend of an earlier tier's assumption without re-opening that tier.

   | Field | What it holds |
   |---|---|
   | `assumption_id`, `title`, `tier` | the assumption's id, a short title, the tier that owns it |
   | `ours`, `ours_value` | our universe's rule in words, and the parameter's value in our universe |
   | `parameter`, `kind`, `unit`, `choices` | what is bent, and its kind: `number`, `range` (lowest, highest), `choice`, `switch` (True is ours) or `per axis` |
   | `allowed` | the allowed range in words; `checked(value)` enforces it and returns the value as the scene keeps it |
   | `meaning` | what the bend does to the world, in two or three sentences |
   | `rule(value)` | this universe's rule in words, for the panel and for refusals |
   | `when` | `before a run` (the default) or `at any moment` |
   | `withholds(scene, value)` | `{law: reason}` for each conservation law the bend withdraws in this scene |
   | `admits(scene, value)` | raises where the scene holds what the bent rule would refuse |
   | `changed(scene)` | what the scene redoes once the bend changes |

2. The check. The line that enforced our universe's rule reads the scene's rule, `scene.rule(id)`, and applies it.
   The assumption's id stays on that line, so that a refusal still names it (A0.39). The words a refusal adds,
   `scene.universe.named(id)`, say which universe refused and by what rule. Engine code takes the parameter as an
   argument whose default is our universe's value (`impulse.OURS`); the engine imports nothing from `simulation`. Nothing else
   in the code may still enforce the old rule: every check of the assumption reads the bend, or the bend is refused
   where one does not.

3. The laws. A bend that breaks a conservation law says so in `withholds`. `Scene.laws()` then no longer promises
   that law, its reason ends with "(A7.6 bent)", and the row of `readings.laws` lists the bend under `"bent"`. A law
   the bend leaves kept stays promised and checked: a broken promise is still flagged (A5.16).

4. The registry. The assumption's statement says that a bend may change it and names A0.43. Its code list gains
   the functions that read the bend, and its tests gain one that runs the bent rule. `docs/ASSUMPTIONS.md` is
   rewritten by `tools/assumptions_table.py`.

5. The sandbox and the presets. The Universe panel lists every registered bend with a control of its kind, from
   `readings.universe`; the Assumptions panel colours a bent assumption purple and leads its tooltip with this
   universe's rule; the Laws table colours a withdrawn law the same purple. A preset builds each universe with
   `scene.bend`, and its explainer reads every number from `tools/run_preset.py`.

The re-opening's commit is `tier<N>: <assumption> bendable`, in the format of `CLAUDE.md` rule 6, and the tier's
notes log it in their re-openings.

## The bends registered

| Id | Tier | Parameter | Ours | Allowed | What breaks |
|---|---|---|---|---|---|
| A1.3 | 1 | the metric of distances between places | Euclidean | Euclidean, manhattan or chebyshev | a distance depends on its direction (a vector's length is A1.26's); turning a scene changes it, and angular momentum or energy is lost (A5.13) |
| A1.26 | 1 | the norm of a vector's length | Euclidean | euclidean, manhattan or chebyshev (the max norm), at any moment | a speed, a force's size and ½ m \|v\|² change as a vector turns while distances keep A1.3's metric; the work F · v dt no longer adds up to the kinetic energy, and energy is withdrawn where a velocity turns ([MANHATTAN_SPEEDS](preset:MANHATTAN_SPEEDS)); `scene.set_norm(name)` is the same call; rigid and static bodies, charges, Einstein's mechanics and the systems refuse it |
| A2.2 | 2 | the signs a mass may take | positive | positive, or either sign and surely nonzero | nothing conserved: a positive and a negative mass run away together without bound, momentum and energy kept at zero ([NEGATIVE_MASS_RUNAWAY](preset:NEGATIVE_MASS_RUNAWAY)); it collides and rides springs ([NEGATIVE_MASS_COLLISION](preset:NEGATIVE_MASS_COLLISION), [NEGATIVE_MASS_ON_A_SPRING](preset:NEGATIVE_MASS_ON_A_SPRING)); a collision whose masses may sum to zero, a circular orbit about a negative mass, a gas or a rigid body of one is refused with its reason, and a negative mass with charges, joints, a frame or relativity is refused |
| A2.19 | 2 | the third law for pushes between two bodies | on | on or off | a push set as a pair acts on its first body alone; the pair's momentum changes by its impulse ([SKATERS_WITHOUT_THE_THIRD_LAW](preset:SKATERS_WITHOUT_THE_THIRD_LAW)); `scene.set_third_law(on)` is the same call |
| A4.3 | 4 | the reaction λ at a collision and at a contact point between two moving shapes | 1 | a plain number within 0 and 2 | momentum changes by (1 - λ) J at each collision and contact point, and the energy one gives depends on the frame ([MOMENTUM_FROM_NOWHERE](preset:MOMENTUM_FROM_NOWHERE), [GLANCING_HIT_WITHOUT_THE_THIRD_LAW](preset:GLANCING_HIT_WITHOUT_THE_THIRD_LAW)); a static body's contacts keep λ = 1, and Tier 8's friction and joints refuse the bend |
| A5.3 | 5 | the power n of distance in gravitation | 2 | 2, 3 or 4 | nothing conserved breaks; for n of 3 or more no circular orbit is stable ([INVERSE_CUBE_SPIRAL](preset:INVERSE_CUBE_SPIRAL)); a scene on a planet keeps the inverse square |
| A7.5 | 7 | the offset s of each push's line | 0, one line through the contact point | a length within −0.1 m and 0.1 m, on Tier 7's solver | the pushes form a couple 2 s j: momentum kept, energy kept at e = 1, angular momentum changed at each contact ([PUSHES_ON_TWO_LINES](preset:PUSHES_ON_TWO_LINES)) |
| A7.6 | 7 | the range e may take | 0 to 1 | a lowest within -1 and 0, a highest within 1 and 10 | above 1 a contact gives the pair kinetic energy; below 0 the points still close after it ([BALL_BOUNCES_HIGHER](preset:BALL_BOUNCES_HIGHER), [CRADLE_THAT_GAINS](preset:CRADLE_THAT_GAINS)) |
| A8.3 | 8 | the rule of friction | coulomb | coulomb, friction that pushes, static below kinetic | a kinetic coefficient below zero pushes a sliding point along its sliding and does positive work ([FRICTION_THAT_PUSHES](preset:FRICTION_THAT_PUSHES)); kinetic above static leaves a block on a slope between the two angles no motion it can keep ([STATIC_BELOW_KINETIC](preset:STATIC_BELOW_KINETIC)) |
| A9.1 | 9 | the sign a stiffness may take | positive | positive or either sign | nothing conserved breaks; a body on a spring of stiffness below zero leaves its balance as cosh √(\|k\|/m) t, and no shape built of such springs holds ([NEGATIVE_STIFFNESS](preset:NEGATIVE_STIFFNESS)) |
| A9.26 | 9 | the speeds of sound allowed | below the speed of light | below the speed of light or any speed | nothing Newton's mechanics keeps breaks; a frame faster than c²/u along the body sees the far end move before the strike ([SOUND_FASTER_THAN_LIGHT](preset:SOUND_FASTER_THAN_LIGHT)) |
| A11.1 | 11a | charge is kept | on | on or off | off, `set_leak` lets a body's charge fall as exp(-rate t), and energy goes with it |
| A11.3 | 11a | the excess δ of Coulomb's exponent over 2 | 0 | a plain number within -0.5 and 1 | nothing conserved breaks; a charged shell's field inside is no longer zero ([COULOMB_EXPONENT_BENT](preset:COULOMB_EXPONENT_BENT)) |
| A11.6 | 11a | the share of the magnetic force along v | 0 | a plain number within -1 and 1, at any moment | the magnetic force does work, and energy is withdrawn ([MAGNETIC_FORCE_DOES_WORK](preset:MAGNETIC_FORCE_DOES_WORK)) |
| A11.9 | 11a | B's lines close | on | on or off | off, `add_monopole` places a pole; div B is not zero and no vector potential exists ([MONOPOLE_CONE](preset:MONOPOLE_CONE)) |
| A11.81 | 11a | like charges repel | on | on or off | off, like charges pull together: matter of one sign clumps and no atom holds ([LIKE_CHARGES_ATTRACT](preset:LIKE_CHARGES_ATTRACT)) |
| A11.33 | 11c | the laws that make a wave | maxwell | maxwell, no displacement current, no faraday or neither | without the displacement current nothing travels and every field acts at once, the far charge feeling a start before light could tell it ([WITHOUT_DISPLACEMENT_CURRENT](preset:WITHOUT_DISPLACEMENT_CURRENT)); without Faraday's law no wave forms; Poynting's theorem, and with it the field's energy, is withdrawn; `scene.set_faraday(on)` and `scene.set_displacement_current(on)` are the same call |

## The universes run

Each is a preset in `simulation/presets/universes.py`, or in its tier's presets beside the scenes it bends
(`simulation/presets/tier8.py` for A8.3), its explainer in `simulation/presets/explainers/`.

| Preset | Bend | What breaks, and why our law is the one it is |
|---|---|---|
| MANHATTAN_SPEEDS | A1.26, manhattan | a 1 kg body on a circular orbit keeps its Euclidean speed, 0.817 m/s, yet reads 1.155 m/s heading north-west, and its kinetic energy doubles, 0.334 J to 0.667 J, with no work done; only a norm that comes from an inner product, Euclid's, is unchanged by a rotation and makes ½ m \|v\|² the integral of F · v dt |
| NEGATIVE_MASS_RUNAWAY | A2.2, either sign | −10¹⁰ kg chases +10¹⁰ kg at 0.667 m/s², 6.67 m/s and 33.4 m by 10 s, 1 m apart, every law kept; antigravity is excluded by ALPHA-g at 8.5σ, and a universe with Bondi's negative mass has no lowest energy: empty space would fill with runaway pairs; the positive energy theorem of general relativity keeps every total mass positive only for matter of nowhere negative energy density, the condition Bondi's mass breaks |
| FORWARD_DRIVE | A2.2, either sign | Forward's drive with a −2 × 10¹⁰ kg drive behind a +10¹⁰ kg craft: the gap opens, the craft reaches 2.19 m/s by 10 s and is limited to 2.31 m/s, the pair's centre of mass fixed at −1 m; the runaway needs the masses to cancel exactly |
| NEGATIVE_MASS_COLLISION | A2.2, either sign | −1 kg at 1 m/s strikes 2 kg at rest: both recoil along −x, at 3 and 2 m/s, the contact pulling, momentum −1 kg m/s and energy −0.5 J kept; masses that sum to zero have no outcome |
| NEGATIVE_MASS_ON_A_SPRING | A2.2, either sign | a −1 kg block on 100 N/m let go 1 mm out runs away as 1 mm cosh 10t, 74.2 mm by 0.5 s, its kinetic energy −0.275 J beside the spring's +0.275 J: with a negative inertia no spring holds anything |
| MOMENTUM_FROM_NOWHERE | A4.3, λ = 0.5 | each collision makes 0.227 kg m/s; the table sees 0.302 J gained, a frame riding at 2 m/s sees 0.151 J lost; energy conserved in every frame by Galilean relativity forces momentum conserved |
| GLANCING_HIT_WITHOUT_THE_THIRD_LAW | A4.3, λ = 0.5, at Tier 7's contacts | a half-ball hit parts the balls at 60°, where every table shows 90°; the pair gains 0.196 kg m/s and 0.227 J on the table, and loses 0.113 J seen from a frame riding at 2 m/s; the 90° rule is momentum and energy both kept |
| BALL_BOUNCES_HIGHER | A7.6, e = 1.2 | each contact gives 44% more kinetic energy; the ball escapes the Earth after 43 contacts; e above 1 is a bounce filmed backwards, forbidden by the second law |
| CRADLE_THAT_GAINS | A7.6, e = 1.1 | five equal discs pass the blow on multiplied by (1 + e)/2 = 1.05 each time: the last leaves at 1.2155 m/s from a striker at 1 m/s, the rest recoil and strike again, 0.5 J becoming 0.7446 J with momentum kept; a contact above 1 is a blow filmed backwards |
| PUSHES_ON_TWO_LINES | A7.5, s = 0.05 m | two discs meeting head on at 1 m/s leave spinning clockwise at 6.67 rad/s; momentum 1 kg m/s and energy 0.5 J kept, angular momentum 0 to −0.0667 kg m²/s; a closed system keeps its angular momentum because the forces between its parts act along the lines that join them |
| INVERSE_CUBE_SPIRAL | A5.3, n = 3 | a launch at 99% of the circular speed spirals in, to 0.723 m by 6 s and the centre at 8.68 s; Gauss's law in three axes gives the inverse square, and in four axes this law, with no planets |
| FRICTION_THAT_PUSHES | A8.3, μ_k = −0.2 | a block shoved at 1 m/s on a flat floor speeds up at 1.96 m/s², to 2.96 m/s in a second; the floor's friction books −3.89 J of heat; friction against the sliding is what makes a rubbing contact turn motion into heat, the second law |
| STATIC_BELOW_KINETIC | A8.3, μ_s = 0.7, μ_k = 0.9 | a block on a 40° slope can neither rest nor slide; the engine stops it each step, its friction 6.31 N above its static ceiling 5.27 N; μ_k ≤ μ_s leaves every slope an answer |
| NEGATIVE_STIFFNESS | A9.1, either sign | a block on −100 N/m nudged 1 mm runs away as 1 mm cosh 10t, 74.2 mm by 0.5 s, its energy kept at −5 × 10⁻⁵ J; matter rests only at a minimum of its energy, where the stiffness is positive |
| SOUND_FASTER_THAN_LIGHT | A9.26, any speed | a rod to the Moon carrying sound at 10 c moves its far end at 0.1235 ± 0.0005 s, before light's 1.28 s; a traveller faster than 0.1 c sees the far end move before the strike, and a reply could arrive before its question |
| COULOMB_EXPONENT_BENT | A11.3, δ = 0.02 | a test charge at half a shell's radius is pushed toward the centre by 3.72 μN; Maxwell's bound of 1873 and every later one exclude δ = 1/50, and Gauss's law gives zero inside only for the inverse square |
| LIKE_CHARGES_ATTRACT | A11.81 off | two +1 μC bodies 1 m apart pull together with 8.99 mN; a cloud of one sign would collapse inward |
| MAGNETIC_FORCE_DOES_WORK | A11.6, a share of 0.01 | the cyclotron's proton gains speed every turn; q v × B is at right angles to v by the cross product, and so does no work |
| MONOPOLE_CONE | A11.9 off | a proton near a pole of 1000 A m runs on a cone about the pole; Maxwell's equations hold no pole, and none has been found |

Tier 11a's what ifs were Scene calls of their own until the universe contract took them in; `set_coulomb_exponent`,
`set_like_charges_attract` and `set_lorentz_what_if` remain as those bends by name, and `set_leak` and
`add_monopole` are refused until A11.1 and A11.9 are bent. The sign of Coulomb's law was part of A11.3 and is now an
assumption of its own, A11.81, since a scene bends each rule by one parameter.
