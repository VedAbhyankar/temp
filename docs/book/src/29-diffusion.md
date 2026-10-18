# Diffusion

A drop of fluorescein, the yellow-green dye of a highlighter, released at one point in still water at 25 °C, spreads. After a quarter of an hour its colour reaches about a millimetre to either side, and the profile of the dye along any line through the release, darkest at the centre and fading outwards, has the shape of the bell curve. Perrin's grains in {{ref:ch:22}} spread the same way, and the same law governs both: each molecule of dye is a walker kicked by the water, and the mean square of its displacement along an axis grows as 2Dt. The question this chapter asks looks modest. How is the profile of the dye to be computed, to one per cent, at every place and time? Following it leads from counting walkers to a quantity defined at every point of space, a field of matter; to Fick's law of 1855, which Fick found by analogy with heat; to the passage from the walk to a differential equation, with the error of the passage bounded; and to the arithmetic of a grid, where a step that is too long makes a computation explode, and where Crank and Nicolson's average of 1947 takes steps of any length.

::: sim
Every computed number in this chapter is worked out as the book is built, by the functions of `tools/book_figures/ch29.py` on `engine/tier13a_continuum/diffusion.py` and the preset [a drop of dye spreading in water](preset:DYE_SPREADS), which the Scene runs to 250, 500 and 1000 s; the text reads each value from them.

{{session}}
>>> import math
>>> from book_figures import ch29
>>> from book_figures.ch0_marks import number
{{/session}}
:::

## The profile that the walkers cannot give {#sec:walkers}

The straightforward way to compute the profile follows the dye molecule by molecule. Release N walkers at the origin; give each, every interval, a Gaussian step whose variance is 2D times the interval, as Einstein's walk prescribes; and at the time of interest count how many lie in each bin of a ruler laid along the axis. The count in a bin, divided by N and by the bin's width, estimates the concentration there. Fluorescein's diffusion coefficient in water at 25 °C, as Culbertson, Jacobson and Ramsey measured it in a microfluidic channel, is D = 4.25 × 10⁻¹⁰ m²/s.[@culbertson2002diffusion] After 1000 s the spread √(2Dt) is {{eval:number(ch29.spread_mm(1000), 4)}} mm, and the closed form's peak, for a release of unit mass, is {{eval:number(ch29.peak(1000), 4)}} per metre.

{{ref:fig:walkers}} counts ten thousand such walkers after 1000 s, in bins a quarter of the spread wide. The bars wander about the bell curve, and the worst of the bins that hold at least a tenth of the fullest bin's share is off by {{eval:number(ch29.worst_bin(1000), 2)}} per cent. At 250 s the same rule finds {{eval:number(ch29.worst_bin(250), 3)}} per cent, and at 500 s {{eval:number(ch29.worst_bin(500), 3)}} per cent. The walkers move by the correct law: their mean square place after 1000 s is {{eval:number(ch29.walkers_mean_square(1000), 4)}} m², against 2Dt = {{eval:number(2 * ch29.D * 1000, 3)}} m². Their profile is ten times worse than the one per cent the question asks for.

::: figure walkers
{{svg:ch29.walkers_and_field}}
Ten thousand walkers give the profile of a drop of fluorescein after 1000 s to about ten per cent; a field on a grid gives it to a few parts in a hundred thousand. The blue bars are the walkers counted in bins a quarter of the spread wide, divided by the count and the bin's width; the grey whiskers on each are one binomial standard deviation of its count. The dashed pink line is the closed form at 1000 s, the Gaussian of variance 2Dt that the walkers sample. The green line is the concentration on a grid of 1000 places 20 µm apart; a grid cannot hold a point, so it starts from the closed form fifty seconds after the release, and the dotted violet line is the closed form at 1050 s, which the green line covers at this scale.
:::

The size of the error follows from counting. Each walker lands in a given bin or outside it, independently of every other, with a chance p fixed by the law of the walk. The count n in the bin is then the sum of N independent numbers each 1 with chance p and 0 otherwise. Each has mean p and variance p(1 − p), since its square equals itself and so its mean square is p. Means add, and so do the variances of independent numbers, so

⟨n⟩ = N p,  ⟨(n − N p)²⟩ = N p (1 − p).  {#eq:binomial}

The relative standard deviation of the count is the square root of the variance over the mean:

σ_n/⟨n⟩ = √((1 − p)/(N p)).  {#eq:binomial-noise}

At ten thousand walkers the fullest bin, which holds a share p = {{eval:number(ch29.fullest_share(), 3)}} of them, has a relative noise of {{eval:number(ch29.noise_at_centre(), 3)}} per cent; the least-filled bin the rule admits, near two spreads out, has {{eval:number(ch29.noise_at_edge(), 3)}} per cent. The worst of seventeen bins, each with its own noise, lies near the worst single noise, and the {{eval:number(ch29.worst_bin(1000), 2)}} per cent of the run is what {{ref:eq:binomial-noise}} leads one to expect. The noise falls only as the square root of N. To bring that edge bin to one per cent needs (1 − p)/(p × 10⁻⁴) walkers, {{eval:number(ch29.walkers_for_one_percent(), 2)}}, a hundred times more than the run has, and a profile to a tenth of a per cent would need a hundred times more again. {{ref:fig:count}} sets the worst bin of runs from thirty to ten thousand walkers beside {{ref:eq:binomial-noise}}.

::: figure count
{{svg:ch29.worst_against_count}}
The walkers' error falls as one over the square root of their number, and stays far above one per cent at the ten thousand walkers the Scene allows. The blue dots are the worst bin at 1000 s of six seeded runs, with 30, 100, 300, 1000, 3000 and 10 000 walkers; the dashed pink line is the binomial noise of the least-filled admitted bin, {{ref:eq:binomial-noise}}, which falls with slope −½ on these logarithmic axes. The green line is the largest error of the grid's profile at the same time, in the same units.
:::

The trouble lies in the computation, and nature has none of it. A microlitre of a millimolar solution of fluorescein holds {{eval:number(ch29.drop_molecules(), 2)}} molecules. For a bin holding a tenth of them, {{ref:eq:binomial-noise}} gives a relative noise of about 10⁻⁷: the real drop has a profile, smooth to seven figures, which a computer that follows its molecules cannot reach. The profile is an object of its own. The next step is to say what it is.

::: sim
`Scene.add_brownian_grains` draws each walker's step from the Scene's seeded stream by Box and Muller's transformation (A12.89), at most 10⁴ walkers to a system; [a drop of dye spreading in water](preset:DYE_SPREADS) runs 10 000 of them, seed 13, marked every 250 s. Their radius, 0.577 nm, is the one whose Einstein relation, D = kT/(6πηa) with η = 0.89 mPa s, returns fluorescein's D: {{eval:number(ch29.stokes_radius_nm(), 4)}} nm. The runs of {{ref:fig:count}} are the same Scene call with seed 29 and one interval of 1000 s. `tests/test_tier13a_diffusion.py` holds the trigger: with seed 1 the worst bin is 12.1 per cent, and the test asking for one per cent is kept as an expected failure.
:::

## A quantity at every point {#sec:concentration}

The bins of {{ref:fig:walkers}} hold walkers, and the walkers are things. The concentration they estimate is a different kind of quantity. Take a small volume ΔV about the point x at the time t, and the mass Δm of dye inside it. The ratio Δm/ΔV depends on the size of the volume in two ways. A volume too large averages over the profile's own variation: its ratio is the mean over a stretch where the concentration changes. A volume too small holds a few molecules, and its ratio jumps by the mass of one molecule over ΔV each time one enters or leaves. Between the two lies a range of sizes over which the ratio is steady, and its value there is the {{define:concentration}} c(x, t), a mass per unit volume in kilograms per cubic metre.

The range exists when the two scales are far apart. For the drop after 1000 s the profile changes over its spread, about a millimetre; a cube a micrometre on a side, a billionth of a cubic millimetre, then averages over a part in a thousand of the spread. A millimolar solution puts 6.0 × 10¹⁷ molecules in a cubic millimetre, and so about 6 × 10⁸ in that cube, whose count fluctuates by one part in √(6 × 10⁸), 4 × 10⁻⁵. Both errors are small together. The concentration is then a field{{index:field}} of matter: a number attached to every point, which changes with place and time and carries no molecule's identity. The step from counted things to a field is the step of {{ref:ch:14}}, where a chain of masses became a string, here taken for matter that wanders; and it has the same kind of criterion, a ratio of two lengths, the size of the volume against the scale of the variation on one side and the spacing of the molecules on the other.

A field needs its own law. Walkers move each by its own kicks, and their law is Einstein's. A concentration has no kicks. What it has is a flow: dye crossing each surface from the side where there is more to the side where there is less. The {{define:flux}} J through a surface is the mass of dye that crosses a unit area of it in a unit time, counted positive along the surface's normal, in kilograms per square metre per second. {{ref:fig:slab}} draws the two pictures side by side for one slab of the line: the walkers counted between two planes, and the concentration with the flux through each plane.

::: figure slab
{{svg:ch29.slab}}
The same slab of water between the planes at x and x + Δx, counted and as a field. Left: walkers, each a molecule, inside and outside the slab; the slab holds N of them. Right: a concentration c(x, t) shaded by its value, darker where it is larger, and the flux J through each face, drawn as an arrow whose length is its size; the flux in at x exceeds the flux out at x + Δx, so the slab gains dye.
:::

The amount of dye in the slab can change only by what crosses its faces, since the dye is neither made nor destroyed. With A the area of a face and the slab running from x to x + Δx,

d/dt ∫_x^{x+Δx} c(x′, t) A dx′ = A J(x, t) − A J(x + Δx, t).  {#eq:slab}

Divide by A Δx and let Δx shrink. On the left, by the mean value theorem for integrals, the integral divided by Δx is c at some point between x and x + Δx, which tends to c(x, t) for a continuous c; on the right, the difference quotient tends to −∂J/∂x where J has a derivative. The result is the conservation of the dye in the form of a field:

∂c/∂t + ∂J/∂x = 0.  {#eq:conservation}

The conservation law {{ref:eq:conservation}} holds for any substance that is conserved and carried by a flux. It says nothing about what makes the flux, and that was the question Graham and Fick took up.

## Graham's jars and Fick's tube {#sec:fick}

Thomas Graham{{index:Graham, Thomas}}, the chemist of Glasgow and London, measured how fast salts left their solutions. Fick later described the method. Graham filled two bottles of the same size and shape up to the neck, which had a radius of 1.25 English inches, with the solution to be tested, filled the neck itself with clear water, sank the whole bottle in a vessel of water, and after a set time measured how much of the salt had passed out into the vessel.[@patzek2014fick2, 211] He compared salts by these amounts, and reported in the Bakerian Lecture of 1850 that liquids diffuse about a thousand times more slowly than gases and that the rate falls with time.[@graham1850diffusion; @philibert2006century, 2] {{chronology:graham1850-liquids}} The amounts depended on the bottle, the neck and the time together, and Graham gave no law from which they could be computed for another vessel.

Adolf Fick{{index:Fick, Adolf}}, a physiologist of twenty-six working in Carl Ludwig's laboratory at Zürich, supplied the law. His paper of 1855 opens on that omission: "A few years ago, Graham published an extensive investigation on the diffusion of salts in water", and "in such an exceedingly valuable and extensive investigation, the development of a fundamental law, for the operation of diffusion in a single element of space, was neglected, and I have therefore endeavoured to supply this omission."[@fick1855liquid, 30; quoted by @philibert2006century, 3] {{chronology:fick1855-diffusion}} He took the law from heat. "It was quite natural to suppose", he wrote, "that this law for diffusion of a salt in its solvent must be identical with that according to which the diffusion of heat in a conducting body takes place; upon this law Fourier founded his celebrated theory of heat, and it is the same that Ohm applied … to the conduction of electricity."[@philibert2006century, 3] In a vertical vessel of section Q he took a layer between the heights x and x + dx, of concentration y, and wrote the salt that passes from it to the next layer in the time dt as

−k Q (dy/dx) dt,  {#eq:fick-own}

with k "a constant dependent upon the nature of the substances".[@philibert2006century, 3] {{index:Fick's law}}

In the modern form the salt crossing a unit area in a unit time is the flux, Fick's y is the concentration c and his k the diffusion coefficient D, and {{ref:eq:fick-own}} divided by Q dt reads

J = −D ∂c/∂x,  {#eq:fick}

{{define:Fick's law}}. The map carries Fick's statement over unchanged: the flux runs down the gradient in proportion to it. Two things have been reinterpreted. Fick pictured the salt and the water attracting each other's particles unequally, and his law was a rule about those attractions; the modern law is a statement about the mean of many random walks, and its D is Einstein's kT/ζ. And Fick's k was a constant of the pair of substances, where the modern D of a salt in water depends on the concentration itself, so that {{ref:eq:fick}} with one D holds for a dilute solute, the dye of this chapter, and to a few per cent for strong brine. What the modern form adds is the vector form for three dimensions, J = −D ∇c, the flux along the steepest descent of the concentration.

Joined to the conservation {{ref:eq:conservation}}, Fick's law gives, for a constant D,

∂c/∂t = D ∂²c/∂x²,  {#eq:diffusion}

the {{define:diffusion equation}}, Fourier's equation of heat with c in the place of the temperature. Fick derived it "according to the model of Fourier's mathematical development"; Philibert notes that both the German and the English versions print a minus sign on its right-hand side, a sign that would make every bump of concentration grow, and that it did Fick no harm, since he tested the law only on states that do not change.[@philibert2006century, 4]

A steady state turns the equation into one that can be solved by hand. In a vessel whose section A(x) changes with height, the slab argument of {{ref:eq:slab}} gives d/dx (A J) = 0 in the steady state: the same mass crosses every section in a unit time. With Fick's law, A dc/dx is a constant. In a tube of constant section, dc/dx is then constant and the concentration falls linearly from the bottom to the top. In a funnel whose section grows as the square of the distance x from its apex, A ∝ x², dc/dx ∝ 1/x², and

c = a − b/x,  {#eq:funnel}

a and b constants fixed by the concentrations at the two ends; Fick wrote it y + a = −c/x.[@philibert2006century, 5] The two shapes give two different profiles from one law, and so test it twice.

Fick built both. A glass tube, or a funnel, stood with its lower end cemented into a reservoir of solid salt, which kept the solution there saturated, and the whole was sunk in a large vessel of fresh water, which kept the top at a concentration near zero ({{ref:fig:tube}}).[@patzek2014fick2, 210–211; @philibert2006century, 5] After the tube had come to its steady state he measured the density of the solution at a series of depths, by weighing a small glass bulb hung from the arm of a balance and lowered into the liquid; of the method he wrote that it "creates little confidence at first sight, nevertheless preliminary experiments showed it to be sufficiently accurate".[@patzek2014fick1, note 6] The density of brine rises in proportion to its salt, so the bulb's loss of weight read the concentration. In the cylinder his densities fall on a straight line; in the funnel they follow {{ref:eq:funnel}}, though Fick was less sure that the funnel had reached its steady state.[@philibert2006century, 5] Patzek, reworking the funnel's geometry from Fick's depths in 2014, found that modern diffusion theory accounts for the funnel's readings nearly as well as for the cylinder's.[@patzek2014fick1, 194][^fick-table]

[^fick-table]: Fick's table of depths and densities for the tube and the funnel, Annalen der Physik und Chemie 94 (1855), is plotted by Philibert (2006, figures 2 and 3) and reworked by Patzek (2014, Part I); its figures are not transcribed in this book, which has read the table only through those two studies.

::: figure tube
{{svg:ch29.fick_tube}}
Fick's arrangement of 1855 and the profile his law predicts in it. Left: a glass tube stands on a reservoir of salt, which keeps its foot saturated, inside a large vessel of water, which keeps its top fresh; a glass bulb hung from a balance arm is weighed at a chosen depth, and its loss of weight gives the density of the brine there. The shading of the tube is the steady concentration, darkest at the foot. The drawing is a schematic: Fick's dimensions are not recorded here. Right: the steady profile in a tube of constant section, a straight line from saturation at the foot to zero at the top.
:::

Fick then measured k. He set up three tubes of different lengths at once. In the steady state the same mass m of salt passes through every section of a tube in a time t, and by {{ref:eq:fick}} it is $m = k Q (c_s/L) t$ for a tube of length L and section Q, $c_s$ the saturated concentration at the foot. The salt delivered into the vessel in a day therefore falls as one over the length, and $m L/(Q c_s t)$ is the same for all three tubes. Fick took the day as his unit of time, the millimetre as his unit of length, a circle of 10 mm radius as his unit of area and complete saturation as his unit of concentration.[@patzek2014fick2, 211] The three values agreed, in his words, "as perfectly as is to be expected in similar experiments anywhere"; in Philibert's reading of his table, to better than 10 per cent, at temperatures between 15 and 22 °C, and k rose with the temperature.[@patzek2014fick2, 211; @philibert2006century, 6] The agreement of three lengths is the test of the law: a flux that went as some other power of the gradient, the square root that Beilstein proposed, would deliver salt in another proportion to the length.[@philibert2006century, 6]

## The Gaussian and the walk {#sec:gaussian}

The drop is a state that changes, and the diffusion equation must be solved for it. For a release of mass M per unit area at the origin at t = 0, on an unbounded line, the solution is

c(x, t) = M exp(−x²/(4Dt))/√(4πDt).  {#eq:gaussian}

That it solves {{ref:eq:diffusion}} is checked by differentiating. Write c = M (4πDt)^(−1/2) e^(−u) with u = x²/(4Dt). Then

∂c/∂t = c (−1/(2t) + x²/(4Dt²)),  ∂c/∂x = −c x/(2Dt),  ∂²c/∂x² = c (x²/(4D²t²) − 1/(2Dt)),

and D times the last is the first. The total ∫ c dx is M at every time, since ∫ e^(−x²/s) dx = √(πs) with s = 4Dt. The mean square place,

⟨x²⟩ = (1/M) ∫ x² c dx = 2Dt,  {#eq:variance}

follows without the Gaussian, from the equation alone: d/dt ∫ x² c dx = D ∫ x² ∂²c/∂x² dx, and two integrations by parts, in which the terms at infinity vanish for a concentration that falls off faster than any power, turn the right-hand side into 2D ∫ c dx = 2DM. The field's variance grows at 2D, the walkers' mean square of {{ref:ch:22}}, {{ref:eq:22/walk}}, at 2D too. The two descriptions share one constant. They are joined by more than that constant, and the join can be computed.

Put the walk on a lattice. A walker at the place x steps to x + a or to x − a every interval τ, each with chance ½. The chance p(x, t + τ) that it stands at x after a step is the chance that it stood at one of the two neighbours before and stepped the right way:

p(x, t + τ) = ½ p(x − a, t) + ½ p(x + a, t).  {#eq:master}

This rule, which carries the probabilities forward one step at a time, is the walk's {{define:master equation}}. After n steps from the origin the walker stands at x = (2k − n) a when k of its steps went right, and the chance of that is the count of such sequences over all 2ⁿ of them, C(n, k)/2ⁿ. {{ref:fig:lattice}} draws the eight-step case beside a Gaussian of variance 8a².

::: figure lattice
{{svg:ch29.lattice_walk}}
The walk of eight steps on a lattice of spacing a, counted exactly, against the Gaussian that the diffusion equation gives with D = a²/(2τ). The blue bars are C(8, k)/2⁸, the chance of standing at (2k − 8)a, which is zero at the odd places; the dashed pink line is twice the Gaussian of variance 8a², twice because the walk after an even number of steps occupies every other place.
:::

Expand both sides of {{ref:eq:master}} about (x, t) by Taylor's theorem with Lagrange's form of the remainder. On the right, the odd terms cancel between x − a and x + a, and

½ p(x − a, t) + ½ p(x + a, t) = p + (a²/2) ∂²p/∂x² + (a⁴/24) ∂⁴p/∂x⁴ (ξ),

the fourth derivative taken at some ξ within a of x. On the left, p(x, t + τ) = p + τ ∂p/∂t + (τ²/2) ∂²p/∂t² at some time within τ of t. Subtract p and divide by τ:

∂p/∂t = (a²/(2τ)) ∂²p/∂x² + (a⁴/(24τ)) ∂⁴p/∂x⁴ − (τ/2) ∂²p/∂t².  {#eq:master-expanded}

Let a and τ shrink together with a²/(2τ) held at a fixed D. The first term on the right is D ∂²p/∂x², and the two others shrink in proportion to a², since a⁴/τ = 2Da² and τ = a²/(2D): the walk's probability obeys the diffusion equation in the limit, with D = a²/(2τ). The remainder is the model error of the continuum, and its size follows from the solution. The diffusion equation gives ∂²p/∂t² = D² ∂⁴p/∂x⁴, so the two terms combine to (a⁴/(24τ) − a⁴/(8τ)) ∂⁴p/∂x⁴ = −(a⁴/(12τ)) ∂⁴p/∂x⁴. For a Gaussian of variance σ² the fourth derivative at the centre is 3/σ⁴ times p and the second is −1/σ² times p, so the ratio of the omitted term to the kept one is a²/(2σ²) there. After n steps σ² = n a², and the relative error of treating the walk as diffusion is 1/(2n), which for a dye molecule whose velocity forgets itself in a time τ means τ/(2t).

That time is short. A sphere of fluorescein's Stokes radius with the density of a grain of resin, 1200 kg/m³, forgets its velocity in τ = m/ζ = {{eval:number(ch29.memory_s(), 2)}} s, so after 1000 s the continuum is off by a part in 10¹⁶, the precision of binary64 itself. Two passages from discrete to continuous have now been made, and their errors differ by fifteen powers of ten. The passage from the walk to the equation is as good as the arithmetic. The passage from a finite count to the concentration costs 1/√(Np), ten per cent at ten thousand walkers. The equation is the better object to compute with, and what remains is to solve it on a computer as closely as the walk obeys it.

::: sim
`diffusion.gaussian` is {{ref:eq:gaussian}} (A13a.0.2), and `tests/test_tier13a_diffusion.py` checks that it solves {{ref:eq:diffusion}} by central differences. The walkers' bound on their own departure from 2Dt, Ornstein's τ/t with the liquid's backflow added (A12.87), is {{eval:number(ch29.walk_departure(), 2)}} over a 250 s interval, as `BrownianSystem.departure` computes it.
:::

## The field on a grid {#sec:grid}

A computer holds a field as a list of numbers. Lay places along the line, $x_i = i Δx$, and keep at each the concentration $c_i ≈ c(x_i, t)$. The second derivative is replaced by the second difference,

(c_{i+1} − 2c_i + c_{i−1})/Δx² = ∂²c/∂x² + (Δx²/12) ∂⁴c/∂x⁴ (ξ),  {#eq:second-difference}

the error again from Taylor's theorem: the odd terms cancel, and the fourth-order remainders of the two neighbours combine at some ξ within Δx of $x_i$. The grid of {{ref:fig:walkers}} holds 1000 places 20 µm apart, a window of 20 mm, which reaches ten spreads to either side of the release at 1000 s. At its two ends nothing crosses: a ghost place beyond each end holds a copy of the end's value, so the difference across the outer face is zero, and so is the flux.

The simplest step in time replaces ∂c/∂t by the forward difference $(c_i′ − c_i)/Δt$, $c_i′$ the value a step later. With {{ref:eq:second-difference}} this is the explicit scheme{{index:explicit scheme}},

c_i′ = c_i + r (c_{i+1} − 2c_i + c_{i−1}),  r = D Δt/Δx².  {#eq:explicit}

The {{define:diffusion number}} r is the one number the step depends on. Two properties of {{ref:eq:explicit}} hold on the grid as they hold for the equation. Summed over the places, the differences telescope: each $c_{i+1} − c_i$ appears once with each sign, and the ghost differences at the ends are zero, so $Σ c_i′ = Σ c_i$, and the total dye $Σ c_i Δx$ is kept to the rounding of the sum. Written as

c_i′ = (1 − 2r) c_i + r c_{i+1} + r c_{i−1},

each new value is a mean of three old ones with weights 1 − 2r, r and r, which sum to one and are all positive when r ≤ ½. A mean lies between its least and its greatest term, so for r ≤ ½ no new value exceeds the old maximum or falls below the old minimum: a concentration that starts positive stays positive, and no new peak appears. This is the grid's maximum principle. Above r = ½ the weight 1 − 2r turns negative, and the argument fails.

What happens then is seen by following the grid's modes. Take the vector v with components $v_i = cos(θ(i + ½))$, $θ = mπ/n$ for one of the integers m = 0, 1, …, n − 1. Inside the grid,

v_{i+1} + v_{i−1} = 2 cos θ cos(θ(i + ½)) = 2 cos θ v_i,  {#eq:cosine-sum}

by the formula for the sum of two cosines, so the second difference multiplies $v_i$ by 2 cos θ − 2 = −4 sin²(θ/2). At the ends the ghosts mirror their neighbours, $v_{−1} = v_0$ and $v_n = v_{n−1}$; the mode satisfies both, since cos(−θ/2) = cos(θ/2) and cos(mπ + θ/2) = cos(mπ − θ/2). So v is an eigenvector of the grid's second difference, with eigenvalue −4 sin²(θ/2), for each of the n values of m. The matrix of the second difference is symmetric, with −2 on its diagonal inside the grid, −1 at its two corners and 1 beside the diagonal. For a symmetric matrix L, two eigenvectors u and w with different eigenvalues λ and μ are orthogonal: λ (u · w) = (L u) · w = u · (L w) = μ (u · w), and λ ≠ μ leaves u · w = 0. The n eigenvalues here are different, so the n modes are orthogonal, and n orthogonal vectors in a space of n dimensions are a basis. Every profile on the grid is a sum of modes, and each mode is carried by the step on its own.

One explicit step multiplies the mode of phase θ by the {{define:amplification factor}}

g = 1 − 4r sin²(θ/2).  {#eq:g-explicit}

The step is stable when |g| ≤ 1 for every mode, so that no mode grows. The highest mode, θ near π, has g = 1 − 4r, and |1 − 4r| ≤ 1 asks r ≤ ½, the same bound as the maximum principle:

Δt ≤ Δx²/(2D).  {#eq:explicit-bound}

At 20 µm the bound is {{eval:number(ch29.explicit_bound_s(), 4)}} s. Past it the highest mode, the zig-zag in which neighbouring places alternate, grows with every step. At r = 0.6 it is multiplied by −1.4, and after a hundred steps by {{eval:number(ch29.explicit_growth(), 2)}} in size: a rounding error of 10⁻¹⁶ in one place, which holds a little of every mode, becomes a zig-zag larger than the profile. {{ref:fig:amplification}} draws {{ref:eq:g-explicit}} for three diffusion numbers.

::: figure amplification
{{svg:ch29.amplification_factors}}
How each step multiplies each mode of the grid, against the mode's phase from the smoothest, θ = 0, to the zig-zag, θ = π. Blue: the explicit step at r = 0.4 (solid), which damps every mode, and at the bound r = 0.5 (dashed), which leaves the zig-zag's size unchanged and flips its sign. Red: the explicit step at r = 0.6, whose factor falls below −1 in the shaded band, where a mode grows. Green: the implicit step at the preset's r = 2.66, which damps every mode and turns none negative. Amber: Crank and Nicolson's step at r = 2.66, whose factor stays between −1 and 1 and turns negative for the rougher modes.
:::

The bound is expensive. The spacing sets the detail the grid can hold, and halving it quarters the longest step: on the 20 µm grid, reaching 1000 s takes {{eval:ch29.steps_to()}} explicit steps, and on a 10 µm grid four times as many. Each step of the smallest scale costs as much as the profile's own slow evolution.

::: sim
`diffusion.explicit_step` is {{ref:eq:explicit}} with the mirrored ghosts of A13a.0.1, and refuses a step past {{ref:eq:explicit-bound}} on the line that checks it (A13a.0.3): asked for r = 0.6 it raises "{{eval:ch29.explicit_refusal()}}". `diffusion.mass` is Σ c_i Δx, the total A13a.0.1 keeps.
:::

## Crank and Nicolson's average {#sec:crank}

The step can be made to look forward. Take the second difference at the new time, so that the step reads c′ − c = r L c′ with L the grid's second difference: the implicit scheme{{index:implicit scheme}}. Each mode is then multiplied by g with g = 1 − 4r sin²(θ/2) g, that is

g = 1/(1 + 4r sin²(θ/2)),

which lies between 0 and 1 for every r and every mode. The implicit step is stable at any length, and it keeps the maximum principle. It pays twice. Its new values are unknown on both sides, so each step solves a system of n equations; and its error in time is of first order, as the explicit step's is, since both take the derivative at one end of the step.

John Crank{{index:Crank, John}} and Phyllis Nicolson{{index:Nicolson, Phyllis}} took the mean of the two, the second difference half at the old time and half at the new:[@crank1947practical] {{chronology:crank-nicolson1947}}

(I − (r/2) L) c′ = (I + (r/2) L) c.  {#eq:crank-nicolson}

The difference is now centred on the middle of the step, and the error of a centred difference in time is of second order, by the Taylor argument of {{ref:eq:second-difference}} applied to t. On the mode of phase θ, with s = sin²(θ/2), the factor solves g (1 + 2rs) = 1 − 2rs:

g = (1 − 2rs)/(1 + 2rs).  {#eq:g-cn}

For every r > 0 and s between 0 and 1 the numerator is smaller in size than the denominator, so |g| < 1 for every mode but the constant, which keeps g = 1: the {{define:Crank–Nicolson scheme}} is stable at any step. It is bounded, and it is not positive. When 2rs > 1 the factor is negative, and a rough mode flips its sign each step while it shrinks. One step at r = 5 from a single spike of height 1 leaves {{eval:number(ch29.spike_after_one_step(), 3)}} at the spike's own place, a concentration below zero that the equation could never produce; at r = 1 the same step leaves {{eval:number(ch29.spike_after_one_step(1.0), 3)}}. A smooth profile, made of modes with small s, is untouched by this. The drop of the preset starts from the closed form fifty seconds after its release, ten places wide, and the preset steps it at r = {{eval:number(ch29.grid_r(), 3)}}, a step of 2.5 s, 5.3 times the explicit bound, and reaches 1000 s in {{eval:ch29.steps_to(dt=2.5)}} steps where the explicit scheme takes {{eval:ch29.steps_to()}}.

Each step solves {{ref:eq:crank-nicolson}} for c′. Its matrix is tridiagonal, 1 + r on the diagonal inside the grid and 1 + r/2 at the two ends, where the ghost halves the neighbour's coefficient, and −r/2 beside the diagonal. Gaussian elimination on a tridiagonal matrix touches only the three diagonals, and costs a number of operations proportional to n: eliminate the entry below the diagonal row by row, then substitute back from the last row. No pivot can vanish: each row's diagonal exceeds the sum of the sizes of its other entries, 1 + r against r inside the grid and 1 + r/2 against r/2 at the ends, and elimination keeps that dominance row after row, so every pivot stays above 1.

The order of a scheme is measured by halving its spacing. Hold r fixed, so that Δt falls as Δx², and the explicit scheme's error, O(Δt) + O(Δx²), and Crank and Nicolson's, O(Δt²) + O(Δx²), are both of order Δx²: halving Δx should quarter the error. From the closed form at 50 s, run to 100 s more at r = {{eval:number(ch29.order_r(), 3)}} on places 20 µm and then 10 µm apart, the largest errors in units of the peak are:

| Scheme | Error at Δx = 20 µm | Error at Δx = 10 µm | Order, log₂ of the ratio |
|---|---|---|---|
| explicit | {{eval:number(ch29.order("explicit")[0], 3)}} | {{eval:number(ch29.order("explicit")[1], 3)}} | {{eval:number(ch29.order("explicit")[2], 4)}} |
| Crank–Nicolson | {{eval:number(ch29.order("crank_nicolson")[0], 3)}} | {{eval:number(ch29.order("crank_nicolson")[1], 3)}} | {{eval:number(ch29.order("crank_nicolson")[2], 4)}} |

{{ref:fig:order}} draws them. Both are second order to three figures. At a fixed r the two schemes are equally accurate; Crank and Nicolson's gain is the freedom to take r large, a step tied to Δx in place of Δx², with an error that stays of second order.

::: figure order
{{svg:ch29.order_by_halving}}
Halving the spacing quarters the error of both schemes at a fixed diffusion number. Blue dots: the explicit step's largest error at 100 s, in units of the peak, on places 20 µm and 10 µm apart; amber dots: Crank and Nicolson's. Each dashed line has slope 2 on these logarithmic axes and passes through its scheme's coarse point.
:::

The preset's grid answers the chapter's question. Its largest difference from the closed form, in units of the peak, is {{eval:number(ch29.grid_error(250), 2)}} at 250 s, {{eval:number(ch29.grid_error(500), 2)}} at 500 s and {{eval:number(ch29.grid_error(1000), 2)}} at 1000 s, and its total dye stays at 1 kg/m² to {{eval:number(ch29.grid_mass_error(), 1)}}. At 1000 s it is {{eval:number(ch29.walkers_over_grid(), 2)}} times closer to the profile than the ten thousand walkers, from a thousand numbers and four hundred steps.

::: sim
`diffusion.crank_nicolson_step` builds the right-hand side of {{ref:eq:crank-nicolson}} and solves its tridiagonal system by elimination (`_solve_tridiagonal`, A13a.0.4); the preset's grid is `Scene.add_field`, which holds the list of values and steps it with the Scene's clock (`simulation/grid_field.py`). `diffusion.observed_order` is log₂ of the ratio (A13a.0.5); `tests/test_tier13a_diffusion.py` asks the order within 0.1 of two for each scheme. `python tools/run_preset.py DYE_SPREADS --at 250 500 1000` prints the walkers and the grid at the three marks.
:::

## A drop that does not move {#sec:still}

The field and its grid describe dye in still water. They cannot carry it anywhere. Multiply the diffusion equation by x and integrate over the line: d/dt ∫ x c dx = D ∫ x ∂²c/∂x² dx, and one integration by parts leaves D [x ∂c/∂x − c] taken at the two ends of the line, which is zero for a concentration that vanishes far away. The centre of the dye, (1/M) ∫ x c dx, does not move, at any time and from any start. On the grid the same holds: the second difference is symmetric, and the step keeps the centre to rounding. A drop released into a river is carried downstream at the river's speed while it spreads, and nothing in {{ref:eq:diffusion}} carries it. The flux of Fick's law runs down a gradient; a second flux, the dye carried along with the water, is missing. What happens when the water itself moves is the next question, and it leads from a dye that rides on the water to the water that moves itself.
