# viz

The sandbox: a PySide6 window that reads the state of `simulation/` and draws it. It computes no physics, and no engine imports it.

Holds:

- `app.py`: the window.
- `*_panel.py`: the panels of bodies, charges, assumptions and comparisons.
- `body_drawing.py`, `charge_overlay.py`, `component_graphs.py`: the drawings and the graphs of a state.
- `book_view.py`, `lessons.py`: the book and the lessons, shown in the window.
- `clock.py`: the clock that runs a scene.
- `film/`: the films rendered from scenes.
- `gpu3d/`: the prototype GPU 3D view in Qt Quick 3D (`python3 -m viz --gpu3d`), and its benchmark (`python3 -m viz.gpu3d.benchmark`); see `docs/project/plans/gpu_3d_view.md`.
- `views/cad_studio.py`, `views/sculpt_studio.py`: parametric CSG CAD Studio and 3D mesh Sculpt Studio, wired into the `View` menu of `viz/chrome/menus.py`.
- `overlays/general_overlay.py`: multi-entity field, cavity, acoustic, and sensor overlay across sandbox views.

Reading order: `app.py`, then one panel, then `body_drawing.py`.

Ideas the package rests on:

- The sandbox reads the state and computes nothing. A panel asks the simulation for a reading and draws it.
- An assumption that fails is shown in the window, as well as raised in the code.
- Text is dark on white.
