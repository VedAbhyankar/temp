# Tier 15b: geodesics in the Schwarzschild metric

## The trigger

Mercury's perihelion advances about 5600 arcseconds a century from the moving equinox. Precession of the
equinoxes accounts for $5025.645 \pm 0.50$ of it, and the planets for $531.54 \pm 0.69$ (Clemence, Rev. Mod. Phys.
19, 361 to 364, 1947, Table 2, as Berche and Medina print it, arXiv:2402.04643). The observed advance less
the precession is $574.10 \pm 0.65$. What no planet accounts for is $42.56 \pm 0.94$ arcseconds a century.

In Tier 5's vocabulary: the Sun and Mercury on Newton's law form a closed ellipse, so their perihelion does not advance
(0″). With every planet, the residual is $42.56 \pm 0.94$, a disagreement of 45 standard uncertainties. The test is
`tests/test_tier15b_trigger.py`. Its first run failed for want of the geodesic orbit. The trigger passes now, with the
Schwarzschild orbit's advance at 42.98″ a century, $0.45\sigma$ from the residual.

Le Verrier (Comptes rendus 49, 379, 1859) found 38″ a century unexplained, and Newcomb (Astronomical Papers
1, 1882) 43″. Einstein's 1915 orbit gives the residual's value from the field equations of gravitation.

## Einstein's 1915 computation

Einstein, "Erklärung der Perihelbewegung des Merkur aus der allgemeinen Relativitätstheorie", Sitzungsberichte der
Königlich Preussischen Akademie der Wissenschaften, 18 November 1915, pp. 831 to 839. Schwarzschild's paper on the field
of a point mass (Sitzungsberichte 1916) cites it as the "Sitzungsberichte vom 18. November 1915" (German Wikisource, the
Schwarzschild article's record). The brief gives the page range. Nobody has yet read the Academy's volume.

Einstein's result for the advance per revolution, first order in GM/c²: $6\pi$GM/($c^2 a(1 - e^2)$). Numerically
for Mercury, with the Sun's GM and a and e from the table below, 42.98″ a century.

## The orbit equation, from the metric

The Schwarzschild metric, equatorial plane $\theta = \pi/2$, with $r_s = 2$GM/c²:


$$
\mathrm{ds}^2 = -(1 - r_s/r) c^2 \mathrm{dt}^2 + \mathrm{dr}^2/(1 - r_s/r) + r^2 d\phi^2.
$$


The motion of a body with no force on it is a geodesic, a path of extremal proper time $\tau$. Two quantities
are conserved, because the metric does not depend on t or $\phi$:


$$
E = c^2 (1 - r_s/r) \mathrm{dt}/d\tau, L = r^2 d\phi/d\tau,
$$


per unit mass, E in $m^2/s^2$ and L in $m^2/s$ (A15b.1). The normalisation $\mathrm{ds}^2 = -c^2 d\tau^2$ gives


$$
-(1 - r_s/r) c^2 (\mathrm{dt}/d\tau)^2 + (\mathrm{dr}/d\tau)^2 /(1 - r_s/r) + r^2 (d\phi/d\tau)^2 = -c^2.
$$


Substituting for $\mathrm{dt}/d\tau$ and $d\phi/d\tau$, with Ê = $E/c^2$, and writing $u = 1/r$, so that du/

$$
d\phi = -(\mathrm{dr}/d\tau)/L:
$$


$$
(\mathrm{du}/d\phi)^2 = (Ê^2 c^2 - c^2)/L^2 + (r_s c^2/L^2) u - u^2 + r_s u^3.
$$


This is the first integral, A + B u − u² + $r_s u^3$ with A = (Ê²c² − c²)/L² and $B = 2$GM/L². Differentiating in $\phi$
and dividing by 2 du/$d\phi$ gives the orbit equation:


$$
u'' + u = \mathrm{GM}/L^2 + 3\mathrm{GM} u^2/c^2.
$$


The Newtonian part is GM/L²: its solution is the ellipse

$$
u = (\mathrm{GM}/L^2)(1 + e \cos \phi),
$$

so the orbit closes. The term 3GM $u^2/c^2$ is the whole of the relativistic effect. Relative to GM/L² it is
3(GM/$c^2p$)(pu)², with GM/$(c^2p) = 2.7 \times 10^{-8}$ and pu = 1 + e at perihelion, so about $1 \times 10^{-7}$. This
is why the advance is small.

The initial state: at perihelion, $u(0) = (1 + e)/p$ with $p = a(1 - e^2)$, $u'(0) = 0$, and L² = GM p. The engine
(`orbit.perihelion_state`) sets A from the first integral at that point.

## The method and its error

The orbit equation is a second-order ODE in $\phi$, written as two first-order equations for (u, $w = u'$):


$$
u' = w, w' = -u + \mathrm{GM}/L^2 + (3\mathrm{GM}/c^2) u^2.
$$


Classical Runge–Kutta, order 4 (`orbit.rk4_step`). Its global error over a fixed span in $\phi$ is C h⁴ + O(h⁵). The
source is Hairer, Nørsett and Wanner, Solving Ordinary Differential Equations I, Chapter II, on Runge–Kutta methods,
where the classical RK4 is the order-4 method.

The perihelia are the points where w passes from positive to not positive. The cubic Hermite interpolant of w over the
step places each one. Its end slopes are the orbit equation's own w' (`perihelion._hermite_crossing`).

Step doubling declares the run's error (A15b.4). With $\Delta(h)$ the advance per revolution at step h and $\Delta(h/2)$
at h/2, the estimate of the error of $\Delta(h/2)$ is $(\Delta(h/2) - \Delta(h))/(2^4 - 1)$. This is an estimate,
labelled as one: it is not a bound. The first integral's residual, w² − (A + Bu − u² + $r_s u^3$), is the energy check;
it stays at rounding, below $2 \times 10^{-15}$ relative over a revolution.

## The runs' numbers

One revolution, $a = 0.387$ au, $e = 0.2056$, the Sun's GM from IAU $2015 (1.32712440041 \times 10^{20} m^3/s^2)$:

| Run | Advance per revolution |
|---|---|
| Closed form, $6\pi$GM/($c^2 a(1 - e^2)$) | 0.1035423″ |
| RK4 at 2000 steps a revolution | 0.1035433″ (1.0 × 10⁻⁵ relative) |
| RK4 at 4000 steps a revolution | 0.1035423″ (9 × 10⁻⁸″ from the closed form) |
| Newtonian twin at 4000 steps | $6 \times 10^{-8}''$ (the integrator's floor on a shift of 0) |

The step-doubling estimate for the 4000-step run is $6.5 \times 10^{-8}''$, and the agreement lies within it and the
floor together (`tests/test_tier15b_orbit.py`).

Mercury has $a = 0.38709927$ au and $e = 0.20563593$ (JPL, Standish and Williams, Table 1, J2000 epoch; the repository's
copy is `simulation/datasets/files/jpl_approx_pos.txt`). The run takes 415 revolutions a century at 4000 steps each,
with a 2000-step run for the step doubling (`MERCURY_PERIHELION` preset):

- The Schwarzschild run: $42.98051 \pm 0.00006$ arcseconds a century (the step-doubling estimate, 0.00003, and the
  twin's floor, 0.00003; both are estimates). The closed form gives 42.98048, and general relativity's figure is 42.98
  (Park et al., AJ 153, 121, 2017, 42.9799). $0.45\sigma$ from the residual $42.56 \pm 0.94$.
- The Newtonian twin: 0 arcseconds, to 0.00003 arcseconds a century. This is the integrator's floor: RK4's phase error
  on an orbit that closes, 0.00044 at 2000 steps and 16 times smaller at 4000. It lies $45\sigma$ from the residual.

## Assumptions

| Id | Assumption | Enforced by |
|---|---|---|
| A15b.1 | The test particle: its GM below $10^{-6}$ of the Sun's; equatorial timelike orbit with E and L | `orbit.check_test_particle`, `orbit.coefficients`, `orbit.perihelion_state` |
| A15b.2 | The Sun spherical and static; its J2 neglected, its effect bounded at 0.03″ a century | `perihelion.sun_quadrupole_bound` |
| A15b.3 | The planets' perturbations read from the record $(531.54 \pm 0.69)$, with no computation | `perihelion.advance_per_century_arcseconds`; the dataset |
| A15b.4 | The integrator's error declared as RK4's step-doubling estimate, labelled as such | `perihelion.step_doubling`, `perihelion.run` |

The Sun's quadrupole bound is Clemence's own row for the Sun's asphericity, $0.010 \pm 0.02$ a century. Park et
al. (2017), as Wikipedia cites them, print 0.0286 for it: both agree with 0.03.

## Literature

- Einstein, "Erklärung der Perihelbewegung des Merkur aus der allgemeinen Relativitätstheorie", Sitzungsberichte
  der Königlich Preussischen Akademie der Wissenschaften, 18 November 1915, pp. 831 to 839 (page range from the brief).
- Schwarzschild, "Über das Gravitationsfeld eines Massenpunktes nach der Einsteinschen Theorie",
  Sitzungsberichte 1916, which cites Einstein's paper of 18 November 1915.
- Clemence, "The relativity effect in planetary motions", Rev. Mod. Phys. 19, 361 (1947), Table 2.
- Park et al., "Precession of Mercury's perihelion from ranging to the MESSENGER spacecraft", AJ 153, 121 (2017).
- Hairer, Nørsett and Wanner, Solving Ordinary Differential Equations I, Chapter II (Runge–Kutta methods).

Each preset here is a world to run. The sections above do not link them: [Mercury's perihelion: 43 arcseconds a century
after the planets](preset:MERCURY_PERIHELION); [A 10 solar-mass black hole: an orbit at 4 r_s precesses
strongly](preset:BLACK_HOLE_ORBITS).
