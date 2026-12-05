# Newton's cannon: why the ranges widen and the step slows

Measured on 2026-12-01 on `main` at fd2faa97, branch `numerics/orbit-widening`. Measurement and diagnosis only: no
engine change. The scratch scripts sit in the worktree's `logs/` (not committed): `probe.py` (the engine's run, its
radii split into parts, its calls counted), `reference.py` (the reference spread), `remainder_probe.py` (the terms that
feed the remainder).

## The scene and its one uncertain input

NEWTONS_CANNON (`simulation/presets/tier5_thought.py`) holds the Earth and four 1 kg shots at 3, 6, 7.9 and
11.2 km/s, 100 km up, stepped by velocity Verlet at dt = 0.5 s. Every start is an exact decimal. The one seeded input
(A5.23) is G = 6.6743e-11 with radius 4.5e-15 m³/(kg s²), three CODATA 2018 standard uncertainties of 1.5e-15, a
relative range of 6.74e-5. The Earth's mass, 5.972e24 kg, carries only its decimal's float gap (1.07e9 kg, 1.8e-16 of
it), which rides in the rounding (A5.25). The physical spread is therefore the set of runs over G in its range.

The 3 km/s shot is the one that matters. Its orbit about the Earth's centre (a point mass, the stop cleared) has
apoapsis 6471 km and periapsis 519 km, inside the Earth, reached at t = 1030 s at 37.7 km/s. Its angular rate there,
0.073 rad/s, turns it 0.036 rad in one step.

## How it was measured

- The engine: `probe.py` builds the preset's bodies through the Scene, with all four shots or with one, and prints
  each shot's radius (the largest over its axes), split into the sensitivity's parts (A5.23 to A5.25): F, the first
  order in G; Q, the second order; R, the remainder and rounding carried in the turning box. The rest of the radius is
  the World's truncation estimate by Richardson's table (A5.6, `World._declared`).
- The reference is a non-rigorous estimate: a plain float RK4 of the two-body problem, mu = G (M + 1 kg), h = 0.01 s, run at nine
  values of G across its range (the corners and seven between). Its half spread on each axis is the physical radius.
  Its own error, from h against 2h, is below 3e-6 m and 2e-8 m/s at every time quoted.
- The full four-shot scene gives the 3 km/s shot the same radii, to every printed digit, as the scene of the Earth
  and that shot alone (steps 1 to 440 compared). The shots do not couple at this precision (their mutual pull is
  6.7e-13 m/s² at 10 m), so the one-shot scene, 20 ms a step, stands in for the four-shot one, 250 ms a step.

## 1. Physics against overestimation

The 3 km/s shot, its largest place radius and velocity radius:

| t (s) | engine x radius (m) | F (m) | Q (m) | R (m) | truncation (m) | reference spread (m) | engine / reference |
|---|---|---|---|---|---|---|---|
| 10 | 3.211e-2 | 3.21e-2 | 5.3e-11 | 4.6e-10 | 0 | 3.209e-2 | 1.001 |
| 100 | 3.225 | 3.22 | 5.4e-7 | 1.3e-8 | 0.003 | 3.223 | 1.001 |
| 600 | 139.7 | 140 | 1.3e-3 | 1.3e-6 | 0.2 | 139.5 | 1.001 |
| 900 | 483.8 | 483 | 2.4e-2 | 1.2e-4 | 0.8 | 482.6 | 1.003 |
| 1000 | 906.6 | 890 | 0.46 | 0.020 | 16 | 889.6 | 1.019 |
| 1030 | 1629 | 1604 | 1.3 | 0.69 | 23 | 1604 | 1.016 |
| 1100 | 1184 | 899 | 0.17 | 8.3 | 277 | 898.7 | 1.32 |
| 1200 | 1071 | 694 | 0.072 | 26 | 351 | 694.0 | 1.54 |
| 1300 | 965 | 571 | 0.057 | 45 | 349 | 570.9 | 1.69 |

| t (s) | engine v radius (m/s) | F (m/s) | R (m/s) | truncation (m/s) | reference spread (m/s) | engine / reference |
|---|---|---|---|---|---|---|
| 10 | 6.423e-3 | 6.42e-3 | 1.8e-11 | 0 | 6.418e-3 | 1.001 |
| 100 | 6.479e-2 | 6.47e-2 | 1.0e-10 | 1e-4 | 6.474e-2 | 1.001 |
| 600 | 0.5727 | 0.572 | 1.0e-8 | 5e-4 | 0.5722 | 1.001 |
| 1030 | 67.2 | 61.8 | 0.040 | 5.3 | 61.85 | 1.087 |
| 1200 | 4.465 | 1.55 | 0.188 | 2.73 | 1.549 | 2.88 |

The truncation column is the radius less F, Q and R.

- The first order F is the physical spread. It agrees with the nine-run reference to 0.1 % up to 600 s and to 0.3 % at
  900 s, and equals it to the printed digits at 1030, 1100, 1200 and 1300 s. The spread itself is large: G's range
  of 6.74e-5 moves the shot 0.032 m in 10 s (half of 9.5 m/s² times 6.74e-5 times t²), 140 m by 600 s and 1.6 km at
  periapsis, where the pull's gradient focuses the runs. The place radius grows as t² early and the velocity radius
  as t (3.2e-4, 3.2e-3, 6.4e-3, 1.28e-2 m/s at steps 1, 10, 20, 40): the defect report's growth "as the square of the
  step count" belongs to the place radius.
- The second order Q is the true nonlinearity in G: 0.07 m at 1200 s, a ten-thousandth of F.
- The remainder R is overestimation. It stays below 1e-3 m until 1000 s, then jumps through periapsis to 0.69 m and
  R_v = 0.04 m/s at 1030 s, R_v = 0.19 m/s by 1100 s, and grows after as R_v times t (26 m at 1200 s, 45 m at 1300 s).
  The terms it stands for (third order in G and rounding) are smaller than Q, so R overstates them by more than a
  hundredfold; it is 3.8 % of the radius at 1200 s and 7.9 % at 1300 s.
- The truncation estimate is the largest excess: 351 m and 2.73 m/s at 1200 s. It is no overestimation. The nominal
  run at G's middle lies 502 m (x) and 371 m (y) from the reference at 1200 s, and its velocity 2.73 m/s (x) from
  it: velocity Verlet at 0.5 s loses that much through the periapsis at 519 km. The estimate of 2.73 m/s matches the
  velocity's true error to three digits.

Over time, the engine's radius divided by the physical spread is 1.001 to 900 s and 1.02 at periapsis; it rises to
1.54 (places) and 2.88 (velocities) at 1200 s, nearly all of it the integrator's own error after periapsis.

## 2. Where the excess enters

- The step's truncation (A5.6). It enters at periapsis, where 0.5 s covers 19 km of path and 0.036 rad of turn. It
  accounts for 351 of the 377 m excess at 1200 s. The test with the step halved: see the table below.
- The dependency problem in the pull. F and Q are carried as columns by dual numbers (A5.23, A5.24), so the same
  uncertain place entering the pull several times costs nothing there. The dependency problem enters only the
  remainder, through the slopes and curvatures evaluated over the whole box (`slopes(law, masses, places, box)`,
  `curvature(..., box, ...)`): intervals over a box of 1.6 km at 519 km from the centre, each place entering
  r = |x| and r³ separately. This is the source of R.
- The wrapping effect. The remainder is carried in Lohner's turning box (`Enclosure.advance`: w' = |Q^-1 D J C| w +
  |Q^-1 D| fresh, C' = D^-1 Q), and the first and second orders are exact columns; no axis-aligned box is rewrapped
  each step. R grows after periapsis by R_v t, the linear shear of an orbit (a velocity error moves the place along
  the track), with no step-on-step multiplication: 26 m at 1200 s and 45 m at 1300 s for R_v 0.188 and 0.190 m/s. No
  wrapping growth is seen.

The step halved. The engine's run at 0.25 s waited on a busy queue past the sprint's time; a float velocity Verlet
of the same two-body problem (`verlet_error.py`), against the RK4 reference, gives the nominal run's error. At
h = 0.5 s it reproduces the engine's nominal run at 1200 s to the metre (x -501.7 m, y -370.4 m).

| t (s) | h (s) | place error (m) | velocity error (m/s) |
|---|---|---|---|
| 1000 | 0.5 | 16.56 | 0.500 |
| 1000 | 0.25 | 4.139 | 0.1250 |
| 1000 | 0.125 | 1.035 | 0.03126 |
| 1200 | 0.5 | 623.6 | 2.750 |
| 1200 | 0.25 | 155.9 | 0.6877 |
| 1200 | 0.125 | 38.98 | 0.1719 |

Each halving divides the error by 4.00, Verlet's h²: the excess past periapsis is the truncation.

The terms that feed R through periapsis (`remainder_probe.py`; the velocity parts of the kick's remainder, summed
over 20 steps, the 3 km/s shot alone). E is the curvatures' spread over the box, X the slopes' spread (loose) times
QR, P the point slopes' range times F:

| t (s) | h E (m/s) | h X (m/s) | h P (m/s) | nominal rounding (m/s) | QR (m) | R_v after (m/s) |
|---|---|---|---|---|---|---|
| 950 | 5.6e-6 | 4.6e-7 | 1.6e-14 | 7.3e-11 | 0.074 | 1.7e-5 |
| 990 | 1.4e-4 | 1.4e-5 | 7.9e-14 | 7.3e-11 | 0.31 | 3.2e-4 |
| 1020 | 5.1e-3 | 1.1e-3 | 1.7e-12 | 1.2e-10 | 1.28 | 0.016 |
| 1030 | 4.3e-3 | 1.2e-3 | 1.6e-12 | 1.5e-10 | 1.88 | 0.040 |
| 1050 | 2.7e-3 | 1.7e-3 | 1.0e-12 | 7.6e-11 | 2.29 | 0.085 |

E leads by four to one: the second derivatives of the pull, evaluated in intervals over a box 1.6 km wide at 519 km
from the centre, vary by several per cent across it, and that range times the second order's weight is charged in
full at each step. This is the dependency problem of interval evaluation over a box; the rounding is eight orders
smaller.

The truncation's margin. At 1200 s the declared truncation on the velocity, 2.73 m/s, sits within 1 % of the true
error, 2.75 m/s (2.728 m/s on x). Richardson's table estimates the error well, and the range holds the true runs only
by the remainder's slack (R, 26 m and 0.19 m/s). The per-axis check of the declared range against the nine
reference runs at 1200 s was not run in the sprint's time; it is the first check of the next one.

## 3. Why the cost grows

The functions `_alternatives` and `_halving` named in the defect report are on neither `main` nor the earlier
worktree: the profile's lines are `slopes._along`, `slopes.hessian` and `slopes.curvature`. The counts per step:

| scene, time | law evaluations a step | Hessians a step | step (ms) |
|---|---|---|---|
| one shot, 0 to 1030 s | 35 | 0 | 15 to 25 |
| one shot, 1100 to 1300 s | 49 | 1 | 38 to 42 |
| four shots, 20 to 440 s | 53 | 0 | 150 to 630 (machine shared) |
| four shots, 1200 to 1225 s (earlier profile) | 238 | 1 | 2675 |

The switch is in `_Step._kick_remainder`: X, the slopes' spread over the box times QR (the second order and
remainder's reach on the places), is first bounded loosely by the slopes over the whole box. Where X exceeds the other
terms (E + P + gamma s), the kick takes the Hessian bound (`_Pull.spread(tight=True)` through `hessian`). The Hessian
costs one second-order evaluation of the whole law for each pair of coordinates, n(n + 1)/2 of them: 3 for the
one-shot scene in 2D after the Earth's coordinates (n = 4 gives 10), 55 for the four-shot scene (n = 10), each
evaluation computing every one of the 10 pairs' forces in nested dual numbers. Before periapsis R is below 1e-3 m and
X never leads; after it, R holds at 8 m and above and X leads at every step, so the Hessian is taken every step to the
end. The cost grows with the width through this switch, and through the box: a wider box takes the whole law, all ten
pairs, into the Hessian's second-order arithmetic even though only the 3 km/s shot's four coordinates are wide.

## 4. Remedies from the literature

| remedy | source | what it would change in `sensitivity.step` | what it keeps |
|---|---|---|---|
| Step-size control by the proven local error | Nedialkov, Jackson and Corliss 1999 (Applied Mathematics and Computation 105, 21 to 68), the survey's step-size selection; Lohner 1987 (AWA) | nothing in the sensitivity; the World takes dt from the truncation estimate's share near periapsis (the step a divisor of the scene's dt) | every number an enclosure; the truncation stays declared (A5.6) |
| Lohner's QR method | Lohner 1987, in Kaucher, Kulisch and Ullrich (eds.), Computer Arithmetic, Teubner, 255 to 286 | already in `Enclosure.advance`; nothing to add | all |
| Mean-value (centred) form for the slope spread | Moore 1966, Interval Analysis, Prentice-Hall; Neumaier 1990, Interval Methods for Systems of Equations, Cambridge, ch. 2 | already the `tight` branch; it could be evaluated pair by pair over each pair's 2d coordinates | all |
| Taylor models in the inputs | Berz and Makino 1998 (Reliable Computing 4, 361 to 369); Makino and Berz 2003 (International Journal of Pure and Applied Mathematics 4, 379 to 456) | the columns F and Q become a Taylor polynomial in the seeded inputs and the place deviations, of order 3 or more, with a small interval remainder; shrink wrapping replaces the turning box | all, at the cost of a polynomial arithmetic module |
| Moore's direct interval Taylor method | Moore 1966 | a step backwards: the box would wrap | all, with much wider ranges |

The defect has two parts, and they take different remedies.

- The width past periapsis is the integrator's real error, and the owner's rule (keep dt small enough that the
  integrator's error does not affect results) already names its remedy. A smaller step where the pull's turn per
  step is large removes it: Verlet's error goes as h², so 0.05 s at periapsis cuts the 351 m to about 4 m.
- The slowdown and R come from evaluating the whole law over the whole box.

Recommended: the pair-by-pair Hessian. The pull is a sum over pairs, and each pair's acceleration depends on its two
bodies' 2d coordinates only, so H is block-sparse. Evaluating each pair's second derivatives over its own 2d
coordinates in nested duals takes N(N - 1)/2 pairs times 2d(2d + 1)/2 evaluations of one pair force: 10 times 10 =
100 pair forces for the four-shot scene against 55 times 10 = 550 now, and the ratio grows as n² for more bodies. The
bound is the same mathematical object (the second derivatives over the box, by the same dual arithmetic), so every
number stays a proven enclosure. Its cost in code: one function in `mathematics/slopes.py`, `pair_hessian`, about 40
lines, the law exposing its pair force (the gravitation law has `pair_force`), and `_Pull._tight` calling it; tests
against `hessian` on the four-shot scene to the last bit of each bound. The step-size control is the second sprint,
for the width.
