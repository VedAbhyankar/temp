# physics/rotation

Tier 6: a rigid body, with an orientation, a spin, a moment of inertia and torques.

Holds, in reading order:

- `body.py`: a rigid body in a plane, a particle given a shape and an orientation
- `closed_form.py`, `closed_form_space.py`: rotation in closed form, in a plane and in three axes
- `space.py`: a body turning in three axes, with its inertia tensor
- `shapes.py`, `turning.py`: shapes, and bodies turned by the pull of fixed masses
- `frames.py`, `planet_frame.py`, `nodes.py`: turning frames, a turning planet, the line of nodes of an orbit

Ideas the package rests on:

- Torque changes spin.
- A turning frame reads the motion it shows and the forces it adds.
