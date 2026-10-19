# Films: scenes rendered from the engine's own calls

Written 2026-10-19 by the coordinating session from the owner's note of that day (item 124).

The first two films came from scripts that took one engine class each (`HardDiscGas`, `YeeGrid`) and did the
rest themselves: the scene's setup, the charges' paths, the charge-conserving deposit, the shock radius, the
Sedov–Taylor fit, the energy books and the drawing. The owner's point: a film is the first form of the scripting
language of item 57, a scene stated in the project's own calls, so a film's script should hold nothing but those
calls and the shots. Everything else goes into the project, each piece in its layer.

## 1. The layers

| Layer | What a film needs from it | Where |
| --- | --- | --- |
| engine | every law and method: the gas, the Yee grid, the charge-conserving deposit of a moving charge (Esirkepov 2001), a charge's path in a uniform magnetic field, the Sedov–Taylor law with its source | `engine/tier12_*`, `engine/tier11c_*`, `engine/tier13b_*` |
| simulation | the scene built by Scene calls (`add_gas`, `add_heat_engine`, `add_grid`, `add_charge`, scheduled changes), presets, and every reading a frame shows (radial profiles, a shock's radius, a fit with its estimate, temperature, pressure on a piston, work and heat books) | `simulation/`, `simulation/presets/` |
| viz | the film's frames, drawn from the scene's readings alone, in the film's theme; no physics | `viz/film/` |
| tools | the recorder: a film's script in, a directory of film, stills, log and README out | `tools/film.py` |

## 2. A film's script

A Python file of two parts, and nothing else:

1. the scene: Scene calls, or a preset's key and the calls that change it;
2. the shots: the span of the scene's clock, the frame rate, the layout (which views and readings, where), the
   captions and their times.

`python tools/film.py <script> --out <dir>` runs the scene on its clock, asks the viz layer for each frame, and
writes into `<dir>` the film, the stills at the shots' marks, the run's log, the script itself and a README with
the commit, the command, the readings at the end and the assumptions in force. The directory goes where the owner
asks (`~/Desktop/renderings/<date>_<name>/` for now). A script stays short; a film that needs a line of physics
in its script has found a missing call, and the call is added to the project.

## 3. The theme

Films are drawn dark (the cinematic look the owner chose for them, 2026-10-19); the sandbox keeps dark text on
white. Brightness on a log scale with its range stated, tint by a sign, bloom, glowing bodies with trails, captions
in a light face, readouts in a fixed face. A picture that illustrates (a glow, a trail) is labelled as such in the
README, the readings are the measurement.

## 4. The sprints

| # | Sprint | Result checked by |
| --- | --- | --- |
| F1 | `viz/film/`: the recorder, the frame loop on the scene's clock, the theme, the layout of views; `tools/film.py` | the existing preset STIRLING_ENGINE rendered as a film whose script is its key and its shots |
| F2 | the gas views for films: discs by kinetic energy, the piston and walls, the P–V loop from the heat engine's records, the temperature strip | the Stirling film, with every number read from `HeatEngineSystem`'s records |
| F3 (done 2026-10-19) | Tier 12: radial profile and shock-radius readings; the Sedov–Taylor law (Taylor 1950, Sedov 1959) for two dimensions as a named function with its source; a preset BLAST_IN_A_GAS | the blast film from a script of Scene calls only |
| F4 (done 2026-10-19) | Tier 11c: a charge driven round an arc (`retarded.Arc`); Lienard and Wiechert's law split into its two named terms (`retarded.field_terms`), the proven field their sum; a float estimate of the retarded time for pictures (`retarded_time_estimate`); the reading `film_readings.light_frame`; the layout "light". Changed from the plan: the owner found the grid film's field and light hard to tell apart, and the grid holds only their sum; the two terms draw them apart exactly, for point charges in space, so the film reads the retarded field and the grid's charge-conserving deposit waits for a film that needs the grid | the pair-light film from `films/pair_light.py`, Scene calls only; the terms' sum within the proven field's range; no field outside the start's light sphere (`tests/test_tier11c_arc_light.py`) |
| F5 | the scripts of F1 to F4 gathered as the first examples of item 57's language, with what each call lacked recorded in `worlds.md` | the four films made again from their scripts |
