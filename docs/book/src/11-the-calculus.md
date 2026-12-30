# The calculus

In June 1696 Johann Bernoulli, professor at Groningen, set a problem in the *Acta Eruditorum* of Leipzig and invited the mathematicians of Europe to solve it.[@bernoulli1696problema, 269] Two points A and B are given in a vertical plane, B lower than A and not straight below it. A bead slides without friction along a wire from A to B, starting from rest, drawn only by its weight. Which shape of wire brings it to B soonest?

::: forms Acta Eruditorum, June 1696, page 269
Datis in plano verticali duobus punctis A & B, assignare Mobili M viam AMB, per quam gravitate sua descendens, & moveri incipiens a puncto A, brevissimo tempore perveniat ad alterum punctum B.[@bernoulli1696problema, 269]
::: modern
Given two points A and B in a vertical plane, assign to a moving body M the path AMB along which, descending by its own weight and starting to move from the point A, it comes to the other point B in the shortest time.
:::

The straight line is the shortest path, and it is not the quickest. A wire that drops steeply at first lets the bead gather speed early and spend the rest of the way moving fast; a wire that drops too steeply sends it a long way round. Galileo had compared the chord of a quarter circle with the arc, and with paths of two or more chords inscribed in the arc, and found that the bead goes faster along the arc than along any chord or set of chords; he concluded that the quickest path from one point to another is the arc of a circle.[@galileo1914twonew, third day, Prop. XXXVI and scholium] Bernoulli announced that it is not, and that the true curve was well known to geometers.

::: figure race
{{svg:ch11.brachistochrone}}
Three beads let go from rest at A, 2 m above the ground, slide without friction to B, 1 m lower and 1 m across, on the straight line (amber), on Galileo's quarter circle (green), whose centre is level with A and straight above B, and on the cycloid with its cusp at A through B (blue). Left: the wires and each bead's place every 0.1 s, read from the run. Right: the times to B from the run, 0.63822, 0.59165 and 0.58259 s, each beside its closed form (pink stroke). The circle's bead is at every moment a little lower, and so faster, than the cycloid's, but its path to B is longer.
:::

Galileo could compare the times on two given paths, and so could Huygens, by the geometry of limits that the last chapters used: the arc cut into small pieces, each piece treated as an inclined plane, the times added. That method answers a question about one curve at a time. Bernoulli's problem asks for the best curve among all curves through A and B, and no comparison of named curves can say that some unnamed curve will not do better. Its solution needs a way of speaking about any curve at once: the slope of a curve at each of its points, and the sum of infinitely many small pieces along it, each for a curve given by an equation. That language had been invented twice in the thirty years before Bernoulli wrote.

::: sim
`worlds/book/BRACHISTOCHRONE.scene` holds three beads of 1 kg in the Earth's pull, GM/r² from its centre with the engine's GM and radius. The place of each bead is written from one coordinate: (s/√2, 2 m − s/√2) on the line, with s the distance along it; (R − R cos c, 2 m − R sin c) on the circle of radius R = 1 m, with c the angle of its radius; and (a (φ − sin φ), 2 m − a (1 − cos φ)) on the cycloid, with φ the angle through which its rolling circle of radius a = 0.5729170 m has turned. The cycloid reaches B at $φ_B$ = 2.412011 rad, the root of φ − sin φ = 1 − cos φ. The compiler forms the Lagrangian of each bead and steps it by the fourth-order Runge–Kutta rule at 0.1 ms for 0.8 s. At the cusp the cycloid's coordinate carries no kinetic energy, so the bead is let go from rest at φ = 0.001 rad, 0.29 μm below A, which delays its arrival by 2 × 10⁻⁸ s. `tools/book_figures/part2_calculus_runs.py` reads the times at which each coordinate passes B: 0.6382186 s on the line, 0.5916524 s on the circle, 0.5825922 s on the cycloid. The closed forms with the pull g = 9.820219 m/s² halfway down, derived in this chapter, are 0.6382185, 0.5916524 and 0.5825921 s; the run with the step doubled differs from the run by 1.5 × 10⁻⁹, 10⁻¹² and 6.7 × 10⁻⁷ s, and the energy of the three beads, 58.92 J, is kept to 2 × 10⁻⁹ J. The cycloid's bead goes on past B and reaches the lowest point of its curve at 0.7588138 s, against the closed form π√(a/g) = 0.7588137 s.
:::

## Fluxions {#sec:fluxions}

Isaac Newton worked out his method in 1665 and 1666, at Cambridge and at his mother's farm while the university was closed by the plague, and wrote it up twice: a short tract, *De analysi*, in 1669, and a longer treatise on fluxions in 1671. Neither was printed for decades. *De analysi* appeared in 1711, in a collection edited by William Jones; the treatise of 1671 appeared in 1736, after Newton's death, in John Colson's English translation as *The Method of Fluxions and Infinite Series*.[@newton1711analysi; @newton1736fluxions, preface]

Newton thought of a curve as traced by a moving point, and of its coordinates as quantities that flow in time. A flowing quantity he called a fluent; the speed of its flow, its fluxion; and the small amount by which it grows in an indefinitely small time o, its moment.

::: forms The Method of Fluxions (written 1671, printed 1736), the fluents and their fluxions
Quantities that increase by degrees Newton calls fluents, or flowing quantities, and writes with the final letters of the alphabet, such as x, y and z; the velocities with which they flow he calls fluxions, and writes with the same letters pointed, ẋ, ẏ and ż. The moment of x, the part by which it grows in an indefinitely small time o, is ẋo.[@newton1736fluxions, 20–24]
::: modern
A fluent is a function of time, x(t); its fluxion is the derivative ẋ = dx/dt; the moment ẋo is the change of x over the time o to first order. Newton's dot is kept in physics for a derivative with respect to time.
:::

The first problem of the treatise is to find the relation of the fluxions from the relation of the fluents. Newton's example is the curve x³ − a x² + a x y − y³ = 0, where a is a fixed length. In the time o, x becomes x + ẋo and y becomes y + ẏo, and the point is still on the curve:

(x + ẋo)³ − a (x + ẋo)² + a (x + ẋo)(y + ẏo) − (y + ẏo)³ = 0.

::: proof Newton's Problem I, worked
1. Expand each term:
   - (x + ẋo)³ = x³ + 3x²ẋo + 3xẋ²o² + ẋ³o³;
   - a (x + ẋo)² = a x² + 2a x ẋo + a ẋ²o²;
   - a (x + ẋo)(y + ẏo) = a x y + a x ẏo + a y ẋo + a ẋẏo²;
   - (y + ẏo)³ = y³ + 3y²ẏo + 3yẏ²o² + ẏ³o³.
2. Collect. The terms free of o are x³ − a x² + a x y − y³, which is zero, since the point at the start is on the curve. What remains is

   3x²ẋo − 2a x ẋo + a y ẋo + a x ẏo − 3y²ẏo + (3xẋ² − a ẋ² + a ẋẏ − 3yẏ²)o² + (ẋ³ − ẏ³)o³ = 0.

3. Divide by o:

   3x²ẋ − 2a x ẋ + a y ẋ + a x ẏ − 3y²ẏ + (3xẋ² − a ẋ² + a ẋẏ − 3yẏ²)o + (ẋ³ − ẏ³)o² = 0.

4. Newton: o is supposed infinitely small, so the terms still multiplied by it are nothing in respect of the rest, and he rejects them. There remains

   3x²ẋ − 2a x ẋ + a y ẋ + a x ẏ − 3y²ẏ = 0.  {#eq:newton-example}
:::

Equation {{num:eq:newton-example}} gives the ratio of the fluxions at every point of the curve,

ẏ/ẋ = (3x² − 2a x + a y)/(3y² − a x),  {#eq:newton-slope}

which is the slope of the tangent. The curve is less strange than it looks: its left side factors as (x − y)(x² + x y + y² − a x), so it is the line y = x together with the ellipse x² + x y + y² = a x, and equation {{num:eq:newton-slope}} gives the slope on either. On the line it gives 1. At the two points where the line crosses the ellipse, (0, 0) and (a/3, a/3), both the top and the bottom of the fraction are zero: two branches pass there, with two tangents, and the ratio of the fluxions alone cannot choose between them.

::: figure newton-curve
{{svg:ch11.newton_curve}}
Newton's curve x³ − a x² + a x y − y³ = 0 with a = 1 m: the line y = x (amber) and the ellipse x² + x y + y² = a x (blue). At P on the ellipse, x = 0.5 m and y = 0.309017 m, the slope by equation {{num:eq:newton-slope}} is −0.276393. The moment ẋo = 0.25 m carries the point along the tangent by ẏo = −0.0691 m (green); the ellipse itself falls by 0.1112 m over the same step, and the difference (pink) is the part made of the terms in o² and o³ that Newton rejected, which shrinks faster than o.
:::

Newton's rule in the treatise does the expansion once and for all: multiply each term by the exponent of each fluent in it and by that fluent's fluxion over the fluent itself, and add.[@newton1736fluxions, Problem I] For a single power it reads: the fluxion of xⁿ is n xⁿ⁻¹ ẋ.

Step 4 is where the method was open to attack. To divide by o, o must not be zero; to drop the terms that still hold it, o must be zero. Newton was aware of the difficulty and in the *Principia* replaced moments by "first and last ratios", the ratio of two vanishing quantities at the moment they vanish (Chapter 9). Cauchy's limit, in {{ref:sec:limit}}, gave the phrase an exact meaning.

The second half of the method runs the other way, from a curve's ordinate to the area under it. *De analysi* opens with a rule for areas.

::: forms De analysi (written 1669, printed 1711), Rule I
If the ordinate of a curve over the abscissa x is $y = a x^{m/n}$, the area under it from the start of the abscissa is $n a/(m + n) × x^{(m+n)/n}$.[@newton1711analysi, Rule I]
::: modern
$∫₀ˣ a t^{m/n} dt = n a/(m + n) × x^{(m+n)/n}$, for whole numbers m ≥ 0 and n ≥ 1. With k = m/n the rule is $∫₀ˣ a tᵏ dt = a x^{k+1}/(k + 1)$.
:::

Newton's proof of the rule runs it backwards: he takes the area z as given, lets the abscissa grow by the moment o, and finds the ordinate by the method of the first problem. The increase of the area over the small width o is very nearly the area of a thin rectangle, the ordinate times o; so the fluxion of the area is the ordinate times the fluxion of the abscissa. Area and ordinate are related as fluent and fluxion. That reciprocity is the fundamental theorem of the calculus.

## Leibniz's differentials {#sec:leibniz}

Gottfried Wilhelm Leibniz came to the same method by another road, in Paris in 1675, and published it first. His *Nova methodus pro maximis et minimis* filled six pages of the *Acta Eruditorum* for October 1684.[@leibniz1684, 467–473] Where Newton had speeds of flow, Leibniz had differences: the difference of two neighbouring values of a variable x, infinitely close, written dx. He did not need time.

His picture is the characteristic triangle. At a point of a curve, take a small step dx along the axis; the curve rises by a small amount, and the tangent by dy. The small triangle with sides dx and dy and the piece of tangent as its long side is similar to the large triangle formed by the ordinate, the tangent and the axis, so dy is to dx as the ordinate y is to the subtangent, the stretch of the axis between the foot of the ordinate and the point where the tangent meets the axis. Leibniz took dx as any line one pleases and defined dy by that proportion; the differentials are then finite lines with the ratio of the tangent.[@leibniz1684, 467]

::: figure triangle
{{svg:ch11.characteristic_triangle}}
The characteristic triangle drawn on the curve of a fall from rest, s = g t²/2 with g = 9.81 m/s². At t = 1 s the body has fallen 4.905 m and moves at 9.81 m/s; the tangent there meets the time axis at 0.5 s, so the subtangent is 0.5 s, and ds/dt = 4.905 m / 0.5 s = 9.81 m/s. With dt = 0.25 s the tangent rises ds = 2.45 m (green); the curve rises 0.31 m more (amber), the part $g dt²/2$ that shrinks as the square of dt.
:::

The curve of the figure is the fall of Chapter 5. Its slope at each instant is the speed, and the subtangent at time t is t/2 for every t, which is Galileo's mean-speed rule seen on the graph: the tangent at t meets the axis halfway back.

Leibniz's paper gives the rules of the new calculus without proofs:

::: forms Nova methodus, the rules of the calculus (1684)
Let a be a given constant quantity; then $da = 0$ and $d ax = a dx$.
Addition and subtraction: if $z − y + w + x = v$, then $d(z − y + w + x) = dv = dz − dy + dw + dx$.
Multiplication: $d xv = x dv + v dx$.
Division: $d(v/y) = (± v dy ∓ y dv)/yy$.
Powers: $d xᵃ = a xᵃ⁻¹ dx$; roots: the d of the b-th root of xᵃ is (a/b) dx times the b-th root of xᵃ⁻ᵇ.[@leibniz1684, 467–468]
::: modern
With the derivative $f′(x) = df/dx$: (a f)′ = a f′; (f ± g)′ = f′ ± g′; (f g)′ = f g′ + g f′; (f/g)′ = (g f′ − f g′)/g²; (xᵏ)′ = k xᵏ⁻¹ for every rational k. The double signs of the quotient rule are Leibniz's way of saying that the sign depends on which of v and y grows.
:::

The rule for a product shows how he thought. When x grows by dx and v by dv, the product becomes

(x + dx)(v + dv) = x v + x dv + v dx + dx dv.

The difference is $x dv + v dx + dx dv$. The last term is infinitely small compared with the other two, a difference of a difference, and is dropped. The argument is Newton's step 4 again, and carries the same difficulty.

What lasted was the notation. dy/dx reads as a quotient and behaves like one: if y depends on u and u on x, then

dy/dx = dy/du × du/dx,  {#eq:chain}

the chain rule, which in Newton's notation has no such look. Leibniz chose his symbols with care, and his symbols, not Newton's dots, became the language of analysis on the Continent.

::: sim
The rules of Leibniz's paper are the rules of `derivative` in `mathematics/analysis/symbolic.py`, which differentiates an expression held as an exact tree by the sum rule, the product rule, the rule for a power and the chain rule, rounding no number; its module text proves each rule from the difference quotient. The compiler of a world written in coordinates, `velocity` in `simulation/language/codegen/emit.py`, forms each body's velocity from its place by the chain rule {{num:eq:chain}}, the sum over the coordinates $q_j$ of $∂𝐫/∂q_j$ times the rate of $q_j$, and differentiates the Lagrangian the same way for the equations of motion. For the beads of {{ref:fig:race}} it differentiated $(a (φ − sin φ), 2 m − a (1 − cos φ))$ to $(a (1 − cos φ) dφ/dt, −a sin φ dφ/dt)$. Integrals that have no closed form are taken by `integrate` in `mathematics/analysis/quadrature.py`, the five-point Gauss–Legendre rule on panels, which returns the value with the difference between 8 and 16 panels as its error.
:::

Two years later he published the inverse operation. In *De geometria recondita* of 1686 he wrote the sum of all the $y dx$ under a curve, the area, as $∫ y dx$, the long s of summa, and stated that sums and differences undo each other: as powers and roots in common calculation, so for us the sum and the difference, ∫ and d, are reciprocal.[@leibniz1686geometria, Bruce pp. 5–6] His example: since $d(½ x²) = x dx$, by the rule for powers, the sum of the $x dx$ is $½ x²$.

The modern definition keeps Leibniz's picture. For a function f continuous on [a, b], cut the interval into N pieces of width Δx = (b − a)/N at the points $x_k = a + k Δx$, and add the areas of the thin rectangles:

∫_a^b f(x) dx = lim_{N→∞} Σ_{k=0}^{N−1} f(x_k) Δx.  {#eq:integral}

The derivative is the limit of the slope of a chord:

f′(x) = lim_{h→0} (f(x + h) − f(x))/h.  {#eq:derivative}

The claim that Newton and Leibniz both found is that the two operations are inverse.

::: margin
A continuous function on a closed interval takes a largest and a smallest value there. The property rests on the completeness of the real numbers: they have no gaps, as the rationals do at √2.
:::

Claim (the fundamental theorem of the calculus). Let f be continuous on [a, b], and let $F(x) = ∫_a^x f(t) dt$. Then F′(x) = f(x) for every x in (a, b). And if G is any function with G′ = f on [a, b], then

∫_a^b f(x) dx = G(b) − G(a).  {#eq:fundamental}

The area over a thin strip of width h is the strip's height times h, to within the change of f across the strip, and that change goes to zero with h.

::: proof The fundamental theorem
1. Take h > 0 small. F(x + h) − F(x) is the integral of f over [x, x + h]. Let $m_h$ and $M_h$ be the smallest and largest values of f on that interval. Every rectangle in the sum {{num:eq:integral}} over it has a height between m_h and M_h, so

   m_h h ≤ F(x + h) − F(x) ≤ M_h h,  m_h ≤ (F(x + h) − F(x))/h ≤ M_h.

2. f is continuous at x, so as h → 0 every value of f on [x, x + h] comes as close to f(x) as one likes; $m_h$ and $M_h$ both tend to f(x), and so does the quotient between them. The same holds for h < 0 with the interval [x + h, x]. By {{num:eq:derivative}}, F′(x) = f(x).
3. Let G′ = f. Then D = G − F has D′ = 0 on (a, b). A function with zero derivative on an interval is constant: if D(p) ≠ D(q) for some p < q, the function E(x) = D(x) − (D(q) − D(p))(x − p)/(q − p) has E(p) = E(q), so it takes a largest or a smallest value at some point r strictly between them (or is constant), where E′(r) = 0; but E′(r) = −(D(q) − D(p))/(q − p) ≠ 0.
4. So G(x) = F(x) + C for a constant C, and G(b) − G(a) = F(b) − F(a) = $∫_a^b f − 0$.
:::

Applied to the fall, the theorem does in one line what Chapter 5 did with the area of a triangle. A body that falls from rest with the steady quickening g has the speed v(t) = g t. The distance fallen is the integral of the speed, and G(t) = ½ g t² has G′(t) = g t, by Leibniz's rule for powers; so

s(t) = ∫₀ᵗ g τ dτ = ½ g t² − 0 = ½ g t².

## The Bernoullis and l'Hôpital {#sec:bernoullis}

Leibniz's six pages were hard to read, and the first to master them were two brothers in Basel, Jakob and Johann Bernoulli. In 1691 and 1692 Johann taught the new calculus in Paris to the Marquis de l'Hôpital, and in 1696 l'Hôpital published the lessons, in his own arrangement, as *Analyse des infiniment petits pour l'intelligence des lignes courbes*, the first textbook of the calculus.[@lhopital1696] It opens on two demands: that two quantities differing by an infinitely small quantity may be taken for each other, and that a curve may be regarded as a polygon of infinitely many infinitely small sides. Every rule of the book, including the rule for the limit of a quotient of two vanishing quantities that carries l'Hôpital's name, follows from them.

The brachistochrone was a test of the method. Bernoulli first gave the learned world until the end of 1696, then extended the term to Easter 1697 at Leibniz's request. Five solutions were printed in 1697: Johann's own, his brother Jakob's, Leibniz's, l'Hôpital's, and one that reached the Royal Society anonymously and was printed in its *Philosophical Transactions* for January 1697, which Johann Bernoulli recognised as Newton's.[@newton1697epistola] The story is that he knew the author as one knows the lion by its claw. Newton's solution is a construction without a proof: draw from A any cycloid on the horizontal line through A, let the line AB cut it at a point, and enlarge that cycloid about A in the ratio of AB to the cut-off chord; the enlarged cycloid passes through B and is the curve sought.[@newton1697epistola, 384]

Johann Bernoulli's own solution, printed in the *Acta* in May 1697, borrowed an argument from optics.[@bernoulli1697curvatura, 206–211] Light passing from one medium into another bends at the boundary so that the sines of the angles its path makes with the perpendicular to the boundary stand in a fixed ratio, the law of Snell and Descartes; and Fermat had shown in 1662 that this is the path of least time if the speed of light in each medium is proportional to the sine.[@fermat1662]

::: forms Bernoulli, May 1697, the brachistochrone as a ray of light
Imagine the space between the horizontal through A and the point B filled with layers of a transparent medium whose rarity increases downward, so that light moves in each layer with the speed a heavy body acquires in falling to it. The ray that goes from A to B in the shortest time crosses each layer so that the sine of its inclination to the vertical is everywhere as the speed. Taking the vertical depth x and the horizontal y, with the speed as √x, the curve satisfies dy = dx √(x/(a − x)), and this, Bernoulli says, is the common cycloid.[@bernoulli1697curvatura, 206–211]
::: modern
With the depth y below A and the horizontal x, the speed at depth y is v = √(2 g y), the sine of the ray's angle θ with the vertical is dx/ds, and Snell's law in every layer is sin θ / v = constant. The constant is fixed by the depth c at which the ray runs level, where sin θ = 1. The curve is dx/dy = √(y/(c − y)), which equation {{num:eq:cycloid-de}} below shows is the cycloid generated by a circle of diameter c.
:::

::: figure refraction
{{svg:ch11.refraction}}
Bernoulli's medium cut into four layers of 0.25 m between A and the depth of B. In each layer the ray moves at the speed of a fall to the layer's middle, 1.57, 2.71, 3.50 and 4.15 m/s, and crosses it at the angle whose sine is that speed divided by 4.74 m/s, the speed at the depth 1.1458 m where the cycloid through B runs level. The four straight pieces end 0.9851 m across; with eight layers the end is 0.9963 m, with sixteen 0.9993 m, approaching the cycloid (blue) and the point B 1 m across.
:::

The argument turns the search over all curves into a law that holds at every point, which can be integrated. Two steps need working: that the law of sines is the condition of least time at one boundary, and that the curve it gives is the cycloid.

::: proof The law of sines at one boundary
1. Let light go from a point P, at height h₁ above a level boundary, to a point Q, at depth h₂ below it, the horizontal distance between P and Q being d. It crosses at the point a distance x along the boundary from the foot of P, at speed v₁ above and v₂ below. The time is

   T(x) = √(h₁² + x²)/v₁ + √(h₂² + (d − x)²)/v₂.

2. By the rules of {{ref:sec:leibniz}} (the chain rule {{num:eq:chain}} with the power ½):

   T′(x) = x/(v₁ √(h₁² + x²)) − (d − x)/(v₂ √(h₂² + (d − x)²)).

3. The fractions x/√(h₁² + x²) and (d − x)/√(h₂² + (d − x)²) are the sines of the angles θ₁ and θ₂ that the two pieces make with the vertical. The time is least where T′(x) = 0:

   sin θ₁ / v₁ = sin θ₂ / v₂.

4. That this is a least and not a greatest: T′(0) < 0, T′(d) > 0, and T′ increases with x, each of its two terms being increasing in x.
:::

Through many thin layers, the same law holds at every boundary, so sin θ / v has one value along the whole ray. For the bead the speed at the depth y is fixed by the fall, v = √(2 g y), whatever the shape of the wire; and the bead on its wire, like the ray in its medium, can lose no time anywhere if it is to lose none overall. So the brachistochrone obeys

sin θ = √(y/c),  {#eq:bernoulli-sine}

c being the depth at which sin θ = 1 and the curve runs level.

::: proof Bernoulli's curve is a cycloid
1. The angle θ is measured from the vertical, so $sin θ = dx/ds$ and $cos θ = dy/ds$, with ds the element of the curve, and $dx/dy = tan θ = sin θ / √(1 − sin² θ)$. With {{num:eq:bernoulli-sine}}:

   dx/dy = √(y/c) / √(1 − y/c) = √(y/(c − y)).  {#eq:cycloid-de}

2. Let a circle of radius a = c/2 roll under the horizontal line through A, and let a point of its rim start at A. When the circle has turned through φ the point is at

   x = a (φ − sin φ),  y = a (1 − cos φ),

   y measured downward. Then dx/dφ = a (1 − cos φ) and dy/dφ = a sin φ, so $dx/dy = (1 − cos φ)/sin φ = tan(φ/2)$, by $1 − cos φ = 2 sin²(φ/2)$ and $sin φ = 2 sin(φ/2) cos(φ/2)$.
3. On the other side, $√(y/(c − y)) = √((1 − cos φ)/(1 + cos φ)) = √(sin²(φ/2)/cos²(φ/2)) = tan(φ/2)$, for 0 ≤ φ ≤ π.
4. The two sides agree at every φ, and the curve starts at A: the cycloid with its cusp at A satisfies {{num:eq:cycloid-de}}. The size of its circle is fixed by the condition that it pass through B.
:::

For the points of {{ref:fig:race}}, B is 1 m lower and 1 m across, and the cycloid must satisfy a (φ − sin φ) = 1 m and a (1 − cos φ) = 1 m at B. Dividing one by the other, φ − sin φ = 1 − cos φ, whose root found by bisection is $φ_B$ = 2.412011 rad, 138.2 degrees. Then $a = 1 m/(1 − cos φ_B)$ = 0.5729170 m. Newton's construction gives the same circle. On the cycloid of a circle of radius 1 m from A, the line AB, at 45 degrees, meets the curve where the turn is the same φ_B, at the point Q 1.745453 m across and 1.745453 m down; enlarging in the ratio AB/AQ = 1/1.745453 brings the circle's radius to 0.5729170 m.

The time of the descent is a sum along the curve, of each element ds divided by the speed v there:

T = ∫ ds/v.  {#eq:descent-time}

On the cycloid it can be done exactly. With $y = a (1 − cos φ) = 2a sin²(φ/2)$, the speed and the element of the curve are

v = √(2 g y) = 2 sin(φ/2) √(g a),  ds = √((dx/dφ)² + (dy/dφ)²) dφ = 2a sin(φ/2) dφ,

the second by $(a (1 − cos φ))² + (a sin φ)² = 2a² (1 − cos φ) = 4a² sin²(φ/2)$. Their quotient is $ds/v = √(a/g) dφ$.

The rolling circle turns at a steady rate, and

T = ∫₀^{φ_B} √(a/g) dφ = φ_B √(a/g).  {#eq:cycloid-time}

With g = 9.820219 m/s², √(a/g) = 0.2415379 s and T = 2.412011 × 0.2415379 s = 0.5825921 s.

The other two wires give their times the same way. On the line, of length √2 m and slope 45 degrees, the bead has the steady quickening g/√2, so √2 m = ½ (g/√2) t², t² = 4 m/g and t = 2 √(1 m/g) = 0.6382185 s. On the quarter circle of radius R the bead moves as a pendulum let go at 90 degrees from the vertical and timed to its lowest point: the time is K(sin 45°) √(R/g) with K the complete elliptic integral of Chapter 8, K(sin 45°) = 1.854075, so 0.5916524 s. The cycloid wins by 9.06 ms over the circle and by 55.6 ms over the line. All three beads reach B with the same speed, √(2 g × 1 m) = 4.43 m/s, since the speed depends only on the depth; the cycloid's advantage is in when the speed is gained.

::: figure area
{{svg:ch11.speeds_and_area}}
The speed of each bead along its wire against time, read from the run, up to its arrival at B; all three arrive at 4.43 m/s. Under the cycloid's speed the area from 0 to 0.30 s is shaded: summed from the recorded speeds, it is the 0.427888 m the bead has gone along its wire. The strip from 0.30 to 0.35 s lies between the rectangle of the lowest speed in it (solid) and of the highest (dashed).
:::

The speed is the rate at which the distance along the wire grows, so by the fundamental theorem the distance traversed up to time t is s(t) = ∫₀ᵗ v(τ) dτ. On the cycloid, φ grows uniformly at rate √(g/a), and the exact arc length from the cusp to turn φ is

s(φ) = ∫₀^φ 2a sin(ψ/2) dψ = 4a (1 − cos(φ/2)).

Over any short interval [t, t + h], the monotonicity of speed along the descending branch sandwiches s(t + h) − s(t) between v(t) h and v(t + h) h, the exact two bounds of the first step of the proof of the fundamental theorem.

Equation {{num:eq:descent-time}} states the problem in the language of functionals. For a wire y(x) descending from A = (0, 0) to B = (x_B, y_B), the arc element is ds = √(1 + y′²) dx and the descent time is

T[y] = ∫₀^{x_B} F(y(x), y′(x)) dx,  with F(y, y′) = √(1 + y′²) / √(2 g y).  {#eq:functional}

Bernoulli's optical analogy found a curve satisfying a local condition, yet it left open whether another curve might bypass the analogy and beat the cycloid. Jakob Bernoulli in 1697 attacked {{num:eq:functional}} directly by perturbing the curve locally, and Leonhard Euler and Joseph-Louis Lagrange turned that idea into the calculus of variations. Replace the candidate curve y(x) by a smooth one-parameter family y_ε(x) = y(x) + ε η(x) with η(0) = η(x_B) = 0 so every member joins A to B. If y minimizes T, the ordinary function g(ε) = T[y + ε η] attains a minimum at ε = 0, forcing its first derivative g′(0) to vanish for every admissible perturbation η.

::: proof The Euler–Lagrange equation and Beltrami's identity
1. Differentiate g(ε) = ∫₀^{x_B} F(y + ε η, y′ + ε η′) dx under the integral sign at ε = 0:

   g′(0) = ∫₀^{x_B} (∂F/∂y · η(x) + ∂F/∂y′ · η′(x)) dx = 0.

2. Integrate the second term by parts using the product rule and the endpoint condition η(0) = η(x_B) = 0:

   ∫₀^{x_B} (∂F/∂y′) η′ dx = [η ∂F/∂y′]₀^{x_B} − ∫₀^{x_B} η (d/dx)(∂F/∂y′) dx = −∫₀^{x_B} η (d/dx)(∂F/∂y′) dx.

3. Collect the integrand:

   ∫₀^{x_B} η(x) [∂F/∂y − (d/dx)(∂F/∂y′)] dx = 0  for every smooth η with η(0) = η(x_B) = 0.

4. By the fundamental lemma of the calculus of variations, if a continuous function h(x) satisfies ∫ h(x) η(x) dx = 0 for every smooth η vanishing at the endpoints, then h(x) = 0 identically (otherwise h keeps one sign on some subinterval [α, β], and picking a positive bump η supported in (α, β) makes the integral strictly nonzero). Therefore any smooth stationary curve satisfies the Euler–Lagrange equation

   ∂F/∂y − (d/dx)(∂F/∂y′) = 0.  {#eq:el-preview}

5. When F(y, y′) does not depend explicitly on x, differentiate H_B = F − y′ ∂F/∂y′ along y(x):

   d/dx (F − y′ ∂F/∂y′) = (∂F/∂y) y′ + (∂F/∂y′) y″ − y″ (∂F/∂y′) − y′ (d/dx)(∂F/∂y′) = y′ [∂F/∂y − (d/dx)(∂F/∂y′)] = 0.

   Hence Beltrami's first integral holds along every stationary curve:

   F − y′ ∂F/∂y′ = C  (a constant).  {#eq:beltrami}
:::

::: example beltrami-brachistochrone Solving the brachistochrone directly by Beltrami's identity
Substitute F(y, y′) = √((1 + y′²)/(2 g y)) into {{num:eq:beltrami}}. First compute

∂F/∂y′ = y′ / √(2 g y (1 + y′²)).

Then Beltrami's first integral simplifies immediately to

F − y′ ∂F/∂y′ = (1 + y′² − y′²) / √(2 g y (1 + y′²)) = 1 / √(2 g y (1 + y′²)) = C.

Squaring and setting c = 1/(2 g C²) gives y (1 + y′²) = c, or

dx/dy = 1/y′ = √(y/(c − y)),

which is {{num:eq:cycloid-de}} without any appeal to optics. The same identity solves the minimal surface of revolution formed by a soap film stretched between two coaxial rings: minimizing area 2π ∫ y √(1 + y′²) dx sets F = y √(1 + y′²), giving y / √(1 + y′²) = C and hence y(x) = C cosh((x − x₀)/C), the catenary.
:::

Because g′(0) = 0 at a stationary curve, Taylor's expansion of the descent time along any perturbation y + ε η lacks a linear term in ε: the excess time begins at order ε², symmetric on either side of the cycloid, while odd departures enter only at order ε³. {{ref:fig:family}} illustrates this quadratic valley on a one-parameter family of wires displaced vertically from the cycloid by e (φ/φ_B)² (1 − φ/φ_B), vanishing at A and B.

::: figure family
{{svg:ch11.family}}
Left: the cycloid from A to B (blue) and the four wires bent from it by e = +0.2 m (amber), +0.1 m (green), −0.1 m (violet) and −0.2 m (pink), a bead of 1 kg let go from rest at A on each. Right: the time each bead takes to reach B less the cycloid's 0.5825922 s, read from the run: +0.0817 and +0.3333 ms for the wires bent up, +0.0789 and +0.3110 ms for the wires bent down. The thin curve is the quartic through the five times.
:::

::: sim
`worlds/book/BRACHISTOCHRONE_FAMILY.scene` holds five beads of 1 kg in the Earth's pull, each on its own wire, written as the cycloid's place (a (φ − sin φ), 2 m − a (1 − cos φ)) with e (φ/φ_B)² (1 − φ/φ_B) added to the height; a = 0.5729170 m and φ_B = 2.412011 rad as in {{ref:fig:race}}. Each bead is let go from rest at φ = 0.001 rad. The compiler forms the five Lagrangians, and `tools/book_figures/part2_calculus_runs.py FAMILY` steps them by the fourth-order Runge–Kutta rule at 0.1 ms and reads the time each coordinate passes φ_B: 0.5829255, 0.5826739, 0.5825922, 0.5826711 and 0.5829032 s for e = +0.2, +0.1, 0, −0.1 and −0.2 m. Fitting the excess ΔT(e) = c₁ e + c₂ e² + c₃ e³ + c₄ e⁴ yields c₁ = −2.4 × 10⁻⁸ s/m (below the 10⁻⁷ s step uncertainty), c₂ = 8.028 × 10⁻³ s/m², c₃ = 1.40 × 10⁻³ s/m³ and c₄ = 6.5 × 10⁻⁴ s/m⁴; the even part scales by 4.010 upon doubling e and the odd part by 8.01. For {{ref:fig:area}}, summing trapezoids of recorded speeds every 2 ms from 0 to 0.30 s yields 0.427888 m against 4a (1 − cos(φ/2)) = 0.427889 m at φ = 1.242041 rad, and over [0.30, 0.35] s the traversed 0.14774 m lies between 2.7603 × 0.05 = 0.13802 m and 3.1442 × 0.05 = 0.15721 m. The energy of the five beads, 98.20 J, is kept to 9 × 10⁻⁹ J.
:::

## Series {#sec:series}

Newton's *De analysi* had a second subject, named in its title: equations with infinitely many terms. A function that the rules of {{ref:sec:leibniz}} cannot integrate in closed form may be written as a sum of powers, a power series, and integrated term by term with Rule I. Newton expanded $(1 + x)^{1/2}$, 1/(1 + x) and the arc of a circle this way.

Brook Taylor, in his *Methodus incrementorum* of 1715, gave the general rule for expanding a function in powers about a point, which carries his name.[@taylor1715, Prop. VII, Cor. 2] In modern form: if f has derivatives of every order at 0,

f(x) = f(0) + f′(0) x + f″(0) x²/2! + f‴(0) x³/3! + ⋯,  {#eq:taylor}

with $k! = 1 × 2 × ⋯ × k$. Taylor reached it from finite differences, letting the steps become infinitely small, and gave no account of when the sum of the series is the function. The question has an exact answer, through the size of what is left after n terms.

Claim (Taylor's theorem with remainder). If f has continuous derivatives up to the order n + 1 on an interval containing 0 and x, then

f(x) = Σ_{k=0}^{n} f⁽ᵏ⁾(0) xᵏ/k! + R_n(x),  R_n(x) = ∫₀ˣ f⁽ⁿ⁺¹⁾(t) (x − t)ⁿ/n! dt.  {#eq:remainder}

Start from the fundamental theorem, $f(x) = f(0) + ∫₀ˣ f′(t) dt$, and move one derivative at a time from f onto a power of x − t.

::: proof Taylor's theorem with remainder
1. For n = 0, {{num:eq:remainder}} is the fundamental theorem {{num:eq:fundamental}} with G = f.
2. Suppose it holds for n − 1. In $R_{n−1}(x) = ∫₀ˣ f⁽ⁿ⁾(t) (x − t)ⁿ⁻¹/(n − 1)! dt$, the factor $(x − t)ⁿ⁻¹/(n − 1)!$ is the derivative with respect to t of $−(x − t)ⁿ/n!$.
3. By the rule for a product, $d/dt [−f⁽ⁿ⁾(t) (x − t)ⁿ/n!] = f⁽ⁿ⁾(t) (x − t)ⁿ⁻¹/(n − 1)! − f⁽ⁿ⁺¹⁾(t) (x − t)ⁿ/n!$. Integrate from 0 to x with the fundamental theorem:

   0 + f⁽ⁿ⁾(0) xⁿ/n! = R_{n−1}(x) − R_n(x).

4. So $R_{n−1}(x) = f⁽ⁿ⁾(0) xⁿ/n! + R_n(x)$, and the claim holds for n.
5. If |f⁽ⁿ⁺¹⁾| ≤ M between 0 and x, then $|R_n(x)| ≤ M |∫₀ˣ (x − t)ⁿ/n! dt| = M |x|ⁿ⁺¹/(n + 1)!$.
:::

The sine needs its derivatives. They come from two limits, $sin h / h → 1$ and $(1 − cos h)/h → 0$ as h → 0, which {{ref:sec:limit}} proves. With the formula for the sine of a sum,

(sin(x + h) − sin x)/h = sin x × (cos h − 1)/h + cos x × sin h/h → cos x,

so the derivative of sin is cos, and in the same way the derivative of cos is −sin. The derivatives of sin at 0 run 0, 1, 0, −1, and repeat, and every one of them is at most 1 in size. By {{num:eq:remainder}} with M = 1,

sin x = x − x³/3! + x⁵/5! − x⁷/7! + ⋯,  {#eq:sine-series}

the error after the term in xⁿ being at most $|x|ⁿ⁺²/(n + 2)!$, which tends to zero for every x since the factorial outgrows every power. The cosine's series, $1 − x²/2! + x⁴/4! − ⋯$, follows in the same way.

::: figure taylor
{{svg:ch11.taylor_sine}}
The sine (blue) and its Taylor polynomials of degrees 1, 3, 5, 7 and 9, the sums of {{num:eq:sine-series}} up to x, x³, x⁵, x⁷ and x⁹, for x from 0 to 2π. Each polynomial follows the sine further than the one before. At x = π, where sin π = 0, they give 3.142, −2.026, 0.524, −0.075 and 0.0069; the next omitted term bounds the error, 5.17, 2.55, 0.60, 0.082 and 0.0074.
:::

| Degree n | Polynomial at π | Bound $πⁿ⁺²/(n + 2)!$ | Actual error |
|---|---|---|---|
| 1 | 3.141593 | 5.17 | 3.14 |
| 3 | −2.026120 | 2.55 | 2.03 |
| 5 | 0.524044 | 0.599 | 0.524 |
| 7 | −0.075221 | 0.0821 | 0.0752 |
| 9 | 0.006925 | 0.00737 | 0.00693 |
| 11 | −0.000445 | 0.000466 | 0.000445 |

Leonhard Euler made series the centre of analysis. His *Introductio in analysin infinitorum* of 1748 takes the function, an expression built from a variable and constants, as the object of study, and works with infinite series and infinitely large and small numbers as freely as with polynomials. He defined the exponential as a power of the number e, whose series is

e = 1 + 1/1! + 1/2! + 1/3! + ⋯ = 2.718281828459045…,

and showed that

eˣ = 1 + x + x²/2! + x³/3! + ⋯.  {#eq:exp-series}

His own route went through a number i infinitely large: $eˣ = (1 + x/i)^i$, expanded by the binomial theorem, each factor $i (i − 1) ⋯ (i − k + 1)/iᵏ$ of the term in xᵏ taken equal to 1. By Taylor's theorem: the exponential is the function equal to its own derivative and equal to 1 at 0, so all its derivatives at 0 are 1, and between 0 and x they are at most $e^{|x|}$, which bounds the remainder by $e^{|x|} |x|ⁿ⁺¹/(n + 1)! → 0$.

In the eighth chapter Euler gives the series of the sine and the cosine of an arc, writes π to 127 places, and then lets the arc be multiplied by the imaginary unit √−1, the number whose square is −1, which algebra had used since the sixteenth century to solve equations.[@euler1748introductio, chap. 8, §§126, 134]

::: forms Introductio in analysin infinitorum, chapter 8, §138
$e^{+v√−1} = cos.v + √−1.sin.v$, $e^{−v√−1} = cos.v − √−1.sin.v$. From these it is understood how imaginary exponential quantities are reduced to the sines and cosines of real arcs.[@euler1748introductio, chap. 8, §138]
::: modern
With i = √−1, $e^{iv} = cos v + i sin v$, Euler's formula. Euler wrote cos.v and sin.v with a point, as abbreviations; e and π are his letters.
:::

Put x = i v into {{num:eq:exp-series}} and use i² = −1, i³ = −i, i⁴ = 1:

e^{iv} = 1 + i v − v²/2! − i v³/3! + v⁴/4! + i v⁵/5! − ⋯

Separating the terms with i from those without,

e^{iv} = (1 − v²/2! + v⁴/4! − ⋯) + i (v − v³/3! + v⁵/5! − ⋯) = cos v + i sin v.

The regrouping of the terms is allowed because both series converge absolutely, a fact that {{ref:sec:limit}} makes precise. The formula ties the exponential, which describes growth, to the circular functions, which describe turning and oscillation; oscillations and waves are written with it.

Complex numbers also explain a puzzle that baffled eighteenth-century analysts who tried to expand perfectly smooth real functions in Taylor series. Consider the real function f(x) = 1 / (1 + x²): it is infinitely differentiable everywhere on the entire real line ℝ, yet its Maclaurin geometric series

1 / (1 + x²) = 1 − x² + x⁴ − x⁶ + x⁸ − ⋯ = ∑_{k=0}^∞ (−1)^k x^{2 k}  {#eq:runge-series}

converges *only* for |x| < 1 and blows up violently for every |x| > 1 ({{ref:fig:complex-radius}}). Why does the series fail at x = ±1 when f(x) has no kink, jump, or infinity anywhere on ℝ? Extending x into the complex plane z = x + i y gives the answer instantly: 1 + z² = (z − i)(z + i) vanishes at the two complex poles z = +i and z = −i, both sitting at distance R = |±i| = 1 from the origin! By the *Cauchy–Hadamard theorem*, a power series ∑ c_k z^k converges absolutely inside the largest open disc |z| < R in the complex plane that contains no singularity of f(z), where

1 / R = lim sup_{k → ∞} |c_k|^{1/k}.  {#eq:cauchy-hadamard}

For sin z, cos z, and e^z, the factorial denominator drives |c_k|^{1/k} → 0 and fixes R = ∞ (entire functions converging everywhere); for 1 / (1 + z²), |c_{2k}|^{1/(2k)} = 1 fixes R = 1, demonstrating why real analysis cannot even predict the convergence interval of a real power series without stepping into the complex plane.

::: figure complex-radius
{{svg:ch11.complex_radius_convergence}}
Exact smooth curve f(x) = 1 / (1 + x²) (blue) compared against its Maclaurin partial sums of degrees 2 (grey dashed), 6 (green dotted), and 14 (red). Inside |x| < 1 higher-degree polynomials converge rapidly; outside |x| = 1 they diverge explosively because of the complex singularities at z = ±i.
:::

## The limit made rigorous {#sec:limit}

The calculus worked, and for more than a century nobody could say exactly why. George Berkeley, Bishop of Cloyne, put the objection in *The Analyst* of 1734: Newton's moment o is supposed to be something when we divide by it and nothing when we drop it, and the fluxions that survive are, in his phrase, the ghosts of departed quantities.[@berkeley1734analyst] Euler answered with infinitely small numbers that are zero but stand in definite ratios; d'Alembert proposed the limit as the true idea, without a definition precise enough to prove anything with.

Augustin-Louis Cauchy gave the definitions in his *Cours d'analyse* of 1821, the lectures of the École polytechnique.[@cauchy1821] A variable has a limit when its successive values approach a fixed value indefinitely, so as to end by differing from it by as little as one wishes; an infinitely small quantity is a variable whose limit is zero; a function is continuous when an infinitely small increase of the variable produces an infinitely small increase of the function. Karl Weierstrass, lecturing in Berlin from the 1850s, removed the last trace of motion from the words: a limit is a statement about inequalities between numbers, with no variable that approaches anything. His form was printed by his student Eduard Heine in 1872.[@heine1872elemente]

A function q has the *limit* L as h tends to 0 when for every number ε > 0 there is a number δ > 0 such that |q(h) − L| < ε for every h with 0 < |h| < δ.

The value at h = 0 itself does not enter. The difference quotient (f(x + h) − f(x))/h is not defined at h = 0, and its limit asks only about the h near 0. Berkeley's dilemma disappears: o is never zero, and the terms that Newton dropped are not dropped but shown to be smaller than any ε for h small enough.

::: figure epsilon
{{svg:ch11.epsilon_delta}}
The difference quotient of x³ at x = 1, q(h) = ((1 + h)³ − 1)/h = 3 + 3h + h², undefined at h = 0 (open circle). For ε = 0.5 the band 3 ± ε is shaded blue; δ = min(1, ε/4) = 0.125 gives the pink strip. Over the whole strip the curve (green) lies inside the band.
:::

The derivative of x³ at 1 is 3. To show it by the definition we must find a δ for each ε, and δ = min(1, ε/4) will do: it makes |q(h) − 3| < ε whenever 0 < |h| < δ.

::: proof The derivative of x³ at 1 by ε and δ
1. (1 + h)³ − 1 = 3h + 3h² + h³, so for h ≠ 0, q(h) = 3 + 3h + h², and |q(h) − 3| = |h| |3 + h|.
2. For |h| < 1, |3 + h| < 4, so |q(h) − 3| < 4|h|.
3. If also |h| < ε/4, then 4|h| < ε. Both hold when |h| < δ = min(1, ε/4).
4. For ε = 0.5: δ = 0.125, and the largest value of |q(h) − 3| on the strip is at h = 0.125, 3 × 0.125 + 0.125² = 0.3906 < 0.5.
:::

The proof is Newton's Problem I with the dropped terms bounded where he rejected them. The same form proves the two limits on which the sine's series rested.

::: proof sin h/h → 1 and (1 − cos h)/h → 0
1. For 0 < h < π/2, draw the circle of radius 1, the angle h at its centre, the chord, the arc and the tangent at one end. The triangle inside the sector, of area ½ sin h, the sector, of area ½ h, and the triangle on the tangent, of area ½ tan h, are nested, so sin h < h < tan h.
2. Divide by sin h > 0 and invert: cos h < sin h/h < 1. The same holds for −π/2 < h < 0, since both sides are even in h.
3. $1 − cos h = sin² h/(1 + cos h) ≤ sin² h ≤ h²$, so 0 ≤ 1 − cos h ≤ h², and for |h| < δ = √ε, 1 − cos h < ε. So cos h → 1.
4. From step 2, 0 < 1 − sin h/h < 1 − cos h < ε for 0 < |h| < √ε: sin h/h → 1.
5. |(1 − cos h)/h| ≤ h²/|h| = |h| < ε for 0 < |h| < ε: (1 − cos h)/h → 0.
:::

The definitions are later than the calculus they justify. Everything in this chapter, from Newton's fluxions to Euler's formula, was found and used by mathematicians who had no such definitions, and they were right because the functions they worked with were smooth enough that the infinitely small terms they dropped are, in the language of ε and δ, bounded by a multiple of h. Where the functions are not so smooth, the old arguments fail, and the definitions say where.

Three foundational theorems complete the analytical apparatus needed for the equations of motion in Chapter 12: the Carathéodory characterization of the derivative (which generalizes directly to the Fréchet derivative in ℝⁿ and proves the chain rule without division by zero), the uniform convergence of power series inside their radius of convergence, and the Picard–Lindelöf existence and uniqueness theorem for ordinary differential equations.

A function f is differentiable at a with derivative L = f′(a) if and only if there exists a function φ, continuous at a with φ(a) = L, such that f(x) − f(a) = φ(x) (x − a) for all x in a neighbourhood of a. Equivalently, f(a + h) = f(a) + L h + r(h) with r(h)/h → 0 as h → 0: the derivative is the unique linear map whose error vanishes faster than the step. This viewpoint strips the chain rule of any need to divide by u(x + h) − u(x), which can vanish arbitrarily close to x.

::: proof The chain rule via linear approximation
1. Suppose u is differentiable at a with u(a) = b, and f is differentiable at b. Define φ(y) = (f(y) − f(b))/(y − b) for y ≠ b and φ(b) = f′(b); by definition of f′(b), φ is continuous at b, and f(y) − f(b) = φ(y) (y − b) holds for all y, including y = b.
2. Similarly define ψ(x) = (u(x) − u(a))/(x − a) for x ≠ a and ψ(a) = u′(a), so ψ is continuous at a and u(x) − u(a) = ψ(x) (x − a).
3. Compose the two identities at y = u(x):

   f(u(x)) − f(u(a)) = φ(u(x)) (u(x) − u(a)) = φ(u(x)) ψ(x) (x − a).

4. Since u is differentiable at a, it is continuous at a, so φ(u(x)) → φ(u(a)) = f′(u(a)) and ψ(x) → u′(a) as x → a. Dividing by x − a ≠ 0 and letting x → a gives (f ∘ u)′(a) = f′(u(a)) u′(a).
:::

Next, consider a power series S(x) = Σ_{k=0}^∞ c_k xᵏ. By the Cauchy–Hadamard formula, its radius of convergence is R = 1 / lim sup_{k→∞} |c_k|^{1/k} (with R = ∞ when the limit superior is 0, as for sin, cos and exp). For every r < R, pick ρ with r < ρ < R; then |c_k| ρᵏ is bounded by some M, so |c_k xᵏ| ≤ M (r/ρ)ᵏ on [−r, r]. By the Weierstrass M-test, the partial sums converge uniformly on [−r, r], and the term-by-term differentiated series Σ k c_k xᵏ⁻¹ has the same radius of convergence R because k^{1/k} → 1. Uniform convergence permits passing limits inside integrals and derivatives, establishing that every power series is infinitely differentiable inside (−R, R), equals its own Taylor series there, and may be rearranged freely whenever |x| < R (justifying Euler's complex rearrangement of {{num:eq:exp-series}}).

Finally, physics writes laws as differential equations y′(t) = f(t, y(t)) with initial value y(t₀) = y₀. Integrating both sides via the fundamental theorem converts the differential equation into the Volterra integral equation

y(t) = y₀ + ∫_{t₀}^t f(s, y(s)) ds.  {#eq:volterra}

Does a given force law determine a unique trajectory? If f is only continuous, uniqueness can fail: y′ = 3 y^{2/3} with y(0) = 0 admits both y(t) = 0 and y(t) = (t − c)³ for t ≥ c, any c ≥ 0 (the mechanical Norton dome). A uniform Lipschitz bound |f(t, y₁) − f(t, y₂)| ≤ L |y₁ − y₂| closes that door completely.

::: proof Picard–Lindelöf existence and uniqueness
1. Let f be continuous on the rectangle R = [t₀ − a, t₀ + a] × [y₀ − b, y₀ + b], with |f(t, y)| ≤ M and |f(t, y₁) − f(t, y₂)| ≤ L |y₁ − y₂| on R. Choose δ > 0 with δ ≤ a, M δ ≤ b, and L δ < 1.
2. Let X be the space of continuous functions y : [t₀ − δ, t₀ + δ] → [y₀ − b, y₀ + b], equipped with the supremum metric d(u, v) = max_{|t − t₀| ≤ δ} |u(t) − v(t)|. Because uniform limits of continuous functions are continuous, X is a complete metric space.
3. Define the Picard operator (P y)(t) = y₀ + ∫_{t₀}^t f(s, y(s)) ds. For y ∈ X, |(P y)(t) − y₀| ≤ M |t − t₀| ≤ M δ ≤ b, so P maps X into X.
4. For any u, v ∈ X and |t − t₀| ≤ δ:

   |(P u)(t) − (P v)(t)| ≤ |∫_{t₀}^t |f(s, u(s)) − f(s, v(s))| ds| ≤ L δ d(u, v).

   Taking the maximum over t yields d(P u, P v) ≤ q d(u, v) with q = L δ < 1: P is a contraction.
5. Starting from y⁽⁰⁾(t) = y₀, set y⁽ⁿ⁺¹⁾ = P y⁽ⁿ⁾. By induction d(y⁽ⁿ⁺¹⁾, y⁽ⁿ⁾) ≤ qⁿ d(y⁽¹⁾, y⁽⁰⁾), so for m > n, d(y⁽ᵐ⁾, y⁽ⁿ⁾) ≤ qⁿ / (1 − q) d(y⁽¹⁾, y⁽⁰⁾) → 0. Thus {y⁽ⁿ⁾} is Cauchy in X and converges uniformly to a continuous limit y ∈ X satisfying P y = y, hence y′ = f(t, y) and y(t₀) = y₀.
6. If z is any other solution on [t₀ − δ, t₀ + δ], then P z = z, so d(y, z) = d(P y, P z) ≤ q d(y, z); since q < 1, d(y, z) = 0 and y = z identically.
:::

::: example picard-blowup Picard iteration on linear growth versus finite-time blowup
On y′ = y with y(0) = 1, the Picard iterates start at y⁽⁰⁾(t) = 1 and generate y⁽¹⁾(t) = 1 + t, y⁽²⁾(t) = 1 + t + t²/2!, and by induction y⁽ⁿ⁾(t) = Σ_{k=0}^n tᵏ/k!, converging uniformly on every bounded interval to eᵗ because L = 1 holds globally. Contrast this with y′ = y², y(0) = 1, whose right-hand side is only locally Lipschitz (|y₁² − y₂²| ≤ 2 R |y₁ − y₂| on |y| ≤ R). The exact solution y(t) = 1/(1 − t) exists and is unique locally by Picard–Lindelöf, yet escapes to infinity at t = 1: global existence requires either a global Lipschitz bound or an a priori conservation law (such as bounded energy) that traps trajectories inside a compact set.
:::

Bernoulli's brachistochrone opened the calculus of variations, and Picard–Lindelöf fixes when a differential law determines a unique motion. Both instruments now pass directly into Chapter 12, where Euler writes Newton's second law as a system of differential equations in three dimensions.

## Problems

::: problem fluxion-cubic derivation
By Newton's method, put x + ẋo and y + ẏo into y = x³, cancel, divide by o and reject the terms that still hold it. Find ẏ/ẋ and the slope of the curve at x = 2.
::: shows
Expanding gives $(x + ẋo)³ = x³ + 3x²ẋo + 3xẋ²o² + ẋ³o³$; after the cancelling and the division, $ẏ = 3x²ẋ + 3xẋ²o + ẋ³o²$, and rejecting the terms in o leaves $ẏ/ẋ = 3x²$, which is 12 at x = 2.
:::

::: problem quotient-rule derivation
From Leibniz's rule for a product, derive his rule for a quotient: write z = v/y, so v = z y, and differentiate both sides.
::: shows
The rule for a product gives $dv = z dy + y dz$, so $dz = (dv − z dy)/y = (y dv − v dy)/y²$, Leibniz's rule with the lower signs.
:::

::: problem subtangent-fall computational
On the curve s = g t²/2, show that the subtangent at every t is t/2, and use it to find the speed at t = 3 s with g = 9.81 m/s².
::: shows
The tangent at t has slope g t and passes through (t, g t²/2), so it meets s = 0 at t − (g t²/2)/(g t) = t/2. The speed is the ordinate over the subtangent, $s/(t/2) = 2s/t = g t$, which is 29.43 m/s at 3 s.
:::

::: problem descent-line computational
A bead slides from rest from A to a point B that is h lower and h across, on the straight line. Show that the time is 2√(h/g), and evaluate it for h = 1 m with g = 9.820219 m/s². Compare with the run's 0.6382186 s.
::: shows
Length h√2, quickening g/√2, h√2 = ½ (g/√2) t², t = 2√(h/g) = 0.6382185 s; the difference, 4 × 10⁻⁸ s, is the pull's change with height over 1 m, 3 × 10⁻⁷ of g.
:::

::: problem bottom-cycloid derivation
On the cycloid of {{ref:fig:race}}, the bead goes on past B to the lowest point, at φ = π. By equation {{num:eq:cycloid-time}}, find the time from A to the lowest point, and show that it is the time Huygens's Proposition XXV gives for a descent from rest at any point of the overturned cycloid (Chapter 8).
::: shows
T = π √(a/g) = π × 0.2415379 s = 0.758814 s, which the run gives as 0.7588138 s; Huygens's (π/2)√(4a/g) = π√(a/g), the same; from the cusp the descent is one of Huygens's equal descents.
:::

::: problem sine-terms estimate
How many terms of the series {{num:eq:sine-series}} are needed to give sin 1 with an error below 10⁻¹²? Use the bound of {{num:eq:remainder}}.
::: shows
The bound needs $1/(n + 2)! < 10⁻¹²$: 14! = 8.7 × 10¹⁰, 15! = 1.3 × 10¹², so n + 2 = 15, n = 13: the terms x, x³, …, x¹³, seven terms.
:::

::: problem epsilon-square derivation
Show by ε and δ that the derivative of x² at x = 2 is 4: find δ in terms of ε, and give it for ε = 10⁻³.
::: shows
Here $q(h) = ((2 + h)² − 4)/h = 4 + h$, so $|q(h) − 4| = |h|$ and δ = ε works: δ = 10⁻³.
:::

::: problem layers computational
In {{ref:fig:refraction}}, compute the end of the ray through N layers between depths 0 and 1 m, each layer's speed that of a fall to its middle, for N = 4, 8 and 16, and explain why the error falls more slowly than 1/N² near the top of the curve.
::: shows
0.98507, 0.99626, 0.99925 m with g = 9.8202 m/s²; dx/dy = √(y/(c − y)) behaves as √y near y = 0, whose slope is unbounded there, so the midpoint rule's error in the top layer falls only as N^{−3/2}.
:::

::: problem beltrami-catenoid derivation
Apply Beltrami's identity {{num:eq:beltrami}} to the surface area of revolution A[y] = 2π ∫_{-L}^L y √(1 + y′²) dx with y(±L) = R. Show that every smooth extremal is a catenary y(x) = c cosh(x/c), and find the critical ratio R/L below which no smooth catenary joins the two rings (the Goldschmidt discontinuous collapse).
::: shows
With F = y √(1 + y′²), Beltrami's identity gives y / √(1 + y′²) = c, hence y′ = ±√((y/c)² − 1) and y(x) = c cosh((x − x₀)/c); by symmetry x₀ = 0 and R/L = (c/L) cosh(L/c) = u⁻¹ cosh u where u = L/c. Minimizing f(u) = (cosh u)/u gives u tanh u = 1 (u ≈ 1.19968), so smooth catenaries exist only for R/L ≥ sinh(1.19968) ≈ 1.50888.
:::

::: problem picard-contraction-step derivation
For the pendulum equation θ″ + ω² sin θ = 0 written as a first-order system z′ = (v, −ω² sin θ) on ℝ² with the weighted norm ‖(θ, v)‖ = |θ| + |v|/ω, find a global Lipschitz constant L for the vector field, verify the contraction step δ < 1/L of the Picard–Lindelöf proof, and explain why solutions exist uniquely for all t ∈ (−∞, ∞).
::: shows
|v₁ − v₂| + ω |sin θ₁ − sin θ₂| ≤ ω (|v₁ − v₂|/ω + |θ₁ − θ₂|) = ω ‖z₁ − z₂‖, so L = ω globally. Any δ < 1/ω gives a contraction on [t₀ − δ, t₀ + δ]; because L does not depend on the starting point, the local interval of fixed width δ can be chained indefinitely in both directions of time, proving global existence and uniqueness.
:::

## Further reading

- Dirk J. Struik, editor, *A Source Book in Mathematics, 1200–1800* (1969), with translations of Leibniz's paper of 1684, l'Hôpital's preface, and the Bernoullis' papers on the brachistochrone.
- D. T. Whiteside, editor, *The Mathematical Papers of Isaac Newton*, volumes 1 to 3 (1967–1969), *De analysi* and the treatise on fluxions with their manuscripts.
- Herman H. Goldstine, *A History of the Calculus of Variations from the 17th through the 19th Century* (1980), for the brachistochrone and its five solutions.
- Judith V. Grabiner, *The Origins of Cauchy's Rigorous Calculus* (1981), for the limit from d'Alembert to Cauchy.
- Stephen Abbott, *Understanding Analysis* (2nd edition, 2015), for the theorems of Section {{ref:sec:limit}} with full proofs.
