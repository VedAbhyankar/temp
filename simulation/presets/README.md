# simulation/presets

One preset per scenario: a world built on the Scene, with its explainer in `explainers/`. The `Preset` class
(`preset.py`) holds a key, a title, the build function and its source. A preset calls the Scene's public methods
and nothing else, so the code a reader sees is the code that runs.

Holds, for Tiers 0 and 1:

- `tier0_thought.py`, `tier0_history.py`, `tier0_worlds.py`: Tier 0's scenes of thought, its historical apparatus
  (Galileo's folio 107v, the Patriot's clock, Sagredo's rule, Leibniz's bodies) and its worlds (the inclined plane
  of the Third Day, set beside the folio's eight distances).
- `tier0_bends.py`: Tier 0's alternate universes, each bending one assumption by a Scene switch on its id.
- `tier1_thought.py`: Tier 1's thought experiments, Galileo's ship put on rails.
- `tier1_folio.py`: Galileo's folio 116v, balls off a table under the planet's pull.
- `tier1_curvilinear.py`: paths prescribed as r(t), their acceleration split along the tangent and the normal.
- `tier1_handedness.py`: the handedness of a wheel, a helix and its mirror image (A1.27).
- `tier1_mast.py`: a stone let go at the masthead of a ship at a steady speed.
- `tier1_worlds.py`: Tier 1's worlds beyond the families, among them velocities that do not add (A1.13 bent).
- `tier1_bends.py`: the alternate universe of the projectile, whose axes talk (A1.5 bent).

Other presets of the later tiers are in `tier<N>*.py` beside them, and `universes.py` and `evidence.py` hold the
shared pieces. The proofs behind the worlds are in `docs/notes/tier_notes/tier0.md` and `tier1.md`, "Methods and
proofs"; each preset's explainer is in `explainers/`.
