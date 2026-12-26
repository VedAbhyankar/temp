# The equation of motion

The second law of the *Principia* reads: "Mutationem motus proportionalem esse vi motrici impressae, & fieri secundum lineam rectam qua vis illa imprimitur", the change of motion is proportional to the motive force impressed, and takes place along the straight line in which that force is impressed.[@newton1726principia, Axioms, Law II] The change it speaks of is a finite change of the quantity of motion: a given force produces a given change, twice the force twice the change, whether the force acts at once or by degrees. A force that acts without pause, like the pull of the Sun on a planet, Newton handles in the first proposition of Book I as a series of blows at equal small intervals, and lets the intervals shrink until the polygon of the motion becomes a curve.[@newton1726principia, Book I, Prop. 1] Every orbit of Book I and every resisted motion of Book II is then found by a construction made for that problem: a figure, a sagitta, an area, a limit of ratios worked out on that figure.

The law therefore gives no equation into which a force can be put and from which the motion can be taken. A stone thrown through air, pulled down by its weight and pushed back along its path by the air, needs a figure of its own, and so does a stone thrown through air of another density. Two things were missing. One was a calculus in which a rate and its change are quantities that can be written down and integrated, the subject of {{ref:ch:11}}. The other was a way of dividing a motion in three dimensions into parts that can each be treated alone. Leonhard Euler{{index:Euler, Leonhard}} wrote the law as a differential equation for a point in his *Mechanica* of 1736, divided it along three fixed directions in a memoir of 1750, and in 1768 gave a way to follow its solution step by step where no integral can be found.

## Mechanica {#sec:mechanica}

The title of Euler's two volumes of 1736 is a programme: *Mechanica sive motus scientia analytice exposita*, mechanics, or the science of motion set out analytically.[@euler1736mechanica] The first volume treats a free point. Its second chapter takes a point that moves along a straight line, with a force pulling it the way it moves, and asks how much its speed grows in a small time. Proposition 19 answers that the increment of the speed is as the force times the element of the time, and the twentieth makes the proportion an equation, with the point's quantity of matter in the denominator.[@euler1736mechanica, §§150–155]

::: forms Mechanica, Book I, Proposition 20, Corollaries 1 and 3
"dc = npdt/A" … "cdc = npds/A", with c the speed of the point, p the force pulling along its motion, A its quantity of matter, dt the element of the time, ds the element of the path, and n "the same number" in all cases, depending "neither on the size of the force, on the element of the time, or on the quantity of matter".[@euler1736mechanica, §§155, 157]
::: modern
dv = (F/m) dt  and  v dv = (F/m) ds,

with v the speed, F the force along the motion, m the mass. The number n carries the units: in SI units, the newton being defined as the force that gives a kilogram one metre per second in each second, n = 1. The second form follows from the first, since ds = v dt.
:::

The first form states that the force fixes the rate at which the speed changes. Written with the derivative of {{ref:ch:11}},

dv/dt = F/m,  {#eq:mechanica}

and since the speed is the rate at which the path is covered, v = ds/dt, the equation is a statement about the second derivative of the place:

d²s/dt² = F/m.  {#eq:second-order}

An equation of this kind is an *ordinary differential equation*{{index:differential equation!ordinary}}: an equation that ties an unknown function of one variable, here s(t), to its derivatives. Its *order* is the order of the highest derivative it contains, and equation {{num:eq:second-order}} is of the second order. It does not fix one motion. It fixes how every motion under the force F proceeds, and a particular motion is chosen by giving its state at one instant, the place and the speed.

The simplest force shows how the equation yields the motion. Let the force be the weight of the body, F = m g, with g the pull of the Earth per unit mass, taken the same at every height; the body starts at the place s₀ with the speed v₀ at t = 0, and s is measured downward. Equation {{num:eq:mechanica}} becomes

dv/dt = g.

The function whose derivative is the constant g is g t plus a constant, and at t = 0 the speed is v₀:

v = v₀ + g t.

The place is the function whose derivative is v:

ds/dt = v₀ + g t,

s = s₀ + v₀ t + ½ g t².  {#eq:uniform-fall}

Galileo's law of fall ({{ref:ch:5}}) is the case v₀ = 0: the distances from rest go as the squares of the times. Two integrations of one equation give what the Third Day of the *Two New Sciences* proved by a chain of theorems in proportion.

The second form of the corollary gives the speed reached at a place without passing through the time. With F = m g and a start from rest at s = 0,

v dv = g ds.

The left side is the differential of ½ v², the right side the differential of g s, and both vanish at the start:

½ v² = g s,

v = √(2 g s).  {#eq:speed-height}

The speed gained in a fall goes as the square root of the height fallen, the rule Galileo assumed for the balls of folio 116v ({{ref:ch:6}}).

Euler made equation {{num:eq:speed-height}} his measure of speed. Later in the *Mechanica*, and again in the memoir of 1750, a speed is named by the height from which a heavy body must fall to acquire it;[@dias2017euler, on the Mechanica, §§196–201] this choice of units fixes the number n, and it reappears below as a factor 2 in his equations of 1750.

A force at an angle to the motion is the harder case. Proposition 21 takes a force oblique to the path and finds that only its part along the path changes the speed.[@euler1736mechanica, §§160–161] The part across the path changes the direction, and how sharply the path then bends depends on its radius of curvature, Huygens's radius of the evolute ({{ref:ch:8}}). Let 𝐭 be the vector of unit length along the path in the direction of motion and 𝐧 the vector of unit length across it, toward the centre of curvature, and let ρ be the radius of curvature at the body's place. The acceleration is then

𝐚 = (dv/dt) 𝐭 + (v²/ρ) 𝐧.  {#eq:tangent-normal}

::: proof The acceleration along and across the path
The idea: the velocity is the speed times the unit vector along the path, and that unit vector turns as the body goes round the curve.

1. Write the velocity as 𝐯 = v 𝐭. By the rule for the derivative of a product, 𝐚 = d𝐯/dt = (dv/dt) 𝐭 + v d𝐭/dt.
2. The vector 𝐭 has unit length at every instant, so its change is at right angles to it: from 𝐭·𝐭 = 1, 2 𝐭·d𝐭/dt = 0. The change points along 𝐧.
3. In the time dt the body covers the arc v dt. Along an arc of the circle of curvature the direction of the path turns by the angle subtended at the centre, the arc divided by the radius, v dt/ρ. So 𝐭 turns through v dt/ρ, and since it has unit length its change has the length v dt/ρ: d𝐭/dt = (v/ρ) 𝐧.
4. So 𝐚 = (dv/dt) 𝐭 + (v²/ρ) 𝐧.
:::

The first term is equation {{num:eq:mechanica}}; the second is the v²/r of Huygens's whirled stone, now with the radius of curvature of whatever path the body takes. Equation {{num:eq:tangent-normal}} is exact, and it is awkward to use. The directions 𝐭 and 𝐧 and the radius ρ belong to the path, and the path is what the problem asks for. A force given at each place in space has to be resolved along directions that are not yet known, so the two equations, one for the speed and one for the bending, are coupled through the curve ({{ref:fig:axes}}). Resolved this way, each kind of force asks for its own treatment, much as each asked for its own figure in the *Principia*.

::: figure axes
{{svg:ch12.moving_and_fixed_axes}}
A ball thrown at 30 m/s and 45 degrees, with no air and g = 9.82 m/s², and its place 0.7 s after the throw. Left: the directions along the path (𝐭) and across it (𝐧) at that place, with the circle of curvature, of radius 80.6 m there; both directions and the radius change from place to place. Right: the same velocity resolved along two directions fixed in space, into 21.21 m/s across and 14.34 m/s up; the directions are the same at every place.
:::

## F = ma in components {#sec:components}

Euler's memoir *Découverte d'un nouveau principe de mécanique* was written in 1750 and printed in the Berlin academy's volume for that year, which appeared in 1752.[@euler1752decouverte] Its subject is the rotation of a solid body about an axis that moves, and Euler needed for it a principle that holds for every particle of the body, whatever the shape of its path. He starts from a body infinitely small, of mass M, and from one fixed plane. Let x be the body's distance from the plane at the present instant and P the force on it, resolved at right angles to the plane. Then, with the element of the time dt taken constant,

::: forms Découverte d'un nouveau principe de mécanique, §§20–22
"2M ddx = ±P dt²", "according as the force P tends to make the body recede from or approach the plane", and "it is this formula alone, which contains all the principles of Mechanics." For three planes at right angles: "I. 2M ddx = P dt², II. 2M ddy = Q dt², III. 2M ddz = R dt²", with y and z the distances from the second and third planes and Q and R the forces at right angles to them.[@euler1752decouverte, §§20–22, trans. Langton]
::: modern
m d²x/dt² = F_x,  m d²y/dt² = F_y,  m d²z/dt² = F_z,

or, with the place 𝐫 = (x, y, z) and the force 𝐅 = (F_x, F_y, F_z) in a basis fixed in space, m d²𝐫/dt² = 𝐅. Euler's ddx is the second differential of x with dt held constant, so ddx/dt² is d²x/dt². The factor 2 and the absence of g come from his units: M is measured by the weight of the body and P in the same units of weight, and a speed by the height of fall that produces it.
:::

Euler says in the next section how his quantities are measured. The mass M "expresses at the same time the weight that the body would have near the surface of the earth", so that M and P are quantities of one kind; and a speed is the speed a heavy body acquires falling from a height, so that the square of the speed, dx²/dt², is that height.[@euler1752decouverte, §21, trans. Langton] With those two choices the factor 2 is forced.

::: proof Euler's 2M ddx = P dt² in the units of the second and the newton
The idea: write Euler's time and force in terms of the second and the newton, and the 2 and the g cancel.

1. Let τ be Euler's time and t the time in seconds. In Euler's units a body that has fallen from rest through the height h moves with the speed u = dx/dτ, where u² = h. In seconds the same body has the speed V = dx/dt, where V² = 2 g h by equation {{num:eq:speed-height}}. So u² = V²/(2g), and since u/V = dt/dτ, dτ = √(2g) dt.
2. Euler measures force in weights. A force F, in newtons, is F/(m g) times the weight of the body; so P/M = F/(m g).
3. Euler's equation is 2 d²x/dτ² = P/M. With dτ² = 2 g dt² and P/M = F/(m g) it reads 2 d²x/(2 g dt²) = F/(m g).
4. Multiply by g: d²x/dt² = F/m.
:::

The plane is what makes the equation simple. The distance x of a body from a plane that does not move changes only because the body moves at right angles to the plane, so dx/dt is the component of the velocity along the plane's normal and d²x/dt² the component of the acceleration along it. The direction of that normal does not change, and no term like the v²/ρ of equation {{num:eq:tangent-normal}} appears. A force given at each place is resolved along the three fixed normals once, at each place, without knowing the path; the three equations then say how each of the three distances changes. Euler adds that with no force the three equations integrate to dx/dt, dy/dt and dz/dt constant, uniform motion in a straight line: the first law is the case P = Q = R = 0.[@euler1752decouverte, §23]

In the language of {{ref:ch:6}}, three directions fixed in space are a *basis*{{index:basis}}, and the three distances are the components of the position vector 𝐫 in it. The rule of components, that the components of a sum are the sums of the components, holds for derivatives as well: the components of d𝐫/dt are dx/dt, dy/dt and dz/dt, because the basis does not change in time. Euler's three equations are one equation between vectors,

m 𝐚 = 𝐅,  𝐚 = d²𝐫/dt²,  {#eq:newton-vector}

read in a fixed basis. In a basis that turns, the derivative of a component is no longer the component of the derivative, and equation {{num:eq:tangent-normal}} shows the extra term. The basis must also belong to a frame in which a body with no force on it moves uniformly in a straight line, an inertial frame in the sense of {{ref:ch:9}}. Euler's planes are "fixed"; which frames may count as fixed is the question that chapter answers.

The thrown body shows what the components give. Take x across and y up, with the pull of the Earth −m g along y and no air. The two equations are

d²x/dt² = 0,  d²y/dt² = −g.

Each holds one unknown and is integrated alone, as equation {{num:eq:uniform-fall}} was. From the place (0, 0) and the velocity (u, w),

x = u t,  y = w t − ½ g t².

The horizontal motion is uniform and the vertical motion is a fall, and they do not disturb each other: the composition of motions that Galileo assumed and Sagredo named ({{ref:ch:6}}) is now a consequence of the equation in a fixed basis. A force that depends on all three coordinates couples the equations without spoiling their form. The pull of a planet of mass M_E on a body at the place 𝐫 from its centre, with r = |𝐫|, is −G M_E m 𝐫/r³, and its three equations are

d²x/dt² = −G M_E x/r³,  d²y/dt² = −G M_E y/r³,  d²z/dt² = −G M_E z/r³,

each with the same form as Euler's, each containing all three coordinates through r.

::: sim
Every world of the book is solved by this equation. The compiler of the world language writes each body as its Cartesian coordinates in a fixed basis, forms the Lagrangian of {{ref:ch:18}}, the sum of ½ m |𝐯|² over the bodies less the potential energy of the planet's pull and of the other terms the world names, and derives its Euler–Lagrange equations by automatic differentiation; in Cartesian coordinates those are m d²x/dt² = −∂U/∂x for each coordinate, Euler's three equations with the force derived from a potential. A resistance written as a Rayleigh function R of the velocities adds −∂R/∂ẋ to each (A10.1). The principles report of `worlds/book/PROJECTILE_WITH_DRAG.scene`, printed by `python tools/world.py principles FILE`, lists each ball as "a point in a plane, no size, shape or spin", the planet as held still with its pull felt at once (A5.1), and the force of the air as a non-variational part that breaks the conservation of energy.
:::

## Solving it {#sec:solving}

Equation {{num:eq:newton-vector}} holds for every force. Solving it for a given force, finding 𝐫(t) from the starting place and velocity, is another matter, and two devices carry most of the problems that can be done in closed form.

The first is an *integral of motion*{{index:integral of motion}}: a combination of the place and the velocity that keeps its value along every motion the equation allows. Two appeared already. Along a coordinate on which no force acts, the component of the velocity is such an integral. And for a motion along one line under a force that depends on the place alone, the second form of the *Mechanica*'s corollary gives one. Multiply m d²x/dt² = F(x) by dx/dt:

m (dx/dt) (d²x/dt²) = F(x) (dx/dt).

The left side is the derivative of ½ m (dx/dt)² with respect to t. The right side is the derivative of ∫ F(x) dx taken from a fixed place to x(t). Two functions with equal derivatives differ by a constant, so

½ m (dx/dt)² − ∫ F dx = constant  {#eq:energy-integral}

along the motion. With F = m g this is ½ v² = g s, equation {{num:eq:speed-height}}. The combination is the energy integral, whose name and history are the subject of {{ref:ch:13}}. It turns the equation of the second order into one of the first, v = dx/dt as a function of x, and leaves a single integration for the time.

The second device is the *separation of variables*{{index:separation of variables}}. An equation of the first order dv/dt = f(v), in which the right side depends on v alone, can be written with each variable on its own side,

dv/f(v) = dt,

and integrated on each side:

t − t₀ = ∫_{v₀}^{v} dv/f(v).  {#eq:separation}

The step from dv/dt = f(v) to equation {{num:eq:separation}} is the rule for the derivative of an inverse function: where f does not vanish, v(t) rises or falls steadily, t can be read as a function of v, and dt/dv = 1/f(v).

Air resistance gives equations of exactly this kind for a body moving along one line. A ball moving through air at a few tens of metres per second is pushed back along its path by a force that grows as the square of its speed,

𝐅_{air} = −k |𝐯| 𝐯,  k = ½ ρ C_d A,  {#eq:drag}

with ρ the density of the air, A the area of the ball's cross-section and C_d a number, the drag coefficient, measured for each shape. The law with the square of the speed is a model. For a smooth sphere C_d stays near 0.47 while the Reynolds number ρ v D/μ, with D the diameter and μ the viscosity of the air, lies between about 10³ and 2 × 10⁵, falls sharply near 3 × 10⁵, the drag crisis, and rises again toward the speed of sound.

Take a lead ball 3/4 inch across, the size of a musket ball: D = 0.019 05 m, of mass m = 0.0410 kg, in dry air at 20 °C, ρ = 1.204 kg/m³. Then

A = π (0.009 525 m)² = 2.850 × 10⁻⁴ m²,

k = ½ × 1.204 kg/m³ × 0.47 × 2.850 × 10⁻⁴ m² = 8.064 × 10⁻⁵ kg/m.

At 100 m/s the Reynolds number is 1.2 × 10⁵ and the Mach number 0.29, inside the range where the constant C_d holds.

A ball moving straight down, with x measured downward, obeys

m dv/dt = m g − k v².

The force vanishes at the speed where the air's push equals the weight, the {{define:terminal speed}},

v_T = √(m g/k),  {#eq:terminal}

and with g = 9.820 m/s² at the ground the ball's is

v_T = √(0.0410 kg × 9.820 m/s² / 8.064 × 10⁻⁵ kg/m) = √(4993 m²/s²) = 70.66 m/s.

The equation is of the form dv/dt = f(v), with f(v) = g (1 − v²/v_T²), and separates.

::: proof The fall with resistance as the square of the speed
The idea: separate the variables, recognize the integral of the inverse hyperbolic tangent, and integrate once more for the place.

1. With f(v) = g (1 − v²/v_T²), equation {{num:eq:separation}} gives, for a start at t = 0 with the speed v₀ < v_T, g t equal to the integral of dv/(1 − v²/v_T²) from v₀ to v.
2. The derivative of v_T atanh(v/v_T) is 1/(1 − v²/v_T²) for |v| < v_T, so the integral is v_T atanh(v/v_T) − v_T atanh(v₀/v_T).
3. Write φ = atanh(v₀/v_T). Then g t/v_T = atanh(v/v_T) − φ, and v = v_T tanh(g t/v_T + φ).
4. The place: dx/dt = v_T tanh(g t/v_T + φ). The derivative of ln cosh(u) is tanh(u), so with x = 0 at t = 0, $x = (v_T²/g) ln(cosh(g t/v_T + φ) / cosh(φ))$.
:::

The speed of the falling ball is

v = v_T tanh(g t/v_T + φ),  φ = atanh(v₀/v_T),  {#eq:tanh}

and its distance fallen

x = (v_T²/g) ln(cosh(g t/v_T + φ) / cosh(φ)).  {#eq:lncosh}

The speed approaches v_T from below as t grows; tanh 2 = 0.964, so the ball is within 4 % of its terminal speed once g t/v_T + φ = 2, after about 14 s. Thrown down at v₀ = 1 m/s from 300 m, φ = atanh(1/70.66) = 0.014 15. Setting x = 300 m in equation {{num:eq:lncosh}} and solving,

cosh(g t/v_T + φ) = cosh φ × exp(300 m × g/v_T²) = 1.000 10 × exp(0.590 08) = 1.8043,

g t/v_T + φ = 1.1958,

t = (1.1958 − 0.0142) × 70.66 m/s / 9.820 m/s² = 8.502 s.

In a vacuum the same throw takes (√(v₀² + 2 g × 300 m) − v₀)/g = 7.715 s. The air costs the ball 0.79 s, and it lands at 58.8 m/s against 76.8 m/s.

A ball moving horizontally with no weight, the other single component, separates as well. From m dv/dt = −k v²,

∫_{v₀}^{v} dv/v² = −(k/m) t,

1/v = 1/v₀ + k t/m,

so the speed falls as the inverse of the time, and stays above zero at every finite time.

The thrown ball has both components at once, and here the devices fail. In components, with the speed |𝐯| = √(ẋ² + ẏ²) and ẋ, ẏ written for dx/dt, dy/dt,

m d²x/dt² = −k √(ẋ² + ẏ²) ẋ,  m d²y/dt² = −m g − k √(ẋ² + ẏ²) ẏ.  {#eq:drag-components}

The basis is fixed, but the force on each component depends on the other through the speed. Neither equation contains one unknown alone, so neither separates; the energy integral is lost, since the air takes energy from the ball at the rate k |𝐯|³; and no combination of the place and velocity has been found that the motion keeps. The equations of the thrown ball in air have no solution in terms of the elementary functions of the time; the most that can be done by hand is to reduce them to integrals that must themselves be computed numerically.

The motion can still be found, by stepping the equations from the start in small times. The general solver does exactly this for the world `PROJECTILE_WITH_DRAG`: the musket ball launched at 100 m/s and 45 degrees through still air, a second ball launched alike with no air, and the ball thrown down at 1 m/s from 300 m, all three in the pull of the Earth computed from its mass at each ball's place. The run gives:

| | in air | no air |
|---|---|---|
| time of flight | 11.033 s | 14.402 s |
| range | 441.6 m | 1018.3 m |
| greatest height | 151.7 m | 254.6 m |
| time to the top | 5.02 s | 7.20 s |
| least speed | 37.3 m/s | 70.7 m/s |
| speed at landing | 51.6 m/s | 100.0 m/s |

The air takes more than half the range. The path in air is not a parabola and not symmetric ({{ref:fig:paths}}): the ball rises for 5.02 s and falls for 6.01 s, and comes down more steeply than it went up, because the air has been taking its horizontal speed all the way. Its speed is least just past the top and then grows toward the terminal speed without reaching it ({{ref:fig:speeds}}).

::: figure paths
{{svg:ch12.drag_paths}}
The musket ball, 0.0410 kg and 0.019 05 m across, launched at 100 m/s and 45 degrees, with air resisting as −k|𝐯|𝐯 (blue) and with no air (pink), as the general solver steps them; the dots mark each whole second. In air the ball lands at 441.6 m after 11.03 s, against 1018.3 m after 14.40 s, and its path falls more steeply than it rises.
:::

The run carries its own checks. The ball in a vacuum stays in the air for 14.4018 s, longer than the parabola's 2 v₀ sin 45°/g = 14.4010 s with g at the ground by 5 parts in 10⁵, because the run's pull weakens with height, by 2h/R = 8 × 10⁻⁵ of itself at the top of the flight, R being the Earth's radius. The longer flight carries the ball 5.4 cm farther. The pull also points at the Earth's centre, which lies a little behind the vertical of a ball that has moved across, and so leans back against the ball's horizontal motion by g x/R, which over the flight takes back g u t³/(6R) = 5.4 cm. The ball lands at 1018.3068 m, and the parabola's v₀²/g is 1018.3068 m, the same to 7 micrometres. The ball thrown down reaches the ground at 8.5024 s. Equation {{num:eq:lncosh}} gives 8.5021 s with g taken at the ground and 8.5025 s with g taken at the height of 300 m, and the run lies between the two.

::: figure speeds
{{svg:ch12.drag_speeds}}
The speeds of the two balls in air against the time, from the run. Blue: the ball launched at 100 m/s and 45 degrees, slowest just past the top of its path. Green: the ball thrown down at 1 m/s from 300 m, which reaches 58.8 m/s at the ground; the pink rings are the closed form v_T tanh(g t/v_T + φ) of equation {{num:eq:tanh}}, with g at the ground. The dashed line is the terminal speed, 70.66 m/s.
:::

::: sim
`worlds/book/PROJECTILE_WITH_DRAG.scene` writes the air's push as a Rayleigh function, `dissipation air = resist / 3 * norm(Ball.v)^3`, whose gradient with respect to the velocity is k |𝐯| 𝐯; the compiler subtracts it from the Euler–Lagrange equations of the three balls (A10.1) and, since the world has a dissipation, steps it by the fourth-order Runge–Kutta rule of Interlude B, here at 0.01 s for 15 s. The third ball is thrown down at 1 m/s. A start from rest stops the build with a division by zero (E801): the compiler differentiates |𝐯| = √(𝐯·𝐯) by the chain rule, which divides by |𝐯|, although |𝐯|³ itself has two continuous derivatives at 𝐯 = 0. The principles report gives the regime's estimate of the step's reach, 0.0015 m, and the energy the air takes from the two resisted balls over the run's 15 s, 406.2 J, which is the integral of the power k|𝐯|³ = 3R; the same report's balance line integrates 2R, the power of a Rayleigh function quadratic in the velocities, and prints 270.8 J, two thirds of it. The landing places are read from the trajectory by the cubic through the two states that bracket each landing, in `tools/book_figures/part2_motion_runs.py`.
:::

Newton tested the law of the square of the speed on falling bodies. His law for a globe, Book II, Proposition 38, is that the resistance would take away the globe's whole motion while the globe moved through eight thirds of its diameter, if the fluid were as dense as the globe, and in proportion less for a rarer fluid. In modern terms the force that would take away the momentum m v over the length 8D/3 at the speed v is $3 m v²/(8D)$; with $m = ρ_g π D³/6$ for a globe of density $ρ_g$, and the factor $ρ/ρ_g$ for the fluid,

F = (ρ/ρ_g) × 3 m v²/(8D) = ρ π D² v²/16,

which is equation {{num:eq:drag}} with A = π D²/4 and $C_d$ = ½, slightly above the 0.47 measured today for a sphere at these speeds.

In June 1710 two glass globes, one full of quicksilver and the other of air, were let fall together from the top of St Paul's in London, 220 English feet above the floor, and the drop was made six times. The globes lay on a wooden table hinged on one side and held up on the other by a wooden pin; an iron wire reaching to the ground pulled out the pin, the table swung down on its hinges and let the globes drop, and the same pull let go a pendulum beating seconds, which timed the falls.[@newton1729, Book II, Prop. 40, Scholium, Exper. 13] The quicksilver globes took about 4 s, against the 3″ 42‴ that 220 feet takes in a vacuum; Newton concluded that the table had turned too slowly and held every globe back about 18‴, a little more for the large globes of air, which lay longest on it, and subtracted 18‴ from each time. (Newton counts the second in sixtieths, the thirds ‴, and the thirds in sixtieths, the fourths ⁗.)

::: forms Principia, Book II, Proposition 40, Scholium, Experiment 13 (Motte's translation, 1729)
"Therefore the fifth in order among the globes that were full of air, being 5 inches in diameter, and 483 grains in weight, fell in 8″12‴, describing a space of 220 feet. The weight of a bulk of water equal to this globe is 16600 grains; and the weight of an equal bulk of air is 16600/860 grains, or 19 3/10 grains; and therefore the weight of the globe in vacuo is 502 3/10 grains; and this weight is to the weight of a bulk of air equal to the globe as 502 3/10 to 19 3/10, and so is 2F to 8/3 of the diameter of the globe, that is, to 13 1/3 inches. Whence 2F becomes 28 feet 11 inches. … with that weight 483 grains in vacuo [it] will describe the space F or 14 feet 5½ inches, in the time of 57‴ 58⁗, and acquire the greatest velocity it is capable of descending with in the air. With this velocity the globe in 8″12‴ of time will describe 245 feet and 5 1/3 inches. Subduct 1,3863F or 20 feet and ½ an inch, and there remain 225 feet 5 inches. This space therefore the falling globe ought by the theory to describe in 8″12‴. But by the experiment it described a space of 220 feet. The difference is insensible."[@newton1729, Book II, Prop. 40, Scholium, Exper. 13]
::: modern
The globe's weight in air, W = 483 grains, pulls it down; its mass is that of 502.3 grains, the glass and the air inside together; the air resists it with $k v²$, k = ρ π D²/16. Its terminal speed is $v_T = √(W g/k)$, and F, the height through which W alone would bring the mass from rest to $v_T$ in a vacuum, is $v_T²/(2 g_e)$ with $g_e$ = (483/502.3) g. Newton's 2F = (502.3/19.3) × (8/3) D is the same quantity, since both are $8m/(ρ π D²)$. The distance fallen from rest in the time t is

x = (v_T²/g_e) ln cosh(g_e t/v_T),

and for $g_e t/v_T$ large, ln cosh u = u − ln 2 + (terms that vanish as $e^{−2u}$), so

x ≈ v_T t − 2 ln 2 × F,

with 2 ln 2 = 1.3863, Newton's number. His 245 ft 5⅓ in is $v_T t$ and his 20 ft ½ in is 1.3863F. The Wikisource text prints "2/3 of the diameter"; the 13⅓ inches that follow, 8/3 of 5 inches, and Proposition 38 fix the fraction as 8/3.
:::

The world `ST_PAULS_AIR_GLOBES` drops the six air globes of Newton's table, each of its weight and diameter, from 220 ft in the Earth's pull and with Newton's resistance. For the fifth globe it gives $v_T$ = 9.136 m/s, which makes F = 4.419 m, against Newton's 14 ft 5½ in = 4.407 m, and a fall of 225.68 ft in 8.2 s, against his 225 ft 5 in = 225.42 ft. The globe reaches the floor at 8.010 s. The six together:

| globe | weight, diameter | observed time | Newton's corrected time | run: time to the floor | run: fall in the corrected time | Newton's theory: fall in the corrected time |
|---|---|---|---|---|---|---|
| 1 | 510 gr, 5.1 in | 8.50 s | 8.20 s | 7.962 s | 227.20 ft | 226.92 ft |
| 2 | 642 gr, 5.2 in | 8.00 s | 7.70 s | 7.360 s | 231.29 ft | 230.75 ft |
| 3 | 599 gr, 5.1 in | 8.00 s | 7.70 s | 7.451 s | 228.15 ft | 227.83 ft |
| 4 | 515 gr, 5.0 in | 8.25 s | 7.95 s | 7.799 s | 224.67 ft | 224.42 ft |
| 5 | 483 gr, 5.0 in | 8.50 s | 8.20 s | 8.010 s | 225.68 ft | 225.42 ft |
| 6 | 641 gr, 5.2 in | 8.00 s | 7.70 s | 7.365 s | 231.13 ft | 230.58 ft |

The run reproduces Newton's own reduction to between 0.25 and 0.56 ft in 225. The difference comes chiefly from the water: Newton puts the weight of the water a 5-inch globe displaces at 16600 grains, where the volume of a sphere 5 inches across gives 16 551, and his F is shorter by the same 0.3 per cent. Both say the same of the experiment: by the law with $C_d$ = ½ every globe reaches the floor before Newton's corrected time, by 0.15 to 0.34 s, 2 to 4 per cent. A time read on a pendulum beating seconds and counted to a quarter of a second is within an eighth of a second of the truth, σ = 0.072 s, and the differences are two to five times that. The correction of 18‴ = 0.30 s is larger than any of them and was estimated, not measured; an error in it lengthens or shortens every time alike, and no figure in the record bounds it. With the modern $C_d$ = 0.47 the globes would fall faster still, by 0.18 to 0.20 s; the air the globe drags with it, half the air it displaces, adds 0.013 s. Newton called the difference insensible. On the record it is a difference between two times, one of them corrected by an amount nobody measured, and the differences are of the size of that correction.

::: sim
`worlds/book/ST_PAULS_AIR_GLOBES.scene` gives each globe the mass of its weight in air and the air it displaces, $m = W + ρ V$; a potential −G M W/r from the Earth's centre, the weight in air; and the Rayleigh function $(k/3) |𝐯|³$, k = ½ × ½ ρ π D²/4, with air of 1/860 the density of water. The compiler forms the six Lagrangians and steps them by the fourth-order Runge–Kutta rule at 0.02 s. Each globe starts 0.01 s after its release, where its own acceleration, $g_e$ = 0.96 g, would have taken it, 0.47 mm down at 0.094 m/s, since the compiler cannot differentiate |𝐯|³ at 𝐯 = 0; the time added back is exact to the resistance in that hundredth of a second, below 10⁻⁷ s. `tools/book_figures/part2_motion_runs.py ST_PAULS_AIR_GLOBES` reads the floor times from the trajectory; they agree with the closed form t = (v_T/g_e) arcosh(exp(H g_e/v_T²)) for the height H, with g taken halfway down, to 8 × 10⁻⁶ s, and the run made this session at 0.01 s gave the same times to 2 × 10⁻⁹ s.
:::

## Euler's method {#sec:euler-method}

Euler gave the way to step such an equation in the first volume of his *Institutiones calculi integralis* of 1768, in the chapter on the approximate integration of differential equations.[@euler1768institutiones, sec. II, chap. 7] Its first problem asks for an approximate value of the complete integral of any differential equation of the first order, dy/dx = V, with V a function of x and y.

::: forms Institutiones calculi integralis, Volume I, Problem 85, §650
Let the integral pass through x = a, y = b. Over a small interval from a to a′ hold V at its value A at (a, b), so that there "y = b + A(x − a)", and at a′ the value b′ = b + A(a′ − a). From (a′, b′) compute the value A′ of V there, and carry on: b″ = b′ + A′(a″ − a′), b‴ = b″ + A″(a‴ − a″), "through the individual intervals".[@euler1768institutiones, §650]
::: modern
With the step h = a′ − a = a″ − a′ = … and f(x, y) = V,

y_{n+1} = y_n + h f(x_n, y_n),  x_{n+1} = x_n + h.

Euler writes a, a′, a″ for the places where the modern form writes x₀, x₁, x₂, and allows unequal intervals.
:::

Euler saw both what the method gives and what it costs. The values become more accurate as the intervals are taken smaller, "yet meanwhile the errors in the individual points are joined together", and they are the more to be feared the faster V changes from one interval to the next.[@euler1768institutiones, §§652–653] In the next problem he keeps more terms of the series of y about each point, y = b + A ω + B ω²/2 + C ω³/6 + …, with ω the interval, so that the step "differs less from the true value".[@euler1768institutiones, §656]

The equation of motion is of the second order, but it is two equations of the first order for the place and the velocity together,

d𝐫/dt = 𝐯,  d𝐯/dt = (1/m) 𝐅(𝐫, 𝐯),

and Euler's rule applies to each with the same step h. *Euler's method*{{index:Euler's method}} for a body is

𝐫_{n+1} = 𝐫_n + h 𝐯_n,  𝐯_{n+1} = 𝐯_n + (h/m) 𝐅(𝐫_n, 𝐯_n),  t_{n+1} = t_n + h.  {#eq:euler-method}

The error of one step follows from the series Euler himself used. Over the time h the true motion from the state (𝐫, 𝐯) is

𝐫(t + h) = 𝐫 + h 𝐯 + ½ h² 𝐚 + (h³/6)(d𝐚/dt) + …,

so the step misses ½ h² 𝐚 on the place, and in the same way ½ h² d𝐚/dt on the velocity. The error a method makes in one step from an exact start is its {{define:local error}}; for Euler's method it is of the order of h². A run to the time T takes T/h steps. If each adds an error of the order of h², and the errors made early are carried forward without growing much, the error at T, the {{define:global error}}, is of the order of (T/h) × h², that is, of h. Halving the step halves the error at the end. Interlude B proves the bound and the conditions under which the errors are carried forward without growing much; one case can be done exactly here.

::: example uniform Euler's method in a uniform pull
The strategy is to step a fall from rest under a pull g that is the same everywhere, and compare the stepped place after n steps with ½ g t², equation {{num:eq:uniform-fall}}.

The solution starts from x₀ = 0 and v₀ = 0, with x measured downward. The velocity after k steps is v_k = k g h, exactly, since the acceleration does not change. The place after n steps is the sum of the steps h v_k for k from 0 to n − 1:

x_n = h Σ_{k=0}^{n−1} k g h = g h² × n(n − 1)/2.

At the time t = n h the true place is ½ g n² h². The difference is

½ g n² h² − ½ g n(n − 1) h² = ½ g n h² = ½ g h t.

The stepped body is behind by ½ g h t. The lag grows in proportion to the time and to the step: after 10 s with g = 9.82 m/s² and h = 0.1 s it is 4.91 m, and with h = 0.05 s, 2.455 m. It signifies that in this case the global error is exactly proportional to h. Its source is that each step moves the body at the speed it had at the start of the step, which is less than its mean speed over the step.
:::

The thrown ball in air is the case the method exists for, since its equations ({{num:eq:drag-components}}) have no closed form to compare with. The world `EULER_STEP_HALVING` is the musket ball of `PROJECTILE_WITH_DRAG` alone. It is stepped by Euler's method at h = 0.04 s, 0.02 s and 0.01 s, and, for a reference, by the fourth-order Runge–Kutta rule at 0.001 s, whose own error at the landing is far smaller than any of the three:

| method and step | landing place | error |
|---|---|---|
| fourth-order Runge–Kutta, 0.001 s | 441.609 m | reference |
| Euler's method, 0.04 s | 441.893 m | +0.283 m |
| Euler's method, 0.02 s | 441.752 m | +0.143 m |
| Euler's method, 0.01 s | 441.681 m | +0.072 m |

The error of Euler's method falls from 0.28 m to 0.14 m to 0.07 m as the step is halved twice, by factors of 1.982 and 1.992 ({{ref:fig:halving}}). The ratios lie just below 2 and come nearer to it at the smaller step. The error is proportional to h only to leading order, and the next term, of the order of h², which pulls the ratio away from 2, shrinks faster than the leading one.

The order can be read from the three runs of Euler's method alone, without the reference. If the landing place at the step h is R_h = R + C h + D h² + …, with R the true landing place, then

R_h − R_{h/2} = C h/2 + ¾ D h² + …,  R_{h/2} − R_{h/4} = C h/4 + (3/16) D h² + …,

and the ratio of the two differences is 2 when the term in h dominates. For a method whose error goes as hᵖ the ratio is 2ᵖ, so

p = log₂((R_h − R_{h/2})/(R_{h/2} − R_{h/4})).  {#eq:observed-order}

The three runs give differences of 0.140 m and 0.071 m, and p = 0.980: Euler's method is of the first order in the step, read from the runs. The difference between two runs also measures the error of the better one: with the error proportional to h, R_{h/2} − R ≈ R_h − R_{h/2}, which here says that the run at 0.01 s errs by about 0.0712 m, against the 0.0718 m the reference shows. Interlude B makes that estimate exact to its order, with Richardson's name on it.

::: figure halving
{{svg:ch12.euler_halving}}
The musket ball in air stepped by Euler's method. Left: the error of the landing place against the step, 0.04, 0.02 and 0.01 s, on logarithmic axes; the dashed line has slope one, an error proportional to the step, and the three errors, 0.283, 0.143 and 0.072 m, lie on it. Right: the landing place against the step, with the reference stepped by the fourth-order Runge–Kutta rule at 0.001 s (dotted, 441.609 m); the straight line through the two smaller steps, carried to h = 0, meets the axis at the ring, 441.610 m, within 0.6 mm of the reference.
:::

::: sim
`worlds/book/EULER_STEP_HALVING.scene` holds the ball and its air as `PROJECTILE_WITH_DRAG` writes them. A program names the rule that steps an action world by a line `integrator forward_euler` under its `theory newtonian`; with no such line, a world with a dissipation is stepped by the fourth-order Runge–Kutta rule (A10.9). The reduction in `tools/book_figures/part2_motion_runs.py` rewrites the program's step to 0.04, 0.02 and 0.01 s and sets the rule of the ball's system to `forward-euler` by `Scene.set_system_integrator`, which has the same effect as the line (A10.7 to A10.9), and runs the reference at 0.001 s by `rk4`. The four runs, repeated this session, gave the same landing places to the last bit.
:::

## Problems

::: problem fall-from-rest derivation
From Euler's dc = n p dt/A, with n = 1, p the weight m g and A = m, find the speed and the place of a body falling from rest, and show that the distances fallen in successive equal times stand as 1 : 3 : 5 : 7.
::: shows
v = g t and s = ½ g t²; the distance in the k-th interval of length τ is ½ g τ² (k² − (k − 1)²) = ½ g τ² (2k − 1).
:::

::: problem euler-units computational
In Euler's units of 1750 a speed is the square root of the height of fall that produces it. Take the Rhenish foot, 0.3139 m, as the unit of length and g = 9.81 m/s². How many seconds make one unit of time in these units? What is the speed of 10 m/s in them?
::: shows
With lengths in feet, g = 31.25 ft/s² and √(2g) = 7.906 √ft/s; from dτ = √(2g) dt, one unit of τ is 1/7.906 s = 0.1265 s. The speed 10 m/s is 31.86 ft/s, and u = V/√(2g) = 4.030, the speed gained in a fall of u² = 16.24 ft, which is 5.10 m = V²/(2g).
:::

::: problem terminal-check estimate
A raindrop 2 mm across falls through air. Taking C_d = 0.47 and the density of water as 1000 kg/m³, estimate its terminal speed, and check whether the constant C_d is a fair model at that speed.
::: shows
m = 4.19 × 10⁻⁶ kg, A = 3.14 × 10⁻⁶ m², k = 8.9 × 10⁻⁷ kg/m, v_T = √(m g/k) = 6.8 m/s; the Reynolds number is about 900, inside the range where C_d stays near 0.47.
:::

::: problem euler-two-steps computational
Step the ball thrown down at 1 m/s through two steps of Euler's method with h = 0.5 s, using m dv/dt = m g − k v² with v_T = 70.66 m/s and g = 9.820 m/s². Compare the speed after 1 s with equation {{num:eq:tanh}}.
::: shows
v₁ = 1 + 0.5 × 9.820 × (1 − 1/4993) = 5.909 m/s; v₂ = 5.909 + 0.5 × 9.820 × (1 − 34.92/4993) = 10.785 m/s; equation {{num:eq:tanh}} gives 10.74 m/s.
:::

::: problem tangent-normal derivation
For the throw in a vacuum, x = u t and y = w t − ½ g t², find dv/dt and v²/ρ from equation {{num:eq:tangent-normal}} and show that they are the components of (0, −g) along the path and across it.
::: shows
dv/dt = −g ẏ/v and v²/ρ = g ẋ/v, the projections of the downward pull on 𝐭 = (ẋ, ẏ)/v and on 𝐧.
:::

## Further reading

- Leonhard Euler, *Mechanica sive motus scientia analytice exposita*, Volume I (1736), Chapter 2, in Ian Bruce's translation: the increase of the speed as the force times the element of time, Propositions 19 and 20.
- Leonhard Euler, "Découverte d'un nouveau principe de mécanique" (1752), in Langton's English translation: the equation of motion in three components, §§20–23.
- Isaac Newton, *The Mathematical Principles of Natural Philosophy*, tr. Andrew Motte (1729), Book II, Sections 6 and 7: the resistance of a globe, and the experiments with falling globes in water and from St Paul's.
- Leonhard Euler, *Institutiones calculi integralis*, Volume I (1768), Section II, Chapter 7, in Ian Bruce's translation with the Latin: the first rule of stepping.
