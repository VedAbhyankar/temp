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

3. The laws. A bend that breaks a conservation law is recorded in `withholds`. `Scene.laws()` then no longer promises
   that law, its reason ends with "(A7.6 bent)", and the row of `readings.laws` lists the bend under `"bent"`. A law
   the bend leaves kept stays promised and checked: a broken promise is still flagged (A5.16).

4. The registry. The assumption's statement says that a bend may change it and names A0.43. Its code list gains
   the functions that read the bend, and its tests gain one that runs the bent rule. `docs/notes/ASSUMPTIONS.md` is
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
| A1.14 | 1 | the most axes a scene may have | 3 | 3 or 4 | nothing conserved breaks; gravitation falls as 1 / r³ by Gauss's law and no bound orbit is stable ([FOUR_AXES_ORBITS](preset:FOUR_AXES_ORBITS)); chosen with no body and no field; A5.3 keeps the power d − 1 there |
| A1.26 | 1 | the norm of a vector's length | Euclidean | euclidean, manhattan or chebyshev (the max norm), at any moment | a speed, a force's size and ½ m \|v\|² change as a vector turns while distances keep A1.3's metric; the work F · v dt no longer adds up to the kinetic energy, and energy is withdrawn where a velocity turns ([MANHATTAN_SPEEDS](preset:MANHATTAN_SPEEDS)); `scene.set_norm(name)` is the same call; rigid and static bodies, charges, Einstein's mechanics and the systems refuse it |
| A1.27 | 1 | the handedness of coordinate frames | right | right or left | a left-handed world reverses every cross product the scene reads through `Scene.cross`: the wheel's ω = r × v / r² and the orbit's h flip, while the eccentricity e, a product of two cross products and every length and angle stay; a scene holding charges, magnetic sources, fields that move or rigid bodies refuses it, and a bent scene refuses them when added, since their engine products stay right-handed ([LEFT_HANDED_WORLD](preset:LEFT_HANDED_WORLD)); `scene.bend("A1.27", "left")` |
| A2.2 | 2 | the signs a mass may take | positive | positive, or either sign and surely nonzero | nothing conserved: a positive and a negative mass run away together without bound, momentum and energy kept at zero ([NEGATIVE_MASS_RUNAWAY](preset:NEGATIVE_MASS_RUNAWAY)); it collides and rides springs ([NEGATIVE_MASS_COLLISION](preset:NEGATIVE_MASS_COLLISION), [NEGATIVE_MASS_ON_A_SPRING](preset:NEGATIVE_MASS_ON_A_SPRING)); a collision whose masses may sum to zero, a circular orbit about a negative mass, a gas or a rigid body of one is refused with its reason, and a negative mass with charges, joints, a frame or relativity is refused |
| A2.3 | 2 | the medium's resistance R | 0 kg/s: F = m a | 0, or surely above 0 and at most 10⁶ kg/s: Aristotle's v = F / R | energy, momentum and angular momentum: a body stops the moment its force does; a thrown stone falls straight down, the heavier faster in proportion ([ARISTOTLES_WORLD](preset:ARISTOTLES_WORLD)); rigid bodies, springs, charges, collisions and gravitation between bodies refuse it |
| A2.21 | 2 | the anisotropy δ of inertia | 0 | a plain number above −0.5 and at most 1 | energy, momentum and angular momentum as read: the kept quantities are M v and ½ v · M v; a push at 45° accelerates at 33.7° for δ = 0.5 ([DIRECTIONAL_INERTIA](preset:DIRECTIONAL_INERTIA)); a line, rigid bodies, springs, charges, collisions, relativity and A2.3 bent refuse it |
| A2.19 | 2 | the third law for pushes between two bodies | on | on or off | a push set as a pair acts on its first body alone; the pair's momentum changes by its impulse ([SKATERS_WITHOUT_THE_THIRD_LAW](preset:SKATERS_WITHOUT_THE_THIRD_LAW)); `scene.set_third_law(on)` is the same call |
| A4.3 | 4 | the reaction λ at a collision and at a contact point between two moving shapes | 1 | a plain number within 0 and 2 | momentum changes by (1 - λ) J at each collision and contact point, and the energy one gives depends on the frame ([MOMENTUM_FROM_NOWHERE](preset:MOMENTUM_FROM_NOWHERE), [GLANCING_HIT_WITHOUT_THE_THIRD_LAW](preset:GLANCING_HIT_WITHOUT_THE_THIRD_LAW)); a static body's contacts keep λ = 1, and Tier 8's friction and joints refuse the bend |
| A4.16 | 4 | the law a collision of two bodies on a line follows | newton | newton, or descartes (along the line of centres) | the vector momentum: Descartes's seven rules keep the quantity of motion, size times speed, and not the momentum; a body at rest larger than the striker is not moved by any blow (rule 4) ([DESCARTES_RULES_OF_IMPACT](preset:DESCARTES_RULES_OF_IMPACT)); shapes' contacts and Einstein's collisions refuse it |
| A5.2 | 5 | the rate Ġ / G of Newton's constant | 0 | a plain rate within −1 and 1 per second | energy: G(t) at fixed places changes the potential energy; momentum and angular momentum kept; a round orbit keeps r G, drawn in as G grows ([GROWING_G](preset:GROWING_G)); a planet's and a catalogue system's G M refuse the bend |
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
| A13a.0.2 | 13a | the signs a diffusivity may take | positive | positive, or either sign and surely nonzero | the backward heat equation grows every mode as exp(\|D\| k² t) and the grid's values leave every bound, the dye's total kept to rounding ([DIFFUSION_RUN_BACKWARDS](preset:DIFFUSION_RUN_BACKWARDS)); the explicit scheme alone takes it |
| A13a.2.1 | 13a | the pressure projection | on | on or off | the divergence the self-advection leaves is not removed ([VORTEX_WITHOUT_THE_PROJECTION](preset:VORTEX_WITHOUT_THE_PROJECTION)); the periodic vortex alone |
| A13a.2.2 | 13a | the signs a viscosity may take | positive | positive, or either sign and surely nonzero | the viscous stress adds energy to a shear and the cavity's fluid outruns its lid until the step's explicit bound, read at the fastest face, refuses it ([CAVITY_OF_NEGATIVE_VISCOSITY](preset:CAVITY_OF_NEGATIVE_VISCOSITY)); the cavity alone |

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
| GROWING_G | A5.2, λ = 0.02 per second | a 1 m circular orbit draws in to 0.669 m by 20 s, within 0.2% of exp(−λ t) m, its angular momentum 0.81696 kg m²/s kept, its period 7.69 s down to 3.46 s; lunar laser ranging's Ġ/G = (4 ± 9) × 10⁻¹³ per year excludes Dirac's G ∝ 1 / t by 81 σ |
| ARISTOTLES_WORLD | A2.3, R = 10 kg/s | stones of 1 kg and 2 kg thrown at 10 m/s across and up fall straight down at 0.982 and 1.964 m/s, equal distances in equal times; folio 107v's power 2.01414 ± 0.00365 excludes Aristotle's 1 by 278 σ |
| FOUR_AXES_ORBITS | A1.14, four axes | launches at 99% and 101% of the circular speed, in the x-y and z-w planes, reach 0.723 m and 1.217 m by 6 s, every law kept; Eöt-Wash finds 1 / r² down to 52 μm, so no extra axis larger than about 30 μm |
| DIRECTIONAL_INERTIA | A2.21, δ = 0.5 | 1 N pushes give 1 m/s² along x, 0.667 m/s² along y and 33.7° for a push at 45°; ½ v · M v = 1.667 J matches the work where ½ m v² reads 1.444 J; Drever's Δm/m < 5 × 10⁻²³ excludes δ = 0.5 by 10²² times |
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

## The lessons of batch 2

The lessons in `docs/notes/tier_notes/` point here; each section below is the lesson's text on its universe, its numbers
read from the preset's run.

### A G that changes in time (A5.2, Tier 5)

Our rule: G is CODATA 2018's 6.67430 × 10⁻¹¹ m³ kg⁻¹ s⁻², the same at every moment. The bend: G = G₀ exp(λ t), with
λ = Ġ / G a plain rate within −1 and 1 per second. `Gravitation.at` sets G at each step's middle, t + dt / 2; the
step's impulse then differs from the exact integral of G over the step by (λ dt)² / 24 of itself, since

∫ exp(λ s) ds over the step = dt exp(λ t_mid) sinh(x) / x, x = λ dt / 2, and sinh(x) / x = 1 + x² / 6 + …,

and a step whose share passes a thousandth of G's measured range, 6.6 × 10⁻⁵, is refused. A planet's G M and a
catalogue system's are measured or fixed now, and refuse the bend; so does `scene.set_planet` while it holds.

What the universe does. The pull stays along the line between the bodies, so h = r v_t is kept at every moment
whatever G does. On a round orbit G M / r² = v_t² / r, so G M r = h², and with h kept r G is kept: a growing G draws
every orbit in as 1 / G, and the period 2π √(r³ / (G M)) falls as 1 / G². A body that starts on the circle has no
radial velocity while the circle it should follow already shrinks at λ r, so it swings about that circle at the
orbit's rate ω with an amplitude near λ r / ω. GROWING_G runs λ = 0.02 per second: ω = 0.8170 rad/s at the start, an
amplitude of 2.4%, and the run reads r = 0.88347 m at 5 s against the guiding 0.90484 m, and 0.66903 m at 20 s
against 0.67032 m, while the angular momentum reads 0.81696 kg m²/s throughout. Energy is withdrawn: the potential
energy −G(t) m₁ m₂ / r changes at fixed places, and a law that changes in time keeps no energy (Noether).

What our universe's measurement says. Dirac's large-number hypothesis (Nature 139, 323, 1937) has G fall as 1 / t,
Ġ / G = −1 / t₀ = −7.25 × 10⁻¹¹ per year with Planck's age of 13.787 ± 0.020 billion years. Dirac's G falls, where
this universe's grows; the orbit's response is the same law with the sign turned, r G kept. Lunar laser ranging fits
the Moon's orbit to ranges timed since 1969 and finds Ġ / G = (4 ± 9) × 10⁻¹³ per year (Williams, Turyshev and
Boggs, Phys. Rev. Lett. 93, 261101, 2004). Dirac's value lies 81 σ from it, disagreement; ours, zero, lies 0.44 σ
from it, agreement. The preset's evidence rows give all three.

### Aristotle's world (A2.3, Tier 2)

Our rule: a net force F gives a mass m the acceleration F / m. The bend: the medium's resistance R, 0 kg/s in ours,
else surely above 0 and at most 10⁶ kg/s, and then a net force gives a body the velocity v = F / R at every moment.
`closed_form.aristotle_velocity` holds the law and `closed_form.checked_resistance` its range; the scene's step reads
the bend on the line that chose the World, and under it moves each body with a mass by forward Euler on
x' = F(x) / R. That step's error is the integral over the step of (F(x(s)) − F(x₀)) / R; a body's pushes are constant
through a step and its weight changes by at most m dg over the places it crosses, so its place is widened by
|m| dg dt / R. The calculator, whose closed form is F = m a, follows no body; a rigid body, a spring, a charge, a
collision and gravitation between bodies are refused.

Aristotle stated the law as proportions: the speed of a falling body as its weight, and inversely as the thickness of
the medium (Physics IV.8, 215a-216a; De Caelo I.6). Its modern reading is v = F / R with F the weight m g. Three
consequences follow at once, and ARISTOTLES_WORLD runs them with R = 10 kg/s on the Earth's real pull, 9.8202 m/s² at
10 m up. A thrown stone loses its throw the moment it leaves the hand: stones thrown at 10 m/s across and 10 m/s up
read no motion across at 1 s. A heavier stone falls faster in proportion: 0.98202 m/s for 1 kg, 1.96404 m/s for
2 kg. A constant force covers equal distances in equal times: the light stone is at 9.01798, 8.03596 and 6.07192 m at
1, 2 and 4 s. No momentum and no energy is kept: the system's momentum goes from (30, 30) to (0, −4.91011) kg m/s at
the first step.

What our universe's measurement says. Galileo's folio 107v, about 1604, gives the distances a ball rolled down a
plane in eight equal times; fitted as d = c t^b, b = 2.01414 ± 0.00365, its σ from the table's scatter about a power
law. Aristotle's b = 1, read from the run's fall, lies 278 σ from it, disagreement; Newton's b = 2 lies 3.9 σ from it,
in tension, within what the folio's reading and the ball's start may hold. Galileo's plane dilutes the weight to a
constant force along it, so it tests the same law the falling stones do. The thrown stone's parabola in ours, 15.092 m
high and 27.715 m long, is Two New Sciences' Fourth Day.

### A space of four axes (A1.14, Tier 1, run at Tier 5)

Our rule: a scene has one axis, two or three. The bend: the most axes a scene may have, 3 or 4. Tier 1's `Vector`
holds any number of quantities from the start (spec Rule 8), so the bend opens `Scene._checked_axes` and nothing in
the vector code: a four-axis scene is chosen while it holds no body and no field, and holds bodies with a mass and
gravitation between them. Two checks change with it. The scene's gravitation takes the power d − 1 from the number of
axes, and a bend of A5.3 to another power is refused there. The laws' check that a pull is the gradient of an energy
took its curl, defined in two or three axes; in d axes it takes the d(d − 1)/2 parts ∂F_j/∂x_i − ∂F_i/∂x_j of the
exterior derivative, all zero for a gradient since second partial derivatives commute, of which the curl in three
axes is the dual.

Why 1 / r³. Gauss's law fixes the flux of a mass's field through any closed surface about it. A point mass's field
points inward with one size at a distance r, so that size times the area of the sphere of radius r is the same for
every r. The sphere's area grows as r² in three axes (4π r²) and as r³ in four (2π² r³), so the pull falls as 1 / r²
in ours and as 1 / r³ there. The scene keeps Newton's pull at 1 m: G M m (1 m) / r³.

What the universe does. The radial equation r̈ = (h² − K) / r³ has the turning and the pull falling off alike, so
r² = r₀² + (h² − K) t² / r₀² exactly, and only the exact circle is bound for long: a body a little slow falls
to the centre, winding round infinitely often (Cotes's spiral), a body a little fast leaves along a straight line.
FOUR_AXES_ORBITS launches two 1 kg bodies 1 m from 10¹⁰ kg, in the x-y and z-w planes, which meet only at the origin,
at 99% and 101% of the circular speed 0.81696 m/s. By 6 s the slow one is at 0.723 m and the fast one at 1.217 m,
each within its ranges of the hand's place, with energy and momentum kept. Ehrenfest drew the conclusion in 1917
(Proc. KNAW Amsterdam 20, 200, 1918): in more than three axes neither planets nor atoms bound by such a law are stable.

What our universe's measurement says. The planets' orbits close to within the precessions general relativity
accounts for, which among power laws only the inverse square and the spring allow (Bertrand 1873). At short range, Lee, Adelberger, Cook, Fleischer and
Heckel (Phys. Rev. Lett. 124, 101101, 2020) found the pull between test masses follows 1 / r² down to 52 μm, which
bounds any extra axis gravity spreads into to below about 30 μm at 95% confidence.

### Inertia that depends on direction (A2.21, Tier 2)

Our rule: a body's inertia is one number, so a net force gives an acceleration along itself. The bend: δ, a plain
number above −0.5 and at most 1, and the mass is the tensor M = m (1 + δ ŷŷ). `closed_form.acceleration` takes δ beside
the signs of A2.2 and gives a = M⁻¹ F; every call of it in the scene reads the bend, and the scene steps every body
with a mass by the World, since a particle's own step divides by one mass. The inverse follows from ŷŷ ŷŷ = ŷŷ:

(1 + δ ŷŷ)(1 − δ / (1 + δ) ŷŷ) = 1 + (δ − δ / (1 + δ) − δ² / (1 + δ)) ŷŷ = 1,

so a = (F − ŷ (F · ŷ) δ / (1 + δ)) / m, in vector operations alone.

What the universe does. DIRECTIONAL_INERTIA pushes three 1 kg bodies with 1 N, δ = 0.5: along x they reach 1 m/s²,
along y 0.66667 m/s², and at 45° the acceleration (0.70711, 0.47140) m/s² points 33.69° from x. By 2 s the 45° body
has taken 1.66667 J of work, which ½ v · M v matches and ½ m v², 1.44444 J, does not: the quantities a mass tensor keeps
are M v and ½ v · M v. A body's weight stays m g, so in a field along y it falls at g / (1 + δ), and bodies no longer
fall alike in every direction. Space gains a preferred direction, so turning an experiment changes its result, and
angular momentum, which comes from the freedom to turn, is no longer kept.

What our universe's measurement says. Cocconi and Salpeter (1958) proposed that inertia drawn from the Galaxy's matter
would differ toward its centre. Hughes, Robinson and Beltran-Lopez (Phys. Rev. Lett. 4, 342, 1960) and Drever (Phil.
Mag. 6, 683, 1961) watched lithium-7 nuclei precess in a field the Earth's turning swung against the Galaxy, and saw no
splitting: Rañada's review (arXiv:gr-qc/0402120, 2004) quotes Δm / m below 5 × 10⁻²³ for Drever, with no
confidence level, and a bound's verdict reads allowed or excluded (docs/guides/data.md). The preset's evidence rows read δ = 0.5 from the run,
excluded by 10²² times, and ours, 0, allowed.
