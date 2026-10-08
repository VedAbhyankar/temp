# The walkthroughs

A walkthrough takes the reader through one tier in the sandbox, preset by preset, in an order where each step builds on the last. For each preset it says how to load it, what is on screen and what to press, and at each moment that matters it sets the number worked by hand from the formula beside the number the sandbox prints. It covers every control the tier adds, builds a scene by hand, and closes with the tier's limit, shown in the sandbox and recorded by a test that fails as expected.

## Two ways in

**The sandbox**, `python3 -m viz`, is where the walkthroughs happen. Its Presets panel lists every preset by tier; highlight one and its explainer fills the Explainer panel, and **Load (replaces the current scene)** builds it. `python3 -m viz --preset KEY` starts the sandbox on a preset, and `--run` runs it to its stop. The sandbox also builds scenes by hand: File > **New scene** starts a line, a plane or space, and every edit is one of the Scene's public calls, the calls each explainer's "Build it yourself" shows.

**The lessons window**, `python3 -m viz.lessons`, sets each tier's notes beside a live scene. The contents list every tier's lesson with its presets beneath it; in the lesson's text, a preset's name is a link that loads it, and the scene is driven by the sandbox's own views, time bar, Explainer, Events, Compare and Readings. `python3 -m viz.lessons --lesson N` opens at tier N's lesson. Building a scene by hand stays in the sandbox: **Open in the sandbox** starts it on the scene shown.

## The tiers

| Tier | Walkthrough | What the tier adds in the sandbox |
|---|---|---|
| 0 | [Bodies on one line, on one clock](tier0.md) | Bodies on a track with a given acceleration, forward Euler with its declared error, watches and events with proven windows, the graphs, the Error tab and Compare; 15 presets. |
| 1 | [Motion in a plane and in space](tier1.md) | Vectors in two and three axes, the plane and the solid view, velocities typed as a speed and angles, watches along an axis, relative motion, and the pointer; 18 presets. |
| 2 | [Forces and masses](tier2.md) | Bodies with a mass moved by named forces, a = F/m, the field and the weight it gives, pairs of forces, forces scheduled to change or end; 16 presets. |
| 3 | [Work, energy and power](tier3.md) | The Energy tab and graph: kinetic and potential energy, each force's work against the change in kinetic energy, power, and forward Euler's drift; 17 presets. |
| 4 | [Momentum, impulse and collisions](tier4.md) | Bodies with a radius, elastic collisions and collisions that stick, the Collisions tab, and the system's momentum; 18 presets. |
| 5 | [Gravitation and integrators](tier5.md) | Gravitation between bodies, symplectic Euler and velocity Verlet beside forward Euler, orbits, and the system's energy where no calculator is; 13 presets. |
| 6 | [Rotation and rigid bodies](tier6.md) | Rigid bodies with a shape, an angle and a spin, turned by torques, with angular momentum and rotational energy; 5 presets. |
| 7 | [Shapes that touch](tier7.md) | Static bodies, contact mode and restitution, each contact's points, normals and pushes drawn over the plane, the Contacts tab; 9 presets. |
| 9 | [Springs, swings and a push that takes time](tier9.md) | Springs, dashpots, drives and contact springs, chains with their normal modes, slinkies, strings, a body's material and the rigid limit's band; the Springs page and the coils drawn in the plane and in space; two bent universes; 16 presets. |
| 10 | [One function for every motion](tier10.md) | Systems in generalized coordinates from L, the phase view (the system, its phase portrait, Poincaré's section, its path in 3D), twins, sections, the Laws table from Noether's symmetries, a turning Earth, Lagrange's points; 11 presets. |
| 11a | [Charge, static fields and the Lorentz force](tier11a.md) | Bodies with a charge, sources of E and B (point charges, shells, wires, loops, magnets, uniform fields), the Charges page, the lines of E and B and the equipotentials drawn over the view, Boris's step; 21 presets. |
| 11b | [Induction and circuits](tier11b.md) | Rings whose current is a state, magnets carried into them, Faraday's ring, brakes of copper, the generator and the transformer, circuits of L, R and C, ramped solenoids and the betatron; the Circuits page and the induced-E overlay; the energy law with the field's energy and the heat booked; 10 presets. |
| 11c | [Fields that move](tier11c.md) | Maxwell's equations on a Yee grid: sheets, a lesson mode of half-steps, pulses, wakes, antennas, a dipole and a cavity, retarded fields of driven charges, the third law with the field's momentum, and two what ifs; 10 presets. |
| 13b | [Bodies near the speed of light](tier13b.md) | Einstein's mechanics chosen before a run, each body's own clock and its watch, flashes of light, collisions that weigh their heat, Newton's model error, a what-if speed of light; 10 presets. |

Each walkthrough ends with a pointer to the next.

## The walkthroughs, the tier notes and the explainers

The three kinds of page answer three questions. **The tier notes**, `docs/tier_notes/tierN.md`, are each tier's lesson: the scene the previous tier could not handle, the mathematics, the physics and the simulation that answer it, the assumptions the tier makes, and its limit. They are argued in full and read in the lessons window. **The explainers**, `simulation/presets/explainers/KEY.md`, are each preset's page: its question, the calculator's answer, the moments to watch, what it shows, what to try, and the code that builds it; the Explainer panel shows each beside its scene and marks the paragraph for the moment on the clock. **The walkthroughs** join the two in the sandbox: which preset to take next, which control to press, and the sandbox's printed text at each moment.

Text in `code` in a walkthrough is copied from the sandbox as it prints it, read from a run of the preset at the moment named; a number outside code is worked by hand. The words and the terms follow `docs/STYLE.md`, and the terms are defined once, in [Tier 0's walkthrough](tier0.md), and used plainly after it. Each tier's commits carry its walkthrough, kept current with them: when a preset's step changes, its numbers in the explainer and the walkthrough are read again from the sandbox.
