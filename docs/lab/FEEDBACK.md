# Lab ledger: the owner's notes on presets, explainers, lessons, walkthroughs, the guide and the sandbox

This ledger lists every note the owner has given on the presets, their explainers, the lessons (`docs/tier_notes/`),
the walkthroughs (`docs/walkthrough/`), the guide pages (`docs/guide/pages/`) and the sandbox (`viz/`), with its state
in the repository on 2026-11-14. It is the lab lane's first step (owner note 132; `docs/plans/consolidation.md`
section 3a). Branch `lab/ledger`, cut from `origin/main` at `b891b525`.

Each state is read from the repository in this pass. Met: the note's requirement holds in the code or the text as
it stands. Partly: part of the requirement holds, and the evidence names what is missing. Unmet: the requirement does
not hold, or its file or feature does not exist.

The counts come from `simulation.presets.ALL` (545 presets, 38 tiers with presets) and from greps of
`docs/tier_notes/`, `docs/walkthrough/`, `docs/guide/pages/`, `simulation/`, `viz/` and `tools/`. A lesson link is a
preset key that occurs as a whole word in the lesson file of its tier. The sources are the owner's notes of
2026-10-07, 2026-10-08, 2026-10-09 and 2026-10-11 (the last holds items 58 to 134), `CLAUDE.md`, `HANDOVER.md`,
`docs/plans/worlds.md`, `docs/plans/rigor_sweep.md`, `docs/plans/consolidation.md`, `docs/guides/project-style.md`,
`docs/guides/style-guide.md` and the reviews in `docs/reviews/`.

Ids run L1 to L54 across all the themes. A note that touches two themes sits under the first.

## 1. Worlds and families

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L1 | owner_notes_2026-10-11.md item 69; worlds.md section 6, rule 1 | Each topic is a family of presets: the base case, the historical apparatus, a sweep, the coupled effect, the breakdown, the alternate universe; advanced tiers get more. | partly | `Preset` has no family field (`simulation/presets/preset.py`, `__slots__`). Per tier, presets that call `scene.bend` (alternate universes) occur in tiers 1, 2, 4, 5, 7, 8, 9, 10, 11a, 11c and 12; history modules in tiers 0, 2, 3, 8 and 11a; a loop in the builder (a proxy for a sweep) in 14 tiers. No tier records all six kinds. |
| L2 | owner_notes_2026-10-11.md item 69; worlds.md section 6, rule 2 | A preset is a world first, with the proof's minimal model inside it as a check beside the world. | partly | 142 of 545 presets set an `evidence` function (`Preset.evidence`); 403 set none. |
| L3 | owner_notes_2026-10-11.md item 69; worlds.md section 4 | The benchmark worlds W1 to W8 (the Millennium Bridge, Galileo's workshop, a break at billiards, the solar system 1600 to 2100, Millikan's apparatus, the optical bench, a river with obstacles, a star's life) expressible in under about 100 lines, with the guarantees. | unmet | 0 of 8 built. The word "millennium" occurs in one preset module (`MILLENNIUM_BRIDGE_AS_MEASURED`, three masses on springs). |
| L4 | owner_notes_2026-10-11.md item 69; worlds.md section 3 | A total, typed world language with parts, bounded generation, materials, fields, rules and events, controllers, instruments and a narrative track. | unmet | `simulation/language/` does not exist. `docs/plans/language.md` is the design. |
| L5 | owner_notes_2026-10-08.md item 6 | The same scenario under different regimes, side by side wherever a pair exists: Newtonian against Einstein, classical against quantum, rigid against elastic, instant against retarded. | partly | 5 presets set `compare` (`Preset.compare`), in tiers 0 (2), 1, 2 and 3. |
| L6 | owner_notes_2026-10-09.md item 14 | A complex preset: a mission end to end, from the launch at the surface through the parking orbit, translunar injection, lunar orbit and the return; Apollo 11 against its mission report by preference. | unmet | The word "apollo" occurs in 3 preset modules. No preset is a launch-to-return sequence, and `docs/plans/mission.md` is the plan. |
| L7 | owner_notes_2026-10-09.md item 27 | A preset shows one part of a larger solution as a complete scenario of its own: the gravity turn alone, the Hohmann transfer alone, the entry corridor alone. | partly | "Hohmann" occurs in 1 preset module. "Gravity turn" and "corridor" occur in none (greps of `simulation/presets/`). |
| L8 | owner_notes_2026-10-09.md item 26 | A preset names the tiers its physics draws on, and each capability is built in the tier that owns it. | partly | `Preset.tier` holds one integer. The tiers a preset draws on are not recorded. |
| L9 | owner_notes_2026-10-09.md item 45 | Every cause in a scene (mass, charge, a field's strength, a force law, the norm) is settable at any moment of a run from a general setter; effects follow from causes. | partly | Per-object editors exist (`viz/bodies_panel.py`, `viz/body_editors.py`) and bodies can be dragged (`viz/app.py`, `edit_dragged`). A general setter of causes was not located in this pass. |
| L10 | owner_notes_2026-10-09.md item 13 | Every simulation runs; where a proof does not reach a case, the run goes on, flagged as outside the proof, with the reason shown. | partly | Flags and the Laws table exist (`viz/law_warnings.py`, `viz/assumptions_panel.py`). The flagged-run mode the owner set in item 81 is absent (L47). |
| L11 | CLAUDE.md, "The owner's standing directives"; HANDOVER.md section 6 | Presets cover every scenario a tier names. | partly | 38 tiers have presets. Tier 18b has a lesson (`docs/tier_notes/tier18b.md`) and no preset. |

## 2. Explainers

Each explainer follows the template of `docs/guides/project-style.md`, section "The explainers": the question, the
calculator's answer, "In the scene", the moments (t = ...), "What it shows", "Try", "Build it yourself" and "Sources".
The explainers are in `simulation/presets/explainers/`, one file per preset key.

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L12 | CLAUDE.md, "explainers for every preset"; project-style.md, "The explainers" | Every preset has an explainer. | met | 545 of 545 presets have `explainers/<KEY>.md`; the folder holds 545 files. |
| L13 | project-style.md, "The explainers" | Each explainer keeps its sections. | partly | Headings missing: "Sources" in 72 files, "Try" in 41, "The question" in 8, "The calculator's answer" in 12, "In the scene" in 12, "What it shows" in 14, "Build it yourself" in 13. |
| L14 | project-style.md, "The explainers" | The moments (t = ...) give the numbers the sandbox shows at that moment, each checked by running the preset. | partly | 471 of 545 explainers hold a "t = " line; 74 hold none. The check by running is not recorded in the repository. |
| L15 | CLAUDE.md, "numbers read from runs"; worlds.md section 6, rule 4 | Every figure an explainer quotes is read from the run, not typed. | partly | 43 explainers contain the literal "9.8" followed by a non-digit. `BALL_FROM_A_MOVING_CART` holds 9 such occurrences and `GALILEOS_CHORDS` holds 3 (L22). Which are the value of g and which are given speeds was not sorted in this pass. |
| L16 | worlds.md section 6, rule 4; owner_notes_2026-10-11.md item 69 | The explainer is the run's narrative, keyed to its events and times: at each moment what happens, why, and what to compare. | unmet | The template is set-up first ("The question", "In the scene"). No event track exists (`simulation/language/` is absent), so the explainers cannot key their text to events. |
| L17 | rigor_sweep.md section 8, backlog | The "At t =" lines fail the phrasing check in NEWTONS_DROPS, NEWTONS_BLADDERS and SKYDIVER; a Tier 0 explainer gives "At t = 3.001 s" where its run notices the return at 2.995 s. | unmet | Open in the backlog of 2026-10-19; the check was not re-run in this pass. |
| L18 | owner_notes_2026-10-09.md item 32 | A graphics library of shapes and conventions (arrows, labels, scale bars, exaggeration marks, dimension lines, angle arcs, axes), built once and used by every figure; each figure generated from a sandbox run by a script in its own directory. | unmet | No scale-bar or dimension-line code in `viz/` (grep). `docs/tier_notes/figures/` holds one SVG. |
| L19 | owner_notes_2026-10-09.md item 30 | Colour is magnitude: a vector's length and a scalar field's value are shown by colour wherever the view's dimension equals the space's. | unmet | `viz/vector_arrows.py` sizes arrows by `magnitude` (lines 153 and 182); no colour mapping of a magnitude was found by grep of `viz/`. |
| L20 | owner_notes_2026-10-09.md item 31 | A height view for every field: a 3D viewer in which a scalar field or potential is height, and each vector's magnitude rises from its base point; in 3D the projections on the coordinate planes, each with its own height view. | unmet | No height view: greps of `viz/` and `simulation/` for "height view", "heightfield" and "height map" find none. The word "height" in `viz/projection.py` names a view's frame. |

## 3. Reviews that judge presets and explainers

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L21 | docs/reviews/rigor-g1-p12.md, item 1 | The explainer CLIFF_LAUNCH solves with the g of its run, not 9.8 m/s². | met | 0 literal "9.8" occurrences; 3 of "9.820". |
| L22 | docs/reviews/rigor-g1-p12.md, item 2 | BALL_FROM_A_MOVING_CART and GALILEOS_CHORDS: each figure read against its run with `tools/run_preset.py`. | partly | 9 and 3 literal "9.8" occurrences remain. The check against the run is not recorded in the repository. |
| L23 | docs/reviews/rigor-g1-p12.md, item 3 | `simulation/presets/tier1_handedness.py` takes g from the planet record or keeps the literal with its reason. | met | 0 occurrences of "9.8" in that module. |
| L24 | docs/reviews/docs-tier-notes-format.md, item 2 | Preset names and assumption ids are kept as written, not turned into mathematics (LAUNCH_45 became LAUNCH₄5). | partly | 14 tier-note files contain subscript digits. Whether a preset key or an id is still altered was not checked in this pass. |
