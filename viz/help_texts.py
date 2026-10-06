"""The words of the sandbox's Help menu: the keyboard and the pointer, and what each tier adds."""

SHORTCUTS = """\
Keyboard
  Space       play or pause
  →           take one step
  Ctrl+R      run to the scene's stop
  R           reset to the start
  [  ]        slower, faster
  F           fit the view to the scene
  P           the presets
  G           show or fold the graphs and tables
  Delete      remove the selected body
  Ctrl+1 … 4  the Guide, Body, Environment and Assumptions panels
  Ctrl+E      export the run as CSV
  F1          this list

Pointer, in the views
  Click a body to inspect it; drag it to move it.
  Drag the ring at an arrow's tip to set that vector: the velocity, the acceleration of a
  body without a mass, or a named force.
  Alt-drag (Option on a Mac) from a body draws its velocity.
  Right-click to add a body there, or to set a body at rest or remove it.
  Wheel to zoom, drag empty ground to pan, double-click to fit. In space, drag empty ground
  to turn the view and Shift-drag to pan.
"""

TIERS_TEXT = """\
Tier 0, scalar kinematics. Bodies on one straight line, each with a position, a velocity and \
a constant acceleration, moved together on one clock by forward Euler, which declares its own \
error. Every number carries its unit and its error range; every step is checked against the \
closed-form calculator; every event is validated by the window the simulation proves around it.

Tier 1, vector kinematics. Bodies in a plane (x along, y up) or in space (z across): each axis \
moves as Tier 0's line does, so a projectile is a steady motion along x beside a fall along y. \
A watch names its axis. New starts a line, a plane or space; Body types a velocity component \
by component, or as a speed and its angles.

Tier 2, Newtonian dynamics. A body with a mass is moved by the forces on it: a = F/m. A force \
is a named vector of newtons, acting until it is changed or ends; a push between two bodies is \
set as a pair, equal and opposite. Body, Forces sets, ends or schedules them; Environment, \
Planet stands the scene on the Earth or the Moon, their real pull.

Tier 3, work and energy. A body with a mass has a kinetic energy, ½ m v·v, and in a field a \
potential energy; their sum is its mechanical energy. The work of every force together is the \
change in its kinetic energy: Readings, Energy checks it force by force. Energy is read after \
each step and drives none.

Tier 4, momentum and collisions. A body with a mass has a momentum, p = m v. Give bodies a \
radius in Body, Mass and size, and choose how they collide in Environment, Collisions: an \
elastic collision keeps momentum and kinetic energy; bodies that stick keep their momentum.

Tier 5, gravitation and integrators. Environment, Gravitation between bodies makes every body \
with a mass pull every other, F = G m₁ m₂ / r². Their motion has no closed form, and the \
system's momentum and energy are checked. Environment, Integrator chooses forward Euler, \
symplectic Euler or velocity Verlet; the metric of space and the laws watched are there too.

Tier 6, rotation and rigid bodies. A rigid body has a shape, an angle and a spin; a torque \
turns it. Add one from Body, Add, a body with a mass typed in full, in a plane.

Tier 7, collisions and contacts. Shapes meet at their contact points: Environment, Collisions \
and contacts, Meet at contact points. A static body is a floor or a wall that stays where it \
is put: add one from Body, Add. The restitution e of every pair, and of one pair of its own, \
is chosen there before a run; Readings, Contacts lists each contact and the laws it kept, and \
Show, Contacts draws its points, normals and pushes.
"""
