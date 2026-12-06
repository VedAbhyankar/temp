# Tier 6: rotation, and a rigid body in a plane

Tier 5 closed on an asteroid it could not describe. It was two lumps joined 100 m apart, drifting past a planet, and
turned by the difference of the pulls on its two ends. Tier 4 closed on a billiard ball that should spin when struck a
glancing blow. Both need a body with a size, an orientation and a spin, and a cause that turns it. Tier 6 gives a body
with a mass a shape, from which comes its moment of inertia. An angle and an angular velocity.

And the torque, the turning effect of a force applied off its centre. The asteroid now turns, and its spin and its orbit
about the planet together keep their angular momentum.

The mathematics is the cross product of two flat vectors, entered into Tier 1's vectors as a logged re-opening. The
moment of inertia of a disc, a box, a rod and a dumbbell, and the parallel-axis theorem. And the closed form of turning
under a constant torque, the rotational twin of Tier 0's motion (`physics/rotation/`). The physics is torque, angular
acceleration, angular momentum and rotational energy.

The simulation puts rigid bodies in a scene. It turns them by
named torques. It checks their turning every step against its own calculator. It draws each shape turned to its angle
(`simulation/scene.py`, `simulation/readings.py`, the sandbox's Objects panel and Inspector).

## Scope

### In

Angular position, velocity and acceleration. A shape for a body, and its moment of inertia about its centre: a disc
$\frac{1}{2} m r^2, a$ box $m (w^2 + h^2)/12, a$ thin rod $m L^2/12, a$ dumbbell $m L^2/4$. About a parallel axis,
$I + m d^2$. Torque, $\tau  = r \times  F$. Angular acceleration $\alpha  = \tau  / I$.

Angular momentum $I \omega$, kept with no torque, and about a point the orbital part (x − P) × m v beside it. Rotational
kinetic energy $\frac{1}{2} I \omega^2. A$ pull from far away acting on each lump of a body. So that a pull that differs
across it turns it.

Forbidden at this tier (spec, Tier 6). Rotation in three axes: a body's orientation is one angle, in a plane. A
collision that spins a body: that needs the point where two shapes touch, Tier 7's.

### Trigger to leave

A spinning box dropped onto a spinning box. Where a corner strikes a face decides how the blow turns each, and nothing
finds where two shapes touch (`tests/test_tier6_spinning_boxes.py`, see *The trigger to leave*).

## The mathematics

### The cross product of two flat vectors

A torque is a position crossed with a force. In a plane the cross product of $a = (a_x, a_y)$ and $b = (b_x, b_y)$ is
one number, $a \times  b = a_x b_y - a_y b_x$. It is the signed area of the parallelogram the two vectors span, positive
when b lies counterclockwise of a.

It entered Tier 1's `Vector` as a logged re-opening (`tier1.md`, *Re-openings*, item
2). The code counts each product's and the difference's rounding, and multiplies the dimensions: metres crossed with
newtons give $\mathrm{kg} \mathrm{m}^2/s^2$. Of two vectors in space the cross product is a vector. The engine refuses
it until a tier turns bodies in three axes.

### Units

An angle is a plain number, in radians, as Tier 1's angles are. An angular velocity is rad/s and an angular acceleration
$\mathrm{rad}/\mathrm{s}^2 (A6.1). A$ torque is a newton metre, $\mathrm{kg} \mathrm{m}^2/s^2$: the dimension of a
joule. The units algebra cannot tell the two apart.

A torque is a force crossed with a lever arm, and a work is a force
dotted with a displacement. The sandbox writes a torque as N m. A moment of inertia is $\mathrm{kg} \mathrm{m}^2$. An
angular momentum $\mathrm{kg} \mathrm{m}^2/s$.

### The moment of inertia

A body resists a change of spin as it resists a change of velocity. The measure of the resistance is its moment of
inertia, $I = \Sigma  m r^2$, the mass weighted by the square of its distance from the axis (A6.2). For mass spread
evenly over a shape:

- a disc of radius r: $I = \frac{1}{2} m r^2. A 4 \mathrm{kg}$ wheel of radius 0.5 m: $0.5 \mathrm{kg} \mathrm{m}^2$.
- a thin ring of radius r, every element of its mass at the distance r: $I = \Sigma  m r^2 = m r^2. A 4 \mathrm{kg}$
  hoop of radius 0.5 m: $1 \mathrm{kg} \mathrm{m}^2$, twice the wheel's.
- a box of width w and height h: $I = m (w^2 + h^2)/12. A 6 \mathrm{kg}$ square 1 m on a side:
  $1 \mathrm{kg} \mathrm{m}^2$.
- a thin rod of length L, a box of no height: $I = m L^2/12. A 6 \mathrm{kg}$ rod 1 m long:
  $0.5 \mathrm{kg} \mathrm{m}^2$.
- a dumbbell, two lumps of m/2 at the ends of a massless rod of length L:
  $I = 2 \times  (m/2) \times  (L/2)^2 = m L^2/4$.

About an axis parallel to one through the centre of mass, at distance d from it, I_d = I + m d² (the parallel-axis
theorem). A rod about its end: $m L^2/12 + m (L/2)^2 = m L^2/3$.

### Torque and angular acceleration

A force F at the point r from the centre of mass turns the body with the torque $\tau  = r \times  F$. It moves the
centre as any force does (A6.3). The net torque over the moment of inertia is the angular acceleration,
$\alpha  = \tau  / I$, the rotational twin of $a = F / m (A6.4)$. Under a constant torque the turning has a closed form:

$$
\theta (t) = \theta_0 + \omega_0 t + \frac{1}{2} \alpha  t^2, \omega (t) = \omega_0 + \alpha  t.
$$

A torque acting for a time changes the angular momentum by $\tau  t$, the rotational twin of the impulse. A rod held at
one end and released level turns at first with
$\alpha  = \tau  / I_{\mathrm{end}} = (m g L/2)/(m L^2/3) = 3\mathrm{g} / 2L$: $12.25 \mathrm{rad}/\mathrm{s}^2$ for a
1.2 m rod.

### The laws of turning, derived from Newton's

The laws above are Newton's three, summed over the lumps of a body. Take a body of lumps of mass $m_i$. Each sits at a
fixed place $r_i$ in the body's own frame, measured from its centre of mass, so that $\Sigma  m_i r_i = 0$. Turned by
$\theta$ and carried to X, lump i is at $x_i = X + d_i$ with $d_i = R(\theta) r_i$. Differentiating
$R(\theta) r = r \cos  \theta  + r\perp  \sin  \theta$ gives

$$
\omega  (-r \sin  \theta  + r\perp  \cos  \theta) = \omega  k \times  d_i,
$$

so the lump moves at $v_i = V + \omega  k \times  d_i, V$ the centre's velocity.

The angular momentum about the centre is
$L = \Sigma  d_i \times  m_i (v_i - V) = \omega  \Sigma  m_i d_i \times  (k \times  d_i)$. In a plane
$d \times  (k \times  d) = |d|^2$, so

$$
L = I \omega, I = \Sigma  m_i |d_i|^2 = \Sigma  m_i |r_i|^2,
$$

the moment of inertia, fixed for a rigid body since the $|r_i|$ are. Its rate is
$\mathrm{d}L/\mathrm{d}t = \Sigma  d_i \times  m_i (a_i - A)$, the term in ḋᵢ $\times  (v_i - V)$ vanishing since the
two are parallel.

$$
\Sigma  d_i \times  m_i A = (\Sigma  m_i d_i) \times  A = 0,
$$

so $\mathrm{d}L/\mathrm{d}t = \Sigma  d_i \times  m_i a_i$. Each $m_i a_i$ is the net force on lump i (the second law),
the force from outside $F_i$ plus the pushes $f_{ji}$ of the other lumps. A pair of lumps contributes
$d_i \times  f_{ji} + d_j \times  f_{ij} = (d_i - d_j) \times  f_{ji}$, by the third law $f_{ij} = -f_{ji}$. This is
zero when the push lies along the line between the two lumps. So

$$
I d\omega /\mathrm{d}t = \Sigma  d_i \times  F_i = \tau,
$$

the torque of the forces from outside alone: $\alpha  = \tau  / I$. With no torque, the engine keeps $L = I \omega$. The
kinetic energy splits the same way:
$\Sigma  \frac{1}{2} m_i |V + \omega  k \times  d_i|^2 = \frac{1}{2} M |V|^2 + \frac{1}{2} I \omega^2$, the cross term
$V \cdot  (\omega  k \times  \Sigma  m_i d_i)$ vanishing (König's theorem).

The range of the derivation, each idealization named with its limit:

- The body is rigid: every $|r_i|$ fixed, and every lump told of a push at once (A6.14). A real body carries the push at
  its speed of sound, about 5200 m/s along an iron bar. It also stretches as it spins: a steel flywheel's rim at 50 m/s
  strains by $\rho  v^2 / E \approx  7850 \times  2500 / 2.0 \times  10^{11} = 10^{-4}$. This is an estimate with
  steel's typical density and stiffness. Its I grows by twice that share. Tier 9 bounds what instant transmission leaves
  out.
- The internal pushes lie along the lines between the lumps, the strong form of the third law (A2.18). Contact forces
  and gravitation between lumps do. The magnetic forces between moving charges do not, and there the field's own angular
  momentum enters (Tier 11).
- The turning is in a plane (A6.5). In space $L = I \omega$ holds with I a tensor. L need not point along $\omega$: a
  tumbling asteroid's spin axis wanders while its L stays fixed.

### Stepping a turn

Each step turns the body as Tier 0 moved it (A6.4). Forward Euler turns it at the spin the step began with: $\theta$ ←
$\theta  + \omega  \mathrm{d}t$, then $\omega$ ← $\omega  + \alpha  \mathrm{d}t$. It leaves out
$\frac{1}{2} \alpha  \mathrm{d}t^2$, which it declares in the angle's range. Symplectic Euler updates $\omega$ first and
declares as much. Velocity Verlet turns it by $\omega  \mathrm{d}t + \frac{1}{2} \alpha  \mathrm{d}t^2$, exact under a
torque constant through the step. A wheel driven by 5 N m for 2 s lags the true 20 rad by Euler's
$\frac{1}{2} \alpha  t \mathrm{d}t = 0.01 \mathrm{rad}$, declared.

### A pull that turns

A pull from far away acts on each lump of a body where the lump is (A6.6). The engine takes a disc's or a box's mass at
its centre. So a distant mass pulls it with no torque. When one lump is nearer the planet, it feels a different force
from the other. The difference turns it: the torque is $\Sigma  r_i \times  F_i$, the sum over the lumps of each one's
offset from the centre crossed with its pull.

A lump sits at a fixed place r in the body's own frame. The body's angle $\theta$ turns it to
$R(\theta) r = r \cos  \theta  + r\perp  \sin  \theta$, where $r\perp  = (-r_y, r_x)$ is r turned a quarter turn
counterclockwise. The dumbbell's lumps sit at (±L/2, 0): for $L = 100 \mathrm{m}$ at θ = 45°, the first is at
$50 \mathrm{m} \times  (\cos  45\circ, \sin  45\circ) = (35.355, 35.355) m$ from the centre. With the planet fixed,
every pull points at the planet's centre. So the dumbbell's angular momentum about that centre, $I \omega$ plus (x − X)
× m v, stays constant (A6.7). The spin the planet gives it comes out of its orbit.

The engine steps such a body by velocity Verlet in its place and its angle together. It declares an estimate of its
error from a run at half the step, as Tier 5 does (A6.8).

## The physics

### Rotation's first law

A body turning with no torque keeps turning at the same rate, as a body moving with no force keeps moving. Its angular
momentum $I \omega$ stays constant ([A wheel keeps its spin](preset:SPINNING_WHEEL)).

### Torque is the cause of a change of spin

$\alpha  = \tau  / I. A$ motor's torque spins a wheel up ([A motor spins a wheel](preset:MOTOR_SPINS_A_WHEEL)). A
brake's slows a flywheel to rest in the time $I \omega  / \tau$, its angular momentum over the torque
([A braked flywheel](preset:BRAKED_FLYWHEEL)).

### The moment of inertia is the rotational mass, and depends on the shape

One torque on three bodies of one mass turns them at three rates, and gives each the same angular momentum
([One torque, three shapes](preset:ONE_TORQUE_THREE_SHAPES)).

### A rigid body's motion splits in two

Its centre of mass moves under the net force. It turns about that centre under the net torque about it. A uniform field
gives a force at the centre and no torque about it. So a thrown baton spins steadily while its centre runs a parabola
([A spinning baton thrown up](preset:SPINNING_BATON)).

### A pull that varies across a body turns it

Tier 5's asteroid, a dumbbell lying at 45° to the line to a planet, turns toward that line. A disc of the same mass
is not (`tests/test_tier6_rotation.py`). The Moon keeps one face to the Earth by this torque.

## The simulation

### Rigid bodies

A scene of two axes may hold rigid bodies (A6.9): `add_rigid_body(name, x, v, mass, shape, orientation=, omega=)`. In
the sandbox, the Objects panel's Shape offers a point, a disc, a box, a rod or a dumbbell, with its sizes. A new mass
keeps the shape. The moment of inertia follows it. A reset brings back the start angle, spin and torques.

Torques by name (A6.10): `set_torque(id, name, torque)`, in N m, counterclockwise positive, from now until changed; None
ends it. In the sandbox, the Inspector's Turning section sets or ends a named torque and types the angle and the spin.

The engine checks the turning every step (A6.11). Each rigid body's angle and spin have a calculator of their own,
`Spin`. It works in closed form under the torques in force, and begins again at every change of torque and every edit by
hand. After every step the simulated angle and spin must agree with it, or the step fails. Under the World, a rigid body
turns by the scene's integrator.

The engine reads the turning (A6.12): `turning_of(id)` and the snapshot's `turning`. These give the shape, the angle,
the spin and the angular acceleration. They also give the moment of inertia, the torques, the angular momentum and the
rotational energy, beside the calculator's angle and spin. The system's kinetic energy counts each rigid body's
$\frac{1}{2} I \omega^2$.

The sandbox draws each rigid body at its true size, turned to its angle. A disc has a line from its centre along its own
x. So its turning shows; a box; a rod. A dumbbell's two lumps and the rod between them. The Inspector reads out the
turning, the torques in N m and the spin in rad/s. The window's title names Tier 6 for a scene with a rigid body.

The presets (`simulation/presets/tier6.py`):

1. [A wheel keeps its spin](preset:SPINNING_WHEEL)
2. [A motor spins a wheel](preset:MOTOR_SPINS_A_WHEEL): the spin changed by $\tau  t / I$
3. [A braked flywheel](preset:BRAKED_FLYWHEEL)
4. [One torque, three shapes](preset:ONE_TORQUE_THREE_SHAPES)
5. [A spinning baton thrown up](preset:SPINNING_BATON)

Three thought experiments (`simulation/presets/tier6_thought.py`), each explained from its run:

6. [A satellite turns itself](preset:REACTION_WHEEL). A motor spins a wheel one way and the satellite the other, 89.84°
   in 56 s, their angular momentum still zero
7. [A couple and a push](preset:COUPLE_AND_PUSH): two thrusters fired opposite ways turn a plank in place. Fired the
   same way they move it without turning it
8. [Where the mass is](preset:WHERE_THE_MASS_IS): a 20 kg disc and a 2.5 kg dumbbell of one moment of inertia turn
   alike. The dumbbell halved turns four times as fast

### A frame that turns

A child on a merry-go-round turning counterclockwise at 1 rad/s watches a ball slide across it. The ball goes from one
edge through the centre to the other, at 2 m/s. On the ground the ball runs straight: no force acts on it. On the ride
it curves. Tier 2's frame force, −m A, cannot explain this: the ride's centre does not move, so $A = 0$. The axes
themselves turn.

Let the frame ride a rigid body at X, its axes at the body's angle $\theta$, turning at $\omega$ with angular
acceleration $\alpha$. With $d = x - X$, the frame reads

x'

$$
= R^T d = \cos  \theta  d - \sin  \theta  (k \times  d),
$$

where k × u is u turned a quarter turn counterclockwise. Write $c = \cos  \theta$ and $s = \sin  \theta$. The chain rule
gives their rates, ċ $= -s \omega$ and ṡ $= c \omega$, and their second rates, $\ddot{c} = -c \omega^2 - s \alpha$ and
$\ddot{s} = -s \omega^2 + c \alpha$. The product rule, applied twice, gives

a' $= \ddot{c} d + 2$ ċ ḋ $+ c \ddot{d} - (\ddot{s} k \times  d + 2$ ṡ k × ḋ $+ s k \times  \ddot{d})$.

Collect the terms. With k × x' $= c k \times  d + s d$ and v' $= R^T$ ḋ $- \omega  k \times  x$':

a' $= R^T (a - A) + \omega^2 x$' $- 2 \omega  k \times  v$' $- \alpha  k \times  x$'.

Multiplied by m, the second law in the turning frame needs four forces more:

- the frame force $-m R^T \mathrm{A}$, Tier 2's, read along the turning axes;
- the centrifugal force $m \omega^2 x$', out from the axis;
- the Coriolis force $-2 m \omega  k \times  v$', across the velocity, to its right for a counterclockwise turn;
- the Euler force $-m \alpha  k \times  x$', only while the spin changes.

Each is proportional to the mass, and none has a reaction. `physics/rotation/frames.py` computes a' both ways: `motion`
by the product rule, the first line, and `forces` by the collected formula. `scene.set_frame(ride, turning=True)` reads
the scene from a frame turning with a rigid body (A6.13). After every step the two must agree within their ranges, or
the step fails naming A6.13. A mistake in any one term, a Coriolis force with the wrong factor or the wrong sign, fails
it.

In [A ball across a merry-go-round](preset:BALL_ACROSS_A_MERRY_GO_ROUND) the ball reaches the centre at 1 s. There x'
$= 0$ and only the Coriolis force acts: $2 \times  0.5 \times  1 \times  2 = 2 \mathrm{N}$, an acceleration of
$4 \mathrm{m}/\mathrm{s}^2$, read as $(-3.36588, -2.16121) m/\mathrm{s}^2$. At 2 s the ride has turned 2 rad. The ball,
on the far edge at (2, 0) m in the scene, reads x' $= 2 (\cos  2, -\sin  2) = (-0.832294, -1.81859) m$, moving at
(−2.65089, −0.986301) m/s. The centrifugal force reads $(-0.416147, -0.909297) N, 0.5 \times  1^2 \times  x$'.

What the four forces leave unexplained reads
$(0 \pm  4.4 \times  10^{-14}, 0 \pm  5.2 \times  10^{-14}) m/\mathrm{s}^2$. Uncounted, it is the whole of a',
$4 \mathrm{m}/\mathrm{s}^2$ at 1 s, and the verdict fails. A motor of 400 N m spins the ride up at 1 rad/s² (its I is
$\frac{1}{2} \times  200 \times  2^2 = 400 \mathrm{kg} \mathrm{m}^2)$, and the Euler force joins in. The check holds at
every step. The sandbox draws the plane from the frame chosen in the Frame tab, as an observer riding the body sees it.

The view reads every body's place, velocity and acceleration there (`simulation.frames.drawn`). It also draws its path
as the frame stood at each sample. Its path is x'(t) = Rᵀ(θ(t)) (x(t) − X(t)) (`simulation.frames.path`), and its forces
along the frame's axes, $R^T F$. The frame's own forces show dotted beside them. In the merry-go-round's view the ball's
path leaves (−2, 0) m and rises to about 0.5 m.

It crosses the ride's centre at 1 s, with the Coriolis and centrifugal arrows at its tip. In the elevator's view the
apple floats at y' $= 1.5 \mathrm{m}$ with its weight and the frame force −m $A$. The two are equal and opposite, both
1.964 N. The view draws no ground or watched place there. Those are the scene's. The sandbox takes a drag typed on the
drawing and reads it back into the scene by the inverse, $x = X + R x$', $v = V + R (v$' $+ \omega  k \times  x$') and
$F = R F$' (`simulation.frames.in_scene`).

So a ball dragged to x' $= (0.5, 0.5) m$ stands, in the scene, at X + R x' for the angle the ride has then. The rider
keeps x' $= 0$ and v' $= 0$. So a drag of it only selects it. A body added at a place of the frame is at rest in the
scene. A body set at rest in the frame has v' $= 0$, which in the scene is $V + \omega  k \times  (R x$').

The Frame tab's "stack through time (3D)" draws the same motion in three axes, x' and y' across and t up. Each body is a
world line, and the other frame's axes sweep through time (`simulation.frames.stack_axes`, `readings.frame_axes`).
Beside the view from the frame sits the scene's own frame on one scale (`readings.frame_path` from each,
`readings.sample_times` for the moments). The ball's line is straight from the ground and a spiral from the ride.

The turntable's sine wave lies in one sheet from the ground and twists from the turntable. The vector arrows are the
Show menu's, as in the plane view. The view computes no motion. Refs: Kleppner and Kolenkow, An Introduction to
Mechanics, ch. 9; Arnold, Mathematical Methods of Classical Mechanics, ch. 1.


The Earth is such a ride. Its spin, Ω = 7.292115 × 10⁻⁵ rad/s (IERS Conventions, 2010, Table 1.2), has a share
$\Omega  \sin  \lambda$ about the local vertical at latitude $\lambda$, which turns the horizontal plane. We read a
pendulum swinging in a plane fixed among the stars from a floor turning under it. Its plane turns at
$-\Omega  \sin  \lambda$. Read from the floor, its bearing turns at (x' × v') / |x'|², and for a swing through the
centre, $x \times  v = 0$, this is $-\omega$ exactly.
[Foucault's pendulum on the turning Earth](preset:FOUCAULT_PENDULUM_AT_BLUMENAU) sets a 2.4 m pendulum with a 7 kg bob
at Blumenau, 26.9208° S, as E.

Scatena and V. A. Cammarosano ran it in 2026. The string's pull for small swings is m g / L per metre, a spring of zero
rest length (Tier 9's element). At 0.5 s its bearing turns at
$3.30157 \times  10^{-5} \pm  4.6 \times  10^{-7} \mathrm{rad}/\mathrm{s}, 6.81 \pm  0.10$ degrees an hour,
anticlockwise.

Their four runs read 6.8, 6.8, 7.0 and 7.1 ± 0.3, and the prediction agrees with each, the farthest at $0.97\sigma$. The
Coriolis acceleration is small, $1.1 \times  10^{-5} \mathrm{m}/\mathrm{s}^2$. The check still sees it. The verdict's
range along the swing is $8.4 \times  10^{-4} \mathrm{m}/\mathrm{s}^2$, set by the bob's place range through the
string's pull.

Across the swing, where the Coriolis force acts, the range is far narrower. Uncounted, the verdict fails
with $(1.3 \times  10^{-10}, -1.13318 \times  10^{-5}) m/\mathrm{s}^2$ left unexplained. Foucault's own 1851 note, read
in the Comptes rendus' scan (32, 135-138), prints the sine law, "the Earth's angular motion in the same time multiplied
by the sine of the latitude".

No rate in degrees an hour.
[Foucault's 11 m pendulum at the Paris Observatory](preset:FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE) sets the law at
$48\circ  50' 11'' N$: the floor turns at

$$
\Omega  \sin  \lambda  = 5.48975 \times  10^{-5} \mathrm{rad}/\mathrm{s},
$$

and the bob's bearing turns the other way at 11.323 ± 0.014 degrees an hour, clockwise from above, a full turn in 31.79
hours. The one measured statement in the note, that the cellar's plane turns less than once in 24 hours, bounds the rate
below 15° an hour. The law stands at 0.75 of the bound and the Evidence panel reads "allowed". The sine law is a theory,
Foucault's prediction, and has no row in the datasets. The measured rates are the Blumenau runs: the same law at 26.9° S
gives 6.81 degrees an hour, within $0.97\sigma$ of each.

The note prints no latitude. The Observatoire's, from a secondary source, is an input. The Panthéon's rate, which
accounts of the 1851 pendulum quote, does not appear in any volume-32 issue of the Comptes rendus we read
(`docs/project/sources/TO_READ.md`).

[Foucault's pendulum on a turntable](preset:FOUCAULT_PENDULUM_ON_A_TURNTABLE) sets the same law on a ride. A 2.4 m
pendulum over a turntable spinning at 0.3 rad/s keeps its plane fixed on the ground. It turns at −0.3 rad/s as read from
the turntable, drawn in three axes with time up.

The idealizations, each with its limit. The frame turns in a plane (A6.5). So the Earth's spin enters only through its
vertical share. The horizontal share's Coriolis force is vertical. The string takes it up, and it changes the tension by
a part in $10^5$ of the weight at most $(2 \Omega  v / g$ for $v = 0.2 \mathrm{m}/\mathrm{s})$. The engine folds the
centrifugal force of the Earth's spin into g.

The string's pull is its small-angle share: its horizontal part is T r / $L$. The tension T differs from m g by a share
of order $\theta^2, 9 \times  10^{-4}$ at 0.042 rad. That changes the period and leaves the plane's turning alone. The
pull still points along r.

### Every scenario, and the preset that shows it

| Scenario | Where it comes from | Preset or test |
|---|---|---|
| A spinning disc with no torque keeps its spin and angular momentum | the spec's scenario | `SPINNING_WHEEL` |
| A torque for a time changes the spin by $\tau  t / I$ | the spec's scenario | `MOTOR_SPINS_A_WHEEL` |
| A torque against the spin stops a body in $I \omega  / \tau$ | A6.4 | `BRAKED_FLYWHEEL` |
| The moment of inertia depends on the shape | A6.2 | `ONE_TORQUE_THREE_SHAPES` |
| A body falling with no torque does not turn; the centre and the turning separate | the spec's scenario | `SPINNING_BATON` |
| A rod held at one end turns at first with 3g / 2L | the spec's scenario | `tests/test_tier6_rotation.py` |
| A pull that varies across a body turns it, its angular momentum about the planet kept | Tier 5's trigger | `tests/test_tier6_rotation.py` |
| A free ball read from a turning ride curves, until the centrifugal and Coriolis forces are counted | A6.13, the re-opening | `BALL_ACROSS_A_MERRY_GO_ROUND` |
| A ride spun up by a motor adds the Euler force | A6.13 | `tests/test_simulation_rotation.py` |
| Foucault's plane turns at $\Omega  \sin  \lambda$, beside four runs at 26.9° S | A6.13, measured | `FOUCAULT_PENDULUM_AT_BLUMENAU` |
| Parts of a body turn opposite ways with the total angular momentum kept at zero | a thought experiment: the reaction wheel | `REACTION_WHEEL` |
| Net force moves the centre, net torque turns the body, each alone | a thought experiment: the couple | `COUPLE_AND_PUSH` |
| $I = \Sigma  m r^2$ counts where the mass is, by the square of its distance | a thought experiment: the dumbbell | `WHERE_THE_MASS_IS` |
| Foucault's plane at Paris, beside his 1851 bound of one turn in 24 hours | A6.13, measured (an upper limit) | `FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE` |

### Re-opening 2: a body turning in three axes

The spec keeps rotation in three axes out of Tier 6 "until a 3D scenario is written". Five now exist, each a historical
example. They are Euler's equations and the racket that flips over its middle axis. Poinsot's polhodes, Toutatis's
tumble seen by radar in 1992, and the Moon's free libration measured by laser complete the list.

The precession of the
equinoxes that Hipparchus found. A `RigidBody` has one angle and refuses a scene of three axes (A6.5). Its turning is a
plane's.

#### The inertia tensor

A body's angular momentum about its centre is $L = \Sigma  m \rho  \times  (\omega  \times  \rho)$, linear in $\omega$:
$L = I \omega$, with I a symmetric tensor. In its principal axes it is diagonal, $I u = \Sigma  I_k u_k e_k (A6.15). A$
solid ellipsoid of semi-axes a, b, c has $I_1 = m (b^2 + c^2)/5$ and its kin. No moment exceeds the sum of the other
two.

#### Euler's equations

In a frame turning with the body, dL/dt seen in space is the body's rate plus $\omega  \times  L$, so
$\tau  = I \dot{\omega} + \omega  \times  (I \omega)$, and
$I \dot{\omega} = \tau  - \omega  \times  (I \omega) (A6.16)$. With no torque, the engine keeps L in space and
$E = \frac{1}{2} \omega  \cdot  I \omega$.

#### The orientation

Three angles meet a singularity where two of their axes line up. A unit quaternion $q = (s, u)$ has none. It turns a
vector of the body's frame into the scene's as v + 2 s (u × v) + 2 u × (u × v), and it changes as
$\dot{q} = \frac{1}{2} q (0, \omega)$ (A6.17). A$ step of Runge and Kutta leaves $|q|^2
a$ little off 1: each step checks the drift is within $10^{-9}$ and divides q by its length. The racket's flip needs 1 ms steps. Its spin reaches 16.4 rad/s, (12.49, 0, −10.60) rad/s where the spin about the strings' axis passes zero, and at 5 ms the drift passes $10^{-9}$
within 4 s.

#### The step and its error

`SpinningBody` steps q and $\omega$ by the classical Runge-Kutta method of order four, in binary64 on the nominal state.
It estimates the error from a run at half the step, |full − halves| × 16/15, plus 16 units of rounding a component for
every step (A6.18). It is an estimate, as Tier 5's and A6.8's are.

#### The calculator

Jacobi solved the free equations with elliptic functions: $\omega_2 \propto  sn(p t, k)$ and the polhode's period is T =
4 K(k)/p (Landau and Lifshitz, §

$$
37). K(k) = \pi  / (2 M(1, k')),
$$

and the arithmetic-geometric mean M lies between its two iterates at every step, so its range is proven (A6.20). The
engine writes the differences $2E I_3 - L^2, L^2 - 2E I_1$ and $2E I_2 - L^2$ as sums of terms of one sign, so they
carry no cancellation. Beside it stand the growth rate about the middle axis,
$\lambda  = \Omega  \sqrt{(I_2 - I_1)(I_3 - I_2)/(I_1 I_3)}$, the small swing of a moon, $2\pi  / (n \sqrt{3\gamma})$.
The averaged precession of an oblate planet, $-(3/2) \Sigma  (G M / a^3) (C - A)/(C \omega) \cos  \epsilon$.

#### A pull on a body with a shape

A point mass M at r from a body's centre pulls each part of it. The potential's expansion to the second moments gives
MacCullagh's torque, $\tau  = (3 G M / r^5) r \times  (I r) (A6.19)$. An oblate planet's moments follow from $J_2$ and
H:

$$
C = J_2 M R^2 / H, A = B = C (1 - H).
$$

In the scene (A6.21):
`scene.add_body_in_space(name, mass, moments, omega, sub_step, orientation=, orbiters=, shape=, watch=)`, a system on
the scene's clock with point masses on circular orbits (`Orbiter`). The engine checks a free body after every step that
L and E stay the same.

The presets (`simulation/presets/tier6_3d.py`):

1. [A racket flips over its middle axis](preset:TENNIS_RACKET_FLIP): the polhode's period 2.27758743 ± 0.013 s in the
   run beside the calculator's 2.27758713 s.
2. [Poinsot's polhodes](preset:POINSOT_CONSTRUCTION): 11.56, 58.20 and 19.41 s for spins near the least, middle and
   greatest axes, each run beside its calculator.
3. [Toutatis tumbles](preset:TOUTATIS_TUMBLES): a uniform ellipsoid of 4.60 × 2.40 × 1.92 km set by both periods reads
   back 5.41000 and 7.34998 days.
4. [The Moon's free libration](preset:MOON_LIBRATION): 1051.70 days with the Earth's own pull, 1045.29 with $n^2$,
   against the laser data's 1056.13 days.
5. [The precession of the equinoxes](preset:PRECESSION_OF_THE_EQUINOXES) gives $50.56'' a$ year from the Sun and the
   Moon on circles. Against IERS's $50.385''$, it is above Hipparchus's least $36''$. The Moon's true mean distance, the
   tilt and eccentricity of its orbit and the Earth's eccentricity give $50.400'', 0.015''$ from IERS. The explainer
   counts them by hand.

The idealizations, each with its limit. The bodies are rigid (A6.14): Toutatis loses no energy by flexing. So it never
settles to a spin about its greatest axis. The centre stays put, and the orbiters run on circles in fixed planes. The
libration and the precession leave out the Moon's eccentricity, 0.0549, and the turning of its nodes.

## The experiments of turning, told in full

### Foucault's cellar, in full

Léon Foucault's note to the Académie des sciences of 3 February 1851
([*Comptes rendus* 32, 135–138](https://fr.wikisource.org/wiki/D%C3%A9monstration_physique_du_mouvement_de_rotation_de_la_Terre_au_moyen_du_pendule),
the transcription on Wikisource) tells the first experiment step by step. Its question: can a pendulum show the Earth's
turning from inside a closed room, with no sight of the sky?

The setup, in his words: at the top of a cellar's vault "on a solidement scellé une forte pièce en fonte", a strong
piece of cast iron. It holds the wire where it leaves a small block of hardened steel. The wire is steel, drawn hard,
between 6/10 and 11/10 of a millimetre thick and 2 m long. At its end hangs a polished brass sphere of 5 kg, hammered so
that its centre of mass falls at its centre of figure. A sharp point below it continues the line of the wire.

The procedure takes the wire's twist out and stills the sphere's turning. A loop of thread tied to the wall near the
floor draws the sphere aside to a swing of 15 to 20 degrees of arc. It holds the sphere until it is wholly at rest. Then
the thread is burnt through.

So that no hand pushes the bob sideways. The pendulum swings under gravity alone. A fixed
vertical point stands on the floor where the bob's point grazes it at the end of each swing.

The record: "En moins d'une minute, l'exacte coïncidence des deux pointes cesse de se reproduire, la pointe oscillante
se déplaçant constamment vers la gauche de l'observateur": in less than a minute the two points no longer meet, the
swinging one moving steadily to the observer's left. After half an hour the turn "saute aux yeux", leaps to the eye.
With Froment's help he repeated it in the Meridian Room of the Observatoire on a wire of 11 m. There the bob's turn
shows "entre deux retours consécutifs", between two returns to the mark.

The reduction, with the sine law of this tier: at the Observatoire's $48\circ  50' 11'' N$ the plane turns at
$\Omega  \sin  \lambda  = 5.48975 \times  10^{-5} \mathrm{rad}/\mathrm{s}, 11.32$ degrees an hour. In the cellar a swing
of 17.5 degrees of arc on a 2 m wire carries the point $2 \mathrm{m} \times  \sin  8.75\circ  = 0.304 \mathrm{m}$ from
the centre. In one minute the plane turns by

$$
5.48975 \times  10^{-5} \times  60 = 3.29 \times  10^{-3} \mathrm{rad},
$$

which moves the end of the swing 1.0 mm sideways: enough for two sharp points that met to miss. In half an hour the turn
is 5.66 degrees, 30 mm at the end of the swing. On the 11 m wire a swing lasts

$$
2\pi  \sqrt{11 \mathrm{m} / 9.81 \mathrm{m}/\mathrm{s}^2} = 6.65 \mathrm{s},
$$

and the plane turns $3.65 \times  10^{-4} \mathrm{rad}$ from one return to the next, 0.37 mm for each metre from the
centre. The note prints no rate and no uncertainty. Foucault states the sine law and the direction. The direction is to
the left as the observer faces the swing, which is clockwise seen from above in the northern hemisphere. Its limits: a
swing that is a narrow ellipse turns by itself, at a rate that grows with the ellipse's width.

A push from a hand would
start one, which the burnt thread avoids. The support turns with the Earth. Foucault argues, in the note, that the wire,
free to turn in its steel block, passes no turning to the swing. In modern form: the plane turns at
$-\Omega  \sin  \lambda$ in the floor's frame, the reading of
[Foucault's 11 m pendulum at the Paris Observatory](preset:FOUCAULT_PENDULUM_AT_THE_OBSERVATOIRE).

Measurement gives the Earth's spin $\Omega$ itself. The IERS's $7.292115 \times  10^{-5} \mathrm{rad}/\mathrm{s}$ is
$2\pi$ over the stellar day, 86 164.0989 s. That is the time the Earth takes to turn once against the distant quasars.
The sidereal day, 86 164.0905 s, counts against the moving equinox. Very-long-baseline interferometry, radio telescopes
on several continents timing the same quasar's signal, follows that turning to fractions of a millisecond a day. It
finds the day itself changing by a millisecond or two over years, as the tides and the Earth's core move (IERS
Conventions 2010, chapter 1, <https://iers-conventions.obspm.fr/content/chapter1/icc1.pdf>).

### Hipparchus and the slow turning of the sky

Measuring a star twice, a century and a half apart, found the precession of the equinoxes in
[The precession of the equinoxes](preset:PRECESSION_OF_THE_EQUINOXES). Ptolemy reports, in the *Almagest*, Book VII,
Chapter 2, that Hipparchus compared his own position of the bright star Spica with that of Timocharis of Alexandria. The
other had taken his about 160 years earlier. Spica stood 6° from the autumn equinox for Hipparchus and 8° for Timocharis
(as secondary accounts give them, Toomer's translation unread: `docs/project/sources/TO_READ.md`). Each referred the
position to the equinox through the Moon in a lunar eclipse.

Its place is opposite the Sun's, and so the calendar fixes
it. Two degrees in about 160 years is about $45'' a$ year. Hipparchus, cautious of the old observations, gave only a
lower bound. Ptolemy quotes it from his book *On the length of the year*: "not less than 1/100th of a degree" a year,
$36''$.

This reading comes through Toomer's translation as quoted in secondary accounts, the translation itself not reached
(`simulation/datasets/rotation_in_space.py`, PTOLEMY), and neither astronomer states an uncertainty. In modern form: the
Earth's axis turns about the pole of its orbit at $50.385'' a$ year (IERS), 1° in 71.4 years, a full turn in about 25
700 years. The torques of the Sun and the Moon on the Earth's equatorial bulge drive it. The preset computes $50.56''$
from the Earth's measured $J_2$ and dynamical flattening $H$. $H$ itself, $(C - A)/C = 3.273795 \times  10^{-3}$, comes
from the precession rate; $J_2$ comes from the orbits of satellites.

### Toutatis and the Moon, measured

The asteroid 4179 Toutatis passed 3.6 million km from the Earth in December 1992. The radar telescopes at Goldstone and
Arecibo sent it pulses. They sorted the echoes by their delay. The delay gives the distance of each part of the surface.

They also sorted them by their Doppler shift, which gives its speed toward the telescope. The result is a picture in
delay and Doppler, day after day. R. S. Hudson and S.

J. Ostro fitted a shape and a spin to the pictures
([*Science* 270, 84–86, 1995](https://doi.org/10.1126/science.270.5233.84)): a body 4.60 × 2.40 × 1.92 km, turning about
its long axis every 5.41 days while that axis swings round the angular momentum every 7.35 days on average, the tumble
of [Toutatis tumbles](preset:TOUTATIS_TUMBLES). The abstract gives no uncertainties, and the paper's text was not
reached.

Lunar laser ranging measures the Moon's free libration. Since 1969 observatories have timed laser pulses returned by the
reflectors that Apollo 11, 14 and 15 and two Soviet Lunokhods left on the surface. They do so to a few centimetres in
385 000 km. The Moon's turning about its axis wobbles in that record.

N. Rambaux and J. G. Williams separate the free
swing in longitude, 1056.13 days with an amplitude of $1.296''$
([*Celestial Mechanics and Dynamical Astronomy* 109, 85–100, 2011](https://doi.org/10.1007/s10569-010-9314-2)).
[The Moon's free libration](preset:MOON_LIBRATION) computes it as 1051.70 days. It comes from the measured
$(B - A)/C = (227.7317 \pm  0.0042) \times  10^{-6}$ of GRAIL and laser ranging (J. G. Williams and others,
[*Journal of Geophysical Research: Planets* 119, 1546, 2014](https://doi.org/10.1002/2013JE004559)). Rambaux and
Williams print no uncertainty for the period.

## Assumptions

Every assumption is stated in code, with the code that enforces it, which cites it back by id, and the tests that check
it. The registries in `physics/assumptions/tier6.py` and `simulation/assumptions.py` (`TIER6_ASSUMPTIONS`) are
authoritative. The assumptions of Tiers 0 to 5 all still hold.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| A6.1 | The units of turning | An angle is a plain number in radians; an angular velocity is radians per second; a torque is a newton metre, the dimension of a joule; a moment of inertia is a kilogram square metre; an angular momentum a kilogram square metre per second. | `tier6_rotation.units` |
| A6.2 | A shape gives a moment of inertia | A body's shape spreads its mass evenly: a disc's moment of inertia about its centre is $1/2 m r^2, a$ box's $m (w^2 + h^2) / 12, a$ thin rod's $m L^2 / 12, a$ dumbbell's $m L^2 / 4$. About a parallel axis at distance d it is $I + m d^2$. | `tier6_rotation.shapes.Disc.inertia`, `tier6_rotation.shapes.Box.inertia`, `tier6_rotation.shapes.Dumbbell.inertia`, `tier6_rotation.closed_form.parallel_axis`, `tier6_rotation.body.RigidBody.inertia` |
| A6.3 | A torque is r cross F | A force applied at a point turns a body about its centre of mass with the torque r x F, r the point's offset from the centre: in a plane one number, positive counterclockwise. The same force also moves the centre as any force does. | `tier6_rotation.closed_form.torque`, `tier6_rotation.body.RigidBody.apply_torque`, `tier6_rotation.body.RigidBody.apply_force_at` |
| A6.4 | Torque turns as force moves | The angular acceleration is the net torque over the moment of inertia, alpha = tau / I; under a constant torque the orientation is theta0 + omega0 t + 1/2 alpha $t^2. A$ step turns the body by forward or symplectic Euler, declaring the 1/2 ∣alpha∣ $\mathrm{d}t^2$ each leaves out on its orientation, or by velocity Verlet, exact under a constant torque. | `tier6_rotation.closed_form.angular_acceleration`, `tier6_rotation.closed_form.orientation_at`, `tier6_rotation.closed_form.angular_velocity_at`, `tier6_rotation.body.RigidBody.step`, `tier6_rotation.body.RigidBody.turn` |
| A6.5 | A rigid body turns in a plane | A rigid body is Tier 2's particle with a shape, an orientation and a spin; its orientation is a single angle, so it lives in a scene of two axes. Relaxed by re-opening 2: a body turning in three axes about a centre that stays put is a SpinningBody (A6.15 to A6.20). | `tier6_rotation.body.RigidBody`, `tier6_rotation.body.RigidBody.step` |
| A6.6 | A pull from far away acts where the mass is | A disc's or a box's mass is taken at its centre for a pull from far away; a dumbbell's at its two lumps, so that a pull that differs across it gives a torque. | `tier6_rotation.shapes.Disc.lumps`, `tier6_rotation.shapes.Box.lumps`, `tier6_rotation.shapes.Dumbbell.lumps`, `tier6_rotation.turning.pull` |
| A6.7 | Angular momentum and rotational energy | A body's angular momentum about its centre is I omega, and about a point P adds the orbital part (x - P) x m v; with no torque it is kept. Its rotational kinetic energy is 1/2 I omega^2. | `tier6_rotation.body.RigidBody.angular_momentum`, `tier6_rotation.body.RigidBody.rotational_kinetic_energy` |
| A6.8 | A pulled body turns by Verlet, its error estimated | A rigid body pulled by fixed masses is stepped by velocity Verlet in its place and its angle together; as at Tier 5, the error each step leaves out is estimated from a run at half the step and declared in the ranges of the place, the velocity, the angle and the spin. | `tier6_rotation.turning.Tumbling`, `tier6_rotation.turning.Tumbling.step` |
| A6.9 | A rigid body is a body with a mass and a shape, in a plane | A scene of two axes may hold rigid bodies: bodies with a mass, a shape, an angle and a spin. A new mass keeps the shape, and the moment of inertia follows it; a reset brings back the start angle, spin and torques. | `simulation.scene.Scene.add_rigid_body`, `simulation.scene.Scene.set_mass`, `simulation.scene.Scene.reset` |
| A6.10 | Torques by name | A rigid body's named torques act from when they are set until changed or ended, each step, beside its forces; their sum over the moment of inertia turns it. | `simulation.scene.Scene.set_torque`, `simulation.scene.Scene.torques`, `simulation.scene.Scene.step` |
| A6.11 | The turning is checked every step | A rigid body's angle and spin have a calculator of their own, in closed form under the torques in force, begun again at every change of torque and every edit by hand; after every step the simulated angle and spin must agree with it, or the step fails. Under the World a rigid body turns by the scene's integrator. | `simulation.scene.Scene._spin`, `simulation.scene.Scene._set_spin`, `simulation.scene.Scene._validate`, `simulation.scene.Scene.step`, `simulation.scene.Spin` |
| A6.12 | The turning is read | A rigid body's angle, spin, angular acceleration, moment of inertia, torques, angular momentum and rotational energy are read beside the calculator's angle and spin. | `simulation.scene.Scene.turning_of`, `simulation.readings.turning` |
| A6.13 | A frame that turns with a rigid body | Tier 6 re-opened: a frame riding a rigid body may turn with it, its axes at the body's angle θ, turning at ω with α the body's named torques over its moment of inertia. A body reads x' = Rᵀ (x - X), and its acceleration there by the product rule. The first two laws hold there once four forces are counted: the frame force -m Rᵀ A, the centrifugal m ω² x', the Coriolis -2 m ω k × v' and the Euler -m α k × x'. After every step, counted, the two computations must agree within their ranges, or the step fails. Only in a plane (A6.5). | `simulation.scene.Scene.set_frame`, `simulation.frames.observe`, `simulation.frames.check`, `simulation.frames._spin`, `tier6_rotation.frames.seen`, `tier6_rotation.frames.motion`, `tier6_rotation.frames.forces` |
| A6.14 | A rigid body passes a push across itself at once | Tier 6 re-opened at Tier 9: a force at one point of a rigid body moves and turns the whole body within the step it acts, its far side included, as if its speed of sound were infinite. A real body carries the push at its speed of sound c, crossing a length L in $\tau  = L/c$; Tier 9 bounds what this leaves out, $(2/3) a \tau^2$ in place under a steady push and $\Delta{}v \tau$ after a blow, for a uniform bar (A9.14). The id A6.13 was taken by the turning frame, so the Tier 9 plan's A6.13 is registered as A6.14. | `tier6_rotation.body.RigidBody.apply_force_at`, `tier6_rotation.body.RigidBody.step` |
| A6.15 | An inertia tensor with three principal moments | Diagonal in the principal axes; no moment exceeds the sum of the other two; an ellipsoid's $I_1 = m (b^2 + c^2)/5$. | `tier6_rotation.space.Ellipsoid`, `InertiaTensor` |
| A6.16 | Euler's equations in the body's frame | $I \dot{\omega} = \tau  - \omega  \times  (I \omega)$; $L = q (I \omega) q$*; $E = \frac{1}{2} \omega  \cdot  I \omega$. | `tier6_rotation.space.euler_rates`, `SpinningBody` |
| A6.17 | An orientation is a unit quaternion | $\dot{q} = \frac{1}{2} q (0, \omega)$; each step checks that the squared length of q lies within $10^{-9}$ of 1 and divides q by its length. | `tier6_rotation.space.Quaternion`, `_rk4` |
| A6.18 | A body in space turns by Runge and Kutta, its error estimated | Order four in binary64; the error from a half-step run, × 16/15, plus a rounding allowance. | `tier6_rotation.space.SpinningBody.step` |
| A6.19 | A point mass turns a body with a shape by its gradient | MacCullagh's $(3 G M / r^5) r \times  (I r)$; an oblate planet from $J_2$ and H. | `tier6_rotation.space.gravity_gradient_torque`, `InertiaTensor.oblate` |
| A6.20 | The calculator of a body in space | The polhode's period by the arithmetic-geometric mean, the growth rate, a moon's swing, the averaged precession, each a proven range. | `tier6_rotation.closed_form_space` |
| A6.21 | A body turning in three axes is a system on the scene's clock | Sub-stepped to the scene's time, reset with it; a free body's L and E checked every step. | `simulation.bodies_in_space`, `Scene.add_body_in_space` |

## Measured and logged

| Run | Measured | Exact |
|---|---|---|
| Wheel, $2 \mathrm{kg}, r 0.5 \mathrm{m}, 3 \mathrm{rad}/\mathrm{s}, 5 \mathrm{s}, \mathrm{d}t = 10 \mathrm{ms}$ | angle 15 ± 2e-13 rad; angular momentum $0.75 \mathrm{kg} \mathrm{m}^2/s$ | 15 rad; $0.75 \mathrm{kg} \mathrm{m}^2/s$ |
| Wheel, $I 0.5 \mathrm{kg} \mathrm{m}^2, 5 N m$ for $2 \mathrm{s}, \mathrm{d}t = 1 \mathrm{ms}$ | spin 20 rad/s; angle 19.99 ± 0.01 rad | 20 rad/s; 20 rad, Euler's lag $\frac{1}{2} \alpha  t \mathrm{d}t = 0.01 \mathrm{rad}$ |
| Same under velocity Verlet | angle 20 rad, range rounding alone | 20 rad |
| Flywheel, $I 0.9 \mathrm{kg} \mathrm{m}^2, 50 \mathrm{rad}/\mathrm{s}, -9 N m, 4.5 \mathrm{s}$ | spin 5 rad/s; angle 123.773 ± 0.023 rad | 5 rad/s; 123.75 rad |
| One torque on a disc, a square and a rod, 2 s | spins 2.667, 2, 4 rad/s; each $2 \mathrm{kg} \mathrm{m}^2/s$ | $\alpha  = 1.333, 1, 2 \mathrm{rad}/\mathrm{s}^2$ |
| Baton under Verlet on the Earth, to its return to 1.5 m | noticed at 1.996 s, window 1.995 to 1.996 s; centre at (3.9920, 1.4989 ± 1.2e-7) m; angle 25.081736 ± 6.4e-13 rad; energy 34.4805572 J kept | 1.99588 s at 3.99176 m; $12.566 \times  1.996 = 25.081736 \mathrm{rad}$ |
| Asteroid, a 2e9 kg dumbbell 100 m long at 45°, 10 000 km out, 600 s | spin surely below zero; angular momentum about the planet agrees with its start | turned toward the planet's line |
| Reaction wheel: satellite 750 kg, 2 m square; wheel 16 kg, r 0.25 m; ±0.5 N m for $56 \mathrm{s}, \mathrm{d}t = 10 \mathrm{ms}$ | wheel 56 rad/s, 1568 rad; satellite −0.056 rad/s, −1.568 rad; angular momentum $-4.5 \times  10^{-12} \pm  8.1 \times  10^{-12} \mathrm{kg} \mathrm{m}^2/s$; energy 784.784 J | $I = 500$ and $0.5 \mathrm{kg} \mathrm{m}^2$; ½ × 0.001 × 56² = 1.568 rad, 89.84° |
| Couple, 2 N m on a 6 kg plank 2 m long; push, 2 N on another, 3 s | spin 3 rad/s, angle 4.5 rad, centre at rest; the other at 1 m/s, moved 1.5 m, angle 0 | $I = 2 \mathrm{kg} \mathrm{m}^2$; $a = 1/3 \mathrm{m}/\mathrm{s}^2$ |
| One torque of 1 N m on a 20 kg disc r 0.5 m and 2.5 kg dumbbells 2 m and 1 m long, 2 s | spins 0.8, 0.8, 3.2 rad/s; each $2 \mathrm{kg} \mathrm{m}^2/s$; energy 4.8 J | $I = 2.5, 2.5, 0.625 \mathrm{kg} \mathrm{m}^2$ |

### Measured data

Foucault's pendulum is Tier 6's measurement. E. Scatena and V. A. Cammarosano ran a 2.4 m pendulum with a 7 kg bob at
Blumenau, 26.9208° S, in four runs. They found its plane turning at 6.8, 6.8, 7.0 and 7.1 degrees an hour, each with a
standard uncertainty of 0.3 degrees an hour. The standard deviation between turns is over the square root of their
number (Revista Brasileira de Ensino de Física 48, e20260135, 2026, Table 5).

Newton's laws read on the turning Earth predict
$\Omega  \sin  \lambda  = 7.292115 \times  10^{-5} \times  \sin  26.9208\circ  = 3.30157 \times  10^{-5} \mathrm{rad}/\mathrm{s}, 6.81$
degrees an hour, its range from the run's places. Against each run the prediction lies 0.03, 0.03, 0.63 and $0.97\sigma$
away: agrees, four times ([Foucault's pendulum on the turning Earth](preset:FOUCAULT_PENDULUM_AT_BLUMENAU), its evidence
rows; A0.40). Foucault's own Paris figure of 1851 enters when we read its text (docs/project/sources/TO_READ.md).

Tier 5's trigger, measured: the Moon turns once on its axis in 655.720 h. It goes round the Earth in 27.3217 days,
655.721 h (D. R. Williams, Moon Fact Sheet, NSSDCA). The torque of a pull that varies across a body, which Tier 6
computes for the dumbbell asteroid, has locked the Moon's spin to its orbit. The sheet prints no uncertainty, and the
figures enter no comparison.

The lock itself came about through tides raised in the Moon's body. A body that flexes lies beyond A6.14's rigid one.

The spec's trigger to leave, a spinning box dropped onto a spinning box, has no measurement here. Tier 7 sets Newton's
ratios of restitution beside its contacts.

## Deliberately left out

- A body in space whose centre moves, and contact between bodies in space (Tier 8).
- The point where two shapes touch, and a collision that spins bodies: Tier 7. Tier 4's collisions still act along the
  line of centres, and a rigid body's radius, if it has one, is still Tier 4's placeholder.
- A hinge that holds the end of a rod through its swing: Tier 8's joints. Tier 6 gives the rod's angular acceleration at
  the moment of release.
- Forces applied off the centre in a scene: the engine has `apply_force_at`; the scene sets torques by name.
- Rigid bodies pulling one another, and rigid bodies under gravitation in a scene: the engine's `Tumbling` turns one
  body pulled by fixed masses.

## Departures from the spec

1. A dumbbell besides the circle and the box. The spec names `Circle(radius)` and `Box(width, height)`. Tier 5's trigger
   is an asteroid of two lumps. So a dumbbell is the shape that answers it. A circle here is a disc, its mass spread
   over it.
2. The pivoted rod at release only. The spec's acceptance scenario checks $\alpha$ at release against $\tau  = I \alpha$
   about the rod's end. Tier 6 computes that instant with the parallel-axis theorem. Holding the end in place through
   the swing is a constraint, Tier 8's.
3. Shapes replace no placeholder yet. The spec suggests replacing Tier 4's radius check with shape-aware geometry here,
   to prepare Tier 7. Contact between shapes is Tier 7's, and nothing in Tier 6 needs it; the radius stays Tier 4's.

## The trigger to leave

`tests/test_tier6_spinning_boxes.py` asks Tier 6 for what it cannot do. A spinning box falls onto a box spinning the
other way. A blow through the centre of mass moves a box without turning it. A blow at a corner moves it and spins it,
by r × J for the impulse J at the offset r. Tier 6's bodies have shapes and spins, but nothing finds where two shapes
touch.

So there is no contact point to cross an impulse with. The test asks for the point where the boxes touch and fails,
marked as an expected failure, strictly. Contact points and impulses at them are Tier 7's.

## Concepts and code

| Concept | Formal role | Code (layer) |
|---|---|---|
| Cross product in a plane | $a \times  b = a_x b_y - a_y b_x$ | `tier1_vectors.vector.Vector.cross` (engine, a re-opening) |
| Moment of inertia | $\Sigma  m r^2$, by shape | `tier6_rotation.shapes.Disc`, `Box`, `Dumbbell` (engine) |
| Parallel axes | $I + m d^2$ | `tier6_rotation.closed_form.parallel_axis` (engine) |
| Torque | $\tau  = r \times  F$ | `tier6_rotation.closed_form.torque`, `RigidBody.apply_force_at` (engine) |
| Turning under a constant torque | $\theta_0 + \omega_0 t + \frac{1}{2} \alpha  t^2$ | `tier6_rotation.closed_form.orientation_at` (engine); `Spin` (simulation) |
| A rigid body | a particle with a shape, an angle and a spin | `tier6_rotation.body.RigidBody` (engine); `Scene.add_rigid_body` (simulation); the Objects panel's Shape (sandbox) |
| A vector turned by an angle | $R(\theta) r = r \cos  \theta  + r\perp  \sin  \theta, r\perp  = (-r_y, r_x)$ | `tier6_rotation.body.turned`, `perpendicular` (engine) |
| A pull that turns | $\Sigma  r_i \times  F_i$ over the lumps | `tier6_rotation.turning.pull`, `Tumbling` (engine) |
| Angular momentum, rotational energy | $I \omega, (x - P) \times  m v$; $\frac{1}{2} I \omega^2$ | `RigidBody.angular_momentum`, `rotational_kinetic_energy` (engine); the Inspector (sandbox) |

## The presets

[A rod from lumps](preset:ROD_FROM_LUMPS) builds the 1 kg, 1 m rod out of 2, 4, 8, 16, 32 and 64 equal lumps, each
struck by one torque, and runs them to 0.5 s. At 0.5 s every rod carries the same angular momentum, 0.5 ± 1.4e-14 kg
m²/s. The angle each turns falls as the lumps multiply, from 1.996 ± 0.0041 rad at two lumps to 1.49737 ± 0.0031 rad at
sixty-four, the thin rod's limit. The run marks its energy and angular-momentum laws as changing, as the environment
allows, because the torque is a named force.

## Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 19, "Rotating Rigid Bodies - Moment of
  Inertia - Parallel Axis and Perpendicular Axis Theorem - Rotational Kinetic Energy - Fly Wheels - Neutron Stars -
  Pulsars". Lecture 20, "Angular Momentum - Torques - Conservation of Angular Momentum - Spinning Neutron Stars -
  Stellar Collapse". Lecture 21, "Torques - Oscillating Bodies - Hoops". The titles come from the listing at
  archive.org/details/MIT8.01F99. The spec's range for Tier 6 runs to Lecture 24, "Rolling Motion - Gyroscopes", whose
  rolling needs friction (Tier 8) and whose gyroscopes need rotation in three axes.
  <https://archive.org/details/MIT8.01F99>
- MIT 8.01 Fall 1999 (Lewin), Lecture 3, "Vectors - Dot Products - Cross Products - 3D Kinematics": the cross product,
  shown there and built here when torque needed it. <https://archive.org/details/MIT8.01F99>
- MIT 18.06 Linear Algebra, Spring 2010, Gilbert Strang: the rotation of the plane as a linear map,
  $R(\theta) = [[\cos  \theta, -\sin  \theta ], [\sin  \theta, \cos  \theta ]]$, composing by adding angles. The spec's
  source for Tier 6, read here through the turned vector $R(\theta) r$ of A6.6 and the frame's $R^T$ of A6.13.
  <https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/>
- Nilson Souto, "Video Game Physics Tutorial", Toptal, Part I, "An Introduction to Rigid Body Dynamics": the rigid
  body's state, its angle and its spin. The torque from a force at a point, told as the same pipeline Tier 7 builds on.
  <https://www.toptal.com/game/video-game-physics-part-i-an-introduction-to-rigid-body-dynamics>
- D. R. Williams, Moon Fact Sheet, NASA Space Science Data Coordinated Archive
  (nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html): the sidereal rotation and revolution periods.
  <https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html>
- G.-G. Coriolis, "Sur les équations du mouvement relatif des systèmes de corps", Journal de l'École polytechnique 15,
  142 (1835): the force of relative motion that bears his name. D. Kleppner and R. Kolenkow, An Introduction to
  Mechanics (2nd ed., 2014), chapter 9, "Noninertial Systems and Fictitious Forces": the rotating frame's
  transformation, derived as above.

  L. Foucault, Comptes rendus de l'Académie des sciences 32, 135 (1851). E. Scatena and V. A.

  Cammarosano, Revista Brasileira de Ensino de Física 48, e20260135 (2026), Table 5. G. Petit and B. Luzum (eds.), IERS
  Conventions (2010), IERS Technical Note 36, Table 1.2.
- L. Foucault, "Démonstration physique du mouvement de rotation de la Terre au moyen du pendule", *Comptes rendus de
  l'Académie des sciences* 32, 135–138 (1851): the cellar's 2 m wire and 5 kg sphere, the burnt thread, the 11 m wire at
  the Observatoire
  <https://fr.wikisource.org/wiki/D%C3%A9monstration_physique_du_mouvement_de_rotation_de_la_Terre_au_moyen_du_pendule>.
- E. Scatena and V. A. Cammarosano, *Revista Brasileira de Ensino de Física* 48, e20260135 (2026), Table 5: the four
  runs at Blumenau <https://www.scielo.br/j/rbef/a/hsv8dhmVLGM85JyyM8W3H9k/?lang=en>.
- G. Petit and B. Luzum (eds.), *IERS Conventions (2010)*, IERS Technical Note 36: chapter 1, Table
  $1.1 (\Omega, H, J_2)$ <https://iers-conventions.obspm.fr/content/chapter1/icc1.pdf>; chapter 5, the precession
  <https://iers-conventions.obspm.fr/content/chapter5/icc5.pdf>.
- Ptolemy, *Almagest* VII.2, translated by G. J. Toomer, *Ptolemy's Almagest* (Princeton, 1998): Hipparchus's Spica and
  his bound on the precession; read through secondary accounts.
- R. S. Hudson and S. J. Ostro, "Shape and non-principal axis spin state of asteroid 4179 Toutatis", *Science* 270,
  84–86 (1995) <https://doi.org/10.1126/science.270.5233.84>.
- N. Rambaux and J. G. Williams, "The Moon's physical librations and determination of their free modes", *Celestial
  Mechanics and Dynamical Astronomy* 109, 85–100 (2011) <https://doi.org/10.1007/s10569-010-9314-2>; J. G. Williams and
  others, "Lunar interior properties from the GRAIL mission", *Journal of Geophysical Research: Planets* 119, 1546–1578
  (2014) <https://doi.org/10.1002/2013JE004559>.


## Re-openings

Tier 6 was closed. The log here records each change made to it since, in a commit of its own.

1. A frame that turns (2026-10-06, Newton's laws made explicit). Tier 2's frames ride a body with their axes parallel to
   the scene's (A2.20). A frame turning with a ride was out of reach. The centrifugal, Coriolis and Euler forces had no
   derivation in the code. A6.13 adds `physics/rotation/frames.py` (`seen`, `motion` by the product rule, `forces`),
   `Scene.set_frame(rider, turning=True)`, the turning rows of `simulation/frames.py` and its check.

   The "turning with it" box of the Frame tab. Presets:
   [A ball across a merry-go-round](preset:BALL_ACROSS_A_MERRY_GO_ROUND),
   [Foucault's pendulum on the turning Earth](preset:FOUCAULT_PENDULUM_AT_BLUMENAU).
2. A body turning in three axes (2026-10-08, the historical presets, B4). Toutatis and the precession of the equinoxes
   meet the spec's "3D rotation stays out until a 3D scenario is written". The failing test was the racket's flip
   (`tests/test_tier6_space.py`). A6.15 to A6.21 add `physics/rotation/space.py`, `closed_form_space.py`,
   `simulation/bodies_in_space.py` and the presets of `tier6_3d.py`. A6.5's statement and its refusal now name
   `SpinningBody`. See *Re-opening 2: a body turning in three axes*.
3. A rigid body passes a push across itself at once, stated (2026-10-06, Tier 9; commit dda6b02). Tier 6's bodies moved
   and turned whole under a force at one point, and nothing named the idealization. A6.14 states it, cited on the lines
   that apply a force at a point and step the body (`RigidBody.apply_force_at`, `RigidBody.step`). A rigid body is the
   limit of a material whose speed of sound is infinite.

Tier 9 bounds what it leaves out. The bound is $(2/3) a \tau^2$
   in place under a steady push and $\mathrm{d}v \tau$ after a blow. Here $\tau  = L / c$ is the time sound takes to
   cross the body (A9.14).
4. A solid ball (2026-10-07, the cue ball). A billiard ball sliding on the cloth rolls once friction has brought its
   speed to $\omega  R$. It then keeps 5/7 of its speed. The 5 is the 2 of a solid sphere's I = 2/5 m R² (Tier 8's
   notes, *A cue ball slides, then rolls*). A Disc, $I = \frac{1}{2} m R^2$, keeps 2/3.

So the cue ball needs its own
   shape. `shapes.Ball` is a solid sphere moving in a plane through its centre. Its outline in that plane is a disc of
   radius $R$. So it touches as a Disc does.

   Its moment of inertia about the diameter at right angles to the plane is $2/5 m R^2 (A6.2)$. Nothing else changed: a
   ball turns in the plane alone, about that one axis (A6.5).
5. A thin ring (2026-10-09, the race down a ramp). Three round bodies of one mass and one radius roll down one slope at
   $g \sin  \theta /(1 + k)$, with $k = I/(m r^2)$. A ball $(k = 2/5)$ comes first, a disc $(k = 1/2)$ next, and a ring
   $(k = 1)$ last. The ring needs its own shape.

`shapes.Ring` holds all its mass at its rim, so $I = m r^2 (A6.2)$. Its
   outline is a disc of radius r. So it touches as a Disc does. For a pull from far away its mass sits at its centre by
   symmetry (A6.6).

   Nothing else changed. Preset: [Three rollers race down a ramp](preset:ROLLING_RACE).
6. The mean stops at its narrowest step (2026-10-14, the rigour sweep, Tier 6 audit finding D3, sprint 5).
   `closed_form_space.agm` stopped when the iterates met within a bare 1e-16, a tolerance with no derivation (spec rule
   8) that never fired: each root step adds the ranges of a and b. So the gap's upper end rose again once the iterates
      met. All 40 steps ran, and $M(1, 0.5)$ came out 2.75e-9 wide, and the racket's polhode period 3.7e-8 of itself.
      Every step's hull $[b_n$.lower, $a_n$.upper] holds $M (b_n \le  M \le  a_n$, each iterate computed with outward
      rounding). So any step is sound, and the narrowest is best.

The loop now stops at the first step whose hull is not
      narrower than the step before. It returns that step's hull through `between`. `AGM_STEPS = 40` stays as a cap. The
      width compared at each step is that of the range `between` returns. It runs from the lower of the two lower ends
      to the higher of the two upper ends.

   So the stop is right for inputs in either order and for boxes that overlap. From the first step on, the arithmetic
   mean is not below the geometric for every pair in the boxes. The proof is in `agm`'s docstring and
   `docs/notes/rigor/archive/tier6_audit.md`, section 4.4. The failing test:
   `tests/test_tier6_space.py::test_agm_stops_at_its_narrowest`. $M(1, 0.5)$ is now 1.3e-15 wide.

The narrowest hull is
   8.9e-16. The midpoint-radius range holding it costs a few units of rounding more. Rigour sprint F12d, with the ends
   stored with the value, brings it to the hull. The polhode period is below 1e-12 of itself.
7. A rod of N lumps (2026-10-19, the passage from discrete to continuous, slice 26,
   `docs/project/plans/discrete_to_continuous.md`, section 3, item 4). Tier 6's shapes were a disc, a box and a
   dumbbell. A rigid body is one shape. A rod of $N$ equal lumps at the midpoints of $N$ equal cells has the moment of
   inertia sum $m_i x_i^2 = (m L^2/12)(1 - 1/N^2)$. It is short of the thin rod's m L^2/12 by m L^2/(12 N^2). That gap
   is the model error, and the criterion is the lump spacing against the rod, 1/N. The failing test
   (`tests/test_tier6_lumped_rod.py`): no shape gave the moment of N lumps.

   So the lumps could not build the rod. Added: `shapes.LumpedRod` (`lumps`, `inertia` as the sum over the
   lumps, `model_error`), A6.22 at the end of the engine registry, and the preset `ROD_FROM_LUMPS`. Changed to take the
   new shape: `simulation/rigidity.py` (`longest`) and `simulation/readings.py` (`shape_words`). Excluded: a general
   assembly of rigid bodies, which the rod does not need. Ref: MIT 8.01 Fall 1999 (Lewin), Lecture 19.

   This note derives the midpoint sum, with no source cited for it.
