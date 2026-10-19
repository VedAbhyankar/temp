# Flow

A drop of dye in a river spreads as it did in still water, and it also travels: released 2.5 mm upstream of a mark in a current of 1 mm/s, its centre should cross the mark 2.5 s later and stand half a millimetre past it after 3 s. The diffusion equation of {{ref:ch:29}} keeps the centre of the dye where it began, and so a second flux is wanted, the dye carried along with the water. Once the water moves, the water's own motion becomes the question. Water carries itself as it carries the dye, and it cannot be compressed, so a velocity carried along by itself must still leave every small volume with as much water as enters it. This chapter follows the dye in the stream to a scheme whose stability is set by where information comes from, reads that scheme as a random walk with a diffusion of its own, and then turns to a fluid that moves itself, where the pressure appears as the field that keeps the flow free of divergence. It ends at a box of fluid stirred by its lid, computed on three grids and set beside a reference solution.

::: sim
Every computed number in this chapter is worked out as the book is built, by the functions of `tools/book_figures/ch30.py` on `engine/tier13a_continuum/advection.py`, `projection.py` and `cavity.py`; the text reads each value from them. The cavity's three runs, about forty seconds of arithmetic, are kept by `simulation/run_cache.py` under the hash of the code they ran on.

{{session}}
>>> import math
>>> from book_figures import ch30
>>> from book_figures.ch0_marks import number, power_of_ten
{{/session}}
:::

## Dye carried by a current {#sec:advection}

Water moving at the speed u carries through each unit area in each unit time the dye in a column of length u, so the dye carried makes a flux u c. Joined to the conservation of {{ref:eq:29/conservation}}, with the flux u c in the place of Fick's, it gives the equation of {{define:advection}}:

∂c/∂t + u ∂c/∂x = 0.  {#eq:advection}

For a constant u its solution is the starting profile moved along: c(x, t) = c₀(x − ut). Differentiating checks it, since ∂c/∂t = −u c₀′ and ∂c/∂x = c₀′. Read another way, the value of c is the same along every line x − ut = constant in the plane of x and t; these lines are the equation's characteristics, and each carries one value of the starting profile forward at the speed u. Fick's flux and the current's flux add, and the two together give ∂c/∂t + u ∂c/∂x = D ∂²c/∂x², whose solution from a point is the Gaussian of {{ref:eq:29/gaussian}} with its centre at ut.

On the grid of {{ref:ch:29}}, the obvious step takes the centred difference for ∂c/∂x:

c_i′ = c_i − (C/2)(c_{i+1} − c_{i−1}),  C = u Δt/Δx.  {#eq:centred}

C is the Courant number{{index:Courant number}}, the fraction of a place the current crosses in one step. The centred step is unstable at every C. Its modes are pairs: the second difference of {{ref:ch:29}} left each cosine mode a cosine, but a first difference turns a cosine into a sine, so a cosine mode and the sine of the same phase θ must be followed together. For the pair (a, b) in $c_i = a cos(θi) + b sin(θi)$, the sum formulas give $c_{i+1} − c_{i−1} = 2 sin θ (b cos(θi) − a sin(θi))$, and one step maps

(a, b) ↦ (a − C sin θ · b, b + C sin θ · a).

The new pair's squared length is (a² + b²)(1 + C² sin²θ): each step stretches the pair by √(1 + C² sin²θ), {{eval:number(ch30.centred_growth(), 5)}} at C = ½ for the mode of θ = π/2, and turns it, so that every mode but the constant grows. A map of pairs that turns and stretches is a multiplication of the kind complex numbers make, and it will return in that form when a field of complex amplitude needs a step of its own ({{ref:ch:32}}).

## Where the value comes from {#sec:dependence}

The cure comes from asking where the new value should come from. The exact value at $x_i$ a step later is the value that was at $x_i − u Δt$, the foot of the characteristic through it. For u > 0 the foot lies upstream, within the stretch from $x_{i−1}$ to $x_i$ when C ≤ 1. The centred step reads both neighbours equally, upstream and downstream, and so draws on a place from which no information can come. The {{define:upwind scheme}} reads the place and its upstream neighbour only. In flux form, the face between places i and i + 1 carries the flux $u c_i$ taken from its upstream side, and each place changes by what crosses its two faces:

c_i′ = c_i − C (c_i − c_{i−1}),  u > 0.  {#eq:upwind}

The stencil of {{ref:eq:upwind}}, the two places it reads, holds the foot of the characteristic exactly when C ≤ 1 ({{ref:fig:dependence}}). That is the condition Courant, Friedrichs and Lewy set out in 1928 for any difference scheme: the domain of dependence of the scheme must hold that of the differential equation, or the scheme's solutions cannot converge to the equation's as the grid is refined, since the scheme is blind to the data on which the true value depends.[@courant1928partiellen, 61] {{index:Courant–Friedrichs–Lewy condition}} Interlude E met the same condition for light on the Yee grid; here the speed is the current's.

::: figure dependence
{{svg:ch30.dependence}}
The value at the ringed place a step ahead depends on the value at the foot of the characteristic, x − u Δt, drawn dashed in pink. The upwind stencil, in blue, reads the place itself and its upstream neighbour. Left: at C = 0.6 the foot, in green, lies between the two places the stencil reads. Right: at C = 1.4 the foot, in red, lies beyond the upstream neighbour, and no rule on those two places can recover the value it carries.
:::

The flux form keeps the dye. Each face's flux is subtracted from one place and added to the next, so on a periodic grid, where the last face wraps to the first place, the sum of the changes telescopes to zero and $Σ c_i Δx$ is kept to rounding. At C = 1 the step is $c_i′ = c_{i−1}$, an exact shift by one place. {{ref:fig:stream}} carries the drop of {{ref:ch:29}} for 3 s at 1 mm/s from its start 2.5 mm upstream. At C = 1 the centre arrives at 0.5 mm to within {{eval:number(abs(ch30.carried(1.0)[0]), 2)}} of a place, and the variance is unchanged to {{eval:number(abs(ch30.carried(1.0)[2]), 2)}} m²; at C = ½ the centre arrives to within {{eval:number(abs(ch30.carried(0.5)[0]), 2)}} of a place and the mass is kept to {{eval:number(abs(ch30.carried(0.5)[1]), 2)}} of its 1 kg/m². The drop at C = ½ has also spread, though no diffusion was asked of it.

::: figure stream
{{svg:ch30.stream}}
A drop carried 3 mm by a stream of 1 mm/s on the 20 µm grid of Chapter 29. Dashed grey: the drop at the start, centred 2.5 mm upstream. Blue: the upwind step alone at C = 1, an exact shift, which arrives with the starting shape. Amber: the upwind step alone at C = ½, which arrives at the same place, wider and lower. Dotted green: the upwind step at C = 1 split with Crank and Nicolson's diffusion at fluorescein's D, which spreads the drop as 3 s of diffusion would.
:::

::: sim
`advection.upwind_step` is {{ref:eq:upwind}} in flux form on a periodic grid (A13a.1.2), and refuses a step whose Courant number passes one on the line that checks it (A13a.1.1): asked for C = 1.2 it raises "{{eval:ch30.courant_refusal()}}". [A drop of dye carried by a stream](preset:DYE_IN_A_STREAM) runs the walkers of Chapter 29 with a drift of {{eval:number(ch30.stream_preset()[0], 2)}} mm/s beside the grid at C = {{eval:number(ch30.stream_preset()[1], 3)}} for {{eval:number(ch30.stream_preset()[2], 3)}} s; the speed is illustrative, a millimetre a second, with no measured river behind it.
:::

## The upwind step as a walk {#sec:numerical-diffusion}

The spreading at C = ½ is the step's own, and its size can be found exactly. Write the upwind step as $c_i′ = (1 − C) c_i + C c_{i−1}$. Each place keeps a share 1 − C of its dye and passes a share C one place downstream. Read the dye as a distribution of probability over the places, and one step adds to every grain of it an independent displacement: 0 with chance 1 − C and Δx with chance C. That is a step of a random walk. Its mean is C Δx = u Δt, so the centre moves at the current's speed; its variance is C Δx² − (C Δx)² = C (1 − C) Δx². The variances of independent steps add, so the variance of the drop grows at C (1 − C) Δx²/Δt per unit time, and since a diffusion grows it at 2D, the upwind step diffuses with

D_num = C (1 − C) Δx²/(2Δt) = u Δx (1 − C)/2,  {#eq:numerical-diffusion}

its {{define:numerical diffusion}}. The result holds for every profile and every C between 0 and 1, to every order: it is an identity of the step. Warming and Hyett reached its leading term by another road in 1974, expanding the step's values in Taylor series and reading off the differential equation the scheme solves more closely than the one it was built for, its modified equation $c_t + u c_x = (u Δx/2)(1 − C) c_{xx} + O(Δx²)$.[@warming1974modified] The walk gives the same coefficient without the series, and shows that the series' later terms, which shape the drop's tails, change no variance.

At C = ½ on the 20 µm grid, {{ref:eq:numerical-diffusion}} gives $D_num$ = {{eval:number(ch30.numerical_diffusion(), 3)}} m²/s, {{eval:number(ch30.numerical_diffusion() / ch30.D, 3)}} times fluorescein's own D. The run of {{ref:fig:stream}} grows the variance by {{eval:number(ch30.carried(0.5)[2], 4)}} m² in 3 s, which is $2 D_num$ × 3 s, a measured $D_num$ of {{eval:number(ch30.measured_diffusion(), 4)}} m²/s. The scheme meant to carry the dye spreads it twelve times faster than the dye spreads itself. At C = 1 the walk's step is certain, its variance zero, and the numerical diffusion vanishes; the stream's preset runs at C = 1 for that reason.

The physical diffusion is added by splitting the step: one upwind step, then one Crank and Nicolson step of the diffusion. Splitting two operators A = −u ∂/∂x and B = D ∂²/∂x² commits an error proportional to their commutator AB − BA, which vanishes when u and D are constants, since derivatives with constant coefficients commute. What remains is each sub-step's own error. At C = 1 the split run grows the variance by {{eval:number(ch30.carried(1.0, True)[2], 4)}} m² in 3 s, against 2Dt = {{eval:number(2 * ch30.D * 3, 4)}} m²; at C = ½ by {{eval:number(ch30.carried(0.5, True)[2], 4)}} m², against 2(D + $D_num$)t = {{eval:number(2 * (ch30.D + ch30.numerical_diffusion()) * 3, 4)}} m². The two diffusions, the physical and the numerical, add as variances of independent walks add.

::: sim
`advection.split_step` is one upwind step and one Crank–Nicolson step at the diffusion number of Chapter 29 (A13a.1.3); `tests/test_tier13a_advection.py` asks the measured $D_num$ within 5 per cent of {{ref:eq:numerical-diffusion}}, and the runs agree to rounding.
:::

## Water that carries itself {#sec:self}

The current so far was given. In a fluid the velocity is itself the field that moves, and each part of the fluid carries its own velocity along with it. On a plane the velocity is a vector field u(x, y) with components (u, v). Carried by itself, it changes at a fixed place by the advection of each component by the whole velocity, the term (u · ∇)u, whose x component is u ∂u/∂x + v ∂u/∂y.

Water's density hardly changes under the pressures of a river, and a flow of constant density is {{define:incompressible}}. The slab argument of {{ref:ch:29}}, taken over a small square of sides Δx and Δy with the mass flux ρu through its faces, gives the conservation of mass, ∂ρ/∂t + ∇ · (ρu) = 0; with ρ constant,

∇ · u = ∂u/∂x + ∂v/∂y = 0:  {#eq:incompressible}

as much water leaves each small square as enters it. The divergence{{index:divergence}} of {{ref:eq:incompressible}} is the quantity Chapter 9 met for the gravitational field, here the outflow of water per unit area.

Taylor and Green studied in 1937 a periodic array of eddies,

u = sin x cos y,  v = −cos x sin y,  {#eq:taylor-green}

on a box 2π on a side.[@taylor1937mechanism] Its divergence is cos x cos y − cos x cos y = 0 at every point. {{ref:fig:vortex}} draws it on 32 × 32 places, a spacing h = 2π/32, where its central divergence is {{eval:number(ch30.vortex()["painted"], 2)}} s⁻¹, the rounding of the sines.

Carry it one upwind step of itself, each component advected by the velocity, at a Courant number of ½ at its peak speed of 1. The step leaves a divergence of {{eval:number(ch30.vortex()["moved"], 3)}} s⁻¹. The carrying itself makes the divergence, and the size can be predicted. Write A for the matrix of the velocity's gradient, $A_{ij} = ∂u_i/∂x_j$. The divergence of the convective term is

∂_i (u_j ∂_j u_i) = (∂_i u_j)(∂_j u_i) + u_j ∂_j (∂_i u_i) = tr(A²) + u · ∇(∇ · u),

by the product rule, with a sum over the repeated indices. A velocity carried by itself alone, ∂u/∂t = −(u · ∇)u, therefore changes its divergence at the rate −tr(A²) − u · ∇(∇ · u). Where the divergence is zero the second term vanishes and the first does not. For the vortex, tr(A²) = 2 cos²x cos²y − 2 sin²x sin²y, which reaches 2 in size, so one step of length Δt = h/2 makes a divergence of about Δt × 2 = {{eval:number(ch30.trace_estimate(), 3)}} s⁻¹. The run's {{eval:number(ch30.vortex()["moved"], 3)}} s⁻¹ lies within 3 per cent of it; the difference is the upwind step's own error. Something must remove the divergence, at every step, and nothing in the advection does.

::: figure vortex
{{svg:ch30.vortex_field}}
The Taylor–Green vortex is free of divergence; one step of carrying itself gives it a divergence of about {{eval:number(ch30.vortex()["moved"], 2)}} s⁻¹. Left: the velocity of {{ref:eq:taylor-green}} on its periodic box of side 2π, an arrow at every second place, four eddies turning alternately. Right: the central divergence after one upwind step of the vortex by itself at C = ½, each place shaded by its size over the largest, pink where water leaves (a source) and blue where it gathers (a sink).
:::

## The pressure as a projection {#sec:projection}

On the periodic box every vector field w splits into a gradient and a part free of divergence,

w = ∇p + w_d,  ∇ · w_d = 0,  ∇²p = ∇ · w,  {#eq:helmholtz}

the {{define:Helmholtz decomposition}}, named for Helmholtz, whose memoir of 1858 on vortex motion separated the parts of a flow in this way.[@helmholtz1858integrale] The split exists once Poisson's equation ∇²p = ∇ · w has a solution, which on the periodic box it has whenever ∇ · w integrates to zero over the box; the divergence of a periodic field integrates to zero, since its integral over the box is the net flux through its boundary, whose opposite faces cancel. The two parts are orthogonal: integrating by parts over the box, with no boundary terms on a periodic box,

∫ ∇p · w_d dA = −∫ p ∇ · w_d dA = 0.

Subtracting the gradient is therefore a {{define:pressure projection}}: P w = w − ∇p keeps the part free of divergence and discards the part orthogonal to it, and applied twice it changes nothing more. {{ref:fig:helmholtz}} draws the vortex after its step, split in this way.

::: figure helmholtz
{{svg:ch30.helmholtz}}
The vortex after one step of carrying itself (left, grey) is the sum of a field free of divergence (middle, blue) and a gradient (right, pink, drawn ten times larger than the others), each an arrow at every fourth place. The gradient's largest arrow is {{eval:number(100 * ch30.gradient_share(), 2)}} per cent of the field's fastest, and it holds all of the divergence of the field on the left.
:::

The pressure in the equations of a fluid is this p. The equation of motion of a fluid of constant density ρ and kinematic viscosity ν, Newton's second law for each small parcel, is the Navier–Stokes equation,

∂u/∂t + (u · ∇)u = −∇p/ρ + ν ∇²u,  {#eq:navier-stokes}

and taking its divergence, with ∇ · u = 0 kept at all times, leaves ∇²p/ρ = −tr(A²): the pressure is the field whose gradient cancels the divergence the convective term makes. Chorin made this the method of computing a flow in 1968.[@chorin1968numerical] {{chronology:chorin1968-projection}} Step the velocity without the pressure, by its advection and its viscosity, to a provisional u*; solve ∇²φ = ∇ · u*; subtract ∇φ. The gradient term of {{ref:eq:navier-stokes}} over the step is then −∇φ, and φ is the pressure times Δt/ρ.

On the grid the divergence and the gradient are central differences, $(Du)_{ij} = (u_{i+1,j} − u_{i−1,j} + v_{i,j+1} − v_{i,j−1})/(2h)$ and $(Gp)_x = (p_{i+1,j} − p_{i−1,j})/(2h)$. The Laplacian to solve with must be their product L = DG, so that the projected field's divergence, D(u* − Gp) = Du* − Lp, is exactly the residual of the solve. Composed, DG reaches two places away:

(Lp)_ij = (p_{i+2,j} + p_{i−2,j} + p_{i,j+2} + p_{i,j−2} − 4p_ij)/(4h²).  {#eq:stride-two}

Its places fall into four classes by the parity of i and j, each a periodic grid of spacing 2h that the stencil never leaves ({{ref:fig:stencils}}). The central differences are skew: summing by parts on the periodic grid, Σ q (Gp) = −Σ (Dq) p, so D is minus the transpose of G and L = −GᵀG is symmetric with no positive eigenvalue. Its null space is the null space of G, the fields constant on each parity class, which G leaves unchanged and which the velocity does not feel. The right-hand side Du* sums to zero over each parity class, since its differences telescope there, so it lies in the range of L and the equation has a solution.

::: figure stencils
{{svg:ch30.stencils}}
The Laplacian made of the central divergence after the central gradient, {{ref:eq:stride-two}}, couples the ringed place to the four places two steps away along the axes. The places are coloured by their class (i mod 2, j mod 2); the stencil joins places of one colour only, so the grid splits into four grids of spacing 2h.
:::

The solve is iterative. Gauss–Seidel sweeps the grid, setting each $p_{ij}$ to the value that satisfies its own equation with its neighbours' latest values, and repeats until the largest residual is at most 10⁻¹² s⁻¹. On one parity class, a periodic grid of n/2 places a side, the slowest mode of Jacobi's iteration decays per sweep by $ρ_J = (1 + cos(4π/n))/2$, {{eval:number(ch30.jacobi_rate(), 5)}} at n = 32, and for matrices of this ordered kind Gauss–Seidel's factor is $ρ_J²$, {{eval:number(ch30.jacobi_rate() ** 2, 5)}}. From the step's {{eval:number(ch30.vortex()["moved"], 3)}} s⁻¹ to 10⁻¹² that rate predicts {{eval:round(ch30.gauss_seidel_sweeps())}} sweeps; the solve takes {{eval:ch30.vortex()["sweeps"]}}, fewer, since the slowest mode carries only part of the starting residual. After the projection the largest divergence is {{eval:number(ch30.vortex()["projected"], 2)}} s⁻¹. The pressure itself is fixed to within the residual divided by the least nonzero eigenvalue of −L, sin²(2π/n)/h², which with the residual's 2-norm at most n × 10⁻¹² bounds its error by {{eval:number(ch30.pressure_error_bound(), 2)}} in the 2-norm, apart from the null space.

::: sim
`projection.advect_self` carries each component by the velocity with the upwind step, checked against the Courant bound for each (A13a.1.1); `projection.solve_poisson` sweeps {{ref:eq:stride-two}} to the residual {{eval:power_of_ten(ch30.projection.PROJECTION_TOLERANCE)}} s⁻¹ and refuses after {{eval:"{:,}".format(ch30.projection.MAX_SWEEPS).replace(",", " ")}} sweeps (A13a.2.1); `projection.project` subtracts the gradient. [The Taylor–Green vortex, projected](preset:TAYLOR_GREEN_PROJECTED) reads the divergence before and after each projection at every tick. The first tick is the step of {{ref:fig:vortex}}, {{eval:number(ch30.vortex()["moved"], 2)}} s⁻¹ before and {{eval:number(ch30.vortex()["projected"], 2)}} s⁻¹ after; at the {{eval:ch30.vortex_preset()["ticks"]}}th, t = {{eval:number(ch30.vortex_preset()["time"], 3)}} s, the run reads {{eval:number(ch30.vortex_preset()["before"], 3)}} s⁻¹ before and {{eval:number(ch30.vortex_preset()["after"], 2)}} s⁻¹ after. The vortex has no viscous term in the Scene, so a Reynolds number is refused for it.
:::

## A box stirred by its lid {#sec:cavity}

A square box of fluid, its side L, has three walls at rest and a fourth, the lid, sliding along itself at the speed U. The lid drags the fluid beside it, the fluid drags its neighbours, and after a while a steady eddy fills the box, turning with the lid. The flow depends on one number, the {{define:Reynolds number}} Re = U L/ν, the ratio of the momentum the flow carries to the momentum its viscosity spreads. At Re = 100 the eddy is steady and smooth.

Walls change the grid. Fluid neither crosses a wall nor slides along it: the normal velocity at a wall is zero, and the tangential velocity is the wall's, zero at the fixed walls and U at the lid. The staggered grid of Harlow and Welch (1965) holds each component where its wall condition falls: u on the vertical faces of the cells, v on the horizontal faces, the pressure at the cells' centres ({{ref:fig:mac}}).[@harlow1965numerical] The normal component then sits on the wall itself and is set to zero there. The tangential component sits half a cell from the wall, and a ghost row beyond the wall holds the value whose mean with its neighbour is the wall's speed: minus the neighbour at a fixed wall, 2U minus the neighbour at the lid. The step is Chorin's: upwind advection and explicit viscosity to u*, Poisson's equation for the cell-centred φ with the mirrored ghosts at each wall, which is the condition of no normal gradient there, then the correction. The step is held at 0.9 of the explicit bound 1/(2U/h + 4ν/h²) that the upwind advection and the explicit viscosity set together, and the run is called steady when no face velocity changes faster than 10⁻³ per unit time.

::: figure mac
{{svg:ch30.cavity_mac}}
The walled cavity on a staggered grid, four cells a side drawn of the 16 to 32 used. Blue arrows: u on the vertical faces; green: v on the horizontal faces; grey dots: the pressure at the centres. The thick top edge is the lid, moving at U to the right. The walls' normal velocity is zero on the faces that lie on them; the ghosts beyond each wall set the tangential velocity there.
:::

Ghia, Ghia and Shin computed the cavity in 1982 by a multigrid method, at Re = 100 on a grid of 129 places a side, and tabulated the velocities along its centrelines; their table has since served as the reference for the problem.[@ghia1982high] {{chronology:ghia1982-cavity}} At Re = 100 the least u along the vertical centreline x = L/2 in their Table I is {{eval:ch30.ghia()[0]}} U at y = {{eval:ch30.ghia()[1]}} L.[^ghia] The table prints no uncertainty: it is a computation, and its error is that of its own grid.

[^ghia]: The two figures are read from the record GHIA_1982, which transcribes them from Table I of the paper; the transcription has not been checked against the printed page, and the comparison below rests on it.

Three grids, of 16, 24 and 32 places a side, run from rest to the steady criterion:

| Places a side | Steady at t, L/U | Steps | Least u on x = L/2, U | at y, L | Largest divergence, U/L |
|---|---|---|---|---|---|
| 16 | {{eval:number(ch30.cavity_run(16)["time"], 3)}} | {{eval:ch30.cavity_run(16)["steps"]}} | {{eval:number(ch30.cavity_run(16)["u_min"], 5)}} | {{eval:number(ch30.cavity_run(16)["y_min"], 4)}} | {{eval:number(ch30.cavity_run(16)["divergence"], 2)}} |
| 24 | {{eval:number(ch30.cavity_run(24)["time"], 3)}} | {{eval:ch30.cavity_run(24)["steps"]}} | {{eval:number(ch30.cavity_run(24)["u_min"], 5)}} | {{eval:number(ch30.cavity_run(24)["y_min"], 4)}} | {{eval:number(ch30.cavity_run(24)["divergence"], 2)}} |
| 32 | {{eval:number(ch30.cavity_run(32)["time"], 3)}} | {{eval:ch30.cavity_run(32)["steps"]}} | {{eval:number(ch30.cavity_run(32)["u_min"], 5)}} | {{eval:number(ch30.cavity_run(32)["y_min"], 4)}} | {{eval:number(ch30.cavity_run(32)["divergence"], 2)}} |

The least u is read at the vertex of the parabola through the three cell centres about the least value. Every grid falls short of the reference, the coarsest by a sixth. The cause is the upwind step's numerical diffusion, {{ref:eq:numerical-diffusion}} carried over to momentum: it adds a viscosity of about |u| h/2 in each direction to the fluid's own ν = 0.01. Near the lid, where |u| is about U, the added viscosity on 24 places is {{eval:number(ch30.numerical_viscosity(), 3)}}, twice the fluid's, and the effective Reynolds number there is near 33; in the eddy's core, where |u| is about 0.2 U, it is near 70. The grid computes a more viscous fluid than the one asked for, by an amount proportional to h.

An error that goes as a power of h can be removed. Suppose the least u on a grid of spacing h is f(h) = f₀ + K h^p, with f₀ the value of zero spacing. Three grids fix the three unknowns. The ratio of the differences between successive grids,

(f₁₆ − f₂₄)/(f₂₄ − f₃₂) = (h₁₆^p − h₂₄^p)/(h₂₄^p − h₃₂^p),  {#eq:richardson-ratio}

depends on p alone, and grows with p, so it fixes p by bisection; then f₀ = f₃₂ − (f₂₄ − f₃₂) h₃₂^p/(h₂₄^p − h₃₂^p). This is Richardson's estimate{{index:Richardson's estimate}} of Interlude B, with the order measured in place of assumed. The runs give the ratio {{eval:number(ch30.ratio_of_differences(), 4)}}, the observed order p = {{eval:number(ch30.richardson()[0], 3)}}, near the scheme's one and below it because the coarsest grid is not yet in the range where the leading term rules (the eddy's centre still moves down, from y = {{eval:number(ch30.cavity_run(16)["y_min"], 3)}} to {{eval:number(ch30.cavity_run(32)["y_min"], 3)}}), and the limit f₀ = {{eval:number(ch30.richardson()[1], 5)}} U. At order one exactly, from the two finer grids alone, the limit is {{eval:number(ch30.first_order_limit(), 5)}} U. The spread of the two limits, {{eval:number(ch30.limit_spread(), 2)}} U, is a labelled estimate of the limit's error: three grids determine p and f₀, and nothing in them measures the next term of the expansion. The limit lies {{eval:number(abs(ch30.richardson()[1] - ch30.ghia()[0]), 2)}} U from Ghia, Ghia and Shin's value, inside that estimate, and the finest grid alone is {{eval:number(abs(ch30.cavity_run(32)["u_min"] - ch30.richardson()[1]), 2)}} U, a tenth of the value, from the limit. {{ref:fig:centreline}} draws the profiles.

::: figure centreline
{{svg:ch30.cavity_centreline}}
The cavity's u along its vertical centreline at Re = 100 approaches the reference as the grid is refined, and Richardson's limit reaches it. Grey, amber and blue: the steady profiles on 16, 24 and 32 places a side, from u = 0 at the floor to the lid's U at the top. Pink dot: Ghia, Ghia and Shin's least tabulated u. Green bar: the three-grid limit of the least u at the observed order. The inset magnifies the region of the minimum, with each grid's vertex as a dot.
:::

At Re = 1000 the eddy's core thins and a first-order scheme's added viscosity of |u| h/2 must fall below the fluid's ν = 0.001, which asks h below about 0.002 near the lid: a grid of 500 places a side for the leading error alone. Each step's Poisson solve by over-relaxation costs about n sweeps of n² places, so the cost of a step grows as n³ and the number of steps per unit of time as n: from the 32-place grid to 512, a factor 16⁴ = 65 536 in work per unit of simulated time. The memory is small, three arrays of 512² numbers, six megabytes in binary64. The time is the obstacle, and a second-order advection, which removes the added viscosity's leading term, is the way past it.

::: sim
`cavity.step` is one projection step on the staggered grid with the ghosts of A13a.2.2, the Poisson solve by successive over-relaxation at ω = {{eval:number(ch30.cavity.SOR_OMEGA, 2)}} to a residual of {{eval:power_of_ten(ch30.cavity.PRESSURE_TOLERANCE)}} s⁻¹; `cavity.run_to_steady` applies the steady criterion of {{eval:power_of_ten(ch30.cavity.STEADY_TOLERANCE)}} s⁻¹ (A13a.2.2); `cavity.richardson` is {{ref:eq:richardson-ratio}} solved by bisection. The 32-place run takes {{eval:ch30.cavity_run(32)["steps"]}} steps to the criterion, which the tier's notes timed at 28.4 s of pure Python on one machine, the base of the estimate for Re = 1000. [The lid-driven cavity at Re = 100](preset:LID_DRIVEN_CAVITY) runs the 24-place grid in the Scene to its steady state, which `cavity.run_to_steady` on the same grid reaches at {{eval:number(ch30.cavity_run(24)["time"], 3)}} s after {{eval:ch30.cavity_run(24)["steps"]}} steps of {{eval:number(ch30.cavity_run(24)["dt"], 4)}} s, its arrows drawn from every face. The record GHIA_1982 is `simulation/datasets/cavity_ghia.py`, least count {{eval:power_of_ten(float(ch30.cavity_ghia.LEAST_COUNT_U))}} U in u and {{eval:power_of_ten(float(ch30.cavity_ghia.LEAST_COUNT_Y))}} L in y.
:::

## The fields so far {#sec:continua-end}

A concentration, a velocity and a pressure have each been held as a field: a number at every point, with an equation for its change, and on the grid a list of n numbers, or n² on a plane, standing for it. The grid's field has as many modes as it has places, and the continuum it approximates has infinitely many, of ever finer pattern. Viscosity and diffusion damp the fine modes of a fluid and of a dye, so the infinitely many cost nothing: their share of the motion decays faster the finer they are. A field in equilibrium at a temperature has no such damping. The modes of light in a closed box are counted like the modes of the grid, and the equipartition of {{ref:ch:21}} gives each its share of kT. A box of radiation with infinitely many modes then holds an infinite energy at any temperature, while a furnace's light is finite and has a colour. The radiation of a black cavity is where the next part begins.
