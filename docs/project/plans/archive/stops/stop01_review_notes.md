# Stop 1: notes for the review

Findings the build sprints reported and left for the stop's Opus review (`docs/project/stop.md`, step 13). Each row
names the preset or module, the finding, and the decision of the review.

| Preset or module | Finding | For the review | fixed in |
| --- | --- | --- | --- |
| HEAD_ON | The try "start together" hangs: the run never ends when the trains start at one place | find the cause (a meeting at t = 0) and fix it in the watch, then restore the try | `0145a4c7`: the run ends at once when the trains never meet; the try is restored |
| AIR_PREVIEW | lands at 34.107 m; the spec's calculation with step 1e-4 s gave 34.088 m | check that the run's range holds 34.088 m, or explain the difference |  |
| HUYGENS_THEOREMS_ON_CIRCLES | the stop reads 6.012 m/s for the spec's 6 m/s at 0.3335 s (the step overshoots the event) | locate the event inside the step, as the watches do | `65a17414`: no reading changes; the stop is the noticing step, and the explainer states it |
| TAXICAB_CIRCLE | the path readout ignores the norm (A1.26): the taxicab speed 10 m/s is worked by hand | the readout reads the scene's norm | `67149637`: the Stone's speed reads 10 m/s (was 7.07107 m/s) |
| MIRROR_HELIX | accepts the switch to two axes although its helices climb along z (A1.14 should refuse); its first turn (t = pi s) is past its 3 s stop | the check of `Scene.set_axes`; the stop moved past pi s if the readings change by decision | `2035e8f6`: `set_axes(2)` refuses a path with a z |
| RIGHT_HAND_WHEEL | at 3 s the wheel has made 0.955 of a turn (2 rad/s for 3 s); the spec's list said 1.5 | the spec is wrong; the explainer is right |  |
| NEWTONS_POLYGON | `polygon_path` extends the last side past the period | fix at the cause | `73b1ba49`: the readings past the period change (the polygon closes at its period) |
| GALILEOS_FOLIO_107V fit | the fitted scale's range widened from 7e-15 to 7e-14 when a bare `math.sqrt` became the project's outward-rounded one | the wider range is the proven one; compare_runs does not cover these rows |  |
| TIMED_FINISH | the verdict is registered at step 0.01 s only; the 0.001 s and 0.05 s verdicts were read from runs | register them or say why not |  |
| CRUISING_ON_A_LATTICE | 100 000 steps, about 30 s: marked slow | a fast path for the lattice, or accept |  |
| A_WORLD_WHERE_THE_AXES_TALK | the coupling rate written `rad/s` because the language could not parse `1/s` | rewritten with `1/s` on stop01/language |  |
| registry checks | A0.22, A0.23 and A0.31 are not cited in `Scene.step`, which the registry names as their enforcer (fails on the integration base too) | cite each id on the line of its check, or correct the registry | `1e7e3022`, `8268b3db`: each cited on the loop line of `Scene._step_once`, which the registry now names |
