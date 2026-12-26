# Fields and potentials

In 1774 Nevil Maskelyne{{index:Maskelyne, Nevil}}, the Astronomer Royal, observed stars from two temporary observatories on the northern and southern flanks of Schiehallion, a ridge-shaped mountain in Perthshire. At each station he measured the direction of the vertical, given by a plumb line, against the stars, and compared the difference between the two stations' latitudes found that way with the difference his surveyors found on the ground. The astronomical difference was the larger. The mountain had pulled each plumb line toward itself, and the two deflections together came to 11.6 seconds of arc.[@maskelyne1775account; @smallwood2018pyramids, 2] Charles Hutton{{index:Hutton, Charles}} spent the following years computing, from a survey of the mountain's shape, how large that pull would be if the mountain had the density of the Earth as a whole, and from the ratio of computed to observed deflection he reported in 1778 that the Earth's mean density is 4500 kg/m³;[@hutton1778account] in 1821 he revised it to 4950 kg/m³.[@smallwood2018pyramids, 2] {{experiment:maskelyne1774-schiehallion}}{{chronology:maskelyne1774}}

Hutton's{{index:Hutton, Charles}} labour was a sum: the pull of the mountain at a place is the sum of the pulls of all its parts. The chapter on universal gravitation gave the pull of one body on another. This chapter treats the pull as a property of a place, the *field*, defined at every point whether or not a body is there to feel it, and asks what can be learned from the field's derivatives. It proceeds in logical order. It defines the field and sums it for an extended body ({{ref:sec:field}}); writes it as the slope of a single number at each place, the potential ({{ref:sec:potential}}); shows how the engine takes slopes exactly, by dual numbers ({{ref:sec:duals}}); derives the test, the curl, that decides whether a force law has a potential and therefore keeps energy, and runs it on a world where distance is measured as a taxi drives ({{ref:sec:curl}}); and derives Gauss's law, which explains why the force falls as the inverse square in a space of three dimensions ({{ref:sec:gauss}}).

## The field, summed from its sources {#sec:field}

A body of mass m at the place x, among masses Mᵢ at the places xᵢ, feels the force F = m g(x), where

g(x) = −Σᵢ G Mᵢ (x − xᵢ) / |x − xᵢ|³.  {#eq:field}

The vector g(x) is the {{define:gravitational field}} at x: the acceleration any body placed there would have, whatever its mass, in newtons per kilogram or m/s². It is a function of place alone, a *vector field*, and the sum over sources in equation {{num:eq:field}} is the superposition of the chapter on universal gravitation applied before any body is put in place. For a continuous body the sum becomes an integral over its volume with mass density ρ,

g(x) = −G ∫ ρ(x′) (x − x′) / |x − x′|³ d³x′.  {#eq:field-integral}

Maskelyne's{{index:Maskelyne, Nevil}} proposal of 1772 began from an example of Newton's{{index:Newton, Isaac}}: a hemispherical mountain three miles high and six broad. Maskelyne stated, "by a very easy calculation", that such a mountain would draw a plumb line at its foot 1′18″ from the vertical.[@maskelyne1775proposal; @smallwood2018pyramids, 2] The engine can redo the calculation by equation {{num:eq:field-integral}} as a sum. We cut a hemisphere of radius a = 4828 m into cubes 402 m on a side, give each the mass of a cube of rock of the Earth's mean density, 5513 kg/m³, place each cube's mass at its centre, and add the pulls at a point on the rim of the hemisphere's base. The 3604 cubes pull the point with 0.00365 m/s² toward the mountain and 0.00234 m/s² upward, against the Earth's 9.8202 m/s² downward ({{ref:fig:plumb}}). The plumb line hangs along the sum of the two fields, tilted toward the mountain by the angle whose tangent is 0.00365 / 9.8202: 76.6″. With cubes of 268 m, 12 232 of them, the sum gives 77.3″; the sum converges toward Maskelyne's 78″ as the cubes shrink, the error of the coarse sum lying in the cubes cut by the curved surface.

::: figure plumb
{{svg:ch09.plumb_line}}
A plumb line at the foot of Newton's hemispherical mountain, three miles high, of rock as dense as the Earth on average. The inset gives the two fields at the bob as the engine sums them: the Earth's, 9.8202 m/s² straight down, and the mountain's, 0.00365 m/s² across toward its centre and 0.00234 m/s² up. The line hangs along their sum, 76.6″ from the vertical; the drawing exaggerates the angle.
:::

The deflection is in proportion to the mountain's density divided by the Earth's mean density, since the mountain's pull is G ρ_mountain times a length set by its shape, and the Earth's is G ρ_Earth times (4/3) π R. Measuring the deflection and computing the mountain's pull for a trial density therefore weighs the Earth against the mountain, which is what Hutton{{index:Hutton, Charles}} did. His 4500 kg/m³ of 1778 and 4950 kg/m³ of 1821 lie 18 % and 10 % below the 5513 kg/m³ that today's G and G M give (the chapter on universal gravitation). Neither Maskelyne{{index:Maskelyne, Nevil}} nor Hutton stated an uncertainty, and the residual depends on the density assumed for the rock and on the survey's model of the mountain, so the comparison has no statistical verdict: by the convention of `docs/guides/data.md` it is undecided. Twenty-four years later Cavendish's{{index:Cavendish, Henry}} laboratory measurement gave 5.448 ± 0.041 times the density of water.

## The potential {#sec:potential}

A vector field takes three numbers at each place. The gravitational field can be written with one. For a single mass M at x_M the {{define:gravitational potential}} is

φ(x) = −G M / |x − x_M|,  {#eq:potential}

in joules per kilogram, zero infinitely far away and negative everywhere else. For many sources the potentials add, as the fields do. Its *gradient* ∇φ = (∂φ/∂x, ∂φ/∂y, ∂φ/∂z) is a vector at each place; it points the way φ rises fastest, and its size is that rise per metre. The field is its negative,

g = −∇φ.  {#eq:field-gradient}

We verify it for one mass at the origin. With r = |x|, ∂r/∂x = x/r, so ∂φ/∂x = G M x / r³, and likewise on the other axes: ∇φ = G M x / r³, the negative of equation {{num:eq:field}}. At (6, 8) m from 10¹² kg, where r = 10 m and G M = 66.743 m³/s², φ = −6.6743 J/kg and ∇φ = (0.400458, 0.533944) m/s², pointing away from the mass; the field is its negative, of size G M / r² = 0.66743 m/s², toward the mass.

The sign in equation {{num:eq:field-gradient}} is what keeps energy. A body of mass m at x has the potential energy U = m φ(x). Moving along a path x(t), it sees U change at the rate dU/dt = ∇U · v, by the chain rule, while the force F = −∇U gives it kinetic energy at the rate F · v (the chapter on work and energy). The two rates cancel, and d(K + U)/dt = 0. A law with +∇U would speed a ball as it climbed.

The surfaces on which φ is constant, the *equipotentials*, are spheres about a single mass. The gradient of a function is perpendicular to its level surfaces, since moving along a level surface does not change the function: ∇φ · t = 0 for every direction t tangent to it. So the field crosses every equipotential at right angles, the property the figures of {{ref:sec:curl}} show and the one that fails in taxicab space.

## Slopes without a step: dual numbers {#sec:duals}

A computer that knows φ can compute its slope by a difference quotient, (φ(x + h) − φ(x)) / h. Interlude B shows what that costs: for large h the quotient errs by the curvature of φ over the step, for small h by the rounding of two nearly equal numbers subtracted, and the best step leaves about half the digits of the arithmetic ({{ref:fig:IB/quotient}}). The engine computes slopes exactly instead, by {{define:dual number|dual numbers}}.

A dual number is a pair a + b ε, with the rule ε² = 0. Sums and products follow:

(a + b ε)(c + d ε) = a c + (a d + b c) ε,  {#eq:dual-product}

and the ε part of the product is the product rule. A function f extended to dual numbers by f(a + b ε) = f(a) + f′(a) b ε obeys the chain rule automatically: evaluating φ at x + ε u_k, with u_k the unit vector along axis k, gives φ(x) + ∂φ/∂x_k ε in one evaluation, with no step to choose and nothing subtracted. The engine's dual numbers carry the engine's ranges in both parts, so the slope comes out with its rounding bounded, and `calculus.gradient` returns the gradient with its range (A5.18):

{{session}}
>>> from mathematics.quantity import decimal, METRE
>>> from mathematics.vector import Vector2, Vector3
>>> from mathematics.units_dynamics import KILOGRAM
>>> from mathematics import calculus
>>> from physics.gravitation import gravity
>>> from physics.gravitation.units import G
>>> M = decimal("1e12", KILOGRAM)
>>> phi = lambda x: -(G * M) / calculus.sqrt(x.dot(x))
>>> here = Vector2(decimal("6", METRE), decimal("8", METRE))
>>> print(phi(here), calculus.gradient(phi, here))
{{/session}}

The radius of the gradient is G's range, 67 parts per million at three standard uncertainties, and the rounding. A dual whose parts are themselves duals of an earlier seed carries second derivatives: ∂²φ/∂x∂y at (6, 8) m comes out −0.0961099 J/kg/m² taken in either order, as −3 G M x y / r⁵ gives. Each seed carries a tag of its own, so that a derivative taken inside another is not confused with it; without tags the derivative d/dx [x · d/dy (x + y)] comes out 2 where it should be 1, the error Siskind{{index:Siskind, Jeffrey Mark}} and Pearlmutter{{index:Pearlmutter, Barak A.}} named perturbation confusion.[@siskind2005perturbation, §1]

## When a force has a potential {#sec:curl}

Given a force law F(x), is there a potential energy U with F = −∇U? If there is, the work the force does along a path from A to B is U(A) − U(B), the same for every path, and round a closed path it is zero. If the work round some loop is not zero, a body carried round that loop gains energy each time, and no potential exists.

The test is local. In a plane, the work per unit area round a small loop about a place is the {{define:curl}} of the force there,

curl F = ∂F_y/∂x − ∂F_x/∂y,  {#eq:curl}

and in space the vector (∂F_z/∂y − ∂F_y/∂z, ∂F_x/∂z − ∂F_z/∂x, ∂F_y/∂x − ∂F_x/∂y). We derive the planar form for a small square of side s centred at (x, y), traversed counter-clockwise. The right side, at x + s/2, contributes F_y(x + s/2, y) s, and the left, traversed downward, −F_y(x − s/2, y) s; together, to first order, s² ∂F_y/∂x. The top and bottom contribute −s² ∂F_x/∂y in the same way, so

∮ F · dl = (curl F) s² + O(s³).  {#eq:circulation}

Summing such squares over a region, the inner sides cancel in pairs and the relation becomes Green's theorem in the plane, Stokes's theorem in space.[@auroux2007multivariable, lectures 22 and 31] If F = −∇U with U twice continuously differentiable, then curl F = −(∂²U/∂x∂y − ∂²U/∂y∂x) = 0, since the mixed second derivatives are equal. Conversely, on a region where every loop can be shrunk to a point, a force with zero curl everywhere is −∇ of U(x) = −∫ F · dl taken from a reference point, the same along every path (A5.19). The engine computes curls by dual numbers (`calculus.curl`) and decides from the curl at each body whether a force law it holds keeps energy (A5.13).

### A world measured by taxi

The test can be seen to fail in a world whose distance is measured as a taxi drives on a grid, the *taxicab metric*, |d|₁ = |d_x| + |d_y|, which the chapter on space introduced. Newton's law can be carried into that world in two ways, and they part.

The force formulation keeps Newton's law as a force: G M m / |d|₁² along the line to the mass, its direction the unit d/|d|₁. The force points at the mass, so it exerts no torque about it and angular momentum is kept. Its strength at a given straight-line distance depends on the direction, weaker on a diagonal than on an axis, so the work round a loop need not vanish. Equation {{num:eq:curl}} applied to its field, per unit mass, gives

curl g = 3 G M (d_y sgn d_x − d_x sgn d_y) / |d|₁⁴,  {#eq:taxicab-curl}

and at (6, 8) m from 10¹² kg, d = (−6, −8) m, |d|₁ = 14 m, it is 3 × 66.743 × 2 / 14⁴ = 0.0104243 s⁻². The engine computes it by dual numbers:

{{session}}
>>> origin = Vector2(decimal("0", METRE), decimal("0", METRE))
>>> size = lambda x: abs(x[0]) + abs(x[1])
>>> taxicab_law = lambda x: x * (-(G * M) / (size(x) * size(x) * size(x)))
>>> print(calculus.curl(taxicab_law, here))
>>> print(calculus.curl(lambda x: gravity.acceleration(M, origin, x), here))
{{/session}}

The taxicab law's curl is clear of zero by two thousand times its radius: proven nonzero, so the law is the gradient of no potential, and an orbit under it gains energy. [Taxicab orbit by force](preset:TAXICAB_ORBIT_BY_FORCE) runs one, saved for 73 s: a moon started at (6, 8) m with angular momentum 25.83464 kg m²/s keeps exactly that angular momentum at every step, while its energy climbs from −1.430 J to −0.481 J and it spirals out to 74 m. Newton's law, in the second line, has a curl that agrees with zero.

The potential formulation keeps Newton's law as a potential, φ = −G M / |d|₁, and derives the force as −∇φ. Its equipotentials are diamonds, and its force is perpendicular to their sides, along (±1, ±1), off the line to the mass ({{ref:fig:equipotentials}}). Its curl is zero wherever it is defined, so energy is kept; its force is off the line to the mass, so it exerts a torque, and angular momentum is not kept. [Taxicab orbit by potential](preset:TAXICAB_ORBIT_BY_POTENTIAL) measures it in its saved run: over 73 s the energy holds at −1.430 J within its range, and the angular momentum swings between 21.5 and 36.7 kg m²/s from its start of 25.83. On the axes through the mass, where |d_x| or |d_y| has a corner, the potential has no slope, and the engine refuses the step (A5.17).

::: figure equipotentials
{{svg:ch09.equipotentials}}
Equipotentials (grey) and forces in Euclidean and taxicab space about 10¹² kg at the centre. At each place the blue arrow is −∇φ, computed by the engine's dual numbers, and the amber arrow is the force law along the line to the mass; all arrows are drawn the same length to show direction. In Euclidean space the two coincide and cross the circles at right angles. In taxicab space the blue arrows are square to the diamonds' sides, along the diagonals, and part from the amber ones everywhere off the diagonals; on the axes through the mass the potential has no slope and nothing is drawn.
:::

No law in taxicab space keeps both quantities. Noether's{{index:Noether, Emmy}} theorem, stated whole in {{ref:ch:16}}, explains why. Energy is kept because the law does not change with time, which both formulations satisfy for the potential's force; angular momentum is kept because space looks the same turned through any angle, and taxicab space does not: a rod of 10 m along an axis measures 14.1 m when it is turned through 45°. Euclidean space has the symmetry, and in it the force law and the potential's gradient are one field, keeping both.

::: figure loop-applet
{{applet:ch09.loop}}
Interactive. The work per kilogram that a force law does round a small square, summed side by side in the engine's arithmetic by the midpoint rule, beside the curl at the square's centre times its area. For the taxicab force law at (6, 8) m the two agree to 0.9 % with a side of 1 m and to 0.05 % with 0.25 m, as equation {{num:eq:circulation}} predicts; on a diagonal, at (7, −7) m, the curl is zero. For Newton's law and for the taxicab potential's force the work round the square is zero to the sum's truncation, a few parts in 10⁷ of a joule per kilogram for Newton's law at 40 pieces a side.
:::

## Gauss's law {#sec:gauss}

The other derivative of a vector field is its {{define:divergence}},

div g = ∂g_x/∂x + ∂g_y/∂y + ∂g_z/∂z,  {#eq:divergence}

the net outflow of the field per unit volume from a small box. Its integral relation is the divergence theorem: the flux of g out through a closed surface, the integral of g · n over the surface with n the outward normal, equals the integral of div g over the volume inside.[@auroux2007multivariable, lecture 28]

For the field of a point mass the flux through a sphere of radius r about it is −(G M / r²)(4π r²) = −4π G M, whatever the radius. The same holds for any closed surface about the mass: the field falls as 1/r², the area a cone of fixed solid angle cuts from a surface grows as r², and the flux through each piece depends only on the solid angle it subtends, so the total over any enclosing surface is the total solid angle, 4π, times −G M. A surface that does not enclose the mass receives as much flux through one side as it gives out through the other. By superposition, for any distribution of mass,

∮ g · n dA = −4π G M_inside,  div g = −4π G ρ.  {#eq:gauss}

This is *Gauss's law* for gravitation.{{define:Gauss's law}} Outside all mass the divergence is zero, which the engine confirms at (3, 4, 12) m from 10¹² kg:

{{session}}
>>> origin3 = Vector3(decimal("0", METRE), decimal("0", METRE), decimal("0", METRE))
>>> print(calculus.divergence(lambda x: gravity.acceleration(M, origin3, x), Vector3(decimal("3", METRE), decimal("4", METRE), decimal("12", METRE))))
{{/session}}

Two consequences close the chapter on universal gravitation's open ends. A spherically symmetric body's field is radial and the same over each sphere about its centre, so equation {{num:eq:gauss}} over a sphere of radius r outside it gives g(r) 4π r² = 4π G M: the body pulls as a point at its centre. This is Newton's{{index:Newton, Isaac}} Propositions 70 and 71 in two lines, and the reason a planet can be given by its G M alone. Inside a uniform sphere of radius R only the mass within r counts, M r³/R³, so

g(r) = G M r / R³,  r ≤ R,  {#eq:inside}

rising in proportion to the distance from the centre ({{ref:fig:inside}}). A body dropped down a straight shaft through a uniform Earth would oscillate under a pull proportional to its distance, as a mass on a spring does, with the period 2π √(R³ / G M) = 5060.8 s, 84.3 minutes, the period of a satellite grazing the surface. The real Earth is denser toward its centre, and the field inside is no longer linear; the uniform sphere is the model, and the engine's planets are spheres seen from outside (A5.27).

::: figure inside
{{svg:ch09.inside_sphere}}
The pull of a uniform Earth against the distance from its centre in Earth radii, from Gauss's law with the Earth's G M and mean radius: rising as G M r / R³ inside to 9.82 m/s² at the surface, falling as G M / r² outside.
:::

Gauss's law also explains the exponent 2. Equation {{num:eq:gauss}} with a flux independent of the surface requires the field of a point source to fall as the inverse of the area of a sphere, which in three dimensions is r². In a space of two dimensions the "sphere" is a circle whose length grows as r, and a law with Gauss's property would pull as 1/r; in four, as 1/r³. The engine's flat scenes keep the three-dimensional law and move in a plane through space (A5.20), and the divergence of their field within the plane is G M / r³, 0.066743 s⁻² at 10 m from 10¹² kg, the flux that leaves the plane. The inverse square is a statement about the number of dimensions of space, and the Moon test of the chapter on universal gravitation is, read this way, a measurement of that number.

## Conclusion {-}

The field is the acceleration at each place, summed from every source; Newton's{{index:Newton, Isaac}} hemispherical mountain tilts a plumb line by 77″ as the engine sums it, and Schiehallion's real deflection of 11.6″ weighed the Earth at 4500 kg/m³ in Hutton's{{index:Hutton, Charles}} first reckoning. The field is the negative gradient of one number at each place, the potential, and the sign keeps energy. Dual numbers take the gradient, the curl and the divergence with no step and with their ranges. A force law has a potential exactly where its curl vanishes on a region without holes; the taxicab force law's curl is proven nonzero, and its orbit gains energy while keeping angular momentum, while the taxicab potential keeps energy and loses angular momentum, because taxicab space cannot be turned. Gauss's law, div g = −4π G ρ, makes spheres pull as points and the field inside a uniform planet grow with the radius, and it ties the inverse square to the three dimensions of space.

Each field in this part acts at once: equation {{num:eq:field}} uses the sources' places at the same instant. The engine's next tier gives bodies extent and orientation, and with them a body's parts feel slightly different fields; {{ref:ch:10}} opens on an asteroid set tumbling by that difference.

## Problems

::: problem perpendicular conceptual
Explain why the field crosses every equipotential at right angles, and why in taxicab space the force from the potential is directed along a diagonal at every place off the axes.
::: shows
That a gradient is perpendicular to the level surfaces of its function, since φ does not change along them; and that the taxicab diamonds' sides run at 45° to the axes, so their normals, along which −∇φ = −G M (sgn d_x, sgn d_y) / |d|₁² points, are the diagonals (±1, ±1).
:::

::: problem curl-taxicab derivation
Derive equation {{num:eq:taxicab-curl}} from g = −G M d / |d|₁³ in a quadrant where d_x and d_y keep their signs.
::: shows
The partials ∂g_y/∂x = 3 G M d_y sgn d_x / |d|₁⁴ and ∂g_x/∂y = 3 G M d_x sgn d_y / |d|₁⁴, the term in ∂d_y/∂x vanishing, and their difference.
:::

::: problem dual-quotient derivation
Show from equation {{num:eq:dual-product}} that (a + b ε)⁻¹ = 1/a − (b/a²) ε, and use it to evaluate φ = −G M / r at r = 10 + ε m, reading off the slope.
::: shows
The inverse checked by multiplication, with ε² = 0; and φ(10 + ε) = −6.6743 + 0.66743 ε J/kg for G M = 66.743 m³/s².
:::

::: problem shell derivation
Use Gauss's law to show that the field inside a thin spherical shell is zero, and that outside it the shell pulls as a point of its mass at the centre.
::: shows
A Gaussian sphere inside enclosing no mass, symmetry making g radial and constant on it, so g = 0; and outside, g 4π r² = 4π G M.
:::

::: problem schiehallion estimate
Schiehallion's two deflections summed to 11.6″. Treating the mountain as a sphere of rock of radius 1 km and density 2700 kg/m³ whose centre is 1.5 km from each station, estimate the sum of the two deflections, and compare. What does the comparison say about the use of such a model?
::: shows
A pull of G (4/3) π (1000 m)³ (2700 kg/m³) / (1500 m)² ≈ 3.4 × 10⁻⁴ m/s², 7.1″ at each station and 14″ in all; agreement in order of magnitude only, and the need for Hutton's survey of the real shape.
:::

::: problem shaft estimate
A body falls from rest down a straight shaft through the centre of a uniform Earth. Show that it reaches the far side after 2530 s, and compare with the time to fall to the centre of a real Earth whose density rises toward the centre: is it longer or shorter, and why?
::: shows
Simple harmonic motion with ω² = G M / R³, half a period 2530 s; a shorter time in the real Earth, because its field inside is stronger than the linear model's over most of the path.
:::

::: problem loop computational
In the applet of {{ref:fig:loop-applet}}, record the work round the square at (6, 8) m for the taxicab force law with sides 2, 1, 0.5 and 0.25 m, and fit the ratio of work to curl × area against the side. What power of the side does the departure from 1 follow, and why?
::: shows
Departures of about 3.4 %, 0.9 %, 0.21 % and 0.05 %, falling as s², since the O(s³) term of equation {{num:eq:circulation}} cancels by the square's symmetry about its centre and the next term is O(s⁴) in the work.
:::

::: problem taxicab-runs computational
Load [Taxicab orbit by force](preset:TAXICAB_ORBIT_BY_FORCE) and [Taxicab orbit by potential](preset:TAXICAB_ORBIT_BY_POTENTIAL), and read the Environment panel's Laws table for each, and the Saved run page for the full 73 s. Which law does each keep, and where does the engine show the other failing?
::: shows
The force formulation keeping angular momentum at 25.83464 kg m²/s with the energy climbing from −1.430 J; the potential formulation keeping energy with the angular momentum between 21.5 and 36.7 kg m²/s; and the table marking the law the environment does not promise.
:::

## Further reading

- John R. Smallwood, "The Attraction of the Pyramids", *History of Geo- and Space Sciences* 9 (2018): Maskelyne's experiment, Hutton's reductions and their later revision.
- Nevil Maskelyne, "An Account of Observations Made on the Mountain Schehallien for Finding Its Attraction", *Philosophical Transactions* 65 (1775), and Charles Hutton, "An Account of the Calculations Made from the Survey and Measures Taken at Schehallien", *Philosophical Transactions* 68 (1778).
- MIT 18.02, *Multivariable Calculus*, Fall 2007, Denis Auroux: Lecture 12 (the gradient), Lectures 20 and 21 (conservative fields and potentials), Lecture 22 (Green's theorem), Lecture 28 (the divergence theorem), Lecture 31 (Stokes's theorem).
- Andreas Griewank and Andrea Walther, *Evaluating Derivatives*, 2nd ed. (2008), Chapter 3: forward-mode differentiation, the method of dual numbers.
- Jeffrey Mark Siskind and Barak A. Pearlmutter, "Perturbation Confusion and Referential Transparency" (2005): why nested derivatives need a tag for each seed.
- The engine's reference: Tier 5's notes, `docs/notes/tier_notes/tier5.md`, "The potential, the field and the force" and "Force or potential: what the choice changes".
