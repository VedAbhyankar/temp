# Tier 10: one function for every motion, the Lagrangian and the Hamiltonian

Tier 9 closed on a double pendulum built from Tier 8's joints. It has two 1 kg bobs on two 1 m rods, let go in their
slow normal mode at θ₁ = 2°, θ₂ = $\sqrt{2}$ × 2°. Its equations, written force by force, hold a rod's pull at each
joint. Each joint carried a violation that the step corrected by moving the bobs. Each correction moved energy, and the
energy drifted at its joints by more than the test allowed (`tests/test_tier9_double_pendulum.py`). A third rod would
have tripled the page of forces.

Tier 10 writes the same pendulum as one function. Its coordinates are the two angles, its places
$x_1 = \ell (\sin  \theta_1, -\cos  \theta_1)$ and $x_2 = x_1 + \ell (\sin  \theta_2, -\cos  \theta_2)$. Its potential
is the planet's pull on each bob, and from $L = T - U$ the engine takes every derivative by nested dual numbers, exact
within its range. The rods' pulls never appear: the constraint lives in the coordinates.

Stepped by RK4 at 1 ms for 20
s, the pendulum keeps its energy within $10^{-9}$ of its swing's. Its slow mode swings at 2.39845 rad/s less the
amplitude's own correction, $1.04 \times  10^{-4}$ of it (`tests/test_tier10_lagrangian.py`, Tier 9's trigger in Tier
10's vocabulary). A triple pendulum is three lines of places.

This tier asks whether one rule yields every motion, in whatever coordinates suit it, and what that rule forbids a body
from doing.

## Scope

### In

Generalized coordinates, each with its dimension (`coordinates.py`). A system given by the places of its masses, or by T
written by hand. Its potential U(q, t) (`lagrangian.py`). The Euler–Lagrange equations by nested dual numbers, solved
through a mass matrix factored with interval pivots (`linear.py`). The Hamiltonian by the Legendre transform
(`hamiltonian.py`).

Forward Euler and RK4 as baselines. Störmer–Verlet for a separable H. The implicit midpoint rule for any H, each step
proven by Krawczyk's test (`integrators.py`, `krawczyk.py`). A step's Jacobian and its symplectic defect. H's proven
band under Verlet for a linear system (`bands.py`).

Noether's kept quantities, found from L's symmetries (`noether.py`). Equilibria and normal modes, each root proven
(`modes.py`). Pulls as $r^{-n}$, the eccentricity vector and Poisson brackets (`central.py`, `brackets.py`). Twins and
Benettin's Lyapunov estimate (`chaos.py`). Clouds of states and their area (`cloud.py`).

A catalogue of named systems (`catalog.py`). In the scene: systems, twins, clouds and the Noether table
(`simulation/systems.py`).

Forbidden at this tier (spec, Tier 10). Symbolic differentiation, a computer-algebra system. Nonholonomic constraints.
Dissipation written into L. Velocity-dependent potentials beyond turning coordinates. Fields as coordinates.

### Trigger to leave

Two charged pith balls on threads hang straight down in every Tier 10 Lagrangian. Coulomb's law spreads them 0.13139 m
apart (`tests/test_tier10_charged_pith_balls.py`, see *The trigger to leave*).

## The lesson

### One function in place of forces

Newton's laws ask for every force on every body. Lagrange's rule asks for one number at each moment, $L = T - U$. It
says the motion between two given places at two given times is the path along which the action $S = \int  L \mathrm{d}t$
is stationary. Change the path by a small $\delta{}q(t)$ that vanishes at the ends, and S changes by nothing to first
order. Integrating by parts,

$$
\delta{}S = \int  (\partial{}L/\partial{}q - d/\mathrm{d}t \partial{}L/\partial \dot{q}) \delta{}q \mathrm{d}t,
$$

and this is zero for every $\delta{}q$ only where

$d/\mathrm{d}t (\partial{}L/\partial \dot{q}_i) = \partial{}L/\partial{}q_i$, for each coordinate i,

the Euler–Lagrange equations. For one free body in Cartesian coordinates, $T = \frac{1}{2} \mathrm{m}$ ẋ · ẋ,
$\partial{}L/\partial$ẋ $= m$ ẋ and $\partial{}L/\partial{}x = -\nabla{}U$. The equations are m ẍ $= -\nabla{}U$:
Newton's second law. The engine checks this limit every step for two bodies in mutual gravitation, their accelerations
equal to Tier 5's within their ranges (`tests/test_tier10_newton_limit.py`).

Why must the sign be minus? Write $L = T + U$ for a ball near the ground, $U = m g y$: the equation becomes m ÿ
$= +m g$. The ball falls up at $9.82022 \mathrm{m}/\mathrm{s}^2$. The minus sign is what makes a potential's slope a
force pointing downhill. The engine keeps $L = T + U$ as a flagged what-if (A10.1), a system of sign −1. The scene runs
it: a pendulum with $L = T + U$ let go at 5° swings away from the bottom (`tests/test_simulation_systems.py`).

### The action of a path

The principle admits a measurement. Take a true path $q(t)$ between two events and add a wiggle that vanishes at both
ends, $\eta (t) = \epsilon  \sin (\pi (t - t_0)/\tau), \tau$ the span. Expanding L to second order,

$$
S(\epsilon) - S(0) = \frac{1}{2} \int  (M \dot{\eta}^2 - K \eta^2) \mathrm{d}t + O(\epsilon^3),
$$

with M the mass and K the curvature of U along the path. The first-order term is zero because q is a true path. For a
ball in a pull $g, K = 0$ and the change is $m \pi^2 \epsilon^2/(4\tau) > 0$: the true path is a minimum. A 1 kg body,
thrown up for 1 s and wiggled by 10 cm gains 0.0246740 J s.

In the planet's real pull, whose strength falls with height,
$U'' = -2 G M m/r^3$ adds $-U'' \epsilon^2 \tau /4 = 7.7 \times  10^{-9} J s$. Simpson's rule with its Richardson
estimate finds both within 10⁻⁹ (`physics/analytical/action.py`, `tests/test_tier10_section.py`). For a small swing,
$M = m \ell^2$ and $K = m g \ell$, the change is $(m \ell^2 \epsilon^2 \tau /4)(\pi^2/\tau^2 - \omega^2)$: positive
while $\tau$ is shorter than $\pi /\omega$, half a period, and negative past it.

A 1 m pendulum at rest wiggled by 0.01 rad over 0.5 s gains $3.70728 \times  10^{-4} J s$. Over 1.5 s it loses
$2.03763 \times  10^{-4} J s$. The true path is then a saddle of S: the principle is one of stationary action, and
"least" holds only for short spans (Jacobi's condition). In the planet's pull, $U = -G M m/r$ with
$r^2 = \ell^2 + R^2 - 2R\ell  \cos  \theta$, so $m \ell^2 \omega^2 = G M m R \ell /(R - \ell)^3$: the pull's slant
across the swing adds $\ell /R$ to $\omega^2, 1.9 \times  10^{-11} J s$ here, and the run resolves it.

### The equations by dual numbers

The engine never writes the Euler–Lagrange equations out. Expanded, they are

$$
M \ddot{q} = \partial{}L/\partial{}q - C \dot{q} - \partial^2L/\partial \dot{q}\partial{}t,
$$

with M the mass matrix $\partial^2L/\partial \dot{q}\partial \dot{q}$. Each entry is one evaluation of L at a state
seeded with nested dual numbers. A number $a + b \epsilon$ with $\epsilon^2 = 0$ carries its slope b exactly through
every operation, so seeding $\dot{q}_i$ and $\dot{q}_j$ gives $M_{\mathrm{ij}}$. A seed along $(\dot{q}, 1)$ in (q, t)
gives the time derivative of $\partial{}L/\partial \dot{q}$ along the motion.

Where T comes from the places of the
masses, Lagrange's two identities reduce the work: $M = \Sigma  m J^T \mathrm{J}$, with $J = \partial{}x/\partial{}q$ by
one seed per coordinate (A10.2). The engine factors the mass matrix as $L D L^T$ with each pivot a range. A pivot whose
range reaches zero refuses the state (A10.3). The same happens at a cycloid's cusp, where a bead has no mass to move
along its coordinate.

### Coordinates of your choosing

The constraint of a rod or a wire never enters as a force. A bead on a hoop of radius R, turned at $\Omega$ about its
upright diameter, has one coordinate $\theta$ from the bottom. Its place
$(R \sin  \theta  \cos  \Omega{}t, -R \cos  \theta, R \sin  \theta  \sin  \Omega{}t)$ moves with t. Its L is
$\frac{1}{2} m R^2(\dot{\theta}^2 + \Omega^2 \sin^2 \theta) - U(\theta)$: the hoop's turning adds a term that pushes the
bead out from the axis. Held still on the hoop the bead feels
$U_{\mathrm{eff}} = -m g R \cos  \theta  - \frac{1}{2} m R^2 \Omega^2 \sin^2 \theta$, whose slope vanishes at the bottom
and, once $\Omega^2 > g/R$, at $\cos  \theta_0 = g/(R \Omega^2)$.

Below $\sqrt{g/R} = 4.43175 \mathrm{rad}/\mathrm{s}$ for $R = 0.5 \mathrm{m}$ the bottom is the one rest. Above, it
becomes a hilltop and two valleys appear at $\pm \theta_0, a$ pitchfork. At Ω = 6 rad/s, θ₀ = 56.937° and the bead
swings about it at Ω sin θ₀ = 5.0284 rad/s (`tests/test_tier10_catalog.py`,
[A bead climbs a spinning hoop](preset:BEAD_ON_A_SPINNING_HOOP)).

Coordinates may also turn. The scene's frame stays inertial (A2.10, restated in this tier). A system may still name its
places in axes that turn, a turntable's or the ground of a turning planet. The engine reads those places into the
inertial frame before it writes T (A10.12). With y the place in the turning axes, ẋ = R(ẏ $+ \Omega  \times  y)$, so
$T = \frac{1}{2} m |$ẏ$|^2 + m$ ẏ $\cdot  (\Omega  \times  y) + \frac{1}{2} m |\Omega  \times  y|^2$.

The Euler–Lagrange equations turn the middle term into the Coriolis force $-2 m \Omega$ × ẏ and the last into the
centrifugal pull $-m \Omega  \times  (\Omega  \times  y)$. The scene types no fictitious force, and nothing in the
engine knows the words. On the Earth's ground at latitude $\phi, x$ east, y up and z north. The axes seen from the stars
are up $= (\cos  \phi  \cos  \Omega{}t, \cos  \phi  \sin  \Omega{}t, \sin  \phi)$, east
$= (-\sin  \Omega{}t, \cos  \Omega{}t, 0)$ and north

$$
= (-\sin  \phi  \cos  \Omega{}t, -\sin  \phi  \sin  \Omega{}t, \cos  \phi),
$$

and a ground place is (R + y) up + x east + z north from the centre (`physics/analytical/frames.py`). The scene turns
its planet only when asked, `set_planet("earth", turning=True, latitude=φ)` (A5.30, a logged re-opening of Tier 5).

Foucault's pendulum as it hung in the Panthéon in 1851, 28 kg on 67 m at 48.8462° N, turns its plane clockwise. Its
figures are the ones usually given, the scene's inputs, untraced to a primary source: `docs/project/sources/TO_READ.md`,
D10.1. The pendulum hangs along the plumb line. So the latitude that sets the turning is the plumb line's, $\phi_a$. The
sine law $\Omega  \sin  \phi_a$ gives 11.3251° an hour. The run, fitted over seven swings, gives 11.3166° an hour.

One correction accounts for the difference within one part in $10^5$. Let go from rest on the turning floor, the bob
carries the floor's motion about the vertical. So it swings on a thin ellipse of minor axis
$b = \Omega  \sin  \phi_a a/\omega$, whose axis turns back at (3/8) ω a b/L² (Airy). It is −0.0752% at a = 3 m
(`tests/test_tier10_frames.py`, [Foucault's pendulum in the Panthéon](preset:FOUCAULT_PANTHEON)). The momentum conjugate
to the bob's east coordinate reads 8577.3 kg m/s while the bob is at rest: $\partial{}L/\partial$ẋ holds the ground's
own motion, $\Omega  R \cos  \phi  = 306.33 \mathrm{m}/\mathrm{s}$. A canonical momentum is not m ẋ.

A ball dropped 20 m at Paris lands 1.2923 mm east of the plumb line,
$(2\sqrt{2}/3) \Omega  \cos  \phi_a h^{3/2}/\sqrt{g}$. It lands 34.3 mm south of the point straight below on the
sphere's radius, falling along the plumb line.

The plumb line's latitude. A latitude as a place states it, the Panthéon's 48.8462° N among them, is geodetic. It is the
angle between the equator's plane and the normal to the reference ellipsoid.

The plumb line follows it to within the
local deflection of the vertical, a few seconds of arc that the scene leaves out. It is not the angle of the radius from
the Earth's centre, the geocentric latitude $\phi$. The scene's Earth is a sphere of G M and R turning at $\Omega$, and
on it the two differ by the centrifugal pull alone. In the meridian plane, with s outward from the axis and z along it,
the pull at the ground is

$$
-g (\cos  \phi, \sin  \phi), g = G M/R^2,
$$

and the centrifugal pull is $\Omega^2 R \cos  \phi  (1, 0)$. Their sum, the pull a plumb line hangs along, is
$-((g - \Omega^2 R) \cos  \phi, g \sin  \phi)$, and its latitude obeys

$$
\tan  \phi_a = g \sin  \phi /((g - \Omega^2 R) \cos  \phi) = \tan  \phi /(1 - q), q = \Omega^2 R/g = \Omega^2 R^3/(G M) = 0.00344980.
$$

The tilt $\delta  = \phi_a - \phi$ from the radius follows by the tangent of a difference:
$\tan  \delta  = (\tan  \phi_a - \tan  \phi)/(1 + \tan  \phi_a \tan  \phi) = \Omega^2 R \sin  \phi  \cos  \phi /(g - \Omega^2 R \cos^2 \phi)$,
the form the tests use. At small $q, \delta  \approx  q \sin  \phi  \cos  \phi$. So the scene stands at φ = arctan((1 −
q) tan φ_a) = 48.748068°. Here δ = 0.098132°, and the plumb line points to 48.8462°. See A10.12,
`physics/analytical/frames.py`, `on_turning_planet`, which carries $\cos  \phi$ and $\sin  \phi$ as $\cos  \phi_a$ and
$(1 - q) \sin  \phi_a$ over their length, with no arctangent.

Why the plumb line's latitude and not the geocentric one. Both of the tier's effects read the vertical. The plane of a
pendulum hanging along the plumb line turns at $\Omega$'s share along it, $\Omega  \sin  \phi_a. A$ dropped body falls
along the plumb line, and Coriolis's force turns its downward velocity east by $\Omega$'s share across it,
$\Omega  \cos  \phi_a$. Had the sphere stood at the geocentric 48.8462°, its plumb line would point to 48.9443°: the
plane would turn 0.150% fast, at 11.3335° an hour with Airy's share. The fall land 0.196% short, at 1.28978 mm. Those
numbers are a sphere's, read at the wrong place.

What the sphere leaves out. The real Earth has a flattening, 1/f = 298.25642 ± 0.00001 (IERS Conventions 2010, table
1.1; `simulation/datasets/constants.py`). On its ellipsoid the geocentric latitude of a point at geodetic $\phi_a$ is
arctan((1 − f)² tan φ_a), 48.655422° at the Panthéon. It lies 0.190778° below the plumb line's: 1.94 times the sphere's
0.098132°. A sphere's own level surfaces, its pull with the centrifugal share, flatten by about $q/2 = 1/580$, the
Earth's ellipsoid by 1/298.26. The rest is the equatorial bulge's own pull, which a sphere has not.

The flattening moves the place beneath the plumb line, and with it the size of g there. But the turning reads the
direction of the vertical alone. So the sine law at the stated latitude stands on the flattened Earth to the same order.
The same method sets the prediction at Blumenau. [Foucault's pendulum at Blumenau](preset:FOUCAULT_PENDULUM_AT_BLUMENAU)
applies $\Omega  \sin  \lambda$ at the latitude Scatena and Cammarosano state, 26.9208° S, a stated latitude, the plumb
line's.

A cycloid shows a coordinate's power the other way. On $x = R(\theta  + \sin  \theta), y = R(1 - \cos  \theta)$ the arc
length from the bottom is $s = 4R \sin (\theta /2)$ and the height $y = s^2/(8R)$. In s the bead obeys
$\ddot{s} = -(g/4R) s$ exactly. It is a linear oscillator at every amplitude.

From rest anywhere on the arc it reaches
the bottom in $\pi  \sqrt{R/g} = 0.708885 \mathrm{s}$ for $R = 0.5 \mathrm{m}$: Huygens's tautochrone. The same arc from
a cusp 1 m up to a point $\pi /2 \mathrm{m}$ along beats the straight wire, 0.840351 s, though the wire is shorter. This
is Bernoulli's brachistochrone ([The quickest way down](preset:BRACHISTOCHRONE_RACE)).

### A Lagrangian typed in the sandbox

A system need not come from the catalogue.
`scene.add_typed_system(name, coordinates, parameters, kinetic, potential, start)` takes T and U as text. They are
arithmetic, a whole power written ^, and sin, cos, sqrt, exp and log. Over the coordinates, their rates written
$\mathrm{name}_{\mathrm{dot}}$, the parameters and t (`physics/analytical/typed.py`).

The engine reads the text by
recursive descent into a tree, once. The engine runs no character of it as Python, and it refuses anything outside the
grammar with its place. Evaluating the tree is the engine's own arithmetic. So a typed T carries dual numbers and ranges
as a catalogue entry does (A10.2).

The engine parses U over the coordinates, the parameters and t alone. So the engine refuses a velocity typed into U:
interactions act at once and no U bends a path by its velocity (A10.15). The spring pendulum typed by hand, T = ½ m (ṙ²
$+ r^2 \dot{\theta}^2)$ and U its spring plus the planet's pull at the bob. It gives the catalogue's accelerations equal
in floats to rounding and with overlapping ranges in the proven arithmetic. The two step together in a scene to 10⁻¹² m
(`tests/test_tier10_typed.py`).

### Equilibria and normal modes

A system at rest at q has $L = L_0(q) = -U_{\mathrm{eff}}(q)$. An equilibrium solves $\partial{}L_0/\partial{}q = 0$.
The engine finds it by Newton's method and proves it with Krawczyk's test. $K(X) = y - Y F(y) + (I - Y F'(X))(X - y)$
lying inside the box X proves one zero of F in X, unique there (A10.8).

About an equilibrium, with
$K = -\partial^2L_0/\partial{}q^2$ and M the mass matrix, small motions solve M ẍ $= -K x$, and $x = a \cos  \omega{}t$
solves them where $\det (K - \omega^2 M) = 0$. The engine finds each root in floats and proves it. The determinant,
worked in quantities at the two ends of a narrow bracket, has surely opposite signs there.

The double pendulum's roots are $(2 \mp  \sqrt{2}) g/\ell$, the slow mode 2.39845 rad/s with
$\theta_2 = \sqrt{2} \theta_1$ and the fast 5.79037 rad/s with $\theta_2 = -\sqrt{2} \theta_1$. The triple pendulum's
are $\lambda  g/\ell$ with

$$
\lambda^3 - 9\lambda^2 + 18\lambda  - 6 = 0, 2.02064, 4.74661
$$

and 7.85930 rad/s. In the planet's real pull g falls off with height. Every root moves by a share of order
$\ell /R, 1.6 \times  10^{-7} a$ metre of rod, which the proven brackets resolve. Upside down, both of the double
pendulum's roots are negative: it falls whichever way the scene nudges it (`tests/test_tier10_modes.py`).

### Symmetry and what it keeps

Noether's theorem in three lines. Let a family of changes $q \to  G_\epsilon (q)$ leave L unchanged to first order, or
change it by a total time derivative dF/dt. Then along the motion, with $\delta{}q = \partial{}G/\partial \epsilon$ at
$\epsilon  = 0$,

$0 = \delta{}L$ −
dF/$\mathrm{d}t = \partial{}L/\partial{}q \cdot  \delta{}q + \partial{}L/\partial \dot{q} \cdot  \delta \dot{q}$ −
dF/$\mathrm{d}t = d/\mathrm{d}t (\partial{}L/\partial \dot{q} \cdot  \delta{}q)$ − dF/dt,

using the Euler–Lagrange equations for $\partial{}L/\partial{}q$. So $Q = p \cdot  \delta{}q - F$ stays constant. A
shift of one coordinate keeps its momentum. A turn keeps angular momentum. A shift in time keeps the energy function
$h = \Sigma  \dot{q}_i \partial{}L/\partial \dot{q}_i - L$.

The engine decides a symmetry by the slope of L along it. It takes one dual seed in $\epsilon$, worked in the proven
arithmetic: exactly zero is a promise by L's form. A slope that agrees with zero within its range is evidence at the
states checked. One surely nonzero breaks it (A10.6).

The spinning hoop's L has no t, so h, here Jacobi's integral
$T_2 - T_0 + U$, stays constant. The bead's energy T + U does not: the motor works on it. A pumped swing, whose rider's
height is a given function of time, has an L that knows the time.

L promises its energy function nothing (`tests/test_tier10_noether.py`).

A bent law shows which symmetry each law needs. Bend gravitation's power to 3 (A5.3, a bend of the universe the scene's
central systems read): $U = -F_0 a (a/r)^2/2$ still has no t and no $\phi$. So the energy function and $p_\phi$ L's form
still promises them, before the engine takes a step. The inverse square's hidden symmetry is gone. L promises the
eccentricity vector nothing.

A body 1% faster than the circular orbit spirals out. In 15 s h holds to $10^{-13} \mathrm{J}$ and $p_\phi$ to its last
digit, while the eccentricity vector grows from 0.0201 to 0.5806 and turns more than once. The Laws table carries each
system's rows, and names A5.3 on the row it withdrew
([A broken symmetry loses its law](preset:NOETHER_WITH_A_BENT_LAW)).

In the scene, each system's Noether table lists every symmetry, its verdict. Its quantity at the start and now, read
against Richardson's estimate of the run's truncation (A10.18). On the fast hoop Jacobi's integral moves
$6.9 \times  10^{-7} \mathrm{J}$ in 5 s, as large as its estimate: kept within the declared error.

### Phase space and the Hamiltonian

With $p = \partial{}L/\partial \dot{q}$, the Legendre transform $H(q, p, t) = p \cdot  \dot{q} - L$ at
$\dot{q} = M^{-1}(p - b)$ turns the n second-order equations into 2n first-order ones,
$\dot{q} = \partial{}H/\partial{}p$ and ṗ $= -\partial{}H/\partial{}q$. Where the places do not move with $t, b = 0$ and
$H = T + U$, the spec's form; in turning coordinates H is Jacobi's integral (A10.5). The spec's "$H = T + U$" holds only
for coordinates fixed in an inertial frame, and the notes restate it so.

Kepler's problem in Hamilton's form is $H = p_r^2/(2\mathrm{m}) + p_\phi^2/(2 m r^2) - k/r$. The Earth's orbit from
J2000 mean elements, $a = 1.00000261$ au and $e = 0.01671123$, about the Sun's G M of DE440, stepped every 4 days for 50
years. The implicit midpoint rule holds H within $1.3 \times  10^{-6} \mathrm{J}$ of $4.4 \times  10^8 \mathrm{J}$
through 25 years, where RK4's H climbs 0.034 J the first year and 1.663 J in fifty. The symplectic step keeps H and
still turns the perihelion 0.142° a year by its own $h^2$ error.

That is 44 times the real turning, 0.00323° a year,
which the other planets cause. RK4, of order $h^4$, turns it 0.00335° in fifty years. A band in H is one guarantee among
several. The step must still be small enough that its error does not touch the quantity asked for
([The Earth's orbit in Hamilton's form](preset:KEPLER_IN_HAMILTONS_FORM)).

Hamilton's flow keeps area in phase space: its velocity $(\partial{}H/\partial{}p, -\partial{}H/\partial{}q)$ has
divergence $\partial^2H/\partial{}q\partial{}p - \partial^2H/\partial{}p\partial{}q = 0$, since the mixed derivatives of
one function are equal (Liouville). A step that keeps area too, a symplectic step, has a Jacobian $\Phi$ with
$\Phi^T \Omega  \Phi  = \Omega$. The engine checks that defect entry by entry in the proven arithmetic (A10.7).
Störmer–Verlet is symplectic for a separable H with a constant mass matrix (A10.9). The implicit midpoint rule for any
H, its Jacobian the Cayley transform at the proven midpoint.

A loop of 64 pendulum states about a release at 60°, stepped at $\omega  h = 0.1$, keeps its area under Verlet to
$3.8 \times  10^{-5}$ of 0.376386 J s in 100 steps. Under forward Euler it grows 1.858 times
([A cloud of states keeps its area](preset:LIOUVILLE_BLOB)).

Area kept is why a symplectic step keeps H in a band. For a linear oscillator one Verlet step keeps
$\tilde{H} = p^2/(2\mathrm{m}) + \frac{1}{2} k (1 - (\omega  h/2)^2) q^2$ exactly, and H lies within a share
$(\omega  h)^2/(4 - (\omega  h)^2)$ of it for every step (A10.10, `bands.py`, proven). For a nonlinear system backward
error analysis gives the same picture with an estimated band. The step is the flow, to $O(h^5)$ in one step, of
$\tilde{H} = H + h^2 H_2$ with $H_2 = \frac{1}{12} V''(v, v) - \frac{1}{24} F \cdot M^{-1}F$. With $v = M^{-1}p$ and
$F = -\nabla V$ (`bands.verlet_shadow`, A10.10, re-opened 2026-10-19 for the book's Interlude D, which derives it).

On the 60° pendulum $\tilde{H}$ departs by $2.4 \times 10^{-5}$ of $H_0$ at 0.05 s and $1.5 \times 10^{-6}$ at 0.025 s,
the order $h^4$, where $H$ departs by 0.56 % and 0.14 % (`tests/test_tier10_shadow.py`). A 1 m pendulum at 60°, stepped
every 0.05 s: forward Euler's H passes the top within 5 s.

RK4 loses $1.43 \times 10^{-4}$ of $H_0$ every 50 s, its error growing with the time. Verlet's H stays within 0.56% of
$H_0$, its band not growing ([Three integrators, one pendulum](preset:HAMILTONIAN_KEPT)). The double pendulum's mass
matrix moves with its angles. So Verlet refuses it (A10.9), and the implicit midpoint rule keeps its H in a band of
order $h^2$ over $10^5$ steps (`tests/test_tier10_implicit.py`).

### Order and chaos

Two double pendulums let go at 120°, one $10^{-9} \mathrm{rad}$ further round. They move as one for seconds and then
part: $1.22 \times  10^{-8}$ apart at $2 \mathrm{s}, 3.77 \times  10^{-4}$ at 10 s, 1.04 at 15 s. From 2 s to 10 s the
separation grew by $e^{1.29 \times  8}$: the largest Lyapunov exponent, $\lambda  = 1.29 \mathrm{s}^{-1}$, read from the
run.

Benettin's method with renormalization reads $1.27 \mathrm{s}^{-1}$ at 5 ms (A10.11). The horizon
$\ln (10^9)/\lambda  = 16 \mathrm{s}$. Each factor of ten in the start's precision buys
$\ln  10/\lambda  = 1.8 \mathrm{s}$ more of prediction ([Twin double pendulums part](preset:DOUBLE_PENDULUM_TWINS)).
Released at 10° the same pendulum is regular and its $\lambda$ tends to zero.

Poincaré's section makes the difference visible. Mark the state each time the upper rod passes straight down moving to
the right, $\theta_1 = 0$ mod $2\pi$ with $\dot{\theta}_1 > 0$. Plot the lower rod's $(\theta_2, p_2). H$ stays
constant, so the marks of one run lie on one energy surface. The section of a two-coordinate system at one energy is a
plane. Each crossing is the root of the step's interpolant of order five in Hermite's form, matching $q, \dot{q}$ and
$\ddot{q}$ at both ends.

Its window is the distance to the cubic's root, an estimate of the cubic's error that bounds the quintic's (A10.14). In
40 s the pendulum from 10° leaves 15 marks on one small loop, $\theta_2$ within 0.071 rad of zero and $p_2$ between
0.803 and $0.922 \mathrm{kg} \mathrm{m}^2/s$. Its twin still $4.65 \times  10^{-9}$ away. The pendulum from 120° leaves
17 marks over the whole circle of $\theta_2$ and $p_2$ from −5.12 to $8.08 \mathrm{kg} \mathrm{m}^2/s$, its twin 75.3
away.

The section map keeps area, as the flow does. A triangle of three marks $10^{-3}$ apart, carried round once, keeps
its area to $-3.65 \times  10^{-4}$, a share proportional to its size. Extrapolated twice to zero size it holds to
$-4.7 \times  10^{-8}$ within its estimate 1.4 × 10⁻⁶ (`tests/test_tier10_section.py`,
[Chaos measured on Poincaré's sections](preset:DOUBLE_PENDULUM_SECTIONS)).

The run's own truncation estimate grows at the same rate, 0.0024 rad at 10 s. Each run is an exact motion of the step's
map, whose spreading of nearby states tends to the flow's as the step shrinks.

### Orbits that close

In a pull $F_0 (a/r)^n a$ nearly circular orbit swings in r at $\omega_r$ and goes round at $\omega_\phi$. The curvature
of $U + \ell^2/(2 m r^2)$ gives $\omega_r/\omega_\phi  = \sqrt{3 - n}$. From perihelion to perihelion the body goes
round $360\circ /\sqrt{3 - n}$: the orbit closes at $n = 2$ and turns 19.473° an orbit at n = 2.1. (The plan's 19.474°
rounds 19.4733° the wrong way.) Bertrand proved only $n = 2$ and Hooke's $n = -1$ close every bounded orbit. The inverse
square's extra symmetry keeps the eccentricity vector $e = (P \times  L - m k \hat{r})/(m k)$, pointing at the
perihelion with the orbit's eccentricity for its size.

Its Poisson bracket with H is its rate of change, ${e, H} = \dot{\phi} r^2 (F - k/r^2) \hat{\phi} / k$. It is zero at
$n = 2$, and at $n = 2.1$ surely nonzero wherever r differs from the scale radius a, where both laws pull alike. The
engine reads the bracket's range at $r = 1.2 \mathrm{m}$: it holds zero at $n = 2$ and excludes it at $n = 2.1 (A10.13$,
`tests/test_tier10_central.py`). In the scene the vector stays at 0.000000° under $r^{-2}$ and steps on by 19.47° each
radial swing under $r^{-2}\cdot^1$. Under $r^{-3} a$ body 1% over the circular speed spirals out for good, Cotes's
spiral ([Orbits in other universes](preset:INVERSE_CUBE_UNIVERSE)).

### Three bodies and the Trojans

Lagrange found in 1772 that three bodies can keep the shape of an equilateral triangle. In axes turning with the Sun and
Jupiter, the engine names the restricted problem's places in the turning axes (A10.12). U has no t, and Jacobi's
integral stays constant (A10.5). The points are where $U_{\mathrm{eff}} = U - \frac{1}{2} m \Omega^2 |y|^2$ is
stationary.

L4, proven by Krawczyk's test, lies at 60° from Jupiter seen from the Sun within $10^{-9}$ degree
(`tests/test_tier10_frames.py`). L1, found the same way, 0.0667 a short of Jupiter. A body at rest at L4 stays at
60.0000° for 474.5 years. One let go 20° ahead swings on a tadpole between 44.455° and 80.244° in about 150 years, the
small-swing theory's $T_J/\sqrt{27\mu /4} = 147.8$ years lengthened by the width of the swing.

Its mean lead is 64.281°. One let go at L4's angle 2% farther out falls behind, rounds the far side of the Sun on a
horseshoe. After 216 years it passes within 0.0305 a of Jupiter, where its run's estimate grows past trust.

JPL's catalogue holds 10 633 numbered Trojans (retrieved 2026-10-07): 6697 ahead of Jupiter, their mean lead 63.266° ±
0.149°, and 3936 behind, their mean lag 62.191° ± 0.192° (`simulation/datasets/trojans.py`). The point L4, 60°, lies
$22.0\sigma$ from the L4 cloud's mean. The run's tadpole, $64.281\circ, 6.8\sigma$: both disagree, and the disagreement
teaches. A tadpole is uneven, 16° toward Jupiter and 20° away in this run. So a cloud caught at random moments of its
swings has its mean beyond 60°, by an amount the spread of the Trojans' swings sets.

One body's run gives neither the point's nor the cloud's mean. The clouds' counts, 1.70 ± 0.03 to one, disagree with the
restricted problem's mirror symmetry $(y \to  -y$ with $t \to  -t)$ by $20.5\sigma$. The model holds neither the
Trojans' capture nor the surveys' bias ([The Sun, Jupiter and the Trojans](preset:LAGRANGE_POINTS)).

### What a Lagrangian of particles cannot hold

Every $U(q, t)$ of Tier 10 depends on the coordinates at one moment: a pull acts at once across any distance (A10.15,
spec A5). A delayed interaction needs coordinates of its own for what carries it, a field's, which Tier 11c builds. A
force that depends on a body's velocity and does no work. The magnetic part of the Lorentz force has no $U(q, t)$ at
all: it needs a potential linear in the velocity, q v · $A$. That is the trigger to leave.

## The simulation

A system lives in the scene by name (A10.17): `scene.add_lagrangian_system(name, kind, start, parameters)`. Its kind
comes from the catalogue. The catalogue has pendulum, double, triple and spring pendulums. It has a bead on a hoop, a
cycloid or a line, and a body about a centre pulling as $r^{-n})$. It steps on the scene's one clock by its own
integrator, `set_system_integrator(name, method, dt)`, in equal substeps no longer than dt. The default is
Störmer–Verlet where H is separable and the implicit midpoint rule elsewhere.

A shadow run at half the substep gives Richardson's estimate of each
coordinate's truncation (A10.10), . Every hundredth step, the engine checks the step's Jacobian as symplectic in the
proven arithmetic (A10.7). `add_twin` starts a copy a set offset away (A10.20); `add_phase_cloud` a loop of states
(A10.19); `set_lagrangian_sign` the what-if $L = T + U (A10.1)$; `set_system_start` a new start (A10.21). The readings:
`readings.lagrangian_systems`, `symmetries` (the Noether table), `twins`, `clouds` and `phase` (the path in (q, p) with
H on a grid for the contours). `tools/run_preset.py` prints them all.

`add_section(name, system, coordinate, value, upward, period)` cuts a system's run by a surface, every crossing a point
with its window (A10.14), read by `readings.section`. `readings.trajectory` gives a run step by step.
`set_planet(planet, turning=True, latitude=φ)` turns the planet (A5.30): the systems on its ground, the Foucault
pendulum and the eastward fall, take its rate and latitude. The engine refuses a body of the World under a turning pull
at the step, since its step holds no Coriolis term.

The Laws table carries each system's laws from its symmetries
(A10.18). Each row gives a quantity, whether L promises it, and whether the run kept it, "BROKEN" where a promise fails.
The bent assumption that withdrew a promise our universe's L makes. A central system takes gravitation's power and the
metric of space from the scene's universe where none is given (A5.3, A1.3).

In the sandbox the phase view shows four panels of the focus system. Its drawing with its trace and its laws. Its phase
portrait over H's contours from the simulation's grid, its section's marks shaded by the run's energy. Its path through
$(q_1, q_2, p_1)$ in three dimensions with the section's marks where the path pierces the plane, turned by dragging
(`viz/phase_view.py`).

## Assumptions

| Id | Statement |
|---|---|
| A10.1 | A system is its coordinates and $L = T - U$; the what-if $L = T + U$ is flagged |
| A10.2 | Every derivative of L by nested dual numbers, exact within its range |
| A10.3 | The mass matrix is surely positive definite, or the state is refused |
| A10.4 | L is quadratic in the velocities; constraints are holonomic |
| A10.5 | H is the Legendre transform of L; T + U for fixed places; Jacobi's integral in turning ones |
| A10.6 | A symmetry is promised by L's form, evidence at the states checked, or broken |
| A10.7 | A symplectic step's Jacobian is checked |
| A10.8 | An implicit step, and an equilibrium, are proven by Krawczyk's test |
| A10.9 | Störmer–Verlet only for a separable H with a constant mass matrix and no kinetic energy at rest |
| A10.10 | Truncation is estimated by Richardson's rule, and proven for a linear system |
| A10.11 | Twins and the horizon are read from runs |
| A10.12 | Turning coordinates are a choice of coordinates; the scene's frame stays inertial |
| A10.13 | A bracket that holds zero is evidence at the state; one that excludes it proves change |
| A10.14 | A section's crossing lies within its window, the cubic's distance from the quintic's root |
| A10.15 | Interactions in a Lagrangian act at once |
| A10.16 | A pull as $r^{-n}$ with n other than 2 is a what-if |
| A10.17 | A system lives in a scene by name, on the scene's clock |
| A10.18 | A system's laws come from its Lagrangian's symmetries |
| A10.19 | A cloud of states is stepped together and its area read with its estimate |
| A10.20 | A twin starts a set offset away, and the pair's separation is read every step |
| A10.21 | A system's start is typed or dragged, and the run begins again from it |

Tier 10 also restates A2.10 (the scene's frame is inertial; turning coordinates are a choice of coordinates). It adds
A5.30 (a planet turns only when the scene asks). Each is a logged re-opening in its tier's notes.

## Re-openings

| Id | Change | Reason |
|---|---|---|
| S4 (D4) | `power(x, exponent)`: a `Quantity` exponent of radius zero and whole value goes through the products `x ** n` (a Dual exponent excepted, to keep its slope); any other `Quantity` exponent goes through `exp(exponent * log(x))`. The docstrings of `exp` and `log` cite Tier 9's proven functions (A9.5). | The old code passed a `Quantity` exponent to `float(exponent).is_integer()`, which is true for Quantity(2.0, radius=0.1), and then to `int(exponent)`, which raises `TypeError`. The proof: $x^a = e^{a \ln  x}$ for x > 0; log returns a range holding ln x' for every x' (A9.5), the product a range holding a' ln x' for every pair, and exp a range holding $e^v$ for every v. A whole n is n interval products, each holding x'y' for every pair. log refuses x not surely positive or with a dimension; exp refuses a dimensioned exponent. Reference: docs/notes/rigor/archive/elementary_functions_audit.md S4 |
| A10.9 (2026-12-12) | `integrators.separable_mass` refuses Störmer–Verlet where the kinetic energy at rest has a slope in a coordinate, dT0/dq_k surely nonzero, in place of where T0 itself is surely nonzero. | The step's forces are -dU/dq, so what they would miss is dT0/dq. A body held on a path of t alone (a planet on its circle, `place_by`) has T0 = 1/2 m \|dx/dt\|^2, a function of t with no slope in q: it moves no coordinate, and the old test sent such worlds to the implicit midpoint rule, ten times slower. A motor-turned hoop keeps its refusal: its T0 = 1/2 m Omega^2 R^2 sin^2 theta has a slope in theta. |

## Measured and logged

| Quantity | Run | Value |
|---|---|---|
| Double pendulum's modes, proven brackets | `tests/test_tier10_modes.py` | 2.39845 and 5.79037 rad/s |
| Triple pendulum's modes | the same | 2.02064, 4.74661, 7.85930 rad/s (uniform field) |
| Hoop's threshold and tilt at 6 rad/s | `tests/test_tier10_catalog.py` | 4.43175 rad/s; 56.937°, swinging at 5.0284 rad/s |
| Cycloid and wire | BRACHISTOCHRONE_RACE | 0.708883 s (two releases); 0.840351 s |
| Apse turn at $n = 2.1$ | `tests/test_tier10_central.py`, `INVERSE_CUBE_UNIVERSE` | 19.473° an orbit |
| Twins at 120° | `DOUBLE_PENDULUM_TWINS` | 1 rad apart at 15.0 s; $\lambda  = 1.29 \mathrm{s}^{-1}$ |
| H at 0.05 s, 100 s | HAMILTONIAN_KEPT | Euler +229 J; $RK4 -1.41 \times  10^{-3} \mathrm{J}$; Verlet within 0.56% |
| Cloud's area, 100 steps at $\omega  h = 0.1$ | LIOUVILLE_BLOB | Verlet 0.376347 ± 0.00064 J s; Euler ×1.858 |
| Foucault's plane at the Panthéon | `tests/test_tier10_frames.py`, `FOUCAULT_PANTHEON` | 11.3166° an hour (sine law 11.3251° at the plumb line's 48.8462°) |
| Eastward fall, 20 m at Paris | `tests/test_tier10_frames.py` | 1.2923 mm east; 34.3 mm south along the plumb line |
| Wiggled throw and swing | `tests/test_tier10_section.py` | +0.0246740 J s; $+3.70728 \times  10^{-4}$ and $-2.03763 \times  10^{-4} J s$ |
| Section marks in 40 s | `DOUBLE_PENDULUM_SECTIONS` | 15 on a loop (10°); 17 scattered (120°) |
| Earth's apse under the midpoint rule, 4 d | KEPLER_IN_HAMILTONS_FORM | 0.142° a year; RK4 0.00335° in 50 years |
| Tadpole from 80° | `LAGRANGE_POINTS` | 44.455° to 80.244°, about 150 years, mean 64.281° |
| Trojans' clouds | TROJANS (JPL) | L4 63.266° ± 0.149°, L5 62.191° ± 0.192°, 6697 to 3936 |

## The density row (2026-12-26)

A field enters a world as its Lagrangian density. `physics/analytical/field_theory.py` takes the density as a symbolic
expression in the field's components, their time rates and their gradients. It finds the kinetic form
M = d^2 L / dv dv, which must be constant (A10.32, FT1).

A nonsingular M gives a second-order field. M = 0 gives a
first-order field, and its symplectic form J - J^T must be constant and nonsingular (FT4). A component with no rate
is a constraint, which the row refuses (FT5).

`simulation/field_world.py` discretizes the action directly, and derives the discrete equations from it. The discrete action is the sum over the cells of
w L(f, D+ f), w the cell's volume. Its derivative at a node is w (dL/df - D-_k dL/d(dk f)). This is the functional
derivative with the backward difference in place of D_k, because D- is the adjoint of D+ under summation by parts.
For Maxwell's density in the temporal gauge this scheme is Yee's (1966). The test finds the two grids equal to 1e-13.

The time step is Stormer-Verlet where the momenta hold no fields and the forces no rates, and the implicit midpoint
rule elsewhere. A first-order field (Schrodinger, Dirac) steps by the implicit midpoint rule on w Omega f_t = F(f). That
rule keeps the norm, a quadratic invariant. A body couples through a quadratic B-spline (A10.33). The same weights
deposit its source and gather its force, so one action gives both directions.

| Check | Run | Value |
|---|---|---|
| Klein-Gordon, three waves, 64 cells | `tests/test_tier10_density.py` | run against the grid's relation: within 1e-7; grid against the continuum: -3e-4 to -9.7e-2 at k h up to 1.57 |
| Schrodinger in a harmonic well, 240 cells | `worlds/fields/HARMONIC_WELL_LEVELS.scene` | 7.5916e14, 2.276532e15, 3.79198e15 1/s against hbar omega (n + 1/2): 7.59634e14, 2.27890e15, 3.79817e15; the norm kept to 3e-15 |
| Maxwell against `YeeGrid`, one axis | `tests/test_tier10_density.py` | 3.6e-15 |
| A charged sheet on a spring, 1000 cells | `worlds/fields/RADIATING_SHEET.scene` | damping rate 599930.77 1/s against 599584.92 1/s exact (+0.058 per cent); energy kept to 1.9e-14 |

Model error: the grid's dispersion, (2/h) sin(k h / 2) in place of k, falls as (k h)^2. The levels of the well carry
the term -h^2 <p^4> / 24 of the same origin.

Ref: Goldstein, Poole and Safko, Classical Mechanics, 3rd ed., ch. 13. Marsden and West, "Discrete mechanics and
variational integrators", Acta Numerica 10 (2001) 357. Yee, IEEE Trans. Antennas Propag. 14 (1966) 302. Hairer, Lubich
and Wanner, Geometric Numerical Integration, 2nd ed., ch. VI.

## The equation row (2026-12-26)

Diffusion, advection with diffusion, a reaction-diffusion rate law and a damped wave have no Lagrangian of their
fields: each loses what the others would conserve. The `equation` row writes such a law as its field equation,
F.t = E or F.t.t = E, E any expression of the fields, their spatial derivatives of any order, their rates (in an
equation of second order), the place and t. `simulation/field_equation.py` holds no equation by name.

Each derivative becomes its central difference of second order, the weights found by Fornberg's algorithm in exact
rationals: (-1/2, 0, 1/2) for F.x, (1, -2, 1) for F.x.x, (1, -4, 6, -4, 1) for F.x.x.x.x, and a mixed derivative the
product of its axes' weights. The field becomes one system of ordinary equations over the nodes, stepped by classical
RK4 or forward Euler (the method of lines, A10.37). The weights of every derivative sum to zero, so on a periodic grid
the total of a field whose rate is a sum of derivatives is kept to rounding. The lattice keeps two moments exactly as
well: sum_i x_i D1 f = -sum_i f and sum_i x_i^2 D2 f = 2 sum_i f, so a packet's centre moves at the flow speed and its
variance grows at 2 D, to rounding, at any h.

The step is checked against the integrator's region of stability (A10.38). The right side is linearized at the state,
node by node, and its von Neumann symbol A(theta) = sum_k J_k exp(i theta . o_k) is formed on a mesh of wave numbers.
Every eigenvalue must satisfy |R(1.02 dt lambda)| <= max(1, exp(Re(1.02 dt lambda))), R the integrator's amplification
polynomial. A decaying mode is then damped, and a growing mode (a reaction's) grows no faster than the equation lets
it. The criterion is exact for constant coefficients on a periodic grid. For the three-point Laplacian it gives the
textbook limits: dt <= h^2 / (2 D) for forward Euler, dt <= 2.785 h^2 / (4 D) for RK4. Forward Euler is refused for
pure advection at every step, since every eigenvalue is imaginary.

| Check | Run | Value |
|---|---|---|
| A Gaussian of heat, 50, 100, 200 cells, to t = 1 s | `tests/test_tier10_equation.py` | largest error against the exact solution 1.56e-2, 3.73e-3, 9.23e-4: ratios 4.17, 4.04 (order h^2); total kept to 1e-16 relative; width sqrt(s0^2 + 2 D t) to 1e-15 |
| A pulse in a bar, 100, 200, 400 cells | `tests/language/tutorial/10_heat_equation.scene` | peak above the exact 1.806e-3, 4.450e-4, 1.109e-4 K: ratios 4.06, 4.01 |
| Dye drifting and spreading on a plate, 120 x 120 | `worlds/fields/ADVECTED_DYE_IN_A_PLATE.scene` | centre (0.030000, 0.020000) m against u t, w t; width 0.0150000 m against sqrt(s0^2 + 2 D t), within 7e-14 m; total kept to 2e-16 relative |
| A damped string, 64 cells, the telegraph equation | `worlds/fields/DAMPED_STRING_TELEGRAPH.scene` | amplitude 6.0529014e-4 m against the lattice's 6.0529002e-4 m (2e-7, RK4); the continuum's 6.0544551e-4 m differs by the grid's dispersion, 2.6e-4 |
| A logistic reaction, uniform start | `tests/test_tier10_equation.py` | total against 1 / (1 + (1/u0 - 1) exp(-r t)) within 1e-8 |
| Stability limits | `tests/test_tier10_equation.py` | RK4 and forward Euler on diffusion at their textbook limits; forward Euler refused on advection |

Model error: the central difference's error is of order h^2, the first omitted term h^2 / 12 times the fourth
derivative for F.x.x; the time step's error is of order dt^4 for RK4. The readings are estimates: neither is enclosed.

Ref: R. J. LeVeque, Finite Difference Methods for Ordinary and Partial Differential Equations (SIAM, 2007), ch. 9
(diffusion and the method of lines), ch. 10 (advection, von Neumann analysis); B. Fornberg, "Generation of finite
difference formulas on arbitrarily spaced grids", Math. Comp. 51 (1988) 699; E. Hairer and G. Wanner, Solving Ordinary
Differential Equations II, 2nd ed. (Springer, 1996), ch. IV.2 (regions of stability).

## The euclidean row (2026-12-26)

A Euclidean action is no law of motion. It is a weight on configurations, exp(-S_E / hbar), and a classical field in
equilibrium has the same form with exp(-E / k T). `simulation/field_ensemble.py` implements it as what it is, a
sampler. S_E is the density of the `euclidean` row summed over the cells with forward differences, the discretization
of the density row. Metropolis's chain (1953) visits every node in order, proposes f + delta (2u - 1) and accepts with
probability min(1, exp(-Delta S)), Delta S the change of the node's own cell and of the cell behind it along each
axis. Any fixed delta keeps detailed balance; the thermalisation tunes delta toward an acceptance of one half and the
measured sweeps keep it (A10.39). The random numbers are xoshiro256** from the program's seed, so a run repeats
exactly.

The error of a mean over correlated sweeps is sqrt(2 tau_int var / n). The integrated autocorrelation time tau_int is
summed to Sokal's window, the smallest W with W >= 6 tau_int(W) (A10.40). On the free string of the tutorial tau_int is
3.0 sweeps for S_E and 7.0 for the mean square. A window of 15 or 30 tau changes tau_int by less than 4 per cent.

| Check | Run | Value |
|---|---|---|
| Free lattice field, 32 sites, m^2 = 1/4, 40000 sweeps | `tests/test_tier10_euclidean.py` | <S_E> = N / 2 (equipartition) and G(0), G(1), G(3), G(8) against the exact lattice propagator, each within 4 errors |
| The same on a 12 x 12 plane | `tests/test_tier10_euclidean.py` | <S_E> = 72 within 4 errors |
| 32 seeds of 20000 sweeps, 64 sites, m^2 = 1/4 | a sweep of seeds, logged here | mean G(0) 0.96995(103) against 0.970143 exact (-0.19 errors); the zero mode's <phi_bar^2> 0.06244(48) against 1/(L m^2) = 0.0625; mean z^2 of the per-run errors 0.77 |
| A pinned string at 300 K, 64 cells, 100000 sweeps | `tests/language/tutorial/10_thermal_string.scene` | <S_E> 31.910(44) against 32 (-2.2 errors); <y^2> 3.9985(123)e-17 m^2 against the lattice's 4.01828e-17 (-1.6 errors) and the continuum's 4.14195e-17 (-11.6 errors) |
| The same, G(r), 200000 sweeps | `worlds/fields/THERMAL_STRING_CORRELATION.scene` | G(0), G(1), G(2), G(4), G(8) within 1.4 errors of the lattice's closed form |

Model error: the lattice's spacing against the correlation length, sqrt(tension / pin) = 2 cells in the string: the
continuum's <y^2> is 3.1 per cent above the lattice's, which the run resolves. The errors of G(r) at different r are
correlated: the slowest mode, the string's mean, shifts them together (seed 4 of the correlation world lands 2.5 to
3.4 errors low at every r at once).

Ref: N. Metropolis, A. W. Rosenbluth, M. N. Rosenbluth, A. H. Teller and E. Teller, J. Chem. Phys. 21 (1953) 1087;
N. Madras and A. D. Sokal, J. Stat. Phys. 50 (1988) 109; U. Wolff, Comput. Phys. Commun. 156 (2004) 143; I. Montvay and
G. Munster, Quantum Fields on a Lattice (Cambridge, 1994), ch. 1 and 7; D. Blackman and S. Vigna, ACM Trans. Math.
Softw. 47 (2021) 36 (xoshiro256**).

## The gauge row: lattice gauge fields (2026-12-27)

A gauge field on a lattice lives on the links: one group element U_mu(x) for each site and axis (Wilson 1974). The
plaquette is the product around a square: U_p = U_mu(x) U_nu(x + mu) U_mu(x + nu)^-1 U_nu(x)^-1. An action of
P = Re tr U_p / n is gauge invariant.

`simulation/gauge_ensemble.py` samples such an action for u1 (angles), zN (the
angles 2 pi k / N) and su2 (unit quaternions), on a periodic grid of any number of axes (A10.44). Metropolis's chain
samples u1 and su2, with the step U -> R U and R near the identity. The proposal density of R is a function of its
angle alone, so it is symmetric under the Haar measure.

The heat-bath samples zN: each link takes each of its N
values with the weight exp(-S_k). A Metropolis flip of z2 is deterministic, and with ΔS = 0 it is always taken.
Swept in a fixed order, the chain then stays in one class: a 3 x 3 torus at beta 0.5 gave <P> = 0.528(6) against the
exact 0.4638 (an enumeration of the 2^18 configurations). With the heat-bath the chain is irreducible.

In two dimensions the plaquettes of a gauge-fixed lattice are independent. The mean plaquette is then a
one-plaquette integral over the group, with finite-volume terms of order <P>^V.

| Check | Run | Value |
|---|---|---|
| U(1), beta 2, 8 x 8, 1000 sweeps | `tests/test_tier10_gauge.py` | <P> against I1(2) / I0(2) = 0.697775, within 4 errors |
| Z2, beta 0.8 | `tests/test_tier10_gauge.py` | <P> against tanh(0.8) = 0.664037; 12 x 12 gave 0.6615(34) |
| Z4, beta 0.8 | `tests/test_tier10_gauge.py` | <P> against sinh(0.8) / (cosh(0.8) + 1) = 0.37995; 8 x 8 gave 0.3766(26) |
| SU(2), beta 2 | `tests/test_tier10_gauge.py` | <P> against I2(2) / I1(2) = 0.433127; 8 x 8 gave 0.4328(30) |
| U(1), beta 2, 16 x 16, 2000 sweeps | the language, `gauge` and `euclidean` rows | 0.6976(10) against 0.697775 (-0.2 errors) |
| U(1), beta 2, 12 x 12, 1000 sweeps | `worlds/fields/U1_PLAQUETTE.scene` | 0.6995(18) against 0.697775 (+1.0 errors) |

Left out:

- SU(3) and SU(N) above 2, whose links are unitary matrices with their own projection back to the group;
- the Creutz and Kennedy-Pendleton heat-bath for SU(2), faster than Metropolis but not needed for a correct chain;
- matter fields on the sites coupled to the links;
- Wilson loops larger than one plaquette and the Polyakov loop as readings.

These are named in `docs/project/plans/general_solver_rework.md`, section 2a.

Ref: K. G. Wilson, Phys. Rev. D 10 (1974) 2445; M. Creutz, Phys. Rev. D 21 (1980) 2308 (heat-bath for gauge groups);
D. J. Gross and E. Witten, Phys. Rev. D 21 (1980) 446 (the two-dimensional lattice in closed form); I. Montvay and
G. Munster, Quantum Fields on a Lattice (Cambridge, 1994), ch. 3 and 7.

## The equation row over variables (2026-12-27)

A law over quantities with no place enters as `variable` rows and `equation` rows over them
(`simulation/equation_world.py`). A variable with `X.t = F` has a rate in time. A variable with `X.Y = F` has a slope
in the variable Y, and Y is then the independent variable of an equilibrium. A variable with no rate is fixed at each
evaluation by the algebraic equations and the least values. Their count must match (A10.41).

`mathematics/odes.py` steps the rates by the three-stage Radau IIA rule. It is of order 5, L-stable and stiffly
accurate, so a decay chain whose half-lives span 1e8 takes steps of the longest scale. The solver derives the
Jacobian symbolically. Where algebraic variables enter, the step reads them through the implicit function, dz/dy = -R_z^-1
R_y. The solver sets grad F = 0 for a least value, and refuses it where the Hessian is not positive definite
(A10.43). The error estimate is
the steps' Richardson estimates plus the gap to a shadow run at a tolerance 100 times looser.

| Check | World | Value |
|---|---|---|
| Bateman's chain, NUBASE 2020 half-lives | `worlds/equations/RADON_INGROWTH.scene` | radon at 0.9989846 of radium's activity after ten radon half-lives; the closed form to 1e-9 |
| Lane-Emden, n = 3 | `worlds/equations/LANE_EMDEN_N3.scene` | xi_1 = 6.8968486, rho_c / rho_mean = 54.18248 (Emden; Eddington 1926: 54.18) |
| The same star in SI, its equation of state algebraic | `worlds/equations/STAR_IN_BALANCE.scene` | radius 2.191931e9 m, range 2.191930e9 to 2.191932e9, holds alpha xi_1 = 2.1919308e9 m |
| Saha from the least free energy | `worlds/equations/SAHA_HALF_IONISED.scene` | half ionised at z = 1369.05511, the closed form 1369.05511 |
| Peebles's three-level atom | `worlds/equations/PEEBLES_RECOMBINATION.scene` | x_e = 0.13198 at Planck's z_* = 1089.92 |

Model error: the polytrope's centre with the Sun's mass and radius is 76.4 g/cm^3, the standard solar model's 152.7
g/cm^3 (Bahcall, Pinsonneault and Basu 2001, Table 5). Peebles's atom omits helium and uses the fudge factor 1.14 of
RECFAST. The redshift where the optical depth from today is one needs a reading over the stored run. The row does not
give it yet.

Ref:

- H. Bateman, Proc. Cambridge Phil. Soc. 15 (1910) 423.
- E. Hairer and G. Wanner, Solving Ordinary Differential Equations II, 2nd ed., section IV.5 (Radau IIA, table 5.6).
- S. Chandrasekhar, An Introduction to the Study of Stellar Structure (1939), ch. IV.
- A. S. Eddington, The Internal Constitution of the Stars (1926).
- M. N. Saha, Phil. Mag. 40 (1920) 472.
- P. J. E. Peebles, ApJ 153 (1968) 1.
- S. Seager, D. Sasselov and D. Scott, ApJ 523 (1999) L1.

## Integrals inside a law, and the corpus of five tiers (2026-12-27)

Adaptive Gauss-Kronrod quadrature (`mathematics/kronrod.py`, A10.45) computes `integral(F, x, A, B)` in an equation
row. The 15-point Kronrod rule holds the 7-point Gauss rule's nodes, so one panel gives both sums: G7 is exact to
degree 13, K15 to degree 22, and |K15 - G7| is the labelled estimate of the error. The panel with the largest estimate
is split until the sum is below a thousandth of the run's tolerance. A tolerance equal to the run's own failed: the
adaptive rule's value jumps by up to its tolerance where its panels change, and the step control shrank the step
without end. The symbolic Jacobian takes the integral's derivative by Leibniz's rule, an integral of the integrand's
derivative plus the two ends' terms.

Two defects of the equation row came out of the corpus. Newton's step test was tol (1 + |z|), absolute for an unknown
of 1e-21 (a Jeans wavenumber in 1/m), which stopped at its start; it is now tol (|z| + |z0|). The stage system of
Radau IIA mixed a luminosity's rows, of size 1e16 after the step, with theta's, of size 1: partial pivoting set
theta's correction from the large rows, and the iteration diverged. The system is now solved in each variable's own
scale.

| Check | Run | Value |
|---|---|---|
| a nested integral in a rate | `tests/test_tier10_variables.py` | 7/3 within 1e-12 |
| Bose's count of a box of 87Rb, T_c through an algebraic equation | `tests/language/tutorial/10_bose_box.scene` | 398.33069 nK, the closed form's to ten digits |
| the pp chain over an n = 3 polytrope, its reactivity an integral at each radius | `tests/language/corpus/tier14e/SOLAR_CORE_LUMINOSITY.scene` | 0.4450 L_sun at mu = 0.6135, 1.8527 at mu_c = 0.8549; Fowler's asymptotic form 1.9e-4 above |
| 15 alpha emitters, their Gamow integrals together | `tier14e/ALPHA_DECAY_GAMOW.scene` | polonium-210 1.24 decades from the model, the rest within 0.34 |
| Saha against Peebles at z_* | `tier18c/RECOMBINATION_BREAKDOWN.scene` | x_e 0.0038 against 0.132 |
| the age of three universes | `tier18a/AGE_OF_THE_UNIVERSE.scene` | 13.795, 12.723 and 9.677 Gyr |
| linear growth at a = 0.5 | `tier18d/GROWTH_BASE.scene` | D(0.5)/D(1) = 0.60666 |
| three polytropes swept together in theta | `tier19/SUN_AS_A_POLYTROPE.scene` | T_c of n = 3, 1.2026e7 K |

The corpus programs of Tiers 14e, 18a, 18c, 18d and 19 now run their laws through the equation row, and those tiers
left `principles.UNSOLVED_TIERS`. What the other eight lack is counted in `docs/project/plans/general_solver_rework.md`,
section 2a.

## Deliberately left out

Symbolic differentiation in the Lagrangian of bodies (the density row uses it for fields). Nonholonomic constraints (a coin rolling without slipping). Rayleigh's dissipation function.
Hamilton–Jacobi theory, action-angle variables and canonical perturbation theory, named here and built by no scenario.
Lindstedt's amplitude correction to a mode (the owner's question Q3).

RATTLE in Cartesian coordinates. A fourth-order composition of symplectic steps. Euler's equations for a body turning in
three axes. Still to come in this tier. The Systems panel's controls in the sandbox for adding catalogue systems, typed
systems, twins and sections by hand (the Scene's calls exist). The guide page's applets are also to come.

## Departures from the spec

The spec takes derivatives of L by finite differences. The engine takes them by nested dual numbers, exact within their
ranges (owner's decision D4). The spec writes $H = T + U$. That holds for coordinates fixed in an inertial frame. A10.5
states the general Legendre transform.

The spec's first scenario says the constraint solver breaks down at large angles. Tier 8 validates its one-rod pendulum
at 90°. The difference Tier 10 makes is the error's form, no violation and no position correction.

## The trigger to leave

`tests/test_tier10_charged_pith_balls.py`, two strict expected failures in Tier 10's vocabulary. Two 1 g balls on 0.5 m
threads from one point, each given 50 nC, would hang apart where
$\tan  \theta  = F/(m g), F = k q^2/(2\ell  \sin  \theta)^2$. Each thread is at 7.5499°, the balls 0.13139 m apart,
pushed by 1.3016 mN. Tier 10's L of the pair holds masses and the planet's pull.

Its one equilibrium, proven by
Krawczyk's test, hangs both threads straight down. And two bodies at one place with opposite velocities get the same
push from any $U(q, t)$, where a magnetic field bends them opposite ways. Tier 11a adds charge, Coulomb's law and the
Lorentz force.

## Concepts and code

| Concept | Code |
|---|---|
| Generalized coordinates, states | `physics/analytical/coordinates.py` |
| $L = T - U$, Euler–Lagrange by duals | `physics/analytical/lagrangian.py` |
| Mass matrix with interval pivots | `mathematics/linear.py` |
| Legendre transform, H | `physics/analytical/hamiltonian.py` |
| Symplectic steps, the Jacobian's defect | `physics/analytical/integrators.py` |
| Krawczyk's test | `physics/analytical/krawczyk.py` |
| Equilibria, normal modes | `physics/analytical/modes.py` |
| Noether's kept quantities | `physics/analytical/noether.py` |
| $r^{-n}$ pulls, the eccentricity vector | `physics/analytical/central.py` |
| Poisson brackets | `physics/analytical/brackets.py` |
| Twins, Lyapunov, horizon | `physics/analytical/chaos.py` |
| Phase clouds | `physics/analytical/cloud.py` |
| Turning coordinates | `physics/analytical/frames.py` |
| Poincaré's sections | `physics/analytical/section.py` |
| The action of a path | `physics/analytical/action.py` |
| The phase view | `viz/phase_view.py` |
| A Lagrangian typed as text | `physics/analytical/typed.py` |
| The Trojans | `simulation/datasets/trojans.py` |
| The catalogue | `physics/analytical/catalog.py` |
| Systems in a scene | `simulation/systems.py` |

## Literature

- MIT 8.223, Classical Mechanics II, IAP 2017 (Prof. Matthew Evans): Lec. 2 and 3, the principle of least action and the
  Lagrangian workflow; Lec. 4 and 5, the mechanics of Lagrangians and the conservation of energy; Lec. 8, Kepler's laws;
  Lec. 10, oscillators; Lec. 15, introduction to Hamiltonian mechanics; Lec. 16, Poisson brackets.
- MIT 8.09, Classical Mechanics III, Fall 2014: Chapter 1, a review of analytical mechanics; Chapter 3, vibrations and
  oscillations; Chapter 7, chaos and nonlinear dynamics.
- L. Susskind, *Classical Mechanics*, Stanford, Fall 2011: Lec. 3, the Lagrangian and least action; Lec. 4, symmetry and
  conservation laws; Lec. 5 and 6, the Hamiltonian; Lec. 7, Liouville's theorem; Lec. 8, Poisson brackets; Lec. 9,
  electric and magnetic forces, the trigger.
- L. D. Landau and E. M. Lifshitz, *Mechanics*, 3rd ed., §2, §§6–9, §§14–15, §§21–23, §§40–46.
- H. Goldstein, C. Poole and J. Safko, *Classical Mechanics*, 3rd ed., ch. 2, 3, 8 and 9.
- E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed. (2006), ch.

  I, VI and IX. R. Krawczyk (1969); R. E. Moore, R.

  B. Kearfott and M. J. Cloud (2009), ch. 8. G.

  Benettin, L. Galgani, A. Giorgilli and J.-M. Strelcyn, *Meccanica* 15, 9 (1980).
- Turning coordinates and the Earth: L. Foucault, *Comptes rendus* 32, 135 (1851); G. B. Airy, *Mem. R.

  Astron. Soc.* 20, 121 (1851); MIT 8.09, Fall 2014, lecture 7, rotating frames; Landau and Lifshitz, §39.
- Sections and the three bodies: H. Poincaré, *Les méthodes nouvelles de la mécanique céleste* (1892–1899); M. Hénon and
  C. Heiles, *Astron. J.* 69, 73 (1964); C.

  D. Murray and S. F. Dermott, *Solar System Dynamics* (1999), ch. 3; V. Szebehely, *Theory of Orbits* (1967), ch. 4.
- History: J.-L. Lagrange, *Mécanique analytique* (1788), and "Essai sur le problème des trois corps" (1772); W. R.
  Hamilton, *Phil. Trans.

  R. Soc.* (1834, 1835); J. Bertrand, *C. R. Acad.

  Sci.* 77, 849 (1873); C. Huygens, *Horologium Oscillatorium* (1673); J. Bernoulli, *Acta Eruditorum* (1696).
