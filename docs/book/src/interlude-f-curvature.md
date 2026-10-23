# Curvature

{{session}}
>>> import math
>>> from book_figures import intf
>>> from book_figures import ch26
{{/session}}

Carl Friedrich Gauss, writing in 1827, called it "the greatest of the triangles which we have measured in recent years": the triangle between three stations, the Hohehagen, the Brocken and the Inselberg, whose sides, as Wangerin later gave them, are "about 107, 85, 69 kilometers".[@gauss1902general, Art. 28, p. 43, and the note to it, p. 77] Its three angles, each measured at its station, added up to more than two right angles: "the excess of the sum of the angles was 14″.85348".[@gauss1902general, Art. 28, p. 43] A triangle drawn on a plane has no excess. One drawn on the Earth's surface, with sides that are the shortest lines on that surface, has one, and the excess measures how the surface is curved inside the triangle.

He printed that triangle in his paper of 1827 on the theory of surfaces, the *Disquisitiones generales circa superficies curvas*, and proved in the same paper a theorem that he called remarkable. A surface carries a curvature that can be found from measurements made on the surface alone, by a surveyor who stays on it and sees nothing of the space it lies in. Bend the surface without stretching it, as a sheet of paper is rolled into a cylinder, and that curvature does not change. General relativity takes the idea over whole. Spacetime is not a surface in some larger space, and there is no outside from which to see it curve; its curvature must be the kind Gauss found, read from within, from the lengths and times that clocks and rods measure.

This interlude builds that mathematics. It treats the metric as a symmetric bilinear form ({{ref:sec:metric}}), derives the equation of a geodesic and the Christoffel symbols from the variational principle {{ref:ch:26}} used for the Schwarzschild orbit ({{ref:sec:christoffel}}), and steps a geodesic on a computer ({{ref:sec:stepped}}). It then defines curvature as what a vector suffers when it is carried round a small loop, the Riemann tensor ({{ref:sec:riemann}}), and returns to Gauss's measure and to his triangle ({{ref:sec:gauss}}).

## The metric {#sec:metric}

On a surface given by its coordinates in space as functions x(p, q), y(p, q), z(p, q) of two parameters, the length of a short step dp, dq follows from Pythagoras in space. Gauss wrote it in the form

dx² + dy² + dz² = E dp² + 2F dp dq + G dq²,  {#eq:gauss-element}

with E, F and G functions of p and q, and called its square root "the general expression for the linear element on the curved surface".[@gauss1902general, Art. 12, p. 20] Once E, F and G are known, the coordinates x, y, z are no longer needed to measure lengths on the surface: the length of any curve p(λ), q(λ) is the integral of the square root of {{ref:eq:gauss-element}} along it.

In any number of dimensions, with coordinates $x^1, …, x^n$, the same structure is a {{define:metric}}: an assignment to each point of numbers $g_{ij}$, symmetric in i and j, such that the squared interval of a step $dx^i$ is

ds² = g_ij dx^i dx^j,  {#eq:metric}

summed over i and j from 1 to n, the convention of repeated indices that this interlude keeps throughout. Gauss's E, F and G are $g_{11}$, $g_{12} = g_{21}$ and $g_{22}$.

The metric is more than a rule for lengths. For two vectors u and v at the same point, written by their components $u^i$ and $v^i$, define

g(u, v) = g_ij u^i v^j.  {#eq:bilinear}

This is linear in u and in v separately, a *bilinear form*, and symmetric, g(u, v) = g(v, u), since $g_{ij} = g_{ji}$. A symmetric bilinear form is fixed by its values on equal arguments: expanding g(u + v, u + v) by linearity and using the symmetry gives g(u, u) + 2 g(u, v) + g(v, v), so

g(u, v) = ½ [g(u + v, u + v) − g(u, u) − g(v, v)].  {#eq:polarisation}

Lengths alone fix the form. On a surface where the metric is positive, the angle θ between two directions then follows from lengths alone, cos θ = g(u, v)/√(g(u, u) g(v, v)), and so Gauss's surveyor, measuring only the lengths of lines on the surface, can find every angle as well.

The components $g_{ij}$ depend on the coordinates; the lengths do not. Let new coordinates $x′^a$ be functions of the old, with each $x^i$ in turn a function of the $x′^a$. A step dx′ makes the step $dx^i = (∂x^i/∂x′^a) dx′^a$ in the old coordinates, and putting this into {{ref:eq:metric}} gives the same ds² as

g′_ab = (∂x^i/∂x′^a)(∂x^j/∂x′^b) g_ij.  {#eq:metric-transform}

That is the whole rule for changing coordinates: each lower index of g takes one factor of the matrix of partial derivatives. The plane with Cartesian coordinates has $g_{ij}$ = δ_ij; in polar coordinates, x = r cos φ and y = r sin φ, the rule gives $g′_{rr} = cos²φ + sin²φ = 1$, $g′_{rφ} = −r cos φ sin φ + r sin φ cos φ = 0$ and $g′_{φφ} = r²$, so ds² = dr² + r² dφ². The plane is the same plane; only its description has changed. A sphere of radius R, described by the angle θ from its pole and the longitude φ, has

ds² = R² (dθ² + sin²θ dφ²),  {#eq:sphere}

the length of a step along a meridian R dθ, and along a parallel R sin θ dφ.

The metrics of physics are not all positive. The interval of special relativity, ds² = −c² dt² + dx² + dy² + dz² ({{ref:part:IX}}), takes negative values for steps that a clock can make, positive ones for steps no signal can make, and zero on the path of light. A metric with one negative direction and the rest positive is called *Lorentzian*. Everything in this section holds for it except the formula for an angle, which needs positive lengths. The Schwarzschild metric of {{ref:eq:26/schwarzschild-metric}} is a Lorentzian metric with components $g_{tt} = −(1 − r_s/r) c²$, $g_{rr} = 1/(1 − r_s/r)$ and $g_{φφ} = r²$, and none off the diagonal.

The inverse metric $g^{ij}$ is the inverse matrix, $g^{ij} g_{jk} = δ^i_k$. It exists wherever the matrix $g_{ij}$ is not singular, which for the Schwarzschild metric fails at r = $r_s$, where $g_{rr}$ is infinite and $g_{tt}$ is zero. Whether that failure belongs to spacetime or to the coordinates is a question curvature answers, and the second half of this interlude takes it up.

## Geodesics and the Christoffel symbols {#sec:christoffel}

The argument of {{ref:sec:26/geodesic}} found the path of a falling body by making the proper time stationary, and {{ref:sec:26/conserved}} made the computation easier by varying the integral of ½ $g_{μν} ẋ^μ ẋ^ν$ in place of the proper time, a step taken there on credit. Both steps hold for every metric, and the general equation they give is the one this interlude needs.

Let a curve $x^i(λ)$ run between two fixed points, with the dot a derivative in the parameter λ, and let

Λ(x, ẋ) = ½ g_ij(x) ẋ^i ẋ^j.  {#eq:lambda}

The Euler–Lagrange equation of {{ref:sec:26/geodesic}}, d/dλ (∂Λ/∂ẋ^k) = ∂Λ/∂x^k, is the condition that the integral of Λ be stationary. Since $g_{ij}$ is symmetric, ∂Λ/∂ẋ^k = $g_{kj} ẋ^j$; its derivative along the curve is $g_{kj} ẍ^j + ∂_l g_{kj} ẋ^l ẋ^j$, with $∂_l$ the derivative in $x^l$; and ∂Λ/∂x^k = ½ $∂_k g_{ij} ẋ^i ẋ^j$. The middle term is summed against the symmetric product $ẋ^l ẋ^j$, so only its part symmetric in l and j counts, and it may be written ½ ($∂_i g_{kj} + ∂_j g_{ki}$) $ẋ^i ẋ^j$. The equation becomes

g_kj ẍ^j + Γ_kij ẋ^i ẋ^j = 0,  Γ_kij = ½ (∂_i g_kj + ∂_j g_ki − ∂_k g_ij).  {#eq:christoffel-low}

Multiplying by the inverse metric $g^{mk}$ and summing over k frees the second derivative:

d²x^m/dλ² + Γ^m_ij (dx^i/dλ)(dx^j/dλ) = 0,  Γ^m_ij = ½ g^mk (∂_i g_kj + ∂_j g_ki − ∂_k g_ij).  {#eq:geodesic}

This is the {{define:geodesic equation}}, and the $Γ^m_{ij}$ are the {{define:Christoffel symbols}}, named for E. B. Christoffel.{{index:Christoffel symbols}} They are symmetric in their two lower indices, and they are made of the metric's first derivatives alone. In Cartesian coordinates on a plane every $g_{ij}$ is constant, every symbol is zero, and {{ref:eq:geodesic}} says that $ẍ^m$ = 0: a straight line, run at a steady rate.

Two facts justify the replacement of the proper time by Λ. First, Λ is constant along every solution of {{ref:eq:geodesic}}. Λ does not depend on λ explicitly, and for any such integrand the quantity $ẋ^k$ ∂Λ/∂ẋ^k − Λ is conserved: its derivative is $ẍ^k$ ∂Λ/∂ẋ^k + $ẋ^k$ d/dλ(∂Λ/∂ẋ^k) − ∂Λ/∂x^k $ẋ^k$ − ∂Λ/∂ẋ^k $ẍ^k$, which is $ẋ^k$ times the Euler–Lagrange bracket and so zero. Since Λ is quadratic in ẋ, $ẋ^k$ ∂Λ/∂ẋ^k = 2Λ, and the conserved quantity is Λ itself. Along a geodesic of {{ref:eq:geodesic}} the parameter λ therefore advances in proportion to the length, or to the proper time. Second, the length's own integrand, ℓ = √(2Λ) (or √(−2Λ) for a clock's world line), has the Euler–Lagrange equation d/dλ((1/ℓ) ∂Λ/∂ẋ^k) = (1/ℓ) ∂Λ/∂x^k, which for a curve along which ℓ is constant is the equation for Λ divided by ℓ. A curve parametrised in proportion to its length makes the length stationary exactly when it makes the integral of Λ stationary. Λ drops the square root and loses nothing.

On the sphere {{ref:eq:sphere}} of unit radius, $g_{θθ} = 1$ and $g_{φφ} = sin²θ$, and the only derivative that is not zero is $∂_θ g_{φφ}$ = 2 sin θ cos θ. {{ref:eq:geodesic}} gives two symbols, and the one obtained by exchanging the lower indices of the second:

Γ^θ_φφ = −sin θ cos θ,  Γ^φ_θφ = Γ^φ_φθ = cos θ/sin θ.  {#eq:sphere-symbols}

The geodesic equations are θ̈ − sin θ cos θ φ̇² = 0 and φ̈ + 2 (cos θ/sin θ) θ̇ φ̇ = 0. The equator, θ = π/2 with φ̇ constant, satisfies both, since cos θ = 0 there; and every great circle is the equator of some choice of pole, so the great circles are the geodesics of the sphere, the routes of shortest flight.

On the Schwarzschild metric the time equation of {{ref:eq:geodesic}} reads ẗ + 2 $Γ^t_{tr}$ ṫ ṙ = 0, with $Γ^t_{tr}$ = ½ $g^{tt} ∂_r g_{tt}$ = $r_s/(2r²(1 − r_s/r))$. Then d/dτ[(1 − $r_s$/r) ṫ] = (1 − $r_s$/r) ẗ + ($r_s$/r²) ṙ ṫ, which is (1 − $r_s$/r) times the left side of the equation and so zero: the quantity (1 − $r_s$/r) ṫ is conserved. It is the energy E/c² of {{ref:eq:26/constants}}, found there from the absence of t in Λ. The two routes agree, as they must, since {{ref:eq:geodesic}} is the Euler–Lagrange equation of the same Λ.

## A geodesic in steps {#sec:stepped}

The geodesic equation {{num:eq:geodesic}} describes a smooth curve, and a computer holds a list of points. Two passages from the discrete to the continuous meet in solving it. The derivatives of the metric in the Christoffel symbols are limits of differences; and the curve is the limit of the points a stepping rule produces as its step shrinks. Each passage has its own error, and the curve is reached only in the joint limit.

The first passage is the central difference of {{ref:ch:IE}}: for a smooth function f, f(x + δ) − f(x − δ) = 2δ f′(x) + (δ³/3) f‴(x) + O(δ⁵), so the difference divided by 2δ errs by δ² f‴/6. With δ = 10⁻⁵ on the unit sphere at θ = 1, the differenced symbols are $Γ^θ_{φφ}$ = {{eval:intf.number(intf.sphere_symbols_check()[0], 13)}} against −sin θ cos θ = {{eval:intf.number(intf.sphere_symbols_check()[1], 13)}}, and $Γ^φ_{θφ}$ = {{eval:intf.number(intf.sphere_symbols_check()[2], 13)}} against cot θ = {{eval:intf.number(intf.sphere_symbols_check()[3], 13)}}. The gaps, of order 10⁻¹¹, are what the two errors predict: the truncation δ² f‴/6, about 10⁻¹¹ here, and the rounding of {{ref:ch:IB}}, about 10⁻¹⁶ in each value of the metric, divided by 2δ, of the same order.

The second passage is the stepping rule. The geodesic equation is of second order, and writing the velocity $v^m = ẋ^m$ as a variable of its own makes it a first-order system for the 2n numbers (x, v), which the classical Runge–Kutta method of {{ref:sec:B/explicit}} advances step by step, with a global error that falls as the fourth power of the step. On the unit sphere a geodesic leaves the equator at φ = 0 at 45 degrees to it, at unit speed, so that after the parameter 2π it has run once round its great circle and is back where it began. Stepped with the symbols differenced at δ = 10⁻⁵, the arc between its end and its start is

| Steps | Closing arc (radians) |
| --- | --- |
| 16 | {{eval:intf.sci(intf.closure_table()[0][1], 3)}} |
| 32 | {{eval:intf.sci(intf.closure_table()[1][1], 3)}} |
| 64 | {{eval:intf.sci(intf.closure_table()[2][1], 3)}} |
| 128 | {{eval:intf.sci(intf.closure_table()[3][1], 3)}} |

Each halving of the step divides the gap by {{eval:intf.number(intf.closure_table()[0][1] / intf.closure_table()[1][1], 1)}}, {{eval:intf.number(intf.closure_table()[1][1] / intf.closure_table()[2][1], 1)}} and {{eval:intf.number(intf.closure_table()[2][1] / intf.closure_table()[3][1], 1)}}, approaching the 2⁴ = 16 of a fourth-order method as the step shrinks and the leading term of the error takes over. The great circle is the continuous object; the closing arc measures how far 2π/N steps of the rule fall short of it, and it can be made as small as the rounding allows.

The discrete curve is not the true one in any physical sense: a falling body does not move in steps. The steps are a method, and the error of the method is controlled by the rule's order and checked by halving, as {{ref:ch:IB}} set out. The derivative, on the other hand, stands in for something no instrument measures directly; a metric known only at surveyed points, as Gauss's was, gives its symbols only through differences, with the truncation and the rounding this section has shown.

::: sim
The Schwarzschild orbits of {{ref:ch:26}} are geodesics of {{ref:eq:26/schwarzschild-metric}}, but `engine/tier15b_geodesics/orbit.py` does not step {{ref:eq:geodesic}} in its four components. It first uses the two conserved quantities, E and L of {{ref:eq:26/constants}}, which remove t and φ as unknowns, and steps the single equation {{num:eq:26/orbit}} for u = 1/r against φ, with `rk4_step`, the same method of order four (A15b.1, A15b.4). The preset [Mercury's perihelion](preset:MERCURY_PERIHELION) runs 415 revolutions at 4000 steps a revolution and reads the advance at each perihelion: {{eval:intf.number(ch26.century_run()[0], 4)}}″ a century, with a step-doubling estimate of its error, the gap to the run at 2000 steps divided by 2⁴ − 1, plus the Newtonian twin's floor, of {{eval:intf.sci(ch26.century_run()[1], 2)}}″. Reducing by the conserved quantities first is what lets an orbit be stepped for a century: the constants are kept exactly by construction, where a stepped four-component geodesic would let them drift with the rule's error.
:::

## Carried round a loop {#sec:riemann}

A vector at one point of a curved surface cannot be compared with a vector at another. On a plane the comparison is made by sliding one vector to the other without turning it, which needs a notion of "without turning" that the plane's Cartesian coordinates supply. On a sphere there are no such coordinates, and the notion must come from the metric.

Along a curve $x^i(λ)$, a vector field $V^m(λ)$ is {{define:parallel transport|parallel transported}} if

dV^m/dλ + Γ^m_ij (dx^i/dλ) V^j = 0.  {#eq:transport}

On a plane in Cartesian coordinates this keeps the components fixed, sliding without turning. The geodesic equation is {{ref:eq:transport}} for the curve's own velocity: a geodesic is a curve that carries its own direction parallel, the straightest curve as well as the shortest. Parallel transport keeps lengths and angles. For two vectors V and W carried along the same curve, the derivative of g(V, W) = $g_{ij} V^i W^j$ is

d/dλ (g_ij V^i W^j) = ẋ^k V^i W^j (∂_k g_ij − Γ_jki − Γ_ikj),

with $Γ_{jki} = g_{jm} Γ^m_{ki}$, and from {{ref:eq:christoffel-low}}, $Γ_{jki} + Γ_{ikj}$ = ½($∂_k g_{ji} + ∂_i g_{jk} − ∂_j g_{ki}$) + ½($∂_k g_{ij} + ∂_j g_{ik} − ∂_i g_{kj}$) = $∂_k g_{ij}$. The bracket vanishes, and g(V, W) is constant.

On a plane a vector carried round any closed loop comes back as it left. On a curved surface it does not, and the change is the curvature. Take a small parallelogram of coordinate sides εa and εb from a point x, and carry a vector V along a and then b, or along b and then a. Along the side εa, write $A^m_j = Γ^m_{kj} a^k$, a matrix that depends on position; {{ref:eq:transport}} reads dV/ds = −A(x + s a) V for s from 0 to ε. Expanding A(x + sa) = A + s (a·∂)A and integrating twice, the vector at the far end is

T_a V = [1 − ε A + ½ ε² (A² − (a·∂)A)] V + O(ε³),

with A and its derivative taken at x. Carrying on along εb from x + εa uses B = $Γ^m_{lj} b^l$ taken at x + εa, which is B + ε (a·∂)B. Multiplying out the two transports and keeping terms to ε², the two routes differ by

T_b T_a V − T_a T_b V = ε² [(b·∂)A − (a·∂)B + BA − AB] V + O(ε³).

The terms in A², B² and the single derivatives cancel between the routes; what is left involves both sides. In components, with the sums over k and l carried by $a^k$ and $b^l$,

(T_b T_a V − T_a T_b V)^m = −ε² R^m_jkl V^j a^k b^l,  {#eq:loop}

R^m_jkl = ∂_k Γ^m_lj − ∂_l Γ^m_kj + Γ^m_kn Γ^n_lj − Γ^m_ln Γ^n_kj.  {#eq:riemann}

This is the {{define:Riemann tensor}}, named for Bernhard Riemann, who carried Gauss's measure of curvature to spaces of any number of dimensions.{{index:Riemann tensor}} Going round the loop, along a, b, back along a and back along b, is the second route undone after the first, and to order ε² it changes V by the same amount: carried round a small loop, a vector changes in proportion to the loop's area and to the curvature it encloses. R is antisymmetric in its last two indices, as {{ref:eq:riemann}} shows at once; exchanging the sides exchanges the routes. It is made of the metric's first and second derivatives, and so, like the metric, it is known from measurements made inside the space.

On the unit sphere, with the symbols {{ref:eq:sphere-symbols}},

R^θ_φθφ = ∂_θ Γ^θ_φφ − ∂_φ Γ^θ_θφ + Γ^θ_θn Γ^n_φφ − Γ^θ_φn Γ^n_θφ = −(cos²θ − sin²θ) − 0 + 0 + sin θ cos θ · (cos θ/sin θ) = sin²θ,

the third term zero because $Γ^θ_{θθ}$ and $Γ^θ_{θφ}$ are, the fourth from n = φ alone. On a sphere of radius R the same steps give R² sin²θ for $R_{θφθφ} = g_{θθ} R^θ_{φθφ}$. On a surface this one component fixes the rest, and the number

K = R_θφθφ / (g_θθ g_φφ − g_θφ²)  {#eq:gaussian-curvature}

is the surface's {{define:Gaussian curvature}}; for the sphere, K = R² sin²θ/(R⁴ sin²θ) = 1/R², the same at every point.

A finite loop shows the same law without the limit. Carry a vector round the circle of latitude θ₀ on the unit sphere. Along it only φ changes, and {{ref:eq:transport}} with {{ref:eq:sphere-symbols}} gives $dV^θ/dφ$ = sin θ₀ cos θ₀ $V^φ$ and $dV^φ/dφ$ = −(cos θ₀/sin θ₀) $V^θ$. In the components a = $V^θ$ and b = sin θ₀ $V^φ$, which are the vector's lengths along the meridian and the parallel, this is da/dφ = cos θ₀ b and db/dφ = −cos θ₀ a: the vector turns against the coordinate directions at the steady rate cos θ₀. After one circuit it has turned by 2π cos θ₀, which, since a full turn changes nothing, is a turn by 2π(1 − cos θ₀) the other way. That angle is the area of the cap inside the circle, 2π(1 − cos θ₀), times the curvature, 1. At the equator the cap is half the sphere and the vector returns turned by 2π, the same as not at all; near the pole the cap is small and so is the turn.

Stepping the transport with 400 Runge–Kutta steps and symbols differenced at δ = 10⁻⁵ gives, for θ₀ = 1 radian, a turn of {{eval:intf.number(intf.transport_round_latitude(1.0)[0], 10)}} radians against {{eval:intf.number(intf.transport_round_latitude(1.0)[1], 10)}} from the cap, and for θ₀ = 0.5, {{eval:intf.number(intf.transport_round_latitude(0.5)[0], 10)}} against {{eval:intf.number(intf.transport_round_latitude(0.5)[1], 10)}}.

## A curvature from differences {#sec:differences}

The Riemann tensor {{num:eq:riemann}} takes the second derivatives of the metric, and from a metric given as numbers they come as differences of differences. The symbols are differenced at a small inner step, and the symbols themselves differenced again at an outer step δ. On the unit sphere at θ = 1, the curvature {{ref:eq:gaussian-curvature}} so found differs from 1 by

| Outer step δ | K − 1 |
| --- | --- |
| 10⁻¹ | {{eval:intf.sci(intf.curvature_table()[0][1], 2)}} |
| 10⁻² | {{eval:intf.sci(intf.curvature_table()[1][1], 2)}} |
| 10⁻³ | {{eval:intf.sci(intf.curvature_table()[2][1], 2)}} |
| 10⁻⁴ | {{eval:intf.sci(intf.curvature_table()[3][1], 2)}} |
| 10⁻⁵ | {{eval:intf.sci(intf.curvature_table()[4][1], 2)}} |

with the inner step a hundredth of δ, but not below 10⁻⁷. Down to δ = 10⁻³ the gap falls a hundredfold for each tenfold step, the δ² of a central difference. Below it the gap grows again: each difference divides the rounding of its inputs by its step, and two nested differences divide it by both, so that with steps of 10⁻⁴ and 10⁻⁶ the rounding of numbers near 1, about 10⁻¹⁶, is magnified to about 10⁻⁷, and with steps of 10⁻⁵ and 10⁻⁷ to about 10⁻⁵. The best step balances the truncation, which shrinks with δ, against the rounding, which grows as δ shrinks, the trade {{ref:ch:IB}} found for a single derivative, here made sharper by the second one. A curvature is the hardest quantity of the three to compute from a metric known only as numbers, and the reason is that it is a second derivative.

## Gauss's measure {#sec:gauss}

Gauss did not define his curvature through transport. He mapped each point of a surface to the point of a unit sphere where the surface's outward normal points, and to each part of the surface he assigned "a *total* or *integral curvature*, which is represented by the area of the figure on the sphere corresponding to it"; the curvature at a point, his "measure of curvature", is "the ratio of the infinitely small areas which correspond to one another on the curved surface and on the sphere".[@gauss1902general, Art. 6, pp. 9–10] In the abstract he published in the same year he expressed the measure through the surface's two extreme curvatures, as "a fraction whose numerator is unity and whose denominator is the product of the extreme radii of curvature".[@gauss1902general, Gauss's abstract, p. 47] For a sphere of radius R both radii are R, and the measure is 1/R², the K of {{ref:eq:gaussian-curvature}}.

That definition uses the surface's normal, a direction out of the surface into space. Gauss then found the measure again from E, F and G and their derivatives alone, and drew the consequence:

> If a curved surface is developed upon any other surface whatever, the measure of curvature in each point remains unchanged.[@gauss1902general, Art. 12, p. 20]

To develop one surface upon another is to bend it without stretching, so that corresponding lines keep their lengths and E, F and G are unchanged. The remarkable theorem, known by its Latin name as the *theorema egregium*, is that the extrinsic measure equals an intrinsic one. A sheet of paper rolled into a cylinder has one radius of curvature R and the other infinite, so its measure is zero, the plane's; a sheet cannot be wrapped onto a sphere without stretching, since the sphere's measure is not zero. The proof that Gauss's measure equals the K of {{ref:eq:gaussian-curvature}} on every surface, which takes the normal's derivatives through Gauss's own equations for them, comes in the second half of this interlude; for the sphere the two have been computed here and agree.

Gauss's Article 20 joins the measure to the survey:

> The excess over 180° of the sum of the angles of a triangle formed by shortest lines on a concavo-concave curved surface … is measured by the area of the part of the sphere which corresponds, through the directions of the normals, to that triangle, if the whole surface of the sphere is set equal to 720 degrees.[@gauss1902general, Art. 20, p. 30]

The area on the unit sphere is the integral curvature, the integral of K over the triangle; with the whole sphere's 4π set to 720 degrees, the area in steradians is the excess in radians. For a triangle small against the radii of curvature the excess is the triangle's area times K. The surveyor reads the curvature from three angles. Gauss's own numbers can be checked this way. The Earth's surface is near an ellipsoid of equatorial radius a and flattening f, whose curvature runs from (1 − e²)/a² at the poles to 1/(a²(1 − e²)) at the equator, with e² = f(2 − f); with the IERS values of a and f[@petit2010iers, Table 1.1] this is {{eval:intf.sci(intf.earth_curvature_range()[0] * 1e6, 4)}} to {{eval:intf.sci(intf.earth_curvature_range()[1] * 1e6, 4)}} per square metre. The triangle's sides are known to about half a kilometre, the last digit printed, a width estimated here, since the source prints none; within it Heron's formula puts the plane area between {{eval:intf.number(intf.triangle_area_range()[0], 0)}} and {{eval:intf.number(intf.triangle_area_range()[1], 0)}} km². The triangle on the surface differs from the plane one of the same sides by a relative amount of the order of K(a² + b² + c²), here {{eval:intf.sci(intf.plane_to_geodesic_allowance(), 1)}}, an estimate of the omitted term that the range allows for. The excess predicted from the sides then lies between {{eval:intf.number(intf.triangle_excess_range()[0], 2)}}″ and {{eval:intf.number(intf.triangle_excess_range()[1], 2)}}″, and Gauss's measured 14.85348″ lies inside. From the printed sides and the middle of the curvature's range the prediction is {{eval:intf.number(intf.triangle_excess_mid(), 2)}}″. The agreement, to {{eval:intf.sci(abs(intf.triangle_excess_mid() / intf.GAUSS_EXCESS_ARCSEC - 1), 1)}} of the whole, is far closer than the range allows, and so partly chance; the range, set by the sides' last digit, is the honest statement.

Gauss's Article 28 also printed what the survey needed: the reduction to be applied to each angle so that the triangle could be computed as a plane one with the same sides. They are −4″.95113 at the Hohehagen, −4″.95104 at the Brocken and −4″.95131 at the Inselberg,[@gauss1902general, Art. 28, p. 43] which sum to {{eval:intf.number(intf.reductions_sum(), 5)}}″, the whole excess, each near a third of it. On a sphere the three would be equal, by the theorem Gauss credits to Legendre;[@gauss1902general, Art. 27, p. 42] on the Earth's surface they differ by at most {{eval:intf.number(intf.reductions_spread(), 5)}}″, and Gauss judged that "even in the greatest triangles on the earth's surface, whose angles it is possible to measure, the difference can always be regarded as insensible".[@gauss1902general, Art. 28, p. 43] The curvature of the Earth was within reach of his theodolites; its variation across one triangle was not.
