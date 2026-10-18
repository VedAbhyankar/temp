# Roaming a world as its observer

Written 2026-10-17 by the coordinating session from the owner's note of that day (item 115), as a first plan for the end
of the project: a world the reader moves through in the first person, as the observer of Einstein's thought
experiments (riding beside a ray of light, falling freely in a closed box), or as a ship in open space, up to large
generated worlds a reader can walk, build in and run experiments in. The reader plays the measuring instrument, which a
person already is: an eye that counts photons, an inner ear that reads acceleration, a pulse that keeps time.

## 1. The idea in the physics

An observer is a world line with instruments on it. What it can know is what reaches it along that line:

- a clock, which reads proper time τ along the world line;
- an accelerometer, which reads proper acceleration, zero in free fall whatever the gravity around it (the equivalence
  principle: Einstein's "happiest thought" of 1907);
- a gyroscope, which keeps its direction by Fermi–Walker transport, so that a turning or orbiting observer sees the
  precessions (Thomas, de Sitter, Lense–Thirring) as readings;
- an eye or a camera, which registers the light that arrives now: each body is seen where it was when the light left
  it, the intersection of its world line with the observer's past light cone, shifted in colour (Doppler and
  gravitational shift), in brightness and in direction (aberration), and bent by mass on the way (lensing);
- rulers and radar: a distance in the observer's frame is a radar time, light out and back, halved.

The roaming world shows two pictures the reader can switch between and see side by side, and their difference is the
first lesson: what the observer sees (the light arriving now) and what the observer's frame says is the case now (the
events on its plane of simultaneity). Seeing a fast rod is not measuring it (Terrell 1959, Penrose 1959: the contracted
rod looks rotated, and its length is unchanged to the eye).

The two thought experiments of the owner's note are worlds of their own:

- Riding beside a light ray. The ship accelerates toward c and the reader watches the sky: aberration crowds the stars
  ahead, Doppler turns them blue, the clocks of the world behind run slow as the ship sees them. The ship never reaches
  c: the engine refuses it on the line of A13.1, and the world says why in two ways, the energy that grows without bound
  and Einstein's own argument that a light wave at rest beside you would be a field no Maxwell equation allows
  (Einstein, Autobiographical Notes, 1949; the citation read before use).
- Falling freely. The reader stands in a closed room. On the ground the accelerometer reads g; in free fall it reads zero
  and a dropped ball floats beside the hand; in a ship accelerating at g it reads g again, and nothing inside the room
  tells the ship from the ground until the room is large enough or the run long enough for the tide (two balls falling
  toward the centre come together) to show, with that criterion computed: the room's size against the distance over
  which the field changes at the instruments' least count. This is a passage from the local to the global, and is
  stated the way `discrete_to_continuous.md` states its passages.

## 2. What exists that it builds on

- The Scene, its bodies and laws through Tier 19, the presets as worlds (`worlds.md`), creative mode's bent laws.
- Tier 13b's four-vectors, boosts and `readings.spacetime`; `spacetime_views.md`'s cones and simultaneity.
- Tier 11c's retarded solve (Liénard and Wiechert), which finds a source's retarded time: the same solve finds where a
  body's world line meets the observer's past light cone.
- Tier 15a's clocks in the weak field, 15b's geodesics, 15c's null geodesics and light's delay: what the eye sees near
  a mass and near a black hole.
- Tier 6's rotation and Tier 5's ephemeris worlds (the solar system), Tier 7 and 8's contact and friction (walking,
  standing, building).

## 3. The design

### The observer in the engine

An `Observer` is a body of the Scene with a world line, its instruments and its controls (thrust as a proper
acceleration, turning as an angular velocity, both in its own frame). It is stepped with the rest of the world by the
same integrators and carries the same ranges. Every instrument's reading is a quantity with its range, so the head-up
display shows proven or labelled figures: τ ± its range, the accelerometer's reading, the radar distance.

### What the eye sees, in the readings layer

The view computes no physics (CLAUDE.md, rule 1). The readings layer produces, for each frame of the observer's proper
time, the list of what arrives: for each body, the retarded event, its direction in the observer's frame after
aberration, its Doppler and gravitational factor, its brightness factor; in curved spacetime, the direction a null
geodesic arrives from (15c). That list is the frame's data; the renderer draws it. The renderer's own pixels are an
illustration (labelled so); the instruments are the measurement.

### The renderer

A first-person three-dimensional view. Two routes, in order:

1. In the browser (WebGL through a small library such as three.js, loaded locally per the assets rule), fed by the
   readings over a local socket from the running simulation, or from a recorded flight. This route also serves the book's
   interactive figures.
2. Inside the Qt sandbox (PySide6, the present viz) through its three-dimensional module, for the same data, once the
   browser route has fixed the data format.

Controls: thrust and turn, the rate of proper time against the reader's wall clock (pause, slow, fast), the switch
between seen and simultaneous, instrument panels toggled on and off, bodies picked to show their own clocks and world
lines, and every control also a Scene call.

### Time and speed

The reference engine is too slow to run a rich world live with its ranges. Three answers, used in turn:

1. Flight as a plan: the reader pauses, sets the thrust programme, the engine computes the flight with its ranges, and
   the reader flies the recorded flight at any speed (render time does not matter; owner's item 69).
2. Live with a budget: Phase R's numerical backend steps the world in real time; each frame's step keeps the declared
   error inside the run's tolerance, and when it cannot, the world's time slows and the error stays inside it. A
   recorded flight can be replayed through the reference engine to check it.
3. The compiled port (item 85) for large worlds.

## 4. The worlds, in order of build

| Stage | World | Physics it needs | When |
| --- | --- | --- | --- |
| W0 | Flat empty space with beacons and clocks; the ship flies recorded flights; seen and simultaneous side by side | 13b, the past-cone solve | Phase A's end, beside `spacetime_views.md` |
| W1 | Riding toward a light ray: aberration, Doppler, the refusal at c | 13b, A13.1 | with W0 |
| W2 | Einstein's room: ground, free fall, accelerating ship; the tide at scale | 5, 15a | Phase A's end |
| W3 | The solar system from the ephemeris: orbit (weightless), land, walk on a planet's surface with its pull | 5, 6, 7, 8 | Phase R (live) |
| W4 | Near a mass and a black hole: the sky bent, clocks slowed, light delayed | 15a to 15c | Phase R |
| W5 | Generated worlds: star fields and planetary systems made by physics (the stars of Tier 19, orbits from Tier 5), terrain of blocks with materials (density, friction, restitution) where the reader builds apparatus (a pendulum, a ramp, an Atwood machine) and runs it in place | all, the world language (`worlds.md` section 3) | Phase B |
| W6 | The bent universes as places to visit: inverse-cube gravity, four axes, restitution above one | creative mode | Phase B |

## 5. Rigour inside a game

- Every number on the screen comes from an instrument and carries its range; nothing on the screen is a number the
  renderer computed.
- Each world states its assumptions and their limits, as every preset does; a world past a limit refuses (or, in
  creative mode, records) on the line of the check.
- The renderer's approximations (pixels, a finite star catalogue, a sky box) are named as illustration; the instruments give the measurement.
- Generated worlds are generated by laws from seeds, recorded with the seed and the code's hash, so a world is a
  reproducible run.

## 6. Prior work to read before building

A Slower Speed of Light and OpenRelativity (MIT Game Lab, 2012), Real Time Relativity (Savage, Searle and McCalman,
Australian National University, 2007), Velocity Raptor (Testtube Games), and for generated worlds Space Engine and
Universe Sandbox; for the relativistic rendering, Weiskopf's work on special-relativistic visualisation. Each is read and
cited before its idea is used, and what this project adds is said against it: the ranges on every reading, the seen
against the simultaneous, and the same engine and presets the book teaches from.

## 7. The first sprints, when the time comes

1. The past-cone solve as a named function in the readings layer, with a test against a closed form (a body at rest, a
   body in uniform motion: the seen position is the retarded one, the aberration angle the formula's).
2. `Observer` with clock and accelerometer; the free-fall reading zero within its range in Tier 5's field.
3. A recorded flight of W0 written to a file of frames; a minimal browser viewer that draws it, with the head-up
   display.
4. W1 and W2 as presets with their explainers.

## 8. The ambition: Kerbal Space Program's depth, with this project's rigour

The owner's note of 2026-10-17 (item 120) sets the bar for the advanced worlds: immersion of the kind Minecraft gives,
at the depth of Kerbal Space Program. The reader builds a craft from parts, flies it, docks, lands and walks, in worlds
that are premade (the solar system, the historical missions) or generated, and every part of it is physics the book
teaches. What it takes, beyond sections 3 and 4:

- Craft from parts. A craft is a set of rigid bodies joined by joints that flex and break (Tiers 6 to 8, with the joints'
  stiffness and strength from material records); engines with thrust, mass flow and specific impulse (Tsiolkovsky, Tier
  4's body that sheds mass); tanks that drain; staging that drops mass; control by torque, gimbal and reaction wheels.
  The parts are a catalogue of records (mass, inertia, thrust curve, drag shape, heat tolerance).
- Flight. Orbits by the full n-body pull of the ephemeris (Tier 5), not Kepler's patched conics: the reader sees where a
  patched-conic plan departs from the true path, with that departure computed as the plan's model error. Manoeuvre
  nodes as planned impulses with their ranges; transfer windows, gravity assists and the Moon's capture as the
  mission plan (`mission.md`, Apollo 11 end to end) shows them.
- Atmosphere. Drag and lift from the density profile of a standard atmosphere record, heating on entry (Tier 12's heat
  and Tier 13a's flow at the level the run's tolerance permits, with its model error), terminal speed, parachutes.
- Surfaces. Terrain from elevation data for real bodies (the Moon, Mars) and generated terrain for invented ones;
  contact and friction of landing legs and wheels (Tiers 7 and 8); walking in low gravity.
- Speed and the light delay. At the speeds a reader reaches by cheating time, relativity's clocks and the light delay
  of communication with home (15a, 11c) are on; in creative mode the laws bend (item 81).
- The instruments as the game's display. Altitude, speed, apoapsis, the clock: each a reading with its range, so a
  landing is decided on ranges (the touch of item 108), and a plan says how sure it is.

How it is built: the physics stays this project's engines (the reference engine to verify, Phase R's fast backend and
the compiled port of item 85 to run live), with levels of detail chosen by the run's declared error (a far moon moved by
its ephemeris, a near craft integrated part by part), and the error budget kept inside the tolerance by slowing the
world's time when it must. The front end is a game engine fed by the readings over a socket, an open one such as Godot
(chosen after a trial against the browser route of section 3; it computes no physics, as the viz rule says).
Assets (meshes, textures) are built by scripts from data where they can be (planets from elevation and albedo maps) and
kept as local files.

The order: section 4's W0 to W2 stay first. A craft-and-orbit world (one rocket, the Earth and the Moon, a launch to orbit
and a landing) is the first world at this depth, after Phase R gives a live engine; then docking, Mars, and the
generated systems of W5.
