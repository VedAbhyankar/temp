# Curvature

{{session}}
>>> import math
>>> from book_figures import intf
>>> from book_figures import ch26
{{/session}}

Carl Friedrich Gauss, writing in 1827, called it "the greatest of the triangles which we have measured in recent years": the triangle between three stations, the Hohehagen, the Brocken and the Inselberg, whose sides, as Wangerin later gave them, are "about 107, 85, 69 kilometers".[@gauss1902general, Art. 28, p. 43, and the note to it, p. 77] Its three angles, each measured at its station, added up to more than two right angles: "the excess of the sum of the angles was 14″.85348".[@gauss1902general, Art. 28, p. 43] A triangle drawn on a plane has no excess. One drawn on the Earth's surface, with sides that are the shortest lines on that surface, has one, and the excess measures how the surface is curved inside the triangle.

He printed that triangle in his paper of 1827 on the theory of surfaces, the *Disquisitiones generales circa superficies curvas*, and proved in the same paper a theorem that he called remarkable. A surface carries a curvature that can be found from measurements made on the surface alone, by a surveyor who stays on it and sees nothing of the space it lies in. Bend the surface without stretching it, as a sheet of paper is rolled into a cylinder, and that curvature does not change. General relativity takes the idea over whole. Spacetime is not a surface in some larger space, and there is no outside from which to see it curve; its curvature must be the kind Gauss found, read from within, from the lengths and times that clocks and rods measure.

This interlude builds that mathematics. It treats the metric as a symmetric bilinear form ({{ref:sec:metric}}), derives the equation of a geodesic and the Christoffel symbols from the variational principle {{ref:ch:27}} used for the Schwarzschild orbit ({{ref:sec:christoffel}}), and steps a geodesic on a computer ({{ref:sec:stepped}}). It then defines curvature as what a vector suffers when it is carried round a small loop, the Riemann tensor ({{ref:sec:riemann}}), and returns to Gauss's measure and to his triangle ({{ref:sec:gauss}}). It proves his theorem for every surface ({{ref:sec:egregium}}), finds the symmetries of the Riemann tensor that Christoffel listed in 1869 and contracts it to the Ricci tensor ({{ref:sec:symmetries}}), derives the Bianchi identity and the Einstein tensor whose divergence it makes zero ({{ref:sec:bianchi}}), reads the Newtonian tide as a component of the curvature ({{ref:sec:tides}}), and ends with Riemann's lecture in its own words ({{ref:sec:riemann-lecture}}).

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

The metrics of physics are not all positive. The interval of special relativity, ds² = −c² dt² + dx² + dy² + dz² ({{ref:part:VI}}), takes negative values for steps that a clock can make, positive ones for steps no signal can make, and zero on the path of light. A metric with one negative direction and the rest positive is called *Lorentzian*. Everything in this section holds for it except the formula for an angle, which needs positive lengths. The Schwarzschild metric of {{ref:eq:27/schwarzschild-metric}} is a Lorentzian metric with components $g_{tt} = −(1 − r_s/r) c²$, $g_{rr} = 1/(1 − r_s/r)$ and $g_{φφ} = r²$, and none off the diagonal.

The inverse metric $g^{ij}$ is the inverse matrix, $g^{ij} g_{jk} = δ^i_k$. It exists wherever the matrix $g_{ij}$ is not singular, which for the Schwarzschild metric fails at r = $r_s$, where $g_{rr}$ is infinite and $g_{tt}$ is zero. Whether that failure belongs to spacetime or to the coordinates is a question curvature answers, and {{ref:sec:tides}} takes it up.

## Geodesics and the Christoffel symbols {#sec:christoffel}

The argument of {{ref:sec:27/geodesic}} found the path of a falling body by making the proper time stationary, and {{ref:sec:27/conserved}} made the computation easier by varying the integral of ½ $g_{μν} ẋ^μ ẋ^ν$ in place of the proper time, a step taken there on credit. Both steps hold for every metric, and the general equation they give is the one this interlude needs.

Let a curve $x^i(λ)$ run between two fixed points, with the dot a derivative in the parameter λ, and let

Λ(x, ẋ) = ½ g_ij(x) ẋ^i ẋ^j.  {#eq:lambda}

The Euler–Lagrange equation of {{ref:sec:27/geodesic}}, d/dλ (∂Λ/∂ẋ^k) = ∂Λ/∂x^k, is the condition that the integral of Λ be stationary. Since $g_{ij}$ is symmetric, ∂Λ/∂ẋ^k = $g_{kj} ẋ^j$; its derivative along the curve is $g_{kj} ẍ^j + ∂_l g_{kj} ẋ^l ẋ^j$, with $∂_l$ the derivative in $x^l$; and ∂Λ/∂x^k = ½ $∂_k g_{ij} ẋ^i ẋ^j$. The middle term is summed against the symmetric product $ẋ^l ẋ^j$, so only its part symmetric in l and j counts, and it may be written ½ ($∂_i g_{kj} + ∂_j g_{ki}$) $ẋ^i ẋ^j$. The equation becomes

g_kj ẍ^j + Γ_kij ẋ^i ẋ^j = 0,  Γ_kij = ½ (∂_i g_kj + ∂_j g_ki − ∂_k g_ij).  {#eq:christoffel-low}

Multiplying by the inverse metric $g^{mk}$ and summing over k frees the second derivative:

d²x^m/dλ² + Γ^m_ij (dx^i/dλ)(dx^j/dλ) = 0,  Γ^m_ij = ½ g^mk (∂_i g_kj + ∂_j g_ki − ∂_k g_ij).  {#eq:geodesic}

This is the {{define:geodesic equation}}, and the $Γ^m_{ij}$ are the {{define:Christoffel symbols}}, named for E. B. Christoffel.{{index:Christoffel symbols}} They are symmetric in their two lower indices, and they are made of the metric's first derivatives alone. In Cartesian coordinates on a plane every $g_{ij}$ is constant, every symbol is zero, and {{ref:eq:geodesic}} says that $ẍ^m$ = 0: a straight line, run at a steady rate.

Two facts justify the replacement of the proper time by Λ. First, Λ is constant along every solution of {{ref:eq:geodesic}}. Λ does not depend on λ explicitly, and for any such integrand the quantity $ẋ^k$ ∂Λ/∂ẋ^k − Λ is conserved: its derivative is $ẍ^k$ ∂Λ/∂ẋ^k + $ẋ^k$ d/dλ(∂Λ/∂ẋ^k) − ∂Λ/∂x^k $ẋ^k$ − ∂Λ/∂ẋ^k $ẍ^k$, which is $ẋ^k$ times the Euler–Lagrange bracket and so zero. Since Λ is quadratic in ẋ, $ẋ^k$ ∂Λ/∂ẋ^k = 2Λ, and the conserved quantity is Λ itself. Along a geodesic of {{ref:eq:geodesic}} the parameter λ therefore advances in proportion to the length, or to the proper time. Second, the length's own integrand, ℓ = √(2Λ) (or √(−2Λ) for a clock's world line), has the Euler–Lagrange equation d/dλ((1/ℓ) ∂Λ/∂ẋ^k) = (1/ℓ) ∂Λ/∂x^k, which for a curve along which ℓ is constant is the equation for Λ divided by ℓ. A curve parametrised in proportion to its length makes the length stationary exactly when it makes the integral of Λ stationary. Λ drops the square root and loses nothing.

On the sphere {{ref:eq:sphere}} of unit radius, $g_{θθ} = 1$ and $g_{φφ} = sin²θ$, and the only derivative that is not zero is $∂_θ g_{φφ}$ = 2 sin θ cos θ. {{ref:eq:geodesic}} gives two symbols, and the one obtained by exchanging the lower indices of the second:

Γ^θ_φφ = −sin θ cos θ,  Γ^φ_θφ = Γ^φ_φθ = cos θ/sin θ.  {#eq:sphere-symbols}

The geodesic equations are θ̈ − sin θ cos θ φ̇² = 0 and φ̈ + 2 (cos θ/sin θ) θ̇ φ̇ = 0. The equator, θ = π/2 with φ̇ constant, satisfies both, since cos θ = 0 there; and every great circle is the equator of some choice of pole, so the great circles are the geodesics of the sphere, the routes of shortest flight.

On the Schwarzschild metric the time equation of {{ref:eq:geodesic}} reads ẗ + 2 $Γ^t_{tr}$ ṫ ṙ = 0, with $Γ^t_{tr}$ = ½ $g^{tt} ∂_r g_{tt}$ = $r_s/(2r²(1 − r_s/r))$. Then d/dτ[(1 − $r_s$/r) ṫ] = (1 − $r_s$/r) ẗ + ($r_s$/r²) ṙ ṫ, which is (1 − $r_s$/r) times the left side of the equation and so zero: the quantity (1 − $r_s$/r) ṫ is conserved. It is the energy E/c² of {{ref:eq:27/constants}}, found there from the absence of t in Λ. The two routes agree, as they must, since {{ref:eq:geodesic}} is the Euler–Lagrange equation of the same Λ.

## A geodesic in steps {#sec:stepped}

The geodesic equation {{num:eq:geodesic}} describes a smooth curve, and a computer holds a list of points. Two passages from the discrete to the continuous meet in solving it. The derivatives of the metric in the Christoffel symbols are limits of differences; and the curve is the limit of the points a stepping rule produces as its step shrinks. Each passage has its own error, and the curve is reached only in the joint limit.

The first passage is the central difference of {{ref:ch:IE}}: for a smooth function f, f(x + δ) − f(x − δ) = 2δ f′(x) + (δ³/3) f‴(x) + O(δ⁵), so the difference divided by 2δ errs by δ² f‴/6. With δ = 10⁻⁵ on the unit sphere at θ = 1, the differenced symbols are $Γ^θ_{φφ}$ = {{eval:intf.number(intf.sphere_symbols_check()[0], 13)}} against −sin θ cos θ = {{eval:intf.number(intf.sphere_symbols_check()[1], 13)}}, and $Γ^φ_{θφ}$ = {{eval:intf.number(intf.sphere_symbols_check()[2], 13)}} against cot θ = {{eval:intf.number(intf.sphere_symbols_check()[3], 13)}}. The gaps, of order 10⁻¹¹, are what the two errors predict: the truncation δ² f‴/6, about 10⁻¹¹ here, and the rounding of binary64, about 10⁻¹⁶ in each value of the metric, divided by 2δ, of the same order.

The second passage is the stepping rule. The geodesic equation is of second order, and writing the velocity $v^m = ẋ^m$ as a variable of its own makes it a first-order system for the 2n numbers (x, v), which the classical Runge–Kutta method of {{ref:sec:B/explicit}} advances step by step, with a global error that falls as the fourth power of the step. On the unit sphere a geodesic leaves the equator at φ = 0 at 45 degrees to it, at unit speed, so that after the parameter 2π it has run once round its great circle and is back where it began. Stepped with the symbols differenced at δ = 10⁻⁵, the arc between its end and its start is

| Steps | Closing arc (radians) |
| --- | --- |
| 16 | {{eval:intf.sci(intf.closure_table()[0][1], 3)}} |
| 32 | {{eval:intf.sci(intf.closure_table()[1][1], 3)}} |
| 64 | {{eval:intf.sci(intf.closure_table()[2][1], 3)}} |
| 128 | {{eval:intf.sci(intf.closure_table()[3][1], 3)}} |

Each halving of the step divides the gap by {{eval:intf.number(intf.closure_table()[0][1] / intf.closure_table()[1][1], 1)}}, {{eval:intf.number(intf.closure_table()[1][1] / intf.closure_table()[2][1], 1)}} and {{eval:intf.number(intf.closure_table()[2][1] / intf.closure_table()[3][1], 1)}}, approaching the 2⁴ = 16 of a fourth-order method as the step shrinks and the leading term of the error takes over. The great circle is the continuous object; the closing arc measures how far 2π/N steps of the rule fall short of it, and it can be made as small as the rounding allows.

The discrete curve is not the true one in any physical sense: a falling body does not move in steps. The steps are a method, and the error of the method is controlled by the rule's order and checked by halving the step. The derivative, on the other hand, stands in for something no instrument measures directly; a metric known only at surveyed points, as Gauss's was, gives its symbols only through differences, with the truncation and the rounding this section has shown.

::: sim
The Schwarzschild orbits of {{ref:ch:27}} are geodesics of {{ref:eq:27/schwarzschild-metric}}, but `physics/relativity/general/orbit.py` does not step {{ref:eq:geodesic}} in its four components. It first uses the two conserved quantities, E and L of {{ref:eq:27/constants}}, which remove t and φ as unknowns, and steps the single equation {{num:eq:27/orbit}} for u = 1/r against φ, with `rk4_step`, the same method of order four (A15b.1, A15b.4). The preset [Mercury's perihelion](preset:MERCURY_PERIHELION) runs 415 revolutions at 4000 steps a revolution and reads the advance at each perihelion: {{eval:intf.number(ch26.century_run()[0], 4)}}″ a century, with a step-doubling estimate of its error, the gap to the run at 2000 steps divided by 2⁴ − 1, plus the Newtonian twin's floor, of {{eval:intf.sci(ch26.century_run()[1], 2)}}″. Reducing by the conserved quantities first is what lets an orbit be stepped for a century: the constants are kept exactly by construction, where a stepped four-component geodesic would let them drift with the rule's error.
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

with the inner step a hundredth of δ, but not below 10⁻⁷. Down to δ = 10⁻³ the gap falls a hundredfold for each tenfold step, the δ² of a central difference. Below it the gap grows again: each difference divides the rounding of its inputs by its step, and two nested differences divide it by both, so that with steps of 10⁻⁴ and 10⁻⁶ the rounding of numbers near 1, about 10⁻¹⁶, is magnified to about 10⁻⁷, and with steps of 10⁻⁵ and 10⁻⁷ to about 10⁻⁵. The best step balances the truncation, which shrinks with δ, against the rounding, which grows as δ shrinks, the trade a difference quotient makes for a single derivative, here made sharper by the second one. A curvature is the hardest quantity of the three to compute from a metric known only as numbers, and the reason is that it is a second derivative.

## Gauss's measure {#sec:gauss}

Gauss did not define his curvature through transport. He mapped each point of a surface to the point of a unit sphere where the surface's outward normal points, and to each part of the surface he assigned "a *total* or *integral curvature*, which is represented by the area of the figure on the sphere corresponding to it"; the curvature at a point, his "measure of curvature", is "the ratio of the infinitely small areas which correspond to one another on the curved surface and on the sphere".[@gauss1902general, Art. 6, pp. 9–10] In the abstract he published in the same year he expressed the measure through the surface's two extreme curvatures, as "a fraction whose numerator is unity and whose denominator is the product of the extreme radii of curvature".[@gauss1902general, Gauss's abstract, p. 47] For a sphere of radius R both radii are R, and the measure is 1/R², the K of {{ref:eq:gaussian-curvature}}.

That definition uses the surface's normal, a direction out of the surface into space. Gauss then found the measure again from E, F and G and their derivatives alone, and drew the consequence:

> If a curved surface is developed upon any other surface whatever, the measure of curvature in each point remains unchanged.[@gauss1902general, Art. 12, p. 20]

To develop one surface upon another is to bend it without stretching, so that corresponding lines keep their lengths and E, F and G are unchanged. The remarkable theorem, known by its Latin name as the *theorema egregium*, is that the extrinsic measure equals an intrinsic one. A sheet of paper rolled into a cylinder has one radius of curvature R and the other infinite, so its measure is zero, the plane's; a sheet cannot be wrapped onto a sphere without stretching, since the sphere's measure is not zero. The proof that Gauss's measure equals the K of {{ref:eq:gaussian-curvature}} on every surface takes the normal's derivatives and comes in {{ref:sec:egregium}}; for the sphere the two have been computed here and agree.

Gauss's Article 20 joins the measure to the survey:

> The excess over 180° of the sum of the angles of a triangle formed by shortest lines on a concavo-concave curved surface … is measured by the area of the part of the sphere which corresponds, through the directions of the normals, to that triangle, if the whole surface of the sphere is set equal to 720 degrees.[@gauss1902general, Art. 20, p. 30]

The area on the unit sphere is the integral curvature, the integral of K over the triangle; with the whole sphere's 4π set to 720 degrees, the area in steradians is the excess in radians. For a triangle small against the radii of curvature the excess is the triangle's area times K. The surveyor reads the curvature from three angles. Gauss's own numbers can be checked this way. The Earth's surface is near an ellipsoid of equatorial radius a and flattening f, whose curvature runs from (1 − e²)/a² at the poles to 1/(a²(1 − e²)) at the equator, with e² = f(2 − f); with the IERS values of a and f[@petit2010iers, Table 1.1] this is {{eval:intf.sci(intf.earth_curvature_range()[0] * 1e6, 4)}} to {{eval:intf.sci(intf.earth_curvature_range()[1] * 1e6, 4)}} per square metre. The triangle's sides are known to about half a kilometre, the last digit printed, a width estimated here, since the source prints none; within it Heron's formula puts the plane area between {{eval:intf.number(intf.triangle_area_range()[0], 0)}} and {{eval:intf.number(intf.triangle_area_range()[1], 0)}} km². The triangle on the surface differs from the plane one of the same sides by a relative amount of the order of K(a² + b² + c²), here {{eval:intf.sci(intf.plane_to_geodesic_allowance(), 1)}}, an estimate of the omitted term that the range allows for. The excess predicted from the sides then lies between {{eval:intf.number(intf.triangle_excess_range()[0], 2)}}″ and {{eval:intf.number(intf.triangle_excess_range()[1], 2)}}″, and Gauss's measured 14.85348″ lies inside. From the printed sides and the middle of the curvature's range the prediction is {{eval:intf.number(intf.triangle_excess_mid(), 2)}}″. The agreement, to {{eval:intf.sci(abs(intf.triangle_excess_mid() / intf.GAUSS_EXCESS_ARCSEC - 1), 1)}} of the whole, is far closer than the range allows, and so partly chance; the range, set by the sides' last digit, is the honest statement.

Gauss's Article 28 also printed what the survey needed: the reduction to be applied to each angle so that the triangle could be computed as a plane one with the same sides. They are −4″.95113 at the Hohehagen, −4″.95104 at the Brocken and −4″.95131 at the Inselberg,[@gauss1902general, Art. 28, p. 43] which sum to {{eval:intf.number(intf.reductions_sum(), 5)}}″, the whole excess, each near a third of it. On a sphere the three would be equal, by the theorem Gauss credits to Legendre;[@gauss1902general, Art. 27, p. 42] on the Earth's surface they differ by at most {{eval:intf.number(intf.reductions_spread(), 5)}}″, and Gauss judged that "even in the greatest triangles on the earth's surface, whose angles it is possible to measure, the difference can always be regarded as insensible".[@gauss1902general, Art. 28, p. 43] The curvature of the Earth was within reach of his theodolites; its variation across one triangle was not.

## The remarkable theorem {#sec:egregium}

Gauss's two descriptions of his measure, the area swept by the normals and the reciprocal product of the extreme radii, both use the normal, and both are the same number. Let the surface be the vector r(x¹, x²) in space, with $r_i$ = $∂_i r$ its two tangent vectors and n its unit normal. The squared length of a step is |$r_i dx^i$|², so the metric is

g_ij = r_i · r_j,  {#eq:first-form}

which is {{ref:eq:gauss-element}} in this notation. A second derivative $r_{ij} = ∂_i ∂_j r$ is a vector in space, and it splits into a part along the surface and a part along the normal:

r_ij = Γ^k_ij r_k + h_ij n.  {#eq:gauss-formula}

The normal parts $h_{ij} = r_{ij} · n$, symmetric in i and j, are the coefficients of the surface's second fundamental form, often written L, M and N. The tangential coefficients are the Christoffel symbols of {{ref:sec:christoffel}}. Differentiating {{ref:eq:first-form}} gives $∂_i g_{jl} = r_{ij} · r_l + r_j · r_{il}$. Writing [ij, l] for $r_{ij} · r_l$, which is symmetric in i and j, the combination of three such derivatives

∂_i g_jl + ∂_j g_il − ∂_l g_ij = [ij, l] + [il, j] + [ji, l] + [jl, i] − [li, j] − [lj, i] = 2 [ij, l],

so $r_{ij} · r_l$ is the $Γ_{lij}$ of {{ref:eq:christoffel-low}}, and the dot product of {{ref:eq:gauss-formula}} with $r_l$ says that $g_{lk} Γ^k_{ij} = Γ_{lij}$. The symbols that {{ref:sec:christoffel}} built from the metric alone are the part of a second derivative that stays in the surface.

The normal turns as it moves. Since n · n = 1, its derivative $∂_i n$ is perpendicular to n and lies in the surface; since n · $r_l$ = 0, differentiating gives $∂_i n · r_l = −n · r_{il} = −h_{il}$. With $h_i^k = g^{kl} h_{il}$,

∂_i n = −h_i^k r_k.  {#eq:weingarten}

Gauss's map sends the small parallelogram with sides $r_1 dx^1$ and $r_2 dx^2$ to the one on the unit sphere with sides $∂_1 n  dx^1$ and $∂_2 n  dx^2$, and by {{ref:eq:weingarten}} the cross product $∂_1 n × ∂_2 n$ is det($h_i^k$) times $r_1 × r_2$. The ratio of the two areas, his measure of Art. 6, is therefore

K = det(h_i^k) = (h_11 h_22 − h_12²)/(g_11 g_22 − g_12²).  {#eq:extrinsic-k}

The form of his abstract is the same number. A plane through the normal in the direction v cuts the surface in a curve whose curvature is h(v, v)/g(v, v), the ratio of the two quadratic forms; its extreme values κ₁ and κ₂, the reciprocals of the extreme radii, are the roots of det(h − κg) = 0, and the product of the roots of that quadratic is det h/det g.

The proof that K depends on the metric alone uses one fact: partial derivatives commute, so $∂_k r_{ij} = ∂_j r_{ik}$. Differentiating {{ref:eq:gauss-formula}} and using it again, with {{ref:eq:weingarten}} for the derivative of n,

∂_k r_ij = (∂_k Γ^l_ij) r_l + Γ^m_ij (Γ^l_mk r_l + h_mk n) + (∂_k h_ij) n − h_ij h_k^l r_l.

The tangential part of $∂_k r_{ij} − ∂_j r_{ik}$ is zero, and its coefficient of $r_l$ gives

∂_k Γ^l_ij − ∂_j Γ^l_ik + Γ^l_km Γ^m_ij − Γ^l_jm Γ^m_ik = h_ij h_k^l − h_ik h_j^l.

The left side is $R^l_{ikj}$ of {{ref:eq:riemann}}, with the indices renamed and the symbols' lower indices exchanged where they are symmetric. Lowering l with the metric,

R_likj = h_ij h_kl − h_ik h_jl,  {#eq:gauss-equation}

and the choice l = 1, i = 2, k = 1, j = 2 gives $R_{1212} = h_{22} h_{11} − h_{21} h_{12}$ = det h. Dividing by det g, {{ref:eq:extrinsic-k}} becomes

K = R_1212 / det g.  {#eq:egregium}

The right side is made of the metric and its first two derivatives. A bending that keeps every length keeps the metric, so it keeps K: that is Gauss's theorem of Art. 12, now proved for every surface, and {{ref:eq:gaussian-curvature}}, which the sphere satisfied in {{ref:sec:riemann}}, is the general rule. The normal part of the same identity gives two further equations, Codazzi's, which tie the derivatives of h to the symbols; the theorem does not need them.

The two routes can be compared on a surface where nothing is symmetric. The graph z = sin x sin y has $h_x$ = cos x sin y and $h_y$ = sin x cos y, its metric E = 1 + $h_x²$, F = $h_x h_y$, G = 1 + $h_y²$, and from {{ref:eq:extrinsic-k}} the closed form K = ($h_{xx} h_{yy} − h_{xy}²$)/(1 + $h_x²$ + $h_y²$)². Computing K a second time from Gauss's normals, differenced at a step of 10⁻⁵, and a third time from the metric alone by {{ref:eq:egregium}}, with the symbols differenced at 10⁻⁵ and the curvature at 10⁻³:

| Point (x, y) | From the metric | From the normals | Closed form |
| --- | --- | --- | --- |
| (0.5, 0.5) | {{eval:intf.number(intf.egregium_table()[0][1], 9)}} | {{eval:intf.number(intf.egregium_table()[0][2], 9)}} | {{eval:intf.number(intf.egregium_table()[0][3], 9)}} |
| (1.2, 0.4) | {{eval:intf.number(intf.egregium_table()[1][1], 9)}} | {{eval:intf.number(intf.egregium_table()[1][2], 9)}} | {{eval:intf.number(intf.egregium_table()[1][3], 9)}} |
| (0.3, 1.4) | {{eval:intf.number(intf.egregium_table()[2][1], 9)}} | {{eval:intf.number(intf.egregium_table()[2][2], 9)}} | {{eval:intf.number(intf.egregium_table()[2][3], 9)}} |
| (1.0, 1.0) | {{eval:intf.number(intf.egregium_table()[3][1], 9)}} | {{eval:intf.number(intf.egregium_table()[3][2], 9)}} | {{eval:intf.number(intf.egregium_table()[3][3], 9)}} |

The largest gap to the closed form is {{eval:intf.sci(intf.egregium_worst_gap(), 2)}}, and it belongs to the metric's route, which takes a difference of differences. The passage from the numbers to the derivative assumes a metric smooth enough for the expansions of {{ref:sec:stepped}}, three times differentiable; its criterion is a step small against the length over which the metric changes, here about a radian; and its error is the truncation of order δ² plus the rounding magnified by both steps, the balance {{ref:sec:differences}} found on the sphere at the same steps. The curvature along the diagonal ({{ref:fig:egregium}}) changes sign where the surface passes from a dome to a saddle.

::: figure egregium
{{svg:intf.egregium_figure}}
The Gaussian curvature of the surface z = sin x sin y along the diagonal x = y: the closed form from the surface's normals, {{ref:eq:extrinsic-k}}, as the line, and the curvature computed from the metric E, F, G alone by {{ref:eq:egregium}}, with every derivative a central difference, as the dots. The dots lie on the line to within {{eval:intf.sci(intf.egregium_worst_gap(), 1)}}; the curvature is positive on the domes near the corners and negative on the saddle between them.
:::

## The symmetries of the curvature {#sec:symmetries}

The Riemann tensor of {{ref:eq:riemann}} has $n^4$ components, 16 on a surface and 256 in spacetime, and most are tied to others. Four relations do it, and each has a short proof. Indices are lowered with the metric, $R_{mjkl} = g_{mi} R^i_{jkl}$.

The first is the antisymmetry in the last two indices, already read off {{ref:eq:riemann}}. The second, antisymmetry in the first two, comes from the fact that parallel transport keeps the metric. Round the small loop of {{ref:eq:loop}}, V returns as V + δV with $δV^m$ = −ε² $R^m_{jkl} V^j a^k b^l$, and W likewise. Since g(V, W) is unchanged round the loop, g(δV, W) + g(V, δW) = 0 to order ε², which is

−ε² (R_mjkl + R_jmkl) W^m V^j a^k b^l = 0

for every V, W, a and b, and so $R_{mjkl} = −R_{jmkl}$. A small loop turns vectors as a rotation does, without changing their lengths, and the antisymmetry is the algebraic form of a rotation.

The third is the cyclic identity, $R^m_{jkl} + R^m_{klj} + R^m_{ljk}$ = 0. Writing out {{ref:eq:riemann}} three times with j, k, l in cyclic order, the six derivative terms are ∂_kΓ^m_lj − ∂_lΓ^m_kj + ∂_lΓ^m_jk − ∂_jΓ^m_lk + ∂_jΓ^m_kl − ∂_kΓ^m_jl, which cancel in pairs because the symbols are symmetric in their lower indices; the six products cancel in pairs for the same reason.

The fourth is the symmetry between the pairs, $R_{mjkl} = R_{klmj}$. Write C(a; bcd) for the cyclic sum $R_{abcd} + R_{acdb} + R_{adbc}$, which is zero. Using the two antisymmetries to bring each term to a standard order of its pairs, the twelve terms of

C(a; bcd) − C(b; cda) − C(c; dab) + C(d; abc) = 2 (R_abcd − R_cdab)

cancel in pairs except four, which are $R_{abcd}$ twice and $−R_{cdab}$ twice; the left side is zero, so the pairs may be exchanged.

These relations fix the count. An antisymmetric pair of indices takes m = n(n − 1)/2 values; a quantity symmetric in two such pairs has m(m + 1)/2 components; and the cyclic identity says something new only when its four indices are all different, once for each set of four, n(n − 1)(n − 2)(n − 3)/24 times. The difference is

m(m + 1)/2 − n(n − 1)(n − 2)(n − 3)/24 = n²(n² − 1)/12,  {#eq:riemann-count}

one component on a surface, six in three dimensions, twenty in spacetime. On a surface the one is $R_{1212}$, and the tensor is

R_mjkl = K (g_mk g_jl − g_ml g_jk),  {#eq:surface-riemann}

which has all four symmetries and the right value of $R_{1212}$, K det g. The relations hold for the differences as well, with the error of the differences. On a three-dimensional metric with no symmetry at all, $g_{11}$ = 1 + 0.3 sin y, $g_{12}$ = 0.1 xz, $g_{13}$ = 0, $g_{22}$ = 1 + 0.2 x², $g_{23}$ = 0.1 sin y, $g_{33}$ = 1 + 0.1 z² + 0.2 xy, at the point (0.5, 0.4, 0.3), the two antisymmetries and the exchange of pairs hold to {{eval:intf.sci(intf.riemann_symmetries()[1], 2)}} against components as large as {{eval:intf.number(intf.riemann_symmetries()[3], 3)}}, the truncation of the outer difference; the cyclic identity holds to {{eval:intf.sci(max(intf.riemann_symmetries()[2], 1e-17), 1)}}, the rounding alone, since the differenced symbols are symmetric exactly and the cancellation above is term by term.

E. B. Christoffel, then at Zürich, posed the question these identities answer in a paper of 1869 in Crelle's journal: given two quadratic differential forms F and F′,

> so kann man sich die Frage vorlegen, welche Bedingungen erforderlich sind, damit der eine in den andern transformirt werden könne[@christoffel1869transformation, § 1, p. 46]

that is, one may ask what conditions are needed for the one to be transformed into the other, two metrics written in different coordinates being the same metric. The conditions he found are the integrability conditions of the transformation, and he wrote their coefficients with a four-index symbol, "Diesen Ausdruck bezeichne ich von hier ab durch (gkhi)", this expression I denote from here on by (gkhi).[@christoffel1869transformation, p. 54] He then listed its properties as four formulae, numbered (16.):

> (gkih) = −(gkhi), (kghi) = −(gkhi), (higk) = (gkhi), (gkhi) + (ghik) + (gikh) = 0.[@christoffel1869transformation, (16.), pp. 54–55]

Term by term these are the four relations above, with his (gkhi) in the place of $R_{gkhi}$: the two antisymmetries, the exchange of the pairs, and the cyclic sum over the last three indices with the first held fixed. The overall sign and the order of indices in his defining formula decide whether his symbol is $R_{gkhi}$ or its negative, and the four relations are the same either way. He counted the independent symbols as above, pairs of different numbers, m(m + 1)/2 of them over pairs of pairs, less one for each group of four different numbers;[@christoffel1869transformation, p. 55] {{ref:eq:riemann-count}} is the result.

Two contractions of the tensor carry less information and are what the field equations of gravitation use. The {{define:Ricci tensor}} and the {{define:scalar curvature}} are

R_jl = R^k_jkl,  R = g^jl R_jl.  {#eq:ricci}

The Ricci tensor is symmetric: $R_{jl} = g^{km} R_{mjkl}$, and exchanging the pairs gives $g^{km} R_{klmj}$, which is $R_{lj}$.{{index:Ricci tensor}} On a surface {{ref:eq:surface-riemann}} gives $R_{jl}$ = K($2g_{jl}$ − $g_{jl}$) = K $g_{jl}$ and R = 2K; the unit sphere's scalar curvature, from differences, is {{eval:intf.number(intf.sphere_ricci_scalar(), 7)}}.

## The Bianchi identity {#sec:bianchi}

The derivative of a vector field must be taken in a way that does not depend on the coordinates, and {{ref:eq:transport}} supplies it. The {{define:covariant derivative}} of a vector field is

∇_k V^m = ∂_k V^m + Γ^m_kj V^j,  {#eq:covariant}

so that a field is parallel along a curve when $ẋ^k ∇_k V^m$ = 0. For a field with lower indices the sign is reversed, $∇_k ω_j = ∂_k ω_j − Γ^n_{kj} ω_n$, so that the number $ω_j V^j$ obeys the product rule; a tensor with several indices takes one term in Γ for each. The computation of {{ref:sec:riemann}} that showed transport keeps g(V, W) is, written this way, the statement $∇_k g_{ij}$ = 0: the metric passes through every covariant derivative, and indices may be raised and lowered on either side of one.

The symbols themselves are not a tensor, and their law of change is what makes {{ref:eq:covariant}} one. A geodesic is the same curve in any coordinates, since it makes a length stationary. In new coordinates x′, with $ẋ′^a = (∂x′^a/∂x^m) ẋ^m$, a second derivative along the curve gives

ẍ′^a = (∂x′^a/∂x^m) ẍ^m + (∂²x′^a/∂x^i ∂x^j) ẋ^i ẋ^j = −[(∂x′^a/∂x^m) Γ^m_ij − ∂²x′^a/∂x^i ∂x^j] ẋ^i ẋ^j.

Choose, at a point P, the coordinates x′^a = $x^a − x_P^a$ + ½ $Γ^a_{ij}(P) (x − x_P)^i (x − x_P)^j$. At P the matrix of first derivatives is the identity and the second derivatives are $Γ^a_{ij}(P)$, so the bracket vanishes and every geodesic through P has ẍ′ = 0 there. Then $Γ′^a_{bc} ẋ′^b ẋ′^c$ = 0 for every direction ẋ′, and a symmetric form that vanishes on every vector is zero by the polarisation identity {{ref:eq:polarisation}}: the symbols in the new coordinates vanish at P. Coordinates of this kind are called normal at P. Their existence is the local flatness that the equivalence principle of {{ref:ch:26}} asserts for a falling box: at a point, though not throughout a region, the effects of the connection can be removed by a choice of frame. The curvature, a second derivative, cannot be removed: the change round a loop, {{ref:eq:loop}}, is a vector built linearly from the vectors V, a and b, so R transforms with one factor of the matrix of derivatives for each index, as a tensor does, and its value at P in normal coordinates is its value in every frame.

An identity between tensors that holds at P in one set of coordinates holds in all. At P in normal coordinates every Γ vanishes, so a covariant derivative of R there is an ordinary derivative, and the products of symbols in {{ref:eq:riemann}} contribute nothing to it, being products of two quantities that vanish at P:

∇_n R^m_jkl = ∂_n ∂_k Γ^m_lj − ∂_n ∂_l Γ^m_kj  at P.

Summing over the three cyclic orders of n, k and l, the six terms cancel in pairs because partial derivatives commute. The result,

∇_n R^m_jkl + ∇_k R^m_jln + ∇_l R^m_jnk = 0,  {#eq:bianchi}

holds at P in every frame, and P was any point. It is the {{define:Bianchi identity}}, named for Luigi Bianchi.{{index:Bianchi identity}}

Contracting m with k turns two of its terms into derivatives of the Ricci tensor, since $R^k_{jkl} = R_{jl}$ and $R^k_{jnk} = −R_{jn}$:

∇_n R_jl + ∇_k R^k_jln − ∇_l R_jn = 0.

Multiplying by $g^{jl}$, which passes through ∇, the first term becomes $∇_n R$ and the third $∇_l R^l_n$. The middle term is $g^{jl} g^{kp} ∇_k R_{pjln}$; the antisymmetry in the first pair turns it into $−g^{kp} ∇_k R^l_{pln}$, which is −$∇_k R^k_n$. The identity becomes $∇_n R$ − $2∇_k R^k_n$ = 0, or

∇_k G^k_n = 0,  G_kn = R_kn − ½ g_kn R.  {#eq:einstein-tensor}

The {{define:Einstein tensor}} G is symmetric, built from the metric and its first two derivatives, and its divergence vanishes identically, for every metric, as a theorem of geometry.{{index:Einstein tensor}} On a surface it is zero, since $R_{kn}$ = K $g_{kn}$ and R = 2K. In spacetime it is not, and it is the curvature that a law of gravitation can set equal to a source. The energy and momentum of matter, assembled into a symmetric tensor, have a divergence that vanishes as the statement of their conservation; a law that equates a curvature to them must use a curvature whose divergence vanishes whatever the metric, or the law would contradict that conservation. The Ricci tensor alone fails: its divergence is $½∇_n R$, which is not zero in general. The law itself, with its constant fixed by the Newtonian tide of {{ref:sec:tides}}, is taken up where the expansion of the universe needs it.

The identity is a statement about third derivatives of the metric, and from a metric given as numbers they come as three nested differences: the symbols at an inner step, the curvature at an outer step δ, and the divergence at δ again. On the three-dimensional metric of {{ref:sec:symmetries}}, the largest component of each divergence is

| Step δ | $∇_k G^k_n$ | $∇_k R^k_n$ |
| --- | --- | --- |
| 10⁻¹ | {{eval:intf.sci(intf.bianchi_table()[0][1], 2)}} | {{eval:intf.number(intf.bianchi_table()[0][2], 5)}} |
| 3 × 10⁻² | {{eval:intf.sci(intf.bianchi_table()[1][1], 2)}} | {{eval:intf.number(intf.bianchi_table()[1][2], 5)}} |
| 10⁻² | {{eval:intf.sci(intf.bianchi_table()[2][1], 2)}} | {{eval:intf.number(intf.bianchi_table()[2][2], 5)}} |
| 3 × 10⁻³ | {{eval:intf.sci(intf.bianchi_table()[3][1], 2)}} | {{eval:intf.number(intf.bianchi_table()[3][2], 5)}} |
| 10⁻³ | {{eval:intf.sci(intf.bianchi_table()[4][1], 2)}} | {{eval:intf.number(intf.bianchi_table()[4][2], 5)}} |

with single terms of the divergence as large as {{eval:intf.number(intf.bianchi_table()[2][3], 4)}} ({{ref:fig:bianchi}}). The Einstein tensor's divergence falls with δ², nine- to elevenfold for each threefold step in δ, the δ² truncation of central differences, until at δ = 10⁻³ the rounding takes over: three nested differences divide the 10⁻¹⁶ of the metric's rounding by about 10⁻³ × 10⁻³ × 10⁻⁵, which allows errors up to 10⁻⁵. The Ricci tensor's divergence stays near {{eval:intf.number(intf.bianchi_table()[2][2], 3)}} at every step: it is not an artefact of the differences but half the gradient of R, a real quantity, and the contrast with G is the identity made visible.

::: figure bianchi
{{svg:intf.bianchi_figure}}
The largest component of the divergence of the Einstein tensor (blue) and of the Ricci tensor (red) on a three-dimensional metric with no symmetry, every derivative a central difference of step δ (the Christoffel symbols at δ/100). The first is zero by {{ref:eq:einstein-tensor}} and falls as δ² until rounding stops it near δ = 10⁻³; the second is half the gradient of the scalar curvature and does not fall.
:::

## Tides as curvature {#sec:tides}

Two bodies falling side by side follow neighbouring geodesics, and curvature is what makes neighbouring geodesics part or close. Let x(λ, s) be a family of geodesics, one for each s, with u = ∂x/∂λ the velocity along each and ξ = ∂x/∂s the separation of neighbours. Write D/dλ and D/ds for the covariant derivatives along the two directions, (DV/dλ)$^m$ = $∂_λ V^m$ + $Γ^m_{kj} u^k V^j$. Since $∂_λ ∂_s x$ = $∂_s ∂_λ x$ and the symbols are symmetric, Dξ/dλ = Du/ds. Applying the two derivatives to a field V in the two orders and subtracting, the terms in the derivatives of V cancel, a term in $∂_s u$ − $∂_λ ξ$ vanishes, and what is left is

(D/dλ D/ds − D/ds D/dλ) V^m = R^m_jkl V^j u^k ξ^l,

with the bracket of derivatives and products of symbols that defines R in {{ref:eq:riemann}}: this is {{ref:eq:loop}} for a loop whose sides are u dλ and ξ ds. With V = u, Du/dλ = 0 on a geodesic, and

D²ξ^m/dλ² = R^m_jkl u^j u^k ξ^l.  {#eq:deviation}

This is the equation of {{define:geodesic deviation}}. On a surface, with {{ref:eq:surface-riemann}}, a unit speed and a separation across the motion, it reduces to ξ'' = −Kξ: on the unit sphere two meridians leaving the pole a small angle apart separate as sin s and meet again at the other pole, and on a saddle neighbouring geodesics part exponentially.

In spacetime the bodies are slow and the field weak. The metric of {{ref:eq:26/weak-metric}} has $g_{tt}$ = −(1 + 2Φ/c²)c², Φ the Newtonian potential. For a slow body the velocity is nearly (1, 0, 0, 0) in t, and {{ref:eq:geodesic}} is dominated by its $Γ^i_{tt}$ term, with $Γ^i_{tt}$ = −½ $g^{ii} ∂_i g_{tt}$ = $∂_i Φ$ to first order in Φ/c²:

d²x^i/dt² = −∂_i Φ,

Newton's law of motion in the Newtonian potential Φ. The terms dropped are of relative size Φ/c² and (v/c)². In the Schwarzschild metric $Γ^r_{tt}$ is exactly (GM/r²)(1 − $r_s$/r), so at the Earth's surface the first is $r_s$/R = {{eval:intf.sci(intf.earth_tide()[2], 3)}}.

The same approximation in {{ref:eq:deviation}} keeps from {{ref:eq:riemann}} only $R^i_{tjt}$ = $∂_j Γ^i_{tt}$ = $∂_i ∂_j Φ$, the time derivatives of a static field and the products of symbols being of higher order. With $R^i_{ttj} = −R^i_{tjt}$,

d²ξ^i/dt² = −(∂_i ∂_j Φ) ξ^j.  {#eq:newton-tide}

The right side is the difference of the pulls −∇Φ at two points ξ apart, to first order in ξ: the Newtonian tide. For Φ = −GM/r at distance D in the direction of the unit vector u, $∂_i ∂_j Φ$ = GM($δ_{ij}$ − $3u_i u_j$)/D³, and {{ref:eq:newton-tide}} is GM(3(ξ · u)u − ξ)/D³, the tidal acceleration of the Sun on the Earth–Moon pair in the chapter on universal gravitation, here the {{define:tidal tensor}} and a component of the Riemann tensor. Along u it stretches at 2GM/D³; across u it squeezes at GM/D³. At the Earth's mean radius 2GM/R³ is {{eval:intf.sci(intf.earth_tide()[0], 4)}} s⁻², and across the 22.5 m of Pound and Rebka's tower it parts two falling bodies at {{eval:intf.sci(intf.earth_tide()[1], 4)}} m/s², the 2gh/R of {{ref:ch:26}}. The trace of the tensor is ∇²Φ, which Poisson's equation sets to 4πGρ: in empty space the stretch along u and the two squeezes across it cancel, 2 − 1 − 1 = 0, and in matter the trace is the density. In the language of {{ref:eq:ricci}} the trace is $R_{tt}$; the vanishing of the Ricci tensor in empty space is the relativistic form of the tidal tensor's vanishing trace.

The Schwarzschild metric gives the tide without the weak-field approximation. With c = 1 and f = 1 − $r_s$/r, {{ref:eq:riemann}} gives $R^r_{trt}$ = ½ f f″ = −f $r_s$/r³ and $R^θ_{tθt}$ = f $r_s$/(2r³). For a body momentarily at rest, u = (1/√f, 0, 0, 0), and {{ref:eq:deviation}} gives the radial stretch −$R^r_{trt}$/f = $r_s$/r³ = 2GM/r³ and the squeeze across, −GM/r³: Newton's numbers at every r, for a body at rest. From differences at r = $4r_s$ the two components are {{eval:intf.number(intf.schwarzschild_tide()[0], 10)}} against {{eval:intf.number(intf.schwarzschild_tide()[1], 10)}}, and {{eval:intf.number(intf.schwarzschild_tide()[2], 10)}} against {{eval:intf.number(intf.schwarzschild_tide()[3], 10)}}, and the largest component of the Ricci tensor is {{eval:intf.sci(intf.schwarzschild_tide()[4], 1)}}, zero within the differences: the Schwarzschild metric is empty space. At r = $r_s$, where {{ref:sec:metric}} found $g_{rr}$ infinite, the tide a falling body feels is 2GM/$r_s³$, finite. The failure of the metric there belongs to the coordinates; the curvature, which no choice of coordinates removes, is ordinary.

{{ref:eq:newton-tide}} passes from two bodies to a field of separations, and the passage has an assumption, a criterion and an error. The assumption is that the separation ξ is small against the distance over which the pull changes, here r; the exact difference of two pulls along the line, GM/r² − GM/(r + ξ)², is the tide 2GMξ/r³ times (1 + ξ/2r)/(1 + ξ/r)², so the model error of the linear tide is

(1 + ξ/2r)/(1 + ξ/r)² − 1 = −(3ξ/2r + ξ²/r²)/(1 + ξ/r)²,  {#eq:tide-error}

whose first term, −(3/2)ξ/r, is the error's size for ξ ≪ r. At ξ/r = 10⁻² it is {{eval:intf.sci(intf.pair_table()[1][1], 3)}}; for the tower, ξ/r = 3.5 × 10⁻⁶, about 5 × 10⁻⁶. The two pulls computed separately and subtracted in binary64 follow {{ref:eq:tide-error}} down to ξ/r near 10⁻⁷ and then lose it, since their difference is smaller than the pulls by ξ/r and the subtraction keeps only the digits that differ: at ξ/r = 10⁻⁸ the subtracted error is {{eval:intf.sci(intf.pair_table()[4][2], 2)}} against the true {{eval:intf.sci(intf.pair_table()[4][1], 2)}} ({{ref:fig:tide}}). The tensor is the limit the difference approaches, and it is the better computation of the tide between close bodies: the second derivative of Φ, taken in closed form, carries no cancellation.

::: figure tide
{{svg:intf.tide_figure}}
The relative error of the linear tide 2GMξ/r³ against the separation ξ of two bodies at distance r: the exact difference of their pulls, {{ref:eq:tide-error}} (blue), its leading term (3/2)ξ/r (dashed), and the difference computed by subtracting two binary64 pulls (red), which follows the exact one until near ξ/r = 10⁻⁷ and is then lost in the rounding of the subtraction.
:::

## Riemann's lecture {#sec:riemann-lecture}

Bernhard Riemann's inaugural lecture at Göttingen, *Ueber die Hypothesen, welche der Geometrie zu Grunde liegen*, was printed by Richard Dedekind after Riemann's death, in the thirteenth volume of the Göttingen Abhandlungen (1867),[@riemann1867hypothesen] and translated by W. K. Clifford in *Nature* in 1873.[@riemann1873hypotheses] It carried Gauss's surface to a manifold of any number of dimensions. Riemann first restricted himself to manifolds whose line element is "the square root of an always positive integral homogeneous function of the second order of the quantities dx", the metric of {{ref:eq:metric}}, and counted what such a metric holds:

> the expression contains ½ n (n + 1) coefficients which are arbitrary functions of the independent variables; now by the introduction of new variables we can only satisfy n conditions, and therefore make no more than n of the coefficients equal to given quantities.[@riemann1873hypotheses, Part II, § 1]

The remaining ½n(n − 1) functions are what the metric holds beyond the choice of coordinates: one on a surface, Gauss's K. He then took coordinates from the geodesics leaving a point, proportional to their initial directions and with the sum of their squares equal to the squared length s², and found that the first departure of the squared line element from a sum of squares is of the fourth order, a quadratic form in the quantities $x_1 dx_2 − x_2 dx_1$. Dividing it by the square of the triangle with vertices 0, x and dx gives a quantity that depends only on the point and the surface direction:

> Multiplied by −¾ it becomes equal to the quantity which Privy Councillor Gauss has called the total curvature of a surface.[@riemann1873hypotheses, Part II, § 2]

In the German the quantity is the one Gauss called "das Krümmungsmass einer Fläche",[@riemann1867hypothesen, Part II, § 2] and Clifford's "total curvature" renders *Krümmungsmass*, the "measure of curvature" of the translation of {{ref:sec:gauss}}.

His coordinates are the normal coordinates of {{ref:sec:bianchi}}, and his factor can be checked with the deviation equation. On a surface, take the geodesics from a point P, with r the length along each and φ the angle at which it leaves. The coordinate circles r = constant meet the geodesics at right angles (Gauss's lemma, {{ref:prob:gauss-lemma}}), so ds² = dr² + G(r, φ) dφ², and √G dφ is the separation of two neighbouring geodesics a small angle dφ apart. That separation obeys ξ″ = −Kξ with ξ(0) = 0 and ξ′(0) = dφ, so √G = r − K r³/6 + O(r⁴) and G = r² − K r⁴/3 + O(r⁵). In the coordinates x = r cos φ, y = r sin φ, dx² + dy² = dr² + r² dφ² and r² dφ = x dy − y dx, so

ds² = dx² + dy² − (K/3)(x dy − y dx)² + …,

and the triangle with vertices 0, (x, y) and (dx, dy) has area ½|x dy − y dx|. Riemann's quotient, the fourth-order term over the squared triangle, is −(K/3)/(¼) = −(4/3)K, and multiplied by −¾ it is K. On the unit sphere, where G = sin²r exactly, the quotient times −¾ is {{eval:intf.number(intf.riemann_quotient(0.1), 6)}} at r = 0.1 and {{eval:intf.number(intf.riemann_quotient(0.01), 8)}} at r = 0.01, approaching 1 as 1 − (2/15)r², the next term of the sine's series.

Riemann's curvature "in a given surface-direction" is the curvature of the surface swept by the geodesics that leave the point in that direction, in modern terms the sectional curvature $R_{abab}$/($g_{aa} g_{bb} − g_{ab}²$) for the plane of two vectors a and b, and he held that the curvatures in ½n(n − 1) independent surface directions determine the metric, "provided there be no identical relations among these values".[@riemann1873hypotheses, Part II, § 2] His count is of functions of position: ½n(n − 1) of them, three in space and six in spacetime. Christoffel's count of 1869, {{ref:eq:riemann-count}}, is of components at a point, six in space and twenty in spacetime, and the two are reconciled by the differential relations among the components, the Bianchi identity among them. Riemann's lecture gives the idea and the count; Christoffel's paper gives the tensor and its algebra.

The lecture's last part turned to physical space, and to the possibility that its metric is not Euclid's:

> Now it seems that the empirical notions on which the metrical determinations of space are founded, the notion of a solid body and of a ray of light, cease to be valid for the infinitely small.[@riemann1873hypotheses, Part III, § 3]

He left the metric of space to experiment. The tests of Part VII—gravitational redshifts in a tower, Mercury's 43″/century advance, Eddington's 1.75″ eclipse deflection, and LIGO's chirping waveforms—all answered Riemann's challenge in the affirmative, establishing spacetime curvature as an observable dynamical field.

::: sim
In strong-field dynamical relativity (developed in Chapter 42), the same Christoffel and Ricci tensor stencils scale to 3 + 1 BSSN spacetime grids (`simulation/numrel/bssn_core.py`, `worlds/flagships/BSSN_BLACK_HOLE_COLLAPSE.scene`), where uniform C99 + OpenMP stencil acceleration and physical G-buffer rendering (`depth`, surface `normals`, and analytical lapse/shift `optical_flow` in `viz/film/`) turn evolving curvature fields directly into verifiable cinema frames.
:::

Having explored fields in vacuum and curved geometry itself, Part VIII returns to earthly matter treated as a continuous medium: irreversible molecular diffusion in {{ref:ch:30}}, and acoustic and seismic waves travelling through compressible fluids and elastic solids in Chapter 31.

## Problems

::: problem riemann-count derivation
Show that m(m + 1)/2 − n(n − 1)(n − 2)(n − 3)/24 with m = n(n − 1)/2 equals n²(n² − 1)/12, and evaluate it for n = 2, 3, 4 and 5.
::: shows
1, 6, 20, 50.
:::

::: problem pair-exchange derivation
Write out the four cyclic sums C(a; bcd), C(b; cda), C(c; dab) and C(d; abc), bring each term to a standard order of its pairs with the two antisymmetries, and show that C(a; bcd) − C(b; cda) − C(c; dab) + C(d; abc) = 2($R_{abcd} − R_{cdab}$).
::: shows
Eight of the twelve terms cancel in pairs; the other four are $R_{abcd}$ twice and $−R_{cdab}$ twice.
:::

::: problem torus-curvature derivation
The torus of tube radius a about a circle of radius b > a has ds² = a² dv² + (b + a cos v)² du². Show from {{ref:eq:egregium}} that K = cos v/(a(b + a cos v)), positive on the outside and negative on the inside, and that the integral of K over the whole torus is zero.
::: shows
K dA = cos v du dv; its integral over v from 0 to 2π vanishes.
:::

::: problem surface-einstein derivation
Show that {{ref:eq:surface-riemann}} has all four symmetries of {{ref:sec:symmetries}}, that it gives $R_{jl}$ = K $g_{jl}$ and R = 2K, and that the Einstein tensor of every surface is zero.
:::

::: problem gauss-lemma derivation
In the coordinates (r, φ) of {{ref:sec:riemann-lecture}}, show that $g_{rr}$ = 1 and that $g_{rφ}$ is zero. Use the geodesic equation for the curves φ = constant to show that $∂_r g_{rφ}$ = ½ $∂_φ g_{rr}$ = 0, and the limit r → 0 to fix the constant.
:::

::: problem body-tide estimate
Estimate the tidal stretch across a falling body 1.8 m tall at the Earth's mean radius, and the same across a body falling toward a black hole of 10 solar masses at r = $r_s$, with $r_s$ = 2GM/c² and GM of the Sun 1.327 × 10²⁰ m³/s². By what factor does the black hole's tide at its horizon fall when its mass is multiplied by 10⁶?
::: shows
About 5.5 × 10⁻⁶ m/s² near the Earth; c⁶/(4G²M²) × 1.8 m, about 1.9 × 10⁸ m/s², at the horizon of 10 solar masses; 10¹².
:::
