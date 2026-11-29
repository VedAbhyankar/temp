# Renderings: the films that show what the engine can do

A running list of films to make, kept with `films.md`, which holds their pipeline and form: a script of Scene calls or
a preset key, a layout in `viz/film/` that draws readings, the physics in `engine/`. Each film is rendered by
`tools/film.py` into `~/Desktop/renderings/<date>_<name>/` with its script, log, stills and README. Ideas are added
here as they come; a film made moves to the table at the end.

## What a film of this project shows that another engine's would not

1. The number on screen is the run's, with its range. A readout is a proven range or a labelled estimate, read
   from the run, beside the historical measurement with its σ and the verdict (agrees within 3σ, disagrees beyond 5σ).
   A film can end on that verdict.
2. A law is a switch. The same world side by side with a law bent (inverse-cube gravity, four axes, negative
   mass, restitution above 1, a world without the displacement current), so the viewer sees why our universe's
   laws are what they are.
3. Idealisations named and relaxed. A rigid body that moves at once against one that waits for sound; a pull
   that acts at once against one that arrives at c.
4. Exactness as spectacle. Event-driven gases where every collision is at its exact moment, and proven ranges
   that grow until the proof gives out. The moment where certainty ends is drawn.
5. History restaged. The apparatus as built, the figures as recorded, the run beside them: Halley's return,
   Neptune found from Uranus's drift, Foucault's pendulum, Millikan's drops, Joule's paddle.
6. Two terms read apart. Where a law is a sum (the bound field and the light, kinetic and potential energy,
   heat and work), the film draws the parts in their own colours from the law's own terms.

## Flagships, in the order to make them

| # | Film | Tier | World (preset or new) | What it shows | New pieces |
| --- | --- | --- | --- | --- | --- |
| 1 | Time run backwards | 12 | `REVERSED_GAS` | six copies of one gas turned round at 10 to 80 ps; each disc coloured by whether its proven range still holds it; the early turns come home, the late ones dissolve into the gas | a reading of each disc's range width; a six-panel layout |
| 2 | Saturn's rings | 7 | a new world: the preset `ICE_SPHERES_AND_SATURNS_RINGS` holds one sphere on a floor (checked 2026-10-19, `build/film-saturn` at 95538ff9, unmerged) | ice spheres colliding with e = 0.32 v^-0.24 (Bridges 1984) settle from a thick cloud into a thin sheet; the energy lost to heat on screen | a world of a few hundred spheres held to the ring plane by the planet's vertical pull, colliding by A7.23, as Scene calls; then the layout on `build/film-saturn` |
| 3 | The falling slinky | 8, 9 | `FALLING_SLINKY`, `SLINKY_ON_THE_MOON` | the bottom hangs still until the news of the release reaches it at the coil's speed of sound; a rigid rod beside it falls at once | side-by-side layout |
| 4 | Two pendulums that part | 10 | `DOUBLE_PENDULUM_TWINS` | twins started 10^-9 rad apart separate; the proven range of each grows until it covers the whole circle; the Lyapunov time read from the run | a pendulum layout with range bands |
| 5 | A magnet in a copper pipe | 11b | `COPPER_PIPE_BRAKE`, `COPPER_PIPE_STACKS` | Levin's pipe: the magnet drifts down at terminal speed, the eddy currents drawn as rings that follow it | a pipe layout with the currents |
| 6 | The tennis racket flips | 6 | `TENNIS_RACKET_FLIP` | turning about the middle axis flips every few turns; the angular momentum fixed in space, Poinsot's ellipsoid rolling on its plane | a 3D layout |
| 7 | Orbits near a black hole | 15b | `BLACK_HOLE_ORBITS`, `MERCURY_PERIHELION` | zoom-whirl rosettes, the innermost stable orbit, the plunge; then Mercury's 43″ a century beside Clemence's residual | an orbit layout with the effective potential |
| 8 | Light from a dipole | 11c | `DIPOLE_RADIATES` | the light layout of the pair film on an oscillating dipole: the bound field near it, the light peeling off in loops | the light layout's view as a shot option |
| 9 | The chirp | 15d | `HULSE_TAYLOR_DECAY`, `GW150914_CHIRP` | the pulsar's cumulative periastron shift against the data, then GW150914's chirp with its sound as the film's audio | an audio track in the recorder |
| 10 | Other universes | 2, 5 | `INVERSE_CUBE_SPIRAL`, `FOUR_AXES_ORBITS`, `NEGATIVE_MASS_RUNAWAY` | three panels: orbits that spiral in, orbits that cannot close in four axes, a pair that chases itself forever | a three-panel layout |
| 11 | Domains | 17c | `ISING_QUENCH`, `ISING_ONSAGERS_TEMPERATURE` | a lattice quenched below Onsager's temperature: domains grow and coarsen; the Binder crossing read from the run | a lattice layout |
| 12 | Neptune from Uranus's drift | 5 | `NEPTUNE_INVERSE_PROBLEM` | Uranus's residuals, Le Verrier's predicted planet, Galle's find 52′ away | a sky-and-residuals layout |

## Every tier

The flagships above, then one or more for every tier, so the gallery covers the scope.

- Tier 0. The range as a picture: a body on a line with its proven band, binary64 and the range arithmetic side by
  side; the Patriot clock's drift to its 0.34 s (`PATRIOT_CLOCK`).
- Tier 1. Norms as worlds: a circle under the taxicab and the maximum norms, the same orbit in each (`MANHATTAN_SPEEDS`).
- Tier 2. Newton's laws bent: negative mass on a spring, direction-dependent inertia, Aristotle's world, in panels.
- Tier 3. The energy ledger: a roller coaster with drag, its kinetic, potential and heat as flowing bars; Joule's
  paddle warming the water (`JOULES_PADDLE`).
- Tier 4. Newton's cradle and the cradle that gains (`CRADLE_THAT_GAINS`); Goddard's 1926 rocket shedding mass.
- Tier 5. Halley's comet returning as Clairaut computed it (`HALLEYS_COMET_RETURNS`); the tides of spring and neap
  (`SPRING_AND_NEAP_TIDES`); capture into orbit; the integrators' phase-space patches.
- Tier 6. The racket (flagship 6); Foucault's pendulum at the Panthéon with the floor turning under it.
- Tier 7. Saturn's rings (flagship 2); dominoes on ice (`DOMINOES_ON_ICE`); a stack dropped (`STACKED_BALL_DROP`).
- Tier 8. The slinky (flagship 3); the stack of ten coming to rest (`STACK_OF_TEN`); Amontons's string and weight.
- Tier 9. The Tacoma twist (`TACOMA_TWIST`); the Millennium Bridge and its crowd locking in step
  (`MILLENNIUM_BRIDGE_CROWD`).
- Tier 10. Two pendulums that part (flagship 4); a thousand copies fanning out; Poincaré sections filling
  (`DOUBLE_PENDULUM_SECTIONS`).
- Tier 11a. Millikan's drops falling and rising (`MILLIKANS_DROP_FALLING_AND_RISING`); field lines and
  equipotentials of a dipole (`DIPOLE_FIELD_LINES`).
- Tier 11b. The copper pipe (flagship 5); Faraday's ring of 1831; Lenz's law reversed, the runaway (`LENZ_REVERSED`).
- Tier 11c. The pair (made); the dipole (flagship 8); Thomson's kink as a charge stops; a pulse through the
  absorbing layer; the slow-light universe.
- Tier 11d. Young's slits from waves to rays (`YOUNGS_DOUBLE_SLIT`); Newton's rings; the negative-index universe.
- Tier 12. The blast (made); the engine (made); time run backwards (flagship 1); Brownian grains and Perrin's
  rings (`PERRINS_RINGS`); the demon who never forgets.
- Tier 13a. The lid-driven cavity's vortices against Ghia's profiles (`LID_DRIVEN_CAVITY`); a dye diffusing.
- Tier 13b. Light clocks and the twins' world lines; a flight at 0.9 c through a field of stars (aberration).
- Tier 14a. An electron through two slits, dot by dot, the pattern growing; a packet tunnelling, its phase as hue.
- Tier 14b. Hydrogen's states as clouds; the Balmer lines on a spectrum beside NIST's.
- Tier 14c. Stern and Gerlach's two spots (`STERN_GERLACH_SILVER`); the CHSH sum climbing past 2 to 2√2 as pairs
  arrive (`BELL_CHSH`), with Hensen's figure.
- Tier 14d. The black body's curve sliding with temperature, the ultraviolet catastrophe beside it, FIRAS's points
  on 2.725 K (`BLACK_BODY_FIRAS`); a white dwarf near Chandrasekhar's limit.
- Tier 14e. The valley of stability as a landscape of binding energies; alpha decay's tunnelling and
  Geiger–Nuttall's line.
- Tier 15a. GPS without relativity, its position error growing 11 km a day (`GPS_CLOCKS`).
- Tier 15b. Black hole orbits (flagship 7).
- Tier 15c. Starlight bent by the Sun at the 1919 eclipse, the stars' shifts against Dyson, Eddington and
  Davidson's plates.
- Tier 15d. The chirp (flagship 9).
- Tier 16a. Klein's step and zitterbewegung, the packet's two parts.
- Tier 16b. Hydrogen's levels splitting as α is turned up in other universes.
- Tier 17a. The Casimir plates, the modes counted between and outside.
- Tier 17b. The electron's anomaly order by order, the digits locking against Fan 2023.
- Tier 17c. Domains (flagship 11).
- Tier 17d. The Z's line shape for two, three and four kinds of neutrino against LEP's points.
- Tier 18a. The supernovae building the Hubble diagram, Einstein–de Sitter against ΛCDM (`SUPERNOVAE_ACCELERATE`);
  universes of different Λ expanding side by side.
- Tier 19. The Sun as a polytrope against the standard solar model (`SUN_AS_A_POLYTROPE`); Eddington's limit.

## Across tiers

- A5 relaxed. Three panels: contact at the speed of sound (the slinky), gravity at c (the Sun's pull arriving
  late), electromagnetism by retarded fields (the pair), each beside its instantaneous twin.
- Our universe and its neighbours. A reel of every alternate universe in the presets, each with the law it bends.
- The verdict reel. Every comparison with history in the project, each as a run beside its measurement, ending on
  its σ.

## Made

| Film | Script | Rendered |
| --- | --- | --- |
| Stirling's engine | `films/stirling.py` | 2026-10-19 |
| A point blast | `films/blast.py` | 2026-10-19 |
| Light from a pair | `films/pair_light.py` | 2026-10-19 |
| Time run backwards (flagship 1) | `films/reversed_gas.py` | 2026-10-19 |
| The falling slinky (flagship 3) | `films/slinky.py` | 2026-10-19 |
