# Fields on a grid

{{session}}
>>> import math
>>> from book_figures import inte
>>> from engine.tier11c_fields_that_move import dispersion
>>> from engine.tier11c_fields_that_move.yee import YeeGrid, courant_limit
{{/session}}

In May 1966 Kane Yee, at the Lawrence Radiation Laboratory in Livermore, published a way to solve Maxwell's equations on a computer and tested it first on nothing at all.[@yee1966numerical, 302] He sent a pulse shaped as half a sine wave across an empty grid for ninety-five steps, with no obstacle in its way, and printed what the machine returned. The pulse arrived where light would have carried it, but it had widened, and a train of small oscillations followed behind it that no solution of Maxwell's equations contains. Yee's verdict fills one sentence: "The oscillation and the widening of the initial pulse is due to the imperfection of the finite difference system."[@yee1966numerical, 306] On the page before, he had stated the condition his step must meet for the computation to stay stable, and he stated it wrongly: the inequality he printed allows a step three times too long in space.[@yee1966numerical, 303]

{{chronology:yee1966}}This interlude takes up both defects as mathematics. Part VII's fields live on Yee's grid in the engine (`engine/tier11c_fields_that_move/yee.py`), and every result in {{ref:ch:17}} to {{ref:ch:19}} that rests on a field moving at c rests on the scheme behaving. The interlude derives the scheme from Maxwell's two curl equations ({{ref:sec:yee}}) and shows that it is accurate to second order ({{ref:sec:order}}). It finds the scheme's stability limit by the analysis of plane waves, with the history of the condition from Courant, Friedrichs and Lewy's paper of 1928 ({{ref:sec:cfl}}), and from the same analysis the exact speed of every wave on the grid, which explains Yee's train of oscillations ({{ref:sec:dispersion}}). Two properties the scheme keeps exactly follow, Gauss's law and an energy ({{ref:sec:gauss}} and {{ref:sec:energy}}). The interlude closes on what the engine proves about its ranges on a grid and what it leaves estimated ({{ref:sec:proves}}), and on the grid's edges ({{ref:sec:boundaries}}). It continues the fourth thread of the book: {{ref:ch:IB}} bounded the error of a step in time; a field adds a step in space, and the two errors meet in one number.

## The staggered grid {#sec:yee}

In empty space Maxwell's curl equations are Faraday's law and Ampère's law with Maxwell's displacement current, ∂B/∂t = −∇ × E and ∂E/∂t = c² ∇ × B − J/ε₀ ({{ref:ch:19}}). The engine holds c B in place of B, so that both fields are measured in volts per metre and the equations take one shape:

∂(c B)/∂t = −c ∇ × E,  ∂E/∂t = c ∇ × (c B) − J/ε₀.  {#eq:curls}

Each field changes at the rate set by the curl of the other. A computer holds each field at a finite set of places and times, and must replace each derivative by a difference.

Yee's choice was to put each component where its difference is centred. The x component of ∂E/∂t needs ∂($c B_z$)/∂y and ∂($c B_y$)/∂z; if $E_x$ sits at the middle of a cell's edge along x, and $c B_z$ and $c B_y$ at the middles of the faces on either side of that edge, each difference spans one cell and is centred on $E_x$. Carried through all six components, this places E at the middle of each edge, along it, and c B at the middle of each face, across it, the arrangement called the {{define:Yee grid}}: Yee's Figure 1, whose caption reads "The E-components are in the middle of the edges and the H-components are in the center of the faces."[@yee1966numerical, 303] In time, the fields are staggered the same way: E is held at the whole steps n dt and c B at the half steps (n + ½) dt, so that the change of each over one step is centred on the moment the other is known. This is the *leapfrog*{{index:leapfrog}}, the staggered form of the velocity Verlet of {{ref:ch:8}}, written for a field ({{ref:fig:cell}}).

::: figure cell
{{svg:inte.yee_cell}}
Left: the cell of the Yee grid, E (green) at the middle of each of its twelve edges and pointing along it, c B (purple) at the middle of each of its six faces and pointing across it. Each face's c B is circled by the four E on the face's edges, which is the curl of E; each edge's E is circled by the four c B on the faces that meet at it. Right: the same arrangement on a line, $E_y$ at the whole nodes i and whole steps n, $c B_z$ at the half nodes and half steps; the purple arrows show what Faraday's half-step reads to move $c B_z$ from n − ½ to n + ½, the green ones what Ampère–Maxwell's reads to move $E_y$ from n to n + 1.
:::

Write δ × F for the curl taken across one cell, its a component the difference of $F_c$ across the cell along b less the difference of $F_b$ along c, with (a, b, c) cyclic; the curl of a smooth field is δ × F/ds plus a truncation we bound in {{ref:sec:order}}. Writing the time derivatives as differences over one step dt and multiplying through by dt, {{ref:eq:curls}} becomes

c Bⁿ⁺½ = c Bⁿ⁻½ − S δ × Eⁿ,  {#eq:faraday-step}

Eⁿ⁺¹ = Eⁿ + S δ × (c Bⁿ⁺½) − (dt/ε₀) Jⁿ⁺½,  {#eq:ampere-step}

with the dimensionless ratio

S = c dt / ds,  {#eq:courant}

the {{define:Courant number}}: the distance light runs in one step, in cells. The engine steps exactly these two equations, Faraday's half-step and then Ampère–Maxwell's, in `YeeGrid.half_step`, and it refuses a half-step of the law it has just taken, since the two fields are staggered and each must be moved by the other's newest values (A11.35). It fixes the step from the Courant number, dt = S ds/c (A11.34), and the current enters as the kick (dt/ε₀) J, with ε₀ = 1/(μ₀ c²) and μ₀'s measured range carried as a share of every kick (A11.33). One class holds a line, a plane and space: the curl is the same stencil on each, and a missing axis contributes no difference.

On a line the scheme is two lines of arithmetic. With $E_y$ on the nodes i and $c B_z$ on the half nodes i + ½,

c B_z(i + ½) ← c B_z(i + ½) − S (E_y(i + 1) − E_y(i)),  {#eq:line-faraday}

E_y(i) ← E_y(i) − S (c B_z(i + ½) − c B_z(i − ½)).  {#eq:line-steps}

This is the whole computation behind the figures of this interlude, and `tools/book_figures/inte.py` writes it out in the same floating-point operations as `YeeGrid`, checking at every build that the two agree bit for bit.

## Second order in space and time {#sec:order}

The accuracy of each difference follows from Taylor's theorem. For a smooth f, expanding f(x ± h/2) about x, the even terms cancel in the difference:

f(x + h/2) − f(x − h/2) = h f′(x) + (h³/24) f‴(x) + O(h⁵).  {#eq:central}

A difference centred on the place where it is used therefore errs by h² f‴/24 in the derivative: second order, where a one-sided difference would err by h f″/2, first order. Every difference in {{ref:eq:faraday-step}} and {{ref:eq:ampere-step}} is centred, in space by the staggered places and in time by the staggered steps. Putting the exact fields into the scheme leaves in each component a residual of dt²/24 times a third derivative in time and c ds²/24 times third derivatives in space: the *local truncation* is of order dt² + ds². At a fixed Courant number dt is proportional to ds, and the truncation is of order ds².

As in {{ref:ch:IB}}, a run's error is the local errors carried forward and summed. A step's update errs by dt times the residual, of order dt ds², and t/dt steps are taken; provided no step amplifies an error beyond a fixed factor, which {{ref:sec:energy}} proves for the Yee grid, the error after a time t is of order ds². Halving the cell and the step together should quarter it.

The engine estimates its truncation in just this way wherever it cannot prove a bound (A11.38): `refinement.estimate` repeats a run at half the cell and half the step, at the same Courant number, and takes the gap between the two runs times 2²/(2² − 1) = 4/3 as the coarse run's error, Richardson's estimate for a second-order method; `refinement.observed_order` takes a third run at a quarter and reads the order the three show, log₂ of the ratio of the two gaps, and `refinement.trusted` accepts the estimate only if that order lies within 0.5 of 2. A Gaussian pulse 4 cells wide, released from rest on a line of 200 cells at S = 0.5 and read 154 cells along after light has run 150 cells each way, errs by {{eval:inte.number(inte.refinement_rows(154)[0][0][2], 3)}} V/m on the coarse line, {{eval:inte.number(inte.refinement_rows(154)[0][1][2], 3)}} on the line of twice the cells and {{eval:inte.number(inte.refinement_rows(154)[0][2][2], 3)}} on four times; the observed order is {{eval:inte.number(inte.refinement_rows(154)[2], 3)}}, and the estimate, {{eval:inte.number(inte.refinement_rows(154)[1], 3)}} V/m, holds the coarse error. The same runs read at 146 cells, on the pulse's other flank, show the order {{eval:inte.number(inte.refinement_rows(146)[2], 3)}}, which the engine trusts, and an estimate of {{eval:inte.number(inte.refinement_rows(146)[1], 3)}} V/m against a true error of {{eval:inte.number(abs(inte.refinement_rows(146)[0][0][2]), 3)}}: an underestimate by {{eval:inte.number(100 * (1 - inte.refinement_rows(146)[1] / abs(inte.refinement_rows(146)[0][0][2])), 2)}} per cent. At the pulse's peak, 150 cells along, the runs show the order {{eval:inte.number(inte.refinement_rows(150)[2], 3)}}, the estimate is flagged as untrusted, and it overstates the error. The coarse line, 4 cells to the pulse's width, lies at the edge of the range where the leading term of the error dominates; the estimate is an estimate, and the engine labels it so.

## Stability: the Courant–Friedrichs–Lewy condition {#sec:cfl}

{{chronology:cfl1928}}A scheme is stable if no solution of it grows without bound when the true solution does not. For a linear scheme on a uniform grid the question can be answered wave by wave, by the method that bears von Neumann's name: every field on a periodic grid is a sum of plane waves $e^{i(k·x − ω t)}$, the scheme moves each one separately, and it is stable when no wave's size grows. On a staggered grid the difference of a plane wave across one cell along a is

e^{i k_a ds/2} − e^{−i k_a ds/2} = 2i sin(k_a ds/2),  {#eq:symbol}

times the wave itself, and the difference over one step is −2i sin(ω dt/2). Put a plane wave with amplitudes E₀ and B₀, the latter for c B, into {{ref:eq:faraday-step}} and {{ref:eq:ampere-step}} without current, and write κ for the vector with components 2 sin($k_a$ ds/2). Faraday's half-step gives $2 sin(ω dt/2) B₀ = S κ × E₀$, Ampère–Maxwell's gives $−2 sin(ω dt/2) E₀ = S κ × B₀$, and together

−4 sin²(ω dt/2) E₀ = S² κ × (κ × E₀) = S² (κ (κ · E₀) − |κ|² E₀).

A wave carries no charge, so its discrete divergence vanishes, $κ · E₀ = 0$ (proved for the scheme in {{ref:sec:gauss}}), and the relation between ω and k on the grid is

sin(ω dt/2) = S σ,  σ² = Σ_a sin²(k_a ds/2).  {#eq:dispersion}

This is the scheme's *dispersion relation*, the same as `dispersion.py` states, and exact for every wave the grid holds.

For each k, σ lies between 0 and √d on d axes, and reaches √d only for the wave with $k_a$ ds = π along every axis: the checkerboard, whose sign alternates from each node to the next along every axis, the shortest wave the grid holds, running along the cell's diagonal. If S σ ≤ 1, {{ref:eq:dispersion}} has a real ω and the wave keeps its size. If S σ > 1, the sine of a real angle cannot reach it, and ω dt/2 = π/2 ± i arcosh(S σ): the wave is multiplied at each step by $e^{∓2 arcosh(S σ)}$, and one of the two grows as

g = (S σ + √(S² σ² − 1))².  {#eq:growth}

No wave grows at any S if and only if S √d ≤ 1, that is

S = c dt/ds ≤ 1/√d,  {#eq:cfl}

1 on a line, 1/√2 ≈ 0.7071 on a plane and 1/√3 ≈ 0.5774 in space. This is the {{define:Courant–Friedrichs–Lewy condition}} for the Yee grid ({{ref:fig:stability}}). Past it the checkerboard grows first: at S = 1.01 on a line by a factor {{eval:inte.number(inte.growth_per_step(1.01), 4)}} at every step, so that a rounding error of 10⁻¹⁶ V/m reaches 1 V/m in about 130 steps. On cells whose sides $Δx_a$ differ from axis to axis, the same analysis, each difference along a divided by $Δx_a$, gives $(1/(c dt))² sin²(ω dt/2) = Σ_a (1/Δx_a²) sin²(k_a Δx_a/2)$ and the condition c dt ≤ 1/√(Σ_a 1/Δx_a²), with the checkerboard again the first wave to grow; the engine's cells have one side ds on every axis, and the two reduce to {{ref:eq:dispersion}} and {{ref:eq:cfl}}.

::: figure stability
{{svg:inte.stability}}
The factor by which one step multiplies the fastest-growing wave, against the Courant number, from {{ref:eq:growth}} with σ = √d: exactly 1 up to S = 1/√3 in space, 1/√2 on a plane and 1 on a line, and growing steeply past each. The blue dots are the growth the line shows when stepped past its limit, measured over ten steps once the growing wave dominates: {{eval:inte.number(inte.measured_growth(1.02)[0], 4)}} at S = 1.02 against {{eval:inte.number(inte.growth_per_step(1.02), 4)}} from {{ref:eq:growth}}, a little below it because neighbouring waves that grow more slowly share the field.
:::

At the limit itself the stable side is reached only just. With S σ = 1, ω dt = π, and the two roots of the step coincide at −1; a scheme with a repeated root admits solutions that grow in proportion to the number of steps. On a line at S = 1, {{ref:eq:line-faraday}} and {{ref:eq:line-steps}} combine into E(i, n + 1) = E(i + 1, n) + E(i − 1, n) − E(i, n − 1), and the checkerboard $E(i, n) = (−1)^i a_n$ obeys $a_{n+1} + 2 a_n + a_{n−1} = 0$, whose solutions are (−1)ⁿ (α + β n). The engine meets this growth in its account of rounding at the limit, which lets an error made m steps ago reach as many as 2 (2m + 3) values and so grows linearly with the run ({{ref:sec:energy}}).

The engine enforces {{ref:eq:cfl}} where the grid is made: `YeeGrid` refuses a Courant number past the limit, and judges it on the exact value of the float given, comparing n² d with m² in integers for S = n/m (`courant_against_limit`, A11.36):

{{session}}
>>> YeeGrid((200,), 1.0, 1.01)
{{/session}}

Since 1/√2 and 1/√3 are irrational, no float equals them, and every Courant number the engine accepts on a plane or in space lies strictly inside the limit; only a line at S = 1 sits on it. Two floats at the edge show the cost of judging so closely. The float nearest 1/√3, 0.5773502691896258, lies above it, and the grid refuses it; the float nearest 1/√2, 0.7071067811865475, lies below it and is accepted. The engine's first account of rounding rounded S √d upward, found 1 − S √d at or below zero for that float, and stopped with a domain error; the repair, a re-opening of Tier 11c, writes the growth factor of {{ref:eq:energy-bounds}} as (1 + S √d)/√(1 − S² d) and takes 1 − S² d = (m² − n² d)/m² from the float's exact ratio n/m, a ratio of whole numbers that is positive for every float under the limit. `courant_limit(d)` now returns the largest float the check accepts, 0.7071067811865475 on a plane and 0.5773502691896257 in space, and there the growth factor is {{eval:inte.number(YeeGrid((4, 4), 0.01, courant_limit(2)).rounding.kappa, 2)}} and {{eval:inte.number(YeeGrid((4, 4, 4), 0.01, courant_limit(3)).rounding.kappa, 2)}}: the rounding bound is proven there, and on a plane some sixty million times wider than at S = 0.5.

### Courant, Friedrichs and Lewy, 1928

{{index:Courant–Friedrichs–Lewy condition!history}}The condition is older than the computers it now governs. R. Courant, K. Friedrichs and H. Lewy, in Göttingen, studied what happens to the solutions of difference equations as the mesh shrinks, and for the wave equation ∂²u/∂t² = ∂²u/∂x² on a mesh of h in time and κh in space they found that the answer turns on the mesh's shape.[@courant1928partiellen, 61] The solution of the wave equation at a point depends only on the initial values between the two characteristics through it; the solution of the difference equation depends only on the initial values within the lines along which its stencil reaches, one mesh a step. If κ < 1 the difference equation's domain of dependence lies inside the differential equation's, and changing the initial values near the ends of the larger domain changes the true solution and leaves the difference solution as it was. "Hieraus ergibt sich eine merkwürdige Tatsache": from this follows a remarkable fact, that for κ < 1 the solution of the difference equation "kann … im allgemeinen *nicht* gegen die Lösung der Differentialgleichung konvergieren", cannot in general converge to the solution of the differential equation, however fine the mesh.[@courant1928partiellen, 61] Their equation's speed is 1, so their κ is the reciprocal of the Courant number, 1/S, and κ ≥ 1 is S ≤ 1 ({{ref:fig:domains}}).

::: figure domains
{{svg:inte.domains}}
The domain of dependence of one value on a line, four steps after the start. The green dots are the values it depends on: the stencil reaches one cell a step, so the grid's domain spreads at c/S. The pink lines are light's reach, S cells a step. At S = 0.5 light's domain lies inside the grid's, and the grid has every value the true solution depends on. At S = 1.5 light reaches past the grid's domain, and the true solution depends on initial values that the grid's value never reads; no refinement at that ratio can bring the two together.
:::

The domain argument shows that the condition is necessary. For sufficiency the three authors gave an energy proof. They multiplied the difference equation by a difference of u and summed over a triangle of the mesh, so that the interior terms cancelled in pairs and only squared differences on the triangle's sides remained, each multiplied by a factor 2(1 − 1/κ²); "wie wir fordern müssen (vgl. S. 61), κ ≧ 1, also 1 − 1/κ² nicht negativ", and the sums are bounded, which bounds the solution and its differences and yields convergence.[@courant1928partiellen, 63–64] The factor 1 − 1/κ² is 1 − S², and {{ref:sec:energy}} meets its counterpart for the Yee grid. In the same paper they treated a wave equation in two space variables, 2 ∂²u/∂t² − ∂²u/∂x² − ∂²u/∂y² = 0, with speed 1/√2, whose cone of dependence is touched from outside by the domain of a grid of cubes: the plane's limit S = 1/√2, met exactly.[@courant1928partiellen, 65]

{{chronology:charney1950}}The analysis by plane waves is the later method. J. G. Charney, R. Fjörtoft and J. von Neumann, integrating the equation for the atmosphere's vorticity in 1950, expanded a small disturbance on their rectangular grid into a finite Fourier series and took one harmonic at a time, "a heuristic procedure which is, however, patterned after the rigorous method of Courant, Friedrichs, and Lewy (1928)"; "Clearly the disturbance will not amplify if |ω| ≤ 1", their ω being the factor one step multiplies the harmonic by.[@charney1950numerical, 243] The method is heuristic for a nonlinear equation, linearized about a smooth flow, and exact for a linear scheme with constant coefficients on a periodic grid, which is the Yee grid in vacuum.

Yee wrote down a condition, "For constant ε and μ, computational stability requires that √((Δx)² + (Δy)² + (Δz)²) > c Δt", with no derivation.[@yee1966numerical, 303] On a grid of cubes it reads c Δt < √3 Δx, where {{ref:eq:cfl}} requires c Δt ≤ Δx/√3: Yee's inequality allows a step three times too long, and in two dimensions, √2 Δx against Δx/√2, twice too long. His own computation was safe, since he took c Δt = ½ Δx on a plane, inside the true limit 0.7071.[@yee1966numerical, 306] By 1981 Gerrit Mur printed the condition correctly for Yee's grid, δt ≤ δ/(c₀√3) in space and δt ≤ δ/(c₀√2) on a plane.[@mur1981absorbing, 378][^first-correct]

[^first-correct]: Who first printed the correct limit is untraced here. Wikipedia's article on the method credits D.-H. Lam (1969) with the correct condition by von Neumann's analysis, and A. Taflove and M. E. Brodwin (1975); neither was read (`docs/sources/TO_READ.md`).

::: figure courant-applet
{{applet:inte.courant}}
Interactive. A Gaussian pulse 4 cells wide on a periodic line of 200 cells, released from rest and stepped by {{ref:eq:line-faraday}} and {{ref:eq:line-steps}}; the pink curve is nature's, the pulse's two halves running each way at c. At S = 0.5 the grid's pulse runs a little slow and trails small ripples. At S = 1 it stays on nature's curve, step after step. Move S to 1.01 and run: for a hundred steps nothing seems wrong, then a checkerboard rises out of the rounding and fills the line, growing by the factor the readout gives at every step. The engine refuses every S past 1 on a line; the applet steps it to show why.
:::

## Dispersion: the speed of each wave {#sec:dispersion}

The dispersion relation {{ref:eq:dispersion}} gives the grid's frequency for each wave, and with it the speed at which the wave's crests travel, the phase speed $v_p$ = ω/|k|. Write N = λ/ds for the number of cells a wavelength and n for the unit vector of the wave's direction, so that $k_a$ ds/2 = π $n_a$/N. Light's own frequency is c|k|, and c|k| dt/2 = S π/N, so

v_p/c = arcsin(S σ) / (S π/N),  σ² = Σ_a sin²(π n_a/N).  {#eq:phase-speed}

This is the ratio `dispersion.phase_error` computes, less 1, as a proven range: the arcsine is bracketed by moving a float guess outward until the sine's own proven range holds the target (A11.38). On a line at S = 1, σ = sin(π/N) and arcsin(sin(π/N)) = π/N: every wave runs at c, and the scheme is exact on its nodes, the discrete form of d'Alembert's solution (A11.37). Everywhere else the grid's waves run slow, and how slow depends on each wave's length and direction: the grid's {{define:numerical dispersion}}.

The size of the error follows from the series sin x = x − x³/6 + … and arcsin x = x + x³/6 + …. With θ = π/N, $σ² = θ² − (θ⁴/3) Σ n_a⁴ + …$, so $σ = θ (1 − (θ²/6) Σ n_a⁴) + …$, and $arcsin(S σ) = S θ (1 − (θ²/6) Σ n_a⁴ + S² θ²/6) + …$. Dividing by S θ,

v_p/c − 1 = −(π²/(6N²)) (Σ_a n_a⁴ − S²) + O(N⁻⁴).  {#eq:anisotropy}

The error falls as 1/N², the second order of {{ref:sec:order}} seen in a wave. It depends on the direction through $Σ n_a⁴$, which is 1 along an axis and 1/d along the cell's diagonal: the grid is *anisotropic*, slowest along its axes. And it shrinks as S approaches the limit, vanishing along the diagonal at S = 1/√d. At S = 0.5 and 20 cells a wavelength a wave along an axis runs slow by {{eval:inte.number(-100 * dispersion.phase_error(20, 0.5, (1.0,)).value, 4)}} per cent, against {{eval:inte.number(100 * math.pi**2 * 0.75 / 2400, 4)}} per cent from the leading term of {{ref:eq:anisotropy}}; along a plane's diagonal by {{eval:inte.number(-100 * dispersion.phase_error(20, 0.5, dispersion.diagonal(2)).value, 4)}} per cent, and along space's by {{eval:inte.number(-100 * dispersion.phase_error(20, 0.5, dispersion.diagonal(3)).value, 4)}} per cent ({{ref:fig:dispersion}}). Solving {{ref:eq:anisotropy}} for N, a phase error ε along an axis needs N = π √((1 − S²)/(6ε)) cells a wavelength: 11 for one per cent at S = 0.5, 35 for a tenth of a per cent.

::: figure dispersion
{{svg:inte.dispersion_error}}
Left: how much slower than light the grid's waves run, against the cells a wavelength, on log scales; the dots are `dispersion.phase_error`'s proven values, the dashed lines the leading term of {{ref:eq:anisotropy}}. Every line falls as 1/N², and at N = 10 along an axis at S = 0.5 the error is {{eval:inte.number(-100 * dispersion.phase_error(10, 0.5, (1.0,)).value, 4)}} per cent. Right: the error on a plane at 10 cells a wavelength against the wave's direction, largest along the axes and least along the diagonal, where it nearly vanishes at S = 0.7, close to the plane's limit 1/√2.
:::

A pulse is a sum of waves of many lengths, and each runs at its own speed. The speed at which a group of waves near one k carries its energy is the group velocity dω/dk; on a line, differentiating {{ref:eq:dispersion}},

v_g/c = cos(π/N) / √(1 − S² sin²(π/N)),  {#eq:group}

which falls from 1 for long waves to 0 at N = 2 for every S below 1: the shortest waves the grid holds do not move at all. A pulse's short-wave content therefore falls behind its body and trails it as a train of ripples, the shortest waves farthest back. This is Yee's oscillation. His incident pulse was half a sine wave of width α with the cell α/8 and c Δt = ½ Δx, eight cells to the half wave on a plane at S = 0.5.[@yee1966numerical, 306] Its kinks at both ends give it waves of every length down to the cell, and the waves of four cells run slow by {{eval:inte.number(-100 * dispersion.phase_error(4, 0.5, (1.0,)).value, 3)}} per cent; over the ninety-five steps the short waves fell several cells behind, and Yee's Figure 3 shows them as the train behind the pulse.[@yee1966numerical, 305] The "widening" he saw is the same separation of the pulse's waves by speed.

The engine's Gaussian on a line shows the same effect, smaller because the Gaussian is smooth. After light has run 150 cells each way at S = 0.5 the grid's pulse lags nature's and trails ripples below zero; the largest error on the line is {{eval:inte.number(inte.pulse_error(0.5, 300)[0], 3)}} V/m, for a pulse of height 0.5 V/m. At S = 1 the same run lies on nature's curve to {{eval:inte.number(inte.pulse_error(1.0, 150)[0], 2)}} V/m, the rounding of the floats ({{ref:fig:pulse}}).

::: figure pulse
{{svg:inte.pulse}}
Left: the pulse after light has run 150 cells each way, near x = 150, where the half that left x = 100 to the left arrives round the periodic line. Pink, nature's; blue, the grid at S = 0.5 after 300 steps, slow and trailing ripples on its right; amber, the grid at S = 1 after 150 steps, on nature's curve. Right: the largest |$E_y$| on the line after each step, on a log scale. At S = 1 it stays near the pulse's 0.5 V/m. At S = 1.01 and 1.05 the line, stepped by hand past the engine's refusal, holds the pulse for a while; the checkerboard grows from the rounding at the rate of {{ref:eq:growth}} (dashed) until it swamps the pulse.
:::

## Gauss's law, kept exactly {#sec:gauss}

Maxwell's curl equations carry Gauss's law with them: the divergence of a curl is zero, so ∂(∇ · E)/∂t = −∇ · J/ε₀, and with charge conservation, ∂ρ/∂t = −∇ · J, the quantity ∇ · E − ρ/ε₀ never changes. If it is zero at the start, Gauss's law holds forever. The Yee grid keeps this exactly, by its geometry.

Define the discrete divergence of E at a node as the sum over the axes of the differences of $E_a$ across the node, $δ · E = Σ_a δ_a E_a$, each $δ_a$ the difference across one cell along a. The proof rests on one fact: differences along two different axes commute,

δ_a δ_b F = δ_b δ_a F,  {#eq:commute}

since both equal F(+½, +½) − F(+½, −½) − F(−½, +½) + F(−½, −½), the four values at the corners of a face, with the half-cell offsets along a and b. Then the divergence of the discrete curl is

δ · (δ × F) = δ_x(δ_y F_z − δ_z F_y) + δ_y(δ_z F_x − δ_x F_z) + δ_z(δ_x F_y − δ_y F_x) = 0,  {#eq:divcurl}

the six terms cancelling in pairs by {{ref:eq:commute}}. Every c B on a face enters the divergence at a node twice, once from each edge of the face that meets the node, with opposite signs. Taking the discrete divergence of {{ref:eq:ampere-step}},

δ · Eⁿ⁺¹ = δ · Eⁿ − (dt/ε₀) δ · Jⁿ⁺½,  {#eq:gauss-step}

exactly, for any c B whatever. In vacuum the divergence of E never changes, and a current changes it by exactly the charge the current's own discrete continuity equation deposits. The proof needs a rectilinear grid, each axis's cell sides the same across the other axes, so that the differences commute (the engine's grid is uniform), and nothing about the step: it holds at every Courant number, stable or not.

In floating point the identity holds to rounding. The engine's `YeeGrid.divergence` reads δ · E at every node; a field painted as the discrete curl of a potential, `paint_swirl`, has zero divergence by {{ref:eq:divcurl}} and keeps it:

{{session}}
>>> plane = YeeGrid((32, 32), 1.0, 0.5, polarization="in plane")
>>> painted = plane.paint_swirl("E", 2, lambda p: math.exp(-((p[0] - 16) ** 2 + (p[1] - 16) ** 2) / 8))
>>> for _ in range(100): plane.step()
>>> max(map(abs, plane.divergence()))
{{/session}}

A bump of $E_x$ painted directly holds a divergence of {{eval:inte.number(inte.bump_divergence()[0], 3)}} V/m per cell at its flanks, a charge that nobody placed, and {{ref:eq:gauss-step}} keeps it: after 100 steps the divergence differs from its start by {{eval:inte.number(inte.bump_divergence()[1], 2)}} V/m per cell, while the field round it has rung and spread. The grid cannot remove a charge once it holds one, which is why the scene refuses to paint E along the grid's own axes except as a swirl (A11.50). At a conducting wall the engine reads the divergence as zero, the field there ending on the charge the wall's surface holds (A11.41). The sources the engine's grid takes are currents given in advance, sheets on a line, lines on a plane and current elements in space (`current_kicks`); charges that move under the grid's own field, whose current must be deposited so that its divergence matches the charge's motion, are open work (A11.40, A11.47).

## The discrete energy, and the grid's rounding {#sec:energy}

The second quantity the scheme keeps is an energy. On a periodic grid, or between conducting walls, the discrete curl is symmetric: summed over the grid, Σ F · (δ × G) = Σ G · (δ × F), the discrete form of integration by parts. Define

Wⁿ = ½ Σ (|Eⁿ|² + c Bⁿ⁻½ · c Bⁿ⁺½),  {#eq:energy}

the sum over every held value. From {{ref:eq:ampere-step}} without current, |Eⁿ⁺¹|² − |Eⁿ|² = (Eⁿ⁺¹ + Eⁿ) · S δ × (c Bⁿ⁺½); from {{ref:eq:faraday-step}} taken twice, c Bⁿ⁺³ᐟ² − c Bⁿ⁻½ = −S δ × (Eⁿ⁺¹ + Eⁿ). So 2(Wⁿ⁺¹ − Wⁿ) = S Σ [(Eⁿ⁺¹ + Eⁿ) · δ × (c Bⁿ⁺½) − c Bⁿ⁺½ · δ × (Eⁿ⁺¹ + Eⁿ)], which is zero by the symmetry. W is kept exactly, step after step.

W is an energy only if it is positive. Writing c Bⁿ⁻½ = c Bⁿ⁺½ + S δ × Eⁿ, and using the bound 2√d on the size of the discrete curl (|κ| ≤ 2√d, from {{ref:sec:cfl}}),

(1 − S√d) P ≤ W ≤ (1 + S√d) P,  P = ½ Σ (|E|² + |c B|²),  {#eq:energy-bounds}

with P the plain energy at the same moment. Below the limit, S√d < 1, W is equivalent to the plain energy, and since W is kept, no solution can grow beyond the factor √((1 + S√d)/(1 − S√d)) in size: the proof of stability {{ref:sec:order}} needed, and the counterpart of Courant, Friedrichs and Lewy's factor 1 − 1/κ². At the limit the lower bound is zero and the proof fails, as the linear growth of {{ref:sec:cfl}} says it must.

The engine uses {{ref:eq:energy-bounds}} to bound its rounding (A11.39). The grid holds floats, and each half-step rounds each value it writes by at most γ₇(1 + 4S) times the largest value it reads, $γ_n$ = n u/(1 − n u) as in {{ref:ch:IB}}. The scheme is linear, so the error each half-step makes is carried by the scheme itself, and by the kept energy its size grows by at most κ = √((1 + S√d)/(1 − S√d)) over any number of whole steps, and by 1 + 2S√d across a lone half-step. `GridRounding` sums each half-step's error in this way into one radius that holds every value on the grid. On a line at S = 1, where W no longer bounds every wave, it counts instead: an error made m steps ago reaches at most 2(2m + 3) values, each no larger than itself, which is the linear growth of the limit. The pulse of {{ref:fig:pulse}} after 150 steps at S = 0.5 carries a rounding radius of {{eval:inte.number(inte.radius_after(0.5, 150), 2)}} V/m; at S = 1, by the count, {{eval:inte.number(inte.radius_after(1.0, 150), 2)}} V/m. As S approaches 1/√d on a plane or in space, κ grows without bound, and the radius with it.

## What the engine proves on a grid, and what it does not {#sec:proves}

The engine's ranges on a grid fall into three kinds, proven, estimated and absent, and each reading says which it is.

| What | How | Status |
|---|---|---|
| each plane wave's phase speed | {{ref:eq:phase-speed}}, `dispersion.phase_error` | proven, as a range |
| a Gaussian released from rest on a periodic grid in vacuum | the dispersion relation summed over the pulse's spectrum, `dispersion.pulse_error_bound` | proven bound |
| a line at S = 1 in vacuum | the discrete d'Alembert solution, exact on its nodes | proven: rounding alone |
| the grid's rounding | the discrete energy, `GridRounding` | proven |
| Gauss's law in vacuum | {{ref:eq:divcurl}} | proven, to rounding |
| a run with a source, a wall or an absorbing layer | refinement, `refinement.estimate`, its order checked | estimated |
| an absorbing layer's reflection | the energy that flows back, `layer_reflection.measure_reflection`, its range from rounding proven | measured: on a line the whole return; on a plane an estimate |
| matter on the grid; charges moving in the grid's field | none on main | absent |

The proven bound for a pulse rests on the dispersion relation. A Gaussian released from rest on a periodic grid is a known sum of plane waves; each reads cos(ω n dt) of its first size at step n, where nature's reads cos(c|k| n dt), so each wave's error is at most its size times min(2, n dt (c|k| − ω)), and c|k| − ω is bounded above through arcsin x ≥ x + x³/6. `pulse_error_bound` sums this over the waves the grid holds, adds twice the waves beyond the grid's band and the pulse's images round the period, and returns a bound that holds at every node. For the pulse of {{ref:fig:pulse}} after 150 steps at S = 0.5 the largest error is {{eval:inte.number(inte.pulse_error(0.5, 150)[0], 3)}} V/m and the bound {{eval:inte.number(inte.pulse_error(0.5, 150)[1], 3)}}; after 300 steps, {{eval:inte.number(inte.pulse_error(0.5, 300)[0], 3)}} against {{eval:inte.number(inte.pulse_error(0.5, 300)[1], 3)}}. The bound is about twice the error, and it is a proof (A11.38).

Everything else couples the waves. A source switched on, a conducting wall, an absorbing layer or a change of medium mixes plane waves at every step, and no bound wave by wave survives. There the engine estimates by refinement, as in {{ref:sec:order}}, and labels the result an estimate. The runs of that section show the estimate holding the error on one flank of the pulse, understating it by {{eval:inte.number(100 * (1 - inte.refinement_rows(146)[1] / abs(inte.refinement_rows(146)[0][0][2])), 2)}} per cent on the other while the engine trusted the order, and flagged at the peak. Richardson's estimate here has the same three conditions as in {{ref:ch:IB}}, and the same failure when the error's leading term does not yet dominate.

Two things are absent from the grid on main. It holds vacuum alone: a permittivity per cell, which {{ref:ch:20}} needs for light in glass, is Tier 11d's plan; the grid on main has no permittivity to set. And the charges the grid holds are prescribed currents; a charge that moves under the grid's field and deposits its own current is open work (A11.40, A11.47).

## Boundaries {#sec:boundaries}

A grid ends, and the end must behave. A periodic axis wraps, as the lines of this interlude do. A conducting wall sets the tangential E to zero on it, Yee's own boundary condition, for which he chose the grid so that the conductor's surfaces contain the places where the tangential E components are defined.[@yee1966numerical, 303] A wall reflects every wave whole, inverted in E. An absorbing edge must take in a wave leaving the grid as though the grid went on, and it stands in for all the space the computer does not hold.

{{chronology:mur1981}}The first answer was a boundary condition. A wave W leaving through the plane x = 0 at normal incidence obeys the one-way wave equation $(∂_x − c⁻¹ ∂_t) W = 0$ there, and Mur in 1981 took this as his first approximation, with a second from the next term in the expansion of the square root that relates the wave's components along and across the boundary, the method, he wrote, "similar to the scalar derivation of Engquist and Majda".[@mur1981absorbing, 378–379] Discretized with centred differences, each condition is second-order accurate; each absorbs best at normal incidence and reflects more as the wave grazes the boundary.

{{chronology:berenger1994}}Berenger in 1994 changed the question: in place of a condition at the edge he placed a layer of artificial absorbing material, and constructed it so that a wave entering from vacuum at any angle passes in without reflection, a {{define:perfectly matched layer}}.[Berenger (1994), as quoted in @johnson2021notes, 3–4] His paper was not read for this book; what it did is taken from Johnson's notes, which describe his split-field equations and the later view of the same layer as a stretch of the coordinates into the complex plane.[@johnson2021notes, 3–4] The matching at normal incidence takes a few lines of algebra, and a grid's layer built on that algebra alone shows both what the matching achieves and where it stops.

### Why a layer that conducts reflects {#sec:layer-electric}

The simplest absorbing material conducts. A layer with an electric conductivity $σ_e$ adds the term −$σ_e$ E to the Ampère–Maxwell law, ε₀ ∂E/∂t = ∇ × H − $σ_e$ E, and a wave inside it drives currents that turn its energy into heat. To the equations of Faraday's law a magnetic conductivity $σ_m$ can be added in the same way, μ₀ ∂H/∂t = −∇ × E − $σ_m$ H. No magnetic charge moves in nature, so $σ_m$ is a fiction, and in an artificial layer it costs nothing. For a wave $e^{−iωt}$ each time derivative becomes −iω, and the two laws read

−iω ε₀ (1 + iσ_e/(ω ε₀)) E = ∇ × H,  −iω μ₀ (1 + iσ_m/(ω μ₀)) H = −∇ × E.  {#eq:lossy-curls}

The layer is a medium with the constants $ε₀ + iσ_e/ω$ and $μ₀ + iσ_m/ω$, whose impedance, the ratio of E to H in a wave, is

Z = √((μ₀ + iσ_m/ω)/(ε₀ + iσ_e/ω)).  {#eq:impedance}

Take $σ_m$ = 0 and write s = $σ_e$/(ω ε₀), the loss measured against the wave's own frequency. Then Z = Z₀/√(1 + i s), with Z₀ = √(μ₀/ε₀) the impedance of the vacuum. A wave arriving square on a sharp face between the vacuum and this medium has its tangential E and H continuous across it. With an incident $E_i$, a reflected $E_r$ and a transmitted $E_t$, the first requires $E_i$ + $E_r$ = $E_t$; the second, with H = E/Z₀ in the incident wave, −$E_r$/Z₀ in the reflected and $E_t$/Z in the transmitted, requires ($E_i$ − $E_r$)/Z₀ = $E_t$/Z. Eliminating $E_t$,

r = E_r/E_i = (Z − Z₀)/(Z + Z₀),  {#eq:face}

and the share of the incident energy that returns is |r|². At s = 0.1 it is {{eval:inte.number(100 * inte.face_reflection(0.1), 2)}} per cent; at s = 1, {{eval:inte.number(100 * inte.face_reflection(1), 3)}}; at s = 10, {{eval:inte.number(100 * inte.face_reflection(10), 3)}}; at s = 100, {{eval:inte.number(100 * inte.face_reflection(100), 3)}} per cent. As s grows Z falls toward zero and r toward −1: the face acts as a short circuit and returns the wave whole, with E inverted, as a conducting wall does ({{ref:fig:layer}}, left).

The loss s = $σ_e$/(ω ε₀) grows as ω falls, so the slowest part of a pulse meets the largest mismatch. A Gaussian pulse of E has a nonzero integral, and its spectrum is largest at ω = 0: a good part of its energy is slow. A graded layer, whose loss rises from nothing, has no single face, and the sharp face is the limit of an abrupt rise; the run below measures what a graded rise returns.

### Matching the magnetic loss {#sec:layer-matched}

The mismatch lies in the unequal factors of {{ref:eq:impedance}}. If the magnetic loss is chosen so that

σ_m/μ₀ = σ_e/ε₀,  {#eq:matched}

the two brackets are equal, each 1 + i s, and cancel in the ratio: Z = Z₀ at every frequency. A wave arriving square meets no change of impedance, and {{ref:eq:face}} gives r = 0 for every loss ({{ref:fig:layer}}, left, the green line). The wave number of the layer is k = ω√(εμ) = (ω/c)(1 + i s), so the wave inside runs as

exp(i k x) = exp(i ω x/c) · exp(−σ_e x/(ε₀ c)).  {#eq:layer-decay}

It travels at c, and its amplitude falls by the same factor in each metre at every frequency, the slow part with the fast. The layer takes in all frequencies alike.

### The match on a grid {#sec:layer-grid}

On the grid the loss enters the two half-steps. The term $σ_e$ E needs E between the whole steps n and n + 1, where the scheme holds none, and the centred choice is the mean of the two. The Ampère–Maxwell half-step becomes

(Eⁿ⁺¹ − Eⁿ) + α (Eⁿ⁺¹ + Eⁿ) = S δ × (c Bⁿ⁺½),  α = σ_e dt/(2 ε₀),  {#eq:lossy-ampere}

or Eⁿ⁺¹ = ((1 − α)/(1 + α)) Eⁿ + S δ × (c Bⁿ⁺½)/(1 + α). Faraday's half-step takes the same form for c B with β = $σ_m$ dt/(2 μ₀). The matching condition, {{ref:eq:matched}}, becomes α = β: the two fields lose the same fraction of themselves each half-step.

The staggering adds a requirement. E and c B live at different places, c B half a cell from E along the line, and the loss rises with depth. The matching holds when each value takes the profile α(depth) at its own place: one function of the distance from the layer's inner edge, read where the value lives. A layer that damped c B at E's places would be mismatched by the change of α over half a cell, which the grading keeps small and leaves.

The mean in {{ref:eq:lossy-ampere}} has a second use: it makes the energy argument of {{ref:sec:energy}} exact. Write E′ for Eⁿ⁺¹, c B for c Bⁿ⁺½ and c B″ for c Bⁿ⁺³ᐟ². Dot the Ampère–Maxwell half-step with E′ + E, and the next Faraday half-step, (c B″ − c B) + β (c B″ + c B) = −S δ × E′, with c B″ + c B:

|E′|² − |E|² + (E′ + E) · α (E′ + E) = S (E′ + E) · δ × c B,  {#eq:layer-dot-e}

|c B″|² − |c B|² + (c B″ + c B) · β (c B″ + c B) = −S (c B″ + c B) · δ × E′.  {#eq:layer-dot-b}

The grid ends in a conducting wall behind its layer, so the symmetry Σ F · (δ × G) = Σ G · (δ × F) holds, and the right sides of the two lines sum to S Σ [c B · δ × E − c B″ · δ × E′]. Moving it to the left gives Hⁿ⁺¹ − Hⁿ = −Σ (E′ + E) · α (E′ + E) − Σ (c B″ + c B) · β (c B″ + c B), with

Hⁿ = Σ (|Eⁿ|² + |c Bⁿ⁺½|² + S c Bⁿ⁺½ · δ × Eⁿ).  {#eq:layer-energy}

Without loss H is 2W of {{ref:eq:energy}}. Whatever the profile, α ≥ 0 and β ≥ 0 make each term on the right a square times a positive number, so H only falls: the layer takes energy out and cannot put any in, and the stability of {{ref:sec:cfl}} survives it. A loss evaluated at the earlier value alone, 2α Eⁿ, would not give a square.

::: sim
`engine/tier11c_fields_that_move/yee.py`. `YeeGrid(..., boundary="absorbing", layer=12, loss=0.5, grading=3, matched=True)` ends each axis in a layer of `layer` cells. In it α = `loss * (depth / layer) ** grading`, summed over the axes whose layers hold the place, enters each half-step in the form of {{ref:eq:lossy-ampere}}: a = (1 − α)/(1 + α) and b = 1/(1 + α) (`YeeGrid._absorbing_layer`, assumption A11.41). E and c B take the same profile, each read at its own place; `matched=False` leaves c B undamped, the layer of an electric loss alone, as the layer was before its re-opening, and `Scene.add_field_grid(..., matched_layer=False)` offers it in the sandbox. Assumption A11.39 holds the discrete energy: the matched layer's two losses lower it and cannot raise it, the property {{ref:eq:layer-energy}} proves, so the bound of the grid's rounding carries through the layer (`test_the_matched_layer_never_raises_the_discrete_energy`). A negative loss is refused.

`grid.absorbed`, an `Absorbed`, sums α (F′ + F)² over the layer's places and the half-steps (assumptions A11.39 and A11.41): the energy the layer has taken, in (V/m)², and `absorbed.bound(r)` its proven range from the grid's rounding radius r. Poynting's account of A11.44 closes with it on both sides. On the line of {{ref:fig:layer}}, a Gaussian 4 cells wide released at the middle of 400 cells, after 600 steps at S = 0.5, the electric layers have taken {{eval:inte.number(100 * inte.layer_account(False)[0], 4)}} per cent of the energy at the start and the grid holds {{eval:inte.number(100 * inte.layer_account(False)[1], 4)}} per cent; the two sum to the whole within {{eval:inte.number(inte.layer_account(False)[2], 2)}} of it. The matched layers have taken all but {{eval:inte.number(inte.layer_account(True)[1], 3)}} of it, the sum within {{eval:inte.number(inte.layer_account(True)[2], 2)}}; the count's proven range is {{eval:inte.number(inte.layer_account(True)[3], 2)}} of the energy.
:::

### What the layer returns {#sec:layer-return}

A Gaussian pulse of $E_y$, exp(−x²/(2w²)) with w = 4 cells, released at rest at the middle of a line of 400 cells splits into two halves of height 0.5 V/m that run to the layers at the two ends, each 12 cells deep with α rising as the cube of the depth to 0.5 at the edge, at S = 0.5. The share of the pulse's energy that flows back into the region between the layers is the layer's reflection for this pulse. With the electric loss alone it is {{eval:inte.number(inte.layer_percent(12, 0.5, False), 4)}} per cent: over a third of the energy comes back as a broad pulse with E inverted, the short circuit of the slow part ({{ref:fig:layer}}, right). The integral of $E_y$ over the returned pulse is −{{eval:inte.number(abs(inte.returned_integral(False)), 3)}} of the incident half's, 5.013 V/m · cell: the zero-frequency part of the pulse has come back whole with its sign turned. With the matched layer the same integral is {{eval:inte.number(inte.returned_integral(True), 2)}} of it. A deeper electric layer lowers the share slowly: 24 cells return {{eval:inte.number(inte.layer_percent(24, 0.5, False), 4)}} per cent, and 4 cells {{eval:inte.number(inte.layer_percent(4, 0.5, False), 4)}} per cent. With the magnetic loss matched it is {{eval:inte.number(inte.layer_percent(12, 0.5, True) / 100, 4)}} of the energy, a share of 2 parts in 10¹⁰: nothing is visible on the line, and the layer's depth lowers the share by orders of magnitude, to {{eval:inte.number(inte.layer_percent(24, 0.5, True) / 100, 3)}} at 24 cells and {{eval:inte.number(inte.layer_percent(4, 0.5, True) / 100, 3)}} at 4 ({{ref:fig:layer}}, below). What remains is the grid's own: the match of {{ref:eq:matched}} holds for the continuous equations, the grid solves them only approximately, and the loss rises in steps from one cell to the next, so a small part of the wave sees a change of impedance. Gradual grading, a quadratic or cubic rise, keeps that part small.[@johnson2021notes, 14–15]

::: figure layer
{{svg:inte.layer}}
Left: the share of a wave's energy returned by a sharp face at normal incidence against the loss s = $σ_e$/(ω ε₀), for a medium with the electric loss alone (amber; {{eval:inte.number(inte.face_reflection(1), 2)}} at s = 1, tending to 1) and with the magnetic loss matched (green; zero at every s). Right: $E_y$ along the first 200 cells of a line of 400, in a Gaussian pulse 4 cells wide released at the middle, at S = 0.5; the grey band is the layer, 12 cells deep. Grey: the half-pulse at step 300, on its way to the layer, the same for both layers. Amber, at step 450: with the electric loss alone, an inverted, broader pulse has come back. Green: with the matched loss, $E_y$ is zero on this scale. Below: the share of the pulse's energy each layer returns against its thickness, the loss rising as the cube of the depth to 0.5, at 4, 6, 8, 12, 16 and 24 cells; the electric loss alone falls from {{eval:inte.number(inte.layer_percent(4, 0.5, False) / 100, 2)}} to {{eval:inte.number(inte.layer_percent(24, 0.5, False) / 100, 2)}}, the matched layer from {{eval:inte.number(inte.layer_percent(4, 0.5, True) / 100, 2)}} to {{eval:inte.number(inte.layer_percent(24, 0.5, True) / 100, 2)}}.
:::

A plane is harder. A pulse on a plane spreads in every direction, and a wave that meets the layer at an angle θ enters a medium of index n = 1 + i s, the same impedance as the vacuum, so that the loss refracts it: sin $θ_t$ = sin θ / n. With equal impedances the reflection is, for either polarization up to its sign,

r = (cos θ − cos θ_t)/(cos θ + cos θ_t),  {#eq:oblique}

zero only at θ = 0. At s = 1 a sharp face returns {{eval:inte.number(100 * inte.oblique_reflection(30, 1), 2)}} per cent of the energy of a wave arriving at 30°, and {{eval:inte.number(100 * inte.oblique_reflection(60, 1), 3)}} per cent at 60°. The layer of this section has the same loss along each axis and holds the match at normal incidence. A pulse 7.95 cells wide on a plane, E across the plane, with the same layer of 12 cells, returns {{eval:inte.number(inte.layer_percent(12, 0.5, True, 7.952, 2), 3)}} per cent of its energy. The reading is an estimate: the energy that crosses a face of the region in both directions within one step is counted once, as the difference. What causes the 0.76 per cent is not established. The run does not separate the refraction at an angle from the corners of a plane's layers and the grid's dispersion, and the sharp face at 30° and 60° shows one mechanism without measuring its share of the reading. Berenger's layer, which treats the directions along the layer's normal and across it separately, in the split fields of Johnson's account, keeps the match at every angle.[@johnson2021notes, 3–4]

::: sim
`engine/tier11c_fields_that_move/layer_reflection.py`: `measure_reflection(axes, courant, layer, loss, width, polarization, grading, matched)` (assumption A11.41). A Gaussian pulse of standard deviation `width` cells is released from rest at the middle of a test grid whose every axis ends in the layer, and the same pulse on a reference grid with vacuum in place of the layer and conducting walls beyond reach of the run. Both grids step the same equations at the same places, so their difference is the field the layer adds, zero in the interior until something has come back. The energy flowing back into the interior is counted through its faces, from the two half-steps' equations, and the sum over the steps where it flows in, over the pulse's energy at the start, is the share returned (`returned`, a range from rounding that the code proves). On a line the interior is wide enough that nothing returned can leave before the run ends and the reading is the whole return; on a plane a face may see returned energy enter and leave in one step and counts the net, so the reading is an estimate. The book's `inte.layer_share` calls it; the plain sum of $E_y²$ and $c B_z²$ over the interior at step 600, `inte.layer_return`, differs from it by {{eval:inte.number(inte.layer_percent(12, 0.5, False) - 100 * inte.layer_return(12, 0.5), 2)}} points of the energy for the electric loss alone, {{eval:inte.number(100 * inte.layer_return(12, 0.5), 5)}} per cent against {{eval:inte.number(inte.layer_percent(12, 0.5, False), 5)}}, and for the matched layer reads {{eval:inte.number(inte.layer_return(12, 0.5, True), 4)}} against {{eval:inte.number(inte.layer_percent(12, 0.5, True) / 100, 4)}}: the plain sum counts the energy in the form of the sum of squares, and the reading counts it in the form the scheme keeps. A reading within the target of 1 per cent (`within_target`) is called absorbing, and `readings.layer_reflection(scene)` reports every absorbing grid of a scene with its range, its pulse width and whether it lies within the target; a layer above it is shown failing in the sandbox.

On a plane the reading for the 7.952-cell pulse, the wavelength of 100 MHz light over 2π on cells of 6 cm, is 0.7599 per cent for the matched layer and, by the same reading with the electric loss alone, 32.71 per cent (run 2026-10-08). The preset `RADIO_ANTENNA_RADIATES` puts a line of current, 1 A at 100 MHz, in a plane of 140 × 140 cells with this layer, and a probe 2 m from it. The far field's amplitude there, from the Hankel function of the line current's field, is 76.67 V/m; the probe reads 78.81 V/m over its last period at 40 ns, 2.8 per cent above it. On a grid of 260 × 260 cells, whose edge sends nothing back to the probe by 40 ns, it reads 81.76 V/m: 40 ns after the abrupt switch-on the wave is not yet steady. The layer's own return lowers the reading by 2.95 V/m, from 81.76 to 78.81. A layer of 24 cells on a grid of 164 reads 78.34 V/m: a deeper layer does not remove the return. With the electric loss alone the probe reads 73.20 V/m, 8.56 V/m below the reading without a return: that layer's larger return lowers it about three times as much. The energy the layer has drunk is `grid.absorbed`, read through Poynting's account (A11.44): at 40 ns the driver has given the field 4.57644 μJ for each metre of the wire, the plane holds 1.73320 μJ/m and the layer has drunk 2.84324 μJ/m, and the three agree to 5 × 10⁻²¹ J/m, inside the proven bound of 3.2 × 10⁻¹¹ J/m from the grid's rounding.
:::

## Conclusion {-}

Yee's scheme places E on the edges of each cell and c B on its faces, half a step apart in time, so that every difference is centred and the scheme is second order in space and time. Plane waves reveal everything else. Each obeys sin(ω dt/2) = S σ exactly; no wave grows if and only if S ≤ 1/√d, the condition whose necessity Courant, Friedrichs and Lewy proved in 1928 from the domains of dependence and whose sufficiency they proved by an energy identity; past it the checkerboard grows by (S√d + √(S²d − 1))² a step. Every wave runs slow except along a line at S = 1, by $π² (Σ n_a⁴ − S²)/(6N²)$ for N cells a wavelength, slowest along the axes; the shortest waves stand still, and trail a pulse as the ripples Yee saw in 1966. The discrete divergence of the discrete curl vanishes identically, so Gauss's law is kept to rounding; a discrete energy is kept exactly, which bounds the growth of every error and gives the engine one proven radius for its rounding. The engine proves the phase error of every wave and the error of a Gaussian pulse in vacuum; it estimates every other run by refinement, labelled; its absorbing layer, matched in its electric and magnetic loss, returns {{eval:inte.number(inte.layer_percent(12, 0.5, True) / 100, 2)}} of a short pulse's energy on a line and, estimated, {{eval:inte.number(inte.layer_percent(12, 0.5, True, 7.952, 2), 2)}} per cent on a plane, where the electric loss alone returned {{eval:inte.number(inte.layer_percent(12, 0.5, False), 2)}} per cent on the line; and its grid holds vacuum alone. {{ref:ch:20}} puts glass on the grid, and with it the question of what the dispersion relation proves in a medium.

## Problems

::: problem collocated conceptual
Suppose E and c B were both held at the nodes of a line, with the derivative replaced by the centred difference across two cells, (F(i + 1) − F(i − 1))/(2 ds). Find the factor this difference gives a plane wave, and show that the checkerboard, F(i) = (−1)^i, has zero difference everywhere. What does this mean for a grid's ability to see its shortest wave, and how does Yee's staggering avoid it?
::: shows
The factor i sin(k ds)/ds, zero at k ds = π: the checkerboard is invisible to the difference and decouples, two independent lattices; on the staggered grid the factor is 2i sin(k ds/2)/ds, largest at k ds = π.
:::

::: problem tm-dispersion derivation
On a plane holding $E_z$ with $c B_x$ and $c B_y$ (the engine's polarization "across"), write the two half-steps and derive the dispersion relation directly, without the vector identity. Show that it agrees with {{ref:eq:dispersion}} with σ² = sin²($k_x$ ds/2) + sin²($k_y$ ds/2).
::: shows
Faraday's for $c B_x$ and $c B_y$ from differences of $E_z$ along y and x, Ampère–Maxwell's for $E_z$ from both; substituting the plane wave, $4 sin²(ω dt/2) E_z = S² (κ_x² + κ_y²) E_z$ for the amplitudes.
:::

::: problem commute derivation
Prove {{ref:eq:commute}} on a periodic grid, and show that the proof of {{ref:eq:divcurl}} survives a cell side that changes from one cell to the next along an axis, each difference divided by its own side.
::: shows
Both orders give the four corner values with alternating signs; with unequal sides each difference is divided by its own side, and $δ_a(δ_b F/ds_b)/ds_a$ still commutes since $ds_b$ depends only on the b index: the identity needs a rectilinear grid, and a uniform one is not required.
:::

::: problem group-velocity derivation
Differentiate {{ref:eq:dispersion}} on a line to obtain {{ref:eq:group}}. Find the group velocity at N = 4 and S = 0.5, and the distance a group of such waves falls behind light over 95 steps.
::: shows
cos(ω dt/2) (dt/2) dω = S cos(k ds/2)(ds/2) dk; at N = 4, $v_g$/c = cos(π/4)/√(1 − 0.25 × 0.5) = 0.756; light runs 47.5 cells in 95 steps, the group 35.9, falling about 11.6 cells behind.
:::

::: problem yee-criterion derivation
Show that Yee's inequality √((Δx)² + (Δy)² + (Δz)²) > c Δt and {{ref:eq:cfl}} agree on a line and differ on a plane and in space; find the ratio of the steps they allow on a grid of cubes, and the growth per step of the checkerboard at Yee's longest step in space.
::: shows
On a line both give c Δt < Δx (Yee's strict); on a plane √2 Δx against Δx/√2, a ratio 2; in space √3 Δx against Δx/√3, a ratio 3. At S = √3, S√d = 3 and g = (3 + √8)² ≈ 34.
:::

::: problem resolution estimate
A simulation must carry a wave 100 wavelengths along an axis of a plane grid at S = 0.5 with a phase drift below 0.1 radian. Estimate the cells a wavelength it needs from {{ref:eq:anisotropy}}, and the number of cells and steps a square region of 100 wavelengths a side then requires.
::: shows
A phase error ε gives 2π × 100 ε radians, so ε < 1.6 × 10⁻⁴; N = π √(0.75/(6 × 1.6 × 10⁻⁴)) ≈ 88; 8800² ≈ 7.7 × 10⁷ cells and 100 × 88/0.5 = 17 600 steps.
:::

::: problem matched-layer derivation
Derive {{ref:eq:impedance}} from Maxwell's curl equations with an electric current $σ_e$ E and a magnetic current $σ_m$ H, and show that {{ref:eq:matched}} makes the layer's impedance equal the vacuum's at every frequency. What is the reflection at the face of a sharp layer with $σ_m$ = 0 and $σ_e$/(ω ε₀) = 1?
::: shows
For $e^{−iωt}$, −iωε₀E + $σ_e$ E = ∇ × H and −iωμ₀H + $σ_m$ H = −∇ × E give $ε₀(1 + iσ_e/(ωε₀))$ and $μ₀(1 + iσ_m/(ωμ₀))$; equal ratios cancel in Z. With $σ_m$ = 0, Z = Z₀/√(1 + i), and r = (Z − Z₀)/(Z + Z₀), |r|² ≈ 0.047 for the energy.
:::

::: problem layer-energy derivation
Show that the half-steps {{ref:eq:lossy-ampere}} and its Faraday counterpart, with α and β non-negative at every place, make H of {{ref:eq:layer-energy}} fall at each whole step by Σ (E′ + E) · α (E′ + E) + Σ (c B″ + c B) · β (c B″ + c B). Where does the proof use the grid's end, and what would an explicit loss, −2α Eⁿ in place of the mean, give?
::: shows
Dot the Ampère–Maxwell half-step with E′ + E and the Faraday half-step with c B″ + c B and add; the curl terms reduce, by Σ F · (δ × G) = Σ G · (δ × F), to S Σ [c B · δ × E − c B″ · δ × E′], which is minus the change of S Σ c B · δ × E. The symmetry holds on a periodic grid or between conducting walls, and the layer's ends are walls. An explicit loss gives the term 2α Eⁿ · (E′ + E), which has no sign: alone it makes E′ = (1 − 2α) E, which reverses the field at each step past α = ½ and grows it past α = 1, and the proof fails.
:::

::: problem layer-switch computational
Build the line of this section in the sandbox with `Scene.add_field_grid(..., boundary="absorbing", matched_layer=False)`, paint a Gaussian 4 cells wide at the middle, and read `readings.layer_reflection(scene)`; then set `matched_layer=True` and read it again. Compare each with the figure's reading at 12 cells, and explain the change in the sign of the returned pulse's integral.
::: shows
{{eval:inte.number(inte.layer_percent(12, 0.5, False), 4)}} per cent against {{eval:inte.number(inte.layer_percent(12, 0.5, True) / 100, 3)}}; the electric loss alone returns the pulse's integral inverted, −{{eval:inte.number(abs(inte.returned_integral(False)), 3)}} of the incident half's, the zero-frequency part reflected from a short circuit by {{ref:eq:face}}, and the matched layer returns almost none of it.
:::

::: problem blow-up computational
In the applet of {{ref:fig:courant-applet}}, set S = 1.01 and run. Read the step at which the largest |$E_y$| first passes 1 V/m above the pulse's own size, and compare it with the number of steps a growth of {{eval:inte.number(inte.growth_per_step(1.01), 4)}} a step takes to carry the unit roundoff, 1.1 × 10⁻¹⁶, to 1.
::: shows
ln(1/u)/ln g = 36.7/0.283 ≈ 130 steps; the applet's blow-up within some tens of steps of that, the seed being the rounding of the first steps, of the order of u times the pulse's size.
:::

::: problem divergence computational
With the engine's `YeeGrid` on a plane of 32 × 32 cells, paint a bump of $E_x$ and read `divergence()` before and after 100 steps; then paint the same field as `paint_swirl` of a potential and repeat. Explain both results from {{ref:eq:gauss-step}}.
::: shows
The bump's divergence unchanged to about 10⁻¹⁶, the charge kept forever; the swirl's divergence zero to about 10⁻¹⁶ before and after, by {{ref:eq:divcurl}}.
:::

## Further reading

- Kane S. Yee, "Numerical Solution of Initial Boundary Value Problems Involving Maxwell's Equations in Isotropic Media" (1966): six pages, the grid, its boundary condition and the first test run.
- R. Courant, K. Friedrichs and H. Lewy, "Über die partiellen Differenzengleichungen der mathematischen Physik" (1928), Part II, §§1 to 4; in English as "On the Partial Difference Equations of Mathematical Physics" (1967).
- Jean-Pierre Berenger, "A Perfectly Matched Layer for the Absorption of Electromagnetic Waves" (1994): the layer in place of a boundary condition; not read for this book.
- Allen Taflove and Susan C. Hagness, *Computational Electrodynamics*, 3rd ed. (2005), Chapters 2 to 4 and 7: the scheme, its stability and dispersion, and the perfectly matched layer.
- Steven G. Johnson, "Notes on Perfectly Matched Layers (PMLs)" (2021): the layer as a stretch of the coordinates into the complex plane, and its limits on a grid.
- Gerrit Mur, "Absorbing Boundary Conditions for the Finite-Difference Approximation of the Time-Domain Electromagnetic-Field Equations" (1981).
