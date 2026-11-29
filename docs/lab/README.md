# docs/lab

What a reader at the sandbox uses: the walkthroughs, the guide pages and the recorded data behind the presets.

- `walkthrough/tierN.md`: a walkthrough of a tier's runs, stage by stage, with the figures read from the runs.
- `guide/`: the guide pages in `pages/`, the template `template.html` and its style and script files, and the built `index.html` and `correctness.html`. `tools/build_guide.py` writes the built pages; its `--check` mode reports a stale one.
- `assets/`: the recorded cylinder sweep (`cylinder_sweep.json`) and its figure (`cylinder_drag.svg`), written by `tools/cylinder_figure.py`.
- `FEEDBACK.md`, `performance.md`, `language_coverage.md`: the lab's own notes on the sandbox.

Reading order: the walkthrough of the tier in hand, then its guide page, then the preset of the same name in `simulation/presets/`.

Ideas the lab rests on:

- A walkthrough follows its presets: each stage is a run the sandbox can show.
- Every figure carries its source and its uncertainty.
- Built pages are output. Edit the source and rebuild; a built page is not edited by hand.
- `tierN.html`, `figures.html`: built by `tools/build_lab.py` and `tools/figlib/demo.py`.
