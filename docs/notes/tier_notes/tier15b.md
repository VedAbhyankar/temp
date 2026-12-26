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

Each preset here is a world to run. The sections above do not link them:
[Mercury's perihelion: 43 arcseconds a century after the planets](preset:MERCURY_PERIHELION);
[A 10 solar-mass black hole: an orbit at 4 r_s precesses strongly](preset:BLACK_HOLE_ORBITS).

## Re-opening (2026-12-25): geodesics of any metric

The owner asked: "Can I give the masses, and have the geometry worked out for the geodesics and the paths?" Before
this re-opening the answer was no. The tier held one orbit equation, written by hand for Schwarzschild. The engine
had no metric object, no Christoffel symbols and no geodesic of an arbitrary metric.

### The metric as a type

`physics/relativity/general/spacetime.py` holds `Metric`: ten components g_mu_nu(x) as exact symbolic expressions
(`mathematics/symbolic.py`). All else comes from them by differentiation:

- the inverse, by the adjugate of each block that the metric does not mix (or a closed form, checked by enclosure);
- the Christoffel symbols, Gamma^mu_ab = (1/2) g^mu_nu (d_a g_nu_b + d_b g_nu_a - d_nu g_ab);
- the geodesic equation, from S = -m c int sqrt(-g v v) dlambda (the docstring gives the proof), and the null
  condition for light;
- Hamilton's equations of H = (1/2) g^mu_nu p_mu p_nu, by the derivative of H;
- the Riemann tensor, the Ricci tensor, R and the Kretschmann scalar at a point, each component an interval
  (`mathematics/interval.py`).

A function of the coordinates that the components hold as a variable of its own (Kerr-Schild's r, a root of a
quartic) enters with its partial derivatives, and every derivative is total (the chain rule). This keeps Kerr's
Hamiltonian at 1441 operations, where the expanded form has 19118.

The symbolic module has no rational simplification. Thus a vacuum check is an enclosure at a point: Schwarzschild's
Ricci tensor at r = 5 m holds 0 within 1e-16, and its Kretschmann scalar holds 48 m^2 / r^6.

### From the sources to the metric

`solutions.py` holds the exact solutions: Schwarzschild, Reissner-Nordstrom, Kerr and Kerr-Newman (Boyer-Lindquist and
Kerr-Schild), de Sitter, and flat FLRW in conformal time. `weak_field.py` holds the weak field of any sources. Their
potentials add, the spins and the currents give h_0i, and extended bodies are solved by Poisson's equation on a grid.
`weak_field.infer` is the tree's choice:

| sources | branch | edge | model error |
|---|---|---|---|
| one | exact solution | none (its horizon is required, a^2 + q^2 <= m^2) | the exterior only; Kerr's quadrupole differs from a star's at (a/R)^2 (m/R) |
| several, \|Phi\|/c^2 <= 1e-2 | weak field g = eta + h | \|Phi\|/c^2 at the surfaces | (Phi/c^2)^2 |
| several, up to 0.1 | weak field with the 2 (Phi/c^2)^2 term of g_00 | the same | the sources' mutual terms of that order |
| several, beyond 0.1 | refused (E807) | | 3+1 numerical relativity |
| one, pressureless, collapsing | Lemaitre-Tolman-Bondi shells | | no pressure |

Full 3+1 numerical relativity of two black holes is out of this scope. Without symmetry, Einstein's equations are a
constrained hyperbolic system of ten fields in three dimensions. A stable evolution needs a well-posed formulation
(BSSN or generalized harmonic), gauge conditions that follow the holes, excision or punctures at the singularities,
mesh refinement over four orders of size, and constraint damping. Pretorius (2005) and the moving-puncture groups
(2006) needed each of these. A run takes about 10^5 core hours, against seconds for everything here.

### Collapse to a black hole

For spherical dust, Einstein's equations reduce exactly to one equation a shell, d^2 R / d(c tau)^2 = -m(R0) / R^2.
Here R is the areal radius and tau the shell's own proper time. `collapse.py` steps a grid of shells and records when
each shell is trapped (R = 2 m). For a uniform ball of R0 = 10 m, the surface is trapped at c tau = 33.7008691. The
Oppenheimer-Snyder cycloid gives 33.7008699, a difference of 2e-8 of the value. A centrally concentrated ball traps
its inner shells first, and the apparent horizon moves out.

### The checks

Each figure comes from the metric alone (`python -m simulation.gr_checks`).

| check | the run | its error | reference |
|---|---|---|---|
| Mercury's perihelion advance | 42.98047 "/century | step doubling 1.6e-6; inputs 1.4e-6 | 42.9799 (Park et al. 2017), measured 42.98 +- 0.04 |
| deflection at the solar limb | 1.751201" (b = 6.957e8 m); 1.750446" (b = 6.960e8 m) | rtol/32: 3e-8 | 4m/b + 15 pi m^2/4b^2 = 1.751201; the quoted 1.7505 uses 6.960e8 m |
| Shapiro delay, Cassini 2002 geometry | 255.73590 us round trip | 6.5e-5 us from Tier 15c's quadrature | gamma - 1 = (2.1 +- 2.3)e-5 (Bertotti, Iess and Tortora 2003) |
| ISCO, Schwarzschild | [5.9999999999999, 6.0000000000002] m | enclosure | 6 m |
| photon sphere | [2.999999999999993, 3.0000000000000036] m | enclosure | 3 m |
| ISCO and photon orbit, Kerr a = 0.9 | [2.32088304, 2.32088305] m; 1.55785462742 m | enclosure | Bardeen, Press and Teukolsky (1972) |
| Gravity Probe B frame dragging | 39.05 mas/yr | inputs 0.02 | 39.2 predicted, 37.2 +- 7.2 measured (Everitt et al. 2011) |
| Gravity Probe B geodetic | 6603.9 mas/yr | inputs 2.3 | 6606.1 predicted, 6601.8 +- 18.3 measured |
| two balls on a grid against two point potentials | 3.0e-3 largest relative difference (n = 41) | 4.8e-2 at n = 21 | 0 (linearity, the shell theorem) |

The frame dragging differs from Everitt's prediction by 0.15 mas/yr. Our figure takes a spherical Earth on a circular
polar orbit, and the guide star's declination as the only projection. The geodetic figure differs by 2.2 mas/yr for
the same reasons.

The Lohner enclosure of the emit stage does not hold the shear of a long orbit. After one revolution of Mercury, the
enclosure of phi is 3e-6 rad wide, six times the advance. The checks therefore read the float runs of the same
emitted equations, with their step-doubling or tolerance estimates.

### In the language

The `spacetime` row's default, `theory general_relativity`, is the general solver: Einstein's equations evolved
from the sources (Tier 15d, `simulation/spacetime_evolved.py`). The tree of known solutions below is the opt-in
limit `theory tree`, which a program names. Mercury's orbit is a world for the tree: the Sun's horizon radius is
2.95 km and the orbit 4.6e10 m, a ratio of 1.6e7 that no grid here spans, so the solver refuses it (E809) and names
the limit.

```
spacetime "Solar system"
  theory tree

source Sun
  mass 1.98847e30 kg
  place (0 m, 0 m, 0 m)
  radius 6.957e8 m

geodesic Mercury
  place (4.6001200e10 m, 0 m, 0 m)
  velocity (0 m/s, 58976.0 m/s, 0 m/s)

light_ray Starlight
  place (-1.0e11 m, 6.957e8 m, 0 m)
  direction (1, 0, 0)
```

The compiler infers Schwarzschild's metric in Kerr-Schild coordinates and derives Hamilton's equations. It emits them
as C, and steps them by Dormand-Prince 5(4). After 7.6e6 s, Mercury is at x = 4.6001196e10 m. After 600 s, the ray
has v_y = -2545.33 m/s, a turn of 1.7513" so far.

### The default: the field equations evolved

`tests/language/corpus/tier15d/TWO_HOLES_FROM_THE_MASSES.scene` gives two masses of 2.98e31 kg at rest 265.8 km apart
and a probe at rest 531.6 km out on the same axis, with no `theory` line. The run's length unit is
L = G M / c^2 = 44.26 km. The compiler builds the punctures (Brill-Lindquist data, an exact solution of the
constraints), detects the axis, and evolves the BSSN equations on an axisymmetric grid of finest spacing m / 6. After
1e-3 s the right hole's coordinate place is z = 128.8 km (from 132.9 km) and the probe has fallen to 525.96 km at
1.09e7 m/s. These are coordinate figures of the moving-puncture gauge, labelled estimates (the grid's truncation);
the equations move the holes; no metric is chosen.

### A black hole from raw geodesics

`simulation/black_hole_image.py` and `tools/render_black_hole.py` make the showcase film. A camera falls on a
timelike geodesic at 60 m. Each pixel's ray is traced backward through the Kerr-Schild metric to a Novikov-Thorne disk
or to a sky of black-body stars. The colour is B_nu(g T), with g = 1/(p . u_emitter), through the CIE functions.
The image contains no texture and no bitmap. The film is in
`~/Desktop/renderings/2026-12-25_black_hole_from_geodesics/`.

Literature for the re-opening: Carroll, *Spacetime and Geometry* (2004), chapters 3 and 5 to 6; Misner, Thorne and
Wheeler, *Gravitation* (1973), sections 31 to 33; Bardeen, Press and Teukolsky, ApJ 178, 347 (1972); Page and Thorne,
ApJ 191, 499 (1974); Luminet, A&A 75, 228 (1979); Schiff, PRL 4, 215 (1960); Everitt et al., PRL 106, 221101 (2011);
Oppenheimer and Snyder, Phys. Rev. 56, 455 (1939); Pretorius, PRL 95, 121101 (2005).
