# physics/kinematics

Tiers 0 and 1: the motion of a point, described before any cause.

Holds, in reading order:

- `line_particle.py`, `vector_particle.py`: a point on a line and in a space of two or three axes
- `line_closed_form.py`, `vector_closed_form.py`: the calculators, motion under constant acceleration
- `curvilinear.py`, `helix.py`, `polygon.py`: paths given as r(t), a helix, Newton's polygon
- `rate_law.py`, `vector_rate_law.py`, `galilean.py`: a velocity given by place, in a line and in a plane or space, and the model error of Galilean addition
- `records.py`, `telemetry.py`: measured figures with their sources, and the registry of quantities

Ideas the package rests on:

- Motion is a path r(t) and its derivatives.
- The calculator's closed form is the check of the stepped run.
- Each record carries its source and its uncertainty.
