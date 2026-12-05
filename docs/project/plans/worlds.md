# Worlds: the simulation, the presets and the lessons, and the language that writes them

Written 2026-10-12 by the coordinating session from the owner's note of that evening (`owner_notes_2026-10-11.md`,
item 69). It states the problem, the objective at the end of the project, the measure of progress, and the rules that
start now. It extends `archive/language.md` (the scene language, item 57), `platforms.md` and `tier15_onward.md` (Phases A, R
and B).

## 1. The problem

The owner's judgement: the presets, the sandbox and the simulations are lacklustre; the lessons are blocks of text
that explain an effect roughly and then point to a preset as if issuing a certificate; the account of a preset as it
runs is thin. The more advanced the physics, the more effects interact, and the more presets and the meatier lessons
it needs.

What the repository shows:

- A preset is the smallest scene that carries the proof's number. `MILLENNIUM_BRIDGE_AS_MEASURED` is three point
  masses on springs, each beside its closed form (A9.25); the crowd is a dashpot of −(N/2) × 300 N s/m. The bridge,
  the walkers, their gait and their falling into step are absent. The number is right and the world is missing.
- A lesson mentions its presets in one sentence each, usually with the run's figures: of 405 presets, most are linked
  once, from a paragraph written around a derivation. The run is the appendix of the argument.
- An explainer lists the scene's settings and then a short "Look" list. It narrates the setup; it does not narrate
  the run: what happens at 3 s, why the curve bends there, what to compare.
- The sandbox draws points, lines and a few overlays on a 2D canvas built for checking. Most scenes hold one to ten
  bodies.
- Every run is stepped live in the window, so a scene is sized to run in real time.

The causes are design choices that served the first phase well: the scene is the proof's minimal model; each tier
adds a capability (a force, a constraint, a field) and no composable parts (an assembly, a material, an agent, an
instrument); the lesson is organised around the derivation; the renderer is a debugging view; real time caps the
size.

## 2. The objective at the end of the project

A reader opens a world that they recognise as the phenomenon itself: the Millennium Bridge on 10 June 2000 with its
crowd, Millikan's drops drifting in the microscope's field, Jupiter's moons as Galileo drew them night after night.
The world is computed by laws the reader can read, at the tier that licenses them, with every number proven or
labelled, set against the historical data in standard uncertainties. It is told as it unfolds: at each moment the
account says what is happening, why, and what to compare, with the figure drawn from the run. The reader changes the
world by editing its program, and the program is short.

Stated as a problem: how complex a world can a short, readable program express, such that the engine runs it with its
guarantees (proven ranges, enforced assumptions, a reproducible record) and the player shows it well? The answer is
measured by the benchmark worlds of section 4.

## 3. The world language

`archive/language.md` designs a declarative scene language with no loops or branches. Worlds need more, and the extra power
must leave the guarantees intact. The design rule: a total, typed language. Every construct terminates, every
expression carries its dimension, and the compiler still knows each statement's tier and assumptions, so a world's run
stays provable and its record reproducible.

What a world program can say, beyond `archive/language.md` sections 3 and 4:

1. Parts and assemblies. A parametrised definition (`part pendulum(length L, bob m)`) instantiated with arguments; an
   assembly of parts joined by the constraints of Tier 8 (a bridge deck of beam segments, a Newton's cradle, a
   pulley train). Definitions are non-recursive, so expansion terminates.
2. Bounded generation. `for i in 1..15: pendulum(L = g * (60 s / (51 + i))^2 / (4 pi^2))` (Berg's fifteen pendulums);
   the bound is a literal or a dimensionless expression the compiler evaluates.
3. Materials and media. Named sets of properties with their sources (ice at 170 K, steel's speed of sound, air at
   20 °C with its viscosity), from `simulation/datasets/`.
4. Fields and continua. The grids of Tiers 9, 11c, 13a and 14a as world objects with their boundary rules (the dye's
   grid and the cavity's flow are already Scene systems).
5. Rules and events. `when contact(ball, floor): ...`, `while speed(drop) < v_t: ...`, scheduled changes that
   superpose (item 58). A rule's body is a list of Scene calls; rules cannot create unbounded numbers of objects.
6. Agents and controllers. A walker's gait as an oscillator with a phase response (Strogatz et al. 2005); a
   spacecraft's guidance law (`mission.md`); a thermostat; a Maxwell's demon. A controller is a typed expression of
   the state, evaluated each step, whose output is a force, a torque or a switch.
7. Instruments. What is measured, by what, with what resolution, lag and noise: Galileo's water clock, Millikan's
   stopwatch and reticle, a photogate, LIGO's strain. The run records the instrument's readings beside the true
   state, so the lesson can show the experiment as it was performed.
8. The narrative track. `at event bounce(3): show v, energy; say "..."`, `at t = 5 s: compare sway with Dallard`; the
   explainer becomes this track, keyed to the run's events, with every quoted figure read from the run.

Each tier adds vocabulary to the language as it adds capability to the engine, and the language's tier statement
refuses a world that uses vocabulary beyond it. Presets, the sandbox's "save as program", the book's problems and the
lessons' embedded runs are all world programs, round-tripped to Scene calls (`archive/language.md`, goal 9). The language is
parsed in `simulation/language/` with the standard library; worlds of Phase B size run on the numerical backend of
Phase R, chosen by the program's size.

## 4. The measure: benchmark worlds

Progress is the list of these worlds that are expressible in under about 100 lines and run with the guarantees. Each
names the engine and language features it needs.

| World | What it holds | Needs |
| --- | --- | --- |
| W1 The Millennium Bridge, 10 June 2000 | the south span as a beam with its first lateral modes; 600 to 2000 walkers, each a gait oscillator coupled to the deck's motion; synchrony emerging above the critical crowd; the sway against Dallard et al.'s records | assemblies, generation, agents, Tier 9 beams, instruments |
| W2 Galileo's workshop | the inclined plane, the pendulums, folio 116v's table, the water clock with its weighing and its observer's reaction time | parts, Tier 8 rolling, instruments with noise |
| W3 A break at billiards | 16 balls with sliding, rolling and spin, cushions, the cue's impulse; Coriolis's theory (1835) | Tiers 6 to 8, events |
| W4 The solar system, 1600 to 2100 | the planets and moons from an ephemeris, Kepler's and Galileo's observations as instruments, eclipses and transits predicted, a mission with guidance (`mission.md`) | Tier 5, 15b, controllers, long runs |
| W5 Millikan's apparatus | drops in air with Stokes's drag and Cunningham's correction, Brownian motion, the plates' field switched, charges changed by ionisation, the observer's timing | Tiers 11a, 12, rules, instruments |
| W6 The optical bench | a lamp's finite coherence, slits, lenses, a screen, photon counts building the pattern (Tonomura 1989) | Tiers 11d, 14a, instruments |
| W7 A river with obstacles | dye and a cylinder's wake at Re from 40 to 1000, the vortex street's Strouhal number against data | Tier 13a, Phase R backend |
| W8 A star's life | collapse, ignition, the main sequence, a white dwarf beside Sirius B | Tiers 14d, 14e, 19, Phase R backend |

## 5. The player

The owner's ruling: render time does not matter. The run and its showing are therefore separated. The run is the
engine's, at whatever speed the world needs, and writes a record sampled for display. The player is a local HTML page
built by a script (assets stay local files): it plays the record smoothly at any speed, scrubs, draws in 3D, overlays
vectors and frames (the views of item 54 and the owner's notes on vectors), shows the instruments' readings and the
graphs, and speaks the narrative track. Live simulation in real time stays item 62's goal for Phase B; the player
needs none of it.

Decided (2026-10-12, item 71): the player draws in 3D with three.js, a pinned version vendored as one local file
under `viz/vendor/` with its MIT licence and a checksum that a test verifies. Hand-written WebGL would cost weeks for a
weaker renderer. The library touches no number: the player draws a recorded run, computes no physics (an architecture
test checks it), and falls back to the 2D canvas where WebGL is absent. CLAUDE.md rule 1 binds `engine/`; the
library lives in `viz/`.

## 6. Rules that start now

From Phase A onward, every tier and a rework sprint for each closed tier:

1. A topic gets a family of presets: the base case; the historical apparatus at the fidelity the tier allows; a sweep
   across the parameter that matters; the coupled effect the next tier adds, shown failing; the model's breakdown;
   the alternate universe that bends its assumption. Advanced tiers, where more effects interact, get more.
2. A preset is a world first. The proof's minimal model stays inside it as a check (the closed-form shadow beside the
   world), and the world around it is as rich as the tier licenses.
3. A lesson is built around its runs. Its sections: the phenomenon and its history with the data; the model, derived;
   the run told stage by stage, each stage with its figure from the run, the numbers at that moment and what to look
   for; the variations, each a preset of the family; where the model fails and what the next tier needs. The preset
   is the spine of the lesson.
4. The explainer is the run's narrative, keyed to its events and times, and every figure it quotes is read from the
   run.

## 7. Phasing

- Now, in Phase A: the rules of section 6 for every new tier, and one rework sprint per closed tier (presets into
  families, the lesson rebuilt around its runs), done by Haiku and judged by an Opus review.
- Phase R: the recorder and the player; the world language's core (sections 3.1 to 3.5) over the existing Scene
  calls; every preset printed as a program.
- Phase B and the end of the project: agents, instruments and the narrative track (3.6 to 3.8), the numerical
  backend for size, and the benchmark worlds W1 to W8, each with its lesson told along its run.
