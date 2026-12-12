# Tier 5: gravitation between bodies, forces from potentials, and real integrators

Tier 3 closed on a measured failure. A 1 kg ball dropped from 490 m and stepped every 0.1 s by forward Euler had 48.02 J
more mechanical energy after 10 s than it started with. It had 480.2 J more after 100 s: the integrator, Tier 0's, adds
energy at every step. Tier 4 closed on bodies that act on one another only when they touch. 

Tier 5 answers both. It adds
the first force that depends on where another body is, Newton's gravitation. With it come two integrators that keep an
orbit: symplectic Euler and velocity Verlet.

Under velocity Verlet the falling ball keeps its 4802 J to rounding. A satellite circles the Earth three times on its
circle. Mercury runs its ellipse. Three equal bodies chase one another round a figure eight.

The mathematics is Newton's constant with its measured range, the force law, the potential $\phi$ and the field
$g = -\nabla \phi$. Vector calculus (the gradient, the divergence and the curl) taken exactly in the engine's own
arithmetic. The engine derives the uniform field from Newton's law near a planet's surface. Three integrators with the
truncation each leaves out (`physics/gravitation/`). 

The physics is universal gravitation, Kepler's laws, escape. The
many-body problem, which has no closed form. The simulation steps every body with a mass by the integrator a scene
chooses, lets the bodies pull one another when the scene asks. Where no closed form exists to check each body against,
it checks the system's momentum and energy (`simulation/scene.py`, `simulation/readings.py`, the sandbox's toolbar and
Energy tab).

## Scope

### In

Newton's law of universal gravitation, $F = G m_1 m_2 / r^2$, along the line between two bodies, equal and opposite. Its
potential $\phi  = -G M / r, a$ scalar field, its field $g = -\nabla \phi, a$ vector field, the potential energy
$U = m \phi$ and the force $F = -\nabla{}U$. The curl that decides whether a force law has a potential, and the
divergence of Gauss's law. The uniform field as Newton's law to first order in the height. The many-body sum of pulls,
every pair.

Three integrators: forward Euler kept as the known-bad baseline, symplectic Euler and velocity Verlet. The two-body
orbits Kepler described, and the three-body motion no formula gives.

Forbidden at this tier (spec, Tier 5). A step that adapts to the motion. Orientation, spin and torque: the trigger to
leave.

### Trigger to leave

An elongated asteroid tumbling past a planet has its spin changed by the difference of the pulls on its two ends. Tier
5's bodies are points with no orientation (`tests/test_tier5_tumbling_asteroid.py`, see *The trigger to leave*).

## The mathematics

### G, measured

Newton's constant is a measurement. The engine holds CODATA 2018's value,

$$
G = 6.67430 \times  10^{-11} \mathrm{m}^3 \mathrm{kg}^{-1} \mathrm{s}^{-2},
$$

with three of its standard uncertainties, $3 \times  0.00015 \times  10^{-11}$, as its range (A5.2), the project's
convention for a measured figure (A0.40). Every gravitational force and energy carries that range, 67 parts per million,
beside its rounding. Its dimension is length³ / (mass $\mathrm{time}^2)$, and the units algebra checks it:
$G m_1 m_2 / r^2$ comes out in newtons.

### A planet, given by G M

A planet's pull is $G M / r^2$, and G and M are each known far less well than their product. The geocentric constant G M
of the Earth comes from satellites' orbits, to two parts in a billion: $3.986004418 \times  10^{14} \mathrm{m}^3/s^2$,
standard uncertainty 8 × 10⁵ (IERS Conventions 2010, table 1.1). We know G alone to 22 parts per million. So a planet a
scene stands on is given by its G M and its radius (A5.27). Each G M carries three standard uncertainties as its range
(A5.2):

| Planet | $G M (m^3/s^2)$ | Standard uncertainty | Mean radius (m) | Sources |
|---|---|---|---|---|
| the Earth | $3.986004418 \times  10^{14}$ | $8 \times  10^5$ | 6 371 008.8 | IERS 2010; Moritz, Geodetic Reference System 1980 |
| the Moon | $4.9028001 \times  10^{12}$ | $1 \times  10^5$ | 1 737 400 | GRAIL |

The Earth's radius is its mean radius $R_1$, the radius of a sphere of the Earth's volume. The real Earth is 21 km
flatter at the poles; the sphere is a model, exact by choice (`units.PLANETS`).

A body of a scene may be given the same way (A5.43, re-opening 15). `scene.add_body(name, x, v, gm=SUN_GM)` gives the
Sun by its $G M, 1.32712440041 \times  10^{20} \mathrm{m}^3/s^2$, standard uncertainty 1 × 10¹⁰ (IERS Conventions 2010,
table 1.1), 2.3 parts in $10^{10}$ at three of them. Its pull on a body of mass m is $m G M / r^2$, and G does not enter
it. Its mass, which its inertia, momentum and energy need, is G M / G. That carries G's 67 parts per million. 

Given as a mass G M / G instead, its pull would be G × (G M / G). The value is the same, but the range is G's twice
over. Interval arithmetic and the World's first-order columns treat G and the mass as two inputs that do not know they
are one. For a body whose mass is what one measures, a 1 kg drop or a torsion balance's lead sphere, it keeps its mass.
Its pull stays G m.

### Cavendish's experiment, in full

Henry Cavendish set out to find the mean density of the Earth. He used an apparatus that John Michell had contrived but
had not lived to use ([*Philosophical Transactions* 88, 469, 1798](https://doi.org/10.1098/rstl.1798.0022)). His setup,
in his words:

> "a wooden arm, 6 feet long, ... suspended in an horizontal position, by a slender wire 40 inches long, and to each
> extremity is hung a leaden ball, about 2 inches in diameter; and the whole is inclosed in a narrow wooden case, to
> defend it from the wind."

The centres of the two small balls are 73.3 inches apart. So each hangs $L = 36.65$ inches
from the wire. Two large lead weights, each "equal in weight to 10,64 spherical feet of water". Each weighs 158 kg and
is about a foot across. They stood on stands outside the case. 

They could be swung from a near position on one side of
each ball to the near position on the other side. Their centres then 8.85 inches from the case's middle line. Telescopes
from outside the room read the arm's place on ivory scales at its ends. The scales are 38.3 inches from the centre, in
divisions of a twentieth of an inch with a vernier into fifths. Lamps on the scales alone lit the room, since the warmth
of an observer set up currents of air in the case.

The procedure: with the weights in one near position the arm settles at an angle. The experimenter moves the weights to
the other near position and the arm settles at the opposite angle. Half the difference is the deflection B, in
divisions. The arm swings slowly about its resting place. The time of one swing, N seconds, measures the wire's
stiffness.

With the first wire a swing took about 15 minutes. Cavendish then fitted a stiffer one.

The reduction, in modern form. Let the wire's torsion constant be $\kappa$. The two small balls, each of mass m, give
the arm its moment of inertia $I = 2 m L^2. A$ full period is 2N, so
$2\mathrm{N} = 2\pi  \sqrt{I/\kappa}, \kappa  = \pi^2 I/N^2$. Each large weight of mass M at distance d pulls its ball
with $G M m/d^2$. The two pulls turn the arm through $\theta$ with $\kappa  \theta  = 2 L G M m/d^2$. Eliminating
$\kappa$ and m,

$$ G = \pi^2 L d^2 \theta  / (M N^2). $$ {#eq:cavendish-g}

Cavendish had no G: he compared the weight's pull on the ball with the Earth's. The Earth, a sphere of radius R and mean
density $\rho$, pulls the ball with $g = (4/3) \pi  G \rho  R$, so $G = 3 \mathrm{g}/(4\pi  \rho  R)$, and
{{ref:eq:cavendish-g}} gives the density,

$$ \rho  = 3 g M N^2 / (4 \pi^3 R L d^2 \theta). $$ {#eq:cavendish-density}

Every factor is a length or a time Cavendish measured: $g = \pi^2 \ell$ from the seconds pendulum, $\ell  = 39.14$
inches "in this climate". M as 10.64 spherical feet of water, so $\rho$ comes out in units of water's density. R from
the Earth's mean diameter, 41 800 000 feet; $\theta  = B \times  (1/20$ inch)/(38.3 inches). And a factor 0.9779 for the
weights' centres standing a little off the balls'. Put in, these give $\rho /\rho_{\mathrm{water}} = N^2/(10 684 B)$.

Cavendish printed "$D = N^2/10683 B$": the derivation above recovers his constant to one part in ten thousand. For
illustration, a swing of 14 min $55 \mathrm{s}, N = 895 \mathrm{s}$. A deflection of 13.42 divisions, figures of the
size his table prints for the first wire, give

$$
D = 895^2/(10 683 \times  13.42) = 5.59.
$$

He then corrected for the arm's own inertia and pull, the far ball, the rods and the case. He found $D = 5.48$ from both
wires. There were 23 runs on the second whose extremes "do not differ from the mean by more than ,38, or 1/14 of the
whole". His text gives 5.48 for each wire's mean. The first wire's six reproduce it only with their third result,
printed 4.88, read as 5.88. The row's own deflection and time give 4.88 by his formula

$$
D = N^2/(10683 B) (5.07 \times  14.14/14.69 = 4.880),
$$

so the slip is in his averaging. All 29 average 5.4824 ± 0.038 as his averaging took them and 5.4479 ± 0.041 as printed,
each $\sigma$ the scatter of his results over $\sqrt{n}$ (`docs/guides/data.md`, rule 2). *Measured data* below sets his
29 values beside Newton's law: their mean, read from Stigler's table, is 5.448 ± 0.041, and the law with CODATA's G
gives 5.513. Turned round through $G = 3 \mathrm{g}/(4\pi  \rho  R)$, with $g = 9.81 \mathrm{m}/\mathrm{s}^2$ and
$R = 6.371 \times  10^6 \mathrm{m}, \rho  = 5448 \mathrm{kg}/\mathrm{m}^3$ gives
$G = 6.75 \times  10^{-11} \mathrm{m}^3 \mathrm{kg}^{-1} \mathrm{s}^{-2}$, the first value of the constant, 1.1% above
today's.

Cavendish's limits were the ones he named: currents of air from the weights' warmth. Currents moved the arm by amounts
larger than his errors of reading. The question whether gravity keeps its law at a distance of inches, which he left
open. 

Modern torsion balances still disagree with one another by more than their stated errors. Q. Li and others
([*Nature* 560, 582, 2018](https://doi.org/10.1038/s41586-018-0431-5)) measured G by two methods in one laboratory and
found $6.674184 \times  10^{-11}$ and $6.674484 \times  10^{-11} \mathrm{m}^3 \mathrm{kg}^{-1} \mathrm{s}^{-2}$. Each is
good to 11.6 parts per million and 2.7 combined standard uncertainties apart. CODATA 2018's 22 parts per million, the
engine's range for G (A5.2), is wide enough to hold the spread.

### The masses that gravitation reads

Tier 2, Section 5, tells the three masses apart and the experiments that found them one: $m_i$ resists, $m_p$ feels a
pull and $m_a$ pulls. Newton's law of gravitation names two of them, and the second law the third. A body of passive
mass $m_p$ and inertial mass $m_i, a$ distance r from a body of active mass $M_a$, moves with

$$ a = (m_p/m_i) G M_a/r^2. $$ {#eq:gravitation-three-masses}

Three facts follow, each a measurement the tier uses.

The orbit forgets the orbiting body. With $m_p/m_i = 1$, measured to $10^{-15}$ by MICROSCOPE, a body's own mass drops
out of its acceleration. Every body at one place round the Sun follows one path whatever its material. Kepler's third
law in Newton's form, G (M + m) = 4π² a³/T² (*Kepler's third law, derived*). It gives the same constant for every planet
up to the planet's own small mass. That common constant is itself a test of the weak equivalence principle across the
planets' iron, rock and gas.

The Earth and the Moon, of different make-up, fall toward the Sun together. Lunar laser ranging finds their ratios of
gravitational to inertial mass equal to $(-1.0 \pm  1.4) \times  10^{-13} (J. G$. Williams, S. G. Turyshev and D.

H. Boggs, [*Physical Review Letters* 93, 261101, 2004](https://doi.org/10.1103/PhysRevLett.93.261101)). The Earth's own
gravitational binding energy is about 5 parts in $10^{10}$ of its mass, the Moon's far less. Combined with laboratory
tests of their materials. The same paper bounds any difference in how that energy falls to
$(-2.0 \pm  2.0) \times  10^{-13}$, so gravitational energy falls like any other mass.

An orbit measures the product G M. {{ref:eq:gravitation-three-masses}} holds G and $M_a$ only as their product. So the
tracking of satellites gives the Earth's $G M = 3.986 004 418(8) \times  10^{14} \mathrm{m}^3/s^2$, two parts in a
billion. The Earth's mass in kilograms, $G M/G = 5.9722 \times  10^{24} \mathrm{kg}$, is only as good as G, to 22 parts
per million. The Sun's G M comes from the planets' orbits, radar ranging and spacecraft. Its value is 1.327 124 420
99(10) × 10²⁰ m³/s² (IAU 2009 system of astronomical constants, B. Luzum and others,
[*Celestial Mechanics and Dynamical Astronomy* 110, 293, 2011](https://doi.org/10.1007/s10569-011-9352-4)). So the Sun's
$1.989 \times  10^{30} \mathrm{kg}$ of [Mercury's ellipse](preset:MERCURY_ELLIPSE) is that product over CODATA's
$G, 1.98841 \times  10^{30} \mathrm{kg}$, rounded.

Its moons let us weigh a planet. In Book III, Proposition VIII of the *Principia*, Newton compared the Sun, Jupiter,
Saturn and the Earth by the periods and distances of their satellites. Mercury and Venus have none, and their masses
came from the pulls they exert on other planets and on comets. Since the 1960s they have also come from the bending of
passing spacecraft's paths. This is why a planet in the engine is given by its G M (A5.27): it is the quantity measured.

The pull is mutual. Gravitation's force on body 2 from body $1, G m_a1 m_p2/r^2$, and on body 1 from body
$2, G m_a2 m_p1/r^2$. They are equal and opposite when $m_a/m_p$ is one number for all matter, measured to
$4 \times  10^{-12}$ by Bartlett and Van Buren's Moon (Tier 2, Section 5). 

The engine takes it so: one mass per body
serves all three jobs, the engine makes gravitation's pulls as pairs (A2.18). The Laws table promises the system's
momentum. A universe where the active and passive masses part would push a pair along. Its net force follows Tier 2,
Section 5, as the carts of [A pair that pushes itself along](preset:PAIR_PUSHES_ITSELF) push.

### The force law

Two bodies at $x_1$ and $x_2$ attract each other along the line between them (A5.3):

F on $1 = -G m_1 m_2 (x_1 - x_2) / |x_1 - x_2|^3, F$ on $2 = -F$ on 1.

Its size is $G m_1 m_2 / r^2$. The Earth pulls the Moon with $1.9805 \times  10^{20} \mathrm{N}$, and a 1 t ball pulls
another 1 m away with $6.674 \times  10^{-5} \mathrm{N}$. The acceleration a body is given does not depend on its own
mass: $G m_2 / r^2$ toward the other, $9.82 \mathrm{m}/\mathrm{s}^2$ at the Earth's surface.

### The potential, the field and the force

We can write the same law from one number at each place. A mass M at $x_M$ sets up a potential

$$
\phi (x) = -G M / |x - x_M|,
$$

in joules per kilogram (J/kg, which is $m^2/s^2). \phi$ is a scalar field. It is a function that gives one number at
each place, zero infinitely far away and negative everywhere else. Ten metres from $10^{12} \mathrm{kg}$, at (6, 8) m
from a mass at the origin,

$$
\phi  = -6.6743 \times  10^{-11} \times  10^{12} / 10 = -6.6743 \mathrm{J}/\mathrm{kg}.
$$

Its gradient collects its slopes along the axes,
$\nabla \phi  = (\partial \phi /\partial{}x, \partial \phi /\partial{}y), a$ vector at each place: a vector field. It
points the way $\phi$ rises fastest, and its length is that rise per metre, in J/kg per metre, which is N/kg or
$m/\mathrm{s}^2$. For $\phi  = -G M / r, \nabla \phi  = G M (x - x_M) / r^3$, pointing away from the mass:
$(0.400458, 0.533944) m/\mathrm{s}^2$ at (6, 8) m. The field of the mass is the negative gradient,

$$
g(x) = -\nabla \phi (x) = -G M (x - x_M) / r^3,
$$

pointing toward the mass, of size $G M / r^2, 0.66743 \mathrm{m}/\mathrm{s}^2$ there: the acceleration of any body
placed there, whatever its mass. A body of mass m at x has the potential energy $U = m \phi (x)$, in joules, and feels
the force

$$
F = m g = -\nabla{}U.
$$

The force is the *negative* gradient of the potential energy: it points down the slope of U, toward where U is lower.
The sign is what keeps energy. Along a path $x(t)$ the potential energy changes at the rate
$\mathrm{d}U/\mathrm{d}t = \nabla{}U \cdot  v$, and the force's power, the rate it gives kinetic energy, is
dK/$\mathrm{d}t = F \cdot  v (A3.6)$. With $F = -\nabla{}U$ the two cancel, $d(K + U)/\mathrm{d}t = 0$. With
$+\nabla{}U$ they would add, and a ball would speed up as it climbed.

| Quantity | Symbol | Kind | Unit |
|---|---|---|---|
| the potential | $\phi  = -G M / r$ | scalar field | $J/\mathrm{kg} = m^2/s^2$ |
| the field | $g = -\nabla \phi$ | vector field | $m/\mathrm{s}^2 = N/\mathrm{kg}$ |
| a body's potential energy | $U = m \phi$ | scalar field | J |
| the force on it | $F = m g = -\nabla{}U$ | vector field | N |

The engine takes every one of these derivatives exactly (A5.18). A dual number $a + b \epsilon$, with $\epsilon^2 = 0$,
carries a value and its slope together:

$$
(a + b \epsilon)(c + d \epsilon) = a c + (a d + b c) \epsilon,
$$

and every function applied to it applies the chain rule on the way. Evaluating $\phi$ at $x + \epsilon  u_k, u_k$ the
unit vector of axis k. It gives $\phi$ and $\partial \phi /\partial{}x_k$ in one pass. It uses the engine's interval
arithmetic, with no difference quotient and no step to choose (`calculus.partial`, `calculus.gradient`;
`potential.force_from(U, x)` is −`gradient(U, x)`). 

A dual whose parts are themselves duals of an earlier seed carries
second derivatives. $\partial^2\phi /\partial{}x\partial{}y$ at (6, 8) m comes out −0.0961099 J/kg/m². It is the same
taken in either order, as $-3 G M x y / r^5$ gives. Each seed has its own tag. So a derivative taken inside another
never mixes with it: $d/\mathrm{d}x [x \cdot  d/\mathrm{d}x' (x + x')]$ comes out 1 (Siskind and Pearlmutter's test).

#### When a force has a potential

Given a force as a law, $F(x)$, is there a U with $F = -\nabla{}U$? In a plane the test is the curl, the number

curl $F = \partial{}F_y/\partial{}x - \partial{}F_x/\partial{}y$,

and in three axes the vector
$(\partial{}F_z/\partial{}y - \partial{}F_y/\partial{}z, \partial{}F_x/\partial{}z - \partial{}F_z/\partial{}x, \partial{}F_y/\partial{}x - \partial{}F_x/\partial{}y)$.
Round a small loop of area A about a place. A field's circulation ∮ F · dl is its curl there times A (Green's theorem in
a plane, Stokes's in space).

For a force, the work it does round the loop. If $F = -\nabla{}U$, then curl
$F = -(\partial^2U/\partial{}x\partial{}y - \partial^2U/\partial{}y\partial{}x) = 0$ wherever U is twice continuously
differentiable, since its mixed second derivatives are equal. So a force law whose curl is nonzero anywhere is the
negative gradient of no energy. It does net work round a closed path.

Conversely, on a region where every loop can shrink to a point. A field whose curl is zero everywhere is $-\nabla$ of
the potential $U(x) = -\int  F$ · dl from a reference point, the same along every path (A5.19). The engine computes
curls by duals (`calculus.curl`, `Field.curl_at`). The environment decides whether each force law it holds keeps energy
from the curl where each of its bodies is (A5.13).

The taxicab metric of the re-openings shows both cases. Its force law pulls with $G M m / |d|_1^2$ along the unit
$d / |d|_1$, where d is the separation from the body to the mass and $|d|_1 = |d_x| + |d_y|$. Per kilogram, its field
has the curl

curl $g = 3 G M (d_y$ sgn $d_x - d_x$ sgn $d_y) / |d|_1^4$.

At (6, 8) m from $10^{12} \mathrm{kg}, d = (-6, -8) m$ and $|d|_1 = 14 \mathrm{m}$: curl
$g = 3 \times  66.743 \times  2 / 38 416 = 0.0104243 1/s^2$. The engine computes
$0.0104243 \pm  1.6 \times  10^{-6} 1/s^2$, its range G's 22 parts per million, clear of zero: the law is proven the
negative gradient of no energy. An orbit under it loses half its energy in 20 s. The Euclidean law's curl there agrees
with zero, $0 \pm  4.3 \times  10^{-6} 1/s^2$. The taxicab potential, $\phi  = -G M / |d|_1$, has a field whose curl,
taken by nested duals, agrees with zero.

Its failure is the lines through the mass parallel to the axes, where $|d_x|$ or $|d_y|$ has a kink and $\phi$ no slope.
There the engine refuses the force (A5.17).

#### Divergence

The other derivative of a vector field is its divergence, div
$g = \partial{}g_x/\partial{}x + \partial{}g_y/\partial{}y (+ \partial{}g_z/\partial{}z)$, what a small box lets out per
unit volume. Gauss's law says div $g = -4\pi  G \rho$ in three axes, zero where there is no mass: 13 m from
$10^{12} \mathrm{kg}$, at (3, 4, 12) m, the engine computes $0 \pm  2.7 \times  10^{-6} 1/s^2. A$ flat scene keeps the
inverse square of space: its bodies move in a plane through space (A5.20). In the plane that field spreads less than it
would in space. Its divergence away from the mass is $G M / r^3, 0.066743 1/s^2$ at 10 m. A world of two dimensions,
where Gauss's law held in the plane, would pull with a force falling as 1 / r.

### Where the uniform field comes from

Tiers 2 and 3 used a uniform acceleration field: one vector g at every place, a potential $\phi  = -g \cdot  x$, zero at
the origin, and a potential energy $U = -m g \cdot  x$. With $g = (0, -g)$ pointing down,
$-m g \cdot  x = -m (0 \cdot  x - g y) = +m g y$: m g h at a height h above the origin. The minus sign belongs to the
vector form, where g points down; in the scalar form, with g the field's size, $U = +m g h$ rises with height. Its force
is $-\nabla{}U = m g$, the weight.

That field is Newton's, seen from near a planet's surface. A planet of mass M and radius R has the potential −G M / r
outside it. At a height h above the surface, $r = R + h$, and for h < R

$$
\phi (R + h) = -(G M / R) (1 + h / R)^{-1} = -G M / R + g h - g h^2 / R + g h^3 / R^2 - \ldots, g = G M / R^2.
$$

The first term is a constant, and a constant added to a potential changes no force. The second is the uniform field's g
h. So the uniform field is Newton's law to first order in h / R, with $g = G M / R^2$. The terms alternate in sign and
shrink while h < R, so what g h leaves out lies between $-g h^2 / R$ and 0; the remainder itself is
$-g h^2 / (R + h) (A5.21)$.

For the Earth, $M = 5.972 \times  10^{24} \mathrm{kg}$ and

$$
R = 6371 \mathrm{km}, G M = 3.98589 \times  10^{14} \mathrm{m}^3/s^2
$$

and g = G M / R² = 9.819973 ± 0.00022 m/s² (`gravity.surface_gravity`). The $9.8 \mathrm{m}/\mathrm{s}^2 a$ uniform
field we type in is the standard value, $9.80665 \mathrm{m}/\mathrm{s}^2$, rounded. It is a convention set in 1901, near
the fall measured at sea level at 45° of latitude. The measured fall folds in the Earth's spin, whose centrifugal term
ω² R cos² (latitude) takes $0.017 \mathrm{m}/\mathrm{s}^2$ off at 45°, and its flattening. Newton's law for a sphere at
rest gives 9.82.

For a 1 kg ball 490 m up, Newton's rise in potential energy is m G M h / (R (R + h)) = 4811.4169 ± 0.108 J
(`gravity.potential_rise`), and $m g h = 4811.7870 \pm  0.108 \mathrm{J}$. They differ by 0.3701 J, and their ranges,
each G's 22 parts per million, disagree. The truncation g h² / R = 0.37008 J/kg (`gravity.surface_truncation`), declared
in m g h's range, makes them agree. The rise uses G once for a reason. Worked as two potentials,
$\phi (R + 490 \mathrm{m}) - \phi (R)$, each carries G's range of its whole size, 1406 J/kg out of $6.26 \times  10^7$.
The difference's range, 2800 J, cannot resolve the joule in question.

Interval arithmetic treats the two G's as two measurements. Written once, G's range is a range of the rise alone.

Over a fall from H the pull runs from $G M / (R + H)^2$ at the top to $G M / R^2$ at the ground. It runs from 9.818463
to $9.819973 \mathrm{m}/\mathrm{s}^2$ over 490 m, 154 parts per million. A uniform field built for that stretch,
`gravity.surface_field(M, R, H)`, takes $g = 9.819218 \pm  0.00142 \mathrm{m}/\mathrm{s}^2, a$ range that holds the pull
at every height in it. 

A body whose acceleration stays in $[g_{\mathrm{low}}, g_{\mathrm{high}}]$ all the way falls
between the falls at those two accelerations. So the uniform field's closed form, its range from g's, holds the
Newtonian motion. [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON) drops the two balls side by
side: the uniform ball's calculator lands it at 9.99021 ± 0.0029 s. The ball pulled by an Earth body 6371 km below lands
at 9.990465 s, inside.

### The planet's pull

A scene may stand on a planet (A5.27, `fields.PlanetField`). The planet is the scene's background. It is a fixed sphere
of geocentric constant G M and radius R, its centre a depth R straight below the origin. The origin is then on its
surface, and y is the height above the ground beneath it. Its potential is Newton's, shifted to be zero at that ground:

$$
\phi (x) = G M / R - G M / r = G M (r - R) / (r R),
$$

r the distance from the centre by the scene's metric. G M appears once, so its range carries G M's share of the rise
alone, as in `gravity.potential_rise` (A5.21). The field $g = -\nabla \phi$ points to the centre and falls as $1 / r^2$:
$G M / R^2$ at the ground, $9.82022 \mathrm{m}/\mathrm{s}^2$ for the Earth. A body's potential energy is $m \phi$, and
the force on it m g.

No pull in nature is uniform. A uniform field is this one's stand-in near the ground (A5.21). A closed form with the
field at one place stands in for it over a stretch. Its error stays within how far the field varies over the places the
body visits (A5.28). `PlanetField.variation(region, at)` gives that bound: the field worked on a place whose ranges span
the region holds the field at every place in it (A0.8). 

So its difference from the field at `at` bounds the variation,
axis by axis. Where the law $G M / r^2$ and $-\nabla \phi$ are one field, in Euclidean space or in the force
formulation. We use the law on the wide place, since it encloses the field far more tightly than dual numbers do.

### Three integrators

Each steps every body together, from all their positions at once (A5.5). With $a(x)$ the accelerations the positions
give:

- Forward Euler, Tier 0's: x ← x + v dt, then v ← $v + a(x) \mathrm{d}t$. Kept as the known-bad baseline.
- Symplectic Euler: v ← $v + a(x) \mathrm{d}t$, then x ← x + v dt, with the new velocity. The same two lines in the
  other order.
- Velocity Verlet: x ← $x + v \mathrm{d}t + \frac{1}{2} a(x) \mathrm{d}t^2$, then v ←
  $v + \frac{1}{2} (a(x) + a(x_{\mathrm{new}})) \mathrm{d}t$. Second order: halving the step quarters its error.

Under a constant acceleration Verlet's two lines are the exact motion. Forward Euler falls short by
$\frac{1}{2} a \mathrm{d}t^2$ each step and symplectic Euler runs ahead by as much. After a time t, forward Euler's ball
is ½ g t dt above the true one. Symplectic Euler's ½ g t dt below it. Their energies are off by
$\frac{1}{2} m g^2 t \mathrm{d}t$ either way.

### What each step leaves out

Where the acceleration is the same everywhere, a uniform field, we know the truncation exactly:
$\frac{1}{2} |a| \mathrm{d}t^2$ on the position for either Euler, nothing for Verlet. The ranges declare it, as at Tier
0 (A5.6).

Where the acceleration depends on position, the truncation has no simple bound through an orbit. The engine estimates it
from the run itself. After a fixed time t, the global error of a one-step method of order p has an expansion in powers
of the step h. Hairer, Nørsett and Wanner give it in *Solving Ordinary Differential Equations I*, section II.8:

$$
x_h - x = C h^p + D h^q + O(h^r),
$$

with C and D vectors that depend on the motion and on t and not on h. For either Euler $p = 1, q = 2$ and $r = 3$.
Velocity Verlet is symmetric: a step of −h undoes a step of h. The expansion of a symmetric method holds even powers
alone (the same section), so for Verlet $p = 2, q = 4$ and $r = 6$.

The World carries two shadows of the bodies from the same start, one stepped at h/2 and one at h/4, each from its own
state. So the estimate compounds through the forces as the error does. Write a, b and c for a body's place in the run
and in the two shadows at the same moment. Taking $C h^p$ out of each pair gives (Richardson's extrapolation)

$$
T_1(h) = b + (b - a)/(2^p - 1) = x + \kappa  D h^q + O(h^r), T_1(h/2) = c + (c - b)/(2^p - 1) = x + \kappa  D (h/2)^q + O(h^r), \kappa  = (2^{p-q} - 1)/(2^p - 1),
$$

and taking $D h^q$ out of the two,

$$
T_2 = T_1(h/2) + (T_1(h/2) - T_1(h))/(2^q - 1) = x + O(h^r).
$$

So $a - T_2$ is the run's error to $O(h^r)$. The difference $T_1(h) - T_2 = \kappa  D h^q + O(h^r)$ is the error of
$a - T_1(h) = (a - b) 2^p/(2^p - 1)$, the two-run estimate the World declared until re-opening 12. On each axis k of
each body's place the World declares

$|a_k - T_2,k| + |T_1(h) - T_2|$,

the second term the length of the vector, set on every axis. The truth is $x = a - (a - T_2) - (T_2 - x)$. The last term
is $O(h^r)$, smaller than $|T_1(h) - T_2|$ by a factor of order $h^{r-q}, h$ for either Euler and $h^2$ for Verlet,
wherever the expansion holds. Its direction is unknown, so its bound goes on every axis by length. The engine declares
each velocity the same way (`World._declared`).

Worked on forward Euler's first step round the 10 m circle at 100 steps a period,
$\theta  = \omega  h = 2\pi /100 = 0.0628 \mathrm{rad}$. The pull at the start points along −x. Across the track, on y,
one step of h reaches $y = v h$. Two steps of h/2 reach the same $y = v h$, since the first half step's pull has no y
part. The two-run estimate on y is zero, while the true place is
$r \sin  \theta, r (\theta  - \sin  \theta) = r \theta^3/6 = 4.13 \times  10^{-4} \mathrm{m}$ short of the run.

Stepped n times at h/n, Euler reaches $y = v h - \omega^2 v h^3 (n - 1)(n - 2)/(6 n^2)$ to order $h^3$. So its error on
y is $v \omega^2 h^3 (s/2 - s^2/3)$ with $s = 1/n$: $v \omega^2 h^3$ times 1/6, 1/6 and 5/48 for $n = 1, 2$ and 4. That
error is a first and a second power of s and nothing more. So the table returns it whole:
$a - T_2 = v \omega^2 h^3/6 = r \theta^3/6 = 4.13 \times  10^{-4} \mathrm{m}$ on y. The margin adds
$|T_1(h) - T_2| \ge  4.13 \times  10^{-4} \mathrm{m}$.

The declared truncation on y is $8.3 \times  10^{-4} \mathrm{m}$, and the circle lies inside it.

It is an estimate (A5.6). Checked against the closed form at every step for two periods. It holds the circle at 25, 50,
100 and 200 steps a period for each integrator with G's range. 

It also holds it at 100 and 200 with every input exact.
It holds the ellipses of eccentricity 0.5 and 0.8 under symplectic Euler and Verlet at the same step counts. Forward
Euler on the ellipses shows where it stops: the expansion holds while a step turns the body through a small angle. At 25
steps a period on the ellipse of eccentricity 0.5, a step turns the body 0.87 rad at periapsis.

At 200 steps a period on the ellipse of eccentricity 0.8, 0.47 rad. In both, forward Euler's run leaves the orbit at
periapsis and flies out. After 183 steps of the second it is 92 m from the centre of an orbit whose far end is 18 m out.
It is 91 m from the truth, and its range there is 74 m. 

At 50, 100 and 200 steps on the first ellipse and 400 on the
second, the range holds the truth at every step of two periods. A small turn a step is not enough: what the expansion
needs is a run whose error is small beside the orbit. Forward Euler's spiral grows its error at every step size. On the
10 m circle at 50 steps a period, 0.13 rad a step, the run is 23 m from the centre after one period.

At the start of the ninth period, 40 m from the centre, it is 35 m from the truth on y with a range of 33 m. On the
ellipse of eccentricity 0.8 at 300 steps a period, 0.31 rad a step, it escapes in the second period. On one of
eccentricity 0.9 at 1000 steps, 0.27 rad a step, in the first. 

Each is off by a few per cent of its range once the run
flies out to several times the orbit's size. Forward Euler's estimate grows with its spiral until the ranges cannot say
where the body is. Then the engine refuses to state the energy (A0.11). The World says from which step its estimate has
lost its premise: When the estimate fails, below.

### When the estimate fails

The table rests on one premise: the expansion $x_h - x = C h^p + D h^q + E h^r$ + ... holds at the step in use, its
coefficients fixed and its terms shrinking. Worked through the table for either Euler, with $p, q, r = 1, 2, 3$, each
power leaves this in the columns:

$$
T_1(h) - x = -\frac{1}{2} D h^2 - \frac{3}{4} E h^3, T_2 - x = \frac{1}{8} E h^3, T_1(h) - T_2 = -\frac{1}{2} D h^2 - \frac{7}{8} E h^3.
$$

The declared range holds the truth while the remainder $\frac{1}{8} E h^3$ is within the margin
$|\frac{1}{2} D h^2 + \frac{7}{8} E h^3|$. For Verlet, with 2, 4 and 6, the same working gives $T_2 - x = E h^6/64$ and
the margin $|\frac{1}{4} D h^4 + 21 E h^6/64|$. When the run leaves the orbit, the pull it feels differs from the pull
at the true place by as much as the pull itself. 

The coefficients grow with the error. Each higher term grows faster
than the one before. The remainder catches up with the margin. The range misses: at step 183 of the ellipse of
eccentricity 0.8 at 200 steps a period, the truth lies 1.02 margins from $T_2$.

A fourth run reads the remainder. The World carries a shadow at h/8 beside those at h/2 and h/4 (re-opening 17). With d
its place, or velocity, the table gains a column: $T_1(h/4)$ from c and $d, T_2(h/2)$ from $T_1(h/2)$ and $T_1(h/4)$,
and

$$
T_3 = T_2(h/2) + (T_2(h/2) - T_2(h))/(2^r - 1) = x + O(h^s),
$$

$E h^r$ taken out. So $T_2 - T_3 = T_2 - x$ to $O(h^s)$: the remainder the margin is to cover, estimated. The World
reads, on each body's place and on its velocity, the share

$$
\sigma  = |T_2 - T_3| / |T_1(h) - T_2|,
$$

and from the first step at which $\sigma$ passes ½ on any of them it says that its ranges are no longer trustworthy. The
ranges stay untrusted until the estimate starts again (`World._remainder_share`, `World.estimate_left`, A5.6). The same
table declares the velocities' ranges, and the same mechanism lets them escape, earlier.

On the ellipses, forward Euler's declared velocity leaves the closed form 6 to 266 steps before its place does. The
sandbox flags A5.6 in the Assumptions panel at that moment, and `tools/run_preset.py` prints the reading. A third column
within $2^{-40}$ of the vector's length is the runs' rounding and the engine leaves it unread (A5.23's share). Verlet's
place lies there on the circle and on the ellipse of eccentricity 0.5.

Why a half. The third column is an estimate of the remainder. It falls short where the expansion breaks. At the place's
miss on each ellipse below, the truth lies 1.02, 1.13 and 1.02 margins from $T_2$ while $\sigma$ on the place reads
0.564, 0.545 and 0.511. It falls short by factors of 1.81, 2.07 and 2.00. A limit of ½ covers a factor of 2 and no more.

The ellipse of eccentricity 0.8 at 300 steps sits at the edge, a little past it, and the ellipse of 0.9 on it. A run
whose third column falls short by more than 2 can miss with its place's share under ½. On the circle at 50 steps the
factor at the miss is 3.1 (truth 1.73 margins out, $\sigma  0.557)$. The flag there holds because it rose 362 steps
earlier, when $\sigma$ reached 1.22. The limit is a stated choice, read from these runs. A lower one rises on more runs
whose range holds.

Shown on the runs (`tests/test_tier5_world_error.py`, one 1 kg body about $10^{12} \mathrm{kg}$, its start and step
carrying G's range. A range misses where its place or its velocity leaves the closed form):

| Run, forward Euler | Velocity range first misses | Place range first misses | $\sigma$ first passes ½: velocity, place | Largest $\sigma$: velocity, place |
|---|---|---|---|---|
| 10 m circle, 50 steps a period, nine periods | holds to step 402 | step 402 | step 40, 53 | 1.59, 1.22 |
| ellipse $e = 0.8, 300$ steps a period, two periods | step 226 | step 296 | step 189, 275 | 0.89, 0.55 |
| ellipse $e = 0.9, 1000$ steps a period | step 698 | step 964 | step 585, 938 | 0.77, 0.51 |
| ellipse $e = 0.8, 200$ steps a period | step 130 | step 183 | step 99, 155 | 0.82, 0.56 |
| ellipse $e = 0.5, 25$ steps a period | step 12 | step 18 | step 7, 13 | 0.90, 0.65 |
| 10 m circle, 100 steps a period | holds | holds | stays down | 0.38, 0.30 |
| ellipse $e = 0.5, 400$ steps a period | holds | holds | step 372, stays down | 0.82, 0.45 |
| 10 m circle, 200 steps a period, two periods | holds | holds | step 389, stays down | 0.53, 0.44 |

The flag rises before every miss in the table. Under symplectic Euler the largest $\sigma$ is 0.072 on the circle and
0.028 on the ellipse of eccentricity 0.5, under Verlet 0.005. Their ranges hold, and the flag stays down.

We tried two other readings, and they part the runs less well. The second column over the first,
$|T_1(h) - T_2| / |a - T_1(h)|$, is 0.44 on the circle's place at 100 steps after one period, whose range holds. It is
0.30 at the place's miss on the ellipse of eccentricity 0.8 at 200 steps. The observed order,
$\log_2(|a - b| / |b - c|)$, falls 0.37 to 0.49 below p on the places of forward Euler's runs that hold. It falls 0.51
to 0.53 below it at the misses on the ellipses. Symplectic Euler's circle at 25 steps holds while its observed order
moves 0.92 below p and 1.5 above it.

What the check can miss, and where it rises early:

- Runs that hold. The velocity's share passes ½ on two forward-Euler runs whose place and velocity hold the closed form
  at every step. The ellipse of eccentricity 0.5 at 400 steps, at step 372 (largest 0.82). 

The circle at 200 steps a period, at step 389 of two periods (largest 0.53). Forward Euler's satellite of
`SATELLITE_EULER` (the Earth's mass, a 7136.57 km circle, 60 s steps, 100 a period) raises the flag on its velocity at
step $147, t = 8820 \mathrm{s}$. Its ranges, by then $10^8 \mathrm{m}$ and $6 \times  10^4 \mathrm{m}/\mathrm{s}$ wide,
hold the circle's place and velocity for all 300 steps. Symplectic Euler on the ellipse of eccentricity 0.8 at 200 steps
raises it at step 152 and holds for two periods.

  These are false flags in the sense that the range still holds: the flag says the premise failed. A range that still
  holds then holds by the width of its margin.
- Thin margins. On the ellipses the flag leads the first miss by 31 to 113 steps, and by 5 at 25 steps a period. The
  runs that hold reach 0.45 on the place against ½. The factor by which the third column falls short reaches 2.07, past
  what ½ covers.
- A fourth estimate. The check is an estimate built the same way. It is blind where all four runs fail in the same step.
  On a close pass that one step carries every run past the centre, their differences stay small beside one another. The
  share can stay under ½ for the rest of the run. Under Verlet the ellipse of eccentricity 0.95 at 200 steps a period
  misses at step 196 with $\sigma$ at most 0.34.

  The ellipse of 0.9 at 50 steps misses at step 49 with $\sigma$ at most 0.38. The step's turn, below, reads these steps
  before the engine takes them (A5.32). Proving the truncation, each step's local error bounded over the box, removes
  the need for either.

It costs a quarter to a third of a step: one body on the circle at 200 steps a period took 21.1 ms a step. Under forward
Euler it took 16.0. Symplectic Euler took 19.1 where 14.0 under symplectic Euler and 22.3 where 18.3 under Verlet, on
the machine that measured it.

### The step's turn

The table's four runs share one premise. A check made from the same runs cannot see it fail when they all fail together.
Under Verlet on the ellipse of eccentricity 0.95 at 200 steps a period, the body starts at periapsis, 0.5 m from the
$10^{12} \mathrm{kg}$ mass, at 16.13 m/s. The period is 24.32 s and the step 0.1216 s. So the first step carries the
body 1.96 m, four periapsis distances: it turns the body through 3.92 rad. Each of the four runs passes the centre
within its first few steps and flies out. The range misses at step 196 while $\sigma$ never passes 0.34.

The premise is the expansion $x_h - x = C h^p + D h^q + E h^r + ..., a$ power series in h. A power series converges
inside a disc and diverges outside it. Its coefficients use the motion's derivatives in time. 

The assumption (A5.32) is that its disc is the disc of the motion's own Taylor series in time. $x(t)$ is analytic in t
out to a radius $\rho . A$ step longer than $\rho$ sits outside the disc. No table of runs at h, h/2, h/4 and h/8 can
read a series that does not converge there. What is proven below is a lower bound on $\rho$.

The radius, bounded below. On Kepler's ellipse take $a = 1$ and $G M = 1$. So the mean motion n is 1 and time is the
mean anomaly; $\kappa  \rho$ has no dimension and does not depend on the units. Kepler's equation $t = E - e \sin  E$ is
an entire function of E. The place, $(\cos  E - e, \sqrt{1 - e^2} \sin  E)$, is an entire function of E too. So $x(t)$
is analytic wherever the branch $E(t)$ through the real motion is.

That branch can fail only over a singular value of $t(E)$. A critical value is one where
$\mathrm{d}t/\mathrm{d}E = 1 - e \cos  E = r$ vanishes, or an asymptotic value, a finite limit of t along a path to
infinity. There are no asymptotic values. Along a path with t bounded by B, write $E = x + i y$: then
$|x - e \sin  x \cosh  y| \le  B$ and $|y - e \cos  x \sinh  y| \le  B$. 

Where |y| stays bounded, the first gives |x|
bounded. Where |y| is large, the second gives $|\cos  x| \le  (|y| + B)/(e \sinh  |y|)$, small. So x stays in a narrow
band about one odd multiple of $\pi /2$. It cannot pass from one band to another without |y| coming back down. Here |x|
is bounded.

So x is bounded on the whole path, while the first inequality, with |sin x| near 1, asks $|x| \ge  e \cosh  y - B$,
unbounded: no such path goes to infinity. Off its critical values $t(E)$ is then a covering (Bergweiler 1993, on
singular values of entire functions). The branch continues over every disc about the real time that holds no critical
value. The critical points are $E = 2\pi{}k \pm  i\eta, \cosh  \eta  = 1/e$, for every integer k. The critical values
are $t = 2\pi{}k \pm  i s$, with

$$
s = \eta  - e \sinh  \eta  = \eta  - \tanh  \eta,
$$

since $e \sinh  \eta  = \tanh  \eta  = \sqrt{1 - e^2}$. So from a state of mean anomaly M,

$$
\rho  \ge  \sqrt{ \mathrm{dist}(M, 2\pi{}Z)^2 + s^2 },
$$

every k counted. By the symmetry $E \to  2\pi  - E$ it is enough to take E in $[0, \pi ]$, where
$\mathrm{dist}(M, 2\pi{}Z) = M$. At periapsis of the ellipse of eccentricity $0.95, \eta  = 0.3230$ and $s = 0.0108$,
and with $\omega  = \sqrt{G M/r^3}$ the local frequency, $\omega  \rho  = 0.965$. There $\omega  = 23.1 /s$, so
$\rho  = 0.0418 \mathrm{s}$. The step of 0.1216 s is 2.9 radii long.

On a hyperbola. A flyby and an escape follow hyperbolas. Their collisions in complex time come in an infinite family,
most of which the real motion never reaches. Take $|a| = 1$ and $G M = 1$ again, so $n = 1$, and write F for the
hyperbolic anomaly: $M = n(t - \tau) = e \sinh  F - F$ and $r = e \cosh  F - 1, \tau$ the time at periapsis. 

The figure draws the plane of complex M for the ellipse $e = 0.3$ and the hyperbola $e = 10$. The real time line, the
collision values, filled where they lie on the branch the real motion continues to and hollow where they do not. The
disc about the current time inside which the motion's series in time converges.

![The complex plane of time: the ellipse $e = 0.3$ and the hyperbola $e = 10$, their collision values, the hyperbola's two slits and each disc of convergence about the current time](figures/tier5_turn_radius.svg)

Look at what stops each disc. On the ellipse every collision value lies on the motion's branch. The disc ends at the
nearest of them, i s. On the hyperbola the hollow values, $i(c - 2\pi)$ among them, lie nearer the real axis than ±i c.


Yet the disc passes over them. They belong to other branches, reached only by a path across a slit. The disc ends at ±i
c, where the slits begin. (`tools/turn_figure.py` draws it from the formulas below.)

Step 1, the collisions. $r = 0$ where $\cosh  F = 1/e$. With $F = x$ + iy,
$\cosh  F = \cosh  x \cos  y + i \sinh  x \sin  y$, real and under 1 only at $x = 0$ with $\cos  y = 1/e$:
$F = i(\pm \psi  + 2\pi{}k), \cos  \psi  = 1/e, 0 \le  \psi  < \pi /2$. There

$$
\sinh  F = i \sin (\pm \psi  + 2\pi{}k) = \pm{}i \sin  \psi,
$$

and $e \sin  \psi  = \tan  \psi$, so

$$
M = i(\pm{}c - 2\pi{}k), c = \tan  \psi  - \psi  = \sqrt{e^2 - 1} - \arccos (1/e).
$$

Every one lies on the imaginary axis through periapsis. At $e = 10, c = 8.479$, and the value of $k = 1, i(c - 2\pi)$,
sits 2.196 from the real axis, nearer than ic. As e rises c runs through $(0, \infty)$, and $c - 2\pi{}k$ passes through
0 for each k: a bound counting every collision would collapse.

Step 2, no asymptotic values. Suppose a path runs to infinity in F while |M| stays under B. Its real and imaginary parts
read $e \sinh  x \cos  y = x + O(B)$ and $e \cosh  x \sin  y = y + O(B)$. Where |x| is large the first gives
$|\cos  y| \le  (|x| + B)/(e \sinh  |x|)$, small, so y stays within a narrow band about one odd multiple of $\pi /2$. It
cannot pass to another band without |cos y| reaching 1, where the first gives |x| bounded.

So on the stretches with |x| large, y is bounded, while the second asks $|y| \ge  e \cosh  x - B$, unbounded. There are
no such stretches, x is bounded on the path, and then $|y| \le  e \cosh  x + B$ is bounded too. No path to infinity
keeps M bounded, so $M(F)$ has no asymptotic values. Off its critical values it is a covering of the plane (Bergweiler
1993), as Kepler's equation for the ellipse is.

Step 3, the branch. The real F-axis maps one to one onto the real M-axis, since dM/dF $= e \cosh  F - 1 = r > 0$. Take
the curve $\Gamma$ on which $e \sinh  x \cos  y = x$ with $0 < y < \pi /2$:

$$
y(x) = \arccos ( x / (e \sinh  x) ),
$$

which starts at $i\psi  (x/\sinh  x \to  1$ as $x \to  0)$ and runs out to $\pm \infty  + i\pi /2$, and its mirror
$\bar{\Gamma}$. On $\Gamma$ the real part of M is zero. dM/dF $= r$ vanishes on $\Gamma$ only at $i\psi$. Along each
half of $\Gamma$ the imaginary part of M moves one way only. 

It goes from c at $i\psi$ to $\infty$. $\Gamma$ maps onto
the slit [ic, $i\infty)$. $\bar{\Gamma}$ maps onto $(-i\infty$, −ic]. Let P be the plane of M less these two slits.
$\Omega$ is the piece of the preimage of P holding the real F-axis. $\Omega$ cannot cross $\Gamma$ or $\bar{\Gamma}$. 

So it lies in the band between them, $|y| < y(x)$. That band holds no critical point: they sit on $x = 0$ at
$|y| = |\pm \psi  + 2\pi{}k|$, none under $y(0) = \psi$.

On $\Omega$ the map has no critical point, and with no asymptotic values every path in P lifts into $\Omega$. So M maps
$\Omega$ onto P as a covering. Since P has no holes (a plane less two rays that do not meet), one to one. Its inverse,
the branch $F(M)$ through the real motion, is analytic on all of $P$. The values $i(\pm{}c - 2\pi{}k)$ with $k \ne  0$
that lie in $P$ come only from outside the band, on other branches. At $e = 10, i(c - 2\pi)$ is the image of
$F = i(\psi  + 2\pi)$, above $\Gamma$.

Step 4, the radius. A disc about a real $M_0$ meets the imaginary axis in a segment centred on 0. So it lies in P
exactly while its radius is at most $\sqrt{M_0^2 + c^2}$. The branch does meet ±ic: along the imaginary axis from 0 its
lift is the segment from 0 to $i\psi$. There e sin y − y rises from 0 to c, and at $i\psi$ dM/dF $= 0$. So

$$
\rho  = \sqrt{M^2 + c^2} / n, M = n(t - \tau).
$$

At $e = 10$ at periapsis this is 8.479/n. The series of F about $M = 0$, its coefficients from the recursion
$F' = 1/(e \cosh  F - 1)$. Its coefficients read $|f_k|^{-1/k} = 8.79$ to 8.81 over its last nonzero terms up to
$k = 240, 3.5$ % above c as the factor $k^{-3/2}$ of a square-root branch point predicts

$$
(8.479 \times  240^{3/480} = 8.77),
$$

and nowhere near 2.196 (`test_only_the_nearest_collision_pair_lies_on_the_hyperbola_s_branch`). A radial escape,
$e = 1$, has $\psi  = c = 0$. Its collision on the branch is the launch from $r = 0$ at $M = 0$, on the real axis
itself. Also $\rho  = |\sinh  F - F|/n$, the time since that collision, extrapolated back. Its other collision values,
at $-2\pi{}ik$, lie farther.

Step 5, the bound. With $v^2 = 2/r + 1$ and
$r' = e \sinh  F / r, \kappa  \ge  \mathrm{max}(r^{-3/2}, \sqrt{v^2 + 3 r'^2}/r)$ as on the ellipse, and
`tools/turn_radius.py --hyperbolas` proves $\kappa  \rho  \ge  0.7591$ on every hyperbola, $e \ge  1$, at every place
$(F \ge  0$ is enough, by $F \to  -F)$. Boxes cover e in [1, 12] and F in [0, 4], each bounded from its monotone parts
with outward rounding. M rises with e and with F, c with e, r with both, and $r'$ is at least $e_1 \sinh  F_1 / r$ at
the box's largest r. Three lemmas cover the rest.

- $F \ge  4$, every $e \ge  1. v \ge  1, r' \ge  e \sinh  F/(e \cosh  F) = \tanh  F$, and
  $M/r \ge  (e \sinh  F - F)/(e \cosh  F) \ge  \tanh  F - F/\cosh  F$, each rising with F, so
  $\kappa  \rho  \ge  \sqrt{1 + 3 \tanh^2F}(\tanh  F - F/\cosh  F) \ge  1.7048$.
- $e \ge  12$, every $F. \kappa  \ge  v/r \ge  1/r$ with $r \le  e \cosh  F$; $c \ge  e - 1 - \pi /2$, since
  $\sqrt{e^2 - 1} \ge  e - 1$ and $\arccos (1/e) < \pi /2$; $M \ge  (1 - 1/e) e \sinh  F$, since $F \le  \sinh  F$. With
  $q = 1 - (1 + \pi /2)/e, \kappa  \rho  \ge  \sqrt{q^2 \sinh^2F + q^2}/\cosh  F = q \ge  0.7858$.
- The near-radial corner, $e = 1 + \epsilon$ with $\epsilon  \le  0.1, F \le  0.5$, where M, c and r vanish together as
  $\epsilon$ and F do, and boxes cannot clear it. Scale by $x = F^2/(2\epsilon)$ and write $C = \cosh  0.5$. From
  $\cosh  F - 1 \le  (F^2/2) \cosh  F, r = \epsilon  \cosh  F + (\cosh  F - 1) \le  C \epsilon  (1 + x)$. From
  $v^2 \ge  2/r$ and $r' \ge  F/r, \kappa  \ge  \sqrt{2r + 3F^2}/r^2$, which falls as r rises, so
  $\kappa  \ge  \epsilon^{-3/2} \sqrt{2 + 8x}/(C^2(1 + x)^2)$. From the series of
  $\sinh, M \ge  \epsilon{}F + F^3/6 = (2\epsilon)^{3/2}(\sqrt{x}/2 + x^{3/2}/6)$.

  From the series of $\tan, c \ge  \psi^3/3$, and from
  $\cos  \psi  \ge  1 - \psi^2/2, \psi^2 \ge  2\epsilon /(1 + \epsilon)$, so
  $c \ge  (2\epsilon)^{3/2}/(3(1 + \epsilon)^{3/2})$. The powers of $\epsilon$ cancel:

$$
\kappa  \rho  \ge  2^{3/2} \sqrt{2 + 8x} \sqrt{ (\sqrt{x}/2 + x^{3/2}/6)^2 + 1/(9 (1 + \epsilon)^3) } / (C^2 (1 + x)^2).
$$

For $x \ge  1$ the term in M alone gives

$$
(4/3) x (x + 3)/((1 + x)^2 \mathrm{C}^2) \ge  4/(3\mathrm{C}^2) = 1.049;
$$

for x in [0, 1] boxes in x bound it; at $\epsilon  = 0$, the radial escape, $M \ge  F^3/6$ gives $4/(3\mathrm{C}^2)$
directly. The least is 0.7830.

The run of 2026-10-09: 479 boxes after 477 cuts in 0.01 s of processor time, the least box bound 0.7594
(`test_the_turn_bound_is_proven_on_every_hyperbola`). A second test draws 2000 boxes and 2000 corner places and finds
each bound under $\kappa  \rho$ read in floats. Sampled in floats, $\kappa  \rho$ on hyperbolas falls toward 1.000 only
as $e \to  \infty$ at periapsis, and is 4/3 at the radial limit. 

So the ellipses set the World's bound and the turn's
limit stays 0.379. A parabola, $1/a = 0$ exactly, lies between the two families and the engine flags it. It is the limit
of the hyperbolas at a fixed periapsis distance $q, e \to  1$. There $x = F^2/(2\epsilon)$ stays finite and the corner
lemma's bound, 0.7830, holds all the way.

Its own radius, from Barker's equation $t = \sqrt{2 q^3/(G M)} (D + D^3/3), D = \tan (\nu /2)$, whose critical values
lie at $D = \pm{}i$, comes from $\pm{}i (2/3) \sqrt{2 q^3/(G M)}$, the limit of c/n. So the parabola clears the bound as
their limit. At periapsis $\kappa  \rho  = 4/3$. The proof does not carry the step from the hyperbolas to their limit,
and the World keeps the flag. It is not the limit of the proven ellipses: a near-parabolic ellipse passes periapsis
inside the corner left out.

In floats $1/a = 0$ is rare, and a state near a parabola rounds to one side. It is a hyperbola, proven and unflagged, or
an ellipse with e within $2 \times  10^{-8}$ of 1 near its periapsis, flagged by the corner.

The World reads the rate at which the pull changes, $\kappa$, from the slopes $J = \partial{}a/\partial{}x$ of the
accelerations, which any law gives (`integrators.pull_rate`):

$\kappa  = \mathrm{max}( \sqrt{|J|_F / 2}$,  the largest over the bodies of $|(J v)_i| / |a_i| )$,

with $|J|_F$ the root of the sum of the squares of J's entries. Under one point mass,
$J = (G M/r^3)(3 \hat{r} \hat{r} - I)$, with eigenvalues 2, −1 and −1 times $G M/r^3$, so $|J|_F = \sqrt{d + 3} G M/r^3$
in d axes, at least $2 G M/r^3$. The first term is at least $\omega . J v = (G M/r^3)(3 (\hat{r}\cdot{}v) \hat{r} - v)$,
of length $(G M/r^3)|v|\sqrt{1 + 3 \cos^2\alpha}, \alpha$ the angle between v and $\hat{r}$. Over $|a| = G M/r^2$ the
second term is $(|v|/r)\sqrt{1 + 3 \cos^2\alpha} = \sqrt{v^2 + 3 r'^2}/r, r'$ the radial speed.

The first term is the frequency of the motion about the mass. The second the rate at which the line to the mass turns
and shortens. We read both in any frame: J v carries the velocity of each body relative to the others.

The bound, proven. With

$$
r = 1 - e \cos  E, v^2 = 2/r - 1, r' = e \sin  E / r
$$

and $M = E - e \sin  E$, the least $\kappa$ the World can read is $\mathrm{max}(r^{-3/2}, \sqrt{v^2 + 3 r'^2}/r)$, and
`tools/turn_radius.py` proves

$$
\kappa  \rho  \ge  0.7591
$$

on every ellipse of eccentricity 0 to 1, radial orbits included, at every place, less one corner: near-radial orbits,
$e > 1 - 10^{-8}$, within $E = 0.001$ of their collision. It cuts the domain into boxes in e and E and bounds
$\kappa  \rho$ below on each from its monotone parts. We take each at the box's corner where it is least: s falls as e
rises. M rises with E and falls with e. 

R's largest value is the largest of 1 − e cos E over the box's corners in e and cos $E$. The factors $r^{-3/2}$ and
$\sqrt{2/r - 1 + 3 e^2 \sin^2E / r^2}/r$ fall as r rises. Every operation rounds outward, toward the safe side, with
`math.nextafter`: one unit in the last place after +, −, ×, ÷ and $\sqrt{}$. IEEE 754 rounds these correctly, and four
after cos, sin, arcosh and tanh, twice the error glibc states for them (Moore's interval arithmetic, with directed
rounding).

The engine halves each box whose bound falls short of 0.7591, along E or e, until every box clears it. There were 70 795
boxes, after 70 792 cuts, in 1.1 s of processor time on 2026-10-08, the least box bound 0.759100. The proof runs once,
offline, and as a test (`test_the_turn_bound_is_proven_on_every_served_ellipse_and_the_limit_sits_under_half_of_it`).
The World's check is the constant it yields. A bound of 0.7592 cannot be proven: $\kappa  \rho$ falls to 0.75913 as
$e \to  1$, at $E = 2.419$. The proof stops there, within $3 \times  10^{-13}$ of $e = 1.

A$ second test draws 2000 boxes at random and finds each box's bound under $\kappa  \rho$ read at its corners and 50
places inside.

The corner left out is a near-radial orbit a moment from its collision. As $e \to  1$ and $E \to  0$ together, s and M
both vanish while $\kappa$ grows. Boxes near the corner never clear. The World flags it with margins
(`integrators.unproven_orbit`, A5.32): for a body pulled by masses held still. It reads the mass and the place of the
pull from the pull and its slopes, $r = \sqrt{d + 3}|a|/|J|_F$ and $G M = |a| r^2$, and the orbit from vis-viva,

$$
1/a = 2/r - v^2/(G M), e^2 = 1 - |x \times  v|^2/(G M a)
$$

and $\cos  E = (1 - r/a)/e$. It flags an ellipse with $e > 1 - 2 \times  10^{-8}$ and E < 0.002. A corner holds the one
left out with margins of $10^{-8}$ in e and 0.001 in E, far above the rounding of either. 

The engine flags a parabola,
$1/a = 0$ exactly. A hyperbola (1/a < 0), a radial escape included, is proven at every place and runs unflagged. A body
at rest is on a radial orbit at its apoapsis, $E = \pi$, inside the proof. The assumption alone reads a body pulled by
other bodies of the World.

The sampled values beside the proof, $\kappa  \rho$ in floats over 8000 places (`tools/turn_radius.py --table`):

| Orbit | Least $\kappa  \rho$, sampled | $\omega  \rho$ at periapsis |
|---|---|---|
| ellipse $e = 0.1$ | 2.45 | 2.34 |
| ellipse $e = 0.5$ | 1.28 | 1.28 |
| ellipse $e = 0.8$ | 0.923 | 1.04 |
| ellipse $e = 0.95$ | 0.796 | 0.965 |
| ellipse $e = 0.99999$ | 0.7593 | 0.943 |

The frequency alone would not do. At periapsis of the near-radial ellipse $\omega  \rho$ is 0.943 and falls toward 0 on
fast hyperbolic passes, while the crossing term keeps $\kappa  \rho$ up.

How far inside the disc a step must stay follows from Cauchy's estimate. The step's error is analytic in h for
$|h| < \rho$. On a circle of radius $\rho ' < \rho$ it is bounded by some $M$. So its coefficient of $h^k$ is at most
$M/\rho '^k$ and its k-th term at most $M \lambda^k, \lambda  = h/\rho '$. Taking $\rho ' < \rho$ needs $h < \rho /2$
strictly for $\lambda  = h/\rho ' \le  \frac{1}{2}$ to reach with some $\rho ' < \rho$. Then the bound on each term is
at most half the bound on the one before.

The bounds on all the terms past any one add up to no more than that one's $(\frac{1}{2} + \frac{1}{4} + ... = 1)$. That
is the factor of 2 the share's limit of ½ covers. The step must stay strictly within half the radius,

$h < \rho /2$,  which holds wherever  $h \kappa  < 0.7591/2 = 0.37955$.

`TURN_LIMIT` is 0.379, and the World allows a step only while $h \kappa$ < 0.379, strictly. That is 0.00055 under the
proven half-bound, a margin of 1.4 × 10⁻³ of the step, far above the rounding of h κ (some 10⁻¹⁵ of it). A limit of 0.38
would sit above 0.37955 and let a step pass half the radius unflagged. The World checks the step's turn at the start of
every step, from the nominal run's state (A5.32). The shadows' later steps start inside the step, at most h from its
start, where the radius is at least ρ − h > h. Each of their steps, h/2 or shorter, stays within half of it.

The engine says its ranges are no longer trustworthy. It says it from the first step whose turn reaches 0.379, or whose
orbit the World flags as outside the proof. The flag holds for the share. It names which check rose (`World.left_by`).
The Assumptions panel flags A5.32 beside A5.6.

The radius of the integrator's own step. The integrator makes the runs' places. A stage of a step can meet the
mass at a complex h nearer than the motion does. Forward and symplectic Euler take a step's pull at its start. So one
step is a polynomial in h with no such point.

Verlet takes the pull again at $x_1 = x_0 + h v_0 + \frac{1}{2} h^2 a_0$. At periapsis, with
$x_0 = r \hat{x}, v_0 = \sqrt{1 + e} \omega  r$ ŷ, $a_0 = -\omega^2 r \hat{x}$ and

$$
u = \omega  h, x_1 \cdot  x_1 = r^2[(1 - u^2/2)^2 + (1 + e) u^2],
$$

which vanishes where $u^4/4 + e u^2 + 1 = 0$: $u^2 = 2(-e \pm  i\sqrt{1 - e^2})$, so $|u|^2 = 2$ and
$|\omega  h| = \sqrt{2}$ for every eccentricity. In units of $\kappa$, at least $\omega$ and at least
$\sqrt{1 + e} \omega$ there, that is $\kappa  h \ge  1.41$, beyond 0.7591: the motion's radius is the nearer one. The
turn's limit holds for Verlet's step at periapsis as it does for the motion. The shadows' later stages take the pull at
places within a step of the start, $x_0 + c h v_0 + O(h^2)$ with $c \le  1$. These meet the mass near
$|h| = r/(c |v|) \ge  1/\kappa$, also beyond $0.7591/\kappa$. This is a leading-order reading, checked exactly at
periapsis alone.

The turn as an angle. On the circle in a plane, $|J|_F = \sqrt{5} \omega^2$ and the crossing term is $|v|/r = \omega$.
So $\kappa  = (5/4)^{1/4} \omega  = 1.057 \omega$ and $h \kappa$ is 1.057 times the angle the line to the mass turns in
a step. In three axes $\kappa  = (3/2)^{1/4} \omega  = 1.107 \omega$. The limit is then a turn of 0.358 rad a step on
the circle, 17.5 steps a period at the least. At periapsis of an ellipse the line to the mass turns at
$|v|/r = \sqrt{1 + e} \omega$, the crossing term, which passes $1.057 \omega$ for e above 0.118.

There $h \kappa$ is the angle the line turns in the step. The limit is a turn of 0.379 rad. The circle at 25 steps a
period reads $h \kappa  = 0.266$ under forward Euler: $2\pi /25 = 0.251 \mathrm{rad}$ times 1.057.

Each step's own flag. The engine reads a step's turn against the limit at every step. The step carries its own flag,
`World.turn_passed` (its turn at or past the limit, or its orbit outside the proof). 

It flags whether or not the World's record has risen already. `World.steps_past_turn` counts them since the estimate
began. Under Verlet on the ellipse of eccentricity 0.95 at 200 steps a period, the first step throws the run out past
the centre at 16 m/s. Steps 1 to 6 pass the limit, their turns 3.92, 2.18, 1.03, 0.67, 0.50 and 0.40 as the crossing
term |v|/r falls. From step 7 (0.33) the turns stay under it.

From step 2 the run's orbit is a hyperbola $(1/a = -6.58 /m)$, proven at every place, so steps 1 to 6 carry the flag and
the run goes on. The record keeps the first, step 1. From then on, the engine marks the ranges untrusted. The Laws table
reads its verdicts from the same ranges: from that step each of its rows marks its ranges untrusted. It also gives from
when, naming A5.6 and A5.32 (A5.6 alone where the share rose first). Its summary states that the engine marks the ranges
untrusted (`readings.laws`, the Environment panel).

What the flag means. A step whose turn passes the limit reaches past half the time within which the motion's series
about the run's state converges. Within that half the bound on each term of the error's expansion is at most half the
one before. The share $\sigma$ reads the remainder. Past it no term need shrink.

No reading of the runs at h, h/2, h/4 and h/8 says how far the truth lies. The flag does not say that the range misses:
it says that from this step on the range is no longer shown to hold. A range that still holds the truth on a flagged run
holds by the width of its margin.

Pulls that cancel. In [Escape speed](preset:ESCAPE_SPEED) the two 1000 kg probes start 6371 km from the Earth's centre
on opposite sides. So their pulls on the Earth are equal and opposite and $a_E = 0$. 

J v on the Earth's row is not zero.
The probes move apart at 11 186 and 10 000 m/s. The Earth's term $|(J v)_E| / |a_E|$ read infinite at step 1. Its pull,
the difference of two nearly equal pulls, kept it at 0.095 /s and 0.045 /s at steps 2 and 3 (turns 0.95 and 0.45). Three
false flags followed, and the engine marked the ranges untrusted from $t = 10 \mathrm{s}$.

The pairs set the radius of the motion, each a two-body orbit in its relative coordinate. The net pull on one body
is the radius of no orbit. The World now reads each pair (i, j) by its own crossing rate. The block
$J_{\mathrm{ij}} = \partial{}a_i/\partial{}x_j$ comes from body j's pull alone, and for a central pull $k/r^p$ along
$d = x_i - x_j$ it is

$$
J_{\mathrm{ij}} = (k / r^{p+1}) (I - (p + 1) \hat{d} \hat{d}),
$$

so d is an eigenvector with eigenvalue $\lambda_\parallel  = -p k/r^{p+1}$, every direction across d has
$\lambda_\perp  = k/r^{p+1}$. The pull of j on i is $a_{\mathrm{ij}} = -k d/r^{p+1} = -\lambda_\perp  d$. The trace
gives $\lambda_\perp$ without p. Trace $J_{\mathrm{ij}} = \lambda_\parallel  + (n - 1) \lambda_\perp$ in n axes, so λ_⊥
= (trace $J_{\mathrm{ij}} - \lambda_\parallel)/(n - 1)$, with λ_∥ = d·J_ij d / |d|² (`integrators.pair_pull`). In one
axis the inverse square's Euler relation $J_{\mathrm{ij}} d = 2 a_{\mathrm{ij}}$ gives it.

The pair's rate is $|J_{\mathrm{ij}} (v_i - v_j)| / |a_{\mathrm{ij}}|$, which under the inverse square is
$\sqrt{u^2 + 3 u_r^2}/r$ for the relative velocity u. It is the crossing rate of the pair's two-body orbit. The boxes
cover that orbit, with $G(m_i + m_j)$ in place of $G M$. (In a World of the two bodies alone the frequency term reads at
least $\sqrt{G(m_i + m_j)/r^3}$. The diagonal blocks are $J_{\mathrm{ii}} = -J_{\mathrm{ij}}$ and
$J_{\mathrm{jj}} = -J_{\mathrm{ji}}$, so

$$
|J|_F^2 = 2(|J_{\mathrm{ij}}|_F^2 + |J_{\mathrm{ji}}|_F^2) = 2(n + 3)(G/r^3)^2(m_i^2 + m_j^2) \ge  (n + 3)(G(m_i + m_j)/r^3)^2,
$$

and $\sqrt{|J|_F/2} \ge  ((n + 3)/4)^{1/4} \sqrt{G(m_i + m_j)/r^3}$. The off-diagonal blocks alone give only
$((n + 3)/8)^{1/4}$ of it, 0.89 in two axes, and with a third body $J_{\mathrm{ii}}$ sums several pulls. So there the
assumption reads the frequency term). Each body's own term divides $|(J v)_i|$ by the sum of the sizes of its pull's
parts, $\Sigma_j |a_{\mathrm{ij}}| + |a_i - \Sigma_j a_{\mathrm{ij}}|$. The last part is the pull of what is not a body
of the World (a planet held still). Under one pull it is $|a_i|$ as before, and pulls that cancel no longer shrink it.

On Escape speed the turn is now 0.0351 at the first step, 2 × 11 186 m/s / 6371 km × 10 s, the fast probe's pair. The
engine flags none of the first 60 steps (`test_pulls_that_cancel_on_a_body_leave_its_turn_to_its_pairs`). Pulls of
several masses held still that cancel on one body (a body between two fixed masses). The World's slopes do not split
them into parts. That body's own term keeps the false flag.

### The angular bound, and the radial escape

The World's turn is $h \kappa$, and $\kappa$ is the rate at which the pull changes along the motion. On a radial orbit
it parts from the rate at which the velocity turns. [Escape speed](preset:ESCAPE_SPEED) has two probes that leave the
Earth straight up and straight down. Their velocities never turn, yet the proof needs the crossing rate
$\sqrt{v^2 + 3 r'^2}/r$, which for a radial motion is 2 v / r. The fast probe's turn is
$2 \times  11 186 \mathrm{m}/\mathrm{s} / 6 371 \mathrm{km} \times  10 \mathrm{s} = 0.0351$, the largest the run reads.

On a hyperbola with angular momentum $\ell  = |r \times  v| > 0$ the line to the mass turns at $\ell /r^2$, since
$r^2 \dot{\theta} = \ell$, and largest at periapsis, $r_p = p/(1 + e)$ with $p = \ell^2/(G M)$. The velocity turns more
slowly, at $G M \ell /(r^3 v^2)$, which on a hyperbola is at most $\ell /(2 r^2)$, since $G M/(r v^2) = 1/(2 + r/|a|)$.
So over one step the line turns by at most

$$
T = \mathrm{d}t \ell  / r_p^2.
$$

Take $|a| = G M = 1$ and $n = 1$: then $\ell  = \sqrt{e^2 - 1}, r_p = e - 1$, and
$T = \mathrm{d}t \sqrt{e^2 - 1}/(e - 1)^2$. The radius of convergence $\rho$ of "Step 4" above is
$\rho  = \sqrt{M^2 + c^2}/n$ at every place, $c = \sqrt{e^2 - 1} - \arccos (1/e)$, so $\rho  \ge  c/n$.

On a hyperbola with $\ell  > 0, a$ step with T < 0.379 has $\mathrm{d}t < \rho /2$ at every place of the orbit.

To see it, write T < 0.379 as $n \mathrm{d}t < 0.379 (e - 1)^2/\sqrt{e^2 - 1}$. Write

$$
\psi  = \arccos (1/e), 0 < \psi  < \pi /2.
$$

Then $e - 1 = 2 \sin^2(\psi /2)/\cos  \psi$ and $e + 1 = 2 \cos^2(\psi /2)/\cos  \psi$, so the bound reads
$0.758 \sin^3(\psi /2)/(\cos (\psi /2) \cos  \psi)$, and it lies under $c/2 = (\tan  \psi  - \psi)/2$ exactly when
$1.516 \sin^3(\psi /2)/\cos (\psi /2) \le  \sin  \psi  - \psi  \cos  \psi$. With
$1 - \cos  \psi  = \sin  \psi  \tan (\psi /2)$, the left side is $0.758 \sin  \psi  \tan^2(\psi /2)$, so the condition
is

$$
0.758 \tan^2(\psi /2) \le  1 - \psi  \cot  \psi.
$$

Two facts finish it. First, $1 - x \cot  x \ge  x^2/3$ on $(0, \pi)$: every term after the 1 in
$x \cot  x = 1 - x^2/3 - x^4/45 - \ldots$ is negative. Second, $\tan (\psi /2) \le  2\psi /\pi$ on $[0, \pi /2]$, by the
convexity of tan on $[0, \pi /4]$. So
$0.758 \tan^2(\psi /2) \le  0.758 \cdot  4\psi^2/\pi^2 < 0.31 \psi^2 < \psi^2/3 \le  1 - \psi  \cot  \psi$. Hence
$n \mathrm{d}t < c/2 \le  n \rho /2$. The inequality is also checked on a log grid from $e = 1.001$ to 1e4
(`test_the_angular_bound_on_a_hyperbola_lies_under_half_its_radius`).

The bound holds for one point mass held still and $\ell  > 0$. It fails as the orbit nears a radial one: with

$$
r_p = \ell^2/(G M (1 + e)), T = \mathrm{d}t (G M)^2 (1 + e)^2/\ell^3,
$$

which grows without limit as $\ell  \to  0$ at any step, so near a radial orbit no step passes it. On the radial orbit
itself, $\ell  = 0$ and $r_p = 0, T$ is 0/0. The proof's $\kappa$ covers those orbits $(\kappa  \rho  = 4/3$ at the
radial limit, above). So the angular bound is a corollary of the hyperbola's radius and stays out of the World's flag.
The flag reads $h \kappa$, which is proven on every hyperbola. 

The angular bound would add a second condition that is enough only where $\ell  > 0$. One weaker than $h \kappa$ near a
radial orbit. And a body pulled by several bodies of the World has no single $\ell$. Reading it there needs a pair's
two-body orbit, as in "Pulls that cancel".

The run of 2026-10-11, `python3 tools/run_preset.py ESCAPE_SPEED`: 954 steps of 10 s under Verlet, stopped at
$t = 9540 \mathrm{s}$ when the slow probe reaches its apoapsis, $3.172 \times  10^7 \mathrm{m} = 31 720 \mathrm{km}$
from the centre, at $v = 2.6 \mathrm{m}/\mathrm{s}$. The fast probe is then at
$5.609 \times  10^7 \mathrm{m}, 56 088 \mathrm{km}$, at 3 769 m/s. Its angular momentum is zero.

On the middle values
its pair with the Earth is a radial escape, $e = 1$, with $|a| = 1.65 \times  10^{14} m$
($11 185.978 \mathrm{m}/\mathrm{s}$ against the escape speed
$\sqrt{2 G M/R} = 11 185.977 9 \mathrm{m}/\mathrm{s}, G M = 3.9859 \times  10^{14} \mathrm{m}^3/s^2$). It is a hyperbola
covered by the proof at every place under the assumption that the nearest mass sets the radius. G's standard
uncertainty, $2.2 \times  10^{-5}$ of it, moves the escape speed by 0.12 m/s.

So across G's range the pair is a
hyperbola or a radial ellipse. At G one standard uncertainty high, $1/a = 6.9 \times  10^{-12} /m$ and the launch lies
at $E = 0.0094$, inside the proof. Only within $2.7 \times  10^{-7}$ of G's middle value, above it, where
$1/a < 7.8 \times  10^{-14} /m$, does the launch fall in the ellipses' corner E < 0.001 that the proof leaves out.

The World reads a body pulled by other bodies of the World by the assumption alone. It does not read a pair's orbit for
that corner. The World's orbit check reads the middle values. The engine flags no step. The flag the run raised before,
three steps from $t = 10 \mathrm{s}$, was the Earth's own term, its probes' pulls cancelling. It went down when the
World began to read each pair by its own crossing rate (Pulls that cancel, above, and re-opening 19).

The orbit check read no body of the run, before or after. `unproven_orbit` gives a body pulled by other bodies of the
World to the assumption. The World's estimate holds its premise: the remainder is $9.19 \times  10^{-5}$ of the margin
(largest 0.0316, limit 0.5). The step's turn is 0.00142 (largest 0.0351, at the first step, limit 0.379). The test
`test_escape_speed_raises_no_step_flag_on_its_hyperbolic_run` holds the first 30 steps of the same run.

What it proves and what it leaves. Proven: $\kappa  \rho  \ge  0.7591$ on every ellipse, hyperbola and radial orbit
about one point mass held still. We exclude the ellipses' flagged corner and the parabola, by the boxes and lemmas
above. So a step the turn check allows has $h < \rho /2$ strictly, $\rho$ the distance to the nearest collision in
complex time. Assumed (A5.32): that the error's expansion in powers of h converges as the motion's series does, out to
$\rho$. We check it for Verlet's own step at periapsis above, and it is not proven.

Within half the radius the share $\sigma$ reads whether the run has left the orbit, and that reading stays an estimate.
Under several masses the rate sums their slopes. Their radius is the assumption's own: that the nearest mass sets it.
Where a body's pulls from several masses cancel, the rate of its net pull is no rate of any orbit. The World reads each
pair instead (below, Pulls that cancel).

The same rate reads a pull from no point mass (a constant force, another exponent, another metric), with no radius
derived.

Shown on the runs (`tools/trust_sweep.py`; the body of the table above, one period each, eccentricities 0, 0.25, 0.5,
0.7, 0.8, 0.9 and 0.95 at 25, 50, 100, 200, 400, 1000 and 2000 steps a period, 49 runs under each integrator):

| Integrator | Ranges that miss | Flag at or before the miss | Raised by the turn or the orbit's flag, by $\sigma$ | Runs that hold | Flagged while holding: by the turn, by $\sigma$ |
|---|---|---|---|---|---|
| forward Euler | 34 | 34 | 22, 12 | 15 | 0, 4 |
| symplectic Euler | 8 | 8 | 8, 0 | 41 | 14, 4 |
| velocity Verlet | 13 | 13 | 13, 0 | 36 | 9, 1 |

No range misses before the flag. The flag stays up until the World restarts. So the engine flags every miss of the 147
runs: `test_the_flag_rises_at_or_before_every_miss_on_the_ellipses` runs the sweep and asserts it. The engine flags 305
steps over the 147 runs (`tools/trust_sweep.py`, its column past, rerun on 2026-10-10). Each step whose turn reaches the
limit, at most 7 in one run (forward Euler's $e = 0.8$ at 25 steps a period). No run's own orbit leaves the proof,
hyperbolas included.

Seven runs miss at their first step, where the flag also rises. Forward Euler on $e = 0.9$ at 25 steps and on $e = 0.95$
at 25, 50 and 100, symplectic Euler on $e = 0.9$ at 25 and on $e = 0.95$ at 25 and 50. Their first turn is 7.8 to 31
rad. The engine flags the step at the moment it takes it, before it reads its ranges. Every miss under symplectic Euler
and Verlet comes on a run whose first turn passes the limit. The closest is Verlet on $e = 0.95$ at 2000 steps, its turn
0.392 against 0.379, which misses at step 1980.

Under forward Euler twelve misses come with every turn under the limit, and $\sigma$ rises before each: the run's
spiral, read by the share. On four of them the run's own orbit turns unbound within its first six steps ($e = 0.7$ at
200 steps, 0.8 at 400, 0.9 at 1000 and 2000). At periapsis forward Euler keeps the body's speed while its distance
grows. On $e = 0.9$ at 1000 steps one step takes $1/a$ from 0.1 /m to −0.0105 /m, the energy past zero.

Before the hyperbolas were proven the World flagged these four at that step as outside the proof. The run's hyperbola is
now inside it, and $\sigma$ flags them at steps 143, 280, 585 and 1467, before their misses at 170, 324, 698 and 1631.
The share reads a run leaving its true orbit.

The turn reads only whether the run's own series converges.

The cost is 32 false flags among the 92 runs that hold, 23 by the turn and 9 by the share. Symplectic Euler and Verlet
hold many coarse ellipses through one period with their first turn past 0.379. The ellipse of eccentricity 0.5 at 50
steps (turn 0.44 under Verlet, 0.50 under symplectic Euler), of 0.8 at 200 (0.47, 0.53), of 0.95 at 400 under symplectic
Euler (2.44). The flag says these ranges rest on a series read outside its disc. They hold by the width of their
margins. The circle, at every step count.

The ellipses up to eccentricity 0.25 at 50 steps a period or more, stay unflagged under symplectic Euler and Verlet. The
check costs one evaluation of the law's slopes a step, a dual number on each coordinate.

### The World's error, derived

Under gravitation a World makes one run, the nominal run, from the middle of every range. The start's places and
velocities, G, each mass, a planet's G M, the step. The inputs' true values lie somewhere in their ranges. The same
integrator, stepping from them in exact arithmetic, makes another run. A body's range must hold that run as well as the
truncation. The World bounds the distance between the two runs step by step (`mathematics/sensitivity.py`, `slopes.py`,
`enclosure.py`).

#### The inputs

The engine *seeds* an input whose range is wider than $2^{-40}$ of it: G, whose range is $6.7 \times  10^{-5}$ of it at
three standard uncertainties. The Earth's $G M, 6 \times  10^{-9}$. A speed or a step computed from G. Write seeded
input i as its middle plus $e_i$ times its radius $r_i$, with $|e_i| \le  1. A$ narrower range, such as the gap of the
decimal 2.58 m/s, at most $2^{-53}$ of it, each step's rounding carries it (A5.23).

#### Shears

Each integrator is a sequence of two moves on the state $z = (x, v). A$ *kick* is v ← $v + c h a(x)$. A *drift* is x ← x
+ c h v. Velocity Verlet is a kick of ½ with the places at the step's start, a drift of 1. A kick of ½ with the new
places.

Symplectic Euler is a kick of 1 and a drift of 1, and explicit Euler a drift of 1 and a kick of 1 with the start's
places. A drift is linear in z and moves every deviation exactly. The kicks make the error.

#### The deviation, expanded

After k steps the true run's deviation from the nominal run is

$$
d = \Sigma_i u_i e_i + \frac{1}{2} \Sigma_{ij} w_{ij} e_i e_j + r.
$$

Each input has a first-order column $u_i (A5.23)$, each pair of inputs a second-order column $w_{ij} (A5.24)$. The rest
r lies in a set the World carries (A5.25). On each number of the state, $|d| \le  F + Q + R$, with

$$
F = \Sigma_i |u_i|, Q = \frac{1}{2} \Sigma_{ij} |w_{ij}|
$$

and R the reach of the rest.

#### A kick

Let $\hat{x}$ be the nominal run's places and $\tilde{p}$ the inputs' middles. The true run's velocity gains
$c h a(\hat{x} + d_x$; $\tilde{p} + \delta{}p)$, the nominal run's $c h a(\hat{x}$; $\tilde{p})$. Taylor's theorem, in
the deviation and the inputs together, writes the difference as

$A d_x + B \delta{}p + \frac{1}{2} D^2a[(d_x, \delta{}p), (d_x, \delta{}p)]$ + the third order,

with $A = \partial{}a/\partial{}x$ and $B = \partial{}a/\partial{}p$ the slopes and $D^2a$ the second derivatives. The
World takes each by dual numbers (A5.18): A and B by one seed each. The second derivative along two inputs' directions,
$K_{ij} = D^2a[(u_i, r_i), (u_j, r_j)]$, by two nested seeds. Each column takes its own share: $u_i$'s velocity gains
$c h (A u_i + B r_i)$, and $w_{ij}$'s gains $c h (A w_{ij} + K_{ij})$. What no column holds is the kick's remainder,
bounded on each velocity by |c h| (E + X + P):

- E, the third order. We work $K_{ij}$ on a box. The nominal places widened on each axis by $F + Q + R$. This holds
  every place the true run can be in, with every parameter over its range. So the radius of $K_{ij}$ bounds how far the
  second derivative anywhere in the box can be from the middle used. E = ½ Σᵢⱼ (the radius of $K_{ij})$.
- X, the slopes' spread. The second order and the rest move with the slope $A(\xi)$ at some place $\xi$ of the box,
  where the columns used $A$. By the mean value theorem $|A(\xi) - A| \le  \Sigma_k H_k |\xi_k - \hat{x}_k|$. Here $H_k$
  is the size of the Hessian $\partial^2a/\partial{}x_k\partial{}x$ over the box, bounded by two nested seeds along each
  pair of coordinates. $X$ is that spread times $Q + R$. Where $X$ leads the remainder, the World works it both ways, by
  the Hessian and by the slopes evaluated over the whole box.

It keeps the smaller. Elsewhere the second alone, which for three
  bodies in a plane takes 6 evaluations of the pull where the Hessian takes 21.
- P, the slopes' own rounding: $\mathrm{d}A F + \Sigma_i dB_i r_i, \mathrm{d}A$ and dB the radii of A and B.

The box holds the true run only where the pull has a slope at every place of it. Where it has none, as when the box
reaches a body's centre or a kink of the taxicab metric. The World takes the slopes at the nominal places and the
remainder is an estimate. The World counts each step where it was (A5.24, `Sensitivity.estimated`).

#### The step's range

A step computed from G carries G's range: T / 400 is $0.0608019 \pm  4.1 \times  10^{-6} \mathrm{s}$ for the circle
below. It is an input like the others. Its column gains $c a r_h$ at each kick and $c v r_h$ at each drift. Each pair
with it $c r_h$ times the other input's change of the pull.

Rounding (A5.25). Two arithmetics round. The engine works the nominal step in interval arithmetic from its point state.
So its result's radius $\rho$ holds every rounding of the step. Every range too narrow to seed.

The engine stores its places rounded, within $\rho$ of the exact ones. So Verlet's second kick takes its slopes over the
places widened by $\rho$, where A ± dA holds the slopes at the exact nominal places. It widens its box by $\rho$. 

The World's own float arithmetic on the columns rounds too. Each entry of a column is a sum of at most n d + 4 terms, n
bodies in d axes. A float sum of N terms lies within $\gamma_N = N u / (1 - N u)$ of the sum of its terms' sizes, u =
2⁻⁵³ (Higham, Lemma 3.1). The World carries s, the sum of the sizes it adds.

So three shears round by at most 3.01 γ_(nd+4) s. Both bounds are proven.

The rest, carried (A5.25). Each step adds fresh deviations to the rest: the kicks' remainders, $\rho$ and the rounding.
The step's Jacobian J carries the rest on. Boxed axis by axis, a set of deviations round an orbit grows by about
$e^{2\pi} \approx  535 a$ turn, the wrapping effect: the deviations turn with the orbit. A box square to the axes swells
to hold the turned set.

The World holds the rest in a parallelepiped C [−w, w] whose columns turn with the motion (Lohner's QR method). Each
step it moves the columns, J C, makes them orthonormal again by Gram–Schmidt run twice, and takes the new widths

$$
w' = |Q^{-1} J C| w + |Q^{-1}| f,
$$

Q the new basis and f the fresh deviations. Q is orthonormal to rounding: with
$\lVert Q^TQ - I\rVert  \le  \epsilon  < \frac{1}{2}, Q^{-1} = (I + E)^{-1} Q^T$ lies within
$\epsilon  / (1 - \epsilon)$ of $Q^T$, and the World adds that. After each block of eight steps the parallelepiped's
columns, each times its width, are frozen: from then on each step moves them by J exactly. The rounding of that move is
in $\gamma  s$. After 64 blocks the block doubles to 16 steps, and so on, so few columns remain.

#### Worked on the circle

A 1 kg body circles $10^{12} \mathrm{kg}$ at 10 m (`tests/test_tier5_gravitation.py`). $G M = 66.743 \mathrm{m}^3/s^2$,
the speed

$$
\sqrt{G M / r} = 2.58347 \pm  0.00017 \mathrm{m}/\mathrm{s}
$$

and the period $2\pi  \sqrt{r^3 / G M} = 24.3208 \pm  0.0016 \mathrm{s}$, each range G's three standard uncertainties.
Velocity Verlet steps it at

$$
T / 200 = 0.121604 \pm  8.2 \times  10^{-6} \mathrm{s},
$$

and the engine seeds three inputs: the start's speed, G and the step. After one orbit the nominal run is at (9.99998,
−0.02066) m and the circle with G's middle at (10, 0). Across the track, on y, the World declares:

| Part | On y after one orbit | |
|---|---|---|
| First order, F | 0.0254 m | proven (A5.23) |
| Second order, Q | $9.0 \times  10^{-6} \mathrm{m}$ | proven (A5.24) |
| Rest, R | $5.5 \times  10^{-5} \mathrm{m}$ | proven (A5.24, A5.25) |
| Truncation | 0.0207 m | estimated by Richardson's table from runs at h, h/2 and h/4 (A5.6) |
| The declared range | 0.046 m | |

The first order is the shift along the track that the three inputs' ranges allow. Run from each of the eight corners of
their ranges in 50-digit decimal arithmetic. The farthest corner lies at the declared F + Q + R to three digits. Along G
alone, half the sum of the runs at G's two ends is ½ w to 1 part in $10^8$. With every input exact, the rest is the
rounding alone: $1.2 \times  10^{-13} \mathrm{m}$ after 200 steps at 0.125 s, inside a bound of 3.3 × 10⁻¹² m
(`tests/test_tier5_world_error.py`).

#### Where the bound grows

Three orbits at 400 steps each take the first order to 0.076 m along the track and the second to
$2.9 \times  10^{-4} \mathrm{m}$. The rest reaches 0.012 m on x and 0.034 m on y: $4.7 \times  10^{-5} \mathrm{m}$ after
the first orbit, $1.8 \times  10^{-3} \mathrm{m}$ after the second. For two orbits the third order, E, feeds it. In the
third the rest feeds itself through X, since a wider box widens the slopes' spread. Before the Hessian, X took the
slopes evaluated over the whole box, which overstated the spread up to eightfold, and the rest reached 6.6 m (re-opening
7).

The bound stays proven. Over more orbits at ranges as wide as G's it grows loose. One body's step costs 3 to 4.5 ms on
this machine.

The truncation, estimated. On y after one orbit at 200 steps, the table declares 0.020669 m. The nominal run is 0.020663
m from the circle. At 100 steps it declares 0.08265 m of a 0.08256 m miss. The two-run estimate gave 0.020661 m and
0.08253 m, 4 parts in $10^4$ short at 100 steps. With every input exact the circle lay outside the range at both
(re-opening 12).

The table's own estimate, $a - T_2$, is short by the $O(h^6)$ term alone. Its margin, the $h^4$ term, covers that. With
every input exact the range now holds the circle at every step at 100 and at 200 steps, for each integrator
(`tests/test_tier5_world_error.py`). A proven truncation, each step's local error bounded over the box by its Taylor
remainder, is the open step.

### Phase space: a step as a map of the plane

An integrator is a rule for one body's next state. It is also a rule for every state at once. Drawn that way, a step is
a map of a plane onto itself. The difference between forward Euler and the leapfrog becomes a difference of shapes. The
scene for it is a glider of $m = 1 \mathrm{kg}$ on a level air track, seen from above. A spring of
$k = 100 \mathrm{N}/\mathrm{m}$ ties it to the origin and has zero rest length.

So that the force along the track is $F(x) = -k x$ and $\omega  = \sqrt{k/m} = 10 \mathrm{rad}/\mathrm{s}$. The Earth's
pull is across the plane and the track's push balances it. The glider starts at $x = 0.1 \mathrm{m}$ at rest.

#### The phase plane

A state of the glider is a place x along the track and a momentum $p = m v$ along it. It is a point (x, p) of a plane,
the phase plane. Across it x is in metres, up it p is in kg m/s. An area in it is in
$m \cdot  \mathrm{kg} \mathrm{m}/\mathrm{s} = \mathrm{kg} \mathrm{m}^2/s = J s$, the unit of an action. The exact motion
moves the point along a curve of constant energy,

$$
E = p^2 / 2\mathrm{m} + \frac{1}{2} k x^2,
$$

an ellipse with semi-axes $\sqrt{2E/k}$ along x and $\sqrt{2 m E}$ along p. Its area is
$\pi  \sqrt{2E/k} \sqrt{2 m E} = 2\pi  E \sqrt{m/k} = 2\pi  E / \omega$. The energy of an oscillator is the area its
orbit encloses times $\omega  / 2\pi$: a map that changes areas changes this energy with them. The glider's
$E = \frac{1}{2} k (0.1 \mathrm{m})^2 = 0.5 \mathrm{J}$, and its orbit encloses $2\pi  \times  0.5 / 10 = 0.31416 J s$.

A step of size h maps every point (x, p) to $(x', p')$. To see the map whole, take a patch of starting states, the
square of x from 0.08 to 0.12 m and p from −0.2 to 0.2 kg m/s. Its area is $0.04 \times  0.4 = 0.016 J s$. Carry every
point of it. 

The sandbox does this beside the scene (`Scene.show_phase_patch`, Show › Phase-space patch, A5.44). It
samples the square's edge at 40 points a side, and the map carries each stage by stage. The area of the polygon they
make read at every stage by the shoelace formula, $A = \frac{1}{2} |\Sigma_i (x_i p_{i+1} - x_{i+1} p_i)|$. The patch's
step is $h = 0.025 \mathrm{s}, h \omega  = 0.25$, forty times the scene's own step.

So we can see one step's shape. Velocity Verlet steps the glider itself every millisecond.

![The leapfrog's patch beside the glider, in the sandbox](../../lab/guide/phase_patch/leapfrog_sandbox.png)

#### Six results the shears use, proved

The argument below measures areas, multiplies matrices and composes maps. Six facts carry it, each proved here before it
is used.

1. The signed area of a triangle. For the triangle with corners $O = (0, 0), A = (x_1, p_1)$ and $B = (x_2, p_2)$, write
   A and B as vectors with a third component 0. Their cross product A × B has the third-axis component
   $x_1 p_2 - x_2 p_1$ and no other. Its size is $|A| |B| \sin  \phi, \phi$ the angle from $A$ to $B$. The base $|A|$
   times the height $|B| \sin  \phi$ is twice the triangle's area. So the triangle's signed area is
   $\frac{1}{2} (x_1 p_2 - x_2 p_1)$, positive when B lies counterclockwise from A and negative otherwise.

2. The shoelace formula. For three corners $P_1, P_2, P_3$ the three signed triangles from O add to

$$
\frac{1}{2} [(x_1 p_2 - x_2 p_1) + (x_2 p_3 - x_3 p_2) + (x_3 p_1 - x_1 p_3)] = \frac{1}{2} [(x_2 - x_1)(p_3 - p_1) - (x_3 - x_1)(p_2 - p_1)],
$$

as multiplying out the right side shows. The right side is fact 1 applied to the edges $P_1P_2$ and $P_1P_3$ from $P_1$:
the signed area of the triangle $P_1P_2P_3$, wherever O lies. A polygon with corners $P_1, ..., P_n$ taken
counterclockwise is cut by diagonals into triangles. Each diagonal is an edge of two of them, walked in opposite
directions. So its two terms cancel, and what remains is a sum over the polygon's own edges:

$$
A = \frac{1}{2} \Sigma_i (x_i p_{i+1} - x_{i+1} p_i),
$$

with $P_(n+1) = P_1$. The patch reading uses it at every stage (`phase_patch.area`).

3. A linear map multiplies every area by |det M|. Let $M = [[a, b], [c, d]]$ act on A and B. The third-axis component of
   (M A) × (M B) is $(a x_1 + b p_1)(c x_2 + d p_2) - (a x_2 + b p_2)(c x_1 + d p_1)$. Its terms $a c x_1 x_2$ and
   $b d p_1 p_2$ appear with both signs and cancel, leaving
   $a d (x_1 p_2 - x_2 p_1) - b c (x_1 p_2 - x_2 p_1) = (a d - b c)(x_1 p_2 - x_2 p_1)$. Every triangle O A B goes to a
   triangle of det M times its signed area.

   By fact 2 every polygon does too. The unit square goes to the parallelogram spanned by M's columns, of area |a d − b
   c|.

4. $\det  (M N) = \det  M \det  N$. With $M = [[a, b], [c, d]]$ and
   $N = [[e, f], [g, h]], M N = [[a e + b g, a f + b h], [c e + d g, c f + d h]]$, and

$$
\det  (M N) = (a e + b g)(c f + d h) - (a f + b h)(c e + d g).
$$

Of the eight products, a e c f and a f c e cancel, as do b g d h and b h d g. The four left are
$a d e h - a d f g + b c f g - b c e h = a d (e h - f g) - b c (e h - f g) = (a d - b c)(e h - f g)$. Fact 3 says the
same in pictures: N scales areas by det N, then M by det M.

5. The Jacobian of a map that is not linear. The limit that makes it an area. A map $\Phi$ with continuous second
   derivatives satisfies $\Phi (z + \delta) = \Phi (z) + J(z) \delta  + R$. The remainder obeys
   $|R| \le  \frac{1}{2} C |\delta |^2, C$, the largest second derivative over the region (Taylor's theorem with
   remainder).

Cover a region by squares of side s. The image of the square at $z$ lies within $\frac{1}{2} C s^2$ of
   the parallelogram $\Phi(z) + J(z)(\mathrm{square} - z)$. For its far corner, at distance ($\sqrt{2} \mathrm{s}$), the
   bound is twice that. The parallelogram's area is $|\det  J(z)| s^2$ by fact 3.

   The two differ in area by at most the strip of width $C s^2$ along a perimeter of about 4 s |J|, of order
   $C |J| s^3$. With about $A / \mathrm{s}^2$ squares the whole differs by order C |J| A s, which falls to zero with s.
   In the limit, the area of $\Phi (R)$ is ∬_R |det J| dx dp, for $a \Phi$ that is one to one on $R$. Composing two maps
   gives
   $\Phi_2(\Phi_1(z + \delta)) = \Phi_2(\Phi_1(z) + J_1 \delta  + O(\delta^2)) = \Phi_2(\Phi_1(z)) + J_2 J_1 \delta  + O(\delta^2)$.
   The Jacobian of a composition is the product of the Jacobians (the chain rule), and with fact 4 its determinant is
   the product of theirs.

6. Cavalieri's principle. The area of a region R is ∬_R dx dp. Taken slice by slice, it is
   $\int  L(x) \mathrm{d}x, L(x)$ the length of R's slice at x. This is the double integral as an iterated one, Fubini's
   theorem for a bounded region. Two regions whose slices at every x have the same length have the same area. This holds
   wherever along its line each slice sits.

The reading measures the polygon through the patch's edge points, and fact 2 gives that polygon's area exactly. Where
the map is linear the image of a polygon is a polygon (fact 3) and the reading is the image's area to rounding. Where it
is not, the edges curve between the points. The polygon's chords cut off a strip of order the curvature times the square
of the spacing along each edge. That strip is the error of stopping short of the limit stated as fact 5. The stiffening
spring below measures it.

#### A kick is a vertical shear

A kick of weight c changes the momentum by the force times c h, and leaves the place alone:

$K(c)$:

$$
x' = x, p' = p + c h F(x).
$$

Every point on a vertical line $x = x_0$ moves up or down by the same amount $c h F(x_0)$. The line slides along itself:
a shear. Take the square of width a and height b with its lower left corner at $(x_0, p_0)$, and $F = -k x$. Its corners
go to

$(x_0, p_0 - c h k x_0), (x_0 + a, p_0 - c h k (x_0 + a)), (x_0 + a, p_0 + b - c h k (x_0 + a)), (x_0, p_0 + b - c h k x_0)$.

The two vertical sides keep their length b and stay a apart, while the top and bottom tilt by the slope −c h k. A
parallelogram's area is its base times its height: base b along the vertical, height a across it, area a b, the
square's. We need no linear force. 

For any F, each vertical slice of any region, the set of its points with
$x = x_0$, slides along itself by $c h F(x_0)$. It keeps its length $L(x_0)$. The region's area is
$\int  L(x) \mathrm{d}x$, slice by slice (Cavalieri's principle). No $L(x)$ changes, so neither does the area.

The same fact in the calculus is the Jacobian. The map's matrix of first derivatives is

$$
J_K = \partial (x', p')/\partial (x, p) = [[\partial{}x'/\partial{}x, \partial{}x'/\partial{}p], [\partial{}p'/\partial{}x, \partial{}p'/\partial{}p]] = [[1, 0], [c h F'(x), 1]],
$$

and its determinant is $1 \cdot  1 - 0 \cdot  c h F'(x) = 1$. The change of variables in a double integral says that the
image of a region R has area ∬_R |det J| dx dp. With $\det  J = 1$ at every point, the image's area is ∬_R dx dp, the
area of $R$. "The Jacobian determinant is 1" means exactly this: the map moves every region to one of the same area.

#### A drift is a horizontal shear

A drift of weight c moves the place by the velocity times c h, and leaves the momentum alone:

$D(c)$:

$$
x' = x + c h p / m, p' = p, J_D = [[1, c h / m], [0, 1]], \det  J_D = 1.
$$

Every horizontal line $p = p_0$ slides sideways along itself by $c h p_0 / m$. The square's horizontal sides keep their
length a and stay b apart: area a b again.

#### A product of shears keeps area

Two maps one after the other have as Jacobian the product of their Jacobians (the chain rule). The determinant of a
product is the product of the determinants. A step made of shears has $\det  = 1 \cdot  1 \cdot  1 = 1$, whatever the
force.

Symplectic Euler is $K(1)$, then $D(1)$. With $F = -k x$ and $\theta  = h \omega$,

$$
M_{\mathrm{SE}} = J_D J_K = [[1, h/m], [0, 1]] [[1, 0], [-h k, 1]] = [[1 - \theta^2, h/m], [-h k, 1]],
$$

and

$$
\det  M_{\mathrm{SE}} = (1 - \theta^2) \cdot  1 - (h/m)(-h k) = 1 - \theta^2 + \theta^2 = 1.
$$

Velocity Verlet is $K(\frac{1}{2})$, then $D(1)$, then $K(\frac{1}{2})$: the leapfrog, $K(\frac{1}{2}) D K(\frac{1}{2})$
in the order read from the left. Written out,
$p_1/_2 = p + \frac{1}{2} h F(x), x' = x + h p_1/_2 / m, p' = p_1/_2 + \frac{1}{2} h F(x')$. The first two lines give
$x' = x + h v + \frac{1}{2} h^2 a$ with $v = p/m$ and $a = F(x)/m$, and the third gives
$v' = v + \frac{1}{2} h (a + a')$: the World's velocity Verlet line for line (A5.5). With $F = -k x$, multiplying the
three matrices,

$$
M_V = [[1, 0], [-\frac{1}{2} h k, 1]] [[1, h/m], [0, 1]] [[1, 0], [-\frac{1}{2} h k, 1]] = [[1 - \theta^2/2, h/m], [-h k (1 - \theta^2/4), 1 - \theta^2/2]],
$$

the middle and right product first, $[[1 - \theta^2/2, h/m], [-\frac{1}{2} h k, 1]]$, then the left one, whose second
row is

$$
-\frac{1}{2} h k (1 - \theta^2/2) - \frac{1}{2} h k = -h k (1 - \theta^2/4)
$$

and $-\frac{1}{2} \theta^2 + 1$. Its determinant is

$$
(1 - \theta^2/2)^2 + (h/m) h k (1 - \theta^2/4) = 1 - \theta^2 + \theta^4/4 + \theta^2 - \theta^4/4 = 1.
$$

![The leapfrog's first step, stage by stage: the square, the half kick, the drift, the half kick, each of area 0.016 J s](../../lab/guide/phase_patch/leapfrog_step_1.png)

[The leapfrog: half kick, drift, half kick](preset:PHASE_PATCH_LEAPFROG) draws the three stages of each step in turn.
Each has its own colour, with each one's area beside it. The area is 0.016 J s at every stage of every step. After 25
steps the patch has gone round the ellipse once, sheared and turned. Its area is the start's to 1.3 parts in $10^{15}$,
the rounding of the shoelace sum. [Symplectic Euler: a kick, then a drift](preset:PHASE_PATCH_SYMPLECTIC_EULER) shows
its two shears the same way.

#### Forward Euler: two moves added

Forward Euler makes both moves from the step's start: $x' = x + h p / m$ and $p' = p + h F(x)$. Its matrix for
$F = -k x$ is

$$
M_E = [[1, h/m], [-h k, 1]], \det  M_E = 1 \cdot  1 - (h/m)(-h k) = 1 + \theta^2.
$$

It is no product of shears. Beside $M_{\mathrm{SE}}$ it lacks the $-\theta^2$ in its corner: it adds the drift's move
and the kick's move made from the same point,

$$
M_E = I + (J_D - I) + (J_K - I),
$$

where symplectic Euler makes one after the other, and the cross term the sum leaves out is the area gained. At
$\theta  = 0.25$ each step multiplies every area by 1.0625. The same factor multiplies the energy. With $x'$ and $p'$ as
above,

$$
p'^2 / m + k x'^2 = (p^2 - 2 h k x p + h^2 k^2 x^2)/m + k (x^2 + 2 h x p / m + h^2 p^2 / m^2) = (1 + h^2 k / m)(p^2 / m + k x^2),
$$

the cross terms −2 h k x p / m and +2 h k x p / m cancelling, so $E' = (1 + \theta^2) E$ at every step from every state.
The orbit's area and its energy grow together.

![Forward Euler's first step: the drift alone and the kick alone, dashed, each of area 0.016 J s; the step, both moves added, 0.017 J s](../../lab/guide/phase_patch/euler_step_1.png)

[Forward Euler swells phase space](preset:PHASE_PATCH_EULER) reads the patch's area against $1.0625^n$: 1.35408115387
after 5 steps beside $1.0625^5 = 1.35408115387$, and 4.5522223642 after 25 beside $1.0625^{25} = 4.5522223642$. The
patch's centre, carried with it, ends with 2.2761 J, 4.5522 times its 0.5 J.

![Forward Euler after 25 steps: the patch spirals outward and swells to 4.552 times its area](../../lab/guide/phase_patch/euler_25_steps.png)

#### Why keeping area keeps the energy bounded

A map that keeps area cannot carry the orbit's ellipse onto a larger one, since the larger one encloses more area.
Forward Euler's spiral is closed off. What the area-keeping map does keep is a nearby energy. For the leapfrog on the
glider it is

$$
\tilde{H} = p^2 / 2\mathrm{m} + \frac{1}{2} k x^2 (1 - \theta^2/4).
$$

Derivation, with $m = 1$ for brevity $(p = v, k = \omega^2)$ and $c = 1 - \theta^2/4$: from

$$
M_V, x' = (1 - \theta^2/2) x + h p
$$

and $p' = (1 - \theta^2/2) p - h k c x$. Then

$$
p'^2 = (1 - \theta^2/2)^2 p^2 - 2 (1 - \theta^2/2) h k c x p + h^2 k^2 c^2 x^2, k c x'^2 = k c (1 - \theta^2/2)^2 x^2 + 2 k c (1 - \theta^2/2) h x p + k c h^2 p^2.
$$

Their sum has no x p term. The $p^2$ coefficient is

$$
(1 - \theta^2/2)^2 + \theta^2 c = 1 - \theta^2 + \theta^4/4 + \theta^2 - \theta^4/4 = 1,
$$

and the $x^2$ coefficient is $k c [\theta^2 c + (1 - \theta^2/2)^2] = k c$. So $p'^2 + k c x'^2 = p^2 + k c x^2$:
$\tilde{H}$ stays exact at every step. The true energy is $H = \tilde{H} + (\theta^2/8) k x^2$, which lies between
$\tilde{H}$ and $\tilde{H} / c$, since $\frac{1}{2} k x^2 \le  \tilde{H} / c$. For the glider,

$$
\tilde{H} = 0.5 \times  (1 - 0.015625) = 0.49219 \mathrm{J},
$$

and the energy stays between 0.49219 J and 0.5 J, within 1.6%, for any number of steps. The preset's patch centre reads
0.4929 J after 5 steps and 0.499998 J after 25. Symplectic Euler keeps its own nearby form, Ĩ
$= p^2 / 2\mathrm{m} + \frac{1}{2} k x^2 - h k x p / 2\mathrm{m}$, by the same algebra. Writing $u = x \sqrt{k/2}$ and
$w = p / \sqrt{2\mathrm{m}}, H = u^2 + w^2$ and Ĩ $= u^2 + w^2 - \theta  u w$. Since
$|u w| \le  \frac{1}{2} (u^2 + w^2)$, Ĩ lies between $(1 - \theta /2) H$ and $(1 + \theta /2) H$, and H between Ĩ
$/ (1 + \theta /2)$ and Ĩ $/ (1 - \theta /2)$. 

The glider's Ĩ is 0.5 J, and its energy under symplectic Euler stays
between 0.4444 J and 0.5714 J for good. It stays bounded, in a band 0.127 J wide, sixteen times the leapfrog's 0.0078 J
at this step.

For a force that is not linear the same holds to within an exponentially small error. A symplectic method of order r
applied to a Hamiltonian H that is real-analytic. With a step h below a threshold set by H's region of analyticity and a
numerical solution that stays in a compact set. It keeps a modified Hamiltonian $\tilde{H} = H + O(h^r)$ to within
$O(e^{-c/h})$ over times up to $e^{c/h}$. 

So the energy error stays $O(h^r)$ over exponentially long runs (Hairer,
Lubich and Wanner, Geometric Numerical Integration, Theorem IX.8.1). The theorem is stated here without its proof,
backward error analysis, which fills that chapter. We prove the glider's case above in full. No number in this section
rests on the theorem.

With one degree of freedom, keeping area and being symplectic are the same condition. With more, symplectic is the
stronger one, $\Phi^T \Omega  \Phi  = \Omega$ on every pair of coordinates, which Tier 10 checks (A10.7).

[Curved shears: a stiffening spring](preset:PHASE_PATCH_STIFFENING_SPRING) adds $10^4 \mathrm{N}/\mathrm{m}^3$ to the
spring. The kicks then move each vertical line by an amount that depends on x through $x^3$: the square's vertical edges
bend into curves. The area is still kept, slice by slice. 

The reading measures the polygon through 40 points an edge.
Its chords cut off the curved edges' bulges. So after 12 steps it reads 0.99988882 of the start's area with 40 points an
edge and 0.99999305 with 160. That is sixteen times nearer 1, as a chord's shortfall falling with the square of the
points.

![The stiffening spring's patch after 12 steps under the leapfrog: curved edges, the same area](../../lab/guide/phase_patch/stiffening_12_steps.png)

#### RK4: accurate in a step, and yet not area-keeping

Classical Runge-Kutta of order 4 (Tier 10's `rk4`) takes four slopes and is no product of shears. For $F = -k x$ its
step is a polynomial in the matrix $A = [[0, 1/m], [-k, 0]]$: $R = I$ + hA + (hA)²/2 + (hA)³/6 + (hA)⁴/24. Since (hA)²
$= -\theta^2 I$, the even powers are multiples of I and the odd ones multiples of hA: $R = \alpha  I + \beta$ hA with
$\alpha  = 1 - \theta^2/2 + \theta^4/24$ and $\beta  = 1 - \theta^2/6$. Then $\det  R = \alpha^2 + \beta^2 \theta^2$,
and

$$
\alpha^2 = 1 - \theta^2 + \theta^4/3 - \theta^6/24 + \theta^8/576, \beta^2 \theta^2 = \theta^2 - \theta^4/3 + \theta^6/36,
$$

so $\det  R = 1 - \theta^6/72 + \theta^8/576$. Forward Euler is the case $\alpha  = \beta  = 1, \det  = 1 + \theta^2$.
The map multiplies the energy by the same $\alpha^2 + \beta^2 \theta^2$, since R maps each ellipse of constant E onto
another. At $\theta  = 0.25 RK4$'s determinant is 0.99999663565:
[RK4 shrinks phase space a little](preset:PHASE_PATCH_RK4) reads 0.999915895 of the start's area after 25 steps, beside

$$
0.99999663565^{25} = 0.999915895,
$$

and the centre's energy 0.499958 J. Invisible in a drawing, the loss is a drift with no bound. After $10^5$ steps the
factor is 0.714, where the leapfrog's energy stays within 1.6% at the same step for any number of steps.

| Map | det of one step, $F = -k x$ | Derived at $\theta  = 0.25$ | Area after 25 steps, read |
|---|---|---|---|
| Forward Euler | $1 + \theta^2$ | 1.0625 | 4.5522223642 |
| Symplectic Euler | 1 | 1 | 1, to $9 \times  10^{-16}$ |
| Velocity Verlet (leapfrog) | 1 | 1 | 1, to $1.3 \times  10^{-15}$ |
| RK4 | $1 - \theta^6/72 + \theta^8/576$ | 0.99999663565 | 0.999915895 |

`tools/phase_patch_shots.py` draws the pictures from the sandbox. The guide page
[A step as a map of the plane](../../lab/guide/tier5_phase_space.html) works the same geometry with each line run.

### Kepler's laws, from Newton's

For two bodies the motion has a closed form, and the presets check the simulation against it:

- A circular orbit of radius r about a mass M has speed v = √(GM/r) and period T = 2π √(r³/GM). A satellite 765 km up,
  $r = 7136.57 \mathrm{km}$, moves at 7473.4 m/s and goes round in 6000 s.
- An ellipse keeps r v the same at its nearest and farthest points (the second law, equal areas in equal times). Its
  period follows from its semi-major axis a, T = 2π √(a³/GM) (the third law). Mercury at 46.0 million km and 58.98 km/s
  swings out to 69.8 million km at 38.9 km/s in 44 days.
- Its energy is −GMm/2a, and a body escapes when its energy is zero or more: from the Earth's surface, at
  $\sqrt{2GM/R} = 11 186 \mathrm{m}/\mathrm{s}$.
- For two bodies of comparable mass M is the total mass, and each body circles their centre of mass.
- A body falling straight in from rest at $r_0$ follows a degenerate ellipse: it reaches r after
  $\sqrt{r_0^3/2GM} [\sqrt{x(1 - x)} + \arccos  \sqrt{x}]$, with $x = r/r_0$.

For three or more bodies no such formula exists. That fact, the spec notes, is what makes numerical integration
necessary.

### A long run, in floats

A World pays for its ranges: four bodies in three axes take 3.5 ms a step in quantities alone, before the sensitivity's
columns (A5.23 to A5.25). Halley's comet from 1682 to 1759 at a sixteenth of a day takes 446 000 steps, hours of work.
Against the two minutes a preset may take (`docs/project/plans/decisions.md`, decision 6), and Le Verrier's inverse
problem asks for many such runs. A long run (`long_run.LongRun`, A5.29) steps the same law,
$a_i = \Sigma_j G M_j (x_j - x_i) / |x_j - x_i|^3$, by the same velocity Verlet. 

It starts from the middles of its inputs alone, in binary64 floats: $18 \mu{}s a$ step for four bodies, two hundred
times faster. We write its components out, the one place in the engine where the vector law works axis by axis.
`tests/test_tier5_long_run.py` checks each component against `gravity.acceleration` within its range.

Each body enters by its G M, the product as measured. We know G to 22 parts per million; the Sun's
$G M, 1.32712440041279419 \times  10^{20} \mathrm{m}^3/s^2$, to a part in 10¹⁰ (Park et al. 2021, Table 2). A product
known that well, split into a G and an M each carrying G's range, would widen it two hundred thousand times.

What the ranges gave, the long run gives by other runs. Its truncation: velocity Verlet is of order $p = 2$, so a result
r found at step h is $r_h = r + C h^2 + O(h^3)$, and

$$
r_h - r_(h/2) = C h^2 (1 - 1/4) + O(h^3),
$$

so

$$
r_(h/2) - r \approx  (r_h - r_(h/2)) / (2^2 - 1) = (r_h - r_(h/2)) / 3,
$$

Richardson's estimate, the half-step comparison of A5.6 made on the whole run (`long_run.richardson`), labelled an
estimate. Its inputs' ranges: runs from other inputs, made by the preset that asks. Its rounding: each operation rounds
by at most $2^{-53}$ of its result, far below the truncation at the steps used here, and not counted.

We check the long run against a World (`tier5_predictions.long_run_beside_the_world`, A5.29). The Mercury window, the
Sun, Venus, Jupiter and Mercury for 88 days at half a day. Stepped by both from the same states, they leave the two
runs' Mercury 0.69 mm apart. The float run's place lies inside the World's declared range of
$1.4 \times  10^5 \mathrm{km}$. Every range a long run gives, in the evidence, the explainers and this lesson, is that
estimate and is labelled so.

A closest approach (a perihelion) is the moment the radial rate $s = d \cdot  u$ crosses zero from below. Here d and u
are the place and velocity relative to the Sun, since $d(|d|^2)/\mathrm{d}t = 2 d \cdot  u$. Inside the step that
crosses it, the engine finds the moment by bisection on the length of one Verlet step from the step's start
(`long_run.closest_approaches`).

### Kepler's third law, derived, and its range

Take two bodies, a star of mass M at $x_1$ and a planet of mass m at $x_2$, and nothing else. The second law for each,
with the pull of the force law above, reads

M ẍ₁ $= G M m (x_2 - x_1) / r^3, m$ ẍ₂ $= -G M m (x_2 - x_1) / r^3$,

$r = |x_2 - x_1|$. Divide each by its own mass and subtract: the separation $r = x_2 - x_1$ obeys

$$
\ddot{r} = -G (M + m) r / r^3,
$$

the motion of one body about a fixed mass M + m. On a circle of radius a turned at the rate $\omega  = 2\pi  / T$, the
acceleration is $\omega^2 a$ toward the centre, so $\omega^2 a = G (M + m) / a^2$, and

$$
T^2 = 4\pi^2 a^3 / (G (M + m)).
$$

For an ellipse the same holds with a its semi-major axis: the energy $-G (M + m) \mu  / 2a, \mu$ the reduced mass, fixes
a. The area swept per unit time, half the angular momentum per unit $\mu$, fixes T (Newton, Principia, Book I, Prop.
15). Kepler's law, $T^2 \propto  a^3$ with one constant for every planet, is this law with M + m read as M.

The range of the law, each idealization named with its limit:

- Two bodies alone. Every other planet pulls too. The largest, Jupiter, has
  $m / M = 1.898 \times  10^{27} / 1.989 \times  10^{30} = 9.54 \times  10^{-4}$ of the Sun's mass. Its pull on another
  planet is of that order beside the Sun's. The law with two bodies holds to about a part in a thousand of the force.
  The departures are the perturbations, which Tier 5's many-body sum computes and no formula gives.
- The planet's own mass. Between two planets the ratio of distances is
  $a_1 / a_2 = (T_1 / T_2)^{2/3} ((M + m_1) / (M + m_2))^{1/3}$. Read with M alone it is off by $(1 + m / M)^{1/3} - 1$,
  at most $3.18 \times  10^{-4}$ for Jupiter.
- Points, or spheres. A sphere whose density depends on the radius alone pulls outside itself as a point at its centre
  (Principia, Book I, Prop. 71). The Sun is round to a part in $10^5$, and its flattening's pull falls off as $1/r^4$.
- Forces at once (A5.1). Newton's law of gravitation takes the place of Einstein's. Mercury's perihelion turns by
  $43'' a$ century more than the planets' pulls give. That is about $10^{-7}$ of the angle it turns through in a century
  (415 turns). The book's Epilogue sets that figure beside its measurement.

Kepler's distances, measured to a few parts in a thousand, see none of these; the next section sets them beside the law.

## The physics

### Universal gravitation

Every mass attracts every other, along the line between them. The force is in proportion to both masses and to the
inverse square of their distance (Newton, *Principia*, Book III). The same law holds a satellite in orbit, keeps Mercury
on its ellipse, binds two stars to each other. It pulls two lead balls together as they fall, by a seventh of a
micrometre in 2 s.

### Momentum and energy in a gravitating system

The pulls come in equal and opposite pairs. So an isolated system keeps its total momentum. Its centre of mass moves
steadily. The Earth and the Moon drift on together at 12.44 m/s while the Earth swings round a point 4670 km from its
centre. The force comes from a potential. So the system's mechanical energy, kinetic plus every pair's $-G m_1 m_2 / r$,
stays constant too.

### Why the integrator matters

An orbit tests an integrator the way a long fall does not. Forward Euler's error in an orbit feeds on itself. Each
step's excess energy moves the satellite outward, where the next step adds more, and in three turns its energy goes from
−27.93 GJ to −13.31 GJ. Symplectic Euler and Verlet are symplectic: each step is an exact motion of a slightly different
system, near the real one. So their energy oscillates about its true value and does not drift, no matter how long the
run. The integrator's character, more than its order, decides whether an orbit survives.

### The tides

Twice a day the sea at Honolulu rises and falls by 0.389 m on average. At Eastport, Maine, at the mouth of the Bay
of Fundy, by 5.593 m (NOAA's mean ranges of tide, 1983–2001). The high waters come about 12 hours 25 minutes apart, half
the time the Moon takes to come back over the same meridian. They are highest a day or two after new and full Moon. A
single pull toward the Moon would raise one heap of water under it, and one high tide a day. Why two?

#### Two pulls, one difference

The Earth falls freely toward the Moon. Its centre accelerates at $G M / d^2$ toward the Moon,
$d = 384 400 \mathrm{km}$, and so does every part of it, to first approximation. In the Earth's own frame that common
fall is felt by nothing. What remains at a point of the surface is the Moon's pull there less its pull at the centre
(A5.41):

$$
a_{\mathrm{tide}}(r) = a(D + r) - a(D), a(x) = -G M x / |x|^3,
$$

with D the line from the Moon to the Earth's centre and r the point's offset from the centre. The water on the side
facing the Moon feels a harder pull than the centre and falls ahead of it. The centre feels a harder pull than the far
side, which falls behind. Both sides move away from the centre, and the sea makes two bulges.

#### Its first term, derived

Write $u = D / d$ for the unit vector from the Moon to the Earth's centre and expand $a(D + r)$ to first order in r / d.
The derivative of $-G M x / |x|^3$ along r is $-(G M / d^3)(r - 3 (u \cdot  r) u)$, so

$$
a_{\mathrm{tide}} \approx  (G M / d^3) (3 (u \cdot  r) u - r).
$$

Along the line, $r = \pm{}R u$, it is $2 G M R / d^3$ outward on both sides; across it, $r \perp  u$, it is
$G M R / d^3$ inward. For the Moon at the Earth's mean radius, 6371.0088 km, the first term is
$1.09985 \times  10^{-6} \mathrm{m}/\mathrm{s}^2$ along the line and $5.49923 \times  10^{-7} \mathrm{m}/\mathrm{s}^2$
across it. The engine works the difference itself from two calls to `gravity.acceleration`:
$1.12781 \times  10^{-6} \mathrm{m}/\mathrm{s}^2$ under the Moon, $1.0731 \times  10^{-6} \mathrm{m}/\mathrm{s}^2$ on
the far side and $5.49697 \times  10^{-7} \mathrm{m}/\mathrm{s}^2$ across (`tides.tidal_acceleration`). The near side's
tide is larger than the far side's by the second term, $3 G M R^2 / d^4$.

How far can the first term be from the truth? Taylor's theorem bounds the remainder by half $r^2$ times the largest
second derivative of the field along the segment from D to D + r. For a pull $-k x / |x|^{n+1}$, with
$k = G M (1 \mathrm{m})^{n-2} (A5.3)$, the second derivative along a unit vector w at a distance $\rho$ is
$-k (n + 1) \rho^{-n-2} [((n + 3) c^2 - 1) \hat{x} - 2 c w]$, with $c = w \cdot  \hat{x}$. Its length squared, in units
of $(k (n + 1) \rho^{-n-2})^2$, is $(m^2 - 4) c^4 + (4 - 2\mathrm{m}) c^2 + 1$ with $m = n + 1$: a quadratic in $c^2$
with a positive leading coefficient. So its largest value on [0, 1] lies at an end, 1 at $c = 0$ and $(m - 1)^2 = n^2$
at $c = 1$. So the second derivative is at most $n (n + 1) k / \rho^{n+2}$, and

$$
|a_{\mathrm{tide}} - a_1| \le  n (n + 1) k r^2 / (2 (d - r)^{n+2}),
$$

$$
6 G M R^2 / (2 (d - R)^4) = 2.92335 \times  10^{-8} \mathrm{m}/\mathrm{s}^2
$$

for the Moon, 2.7 % of the first term. The engine's exact differences lie within it: under the Moon
$1.12781 - 1.09985 = 0.02796 \times  10^{-6} \mathrm{m}/\mathrm{s}^2$, inside 0.0292. For the Sun the bound is
$3.22717 \times  10^{-11} \mathrm{m}/\mathrm{s}^2$ on a first term of
$5.05096 \times  10^{-7} \mathrm{m}/\mathrm{s}^2, 64$ parts per million. The test `tests/test_tier5_tides.py` checks
every axis of the three points for both sources and for the inverse cube.

[The two bulges](preset:TIDAL_FIELD_ROUND_THE_EARTH) shows the field as motion. Four 1 kg drops on a ring of the Earth's
radius and a 1 kg marker at the Earth's centre feel the Moon's pull. It is 384 400 km away, along x. The scene uses
the frame of the Earth's centre, which falls toward the Moon: there that fall, reversed, is a uniform field,

$$
-a(D) = (-3.3180 \times  10^{-5}, 0) m/\mathrm{s}^2,
$$

and the scene leaves out the Earth's own pull so that the tide alone moves the drops. After an hour the drop under the
Moon moves outward at 0.00406011 m/s, the far drop at 0.00386315 m/s the other way. The two drops across the line inward
at 0.00197891 m/s: $1.1278 \times  10^{-6}, 1.0731 \times  10^{-6}$ and $5.497 \times  10^{-7} \mathrm{m}/\mathrm{s}^2$
sustained for 3600 s. The marker at the centre stays where it is, its velocity
$0 \pm  1.5 \times  10^{-8} \mathrm{m}/\mathrm{s}$. The ring stretches along the line and squeezes across it.

#### Newton's equilibrium tide

How high is the bulge? Newton's answer (*Principia*, Book III, Props. 36–37) takes the sea to settle at every moment
where it would rest if the pull held still. It lies on a surface of equal potential. The tidal acceleration is $-\nabla$
of the tidal potential, whose first term is

$$
\phi_{\mathrm{tide}} = -(G M / (2 d^3)) (3 (u \cdot  r)^2 - r^2).
$$

On the surface, $r = R$, the sea's height h above the mean satisfies $g h + \phi_{\mathrm{tide}}$ = constant, with
$g = G M_E / R^2$ the Earth's own pull (A5.42). High water under the Moon, $u \cdot  r = R$, and low water across,
$u \cdot  r = 0$, differ by

$$
H = 3 G M R^2 / (2 g d^3) = (3/2)(M / M_E) R^4 / d^3.
$$

For the Moon, $M / M_E = 1/81.3006$ from the G M of each, $H = 0.535156 \mathrm{m}$; for the Sun, 1 au away, 0.245766 m.
The ratio is 0.459. The general power n gives

$$
H = (n + 1) k R^2 / (2 g d^{n+1}),
$$

with $g = k_E / R^n$; for $n = 2$ it is the formula above. The test checks the engine's range against
$(3/2)(M / M_E) R^4 / d^3$ worked by hand.

#### Spring and neap

Each source raises a bulge of the form $(H/2) \cos  2\theta, \theta$ measured from its line. Two sources an angle $\psi$
apart add as two waves of the same period in $\theta$: $H^2 = H_1^2 + H_2^2 + 2 H_1 H_2 \cos  2\psi$. At new and full
Moon, $\psi  = 0$ or 180°, the ranges add, $0.535 + 0.246 = 0.781 \mathrm{m}$, the spring tide. At the quarters, ψ =
90°, they subtract, 0.289 m, the neap. Spring over neap is (1 + 0.459)/(1 − 0.459) = 2.70.

[Spring and neap tides](preset:SPRING_AND_NEAP_TIDES) runs the Sun, the Earth and the Moon through a synodic month of
29.53 days. It reads the range from the bodies' places once a day, in a run stepped every half hour and shipped
precomputed with its seed. The range is 0.780899 m at new Moon, 0.296337 m at 7 days near the first quarter and 0.822846
m at 15 days past full Moon. The Moon then is 374 219 km away, nearer than at the start, so its own tide is 0.580 m. The
range is 0.285197 m at 22 days near the last quarter. At the next new Moon it is 0.782106 m.

The run at a step of an hour reads the same within $8.7 \times  10^{-5} \mathrm{m}$, and Verlet's error goes as the step
squared. So Richardson's extrapolation estimates the half-hour run's own step error at a third of that,
$2.9 \times  10^{-5} \mathrm{m}$. An estimate, registered as one (A5.6, decision 8), and no bound. The readings' ranges,
± 0.00053 m at the end and 0.00084 m at the widest, are the World's declared error. Four times wider at twice the step
and so mostly its truncation estimate. The inputs are the bodies' G M (A5.43, re-opening 15), where until that
re-opening G's range entered every pull twice and the end read ± 0.17 m.

#### Newton weighs the Moon

Newton knew the Sun's mass from the planets and its distance. He did not know the Moon's. He found the Sun's force to
move the sea, raising plus depressing, $3 G M R / d^3$, "to the force of gravity as 1 to 12868200". Modern masses give 1
to $1.29615 \times  10^7$: his Sun is right within 0.72 %. For the Moon he turned the argument round.

Samuel Sturmy saw the water at the mouth of the Avon rise "about 45 feet" at the syzygies and "25 only" at the
quadratures. With L the Moon's force and S the Sun's, L + S is to L − S as 9 to 5. Newton corrected the proportion for
the tide's lag behind the syzygies, the Moon's declination and its distance, and found S to L "as 1 to 4,4815". The
modern masses give $L / S = 2.18$. His Moon is 2.06 times too strong, and from it he made the Moon's mass 1/39.788 of
the Earth's, where the modern figure is 1/81.30. [Newton's Sun and Moon](preset:NEWTONS_SUN_TO_MOON) sets his four
figures beside the engine's.

His method is sound. His data come from a harbour whose basin answers the Moon's 12.42 hour pull more strongly than the
Sun's 12 hour pull. NOAA's harmonic constants at Eastport show the same unequal answer. The solar semidiurnal amplitude
S2 over the lunar M2 is $0.415 \mathrm{m} / 2.648 \mathrm{m} = 0.157$, where the equilibrium tide's constituents give
0.464 (derived below).

#### S2 and M2, compared like with like

A tide gauge's harmonic constants are the amplitudes of constituents. M2 is the part of the record that repeats at 12.42
hours, twice the lunar day, averaged over years, and S2 the part at 12 hours. Neither is the range at one moment. The
equilibrium tide's 0.535 m and 0.246 m are ranges at one moment, with each source on the equator at its mean distance a.
Their ratio, 0.459, is not the ratio of the constituents. We work the constituents from the tide's semidiurnal part.

At latitude $\phi$ the tidal potential's term at twice the hour angle H goes as
$(a / d)^3 \cos^2 \delta  \cos  2H, \delta$ the source's declination. For a source on an orbit tilted I to the equator,
at longitude $\lambda$ along it from the node,
$\cos  \delta  e^{-i\alpha} = \cos^2 (I / 2) e^{-i\lambda} + \sin^2 (I / 2) e^{i\lambda}, \alpha$ its right ascension.
So the square holds $e^{-2i\lambda}$ with the weight $\cos^4 (I / 2)$. That term, beside the Earth's turning
$e^{2i\theta}$, is the main line at twice the source's day. The Moon's orbit tilts i = 5.145° to the ecliptic.

The ecliptic ε = 23.44° to the equator. As the node turns in 18.6 years the part that stays is cos⁴ (ε / 2) cos⁴ (i / 2)
(Darwin, 1883). The rest goes to side lines. The Sun lies on the ecliptic. So its share is $\cos^4 (\epsilon  / 2)$, the
same factor, which drops out of the ratio.

The eccentricity e makes $(a / d)^3 e^{2if} a$ series in the mean anomaly M whose term at $e^{2iM}$ is Hansen's
coefficient $X(e) = 1 - 5 e^2 / 2 + 13 e^4 / 16 - 35 e^6 / 288 + \ldots$. The engine takes the first three terms with
$e^6$ as their radius (`tides.main_line`). A trapezoid sum over the orbit, exact to rounding for a smooth periodic
integrand, lies inside that range at $e = 0.0549, 0.0167$ and 0.09 (`tests/test_tier5_tides.py`). So

$$
S2 / M2 = (H_{\mathrm{Sun}} X(e_{\mathrm{Earth}})) / (H_{\mathrm{Moon}} X(e_{\mathrm{Moon}}) \cos^4 (i / 2)) = 0.459242 \times  0.999303 / (0.992472 \times  0.995976) = 0.464271,
$$

with e_Moon = 0.0549, i = 5.145° and $e_{\mathrm{Earth}} = 0.0167$ from NASA's fact sheets, each to its printed digit.
The figure leaves out the Sun's perturbation of the Moon's orbit (the variation and the evection). It moves the
Moon's distance by about 1 % over a month. Its size here is unbounded, and the comparison with Cartwright and Edden's
tables of 1973, worked from the full lunar theory, waits on reading them (`docs/project/sources/TO_READ.md`). The
evidence carries 1 % of the ratio for it, an estimate and no bound (decision 8), and the gauges meet 0.4643 ± 0.0046.
Beside the gauges' factors of two and three, a part in a hundred decides nothing.

The evidence sets each gauge's S2 over M2 beside 0.4643 ± 0.0046: Honolulu 0.327 (0.71 of it), Midway 0.176 (0.38) and
Eastport 0.157 (0.34). Every gauge reads the Sun's share smaller than the equilibrium tide gives.

#### Measured ranges beside the equilibrium tide

A gauge sits at a latitude $\phi$. The range it can see is the equator's times $\cos^2 \phi$. At $\phi$ the point's
angle $\theta$ from a source in the equatorial plane has $\cos  \theta  = \cos  \phi  \cos  \lambda, \lambda$ its
longitude from the source's meridian. So the height goes as $3 \cos^2 \phi  \cos^2 \lambda  - 1$, and over the day's
turn of $\lambda$ it swings by $\cos^2 \phi$ of the equator's swing (`tides.local_range`, A5.42). With NOAA's station
latitudes the Moon's 0.535156 m becomes 0.4645 m at Honolulu (21.3033° N), 0.4157 m at Midway (28.2117° N) and 0.2685 m
at Eastport (44.9046° N).

In the open Pacific the equilibrium tide is the right size. NOAA's mean range of tide is 0.389 m at Honolulu and 0.263 m
at Midway, 0.84 and 0.63 of the local equilibrium range. At Eastport the mean range is 5.593 m, 20.8 times the local
equilibrium range. 

In the Minas Basin, at the head of the Bay of Fundy, secondary sources give a mean spring range near
14.5 m. Their extreme of 16.3 m at Burntcoat Head. The primary measurement is unread
(`docs/project/sources/TO_READ.md`). Those figures stay out of the datasets.

NOAA prints no uncertainty on its datums. So each comparison reads *undecided* (DATA.md). The gap is a factor, and a
factor of twenty needs no $\sigma$.

The equilibrium tide fails at the coast because of what it assumes (A5.42). It takes the sea to stand still on its
equipotential at every moment. To stay under the Moon the bulge must sweep the equator at
$2\pi  R / 24.84 h = 448 \mathrm{m}/\mathrm{s}$. 

A long wave in an ocean 4 km deep runs at
$\sqrt{g h} = 198 \mathrm{m}/\mathrm{s}$. The sea cannot keep up. The tide becomes a wave the Moon drives, rotating
about points of zero range in each ocean basin (Laplace's dynamic theory, 1775). A bay whose own period of sloshing lies
near the 12.42 hour forcing resonates and multiplies the range.

The Bay of Fundy and the Gulf of Maine together are such a basin (C. Garrett's analysis of 1972, listed to read). The
rest of the list is continents that block the bulge, the solid Earth's own tide and the bulge's own pull. Love's numbers
reduce the ocean's tide relative to the ground by a factor near 0.69. The Moon's declination, which makes the two daily
tides unequal. Each is later work.

So are tidal friction, which carries the bulge ahead of the Moon, slows the Earth's turning and lifts the Moon's orbit.
The precession of the equinoxes, the Sun's and Moon's torque on the Earth's equatorial bulge (a body with a shape, Tier
6).

#### What breaks without the inverse square

The tide falls one power faster than the pull. Under $1/r^2$ it falls as $1/d^3$, and since $M / d^3$ is the density
times the cube of the angular size (Newton's Book I, Prop. 66, Cor. 14). The Sun and the Moon, nearly the same size in
the sky, raise comparable tides. In [Tides under an inverse cube](preset:TIDES_IN_AN_INVERSE_CUBE_UNIVERSE) the scene
bends A5.3 to $n = 3$ and the tide falls as $1/d^4$. 

The Moon raises 0.0118262 m and the Sun
$1.39537 \times  10^{-5} \mathrm{m}, 0.00118$ of the Moon's, and spring and neap tides are the same to 28 µm. In
[The Moon at half the distance](preset:TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE), our law with the Moon at 192 200 km,
the Moon's tide is eight times larger, 4.28125 m. The Sun's is unchanged, and spring over neap falls from 2.70 to 1.12.
The scene reads 4.527 m at new Moon, 4.03526 m at the quarter and 4.56423 m at full Moon, 4.96 days later.

### Newton's world, the rest (B3)

#### Newton's moon test

[Newton's moon test](preset:NEWTONS_MOON_TEST). Book III, Proposition IV of the *Principia* asks whether the force that
keeps the Moon in its orbit is the gravity that drops a stone. Newton's figures, as printed (Motte's translation, the
1846 edition, pp. 391 to 392; `simulation/datasets/moon_test.py`). The Moon's mean distance in the Earth's
semi-diameters is 59 (Ptolemy), 60 (Vendelin and Huygens), 60⅓ (Copernicus), 60⅖ (Street) and 56½ (Tycho).

Corrected for
his refractions, Tycho's value is about 60½. Its sidereal revolution, 27 d 7 h 43 min. The Earth's circumference, 123
249 600 Paris feet, which is Picard's degree of 57 060 toises times 360 at 6 feet a toise.

Huygens's seconds pendulum at Paris, 3 feet 8½ lines. And, from Proposition III, the Sun's disturbing pull, 1/178 29/40
of the Earth's on the Moon.

The reduction. Taking 60 semi-diameters, the versed sine of a minute's arc is $2\pi^2 r t^2 / T^2$ to fourth order in
the angle. The value is 15.0090 Paris feet, 4.87551 m in the royal foot (4500/13853 m). Raised by Newton's 178 29/40 to
177 29/40, which puts back the share of the Earth's pull the Sun takes away. It is 4.90295 m.

Newton printed 15 feet 1 inch 1
4/9 lines, 4.90292 m: his printed fall is the corrected one. Huygens's rule, a fall in a second of $\pi^2/2$ times the
pendulum, gives 4.90368 m, and 

Newton printed 15 feet 1 inch 1 7/9 lines, 4.90367 m. The pull at 60 radii being $1/60^2$
of the pull at the ground, the Moon's fall in a minute is the stone's in a second. The two printed falls differ by 3/9
of a line, 1.5 parts in $10^4$.

The uncertainty is in the distance. Newton's own $g = \pi^2 L, R$ and T fix the distance at which the pull holds a
circle of period T by $g R^2 / r^2$. $(r / R)^3 = g T^2 / (4\pi^2 R)$, so $r = 60.115 R$ ($60.228 R$ with the Sun's
share). The five distances he lists, read as five readings of one quantity (A0.40, DATA.md rule 2), have the mean 59.247
and the standard deviation of the mean 0.731.

The law lies $1.19\sigma$ away and agrees. With Tycho's distance as Newton
corrects it, 60.047 ± 0.275, the law lies $0.25\sigma$ away. In 1687 the test could not tell the inverse square from a
law a percent or two off it: a pull $g (R / r)^{2 + \delta}$ asks for

$$
(r / R)^{3 + \delta} = g T^2 / (4\pi^2 R),
$$

which moves the distance by $\delta  \ln  60 / 3 = 1.365 \delta$ of itself to first order, so the five distances allow
$\delta$ from −0.016 to +0.037 at $3\sigma$.

Today's form. The Earth and the Moon pull each other with $G (M + m) / r^2$. The Sun's tidal pull on the Moon relative
to the Earth is G M☉ $/ d^3 (3 (r$·ŝ) ŝ − r) to leading order (*The tides*). Along r it is G M☉
$r (3 \cos^2 \theta  - 1) / d^3$, whose mean over the Moon's turn relative to the Sun is
$\frac{1}{2} n'^2 r, n'^2 = G M$☉ $/ d^3. A$ circular orbit in the mean motion n then holds

$$
n^2 r = G (M + m) / r^2 - \frac{1}{2} n'^2 r,
$$

so $r^3 = G (M + m) / (n^2 + \frac{1}{2} n'^2)$. With the IERS and GRAIL values of G M and NASA's month of 27.3217 days,
$r = 384 390 \mathrm{km}$. Terms of the next order in $n' / n = 0.0748$. The eccentricity's, we estimate at
$(n' / n)^3 r = 161 \mathrm{km}$ and are no proven bound. NASA's fact sheet gives 384 400 km without an uncertainty.

So the row is undecided by the convention (A0.40), the two 10 km apart. Without the Sun the law gives 384 748 km. This
is classical lunar theory's $a_0$, which the Sun shortens by the factor $1 - m^2/6, m = n'/n$, to first order: the same
as the mean pull above. With the Earth alone the law gives 383 184 km.

In the scene two Moons start on circles at the
speeds the two months give, under the Earth's pull alone. Newton's starts 3.45 m/s below the circular speed at 60 of
Picard's radii and falls inward to 379 728 km in a quarter turn. Today's starts 4.85 m/s above it and swings out to 388
044 km.

Picard's radius and today's. Newton's circumference gives $R = 6 371 979 \mathrm{m}$ in the royal foot, the IUGG mean
radius is 6 371 008.8 m. They differ by 0.015 %, and the fall at 60 radii by twice that, 0.03 %, far inside the
distance's 1.2 %. Picard's degree, 57 060 toises, is 111 212 m in the same foot.

The Moon's G M. `MOON_GM` holds $4902.8001 \mathrm{km}^3/s^2$ with $\sigma  = 10^{-4} \mathrm{km}^3/s^2$. The GRAIL
fields on NASA's PDS give 4902.800306 (GL0660B, formal $\sigma  1.1 \times  10^{-5}$), 4902.800222 (GL0900D,
$7.3 \times  10^{-6}$) and 4902.800122 (GRGM1200A), and DE440 4902.800118. The solutions differ by many of their formal
$\sigma$, and their scatter, $9.6 \times  10^{-5}$, is the $\sigma$ held. Its $3\sigma$ range holds all four.

#### Schiehallion, 1774

[Schiehallion weighs the Earth](preset:SCHIEHALLION). Maskelyne's zenith sector at two stations on the flanks of the
hill measured the difference of their latitudes by the stars. (Phil. Trans. 65, 1775, pp. 528 to 531;
`simulation/datasets/schiehallion.py`). Ten stars with the sector facing west, 52.2 to 55.4 seconds, mean 54.2, and ten
facing east, 52.3 to 57.2, mean 55; "the mean of the two means, or 54,6". The survey gave 4364.4 feet between the
parallels, 42.94 seconds of arc. A second chain of triangles a tenth of a second less.

The excess, 11.6 seconds, is the sum of the hill's two pulls on the plumb lines. Read as twenty readings of one
difference, the two faces' means have $\sigma  = 0.303$ and 0.474. With the survey's tenth as a bound the sum is 11.62 ±
0.29 seconds. Hutton (Phil. Trans. 68, 1778, pp. 778 to 783) summed the surveyed hill in rings. At the Earth's mean
density its pulls would be 1/9933 of the Earth's, split 70 to 89 north to south.

The observed ratio, 17 804, makes the Earth $17 804 / 9933 = 1.792$ times as dense as the hill. He judged this good to
"the fiftieth part", and with "common stone" at 2½ the Earth 4½ times water. The ratio's $\sigma$ is the deflection's
2.5 % and Hutton's fiftieth, read as a bound (1.2 %), in quadrature: 1.792 ± 0.049, the experiment's measured result.
The stone's 2½ is a figure for rock in general with no printed uncertainty. So the 4½ that rests on it is a statement
and a comparison with it is undecided (A0.40). Today's G and G M give the Earth's mean density
$5513.39 \pm  0.37 \mathrm{kg}/\mathrm{m}^3$.

Over water's density between 0 and 40 °C (Hutton prints no temperature for his rain water) that is 5.513 to 5.557 times
water, held as 5.535 ± 0.022. The decided test is the deflection. Hutton's hill of common stone with today's Earth gives
9.38 ± 0.23 seconds. Against $11.62 \pm  0.29, 7.8\sigma$ at the nominal values and $7.0\sigma$ from the nearest value
the range allows, so it disagrees. 

It rejects Hutton's hill, its stone or his sum of the rings, and not the law. With
his sum, the law asks the rock to be $5513.4 / 1.7924 = 3076 \pm  84 \mathrm{kg}/\mathrm{m}^3$. The lump in the scene
reproduces Hutton's two pulls by construction and enters no comparison. The scene stands two bobs on the Earth's ground
with a lump for the hill.

Their accelerations lean toward the Earth's centre by x / R, 43.07 seconds in all, the ground's difference of latitude,
and toward the lump by 4.13 and 5.25 seconds.

#### Newton's hemispherical mountain

[Newton's hemispherical mountain](preset:NEWTONS_MOUNTAIN). Newton's *System of the World* says a hemisphere "three
miles high, and six broad, will not ... draw the pendulum two minutes out of the true perpendicular". Maskelyne's
proposal of 1772 answers "by a very easy calculation" $1' 18''$. The calculation: a sphere pulls a point on its surface
with $(4\pi /3) G \rho  a$. The plane of the base halves it into mirror images.

So the hemisphere's pull across at its rim is $(2\pi /3) G \rho  a$ exactly. With $\rho$ the Earth's mean density,
$G M a / (2R^3)$: the tangent of the tilt is a / 2R, 78.15 seconds for $a = 4828.03 \mathrm{m}$. The upward pull, a
bounded double integral by midpoint sums, $0.0023688 \mathrm{m}/\mathrm{s}^2$, lightens g and brings the tilt to 78.17
seconds. The midpoint sums agree to 2 parts in $10^5$ at 200 and 400 points a side. The tilt is below Newton's bound
(allowed), and at Maskelyne's 78 to the second (undecided, no uncertainty printed). The cube sums of chapter 9 of the
book (76.6, 77.3 and 77.5 seconds for cubes of 402, 268 and 201 m) converge on it from below.

#### Galileo's moons, January 1610

[Galileo's moons of Jupiter, January 1610](preset:GALILEOS_MOONS_1610). On 7 January 1610, "in the first hour of the
following night", Galileo turned his new telescope on Jupiter. He saw three small stars in a line with it, two to the
east and one to the west. On the 8th all three stood to the west. The 9th was cloudy. On the 10th two stood to the east.

A planet that moved east one night and west the next against fixed stars made no sense. By the 11th he concluded that
"there are three stars in the heavens moving about Jupiter, as Venus and Mercury round the Sun". On the 13th he saw
four. From the 12th he measured the distances in minutes of arc. He used plates of graded apertures on the objective,
"within an error of one or two minutes" (*Sidereus nuncius*, Venice, March 1610; Carlos's translation of 1880;
`simulation/datasets/galileo_moons.py`). His times are hours after sunset at Padua, which JPL's Horizons puts at 15 h 48
min to 16 h 00 min UT from 7 to 17 January.

The record. Each night is a row of dots on a line, east and west of the planet, with a time. We set the eighteen dots
measured from 12 to 17 January beside the four moons' offsets. 

Horizons computes them for the same moments (ephemeris jup365, geocentric). We read the hour to half an hour either
side, and we read a dot holding two moons across both. Which moon each dot is comes from Horizons. On the 7th Io and
Europa stood $2.24'$ and $2.31'$ east, one dot to his eye. Callisto $9.1'$ east and Ganymede $5.4'$ west: his two east
and one west.

On the 8th Callisto stood $10.0'$ east and he did not see it. His three dots west are Io, Europa and Ganymede at
$1.9', 3.1'$ and $4.8'$. On the 17th, five hours after sunset, he saw a third moon "emerge" $20''$ from the eastern one:
Europa and Ganymede, $3.49'$ and $3.86', 0.37'$ apart. 

The run starts the four moons on circles at Horizons's places of the first hour of 7 January and lets Jupiter's pull
carry them. Over the ten nights it stays within $0.3'$ of Horizons's offsets (its circles have no tilt, no eccentricity
and no resonance). Read with his own error, a maximum of $2'$ and $\sigma  = 2'/\sqrt{3} = 1.15'$ on each interval he
measured. $\sqrt{k}$ times that on a distance he gives as the sum of k intervals (the 13th's and the 15th's outer
moons). The eighteen dots lie within $1.45\sigma$ of the run's places, every one agreeing.

The largest gaps are on the 12th (Ganymede at $2'$ printed, $3.56'$ in the run) . The 16th (Callisto at $8'$ printed,
$9.67'$ in the run).

In the *Discorso* of 1612 he adds that on those first nights he had no instrument for the distances. He gave them "con
le semplici relazioni al diametro del corpo di Giove, prese, come diciamo, a occhio", in Jupiter's diameters by eye
$(46''$ in January 1610, at 4.27 au). The $\sigma$ kept here is the *Sidereus*'s own "one or two minutes".

How we find a period. A moon's dot passes through the same place on the same side whenever the moon returns to the same
angle from the line of sight. Counting the returns between two like configurations B apart, N of them, gives
$T = B / N$. A configuration: we time it by the moment a dot crosses a given distance. The dot moves fastest,
$2\pi{}A / \mathrm{T}$ for a moon of greatest elongation A, as it passes the planet.

So an error $\sigma_x$ in the distance makes an error $\sigma_t = \sigma_x T / (2\pi{}A)$ in the moment, and T carries
$\sqrt{2} \sigma_t / N = \sqrt{2} \sigma_x T^2 / (2\pi{}A B)$. Galileo found the periods in Rome in April 1611 and
printed them in the *Discorso* on floating bodies (Florence, 1612; *Opere* IV, pp. 63 to 64). Io "giorni naturali 1 e
ore 18 e quasi meza", Europa "giorni 3, or. 13 e un terzo incirca", Ganymede "giorni 7, ore 4 prossimamente", Callisto
"giorni 16, or. 18 prossimamente". The grain he states, half, a third and a whole hour, we read as a maximum of half the
grain $(\sigma  = 8.7, 5.8, 17.3$ and 17.3 min). The timing term with $\sigma_x = 1.15', A$ seen from 5.2034 au and
$B = 449$ days (7 January 1610 to 1 April 1611, an estimate; the dates are nowhere printed) adds 1.4, 3.6, 9.1 and 28.1
min. In quadrature: 42.50 ± 0.15 h, 85.33 ± 0.11 h, 172.00 ± 0.33 h and 402.0 ± 0.55 h.

In the *Sidereus* of 1610 he had guessed Callisto's period at "half a month".

Which period. We see the configurations from the Earth. Over the months a count runs across, and the line of sight
turns once round in Jupiter's year. 

The period between like configurations is the synodic one,
$1/T_{\mathrm{syn}} = 1/T_{\mathrm{sid}} - 1/T_J$, with NASA's sidereal periods and JPL's 11.862615 years. The synodic
periods are 42.477, 85.298, 171.993 and 402.085 h. Galileo's lie 0.16, 0.31, 0.02 and $0.15\sigma$ from them. Set beside
the sidereal periods, 42.459, 85.228, 171.709 and 400.536 h, they lie 0.28, 0.93, 0.89 and $2.66\sigma$ off: Callisto's
16 d 18 h is the synodic month to five minutes.

The sidereal month is 1 h 28 min shorter. Within $3\sigma$ the sidereal periods agree as well: his figures fit the
synodic periods better without excluding the sidereal ones. The reading as synodic rests on how he counted. 

The line of sight from the Earth turns as the Sun-Jupiter line does, plus the change in Jupiter's parallax between the
count's two ends. About −6.2° on 7 January 1610 and −10.9° on 1 April 1611 (JPL's approximate Keplerian elements of the
two planets. It is an estimate, the end date being one). The Earth's line turns 4.7° less. The period between
configurations seen from the Earth is shorter than the synodic by $(4.7\circ /360\circ) T^2/B, 0.1, 0.5, 2.1$ and 11.7
min. Callisto's falls to $401.89 h, 0.2\sigma$ from his.

The table leaves out the term, at a third of Callisto's $\sigma$. His hourly motions,
$8\circ  29', 4\circ  13', 2\circ  6'$ and $0\circ  54\frac{1}{2}'$ an hour, give 42.44, 85.38, 171.43 and 396.33 h, the
last 5.7 h off his own 16 d 18 h. For the two forms, rounding is separate. The period is the figure he counted.

Jupiter's $G M$. Kepler's third law in Newton's form for a moon on a circle of radius a in the sidereal period T, with
Jupiter's bulge. In the equatorial plane the potential is $-G M / r (1 + J2 R^2 / 2r^2)$. So the pull is
$G M / r^2 (1 + 3/2 J2 (R/r)^2)$.

$n^2 a^3 = G (M + m)(1 + 3/2 J2 (R/a)^2) + \Sigma  G m_j k_j$. Each other moon pulls
as a ring of its mass at its radius ($k_j$ its mean pull times $a^2 / G m_j$, a midpoint sum over the ring). Its pull is
inward for an inner moon and outward for an outer one.

With J2 = 14 736 × 10⁻⁶ (NASA), $R = 71 492 \mathrm{km}$ and JPL's radii and
masses. Galileo's periods, turned sidereal, weigh Jupiter at 1.2658, 1.2661, 1.2668 and
$1.2675 \times  10^{17} \mathrm{m}^3/s^2$, with $\sigma$ of 0.69, 0.26, 0.38 and 0.27 %: each within $0.24\sigma$ of
JPL's $126 686 531.9 \pm  0.42 \mathrm{km}^3/s^2 (\mathrm{JUP}365)$. Today's periods and radii give G M to the 100 km
that the printed radii allow $(3.6 \times  10^{-4}$ of G M at Io, $8 \times  10^{-5}$ at Callisto).

All four ranges hold JPL's figure. We leave out the Laplace resonance's forcing and J4, of order $10^{-4}$. Their effect
is unbounded, and Callisto's range reaches JPL's figure with $1.6 \times  10^{-6}$ of G M to spare, a margin smaller
than the unbounded terms. JPL's mean-element table prints for Io and Europa periods of 1.762732 and 3.525463 days, the
periods of the mean anomaly: the periapsis turns with the resonance. The sidereal periods are NASA's 1.769138 and
3.551181.

Left out: Marius's periods of 1614 (*Mundus Iovialis*) and Galileo's own distances of the moons. Kepler's test of the
3/2 power on Marius's figures (1621) is also unread (`docs/project/sources/TO_READ.md`). The third law here takes JPL's
radii with Galileo's periods.

### The oblate Earth: J2

Apollo 11 coasted for 2.64 hours in a parking orbit 6 562.8 km from the Earth's centre, tilted 32.52° to the equator.
Then the burn sent it to the Moon. About a sphere, that orbit's plane would stay where one set it: the pull points at
the centre. So the torque about the centre is zero and the angular momentum $h = x \times  v$ keeps its direction. The
Earth is no sphere. Its equator stands 21 km farther from the centre than its poles.

The extra mass round the equator pulls an inclined orbit toward the equator's plane. The pull acts across the orbit's
plane. So the plane does not fall to the equator: it turns about the pole, as a top's axis turns under gravity's torque.
The line where the orbit crosses the equator, the line of nodes, swings round. A centred scene of a still or turning
planet (re-opening 19) holds that field and measures the swing.

#### The potential to degree 2

Outside a body of any shape the potential obeys Laplace's equation. Its expansion in spherical harmonics about the
centre has, for a body symmetric about its axis and about its equator, only even zonal terms. Kept to degree 2
(Heiskanen and Moritz, *Physical Geodesy*, 1967, §2-9),

$$
\Phi (x) = -(G M / r) [1 - J_2 (a_E / r)^2 P_2(\sin  \phi)], P_2(s) = (3 \mathrm{s}^2 - 1)/2, \sin  \phi  = (x \cdot  k)/r,
$$

$\phi$ the geocentric latitude, k the unit vector along the pole, $a_E$ the equatorial radius to which the coefficient
refers. The IERS Conventions (2010), Table 1.1, give $J_2 = 1.0826359 \times  10^{-3}$ with a standard uncertainty of
$10^{-10}$ and $a_E = 6 378 136.6 \mathrm{m}$ with 0.1 m (zero-tide values). EGM2008's C̄₂₀ = −4.84165143790815 × 10⁻⁴
(Pavlis et al., *J. Geophys. Res.* 117, B04406, 2012) gives the tide-free
$J_2 = -\sqrt{5} \bar{C}_{20} = 1.08262982 \times  10^{-3}, 6 \times  10^{-9}$ from IERS's. The two conventions on the
permanent tide differ by six parts in a million of $J_2$, far below any effect read here. MacCullagh's formula ties the
same $J_2$ to the moments of inertia, $J_2 = (C - A)/(M a_E^2)$, which Tier 6's `InertiaTensor.oblate` holds (A6.19).

The pull is $g = -\nabla \Phi$. In the potential formulation the scene takes it with the calculus's `gradient` (A5.18),
one dual number seeded along each axis. In the force formulation it is the same gradient worked by hand. With $r = |x|$
and $s = (x \cdot  k)/r, \nabla{}r = x/r$ and $\nabla{}s = k/r - (x \cdot  k) x/r^3$. The degree-2 part,
$\Phi_2 = (G M J_2 a_E^2/(2 r^3))(3 \mathrm{s}^2 - 1)$, has

$$
\nabla \Phi_2 = -(3 G M J_2 a_E^2 / (2 r^4))(3 \mathrm{s}^2 - 1) x/r + (3 G M J_2 a_E^2 \mathrm{s} / r^3)(k/r - s x/r),
$$

and with the central part, $-\nabla (-G M/r) = -G M x/r^3$,

$$
g = -(G M / r^3) [1 + (3/2) J_2 (a_E/r)^2 (1 - 5 \mathrm{s}^2)] x - 3 G M J_2 a_E^2 (x \cdot  k) k / r^5.
$$

Both formulations give, at $(4, 3, 4.5) \times  10^6 \mathrm{m}, g = (-5.22859, -3.92144, -5.89937) m/\mathrm{s}^2$,
agreeing within ranges of 4 × 10⁻⁸ m/s²
(`test_the_oblate_pull_is_minus_the_gradient_of_the_degree_2_potential_in_both_formulations`). The hand-worked form
takes half the time (0.10 s a step against 0.22 s in the parking orbit). Under the World's sensitivity, the engine
evaluates every pull on nested dual numbers. The generic gradient differentiates the potential's whole expression again
for each axis. The presets take the pull by the calculus's `gradient`, the operator the theory names. The force
formulation stays a Scene choice, the same law in closed form.

Truncation. The next zonal terms are $J_3 = -2.53 \times  10^{-6}$ and $J_4 = -1.62 \times  10^{-6} (\mathrm{EGM}2008$,
from $\bar{C}_{30}$ and $\bar{C}_{40})$. Relative to the central pull the $J_3$ term is at most $|J_3|(a_E/r)^3$ times a
factor of order one. Here it is $2.3 \times  10^{-6}$ in the parking orbit, where $J_2$'s own share is
$(3/2) J_2 (a_E/r)^2 = 1.53 \times  10^{-3}$. The model is degree 2 (A5.46), and its comparison with the formula below
is a comparison within the model.

#### The node's turn, derived

Write the pull as the central part and a disturbance f, and resolve f along the orbit's normal ĥ $= h/|h|$: $W = f$ · ĥ.
The angular momentum changes by the torque, $\mathrm{d}h/\mathrm{d}t = x \times  f$. Its part along the node line moves
h out of its plane about the radius, and the node line $n = k \times  h$ turns. Gauss's form of Lagrange's planetary
equations (Battin, *An Introduction to the Mathematics and Methods of Astrodynamics*, 1999, §10.3) collects that turn as

$$
d\Omega /\mathrm{d}t = r \sin  u W / (h \sin  i),
$$

u the argument of latitude, the angle in the plane from the ascending node to the body, i the inclination. For the
degree-2 term, $\nabla \Phi_2$ has a radial part, at right angles to ĥ since x lies in the plane. The part
$(3 G M J_2 a_E^2 \mathrm{s}/r^4)(k - s x/r)$. With k · ĥ $= \cos  i$ and $s = \sin  i \sin  u$,

$$
W = -3 G M J_2 a_E^2 \sin  i \cos  i \sin  u / r^4,
$$

$$
d\Omega /\mathrm{d}t = -(3 G M J_2 a_E^2 \cos  i / (h r^3)) \sin^2 u.
$$

This is the instantaneous rate: it swings with $\sin^2 u$ through every orbit, and is zero at the nodes. Averaged over
one revolution of a circular orbit,

$$
r = a, h = \sqrt{G M a}, \langle \sin^2 u\rangle  = 1/2:
$$

$$
d\Omega /\mathrm{d}t = -(3/2) n J_2 (a_E / a)^2 \cos  i, n = \sqrt{G M / a^3},
$$

since $G M/(\sqrt{G M a} a^3) = n/a^2$. For an ellipse, the average of $\sin^2 u / r^3$ over the orbit, weighted by
time, gives $a_E^2/p^2$ in place of $a_E^2/a^2$, with $p = a(1 - e^2)$ (Kozai, *Astron. J.* 64, 367, 1959, eq. 8).

#### From the step map to the averaged flow

The formula is a rate of a flow, averaged over an orbit; the run is a step map, Verlet's, evaluated at discrete moments.
The passage between them has three conditions, each with its error stated.

1. The step map against the flow. Verlet's map differs from the flow by a term of order $(n h)^2$ in phase per orbit.
   The World's Richardson estimate (A5.6) bounds it. The declared range of the node's rate falls nearly as $h^2$. It
   nears the floor the short-period swing of item 2 sets (about 0.03°/day). The rate is 0.52°/day at h = 10 s,
   0.153°/day at 5 s and 0.057°/day at the preset's 2.5 s. At 2.5 s the step's turn
   $n h = 3.0 \times  10^{-3} \mathrm{rad}$, far under A5.32's 0.379.
2. The instantaneous rate against its average. The average is first-order averaging (Krylov and Bogoliubov). The true
   node equals the averaged node plus a short-period part bounded by $J_2$ times a function of the phase.

Read at two crossings of the equator, the short-period part is the same at both. The difference is at most
$(3/2) J_2 (a_E/r)^2 |\cos  i| ((22/3) e + |u|)$, with $e$ the osculating eccentricity and u the end's angle past its
node. Kozai's eq. 11 (1959) gives the node's short-period part as
$-(3/2) J_2 (a_E/p)^2 \cos  i (f - M + e \sin  f - \frac{1}{2} \sin  2u - (e/2) \sin (2\omega  + f) - (e/6) \sin (2\omega  + 3f))$.
Its e terms reach (2 + 1 + ½ + ⅙) e at each reading. `nodes.read_turn` widens the run's turn by it.
3. The first-order formula against the motion. Brouwer's second-order secular term (Brouwer, *Astron. J.* 64, 378, 1959)
   and the mean motion's own first-order change are two parts. The difference between the run's osculating a and the
   formula's mean a is a third.

The difference between its osculating i and the mean i is a fourth. Together they sum to at most $8 J_2 (a_E/p)^2$ of
the rate at any i. The module's docstring lists its terms (`oblate.TRUNCATION`), and the formula's range is that.

#### The parking orbit

For $a = 6 562.8 \mathrm{km}$ and i = 32.52°:

$$
n = 1.18753 \times  10^{-3} \mathrm{rad}/\mathrm{s}, (a_E/a)^2 = 0.94452,
$$

and dΩ/dt = −1.53586 × 10⁻⁶ rad/s = −7.603 ± 0.062 °/day, the plan's 7.60 (`docs/project/plans/mission.md`, item 9).
Over the 2.64 h from insertion to the end of the burn to the Moon, 0.84°.
[The parking orbit's node](preset:PARKING_ORBIT_NODE_DRIFT) starts a 1000 kg body at the ascending node, on the x axis.
It moves at the speed of a circle there, $v^2 = r |g(r)|$ with $J_2$'s pull at the equator. It runs to the descending
node at a step of 2.5 s. 

It reaches it after 2 642.5 s, the node turned by −7.594 ± 0.057 °/day, against the formula's
−7.603 ± 0.062. They agree, 0.009 °/day apart, within both proven ranges (a sixth of the run's). We hold no measured
rate of Apollo 11's node. So the preset carries no evidence row $(TO_{\mathrm{READ}})$. About a sphere
(`set_oblateness(0)`) the node stays where it was, to rounding (`test_a_sphere_leaves_the_node_where_it_was`).

#### A sun-synchronous orbit

The tilt may turn the node east, against a prograde orbit's westward drift, by tilting the orbit past 90°: cos i < 0.
Choose the rate equal to the mean Sun's, 360° per tropical year of 365.24219 days (Explanatory Supplement to the
Astronomical Almanac, 3rd ed., 2013), 0.98565°/day. The orbit's plane keeps one angle to the Sun all year: every pass
over a latitude comes at the same local time. For a circle 700 km above $a_E, a = 7 078.1366 \mathrm{km}$,

$$
\cos  i = -(d\Omega /\mathrm{d}t) / ((3/2) n J_2 (a_E/a)^2),
$$

and $i = 98.19\circ . [A$ sun-synchronous orbit](preset:SUN_SYNCHRONOUS_ORBIT) runs it to its descending node at 2.5 s a
step, 2 967.5 s. The node turns east at 0.9852 ± 0.0103 °/day against the formula's 0.9857 ± 0.0069, 0.0004 °/day apart
and within both proven ranges. The evidence row sets the run's rate beside the mean Sun's measured pace, 0.98565 °/day
with σ 8 × 10⁻⁹ °/day from the tropical year's printed digits. The run's range holds it, and the verdict is "agrees".
The formula's own rate is no evidence, since the formula chose the tilt to meet that pace.

### The turning Earth: a frame centred on the planet

A scene centred on its planet (re-opening 19) is inertial. Its origin is the planet's centre, z toward the north pole, x
toward the first meridian at $t = 0$. The planet turns about z at Ω = 7.292115 × 10⁻⁵ rad/s (IERS 2010, Table 1.2,
GRS80's nominal rate), its rotation angle $\theta  = \Omega  t$ from $t = 0 (A5.45)$. Its angle on a date waits for UT1
and the Earth rotation angle.

#### The change of frame, as vectors

Rodrigues's formula turns back a vector u read along axes turned by $\theta$ about k,

$$
R(a) u = \cos  a u + \sin  a (k \times  u) + (1 - \cos  a)(k \cdot  u) k, u' = R(-\theta) u.
$$

A place the planet carries, $x = R(\theta) x'$ with $x'$ fixed, moves at
$\mathrm{d}x/\mathrm{d}t = \Omega  k \times  x$, since $d/d\theta$ of $R(\theta) x'$ is $k \times  R(\theta) x'. A$ body
at x, moving at v, is read in the turning frame at $x' = R(-\theta) x$ and, by the product rule, at

$$
v' = R(-\theta) (v - \Omega  k \times  x).
$$

Differentiating once more, with dR(−θ)u/dt = R(−θ)(du/$\mathrm{d}t - \Omega  k \times  u)$, the acceleration the turning
frame reads is

$$
a' = R(-\theta) a - 2 \Omega  k \times  v' - \Omega  k \times  (\Omega  k \times  x'),
$$

the Coriolis and centrifugal terms; the frame turns steadily, so no Euler term. Each is a Vector operation, a scalar
times a vector or a cross product (`physics/rotation/planet_frame.py`). The bodies of the scene need neither term: the
scene steps them in the inertial frame. The turning frame is a reading.

#### The pad's eastward gift

Pad 39A stood at geocentric latitude $\psi  = 28.4470\circ  N$, longitude −80.6041° E (Orloff, *Apollo by the Numbers*,
NASA SP-2000-4029, Ascent table). The ground there moves at |Ω k × x| = Ω |x| sin(angle from k to
$x) = \Omega  r \cos  \psi$. The pad's distance from the centre is the ellipsoid's at that latitude: on WGS
$84 (a = 6 378 137 \mathrm{m}, 1/f = 298.257223563$, NIMA

$$
TR8350.2), r = a b / \sqrt{b^2 \cos^2 \psi  + a^2 \sin^2 \psi}, b = a(1 - f), 6 373 265.8 \mathrm{m}.
$$

Then

$$
v = 7.292115 \times  10^{-5} \times  6 373 265.8 \times  \cos  28.4470\circ  = 408.632 \mathrm{m}/\mathrm{s}
$$

eastward, the speed a rocket has before it lights an engine. [The pad's eastward speed](preset:LAUNCH_SITE_SPEED) places
the pad by `Scene.ground_place` and reads it both ways: in the inertial frame 408.6316 ± 0.0001 m/s. In the Earth's
frame at rest, with the centrifugal pull $\Omega^2 r \cos  \psi  = 0.0298 \mathrm{m}/\mathrm{s}^2$ outward from the axis
and no Coriolis pull. Orloff's liftoff row prints 1 340.7 ft/s, 408.645 m/s, its last digit's half unit
$0.015 \mathrm{m}/\mathrm{s}, \sigma  = 0.0088 \mathrm{m}/\mathrm{s}$ by printed digits (a lower bound on the true
$\sigma)$. The difference, 0.013 m/s, is $1.5\sigma$ of that lower bound: they agree. The pad's height above the
ellipsoid, about $14 m (TO_{\mathrm{READ}})$, would add 2 mm/s. The vehicle's 1.5 ft/s of rise at the row's moment adds
0.0003 m/s in quadrature.

An Earth that does not turn (`set_planet("earth", centred=True)`, turning off) gives the pad no speed: the launch needs
409 m/s more.

#### Eagle's descent orbit: half a Hohmann ellipse

At GET 101:36:14.0 Eagle, 56.4 nmi above the Moon at 5 364.9 ft/s, fired its descent engine retrograde for 30.0 s. The
change was 76.4 ft/s (23.29 m/s), and fell half an orbit to a pericynthion near 50 000 ft (Orloff; Apollo 11 Mission
Report §5.1, Table 5-II). An impulse at one apsis of a near-circular orbit makes it the far apsis of an ellipse. The
near apsis comes half an orbit later. 

That is half of Hohmann's transfer (W. Hohmann, *Die Erreichbarkeit der
Himmelskörper*, 1925). [Eagle's descent orbit](preset:EAGLES_DESCENT_ORBIT) runs it about a point-mass Moon of mean
radius 1 737.4 km, centred. The burn a force of 23.29/30 N on a 1 kg body standing for Eagle, fixed along −v at
ignition.

The burn is spread over 30 s, as recorded. The step map integrates a constant force exactly in velocity. Over the 0.027
rad the orbit turns during the burn the direction's cosine loss is $10^{-4}$ of the
$\Delta{}v, 2 \mathrm{mm}/\mathrm{s}$. 

Eagle's mass fell by about 1 % in the burn. A2.1 holds within that bound, since
the record gives the burn by its $\Delta{}v$. The run (step 2 s) reaches the far side after 3 424 s and its pericynthion
at 18.572 ± 0.013 km above the mean sphere, 10.03 nmi. An impulse's closed form, $r_2 = r_1 / (2 G M/(r_1 v_1^2) - 1)$
from the energy and the angular momentum, gives 18.557 km after $\pi  \sqrt{a^3/G M} = 3 423.3 \mathrm{s}$.

Spread over 30 s, the burn spends part of its $\Delta{}v$ before the engine sets the far apsis. The run's pericynthion
stands 15 m higher. The record's three readings, 47 400, 50 000 and 52 000 ft, give 15.24 ± 0.41 km. The heights
disagree by $8\sigma$.

Three causes stand outside the point-mass Moon. The Apollo lunar altitudes come from the landing
site's radius (near $1 735.5 \mathrm{km}$, $TO_{\mathrm{READ}}$). Where the scene takes the mean radius, the change
moves the prediction by about 2 km.

The ignition's flight-path angle, which the record does not print. And the Moon's mass concentrations, which moved
Columbia's orbit by 2.5 nmi in two days (DM.27). The time to the far apsis, 3 424 s, sits 13 s after the powered
descent's ignition at 3 411.01 s, which began before the pericynthion by design.

## Capture into orbit

A comet that falls toward the Sun from far away, a moon that orbits backward round its planet (Triton round Neptune). A
rock that circled the Earth for a year and left (2020 CD3): each asks whether one body can catch another. The answer
with two bodies alone is no. The reason is three conserved readings of the pair, derived here from Newton's law. Capture
needs a third body or a loss to heat, and the presets show each.

### Three readings of a pair, and why they stay fixed

Take the visitor's place r and velocity v relative to the primary, and $\mu  = G (M + m)$. The relative motion of two
bodies alone obeys a = −μ r/|r|³ (the reduced-mass reduction. The pair's centre moves uniformly, and the relative place
moves as one body of the reduced mass about a fixed centre of mass M + m). In a plane, a cross product of two vectors of
the plane is the third-axis component of a vector at right angles to the plane. The readings lift r and v into space
with a zero third component and take the cross product there (`simulation/orbit_readings.py`, A5.51).

The angular momentum per unit reduced mass, $h = r \times  v$. Its rate is
$\mathrm{d}h/\mathrm{d}t = v \times  v + r \times  a$. The first term is zero, and a lies along r, so the second is zero
too: h is constant. The motion stays in the plane at right angles to h.

The energy per unit reduced mass, $\epsilon  = v\cdot{}v/2 - \mu /|r|$. Its rate is
$v\cdot{}a + \mu  (r\cdot{}v)/|r|^3 = -\mu  (r\cdot{}v)/|r|^3 + \mu  (r\cdot{}v)/|r|^3 = 0$: $\epsilon$ is constant.

The eccentricity vector, $e = (v \times  h)/\mu  - r/|r|$, the Laplace–Runge–Lenz vector divided by $\mu$. Its rate
needs two pieces. First, $d(v \times  h)/\mathrm{d}t = a \times  h$, since h is constant, and with the identity
$a \times  (b \times  c) = b (a\cdot{}c) - c (a\cdot{}b)$, proved by writing both sides in components once:

$$
a \times  h = -(\mu /|r|^3) r \times  (r \times  v) = -(\mu /|r|^3) [r (r\cdot{}v) - v (r\cdot{}r)] = \mu  [v/|r| - r (r\cdot{}v)/|r|^3].
$$

Second, the rate of the unit vector r/|r| is $v/|r| - r (d|r|/\mathrm{d}t)/|r|^2$, and d|r|/dt = (r·v)/|r|
(differentiate $|r|^2 = r\cdot{}r)$. So $d(r/|r|)/\mathrm{d}t = v/|r| - r (r\cdot{}v)/|r|^3$, the bracket above. Then
de/$\mathrm{d}t = (a \times  h)/\mu  - d(r/|r|)/\mathrm{d}t = 0$: e is constant.

The orbit follows from e. Dot e with r: $(v \times  h)\cdot{}r = h\cdot (r \times  v) = h\cdot{}h$ by the cyclic rule of
the triple product, so $e\cdot{}r = |h|^2/\mu  - |r|$. With $\theta$ the angle from e to
$r, e\cdot{}r = |e| |r| \cos  \theta$, and

$$
|r| = p / (1 + |e| \cos  \theta), p = |h|^2/\mu,
$$

a conic with the primary at its focus, its near point along e, of eccentricity |e|. A circle for $|e| = 0$, an ellipse
below 1, a parabola at 1, a hyperbola above.

The eccentricity is fixed by $\epsilon$ and h. Since v is at right angles to $h, |v \times  h|^2 = |v|^2 |h|^2$, and
$(v \times  h)\cdot{}r = |h|^2$ as above, so

$$
|e|^2 = |v|^2|h|^2/\mu^2 - 2|h|^2/(\mu |r|) + 1 = 1 + (2|h|^2/\mu^2)(|v|^2/2 - \mu /|r|) = 1 + 2 \epsilon  |h|^2/\mu^2.
$$

The sign of $\epsilon$ decides whether the pair is bound. If $\epsilon  < 0$, then
$\mu /|r| = |v|^2/2 - \epsilon  \ge  -\epsilon$, so $|r| \le  \mu /|\epsilon |$ for all time: bound, |e| < 1, an ellipse
of semi-major axis $a = -\mu /(2\epsilon)$. If $\epsilon  \ge  0$, then $|e| \ge  1$ and the denominator
$1 + |e| \cos  \theta$ reaches zero at $\cos  \theta  = -1/|e|$: |r| grows without bound and the speed never falls below
$\sqrt{2\epsilon}. A$ body that arrives from far away had $|r| \to  \infty$ in the past, so
$\epsilon  = |v|^2/2 - \mu /|r| \ge  -\mu /|r| \to  0$: its $\epsilon$ is at least zero, it keeps that $\epsilon$, and
it leaves. 

The two-body problem cannot capture. A bound orbit is an ellipse from its first instant. A circle is the
single value $|e| = 0$ of a continuous family: among starting states chosen at random it has probability zero. Only
exact tuning reaches it.

In the simulation every reading is a Quantity with its range. The verdict is "bound" only where the whole range of
$\epsilon$ lies below zero, "unbound" where it lies at or above zero. The verdict is "undecided" where the range
straddles zero (A5.51). With a third body, a drag or a tide the readings are osculating. The conic the pair alone would
follow from that instant, which changes as the other forces act.

### A flyby that leaves

[A flyby cannot capture](preset:FLYBY_CANNOT_CAPTURE). The Earth, given by its G M. A 1000 kg visitor
$3 \times  10^8 \mathrm{m}$ to the left and $10^8 \mathrm{m}$ up, moving right at 2000 m/s. Velocity Verlet every 240 s.
At the start

$$
\epsilon  = 739 515 \mathrm{J}/\mathrm{kg}, h = -2 \times  10^{11} \mathrm{m}^2/s
$$

and $|e| = 1.171477$, so the visitor is on a hyperbola whose near point is $p/(1 + |e|) = 46 213 \mathrm{km}$ from the
Earth's centre and whose path turns through 2 arcsin(1/|e|) = 117.2°. At the stop, 320 000 s, 414 432 km out and
leaving:
$\epsilon  = 739 514 \pm  120 \mathrm{J}/\mathrm{kg}, |e| = 1.17148 \pm  0.0008, e = (0.94865, 0.68733) \pm  0.00037$.
Each reading holds its start within the range the World's estimate gives (A5.6). The arrow of e drawn by the sandbox's
Orbit item stands still while the visitor swings round the Earth.

### A third body takes up the energy

[A third body captures](preset:THREE_BODY_CAPTURE). The Earth and the Moon, given by their $G M$. A visitor of
$10^{20} \mathrm{kg}$, about two fifths of Vesta's mass, with the centre of mass at rest. Velocity Verlet every 600 s
for 45 days (a saved run, decision 6). We plan the meeting by time reversal: the visitor's state we chose 4000 km from
the Moon's centre, moving at 1600 m/s relative to it.

We ran the three backward 20 days at the same step. Velocity Verlet is symmetric in time. So the run forward from
where that run ended retraces it. At the start, 1 541 090 km out, the visitor's two-body energy about the Earth is
$\epsilon  = 9968.05 \mathrm{J}/\mathrm{kg}$ and $|e| = 1.01883$: unbound. The Moon's pull moves $\epsilon$ between 7683
and 85 804 J/kg over the next 18 days.

So the conic is osculating and the arrow of e turns. At day 20 the visitor passes 4000.08 km from the Moon's centre. At
day $21.67 \epsilon  = -899 015 \pm  7100 \mathrm{J}/\mathrm{kg}, |e| = 0.702 \pm  0.015$, bound, and e has swung to the
far side of the Earth; at day

$$
45 \epsilon  = -932 523 \pm  23 000 \mathrm{J}/\mathrm{kg}
$$

and $a = 213 700 \mathrm{km}$.

The energy goes to the Earth–Moon pair. Let V be the velocity of the pair's centre of mass and $u = V - v_E$, the
Earth's motion about that centre reversed, $|u| = (M_M/(M_E + M_M)) |v_M - v_E| \approx  12.4 \mathrm{m}/\mathrm{s}$. In
the frame of the three bodies' centre the kinetic energy splits exactly into the pair's relative motion,

$$
\frac{1}{2} \mu_{\mathrm{EM}} |v_M - v_E|^2 (\mu_{\mathrm{EM}} = M_E M_M/(M_E + M_M) = 7.2565 \times  10^{22} \mathrm{kg}),
$$

and the visitor's motion about the pair's centre, $\frac{1}{2} m |v - V|^2$ to order $m/M_E$. The visitor's two-body
energy about the Earth uses $v - v_E = (v - V) + u$ instead, and
$\frac{1}{2} m |v - v_E|^2 = \frac{1}{2} m |v - V|^2 + m (v - V)\cdot{}u + \frac{1}{2} m |u|^2$. So the total energy is
$m \epsilon  + \mu_{\mathrm{EM}} \epsilon_{\mathrm{EM}} - G M_M m/d - m (v - V)\cdot{}u - \frac{1}{2} m |u|^2$: the
visitor's two-body energy, the pair's, the visitor's energy of interaction with the Moon. A term from the Earth's own
motion about the pair's centre, each read from the saved run. From start to stop the visitor's share changed by
$-9.4249 \times  10^{25} \mathrm{J}$ and the pair's by $+9.6610 \times  10^{25} J (\epsilon_{\mathrm{EM}}$ from −525 510
to −524 178 J/kg).

The interaction term changed by $-1.5466 \times  10^{24} J (d$ from 1 909 720 km to 271 885 km) and the Earth's-motion
term by $-8.16 \times  10^{23} \mathrm{J}$. The four sum to $-1 \times  10^{21} \mathrm{J}$. That is the size of the
terms of order $m/M_E$ left out. At most $1.7 \times  10^{21} \mathrm{J}$ over the run, they are well inside the pair's
range of $\pm 2.1 \times  10^{24} \mathrm{J}$. The system's mechanical energy holds its start within its range
throughout.

::: figure energy-exchange
{{svg:tier5.energy_exchange}} The energy the visitor gives the Earth and the Moon, from a run of `THREE_BODY_CAPTURE`.
Each energy's change from its start, in units of $10^{25} \mathrm{J}$, against time in days, from 0 to 45. The visitor's
two-body energy about the Earth (solid) falls as the Moon's pull takes the visitor in. The Earth–Moon pair's energy
(solid) rises by nearly the same amount. Their sum (dashed) differs from zero by the change of the visitor's energy of
interaction with the Moon. It also differs by the term from the Earth's motion about the pair's centre.
:::

The label marks the meeting, 4000 km from the Moon.

A capture from far away in the three-body problem is in general temporary. Reverse every velocity after the capture and
the visitor retraces its path out. Chazy's classification of the final motions (1922) allows it. The Earth's temporary
satellites, 2020 CD3 among them (Fedorets et al. 2020), show it.

### A drag takes the energy to heat

[Capture by drag](preset:CAPTURE_BY_DRAG). The flyby's visitor, from the same start, through a medium that drags it back
by −b v with b = 0.001 kg/s (Tier 9's linear drag, A9.3). It goes round the planet Earth of `set_planet("earth")` (its
real pull toward its centre, held fixed, A5.27). The drag's power is −b v·v, at most zero, so
$d\epsilon /\mathrm{d}t = -(b/m) v\cdot{}v$. The engine adds the heat step by step, b v·v dt for each step of length dt.
The sum approaches the integral $\int  b v\cdot{}v \mathrm{d}t$ as dt shrinks, its difference from the integral falling
with the step as the integrator's own error does.

The ledger checks it against the mechanical energy lost at every step. The visitor arrives with ε = 747 720 J/kg (its
start is 318 300 km from the centre, 6371 km farther than in the flyby. The planet's centre lies below the
origin). At $t = 120 000 \mathrm{s}$, near its closest, 77 638 km out, $\epsilon  = 85 521 \mathrm{J}/\mathrm{kg}$. At
180 000 s, 102 624 km out, $\epsilon  = -669 377 \mathrm{J}/\mathrm{kg}$: bound. At the stop,

$$
600 000 \mathrm{s}, \epsilon  = -1 100 600 \mathrm{J}/\mathrm{kg},
$$

and the heat, $1.84829 \times  10^9 \pm  4.4 \times  10^4 \mathrm{J}$, equals the mechanical energy lost, 1848 J for
each of the visitor's grams. The medium fills the plane, so the orbit keeps losing energy after the capture and decays.
A medium that thins with distance, the circumplanetary gas of Pollack, Burns and Tauber (1979), leaves the captured body
on a lasting orbit. Once the gas clears.

### Left for later

Tidal circularization: a bound orbit's |e| driven toward 0 by the tide it raises, in the constant-time-lag model of Hut
(1981), with its time scale. And Triton's $|e| = 0.000016$ as the measured point. It needs a force that depends on the
place and the velocity together inside the World (a tidal force with a lag). The World's law of places alone does not
hold. We plan Triton's capture by the exchange of a binary (Agnor and Hamilton 2006) as a preset of its own. We plan the
eccentricity vector turning under the Sun's pull on the Moon's orbit (its perigee advancing once in 8.85 years) as
another.

## Force or potential: what the choice changes

Tier 2 took the force as the cause: a law gives it, and the acceleration follows. Tier 5 can also take the potential
energy as the fundamental thing, a number at each arrangement of the bodies. It derives the force from it as its
negative gradient, $F = -\nabla{}U$. We write each field of the environment one way or the other (A5.12). The choice
shows only when the metric is not Euclidean (A5.14).

### What each formulation guarantees

A force that is a gradient does no work round a closed loop. So the kinetic energy it gives is what the potential energy
loses: energy stays constant. A force along the line between two bodies has no torque about either, so angular momentum
stays constant. Noether's theorem says why the two go together in ordinary space. 

Energy stays constant because the law does not change with time. Angular momentum stays constant because space looks the
same turned any way, and momentum because it looks the same moved anywhere. Euclidean space has all three symmetries.
Its gravitation, $G m_1 m_2 / r^2$ along the line and $-\nabla$ of $-G m_1 m_2 / r$ at once, keeps all three quantities.

### In taxicab space they part

The distance $|\Delta{}x| + |\Delta{}y|$ changes when one turns the scene (a 10 m rod reads 10 m along an axis and 14.1
m on a diagonal). So taxicab space has no rotational symmetry. No law in it can keep both energy and angular momentum.

- *The potential formulation*, $U = -G M m / (|\Delta{}x| + |\Delta{}y|)$. The places of equal potential are diamonds,
  and $-\nabla{}U$ is at right angles to their sides, along (±1, ±1), off the line to the planet. Energy stays constant;
  angular momentum does not. TAXICAB_ORBIT_BY_POTENTIAL's saved run measures it: over 73 s the energy holds −1.430 J
  within its range. The angular momentum swings between 21.5 and $36.7 \mathrm{kg} \mathrm{m}^2/s$ from its start of
  25.83.
- *The force formulation*, $G M m / r^2$ along the line, r by taxi: along the line, so angular momentum stays constant,
  $25.83464 \mathrm{kg} \mathrm{m}^2/s$ at every step. But its strength depends on the direction (on a diagonal it is
  $1/(2\sqrt{2})$ of its strength on an axis at the same straight distance). So round a loop it does work. It is the
  gradient of no energy. `TAXICAB_ORBIT_BY_FORCE`'s saved 73 s run measures it: the energy reading moves from −1.430 to
  −0.481 J and the moon climbs out to 74 m.

### How the simulation shows it

The engine's environment says which laws each field promises from its formulation and the metric (A5.13). The scene
checks each law's total at every step against its total when the present stretch began (A5.16). The Environment panel's
Laws table shows *kept*, *changes, as the environment allows*, or BROKEN in red where a promised law fails. The flag
that the run and the environment disagree. Where the potential has a corner (the taxicab distance on an axis) its
gradient has no value. The engine shows the pull as undefined and refuses the step (A5.17).

The scene may also watch a law, from the Run menu or the boxes above the Laws table. Then a setting under which the
environment does not promise it, or the first step that breaks it, pops up a warning at once. The run pauses at that
step (A5.22).

### A universe where gravitation falls as $1/r^3$

Under $1/r^2 a$ body launched a little below the circular speed swings in and out on an ellipse. In
[Inverse-cube gravity: the orbit spirals in](preset:INVERSE_CUBE_SPIRAL). We launch a body at 99% of the circular speed
1 m from $a 10^{10} \mathrm{kg}$ body does not come back out. It spirals in, down to 0.723 m in 6 s, and would reach the
centre at 8.68 s, while every conservation law stays constant. Under $1/r^3$ the pull and the turning's need,
$L^2/(m r^3)$, fall alike with r, so once the balance fails, neither wins it back. No orbit near a circle is stable.

### A universe whose vector lengths are Manhattan's

Distances stay Euclid's (A1.3), and the Manhattan norm reads every vector's length, |vx| + |vy| (A1.26 bent). In
[Speeds by the Manhattan norm](preset:MANHATTAN_SPEEDS) a 1 kg body circles $a 10^{10} \mathrm{kg}$ body 1 m away at a
steady Euclidean speed of 0.81696 m/s. Its speed reads 0.81696 m/s heading north and 1.15536 m/s heading north-west, an
eighth of a turn later. Its kinetic energy $\frac{1}{2} m |v|^2$ doubles from 0.33371 J to 0.66743 J with no work done,
since the pull is at right angles to the velocity. The Laws table withdraws energy and keeps momentum and angular
momentum. Only a norm that comes from the dot product makes $\frac{1}{2} m |v|^2$ change by F · v dt. Only Euclid's is
unchanged by a rotation (Tier 1's notes, re-opening 10).

### A universe whose masses may be negative

Bend A2.2, Tier 2's rule that a mass is surely positive. So that one mass of either sign resists a push, feels a pull
and makes one (Bondi 1957). In [A negative mass chases a positive one](preset:NEGATIVE_MASS_RUNAWAY) a body of
$-10^{10} \mathrm{kg}$ and one of $+10^{10} \mathrm{kg}$ start at rest 1 m apart. The positive mass feels a push away,
$G |m| / r^2 = 0.66743 \mathrm{m}/\mathrm{s}^2$. The negative mass, its inertia negative, moves against the push on it
at the same rate, toward the positive one.

The two keep 1 m apart and reach 6.6743 m/s by 10 s. The run keeps momentum, $\Sigma  m v = 0$, and energy, the kinetic
part $\frac{1}{2} m_- v^2 + \frac{1}{2} m_+ v^2 = 0$. The negative mass falls toward a positive one at exactly the pull
there, as every mass does. So ALPHA-g's antihydrogen, (0.75 ± 0.21) g, cannot tell it from ours. It excludes
antigravity, a negative gravitational mass with positive inertia, at $8.5\sigma$.

Robert Forward proposed the pair as a spacecraft drive in 1990. With the masses unequal the pair has a total mass. The
gap between the two moves as $\ddot{d} = -G (m_+ + m_-) / d^2$. In
[Forward's negative-matter drive, its masses unequal](preset:FORWARD_DRIVE), a $-2 \times  10^{10} \mathrm{kg}$ drive
starts 1 m behind a $+10^{10} \mathrm{kg}$ craft. Both move along +x, the craft twice as fast, and the pair's centre of
mass is fixed at −1 m. By 10 s the craft is at 2.19 m/s, its limit 2.31 m/s.

A universe whose G grows bends A5.2, Dirac's large-number hypothesis made a Scene switch. [G growing](preset:GROWING_G)
runs it, and lunar laser ranging excludes it at 81σ (`docs/notes/UNIVERSES.md`).

A universe whose inertia depends on direction bends A2.21. Tier 2's law says that a push gives a body one acceleration
whatever its direction. [Inertia that depends on direction](preset:DIRECTIONAL_INERTIA) pushes three bodies with 1 N
where the inertia along y is 1.5 times that along x, and Drever's bound excludes it. Its program chooses the Verlet
integrator of A5.7, which is a choice of this tier. So the preset stands here and the Tier 2 notes link it too.

A universe of four axes bends A1.14, the number of axes of Tier 1: Gauss's law makes gravitation fall as $1 / r^3$
there, and no orbit holds. [A space of four axes](preset:FOUR_AXES_ORBITS) runs it, and the inverse square that
Eöt-Wash's balance follows down to $52 \mu{}m$ excludes it (`docs/notes/UNIVERSES.md`).

## Predictions made and tested

Newton's law earned its standing by predictions about bodies no one had yet seen do the thing predicted. We run each
here as its maker made it, from what people knew then, and set it beside what the sky did. We trace the observed figure
to its source (`simulation/datasets/predictions.py`, `docs/guides/data.md`). The decades each needs are the long runs of
A5.29 (`simulation/predictions.py`), precomputed with their seeds and re-run by slow tests. The scene in the sandbox is
a window of each, stepped by a World.

### Halley's comet returns

Halley's Synopsis of 1705 found the comets of 1531, 1607 and 1682 to share one orbit, and predicted the return "anno
scil. 1758". The periods had run 76 and 75 years by turns, and Jupiter's pull, he reckoned, would delay the comet to the
end of 1758 or the start of 1759. Clairaut worked Jupiter's and Saturn's pulls along the orbit. 

In November 1758 he announced "about 618 days more for the period that was to end in 1759 than for the former". The
perihelion "towards the middle of April", with his own margin: "so many small quantities unavoidably neglected by the
methods of approximation may very possibly make a month's difference" (Messier, Phil. Trans. 55, 1765; Pingré,
Cométographie I, 1783, p. 161). The day, 13 April 1759, is from a secondary source, Sagan and Druyan (Comet, 1985, p.
74, as cited by Wikipedia), their page unread (`docs/project/sources/TO_READ.md`).

The comet passed perihelion "on the 13th of March in the morning" (Messier), 1759 March 13.06 TDB in the fitted orbit
(Horizons, record 90000027). The morning's half day, read as a maximum, gives it a sigma of 0.29 days.

[Halley's comet returns](preset:HALLEYS_COMET_RETURNS) runs Halley's own data, those of 1705. His table's parabola for
1682 has its node in Taurus at $21\circ  16' 30''$ and inclination $17\circ  56'$. Its perihelion is in Aquarius at
$2\circ  52' 45''$, at distance 0.58328, on Sept. 4, 7 h 39 m, Julian, retrograde. It also gives his perihelion of 1607,
Oct. 16, 3 h 50 m (A Synopsis of the Astronomy of Comets, 1705, p. 7). His hours count from noon, the astronomer's day
(his Example I, p. 16). So the two fall on 1682 Sept. 14, 19 h 39 m and 1607 Oct. 26, 15 h 50 m by today's calendar and
clock, 27 352.16 days apart.

We carry his longitudes from the equinox of 1682 to J2000's by the general precession, 4.43°. Made an ellipse by his
period of 76 years, $a^3 = G M T^2 / (4\pi^2)$, $a = 17.94$ AU and $e = 0.96749$. The orbit returns under the Sun alone
on 1758 Sep 16.27, 0.46 days after Kepler's 1758 Sep 15.82, within the half-step estimate of 0.46 days. With Jupiter and
Saturn it returns 1757 Sep 26.62, with every planet 1757 Sep 15.76, 366 days before the Sun alone. A period taken as the
mean of past revolutions already holds the planets' pulls.

An ellipse given it and then pulled counts them twice. The set stays in the evidence, labelled as the double count. The
osculating orbit is another ellipse (77.45 years at the 1682 perihelion, $a = 18.169$ AU, in the fitted orbit). Clairaut
avoided the double count by working the planets over the revolution from 1607 to 1682 as well.

As an integration
(A5.31), the engine picks the osculating semi-major axis at Halley's 1682 perihelion. It picks it so that the run
backward among the planets meets his 1607 perihelion within 0.01 days. The same state runs forward. With Jupiter and
Saturn, Clairaut's planets, $a = 18.1447$ AU and the comet returns on 1758 Dec 30.69 ± 0.0002 (the range the half-step
estimate, A5.29). It is 72.4 days before the observed 1759 Mar 13.06 and 103.3 days before Clairaut's 13 April.

Its revolution runs 512.7 days longer than the one before, against Clairaut's 618 and the comet's 585.0. The inner
planets move it 0.2 days later, and Uranus and Neptune, unknown in 1759, 7.4 days earlier. With every planet
$a = 18.1464$ AU and the return falls on 1758 Dec 23.47 ± 0.0002, 79.6 days early. Under the Sun alone the shoot gives
$a = 17.7660$ AU and the run forward returns within $10^{-6}$ days of 27 352.16 days after 1682, the check. Each shoot
takes up its own step's error.

So the returns at h and h/2 differ by 0.0006 days. The days left lie in Halley's elements of 1682, of which the shoot
fits one. The trace shows where (A5.31; `halley_trace`, Jupiter and Saturn at h). 

The other four each take the fitted orbit's value (SAO/1682), and each is shot again. Each moves the return by −0.4 days
(q, his error +0.00066 AU), +7.0 (the inclination, −0.198°), +7.6 (the node, +0.137°) and +59.6 (the argument of
perihelion, −0.826°). All four together, +74.2 days, to 1759 Mar 14.87, 1.81 days after the comet, with the shot a
raised from 18.1441 to 18.1654 AU. From the fitted orbit of 1682 the same law with every planet runs back to 1607 Oct
26.07. That is 1.47 days before the 1607 perihelion of the orbit fitted to that apparition (SAO/1607, 1607 Oct 27.54),
and forward to 2.65 days of 1759.

Halley printed no uncertainty for his elements. His errors of 1607 against SAO/1607 (q +0.0032 AU, inclination +0.061°,
node +2.05°, argument +0.53°), a sample that knows nothing of 1682 or 1759. Each added to his 1682 element moves the
return by +1.8, +2.1, −126.0 and +38.8 days. In quadrature, a standard uncertainty of 131.9 days, an estimate and likely
too large, the observations of 1607 being coarser. In standard uncertainties (A0.40), each difference over the two
sigmas in quadrature. 

Clairaut's 13 April, 30.94 days after the comet, lies 1.03 sigma out with his month as a standard
uncertainty. Read as a maximum, it is 1.79 (17.3 days), and agrees. The run with Jupiter and Saturn lies 0.55 sigma out,
with every planet 0.60, and agrees. A sigma of 131.9 days makes this a weak test: any return within 396 days of the
comet, 3 sigma, would agree.

So the verdict says Halley's data and the law do not contradict the comet. The trace above shows where the 72.4 days
come from. The runs under the Sun alone, from the 76-year ellipse and from the fitted orbit stay undecided. A reviewer's
trial of an earlier round gave 1758 Dec 21.18. Its script did not reach the branch.

But its first guesses of a, run forward unshot with every planet and Halley's hours counted from midnight as they then
were, give Dec 21.84. That is 0.66 days from it, a difference not explained and left open, while Jupiter and Saturn
alone return 7.4 days later. Halley's longitudes left in the equinox of 1682, 4.43° from J2000's, would move the return
200 days, to 1759 Jul 18.62 (a trial). The angles matter far more than the dates. 

As a comparison labelled hindsight,
the fitted orbit (which already knows the 1759 return) returns under the Sun alone on 1760 Feb 26.62. With Jupiter and
Saturn 1759 Mar 23.64, with every planet Mar 10.41, 2.65 days before the comet. Each range, 0.12 days, an estimate
(A5.29). Its header says the epoch, 2335640.5, may be 2335641.0, half a day. The comet placed on the printed ellipse at
either moment returns on Mar 10.41 or Mar 10.36, 0.054 days apart, inside the estimate.

Horizons prints no uncertainty for the fitted orbit. So the verdict on each of these runs is undecided and the
separations are the result. What remains of the 2.65 days lies outside the law as run. The uncertainty of the fitted
orbit and the push of the gas the comet sheds near the Sun (`docs/project/sources/TO_READ.md`).

### Uranus wanders, and Neptune is found

William Herschel found Uranus in 1781, and astronomers then found it in older catalogues, logged as a star. Flamsteed
saw it on 23 December 1690, Bradley, Mayer and Lemonnier between 1750 and 1771, nineteen sightings in all (Le Verrier,
Comptes rendus 23, 1846, pp. 429 and 431). Alexis Bouvard's tables of 1821 could not fit those old places and the new
ones together. So he set the old aside and fitted the new.

Within a few years the planet strayed from his tables nearly as far as from the old places (Adams's account of Bouvard,
Monthly Notices 7, 1846, p. 149). George Airy, the Astronomer Royal, wrote to Eugène Bouvard in October 1837 that the
errors of longitude were "increasing with fearful rapidity". He added: "If it be the effect of any unseen body, it will
be nearly impossible ever to find out its place." From the reduced observations of 1833 to 1836 he showed in February
1838 that the tables also put Uranus too near the Sun. His words were "the tabular radius vector of Uranus was
considerably too small" (Airy, Memoirs of the RAS 16, 1847, pp. 390 to 391).

Two mathematicians took up the inverse problem: given the stray, find the planet that makes it. John Couch Adams, at
Cambridge, resolved on it in July 1841 and in 1843 tried a planet on a circle at twice Uranus's distance (Monthly
Notices 7, p. 149). In September 1845 he gave Challis his planet's mass, orbit and place. On one of the last days of
October he left the elements at Greenwich for Airy. Mean distance 38.4, "assumed nearly in accordance with Bode's law",
mean motion $1\circ 30'.9$ in 365.25 days, mean longitude $323\circ 34'$ on 1 October 1845, perihelion $315\circ 55'$,
eccentricity 0.1610, mass 0.0001656 of the Sun's (Airy, p. 395). Airy answered on 5 November with a question: did the
planet also explain the error of the radius vector?

He called it the experimentum crucis, and no answer came (pp. 396 to 397). Urbain Le Verrier, at Paris, published the
perturbations of Uranus by Jupiter and Saturn on 10 November 1845. On 1 June 1846 a planet at twice Uranus's distance,
in the ecliptic, at a longitude of about 325° for 1 January 1847, an error of 10° "not probable". Airy found it the
same, to one degree, as Adams's (Airy, p. 398). On 9 July Airy asked Challis to search a zone centred at 325°, 15° of
longitude either way. Challis began on 29 July (Monthly Notices 7, p. 145).

On 31 August 1846 Le Verrier gave the planet in full. His words, with the longitudes "comptées à partir de l'équinoxe du
1er janvier 1847", the distances in the Earth's, the Sun's mass unity (Comptes rendus 23, p. 432):

| Demi-grand axe de l'orbite | 36,154 |
|---|---|
| Durée de la révolution sidérale | 217ans,387 |
| Excentricité | 0,107.61 |
| Longitude du périhélie | $284\circ  45'$ |
| Longitude moyenne au 1er janvier 1847 | 318.47 |
| Masse | 1/9300 |

and the place they give for 1 January 1847: "Longitude héliocentrique vraie $326\circ 32'$, Distance au Soleil 33,06".
He bounded the semi-major axis between 35.04 and 37.90, the mass between 1/14 500 and 1/4 700. He asked the search to
start at $326\circ 32'$ and spread from 321° to 335° (pp. 434 to 436). Johann Galle found the planet at Berlin on 23
September. 

Le Verrier reduced its place to $326\circ 52'$ heliocentric and wrote the difference from his own, carried to
1 January, $0\circ 52' (p. 659)$. Challis, comparing his sweeps after the news, found the planet among his stars of 4
and 12 August: "if he had compared all the observations of July 30 and August 12, the planet would then have been
detected" (Monthly Notices 7, p. 148). Adams, in September 1846, had sent Airy a second solution at a distance a
thirtieth less. Its $a/a' = 0.515$: mean longitude $323\circ 2'$ on 6 October 1846, perihelion $299\circ 11'$,
eccentricity 0.120615, mass 0.00015003 (Adams, *An explanation of the observed irregularities in the motion of Uranus*,
1846, art. 48).

Others disputed the priority at once. The dispute carried, in the words of the Royal Astronomical Society's Council,
"the necessity of deciding national rights". Adams wrote that his dates were given "not with the intention of
interfering with his just claims to the honours of the discovery; for there is no doubt that his researches were first
published to the world, and led to the actual discovery of the planet by Dr. Galle" (art. 5). The Council, reporting to
the Society's annual meeting of 1847, found "no one disputed fact", only differences on "the construction of the facts",
and gave no medal that year (Memoirs of the RAS 16, pp. 530 to 531).

[Uranus wanders and Neptune turns up](preset:UNSEEN_PLANET_FOUND). It runs Uranus from 1781 Jan 1.0 under the planets of
DE441, the four inner planets folded into the Sun. It sets it beside DE441's Uranus every 100 days, a stand-in for the
observations. With Neptune and nothing fitted it keeps to that sky to 0.05 arcseconds rms: the model closes. 

Without Neptune, an orbit fitted to the places through 1820 (Bouvard's way) strays by 158 arcseconds by 1845 and 175 by
September 1846. An orbit fitted to every place through 1845 leaves 5.0 arcseconds rms, in a wave no orbit under the
known planets removes. The inverse problem adds a planet on a circle of a radius chosen beforehand and fits its G M and
starting longitude with Uranus's start. By Gauss-Newton (`predictions.least_squares`).

A circle of 30 AU leaves 0.496 arcseconds rms. It weighs the planet at $6.38 \times  10^{15} \mathrm{m}^3/s^2$ against
Neptune's $6.84 \times  10^{15}$, and puts it on 1 January 1847 at 328.63°, 1.23° from Galle's carried place. With 33
AU, the figures are 0.51 arcseconds and 6.2° behind. Le Verrier's 36.154 AU, 0.52 arcseconds and 12.5° behind; 38.4 AU
fits no better than 0.97 arcseconds, on the far side of the sky. The residuals fix the planet's pull at the conjunction
of 1821 far better than its distance.

We count longitudes from the mean equinox of the date, as Le Verrier counted them. The J2000
longitude plus the IAU 2006 general precession, $p_A = 5028.796195'' t + 1.1054348'' t^2, t$ in Julian centuries from
J2000, −2.1365° at 1847 (Capitaine, Wallace and Chapront 2003). DE441's Neptune so reduced lies 5.6 arcminutes from Le
Verrier's reduction of Galle's place. That is the distance he set the sighting at: on the line from DE441's Earth at his
33.06 AU it lies 0.4 arcminutes from his figure.

[Le Verrier's planet, run as printed](preset:LE_VERRIERS_PLANET) works his elements by Kepler's equation. The mean
anomaly $M = L - \varpi  = 34.033\circ, E - e \sin  E = M$ gives
$E = 37.813\circ, \tan (\nu /2) = \sqrt{(1 + e)/(1 - e)} \tan (E/2)$ gives ν = 41.772°. The true longitude ν + ϖ =
326.522° is his $326\circ 32'$ within a minute of arc; $r = a (1 - e \cos  E) = 33.080$ AU beside his 33.06, and
$a^1.5 = 217.387$ years is his period. His planet then enters a long run from 1690 Jan 1.0 (`simulation/neptune.py`,
A5.29). The engine carries it back on its ellipse and set about the centre of mass of the Sun, Jupiter, Saturn and
Uranus. Set about the Sun alone it would take on the Sun's swing of 13 m/s about that centre and drift 1.25° from its
ellipse by 1847.

With his planet held as printed and Uranus's start fitted to DE441's Uranus every 100 days from 1690 to 1845. Uranus
lies 9.82 arcseconds rms (13.87 in longitude), against 16.88 (23.87, the worst 73.7) under Jupiter and Saturn alone and
0.104 under Neptune itself. His planet takes up two thirds of the stray in the sum of squares. His own table against the
observations of 1781 to 1845 leaves 1.76 arcseconds rms (p. 437); his fit weighed observations with errors of their own.

This run holds his planet fixed beside a sky without error. At Galle's moment, 1846 Sep 23.46, his ellipse puts the
planet at 325.982° from the equinox of the date, 0.885° behind the 326.867° he reduced from Galle's sighting. Galle saw
a direction from the Earth.

Le Verrier set the planet on it at his own distance, 33.06 AU. That reduction, redone from DE441's Earth and Neptune,
gives $326.860\circ, 0.4'$ from his figure (`neptune.reduced_place`). His planet stands at 33.06 AU then. So the 0.885°
is a separation on the sky. DE441's Neptune, on the same line at 30.01 AU, lies at 326.959°, 0.978° ahead of his planet.

The long run puts it on 1 January 1847 at 326.556°.

[Adams's planet, run as printed](preset:ADAMS_PLANET) does the same for Adams's two solutions. We read his longitudes
from the equinox of the date, as his memoir counts them (an assumption for the paper of 1845, which prints no equinox).
At Galle's moment the planet of October 1845 stands at 328.703°, 1.836° ahead of Galle's place, the planet of September
1846 at 329.427°, 2.560° ahead. 

On 4 August 1846, when Challis wrote the planet down unknowing, the elements of 1845 put
it at 328.410°, 1.76° from the $326\circ 39'$ Adams later worked from Challis's places. Run back to 1690 they leave
Uranus 14.81 and 12.17 arcseconds rms. No source prints an uncertainty for Galle's place or for any predicted element.
So every verdict is undecided (A0.40) and the separations are the result.

[The inverse problem: where, and how far](preset:NEPTUNE_INVERSE_PROBLEM) frees the eccentricity and the perihelion. At
Le Verrier's axis, 36.154 AU, the engine fits ten numbers from a grid of 24 first guesses (mean longitudes every 30°,
each with $e = 0$ and $e = 0.1)$. All 24 finish, four reach the same least, 0.500 arcseconds rms with $e = 0.209$. 

The rest stop in other valleys of the sum of squares at 0.96 to 55 arcseconds. From the best first guess the fits at 30,
33 and 38.4 AU leave 0.420, 0.453 and 0.533 arcseconds. Twelve further first guesses at each of those axes find no lower
least (`neptune.axis_check`): the stray hardly tells the distances apart. It fixes the place at the conjunction of 1821
Sep 28: on 1822 Jan 1 the four fits lie at 272.79°, 274.53°, 275.72° and 276.37°, beside Neptune's 272.82°, a spread of
3.6°.

Each distance then carries its own mean motion, $n = 360\circ /a^1.5 a$ year, and by Galle's moment the fits lie at
327.10°, 321.96°, 318.78° and 317.25°, spread over 9.9°. The 38.4 AU fit starts 3.6° ahead of the 30 AU fit in 1822 and
ends 9.9° behind it, a change of 13.4°. Kepler's 16.8° between circles of 30 and 38.4 AU over the 24.73 years, less 3.3°
taken up by the two fits' eccentricities, 0.26 and 0.012. Refitted at a step of 2.5 days from their own parameters, the
four fits move by less than 0.002 arcseconds rms and 0.03° in place. 

So the step does not decide these figures (A5.29).
At 30 AU the fit finds Neptune: $e = 0.012$, its G M 0.30 % below Neptune's, its place 0.24° from Galle's reduced place
and 0.15° from DE441's Neptune. The circle of 36.154 AU of `UNSEEN_PLANET_FOUND` misses by 12.5° for the same reason,
worked in its explainer. It is 0.48° ahead at the conjunction, then 1.656° a year against Neptune's 2.175° for 25.26
years.

The eccentric fit at Le Verrier's axis misses by 8.1°, where his own elements at that axis missed by 0.9°. His fit
differed from this one in three ways. His observations had errors of their own, and the old sightings with errors up to
20 arcseconds among them. He had nineteen sightings before 1781, where this sky has a place every 100 days. And he
weighed them as he chose. These runs do not separate the three, and the share of each in his smaller miss is open.

### Cavendish weighs the Earth

The fall of a stone measures the product G M of the Earth. M alone needs a second pull, and Cavendish's torsion balance
gave it (*Cavendish's experiment, in full*, above). The ratio of the two pulls is the measurement,

$$
a / g = (M_w / d^2) / (M_E / R^2),
$$

and G cancels from it. [Cavendish weighs the Earth](preset:CAVENDISH_WEIGHS_THE_EARTH) draws a ball toward his leaden
weight of 2 439 000 grains, 158.04 kg, 8.85 inches, 0.22479 m, away at
$G M_w / d^2 = 2.0875 \times  10^{-7} \mathrm{m}/\mathrm{s}^2, 1.5064 \mathrm{mm}$ in 120 s. Newton's law with today's G
M (IERS 2010), G (CODATA 2018) and the GRS80 ellipsoid's volume, (4/3) π a² b (Moritz 2000), gives the mean density
5.51341 times water. That agrees with the mean of his 23 runs on the stiffer wire, 5.4835 ± 0.040, at $0.75 \sigma$. It
agrees with all 29 at $0.81 \sigma$ as his averaging took them, and at $1.60 \sigma$ as printed.

### Mercury's perihelion, the first hint

Mercury's perihelion advances 5599.74 ± 0.41 arcseconds a century from the moving equinox. The equinox's own motion, the
general precession, accounts for 5025.645 ± 0.50 of it (Clemence 1947, as reprinted by Berche and Medina 2024). Under
the Sun alone Kepler's ellipse is closed and the advance is zero. 

So every arcsecond the law gives comes from the planets.
[Mercury's perihelion, the first hint](preset:MERCURYS_PERIHELION). It reads it from long runs of a century from 1850.
Each sampling Mercury's osculating ellipse every five days, $\varpi  = \Omega  + \omega$ from the Laplace-Runge-Lenz
vector $e = u \times  h / \mu  - d / |d|$, in the fixed ecliptic of J2000, and fitting a line.

Verlet's own error turns
the perihelion backward, −3083.9 arcseconds a century under the Sun alone at a sixteenth of a day. At an eighth of a day
the error is a quarter of its value. The engine subtracts it from every run with a planet.

The planets give Venus 276.27, the Earth and Moon 90.18, Mars 2.467, Jupiter 153.55, Saturn 7.523, Uranus 0.136, Neptune
0.065. Together 530.12 ± 0.29 (the range an estimate, A5.29), beside Clemence's sum of 531.5. The observations less the
precession leave 574.095 ± 0.65, the two standard uncertainties combined in quadrature, $\sqrt{0.41^2 + 0.50^2}$. The
planets' 530.12, its range the long runs' estimated truncation, lies $68 \sigma$ below: it disagrees. The 43.97
arcseconds a century left over (Clemence's 42.56, from his planetary figures) are the first hint that the law itself
fails.

The trigger to Tier 15b, gravitation as geometry, whose 43.03 (Clemence's figure) closes them. Whether Clemence's ± are
standard or probable errors we still need to read on his page (`docs/project/sources/TO_READ.md`). Read as standard, the
verdict is the same at any reading.

### The precession of the equinoxes: left for a later tier

It is Newton's, and this tier's engine cannot run it. The precession of the equinoxes is the slow turning of the Earth's
axis under the Sun's and the Moon's torque on its equatorial bulge. What it needs is the Earth as a spinning rigid body
made of point masses. These are a sphere's worth at its centre and an equatorial ring of point masses standing for the
bulge.

Its axis makes 23.4° with the ecliptic. The Sun and the Moon as point masses pulling each mass of the ring by
A5.3. And the turning of that rigid body under the torque those pulls make, its spin carried by Tier 6's rigid-body
stepper.

None of it is a scene on this tier: a World's bodies are points, and a planet is a sphere (A5.27). The figures to set
beside it, Hipparchus's and the modern 50.3 arcseconds a year, stay in the catalogue
(`docs/project/plans/archive/scenarios.md`) until that tier exists. The tides, worked from the same pulls, are in *The
tides* above.

## The simulation

The integrator is the scene's choice before a run (A5.7): `set_integrator("explicit euler")`, the default,
`"symplectic euler"` or `"velocity verlet"`. In the sandbox, the scene toolbar's *Forward Euler*, *Symplectic Euler* or
*Velocity Verlet*. Every body with a mass is then stepped by the engine's World, all together. Under a uniform field and
named forces alone, the calculator still follows each body in closed form. The engine checks every step as before: a
ball falling 100 s under Verlet passes every check.

Gravitation between bodies is the scene's choice before a run too (A5.8): `set_gravitation(True)`, or the toolbar's
gravitation between bodies. Every body with a mass then pulls every other, beside the scene's field and its named
forces. Each pull is a force on the body (`Scene.pulls`), drawn dashed in the views and listed in the Inspector, and the
net force includes them.

No calculator under gravitation (A5.9). Bodies pulling one another have no closed-form motion the scene can follow. So
the engine checks them against no calculator: their calculator columns read "none", their events stay undetermined.
Their ranges are the World's: the truncation estimated, the inputs' ranges and the rounding proven (A5.6, A5.23 to
A5.25). The acceleration read for such a body is the one the World's next step applies, from the bodies' nominal places.
A copy of the scene, made to run ahead and close an event's window, carries its own World.

The engine checks the system instead (A5.10). `readings.system(scene)` gives the bodies with a mass as one system. Their
total momentum and their mechanical energy now, each beside its start and whether it stays within its range. 

The run's own nominal energy beside its start, for when the ranges are too wide to decide. `readings.system_history`
gives the energies at every recorded step for the Energy graph. In the sandbox the system's line sits beneath the clock
in the Readings, and under gravitation the Energy tab reads the system. The Error tab says why it has no error to show.

The presets (`simulation/presets/tier5.py`, and `simulation/presets/tier5_surface.py` for the fourteenth) use the
Scene's public calls alone. Each has an explainer whose numbers come from a run of it:

1. [Verlet keeps the ball's energy](preset:VERLET_ENERGY_KEPT): Tier 3's trigger answered
2. [Symplectic Euler drops a ball](preset:SYMPLECTIC_FALL)
3. [A satellite under velocity Verlet](preset:SATELLITE_VERLET): the spec's first scenario
4. [A satellite under symplectic Euler](preset:SATELLITE_SYMPLECTIC)
5. [A satellite under forward Euler](preset:SATELLITE_EULER): the spec's second, the known-bad baseline
6. [Mercury's ellipse](preset:MERCURY_ELLIPSE)
7. [Escape speed](preset:ESCAPE_SPEED)
8. [Binary stars](preset:BINARY_STARS)
9. [The Earth and the Moon](preset:EARTH_AND_MOON)
10. [Three bodies on a figure eight](preset:FIGURE_EIGHT): the spec's third, many bodies with no closed form
11. [A fall from the Moon's distance](preset:FALL_FROM_THE_MOONS_DISTANCE)
12. [Two balls pull as they fall](preset:BALLS_PULL_AS_THEY_FALL)
13. [An orbit-raising burn](preset:ORBIT_RAISING_BURN)
14. [A circular orbit in Euclidean space](preset:EUCLIDEAN_ORBIT): the environment's control case
15. [A taxicab orbit, its force a potential's gradient](preset:TAXICAB_ORBIT_BY_POTENTIAL): energy kept, angular
    momentum not
16. [A taxicab orbit, its force a law](preset:TAXICAB_ORBIT_BY_FORCE): angular momentum kept, energy not
17. [A field acts on its members alone](preset:FIELD_WITH_MEMBERS)
18. [The field turned off mid-flight](preset:FIELD_TURNED_OFF): the laws checked from the moment the environment changed
19. [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON): the uniform field beside the Newton's law it
    stands in for
20. [A circular orbit in components](preset:ORBIT_IN_COMPONENTS). The place, velocity and acceleration of a circular
    orbit turning together, with $x(t)$ and $y(t)$ beside the path
21. [The two bulges](preset:TIDAL_FIELD_ROUND_THE_EARTH): the tidal field as the motion of a ring of drops
    (`simulation/presets/tier5_tides.py`, as are the next four)
22. [Spring and neap tides](preset:SPRING_AND_NEAP_TIDES): Newton's equilibrium tide over a synodic month, beside NOAA's
    gauges
23. [Newton's Sun and Moon](preset:NEWTONS_SUN_TO_MOON): his 4.4815 to 1 from Sturmy's Bristol tides beside the modern
    2.18
24. [Tides under an inverse cube](preset:TIDES_IN_AN_INVERSE_CUBE_UNIVERSE): A5.3 bent, the Sun's tide gone
25. [The Moon at half the distance](preset:TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE): eight times the tide

### Newton's world: the scenes of Kepler's time and after

Each of these presets sets the figures of its time and of ours beside the law of the universe the scene runs in
(`simulation/presets/tier5_newton.py`). The data are in `simulation/datasets/third_law.py` and `moons.py`, each figure
with its source and uncertainty (`docs/guides/data.md`).

- [Kepler's Mars: the ellipse against the equant](preset:MARS_ELLIPSE_AND_EQUANT). Tycho's twelve oppositions of Mars,
  as Kepler tabled them in the Astronomia nova, scatter $3.24'$ about the ellipse. Tycho's solar theory puts them there,
  in a sine. Ptolemy's equant lies $1.5'$ to $8.6'$ off the ellipse at the twelve. It agrees with each alone, and their
  pattern rejects it (11.9 standard errors with the solar error out). Newton's law run from 1580 keeps the ellipse to
  $0.2'$.
- [Kepler's third law, the six planets](preset:KEPLER_THIRD_LAW). The six planets circle the Sun from JPL's elements.
  Kepler's 1619 periods (Harmonices mundi, Book V) keep $T \propto  a^{3/2}$ to 0.32%, while JPL's show Jupiter's own
  mass in the law at 22.8 standard deviations.
- [The third law of an inverse-cube universe](preset:THIRD_LAW_INVERSE_CUBE). Under a pull falling as $1 / r^3$ two
  moons' periods grow as the square of their distance. It is a fourth power law that Kepler's table rejects by hundreds
  of standard deviations.
- [Jupiter's moons keep the third law](preset:GALILEAN_MOONS). The four observers of Newton's table found Io, Europa and
  Ganymede where the third law puts them from their periods. Within six tenths of a standard deviation. The moons weigh
  Jupiter at 1/1047 of the Sun, where Newton, from Pound's $8' 16''$, found 1/1067.
- [Rømer times light by Io's eclipses](preset:ROEMER_LIGHT_TIME). From August to 9 November 1676 the Earth drew 1.0 to
  1.3 au farther from Jupiter. That is 8.4 to 10.9 minutes of light at today's c, around the 10 minutes Rømer predicted
  and saw. His 22 minutes across the Earth's orbit is 16.63 today.
- [Why the turning Earth flattens](preset:EARTH_FLATTENED). A body skimming the equator reads the centrifugal ratio
  $m = 1/288.9$ from its period. Clairaut's $f = (3 J2 + m)/2$ gives the measured 1/298.26 where Huygens's Earth,
  all pull from the centre, gives 1/578 and Newton's uniform Earth 1/231.

Four thought experiments (`simulation/presets/tier5_thought.py`), each explained from its run:

20. [Newton's cannon](preset:NEWTONS_CANNON): shots fired level from a mountain 100 km high at 3, 6, 7.9 and 11.2 km/s
    land, land farther, circle and leave
21. [A Trojan asteroid](preset:TROJAN_ASTEROID): Lagrange's equilateral triangle, kept for a Jupiter year; an asteroid
    set 90° ahead drifts
22. [A gravitational slingshot](preset:GRAVITATIONAL_SLINGSHOT): a probe gains 18.7 km/s from a moving planet, its speed
    in the planet's frame kept
23. [The Moon's path round the Sun](preset:MOON_AROUND_THE_SUN). The Sun pulls the Moon 2.19 times as hard as the Earth,
    and the path never loops

### Every scenario, and the preset that shows it

| Scenario | Where it comes from | Preset |
|---|---|---|
| A long fall's energy kept by an integrator exact under a constant force | Tier 3's trigger; A5.5 | `VERLET_ENERGY_KEPT` |
| Symplectic Euler's error under a constant force, declared | A5.5, A5.6 | `SYMPLECTIC_FALL` |
| A circular orbit kept for several turns | the spec's first Tier 5 scenario | `SATELLITE_VERLET` |
| Energy oscillating without drift | the spec's second | `SATELLITE_SYMPLECTIC` |
| Forward Euler spiralling outward, energy gained every turn | the spec's second | `SATELLITE_EULER` |
| An ellipse: Kepler's first, second and third laws | two-body closed form | `MERCURY_ELLIPSE` |
| Escape, and a bound climb that turns back | energy | `ESCAPE_SPEED` |
| Two comparable masses circling their centre | two-body problem | `BINARY_STARS`, `EARTH_AND_MOON` |
| The centre of mass drifting steadily | A4.3 with gravitation | `EARTH_AND_MOON` |
| Three bodies, no closed form | the spec's third | `FIGURE_EIGHT` |
| A radial fall, slow and then fast | degenerate ellipse | `FALL_FROM_THE_MOONS_DISTANCE` |
| Gravitation between ordinary bodies on the Earth's real pull | A5.3 with A5.27 | `BALLS_PULL_AS_THEY_FALL` |
| A named force under gravitation: thrust changes an orbit | Tier 2's forces with A5.3 | `ORBIT_RAISING_BURN` |
| The uniform field as Newton's law to first order in h / R | A5.21 | `UNIFORM_FIELD_FROM_NEWTON` |
| Falling and orbiting as one motion: a shot lands, circles or escapes by its speed | a thought experiment: Newton's cannon | `NEWTONS_CANNON` |
| A special solution of three bodies: the equilateral triangle turns rigidly | a thought experiment: Lagrange's L4 | `TROJAN_ASTEROID` |
| One body's energy changes while the system's is kept | a thought experiment: the slingshot | `GRAVITATIONAL_SLINGSHOT` |
| A path round the Sun that never loops, since the Sun pulls harder than the Earth | a thought experiment: the Moon | `MOON_AROUND_THE_SUN` |
| Under $1/r^3$ no orbit near a circle is stable | an alternate universe: inverse-cube gravity | `INVERSE_CUBE_SPIRAL` |
| Kepler's third law against Kepler's and Boulliau's distances; Cavendish's density against G and G M | measured data, A0.40 | this lesson's Measured data |
| Halley's comet returns: Newton's law with the planets against the Sun alone, beside 1759 | A5.29's long runs from Halley's own 1682 orbit (1705), the fitted orbit as hindsight | `HALLEYS_COMET_RETURNS` |
| Uranus wanders, and an unseen planet is fitted to its strays: Neptune found | the inverse problem on A5.29's long runs | `UNSEEN_PLANET_FOUND` |
| Le Verrier's planet run as he printed it, from 1690 with Uranus, beside Galle's place | his elements on Kepler's ellipse; A5.29's long runs | `LE_VERRIERS_PLANET` |
| Adams's planets of October 1845 and September 1846, run as printed | his elements on Kepler's ellipse; A5.29's long runs | `ADAMS_PLANET` |
| The inverse problem from a grid of 24 first guesses: the place fixed, the distance open | A5.29's long runs; Kepler's third law | `NEPTUNE_INVERSE_PROBLEM` |
| Cavendish weighs the Earth: a leaden weight's pull beside the Earth's | A5.3 between ordinary masses | `CAVENDISH_WEIGHS_THE_EARTH` |
| Mercury's perihelion: the planets' advance beside the observed, 44 arcseconds a century left over | A5.29's long runs; the trigger to Tier 15b | `MERCURYS_PERIHELION` |
| Two bulges: the Moon's pull at a point less its pull at the centre | A5.41 | `TIDAL_FIELD_ROUND_THE_EARTH` |
| Spring and neap tides; the equilibrium range beside measured ranges | A5.42 | `SPRING_AND_NEAP_TIDES` |
| Newton's estimate of the Moon's force, from Sturmy's tides | A5.42; Principia III, Props. 36–37 | `NEWTONS_SUN_TO_MOON` |
| Tides in a universe whose pull falls as $1 / r^3$ | A5.3 bent, A5.41 | `TIDES_IN_AN_INVERSE_CUBE_UNIVERSE` |
| The tide's $1 / d^3$ | A5.42 | `TIDES_WITH_THE_MOON_AT_HALF_THE_DISTANCE` |
| A negative and a positive mass of $10^{10} \mathrm{kg}, 1 \mathrm{m}$ apart, run away together at $0.667 \mathrm{m}/\mathrm{s}^2$, momentum and energy kept | an alternate universe: A2.2 bent; Bondi 1957 | `NEGATIVE_MASS_RUNAWAY` |

## Assumptions

Every assumption is stated in code, with the code that enforces it, which cites it back by id, and the tests that check
it. The registries in `physics/assumptions/tier5.py` and `simulation/assumptions.py` (`TIER5_ASSUMPTIONS`) are
authoritative. A5.1 is the spec's Foundational Assumptions Registry entry that first holds here. The assumptions of
Tiers 0 to 4 all still hold.

| Id | Title | Statement | Enforced by |
|---|---|---|---|
| A5.1 | Forces act instantly at a distance | A body's gravitational pull on another depends on where the other is at the same moment, however far apart they are: the force has no speed and no delay. | `tier5_gravitation.gravity.acceleration`, `tier5_gravitation.integrators.mutual_gravitation` |
| A5.2 | G is a measured constant | Newton's constant is CODATA 2018's $6.67430e-11 \mathrm{m}^3 \mathrm{kg}^{-1} \mathrm{s}^{-2}$, its range three of CODATA's standard uncertainties, the convention for a measurement (A0.40), and so for the planets' G M; the range is carried into every gravitational force and energy. | `tier5_gravitation.units` |
| A5.3 | Gravitation is G m1 m2 over r squared | Two bodies attract each other along the line between them with a force of size G m1 m2 / r^2, equal and opposite: the first force that depends on where another body is. A scene's universe may bend the power of r to 3 or 4 (A0.43): the pull between bodies is then G m1 m2 / r^2 (1 m / r)^(n - 2), Newton's at 1 m. | `tier5_gravitation.gravity.acceleration`, `tier5_gravitation.gravity.force`, `tier5_gravitation.fields.checked_power`, `tier5_gravitation.fields.Gravitation.pair_force` |
| A5.4 | A force is the negative gradient of its potential | A force that comes from a potential energy U is -grad U; the engine derives it exactly, by differentiating U forward in its own interval arithmetic, with no difference quotient and no step to choose. | `tier5_gravitation.potential.force_from`, `tier5_gravitation.gravity.potential_energy` |
| A5.5 | Three integrators, one of them known bad | A World steps its bodies together by explicit Euler, Tier 0's, kept as the known-bad baseline; by symplectic Euler, whose energy in an orbit oscillates without drifting; or by velocity Verlet, second order and exact under a constant acceleration. | `tier5_gravitation.integrators.World`, `tier5_gravitation.integrators.World._advance` |
| A5.6 | Truncation proven where it can be, estimated where it cannot | Under a uniform field a step's truncation is known exactly and declared in the ranges. Under forces that depend on position it is estimated: shadow runs at half and a quarter of the step are carried beside the full-step run, and Richardson's table takes out the error's first two powers of h, h^p and h^q (1 and 2 for either Euler, 2 and 4 for Verlet, whose expansion is even). The run's error is declared as the table's estimate on each axis, with the second column's length, the term a two-run estimate leaves out, on every axis as the margin for the rest. It holds the closed-form circle and ellipse at every step where the expansion holds, while the run's error is small beside the orbit. It is an estimate: once forward Euler's run has left the orbit, its error as large as the orbit itself, its range may miss, at any step size given time. On an ellipse of eccentricity 0.8 at 200 steps a period (0.47 rad a step at periapsis) it is 91 m from the truth with a range of 74 m after 183 steps; on the 10 m circle at 50 steps a period (0.13 rad a step) it is 35 m from the truth on y with a range of 33 m at the start of the ninth period. The World checks the premise the estimate rests on: a fourth run, at an eighth of the step, takes the table to its third column, whose difference from the second estimates the remainder the margin is to cover. Once that remainder passes half the margin on any body's place or velocity, the World says its ranges are no longer trustworthy from that step until the estimate starts again, and the sandbox flags A5.6 at that moment. The check is an estimate too: it rose before each escape above, on the velocity, whose range escapes first (at step 40 of the circle's 402, 189 before the velocity's miss at 226 on e = 0.8 at 300 steps, 585 before 698 on e = 0.9 at 1000 steps); it stays down on the circle at 100 steps under each integrator and on e = 0.5 at 400 under symplectic Euler and Verlet; it rises on forward-Euler runs whose range holds (e = 0.5 at 400 steps at step 372, the circle at 200 steps at 389, the satellite of SATELLITE_EULER at 8820 s); and a limit of a half covers the third column falling short by a factor of 2, where the escapes reach 2.07. It is blind where all four runs fail in one step, as on a close pass; the step's turn flags those steps (A5.32). Beside it the World declares how far the run its inputs' true values make can be from its own, proven (A5.23 to A5.25). | `tier5_gravitation.integrators.World._proven_truncation`, `tier5_gravitation.integrators.World._estimated_step`, `tier5_gravitation.integrators.World._declared`, `tier5_gravitation.integrators.World._remainder_share`, `tier5_gravitation.integrators.World.step`, `simulation.scene.Scene.estimate_trust`, `simulation.readings.world_estimate`, `tier5_gravitation.integrators.World.restart`, `tier5_gravitation.integrators.World.applied_accelerations` |
| A5.7 | An integrator is chosen before a run | Every body with a mass is stepped by the scene's integrator, chosen before a run: explicit Euler, Tier 0's and the default, symplectic Euler, or velocity Verlet, the engine's World stepping them together. | `simulation.scene.Scene.set_integrator`, `simulation.scene.Scene.step`, `simulation.scene.Scene.world`, `simulation.scene.Scene._own_world` |
| A5.8 | Gravitation between bodies is a field of the environment | The bodies with a mass registered to it pull one another by Newton's gravitation, turned on or off at any moment; the scene's field and their named forces act beside it. Each pull is read as a force on the body, and the net force on it includes them. | `simulation.scene.Scene.set_gravitation`, `simulation.scene.Scene._law`, `simulation.scene.Scene._acceleration`, `simulation.scene.Scene.pulls`, `simulation.scene.Scene.net_force` |
| A5.9 | Under gravitation there is no calculator | Bodies pulling one another have no closed-form motion: they are not checked against a calculator, their events are undetermined, and their ranges are the World's: its truncation estimated (A5.6), its inputs' ranges and its rounding proven (A5.23 to A5.25). The acceleration read for such a body is the one the World's next step applies, taken at the bodies' nominal places. | `simulation.scene.Scene._calculated`, `simulation.scene.Scene._validate`, `simulation.scene.Scene._calculator_roots`, `simulation.scene.Scene._run_ahead`, `simulation.scene.Scene._acceleration`, `simulation.scene.Scene.reading`, `simulation.scene.Scene.calculator_state` |
| A5.10 | The system's momentum and energy are read instead | Where nothing checks each body, the whole system's total momentum and mechanical energy, kinetic plus the field's and every pair's potential, are read after each step: diagnostics, and no step uses them. | `simulation.readings.system_energy`, `simulation.readings.system`, `simulation.readings.system_history`, `simulation.scene.Scene.total_momentum` |
| A5.11 | Fields are properties of the environment, with members | An environment is space with its metric and the fields acting in it, each with the set of bodies registered to it. A body's net force is the sum, over the fields that are on and hold it, of each field's force on it; a field turned off, or a body taken out of its set, gives it none. | `tier5_gravitation.fields.Environment`, `tier5_gravitation.fields.Environment.forces`, `tier5_gravitation.fields.Environment.law`, `tier5_gravitation.fields.UniformField` |
| A5.12 | A field is formulated as a force or as a potential | A field gives its force either as a law, the cause (the force formulation), or as the negative gradient of its potential energy, derived exactly by dual numbers (the potential formulation). Gravitation's force law points along the line between two bodies, its length and direction by the metric; its potential is -G m1 m2 / r, r by the metric. In Euclidean space the two agree. A field is read at any place as a test body of one kilogram registered to nothing would feel it: its potential phi, in J/kg, a scalar field, one number at each place; and its field g, in m/s^2, a vector field, -grad phi in the potential formulation, the law in the force formulation. A body's potential energy is U = m phi and its force F = m g = -grad U. Fields of another kind (Tier 11a's electric interaction, read per coulomb in volts and V/m) are read and summed apart, each kind in its own unit, so a sum never mixes a J/kg with a volt. | `tier5_gravitation.fields.Gravitation`, `tier5_gravitation.fields.Gravitation.pair_force`, `tier5_gravitation.fields.Field`, `tier5_gravitation.fields.Field.potential_at`, `tier5_gravitation.fields.Field.field_at`, `tier5_gravitation.fields.Environment._reading` |
| A5.13 | The laws a field keeps follow from its formulation and the metric | Energy is kept where every acting field's force is the negative gradient of its energy; a force law whose curl where one of its members is has a range clear of zero is proven to be no such gradient (A5.19). Momentum is kept where no acting field pulls from outside; angular momentum where every pull is along the line between two bodies and nothing pulls from outside. A potential in a non-Euclidean metric keeps energy and breaks angular momentum; a force law there keeps angular momentum and breaks energy. Named forces besides the fields promise nothing. | `tier5_gravitation.fields.Environment.laws`, `tier5_gravitation.fields.Gravitation.conservative`, `tier5_gravitation.fields.Gravitation.central` |
| A5.14 | The metric is the scene's, chosen before a run | A scene chooses the metric of its space before a run: Euclidean, manhattan or chebyshev, a metric other than Euclid's a bend of A1.3 (A0.43). Every distance a field or a collision measures is measured by it; vectors, the dot product, kinetic energy and work stay as they are. | `simulation.scene.Scene.set_metric`, `simulation.scene.Scene._touching` |
| A5.15 | Fields are the environment's, with members, changed at any moment | The scene's uniform field and its gravitation are fields of its environment, each with the set of bodies registered to it and a formulation; a body with a mass is registered to every field when it is made, and may be taken out or put back. A field may be turned on or off, re-formulated or changed at any moment, by hand or scheduled for a moment ahead, as a force is: each member's calculator then starts a new stretch and the World is made afresh. A reset turns each scheduled field back as it began. | `simulation.scene.Scene.set_field_on`, `simulation.scene.Scene.remove_field`, `simulation.scene.Scene.set_formulation`, `simulation.scene.Scene.register`, `simulation.scene.Scene.unregister`, `simulation.scene.Scene._fields_changed`, `simulation.scene.Scene._law`, `simulation.scene.Scene._potential_energy`, `simulation.scene.Scene.set_gravity`, `simulation.scene.Scene.schedule_field`, `simulation.scene.Scene._apply_due_changes` |
| A5.16 | The laws are checked, and a broken promise is flagged | After every step the system's energy, momentum and angular momentum are set beside their totals when the present stretch began: the start of the run, or the moment the environment last changed or a body was set by hand. A law whose total disagrees at any step, within the ranges, is not kept from that moment on, though the total come back. Each is set against what the environment promises: kept; changing, as the environment allows; or BROKEN, where a promised law fails, the flag that the run and the environment disagree. | `simulation.readings.laws`, `simulation.scene.Scene.laws`, `simulation.scene.Scene._check_laws`, `simulation.scene.Scene._laws_restart`, `simulation.scene.Scene._system_totals` |
| A5.17 | A law undefined at a place is flagged, and the step refused | Where the environment's law has no value, as a potential's gradient has none where the metric has a kink (the taxicab distance wherever a component of the separation is zero), the pull is read as undefined, with the reason, and a step that needs it is refused with that reason, as a step that breaks a range is. | `simulation.scene.Scene.undefined_pulls`, `simulation.scene.Scene.pulls`, `simulation.scene.Scene.step` |
| A5.18 | Vector calculus by dual numbers | A scalar field, a function giving one number at each place, has a gradient, the vector of its partial derivatives; a vector field has a divergence, the sum of each component's partial along its own axis, and a curl, dF_y/dx - dF_x/dy in two axes and a vector in three. The engine takes each partial by one dual number seeded along its axis, exact within its range, each rounding counted. Each seed has its own tag, a later seed's larger; a dual whose parts are duals of an earlier seed carries second derivatives, and a later seed takes an earlier one's dual as a constant, so derivatives along different seeds never mix. | `tier5_gravitation.calculus.Dual`, `tier5_gravitation.calculus.Dual._meets`, `tier5_gravitation.calculus.partial`, `tier5_gravitation.calculus.gradient`, `tier5_gravitation.calculus.divergence`, `tier5_gravitation.calculus.curl`, `tier5_gravitation.calculus.sqrt`, `tier5_gravitation.calculus.sin`, `tier5_gravitation.calculus.cos`, `tier5_gravitation.potential.force_from` |
| A5.19 | A force law with a curl has no potential | A field that is -grad phi has no curl wherever phi is twice continuously differentiable, since its second derivatives are symmetric, d2phi/dxdy = d2phi/dydx. So a force law whose curl at some place has a range clear of zero is the negative gradient of no energy: its work round a small loop there is the curl times the loop's area (Stokes), and energy is not kept. On a region in which every loop can shrink to a point and the field's curl is zero at every place, the field is -grad of a potential. The taxicab potential fails the condition on the lines through each body parallel to the axes, where |dx| or |dy| has a kink and no slope (A5.17). The environment computes each force law's curl where its members are, and the laws it promises quote a curl that decides them. | `tier5_gravitation.fields.Field.curl_at`, `tier5_gravitation.fields.Environment.curl_found`, `tier5_gravitation.fields.Environment.laws`, `tier5_gravitation.calculus.curl` |
| A5.20 | A flat scene is a plane through space | In two axes gravitation keeps the inverse square of three, G M / r^2: the bodies move in a plane through space, in the field of space. In three axes the field's divergence is zero at every place away from the masses, Gauss's law in empty space, div g = -4 pi G rho with rho = 0. In the plane the same inverse square spreads less, and its divergence in empty space is G M / r^3, positive; a world of two dimensions, where Gauss's law held in the plane, would pull with a force falling as 1 / r. | `tier5_gravitation.gravity.acceleration`, `tier5_gravitation.fields.Gravitation.field_at` |
| A5.21 | A uniform field stands in for a planet's pull near its surface | Near the surface of a sphere of mass M and radius R, Newton's potential is a constant plus g h to first order in h / R. Here phi(R + h) - phi(R) = g h - g h^2 / R + ..., with g = G M / R^2. For 0 <= h < R the series alternates with shrinking terms, so what g h leaves out is at most g h^2 / R. A uniform field built for the heights from 0 to H has g's range widened to hold G M / (R + h)^2 at every one of them, so a closed form with that g holds the Newtonian motion of a body that stays in that stretch. A rise in potential is worked with G once, G M (r2 - r1) / (r1 r2), so that its range carries G's share of the rise alone. G M / R^2 for the Earth's mass and mean radius is 9.820 m/s^2; the presets' 9.8 m/s^2 is the standard 9.80665 rounded, a convention near the fall measured at sea level at 45 degrees of latitude, which folds in the Earth's spin and flattening. | `tier5_gravitation.gravity.surface_gravity`, `tier5_gravitation.gravity.surface_field`, `tier5_gravitation.gravity.surface_truncation`, `tier5_gravitation.gravity.potential_rise`, `tier5_gravitation.fields.UniformField` |
| A5.22 | A watched law warns at once | Any of the three conservation laws may be watched, at any moment. While one is, a setting under which the environment does not promise it (a uniform field for momentum, a non-Euclidean metric, bodies that stick) is a warning with the environment's reason, and so is the first step of a stretch at which the run does not keep it, with the moment. The sandbox pops each warning up once, pauses a run that breaks a watched law, and keeps the laws watched from scene to scene. | `simulation.scene.Scene.set_law_check`, `simulation.scene.Scene.law_checks`, `simulation.readings.law_warnings` |
| A5.23 | A World carries its inputs' ranges to first order | Where the forces depend on position a World makes one run, from the middle of every range, and carries beside it the run's change along each input whose range is wider than 2^-40 of it: the start's places and velocities, G, a planet's G M, each mass, a field's g, a named force, the step. Each change is a column of first derivatives, carried through every step by the slopes of the pull, worked by dual numbers (A5.18). A narrower range, a decimal's gap, is carried in each step's rounding (A5.25). | `tier5_gravitation.sensitivity.significant`, `Sensitivity.__init__`, `_Step._kick_pushes`; `tier5_gravitation.integrators.World.seeded`, `stand_in` |
| A5.24 | The second order carried, the third bounded over every place the run can be in | Beside the first order a World carries the second, a column for each pair of inputs, by nested dual numbers. What the two leave out, the remainder, is bounded at each kick by the curvatures' ranges over a box that holds every place the true run can be in, and by the slopes' spread over it, taken from the Hessian by the mean value theorem where that spread leads. The bound is proven where the pull has a slope at every place of the box. Where it has none, at a body's centre or a kink of the metric, the remainder is estimated from the slopes at the nominal places, and the World counts each such step. | `tier5_gravitation.sensitivity._Step.kick`, `_Step._kick_remainder`, `_Step.finish`, `_Pull.spread`; `tier5_gravitation.slopes._along`, `hessian` |
| A5.25 | Every rounding counted, carried in a box that turns with the motion | The nominal step is worked in interval arithmetic from its point state, so its radius holds the step's rounding; the sensitivity's own float arithmetic rounds by at most gamma_n of the sizes it adds (Higham). These fresh deviations and the remainder gather in a parallelepiped whose columns turn with the motion and are made orthonormal again each step (Lohner's QR method), its inverse bounded while it stays near orthonormal. After each block of steps its columns are frozen, each times its width, and carried exactly from then on. The bound is proven. | `tier5_gravitation.enclosure.Enclosure.advance`, `Enclosure._freeze`, `sizes`; `tier5_gravitation.sensitivity._Step.__init__`; `tier5_gravitation.integrators.World._nominal_step` |
| A5.26 | The scene's measured numbers are the World's inputs | The scene's law of motion names the numbers its accelerations are made of: every acting field's (G, a planet's G M), the uniform field's g and each named force. It takes from the World a stand-in for any of them, so that the World carries each one's range through the run (A5.23). | `simulation.scene.Scene._law`, `Scene._forces_on` |
| A5.27 | A scene may stand on a planet, its real pull the background | No pull in nature is uniform. A scene may stand on the Earth or the Moon: a sphere of geocentric constant G M and mean radius R, fixed, its centre straight below the origin at depth R, so that y is the height above the ground beneath the origin. Its pull on a body with a mass registered to it is Newton's, $G M / r^2$ toward the centre, r by the scene's metric: $9.82022 \mathrm{m}/\mathrm{s}^2$ at the Earth's ground, falling as the body rises and tilting toward the centre as it moves along. Its potential is zero at that ground, phi $= G M (r - R) / (r R)$, and a body's potential energy m phi. G M is taken as measured, the Earth's to two parts in a billion (IERS 2010), far better than G times M; the sphere is a model, exact by choice. The planet does not turn. Its turning, at its sidereal rate Omega, 7.292115e-5 rad/s for the Earth (IERS 2010) and 2.6617e-6 rad/s for the Moon, would add to a body's acceleration at most $\mathrm{Omega}^2 r$, the centrifugal pull at its distance r from the centre, $0.0339 \mathrm{m}/\mathrm{s}^2$ at the Earth's ground, and 2 Omega |v|, the Coriolis pull, $1.458e-4 \mathrm{m}/\mathrm{s}^2$ for each m/s of its speed. That bound is named beside every run on a planet and kept out of the ranges, which are the model's. | `tier5_gravitation.fields.PlanetField`, `tier5_gravitation.fields.PlanetField.potential_at`, `tier5_gravitation.fields.PlanetField.field_at`, `simulation.scene.Scene.set_planet`, `simulation.scene.Scene.field_potential`, `simulation.scene.Scene._g_on`, `simulation.scene.Scene.turning_left_out` |
| A5.28 | A closed form follows a body in a planet's pull, its error bounded | A body in a planet's pull keeps its calculator: a closed form whose constant acceleration is the pull where the stretch began. What that leaves out is bounded each step by the pull's variation over a region holding every place the body can reach in the step (the span of its ranges at the step's two ends, widened on each axis by |a_i| dt^2), worked in the engine's arithmetic: the stretch's error in velocity grows by the variation times dt, in position by that error times dt and half the variation times dt^2, and every position, velocity and moment the calculator gives is widened by it. A body stepped by forward Euler, its weight taken where the step began, has its own ranges widened by the variation within the step. A moment where the error cannot be turned into a time, at a turning point, is undetermined. | `tier5_gravitation.fields.PlanetField.variation`, `simulation.scene.Scene._bound_planet_model`, `simulation.scene.Scene._root_widened`, `simulation.scene.Scene._calculated`, `simulation.scene.Phase` |
| A5.29 | A long run is one nominal run in floats, its truncation estimated by halving the step | Where a run spans decades and a World would take hours, a LongRun steps the same law by velocity Verlet in binary64 floats, from the middles of its inputs alone, each body by its G M, in three axes. Its truncation is estimated by the same run at half the step, $\vert{}r_h - r_(h/2)\vert  / 3$; its inputs' ranges by runs from other inputs; its rounding is not counted. Every figure is an estimate. Checked against a World on the Mercury window: 0.69 mm apart, inside the World's range. | `physics.gravitation.long_run.LongRun`, `closest_approaches`, `richardson` |
| A5.31 | Halley's comet as Clairaut made it: one element chosen to meet the return before | The comet starts at Halley's perihelion of 1682 on his elements of 1705, all but the semi-major axis, which is chosen so that the long run backward among the planets passes perihelion within 0.01 days of Halley's perihelion of 1607: the planets' pull over the revolution before is counted once. The run backward is the run with every velocity reversed, since Newton's law and velocity Verlet are both symmetric in time. The shoot takes Kepler's slope, then secant steps; one not closed after six runs is refused. Each step, h and h/2, has its own shoot; the returns' difference is the estimate (A5.29). Halley printed no uncertainty for the other four elements: the trace moves each by his error of 1682 and of 1607 (against SAO/1682 and SAO/1607) and shoots again; the 1607 moves in quadrature are the prediction's sigma, an estimate. | `simulation.predictions.previous_perihelion`, `clairaut_shoot`, `compute_halley_trace` |
| A5.32 | A step turns the motion by strictly less than half the radius of its expansion in h | The error's expansion in powers of the step (A5.6) is assumed to converge as the motion's series in time does, out to the radius $\rho$, bounded below by the distance to the nearest critical value of Kepler's equation. Proven by `tools/turn_radius.py` (70 795 boxes, outward-rounded interval arithmetic, 1.1 s): $\kappa  \rho  \ge  0.7591$ on every ellipse and radial orbit, at every place, less $e > 1 - 10^{-8}$ within $E = 0.001$ of collision; $\kappa$ the pull rate $\mathrm{max}(\sqrt{\vert{}J\vert_F/2}$, each body's $\lvert(J v)_i\rvert$ over the sizes of its pull's parts, each pair's $\vert{}J_{\mathrm{ij}} (v_i - v_j)\vert /\vert{}a_{\mathrm{ij}}\vert)$; every hyperbola, radial escapes included, by 479 boxes and three lemmas. Cauchy's estimate bounds each power's term by half the bound on the one before when $h < \rho /2$ strictly, so the World allows a step only while $h \kappa  < 0.379, 0.00055$ under the proven 0.37955, and flags a parabola and a near-radial ellipse within $E = 0.002$ of collision; from the first step either fails it says its ranges are no longer trustworthy. On 147 runs of one period (e 0 to 0.95, 25 to 2000 steps a period, every integrator) no range misses before the flag. Proven for one body about one point mass held still; under several masses the nearest is assumed to set the radius, each pair read by its own crossing rate. | `tier5_gravitation.integrators.pull_rate`, `tier5_gravitation.integrators.unproven_orbit`, `tier5_gravitation.integrators.World._estimated_step`, `tier5_gravitation.integrators.World.step`, `simulation.scene.Scene.estimate_trust`, `simulation.readings.world_estimate`, `simulation.readings._untrusted_ranges` |
| A5.41 | The tide is the difference of two pulls, its leading term bounded | a_tide = a(point) − a(centre), each `gravity.acceleration`'s; its first term $(k / d^{n+1})((n + 1)(u \cdot  r) u - r), 2 G M r / d^3$ along the line and $-G M r / d^3$ across it; what the first term leaves out at most $n (n + 1) k r^2 / (2 (d - r)^{n+2})$; a point as far out as the source refused. | `tier5_gravitation.tides.tidal_acceleration`, `leading_term`, `remainder_bound` |
| A5.42 | The equilibrium tide: the sea stands level on the tidal potential at every moment | $H = (n + 1) k R^2 / (2 g d^{n+1}), 0.535 \mathrm{m}$ from the Moon and 0.246 m from the Sun; two sources at $\psi$ give $\sqrt{H_1^2 + H_2^2 + 2 H_1 H_2 \cos  2\psi}$. Left out: the sea's motion and resonance, coasts, the solid tide and the bulge's own pull, the Moon's declination, tidal friction. | `tier5_gravitation.tides.equilibrium_range`, `combined_range` |
| A5.43 | A pull is given by its G M where G M is what is measured | A body may be given by its G M in $m^3/s^2$; its pull on another body is $m G M / r^2$, without G's range; its mass for its inertia is G M / G, with G's. A body is given by exactly one of a mass and a G M; a G M of another dimension is refused. | `tier5_gravitation.fields.Gravitation.by_gm`, `pair_force`, `pair_energy`; `simulation.scene.Scene.add_body` |

## Measured and logged

We read each figure from a run of its preset, or from the engine's tests.

| Run | Measured | Exact |
|---|---|---|
| 1 kg dropped from $490 \mathrm{m}, \mathrm{d}t = 0.1 \mathrm{s}, 10 \mathrm{s}$ | Verlet: 4802 J ± 6.4e-11 J, the ball at 1.5e-12 m. Euler: 4850.02 ± 48.02 J | 4802 J at $y = 0$ |
| Same, symplectic Euler | 4753.98 ± 48 J; the ball at −4.9 ± 4.9 m | $-\frac{1}{2} m g^2 t \mathrm{d}t = -48.02 \mathrm{J}$ |
| Satellite, $\mathrm{d}t = 60 \mathrm{s}$, three orbits, Verlet | distance 7136.6 to 7150.7 km; energy within 3.9e-6 of its start, back each orbit; 1.4° behind after three orbits | a circle of 7136.57 km, period 6000 s |
| Same, symplectic Euler | distance 6926 to 7375 km; energy up to +0.40% within a turn, back at each turn's end | the same |
| Same, forward Euler | energy −27.93, −18.20, −15.57, −13.31 GJ at 0, 6000, 12 000, 18 000 s; out to 15 806 km | −27.93 GJ throughout |
| Mercury, $\mathrm{d}t = 2 h$ | aphelion 69.782 million km at 38.880 km/s after 43.9 days; energy kept to 5.6e-10 | $r_p v_p = r_a v_a = 2.713e15 \mathrm{m}^2/s$ |
| Escape, $\mathrm{d}t = 10 \mathrm{s}$ | slow probe turns back at 31 720 km; fast probe at 56 088 km moving at 3769 m/s | 31 726 km; $\sqrt{2GM/r} = 3770 \mathrm{m}/\mathrm{s}$ |
| Earth and Moon, $\mathrm{d}t = 1 h, 27.29$ days | separation 384 400 to 384 419 km; energy kept to 2.6e-15 | period 27.28 days; the centre drifting at 12.44 m/s |
| Figure eight, $\mathrm{d}t = 0.01 \mathrm{s}$, one period | Body A back at (0.9719, −0.2414) m; energy kept to 1.4e-8 | (0.9700, −0.2431) m |
| Radial fall, $\mathrm{d}t = 120 \mathrm{s}$ | halfway at 343 200 s; geostationary radius at 412 680 s | 343 111 s; 412 602 s |
| Curl of the field 10 m from $10^{12} \mathrm{kg}$, at (6, 8) m | taxicab force law $0.0104243 \pm  1.6e-6 1/s^2$; Euclidean law 0 ± 4.3e-6; the potential formulation's, by nested duals, 0 in all three metrics | $3 G M (2 \mathrm{m}) / (14 \mathrm{m})^4 = 0.0104243 1/s^2$; 0 |
| Divergence of the field, $10^{12} \mathrm{kg}$ | $0 \pm  2.7e-6 1/s^2$ at (3, 4, 12) m; $0.066743 1/s^2$ in a plane at 10 m | 0 (Gauss); $G M / r^3$ |
| 1 kg, 490 m above the Earth | $m g h = 4811.7870 \pm  0.108 \mathrm{J}$; Newton's rise 4811.4169 ± 0.108 J; the ranges disagree, and agree with $g h^2 / R = 0.37008 \mathrm{J}$ declared | the remainder $-m g h^2 / (R + h) = -0.37005 \mathrm{J}$ |
| Two balls from $490 \mathrm{m}, \mathrm{d}t = 0.01 \mathrm{s}$, Verlet | uniform ball's calculator 9.99021 ± 0.0029 s; both windows 9.99 to 10.00 s; Newton's ball 2.5 cm above the uniform ball at 10 s, inside ± 0.071 m | the radial fall 9.990465 s |
| Circle of 10 m about $10^{12} \mathrm{kg}$, Verlet, 200 steps an orbit, one orbit | on y: first order 0.0254 m, second 9.0e-6 m, rest 5.5e-5 m, truncation estimated 0.020661 m; the energy −3.33715 ± 0.0016 J | the run is 0.020663 m from the circle |
| Same, 400 steps an orbit, three orbits | first order 0.076 m on y; rest 0.012 m on x, 0.034 m on y; x to ± 0.0128 m; the energy ± 0.027 J | before the Hessian: x to ± 6.58 m |
| Same, the eight corners of G's, the speed's and the step's ranges, 50 digits | the farthest corner at the declared F + Q + R to three digits at every step | |
| Same with every input exact, at 0.125 s | the rounding 1.2e-13 m after 200 steps, inside a bound of 3.3e-12 m | |

A run's cost on this machine: a step of two bodies under gravitation, with its half-step shadow, took about 0.75 ms.
Before the World carried its inputs' ranges. One body's step took 3 to 4.5 ms, and three bodies' about 15 ms. The shadow
at a quarter of the step (re-opening 12) adds a quarter to a half. 

On the machine that measured it, one body's step went from 8.9 ms to 11 to 13 ms. The shadow at an eighth (re-opening
17) adds a quarter to a third again. One body on the circle at 200 steps a period went from 16.0 to 21.1 ms a step under
    forward Euler. It went from 14.0 to 19.1 under symplectic Euler and from 18.3 to 22.3 under Verlet. Five bodies, as
    in [Newton's cannon](preset:NEWTONS_CANNON), take about 0.19 s a step.

The Sun, Jupiter and two asteroids of [A Trojan asteroid](preset:TROJAN_ASTEROID) 0.072 s a step at first and 0.14 s at
the end. As their ranges grow, a Jupiter year of 434 steps took 35.8 s of processor time. We measured it on 2026-10-07
with `time.process_time` round each `Scene.step`. `tools/run_preset.py TROJAN_ASTEROID` took 35.4 s of processor time
with its loading and printing.

| Run | Measured | Exact or derived |
|---|---|---|
| Newton's cannon, 100 km up, $\mathrm{d}t = 0.5 \mathrm{s}$, Verlet | 3000 m/s shot lands in the window 156.25 ± 0.25 s; 6000 m/s shot in 224.75 ± 0.25 s, at 6370.7 km from the centre; 7900 m/s shot 6474.2 km from the centre at 225 s | Kepler: 467.0 km at 156.49 s; 1341.2 km at 224.69 s; circular speed 7848.3 m/s, escape 11 099.2 m/s |
| A Trojan, $\mathrm{d}t = 10$ days, one Jupiter year | 60.05° ahead of Jupiter, ± 0.06°; $778.570 \times  10^9 \mathrm{m}$ from the Sun and from Jupiter, the pair $778.570 \times  10^9 \mathrm{m}$ apart; the asteroid set 90° ahead at $88.04\circ, 784.6 \times  10^9 \mathrm{m}$ out | Lagrange's equilateral triangle, turning at $1.67796 \times  10^{-8} \mathrm{rad}/\mathrm{s}$ |
| A slingshot, $\mathrm{d}t = 50 \mathrm{s}, 140 000 \mathrm{s}$ | the probe at $(-16 497.8 \pm  2.8, 21 687.8 \pm  0.55) m/\mathrm{s}, 27.25 \mathrm{km}/\mathrm{s}, 2.1 \times  10^9 \mathrm{m}$ from the planet | the speed far from the planet 19 032 m/s before and after; 6.04 km/s in, 24.78 km/s out in the scene's frame |
| The Moon round the Sun, $\mathrm{d}t = 1 h$, one synodic month | $370.9 \times  10^6 \mathrm{m}$ from the Earth at new moon, $383.6 \times  10^6 \mathrm{m}$ at the next full moon; the system's laws kept | the Sun's pull 2.19 times the Earth's at the start, and larger at new moon by $0.00326 \mathrm{m}/\mathrm{s}^2$ |

### Measured data

Kepler's third law against the planets. Newton printed the planets' periods and their mean distances from the Sun, the
Earth's taken as 100 000. As Kepler and as Boulliau had found them (Principia, 3rd ed., 1726, Book III, Phenomenon IV,
in I. Bruce's translation; `tools/book_figures/ch07.py`, `NEWTON_TABLE`). The third law, with the Earth's distance as
the unit, gives each planet's distance from its period alone, $a = (T / T_E)^{2/3}$. Each figure, as parts per thousand
off the law:

| Planet | Period (days) | Kepler's distance | Boulliau's | The law | Kepler off (‰) | Boulliau off (‰) |
|---|---|---|---|---|---|---|
| Mercury | 87.9692 | 38 806 | 38 585 | 38 709.9 | +2.48 | −3.23 |
| Venus | 224.6176 | 72 400 | 72 398 | 72 315.4 | +1.17 | +1.14 |
| the Earth | 365.2565 | 100 000 | 100 000 | 100 000 | 0, the unit | 0, the unit |
| Mars | 686.9785 | 152 350 | 152 350 | 152 369.1 | −0.13 | −0.13 |
| Jupiter | 4332.514 | 519 650 | 522 520 | 520 109.4 | −0.88 | +4.63 |
| Saturn | 10 759.275 | 951 000 | 954 198 | 953 798.6 | −2.93 | +0.42 |

Neither astronomer states an uncertainty. The two determinations of the same distance give one, by the scatter of
repeated readings (`docs/guides/data.md`, rule 2). For the four planets whose two figures differ (Mercury, Venus,
Jupiter and Saturn), the differences of the logarithms are 5.71, 0.03, −5.51 and −3.36 parts per thousand. They give
$\sigma  = \sqrt{\Sigma  d^2 / 2n} = 3.05$ ‰ for one figure.

Mars's two identical figures we leave out of $\sigma$,
since Boulliau may have taken Kepler's. With four degrees of freedom $\sigma$ is itself uncertain by about a third, and
it is labelled an estimate. The law's own range has two parts (the section above).

Each planet's own mass, read as zero, moves its distance by $(1 + m / M)^{1/3} - 1$ against the Earth's. The Earth's own
term, $m / 3M = 1.0 \times  10^{-6}$, is the unit. Jupiter gives 0.32 ‰, with $m / M = 9.54 \times  10^{-4}$, and Saturn
0.10 ‰, with $m / M = 2.86 \times  10^{-4}$; the rest are less. The planets' pulls on one another are larger where two
pass closest, Jupiter's on Saturn 4.6 ‰ of the Sun's at conjunction, $m / M \times  (9.54 / 4.33)^2$. But they turn
round with each orbit and cancel in the main over the periods the astronomers timed.

What remains, an inner planet's mass counted with the Sun's and the slow inequalities. Jupiter's and Saturn's of about
900 years, moves a distance by an estimated part in a thousand at most, about 1 ‰, no finer. No formula gives the
perturbations, which only the many-body sum computes. So the law's range is about 1 ‰, a third of $\sigma$. Added to it
in quadrature it gives $\sqrt{3.05^2 + 1^2} = 3.2$ ‰, which moves each separation below by 5% and changes no verdict.

Against $\sigma$ the figures lie at +0.81 and $-1.06\sigma$ for Mercury, $+0.38\sigma$ for Venus, −0.29 and
$+1.52\sigma$ for Jupiter, −0.96 and $+0.14\sigma$ for Saturn. Each is within $3\sigma$, so the law agrees with both
astronomers' distances. That is a statistical verdict on an estimated $\sigma$. Newton's own column computed from the
times, 38 710, 72 333, 152 369, 520 096 and 954 006, matches the law to 0.25 ‰ (the residual is his arithmetic and his
rounding of the 2/3 power). Modern distances test the law far more finely: NASA's fact sheets give the inner planets'
semimajor axes and sidereal periods. Their ratios meet the third law within 7 parts in $10^5$, Venus at
$7 \times  10^{-6}$ and Mars at $6.3 \times  10^{-5} (D. R$.

Williams, Planetary Fact Sheets, NSSDCA, retrieved 2026-10-06). The sheets print no uncertainty. We draw no verdict from
them.

In the engine, [Mercury's ellipse](preset:MERCURY_ELLIPSE) runs Mercury round a Sun of
$1.989 \times  10^{30} \mathrm{kg}$ from its perihelion, $46.0 \times  10^9 \mathrm{m}$, at 58.98 km/s. Its start fixes
the energy, and so the semi-major axis

$$
a = G M / (2 |E|) = 5.78903 \times  10^{10} \mathrm{m}
$$

and the period $2\pi  \sqrt{a^3 / G M} = 7.59575 \times  10^6 \mathrm{s}, 87.914$ days. The run crosses its starting
line at aphelion in the window $3.798 \times  10^6 \pm  3600 \mathrm{s}$ and back at perihelion in
$7.596 \times  10^6 \pm  7200 \mathrm{s}$, which holds the period. NASA's $57.909 \times  10^9 \mathrm{m}$ and 87.969
days differ from these by $3 \times  10^{-4}$ and $6 \times  10^{-4}$. The start's figures round to three and four
digits.

Cavendish weighs the Earth. We tell his experiment and his 29 densities in *Cavendish's experiment, in full*, above.
Newton's law, given G from CODATA 2018 and the Earth's G M from the IERS, predicts the mean density
$3 G M / (4\pi  G R^3)$ over water's $1000 \mathrm{kg}/\mathrm{m}^3, 5.51339 \pm  0.00037$. It uses
$R = 6 371 008.8 \mathrm{m}$, the range G's three standard uncertainties. Beside the 29's mean, 5.448 ± 0.041, it lies
$1.6\sigma$ away: agrees (`ch07.cavendish_numbers`, `simulation.data.compare`).
[Two balls pull as they fall](preset:BALLS_PULL_AS_THEY_FALL) runs the force Cavendish measured, between two ordinary
balls.

The trigger, measured. A body with a shape turns under the difference of the pulls across it, which Tier 5 cannot hold.
The Moon shows it: NASA's Moon Fact Sheet gives its sidereal rotation period, 655.720 h. Its revolution period about the
Earth, 27.3217 days, which is 655.721 h.

The Moon turns once per orbit and keeps one face to the Earth. The torque of
the Earth's pull on its elongated shape locks it (D. R. Williams, Moon Fact Sheet, NSSDCA). The sheet prints no
uncertainty. The figures enter no comparison, since a point mass has no rotation period to set beside them.

### Measured data

Two presets set Newton's law beside what people measured (`simulation/datasets/planets.py`, `density.py`; A0.40).

Kepler's third law. [Mercury's ellipse](preset:MERCURY_ELLIPSE) sets the power of the semimajor axis a planet's period
goes as beside the eight planets. NASA's fact sheets give each planet's semimajor axis and sidereal period (D. R.
Williams, NSSDCA, retrieved 2026-10-06). The values run from Mercury's $57.909 \times  10^6 \mathrm{km}$ and 87.969 days
to Neptune's $4514.953 \times  10^6 \mathrm{km}$ and 60 189.018 days. The comparison page's "Orbital Period" is the
tropical period, measured from equinox to equinox, 0.6 percent short of Neptune's sidereal one, and is not used.

The power b of $T = c a^b$ fitted in logarithms is 1.4990 ± 0.0006. Its $\sigma$ comes from the scatter about a power
law with a free power, six degrees of freedom. The scatter holds the planets' own masses, Jupiter's shortening its
period by 5 parts in $10^4$, and the sheets' rounding. A pull as $1/r^n$ gives a circular orbit a period as
$r^{(n+1)/2}$: Newton's inverse square, $n = 2$, gives 3/2 and agrees at $1.6\sigma$. A pull as the inverse cube gives 2
and disagrees at $835\sigma$.

Cavendish's density of the Earth. [Two balls pull each other as they fall](preset:BALLS_PULL_AS_THEY_FALL) sets the
engine's G beside Cavendish's torsion balance. Here we take Cavendish's 5.48 (*Cavendish's experiment, in full*, above)
with his own statement of its precision, the extremes' ,38, read as a bound, $\sigma  = 0.38/\sqrt{3} = 0.219$. Newton's
law with CODATA's G, the Earth's measured G M and its mean radius gives $3 G M / (4\pi  G R^3)$ over water's density.

Cavendish's paper prints no temperature for water. The room's thermometer reads from 53.1 degrees (experiment VIII, 23
September) to 62.5 degrees (the lamp experiment, p. 492). The paper leaves the scale unprinted, and we read it as
Fahrenheit.

Nobody printed the summer readings. So the range is water between 0 and 40 degrees Celsius, the span of Tanaka and
others' formula (*Metrologia* 38, 301 to 309, 2001). We read its coefficients in the chempy package's implementation.
The paper's own table and uncertainty are unread.

The formula gives 992.22 to $999.97 \mathrm{kg}/\mathrm{m}^3$ over
that span. So the prediction is 5.535 ± 0.022 (5.513 to 5.557): it agrees, $0.25\sigma$ from the nominal values and
$0.15\sigma$ from the nearest value the range allows. Maskelyne's 4½ from the hill Schehallien, which Cavendish reports
in the same pages, has no printed uncertainty and decides nothing.

Baily's correction of Cavendish's arithmetic, 5.448, is unread here.

Kater's seconds pendulum. [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON) sets the Earth's pull
beside a pendulum. Kater's twelve sets of experiments in Portland Place, London give the length of the seconds pendulum,
in vacuo and at the level of the sea. The source is Phil. Trans. 108, 33 to 102, 1818
(`simulation/datasets/seconds_pendulum.py`; the text read in the Royal Society's OCR at jimclifford.ca). The values are
39.13860 inches on Shuckburgh's scale, 39.13717 on General Roy's and 39.13842 on Bird's, at latitude 51° 31' 8.4" north.

His estimate of the sources of error, "about 0,0003 of an inch", bounds how far each of the twelve runs lies from their
mean. The largest distance in his table is 0.00028 inch. It bounds no error of the mean, and we do not read it as one.
The mean's standard uncertainty is the scatter of the twelve printed runs (docs/guides/data.md, repeated readings).
Their standard deviation is 0.000155 inch, and the mean's, $s/\sqrt{12}$ with the runs read as independent, is 0.0000446
inch, $1.134 \mu{}m$.

Systematic errors are not in it; the three scales' spread enters the prediction's range. The latitude, 51° 31' 8.4", the
code converts to 51.519°. $L = g/\pi^2$ turns Newton's pull into a length. $G M/R^2$ for a sphere at rest gives 0.994997
m. 

The range, widened as decision 9 asks by the flattening (the polar and equatorial radii of GRS80). The turning's
$\Omega^2a$, runs from 0.98934 m to 1.00066 m, and Kater's 0.99412 m lies inside. So the verdict is agrees, though at
the nominal values the two stand $773\sigma$ apart. The figure Tier 9's register names, 39.13929 inches, is not in the
pages read (`docs/project/sources/TO_READ.md`).

Newton's moon test. [A fall from the Moon's distance](preset:FALL_FROM_THE_MOONS_DISTANCE) sets the probe's first minute
beside the fall Newton printed (`simulation/datasets/moon_test.py`; A0.40). Book III, Proposition IV of the Principia
(Motte, 1729 and the 1846 edition) takes the Moon at 60 semi-diameters, 27 d 7 h 43 min round, the Earth's circumference
123 249 600 Paris feet. It finds the Moon's fall in a minute "nearly 15 1/12 Paris feet, or more accurately 15 feet, 1
inch, and 1 line 4/9".

We read the text on Wikisource's validated transcription of the 1846 page 392, which keeps the
fractions of a line as printed. A body's fall in a second at the ground "15 Paris feet, 1 inch, 1 line 7/9" by Huygens's
pendulum, "3 Paris feet, and 8 lines 1/2" long. In the royal foot of the law of 19 frimaire an VIII (4500/13853 m) the
two falls are 4.90292 m and 4.90367 m. The pendulum 0.99369 m; $\pi^2 L / 2$ for that pendulum is 4.90368 m, 0.006 mm
above the surface fall.

The probe's fall from rest in 60 s under the Earth's pull is between 4.85514 m and 4.85580 m, nominally 4.85547 m (the
growing pull and G's range). The row reads undecided, since Newton prints no uncertainty. The 0.97 percent between the
nominal fall and Newton's is the distance: Newton's 60 semi-diameters are 382 319 km by his circumference. There the law
gives 4.90848 m, 0.11 percent above his figure.

## Deliberately left out

- A step that adapts to the motion. Every scene keeps one step for its whole run. So a fall that speeds up a
  hundredfold, as the probe's from the Moon's distance does near the Earth, outruns its step. That preset stops at the
  geostationary radius.
- RK4, which the spec allows for checking two-body orbits. Velocity Verlet with the closed forms of Kepler's laws does
  that check here, and keeps energy, which RK4 does not.
- Orientation, spin and torque: Tier 6.
- The speed of gravity: forces act instantly at any distance (A5.1). A finite speed would need a tier beyond the spec's
  thirteen.
- The precession of the equinoxes: it needs a body with a shape (see *The precession of the equinoxes: left for a later
  tier*). The 44 arcseconds a century of Mercury's perihelion that the planets leave over need general relativity (Tier
  15b).
- Oblate planets and the precession of Mercury's perihelion: each needs a body with a shape, or general relativity (Tier
  13).
- The tides' dynamics: the sea's motion, resonance in basins, Love's numbers, the Moon's declination, tidal friction and
  the Moon's recession (A5.42). The equilibrium tide itself is here, worked from Tier 5's pulls (*The tides*).

## Departures from the spec

1. Gravitation as a scene's choice, beside Tier 4's collisions. The spec says two gravitating bodies that overlap expose
   Tier 4's collision code as deliberately not carried forward. Here a scene chooses both independently: under
   gravitation bodies pass through one another unless the scene also collides them. No preset collides gravitating
   bodies.
2. Estimated truncation under gravitation. Earlier tiers prove every range. Under position-dependent forces Tier 5
   declares an estimate of the truncation, marked as an estimate in A5.6. It checks it against the closed-form circle
   in its tests. Beside it the World proves how far its inputs' ranges and its rounding can carry the run (A5.23 to
   A5.25). On the circle with every input exact the estimate falls 4 parts in $10^4$ short, a strict expected failure.
3. A uniform field still has its calculator. The spec's World steps every body. Here a scene keeps checking each body
   against its closed form whenever one exists, under any integrator. It drops the check only under gravitation (A5.9).
4. No RK4. See *Deliberately left out*.
5. The curl and the divergence at Tier 5. The spec names neither before Tier 11, which forbids a curl and divergence
   field-equation solver. Here dual numbers evaluate the curl and the divergence of a given field at a place, as
   diagnostics. The curl decides whether a force law has a potential, and the divergence shows Gauss's law. The engine
   solves no field equation. The user asked for them (see *Re-openings*).

## The trigger to leave

`tests/test_tier5_tumbling_asteroid.py` asks Tier 5 for what it cannot do. An elongated asteroid, two $10^9 \mathrm{kg}$
lumps joined 100 m apart, drifts past a planet turning end over end once a minute. Gravitation pulls each lump a little
differently. So the asteroid's spin changes: a torque about its centre, from the difference of the pulls. Tier 5's
bodies are points with no orientation, no spin and no moment of inertia.

So the test asks for the asteroid's angular velocity and fails, marked as an expected failure, strictly. Rotation and
rigid bodies are Tier 6's.

## Concepts and code

| Concept | Formal role | Code (layer) |
|---|---|---|
| G | a measured constant with its range | `tier5_gravitation.units.G` (engine) |
| Gravitation | $F = -G m_1 m_2 (x_1 - x_2)/\vert{}x_1 - x_2\vert^3$ | `tier5_gravitation.gravity.force`, `acceleration` (engine) |
| Gravitational potential energy | $U = -G m_1 m_2 / r$ | `tier5_gravitation.gravity.potential_energy` (engine) |
| The potential and the field | $\phi  = -G M / r, a$ scalar field; $g = -\nabla \phi, a$ vector field; $U = m \phi, F = -\nabla{}U$ | `tier5_gravitation.fields.Field.potential_at`, `field_at` (engine); `Scene.potential_at`, `field_at` (simulation) |
| Vector calculus | $\nabla \phi$, div g, curl g, each partial exact by dual numbers, nested for second derivatives | `tier5_gravitation.calculus.partial`, `gradient`, `divergence`, `curl`, `Dual` (engine) |
| A force from its potential | $F = -\nabla{}U$ | `tier5_gravitation.potential.force_from` (engine) |
| Whether a force law has a potential | curl $F = 0$ where $F = -\nabla{}U$ | `Field.curl_at`, `Environment.curl_found`, `Environment.laws` (engine); the laws in the Readings (sandbox) |
| The uniform field, derived | $g = G M / R^2$, its range over 0 to H; remainder $\le  g h^2 / R$ | `tier5_gravitation.gravity.surface_gravity`, `surface_field`, `surface_truncation`, `potential_rise` (engine); `UNIFORM_FIELD_FROM_NEWTON` (preset) |
| The tides | a(point) − a(centre); its first term $(G M / d^3)(3 (u \cdot  r) u - r)$; $H = (3/2)(M / M_E) R^4 / d^3$ | `tier5_gravitation.tides` (engine); `simulation/tide_readings.py`; `simulation/presets/tier5_tides.py` |
| A law of motion for many bodies | accelerations from all positions | `tier5_gravitation.integrators.Law`, `uniform_field`, `fixed_masses`, `mutual_gravitation` (engine) |
| Integrators | explicit Euler, symplectic Euler, velocity Verlet | `tier5_gravitation.integrators.World` (engine) |
| Truncation | proven, or estimated by Richardson's table from shadows at h/2 and h/4 | `World._proven_truncation`, `World._estimated_step`, `World._declared` (engine) |
| The inputs' ranges, carried | $d = \Sigma  u_i e_i + \frac{1}{2} \Sigma  w_{ij} e_i e_j + r$: first and second order by dual numbers, the third bounded over the box | `tier5_gravitation.sensitivity.Sensitivity`, `slopes.slopes`, `slopes.curvature`, `slopes.hessian` (engine) |
| The rest, carried | a parallelepiped that turns with the motion, frozen block by block | `tier5_gravitation.enclosure.Enclosure` (engine) |
| The scene's inputs | each field's G or G M, g, the named forces, stood in for | `Scene._law`, `Scene._forces_on` (simulation) |
| The scene's integrator and gravitation | chosen before a run | `Scene.set_integrator`, `Scene.set_gravitation`, `Scene.world` (simulation); the toolbar (sandbox) |
| A pull as a force | read, drawn, summed into the net force | `Scene.pulls`, `Scene.net_force` (simulation); dashed arrows (sandbox) |
| The system's check | momentum and energy beside their start | `readings.system`, `readings.system_history` (simulation); the Readings and the Energy tab (sandbox) |

## Literature

- MIT 8.01 *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin. Lecture 11, whose recording ends with "Newton's
  Law of Universal Gravitation". Lecture 14, "Escape Velocities - Bound and Unbound Orbits - Circular Orbits - Various
  Forms of Energy - Power". Lecture 22, "Kepler's Laws - Elliptical Orbits - Satellites - Change of Orbits". Lecture 23,
  "Doppler Effect - Binary Stars - Neutron Stars and Black Holes". We quote the titles from the listing at
  archive.org/details/MIT8.01F99. <https://archive.org/details/MIT8.01F99>
- MIT 18.03 *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method for
  y'=$f(x,y)$": forward Euler's first-order error.
  <https://ocw.mit.edu/courses/18-03-differential-equations-spring-2010/>
- MIT 18.085 Computational Science and Engineering I, Fall 2008, Gilbert Strang. The spec's source for discretization,
  the step and its error, which Tier 9 and Tier 13 carry to fields on a grid.
- I. Newton, Philosophiae Naturalis Principia Mathematica, 3rd ed. (London, 1726), translated and annotated by Ian Bruce
  (17centurymaths.com, book3s1.pdf): Book III, Phenomenon IV, the periods and Kepler's and Boulliau's distances, read at
  pp. 728–729. Book I, Props. 15 and 71 (the third law for ellipses; a sphere pulls as a point) we cite from the
  edition's table of contents. We did not read their text here (docs/project/sources/TO_READ.md).
  <http://www.17centurymaths.com/contents/newtoncontents.html>
- H. Cavendish, "Experiments to determine the density of the earth", Philosophical Transactions 88 (1798), 469–526. The
  29 values as tabulated by S. M. Stigler, "Do robust estimators deal with real data?", Annals of Statistics 5 (1977),
  1055–1098, read through the HistData package's Cavendish data frame (Rdatasets, retrieved 2026-10-06). his table on p.
  520 was not read here (docs/project/sources/TO_READ.md). <https://doi.org/10.1098/rstl.1798.0022>
- D. R. Williams, Planetary Fact Sheets, NASA Space Science Data Coordinated Archive
  (nssdc.gsfc.nasa.gov/planetary/factsheet/, retrieved 2026-10-06): the planets' semimajor axes and periods; the Moon's
  rotation and revolution periods. <https://nssdc.gsfc.nasa.gov/planetary/factsheet/>
- J.-L. Lagrange, "Essai sur le problème des trois corps" (1772): the equilateral solution of `TROJAN_ASTEROID`$. I$.
  Newton, A Treatise of the System of the World (London, 1728): the cannon on the mountain.
- E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed. (Springer, 2006), Chapter I, §1: the
  symplectic Euler method and the Störmer–Verlet scheme, and why their energy does not drift.
  <https://doi.org/10.1007/3-540-30666-8>
- A. Chenciner and R. Montgomery, "A remarkable periodic solution of the three-body problem in the case of equal
  masses", *Annals of Mathematics* 152 (2000), 881–901: the figure eight. <https://doi.org/10.2307/2661357>
- E. Tiesinga, P. J. Mohr, D. B.

  Newell and B. N. Taylor, "CODATA recommended values of the fundamental physical constants: 2018", *Reviews of Modern
  Physics* 93 (2021), 025010: G and its uncertainty. <https://doi.org/10.1103/RevModPhys.93.025010>
- MIT 18.02 *Multivariable Calculus*, Fall 2007, Denis Auroux. Lecture 12 (the gradient). Lectures 20 and 21
  (conservative fields; gradient fields and potential functions). Lecture 22 (Green's theorem). Lecture 24 (regions in
  which every loop shrinks to a point).

Lecture 28 (the divergence theorem). Lecture 30 (curl, exactness and potentials
  in space). Lecture 31 (Stokes' theorem). Numbered as the OCW course page lists them.
  <https://ocw.mit.edu/courses/18-02-multivariable-calculus-fall-2007/>
- MIT 18.01 *Single Variable Calculus*, Fall 2006, David Jerison, Lecture 38 (Taylor's series): the expansion of −G M /
  (R + h) in h / R. <https://ocw.mit.edu/courses/18-01-single-variable-calculus-fall-2006/>
- E. Hairer, S. P. Nørsett and G. Wanner, *Solving Ordinary Differential Equations I*, 2nd ed. (Springer, 1993), Section
  I.14: the derivatives of a solution about its initial values and parameters, the variational equation the
  World's first order follows.
- R. J. Lohner, "Enclosing the solutions of ordinary initial and boundary value problems", in E. Kaucher, U. Kulisch and
  C. Ullrich (eds.), *Computer Arithmetic* (Teubner, 1987), 255–286: the parallelepiped that turns with the motion, and
  the wrapping effect it tames.
- R. E. Moore, R. B. Kearfott and M.

  J. Cloud, *Introduction to Interval Analysis* (SIAM, 2009), Section 6.4: the mean value form, the slopes' spread by
  the Hessian.
- N. J. Higham, *Accuracy and Stability of Numerical Algorithms*, 2nd ed. (SIAM, 2002), Chapter 3, Lemma 3.1:
  $\gamma_n$, the rounding of a sum of n terms.
- A. Griewank and A. Walther, *Evaluating Derivatives*, 2nd ed. (SIAM, 2008), Chapter 3: forward-mode differentiation,
  the dual numbers' method. J.

  M. Siskind and B. A. Pearlmutter, "Perturbation confusion and referential transparency" (IFL 2005): why nested
  derivatives need a tag for each seed.
- E. Hairer, S. P. Nørsett and G. Wanner, *Solving Ordinary Differential Equations I*, 2nd ed.

  (Springer, 1993), Section II.8, the asymptotic expansion of the global error in powers of h, in even powers for a
  symmetric method. Section II.9, the extrapolation table that takes its terms out one by one.
- L. F. Richardson and J. A. Gaunt, "The deferred approach to the limit", *Philosophical Transactions of the Royal
  Society A* 226 (1927), 299–361: the extrapolation to a step of zero from runs at several steps.
  <https://doi.org/10.1098/rsta.1927.0008>
- 3rd Conférence Générale des Poids et Mesures (1901), declaration on the unit of mass and the definition of weight: the
  standard acceleration of gravity, $980.665 \mathrm{cm}/\mathrm{s}^2$.
- H. Cavendish, the paper's text read in the scan at <https://archive.org/details/philtrans07861996>: the apparatus (pp.
  469–471), the reduction D = N²/10683 B (pp. 509–511), the result 5.48 and its extremes (pp. 521–522).
- Q. Li and others, "Measurements of the gravitational constant using two independent methods", *Nature* 560, 582–588
  (2018) <https://doi.org/10.1038/s41586-018-0431-5>.
- J. G. Williams, S. G. Turyshev and D.

  H. Boggs, "Progress in lunar laser ranging tests of relativistic gravity", *Physical Review Letters* 93, 261101
  (2004): $\Delta (M_G/M_I)$ of the Earth and the Moon <https://doi.org/10.1103/PhysRevLett.93.261101>.
- B. Luzum and others, "The IAU 2009 system of astronomical constants", *Celestial Mechanics and Dynamical Astronomy*
  110, 293–304 (2011): the Sun's G M <https://doi.org/10.1007/s10569-011-9352-4>.
- G. Petit and B. Luzum (eds.), *IERS Conventions (2010)*, IERS Technical Note 36, Table 1.1: the G M of the Sun, the
  Earth and the Moon <https://www.iers.org/IERS/EN/Publications/TechnicalNotes/tn36>. IAU 2012 Resolution B2: the
  astronomical unit; H. Moritz, "Geodetic Reference System 1980", *Journal of Geodesy* 74, 128 (2000)
  <https://doi.org/10.1007/s001900050278>.
- U. J. Le Verrier, "Sur la planète qui produit les anomalies observées dans le mouvement d'Uranus", *Comptes rendus* 23
  (1846), 428–438. His note with Galle's place, 657–659: the elements, bounds and residuals run in `LE_VERRIERS_PLANET`.
- J. C. Adams, *An explanation of the observed irregularities in the motion of Uranus* (London, 1846; Appendix to the
  Nautical Almanac for 1851), arts. 4, 5, 31, 48, 53 and 57; his abstract, *Monthly Notices of the RAS* 7 (1846), 149.
- G. B. Airy, "Account of some circumstances historically connected with the discovery of the planet exterior to
  Uranus", *Memoirs of the RAS* 16 (1847), 385–414. The Council's report to the annual meeting, same volume, 530–531.
- J. Challis, "Account of observations at the Cambridge Observatory for detecting the planet exterior to Uranus",
  *Monthly Notices of the RAS* 7 (1846), 145–149.
- I. Newton, *The Mathematical Principles of Natural Philosophy*, tr. A. Motte (1729), ed. N.

  W. Chittenden (New York, 1846), Book III, Props. 36 and 37 (pp. 449–452): the Sun's force to move the sea, the Moon's
  from Sturmy's and Colepress's tides; Book I, Prop. 66, Cor. 14. Read in the Internet Archive's text of the 1846
  edition (`simulation/datasets/files/principia_book3_props36_37_motte1846.txt`).
- NOAA CO-OPS, tidal datums (epoch 1983–2001) and harmonic constants for stations 1612340 (Honolulu), 1619910 (Midway)
  and 8410140 (Eastport), retrieved 2026-10-07 (`simulation/datasets/files/noaa_tides/`).
- D. E. Cartwright, *Tides: A Scientific History* (Cambridge, 1999): the history of the equilibrium and dynamic theories
  (the chapters to read are listed in `docs/project/sources/TO_READ.md`).
- MIT 18.01 *Single Variable Calculus*, Fall 2006, David Jerison, Lecture 38 (Taylor's series): the tidal expansion in r
  / d and its remainder.

- Y. Kozai, "The motion of a close earth satellite", *Astron. J.* 64, 367 (1959): the secular and short-period effects
  of $J_2$, eqs. 8 and 11.
- D. Brouwer, "Solution of the problem of artificial satellite theory without drag", *Astron. J.* 64, 378 (1959): the
  second-order secular terms.
- R. H. Battin, *An Introduction to the Mathematics and Methods of Astrodynamics*, rev. ed. (AIAA, 1999), §10.3: Gauss's
  form of the planetary equations.
- W. A. Heiskanen and H. Moritz, *Physical Geodesy* (Freeman, 1967), §2-9: the zonal harmonics of the external
  potential.
- G. Petit and B. Luzum (eds.), *IERS Conventions (2010)*, IERS Technical Note 36, Table $1.1 (J_2, a_E, G M)$ and Table
  $1.2 (\Omega). N. K$. Pavlis et al., *J. Geophys. Res.* 117, B04406 (2012): EGM2008.
- R. W. Orloff, *Apollo by the Numbers*, NASA SP-2000-4029 (2000), and the *Apollo 11 Mission Report*, MSC-00171 (1969):
  the pad and the descent orbit, as `docs/project/plans/mission.md` lists them.
- MIT 16.346 *Astrodynamics*, Fall 2008, Richard Battin, the lectures on perturbations (variation of parameters): the
  node's turn.

## Re-openings

1. The environment: fields with members, each a force or a potential (2026-10-06, the user's environment). The user
   asked that potentials become properties of the environment, each with the bodies registered to it. A scene that shows
   how taking the force as the cause changes what the simulation does. Taking the potential as the fundamental thing
   changes it too. `physics/gravitation/fields.py` adds `Field` with two formulations (A5.12).

It adds `UniformField` and `Gravitation`, and `Environment`. Space has its metric and the fields acting in it, each with
its set of members. Each body gets the sum of the forces of the fields that are on and hold it. A law of motion for a
World (A5.11). Gravitation's force law points along the line between two bodies, its length and direction by the metric.

   Its potential energy is $U = -G m_1 m_2 / r, r$ by the metric. Its force the negative gradient, $-\nabla{}U$, by dual
   numbers. In Euclidean space they agree. 

In taxicab space the force $-\nabla{}U$ of
   $U = -G M m / (|\mathrm{d}x| + |\mathrm{d}y|)$ points along (±1, ±1). Off the line between the bodies: an orbit in
   the potential formulation keeps its energy to 0.2% and loses 1.9% of its angular momentum in 20 s. The same orbit in
   the force formulation keeps its angular momentum to rounding and loses half its energy. `Environment.laws` says which
   laws an environment promises from its fields and metric (A5.13).

   The simulation checks them against the run.

2. The potential, the field and the force, by vector calculus (2026-10-06, the user's correction). The user asked us to
   treat the potential as the scalar field it is. The force is its gradient, and the vector operations built. The force
   is the *negative* gradient: the potential $\phi (x)$, in J/kg, is a scalar field. The field $g = -\nabla \phi$, in
   $m/\mathrm{s}^2 (N/\mathrm{kg})$, is a vector field. 

A body of mass m there has the potential energy $U = m \phi$ and
   the force $F = m g = -\nabla{}U$. `mathematics/calculus.py` adds `gradient`, `divergence`, `curl` and `partial`, of
   any function of a place. Each partial by one dual number seeded along its axis, exact within its range (A5.18).
   `Dual` moved there from `potential.py` and gained a tag for its seed.

   Its parts may be duals of an earlier seed. So a field that is itself a gradient differentiates again.
   $\partial^2\phi /\partial{}x\partial{}y$ for $10^{12} \mathrm{kg}$ at the origin, read at (6, 8) m, comes out
   −0.0961099 J/kg/m² in either order, as $-3 G M x y / r^5$ gives. `potential.force_from(U, x)` is now
   −`gradient(U, x)`; `potential.Dual` and `potential.sqrt` still name the same objects.

3. The curl decides whether a force law has a potential (2026-10-06, the user's correction). The engine read A5.13's
   verdict on energy from the metric's name. The curl decides it: the curl of a gradient is zero wherever $\phi$ is
   twice continuously differentiable, since
   $\partial^2\phi /\partial{}x\partial{}y = \partial^2\phi /\partial{}y\partial{}x$. 

So a force law with a curl anywhere is $-\nabla$ of no potential. And a field whose curl is zero on a region where every
loop can shrink to a point is $-\nabla$ of one (A5.19). `Field.curl_at` computes a field's curl at any place by
`calculus.curl`. `Environment.laws`, given the bodies' places, computes each force law's curl where each of its members
is.

   The taxicab force law's curl at (6, 8) m from $10^{12} \mathrm{kg}$ is $0.0104243 \pm  1.6 \times  10^{-6} 1/s^2$,
   its range clear of zero. So the law is proven the negative gradient of no energy. The energy row of the sandbox's
   laws quotes the number. The Euclidean law's curl agrees with zero. The potential formulation's, taken by nested
   duals, agrees with zero in all three metrics. Off the lines through each body parallel to the axes, where the taxicab
   $\phi$ has a kink.

   In three axes div g agrees with zero 13 m from the mass, Gauss's law in empty space. A flat scene keeps the inverse
   square of space, whose divergence in the plane is $G M / r^3, 0.066743 1/s^2$ at 10 m (A5.20).

4. The uniform field, derived from Newton's law (2026-10-06, the user's question). The user asked how −m g h can be a
   gravitational field. We show how the uniform field follows from the Earth's mass and radius, or named for what it is.
   It is a uniform acceleration field: $\phi  = -g \cdot  x$, zero at the origin, and $U = -m g \cdot  x$. With
   $g = (0, -g)$ pointing down, $U = +m g y$, so m g h at a height h above the origin. The minus sign belongs to the
   vector form, where g points down.

   Near a planet's surface Newton's potential is a constant plus g h to first order in h / R. Here
   $\phi (R + h) = -G M / (R + h) = -G M / R + g h - g h^2 / R + \ldots$. With $g = G M / R^2$, what g h leaves out is
   at most $g h^2 / R$ for $0 \le  h < R (A5.21)$. `gravity.surface_gravity`, `surface_field`, `surface_truncation` and
   `potential_rise` build the field and its bound. For the Earth
   $g = 9.819973 \pm  0.00066 \mathrm{m}/\mathrm{s}^2, G$'s three standard uncertainties (re-opening 6).

A 1 kg ball 490 m up has $m (\phi (R + h) - \phi (R)) = 4811.4169 \pm  0.324 \mathrm{J}$ and
   $m g h = 4811.7870 \pm  0.324 \mathrm{J}, 0.3701 \mathrm{J}$ apart: worked from G × M, each carries G's 67 parts per
   million and their ranges overlap. Worked from the Earth's measured G M, 6 parts in a billion at $3\sigma$, each range
   is below $10^{-4} \mathrm{J}$. The two disagree, and with the bound $g h^2 / R = 0.37008 \mathrm{J}$ declared they
   agree. Built for the heights from 0 to $490 \mathrm{m}, g = 9.819218 \pm  0.00142 \mathrm{m}/\mathrm{s}^2$ holds
   $G M / (R + h)^2$ at every one of them.

5. A preset sets the uniform field beside Newton's law (2026-10-06, the user's question).
   [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON), in its own module
   `simulation/presets/tier5_surface.py`, drops two 1 kg balls side by side from 490 m. One sits in a uniform field
   built by `gravity.surface_field` from the Earth's mass and radius, $9.819218 \pm  0.00142 \mathrm{m}/\mathrm{s}^2$.
   Newton's law pulls the other from an Earth body of $5.972 \times  10^{24} \mathrm{kg}$ centred 6371 km below the
   ground. Each ball belongs to one field.

The engine validates the uniform ball's event at the calculator's 9.99021 ± 0.0029 s.
   Newton's ball, with no calculator, lands at the radial fall's 9.990465 s, in the same window. At 10 s it is 2.5
   cm above the uniform ball, inside the calculator's ± 0.071 m. Under gravitation the World steps every body from its
   nominal values (A5.6).

   So its ranges for both balls, $10^{-7} \mathrm{m}$ or less, hold its integration error alone. The uniform ball's
   calculator carries g's range.
6. Measured constants at three standard uncertainties (2026-10-06, the owner's decision). G and the planets' G M carried
   one standard uncertainty as their range. That range holds the true value about two times in three. The project's
   convention for a measured figure (A0.40, `docs/guides/data.md`) is three. 

G's range is now
   $3 \times  0.00015 \times  10^{-11}$, the Earth's G M's $3 \times  8 \times  10^5 \mathrm{m}^3/s^2$, the Moon's
   $3 \times  10^5 \mathrm{m}^3/s^2 (A5.2)$. Every gravitational range widens with them. Numbers quoted above from runs
   before this change carry the narrower ranges until regenerated.

7. The World's error, carried from its inputs (2026-10-06, the owner's rigour). Under gravitation the World declared one
   estimate, the half-step comparison (A5.6). It stepped every body from its nominal values, so G's range, 67 parts per
   million, stayed out of every body's range. The World now carries how far the run of its inputs' true values can be
   from its own. (The code is in `sensitivity.py`, `slopes.py` and `enclosure.py`; see *The World's error, derived*.)

It has a first-order column for each input wider than $2^{-40}$ of itself (A5.23). It has a second-order column for each
pair. It has a third-order remainder, bounded over every place the run can be in (A5.24). Every rounding, carried in a
parallelepiped that turns with the motion (A5.25). The scene hands it G, each planet's G M, g and the named forces
(A5.26).

   The first version carried the first order alone, its second-order remainder bounded by the slopes' spread over the
   box and added afresh at each step. The closed-form circle of `tests/test_tier5_gravitation.py` came back declared to
   ± 1.29 m after one orbit and failed its bound of 0.5 m. Carrying the second order by nested dual numbers left a
   third-order remainder and brought one orbit to $\pm  1.4 \times  10^{-4} \mathrm{m}$ on x. Three orbits then reached
   ± 6.58 m: the slopes worked over the whole box overstated their spread up to eightfold. The rest fed itself through
   it.

   The spread is now the mean value bound by the Hessian over the box, where it leads. Three orbits declare x to ±
   0.0128 m and the energy to 0.74 %. That test's energy bound, $3 \times  10^{-3} \mathrm{J}$, predates the World's
   carrying G's range, and is now 1 % of the energy. Verlet's second kick took its slopes at the stored places and
   counted their rounding twice, a rule that holds to first order. It now takes them over the places widened by the
   rounding, a bound.

   We check every part against runs in 50-digit arithmetic (`tests/test_tier5_world_error.py`). The truncation stays an
   estimate. It falls 4 parts in $10^4$ short on the circle: with every input exact the circle lies outside its range, a
   strict expected failure. Every preset stepped by the World under G's range now declares wider ranges. Their
   explainers quote the narrower ones until regenerated. In
   [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON) Newton's ball carries G's range, ± 0.033 m at
   10 s.

   The uniform ball g's, ± 0.071 m, which widens its window to 9.98 to 10.00 s. The ball under the pull at the ground
   alone stays 6.3 cm above the calculator's whole range at G's middle. Its own range, G's carried on its own, reaches
   into it.

8. Dual numbers carry sines and cosines (2026-10-06, Tier 10's Lagrangians). Tier 10 takes the derivatives of every
   Lagrangian with an angle in it, a pendulum's $L = \frac{1}{2} m \ell^2 \dot{\theta}^2 + m g \ell  \cos  \theta$, by
   nested dual numbers. The duals knew only arithmetic and the square root. `calculus.sin` and `calculus.cos` apply
   $d \sin  u = \cos  u$ du and $d \cos  u = -\sin  u$ du at every level of a nested dual. `calculus.sqrt` does the same
   for roots.

At the bottom they call Tier 1's series (A1.8) on the angle less its whole turns. They take it with $\pi$'s own range so
that the reduced range holds the exact remainder. $\sin  20 = 0.912945$ from $20 - 6\pi$, past Tier 1's limit of 8 rad
(A1.9). For $f(x) = \sin  x \cos  x$ at $0.7, f' = \cos  1.4 = 0.169967$ and $f'' = -2 \sin  1.4 = -1.970899$, each
exact within its range (`test_dual_numbers_carry_sines_and_cosines_at_two_levels_of_nesting`). A nested dual asks for
the sine of one bottom value many times.

   So the engine keeps each once per value and radius. The exponential and the logarithm of a dual wait for Tier 9's
   proven `exp` and `log` of a quantity. Tier 5 cannot import a later tier, so Tier 10 applies their chain rule itself.

9. The planet does not turn, its bound named (2026-10-06, the plans' decision 9). A5.27's planet was a fixed sphere, and
   nothing said what that leaves out. The Earth turns at 7.292115 × 10⁻⁵ rad/s (IERS Conventions 2010, table 1.2, a
   parameter of GRS80), the Moon once a sidereal month, $2.6616995 \times  10^{-6} \mathrm{rad}/\mathrm{s}$. 

Seen from the turning ground, a body gains a centrifugal pull of $\Omega^2$ times its distance from the axis. At most
   $\Omega^2 r$: $0.0339 \mathrm{m}/\mathrm{s}^2$ at the Earth's ground, $1.23 \times  10^{-5} \mathrm{m}/\mathrm{s}^2$
   at the Moon's. It gains a Coriolis pull of $2 \Omega$ times the part of its velocity across the axis. At most
   $2 \Omega  |v|$: $1.458 \times  10^{-4} \mathrm{m}/\mathrm{s}^2$ for each m/s on the Earth.

   A5.27 now says the planet does not turn and names that bound. `Scene.turning_left_out` gives it for a body as it is
   now, the Readings carry it, and `tools/run_preset.py` prints it beside each body. The ranges are unchanged: they are
   the model's, and the turning is outside the model, named beside it. Measured g already folds in the centrifugal part.
   That is why the standard $9.80665 \mathrm{m}/\mathrm{s}^2$ is less than G M / R² = 9.82022 m/s² (see *The uniform
   field, derived from Newton's law*). Tier 10 lets the planet turn (`docs/project/plans/archive/tier10.md`), and
   Foucault's pendulum and the eastward fall are its measures.

10. Each kind of field read in its own unit (2026-10-06, Tier 11a's charges). `Environment.field_at` summed the reading
    of every acting field into one vector in $m/\mathrm{s}^2$, and `potential_at` summed every potential in J/kg. Tier
    11a's electric interaction is a field of the same environment, read per coulomb: E in $V/\mathrm{m}, \phi$ in volts.
    Beside gravitation the sum would add a newton per kilogram to a newton per coulomb, which the dimensions refuse.
    Each field now names what a test body reads of it, `Field.reads`. 

"Gravitational" is for every field of this tier,
    "electric" for Tier 11a's interaction. `field_at` and `potential_at` take the kind to read and sum the fields of
    that kind alone (A5.12). Two 1 kg bodies of $1 \mu{}C, 1 \mathrm{m}$ apart, read at (0.5, 1) m:
    $g = -9.55 \times  10^{-11} \mathrm{m}/\mathrm{s}^2$ along $y, E = 1.29 \times  10^4 \mathrm{V}/\mathrm{m}$ along y,
    each in its own unit (`tests/test_tier11a_coulomb.py`). The forces a field gives are newtons whatever its kind, so
    `Environment.forces` and the laws are unchanged.

11. Instantaneous action is gravitation's assumption (2026-10-07, Tier 11c). A5.1 read "Forces act instantly at a
    distance". Tier 11c relaxes it for electromagnetism. A change of a charge or a current is felt only when light could
    have carried it (A11.34). The retarded field and the Yee grid hold that. Gravitation keeps it, so A5.1 is now titled
    "Gravitation acts instantly at a distance".

    Its statement says where the engine reads its size: `readings.propagation` gives each scene's crossing ratio. Light's time
    across the bodies over the time in which they move, with the post-Newtonian sizes $(v/c)^2$ and $G M/(r c^2)$ beside
    it, labelled estimates (A11.52). The Earth and Sun read $1.41 \times  10^{-4}, 4.94 \times  10^{-9}$ and
    $1.97 \times  10^{-8}$. The check on A5.1's lines (`gravity.acceleration`, `integrators.mutual_gravitation`) is unchanged. A pull of finite speed is a what if, worked in `physics/electromagnetism/fields_that_move/propagation.delayed_binary`. GW170817 puts gravity's speed within a
    few parts in $10^{15}$ of c (D11c.9).

12. The truncation estimate, Richardson's table to its second column (2026-10-07, Chapter 8's report). The author of the
    book's Chapter 8 found forward Euler's declared place outside the closed-form 10 m circle from the first step. A
    script printed the closed form, the World's place and its range at each step, at 100 steps a period. It showed the
    run outside at all 100 steps for forward Euler.

It showed it outside at 90 steps for symplectic Euler. At the first
    step, on y, the range was $8.5 \times  10^{-5} \mathrm{m}$, all of it G's carried range, and the miss
    $4.1 \times  10^{-4} \mathrm{m}$. The cause was in the estimate.

    The World took the two-run Richardson estimate, $(a - b) 2^p/(2^p - 1)$, axis by axis. Its factor is right. Measured by length, the miss over the estimate tends to 1 as the step shrinks, 1.13, 1.016 and 1.0016 at half a period for
    100, 1000 and 10 000 steps. 

Two things it leaves out made the range miss. The term $D h^q$, the next power, is a
    part in $\omega{}h$ of the error for either Euler, 13 % at 100 steps. And taken axis by axis, an axis where the
    leading term $C h^p$ vanishes declares nothing. On y at Euler's first step both runs reach v h, while the truth lies
    $r \theta^3/6$ short.

    The World now carries a second shadow at a quarter of the step and takes the table to its second column. With the second column's length as the margin on every axis (What each step leaves out, derived there). At 25 to 200 steps a
    period every integrator's range now holds the circle at every step. 

Symplectic Euler's and Verlet's the ellipses of eccentricity 0.5 and 0.8 hold at 100 and 200 steps. So does Verlet's
circle with every input exact, until now a strict expected failure. Forward Euler still escapes its range once its run
has left the orbit, on an ellipse stepped coarsely or on the circle after enough turns. A5.6 names that limit with its
numbers. (Corrected at review: the first statement put the limit at half a radian a step. The circle at 0.13 rad a step
escapes in its ninth period.) The tests that failed before the fix:
`test_every_integrators_declared_place_holds_the_circle_at_every_step`,
`test_every_integrators_declared_place_holds_the_ellipse_at_every_step`,
`test_with_every_input_exact_the_estimate_alone_holds_the_circle_at_every_step` and the scene's
`test_explicit_eulers_reading_holds_the_closed_form_orbit_at_every_step`.

    Every preset stepped by the World under gravitation now declares a different range. It is wider under either Euler and within a part in $10^4$ of the former under Verlet, and explainers quote the former ranges until regenerated. The
    same axis-by-axis two-run estimate is used by later tiers (`simulation/charges.py`, its Boris step, and
    `simulation/lagrangian_systems.py`, A10.10). Each stays with its own tier's re-opening.

13. A planet may turn (2026-10-07, Tier 10's Foucault pendulum). A5.27 kept the planet still and named its turning's
    largest effects as the limit of every ground preset. Foucault's pendulum is the turning itself. So
    `Scene.set_planet(planet, turning=True, latitude=φ)` now turns the planet at its sidereal rate, the Earth's 7.292115
    × 10⁻⁵ rad/s (IERS 2010).

It has the origin at latitude $\phi$, and it refuses latitudes outside $-\pi /2$ to
    $\pi /2 (A5.30)$. The scene's frame stays inertial (A2.10). The turning reaches the systems Tier 10 names in the
    ground's turning coordinates, `"foucault pendulum"` and `"eastward fall"`. They take the scene's planet, rate and
    latitude, and they refuse a still planet.

    Their Coriolis and centrifugal terms come from L (A10.12). The engine refuses a body of the World under a turning planet's pull at the step, because its step holds neither term. The refusal names A5.30 on the line of the check. A5.27's
    statement now reads "The planet does not turn unless A5.30 turns it". The bound it names stands beside every run on
    a still planet, which stays the default.

    On a turning planet the engine refuses a body of the World at the step (A5.30). Released 3 m east at the Panthéon's 48.8462° N. The scene's pendulum swings back after 16.41 s south of its line by the plane's turn. The turn is $\Omega  \sin  \phi_a t (1 - 3a^2/(8L^2)) = 9.00 \times  10^{-4} \mathrm{rad}$, with $\phi_a$ the plumb line's latitude
    (`tests/test_simulation_systems.py::test_a_turning_planet_turns_foucaults_plane_and_refuses_a_body_of_the_world`).

14. The tides, from Tier 5's pulls (2026-10-07, the reviewer's correction). *Deliberately left out* named tides as
    needing a body with a shape. A reviewer found that wrong. 

Newton's equilibrium tide needs the difference of two
    pulls and the Earth's own gravity, both Tier 5's. `physics/gravitation/tides.py` forms the tidal acceleration from
    `gravity.acceleration` (A5.41). It forms the equilibrium range from the tidal potential (A5.42), and *The tides*
    tells it. The line in *Deliberately left out* now names the tides' dynamics, which stay out.

15. A pull given by its G M (2026-10-08, the reviewer's correction). The month run of
    [Spring and neap tides](preset:SPRING_AND_NEAP_TIDES) ended at 0.782106 ± 0.17 m. Its explainer put the range down
    to G. A reviewer found the range an artefact. The preset gave each body as a mass G M / G, from the G M the IERS
    measures.

    The Gravitation field multiplied by G again, so G's 67 parts per million entered each pull twice: once in G and once
    in the mass. Interval arithmetic and the World's first-order columns take the two as independent inputs. We added their errors, which cancel in the product. 

We know the Sun's, the Earth's and the Moon's G M to 2.3 parts in $10^{10}, 6$ in $10^9$ and 6 in $10^8$ at three
standard uncertainties. A single pull among them needs no G. `Scene.add_body` now takes a body by its mass or by its G
M, `gm` in $m^3/s^2$. It takes one of the two (A5.43, cited on the line of the check). `fields.Gravitation.by_gm` gives
each member's pull from its G M where given, `m₁ G M₂ / r²` in the force formulation and `−m₁ G M₂ / r` as the pair
energy.

    G then drops out of the field's parameters where every member is given by $G M$. Each $G M$ becomes an input the World
    seeds with its own range (A5.23). The mass of a body given by G M, G M / G, still carries G's range, into its
    momentum and energy. In its acceleration under gravitation it cancels, $m G M / r^2$ over m, to rounding in the
    World's dual numbers. The nominal run takes every mass at its middle.

    The tide readings (`simulation/tide_readings.py`) take each body's G M where given. The sandbox's form for a new
    body has a field "Or G M" beside the mass, and `SceneCalls.add_body(..., gm=...)` is its call. Every tide preset now
    gives the Sun, the Earth and the Moon by $G M$. The drops and the Earth's centre in
    [The two bulges](preset:TIDAL_FIELD_ROUND_THE_EARTH) are 1 kg masses and stay so. Six hours into the month run, the
    Moon's distance from the Earth reads ± 14 m by $G M$. Most of it is the step's estimated truncation, and ± 763 m with the same bodies given as masses $G M / G$ (`tests/test_tier5_gm_pulls.py`).

    The check G m on the lines of `pair_force` and `pair_energy` stays where a mass is given. We keep the masses-by-G form for the bodies whose mass is what one measures. We precomputed the month run again
    (`python tools/long_runs.py tides SPRING_AND_NEAP_TIDES --every 48`, its seed now holding each body's $G M$): its readings agree with the former run's to the digits quoted. Their ranges fall from ± 0.17 m to ± 0.00053 m at the
    end, 0.00084 m at the widest. The same month at a step of an hour reads within $8.7 \times  10^{-5} \mathrm{m}$ of
    it at every daily row. Richardson's estimate of the half-hour run's step error,
    $2.9 \times  10^{-5} \mathrm{m}$, is now written as an estimate (A5.6, decision 8).

    In the same review the evidence's S2 over M2 sits beside the equilibrium constituents' ratio. 0.4643 ± 0.0046. One percent of it is an estimate of the Sun's perturbation of the Moon's orbit, which the main lines omit. We work it in *S2 and M2, compared like with like* (`tides.main_line`). Where it stood beside the ratio of ranges at one moment, 0.459.

16. A long run, in floats (2026-10-07, Newton's predictions). Halley's comet from 1682 to 1759, Uranus from 1781 to 1846
    and Mercury over a century lie beyond a preset's two minutes of stepping. Four bodies in quantities alone take 3.5
    ms a step. A comet at perihelion asks for a step of a sixteenth of a day.

`long_run.LongRun` steps
    the same law by the same integrator in binary64 floats (A5.29). We estimate its truncation by halving the step, its
    inputs' ranges carried by other runs. The World is unchanged, and stays the only stepper of a scene.

17. The estimate's own check (2026-10-07). The World's estimate (A5.6) knew it would miss once forward Euler's run had
    left the orbit. Nothing reported the miss while a run went on. The declared place missed at step 402 on the 10 m
    circle at 50 steps a period. It missed at step 296 on the ellipse of eccentricity 0.8 at 300 steps, and at step 964
    on one of 0.9 at 1000 steps. The World now carries a shadow at an eighth of the step, takes Richardson's table to
    its third column.

It reads the remainder the margin is to cover as a share of that margin. The World's ranges lose trust from the first
step at which it passes ½ on any body's place or velocity. They stay untrusted until the estimate starts again (When the
estimate fails, derived there). The flag rises at steps 40, 189 and 585 of those runs. That is before the velocity's
range misses (at 226 and 698 on the ellipses) and the place's.

    It stays down on the circle at 100 steps a period under every integrator and on the ellipse of eccentricity 0.5 at 400 under symplectic Euler and Verlet. It rises on two forward-Euler runs whose range holds, named there. (Corrected at review: the first statement read the places alone. The velocity's range missed at steps 130 and 226 before that flag.

The Scene keeps the moment (`Scene.estimate_trust`). `readings.world_estimate` reads it. The Assumptions panel flags
A5.6 there, and `tools/run_preset.py` prints it. The flag rises for `SATELLITE_EULER` from $t = 8820 \mathrm{s}$, its
ranges holding.

The tests written first: `test_the_flag_rises_on_forward_eulers_escapes_before_the_range_misses`
    and `test_the_flag_stays_down_on_the_circle_where_the_range_holds`. The declared ranges are unchanged. The same
    check is open for the later tiers' estimates (`simulation/charges.py`, `simulation/lagrangian_systems.py`).

18. The step's turn (2026-10-08, the flag's second review). The reviewer's sweep found the share σ (re-opening 17) blind
    on close passes. Under Verlet the ellipse of eccentricity 0.95 at 200 steps a period missed at step 196 with
    $\sigma$ at most 0.34. The ellipse of 0.9 at 50 steps at step 49 with $\sigma$ at most 0.38. In both the first step
    turned the body 3.9 and 5.5 rad. All four runs flew out together.

    The World now reads the step's turn $h \kappa$ at the start of every step. $\kappa$ is the pull rate from the slopes of the accelerations. It flags the step once it passes 0.38, half the least radius of Kepler's motion in units of κ
    (The step's turn, derived there; A5.32). Lowering $\sigma$'s limit to 0.3, the other course, leaves the series' divergence unread.

The tests written first: `test_the_turn_flags_the_close_passes_the_remainder_does_not_see` (the
    flag stayed down on both Verlet runs) and the slow sweep
    `test_the_flag_rises_at_or_before_every_miss_on_the_ellipses`. The declared ranges are unchanged. The flag now rises
    on 23 more runs that hold, all named by their turn.

    At the third review (2026-10-08) the least $\kappa  \rho$ became 0.7591, the places alone having read 0.7593. The review set the limit to 0.379, below half of it (0.38 sat above 0.37957), and gave each step its own flag (`World.turn_passed`, `World.steps_past_turn`). The Laws table made to say from when its verdicts rest on untrusted
    ranges. We showed that Verlet's own step meets the mass at $|\omega  h| = \sqrt{2}$ at periapsis, beyond the motion's radius.

The tests written first: `test_each_step_whose_turn_passes_the_limit_carries_its_own_flag` and the two Laws-table tests.
At the fourth (2026-10-08, the owner's approval) we proved the bound, sampled before. `tools/turn_radius.py` covers
every ellipse and place with 70 795 boxes in outward-rounded interval arithmetic, $\kappa  \rho  \ge  0.7591, \rho$
bounded below by every critical value of Kepler's equation, $k \ne  0$ included.

    Hyperbolas, whose critical values on other branches come arbitrarily near, the engine flags with near-radial orbits a
    moment from collision, and run on (`integrators.unproven_orbit`). The check is strict, $h \kappa  < 0.379$. The
    tests written first: `test_the_turn_bound_is_proven_on_every_served_ellipse_and_the_limit_sits_under_half_of_it`,
    `test_a_step_is_flagged_at_the_limit_itself` and
    `test_an_orbit_outside_the_proof_is_flagged_from_its_first_step_and_runs_on`.

19. A planet centred, oblate and turning (2026-10-10, the mission plan's R5 and R7). A5.27 put the planet's centre
    straight below the origin, a sphere. A5.30 refused a body of the World under a turning planet. An orbit about the
    whole planet, its node turned by the Earth's bulge. 

A pad carried east by the turning needed neither restriction. `Scene.set_planet(planet, centred=True)` puts the planet's
centre at the origin (A5.27 restated; its potential −G M/r, zero far away). It has no closed form following its members.
Its pull turns through a whole turn round an orbit (A5.28, `PlanetField.approximable` false on the line that sets it).
`Scene.set_oblateness(2)` gives a centred Earth its $J_2$ (A5.46).

`PlanetField(..., centred=True, degree=2)` takes
the pull $-\nabla \Phi$ by the calculus's gradient or by the same gradient worked by hand. It refuses a planet below the
origin or one that does not hold its $J_2$. `set_planet(..., turning=True, centred=True)` turns it about z at its
sidereal rate (A5.45).

    A5.30's refusal now reads the frame on the line of its check and lets a centred scene's bodies run, since that frame
    is inertial. `Scene.ground_place`, `planet_angle` and `planet_fixed` give a place on the ground with its velocity. The turning frame's reading of a body (`physics/rotation/planet_frame.py`); `physics/gravitation/oblate.py`
    holds the node's rate, and `physics/rotation/nodes.py` its reading from a run. 

The tier boundary: the turning frame and the node line are cross products of a place with a velocity, an angular
momentum and a rotation. Those are Tier 6's concepts (the architecture test refuses "cross" in a Tier 5 file). So those
two modules live in Tier 6 and Tier 5 keeps the field, the rate and the scene's switches. The tests written first:
`test_a_parking_orbit_node_drifts_7_6_degrees_a_day`, `test_a_body_in_orbit_of_a_turning_centred_earth_runs` (refused
before by A5.30) and `test_cape_canaverals_ground_is_carried_east_at_408_metres_a_second`
(`tests/test_tier5_oblate.py`). Left: the Earth's rotation angle on a date (R6), the Moon's $J_2$ and $C_{22}$, the
ephemeris bodies.

20. Pulls that cancel, and hyperbolas (2026-10-10, A5.32). In [Escape speed](preset:ESCAPE_SPEED) the two probes' pulls
    on the Earth cancel at the start. The Earth's own crossing rate $|(J v)_E| / |a_E|$ read infinite at step 1 and
    0.095 and 0.045 /s at steps 2 and 3, three false flags. The pull rate now reads each pair by its own crossing rate
    $|J_{\mathrm{ij}} (v_i - v_j)| / |a_{\mathrm{ij}}|$.

It takes $a_{\mathrm{ij}} = -\lambda_\perp  d$ from the block
    $J_{\mathrm{ij}}$ and its trace (`integrators.pair_pull`). It divides each body's own term by the sum of the sizes
    of its pull's parts. The run's turn is 0.0351 and the engine flags no step of the first 60.

    The test written first: `test_pulls_that_cancel_on_a_body_leave_its_turn_to_its_pairs`. The engine extended the bound to every hyperbola, radial escapes included. Only the nearest collision pair, ±ic, lies on the motion's branch, so $\rho  = \sqrt{M^2 + c^2}$. `tools/turn_radius.py --hyperbolas` clears 0.7591 with 479 boxes and three lemmas (On a hyperbola, above).

`unproven_orbit` flags a parabola and the ellipses' near-radial corner alone. The tests written first:
`test_the_turn_bound_is_proven_on_every_hyperbola`,
`test_the_hyperbola_box_and_corner_bounds_lie_under_every_place_they_cover` and
`test_only_the_nearest_collision_pair_lies_on_the_hyperbola_s_branch`. On the sweep every miss is still flagged at or
before it. The four forward-Euler runs whose orbit turns unbound, flagged before by the orbit's flag, the share $\sigma$
flags before their misses.

    The steps flagged fall from 9825 to 305.

21. The cached series checks its argument's dimension first (2026-10-13, rigour sweep S2). `_series` in
    `mathematics/calculus.py` cached results by `(name, angle.value, angle.radius)` without the dimension. So
    `sin(Quantity(0.5))` would later return the cached result for `sin(Quantity(0.5, METRE))`, violating A1.9's
    requirement that angles be dimensionless. The key still holds no dimension;
    `require(angle, DIMENSIONLESS, "an angle")` now runs before the lookup (A1.9). 

So a cached result is never returned for an argument that is not a plain number. The test written first:
`test_cached_sine_still_checks_dimension` (`tests/test_tier5_calculus.py`). A search of every cache in `engine/` (cache
key assignments and dictionary cache patterns). It found that the `_DECIMALS` cache in
`tier0_kinematics_scalar/quantity.py` correctly keys by `(significand, place, dimension)`. Every other cache
(`_DIMENSIONS`, `_TABLES` in `tier12_thermodynamics/ising.py`, and `sensitivity.py`'s `_flat`) uses non-Quantity keys
(integers, tuples of booleans, or pairs of floats from internal fields).

22. The whole-steps tolerance derived from the roundings (2026-10-13, rigour sweep S13 of
    `docs/notes/rigor/archive/tier5_calculus_audit.md`, R6). The check that a duration is a whole number of steps of h
    (A5.29) compared |count h - duration| in floats. Against a bare 1e-9 |duration| + 1e-9 it had no derivation and was
    loose. At $h = 0.001 \mathrm{s}$, a duration of 1 s with $10^{-10}$ of itself added passed. Each of h and the
    duration is the float nearest an exact value: h*, and D* $= n h$*.

(A decimal typed, or a period over several
    steps.) So each lies within half an ulp of it. Then |duration - n h| ≤ (ulp(duration) + n ulp(h)) / 2.
    `long_run.whole_steps(h, duration)` compares the two sides as exact integers in units of $2^{-1074}$, the least
    subnormal.

So no rounding enters the check. It refuses no whole-steps pair. It accepts beyond the floats' reach only where h or the
duration is a power of two, by at most a quarter of the bound. It refuses a negative duration (A5.29: time only steps
forward), which before ran no steps in silence.

The test written first is
`test_a_long_run_tolerance_for_whole_steps_is_rigorous`. It refuses the $10^{-10}$ offset. It accepts 0.1 s and 0.3 s,
whose float product is 0.30000000000000004, and one ulp above 1 s at 0.001 s, and it refuses two.

20. A body inside a body's radius (2026-12-01, the rigour sweep's finding on `numerics/orbit-widening`). NEWTONS_CANNON,
    run with its stop cleared, let the 3 km/s shot fall through the Earth. It reaches 519 km from its centre at 37.7
    km/s, pulled by the Earth as a point mass. Newton's shell theorem (Principia, Book I, Section XII, Props. 70-73). 

It gives a uniform sphere's pull outside it as $G M / r^2$, as if its mass were at the centre. Inside it, the pull is
the mass within the body's place, falling linearly to zero at the centre. So the point-mass pull is wrong for r < R, and
nothing refused the run. The registry had no record of the limit: no assumption stated the outside surface.

    The only check of a radius was A5.42's (the tides' source outside the planet). We add A5.47 to `physics/assumptions/tier5.py` with the limit r ≥ R, the attracting body's radius. The engine enforces it in `Gravitation.forces` through `Gravitation._outside` on the line that checks a member's place against another member's radius. The check reads `enforce("A5.47", r.lower >= radius.upper, ..., lift=PRECONDITION)`, and its message names both bodies, the separation's range and the radius. A body with no radius is a point and is never checked. The scene's
    radii and names reach the field through `Gravitation.by_radius`, from `Scene._by_gm`, as the G M's do.

    A5.47 is a bend of the universe (`simulation/bends.py`, a switch, ours off): a scene that bends it takes the
    point-mass pull inside a radius. The field's `inside_allowed` reads the bend in `_inside_changed`. Left out: the
    planet's pull of a `set_planet` scene (A5.27), a sphere whose height is the ground's (A5.21), which the check does not cover here. The energy readings that read `potential_energy` at places inside a radius, which the check covers only where the forces are. Tests written first: `tests/test_tier5_inside_a_planet.py`.

    Source: Newton, *Principia*, Book I, Section XII, Props. 70-73 (Motte's translation).

23. The reach of a bent power (2026-12-12, the showcase worlds, decision S3 of
    `docs/project/plans/action_language.md`). A bent power n of A5.3 gives the pull G m1 m2 / r^2 (R / r)^(n - 2) with
    R = 1 m, the module constant `REACH`, so a planetary world under the inverse cube pulls 10^-10 of Newton's at
    10^10 m and nothing orbits. `Gravitation.reach` holds R, `REACH` by default; `Scene.set_gravitation(on, reach)`
    sets it (A5.3, checked a positive length), and the language's `gravitation` row takes it as the block slot
    `reach`. Our inverse square does not read R. The action's pair potential (decision A7.1) reads the same R.
