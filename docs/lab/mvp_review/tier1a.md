# The milestone review: Tier 1 presets, first half (A to MONKEY_AND_HUNTER)

The presets of `worlds/tier1/` whose names sort up to MONKEY_AND_HUNTER.scene, each opened in the sandbox at its
start, mid-run and at its stop, its program and explainer read, its run and its sweep row checked (owner note 169).

| Item | What I opened and saw | Verdict | The defect and the fix |
|---|---|---|---|
| ACCELERATION_OFF_CENTRE | Rim on a 2 m circle at 0, 0.5, 1, 1.5 and 3 s; program; explainer; sweep 0/92 slow, max 13 ms | fixed | The preset showed the whole acceleration with its x and y components, and the overlay hid the (dv/dt) T and (v²/ρ) N parts whenever the acceleration was shown, so the split the explainer is about was never drawn; "strobe 0.25 s" drew nothing on a prescribed path; the osculating circle, drawn dashed over the path, made the trace read as a calculator path, and its radius line hid the N arrow; the N label chip lay on the body's name. The program now shows position (no acceleration arrow), so the two parts draw, labelled 2 and 18 m/s² at 3 s; strobe removed; the explainer's moments read the two dotted arrows and their sum. Shared fixes in viz/path_overlay.py below. |

## Shared defects

| Where | Defect | Fixed or open |
|---|---|---|
| simulation/language/tables.py | The sandbox's import checked 279 programs, re-parsing the TOML tables 31 814 times: 63 s before the window opened. | Fixed: each table file's text is parsed once a process; 23 s. The rest is the checker's own passes (each program parsed about nine times, stance.py's node walks): open. |
| viz/path_overlay.py | The tangential and normal parts of a path's acceleration were hidden whenever the whole acceleration was shown; on a circle the osculating circle was drawn dashed over the path itself; the radius line in the path's colour hid the N arrow; an arrow's label chip ignored the names already placed. | Fixed: the parts are drawn at the acceleration arrow's own scale when it is shown (the sides of the rectangle whose diagonal it is), dotted so they read apart from the dashed whole; no osculating circle on a circle path; the radius line faint grey; the chip takes the first corner of the tip clear of the view's names. tests/test_viz_paths.py 12 passed. |
| Prescribed paths | A program's `strobe` draws no marks for a body on a prescribed path (the strobe reads scene.objects(), which holds no path riders). | Open. |
