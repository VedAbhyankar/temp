# 10. Fields from a density

Chapter 9 wrote a world of a finite number of coordinates as its Lagrangian. A field has a value at each place, so its
Lagrangian is an integral over space of a density L(f, f_t, f_x, x, t). The `density` row writes that density. The
solver derives the Euler-Lagrange field equations by the functional derivative. It cuts the domain into cells, writes
the action as a sum over the cells, and steps that discrete action. A term that reads a field at a body joins the field
and the body in one action, so each acts on the other.

This chapter writes three worlds: a Klein-Gordon field, Schrodinger's density in a harmonic well, and a charged sheet
on a spring in Maxwell's field. Each run gives a number that a known law predicts. A fourth world is a law with no
action, the diffusion of heat, written as its field equation, and a fifth an ensemble, a string at room temperature,
written as its Euclidean action.

## A Klein-Gordon field

<!-- include: 10_klein_gordon.scene -->
```scene
scene "A Klein-Gordon field: its run measures the dispersion relation"

tier 16a

let light = 299792458 m/s
let mu = 3 1/m
let kappa = 1 J/m

axes 1
step 2e-12 s

grid line
  domain from 0 m to 1 m
  cells 64
  boundary periodic
  section 1 m^2
field phi on line
  start cos(2 * pi * x / 1 m) + cos(8 * pi * x / 1 m) + cos(16 * pi * x / 1 m)
density klein_gordon = 1 / 2 * kappa * (phi.t^2 / light^2 - phi.x^2 - mu^2 * phi^2)

stop at 2e-8 s

ask phi.spectrum
ask one = light * sqrt((2 * pi / 1 m)^2 + mu^2)
ask four = light * sqrt((8 * pi / 1 m)^2 + mu^2)
ask eight = light * sqrt((16 * pi / 1 m)^2 + mu^2)
ask eight_on_the_grid = light * sqrt((128 / (1 m))^2 * sin(pi / 8 * 1 rad)^2 + mu^2)
```

A `grid` names the domain, its cells, its boundary and its section. The section turns the integral of the density
over a line into the action of a slab. A `field` is one real component on the grid. Its `start` is an expression of the
place `x`. In the density, `phi.t` is the rate of the field and `phi.x` its derivative along x. The density is in J/m³:
the compiler checks the unit of each term.

The start holds three waves, of k = 2 pi, 8 pi and 16 pi per metre. `phi.spectrum` is the list of the angular
frequencies of the run's autocorrelation. The continuum predicts omega = c sqrt(k^2 + mu^2). On a grid of spacing h,
the variational scheme gives omega = c sqrt((2/h)^2 sin^2(k h / 2) + mu^2).

<!-- run: run 10_klein_gordon.scene -->
```console
$ python tools/world.py run tests/language/tutorial/10_klein_gordon.scene
program  10_klein_gordon.scene
stop     stop at 2e-8 s

answer             value                                             low                 high                label
#1                 [2.08666e9 1/s, 7.540189e9 1/s, 1.471293e10 1/s]                                          estimated
one                2087348290.9874518 1/s                            2087348290.9874508  2087348290.9874527  proven
four               7588094048.788847 1/s                             7588094048.788843   7588094048.788851   proven
eight              15096027497.009586 1/s                            15096027497.009579  15096027497.009594  proven
eight_on_the_grid  14712393141.42949 1/s                             14712393141.42947   14712393141.42951   proven
```

The run's third frequency is 2.5 per cent below the continuum's and agrees with the grid's relation to 4e-5, the
error of the time step. The grid's dispersion is the model error of the discretization: it falls as (k h)^2.

## Schrodinger's density in a harmonic well

A complex field is two real components. Schrodinger's density is first order in time:
L = hbar (im re_t - re im_t) - hbar^2 / (2 m) (re_x^2 + im_x^2) - V (re^2 + im^2). The solver finds its symplectic form
and steps it by the implicit midpoint rule, which keeps the norm.

<!-- include: 10_harmonic_well.scene -->
```scene
scene "Schrodinger's density in a harmonic well: the levels from the run"

tier 14b

let me = 9.1093837139e-31 kg
let hbar = 1.054571817e-34 J s
let w = 1.519267447e15 1/s
let a = 2.76e-10 m
let volume = 1 m^3

axes 1
step 3.3e-18 s

grid line
  domain from -2.2e-9 m to 2.2e-9 m
  cells 120
  boundary fixed
  section 1 m^2
field re on line
  start exp(-(x - 1.5 * a)^2 / (2 * a^2))
field im on line
  start 0
density schrodinger = (hbar * (im * re.t - re * im.t) - hbar^2 / (2 * me) * (re.x^2 + im.x^2) - 1 / 2 * me * w^2 * x^2 * (re^2 + im^2)) / volume

stop at 2.6e-14 s

ask re.spectrum
ask ground = 0.5 * w
ask first = 1.5 * w
ask second = 2.5 * w
ask third = 3.5 * w
```

The start is a Gaussian moved 1.5 a from the centre of the well, a mix of the levels. The autocorrelation of the run
holds one frequency for each level, E_n / hbar.

<!-- run: run 10_harmonic_well.scene -->
```console
$ python tools/world.py run tests/language/tutorial/10_harmonic_well.scene
program  10_harmonic_well.scene
stop     stop at 2.6e-14 s

answer  value                                                                                                   low                 high                label
#1      [7.588e14 1/s, 2.27469e15 1/s, 3.7872e15 1/s, 5.2962e15 1/s, 6.802e15 1/s, 8.304e15 1/s, 9.803e15 1/s]                                          estimated
ground  759633723500000.0 1/s                                                                                   759633723500000.0   759633723500000.0   proven
first   2278901170500000.0 1/s                                                                                  2278901170500000.0  2278901170500000.0  proven
second  3798168617500000.0 1/s                                                                                  3798168617500000.0  3798168617500000.0  proven
third   5317436064500000.0 1/s                                                                                  5317436064500000.0  5317436064500000.0  proven
```

The levels of the run are hbar omega (n + 1/2) less the grid's error. That error is the share (h^2 / 24) <p^4> /
(m E_n). It grows with n and is 0.1 per cent for the ground level at h = 0.13 a. A finer grid makes the gap smaller.

## A charged sheet in the field it makes

A sheet of charge q on a spring moves along y. Maxwell's density in the temporal gauge is
L = eps0 / 2 A_t^2 - (1 / (2 mu0)) A_x^2 for the component A_y of a field along x. The term `q * Sheet.v.y * ay(Sheet)` is
the coupling q v . A. It is in the action of the sheet and in the action of the field. The current of the sheet sources
the wave, and the wave's field at the sheet pushes it back.

<!-- include: 10_radiating_sheet.scene -->
```scene
scene "A charged sheet on a spring radiates, and its own field damps it"

tier 11c

let eps0 = 8.8541878188e-12 C^2/(N m^2)
let mu0 = 1.25663706127e-6 N/A^2
let q = 0.003989422804277694 C
let k = 898755.1787368177 N/m
let mass = 1e-9 kg
let periods = 1.0492348753109731e-6 s

axes 2
step 1.6678204759907604e-9 s

grid line
  domain from -200 m to 200 m
  cells 400
  boundary fixed
  section 1 m^2
field ay on line
  start 0 V s/m
density maxwell = 1 / 2 * eps0 * ay.t^2 - ay.x^2 / (2 * mu0)
body Sheet
  mass mass
  place (0.3 m, 1e-3 m)
  velocity (0 m/s, 0 m/s)
potential spring = 1 / 2 * k * Sheet.y^2
interaction current = q * Sheet.v.y * ay(Sheet)

stop at 1.05e-6 s

ask rate = log(Sheet.y at 0 s / Sheet.y at periods) / periods
ask exact = mu0 * 299792458 m/s * q^2 / (4 * mass * 1 m^2)
```

A sheet that radiates loses energy at the rate of its radiation. The field at the sheet is E_y = -(mu0 c / 2) sigma
v_y. Thus the amplitude falls as exp(-gamma t), with gamma = mu0 c q^2 / (4 m A).

<!-- run: run 10_radiating_sheet.scene -->
```console
$ python tools/world.py run tests/language/tutorial/10_radiating_sheet.scene
program  10_radiating_sheet.scene
stop     stop at 1.05e-6 s

answer  value                  low                high               label
rate    1502246.472317561 1/s  1502246.472317560  1502246.472317562  estimated
exact   1498962.290000000 1/s  1498962.289999998  1498962.290000002  proven
```

No term for radiation reaction is in the program. The damping comes from the one action of the field and the sheet.

## A field equation with no action

Some laws have no action. Diffusion smooths a field irreversibly: its gradients decay and do not return, so no Lagrangian gives it. The
`equation` row writes such a law as its field equation. Its left side is the rate of a field, `rise.t`, or its second
rate, `rise.t.t`. Its right side may read the fields, their derivatives along the axes to any order (`rise.x`,
`rise.x.x`, `rise.x.y`), the place and t.

<!-- include: 10_heat_equation.scene -->
```scene
scene "A pulse of heat in a bar spreads by the diffusion equation"

tier 12

let D = 1e-4 m^2/s
let s0 = 0.02 m
let rise0 = 1 K
let area = 1e-4 m^2

axes 1
step 0.05 s

grid bar
  domain from -0.5 m to 0.5 m
  cells 200
  boundary periodic
  section area
field rise on bar
  start rise0 * exp(-x^2 / (2 * s0^2))
equation heat rise.t = D * rise.x.x

stop at 10 s

ask rise.total
ask rise.width
ask rise.peak
ask kept = rise0 * sqrt(2 * pi) * s0 * area
ask width = sqrt(s0^2 + 2 * D * 10 s)
ask peak = rise0 * s0 / sqrt(s0^2 + 2 * D * 10 s)
```

The solver replaces each derivative by its central difference on the grid. `rise.x.x` at node i is
(f[i+1] - 2 f[i] + f[i-1]) / h^2. The field becomes one ordinary system of 200 equations, one per node, and RK4 steps
it (the method of lines). Before the run, the solver checks the step against the stability of RK4 for every wave
number the grid holds (A10.38). A step of 0.2 s here is refused: the fastest mode of the grid decays at 4 D / h^2 =
16 1/s, and RK4 is stable for that decay only below a step of 2.785 / 16 s.

<!-- run: run 10_heat_equation.scene -->
```console
$ python tools/world.py run tests/language/tutorial/10_heat_equation.scene
program  10_heat_equation.scene
stop     stop at 10 s

answer  value                         low                     high                    label
#1      5.0132565492620014e-06 m^3 K  5.0132565492620014e-06  5.0132565492620014e-06  estimated
#2      0.048989794855663564 m        0.048989794855663564    0.048989794855663564    estimated
#3      0.4086933201882323 K          0.4086933201882323      0.4086933201882323      estimated
kept    5.013256549262001e-6 m^3 K    5.013256549261996e-6    5.013256549262005e-6    proven
width   0.04898979485566356 m         0.04898979485566355     0.04898979485566358     proven
peak    0.4082482904638630 K          0.4082482904638627      0.4082482904638633      proven
```

The total is kept to the last digit. Each stencil's weights sum to zero, so the sum over a periodic grid of any
derivative is zero, as the integral of a derivative is in the continuum. The width grows as sqrt(s0^2 + 2 D t) to
rounding. That law holds on the lattice too: the sum of i^2 (f[i+1] - 2 f[i] + f[i-1]) is twice the sum of f, so the
second moment grows at 2 D times the total. The peak is the reading that shows the grid. It lies 4.45e-4 K above the
exact peak with 200 cells, 1.81e-3 K above it with 100 cells and 1.11e-4 K with 400 cells. Each halving of h divides
the gap by 4.0: the error of the central difference is of order h^2.

## A Euclidean action, sampled

A field in equilibrium at a temperature T does not evolve in the run: it is a set of configurations, each with the
weight exp(-E / k T). A Euclidean field theory has the same form, with the weight exp(-S_E / hbar). The `euclidean` row
writes the exponent as a density over the grid, in 1/m³: the sum over the cells of the cell's volume times the density
is the number S_E / hbar, or E / (k T). The solver samples the weight by Metropolis's chain.

<!-- include: 10_thermal_string.scene -->
```scene
scene "A pinned string at room temperature: its thermal fluctuations sampled from exp(-E / k T)"

tier 12

let thermal = 1.380649e-23 J/K * 300 K
let tension = 1e-12 N
let pin = 2500 N/m^2
let spacing = 10e-9 m
let c2 = 1 + pin * spacing^2 / (2 * tension)
let q = c2 + sqrt(c2^2 - 1)

axes 1
step 1 s

grid line
  domain from 0 m to 640e-9 m
  cells 64
  boundary periodic
  section 1 m^2
field y on line
  start 0 m
euclidean string = (tension / 2 * y.x^2 + pin / 2 * y^2) / (thermal * 1 m^2)
  sweeps 100000
  thermalise 5000
  seed 1

stop at 1 s

ask y.action
ask y.square
ask equipartition = 64 / 2
ask lattice = thermal * spacing / tension / (2 * sqrt(c2^2 - 1)) * (q^64 + 1) / (q^64 - 1)
ask continuum = thermal / (2 * sqrt(tension * pin))
```

The string is held at its tension and pinned to its rest line by a spring of `pin` per unit length. Its energy over
k T is the density times the cell. A sweep visits each node, proposes a step of y, and accepts it with probability
min(1, exp(-Delta S)). The first 5000 sweeps carry the string from rest to equilibrium and tune the step so that half
the proposals pass. The next 100000 sweeps are measured. `seed` fixes the random numbers, so the run repeats exactly.

<!-- run: run 10_thermal_string.scene -->
```console
$ python tools/world.py run tests/language/tutorial/10_thermal_string.scene
program  10_thermal_string.scene
stop     stop at 1 s

answer         value                      low                    high                   label
#1             31.91                      31.87                  31.95                  estimated
#2             4.00e-17 m^2               3.99e-17               4.01e-17               estimated
equipartition  32.0                       32.0                   32.0                   proven
lattice        4.0182788180496e-17 m^2    4.0182788180492e-17    4.0182788180500e-17    proven
continuum      4.141947000000000e-17 m^2  4.141946999999997e-17  4.141947000000003e-17  proven
```

Each reading is a mean over the measured sweeps, and its range is one standard error. Successive sweeps are
correlated, so the error is sqrt(2 tau var / n), tau the integrated autocorrelation time (A10.40). The action of a
field whose energy is quadratic holds k T / 2 for each of its 64 modes, so its mean is 32. The run gives 31.91 with an
error of 0.04, 2.2 errors low; one run in about 35 lands that far from the mean. The mean square of the string's
displacement moves with it, since the action holds y^2: 3.998e-17 m² with an error of 0.012e-17, 1.6 errors below the
lattice's exact value. That value is the sum over the 64 modes in closed form, with cosh M = 1 + pin h^2 / (2 tension).
The continuum's, k T / (2 sqrt(tension pin)), is 3.1 per cent higher, and the run lies 11.6 errors below it. The
grid's spacing, half the string's correlation length sqrt(tension / pin), is the model error here, and the sampler
resolves it.

## A lattice gauge field

A gauge field on a lattice lives on the links between the sites: one element of a group on each link. The `gauge`
row declares it and its group. The product of the four links around a square is the plaquette, and an action of its
trace P is gauge invariant. Wilson's action is beta (1 - P) per plaquette. In two dimensions the plaquettes of a
gauge-fixed lattice are independent. The mean of P is then a one-plaquette integral: I1(beta) / I0(beta) for U(1).

<!-- include: 10_u1_plaquette.scene -->
```scene
scene "Two-dimensional U(1) lattice gauge theory: the mean plaquette against I1(beta) / I0(beta)"

tier 10

let beta = 2
let bessel_ratio = 0.6977746579640081

axes 2
step 1 s

grid lattice
  domain from (0 m, 0 m) to (12 m, 12 m)
  cells 12
  boundary periodic
  section 1 m
gauge theta on lattice
  group u1
euclidean wilson = beta * (1 - theta.plaquette) / (1 m^3)
  sweeps 1000
  thermalise 100
  seed 1

stop at 1 s

ask theta.plaquette
ask bessel_ratio
```

Each link is an angle theta, and P is the cosine of the sum of the four angles around the square, with their signs. A
sweep visits each link, proposes a step of its angle, and accepts it with probability min(1, exp(-Delta S)). For a
group zN, each link instead takes one of its N angles by the heat-bath.

<!-- run: run 10_u1_plaquette.scene -->
```console
$ python tools/world.py run tests/language/tutorial/10_u1_plaquette.scene
program  10_u1_plaquette.scene
stop     stop at 1 s

answer  value               low                 high                label
#1      0.699               0.698               0.701               estimated
#2      0.6977746579640081  0.6977746579640079  0.6977746579640082  proven
```

The run gives 0.6995 with an error of 0.0018. I1(2) / I0(2) = 0.69777 is 1.0 error below it, inside the range of one
standard error. On a 12 x 12 torus the finite-volume term is of order (I1(2) / I0(2))^144, about 1e-23.

## Variables: a decay chain and a star

Some laws are over quantities with no place: the atoms of each nucleus of a decay chain, the pressure at a radius in
a star. The `variable` row declares such a quantity and its start. The `equation` row then writes its law. `X.t =
RIGHT` is a rate equation in time. `X.Y = RIGHT`, Y another variable, is an equation of equilibrium in Y. Any other
`LEFT = RIGHT` is an algebraic equation, and `equation NAME least F` makes F least.

Bateman's chain is four rate equations. Each nucleus decays at its constant, and each daughter gains what its parent
loses. The half-lives are those of NUBASE 2020.

<!-- include: 10_decay_chain.scene -->
```scene
scene "Radium's daughters: radon-222 grows in toward radium's activity"
  description "Bateman's rate equations for radium-226, radon-222, polonium-218 and lead-214, the half-lives of NUBASE 2020 (dataset DECAY_CHAINS). After ten radon half-lives the radon's activity stands at 0.998985 of radium's."

tier 14e

# NUBASE 2020 half-lives, as the dataset DECAY_CHAINS holds them, in seconds
let radium_life = 5.04922e10 s
let radon_life = 330177.6 s
let polonium_life = 185.82 s
let lead_life = 1623.6 s

step 10 * radon_life

variable radium
  start 1
variable radon
  start 0
variable polonium
  start 0
variable lead
  start 0
equation radium_decay radium.t = -log(2) / radium_life * radium
equation radon_decay radon.t = log(2) / radium_life * radium - log(2) / radon_life * radon
equation polonium_decay polonium.t = log(2) / radon_life * radon - log(2) / polonium_life * polonium
equation lead_decay lead.t = log(2) / polonium_life * polonium - log(2) / lead_life * lead

stop at 10 * radon_life

ask activity_ratio = radon.value * radium_life / radon_life
ask lead_atoms = lead.value
```

<!-- run: run 10_decay_chain.scene -->
```console
$ python tools/world.py run tests/language/tutorial/10_decay_chain.scene
program  10_decay_chain.scene
stop     stop at 10 * radon_life

answer          value           low             high            label
activity_ratio  0.9989846449    0.9989846441    0.9989846457    estimated
lead_atoms      3.212264063e-8  3.212264060e-8  3.212264065e-8  estimated
```

The solver steps the four equations by the Radau IIA rule, whose Jacobian it derives from the equations. The rule is
stable for any step, so the polonium, which lives 3 minutes, does not limit a step of 38 days. After ten half-lives
of radon, its activity is 0.998985 of radium's. Bateman's closed form of 1910 gives the same figure to 1e-9.

Lane and Emden's equation is an equilibrium. Take a ball of gas with P = K rho^(4/3), and let theta be the cube root
of the density in units of the centre's. The ball is in balance where theta'' + 2 theta' / xi + theta^3 = 0. The
variable `xi` stands after the dots, so it is the independent variable. Its `until theta` ends the run at the
surface, where theta is zero.

<!-- include: 10_polytrope.scene -->
```scene
scene "Eddington's standard model: the polytrope n = 3"
  description "Lane and Emden's equation of hydrostatic balance for a gas ball with P = K rho^(4/3), in Emden's units, from the centre to the surface where theta reaches zero: xi_1 = 6.896849 and a centre 54.1825 times the mean density. With the Sun's mass and radius, the centre is 76 g/cm^3 against the standard solar model's 152.7."

tier 19

let xi0 = 1e-4
let big_g = 6.67430e-11 N m^2/kg^2
let sun_gm = 1.3271244e20 m^3/s^2
let sun_radius = 6.957e8 m

model error "the polytrope n = 3" 1e5 kg/m^3 by "sourced estimate" from "the standard solar model's centre against the polytrope's, Bahcall, Pinsonneault and Basu 2001, Table 5: the opacity and the composition gradient make the core denser than any one polytrope"

variable xi
  start xi0
  until theta
  # the series about the centre, theta = 1 - xi^2 / 6 + n xi^4 / 120: the start's model error is 3 xi0^4 / 120
variable theta
  start 1 - xi0^2 / 6
variable slope
  start -xi0 / 3
equation dtheta theta.xi = slope
equation dslope slope.xi = -theta^3 - 2 * slope / xi

stop at 1 s

ask surface = xi.value
ask concentration = -xi.value / (3 * slope.value)
ask centre = -xi.value / (3 * slope.value) * 3 * sun_gm / big_g / (4 * pi * sun_radius^3)
evidence "The Sun's centre": -xi.value / (3 * slope.value) * 3 * sun_gm / big_g / (4 * pi * sun_radius^3) against dataset SUN "central density" with model "the polytrope n = 3"
```

<!-- run: run 10_polytrope.scene -->
```console
$ python tools/world.py run tests/language/tutorial/10_polytrope.scene
program  10_polytrope.scene
stop     stop at 1 s

answer         value             low         high        label
surface        6.89684862        6.89684859  6.89684864  estimated
concentration  54.1824811        54.1824803  54.1824818  estimated
centre         76385.369 kg/m^3  76385.368   76385.370   estimated

verdict    prediction        record           σ  sep/σ  model  combined  evidence
undecided  76385.369 kg/m^3  152700.0 kg/m^3  -  -      1e5    -         The Sun's centre
```

The surface is at xi = 6.896849, Emden's figure, and the centre is 54.18 times denser than the mean, Eddington's
figure of 1926. With the Sun's mass and radius, the model's centre holds 76 grams in each
cubic centimetre, and the standard solar model's holds 152.7: one polytrope does not describe the Sun's core, and the program states that model error.

## An integral inside a law

A law can hold an integral whose integrand changes with the unknowns. `integral(F, x, A, B)` is the integral of F over
x from A to B, and x is a new name that stands in F alone. Bose's count fixes the temperature at which a gas of bosons
condenses: there n lambda^3 = zeta(3/2), lambda^2 = 2 pi hbar^2 / (m k T). zeta(3/2) Gamma(3/2) is the integral of
sqrt(x) / (e^x - 1), written here over u = sqrt(x), so that the integrand stays finite at 0.

<!-- include: 10_bose_box.scene -->
```scene
scene "A box of 87Rb at its condensation: the critical temperature from Bose's count"

tier 10

let kB = 1.380649e-23 J/K
let hbar = 1.054571817e-34 J s
# 87Rb: 86.909180527 u (AME 2020), at 1e20 atoms per cubic metre
let mass = 86.909180527 * 1.66053906660e-27 kg
let density = 1e20 1/m^3

variable critical
  start 300e-9 K
# n lambda^3 = zeta(3/2) at T_c, lambda^2 = 2 pi hbar^2 / (m k T), squared on both sides; zeta(3/2) Gamma(3/2) is the
# integral of sqrt(x) / (e^x - 1) over x, here over u = sqrt(x)
equation count density^2 * (2 * pi * hbar^2 / (mass * kB * critical))^3 = (2 / sqrt(pi) * integral(2 * u^2 / (exp(u^2) - 1), u, 0, 8))^2

stop at 1 s

ask critical_temperature = critical.value
```

The equation is algebraic in `critical`, so Newton's method solves it. The solver computes the integral each time it
evaluates the equation, by adaptive Gauss-Kronrod quadrature. The integrand may itself hold another integral.

<!-- run: run 10_bose_box.scene -->
```console
$ python tools/world.py run tests/language/tutorial/10_bose_box.scene
program  10_bose_box.scene
stop     stop at 1 s

answer                value                low                high               label
critical_temperature  3.983306915287e-7 K  3.983306915283e-7  3.983306915291e-7  estimated
```

The closed form, (2 pi hbar^2 / m k) (n / zeta(3/2))^(2/3) with zeta(3/2) = 2.6123753, gives 398.33069 nK: the run
agrees to ten digits.

## A sum over levels

A trap's levels are discrete, so its count is a sum over a whole number n; a continuous spectrum takes an integral. `sum(F, n, A, B)` adds F
from n = A to B. `sum(F, n, A)` adds from A on until the terms' geometric tail is below the integrals' tolerance.

<!-- include: 10_trap_sum.scene -->
```scene
```

<!-- run: run 10_trap_sum.scene -->
```console
```

The integral that replaces the sum for many levels gives 209.507 nK; the sum over the levels gives 206.167 nK, 1.59 per
cent lower. The first correction to the integral, zeta(2) / (2 zeta(3)^(2/3)) N^(-1/3), is 1.57 per cent.

## Exercises

1. Give the Klein-Gordon grid 128 cells. By how much does the gap of the third frequency fall?
2. Move the start of the harmonic well to 3 a. Which levels does the spectrum now show?
3. Add a flow to the bar: `equation heat rise.t = D * rise.x.x - 0.01 m/s * rise.x`. Ask `rise.centre`. How far has
   the pulse moved at 10 s?
4. Give the thermal string the seed 2, then 3. How far from 32 does each run's action land, in its errors?
