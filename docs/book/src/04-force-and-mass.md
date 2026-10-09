# Force and mass

In the third book of the *Principia* Newton{{index:Newton, Isaac!pendulum experiment}} describes an experiment that takes a paragraph to state and took three centuries to finish. He made two round wooden boxes of equal size and hung each from a thread eleven feet long. One he filled with wood; in the centre of oscillation of the other he hung an equal weight of gold. The two pendulums had the same weight and the same outside, so the air resisted them alike, and set swinging side by side they played "together forwards and backwards, for a long time, with equal vibrations". He tried silver, lead, glass, sand, common salt, water and wheat in place of the gold, with the same result, and concluded that he "could manifestly have discovered a difference of matter less than the thousandth part of the whole, had any such been"{{experiment:newton1687-pendulums}}{{chronology:newton1687-laws}}.[@newton1729, bk. 3, prop. 6]

The experiment compares two properties of a body that have no evident connection. One is its weight, the pull of the Earth on it. The other is what Newton{{index:Newton, Isaac!pendulum experiment}} called its quantity of matter, the property that makes it hard to set moving or to stop. A box of gold and a box of wood were made equal in the first, and the pendulums asked whether they were then equal in the second. Had the gold resisted being moved more than its weight warranted, its pendulum would have swung more slowly and drifted out of step. Nothing obliges nature to keep the two in proportion: a magnet pulls iron and leaves wood alone, and a wind pushes a light ball and a heavy one with the same force. Gravity alone, among the forces known, pulls every body in exact proportion to its resistance to being moved.

This chapter asks what force and mass are, how each can be measured without first assuming the other, and why the two masses Newton{{index:Newton, Isaac!pendulum experiment}} compared prove to be one. The answer takes Newton's three laws in turn. The first law picks out the frames of reference in which the others hold ({{ref:sec:first-law}}). The second defines force and mass together, and a pair of bodies pushing on each other measures the ratio of their masses with no force known in advance ({{ref:sec:second-law}}). Weight then enters as one force among others, and the pendulum, read with two masses in its equation, becomes a measurement of their equality, which the chapter follows from Newton's thousandth to a satellite's 10⁻¹⁵ ({{ref:sec:two-masses}}). An elevator shows what a scale measures and what changes when the frame itself accelerates ({{ref:sec:elevator}}), and two universes with other laws show what the laws exclude ({{ref:sec:bent}}). The order is logical; the history enters where it carried the argument. The third law's consequence for a system of bodies, the conservation of momentum, is the subject of {{ref:ch:6}}.

## The first law, and the frames it picks out {#sec:first-law}

Newton's{{index:Newton, Isaac}} first law, in Andrew Motte's translation of 1729, reads:

> Every body perseveres in its state of rest, or of uniform motion in a right line, unless it is compelled to change that state by forces impress'd thereon.[@newton1729, Axioms, Law I]

The property the law describes Newton{{index:Newton, Isaac}} had already named in his Definition III: the *vis insita*, or innate force of matter, "a power of resisting, by which every body, as much as in it lies, endeavours to persevere in its present state, whether it be of rest, or of moving uniformly forwards in a right line", which "may, by a most significant name, be called *Vis inertiæ*".[@newton1729, Def. III] The modern word is {{define:inertia}}, and the book uses it for that property and for nothing else.

Stated with symbols, the law says that a body on which no net force acts keeps its velocity:

v(t) = v₀,  x(t) = x₀ + v₀t,  {#eq:first-law}

where x is the body's position, a vector, v its velocity, and the subscript 0 marks their values at t = 0. A puck sliding on smooth ice is the standard illustration, and it shows at once what the law leaves unsaid. Seen from the edge of the rink the puck moves in a straight line. Seen from a carousel turning beside the rink it moves on a curve, and from a car braking beside the rink it speeds up, though no force acts on it in either case. The law therefore cannot hold in every frame of reference, and as Newton{{index:Newton, Isaac}} wrote it, it does not say in which.

Ludwig Lange{{index:Lange, Ludwig}} supplied the missing statement in 1885{{chronology:lange1885-inertial}}, and coined the name the frames have carried since. An *inertial system*, in his definition, is any coordinate system in relation to which three points "projected from the same space point and then left to themselves", and not lying on one line, move on three straight lines.[@lange1885, 253–54] Any three bodies can be given straight paths by choosing the frame to suit them; that is a definition, and it costs nothing. The content of the law is Lange's Theorem I: in relation to such a system "the path of an arbitrary fourth point, left to itself, is likewise rectilinear".[@lange1885, 254] A clock is defined the same way. An *inertial timescale* is one in which a body left to itself covers equal distances in equal times, and the theorem is again that every other free body then does the same. So the first law is a definition of the {{define:inertial frame}} together with a claim of fact: that a frame in which three free bodies move straight and evenly is one in which every free body does.

Once one inertial frame is found, a whole family follows. Let a second frame move at a constant velocity V relative to the first, its origin passing the first one's at t = 0, and let x′ be a body's position measured in it. Then

x′ = x − Vt,  v′ = v − V,  a′ = a,  {#eq:galilean}

the second and third equations following from the first by differentiating once and twice, V being constant. Every free body has a = 0, so it has a′ = 0 as well: the second frame is inertial too. This is Galileo's{{index:Galilei, Galileo}} ship of {{ref:ch:3}} in the language of the laws. A frame in uniform motion cannot be told from one at rest by any experiment on the motion of bodies, because the law of motion refers only to accelerations, and accelerations are the same in both.

The engine states the frame it works in as an assumption, A2.10: positions are given in an inertial frame, and no fictitious force is ever added to a body's acceleration. The first law itself is A2.6, and it holds in the arithmetic exactly. With no net force the engine's acceleration is a vector of exact zeros, the step adds zero times dt to the velocity, and zero times any number is zero with no rounding. In [No net force, no change](preset:FIRST_LAW) a puck slides at 3 m/s with no force on it, and after 8 s its velocity still reads 3 m/s with a range of exactly zero; its position, 24 m, carries a range of 8.8 × 10⁻¹³ m, the rounding of eight thousand additions of a position that is itself exact at every step. A sled beside it is held by two ropes pulling 10 N each way. The two forces sum to zero exactly, and the sled glides on at 2 m/s until one rope lets go at 5 s, when it speeds up at 2 m/s².

The ground under a laboratory is an inertial frame to a good approximation, and the approximation can be bounded. The Earth turns once a sidereal day, at ω = 7.292 115 × 10⁻⁵ rad/s, and a point on its equator, at the mean radius R = 6 371 008.8 m the engine uses, moves on a circle with an acceleration ω²R = 0.0339 m/s² toward the axis.[^omega] Set beside the Earth's pull at the surface, 9.82 m/s², that is 0.35 %. For a ball falling 20 m in two seconds the frame's rotation shifts the landing by millimetres; for a pendulum swinging for a day in Paris it turns the plane of the swing round by about 270°. Both effects are those of a frame that is not inertial, and {{ref:sec:elevator}} derives them.

[^omega]: The rate is the nominal mean angular velocity of the Earth's rotation, 7.292 115 × 10⁻⁵ rad/s, one of the parameters of the Geodetic Reference System GRS80 that the IERS Conventions (2010) list in Table 1.2 [@petit2010iers, 19]. Table 1.1, on the page before, is the table from which the engine takes the Earth's G M. The rate follows also from the sidereal day of about 23 h 56 min 4 s.

## Force and mass, defined together {#sec:second-law}

Newton's{{index:Newton, Isaac}} second law reads, in Motte's translation, "The alteration of motion is ever proportional to the motive force impress'd; and is made in the direction of the right line in which that force is impress'd."[@newton1729, Axioms, Law II] By "motion" Newton meant what his Definition II calls the quantity of motion, "the measure of the same, arising from the velocity and quantity of matter conjunctly"[@newton1729, Def. II]: the product of mass and velocity that {{ref:ch:6}} calls momentum. For a body whose mass does not change, the law in modern notation is

F = m a,  {#eq:second-law}

where F is the net force on the body, the vector sum of every force acting on it, m its mass, and a its acceleration. The unit of force follows from the equation: one {{define:newton}} gives one kilogram an acceleration of one metre per second per second, 1 N = 1 kg m/s².

The second law, {{ref:eq:second-law}}, contains two quantities neither of which has yet been defined independently of it, and a student who asks which defines which has found the real difficulty. Newton{{index:Newton, Isaac}} defined mass in Definition I as the quantity of matter, arising from density and bulk together, which is circular as long as density is itself mass per volume. He added at once how it is known: "by the weight of each body, for it is proportional to the weight, as I have found by experiments on pendulums".[@newton1729, Def. I] That is a measurement, and it measures mass by gravity, which is the question the opening experiment asks and cannot also be the definition.

Ernst Mach{{index:Mach, Ernst}} proposed in the first edition of his *Mechanics*, in 1883{{chronology:mach1883-mass}}, to define mass by the third law instead, through what two bodies do to each other. His reformulation, in the English of 1893, begins with an experimental proposition: "Bodies set opposite each other induce in each other, under certain circumstances to be specified by experimental physics, contrary accelerations in the direction of their line of junction." It follows with a definition: "The mass-ratio of any two bodies is the negative inverse ratio of the mutually induced accelerations of those bodies."[@mach1893, 243] For two bodies 1 and 2 acting only on each other, with accelerations a₁ and a₂ along the line joining them,

m₁/m₂ = −a₂/a₁.  {#eq:mass-ratio}

No force appears in the definition, and none need be known to apply it. Once a mass ratio can be measured, one body is chosen as the standard and called a kilogram, and every other mass is a ratio to it. Mach's{{index:Mach, Ernst}} final definition then makes force the derived quantity: "Moving force is the product of the mass-value of a body into the acceleration induced in that body."[@mach1893, 243] The kilogram itself has been defined since 20 May 2019 by fixing the numerical value of the Planck constant, 6.626 070 15 × 10⁻³⁴ J s, and realised by balances that compare a mechanical force with an electrical one.[@bipm2019si, §2.3.1]

::: example skaters A mass measured without a scale
Two skaters stand face to face on smooth ice and push each other apart. The push lasts 0.5 s. Afterwards one moves off at 2 m/s to the left and the other at 1 m/s to the right. The ratio of their masses follows from {{ref:eq:mass-ratio}} with no knowledge of the push. Over the same half second the first skater's velocity changed by −2 m/s and the second's by +1 m/s, so whatever the push was from instant to instant, the average accelerations stand as −2 : 1, and m₁/m₂ = −(+1)/(−2) = 1/2. If the second skater is known to have a mass of 100 kg, the first has 50 kg. Only now can the push be measured: 50 kg × (2 m/s)/(0.5 s) = 200 N, if it was steady. [Skaters push apart](preset:SKATERS_PUSH_APART) runs exactly this: a pair of forces of 200 N on 50 kg and 100 kg for 0.5 s, and velocities of −2 and +1 m/s, each with a range of about 10⁻¹³ m/s. The momentum of the pair, (−2)(50) + (1)(100) = 0 kg m/s, is the quantity {{ref:ch:6}} shows to be the reason the method works.
:::

Mach's{{index:Mach, Ernst}} further propositions carry the rest of the content. The mass ratios are "independent of the character of the physical states (of the bodies) that condition the mutual accelerations produced, be those states electrical, magnetic, or what not": a body's mass found from a spring's push is the mass found from a collision or an electric repulsion. And "the accelerations which any number of bodies A, B, C, ... induce in a body K, are independent of each other", from which, Mach notes, the parallelogram of forces follows.[@mach1893, 243] Newton{{index:Newton, Isaac}} had stated that as his Corollary I. Forces on one body add as vectors:

F = F₁ + F₂ + … + Fₙ.  {#eq:superposition}

[Forces add as vectors](preset:FORCES_ADD) applies 3 N east and 4 N north to a box of 1 kg. Their sum is 5 N toward the point (3, 4), and the box, starting from rest, reaches (6, 8) m in 2 s, as x = ½(F/m)t² gives on each axis; the engine notices it at 2.001 s, within its 1 ms step. A ring beside it is pulled by the same two forces and a third of 5 N back along the line (−3, −4)/5. The three sum to (0, 0) N with a range of zero, since each is an exact decimal and the components cancel exactly, and the ring does not move at all.

Whether {{ref:eq:second-law}} says anything beyond a definition depends on the forces. If force meant only "mass times acceleration", the law would predict nothing. Its content lies in the laws that give forces independently of the motion they cause: the pull of a stretched spring, proportional to its stretch ({{ref:ch:13}}); gravitation, proportional to the two masses and falling as the inverse square of the distance ({{ref:ch:7}}); the push of a surface, whatever keeps two bodies from passing through each other ({{ref:ch:11}}). Given such a law, the second law turns forces into accelerations, the accelerations into a motion, and the motion into a prediction that can fail.

The engine computes {{ref:eq:second-law}} in the form the specification gives it, the net force times one over the mass, each with its range (A2.3). A mass must be surely positive, its whole range above zero, so that one over it never divides by a range that holds zero (A2.2). One over 20 has no exact binary64 value, so 200 N on 20 kg gives (10, 0) m/s² with a range of 1.2 × 10⁻¹⁵ m/s², and on 1000 kg, (0.2, 0) m/s² with a range of 2.9 × 10⁻¹⁷ m/s². Each step then takes the velocity and position forward by Euler's method of {{ref:ch:2}}, and declares its truncation in the position's range.

::: figure cart-and-car
{{svg:ch04.cart_and_car}}
One push of 200 N for 2 s, on a 20 kg cart and on a 1000 kg car: the two speeds rise along one curve, the car's fifty times lower, and stay at 20 m/s and 0.4 m/s once the push ends. The blue lines are the engine's velocities, stepped every 0.5 ms; their ranges, a few parts in 10¹³, are drawn as bands too thin to see. The pink dashed lines are the calculator's a = F/m, met to the last digit drawn. At 3 s the cart has gone 39.995 ± 0.005 m against the calculator's 40 m: Euler's method moves a body through each step at the velocity it began with, and the 5 mm it falls behind is the truncation the engine declares.
:::

[One push, a cart and a car](preset:CART_AND_CAR) is the scene of {{ref:fig:cart-and-car}}. It is Tier 1's trigger answered: the engine of {{ref:ch:3}} could give each body an acceleration but had no way to say why the same push should speed the cart fifty times as much as the car.

## Weight, and the two masses {#sec:two-masses}

A body near the Earth is pulled toward the Earth's centre. That pull is its {{define:weight}}, and the book uses the word for the pull and for nothing else.[^weight] To keep the question of the opening open, the body's response to the pull and its resistance to acceleration must be given different names. Let the {{define:gravitational mass}} m_g measure how strongly the Earth pulls the body, so that its weight is m_g g, with g the field, a vector of N/kg pointing down; and let the {{define:inertial mass}} m_i be the mass of {{ref:eq:second-law}}. A body falling under its weight alone then has m_i a = m_g g, so

a = (m_g/m_i) g.  {#eq:two-masses}

If the ratio m_g/m_i is the same for every body, every body falls with the same acceleration, which is Galileo's{{index:Galilei, Galileo}} result of {{ref:ch:2}}. Units can always be chosen to make the common ratio 1, and the engine sets the common ratio to 1: a body's weight is m g with the one mass m it has (A2.7), so in [Heavy and light fall together](preset:MASSES_FALL_TOGETHER) a 10 g marble, a 2 kg ball and a 10 kg ball dropped from 20 m keep heights equal bit for bit at every step, and all three reach the ground at 2.021 s by the engine's 1 ms clock, against the calculator's 2.0203 s. The engine builds the equality in. Whether nature does is a question for experiment.

[^weight]: MIT's course 8.01 gives "weight" the other meaning in common use, the reading of a bathroom scale, which is zero in free fall.[@lewin1999lecture7] The book calls that the scale's reading, and {{ref:sec:elevator}} derives it.

Newton's{{index:Newton, Isaac!pendulum experiment}} pendulums answer it, once the pendulum's equation is written with both masses. A bob hangs from a thread of length L and swings through a small angle θ from the vertical. The component of its weight along its arc is −m_g g sin θ, and its acceleration along the arc is L d²θ/dt², so the second law along the arc reads

m_i L d²θ/dt² = −m_g g sin θ.  {#eq:pendulum}

For small angles sin θ ≈ θ, with a relative error under θ²/6, which is 0.17 % at a swing of 0.1 rad. The equation becomes d²θ/dt² = −(m_g g/(m_i L)) θ, the equation of simple harmonic motion that {{ref:ch:13}} solves; its solution repeats with the period

T = 2π √(m_i L/(m_g g)).  {#eq:period}

The period depends on the masses only through their ratio. Two bobs of equal weight and equal outside, on equal threads, swing in step exactly when their ratios m_g/m_i are equal. Let them differ by a small share η, the bob of gold having m_g/m_i larger by the factor 1 + η. Its period is then shorter by the factor 1/√(1 + η) ≈ 1 − η/2, so on each swing it gains ηT/2 on the other, and after N swings it has gained NηT/2. The two are half a swing apart, one bob coming forward as the other goes back, after

N = 1/η swings.  {#eq:half-swing}

The share η is the quantity every later experiment measures. Clifford Will{{index:Will, Clifford M.}} defines it from the accelerations of two bodies in the same field, as η = 2|a₁ − a₂|/|a₁ + a₂|, and calls it the {{define:Eötvös ratio}}.[@will2014, 7]

Newton's{{index:Newton, Isaac!pendulum experiment}} threads were 11 feet, 3.3528 m. Under the Earth's pull at its mean radius, g = G M/R² = 9.820 22 m/s² from the engine's constants, {{ref:eq:period}} gives a period of 3.671 s. A difference of a thousandth in the two masses would put the boxes half a swing apart after a thousand swings, an hour and a minute; a careful observer watching through an afternoon would see a quarter of that, and Newton's claim of a thousandth fits the experiment he describes. A difference of a millionth would take forty days to show as plainly, and pendulums swinging freely for forty days are beyond any laboratory: the air, the thread and the observer all fail first.

::: figure pendulums
{{applet:ch04.pendulums}}
Newton's test, worked on the engine's arithmetic. Choose the difference η between the two masses and the thread's length, and read the period, the difference per swing, the swings and the time until the two boxes are half a swing apart, and how far out of step they are after the time watched. With Newton's 11 ft and η = 10⁻³ the boxes part by half a swing in about an hour; at Eötvös's 5 × 10⁻⁹ the same pendulums would need 23 years.
:::

The next steps replaced the pendulum by instruments that integrate a difference over time without needing the bodies to swing. Loránd Eötvös{{index:Eötvös, Loránd}}, with Desiderius Pekár{{index:Pekár, Desiderius}} and Eugen Fekete{{index:Fekete, Eugen}}, hung two bodies of different materials from the ends of a horizontal beam on a fine torsion wire. The Earth's rotation tilts the direction of the effective pull slightly away from the true pull of the Earth, by the share of the centrifugal acceleration in it, so a body whose ratio m_g/m_i differed from its partner's would feel a different mix of the two and twist the beam. Rotating the whole balance by 180° reverses the twist, and no twist was found; their report of 1922{{experiment:eotvos1922-balance}}{{chronology:eotvos1922}} set an upper limit on η of about 5 × 10⁻⁹ between platinum and each of eight materials, a wood, a light alloy, copper, water and a salt solution among them.[@eotvos1922, 65–66; @kiraly2007, slide 26] Torsion balances in Seattle, rotated continuously to modulate the signal, reached 2 × 10⁻¹³{{experiment:eotwash-balance}}.[@will2014, 8] The MICROSCOPE satellite carried two test masses, one of a titanium alloy and one of platinum, in free fall around the Earth for two and a half years, and measured the electrostatic forces needed to keep them together. Its final result{{experiment:microscope2022-eta}}{{chronology:microscope2022}} is

η(Ti, Pt) = [−1.5 ± 2.3 (stat) ± 1.5 (syst)] × 10⁻¹⁵,  {#eq:microscope}

with standard uncertainties at one standard deviation.[@touboul2022, abstract] Combined in quadrature the two uncertainties are 2.7 × 10⁻¹⁵. Newtonian mechanics, with the two masses equal as a law, predicts η = 0 exactly; the measurement lies 0.55σ from it, and the verdict, statistical as every comparison with a measurement is, is that they agree.

::: figure eta
{{svg:ch04.eta_bounds}}
How small a difference between the mass that falls and the mass that resists each test could have seen, on a logarithmic scale: Newton's pendulums (his own claim of a thousandth), the torsion balance of Eötvös, Pekár and Fekete (about 5 × 10⁻⁹ against platinum for each of eight materials, as their paper of 1922 gives it), the Eöt-Wash torsion balances (2 × 10⁻¹³, as Will's review of 2014 gives them), and the MICROSCOPE satellite (one standard uncertainty, 2.7 × 10⁻¹⁵, its two uncertainties combined). Twelve decades in three centuries, and no difference found.
:::

The equality of the two masses holds, then, to fifteen decimal places, and classical mechanics has no reason for it. Gravity might have pulled on charge, or on the number of nucleons, or on anything else; it pulls on inertia. {{ref:sec:elevator}} shows that the equality makes a uniform gravitational field impossible to tell, from inside a falling box, from no field at all.

The field g of the presets in this part is a uniform field of 9.8 m/s², pointing down everywhere. The Earth's pull is G M/r², pointing at the Earth's centre, and the uniform field is its limit near the ground. At the mean radius R the engine's constants give G M/R² = 9.820 22 ± 5.9 × 10⁻⁸ m/s², the range set by three standard uncertainties in the measured G M, and the pull falls with height h by the factor R²/(R + h)², which is 1 − 2h/R to first order: 6.3 × 10⁻⁶ of itself over a 20 m drop. The 9.8 m/s² of the presets is a round figure close to the pull less the rotation's share: at the equator of a spherical Earth the engine's numbers give 9.820 22 − 0.033 88 = 9.786 34 m/s². {{ref:ch:7}} derives the uniform field as the limit of the inverse square with its bound, and [Where the uniform field comes from](preset:UNIFORM_FIELD_FROM_NEWTON) drops two balls from 490 m side by side, one in each.

## The elevator, and frames that accelerate {#sec:elevator}

A passenger of mass m stands on a scale in an elevator whose upward acceleration is a. Two forces act on the passenger: the weight, m g downward, and the push N of the scale's platform upward, which is what the scale measures. The passenger moves with the elevator and so has its acceleration, and the second law, taken upward, reads N − m g = m a. The scale therefore reads

N = m (g + a).  {#eq:scale}

At rest or at steady speed, a = 0 and the scale reads the weight. Speeding up on the way up, or slowing on the way down, it reads more; slowing on the way up, less. If the cable is gone and the elevator falls freely, a = −g and the scale reads nothing: the passenger is {{define:weightless}} in the sense of the scale, though the Earth pulls on the passenger exactly as before. Walter Lewin{{index:Lewin, Walter}} makes the point in the title of his lecture on the subject, which calls "zero gravity in orbit" a misnomer.[@lewin1999lecture7] The crew of a space station 400 km up is pulled by the Earth with (R/(R + h))² = 0.885 of the pull at the ground, and floats because the station and the crew fall together around the Earth.

::: figure elevator
{{svg:ch04.elevator}}
What a scale reads under a 70 kg passenger through an elevator ride, by {{ref:eq:scale}} with g the Earth's pull at its mean radius: 687.4 N at rest and at steady speed, 792.4 N while speeding up at 1.5 m/s², 582.4 N while slowing at 1.5 m/s², and, in the shaded stretch, nothing at all in free fall. Each reading carries its range, 4.1 × 10⁻⁶ N from the uncertainty of the Earth's G M, too small to draw; in free fall the reading is m (g − g), and one number less itself is zero exactly.
:::

The same ride looks different from inside the elevator. Let X(t) be the position of the elevator's floor in an inertial frame, A = d²X/dt² its acceleration, and x′ = x − X(t) a body's position measured from the floor. Differentiating twice gives a′ = a − A, and multiplying by the body's mass and using the second law in the inertial frame,

m a′ = F − m A.  {#eq:fictitious}

In the elevator's frame the second law holds in its usual form if a force −m A is added to the real forces F. This added force acts on every body in proportion to its mass, it has no source in any other body, and it has no reaction: nothing pushes back on anything with +m A. It is called a {{define:fictitious force}}, and it is the price of using a frame that accelerates. The price buys the first law back. The passenger standing still on the floor has a′ = 0, and in the elevator's frame the three forces balance: N − m g − m A = 0, which is {{ref:eq:scale}} again.

::: figure elevator-applet
{{applet:ch04.elevator}}
A passenger on a scale, worked on the engine's arithmetic. Move the elevator's acceleration and the passenger's mass and read the floor's push from the ground, N = m (g + a), and the balance inside the elevator, where the fictitious force −m a joins the weight. Tick free fall: the push becomes zero exactly, and inside the falling elevator the weight and the fictitious force cancel.
:::

The fictitious force −m A and the weight m_g g have the same form. Both act on every body, both are proportional to a mass, and if the two masses are equal, as {{ref:sec:two-masses}} found them to fifteen decimal places, a uniform field g and an acceleration −g of the frame are indistinguishable by any experiment on the motion of bodies inside the elevator. In a freely falling elevator, A = g, and the two cancel for every body at once: dropped keys float beside the passenger, as they would far from any planet. Einstein{{index:Einstein, Albert}} took this indistinguishability as an assumption in 1907, the "völlige physikalische Gleichwertigkeit" of a gravitational field and a corresponding acceleration of the frame, and built general relativity on it.[^einstein] The cancellation is exact only for a uniform field. The Earth's real pull points toward its centre and weakens with height, so in a falling box of finite size two keys at different heights or at opposite walls drift slowly apart: the tidal effect that {{ref:ch:7}} computes.

[^einstein]: Section 17 of Einstein's{{index:Einstein, Albert}} paper of 1907 [@einstein1907, 454] says, in the book's translation, that since all bodies are accelerated alike in a gravitational field, "we therefore wish to assume in what follows the complete physical equivalence of a gravitational field and a corresponding acceleration of the reference system", and calls the assumption's value heuristic. The Epilogue returns to it.

A frame that turns gives fictitious forces of its own. Let a frame rotate at a constant angular velocity ω about a fixed axis, and let a body be at rest in it at a distance r from the axis. In the inertial frame the body moves on a circle of radius r at speed ωr, and its acceleration is ω²r toward the axis, so the real forces on it must sum to m ω²r toward the axis. In the rotating frame the body is at rest, and the first law holds there only if a fictitious force

F_cf = m ω² r,  {#eq:centrifugal}

pointing away from the axis, is added to balance them: the {{define:centrifugal force}}. A body moving in the rotating frame feels a second fictitious force, the {{define:Coriolis force}}, −2m ω × v′, which turns its path sideways; {{ref:ch:15}} derives both from the transformation of the equations of motion, and the Foucault pendulum measures the second. At the Earth's equator the centrifugal acceleration is ω²R = 0.033 88 m/s², which is why a spring balance carried from a pole to the equator reads less.

Newton{{index:Newton, Isaac}} saw that rotation, unlike uniform motion, shows itself. In the Scholium to his Definitions he describes a bucket of water hung from a twisted cord and let spin: at first the water's surface stays flat while the bucket turns round it, then the water takes up the motion and climbs the sides, "forming itself into a concave figure, (as I have experienced)". The curvature appears when the water turns, relative to the bucket or not, and Newton concluded that "this endeavour does not depend upon any translation of the water in respect of the ambient bodies".[@newton1729, Def., Scholium] What the water turns relative to, if not the bucket, Newton answered with absolute space, and Mach{{index:Mach, Ernst}} answered with the distant masses of the universe. The book takes the operational answer of {{ref:sec:first-law}}: the water turns relative to the inertial frames, which free bodies pick out, and a frame relative to which the water's surface is curved without a force to curve it is a frame in which fictitious forces must be added.

## Universes with other laws {#sec:bent}

The engine refuses two things this chapter has discussed. A mass that is zero, negative, or possibly either is refused (A2.2), and no fictitious force is ever added, since the frame is inertial (A2.10). Both refusals encode laws of our universe, and working out what would happen without them shows what the laws exclude.

Suppose a body could have a negative inertial mass. Let a body of mass +m and a body of mass −m push on each other with a pair of forces, +F on the first and −F on the second, as the third law requires. By {{ref:eq:second-law}},

a₁ = F/m,  a₂ = (−F)/(−m) = F/m.  {#eq:negative-mass}

The two accelerate in the same direction, at the same rate, for as long as the push lasts: the negative mass is drawn toward its pusher, which runs away from it, and the pair moves off together with no external cause. No conservation law is broken. Their total momentum, m v₁ + (−m)v₂, stays zero, since the two velocities stay equal; their kinetic energy, ½m v₁² − ½m v₂², stays zero for the same reason. What fails is the expectation that a system left to itself stays where it is. A pair of positive masses can push on each other only in a way that leaves their centre of mass in place, as {{ref:ch:6}} proves; with one mass negative, the centre of mass is no longer between them, and the pair can push itself along without limit. In our universe every inertial mass ever measured is positive, and A2.2 states it.

Suppose instead that the two masses differed, that gravity pulled on something other than inertia. Then {{ref:eq:two-masses}} would give different materials different accelerations, Galileo's{{index:Galilei, Galileo}} result would fail, and a freely falling laboratory would carry its own gravity, different for keys of brass and of aluminium. The universe would admit a preferred mixture of materials and no principle of equivalence. MICROSCOPE's measurement, {{ref:eq:microscope}}, is the measured distance of our universe from that one.

## What force and mass establish {#sec:conclusion}

The first law defines the inertial frames, the frames in which free bodies move straight and evenly, and asserts that such frames exist. In them the ratio of two masses is measured by what the bodies do to each other, with no force assumed, and force is then mass times acceleration, a definition that gains content from the laws of force: the spring, gravitation, contact. Forces add as vectors. Weight is one such force, and it is proportional to the inertial mass of every body yet tested, to 3 parts in 10¹⁵; the engine builds that equality in, and the experiments of three centuries justify it. A frame that accelerates can keep the laws in their form at the price of fictitious forces, proportional to mass and without reaction, and because weight is proportional to the same mass, a falling frame cancels a uniform field.

The second law says how a force changes a velocity from instant to instant. It does not yet say what a force accomplishes over a distance, or what a moving body carries that lets it climb a hill or break a wall. {{ref:ch:5}} takes up that question, with the quantity whose conservation Leibniz{{index:Leibniz, Gottfried Wilhelm}} set against Descartes{{index:Descartes, René}}.

## Problems

::: problem carousel conceptual
A puck slides without friction across a rink while a child on a carousel at the rink's edge watches it. Describe the puck's path as the child sees it, and say why the child cannot use the first law to conclude that a force acts on the puck.
::: shows
A curved path in the carousel's frame; the first law holds only in inertial frames, which the carousel's is not; in the carousel's frame the curvature is accounted for by the centrifugal force of {{ref:eq:centrifugal}} and the Coriolis force, fictitious forces with no source and no reaction.
:::

::: problem first-from-second conceptual
The first law looks like the special case F = 0 of the second. Explain why it is stated separately, using Lange's definitions.
::: shows
The first law defines the inertial frame and the inertial timescale in which the second is to hold, and asserts that a frame in which three free bodies move straight and evenly makes every free body move straight and evenly; the second law, read in an arbitrary frame, would be false.
:::

::: problem galilean derivation
Starting from x′ = x − Vt with V constant, derive v′ and a′, and show that a body obeying F = m a in the first frame obeys F = m a′ in the second. Then repeat with V = V₀ + At and find the extra term.
::: shows
v′ = v − V and a′ = a; with an accelerating frame a′ = a − A, so m a′ = F − m A, {{ref:eq:fictitious}}.
:::

::: problem two-mass-pendulum derivation
From {{ref:eq:pendulum}}, derive the period, {{ref:eq:period}}, for small swings, and show that two pendulums whose ratios m_g/m_i differ by a small share η are half a swing apart after 1/η swings. Find the bound on the error of the small-angle form at an amplitude of 0.1 rad.
::: shows
T = 2π √(m_i L/(m_g g)); a period shorter by the factor 1/√(1 + η) ≈ 1 − η/2, a gain of ηT/2 per swing, half a period after N = 1/η swings; |sin θ − θ| ≤ θ³/6, a relative error under θ²/6 = 0.17 %.
:::

::: problem plumb-line derivation
On a spherical Earth turning at ω, find the effective field at latitude λ, the vector sum of the pull g₀ toward the centre and the centrifugal acceleration ω²R cos λ away from the axis. Show that a plumb line deviates from the line to the centre by an angle of about ω²R sin 2λ/(2g₀), and evaluate its largest value with the numbers of {{ref:sec:first-law}}.
::: shows
The two components of the effective field, the deviation angle to first order in ω²R/g₀, its largest value at λ = 45°, 0.033 88/(2 × 9.820 22) = 1.7 × 10⁻³ rad, or 0.099°.
:::

::: problem station estimate
Estimate the Earth's pull on a crew member of 70 kg aboard a station 400 km up, as a share of the pull at the ground and in newtons, and explain what a scale bolted to the station's floor reads.
::: shows
(R/(R + h))² = (6371/6771)² = 0.885, about 608 N; the scale reads zero, since station and crew fall freely together and {{ref:eq:scale}} gives N = m (g + a) with a = −g at that height.
:::

::: problem eotvos-pendulum estimate
How many swings, and how long, would Newton's 11-foot pendulums need to show a difference η = 5 × 10⁻⁹ as half a swing? Use the result to explain why the torsion balance replaced the pendulum.
::: shows
2 × 10⁸ swings at 3.671 s, about 23 years; no pendulum swings freely so long, while a torsion balance turns a steady difference into a steady twist that can be read at once.
:::

::: problem ring computational
Load [Forces add as vectors](preset:FORCES_ADD) and read the ring's velocity and position, with their ranges, at the stop. Then change the third force to (−3.000001, −4) N and run again. Explain both results from the engine's arithmetic.
::: shows
The ring's velocity exactly zero, range zero, since three exact decimals sum to zero exactly; with the changed force a net force of 10⁻⁶ N and an acceleration of 10⁻⁶ m/s², the ring moving 2 μm in 2 s, with a range that holds the calculator's value.
:::

::: problem cart-lag computational
In [One push, a cart and a car](preset:CART_AND_CAR), read the cart's position and its range at 1 s, 2 s and 3 s, and compare each with the calculator. Show that the lag is ½ a t dt while the push acts and stays fixed afterwards, and halve the step to check.
::: shows
At 2 s and after, a lag of ½ × 10 × 2 × 0.0005 = 0.005 m, the declared range; halving dt halves it; the lag stops growing when the force stops, since Euler's velocity is then exact.
:::

::: problem negative-pair computational
For the pair of masses +m and −m of {{ref:sec:bent}}, pushed apart by a force F for a time t, write the positions and velocities of both, and the position of the point Σm x/Σm. Explain why the engine refuses to set the scene up, citing the assumption.
::: shows
Both bodies at ½(F/m)t² from their starts and moving at (F/m)t; total momentum and kinetic energy zero throughout; the point Σm x/Σm undefined, since the total mass is zero; A2.2 refuses a mass not surely positive.
:::

## Further reading

- Isaac Newton, *The Mathematical Principles of Natural Philosophy*, translated by Andrew Motte (1729): the Definitions and their Scholium, the Axioms or Laws of Motion, and Book III, Proposition VI, on the pendulums. The modern translation by I. Bernard Cohen and Anne Whitman (1999), with Cohen's guide, is the one to read alongside it.
- Ernst Mach, *The Science of Mechanics*, translated by Thomas J. McCormack (1893), chapter II: the critique of Newton's definitions and the definition of mass by mutual accelerations.
- Ludwig Lange, "On the Law of Inertia" (1885), translated by Herbert Pfister in *The European Physical Journal H* (2014): the inertial system defined.
- Clifford M. Will, "The Confrontation between General Relativity and Experiment", *Living Reviews in Relativity* (2014), §2.1: the tests of the equality of the two masses, from Newton's pendulums to torsion balances.
- Pierre Touboul and others, "MICROSCOPE Mission: Final Results of the Test of the Equivalence Principle", *Physical Review Letters* (2022).
- MIT 8.01, *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin, Lectures 6 and 7: Newton's laws, and weight, perceived gravity and weightlessness.
- The engine's account of this chapter's laws: Tier 2's notes, `docs/tier_notes/tier2.md`.
