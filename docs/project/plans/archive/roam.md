# Worlds to enter: the immersive simulation

Written 2026-10-17 and rewritten 2026-10-18 by the coordinating session from the owner's notes (items 115, 120 and 121).
The project ends in a simulation the reader enters: a world seen and handled from inside, in the first person, at any
scale the physics reaches, made of the same engines, laws, records and presets the book teaches from. Einstein's
thought experiments, a rocket to the Moon, a gas seen molecule by molecule, a star's core: each is one world among
many, and none of them is the design. This plan sets out the design: the parts of the system, how a reader uses it,
and the stages at which each part arrives.

## 1. The vision

Every preset in the project becomes a place. The reader steps into it as an observer with a body and senses, moves
through it, looks at anything, measures anything with an instrument, builds and changes things, slows or speeds time,
shrinks to see molecules or grows to see orbits, bends a law and watches the world answer, and steps out with every
number they saw carrying its range and its model. Worlds come premade (the historical laboratories, the solar system,
the experiments of the book), generated from laws and a seed (a planetary system, a terrain, a gas), or built by the
reader. The world is the physics. The picture is a view of it.

## 2. The structure

Six layers, each with one job. A layer computes only what its job needs and asks the layer below for the rest; the
picture computes no physics (CLAUDE.md, rule 1).

| Layer | Its job | Exists today |
| --- | --- | --- |
| 1. The engines | step the laws with ranges: every tier's physics | the reference engine, Tiers 0 to 19 |
| 2. The world | what exists and which laws hold where: bodies, materials, fields, regions, generators, events | the Scene and its presets; the world language planned (`worlds.md`) |
| 3. The regimes | which model runs each region at the scale and accuracy asked for, and the model error of that choice | partly: each tier's models and their stated limits |
| 4. The observer | a body with senses and instruments; what reaches it and what it can read | the readings layer, the past-cone solve (2026-10-18) |
| 5. The perception | the readings turned into what the senses receive: light, sound, touch, and the instruments' displays | the Qt sandbox's views (two dimensions) |
| 6. The front end | drawing, sound, controls, the reader's hands | the Qt sandbox; a three-dimensional client to come |

### Layer 2: the world

A world is a description, written in the world language (`worlds.md` section 3): what it contains, which laws hold
(and which are bent, item 81), what generates content (a rule and a seed), what happens on its own (scheduled events,
item 58), and what the reader may change. Three sources of worlds, all in the same form:

- premade: every preset of every tier, the historical laboratories the book tells (Galileo's ramp, Cavendish's
  balance, Faraday's ring, Millikan's drops, Davisson and Germer's crystal), the solar system from its ephemeris, the
  thought experiments;
- generated: a rule applied to a seed, stated in the world language, so a generated world is a reproducible run (a
  planetary system formed by the laws of Tier 5, a terrain from a noise field with materials, a gas at a temperature);
- built: what the reader makes inside a world, saved as a world.

### Layer 3: the regimes

The same world holds different physics at different scales. A region is run by the model whose stated limits the
region's scale and the observer's needs satisfy, and the choice is shown: a gas is a continuum with a pressure until the
observer shrinks to where the molecules are resolved, and then it is discs or spheres in collision (the passage of
`discrete_to_continuous.md` made something the reader lives through). An orbit is Newton's until the clocks need 15a's
metric. A crystal is a lattice of springs until the light that probes it has a wavelength near its spacing. Each switch
is an assumption with an id, its criterion computed, its model error carried, and the world tells the reader when it
switches. The regimes also set levels of detail: a far moon moved by its ephemeris, a near rock integrated body by body,
chosen so the declared error stays inside the world's tolerance.

### Layer 4: the observer

The reader is a world line with a body and instruments. The senses are instruments with their own limits: the eye a
photon detector with a resolution, a spectral range and a frame time. The inner ear an accelerometer and a gyroscope.
Touch a force gauge. A clock that reads proper time.

Further instruments are picked up in the world: a ruler and radar, a telescope, a microscope, a spectrometer, a
thermometer, a Geiger counter, a compass, an interferometer, a detector screen. What the observer can know is what
reaches it along its world line (the past light cone), and what an instrument can resolve. At scales where nothing can
be seen directly (an atom, a nucleus) the world is met through the instruments that probe it (a detector's clicks, a
spectrum, a scattering pattern), as physics meets it.

### Layer 5: the perception

The readings become what the senses receive: the light that arrives (from where each body was, shifted, aberrated,
bent, dimmed), the sound that arrives (at its speed in the medium), the forces the body feels, each instrument's display.
Two pictures are always available and can stand side by side: what the observer perceives, and what the observer's
frame says is the case now. Every percept carries the model that made it and its error.

### Layer 6: the front end

A three-dimensional client draws what layer 5 gives it and sends the reader's actions back as Scene calls. It runs apart
from the engines and talks to them over a local connection, so the same world runs behind the Qt sandbox, a browser view
and a game-engine client. Its choice (a browser with WebGL, an open game engine such as Godot) is made by a trial at
stage 1. The protocol between them is fixed first, so the client can change later.

## 3. How the reader uses it

A session in any world:

1. Enter. From any preset, any passage of the book, or a world list, the reader steps in. The world starts paused,
   with the reader at a place the world names (the bench of the experiment, the bridge of the ship).
2. Look and move. Walk, fly or drift by the world's own means (feet on a surface, thrust in space, a camera that is
   itself an observer). The view is the eye's. The head-up display shows the senses' readings with their ranges.
3. Inspect. Point at anything to see what it is: its mass, its velocity, the forces on it, the model that runs it, the
   assumptions in force there, the ranges of each figure. The same panels the sandbox has, attached to the object.
4. Measure. Pick up an instrument and use it; its reading is the measurement, with its least count and range.
5. Make and change. Place a body or apparatus from a catalogue of parts and materials (a ramp, a pendulum, a magnet, a
   tank, an engine, a detector), join parts into machines and craft, set initial conditions, schedule changes. In
   creative mode, bend a law and see the world answer (item 81).
6. Time. Pause, step, slow, speed up, and rewind: a world's past is its recorded run. Time runs at the rate the error
   budget allows. When a frame cannot be computed inside the tolerance, the world's time slows, and the display shows
   the slowing.
7. Scale. Shrink or grow, and the regimes switch with a message naming the passage and its model error: from the gas
   to its molecules, from a planet's surface to its orbit, from a wire's current to its electrons.
8. Leave and keep. Save the world as it stands (a world description, its seed and the code's hash), share it, or step
   back to the preset or the book passage it came from.

## 4. The kinds of world it covers

The structure covers every tier; these are instances, chosen to show its range:

| Scale | A world | What the reader does there |
| --- | --- | --- |
| a bench | Galileo's ramp, Atwood's machine, a pendulum clock, the falling slinky | time the balls with a water clock, then with the engine's clock; change the slope; see the slinky's foot wait for the news |
| a room | Faraday's laboratory, Millikan's apparatus, a two-slit screen | move the magnet and watch the needle; balance a drop; watch single detections build the pattern |
| a gas | a box of molecules | shrink until the molecules show; watch pressure become collisions; run it backwards |
| a landscape | a planet's surface with real gravity, an atmosphere and terrain | walk, throw, build a tower until it fails, fly a glider |
| a craft | a vessel built from parts, launched, flown to orbit, docked, landed | the full n-body pull against a patched-conic plan, with the plan's model error |
| a system | the solar system from the ephemeris, generated planetary systems | fall freely around the Earth; ride beside a light ray toward c; take a gravity assist |
| extreme gravity | a neutron star, a black hole | watch clocks slow and the sky bend; see where the weak-field model fails |
| the very small | an atom, a nucleus, met through instruments | a spectrum's lines as the levels change; scattering off a nucleus |
| the very large | the universe's expansion, a star's interior | run cosmic time; follow a photon out of the Sun |
| bent universes | inverse-cube gravity, four axes, restitution above one | live where our laws are replaced and see why ours are what they are |

## 5. Rigour inside the experience

- Every number the reader sees comes from an instrument or a reading and carries its range. Inspecting it shows its
  model, its assumptions and their ids, and its error.
- The picture is labelled as illustration where it is one (pixels, a finite star catalogue, a sky box); the instruments
  give the measurement.
- A model past its limit refuses on the line of its check, or in creative mode records the lift (item 88), and the
  world shows the reader where and why.
- A world, generated or built, is a reproducible run: its description, its seed and the code's hash.

## 6. What it rests on, and what must be built

| Piece | State | Built where |
| --- | --- | --- |
| The engines' physics, Tiers 0 to 19 | on `main` | done; Phase A's rest (`archive/phase_a_rest.md`) widens it |
| Speed for live worlds | the reference engine is too slow for large worlds live | Phase R's numerical backend; the compiled port (item 85) |
| The world language | designed (`archive/language.md`, `worlds.md`), unbuilt | Phase R |
| Regimes and levels of detail | each model's limits stated; no switching yet | a new layer, after the world language |
| The observer | past-cone solve and readings (2026-10-18) | the `Observer` body, its senses and instruments |
| Perception | two-dimensional views in Qt | light, sound and touch from readings; relativistic and curved light from 13b and 15c |
| The protocol and the client | none | stage 1's trial; then the chosen client |
| Catalogues of parts and materials | records for materials in part (densities, friction, restitution) | a catalogue per kind of part, each a dataset record |
| Assets | none | scripts that build meshes and textures from data (elevation, albedo), kept as local files |

## 7. Stages, and what the reader can expect at each

1. Step into a preset (end of Phase A). Any existing preset can be entered in the first person from a recorded run: a
   free camera that is an observer, the head-up display of senses with ranges, inspect on anything, the "seen" and
   "now" pictures side by side, time scrubbed back and forth. Small worlds (a bench, a room, flat spacetime) only.
   The protocol is fixed and the client chosen by trial here.
2. Live small worlds (Phase R begins). Worlds of a few hundred bodies run live: walk and fly, place objects and
   apparatus from the catalogue and run them, pause and inspect, creative mode's bends. The solar system at the level
   of orbits.
3. Scale and regimes (Phase R). Shrinking and growing with regime switches and their model errors. Levels of detail by
   the error budget. Craft built from parts and flown; atmospheres and terrain; extreme gravity's light.
4. Generated and authored worlds (Phase B). Worlds written in the world language and generated from seeds: planetary
   systems, landscapes, laboratories; saving and sharing. The book's passages each with a world to enter.
5. Depth (Phase B onward). Many-body and quantum regions met through instruments, the cosmos over its history, and the
   other platforms (a headset) if the owner wants them.

At each stage the reader gets a working whole: a smaller world that works completely comes ahead of a large world
that half works.

## 8. Decisions this plan leaves open, with the way each is settled

- The client: decided by a trial at stage 1 (a browser view and a game-engine view of the same recorded world), on
  frame rate, ease of drawing ranges, and the work of keeping it apart from the physics.
- The frame budget against rigour: settled per world by its tolerance; the world's time slows before its error grows.
- How far down the scales go live: settled by Phase R's measured speeds; below that, regions are met through recorded
  runs and instruments.
- Several readers in one world: left for Phase B.

## 9. Prior work to read before building

Kerbal Space Program (craft from parts and orbital flight), Minecraft (a world built and generated from blocks),
Universe Sandbox and Space Engine (generated universes), A Slower Speed of Light and OpenRelativity (MIT Game Lab,
2012), Real Time Relativity (Australian National University, 2007), Velocity Raptor, and Weiskopf's work on
relativistic visualisation. Each is read and cited before its idea is used, with what this project adds stated against
it: the ranges and models on every percept, the regimes that switch with scale and announce it, the seen against the now,
and the same engines and presets the book teaches from.

## 10. The first sprints, at stage 1

1. The protocol: what the readings send for one frame (bodies, percepts, instrument readings, each with its ranges and
   model), and what the client sends back (actions as Scene calls).
2. The `Observer` body with eye, clock and accelerometer, its readings tested against closed forms (free fall reads
   zero; a body in uniform motion is seen where the past-cone solve says).
3. A recorded run of one bench preset and one spacetime preset sent over the protocol. Two minimal clients (browser,
   game engine) drawing it with the head-up display and inspect. The trial's verdict recorded.
4. "Enter" added to the sandbox and to the book's "In the simulation" blocks for the worlds stage 1 covers.
