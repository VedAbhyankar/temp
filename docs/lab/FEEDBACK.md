# Lab ledger: the owner's notes on presets, explainers, lessons, walkthroughs, the guide and the sandbox

This ledger lists every note the owner has given on the presets, their explainers, the lessons (`docs/notes/tier_notes/`),
the walkthroughs (`docs/lab/walkthrough/`), the guide pages (`docs/lab/guide/pages/`) and the sandbox (`viz/`), with its state
in the repository on 2026-11-14. It is the lab lane's first step (owner note 132; `docs/project/plans/archive/consolidation.md`
section 3a). Branch `lab/ledger`, cut from `origin/main` at `b891b525`.

Each state is read from the repository in this pass. Met: the note's requirement holds in the code or the text as
it stands. Partly: part of the requirement holds, and the evidence names what is missing. Unmet: the requirement does
not hold, or its file or feature does not exist.

The counts come from `simulation.presets.ALL` (545 presets, 38 tiers with presets) and from greps of
`docs/notes/tier_notes/`, `docs/lab/walkthrough/`, `docs/lab/guide/pages/`, `simulation/`, `viz/` and `tools/`. A lesson link is a
preset key that occurs as a whole word in the lesson file of its tier. The sources are the owner's notes of
2026-10-07, 2026-10-08, 2026-10-09 and 2026-10-11 (the last holds items 58 to 134), `CLAUDE.md`, `HANDOVER.md`,
`docs/project/plans/worlds.md`, `docs/project/plans/rigor_sweep.md`, `docs/project/plans/archive/consolidation.md`, `docs/guides/project-style.md`,
`docs/guides/style-guide.md` and the reviews in `docs/project/plans/archive/reviews/`.

Ids run L1 to L54 across all the themes. A note that touches two themes sits under the first.

## 1. Worlds and families

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L1 | owner_notes_2026-10-11.md item 69; worlds.md section 6, rule 1 | Each topic is a family of presets: the base case, the historical apparatus, a sweep, the coupled effect, the breakdown, the alternate universe; advanced tiers get more. | partly | `Preset` has no family field (`simulation/presets/preset.py`, `__slots__`). Per tier, presets that call `scene.bend` (alternate universes) occur in tiers 1, 2, 4, 5, 7, 8, 9, 10, 11a, 11c and 12; history modules in tiers 0, 2, 3, 8 and 11a; a loop in the builder (a proxy for a sweep) in 14 tiers. No tier records all six kinds. |
| L2 | owner_notes_2026-10-11.md item 69; worlds.md section 6, rule 2 | A preset is a world first, with the proof's minimal model inside it as a check beside the world. | partly | 142 of 545 presets set an `evidence` function (`Preset.evidence`); 403 set none. |
| L3 | owner_notes_2026-10-11.md item 69; worlds.md section 4 | The benchmark worlds W1 to W8 (the Millennium Bridge, Galileo's workshop, a break at billiards, the solar system 1600 to 2100, Millikan's apparatus, the optical bench, a river with obstacles, a star's life) expressible in under about 100 lines, with the guarantees. | unmet | 0 of 8 built. The word "millennium" occurs in one preset module (`MILLENNIUM_BRIDGE_AS_MEASURED`, three masses on springs). |
| L4 | owner_notes_2026-10-11.md item 69; worlds.md section 3 | A total, typed world language with parts, bounded generation, materials, fields, rules and events, controllers, instruments and a narrative track. | unmet | `simulation/language/` does not exist. `docs/project/plans/archive/language.md` is the design. |
| L5 | owner_notes_2026-10-08.md item 6 | The same scenario under different regimes, side by side wherever a pair exists: Newtonian against Einstein, classical against quantum, rigid against elastic, instant against retarded. | partly | 5 presets set `compare` (`Preset.compare`), in tiers 0 (2), 1, 2 and 3. |
| L6 | owner_notes_2026-10-08.md item 14 | A complex preset: a mission end to end, from the launch at the surface through the parking orbit, translunar injection, lunar orbit and the return; Apollo 11 against its mission report by preference. | unmet | The word "apollo" occurs in 3 preset modules. No preset is a launch-to-return sequence, and `docs/project/plans/mission.md` is the plan. |
| L7 | owner_notes_2026-10-09.md item 27 | A preset shows one part of a larger solution as a complete scenario of its own: the gravity turn alone, the Hohmann transfer alone, the entry corridor alone. | partly | "Hohmann" occurs in 1 preset module. "Gravity turn" and "corridor" occur in none (greps of `simulation/presets/`). |
| L8 | owner_notes_2026-10-09.md item 26 | A preset names the tiers its physics draws on, and each capability is built in the tier that owns it. | partly | `Preset.tier` holds one integer. The tiers a preset draws on are not recorded. |
| L9 | owner_notes_2026-10-09.md item 45 | Every cause in a scene (mass, charge, a field's strength, a force law, the norm) is settable at any moment of a run from a general setter; effects follow from causes. | partly | Per-object editors exist (`viz/bodies_panel.py`, `viz/body_editors.py`) and bodies can be dragged (`viz/app.py`, `edit_dragged`). A general setter of causes was not located in this pass. |
| L10 | owner_notes_2026-10-08.md item 13 | Every simulation runs; where a proof does not reach a case, the run goes on, flagged as outside the proof, with the reason shown. | partly | Flags and the Laws table exist (`viz/law_warnings.py`, `viz/assumptions_panel.py`). The flagged-run mode the owner set in item 81 is absent (L47). |
| L11 | CLAUDE.md, "The owner's standing directives"; HANDOVER.md section 6 | Presets cover every scenario a tier names. | partly | 38 tiers have presets. Tier 18b has a lesson (`docs/notes/tier_notes/tier18b.md`) and no preset. |

## 2. Explainers

Each explainer follows the template of `docs/guides/project-style.md`, section "The explainers": the question, the
calculator's answer, "In the scene", the moments (t = ...), "What it shows", "Try", "Build it yourself" and "Sources".
The explainers are in `simulation/presets/explainers/`, one file per preset key.

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L12 | CLAUDE.md, "explainers for every preset"; project-style.md, "The explainers" | Every preset has an explainer. | met | 545 of 545 presets have `explainers/<KEY>.md`; the folder holds 545 files. |
| L13 | project-style.md, "The explainers" | Each explainer keeps its sections. | partly | Headings missing: "Sources" in 72 files, "Try" in 41, "The question" in 8, "The calculator's answer" in 12, "In the scene" in 12, "What it shows" in 14, "Build it yourself" in 13. |
| L14 | project-style.md, "The explainers" | The moments (t = ...) give the numbers the sandbox shows at that moment, each checked by running the preset. | partly | 471 of 545 explainers hold a "t = " line; 74 hold none. The check by running is not recorded in the repository. |
| L15 | CLAUDE.md, "numbers read from runs"; worlds.md section 6, rule 4 | Every figure an explainer quotes is read from the run by name. | partly | 43 explainers contain the literal "9.8" followed by a non-digit. `BALL_FROM_A_MOVING_CART` holds 9 such occurrences and `GALILEOS_CHORDS` holds 3 (L22). Which are the value of g and which are given speeds was not sorted in this pass. |
| L16 | worlds.md section 6, rule 4; owner_notes_2026-10-11.md item 69 | The explainer is the run's narrative, keyed to its events and times: at each moment what happens, why, and what to compare. | unmet | The template is set-up first ("The question", "In the scene"). No event track exists (`simulation/language/` is absent), so the explainers cannot key their text to events. |
| L17 | rigor_sweep.md section 8, backlog | The "At t =" lines fail the phrasing check in NEWTONS_DROPS, NEWTONS_BLADDERS and SKYDIVER; a Tier 0 explainer gives "At t = 3.001 s" where its run notices the return at 2.995 s. | unmet | Open in the backlog of 2026-10-19; the check was not re-run in this pass. |
| L18 | owner_notes_2026-10-09.md item 32 | A graphics library of shapes and conventions (arrows, labels, scale bars, exaggeration marks, dimension lines, angle arcs, axes), built once and used by every figure; each figure generated from a sandbox run by a script in its own directory. | unmet | No scale-bar or dimension-line code in `viz/` (grep). `docs/notes/tier_notes/figures/` holds one SVG. |
| L19 | owner_notes_2026-10-09.md item 30 | Colour is magnitude: a vector's length and a scalar field's value are shown by colour wherever the view's dimension equals the space's. | unmet | `viz/vector_arrows.py` sizes arrows by `magnitude` (lines 153 and 182); no colour mapping of a magnitude was found by grep of `viz/`. |
| L20 | owner_notes_2026-10-09.md item 31 | A height view for every field: a 3D viewer in which a scalar field or potential is height, and each vector's magnitude rises from its base point; in 3D the projections on the coordinate planes, each with its own height view. | unmet | No height view: greps of `viz/` and `simulation/` for "height view", "heightfield" and "height map" find none. The word "height" in `viz/projection.py` names a view's frame. |

## 3. Reviews that judge presets and explainers

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L21 | docs/project/plans/archive/reviews/rigor-g1-p12.md, item 1 | The explainer CLIFF_LAUNCH solves with the g of its run, not 9.8 m/s². | met | 0 literal "9.8" occurrences; 3 of "9.820". |
| L22 | docs/project/plans/archive/reviews/rigor-g1-p12.md, item 2 | BALL_FROM_A_MOVING_CART and GALILEOS_CHORDS: each figure read against its run with `tools/run_preset.py`. | partly | 9 and 3 literal "9.8" occurrences remain. The check against the run is not recorded in the repository. |
| L23 | docs/project/plans/archive/reviews/rigor-g1-p12.md, item 3 | `simulation/presets/tier1_handedness.py` takes g from the planet record or keeps the literal with its reason. | met | 0 occurrences of "9.8" in that module. |
| L24 | docs/project/plans/archive/reviews/docs-tier-notes-format.md, item 2 | Preset names and assumption ids are kept in plain characters; LAUNCH_45 became LAUNCH₄5 in one review. | partly | 14 tier-note files contain subscript digits. Whether a preset key or an id is still altered was not checked in this pass. |

## 4. Lessons, walkthroughs, the guide and the lab

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L25 | project-style.md, "The tier notes" | Every preset the notes discuss is linked as `[Name](preset:KEY)`. | partly | 541 of 545 presets are named in their tier's notes or another tier's notes. Not named: PHI4_CORRELATION_LENGTH (tier 17c), FIRST_ROW_UNITARITY, OCTET_GMO_RESIDUAL and ALPHA_S_RUNNING (tier 17d). HANDOVER.md section 8 lists 16 unlinked presets; the grep finds these 4 and the other 12 named in their tier's notes. 908 `(preset:KEY)` links occur in 38 files. |
| L26 | CLAUDE.md and HANDOVER.md section 6, "a granular walkthrough committed with the tier" | Every tier has a granular walkthrough in `docs/lab/walkthrough/`. | partly | 16 tiers have one (0 to 10, 11a, 11c, 11d, 12, 13b). 23 tiers have none: 11b, 13a, 14a to 14e, 15a to 15d, 16a to 16c, 17a to 17d, 18a to 18d and 19. |
| L27 | CLAUDE.md and HANDOVER.md section 6, "a guide page for its hardest parts" | Every tier's hardest part has a guide page in `docs/lab/guide/pages/`. | partly | 20 pages cover 14 tiers (1 to 10, 11a, 11c, 12, 13b). 25 tiers have none: 0, 11b, 11d, 13a, 14a to 14e, 15a to 15d, 16a to 16c, 17a to 17d, 18a to 18d and 19. |
| L28 | owner_notes_2026-10-08.md item 2 | A historical result is told in full (question, setup, procedure, numbers as recorded, reduction, uncertainty) before its modern form, in the lessons as in the book. | partly | `docs/project/plans/archive/historical_presets.md` audits 194 examples. 34 of them name no preset. The lessons were not read for the full account in this pass. |
| L29 | owner_notes_2026-10-07.md, "Every historical example a preset" | Every historical example in the book and the lessons has a preset that shows it as it was. | partly | The owner's named examples exist as presets: Galileo's folio 116v (`GALILEOS_FOLIO_116V`), Newton's cannon (`NEWTONS_CANNON`), Cavendish (`CAVENDISH_WEIGHS_THE_EARTH`), Foucault (three pendulum presets and the Pantheon), Atwood (`ATWOODS_MACHINE`), Robins (`ROBINS_PENDULUM`), Huygens (`HUYGENS_CENTRIFUGA`, `HUYGENS_AND_WREN`). The 34 audit rows with no preset remain. |
| L30 | owner_notes_2026-10-08.md item 3 | No quantity appears without how it was found, with its measurements and uncertainty. | partly | 97 dataset modules in `simulation/datasets/`. The per-quantity account in the lessons was not checked. |
| L31 | worlds.md section 6, rule 3; owner_notes_2026-10-11.md item 69 | A lesson is built around its runs: the run told stage by stage, each stage with its figure from the run. | partly | 31 of 39 tier-note files hold a "t = " line. The stage structure of each lesson was not read in this pass. |
| L32 | consolidation.md section 3a, item 2 | Each tier's lab page is built by `tools/build_lab.py` from the runs, with the walkthrough and the guide merged into it. | unmet | `docs/lab/` held only this ledger before this branch, and `tools/build_lab.py` does not exist. |
| L33 | consolidation.md section 3a, item 2; section 2 | Each lesson's prose moves to the book's material, and the tier notes are cut to the engineering record. | unmet | Not begun. HANDOVER.md section 8, item 5 lists the lab lane as the open work. |

## 5. The sandbox's controls and views

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L34 | CLAUDE.md, "a Scene call and a sandbox control" | Every choice is a Scene call and a sandbox control. | partly | `viz/scene_calls.py` wraps Scene calls for bend, metric, planet, schedules and forces. `set_norm` (`simulation/scene.py` line 1728) has no sandbox control: `viz/` holds no call to it. |
| L35 | owner_notes_2026-10-07.md, "The simulation", item 1 | Toggles to show and hide each vector: position from the origin, displacement, velocity, acceleration, force. | partly | The Show menu holds "Velocity arrows", "Acceleration arrows" and "Force arrows" (`viz/menus.py`). Toggles for position and displacement were not located by grep. |
| L36 | owner_notes_2026-10-07.md, "The simulation", item 1 | A vector view beside a Cartesian-component view of the same motion, and x-t and y-t graphs beside the x-y path. | met | `viz/menus.py` resolves each arrow along x and y from its tail; `viz/component_graphs.py` and `viz/graph_view.py` exist. |
| L37 | owner_notes_2026-10-07.md, "The simulation", item 2 | A 3D view for frame changes: Tier 3 frames, Tier 6 and 7 rotating frames. | partly | `viz/solid_view.py`, `frame_view` (`simulation/scene.py`) and `viz/frame_panel.py` exist. Presets with a solid view: Tier 6 has 5, Tier 3 has 2, Tier 7 has none. Frame presets: tiers 2, 5, 6, 13b and 15d. |
| L38 | owner_notes_2026-10-07.md, "The simulation", item 3 | The norm of a vector is a live Scene choice, separate from the distance between bodies, bent through `scene.bend`, with the wacky world (distances Euclidean, lengths Manhattan) run and explained. | partly | `Scene.set_norm` exists. The sandbox has no control for it. `MANHATTAN_SPEEDS` calls `scene.bend`. |
| L39 | owner_notes_2026-10-07.md, "The simulation", item 3 | Every metric control in the sandbox. | met | `viz/environment_panel.py` (line 293) selects the metric through `scene_calls.set_metric`. |
| L40 | CLAUDE.md, "editable, draggable objects" | Per-object properties are editable, and objects can be dragged in the views. | met | `viz/bodies_panel.py`, `viz/body_editors.py`; `viz/app.py` connects `edit_dragged` (line 156). |
| L41 | CLAUDE.md, "dark text on a white background" | Dark text on white in the sandbox. | partly | 13 files in `viz/` name white. The rendering was not checked against the rule. |
| L42 | owner_notes_2026-10-11.md item 103 | Spacetime diagrams for one, two and three space axes: the ct-x plane for 1+1; a three-dimensional view for 2+1; linked panels for 3+1. | partly | `viz/spacetime_view.py` draws one spatial axis (1+1). The 2+1 view and the 3+1 panels are absent. |
| L43 | owner_notes_2026-10-09.md item 29 | The right-hand rule and the orientation of coordinate systems, drawn and live in the sandbox. | met | `viz/handedness_overlay.py`; `simulation/presets/tier1_handedness.py` holds the handedness presets. |

## 6. The 2D/3D switch

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L44 | owner_notes_2026-10-11.md item 128 | The switch between a plane and space is flawless and easy, and the 3D view is done well. | partly | `viz/app.py` (`set_axes`, line 438) and the axes entries of `viz/menus.py` (line 126) switch the scene's axes. Preset views: 338 "plane", 36 "solid", 128 "systems", 27 "horizontal", 16 "vertical" (`Preset.view`). The 3D view has not been judged against the 2D view; it is open in `rigor_sweep.md` section 8. |
| L45 | owner_notes_2026-10-11.md item 128; rigor_sweep.md section 8 | Every preset family is switched both ways (A1.14), with its readings and views checked. | unmet | Listed as open in `rigor_sweep.md` section 8 (2026-10-19). No family was switched in this pass. |

## 7. Alternate universes

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L46 | CLAUDE.md, "Alternate universes" | Laws bent or replaced (restitution above 1, negative mass, inverse-cube gravity, a space of four axes, collisions that break momentum), each a Scene switch on the assumption it bends, run and explained. | partly | 32 presets call `scene.bend`, in 11 preset modules. Each of the five named bends has a preset: `BALL_BOUNCES_HIGHER`, `NEGATIVE_MASS_RUNAWAY`, `INVERSE_CUBE_SPIRAL`, `FOUR_AXES_ORBITS`, `MOMENTUM_FROM_NOWHERE`. The sandbox's bend control is `viz/universe_panel.py`. No bent preset exists in tiers 0, 3, 6, 11b, 11d, 13a, 13b or 14a to 19. |
| L47 | owner_notes_2026-10-11.md items 81 and 88 | Creative mode: a scene set to a mode in which the assumptions are not enforced, except the error ranges and the dimensions; a failing check is recorded and shown, and the run goes on; a Scene call and a sandbox control set the mode. | unmet | The word "creative" occurs in no file of `simulation/`, `viz/` or `tools/` (grep). |

## 8. Scheduled changes

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L48 | owner_notes_2026-10-11.md item 58 | A scheduled change adds to the preset's setting, with its own start and, where given, its own end. | met | `simulation/scene.py` line 4092 (A0.26: the changes in force stay on top of the given acceleration) and line 4357; `schedule_acceleration(..., until=)` at line 4204. The logged re-opening of A0.26 is in `docs/notes/tier_notes/tier0.md`, item 12. 32 presets call a schedule. |
| L49 | owner_notes_2026-10-11.md item 58 | The presets that relied on replacement keep their motion through explicit ends. | partly | The rule is in the code. The presets were not re-run to check that each keeps its motion through an explicit end. |

## 9. Data in presets

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L50 | CLAUDE.md, "Real data in every trigger and lesson"; docs/guides/data.md | Real data in every trigger and lesson, historical above all, each figure with its source and uncertainty. | partly | 142 of 545 presets carry an `evidence` function. 97 dataset modules are in `simulation/datasets/`. |
| L51 | CLAUDE.md, "each theory's prediction set beside it" | Each theory's prediction beside its measurement in standard uncertainties: 3σ agree, 5σ disagree. | partly | `Preset.evidence` returns (theory, prediction, measurement) rows; the panel is `viz/evidence_panel.py`. The verdicts of the 142 presets were not read in this pass. |
| L52 | docs/guides/data.md, "A model's own error" | A truncated theory carries its model error beside its numerical range. | partly | 39 presets name a model error in their builder or evidence (a text search): Tier 0 has 10, Tier 1 has 16, Tier 17d has 5, Tier 14b has 4, and one each in tiers 14c, 16c, 17b and 17c. |

## 10. Style

| id | source | what it asks | state | evidence |
| --- | --- | --- | --- | --- |
| L53 | docs/guides/style-guide.md; project-style.md | Word style: no bold, no intensifiers, no staged framing. | met | `python tools/style.py scan` reports 0 hits on this branch (run 2026-11-14). |
| L54 | owner_notes_2026-10-08.md item 15 | No closing back-reference in any text. | met | The same scan flags closing back-references in prose (project-style.md); 0 hits. |

## 11. Counts by state, and the tiers

The 54 notes: 10 met (L12, L21, L23, L36, L39, L40, L43, L48, L53, L54), 32 partly, 12 unmet (L3, L4, L6, L16, L17, L18, L19, L20, L32, L33, L45, L47).

Per tier, from `simulation.presets.ALL` and the greps of sections 1 to 4. The columns are proxies: "bend" counts
presets whose builder calls `scene.bend`, "history" counts presets in a module named for history, "loops" counts
builders with a `for` loop. No tier has a full family of the six kinds (L1), because a preset carries no family, so
the column "full family" reads none for every tier. "Links missing" counts preset keys absent from the tier's own
lesson file.

| tier | presets | with evidence | bend | history | loops | links missing | walkthrough | guide page |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 22 | 2 | 0 | 3 | 3 | 0 | yes | no |
| 1 | 38 | 1 | 1 | 0 | 2 | 0 | yes | yes |
| 2 | 26 | 9 | 2 | 1 | 2 | 0 | yes | yes |
| 3 | 22 | 2 | 0 | 2 | 0 | 0 | yes | yes |
| 4 | 33 | 7 | 3 | 0 | 1 | 0 | yes | yes |
| 5 | 64 | 28 | 8 | 0 | 6 | 0 | yes | yes |
| 6 | 18 | 5 | 0 | 0 | 2 | 0 | yes | yes |
| 7 | 22 | 5 | 4 | 0 | 1 | 0 | yes | yes |
| 8 | 23 | 3 | 2 | 5 | 3 | 0 | yes | yes |
| 9 | 27 | 5 | 3 | 0 | 1 | 0 | yes | yes |
| 10 | 11 | 1 | 1 | 0 | 0 | 0 | yes | yes |
| 11a | 23 | 5 | 3 | 2 | 1 | 0 | yes | yes |
| 11b | 6 | 2 | 0 | 0 | 0 | 0 | no | no |
| 11c | 13 | 2 | 1 | 0 | 1 | 0 | yes | yes |
| 11d | 23 | 7 | 0 | 0 | 6 | 0 | yes | no |
| 12 | 52 | 11 | 4 | 0 | 3 | 0 | yes | yes |
| 13a | 12 | 0 | 0 | 0 | 0 | 0 | no | no |
| 13b | 17 | 8 | 0 | 0 | 0 | 0 | yes | yes |
| 14a | 7 | 1 | 0 | 0 | 0 | 0 | no | no |
| 14b | 17 | 5 | 0 | 0 | 0 | 0 | no | no |
| 14c | 4 | 1 | 0 | 0 | 0 | 0 | no | no |
| 14d | 4 | 0 | 0 | 0 | 0 | 0 | no | no |
| 14e | 9 | 3 | 0 | 0 | 0 | 0 | no | no |
| 15a | 2 | 2 | 0 | 0 | 0 | 0 | no | no |
| 15b | 2 | 1 | 0 | 0 | 0 | 0 | no | no |
| 15c | 2 | 2 | 0 | 0 | 0 | 0 | no | no |
| 15d | 3 | 2 | 0 | 0 | 0 | 0 | no | no |
| 16a | 5 | 0 | 0 | 0 | 0 | 0 | no | no |
| 16b | 3 | 3 | 0 | 0 | 0 | 0 | no | no |
| 16c | 2 | 1 | 0 | 0 | 0 | 0 | no | no |
| 17a | 1 | 0 | 0 | 0 | 0 | 0 | no | no |
| 17b | 5 | 2 | 0 | 0 | 0 | 0 | no | no |
| 17c | 7 | 7 | 0 | 0 | 0 | 1 | no | no |
| 17d | 6 | 6 | 0 | 0 | 0 | 3 | no | no |
| 18a | 7 | 3 | 0 | 0 | 4 | 0 | no | no |
| 18b | 0 | 0 | 0 | 0 | 0 | 0 | no | no |
| 18c | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| 18d | 2 | 0 | 0 | 0 | 0 | 0 | no | no |
| 19 | 3 | 0 | 0 | 0 | 0 | 0 | no | no |

The lesson links missing are PHI4_CORRELATION_LENGTH (17c), and ALPHA_S_RUNNING, FIRST_ROW_UNITARITY and
OCTET_GMO_RESIDUAL (17d). Tier 18b has a lesson and no preset. Tier totals: 545 presets in 38 tiers; 16 tiers have a
walkthrough, 14 a guide page; 39 tier-note files.

## 12. The largest gaps

1. The lab does not exist yet (L32, L33): no `docs/lab/` page, no `tools/build_lab.py`, and the lesson prose still sits in the tier notes.
2. Walkthroughs and guide pages thin out after Tier 12: 23 tiers have no walkthrough (L26) and 25 have no guide page (L27), every tier from 14a to 19 among them.
3. The worlds are absent: 0 of the eight benchmark worlds, no world language, and no creative mode (L3, L4, L47).
4. The explainers narrate the set-up before the run: 74 explainers have no moment line, 43 carry literal 9.8, and no explainer keys its text to events (L14, L15, L16).
5. The sandbox lacks the colour by magnitude, the height view, the norm control and the 3D judgement (L19, L20, L38, L45).

## 13. Not covered in this pass

The tests were not run, so no preset's run was re-checked, and the 22 lesson links that HANDOVER.md section 8 records as failing "loads that very scene" were not re-verified. The per-explainer arithmetic was not checked beyond the literal 9.8 count. Owner notes items 16 and 17 of 2026-10-08 and item 42 of 2026-10-09 were not judged for presets. The review `docs/project/plans/archive/reviews/build-phase-a-s19.md` (the continuum passage of tier 17c) and `book-ch18.md` (COPPER_PIPE_BRAKE) were not checked. The roaming worlds of items 115 to 122 are not in the ledger.

## 14. The order of work

The order (tiers 13a to 19 first, then 0 to 12) is the one this lane's brief gives for 2026-11-14. It is not yet in an owner note on `main`.

Tiers 13a to 19, in order:

1. 13a: 12 presets, none with evidence; no walkthrough, no guide page (L1, L2, L26, L27).
2. 13b: 17 presets, 8 with evidence; spacetime for one axis only (L42); no bent preset (L46).
3. 14a: 7 presets, 1 with evidence; no walkthrough, no guide page.
4. 14b: 17 presets, 5 with evidence, 4 naming a model error; no walkthrough, no guide page.
5. 14c, 14d, 14e: 4, 4 and 9 presets; 14d has no evidence; no walkthrough or guide page for any.
6. 15a to 15d: 2, 2, 2 and 3 presets; no walkthrough or guide page.
7. 16a to 16c: 5, 3 and 2 presets; 16a has no evidence.
8. 17a to 17d: 1, 5, 7 and 6 presets; links missing for PHI4_CORRELATION_LENGTH and three 17d presets (L25); 17d names 5 model errors.
9. 18a to 18d: 7, 0, 2 and 2 presets; 18c and 18d have no evidence; 18b needs its first preset.
10. 19: 3 presets, no evidence; no walkthrough, no guide page.

Tiers 0 to 12, in order:

11. 0: 22 presets, 2 with evidence; no guide page (L27).
12. 1 to 10: walkthroughs and guide pages exist. The gaps are the families (L1), the evidence (tier 1 has 1 of 38 presets with evidence), and the 3D views (L37).
13. 11a to 11d: 11b has 6 presets and neither a walkthrough nor a guide page; 11d has no guide page and no bent preset.
14. 12: 52 presets, 11 with evidence, 4 bent; a walkthrough and a guide page exist.

Across every tier, the lab page (L32) and the move of the lesson prose (L33) begin with the first preset of Tier 0.

## 15. Checks by the coordinator at the merge (2026-11-14)

The sixteen presets HANDOVER section 8 lists under `test_lessons.py` fail the test that reads links of the form
`[Name](preset:KEY)` from the preset's own tier's notes. Twelve of them are named in those notes without the link
(the CYLINDER_DRAG family and CYLINDER_BLOCKAGE_EIGHTH, GW150914_TRACK, the three HIGGS presets,
PHI4_CRITICAL_COUPLING, TUNNELLING_THROUGH_A_BARRIER, WAVE_PACKET_SPREADS); four are neither named nor linked
(ALPHA_S_RUNNING, FIRST_ROW_UNITARITY, OCTET_GMO_RESIDUAL, PHI4_CORRELATION_LENGTH). Both counts stand: 16 unlinked,
4 unnamed. The order of work in section 14 is the owner's of 2026-11-14, recorded in `docs/project/plans/roadmap.md` section 2.

## 16. The owner's notes of 2026-11-15 (owner note 138)

| Id | Source | What it asks | State | Evidence |
| --- | --- | --- | --- | --- |
| L55 | owner note 138 | A figure for every object, example and equation in a lesson, an explainer and a lab page: free-body diagrams, graphs, apparatus, energy levels, cycles; aligned and legible. | unmet | the lessons of Tiers 14a to 14d hold no figure (0 in 23,435 words); Tier 12's lesson 4 in 17,964 words; no free-body diagram generator exists |
| L56 | owner note 138 | Pedagogical text rich and rigorous in the Griffiths manner; technical text tight, transparent, maintainable. | partly | `docs/guides/README.md`, "Two registers" |

