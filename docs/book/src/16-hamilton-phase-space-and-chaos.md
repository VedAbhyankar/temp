# Hamilton, phase space and chaos

{{ref:ch:15}} ended on two observations that Lagrange's equations do not explain. The bead on the fast hoop has an energy that the motor changes, and yet some combination of its kinetic and potential energies held steady through the whole run. And the chapter on the long run found that one integrator keeps an orbit's energy within a fixed band for as long as it runs, while another lets it drift away a little more on every turn, though both are accurate to the same order in the step. Both observations concern what a motion keeps, and both are answered by writing the same mechanics in a different set of variables: the coordinates together with their momenta. In those variables a state of the system is a point of a space, its motion is a flow of that space, and the conserved quantities and the integrators' long-run behaviour become statements about the flow's geometry. The stretch follows the logic: Hamilton's equations from Lagrange's, the theorem that ties each conserved quantity to a symmetry, Liouville's theorem on the flow, and the reason a step that respects the flow's geometry keeps the energy in a band. The same geometry then shows where prediction ends. Two double pendulums started a billionth of a radian apart part company within seconds, and an experiment of 1992 measured how fast.

::: sim
{{session}}
>>> from book_figures import ch01, ch16
>>> from book_figures.ch0_marks import number
{{/session}}

The computed numbers of this stretch are read as the book is built from `tools/book_figures/ch16.py`, on the runs of the presets of `simulation/presets/tier10.py` (`physics/analytical`), read through `simulation.run_cache` and `simulation.readings`, and the record CHAOS of `simulation/datasets/chaos.py`. Every pendulum hangs in the planet's pull at its surface, G M/R² = {{eval:number(ch16.ground_g(), 6)}} m/s² (A5.27).
:::

::: figure chronology
{{svg:ch16.chronology}}
The stretch's chronology, from Hamilton's general method of 1834 to Shinbrot's measurement of a double pendulum's chaos in 1992.
:::

## The momenta as coordinates {#sec:hamilton}

Lagrange's equations, {{num:eq:15/euler-lagrange}}, are n equations of the second order in n coordinates q₁, …, qₙ. The same motion can be written as 2n equations of the first order, if each rate q̇ₖ is replaced by a new variable. The variable that serves is the one {{ref:sec:15/turning}} met in turning axes, the momentum conjugate to qₖ,

pₖ = ∂L/∂q̇ₖ.  {#eq:momentum}

For one body in Cartesian coordinates with L = ½ m ẋ · ẋ − U(x), p = m ẋ, Newton's momentum. For a pendulum of mass m on a rod of length ℓ, with θ its angle from straight down, L = ½ m ℓ² θ̇² + m g ℓ cos θ and p = m ℓ² θ̇, the angular momentum about the pivot. In turning axes p is the momentum in the fixed axes, read in the turning ones, and differs from m ẏ.

Where the kinetic energy is a quadratic in the rates, as it is for every system of this book so far, equation {{num:eq:momentum}} is linear in the q̇, and it can be solved for them: q̇ is a function of q, p and t. Define the {{define:Hamiltonian}} as

H(q, p, t) = Σₖ pₖ q̇ₖ − L,  {#eq:hamiltonian}

with each q̇ₖ written as that function of q, p and t. This change of variables, from (q, q̇) to (q, p) with the function L exchanged for H, is a *Legendre transform*. Its consequences follow from the differential of H. Varying q, p and t, and writing dq̇ for the change of the rates that follows,

dH = Σ (q̇ₖ dpₖ + pₖ dq̇ₖ − ∂L/∂qₖ dqₖ − ∂L/∂q̇ₖ dq̇ₖ) − ∂L/∂t dt = Σ (q̇ₖ dpₖ − ṗₖ dqₖ) − ∂L/∂t dt,

since the terms in dq̇ cancel by equation {{num:eq:momentum}}, and ∂L/∂qₖ = d/dt (∂L/∂q̇ₖ) = ṗₖ by equation {{num:eq:15/euler-lagrange}}. Reading off the coefficients,

q̇ₖ = ∂H/∂pₖ,  ṗₖ = −∂H/∂qₖ,  {#eq:hamilton}

and ∂H/∂t = −∂L/∂t. These are *Hamilton's equations*{{index:Hamilton's equations}}. They bear the name of William Rowan Hamilton{{index:Hamilton, William Rowan}}, whose two essays of 1834 and 1835 on "a general method in dynamics" set out to reduce, in the words of the first essay's title, "the study of the motions of all free systems of attracting or repelling points ... to the search and differentiation of one central relation, or characteristic function".[@hamilton1834general; @hamilton1835second] {{chronology:hamilton1834}} Hamilton had come to dynamics from optics, where a single function of the ends of a ray gives every ray of a system; his characteristic function did the same for the paths of a system of bodies, and its derivatives with respect to the ends are the momenta of equation {{num:eq:momentum}}.

For the pendulum, θ̇ = p/(m ℓ²), and equation {{num:eq:hamiltonian}} gives

H = p²/(2 m ℓ²) − m g ℓ cos θ,  {#eq:pendulum-h}

the kinetic energy plus the potential energy. Hamilton's equations are θ̇ = p/(m ℓ²) and ṗ = −m g ℓ sin θ, the torque of the weight about the pivot. For a bob of 1 kg on 1 m let go at rest at 60°, H = −m g ℓ cos 60° = {{eval:number(ch16.kept()["Verlet"][0], 6)}} J.

The pair (q, p) is the state of the system: given both, Hamilton's equations give the rates of both, and so the whole future. The space of all such pairs is the system's {{define:phase space}}, of dimension 2n. The chapter on the long run drew the phase plane of one axis in the place and the velocity; Hamilton's form uses the momentum, and the difference matters as soon as the mass matrix depends on the coordinates, as the double pendulum's does ({{ref:sec:liouville}}). A motion is a curve in phase space, and every motion is one of a family of curves that fill it, one through each point, since one state has one future.

Where H does not depend on t, it is kept along every motion. Along a solution,

dH/dt = Σ (∂H/∂qₖ q̇ₖ + ∂H/∂pₖ ṗₖ) + ∂H/∂t = Σ (∂H/∂qₖ ∂H/∂pₖ − ∂H/∂pₖ ∂H/∂qₖ) + ∂H/∂t = ∂H/∂t,  {#eq:dhdt}

the general form of the result of the chapter on work and energy. For one degree of freedom a kept H draws the motions as its level curves. {{ref:fig:phase}} draws the pendulum's. Below the energy of the upright place, m g ℓ, the curves are closed: the pendulum swings. Above it they run across the whole circle of angles: the pendulum goes round and round. The curve between, through the upright place, is the *separatrix*; at the bottom its momentum is 2 √(g ℓ) m ℓ = {{eval:number(ch16.separatrix_momentum(), 4)}} kg m²/s for the 1 m pendulum, the least momentum that carries the bob over the top.

::: figure phase
{{svg:ch16.phase_portrait}}
The pendulum's phase portrait, for a bob of 1 kg on a rod of 1 m: its angle across, its angular momentum about the pivot up. The grey curves are levels of H: closed curves about the bottom, where the pendulum swings, and the open curves above and below, where it turns over and over. The dashed curve is the separatrix, at the energy of the upright place, which divides the two kinds of motion. The blue curve is the run of a bob let go at rest at 60°, one closed level curve.
:::

H is the energy T + U when the places of the bodies do not depend on t. When they do, it is another quantity, and this is the answer to the first question of {{ref:ch:15}}. The bead on the hoop turned at Ω has L = T₂ + T₀ − U, with T₂ = ½ m R² θ̇² the part quadratic in the rate and T₀ = ½ m R² Ω² sin² θ the part that holds no rate at all, from equation {{num:eq:15/hoop}}. Then p = m R² θ̇, p θ̇ = 2T₂, and

H = 2T₂ − (T₂ + T₀ − U) = T₂ − T₀ + U,  {#eq:jacobi-integral}

which differs from the energy T + U = T₂ + T₀ + U by 2T₀. L holds no t, since the turning hoop looks the same at every moment, so H is kept by equation {{num:eq:dhdt}}. Over the 5 s run of the fast hoop at 6 rad/s, the bead's energy T + U moves by {{eval:number(ch16.hoop_energy_change(), 3)}} J as the motor works on it, while H moves from {{eval:number(ch16.hoop_jacobi()[0], 7)}} J to {{eval:number(ch16.hoop_jacobi()[1], 7)}} J, by {{eval:number(ch16.hoop_jacobi()[1] - ch16.hoop_jacobi()[0], 2)}} J, against the run's own estimate of its truncation error of {{eval:number(ch16.hoop_jacobi()[2], 2)}} J: kept, within the declared error. The quantity is *Jacobi's integral*{{index:Jacobi's integral}}, after Carl Jacobi, who found its form for the restricted problem of three bodies in turning axes, where it is the conserved quantity of the Trojans of {{ref:sec:15/trojans}}.

::: sim
`hamiltonian.py` in `physics/analytical` forms p = ∂L/∂q̇ by one dual seed per rate and H = p · q̇ − L at q̇ = M⁻¹ (p − b), with M the mass matrix and b the part of p that holds no rate; H is T + U only where b = 0 (A10.5). The Systems panel lists each system's coordinates, momenta and H beside its start. [A bead climbs a spinning hoop](preset:BEAD_ON_A_SPINNING_HOOP) runs the hoop at 4 and 6 rad/s by the implicit midpoint rule.
:::

## Every symmetry keeps a quantity {#sec:noether}

The chapter on work and energy found that the energy is kept when the laws do not change with time, the chapter on momentum that the momentum is kept when they do not change from place to place, and the study of rotation that the angular momentum is kept when they do not change with direction. Each argument there was made for its own case. Lagrange's form makes them one theorem.

Let a family of changes of the coordinates, q → G_ε(q), depend on a parameter ε, with G₀ the identity, and let δq = ∂G_ε/∂ε at ε = 0 be the direction of the change. Suppose L is unchanged by the family to first order in ε, or changes by the rate of a function F(q, t) alone: δL = dF/dt. Along a motion, by the Euler-Lagrange equation ∂L/∂q = ṗ,

δL = Σₖ (∂L/∂qₖ δqₖ + ∂L/∂q̇ₖ δq̇ₖ) = Σₖ (ṗₖ δqₖ + pₖ d(δqₖ)/dt) = d/dt (Σₖ pₖ δqₖ),

so d/dt (Σ pₖ δqₖ − F) = 0, and

Q = Σₖ pₖ δqₖ − F  {#eq:noether}

is kept. A shift of one coordinate, δqₖ = 1 for that k, under which L does not change, keeps its momentum pₖ: if L does not depend on the place of the centre of mass, the total momentum is kept, as the chapter on momentum found. A turn about an axis, δx = n̂ × x for every body, keeps the angular momentum along n̂. A shift in time is the same argument with t among the coordinates, and keeps H of equation {{num:eq:hamiltonian}}, as equation {{num:eq:dhdt}} showed directly.

Emmy Noether{{index:Noether, Emmy}} proved the general theorem in 1918, in a paper Felix Klein presented to the Göttingen Society of Sciences on 26 July.[@noether1918] {{chronology:noether1918}} Her setting was wider than mechanics: integrals of a function of several independent variables and their derivatives, invariant under a group of transformations of ϱ parameters. Her first theorem states that if the integral is invariant under such a group, then ϱ independent combinations of the Lagrange expressions, the left sides of equation {{num:eq:15/euler-lagrange}}, become divergences; and that for one independent variable, the time of mechanics, these divergences are total derivatives, which gives "die Existenz von ϱ ersten Integralen", the existence of ϱ first integrals.[@noether1918, 238–239] "With these additional remarks," she wrote, "Theorem I contains all the theorems on first integrals known in mechanics and elsewhere."[@noether1918, 240] Her last section, headed "Eine Hilbertsche Behauptung", took up a question of David Hilbert's about the energy of general relativity, where the group is that of all changes of coordinates, and her second theorem showed that under such a group the conservation laws take another form.[@noether1918, 255] Mapped to equation {{num:eq:noether}}, her integral is the action of equation {{num:eq:15/action}}, her group of one parameter is the family G_ε, her Lagrange expressions are the Euler-Lagrange equations, and her first integral is Q. What carries over unchanged is the logic: a continuous symmetry of the action gives a conserved quantity, and the converse holds as well. What the modern form leaves aside is her second theorem, whose subject waits for the gravitation of Part X.

The theorem says which quantities a law keeps before any motion is computed: they are read from the form of L. It shows its force where a law is bent. Change the inverse square to an inverse cube, a pull F₀ (a/r)³ toward a centre. The Lagrangian in polar coordinates, L = ½ m (ṙ² + r² φ̇²) − U(r), still holds neither t nor φ, so H and p_φ = m r² φ̇ are still kept. A body started 1 per cent faster than the circular speed spirals out, and over 15 s its H moves by {{eval:number(ch16.bent_law()[1], 2)}} J from {{eval:number(ch16.bent_law()[0], 4)}} J and its p_φ by {{eval:number(ch16.bent_law()[3], 2)}} kg m²/s from {{eval:number(ch16.bent_law()[2], 3)}}, rounding alone. The inverse square keeps a third vector, the *eccentricity vector*{{index:eccentricity vector}} e = (p × L − m k r̂)/(m k), with L the angular momentum and k the strength of the pull: it points at the perihelion, its size is the orbit's eccentricity, and its being kept is why every bound orbit under the inverse square closes. Its symmetry is of a less visible kind, a symmetry of the motion in phase space with no counterpart in a change of place. Under the inverse cube nothing keeps it: the vector grows from {{eval:number(ch16.bent_law()[4], 3)}} at the start to {{eval:number(ch16.bent_law()[5], 4)}} after 15 s and turns by {{eval:number(abs(ch16.bent_law()[6]), 3)}}°. Under a pull r⁻²·¹ it survives as a slow turn: a nearly circular orbit's radius swings at ω_r = ω_φ √(3 − n), so its perihelion advances by 360°/√(3 − n) − 360° = {{eval:number(ch16.apse_turn(2.1), 5)}}° each orbit, and only the inverse square, n = 2, closes the orbit.

::: sim
`noether.py` decides each symmetry of a system's L by the slope of L along it, one dual seed in ε, in the proven arithmetic: a slope that is zero by L's form is a promise, one that holds zero within its range at the states checked is evidence, and one surely away from zero breaks the symmetry (A10.6). Each system's Noether table lists every symmetry, its verdict, and its quantity at the start and now beside the run's truncation estimate (A10.18). [A broken symmetry loses its law](preset:NOETHER_WITH_A_BENT_LAW) bends gravitation's power to 3 (A5.3) and names the bend on the row it withdraws; [Orbits in other universes](preset:INVERSE_CUBE_UNIVERSE) runs n = 2, 2.1 and 3 side by side, and `central.py` reads the eccentricity vector's Poisson bracket with H, zero within its range at n = 2 and surely away from zero at n = 2.1 (A10.13).
:::

## A cloud of states keeps its area {#sec:liouville}

A single motion is a curve in phase space. A set of motions, started from a small patch of states, is a patch carried along by the flow, and Hamilton's equations say something about it that no single motion shows. Write the flow as ẋ = f(x), with x = (q, p) and f = (∂H/∂p, −∂H/∂q) for one degree of freedom. Let J(t) be the Jacobian matrix of the map that carries each start to its place at time t, the matrix of the partial derivatives of the new coordinates with respect to the old. A small patch's area is multiplied by det J. Differentiating the map along the flow gives dJ/dt = A J, with A = ∂f/∂x the matrix of the flow's partial derivatives at the moving point. For a 2 × 2 matrix, det J = J₁₁J₂₂ − J₁₂J₂₁; differentiating each product with dJᵢⱼ/dt = Σₖ Aᵢₖ Jₖⱼ and collecting, the terms in A₁₂ and A₂₁ cancel and

d(det J)/dt = (A₁₁ + A₂₂) det J,  {#eq:jacobi-formula}

where A₁₁ + A₂₂ = ∂f₁/∂q + ∂f₂/∂p is the divergence of the flow. For Hamilton's flow the divergence is ∂²H/∂q∂p − ∂²H/∂p∂q = 0, since the mixed partial derivatives of one smooth function are equal. So det J stays at its starting value, 1:

the flow of Hamilton's equations keeps the area of every patch of phase space,  {#eq:liouville}

and in 2n dimensions, by the same argument with the trace of A, its volume. This is *Liouville's theorem*{{index:Liouville's theorem}}. Joseph Liouville{{index:Liouville, Joseph}} published the determinant's equation for the solutions of a system of differential equations in 1838, in a note on the variation of arbitrary constants.[@liouville1838note] {{chronology:liouville1838}} The patch's shape is free to change, and does; its area is fixed.

The theorem needs the momentum. In the variables (q, q̇) the double pendulum's flow has a divergence that is not zero, since its mass matrix depends on the angles and q̇ = M(q)⁻¹ p mixes the coordinates into the rates; the area in (q, q̇) changes as the pendulum swings, and the area in (q, p) does not.

Liouville's theorem gives a test of an integrator. Put a cloud of 64 states on an ellipse about the release of a 1 m pendulum at 60°, half-widths 0.2 rad in the angle and 0.6 kg m²/s in the momentum, and carry every state forward by one integrator ({{ref:fig:cloud}}). The cloud starts with an area of {{eval:number(ch16.clouds()["Verlet's cloud"][0], 6)}} J s, the area of the polygon through its 64 states. After 100 steps of 0.0319 s by Störmer–Verlet its area is {{eval:number(ch16.clouds()["Verlet's cloud"][1], 6)}} ± {{eval:number(ch16.clouds()["Verlet's cloud"][2], 2)}} J s, the radius being the run's estimate of the polygon's error, and the area is kept. After the same 100 steps by forward Euler it is {{eval:number(ch16.clouds()["Euler's cloud"][1], 4)}} J s, {{eval:number(ch16.clouds()["Euler's cloud"][1] / ch16.clouds()["Euler's cloud"][0], 4)}} times the start: Euler's step enlarges every patch, as it does for the harmonic pull, where each step multiplies area by 1 + ω² h².

::: figure cloud
{{svg:ch16.cloud_figure}}
A cloud of 64 states of a 1 m pendulum, on an ellipse about the release at 60° (dashed), carried 100 steps of 0.0319 s forward. Under Störmer–Verlet (blue) the cloud is drawn out and bent and keeps its area; under forward Euler (amber) it is stretched to {{eval:number(ch16.clouds()["Euler's cloud"][1] / ch16.clouds()["Euler's cloud"][0], 3)}} times its area.
:::

::: sim
`scene.add_phase_cloud` sets a cloud of states about a system's start and carries each by the system's own integrator; `cloud.py` reads the polygon's area with an estimate of its error, beside its start (A10.19). [A cloud of states keeps its area](preset:LIOUVILLE_BLOB) runs the two clouds of {{ref:fig:cloud}}.
:::

## Why a symplectic step keeps the energy {#sec:symplectic}

A step of an integrator is a map of phase space to itself, and the map can be asked the question that equation {{num:eq:liouville}} answers for the flow. A map of the phase plane whose Jacobian has determinant 1 at every point keeps area; in 2n dimensions the condition that extends it is Jᵀ Ω J = Ω, with Ω the matrix [[0, I], [−I, 0]] of n × n blocks, and a map that meets it is {{define:symplectic}}. For one degree of freedom the two conditions are one, since Jᵀ Ω J = (det J) Ω for a 2 × 2 matrix J. Störmer–Verlet's step, half a kick, a drift and half a kick, is a composition of maps each of determinant 1, and so symplectic, while forward Euler's is not.

Area kept has a consequence for the energy. For the linear oscillator, H = p²/(2m) + ½ k q² with ω² = k/m, the result can be made exact. Write x = ω h. One Verlet step is the linear map

q₁ = (1 − x²/2) q + (h/m) p,  p₁ = −k h (1 − x²/4) q + (1 − x²/2) p,  {#eq:verlet-linear}

of the form q₁ = a q + b p, p₁ = c q + a p, with determinant a² − b c = 1. For any such map the quadratic form b p² − c q² is invariant. Substituting, b p₁² − c q₁² = b (c q + a p)² − c (a q + b p)², in which the cross terms 2abc q p cancel, leaving (b c² − a² c) q² + (a² b − b² c) p² = (a² − b c)(b p² − c q²) = b p² − c q². With b = h/m and c = −k h (1 − x²/4), the invariant form divided by 2h is

H̃ = p²/(2m) + ½ k (1 − x²/4) q²,  {#eq:shadow-linear}

which Verlet keeps exactly, at every step, for as long as it runs. The energy H differs from it by ½ k (x²/4) q², which is never negative, and since ½ k (1 − x²/4) q² ≤ H̃,

0 ≤ H − H̃ ≤ H̃ x²/(4 − x²),  for ω h < 2.  {#eq:band}

The energy stays in a band about a kept quantity, of width proportional to h², and the band does not grow with the number of steps. A pendulum swinging through small angles is such an oscillator with ω = √(g/ℓ), and at a step of 0.05 s, ω h = {{eval:number(ch16.verlet_band()[0], 4)}}, the band of equation {{num:eq:band}} is {{eval:number(100 * ch16.verlet_band()[1], 3)}} per cent of H̃.

The same pendulum let go at 60°, where the small-angle oscillator is only an approximation, shows the three behaviours of {{ref:fig:integrators}} over 100 s at that step. Forward Euler's energy rises from the first step; it passes the energy of the upright place at {{eval:number(ch16.euler_over_the_top(), 3)}} s, after which the pendulum goes over the top, and it reaches {{eval:number(ch16.kept()["Euler"][1], 4)}} J at 100 s. RK4, of the fourth order, keeps the energy far better at first, but its error accumulates: the energy has fallen by {{eval:number(abs(ch16.kept()["RK4"][1] - ch16.kept()["RK4"][0]), 3)}} J, a share {{eval:number(ch16.kept()["RK4"][2], 2)}} of |H₀|, at 100 s, and it falls further in each swing, in proportion to the time. Störmer–Verlet, of the second order only, reaches a departure of {{eval:number(100 * ch16.kept()["Verlet"][2], 2)}} per cent of |H₀| in its first swing and stays within that band. The band is a little narrower than the linear oscillator's {{eval:number(100 * ch16.verlet_band()[1], 3)}} per cent at the same step, consistent with the pendulum's lower frequency at a wide swing, since the band grows as the square of ω h.

::: figure integrators
{{svg:ch16.integrators_figure}}
Three integrators on one pendulum of 1 m let go at 60°, stepped every 0.05 s for 100 s: the largest departure of the energy from its start so far, as a share of |H₀|, on a logarithmic axis. Forward Euler's (amber) grows without bound; RK4's (pink, dashed) grows in proportion to the time; Störmer–Verlet's (blue) reaches its band in the first swing and stays there.
:::

A kept band is one guarantee, and the accuracy of a motion is another. The Earth's orbit about the Sun, written in Hamilton's form with H = p_r²/(2m) + p_φ²/(2 m r²) − k/r, started at perihelion from the mean elements of J2000 and stepped every 4 days for 50 years, shows the two apart. The implicit midpoint rule, which is symplectic for every H, ends with the H of a body of 1 kg on the Earth's orbit moved by {{eval:number(ch16.kepler()["Earth, implicit midpoint"][1], 2)}} J of {{eval:number(abs(ch16.kepler()["Earth, implicit midpoint"][0]), 3)}} J; RK4 ends {{eval:number(ch16.kepler()["Earth, RK4"][1], 3)}} J away, and drifting. But the symplectic run's perihelion has turned by {{eval:number(ch16.kepler()["Earth, implicit midpoint"][2], 3)}}° in the 50 years, {{eval:number(ch16.kepler()["Earth, implicit midpoint"][2] / 50, 3)}}° a year, an error of its step of the order h², while RK4's has turned {{eval:number(ch16.kepler()["Earth, RK4"][2], 3)}}° in all. The real perihelion of the Earth and Moon's centre of mass advances {{eval:number(ch16.earth_perihelion_rate(), 6)}}° a century in JPL's mean elements, {{eval:number(ch16.earth_perihelion_rate() / 100, 3)}}° a year, under the pulls of the other planets, which the run leaves out.[^jpl] The symplectic step keeps the energy and turns the orbit {{eval:number(ch16.kepler()["Earth, implicit midpoint"][2] / 50 / (ch16.earth_perihelion_rate() / 100), 2)}} times faster than nature; the step must still be small enough that its error leaves the quantity asked for alone.

[^jpl]: E. M. Standish and J. G. Williams, "Approximate Positions of the Planets", JPL Solar System Dynamics, Table 1, the rate of the longitude of perihelion of the Earth-Moon barycentre, valid 1800 to 2050, as held in `simulation/datasets/files/jpl_approx_pos.txt`.

For a nonlinear H no quadratic form like equation {{num:eq:shadow-linear}} is kept exactly, and the pendulum's band is a measurement here, with no proof behind it. Why a symplectic step keeps a nonlinear H in a band for so long is the question of Interlude D.

::: sim
`integrators.py` holds forward Euler, RK4, Störmer–Verlet and the implicit midpoint rule; Verlet is refused where the mass matrix depends on the coordinates, as the double pendulum's does (A10.9), and the implicit midpoint rule is symplectic for any H. Each step's Jacobian is checked against Jᵀ Ω J = Ω entry by entry in the proven arithmetic (A10.7). `bands.py` proves the band of equation {{num:eq:band}} for a linear oscillator (A10.10). [Three integrators, one pendulum](preset:HAMILTONIAN_KEPT) and [The Earth's orbit in Hamilton's form](preset:KEPLER_IN_HAMILTONS_FORM) are the runs of this section.
:::

## Where prediction ends {#sec:chaos}

Hamilton's equations give a state's whole future, and Liouville's theorem says that the flow neither crowds states together nor spreads them apart in area. Neither says that nearby states stay near. A patch can keep its area while being drawn out along one direction and squeezed along another, as the Verlet cloud of {{ref:fig:cloud}} was drawn out in a few steps. Where the drawing out goes on at a steady exponential rate, the motion is {{define:chaos|chaotic}}.

Henri Poincaré{{index:Poincaré, Henri}} met such motions in the problem of three bodies, in the memoir of 1890 that the chapter on the long run cited, and he studied them with an instrument that reduces a flow to a map: mark the state each time the motion crosses a fixed surface in phase space, in one direction, and follow the marks.[@poincare1890] For a system of two degrees of freedom whose H is kept, the states of one energy fill a three-dimensional surface in the four-dimensional phase space, and a crossing of a further surface leaves two numbers: a {{define:Poincaré section}} is a plane of marks. A motion confined to a torus, as a regular motion of two degrees of freedom is, leaves its marks on a closed curve. A chaotic motion scatters them over a region.

The double pendulum of {{ref:ch:15}} shows both. Let two copies go at rest from 120°, both rods, the second copy's upper rod 10⁻⁹ rad further round ({{ref:fig:twins}}). For two seconds the copies move as one: their separation in the space of angles is {{eval:number(ch16.twins()[0], 3)}} rad at 2 s. At 10 s it is {{eval:number(ch16.twins()[1], 3)}} rad, and at 15 s {{eval:number(ch16.twins()[2], 3)}} rad, as large as the swing itself. Between 2 and 10 s the separation grew by the factor e^(8λ) with

λ = ln(separation at 10 s / separation at 2 s)/(8 s),  {#eq:lyapunov}

{{eval:number(ch16.twins()[3], 3)}} s⁻¹ in this run, the largest {{define:Lyapunov exponent}} of the motion. A start known to 10⁻⁹ rad gives a prediction good for about ln(10⁹)/λ = {{eval:number(ch16.twins()[4], 3)}} s, and each further factor of ten in the start's precision buys only ln 10/λ = {{eval:number(2.302585092994046 / ch16.twins()[3], 2)}} s more. Released at 10° the same pendulum is regular, and its exponent tends to zero as the run lengthens.

::: figure twins
{{svg:ch16.twins_figure}}
Two double pendulums let go at 120°, one 10⁻⁹ rad further round: the separation of their angles against time on a logarithmic axis (blue), and the exponential e^(λt) fitted between 2 and 10 s (pink, dashed). The separation grows at the steady rate until it is as large as the swing, near 15 s, and can grow no more.
:::

The sections of the two releases make the difference visible ({{ref:fig:sections}}). Mark the lower rod's angle and momentum each time the upper rod passes straight down moving to the right. In 40 s the pendulum from 10° leaves {{eval:ch16.sections()["Section, regular"][0]}} marks on one small closed curve, θ₂ between {{eval:number(ch16.sections()["Section, regular"][1], 3)}} and {{eval:number(ch16.sections()["Section, regular"][2], 3)}} rad, and its twin is still {{eval:number(ch16.section_twin_gaps()[0], 2)}} rad away at the end. The pendulum from 120° leaves {{eval:ch16.sections()["Section, chaotic"][0]}} marks over the whole circle of θ₂, with p₂ from {{eval:number(ch16.sections()["Section, chaotic"][3], 3)}} to {{eval:number(ch16.sections()["Section, chaotic"][4], 3)}} kg m²/s, and its twin ends {{eval:number(ch16.section_twin_gaps()[1], 3)}} rad away, many turns apart.

::: figure sections
{{svg:ch16.sections_figure}}
Poincaré's section of the double pendulum: the lower rod's angle and momentum each time the upper rod passes straight down moving to the right, over 40 s. Left, magnified, the release at 10°: the marks lie on one small closed curve, a regular motion. Right, the release at 120°: the marks scatter over the whole circle of angles, a chaotic one.
:::

A chaotic run puts the book's own standard under strain. The integrator's error at each step is one more small difference of the start, and the exponent amplifies it like any other: the run's estimate of its truncation error grows at the same rate as the twins' separation. Past the horizon the run has parted from the motion of its own start. Each run is still an exact motion of the step's map, and whether some exact motion of the flow from a nearby start stays close to it for the whole run, the question of *shadowing*, has been proved for some systems and is open for most; the run's statistics, such as how often the lower rod turns over, are what a chaotic run can be trusted to give.

The exponent of a real double pendulum has been measured. Troy Shinbrot{{index:Shinbrot, Troy}}, Celso Grebogi, Jack Wisdom and James Yorke built two machined double pendulums and released them again and again, as nearly as they could from one start, about 141.7° and 169.8° in their first trial.[@shinbrot1992chaos] {{chronology:shinbrot1992}} {{experiment:shinbrot1992-pendulum}} They read the angles from strobe photographs at 25 frames a second, fitted the separation between the trials of each pair to e^(λt), and combined ten pairs into a weighted average, its uncertainty the standard error of that average: λ = {{eval:number(ch16.shinbrot()[0], 2)}} ± {{eval:number(ch16.shinbrot()[1], 2)}} s⁻¹. Their idealized model of the same apparatus gave {{eval:number(ch16.shinbrot()[2], 2)}} ± {{eval:number(ch16.shinbrot()[4], 1)}} s⁻¹, the ± the model's own spread as they print it. A model's error and a measurement's are independent, so the two standard uncertainties add in quadrature, √({{eval:number(ch16.shinbrot()[1], 2)}}² + {{eval:number(ch16.shinbrot()[4], 1)}}²) s⁻¹ = {{eval:number(ch16.shinbrot()[5], 3)}} s⁻¹, and the model stands {{eval:number(ch16.shinbrot()[3], 2)}} of these from the measurement: it {{eval:ch16.shinbrot()[6]}}. Their exponent is larger than the {{eval:number(ch16.twins()[3], 3)}} s⁻¹ of the 1 m pendulum of the runs above. An exponent scales as √(g/ℓ) between pendulums of one shape, and the paper as read here prints no moments of inertia from which the run could be scaled to their apparatus, so the two numbers are set side by side and left uncompared. What their measurement establishes is that the separation of real releases grows exponentially at the rate their model computes: the limit on prediction belongs to the pendulum itself.

::: sim
`scene.add_twin` starts a copy of a system with one coordinate moved by a given amount and logs the separation step by step (A10.20); `chaos.py` reads the exponent by Benettin's renormalization as well, a twin set back to a small separation at fixed intervals and the logarithms of its growth averaged.[@benettin1980lyapunov] `scene.add_section` marks the crossings, each the root of the step's interpolant of order five in Hermite's form, its window the distance to the cubic's root (A10.14). [Twin double pendulums part](preset:DOUBLE_PENDULUM_TWINS) and [Chaos measured on Poincaré's sections](preset:DOUBLE_PENDULUM_SECTIONS) are the runs of {{ref:fig:twins}} and {{ref:fig:sections}}; Shinbrot's figures are the record CHAOS of `simulation/datasets/chaos.py`.
:::

The pendulum's chaos leaves a question about the integrator that the linear oscillator answered and the pendulum did not. Verlet held the pendulum's energy within {{eval:number(100 * ch16.kept()["Verlet"][2], 2)}} per cent for 100 s, a band that equation {{num:eq:band}} proves only for a linear force. If a symplectic step follows, for a nonlinear H, the exact flow of some nearby Hamiltonian, then it keeps that Hamiltonian, and the true H stays in a band about it for as long as the nearby one is close: Interlude D constructs it.

## Further reading

- W. R. Hamilton, "On a General Method in Dynamics", *Philosophical Transactions* 124 (1834), 247–308, and "Second Essay on a General Method in Dynamics", 125 (1835), 95–144.
- E. Noether, "Invariante Variationsprobleme", *Nachrichten der Königlichen Gesellschaft der Wissenschaften zu Göttingen* (1918), 235–257.
- H. Poincaré, "Sur le problème des trois corps et les équations de la dynamique", *Acta Mathematica* 13 (1890), 1–270.
- T. Shinbrot, C. Grebogi, J. Wisdom and J. A. Yorke, "Chaos in a Double Pendulum", *American Journal of Physics* 60 (1992), 491–499.
- E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed. (Springer, 2006), chapters I, VI and IX: symplectic maps and the energy they keep.
- MIT 8.223, Classical Mechanics II (Matthew Evans), lectures 15 and 16: Hamilton's equations and Poisson brackets; MIT 8.09, Classical Mechanics III (2014), chapter 7: chaos and nonlinear dynamics.
