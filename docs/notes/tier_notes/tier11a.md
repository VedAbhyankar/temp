# Tier 11a: charges, static fields and the Lorentz force

Two pith balls of 1 g hang from one point on threads 0.5 m long. Give each 50 nC and they spread to 7.54988° from the
vertical, 0.131389 m apart. Tier 10 cannot say why: it has no charge, and its balls hang straight down. Its second
failure is sharper. Two protons leave one place at the same moment with opposite velocities.

Every Lagrangian of Tier $10, L = T - U(q)$, gives both the force $-\nabla{}U$ at that place, so both paths bend the
same way. In a magnetic field they bend opposite ways ([Tier 10's trigger: opposite curves](preset:OPPOSITE_CURVES)). A
force that depends on the velocity has no potential $U(q)$ of the places alone.

This tier adds charge, the field a charge makes, the field a current makes, and the force both fields exert on a moving
charge. Every field is the field of the sources where they are now, the instantaneous field of Tier 5's gravitation
carried to electromagnetism (A11.8).

## Charge and Coulomb's law

### Two kinds of charge, and a total that is kept

Rubbed amber and rubbed glass attract each other, and two pieces of either repel. So there are two kinds of charge,
called positive and negative, and like charges repel. In every process known the total stays constant: a charge lost
here appears there. A body's charge is a property like its mass, some coulombs of either sign (A11.1). Millikan's drops
carried whole multiples of one charge, e. The engine lets a charge be any number of coulombs and leaves the quantization
to the presets that measure it ([Millikan's drop held still](preset:MILLIKANS_DROP)).

The coulomb is an ampere second, and the ampere is a base dimension beside the metre, the second, the kilogram and the
kelvin (A0.41). The derived units follow: a volt is a joule per coulomb, $\mathrm{kg} \mathrm{m}^2/(s^3 \mathrm{A})$; a
tesla is a newton per coulomb per metre per second, $\mathrm{kg}/(s^2 \mathrm{A})$. The sandbox prints them by name, V
and T.

### Why the inverse square

Draw the field of a charge as lines leaving it, their number fixed by the charge. Through a sphere of radius r they
spread over $4\pi  r^2$, so their density, the field's strength, falls as $1/r^2$. In symbols, the flux of E through any
closed surface S is the charge inside over $\epsilon_0$,

    ∮_S E · dA = Q_inside / ε₀,

which is Gauss's law, and at each place div $E = \rho /\epsilon_0$. For a point charge, symmetry makes E radial and
equal over the sphere, so $E \cdot  4\pi  r^2 = q/\epsilon_0$ and $E = q/(4\pi  \epsilon_0 r^2)$. The force on a second
charge is Coulomb's law,

    F₁₂ = k q₁ q₂ (x₁ − x₂)/|x₁ − x₂|³,   k = 1/(4π ε₀),

equal and opposite on the two charges and along the line between them (A11.3).

The engine writes the constants once (A11.2). The speed of light $c = 299 792 458 \mathrm{m}/\mathrm{s}$ and the
elementary charge $e = 1.602176634 \times  10^{-19} \mathrm{C}$ are exact since 2019. The magnetic constant
$\mu_0 = 1.25663706127(20) \times  10^{-6} \mathrm{N}/\mathrm{A}^2$ comes from a measurement (CODATA 2022, the record of
Tier 0's re-opening 20) and carries its range. The engine derives

$$
k = (\mu_0/4\pi) c^2 = 8.98755178618 \times  10^9 N m^2/C^2
$$

and

$$
\epsilon_0 = 1/(\mu_0 c^2) = 8.8541878188 \times  10^{-12} F/m,
$$

so that $\epsilon_0 \mu_0 c^2 = 1$ holds within the ranges.

[Like charges push apart](preset:LIKE_AND_UNLIKE) sets two bodies of 1 kg and $+1 \mu{}C$ each 1 m apart. Each feels
$k q^2/r^2 = 8.98755$ mN. The sandbox reads $(8.98755 \pm  4.1 \times  10^{-12})$ mN on each, opposite. Released, they
part. Their Coulomb energy $k q^2/r = 8.98755$ mJ turns kinetic: at 10 s they are 1.728492 m apart, each moving at
6.1546 cm/s. The kinetic 3.7879 mJ and the Coulomb 5.1997 mJ sum to 8.98755 mJ. Far apart, each would move at
$\sqrt{k q^2/m} = 9.4803 \mathrm{cm}/\mathrm{s}$.

### Coulomb's balance, 1785

Coulomb hung a light needle from a fine silver wire, a small pith ball at one end, and brought a second ball to touch
it. Both charged, the balls repelled, and he turned the wire's top by a micrometer to push them closer. A twisted wire's
torque is proportional to its twist, so the twist measures the force. His three trials with like charges (D11a.1,
`simulation/datasets/electrostatics.py`):

| Trial | Separation | Torsion measured | Inverse square, angles as distances | Inverse square, chord and arm |
|---|---|---|---|---|
| 1 | 36° | 36° | 36° (the scale) | 36° (the scale) |
| 2 | 18° | 144° | 144.00° | 145.89° |
| 3 | 8½° | 575½° | 645.76° | 656.34° |

Coulomb read the separation angle as the distance. The balance's geometry gives the chord between the balls,
$2 \ell  \sin (\theta /2)$. A torque arm of $\ell  \cos (\theta /2)$, so under the inverse square the torsion grows as
$\cos (\theta /2)/\sin^2(\theta /2)$. Trial 2 agrees with the law to 1.3%. Trial 3 falls 12.3% short of the
chord-and-arm prediction. Coulomb compared 575½° with 576°, the torsion the law gives at 9°, and set the shortfall down
to charge leaking away during the trial.

The memoir prints no uncertainty. Half a unit of the last digit, ±0.5° on 575½°, would put trial 3 more than a hundred
standard deviations from the law. That is a verdict on the printed digits, which say nothing of the balance's scatter.
The dataset holds each trial twice.

As printed, it is a statement with no verdict, and with $a \sigma$ estimated from
the trials' scatter about the chord-and-arm law. Its scale comes from fitting all three (two degrees of freedom left).
The logarithmic residuals scatter by 7.24%, so trial 3 carries σ = 41.7° and lies $1.15\sigma$ below the fitted law.
That $\sigma$ measures how well three trials share one scale.

It cannot test the law, and the dataset draws no verdict from it (DATA.md, rule 3). A charge kept at 93.64% through
trial $3, \sqrt{575.5/656.34}$, brings it into line.

### The null test: a shell with nothing inside

The law's sharpest test is a null one. Inside a uniformly charged shell the field is exactly zero when, and only when,
the force falls as $1/r^2$. Take a force $1/r^{2+\delta}$. A point charge's potential is then
$k q r^{-(1+\delta)}/(1 + \delta)$. Integrating over a shell of radius R and charge Q, ring by ring, the potential at a
distance r < R from the centre is

$$
\phi(r) = k Q [(R + r)^{1-\delta} - (R - r)^{1-\delta}] / (2 R r (1 + \delta)(1 - \delta)).
$$

At $\delta  = 0$ the bracket is 2r and $\phi  = k Q/R$ everywhere inside: no field. For a small $\delta$, expand
$(R \pm  r)^{1-\delta} = (R \pm  r)(1 - \delta  \ln (R \pm  r))$ to first order. With $x = r/R$ and

$$
g(x) = (1 + x) \ln (1 + x) - (1 - x) \ln (1 - x),
$$

    φ(r) ≈ (k Q/R) (1 − δ g(x)/(2x)) + (terms constant in r),

so the field is $E_r = -d\phi /\mathrm{d}r = (k Q/R^2) \delta  f'(x), f(x) = g(x)/(2x)$. Since
$g'(x) = 2 + \ln (1 - x^2)$,

    f′(x) = (x g′(x) − g(x)) / (2x²).

At $x = \frac{1}{2}$:

$$
g = 1.5 \ln  1.5 - 0.5 \ln  0.5 = 0.954771, g' = 2 + \ln  0.75 = 1.712318,
$$

and $f'(\frac{1}{2}) = (0.856159 - 0.954771)/0.5 = -0.197225$. The field at R/2 points inward for $\delta  > 0$, of size
$0.197225 \delta  k Q/R^2$. Each bound on $\delta$ bounds the field:

| Experiment | Bound on $\lvert\delta\rvert$ | Field at R/2, in $k Q/R^2$ |
|---|---|---|
| Cavendish, 1773 | 1/50 | 3.956 × 10⁻³ (exact; the first-order $3.944 \times  10^{-3})$ |
| Maxwell and MacAlister, 1877 | 1/21600 | $9.131 \times  10^{-6}$ |
| Plimpton and Lawton, 1936 | $2 \times  10^{-9}$ | $3.94 \times  10^{-10}$ |
| Williams, Faller and Hill, 1971 | $\delta  = (2.7 \pm  3.1) \times  10^{-16}$ | agrees with $\delta  = 0$ at $0.87\sigma$ |

The plan for this tier gave $5.0 \times  10^{-10}$ at Plimpton and Lawton's bound; the derivation above gives

$$
0.197225 \times  2 \times  10^{-9} = 3.94 \times  10^{-10},
$$

and the closed form, differentiated numerically at $\delta  = 2 \times  10^{-9}$, gives $3.943 \times  10^{-10}$. This
note corrects the plan's figure.

[No field inside a charged shell](preset:CAVENDISHS_SHELL) puts a test charge of +1 nC at R/2 inside a shell of
$+1 \mu{}C$ and radius 0.1 m. It reads a force of (0, 0) N and stays at rest for 1 s. Its evidence rows set
$\delta  = 0$ beside the three bounds, each "allowed".
[A universe where the force falls as $1/r^2.02$](preset:COULOMB_EXPONENT_BENT) bends the exponent to Cavendish's bound
(A11.18). The scene's bent law is $k q (r_0/r)^\delta /r^2, r_0 = 1 \mathrm{m}$, so the field at R/2 is
$3.956 \times  10^{-3} \times  k Q/R^2 \times  (r_0/R)^\delta  = 3.956 \times  10^{-3} \times  8.98755 \times  10^5 \mathrm{V}/\mathrm{m} \times  1.04713 = 3722.9 \mathrm{V}/\mathrm{m}$.
The sandbox reads a push of $3.72295 \mu{}N$ inward, and the probe has moved to 4.81544 cm at 1 s.

The evidence rows read "allowed" by Cavendish's bound, at the bound, and "excluded" by Maxwell's (432 times past it) and
by Plimpton and Lawton's $(10^7$ times). Cavendish's apparatus would have found charge on his inner sphere in such a
universe.

$\delta  = 0$ has a deeper reading. A photon of mass $m_\gamma$ would make the potential
$e^{-r/\lambda}/r, \lambda  = \hbar /(m_\gamma  c)$. The solar wind's magnetic field out to Pluto bounds $m_\gamma$
below $10^{-18} \mathrm{eV}, \lambda$ above 1.3 AU (D11a.6). A claim of the Particle Data Group's listing, its source to
read. No scene the engine holds sees a departure.

### Gravitation's twin

| | Gravitation (Tier 5) | Electrostatics (Tier 11a) |
|---|---|---|
| Source | mass m, always positive | charge q, either sign |
| Force | $-G m_1 m_2 \hat{r}/r^2$ | $+k q_1 q_2 \hat{r}/r^2$ |
| Like sources | attract | repel |
| Field | $g = -G M \hat{r}/r^2$, in N/kg | $E = k Q \hat{r}/r^2$, in N/C |
| Potential | $\phi  = -G M/r$, in J/kg | $\phi  = k Q/r$, in V |
| Between two protons | $G m_p^2 = 1.867 \times  10^{-64} N m^2$ | $k e^2 = 2.307 \times  10^{-28} N m^2$ |

The two laws share one geometry: a conserved source whose lines spread over a sphere's area. Between two protons the
electric force is $k e^2/(G m_p^2) = 1.2356 \times  10^{36}$ times the gravitational. `coulomb_force` is a
near-duplicate of `gravitational_force`, by the spec's rule against a generic inverse-square class before a third such
force exists.

Tier 5's environment holds fields with members. The electric interaction is such a field, read per coulomb where
gravitation reads per kilogram. Tier 5's `Environment.field_at` summed every field into one vector in $m/\mathrm{s}^2$.
Beside a field in V/m it would add a newton per kilogram to a newton per coulomb. Each field now names what it reads.
The environment sums each kind apart (A5.12, a logged re-opening of Tier 5).

[A universe where like charges attract](preset:LIKE_CHARGES_ATTRACT) turns the sign (A11.18). The two $+1 \mu{}C$ bodies
fall together, and at 6 s are 0.629278 m apart, each moving inward at 7.2765 cm/s: $\sqrt{k q^2 (1/r - 1/r_0)/m}$. They
would meet at 8.284 s. In such a universe charge clumps without limit, as mass does in ours; in ours unlike charges pair
off and atoms are neutral.

## The field and its potential

E at a place is the force a small test charge at rest there would feel, per coulomb, in V/m. A static E has no curl: its
circulation round any loop is the work round the loop, which a static arrangement of charges cannot supply. So E is the
negative gradient of a potential, $E = -\nabla \phi, \phi$ in volts, and Tier 5's dual numbers give the gradient exactly
within its range (A11.5). Fields superpose: the field of two charges is the sum of their fields (A11.4). Maxwell's
equations in vacuum are linear. The domain of superposition ends near the field

$$
m_e^2 c^3/(e \hbar) = 1.32 \times  10^{18} \mathrm{V}/\mathrm{m},
$$

where quantum electrodynamics makes the vacuum respond.

[Lines that leave + and end on −](preset:DIPOLE_FIELD_LINES) sets +1 nC and −1 nC 0.2 m apart. On the axis between them
E points from + to −: at the midpoint $2 k q/(0.1 \mathrm{m})^2 = 1797.51 \mathrm{V}/\mathrm{m}$. The field layers
sample $E, \phi, B$ and A on a grid (A11.16). A grid of at most 16 cells a side keeps each sample's range. A finer one
keeps the middles alone, for drawing, and each sample says which.

The engine traces field lines from the + charge by
fixed steps along E, the midpoint rule, and equipotentials by marching squares across $\phi$. They serve drawing, with
no physics claimed of them. Every line that leaves the + charge ends on the − charge or runs off the region drawn. The
equipotentials cross the lines at right angles.

### No trap for a charge

In empty space $\phi$ obeys Laplace's equation, $\nabla^2\phi$ = −div $E = 0. A$ function whose Laplacian is zero equals
the average of its values on any sphere round a point. So it has no minimum in empty space: a charge among fixed charges
sits at a saddle at best (Earnshaw, 1842). At the centre of a square of four like charges. The square's symmetry makes
the two curvatures in its plane equal, so $\phi_{\mathrm{xx}} = \phi_{\mathrm{yy}} = -\phi_{\mathrm{zz}}/2$. The
potential curves up equally along every direction in the plane and down across it, twice as steeply.

The plan for this tier placed the saddle in the plane, a probe returning along a side and leaving along a diagonal. The
symmetry forbids it: at second order the curvature in the plane is the same in every direction.
[No stable trap of charges](preset:EARNSHAWS_SADDLE) is a scene in space. Four fixed corners of $+1 \mu{}C$ at (±0.1,
±0.1, 0) m hold two probes of 1 g and +1 nC.

The probe moved 1 mm along x reads a force of $6.35413 \mu{}N$ back toward
the centre. The probe moved 1 mm along z reads $12.7094 \mu{}N$ away from the plane, twice as hard, as Laplace's
equation needs. At 0.6 s the first has swung back to 0.0583 mm. The calculator's

$$
1 \mathrm{mm} \times  \cos (2.5207 \times  0.6) = 0.0584 \mathrm{mm},
$$

and the second has left to 4.304 mm, 1 mm × cosh(3.5650 × 0.6). Matter is stable for reasons this tier lacks: charges in
motion, and quantum mechanics.

## Currents and the magnetic field

### A current turns a needle

In 1820 Ørsted saw a compass needle beside a wire swing across the wire's line when a current ran (D11a.7). Biot and
Savart found the push on a pole falling as 1/d from a long wire (D11a.8), and Ampère found currents pushing currents
(D11a.9). Their summary is the field of a current element I dl,

    dB = (μ₀/4π) I dl × r̂/r²,

at right angles to the element and to the line to the place, falling as the inverse square. Summed along a long straight
wire it gives $\mu_0 I/(2\pi  d)$ round the wire. Biot and Savart's 1/d from an inverse square law through the geometry
of the line. The engine holds a straight segment in closed form. It holds a circular loop by the complete elliptic
integrals K and E, computed by the arithmetic-geometric mean with proven ranges (A11.10).

It holds a magnet as a point
dipole (A11.11) and a slowly moving charge (A11.9). In a flat scene a source lies in the plane and B is the number $B_z$
across it. The engine refuses a source whose field would leave the plane (A11.7).

[Ørsted's needle under a wire](preset:OERSTEDS_NEEDLE) puts a wire of 1.619 A, 200 m long, 0.01905 m (three quarters of
an inch) above a needle. A horizontal field of $17 \mu{}T$. Its field is a chosen nominal value; Copenhagen's 1820
geomagnetic field stays unread (D11a.14). The needle lies along the sum of the Earth's field and the wire's, tan δ = B_w/B_h = 0.99985, δ
= 44.996°.

The report by Ørsted gives about 45° (D11a.7, no uncertainty printed, so no verdict). At twice and four times the
distance the sandbox reads 26.56° and 14.03°: $\tan  \delta$ falls as 1/d.
[Biot and Savart's 1/d](preset:WIRE_FIELD_FALLS_AS_ONE_OVER_R) walks seven probes from 1 cm to 0.64 m away from a wire
of 200 m and 10 A: B d reads $2.00000 \times  10^{-6} T m$ at every one within $2.0 \times  10^{-5}$. The wire's
finite length $(d/100 \mathrm{m})^2/2$, and for a wire of 1 m the same probes read 0.9998 down to 0.6156 of it, the ends
coming into view.

A force on a wire is the force on its moving charges.
[Ampère: parallel currents attract](preset:PARALLEL_CURRENTS_ATTRACT) lets a proton move at 1000 m/s with a wire's
current of 1000 A at 0.1 m: $q v B = 3.20435 \times  10^{-19} \mathrm{N}$ toward the wire. The same force away from it
for a proton against the current. A stream of n protons a metre is a current $I_2 = n q v$.

The force on a metre of it
is $I_2 B$. $\mu_0 I_1 I_2/(2\pi  d)$ for long wires, $2.00000000109 \times  10^{-7} \mathrm{N}/\mathrm{m}$ at 1 A and 1
m with CODATA 2018's $\mu_0$, and for two segments of 1 m 1 m apart 82.8427 nN. Ampère's own measurements were nulls,
and the register holds the finding without a figure (D11a.9).

### Lines that close

Every source of B is a current. The field lines of a current element are circles round its line: they close. So the flux
of B through any closed surface is zero, div $B = 0 (A11.9)$. Then B is the curl of a vector potential A. Div B = div
curl $A = 0$ wherever A is twice continuously differentiable. It follows from the equality of mixed partial derivatives.
Tier 5 used it for curl grad $\phi  = 0$, and nested dual numbers compute it here.

[A universe with a magnetic pole](preset:MONOPOLE_CONE) adds a source of B as a charge is of E:
$B = (\mu_0/4\pi) g \hat{r}/r^2, g = 1000 A m, 1 \mathrm{T}$ at 1 cm (A11.18). The force on a proton is at right angles
to $\hat{r}$, so $d^2(r^2)/\mathrm{d}t^2 = 2v^2$ and $r^2 = r_0^2 + v^2 t^2$ for a start with v across $\hat{r}$. The
proton runs on a cone with its apex at the pole: after 1000 steps, 104.397 ns, it is 1.4456 cm from the pole. The
calculator's $\sqrt{1 + 1.04397^2} \mathrm{cm} = 1.4456 \mathrm{cm}$, its speed $10^5 \pm  1.6 \mathrm{m}/\mathrm{s}$.
No vector potential gives this B everywhere. The sandbox refuses to draw A. The engine has found no pole.

## A force that does no work

A charge moving at v in fields E and B feels the Lorentz force (A11.6),

    F = q (E + v × B).

The magnetic part is at right angles to v, so its power vanishes for every v:

    P = q (v × B) · v = 0,

since a triple product with a repeated vector is zero. A magnetic field turns a charge and keeps its speed. The charges
panel reads each charge's magnetic power, and the reading agrees with zero. Tier 5's promise of energy (A5.13) holds
where every force is the negative gradient of an energy. It extends to a force at right angles to the velocity (A11.17).
The Laws table names it.

[A proton turned by one tesla](preset:CYCLOTRON_ORBIT) runs a proton at $10^6 \mathrm{m}/\mathrm{s}$ across 1 T. The
constant turning force q v B is a circle's, $m v^2/r = q v B$:

$$
r = m v/(q B) = 1.04397 \mathrm{cm}, \Omega  = q B/m = 9.57883 \times  10^7 \mathrm{rad}/\mathrm{s},
$$

and the period $2\pi  m/(q B) = 65.5945$ ns, the same at every speed. That is why Lawrence's cyclotron could kick a
proton across one gap at a fixed frequency.

[A magnetic force with a part along v](preset:MAGNETIC_FORCE_DOES_WORK) gives the force 1% of its size along v (A11.18).
The speed then grows as $\mathrm{d}v/\mathrm{d}t = 0.01 \Omega  v$, by $e^{0.01 \Omega  t}$: after two turns the proton
moves at $1.13404 \times  10^6 \mathrm{m}/\mathrm{s}$. The calculator's $e^0.125799 = 1.13405$ times its start. Its
energy has grown from $8.36311 \times  10^{-16} \mathrm{J}$ to $1.07554 \times  10^{-15} \mathrm{J}$. The Laws table
reads energy not promised and names the cause.

[A twisted field turns a proton and keeps its speed](preset:MAGNETIC_FORCE_DOES_NO_WORK) puts a proton among the circles
of a wire of 2000 A . A uniform 10 mT lies across them. So that B turns from place to place. At the start
$B = (0.01, 0.004, 0) T$, and q v × B with $v = (0, 2, 3) \times  10^4 \mathrm{m}/\mathrm{s}$ is
$(-1.92261, 4.80653, -3.20435) \times  10^{-17} \mathrm{N}$, whose power is
$2 \times  10^4 \times  300 - 3 \times  10^4 \times  200 = 0$ in q times m T/s.

After 1000 steps, $50 \mu{}s$, the path
has turned through every direction. The speed's nominal value, 36055.5128 m/s, holds to $10^{-15}$ of its start. Its
proven range has grown to 1.7%. The Laws table still reads energy kept.

### The force from a Lagrangian

Why a force should depend on the velocity at all is relativity's answer. What one observer calls a magnetic force
another, moving, calls electric (Tier 13b). Within Tier 11a the answer is Lagrange's. The Lorentz force has a potential
after all, one that depends on the velocity:

    U = q φ − q v · A,   L = ½ m v · v − q φ + q v · A.

The Euler–Lagrange equation $d/\mathrm{d}t(\partial{}L/\partial{}v) = \partial{}L/\partial{}x$ gives, component by
component, with $\partial{}L/\partial{}v = m v + q A$ and $\mathrm{d}A/\mathrm{d}t = (v \cdot  \nabla)A$ for a static A,

    m a + q (v · ∇)A = −q ∇φ + q ∇(v · A),

and since

$$
\nabla (v \cdot  A) - (v \cdot  \nabla)A = v \times  (\nabla  \times  A),
$$

    m a = q (−∇φ + v × curl A) = q (E + v × B).

Tier 10 holds $U(q, t)$ of the places alone (A10.15). `physics/electromagnetism/charge/lagrangian.py` puts q v · A into
the kinetic function Tier 10 takes by hand and $q \phi$ into $U$. Tier 10's Euler–Lagrange equations, with nested dual
numbers supplying every derivative, then return the Lorentz force. For a proton at (0.01, 0.02) m moving at
$(10^6, 3 \times  10^5) m/\mathrm{s}$ in $E = 1000 \mathrm{V}/\mathrm{m}$ along x and $B = 1 \mathrm{T}$ with
$A = \frac{1}{2} B \times  r$, the accelerations agree with $q(E + v \times  B)/m$ within their ranges.

They are (2.88323 × 10¹³,
−9.57883 × 10¹³) m/s² (`tests/test_tier11a_lagrangian.py`). The momentum conjugate to x is $p = m v + q A$: the quantity
a symmetry keeps. Tier 10's trigger failed for want of A.

## Four motions in fields

### The drift in crossed fields is blind to the charge and the mass

In E across B a frame moving at $u = E \times  B/B^2$ sees the electric field $E + u \times  B = 0$ and a pure B, in
which every charge circles. So every charge drifts with the frame (Galileo's change of frame, valid while
$u \ll  c). [E$ across B: a drift blind to charge and mass](preset:DRIFT_IN_CROSSED_FIELDS) releases an electron from
rest in 1000 V/m across 0.01 T. It runs cycloids $2 m E/(|q| B^2) = 0.1137 \mathrm{mm}$ high, 3.5724 ns apart, and after
three it is at 1.07194 mm, at rest within its range at the cusp: $u t = 10^5 \mathrm{m}/\mathrm{s} \times  10.7174$ ns
$= 1.07174 \mathrm{mm}$, the $0.2 \mu{}m$ beyond it Boris's phase lag at $\Omega  \mathrm{d}t = 0.05$.

### The radius is the mass

[Neon's two isotopes, sorted by a magnet](preset:MASS_SPECTROMETER) sends ions of 20 u and 22 u at
$10^5 \mathrm{m}/\mathrm{s}$ into 0.1 T. They run circles of 20.729 cm and 22.802 cm. Neon 22 lands at 45.6031 cm after
half a turn, a diameter from the start.

### A balance of two forces measures a speed

[Thomson's balance of E and B](preset:THOMSONS_TUBE) sets plates of $10^4 \mathrm{V}/\mathrm{m}$ and coils of 1 mT
across an electron at $10^7 \mathrm{m}/\mathrm{s}$. The forces read $1.60218 \times  10^{-15} \mathrm{N}$ each way. The
electron goes straight for 5 cm: $v = E/B$. With the speed known, the deflection by E alone gives e/m. Thomson found m/e
the same for every gas and every cathode metal, about a thousandth of the hydrogen ion's (D11a.10).

The source holds his tables, and CODATA's $e/m_e = 1.75882001076 \times  10^{11} \mathrm{C}/\mathrm{kg}$
stands in their place. The charges panel flags this electron: $\beta  = 0.0334$ is past the scene's Newtonian limit of
0.01. The bound $1 - 1/\gamma  = 5.56 \times  10^{-4}$ stands printed beside it (A11.14).

### A balance of the weight weighs a charge

[Millikan's drop held still](preset:MILLIKANS_DROP) holds a drop of $3.7699 \times  10^{-15} \mathrm{kg}$ carrying 3 e
in the Earth's pull, $g = 9.82022 \mathrm{m}/\mathrm{s}^2$ below the origin, by plates of
$m g/(3 e) = 7.70226 \times  10^4 \mathrm{V}/\mathrm{m}$. The electric force reads
$3.70213 \times  10^{-14} \mathrm{N}$, and the drop stays at the origin, its velocity
$(0 \pm  5.3 \times  10^{-9}) m/\mathrm{s}$. Millikan's e of $1913, (4.774 \pm  0.009) \times  10^{-10}$ esu, converted
at $1 \mathrm{C} = 2 997 924 580$ esu, is $(1.592435 \pm  0.003002) \times  10^{-19} \mathrm{C}$: 0.61% below the SI's
exact e. Millikan calls the ± an estimated limit of uncertainty (p. 143), so its $\sigma$ is
$a/\sqrt{3} = 0.001733 \times  10^{-19} \mathrm{C}$, and his e lies $5.621\sigma$ from the SI's: it disagrees (D11a.11).
His drops fell at Stokes's terminal speed, and the viscosity of air he took was too low; the X-ray measurements of the
1930s raised e. The source gives the viscosity he used (D11a.15).

### A field that grows holds a charge

[A magnetic bottle: one proton held, one let out](preset:MAGNETIC_BOTTLE) puts two coils of radius 0.5 m and 150 kA, 2 ×
1.7154 a apart, on one axis. $B_0 = 0.0481568 \mathrm{T}$ at the middle and 0.192626 T in a coil's plane. The axis's
greatest field, 0.192636 T, lies 3 mm inside that plane, a mirror ratio of 4.00018. A charge whose gyroradius is small
beside the length over which B changes keeps μ = m v⊥²/(2B) (Jackson ch. 12). The engine keeps the speed, so it turns
back where

$$
B = B_0/\sin^2\alpha_0 (\mathrm{closed}_{\mathrm{form}}.\mathrm{mirror}_{\mathrm{turning}}_{\mathrm{field}})
$$

and escapes only inside the loss cone, asin √(B₀/B_max) = 29.9993°. The proton launched at 45° turns at z = 0.4497 m
(the axis value for $2 B_0$ is 0.44992 m). Its $\mu$ within $2.4 \times  10^{-4}$ of
$8.6875 \times  10^{-17} \mathrm{J}/\mathrm{T}$ through $19 \mu{}s$, and is back at the middle moving the other way. The
one launched at 25° passes the coil's plane near $11.5 \mu{}s, 1.369 \mathrm{m}$ from the middle at $19 \mu{}s$. The run
needed one logged re-opening of this tier.

The loop's field at a place carrying a step's range $(10^{-7} \mathrm{m})$,
the AGM refused it. K and E are now bounded by their values at the two ends of m's range (A11.10).

### Three motions in one run

[A proton in a dipole's field: gyration, bounce and drift](preset:AURORA) puts a dipole of $2.2 \times  10^5 A m^2$ at
the origin. $(B_0 = 0.022 \mathrm{T}$ on its equator at 1 m, pointing along −z) and a proton of
$5 \times  10^4 \mathrm{m}/\mathrm{s}$ at 40° to the line through (1, 0, 0), a gyroradius of 1.5251 cm. To first order
in that radius over the scale of B the proton circles its line in $2.9816 \mu{}s$. It bounces to the latitude where
$B = B_0/\sin^2 40\circ  = 2.4203 B_0, 26.249\circ, z = 0.35576 \mathrm{m}$, in $73.68 \mu{}s$ a bounce, and drifts
round the dipole. The run, 2567 steps and $77 \mu{}s$.

It crosses the equator at $37.845 \mu{}s$ and $75.664 \mu{}s$, a
bounce 2.69% longer than the guiding centre's $73.683 \mu{}s$. It turns at
$z = \pm 0.3760 \mathrm{m}, 0.0202 \mathrm{m}$ beyond the calculator's mirror, and drifts 3.1° east each half bounce,
1.4 km/s against 2.82 km/s at the equator. The gap is the gyroradius. The theory wants the guiding centre's pitch angle.

The preset sets the proton's, at the outermost point of its circle, moving with the curvature drift
$v_c = 3 (\rho /L) v\parallel^2/v\perp  = 2088.5 \mathrm{m}/\mathrm{s}$. In the frame of that drift the gyration speed
is $v\perp  - v_c$. So the guiding centre's pitch angle is 36.94°, whose bounce is $75.491 \mu{}s$: to first order a gap
of $1.597 \rho /L = 2.44$%, and the rest, 0.23%, of second order. Halving the step moves the crossing by $0.006 \mu{}s$,
as $\mathrm{d}t^2$. A field 16 times stronger, $\rho /L = 0.095$%, brings the gap to 0.153%.

The explainer derives the term and runs each check. Its numbers are a scaled-down choice: the Earth's moment and
distance are not in the register.

## The step that turns a velocity

A force that depends on the velocity breaks the leapfrog of Tier 5. Velocity Verlet needs the force at the new place
before the engine knows the new velocity. Boris's step (1970) splits the electric kick from the magnetic turn (A11.12):

```
v⁻ = v_(n−½) + (q E/m)(dt/2)
t = (q B/m)(dt/2),   s = 2t/(1 + t²)
v′ = v⁻ + v⁻ × t,   v⁺ = v⁻ + v′ × s
v_(n+½) = v⁺ + (q E/m)(dt/2),   x_(n+1) = x_n + v_(n+½) dt.
```

The turn from $v^-$ to $v^+$ keeps the speed exactly in exact arithmetic and turns by
$2 \mathrm{atan}(\Omega  \mathrm{d}t/2)$ in place of $\Omega  \mathrm{d}t$. In a uniform B with no E the orbit is a
regular polygon, known in closed form (`lorentz.boris_orbit`). Its vertices lie on a circle
$\sqrt{1 + (\Omega  \mathrm{d}t/2)^2}$ times the true one. It falls behind by
$\Omega  \mathrm{d}t - 2 \mathrm{atan}(\Omega  \mathrm{d}t/2) a$ step.

| $\Omega  \mathrm{d}t$ | Radius too large by | Phase lag a step | Phase lag a turn |
|---|---|---|---|
| 0.1 | $1.2492 \times  10^{-3}$ | $8.3209 \times  10^{-5} \mathrm{rad}$ | $5.228 \times  10^{-3} \mathrm{rad}$ |
| 0.01 | $1.2500 \times  10^{-5}$ | $8.3332 \times  10^{-8} \mathrm{rad}$ | $5.2359 \times  10^{-5} \mathrm{rad}$ |

In the cyclotron, at $\Omega  \mathrm{d}t = 0.01$, the proton returns after 629 steps to $(70.69, -0.24) \mu{}m$ moving
at (999977 ± 0.36, −6771 ± 52) m/s. Boris has turned it $629 \times  2 \mathrm{atan}(0.005) = 6.289947 \mathrm{rad}$.
The exact circle's $\Omega  t = 6.290009 \mathrm{rad} (\Omega  \mathrm{d}t = 0.0100000145)$ would leave $v_y$ at
$-6823.7 \mathrm{m}/\mathrm{s}, 5.24 \times  10^{-5} \mathrm{rad}$ and 52 m/s away. The scene's own estimate, a shadow
run at half the step (A5.6), puts ±52 m/s on $v_y$: it finds the closed form's lag. Relativity makes the true period
longer by $\gamma$, and Newton's mechanics leaves out $2\pi (1 - 1/\gamma) = 3.4955 \times  10^{-5} \mathrm{rad}$ a turn
at $\beta  = 0.00333564$. At this step, Boris's lag is 1.5 times what the Newtonian model itself leaves out (A11.14).

In the scene the engine steps a charged body by Boris apart from Tier 5's World, as Tier 9's springs hold theirs
(A11.15). Its other forces, its weight, the planet's pull at its new place and its named forces, join the electric kick.
The engine refuses a charge on a spring, or in gravitation between bodies.

## Two moving charges and Newton's third law

A charge moving slowly at v makes the field $B = (\mu_0/4\pi) q v \times  \hat{r}/r^2$ at a place $\hat{r} r$ away. Take
$q_2 = 1 \mu{}C$ at the origin moving along y at $10^6 \mathrm{m}/\mathrm{s}$. Take $q_1 = 1 \mu{}C$ at (−1, 0) m moving
along x at $10^6 \mathrm{m}/\mathrm{s}$, toward q₂ (Feynman, *Lectures* Vol. II, ch. 26). $q_1$'s field at $q_2$ is
zero, since $v_1$ points along the line between them, so $q_2$ feels no magnetic force. $q_2$'s field at $q_1$ points
across the plane, and $q_1$ feels
$k q_1 q_2 \beta_1 \beta_2/d^2 = 8.98755 \times  10^{-3} \mathrm{N} \times  1.11265 \times  10^{-5} = 1.00000 \times  10^{-7} \mathrm{N}$
along −y. The two forces are neither equal, nor opposite, nor along the line, and the pair's momentum changes with no
outside force (A11.13).

[Two moving charges and Newton's third law](preset:THIRD_LAW_FAILS) reads them from the sandbox:
$(0, -1 \times  10^{-7} \pm  4.5 \times  10^{-17}, 0) N$ on $q_1$ and none on $q_2$ at the start. Bodies of
$10^6 \mathrm{kg}$ so that no force changes the motion, and $1.2 \times  10^{-7} \mathrm{N}$ and
$1.3 \times  10^{-8} N a$ tenth of a microsecond later, neither along the line between them. The scene makes them as no
pair. With `set_magnetism_between_charges(True)` it withholds momentum and angular momentum and names the cause (A11.17,
A2.18, a logged re-opening of Tier 2). Tier 11c finds the missing momentum in the field.

## In the sandbox

A scene of two or three axes with a body that has a mass offers the Charges page among the Readings. It lists each
charged body with its charge, its electric and magnetic forces (the magnetic power reads 0 W within its range, A11.6).
It also gives its speed over c with the Newtonian flag (A11.14) and every law bent (A11.18). Its controls are Scene
calls: a body's charge (`set_charge`, blank takes it away), Coulomb's push between charges (`set_electrostatics`) the
magnetism between moving charges (`set_magnetism_between_charges`).

The sandbox adds a source by kind, with its numbers
typed in a row in SI units. The code is in (`simulation/inputs.py`, `add_source`, which makes the Scene's own
`add_point_charge`, `add_shell`, `add_uniform_electric_field`, `add_uniform_magnetic_field`, `add_wire`, `add_loop` or
`add_magnet` call). The sandbox takes a source away with `remove_source`. The engine offers the page in any scene of two
or three axes that has a body with a mass.

So that the sandbox can set the first charge from it. Three layers draw over the plane or the solid, from the Show
menu's "Charges and currents". The lines of E, leaving the + charges, a shell or a uniform field (crimson, an arrowhead
along E).

The equipotentials, nine evenly spaced values of $\phi$ between the 5th and 95th percentile over the box. It lies in the
plane through the box's middle in space. And the lines of B, closing round wires and through loops and magnets and
leaving poles (blue). On a flat scene, the sense of B as dots (toward the viewer) and crosses (away), by the axes of
A1.10. A charged body dragged in the view moves the lines at once: every field is that of its sources where they are now
(A11.8).

The engine traces the lines from the scene's own fields by fixed steps, from nominal samples. A layer that cannot finish
in 3 s says which lines it left out (A11.16). The numbers a person reads are the page's, with their ranges.
`simulation/charge_drawing.py` traces them and `viz/charge_overlay.py` paints what it returns. So the viz package
computes no field.

The Energy page needed one logged re-opening of Tier 9's reading (A9.18). The system's energy took kinetic energy alone
where no field acted and no spring held anything. So a scene of charges alone dropped the pair energy,
$(1/2) \Sigma_i q_i \phi_j$ summed over $i \ne  j$. That is $k q_1 q_2/r$ for each pair taken once, with $q \phi$ of
each fixed source beside it and no self energy. [Like charges push apart](preset:LIKE_AND_UNLIKE) and
[Earnshaw's saddle](preset:EARNSHAWS_SADDLE) read their energy as broken.

The check now counts the charges among what
holds energy, beside the fields and the springs (`simulation/readings.py`, `_system_energies`). Two $1 \mu{}C$ charges 1
m apart start at 8.98755 mJ. Both presets read their energy kept (A11.3, A11.17;
`tests/test_tier11a_current_presets.py`). A scene with no charge reads as before.

## What the model leaves out

Fields that change in time and the currents they drive are Tier 11b's. Fields that take time to arrive, the retarded
field and radiation, are Tier 11c's. Until then every field is that of the sources where they are now (A11.8). Its error
against the retarded field is bounded there.

Matter that polarizes and conducts is Tier 11d's. A magnet here is a given
dipole. Speeds near c are Tier 13b's: the engine reads every charge's $\beta$ and flags it past 0.01 (A11.14).

## The first measurements, run

Two experiments of this tier are presets of their own apparatus and their printed numbers
(`simulation/presets/tier11a_history.py`, the figures in `simulation/datasets/charges_history.py`).

[Coulomb's balance, three trials of 1785](preset:COULOMBS_BALANCE) sets each trial as Coulomb did. A pin's charge
touches two equal pith balls. Each takes half (A11.89): $2.83498 \times  10^{-10} \mathrm{C}$, the charge whose push
across the 4-pouce arm at 36° is the 1/3400 grain Coulomb's calibration gives for 36° of twist,
$1.53412 \times  10^{-7} \mathrm{N}$. At 18° and 8½° the pushes read $6.21689 \times  10^{-7} \mathrm{N}$ and
$2.79696 \times  10^{-6} \mathrm{N}$, twists of 145.887° and 656.340° against his 144° and 575½°.

[Millikan's drop No. 6, falling and rising](preset:MILLIKANS_DROP_FALLING_AND_RISING) gives a drop of $2.76 \mu{}m$
Stokes's drag with Cunningham's slip,

$$
\zeta  = 6\pi  \eta  a/(1 + A l/a) (A11.88),
$$

with Millikan's $\eta  = 1824 \times  10^{-7}$ poise, $l/a = 0.034$ and $A = 0.874$. It falls 10.21 mm in 11.825 ± 0.025
s, beside the mean of his eighteen readings, (11.8819 ± 0.0077) s: agrees. Charged with 18, 24 and 21 e in 318 050 V/m,
it rises in 76.675, 21.975 and 34.125 s, against his 80.708, 22.366 and 34.748 s. With his own e the same arithmetic
gives 80.342, 22.349 and 34.971 s: his viscosity and his e are one consistent set. The rise, a small difference of two
large forces, magnifies the 0.6% between his e and the SI's sevenfold.

Geiger and Marsden's Table II is now traced (`GEIGER_MARSDEN`). For gold, $N \sin^4(\phi /2)$ reads 28.8 at 150° and
rises to 38.4 at 15°, the trend the paper calls "somewhat systematic". From 150° to 45° it stays within 27.5 and 31.2
while N grows 43-fold. A preset of their beam waits on a step that adapts to the nucleus. At
$2.06 \times  10^9 \mathrm{cm}/\mathrm{s}$ an $\alpha$ particle passes gold within 26 fm, and at a fixed step each
particle takes about $10^4$ steps.

## Reference

### Assumptions

| Id | Title |
|---|---|
| A11.1 | Charge is a property of a body |
| A11.2 | The constants of electromagnetism are written once |
| A11.3 | Coulomb's law |
| A11.4 | Fields superpose |
| A11.5 | A static E is the negative gradient of a potential |
| A11.6 | The Lorentz force |
| A11.7 | In a flat scene B lies across the plane |
| A11.8 | Fields are those of the sources where they are now |
| A11.9 | B from currents by Biot-Savart |
| A11.10 | Functions with proven ranges |
| A11.11 | A magnet is a point dipole |
| A11.12 | Charges are stepped by Boris |
| A11.13 | Magnetic forces between moving charges are no equal and opposite pair |
| A11.14 | Charges are slow |
| A11.15 | Charges and sources are named and changed at any moment |
| A11.16 | The field layers are readings, and field lines are drawing |
| A11.17 | The laws the charges promise |
| A11.18 | A what if is flagged in every reading |
| A11.88 | A drop in a gas feels Stokes's drag with Cunningham's slip |
| A11.89 | Two equal balls that touch share their charge equally |

Each appears in full in `physics/assumptions/tier11a.py` and `simulation/assumptions.py` (TIER11A_ASSUMPTIONS). The code
enforces each, citing its id on the line of the check, and the tests check it.

### Measured results and their verdicts

| Measurement | Theory | Verdict |
|---|---|---|
| Millikan's $e, 1.592435 \times  10^{-19} \mathrm{C}$, his limit ± 0.003002 read as $\sigma  = 0.001733 (p. 143)$ | the SI's exact e | disagrees, $5.621\sigma$ |
| Cavendish's $\vert \delta \vert  < 1/50$ | $\delta  = 0$ | allowed |
| Maxwell and MacAlister's $\vert \delta \vert  < 1/21600$ | $\delta  = 0$; $\delta  = 1/50$ | allowed; excluded, 432 times the bound |
| Plimpton and Lawton's $\vert \delta \vert  < 2 \times  10^{-9}$ | $\delta  = 0$; $\delta  = 1/50$ | allowed; excluded, $10^7$ times the bound |
| Coulomb's three trials | the inverse square through the balance | no verdict: $\sigma$ estimated from the trials' own scatter, 7.24% |

### Left out

Thomson's tables of 1897 and the geomagnetic field at Copenhagen in 1820 are unread and stay out of the datasets
(`docs/project/sources/TO_READ.md`). The presets the plan names and this tier has not built: `PITH_BALLS` $(a$ charge on
a joint, which the engine refuses, A11.15). CYCLOTRON_ACCELERATES (the Scene has no field that changes in time before
Tier 11b). RUTHERFORD_GOLD_FOIL (an $\alpha$ particle of 5 MeV crosses 0.1 nm in $6.4 \times  10^{-18} \mathrm{s}$ and
turns within 45 fm: at a fixed step that is about $4 \times  10^5$ steps a particle). `COULOMBS_BALANCE` holds the balls
where the balance held them and reads the twist from the push: the torsion fibre is Tier 9's. The engine refuses a
charge held by a spring $(A11.15).$ `OERSTEDS_NEEDLE` has three marked places for a needle and not a pivoted magnet.

The Scene holds no magnet that turns. So the engine reads the needle's angle from B at its place (the torque on a dipole
is in `physics/electromagnetism/charge/dipole.py`). The sandbox cannot yet drag a source (a wire, a loop, a magnet, a
shell). A charged body can, and the lines follow it.

### Departures from the plan

1. The Scene steps charges by Boris apart from Tier 5's World (`simulation/charges.py`), so Tier 5's environment
   receives no velocities. Its re-opening is the separation of field kinds (A5.12).
2. Earnshaw's saddle falls across the plane of the square. In the plane the curvature is the same in every direction
   (above).
3. The field at R/2 at Plimpton and Lawton's bound is $3.94 \times  10^{-10} k Q/R^2$; this note corrects the plan's
   $5.0 \times  10^{-10}$ (above).

### Re-openings

- atan2 refuses a range across the negative x axis (A11.10), rigour sweep S1.
- atan's series counts the rounding of each coefficient 1/n (D2 of `docs/notes/rigor/archive/tier11a_audit.md`, Tier 11a
  sprint 1). `_atan_term` divides the power by n. Tier 0's division widens the quotient by half an ulp unless it is
  exact. Where the series multiplied by the rounded float 1/n as if it were exact (A11.10, A0.8).

### The triggers to leave

`tests/test_tier11a_triggers.py` holds two strict expected failures: a magnet pushed into a ring drives no current in it
(Tier 11b's trigger). A charged gas has no temperature (Tier 12's).

### Concept to code

| Concept | Code |
|---|---|
| Coulomb's law, the electric interaction | `physics/electromagnetism/charge/coulomb.py` |
| The shell, point charges, uniform E | `physics/electromagnetism/charge/electrostatics.py` |
| Wires, loops, dipoles, slow charges; A | `physics/electromagnetism/charge/magnetic.py`, `elliptic.py` |
| The Lorentz force and Boris | `physics/electromagnetism/charge/lorentz.py`, `charged_world.py` |
| The force from a Lagrangian | `physics/electromagnetism/charge/lagrangian.py` |
| Closed forms: cyclotron, drift, mirror, Rutherford | `physics/electromagnetism/charge/closed_form.py` |
| Charges in the Scene | `simulation/charges.py`, `Scene.set_charge` and its kin |
| Field layers, lines, equipotentials | `simulation/charge_readings.py` |
| The datasets | `simulation/datasets/electrostatics.py`, `electron.py` |

### Literature

- MIT 8.02, Electricity and Magnetism, Walter Lewin, Spring 2002: Lecture 1 (electric charge, Coulomb's law), Lecture 3
  (electric flux, Gauss's law), Lecture 4 (the electrostatic potential, equipotentials), Lecture 5 (electrostatic
  shielding), Lecture 11 (the magnetic field, the Lorentz force), Lecture 13 (moving charges in magnetic fields: cyclotrons,
  mass spectrometers), Lecture 14 (the Biot–Savart law).
- R. P. Feynman, R. B. Leighton and M.

  Sands, *The Feynman Lectures on Physics*, Vol. II: ch. 4 and 5 (electrostatics, Gauss's law, no stable equilibrium).
  Ch. 13 and 14 (magnetostatics). Ch. 15 (the vector potential). Ch. 26 (the forces between moving charges). Ch. 29
  (charges in electric and magnetic fields).
- D. J. Griffiths, *Introduction to Electrodynamics*, 4th ed. (2017), ch. 2, 3 and 5; J. D.

  Jackson, *Classical Electrodynamics*, 3rd ed. (1999), ch. 1, 5 (§5.5, the loop by elliptic integrals) and 12 (the
  Lagrangian of a charge).
- J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
- C.-A. Coulomb (1785); J. C. Maxwell (ed.), *The Electrical Researches of the Honourable Henry Cavendish* (1879); I.
  Falconer, arXiv:1608.01520; S.

  J. Plimpton and W. E. Lawton, *Phys. Rev.* 50, 1066 (1936); E.

  R. Williams, J. E. Faller and H. A.

  Hill, *Phys. Rev. Lett.* 26, 721 (1971); R. A. Millikan, *Phys.

  Rev.* 2, 109 (1913); S. Earnshaw, *Trans. Camb. Phil. Soc.* 7, 97 (1842).
