# Specification, part 3: unknowns and solving, shapes, spacetime

Written 2026-12-01 on branch `language/part3-solving`, from `origin/language/design`, for the owner's note 159 (items 4
to 6) and the coordinator's note 160 (items 4 to 6) in `docs/project/plans/owner_notes_2026-10-11.md`. It extends
`docs/project/plans/language_spec.md` (parts 1, 2a and 2b, cited as "the specification" with its rule ids). The
companion document `docs/project/plans/language_part3_kernel.md` holds the kernel, the prelude, the defaults and the
coverings. Where this part needs a kernel type (a frame, a shape, a function) or a default record, it cites that
document and adds nothing to it.

Rules here are numbered U-1, U-2, and so on. Error codes new to this part are E440 to E446 (types), E620 to E622
(counts, found by the checker) and E851 to E857 (the solve, found by the run); section 4 lists them. Build rows carry
the prefixes BU (unknowns), BG (shapes) and BT (spacetime) and run after B41, the cutover of Tier 1 (section 5).

Every number below is either exact, written as such, or printed with its range as the specification's printer writes it
(K3): the value, then its two ends in parentheses. The slider-crank's numbers were computed in the engine's own
arithmetic (`mathematics.quantity`, `mathematics.angles`, `mathematics.linear.general_solve`) on `9ffa8b65`. The scripts
are reproduced in the build row BU5's test, which must give the same ends.

## Contents

1. Unknowns and solving
2. Shapes and mathematical objects
3. Spacetime, frames and clocks
4. The codes of this part
5. Build rows
6. Decisions, and the questions for the owner

## 1. Unknowns and solving

The owner's words (note 159, item 6): a free-body problem "is written by stating the parts, their dimensions, their
joints and the known loads, with unknown values the system solves for; a value still unassignable when the scene reaches
it is a failure". The coordinator's ruling (note 160, item 6): `unknown` declares a value the solver binds from the laws
and the conditions. An unknown unbound at its first use is refused. Conditions whose residual's range excludes zero are
inconsistent.

### 1.1 The declaration

The statements of this part reserve four keywords, `unknown`, `equilibrium`, `motion` and `equation`. Under rule D1 a
reserved name changes the meaning of a program that used it as a name, so these statements belong to the next version
of the language, the one the kernel's document opens (`language 2`). A program of version 1 keeps its meaning.

```ebnf
statement     = ... | unknown | equilibrium | motion | equation ;

unknown       = "unknown" target reading_tail [ ":" unknown_type ] [ "in" "[" expr "," expr "]" ]
                [ "as" STRING ] NEWLINE ;
unknown_type  = [ 'vector' ] ( unit | ONE ) ;
equilibrium   = "equilibrium" target { "," target } NEWLINE ;
motion        = "motion" target reading_tail "=" expr NEWLINE ;
equation      = "equation" expr "=" expr NEWLINE ;
```

U-1. An `unknown` statement declares a value the solver binds. It has one of two forms.

- A named unknown, `unknown M : N m`, declares the name M in the program's one namespace (S4) with the type its unit
  gives: Q(D, k) for a unit or `1`, and V(N, D, k) after the word `vector`, N the scene's axes (S34). The unit after the
  colon stands with no number. This is the one place a unit stands alone, and the checker reads only its dimension and
  angle exponent from it (S12).
- A held property, `unknown slider.x.x in [0 m, 1 m]`, names a property of a declared body that the program leaves
  unstated and that the joints fix (section 1.3). Its type is the property's own, so the colon and the type are
  refused there (E443).

Accepted:

```
...
unknown M : N m
unknown push : vector N in [(-500, -500) N, (500, 500) N]
unknown slider.x.x in [0 m, 1 m]
```

Refused, an unknown in a slot that counts:

```
...
unknown n : 1 in [1, 8]
path Wheel
  kicks n
```

```
w.scene:5:9-9: error E440: kicks is a count, and n is an unknown, a quantity the solver binds from equations.
  help: write the count; a param and a sweep (sweep n over 1, 2, 4, 8) run each value.
```

The grammar stays LL(1): after the colon, FIRST(`unknown_type`) = {`'vector'`, UNIT, ONE}. After `unknown` and the
reading, the four tokens `":"`, `"in"`, `"as"` and NEWLINE decide.

U-2. An unknown's range, `in [L, U]`, is the box the solver searches and a claim of the program: a solution outside it
is no solution of this program. L and U have the unknown's type, L below U (E731's rule, S40). For a vector the box is
taken component by component. The range is optional where every equation that holds the unknown is affine in the
unknowns (U-12), and required where one is not (E442).

A linear solve whose answer leaves the stated range is refused at the run (E857). Two kinds of unknown need no stated
range in a nonlinear block of stage 1 (U-8):

- an unstated angle of a body takes one full turn, −180° to 180°, as its box, since every angle lies in a turn and the
  box makes no claim;
- an unstated place that a joint gives explicitly from other unknowns (the rod's centre from the pin at B and the
  rod's angle) is removed from the block by that equation and computed after it, the tearing of H. Elmqvist and M.
  Otter (Proceedings of the European Simulation Symposium, 1994).

Any other unstated place in a nonlinear block needs its range (E442), as the slider's does in section 1.6.

U-3. An unknown stands wherever a value of its type stands in the model: a force, a torque, a place, an angle, a
mass, the value of a let, an `equation`. It may not stand in a slot that the lowering reads before any solve: `axes`,
`step`, `integrator`, `planet`, `clock`, a count, a switch, a word, a tier or a bend (E441). These slots fix the
equations themselves.

### 1.2 The conditions

A condition adds equations. Four kinds bind unknowns.

U-4. `equilibrium B1, B2, ...` holds each named body at rest at the moment of the solve: its velocity and its
angular velocity are zero, and so are its accelerations. Each body then gives the equations of Newton's second law
with a = 0 and of Euler's law of rotation with ω = 0 and α = 0 (U-9). A body with a mass carries its weight in a
scene on a planet (A5.27). A static body (A7.8) is the ground and is named in no equilibrium: its reactions are the
joints'.

U-5. `motion R = V` holds a reading of a body's motion at V through the run: `crank.omega` (the angular velocity),
`crank.angle`, `cart.v`, `cart.x`. A held reading is a constraint on the body that depends on time, the driver of
mechanism theory (E. J. Haug, *Computer-Aided Kinematics and Dynamics of Mechanical Systems*, 1989, chapter 3, the
driving constraints). Its equations are the reading's value and its first and second derivatives in time: `motion
crank.omega = 30 rad/s` gives ω = 30 rad/s and α = 0 at every moment, and θ(t) = θ(0) + ω t.

The driver's reaction, the torque or force it takes to hold the motion, is a multiplier (U-10). Where the program also
declares an unknown load on the driven body (`torque drive on crank = M`), the multiplier and that load are one unknown,
and the solve binds M.

U-6. `equation E1 = E2` adds the equation E1 − E2 = 0. Both sides have one type (E409). At least one unknown stands
in it (E444): an equation of known values binds nothing, and `compare E1 with E2` sets two known values side by side
(S26).

U-7. A joint's reaction is an unknown of every program that holds the joint. Its block may name it:

```
joint B hinge between crank.end and rod.start
  reaction F21 on crank
```

declares F21, of type V(2, N) in a plane, as the force the joint exerts on the crank, which is the push of the rod on
the crank. The rod receives −F21 (the third law, A2.18). A slide's block may also name its moment, `moment M03 on
slider`. A reaction the program does not name is still an unknown, read as `B.reaction` (on the body named second).
A `reaction` line names a body the joint holds (E445).

### 1.3 How the solver binds the unknowns

U-8. The solve at a moment runs in three stages, each a system of equations with its own unknowns.

1. The configuration. The joints' equations at the level of places, C(q) = 0, bind every place and angle the program
   leaves unstated (`slider.x`, `rod.angle`). The program's given places and the held motions at that moment are known
   values. These equations are nonlinear in the angles.
2. The velocities. Their time derivative, J(q) q̇ = −∂C/∂t, binds the unstated velocities; J = ∂C/∂q is the
   constraint Jacobian. These equations are linear in q̇.
3. The accelerations and the forces. The laws of each body (U-9) with each joint's reaction as a multiplier (U-10),
   and the second derivative of the constraints, J q̈ = −J̇ q̇ − ∂²C/∂t², bind the unknown accelerations, the
   multipliers and the declared unknowns. These equations are linear in those unknowns.

A program in equilibrium (U-4) has q̇ = 0 and q̈ = 0 for its bodies, so stages 2 and 3 reduce to the laws with the
accelerations zero. Haug (1989), chapters 3 and 6, and P. E. Nikravesh, *Computer-Aided Analysis of Mechanical
Systems* (1988), chapters 3 and 13, give the three stages.

U-9. The laws a body contributes are Newton's second law for its centre of mass and Euler's law for its turning,
each a primitive of the kernel bound to its assumption (`language_part3_kernel.md`):

    m a_G = Σ F,        (A2.3)
    I_G α = Σ τ_G       in a plane, about the centre of mass G (A6.4),
    I ω̇ + ω × (I ω) = Σ τ_G    in space, in the body's principal axes (A6.15, `physics.rotation.space.euler_rates`).

A body in a plane gives 3 equations; in space, 6. Each torque is taken about G: a force F at the point P adds
(P − G) × F. A link (U-16) gives the same equations with m = 0 and I_G = 0.

U-10. A joint's reaction is Lagrange's multiplier of its constraint. A constraint C(q) = 0 that does no work (A8.5) acts
on the bodies with the generalised force Jᵀ λ, where λ has one component for each row of C (J.-L. Lagrange, *Mécanique
analytique*, 1788, part 1, section 4; Haug 1989, section 6.2). For a hinge that pins the point P_a of body a to the
point P_b of body b, C = P_b − P_a, two rows in a plane.

Its Jacobian on body b's coordinates (x_b, θ_b) is [I, ∂P_b/∂θ_b], with ∂P_b/∂θ_b = k × (P_b − x_b), so Jᵀ λ on body b
is the force λ at P_b and the torque (P_b − x_b) × λ. On body a it is −λ at P_a with its torque. The multiplier λ is the
force the joint exerts on b. A slide that holds the point P of a body on the line through O along the unit vector u,
with the body's angle fixed, has C = ((P − O) · n, θ − θ₀), n = k × u, two rows: λ₁ is the push along n, and λ₂ the
moment that keeps the angle. Its frictionless row along u is absent, so the reaction has no component along the slide
(A8.5).

U-11. The checker counts each stage before the run. It builds the bipartite graph of the stage's equations and unknowns,
an edge where an unknown appears in an equation, finds a maximum matching (J. E. Hopcroft and R.

M. Karp, SIAM Journal on Computing 2, 225, 1973), and decomposes the graph by A. L. Dulmage and N. S.

Mendelsohn's method (Canadian Journal of Mathematics 10, 517, 1958; the algorithm of A. Pothen and C.-J. Fan, ACM
Transactions on Mathematical Software 16, 303, 1990) into three parts:

- the underdetermined part, unknowns that some equation cannot reach: E621 names them;
- the overdetermined part, equations left over after every unknown is matched: these are checked as residuals
  (U-15);
- the well-determined part, cut into square blocks in an order where each block needs only the blocks before it, the
  strongly connected components of the matched graph (R. Tarjan, SIAM Journal on Computing 1, 146, 1972).

Modelica's balanced models make the same count, equation by equation, for each component (Modelica Association,
*Modelica Language Specification* 3.6, 2023, section 4.7). An unknown in no equation at all is refused at its
declaration (E620).

U-12. The degree of an expression in the unknowns is found bottom-up with its type (S10): a known value has degree 0, an
unknown 1. A sum takes the larger degree, a product the sum of its factors' degrees, a quotient by an expression of
degree 0 its numerator's. A quotient by an unknown, a power above one and any function of an unknown (`sin`, `norm`,
`sqrt`) are nonlinear. An equation of degree at most 1 is affine in the unknowns, and its coefficients are found exactly
by one evaluation with dual numbers (`mathematics.calculus.Dual`, A5.18).

Stage 1 is nonlinear wherever an unstated angle enters. Stages 2 and 3 are affine by construction.

### 1.4 Linear systems with ranges

U-13. An affine block A u = b is solved in the engine's arithmetic, its entries quantities with ranges. Gaussian
elimination carried out with intervals encloses every solution of every point system inside the ranges, the united
solution set, wherever no pivot's range holds zero. A run of the elimination in which every pivot's range excludes zero
also proves every matrix inside the ranges nonsingular (A. Neumaier, *Interval Methods for Systems of Equations*, 1990,
sections 4.4 and 4.5). A pivot whose range holds zero refuses the block as singular (E853, A0.11).

The engine has `mathematics.linear.general_solve` (Tier 10), Gaussian elimination with the pivot chosen by the size of
its middle, which runs in either arithmetic. Two things are added (build row BU1):

- The equations of a mechanism mix dimensions: a force balance in newtons, a moment balance in newton metres, and
  unknowns in N and N m. The elimination is consistent with units, since each multiplier a_ij / a_jj has the
  dimension b_i / b_j, but comparing pivots by size across dimensions depends on the unit chosen. The new
  `interval_solve` scales each row by its equation's unit and each column by its unknown's (the unknown's stated range,
  or its unit) and chooses the pivot with the largest lower bound of |a_ij| on the scaled system.
- A singular block is reported with its reason. The nominal matrix's null vector, found by the same elimination on the
  middles, names the unknowns that can change together with no change of the residuals. The message gives them in the
  program's names (section 1.8).

The enclosure grows where the matrix's entries share one cause. The slider-crank's toleranced case (section 1.6) shows
the size: the elimination gives the torque within ±0.124 N m where a sample of 81 corners and midpoints spans ±0.093 N
m. A preconditioned Krawczyk step on the parametric system, the same test as U-14 with the parameters' ranges inside it,
narrows the hull. It is part of row BU3.

### 1.5 Nonlinear systems

U-14. A nonlinear block is solved inside the box of its unknowns' ranges by bisection with Krawczyk's test, as `find`
searches a param's range (W10). For the system F(u) = 0 on a box X with centre c, Y a float inverse of F'(c),

    K(X) = c − Y F(c) + (I − Y F'(X)) (X − c),

with F'(X) the Jacobian's range over the whole box, found by dual numbers seeded on the box (`mathematics.slopes`,
A5.23). If K(X) lies inside X, F has exactly one zero in X, and it lies in K(X) (R. Krawczyk, Computing 4, 187, 1969; R.
E. Moore, R.

B. Kearfott and M. J. Cloud, *Introduction to Interval Analysis*, 2009, chapter 8). The search:

1. A cell whose F(X) excludes zero holds no solution and is discarded, with its F(X) in the record.
2. A cell whose K(X) lies inside it holds one solution, proven. K(X) is that solution's range, narrowed by ε-inflation
   (S. M. Rump, 1983) as `physics.analytical.krawczyk.inflated_krawczyk` does.
3. Any other cell is halved along its widest unknown, scaled by its range.

The search ends when no cell is open. It runs at most 1000 cells, D21's bound for `find`; at the bound it reports the
cells still open (E856). One proven cell binds the unknowns. No cell is E854; two or more proven cells are two
solutions, E855, each printed, and a narrower range in the program chooses between them.

The engine's Krawczyk test lives in `physics/analytical/krawczyk.py` (Tier 10, A10.8) and takes dimensionless
quantities. Row BU3 moves it into `mathematics/` with the scaling of U-13 and the bisection. Tier 10's implicit step
keeps its own calls through the moved function.

A nonlinear example on the slider-crank of section 1.6: with F = 100 N given, which crank angles θ need M = −5 N m?
The torque is M(θ) = −F r sin(θ + β) / cos β, with sin β = r sin θ / L (derived in section 1.6). The search over θ in
[0°, 180°] in the engine's arithmetic ran 85 cells, discarded 39, and proved two:

| Cell | θ | M − (−5 N m) over the cell |
|---|---|---|
| 1 | 23.991394° to 23.996887° | −5.88 × 10⁻⁴ N m to 5.30 × 10⁻⁴ N m |
| 2 | 141.432495° to 141.443481° | −8.60 × 10⁻⁴ N m to 9.15 × 10⁻⁴ N m |

The float roots by bisection, 23.993988° and 141.437768°, lie inside both. The torque's largest size is
10.31 N m near θ = 76.7° (a float estimate from 18 001 samples), so −5 N m is met once on each side of it. The run
reports E855 for `unknown theta : rad in [0 deg, 180 deg]` and binds θ for `in [90 deg, 180 deg]`.

U-15. An equation of the overdetermined part (U-11) binds nothing. After its blocks are solved, its residual is
evaluated on their ranges. A residual whose range holds zero agrees (S26's verdict); one whose range excludes zero
makes the program inconsistent, E852, with the residual and its range. Least squares is excluded: a redundant
equation is a check, and a contradiction is a fault of the program.

U-16. A body whose mass the textbook neglects is a link:

```
link rod
  shape segment 0.4 m
```

A link is a rigid body with m = 0 and I_G = 0 in its laws (U-9). It needs Tier 8 and the assumption it makes, registered
as A8.31, "A link's mass is neglected against its loads": its weight m g and its inertia forces m a_G and I_G α are left
out. The first omitted terms are those three, so a program that knows the part's mass states the model error (owner item
72): `model error "the rod's weight" 0.6 kg * 9.82 m/s^2 * 0.2 m by "first omitted term" from "the rod's mass, 0.6 kg,
from the drawing"`. A link's accelerations cannot be unknowns of stage 3 (its mass matrix is singular, A10.3). A program
in which they are is refused (E446), and the help names the driver or the mass that removes them.

### 1.6 The slider-crank, in equilibrium

The owner's figure (`~/Desktop/temp.gif`): crank 1 pinned at A to the ground 0, connecting rod 2 from B to C, slider
3 at C on the ground. A torque M acts on the crank and a force F on the slider. The free-body diagrams (b) to (d) draw
the reactions F01 (the ground on the crank, at A), F03 (the ground on the slider), F32 (the slider on the rod, at C)
and F21 (the rod on the crank, at B).

The data, each exact as a design value: AB = r = 0.1 m, BC = L = 0.4 m, crank angle θ = 120° from the slide's direction,
F = 100 N along −x (toward A), M unknown. The parts are links (U-16). The mechanism lies in a horizontal plane, so the
planet's pull is normal to the plane and is borne by the bearings outside the planar model. With no mass and no weight
in the plane, the links' neglected masses change no equation of equilibrium (the model error of U-16 is zero here). A
and the slide's line are taken as the origin and the x axis. Angles count counterclockwise, and a torque is positive
counterclockwise.

The mobility. Three moving parts, four joints of one freedom each (three pins and the slide): Grübler's count gives
3 (4 − 1) − 2 · 4 = 1 freedom, which the stated angle θ fixes. The configuration has 9 coordinates and 8 joint rows
plus the given angle, and the forces 9 equations (3 a part) and 9 unknowns (M, two components each of F01, F21 and
F32, the slide's push and its moment).

The program:

```
language 2
scene "Slider-crank in equilibrium at 120 degrees"
  description "Crank 1 pinned to the ground at A, rod 2 from B to C, slider 3 on the ground at C. What torque M on the crank holds the force F on the slider?"
tier 8
axes 2
let AB = 0.1 m
let BC = 0.4 m
let theta = 120 deg
let F = 100 N

link crank
  shape segment AB
  angle theta
link rod
  shape segment BC
link slider
  shape box 60 mm by 30 mm

joint A hinge between (0, 0) m and crank.start
  reaction F01 on crank
joint B hinge between crank.end and rod.start
  reaction F21 on crank
joint C hinge between rod.end and slider.centre
  reaction F32 on rod
joint S slide on slider.centre along (1, 0) through (0, 0) m
  reaction F03 on slider
  moment M03 on slider

torque drive on crank = M
force load on slider = (-F, 0 N)

unknown M : N m
unknown slider.x.x in [0 m, 1 m]

equilibrium crank, rod, slider
stop at 0 s

ask M
ask F01
ask F03
ask F32
ask F21
```

The crank's place, the rod's place and angle and the slider's place are unstated: stage 1 binds them from the joints
(U-8). The slider's range picks the branch with C to the right of A; the other branch, with C at x = −0.4405 m, lies
outside it.

The equations, from the free-body diagrams. With B = r (cos θ, sin θ) and C = (x_C, 0):

- Stage 1. |C − B| = L gives x_C = r cos θ + √(L² − r² sin² θ), the root inside [0 m, 1 m]. The rod makes the
  angle β with the slide, sin β = r sin θ / L. Krawczyk's test on the block (rod.angle, slider.x.x) proves one
  solution in the box.
- The rod (diagram (c) less the crank) carries forces at B and C alone. Its moment about B gives (C − B) × F32 = 0,
  so F32 lies along the rod: F32 = λ e, e = (B − C)/L the unit vector from C toward B, λ the rod's compression.
- The slider (diagram (b), part 3): −F32 + F03 + (−F, 0) = 0, F03 = (0, N) with no component along the frictionless
  slide (U-10). Along x: −λ e_x − F = 0, so λ = −F / e_x = F / cos β. Along y: N = λ e_y = F tan β. Its moment about
  C: every force passes through C, so M03 = 0.
- The rod's force balance: F12 + F32 = 0, so F21 = −F12 = F32.
- The crank (diagram (d)): F01 + F21 = 0, so F01 = −F21. Its moment about A: M + B × F21 = 0, so
  M = −(x_B F21_y − y_B F21_x).

In closed form, M = −F r sin(θ + β) / cos β. The principle of virtual work gives the same torque independently: with
the crank turning at ω, the slider moves at v_C = −r ω sin(θ + β) / cos β, and M ω + (−F) v_C = 0.

The numbers, from the nine equations solved as one 9 × 9 block by `mathematics.linear.general_solve` in the engine's
arithmetic (inputs exact; the ranges are the rounding alone). X_C and λ come from stage 1 and the closed form:

| Quantity | Value (ends) | Unit |
|---|---|---|
| β | 12.503916617342563° (float, for the reader) | |
| x_C | 0.3405124837953328 (0.3405124837953323 to 0.34051248379533311) | m |
| λ, the rod's compression | 102.42950394631677 (102.42950394631656 to 102.429503946317) | N |
| M | −7.551422131412529 (−7.55142213141256 to −7.551422131412498) | N m |
| F01 | (100, −22.17663812863719 (−22.176638128637289 to −22.176638128637097)) | N |
| F21 | (−100, 22.17663812863719 (22.176638128637095 to 22.176638128637287)) | N |
| F32 | (−100, 22.17663812863719 (22.176638128637095 to 22.176638128637287)) | N |
| F03 | (0, 22.17663812863719 (22.176638128637095 to 22.176638128637287)) | N |
| M03 | 0, exact | N m |

The x components 100 N and −100 N are exact: the slider's balance along x gives F32_x = −F with coefficient one, and the
rest pass it on by additions of exact terms. The closed form by hand gives the same values, the x components within 4.3
× 10⁻¹³ N, since λ e_x divides and multiplies by e_x. M is negative, so the torque turns clockwise, as the figure draws
it. The figure draws each reaction in an assumed sense. A component of the opposite sign acts the other way. F01 points
to the right and down, F21 and F32 to the left and up, F03 up.

What the language prints for `python tools/world.py run slider_crank_statics.scene`:

```
Slider-crank in equilibrium at 120 degrees: solved at 0 s, proven.
  configuration  1 block of 2 equations in rod.angle, slider.x.x: one solution in its box (Krawczyk), 1 cell
  forces         1 block of 9 equations in 9 unknowns: every pivot clear of zero
  checks         none (no equation left over)
ask M     -7.551422131412529 (-7.55142213141256 to -7.551422131412498) N m                                  proven
ask F01   (100, -22.17663812863719 (-22.176638128637289 to -22.176638128637097)) N                          proven
ask F03   (0, 22.17663812863719 (22.176638128637095 to 22.176638128637287)) N                               proven
ask F32   (-100, 22.17663812863719 (22.176638128637095 to 22.176638128637287)) N                            proven
ask F21   (-100, 22.17663812863719 (22.176638128637095 to 22.176638128637287)) N                            proven
```

With the data's tolerances, AB = 0.1 m ± 0.1 mm, BC = 0.4 m ± 0.1 mm, θ = 120° ± 0.1° and F = 100 N ± 1 N (each
written in the program with `+-`), the elimination gives:

| Quantity | Value (ends) | Unit |
|---|---|---|
| M | −7.551422131412529 (−7.675434868454145 to −7.427516919218503) | N m |
| F01 | (100 (99 to 101), −22.17663812863719 (−22.477326449320823 to −21.87772809724476)) | N |
| F03 | (0, 22.17663812863719 (21.87772809724476 to 22.477326449320821)) | N |
| x_C | 0.3405124837953328 (0.3401467471236396 to 0.34087778849317974) | m |

The sampled hull of M over the 81 combinations of each input's two ends and middle is −7.6447 N m to −7.4585 N m, inside
the enclosure. The enclosure is 33 % wider (U-13).

### 1.7 The slider-crank in motion

The same mechanism in a vertical plane on the Earth, the crank driven at a constant ω = 30 rad/s (exact, about 286
revolutions a minute), the rod a uniform bar of 1.2 kg (exact), the slider a block of 0.5 kg (exact), the crank a link.
The rod's moment of inertia about its centre is m L² / 12 = 0.016 kg m² (A6.2, a box of height zero). The planet's pull
is the record's, g = 9.82022 ± 3.5 × 10⁻⁶ m/s² (`surface_pull(earth)`, A5.27). Over the mechanism's height of 0.1 m the
uniform field's first omitted term is 2 g Δh / R = 3.1 × 10⁻⁷ m/s², below g's own radius.

```
language 2
scene "Slider-crank driven at 30 rad/s"
tier 8
axes 2
planet earth
step 0.1 ms
let AB = 0.1 m
let BC = 0.4 m
let F = 100 N

link crank
  shape segment AB
  angle 120 deg
body rod
  shape segment BC
  mass 1.2 kg
body slider
  shape box 60 mm by 30 mm
  mass 0.5 kg

joint A hinge between (0, 0) m and crank.start
  reaction F01 on crank
joint B hinge between crank.end and rod.start
  reaction F21 on crank
joint C hinge between rod.end and slider.centre
  reaction F32 on rod
joint S slide on slider.centre along (1, 0) through (0, 0) m
  reaction F03 on slider

torque drive on crank = M
force load on slider = (-F, 0 N)

unknown M : N m
unknown slider.x.x in [0 m, 1 m]

motion crank.omega = 30 rad/s
stop at 0.21 s

ask M at 0 s
ask F01 at 0 s
ask M min
ask M max
```

The given motion leaves no freedom: θ(t) = 120° + ω t, and every place, velocity and acceleration follows from the
joints. Such a program is kinematically determined (U-17), so the run solves the three stages at each step from the
driver, with no integrator. Its answers are proven.

The kinematics at θ = 120°, from differentiating y_C = r sin θ + L sin φ = 0 twice, φ = −β the rod's angle:

    ω₂ = −r ω cos θ / (L cos φ),    α₂ = (r ω² sin θ + L ω₂² sin φ) / (L cos φ),
    a_C = −r ω² cos θ − L α₂ sin φ − L ω₂² cos φ,    a_G = (a_B + a_C) / 2,  a_B = −ω² B.

The laws (U-9) for the slider and the rod, and the crank as a link:

- slider: −F32 + F03 + (−F, 0) + (0, −m₃ g) = m₃ (a_C, 0);
- rod: −F21 + F32 + (0, −m₂ g) = m₂ a_G, and (B − G) × (−F21) + (C − G) × F32 = I_G α₂;
- crank: F01 + F21 = 0, and M + B × F21 = 0.

| Quantity | Value (ends) | Unit |
|---|---|---|
| ω₂, the rod's angular velocity | 3.841106397986878 (3.841106397986861 to 3.8411063979868985) | rad/s |
| α₂ | 196.31778015514894 (196.31778015514823 to 196.31778015514957) | rad/s² |
| a_C | 56.239958885912436 (56.23995888591206 to 56.23995888591281) | m/s² |
| M | −13.32198651765662 (−13.321986525934708 to −13.321986509378529) | N m |
| F01 | (188.86395477450367 (188.8639547745031 to 188.86395477450421), −60.68223503469871 (−60.68223520025843 to −60.68223486913899)) | N |
| F32 | (−128.1199794429562 (−128.1199794429564 to −128.11997944295603), 25.70113125233192 (25.701131157726203 to 25.701131346937637)) | N |
| F03 | (0, 30.611242928162298 (30.6112428631207 to 30.611242993203903)) | N |

The ranges of the forces with a y component come from g's radius; the rest is rounding.

The power balance checks the solve by a second principle. The driver's power M ω, the load's power −F v_C, the weight's
power −m₂ g v_Gy and the rate of the kinetic energy dK/dt = m₂ v_G · a_G + I_G ω₂ α₂ + m₃ v_C a_C must satisfy
M ω + P_F + P_g − dK/dt = 0. In the engine's arithmetic:

| Term | Value (ends) | Unit |
|---|---|---|
| M ω | −399.6595955296986 (−399.6595957780412 to −399.6595952813558) | W |
| P_F | 226.5426639423759 (226.54266394237496 to 226.5426639423768) | W |
| P_g | 8.838201016494683 (8.838200963279237 to 8.83820106971013) | W |
| dK/dt | −164.27873057082806 (−164.27873057083047 to −164.27873057082564) | W |
| the balance | 2.8 × 10⁻¹⁴ (−3.016 × 10⁻⁷ to 3.016 × 10⁻⁷) | W |

The balance's range holds zero, so the two laws agree. Over one turn the torque swings from about −13.96 N m near θ =
107.6° to about 13.63 N m near θ = 254.7°, and its mean is zero within the float sum's rounding: the load F is constant
in direction, so its work over a closed cycle is zero, as is the weight's and the change of kinetic energy. These three
figures are float estimates from 3600 samples. The run's `M min` and `M max` give them with their ranges.

U-17. A program whose drivers and given places leave zero freedom after stage 1 is kinematically determined. Its run
steps the clock and, at each step's end, solves the three stages from the drivers at that time. It makes no integrator
step, and the step size sets only where the answers are sampled. A program with freedom left steps the free coordinates
by its integrator (the Tier 8 solver, A8.4), and its unknowns are bound at each step by a stage-3 solve on the step's
state. Its answers carry the World's ranges and are labelled estimated where those are (A5.6, A8.8).

U-18. An unknown is bound at each moment its value is read: once, at the stop, in a program that stops at 0 s. At each
step in a run. Its value is a reading of the run with a trace, so `M at 0 s`, `M max` and `M at landing` are answered by
W6.

### 1.8 An underdetermined program and the toggle

U-19. An unknown whose block is underdetermined (U-11) is refused at its first use: the span of the first slot or
expression that reads it in the program's order, and the moment the run would reach it. The checker finds a
structural deficit before the run (E621). A deficit that appears at a moment, a block whose pivot's range holds zero
there, is found by the run (E853). Either way the error states why the count of equations falls short.

The slider-crank with F unknown as well as M:

```
...
unknown M : N m
unknown F : N
torque drive on crank = M
force load on slider = (-F, 0 N)
equilibrium crank, rod, slider
```

```
free.scene:26:25-25: error E621: M is unbound at its first use, at 0 s: the equilibrium of crank, rod and slider gives
  9 equations, and they hold 10 unknowns (M, F, F01, F21 and F32 with two components each, the slide's push and its
  moment). M, F, F01, F21, F32 and F03 stand in one chain of equations, so the 9 equations fix their ratios and leave
  their common size free; the slide's moment M03 is bound, 0 N m.
  26 | torque drive on crank = M
     |                         - first used here
  27 | force load on slider = (-F, 0 N)
     |                         -- F is in the same chain
  help: state F or M, or add a condition that holds one of them: equation F = 100 N, or a reading the run measures.
```

The toggle. At θ = 180° the crank and the rod lie on one line, and the rod's push on the crank passes through A. Its
moment arm about A, a = r sin(θ + β) / cos β, is zero. In the engine's arithmetic sin(180°) is the range
−4.05 × 10⁻¹⁵ to 3.81 × 10⁻¹⁵ about zero (π's own range and the series' rounding, A1.8, A1.9), so the arm is
−5.01 × 10⁻¹⁶ m to 4.82 × 10⁻¹⁶ m, a range that holds zero. Three programs meet the toggle three ways.

- M unknown, F = 100 N given: M = −F a is bound, M = 0 within −4.82 × 10⁻¹⁴ N m to 5.01 × 10⁻¹⁴ N m.
- F unknown, M = −5 N m given: the crank's moment balance is M = −F a, and F's pivot is a, whose range holds zero.

```
toggle.scene:24:1-33: error E853: at 0 s the equations are singular: F's coefficient in the crank's moment about A
  is the arm of the rod's push, -5.01e-16 m to 4.82e-16 m, and its range holds zero. The crank and the rod lie on one line
  (theta = 180 deg), so a torque on the crank cannot balance a push along the slide: the mechanism is at its toggle.
  F, F01.x, F21.x and F32.x can grow together with no change of any residual.
  help: move theta off 180 deg: at theta = 179 deg the arm is 1.309 mm, and F = 5 N m / arm, 3.82 kN, is bound.
```

- F and M both given: every unknown is bound, and the crank's moment balance is left over as a check (U-15). Its
  residual is M + F a, −5.000000000000051 N m to −4.999999999999951 N m, a range that excludes zero: E852,
  inconsistent.

A range of θ that straddles the toggle, 180° ± 0.1°, gives the arm −2.18 × 10⁻⁴ m to 2.18 × 10⁻⁴ m and the same
E853: the program cannot say on which side of the toggle the crank stands. Near it the force the torque holds grows as
1/a: 3.82 kN at 179° and 38.2 kN at 179.9° for M = −5 N m (float values), the mechanical advantage that presses and
toggle clamps use.

## 2. Shapes and mathematical objects

The owner's note 159, item 5: shapes and pure mathematical entities can be built. The coordinator's ruling (note 160,
item 5): they are values of the kernel, their derived properties proven functions. The kernel's document gives the types
Shape and Function their place among the kernel's types. This section gives their constructors, their properties, the
proofs of the properties and the body's use of a shape.

### 2.1 Shapes as values

U-20. A shape is a value, built by a function of the function table (S17) and bound by `let`. Its coordinates are
places, V(N, m, 0), in the frame of whatever holds it: the scene's frame for a `let`, the body's own frame for a
body's shape (U-26). The shapes, by what they cover:

| Function | Shape | Covers | Tier |
|---|---|---|---|
| `point(p)` | a point | a place | 1 |
| `segment(a, b)` | a straight piece of line | a curve | 1 |
| `polyline(p1, p2, ..., pk)`, k ≥ 2 | a chain of segments | a curve | 1 |
| `circle(c, r)` | the circle of centre c and radius r | a curve | 1 |
| `polygon(p1, ..., pk)`, k ≥ 3 | a simple polygon, its corners in order | a region of the plane | 1 |
| `disc(c, r)` | the region inside a circle | a region of the plane | 1 |
| `box(c, w, h)` | a rectangle of centre c, width w along x and height h along y | a region of the plane | 1 |
| `sphere(c, r)` | the surface at distance r from c, in three axes | a surface | 1 |
| `ball(c, r)` | the solid inside a sphere | a solid | 1 |

A circle is a curve and a disc the region it bounds. A sphere is a surface and a ball the solid it bounds. Each pair has
different properties (a circle has a length and no area). The version 1 words of the body's `shape` property stay:
`shape disc 0.2 m` is `disc((0, 0) m, 0.2 m)`, `shape box 0.4 m by 0.1 m` is `box((0, 0) m, 0.4 m, 0.1 m)`, `shape ring
0.2 m` is `circle((0, 0) m, 0.2 m)` with its mass on the curve, `shape dumbbell 0.3 m` is the two points (±0.15, 0) m
with half the mass at each, and the new `shape segment 0.4 m` is `segment((-0.2, 0) m, (0.2, 0) m)`.

U-21. A polygon is simple: no two of its sides cross, and no corner repeats. The checker decides each pair of sides by
the signs of four orientation determinants on the corners' ranges (the narrow phase's test, A7.1). A sign whose range
holds zero is undecided, and the polygon is refused (E406, A0.11). The corners may run either way. The polygon keeps
their order and its signed area tells the direction.

U-22. Three constructions build a shape from others.

- `shifted(s, v)` moves every point of s by the vector v.
- `turned(s, θ, about = p)` turns s by the angle θ about the place p in a plane (A1.27's sense: counterclockwise
  positive). In three axes it takes an axis, `turned(s, θ, about = p, axis = u)`.
- `union(s1, s2, ...)` is the shape covering each part. The parts cover one kind (curves, regions or solids), and their
  interiors are disjoint: two parts that may overlap would count the overlap twice in every additive property, so the
  union is refused where the checker cannot prove the interiors apart (E406, with the pair of parts named, A0.11). Parts that touch along a side are accepted.

### 2.2 Derived properties as proven functions

U-23. The properties are functions of the function table, each computed in the engine's arithmetic, so each value
carries the range of every point its inputs allow.

| Function | Takes | Result | Tier |
|---|---|---|---|
| `length(s)` | a curve | Q(m) | 1 |
| `area(s)` | a region | Q(m²) | 1 |
| `volume(s)` | a solid | Q(m³) | 1 |
| `centroid(s)` | any shape | V(N, m) | 1 |
| `inertia(s, mass = m, about = p)` | a curve, a region, a solid or a set of points, the mass spread evenly | Q(kg m²), about the axis through p normal to the plane; in three axes, the inertia tensor of the kernel's matrix type about p | 6 |

The formulas, each derived where it is first used, with its proof's source:

- A polygon's area. Green's theorem turns the area into a sum over the boundary, A = ½ ∮ (x dy − y dx). On the side from
  (x_i, y_i) to (x_{i+1}, y_{i+1}), with x and y linear in a parameter, the integral is c_i = x_i y_{i+1} − x_{i+1} y_i,
  so A = ½ Σ c_i, the surveyor's formula (A. L. F.

  Meister, 1769; C. F. Gauss, 1795). The sign of A gives the corners' direction; `area` returns |A|.
- Its centroid. By Green's theorem with P = 0, Q = x²/2, ∬ x dA = ½ ∮ x² dy, and on each side the integral is
  c_i (x_i + x_{i+1}) / 6, so C_x = Σ c_i (x_i + x_{i+1}) / (6 A), and C_y likewise with y.
- Its second moment about the origin. ∬ y² dA = −⅓ ∮ y³ dx, and ∬ x² dA = ⅓ ∮ x³ dy. On each side these give c_i (y_i² +
  y_i y_{i+1} + y_{i+1}²) / 12 and c_i (x_i² + x_i x_{i+1} + x_{i+1}²) / 12. Their sum J_O = Σ c_i (x_i² + x_i x_{i+1} +
  x_{i+1}² + y_i² + y_i y_{i+1} + y_{i+1}²) / 12 is the polar second moment (C. Steger, "On the calculation of arbitrary
  moments of polygons", technical report FGBV-96-05, Technische Universität München, 1996).
- Its moment of inertia. With the mass m spread evenly, the density is ρ = m / A and I_O = ρ J_O. About the centroid,
  I_C = I_O − m |C|², the parallel axis theorem read backward (A6.2, `physics.rotation.closed_form.parallel_axis`).
- A segment's and a polyline's length: Σ |p_{i+1} − p_i|, each norm Euclid's (A1.26). A segment's inertia about its
  midpoint is m ℓ² / 12, the thin rod, which `Box` with height zero gives (A6.2).
- A circle's length 2π r and a disc's area π r², with π's range (A1.9). A disc's inertia about its centre ½ m r², a
  ring's m r², a ball's ⅖ m r² (A6.2).

A worked case. The L-shaped plate `polygon((0, 0) m, (0.3, 0) m, (0.3, 0.1) m, (0.1, 0.1) m, (0.1, 0.2) m, (0, 0.2) m)`
of mass 2 kg (exact), in the engine's arithmetic:

| Property | Value (ends) | Exact value |
|---|---|---|
| area | 0.04 (0.03999999999999998 to 0.040000000000000022) m² | 1/25 m² |
| centroid | (0.125 (0.12499999999999977 to 0.12500000000000023), 0.07500000000000001 (0.07499999999999986 to 0.07500000000000014)) m | (1/8, 3/40) m |
| J_O | 0.001266666666666667 (0.0012666666666666647 to 0.0012666666666666684) m⁴ | 19/15000 m⁴ |
| I_C | 0.02083333333333335 (0.02083333333333299 to 0.020833333333333652) kg m² | 1/48 kg m² |

The same plate as `union(box((0.15, 0.05) m, 0.3 m, 0.1 m), box((0.05, 0.15) m, 0.1 m, 0.1 m))`, its mass shared by
area (1.5 kg and 0.5 kg), gives I_C by each box's m (w² + h²) / 12 (`physics.rotation.shapes.Box`) and the parallel
axis theorem: 0.020833333333333336 (0.020833333333333253 to 0.02083333333333341) kg m². The difference of the two is
1.4 × 10⁻¹⁷ kg m², with the range −4.2 × 10⁻¹⁶ to 4.0 × 10⁻¹⁶ kg m², which holds zero: the general formula and the
composite rule agree (the owner's rule that every simplified formula is shown to agree with the general law).

### 2.3 Mathematical objects as values

U-24. A function is a value, defined by a statement:

```ebnf
function      = "function" NAME "(" parameter { "," parameter } ")" "=" expr NEWLINE ;
parameter     = NAME ":" [ 'vector' ] ( unit | ONE ) ;
```

The body may call other functions and use lets. A function that calls itself, directly or through others, is refused as
a cycle of lets is (E310), so evaluation stays total (D8's reason, S40). `function` is a fifth keyword of version
2. A function's type is its parameters' types and its body's type, found by S10's synthesis. A function of one
quantity that gives a place is a parametrised curve:

```
...
let omega = 180 deg/s
function wheel_point(t : s) = (1 m) * (omega * t / 1 rad - sin(omega * t), 1 - cos(omega * t))
let arch = curve(wheel_point, from = 0 s, to = 2 s)
ask length(arch)
```

traces one arch of the cycloid of a wheel of radius 1 m: ω t runs over exactly one turn in 2 s.

- `curve(f, from = a, to = b)` is the curve of f over [a, b], a shape that covers a curve.
- Its length is ∫ |f′(t)| dt over [a, b], f′ by dual numbers (`mathematics.calculus`, exact within its range), the
  integral by Simpson's rule on 2n panels with the remainder bounded by (b − a) h⁴ max |g⁽⁴⁾| / 180, g = |f′|, the
  fourth derivative's range found by nested duals on each panel. The engine has the panels' rule with a given curvature
  bound (`physics.relativity.general.clocks`, A15a.4) and the float Gauss–Legendre rule (`mathematics.quadrature`), with
  no remainder. The proven rule is row BG6's. A curve whose g has no derivative in a panel (a cusp, as the cycloid has
  at each end) is split there, and the panels beside the cusp take the bound of g's range times their width.
- The check: a full circle of radius 1 m has length 2π m, and an arch of the cycloid of radius r has length 8 r
  (Christopher Wren, 1658, as John Wallis printed it in 1659), so `length(arch)` must hold 8 m.

U-25. A set of points is a shape. `points(p1, ..., pk)` is a finite set: its centroid is the mean of its places, and its
inertia with masses `masses = (m1, ..., mk)` is Σ m_i |p_i − p|², the sum `LumpedRod` and `Dumbbell` make (A6.22). A
region given by an inequality, `region(g, within = B)` with g a function of a place and B a box, is the set {p in B :
g(p) ≤ 0}. Its area is bounded by paving B: a cell where g's range lies below zero is inside, a cell where it lies above
zero is outside, and the rest is halved, down to a stated depth (L. Jaulin, M.

Kieffer, O. Didrit and É. Walter, *Applied Interval Analysis*, 2001, chapter 3). The cells inside give the lower bound
of the area and the cells inside or undecided the upper bound, so the area is a proven range whose width the depth sets.
Row BG7 builds it, checked on the unit disc, g = x² + y² − 1 m², whose two bounds must hold π m².

### 2.4 How a body takes a shape

U-26. A body's `shape` takes a shape value or a version 1 word. The shape is written in the body's own frame. When a
body takes a region or a solid, its reference point, the place `x` gives, is the shape's centroid, the centre of mass
for an even spread (A6.2). The shape is moved so that its centroid is the body's origin, and `world.py explain` prints
the move.

Named points of the shape stay attached: a segment's `start`, `end` and `centre`, a box's `centre` and `corner[k]`, a
polygon's `corner[k]`, any shape's `centroid`. A joint's anchor is one of them (section 1.6) or a fixed place. The
body's moment of inertia is `inertia(shape, mass = m, about = centroid)`, so the version 1 bodies (a disc, a box, a
dumbbell, a ring) keep their moments exactly.

The existing construct: `body` with `mass` and `shape` lowers to `add_rigid_body` with a shape of
`physics.rotation.shapes` (Tier 6, rule S32). Rows BG4 and BG5 make a shape value reach the same call: a new class
`Shaped` in `physics/rotation/shapes.py`, built from any region, gives the rigid body its moment by U-23 and its lumps
for a distant pull by the region's centroid (A6.6), registered as A6.23, "A shaped body's moment comes from its region,
the mass spread evenly". A disc and a box have an outline for contact (A7.1, `physics.collision.outline.has_outline`).
Any other shape is accepted as a body's shape and refused for contact (E801 at the lowering, the help naming A7.1).

### 2.5 What the engine has, and the gap

| Needed | In the engine | Gap |
|---|---|---|
| a disc, a ball in a plane, a ring, a box, a dumbbell, a rod of lumps, each with its moment about its centre | `physics/rotation/shapes.py` (A6.2, A6.22) | none |
| the parallel axis theorem | `physics.rotation.closed_form.parallel_axis` (A6.2) | none |
| a convex polygon's corners and normals for contact | `physics/collision/outline.py` (A7.1) | area, centroid and moments of a polygon; a concave polygon |
| a body's inertia tensor in space, an ellipsoid | `physics.rotation.space.InertiaTensor`, `Ellipsoid` (A6.15) | a ball's and a box's tensor from the shape value |
| a point, a segment, a polyline, a circle, a sphere as values | the Tier 1 `path` kinds (circle, cycloid, polygon) as motions | the geometric types and their checks (BG1) |
| union, shift, turn | `physics.rotation.body.turned` turns a vector | the constructions with the disjointness test (BG3) |
| derivatives of a function | `mathematics.calculus.Dual`, `mathematics.slopes` (A5.18, A5.23) | none |
| a proven integral | Simpson with a given bound (A15a.4); Gauss–Legendre in floats | a proven quadrature in `mathematics/` with its own bound (BG6) |
| a region by an inequality | none | the paving (BG7) |

## 3. Spacetime, frames and clocks

The owner's note 159, item 4: time and space are not absolute, and gravity goes from a force to geometry. The language
must in time express both. The coordinator's ruling (note 160, item 4): version 1's time is the coordinate time of one
frame, with its assumption named. Part 3 makes the frame and the clock explicit in every reading, so special
relativity's proper time and general relativity's metric enter as a change of the scene's spacetime within the same
language.

### 3.1 What makes version 1's time absolute

U-27. A version 1 program reads every quantity in one frame, the scene's, at one time, the scene's clock. These
assumptions make the frame and the time absolute, each enforced in the engine on the line its id names:

| Id | Statement | Where it binds |
|---|---|---|
| A0.1 | One clock for everything: a single universal t, identical for every object | `Particle1D.step`; the scene's one clock |
| A1.3 | Lengths are measured by the scene's metric, within one frame, at one moment of that frame | `mathematics.metric` |
| A1.13 | Velocities add, Galilean relative motion, with no limit on their size | the readings of one body from another |
| A2.10 | The frame is inertial: Newton's laws hold in the frame positions are given in | the scene steps in its own frame |
| A2.18 | Every interaction is a pair at one instant | the third law, simultaneity across a distance |
| A2.20 | A frame that accelerates is read from the scene's own, which steps in its own inertial frame | `physics.dynamics.frames` |
| A5.1 | Gravitation acts instantly at a distance | each pull reads the other body's place at the same moment |
| A6.14 | A rigid body passes a push across itself at once | the infinite speed of sound |

A relativistic scene (Tier 13b) keeps one coordinate time and names it: "The scene's clock is its frame's; each body
keeps its own" (A13.20), with every inertial frame related by Lorentz's transformation (A13.4, A13.21), A2.18's
instant pair and A6.14's rigid body refused (A13.14 to A13.16).

U-28. Version 1's programs need nothing of this section. The default records of the kernel's document gain two:
`spacetime newton` (A0.1, A1.13, A2.10, A5.1) and the reading frame `lab`, the scene's own. Every reading is then
`in lab` and every moment a time on lab's clock, and the printer writes neither, as it writes no default (S36). The
lowering and the runs of the corpus are unchanged, which the parity run of Tiers 0 and 1 checks bit for bit (Q6, row
BT1).

### 3.2 The frame as a value

U-29. A frame is a value of the kernel, declared by the construct `frame`:

```
...
frame Train moving (179875474.8, 0) m/s
frame Cab riding Car
frame Turntable riding Disc
  turning on
```

- `frame NAME moving V` is an inertial frame whose origin moves at the constant velocity V in lab, crossing lab's
  origin at t = 0. Tier 1 (A1.13).
- `frame NAME riding B` has its origin at the body B's centre and its axes parallel to lab's, or turning with B where
  `turning on` is stated. Tier 2 (A2.20), the version 1 construct `frame <body> [turning]` given a name.
- `lab` is the scene's own frame, a reserved name. Train's speed above is 0.6 c written in m/s: c is
  299 792 458 m/s exactly (A13.1), so 179 875 474.8 m/s is exact.

Version 1's `frame <body>` without a name stays: it sets the frame the sandbox draws in, an annotation's work, and it
lowers to `set_frame` as now.

U-30. A reading names its frame with `in`:

```ebnf
postfix       = primary reading_tail [ "in" NAME ] [ sample ] ;
```

`Ball.x in Train`, `Ball.v in Cab`, `Ball.x in Train at 2 s`. After a reading, `in` followed by NAME is the frame; in a
`param`, `in` followed by `[` is the range (one token decides). The frame must be a declared frame (E306). A reading
with no frame is in lab.

- In `spacetime newton`, `R in F` is the Galilean change of frame: x′ = x − X_F(t), v′ = v − V_F(t), a′ = a − A_F(t),
  and for a turning frame the turned components with the Coriolis and centrifugal terms counted
  (`physics.rotation.frames`, A2.20). Time is shared: t′ = t (A0.1).
- In `spacetime minkowski`, `R in F` is Lorentz's: an event (ct, x) is seen as F's boost gives it
  (`physics.relativity.special.lorentz.Boost`, A13.4); velocities compose by Lorentz's rule (A13.11). A frame that
  rides an accelerating body is refused there (E306's help names the momentarily comoving frame, a later row).

U-31. A moment names its clock. `at T` after a reading in frame F is the time T on F's clock: the event on the body's
worldline where F's coordinate time is T. `Ball.x in Train at 2 s` is the place, in Train, of the event of Ball's
worldline that Train dates 2 s. The run finds that event by bisection inside the step that holds it, as a watch's
crossing is located (W6). A body's own clock is the reading `Ball.tau`, its proper time, the integral of dt/γ along
its worldline (A13.10, `Scene.proper_time`). In `spacetime newton`, `Ball.tau` equals lab's t (A0.1; `Scene.proper_time`
returns the scene's time in a Newtonian scene). The version 1 spelling `Ball.proper_time` stays as a second
spelling, and the printer writes `tau`, as D16 keeps `degrees` beside `deg`.

### 3.3 Simultaneity in watches and stops

U-32. An event is a place in spacetime, the same for every frame: a watch's crossing, `Ball.x in Train reaches 0 m`,
fires at the event where the reading in Train crosses 0 m, and `A meets B` at the event where two worldlines meet, which
every frame agrees on. An event's time depends on the frame: `landing.time` is lab's, `landing.time in Train` is
Train's. A difference of two events' times is frame-free where the two are surely timelike apart, since their order is
then kept in every frame (A13.22). Where their separation may be spacelike, the answer depends on the frame and the
program must name one (E306 at the expression, the help naming A13.3).

U-33. `stop at T in F` ends the run on F's surface of simultaneity t_F = T; `stop at T` is `stop at T in lab`. `stop
when W in F` ends it on the surface of F's simultaneity through W's event. The run steps in lab's coordinate time
(A13.20). For a stop in another frame it carries each body until its worldline crosses the surface, and reads each
body's final state at its own crossing. In Minkowski spacetime F dates the event (t, x) at t_F = γ_F (t − v_F · x / c²)
(A13.4), so the surface t_F = T is, in lab's coordinates, t = T / γ_F + v_F · x / c². Body i crosses it at the lab time
t_i that solves t_i = T / γ_F + v_F · x_i(t_i) / c², found by bisection inside the step that holds it.

Bodies at different places cross at different lab times. The record lists each body's crossing in lab's time. In
`spacetime newton` all frames share one surface, t = T, so `in F` changes nothing there.

Einstein's train (A. Einstein, *Relativity: The Special and the General Theory*, 1917, chapter 9) as a program:
two flashes at x = ±300 m at t = 0 in lab, the train moving at 0.6 c (γ = 1.25, exact). In Train the front flash comes
first: t′ = γ (t − v x / c²) = ∓225 m / c = ∓7.505192141958422 × 10⁻⁷ s, the 225 m exact and c exact, so the ends are
the division's rounding.

```
...
spacetime minkowski
frame Train moving (179875474.8, 0) m/s
event front
  time 0 s
  place (300, 0) m
event rear
  time 0 s
  place (-300, 0) m
stop at 1 us
ask front.time in Train
ask rear.time in Train
```

U-34. Under general relativity a frame is local: a frame is a body's, its axes carried along its worldline, and no
frame extends across a curved region. `R in F` of a body away from F's worldline is refused (E306, the help naming
the chart's coordinates). The chart's coordinates are readings of their own (`Mercury.r`, `Mercury.phi`, `Mercury.t`,
the Schwarzschild coordinates of A15b.1), and `stop at T` stops on the chart's surface t = T.

### 3.4 Gravity as a law and gravity as geometry

U-35. `spacetime` is a setting of the scene, one word, stated once:

| Setting | Tier | Gravity | The time | Assumptions |
|---|---|---|---|---|
| `spacetime newton` | 0, the default | a force in the scene's frame: the planet's pull, `gravitation on` | absolute, one clock | A0.1, A1.13, A2.10, A5.1 |
| `spacetime minkowski` | 13b | a force, acting at once (A13.16 refuses it) or at light's speed (A13.30) | each frame's coordinate time; each body's proper time | A13.1 to A13.4, A13.10, A13.20 |
| `spacetime weak_field` | 15a | the metric ds² = −(1 + 2Φ/c²) c² dt² + (1 − 2Φ/c²) dx² of the scene's planet | clocks run at √(1 + 2Φ/c² − v²/c²) | A15a.1, A15a.2, A15a.5 |
| `spacetime schwarzschild` | 15b to 15c | the exact field of one static mass; bodies on timelike geodesics, light on null ones | the chart's t; each body's τ | A15b.1, A15b.2, A15c.1, A15c.2 |
| `spacetime flrw` | 18a | the expanding universe's metric, one scale factor | cosmic time, the comoving observers' proper time | A18.1 |

`relativity on` (Tier 13b, A13.19) is a second spelling of `spacetime minkowski`, and the printer writes `spacetime`.

U-36. Under `newton` and `minkowski`, gravity is a law: a force each body feels, read in `Ball.force`, and a body
resting on the ground is in equilibrium (U-4) under its weight and the ground's push. Under `weak_field` and
`schwarzschild`, gravity is the metric: a body with no other force moves on a geodesic, its `force` reading holds no
gravitational term, and its proper acceleration, `Ball.proper_acceleration`, is the other forces over its mass. A ball
resting on the ground then reads a proper acceleration of g upward, the ground's push alone, and its coordinate
acceleration `Ball.a in lab` reads zero. The same lines of a program run under both: the planet, the bodies, their
places and velocities.

The `spacetime` line chooses the law. The checker refuses what a spacetime cannot hold: a rigid body or a spring acting
at once under `minkowski` (A13.14, A13.15), `R in F` across a curved region (U-34).

Two programs that differ in their spacetime. Mercury about the Sun under `spacetime newton` with `gravitation on` closes
its ellipse. Under `spacetime schwarzschild`, the `gravitation` line removed since the metric carries gravity, its
perihelion advances by 42.98 arcseconds a century, general relativity's figure (Park et al. 2017, 42.9799), against the
residual Clemence's figures leave, 42.56 ± 0.94 arcseconds a century (`dataset MERCURY_PERIHELION "Mercury's perihelion
advance not explained by the planets"`): 0.45 σ apart, agreeing within 3 σ (A0.40). The tower of Pound and Rebka under
`spacetime weak_field`: two clocks 22.5 m apart (the program writes the height with a range it states, since the record
prints it with none, D13) differ in rate by g h / c² = 2.4585 × 10⁻¹⁵ to the first order (A15a.3), from g = 9.82022 ±
3.5 × 10⁻⁶ m/s² and h = 22.5 m. G's radius moves the figure by 4 × 10⁻⁷ of itself, and the height's stated range sets
the rest.

For the two directions 2 g h / c² = 4.917 × 10⁻¹⁵, against the record's (5.13 ± 0.51) × 10⁻¹⁵ (`dataset GRAVITY_CLOCKS
"Pound and Rebka's shift, source below minus source above"`), 0.42 σ apart. Under `spacetime newton` both clocks read t,
and the shift is zero, 10 σ from the record: the program shows why the clocks cannot be absolute.

### 3.5 What each tier's cutover adds

The ladder stays as `physics/tiers.py` gives it. Each tier's cutover (M10) writes its programs against the kernel and
adds:

| Tier | Cutover adds | Rows |
|---|---|---|
| 0 and 1 | nothing written; the default records `spacetime newton` and frame `lab`; frame and clock fields in the intermediate form; `frame NAME moving V` and `R in F` (Galilean) at Tier 1 | BT1, BT2 |
| 2 | `frame NAME riding B [turning]`, the accelerating frames of A2.20 named | BT2 |
| 13b | `spacetime minkowski`, Lorentz frames, `tau`, moments on a frame's clock, stop surfaces, frame-dependent event times | BT3, BT4 |
| 15a | `spacetime weak_field`, clocks at rest and moving in the planet's field | BT5 |
| 15b to 15d | `spacetime schwarzschild`, geodesic motion, local frames, the chart's readings, light's null geodesics | BT6 |
| 18a | `spacetime flrw`, cosmic time as the slicing, comoving frames, readings of redshift and proper distance at a cosmic time | BT7 |

## 4. The codes of this part

| Code | Phase | Rule | Message (the template) | Help |
|---|---|---|---|---|
| E440 | types | U-1 | NAME is a count, a switch or a word, and an unknown is a quantity the solver binds | the value, or a sweep |
| E441 | types | U-3 | SLOT is read before any solve, and NAME is an unknown | a known value |
| E442 | types | U-2, U-12 | NAME enters an equation that is nonlinear in the unknowns, and has no range to search | `unknown NAME ... in [L, U]` |
| E443 | types | U-1 | READING is a held property, whose type is the property's own | remove the colon and the type |
| E444 | types | U-6 | the equation holds no unknown | `compare A with B` |
| E445 | names | U-7 | the joint J holds A and B, and the reaction names C | A or B |
| E446 | types | U-16 | the accelerations of the link L would be unknowns, and a link has no mass to fix them (A8.31, A10.3) | a driver (motion) on it, or its mass |
| E620 | counts | U-11 | NAME appears in no equation | a condition that holds it, or remove it |
| E621 | counts | U-11, U-19 | NAMES are unbound at their first use: N equations hold M unknowns, and the chain is | state one of them, or add a condition |
| E622 | counts | U-11, U-15 | the equations E... are left over, and their residuals cannot be checked before the run | none; the run checks them (a warning) |
| E851 | run | U-19 | NAME is unbound at T, its first use: the reason | the condition to add |
| E852 | run | U-15 | at T the residual of E is R, its range L to U excludes zero: the conditions contradict each other | the conditions to review |
| E853 | run | U-13, U-19 | at T the equations are singular: the pivot of NAME is P, its range holds zero; the unknowns that move together | the configuration to avoid |
| E854 | run | U-14 | no solution lies in the ranges of NAMES | a wider range, or the conditions |
| E855 | run | U-14 | the equations have K solutions in the ranges of NAMES: each printed | a narrower range |
| E856 | run | U-14, D21 | the search reached 1000 cells with K open | a narrower range |
| E857 | run | U-2 | NAME's solution V lies outside its stated range L to U | the range, or the conditions |

E622 is a warning: the checker records the leftover equations, and the run's residual decides them (U-15).

## 5. Build rows

The rows run after B41 (the cutover of Tier 1, section 12.2 of the specification) and after the kernel's rows of
`language_part3_kernel.md` that give the types they name. Each is a sprint of 30 to 45 minutes for one builder, with one
checkable result. The touched tests run once at its end. The engine's rows (BU1 to BU6, BG1 to BG4) need no compiler row
and may start at once. The slider-crank's four programs of section 1 are the benchmark of the unknowns (BU13): their
numbers above are the gate.

| Id | Result, the check that closes it | Files | Tests | Programs | After |
|---|---|---|---|---|---|
| BU1 | `mathematics.linear.interval_solve(matrix, right, row_units, column_units)`: elimination on the scaled system, the pivot of largest lower bound, `SingularSystemError(row, column, pivot)` where a pivot's range holds zero (A0.11), and the nominal null vector of a singular block; the slider-crank's 9 × 9 statics gives M = −7.551422131412529 N m with ends inside ±1 × 10⁻¹³ N m, the toleranced M holds −7.6447 to −7.4585 N m, and θ = 180° with F unknown is refused naming F, F01.x, F21.x, F32.x | `mathematics/linear.py` | `tests/test_mathematics_linear_solve.py` | none | B41 |
| BU2 | `mathematics/structure.py`: the matching of Hopcroft and Karp, the Dulmage–Mendelsohn parts, the blocks in triangular order by Tarjan's components; the statics is one block of 9, the program with F and M unknown has an underdetermined part holding both, and one extra equation is the overdetermined part | `mathematics/structure.py` | `tests/test_mathematics_structure.py` | none | B41 |
| BU3 | `mathematics/krawczyk.py` (moved from `physics/analytical/krawczyk.py`, which calls it) with unit scaling, and `mathematics/paving.py`, the bisection of U-14 bounded at 1000 cells; θ for M = −5 N m gives the two cells of section 1.5, and the slider-crank's configuration block one cell holding x_C = 0.3405124837953328 m | `mathematics/krawczyk.py`, `mathematics/paving.py`, `physics/analytical/krawczyk.py` | `tests/test_mathematics_krawczyk.py`, `tests/test_tier10_*` touched | none | BU1 |
| BU4 | the slide joint, `SlideJoint` in `physics/constraints/joints.py`, A8.30 "A slide holds a point on a line and the body's angle, with no friction along it": two rows in the Tier 8 solver; a box pushed at 30° to a slide keeps its offset and angle within the solver's residual for 1 s | `physics/constraints/joints.py`, `physics/assumptions/tier8.py` | `tests/test_tier8_slide.py` | none | B41 |
| BU5 | `physics/constraints/multipliers.py`, A8.32 "A joint's reaction is its multiplier, solved directly": the three stages of U-8 for planar bodies and links (A8.31), hinges, slides, fixed places, applied forces and torques and drivers, each row with its source; the statics and dynamics numbers of sections 1.6 and 1.7 to their printed ends, and the power balance holding zero | `physics/constraints/multipliers.py`, `physics/assumptions/tier8.py` | `tests/test_tier8_multipliers.py` | none | BU1, BU3, BU4 |
| BU6 | the driver, A8.33 "A given motion is held by a driver whose reaction is a multiplier": a row of the Tier 8 solver; a Scene run of the crank at 30 rad/s, where the driver's impulse over the step at 120° agrees with −13.32198651765662 N m within the solver's declared range (A8.8) | `physics/constraints/joints.py`, `simulation/constraints.py` | `tests/test_tier8_driver.py` | none | BU4, BU5 |
| BU7 | the grammar of section 1.1 and U-24, the joint's `slide` form and the `reaction` and `moment` properties, the `link` row, in `grammar.ebnf` and the parser; each new production decided both ways at its place of section 2.10; E200 at each new place | `next/parser.py`, `next/tables/grammar.ebnf`, `next/tables/constructs/tier08.toml` | `tests/test_language_parser.py` (part 3) | the benchmark programs | B41, K11 |
| BU8 | the checker's types of unknowns and the degree of U-12: E440 to E446; the degree of each expression of the benchmarks; `slider.x.x`'s type from the property | `next/unknowns.py` | `tests/test_language_unknowns.py` | the benchmark programs, golden | BU7 |
| BU9 | the counts of U-11 in the checker through `mathematics.structure`: E620 to E622 with the first use's span (U-19), the message of section 1.8 exactly | `next/system.py` | `tests/test_language_system.py` | golden | BU2, BU8 |
| BU10 | the intermediate form's `system` field (unknowns with types, ranges and spans; conditions with their bodies; the stages' blocks) and its lowering; the statics benchmark lowers to its calls and its system, printed as JSON (I5) | `next/form.py`, `next/lower.py` | `tests/test_language_form.py`, `tests/test_language_lower.py` | the benchmark programs | BU9, B23 |
| BU11 | the solve at a moment, `simulation/solve.py`: the stages, the kinematically determined run of U-17, E851 to E857 at the run; the toggle's three programs give M = 0, E853 and E852 | `simulation/solve.py`, `next/run.py` | `tests/test_language_solve.py` | the benchmark programs | BU5, BU6, BU10 |
| BU12 | the answers of unknowns (U-18): `ask M`, `M at T`, `M min`, `M max`, each with its range and its label; the run's printout of section 1.6 exactly | `next/answers.py` | `tests/test_language_answers.py` (unknowns) | the benchmark programs | BU11 |
| BU13 | the benchmark: `slider_crank_statics.scene`, `slider_crank_tolerances.scene`, `slider_crank_driven.scene`, `slider_crank_free.scene` and `slider_crank_toggle.scene` with their golden outputs; the driven program's `M min` and `M max` hold the float estimates −13.96 N m and 13.63 N m | `tests/language/benchmarks/` | `tests/test_language_benchmarks.py` | the five programs | BU12 |
| BG1 | `mathematics/geometry.py`: point, segment, polyline, circle, polygon, disc, box, sphere, ball as types with their checks, a polygon's simplicity decided on ranges (U-21) | `mathematics/geometry.py` | `tests/test_mathematics_geometry.py` | none | B41 |
| BG2 | the properties of U-23 with their ranges: the L-shaped plate's four rows of section 2.2 to their printed ends; a box's and a disc's moments equal `physics.rotation.shapes`' | `mathematics/geometry.py` | `tests/test_mathematics_geometry.py` | none | BG1 |
| BG3 | `shifted`, `turned`, `union` with the disjointness test; the L-plate as a union of two boxes agrees with the polygon, the difference's range holding zero; two overlapping discs refused | `mathematics/geometry.py` | `tests/test_mathematics_geometry.py` | none | BG2 |
| BG4 | `Shaped` in `physics/rotation/shapes.py`, A6.23: a rigid body from any region; the L-plate turning under a torque of 0.1 N m has α = 4.8 rad/s² (0.1 / (1/48)), exact within its range | `physics/rotation/shapes.py`, `physics/assumptions/tier6.py` | `tests/test_tier6_shaped.py` | none | BG3 |
| BG5 | the shape functions and properties in `functions.toml`, the Shape type, a body's `shape S`, the named points of U-26; the version 1 shape words lower as before (the corpus of Tier 6 unchanged) | `next/tables/functions.toml`, `next/check.py`, `constructs/tier06.toml` | `tests/test_language_shapes.py` | the L-plate program, the corpus of Tier 6 | BG4, BU7, K8 |
| BG6 | `function` and `curve` (U-24) and the proven Simpson rule in `mathematics/quadrature.py`; a circle of 1 m has length 2π m and the cycloid's arch 8 m, each inside its proven range | `mathematics/quadrature.py`, `next/functions.py` | `tests/test_mathematics_quadrature.py`, `tests/test_language_functions.py` | the cycloid program | BG5 |
| BG7 | `points` and `region` (U-25) with the paving; the unit disc's bounds hold π m² and differ by under 1 % of it | `mathematics/paving.py`, `mathematics/geometry.py` | `tests/test_mathematics_paving.py` | none | BG6, BU3 |
| BT1 | the frame and clock fields of each reading in the intermediate form; the default records `spacetime newton` and `lab`; the parity run of Tiers 0 and 1 equal bit for bit | `next/form.py`, `next/defaults.py` | `tests/test_language_form.py`, the parity run | the corpus of Tiers 0 and 1 | B41 |
| BT2 | `frame NAME moving V`, `frame NAME riding B [turning]`, `R in F` in Newton's spacetime (U-29, U-30); a ball dropped in a train at 30 m/s reads a vertical line in Train and a parabola in lab | `next/frames.py`, `constructs/tier01.toml`, `tier02.toml` | `tests/test_language_frames.py` | a Tier 2 program | BT1, K4 |
| BT3 | `spacetime minkowski` (with `relativity on` its second spelling), Lorentz frames, `tau`, moments on a frame's clock (U-31); a muon's `tau` at arrival equals the Tier 13b preset's within its range | `next/frames.py`, `constructs/tier13b.toml`, `readings.toml` | `tests/test_language_spacetime.py` | the corpus of Tier 13b | BT2, K10 |
| BT4 | the stop surfaces and frame-dependent event times (U-32, U-33); Einstein's train gives ∓7.505192141958422 × 10⁻⁷ s | `next/run.py`, `simulation/scene.py` (a stop surface) | `tests/test_language_simultaneity.py` | the train program | BT3 |
| BT5 | `spacetime weak_field` (U-35); the tower's two clocks give 2 g h / c² = 4.917 × 10⁻¹⁵ and the evidence line agrees with the record within 3 σ | `constructs/tier15a.toml`, `next/frames.py` | `tests/test_language_tier15a.py` | the tower program | BT4 |
| BT6 | `spacetime schwarzschild`, geodesics, local frames and the chart's readings (U-34, U-36); Mercury's two programs, one line apart, give a closed ellipse and 42.98 arcseconds a century | `constructs/tier15b.toml`, `next/frames.py` | `tests/test_language_tier15b.py` | the two Mercury programs | BT5 |
| BT7 | `spacetime flrw`, cosmic time and comoving frames; a comoving galaxy's redshift at a cosmic time equals the Tier 18a preset's within its range | `constructs/tier18a.toml` | `tests/test_language_tier18a.py` | the corpus of Tier 18a | BT6, K27 |

## 6. Decisions, and the questions for the owner

Each decision below is taken under the coordinator's rule (item 94) and recorded with its reason; the owner may
overrule any. Those marked owner-level change what a person writes.

| Id | Decision | Reason | Owner-level |
|---|---|---|---|
| P3S1 | `unknown`, `equilibrium`, `motion`, `equation` and `function` are keywords of version 2. | D1: a reserved name changes an old program's meaning, so a new version carries it. | yes |
| P3S2 | A branch is chosen by an unknown's stated range, and two solutions in it are an error (E855). | A range is a claim the program makes and the solver can prove; a starting guess proves nothing about which root was found. | yes |
| P3S3 | A statics program stops at 0 s; the solve binds at the stop. | D19 asks every program for a stop; a statics problem is the state at one moment, and a second construct for that moment would duplicate `stop`. | yes |
| P3S4 | A reaction is named in its joint's block with the body it acts on, `reaction F21 on crank`. | The free-body diagram names each reaction by the part it acts on and the part that exerts it; the third law gives the other part's (A2.18). | yes |
| P3S5 | A body with its mass neglected is a `link`, with its own assumption (A8.31) and its model error. | A2.2 refuses a zero mass; the textbook's massless part is an idealization with a first omitted term, the weight and the inertia forces. | yes |
| P3S6 | `tau` is the reading of a body's own clock, and `proper_time` its second spelling. | The brief's example writes `Ball.tau`; the printer keeps one spelling (D16's precedent). | yes |
| P3S7 | The scene's frame is the reserved name `lab`. | A reading's frame must have a name the program can write; "lab frame" is the physics term. | yes |
| P3S8 | A union of shapes that may overlap is refused. | Every additive property (area, centroid, inertia) would count the overlap twice; boolean geometry with a difference is a later row. | no |
| P3S9 | Under a curved spacetime a frame is local, and a reading in a frame of a distant body is refused. | General relativity has no frame that extends across a curved region (C. W. Misner, K. S. Thorne and J. A. Wheeler, *Gravitation*, 1973, chapter 13). | no |
| P3S10 | A kinematically determined run solves at each step with no integrator, and its answers are proven. | Its motion is given; integrating it would add a truncation the drivers do not have. | no |

The questions for the owner, each with the decision taken meanwhile:

1. Version 2 for part 3's keywords, or a version 1 with them reserved at the cutover's migration (D32's renames)?
   Taken: version 2 (P3S1).
2. `Ball.tau` or `Ball.proper_time` as the printed spelling? Taken: `tau` (P3S6).
3. `lab` as the scene's frame's name? Taken (P3S7).
4. Massless parts as `link`, or every part with a mass and the weight carried? Taken: `link` with its model error
   (P3S5).
5. Should a nonlinear unknown with no range search a default box (an angle's full turn, a place within the scene's
   size), or be refused (E442)? Taken: a declared unknown is refused, since a default box would be a claim the program
   does not make. A held angle takes one turn, which claims nothing (U-2).
