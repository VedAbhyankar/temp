# Contact, impact and friction

Lay a block of oak on a plank of oak and lift one end of the plank slowly. At ten degrees the block stays where it is, and at twenty it still stays. Somewhere past twenty-three degrees it starts, all at once, and slides away faster and faster. The equation of motion of {{ref:ch:12}} has an account of the slide and none of the rest. The block's weight has a part m g sin θ along the plank, which is not zero at ten degrees, and the block does not move: so the plank pushes the block along its own surface, by exactly as much as the weight pulls, up to a limit and no further. The plank also pushes across its surface, by whatever keeps the block from sinking into the wood. Neither push has a law of the kind that gravitation has, a rule giving the force from the places of the bodies. Each is whatever the motion needs, inside bounds that experiment fixes.

The same holds, in a sharper form, when two bodies strike. Newton's pendulums gave the parting speed of two balls as a fraction of their meeting speed, five ninths for wool and fifteen sixteenths for glass ({{ref:ch:9}}), and left the fraction as a property of the pair to be measured. The forces that act in such a blow last a fraction of a millisecond, and they are set by what happens where the two surfaces meet. The push along a surface was measured first, by Amontons in 1699 and by Coulomb in the 1770s and 1780s, with springs, weights and cords.

::: figure tilt
{{svg:ch15.tilting_plane}}
A block of oak on a bed of oak whose tilt rises by 0.1 degree a second from 20 degrees. Left: the bed at the tilt where the block lets go, 23.14 degrees; the dashed lines bound the cone of the pushes the bed's friction allows, whose half-angle φ has tan φ = μ = 1/2.34, Coulomb's ratio for oak after some minutes of rest. The push the block needs to stay put is straight up, against its weight; at the slip it lies along the edge of the cone. Right: the distance the block has slid down the bed against the tilt, from the run. It stays at zero until 23.140 degrees and then grows as the square of the time.
:::

## Amontons and Coulomb {#sec:amontons-coulomb}

### Amontons's laws

Guillaume Amontons{{index:Amontons, Guillaume}} read a memoir on the resistance in machines to the Académie Royale des Sciences in December 1699, printed in the Académie's volume for that year.[@amontons1699] He pressed pieces of copper, iron, lead and wood, each smeared with old pork fat, against surfaces of the same kinds. The load came from a bent wooden strut acting as a spring, and the force needed to slide the piece was read on a spring balance. He found the force to slide about a third of the load, nearly the same for all four materials, and the same whether the piece touched by a large face or a small one.[@hutchings2021amontons] {{chronology:amontons1699-friction}}

The Académie's minute book records his conclusion, which Ian Hutchings translates from the manuscript:

::: forms Amontons, the Académie's minutes for December 1699, in Hutchings's translation
The resistance caused by friction "only increases or decreases" with the load, "and not according to whether the bodies that slide are more or less extended".[@hutchings2021amontons]
::: modern
F = μ N,

with F the force that keeps the sliding going, N the push across the surfaces, and μ, a number that belongs to the pair of surfaces; μ ≈ 1/3 for Amontons's greased metals and wood. The area of contact does not appear.
:::

The second half of the claim was the surprising one. A brick laid flat presses on the floor with the same weight as the brick stood on its end, over a third of the area, and it seemed obvious to the members that a broader face had more to rub. Philippe de La Hire repeated the test at once with blocks of wood whose faces stood in the ratio 1 to 8 under one load, and found that each needed the same force to start.[@hutchings2021amontons]

### Coulomb's sleds

Charles-Augustin Coulomb{{index:Coulomb, Charles-Augustin}} took up the question as a military engineer posted to the naval dockyard at Rochefort, where he could load sleds with thousands of pounds. His *Théorie des machines simples* won the Académie's prize of 1781 and was printed in 1785.[@coulomb1785machines] {{chronology:coulomb1785-friction}} The apparatus of his first chapter is a table on which lies a fixed bed of oak, 8 pieds long, 16 pouces wide and 3 pouces thick. On the bed slides a sled, whose face of contact is 1 pied 4 pouces wide and so long that the face covers 3 square pieds. A cord from the sled runs along the bed and over a pulley of guaiac wood, 1 pied across, at the bed's end, and a scale hung from the cord takes weights until the sled moves ({{ref:fig:apparatus}}).[@coulomb1785machines, chap. 1] The sled is loaded with weights to the pressure wanted. The units are the old French ones:

- the pied du roi, 0.3248 m, of 12 pouces, each of 12 lignes;
- the livre poids de marc, 0.4895 kg.

A coefficient of friction is the ratio of two forces, so the livre cancels from every result.

::: figure apparatus
{{svg:ch15.coulomb_apparatus}}
Coulomb's apparatus in elevation, redrawn from the dimensions of his first chapter: the fixed bed of oak, 8 pieds by 16 pouces by 3 pouces, the sled's face of contact, 2¼ pieds along the bed by 1 pied 4 pouces across, the pulley of guaiac 1 pied across, and the cord to the hanging weight P. The height of the sled and of its load is not given in the memoir and is drawn dashed.
:::

Coulomb measured two things that his predecessors had not separated: the pull that starts a sled at rest, and the friction of a sled already sliding. For oak sliding on oak, dry, he found the second close to a ninth of the pressure: "a little more than the ninth", and he proposed to take the pressure to the friction as 9½ to 1.[@coulomb1785machines, art. 44] For the first he found something new. The pull needed to start the sled depended on how long it had stood. His ninth article sets out three sleds of oak on oak, dry, along the grain; the forces are as printed, in livres:

::: forms Théorie des machines simples, art. 9, the sleds of oak after rest (as printed)
First experiment: the sled alone, 74 livres; after one minute and after ten minutes of rest, a pull of 30 livres. Second: the sled loaded to 874 livres, its own weight included; after one minute and after an hour, "indistinctement", 406 livres. Third: the sled loaded to 2474 livres; after half a second of rest the friction was found to be 586 livres; "il a augmenté pendant deux secondes, où on l'a trouvé de 1106"; "après une minute et deux heures de repos, l'on a eu également 1116".[@coulomb1785machines, art. 9]
::: modern
μ_s = F/N, the starting pull F over the pressure N, both in livres. Each printed force is uncertain by one livre in its last digit, so the standard uncertainty of a ratio is

σ(μ) = μ √((1/F)² + (1/N)²).

| pressure N | rest | starting pull F | μ_s = F/N | σ | atan μ_s |
|---|---|---|---|---|---|
| 74 | 1 min, 10 min | 30 | 0.405 | 0.015 | 22.1° |
| 874 | 1 min, 1 hour | 406 | 0.4645 | 0.0013 | 24.9° |
| 2474 | 0.5 s | 586 | 0.2369 | 0.0004 | 13.3° |
| 2474 | 2 s | 1106 | 0.4470 | 0.0004 | 24.1° |
| 2474 | 1 min, 2 hours | 1116 | 0.4511 | 0.0004 | 24.3° |
:::

Worked out for the heaviest sled after two hours:

μ_s = 1116/2474 = 0.4511,

σ(μ_s) = 0.4511 × √((1/1116)² + (1/2474)²) = 0.4511 × 9.83 × 10⁻⁴ = 4.4 × 10⁻⁴.

The table holds two separate findings. Along each row of the same rest, the ratio is nearly the same though the pressure changes thirty-fold, from 74 to 2474 livres: friction proportional to the load, Amontons's law, now for dry oak at loads of a ton. Down the column of the heaviest sled, the ratio climbs from 0.237 after half a second to 0.447 after two seconds and stays near 0.45 after two hours. The three one-minute ratios, 0.405, 0.4645 and 0.4511, differ by more than their printed σ: either the reading of a start scatters more than a livre, or the ratio depends a little on the pressure, which the memoir does not settle. In his nineteenth article Coulomb sums up the oak after several minutes of rest as a pressure 2.34 times the friction, μ_s = 1/2.34 = 0.427.[@coulomb1785machines, art. 19] Iron sliding dry on iron or on copper showed no such growth with the time of rest.[@coulomb1785machines, chap. 1, exper. 20–23]

::: figure repose
{{svg:ch15.coulomb_repose}}
Coulomb's oak on oak, dry: the ratio of the pull that starts the sled to the pressure, against the time the sled had rested, on a logarithmic axis. Each dot is one of the starts of his ninth article, with its bar of one livre in the printed force; a start read at two rests is drawn at both. The band is his ratio for oak already sliding, between 1/9.5 and 1/9. The friction of rest rises from near the friction of sliding to more than four times it within two seconds, and then hardly changes.
:::

The findings together are *Coulomb's law of friction*{{index:Coulomb's law of friction}}. Two surfaces pressed together by the push N across them can give each other a push F along them, the friction, with

F ≤ μ_s N while they stick,  F = μ_k N against the motion while they slide.  {#eq:coulomb}

The {{define:coefficient of static friction}} μ_s and the coefficient of kinetic friction μ_k are properties of the two surfaces and their state: dry or greased, rested or not. For Coulomb's oak, μ_s = 0.427 after a long rest and μ_k = 0.108. Inside the bound the friction is not fixed by the law: on a block that sticks it is whatever keeps the block from sliding, as the push across is whatever keeps it from sinking. Only the slide gives friction a value of its own.

### The angle of repose

A block on a bed tilted θ is pulled along the bed by the part of its weight m g sin θ and pressed into it by the part m g cos θ. While it sticks, the bed pushes back with N = m g cos θ across and F = m g sin θ along. Equation {{num:eq:coulomb}} lets it stick while

m g sin θ ≤ μ_s m g cos θ,

tan θ ≤ μ_s.  {#eq:repose}

The mass and the pull of the Earth cancel. The steepest tilt at which a block can rest, atan μ_s, is the *angle of repose*{{index:angle of repose}} of the pair of surfaces, and it measures μ_s without a scale: for Coulomb's oak after long rest, atan(1/2.34) = 23.139°.

The same statement has a picture. The bed's whole push on the block, the vector sum of N and F, makes with the bed's normal an angle whose tangent is F/N. Coulomb's law allows every push whose angle is at most φ, with tan φ = μ_s: the allowed pushes fill a {{define:cone of friction}} about the normal, a wedge of half-angle φ in the plane of {{ref:fig:tilt}}. A block at rest needs a push straight up, equal to its weight, and that push leans from the bed's normal by the tilt θ itself. It lies inside the cone while θ ≤ φ. At θ = φ it lies along the cone's edge, and past it no push the bed can give will hold the block.

The run of {{ref:fig:tilt}} raises the bed by 0.1 degree each second from 20 degrees, and the block holds through the state at 31.39 s, where the tilt is 23.139°, and slides from the state at 31.40 s, at 23.140°. Equation {{num:eq:repose}} puts the slip at 23.1395°, between the two. The bed turns about its foot while the block rests, so the block moves on a circle about the hinge and needs a push toward it of m l ω² for a turning rate ω at the distance l from the hinge; with ω = 0.1 degree a second and l = 1 m, that delays the slip by 1.6 × 10⁻⁵ degree, beneath the run's resolution of 0.001 degree.

::: sim
`worlds/book/COULOMB_TILTING_PLANE.scene` writes the block of 74 livres, 36.223 kg, as one coordinate, its distance up the bed, whose place turns with the tilt 20° + 0.1° t; the Earth pulls it from its centre. The friction is a Rayleigh function, `dissipation friction = mu * block * gm / distance(Block, Centre)^2 * cos(tilt) * sqrt(dot(Block.v, along)^2)`, μ N times the speed along the bed, positively homogeneous of degree one in the velocity. For such a function the solver steps the world event by event (A19.10): at rest it holds the block while the other forces lie inside the set of forces the function allows, μ N along the bed either way, and lets it go along the would-be motion otherwise; a stop is found by bisecting the step. Two limits stand in the world and its principles report. The function has one coefficient for rest and for sliding, so μ_k cannot be set below μ_s in the same world; and N is written as the part of the weight across the bed, since the coordinate has eliminated the bed and the bed's push is no variable of the solver. Run on the reference engine at 0.01 s in 13 s by `python3 tools/book_figures/part2_contact_runs.py COULOMB_TILTING_PLANE`.
:::

### A friction that does not depend on the speed

The friction of sliding in equation {{num:eq:coulomb}} has no speed in it. Coulomb tested that with the same apparatus. A sled pulled along the bed by a hanging weight greater than its friction moves off from rest. If the friction is the same at every speed, the force on the sled and its weight is constant, the motion is uniformly accelerated, and the distances grow as the squares of the times, as in Galileo's fall ({{ref:ch:5}}). Coulomb timed the sled over a course of 4 pieds with a pendulum that beat half-seconds, and compared the time of the first 2 pieds with the time of the last 2.

::: forms Théorie des machines simples, chap. 2, the sled timed over four pieds
"Les deux premiers pieds ont été parcourus dans un temps un peu plus que double des deux derniers": the first two feet were run in a little more than double the time of the last two. The times stood "à peu près comme 100 est à 42", about as 100 is to 42; and so "il fallait que la force retardatrice du frottement fût aussi une quantité constante", the retarding force of friction had to be a constant quantity too.[@coulomb1785machines, chap. 2]
::: modern
With t₁ the time of the first 2 pieds and t₂ − t₁ the time of the last 2, both counted in beats of the pendulum,

(t₂ − t₁)/t₁ ≈ 42/100 = 0.42,

"a little more than double" being t₁ > 2 (t₂ − t₁). A constant retarding force, with the constant pull of the weight, gives the sled a constant acceleration a, and the ratio of the times is then a number fixed by the course alone, worked out below.
:::

The ratio follows from uniform acceleration. From rest, with the acceleration a, the distance s is reached at t = √(2s/a). The first half of a course of length L takes

t₁ = √(L/a),

the whole course

t₂ = √(2L/a) = √2 t₁,

and the second half t₂ − t₁ = (√2 − 1) t₁. The ratio of the second half's time to the first's is

(t₂ − t₁)/t₁ = √2 − 1 = 0.414,  {#eq:sled-ratio}

the same for every load, weight and coefficient. Coulomb's 100 to 42 is 0.42.

::: figure sled
{{svg:ch15.sled_run}}
A sled of 874 livres on Coulomb's bed of oak, pulled from rest by a hanging weight of 120 livres, sliding with Coulomb's friction for oak on oak, 1/9.5 of the pressure. The line is the run, the rings the closed form ½ a t² with a = 0.2766 m/s². The sled covers 2 pieds in 2.167 s and 4 pieds in 3.065 s: the last two pieds take 0.414 of the time of the first two, √2 − 1.
:::

The world `COULOMB_SLED` sets a sled of 874 livres, the second sled of the ninth article, on the bed, pulled by a weight of 120 livres; the weight is the program's own, since the memoir's tractions for its timed runs are not legible in the copy read. The sled and the weight share one coordinate, the length of cord drawn over the pulley, so both are accelerated by the weight's pull less the friction:

a = g (P − μ_k N_s)/(M_s + M_P) = 9.8202 m/s² × (58.74 − 427.82/9.5)/(427.82 + 58.74) = 0.2766 m/s²,

with N_s = M_s g the pressure of the sled and P = M_P g the hanging weight, all in kilograms and their weights. The run reaches 2 pieds at 2.167 292 s and 4 pieds at 3.065 017 s, against the closed form's 2.167 294 s and 3.065 017 s. The second half of the course takes 0.414 213 of the first half's time, and √2 − 1 = 0.414 214.

::: sim
`worlds/book/COULOMB_SLED.scene`: a coordinate `drawn`, the sled at (drawn, 0.1 m) and the weight at a fixed place across from the pulley, falling by `drawn`, so the cord is inextensible and the pulley's mass and friction are left out (Coulomb put the pulley's friction at a hundred-and-fiftieth part of the sled's). The friction is `mu * sled * gm / distance(Sled, Centre)^2 * norm(Sled.v)`, a Rayleigh function of degree one (A19.10). From rest the weight's pull exceeds the set of forces the friction allows, so the run lets the sled go at once. Run at 0.005 s on the reference engine in 6 s; the times are read where the coordinate crosses 2 and 4 pieds.
:::

### Why the area drops out

Amontons's two laws have a reason that took until the twentieth century to find. Surfaces that look flat touch only at the tips of their roughness, and the tips are crushed until the real area of contact, much smaller than the face, carries the load at the yield pressure of the softer material. Double the load and twice as many tips, or each tip twice as broad, carry it; widen the face and the same real area is spread over more, fewer tips. The force to slide is the force to shear the junctions at the tips, so it goes as the real area, and so as the load, whatever the face.[@bowden1950, chap. 1] The growth of Coulomb's oak with the time of rest fits the same picture: under load, the junctions creep and grow, fast at first and then slowly.

## Restitution {#sec:restitution}

Newton's experiments with pendulums fixed the second half of his law of the blow, v_B − v_A = e (u_A − u_B), with e the ratio of parting to meeting speed, and found e near 5/9 for balls of wound wool, a little less for cork, almost the same as wool for steel, and about 15/16 for glass ({{ref:ch:9}}). The simplest measurement of e needs one ball and a floor.

### The bouncing ball

A ball falls from rest through the height h₀ onto a floor so massive that the floor does not move. It meets the floor at v₀ = √(2 g h₀) and leaves it at e v₀, and rises to

h₁ = (e v₀)²/(2g) = e² h₀.

Each rise starts with e times the speed of the fall before it, so each rise is e² of the one before, and the time each flight takes, up and down again, is

τ_n = 2 e v_{n−1}/g,

e times the time of the flight before. The flights form a geometric series. The first fall takes t₀ = √(2 h₀/g), the first flight 2e t₀, the next 2e² t₀, and the ball comes to rest on the floor after

T = t₀ + 2 e t₀ (1 + e + e² + …) = t₀ (1 + e)/(1 − e),  {#eq:bounce-time}

a finite time, after infinitely many bounces. For glass, e = 15/16, a fall of 0.5 m takes t₀ = 0.3191 s, and T = 0.3191 s × 31 = 9.89 s. The infinitely many bounces are a property of the model, in which e is the same at every speed; a real ball's last bounces are not like its first.

What sets e is the floor and the ball. Model their meeting as a spring of stiffness k that pushes while the ball presses into the floor, with a dashpot beside it that resists the speed of pressing by the force c v. A ball of mass m pressing into such a contact moves as a damped oscillator through half a cycle:

m d²x/dt² = −k x − c dx/dt,

with x the depth of pressing. With ω = √(k/m) and the damping ratio ζ = c/(2 √(k m)), the ball leaves the floor after the time π/(ω √(1 − ζ²)) with

e = exp(−π ζ/√(1 − ζ²)).  {#eq:dashpot-e}

::: proof The parting speed of a spring and a dashpot
The idea: the depth follows a damped cosine, and half a period of it reverses the speed and shrinks it by the decay of the envelope.

1. Write ω_d = ω √(1 − ζ²). For ζ < 1 the solution that starts at x = 0 with the speed v₀ is x(t) = (v₀/ω_d) e^{−ζ ω t} sin(ω_d t).
2. The ball leaves the floor when x returns to zero, at t = π/ω_d. (The spring alone would pull it back from there; the contact acts only while x > 0.)
3. The speed is dx/dt = (v₀/ω_d) e^{−ζ ω t} (ω_d cos(ω_d t) − ζ ω sin(ω_d t)). At t = π/ω_d the sine is zero and the cosine −1, so dx/dt = −v₀ e^{−ζ ω π/ω_d}.
4. So e = e^{−π ζ ω/ω_d} = exp(−π ζ/√(1 − ζ²)), the same at every speed v₀.
:::

A linear contact gives an e that does not depend on the speed, which is Newton's assumption. Equation {{num:eq:dashpot-e}} also turns round: for e = 15/16,

π ζ/√(1 − ζ²) = ln(16/15) = 0.064 539,

ζ = 0.064 539/√(π² + 0.064 539²) = 0.020 539.

The world `GLASS_BALL_BOUNCES` drops a glass ball one inch across, 0.021 45 kg, from 0.5 m onto such a floor, with k = 2 × 10⁵ N/m and the dashpot c = 2ζ √(k m) = 2.6906 kg/s; the closed form gives a contact of 1.0291 ms. Its run ({{ref:fig:bounce}}) gives:

| bounce | top of the rise | ratio to the rise before | parting ÷ meeting speed | time in contact |
|---|---|---|---|---|
| 1 | 0.439 35 m | 0.878 71 | 0.937 57 | 1.0298 ms |
| 2 | 0.386 07 m | 0.878 77 | 0.937 64 | 1.0298 ms |
| 3 | 0.339 26 m | 0.878 71 | 0.937 53 | 1.0299 ms |
| 4 | 0.298 11 m | 0.878 70 | 0.937 66 | 1.0299 ms |
| 5 | 0.261 95 m | 0.878 70 | 0.937 59 | 1.0300 ms |

against e² = 0.878 91 and e = 0.9375. The run's ratios lie a little above e and its rises a little below e², by 1 and 2 parts in 10⁴. While the ball is pressed into the floor its weight acts too, so the oscillation of the proof is centred below the floor's level by m g/k, which is 1.05 μm, a thousandth of the deepest pressing, and the ball is fastest there; the run measures parting and meeting speeds where the ball crosses the floor's level itself. Each flight lasts 0.937 39 to 0.937 43 of the one before.

::: figure bounce
{{svg:ch15.bounce}}
A glass ball one inch across, let fall with its lowest point 0.5 m above a glass floor, from the run; the floor is a spring of 2 × 10⁵ N/m with a dashpot set to part the ball at 15/16 of its meeting speed. The tops of the rises are labelled with their heights. The rings are 0.5 m × (15/16)²ⁿ, the rises that a ratio of 15/16 at every bounce predicts.
:::

::: sim
`worlds/book/GLASS_BALL_BOUNCES.scene` writes the floor as a potential and a Rayleigh function of the ball's height h above it: `potential floor = 1 / 2 * k * overlap^2` and `dissipation dashpot = 1 / 2 * damper * share * dot(Ball.v, Ball.v)`, with `overlap` the smooth ramp (√(h² + s²) − h)/2 and `share` its slope, s = 1 μm, as Chapter 9's pendulums write their contact. Nothing in the world names a ratio of rebound; the dashpot was set from equation {{num:eq:dashpot-e}}. The stiff contact makes the enclosed run widen until it stops, so `tools/book_figures/emitted_runs.py` runs the world's emitted step of the fourth-order Runge–Kutta rule as C on doubles, at 5 μs, about two hundred steps to a contact, in 3 s.
:::

### Impulses: Poisson and Darboux

Newton's e is a ratio of velocities. A second definition counts the blow itself. The push across the contact grows while the bodies press together and falls while they spring apart; split the blow at the instant of greatest pressing, when the two contact points have stopped approaching, into the *compression* before and the *restitution* after. Siméon-Denis Poisson took the impulse of the restitution, the integral of the push over that part, as a fixed fraction of the impulse of the compression.[@darboux1880, 141] For two bodies meeting along the line of their centres the two definitions agree: the impulse of the compression stops the relative motion, the impulse of the restitution restarts it, and their ratio is the ratio of the relative speeds. Gaston Darboux{{index:Darboux, Gaston}} put the point in terms of the normal impulse itself.

Darboux's memoir of 1880 is about blows with friction. A ball that strikes a floor at a slant also slides on it during the blow, and the floor's friction pushes back along the surface. He took the friction during the blow to follow the ordinary law while the surfaces slide.

::: forms Darboux, "Étude géométrique sur les percussions et le choc des corps", 1880
For perfectly elastic bodies the compression ends "quand l'intégrale ∫ N dt a acquis la moitié de sa valeur définitive", when the integral ∫ N dt has reached half its final value: "c'est le point que l'on admettait dans la théorie de Poisson", the point admitted in Poisson's theory.[@darboux1880, 143] While the bodies slide, the tangential percussions are "égales à la valeur commune des percussions normales multipliée par le coefficient de frottement", equal to the common value of the normal percussions multiplied by the coefficient of friction.[@darboux1880, 146]
::: modern
N is the push across the contact and P(t) = ∫₀ᵗ N dt the normal impulse, Darboux's percussion, up to the instant t of the blow. With P_c its value at the end of the compression and P_f its final value, Poisson's ratio is e = (P_f − P_c)/P_c, so

P_c = P_f/(1 + e),

and Darboux's half, P_c = P_f/2, is the case e = 1. While the contact slides, the friction's impulse J along the surface grows with the normal one,

dJ = μ dP,

with μ Coulomb's coefficient of sliding, the law of equation {{num:eq:coulomb}} integrated over the blow.
:::

The normal impulse then serves as the clock of the blow: as it grows from zero, the friction's impulse grows with it at the rate μ, and the slip of the contact point is followed until it stops or the blow ends.

::: example slanted-ball A glass ball strikes a floor at a slant
We follow the slip of the contact point as the normal impulse grows, in Darboux's manner, and see whether the friction can stop it before the blow is over.

A ball of radius r and mass m, I = (2/5) m r², strikes a level floor at 2 m/s and 45 degrees, with no spin, so that its velocity has the parts u = 1.4142 m/s along the floor and w = 1.4142 m/s into it. The floor and the ball have e = 15/16, and μ is the coefficient of friction during the blow.

Every impulse below is written per unit of the ball's mass. The normal impulse is P/m = (1 + e) w = 1.9375 × 1.4142 m/s = 2.7400 m/s. The contact point slides forward at u − r ω, where ω is the ball's spin, positive when it turns forward. A friction impulse J against the slide slows the centre by J/m and spins the ball forward by J r/I = (5/2) J/(m r), so it changes the slip by

ΔJ (1/m + r²/I) = (7/2) ΔJ/m.

To stop the slip from u = 1.4142 m/s takes the impulse J_s with J_s/m = (2/7) u = 0.4041 m/s. The friction can give up to μ P/m = 2.7400 μ m/s during the blow. So:

- if μ ≥ 0.4041/2.7400 = 0.1475, the slip stops during the blow and the ball leaves rolling, with u′ = u − J_s/m = (5/7) u = 1.0102 m/s and ω′ r = 1.0102 m/s;
- if μ < 0.1475, it slides throughout, and u′ = u − μ (1 + e) w; for μ = 0.1, u′ = 1.1402 m/s.

The ball rises at e w = 1.3258 m/s. It leaves at atan(1.0102/1.3258) = 37.3° from the vertical in the first case and at atan(1.1402/1.3258) = 40.7° in the second, against the 45° at which it came. A rough floor sends a slanted ball off more steeply than it arrived, with forward spin.

The rebound of a ball depends on two numbers of the pair of surfaces, e and μ, and on whether the slip stops inside the blow. For a ball, whose centre lies on the normal through the contact point, the slip does not change the normal motion, and Newton's and Poisson's e agree. For a body whose centre of mass lies off that normal, a rod striking at its end, the friction during the blow changes the normal speed as well, and the two definitions give different rebounds.
:::

## Constraints {#sec:constraints}

The floor's push across its surface and the bed's push along it while the block sticks are forces of one kind: each is fixed by a condition on the motion and has no law of its own. A {{define:constraint}} is such a condition: a rod that keeps a bob at a fixed distance from its pivot, a bead held on a wire, a floor that a foot may not enter. The force that keeps it is a constraint force{{index:constraint force}}, and it takes whatever size the condition needs.

### Forces that do no work

Jean le Rond d'Alembert{{index:Alembert, Jean le Rond d'}} gave the general principle in his *Traité de dynamique* of 1743. Each body of a system connected by rods, threads and surfaces would move, if it were free, with the motion the applied forces give it. Each such motion can be split into the motion the body takes and a motion that the connections destroy; the destroyed motions must be such that, if they alone were impressed, the system would stay in equilibrium.[@alembert1743, part 2, chap. 1] The problem of motion becomes a problem of statics, the balance of the destroyed motions, which the connections settle by the rules of equilibrium of levers and strings.

Lagrange wrote the condition of equilibrium in the *Méchanique analitique* as a sum of works, and with it d'Alembert's principle.[@lagrange1788] For a connection written as a condition g(q) = 0 on the coordinates q, the motions it allows are those with $∇g · q̇ = 0$, tangent to the surface g = 0. An ideal connection, a rod with no friction at its pins, a smooth wire, does no work on any motion it allows. That fixes the direction of its force: the force 𝐐 of an ideal constraint lies along ∇g,

𝐐 = λ ∇g,  {#eq:multiplier}

with a number λ, the {{define:Lagrange multiplier}}, that the condition fixes.

::: proof A force that does no work on the allowed motions lies along the gradient
Claim: if 𝐐 · δq = 0 for every δq with ∇g · δq = 0, and ∇g ≠ 0, then 𝐐 = λ ∇g for one number λ.

The idea: take away from 𝐐 its part along ∇g; what is left is itself an allowed motion, and doing no work on itself, it is zero.

1. Let λ = (𝐐 · ∇g)/(∇g · ∇g) and 𝐑 = 𝐐 − λ ∇g.
2. Then ∇g · 𝐑 = 𝐐 · ∇g − λ ∇g · ∇g = 0, so 𝐑 is an allowed motion.
3. By the hypothesis 𝐐 · 𝐑 = 0, and λ ∇g · 𝐑 = 0 by step 2. Subtracting, 𝐑 · 𝐑 = 0, so 𝐑 = 0 and 𝐐 = λ ∇g.
:::

The pendulum shows the two ways of holding a body to a condition. A bob of mass m on a light rod of length l from a fixed pivot can be written by its angle alone, so that the rod has been eliminated before the motion is computed: the angle is the one coordinate the rod leaves free. Or it can be written as a free point (x, y), with the condition

g = √(x² + y²) − l = 0

held by a multiplier. The equations of motion are then m 𝐚 = 𝐅 + λ ∇g, and ∇g is the unit vector from the pivot to the bob, so λ is the rod's push outward, the negative of its tension. Differentiating the condition twice gives one equation more, which fixes λ at each instant from the place and the velocity.

The world `PENDULUM_ON_A_JOINT` hangs two bobs of 1 kg on rods of 1 m, let go 60 degrees from the vertical: one written by its angle, the other a free point held by a multiplier. Both swing with the period 2.151 754 s, the joint's bob in 2.151 754 1 s and the angle's in 2.151 754 2 s, and the closed form for this amplitude, 4 K(sin 30°) √(l/g) with K the complete elliptic integral and g = 9.8202 m/s², is 2.151 754 3 s. The two bobs never differ in angle by more than 9 × 10⁻⁷ rad. The joint holds its bob at 1 m to 1 × 10⁻¹³ m, and the energy of the world stays the same to 7 × 10⁻⁸ J, the rounding of its potential energy, as equation {{num:eq:multiplier}} says it must: the joint's push lies across every motion the joint allows.

::: sim
`worlds/book/PENDULUM_ON_A_JOINT.scene` writes the joint as `constraint rod distance(Bob, Pivot) - length = 0 m`. Written as `distance(Bob, Pivot) = length`, the language recognizes a rod to an anchor and eliminates it by the bob's angle; written as a difference, no rule eliminates it, and the solver holds it by a Lagrange multiplier, projecting the state back onto g = 0 after each step (decision I1). Run on the reference engine at 0.002 s, 4.4 s of motion in 164 s.
:::

### Floors and walls: constraints that only push

A rod pulls and pushes. A floor only pushes: it keeps a foot from going down into it and lets it go up freely. Its condition is an inequality, g(q) ≥ 0, with g the height of the foot, and its force acts along ∇g with a multiplier that is never negative:

g ≥ 0,  λ ≥ 0,  λ g = 0.  {#eq:unilateral}

The third condition says that the floor pushes only where the foot touches it. While g = 0 and the floor pushes, the foot slides along the floor; when the multiplier the motion needs would turn negative, the floor would have to pull, and instead the foot leaves it. Such a {{define:unilateral constraint}} switches between holding and letting go, and the instant of the switch is part of the motion to be found.

A ladder leaning against a smooth wall on a smooth floor shows the switch. Let it go from rest. Its foot slides out along the floor and its top down the wall, until the wall would have to pull, and from then on the top leaves the wall. The moment can be found for any ladder.

::: proof The top of a ladder leaves a smooth wall at two thirds of its starting height
Claim: a straight ladder of length 2l, of any distribution of its mass m with its centre of mass at its middle and moment of inertia I = m k² about it, let go from rest at the angle θ₀ with the floor against a smooth wall on a smooth floor, leaves the wall when sin θ = (2/3) sin θ₀.

The idea: while both ends touch, the middle moves on a circle about the corner, its horizontal speed grows only while the wall pushes, and the wall stops pushing where that speed is greatest.

1. While both ends touch, the middle is at (l cos θ, l sin θ) from the corner. Its speed is $l θ̇$, and the ladder turns at $θ̇$.
2. Nothing does work but the weight, so $½ m (l² + k²) θ̇² = m g l (sin θ₀ − sin θ)$, and $θ̇² = 2 g l (sin θ₀ − sin θ)/(l² + k²)$.
3. The only horizontal force is the wall's push, so the wall pushes while the middle's horizontal speed, $l sin θ θ̇$, grows, and would have to pull once it falls.
4. Its square is $l² sin²θ θ̇² = C sin²θ (sin θ₀ − sin θ)$, with C = 2 g l³/(l² + k²). As θ falls, s = sin θ falls from sin θ₀, and s² (sin θ₀ − s) is greatest where 2 s sin θ₀ − 3 s² = 0, at s = (2/3) sin θ₀.
5. The top is at the height 2 l sin θ, so it leaves the wall at two thirds of its starting height, whatever k.
:::

The world `LADDER_LEAVES_THE_WALL` sets a ladder 3 m long, three masses of 5 kg at its foot, middle and top, at 60 degrees, with its top at 2.598 076 m: the floor and the wall are written as two unilateral constraints. The closed form has the top leave the wall at the height 1.732 051 m and the angle 35.264°. In the run, the wall's push, which is the whole ladder's horizontal acceleration times its mass, starts at 38.27 N and falls through zero at 0.629 09 s, where the top is at 1.732 051 m and the ladder at 35.264 39°. After that nothing pushes the ladder sideways, and its middle keeps the horizontal speed it had there, 1.304 189 m/s against the closed form's 1.304 190 m/s ({{ref:fig:ladder}}). While both ends touch, the foot stays on the floor to 7 × 10⁻¹⁵ m and the top on the wall to 3 × 10⁻¹⁰ m.

::: figure ladder
{{svg:ch15.ladder}}
A ladder 3 m long let go at 60 degrees against a smooth wall on a smooth floor, from the run. Left: the ladder every 0.08 s, blue while its top is on the wall and pink after; the dashed mark is two thirds of the top's starting height. Right: the wall's push on the top against the time, which falls to zero where the top leaves, and the height of the top.
:::

::: sim
`worlds/book/LADDER_LEAVES_THE_WALL.scene` writes the ladder as three coordinates, the middle's x and y and the angle, and three bodies whose places follow from them, so that the ladder is rigid by construction; `constraint floor Foot.y at_least 0 m` and `constraint wall Top.x at_least 0 m` are held by multipliers that only push. The solver finds the active set at each state (each closed constraint that is not opening, less any whose multiplier would pull) and finds the instant a multiplier falls below zero by bisecting the step (decision I1). The reduction reads the wall's push from the change of the horizontal momentum between states. Run on the reference engine at 0.5 ms, 0.88 s in 254 s; the energy stays within 6 × 10⁻⁷ J of −9.384 707 5 × 10⁸ J, the rounding of the potential energy measured from the Earth's centre.
:::

### Painlevé's rod

A rigid body held by a unilateral constraint with Coulomb's friction can have no motion at all, or two. Paul Painlevé{{index:Painlevé, Paul}} found the difficulty in 1895.[@painleve1895] Take a uniform rod of length 2l and mass m, its lower end A on a rough floor, leaning at the angle θ with its centre G above and to the right of A, and let A slide to the left, away from G's foot. The floor pushes up on A with N and the friction pushes A to the right with μ N. With I = m l²/3 about G:

m ẍ_G = μ N,  m ÿ_G = N − m g,  I θ̈ = N l (μ sin θ − cos θ).

The last line is the turning effect of the floor's push at A, whose place relative to G is −l (cos θ, sin θ). The height of A is y_A = y_G − l sin θ, so

ÿ_A = ÿ_G − l cos θ θ̈ + l sin θ θ̇².

Put in $ÿ_G$ and $θ̈$:

ÿ_A = (N/m) (1 + 3 cos²θ − 3 μ sin θ cos θ) − g + l θ̇² sin θ.  {#eq:painleve}

Write it $ÿ_A = p N/m + b$, with $p = 1 + 3 cos²θ − 3 μ sin θ cos θ$ and $b = l θ̇² sin θ − g$. The floor obeys equation {{num:eq:unilateral}} with $ÿ_A$ in place of g: $N ≥ 0$, $ÿ_A ≥ 0$, $N ÿ_A = 0$. For small μ, p > 0 and there is one answer: N = 0 if b ≥ 0, and N = −m b/p otherwise. If μ is large enough that p < 0, a push makes the end accelerate down into the floor, and:

- if b < 0, N = 0 gives $ÿ_A = b < 0$, into the floor, and $ÿ_A = 0$ needs N = −m b/p < 0, a pull: no answer;
- if b > 0, both N = 0, the end lifting off, and N = −m b/p > 0, the end staying on the floor, satisfy every condition: two answers.

The coefficient p is negative where μ > (1 + 3 cos²θ)/(3 sin θ cos θ) = (tan²θ + 4)/(3 tan θ), which is least at tan θ = 2, θ = 63.43°, with μ = 4/3 ({{ref:fig:painleve}}).[@cheesman2021painleve] No material has a coefficient as large as 4/3 often, and the rod was long taken for a curiosity. It shows that the rigid body and Coulomb's law together are not a closed theory: the push across the contact, which the rigid body leaves to the condition, cannot always be fixed by it. The way out is to give the contact a stiffness, so that the push follows from how far the bodies press into each other, as the floor of the bouncing ball did; a rigid body is then the limit of a very stiff one, and the paradoxical motions become very short, violent episodes of that stiff contact.

::: figure painleve
{{svg:ch15.painleve}}
The region where a uniform rod sliding on one end, away from its centre's foot, has no motion or two: above the curve μ = (tan²θ + 4)/(3 tan θ), a push across the floor drives the end down into it. The curve is lowest, μ = 4/3, at θ = 63.43°.
:::

::: sim
No world of this chapter poses Painlevé's rod. A Rayleigh function of degree one must be isotropic in all the velocities of the world (A19.10), while the friction at the end of a rod acts on the slip of one point, a combination of the rod's three velocities; and the friction needs the floor's push, which a unilateral constraint holds as a multiplier that no Rayleigh function can read. A compliant floor with a regularized friction can be written, and is listed as a preset needed.
:::

## Where two shapes touch {#sec:touch}

A stiff contact needs to know where two bodies meet and how far they press into each other. Two questions stand in the way: whether two shapes overlap at all, and, if they do, what force their overlap makes.

### Convex shapes and the separating axis

A set of points is {{define:convex set|convex}} if it contains the whole segment between any two of its points: a disc, a box, a triangle, a ball, but not a ring or a letter L. Two convex shapes that do not touch can always be told apart by a plane between them.

::: proof The separating hyperplane theorem
Claim: if C and D are convex, closed and disjoint, and one of them is bounded, there is a vector 𝐚 and a number b with 𝐚 · 𝐱 > b for every 𝐱 in D and 𝐚 · 𝐲 < b for every 𝐲 in C.

The idea: take the nearest points of the two sets; the plane halfway between them, at right angles to the segment that joins them, separates the sets, because a point of D on the wrong side would give a nearer pair.

1. The distance |𝐱 − 𝐲| over 𝐱 in D and 𝐲 in C has a least value, attained at a pair 𝐝, 𝐜, because one set is bounded and both are closed. It is greater than zero, since the sets are disjoint.
2. Let 𝐚 = 𝐝 − 𝐜. Suppose a point 𝐱 of D had 𝐚 · 𝐱 < 𝐚 · 𝐝. The points 𝐝 + t (𝐱 − 𝐝), 0 ≤ t ≤ 1, lie in D, by convexity. Their squared distance from 𝐜 is f(t) = |𝐚 + t (𝐱 − 𝐝)|², and f′(0) = 2 𝐚 · (𝐱 − 𝐝) < 0, so for small enough t, a point of D is nearer to 𝐜 than 𝐝 is, against step 1. So 𝐚 · 𝐱 ≥ 𝐚 · 𝐝 on D.
3. In the same way 𝐚 · 𝐲 ≤ 𝐚 · 𝐜 on C.
4. And 𝐚 · 𝐝 − 𝐚 · 𝐜 = |𝐚|² > 0. With b = 𝐚 · (𝐜 + 𝐝)/2, D lies on one side of the plane 𝐚 · 𝐱 = b and C on the other, each at least |𝐚|²/2 from it in the measure 𝐚 · 𝐱.
:::

The theorem is in Boyd and Vandenberghe's book on convex optimization.[@boyd2004convex, §2.5.1] For two convex polygons in a plane it gives a finite test. Their projections on a line along 𝐚 are two intervals, and the shapes are apart exactly when, along some direction, the two intervals do not overlap. The direction need not be searched for: it can always be taken at right angles to one of the polygons' edges.

::: proof The separating axis of two convex polygons
Claim: two disjoint convex polygons C and D have disjoint projections on the normal of at least one of their edges.

The idea: the set of differences 𝐱 − 𝐲 is itself a convex polygon whose edges are those of C and D, and a convex polygon that misses the origin has an edge whose line has the origin on its outer side.

1. Let E be the set of all differences 𝐱 − 𝐲, 𝐱 in D and 𝐲 in C. It is convex: a point of the segment between 𝐱₁ − 𝐲₁ and 𝐱₂ − 𝐲₂ is the difference of a point between 𝐱₁ and 𝐱₂ and a point between 𝐲₁ and 𝐲₂. Its edges are parallel to the edges of D and of C, since walking round E one walks along an edge of one polygon while staying at a corner of the other.
2. The polygons are disjoint, so 𝐱 − 𝐲 is never zero: E misses the origin.
3. A convex polygon is the set of points that lie on the inner side of the lines of all its edges. The origin is not in E, so it lies on the outer side of the line of some edge. Let 𝐦 be the normal of that edge pointing into E. Then 𝐦 · 𝐳 ≥ h for every 𝐳 in E, with h > 0 the distance of that line from the origin. The edge is an edge of C or of D, by step 1.
4. So 𝐦 · 𝐱 − 𝐦 · 𝐲 ≥ h > 0 for every 𝐱 in D and 𝐲 in C: the projections on 𝐦 are disjoint, at least h apart.
:::

The test is then a short loop: for each edge normal of either polygon, project both polygons on it and compare the intervals. A square of side 2 and a triangle, drawn in {{ref:fig:sat}}, have five distinct edge normals between them; along three the projections overlap, and along the other two they are apart, by 0.900 along the square's normal (1, 0) and by 0.697 along one of the triangle's. In three dimensions the candidates are the face normals of each body and the cross products of an edge of one with an edge of the other, fifteen for two boxes.[@gottschalk1996obbtree, §5] Where the shapes do overlap, the axis of least overlap gives the direction of the push and the depth of the pressing, the two numbers a stiff contact needs. That direction and depth can be taken for granted for a ball, whose overlap with a floor or another ball is fixed by the distance of the centres.

::: figure sat
{{svg:ch15.separating_axis}}
A square of side 2 and a triangle that do not touch, and the gap between their projections along each of their edge normals, the units those of the square's side. Along the square's normal (1, 0) the projections, drawn beneath, are 0.900 apart: that axis separates the two shapes. Along the triangle's edge normal (0.974, 0.225) they are 0.697 apart; along the other three normals they overlap, and the gap is negative.
:::

### Hertz's contact

Heinrich Hertz{{index:Hertz, Heinrich}} was twenty-three when he wrote "Ueber die Berührung fester elastischer Körper", on the contact of solid elastic bodies, dated Berlin, January 1881, and printed in Crelle's *Journal* in 1882.[@hertz1882] {{chronology:hertz1882}} He took two elastic bodies with curved surfaces, pressed together by a force F, and found from the theory of elasticity the shape of the small flat region where they touch, the pressure across it and how far the bodies approach. For two spheres of radii R₁ and R₂, of Young's moduli E₁, E₂ and Poisson's ratios ν₁, ν₂, write the reduced radius R_r and the reduced modulus E_r:

1/R_r = 1/R₁ + 1/R₂,  1/E_r = (1 − ν₁²)/E₁ + (1 − ν₂²)/E₂.

Hertz's results, in this notation:

- the bodies touch over a circle of radius $a = (3 F R_r/(4 E_r))^{1/3}$;
- their centres approach by $δ = a²/R_r$;
- the pressure across the circle is greatest at its centre and falls to zero at its edge as √(1 − r²/a²);
- the force is $F = (4/3) E_r √R_r δ^{3/2}$, stiffer the more the bodies press, unlike a spring's.

The force is the derivative of an energy,

V = (8/15) E_r √R_r δ^{5/2},  {#eq:hertz-energy}

so an elastic contact keeps the energy of a blow, and two such bodies part with the speed they met, e = 1.[@johnson1985contact, §4.2, §11.1]

Hertz applied this to the impact of two spheres in the last section of his paper. Two bodies of reduced mass m_r = m₁ m₂/(m₁ + m₂) meeting at the relative speed v press together until the energy V has taken their energy of relative motion:

½ m_r v² = (8/15) E_r √R_r δ_m^{5/2},

δ_m = (15 m_r v²/(16 E_r √R_r))^{2/5}.  {#eq:hertz-approach}

The contact lasts

T = 2.9433 δ_m/v,  {#eq:hertz-time}

or, written out, $T = 2.8683 (m_r²/(R_r E_r² v))^{1/5}$: slower blows last longer, as the inverse fifth root of the speed.

::: proof The duration of Hertz's impact
The idea: the approach δ obeys an equation of energy alone, and the time to the deepest point is a fixed number times δ_m/v.

1. While the bodies press, the energy of relative motion and the elastic energy add to a constant: $½ m_r (dδ/dt)² + (8/15) E_r √R_r δ^{5/2} = ½ m_r v²$. With equation {{num:eq:hertz-approach}} this is $(dδ/dt)² = v² (1 − (δ/δ_m)^{5/2})$.
2. The time from first touch to the deepest point is the integral of dt = dδ/(dδ/dt) from δ = 0 to δ_m. With x = δ/δ_m it is $(δ_m/v) ∫₀^1 dx/√(1 − x^{5/2})$.
3. Put $x^{5/2} = y$. The integral becomes $(2/5) ∫₀^1 y^{−3/5} (1 − y)^{−1/2} dy$, which is (2/5) B(2/5, 1/2) = (2/5) Γ(2/5) Γ(1/2)/Γ(9/10), with B Euler's beta function and Γ his gamma function. Numerically it is 0.4 × 2.218 16 × 1.772 45/1.068 63 = 1.471 64; Hertz gives 1.4716.
4. The parting takes as long as the pressing, so T = 2 × 1.471 64 δ_m/v = 2.9433 δ_m/v.
:::

Hertz worked his example for two equal balls of steel, 25 mm in radius, meeting at 10 mm/s: the circle of contact grows to a radius of 0.13 mm, and the contact lasts 0.00038 s.[@hertz1882, 171] Two balls of steel as large as the Earth, meeting at the same speed, would stay in contact for nearly 27 hours: T grows as the radius, since m_r grows as R³ and $m_r²/R_r$ as R⁵.

::: forms Hertz, "On the contact of elastic solids", the impact of two steel spheres, in the English translation of 1896
"When the radius of the spheres is 25 mm., the velocity 10 mm/sec, then a_m = 0·13 mm., T = 0·00038 sec"; for spheres as large as the earth, the duration of contact would be "nearly 27 hours".[@hertz1896miscellaneous, 162]
::: modern
For steel with E = 2.0 × 10¹¹ Pa, ν = 0.3 and density 7850 kg/m³, a ball of 25 mm radius has m = 0.5138 kg; for two equal balls m_r = 0.2569 kg, R_r = 12.5 mm and E_r = E/(2 (1 − ν²)) = 1.0989 × 10¹¹ Pa. At v = 0.01 m/s equation {{num:eq:hertz-approach}} gives δ_m = 1.309 μm and the radius of the circle of contact a = √(R_r δ_m) = 0.128 mm, which is Hertz's a_m, and equation {{num:eq:hertz-time}} T = 2.9433 × 1.309 μm/(0.01 m/s) = 385 μs. Hertz's 0.00038 s is 1.4 per cent shorter, and his rule for steel, which gives 378.6 μs, 1.7 per cent; his elastic constants for steel are folded into his own numerical coefficients and are not stated with them.
:::

The world `HERTZ_STEEL_BALLS` sets three pairs of Hertz's steel balls meeting at 0.01, 0.1 and 1 m/s, each pair pressing through the energy of equation {{num:eq:hertz-energy}} and nothing else:

| speed of approach | time of contact, run | equation {{num:eq:hertz-time}} | Hertz's rule for steel | deepest approach, run | greatest force |
|---|---|---|---|---|---|
| 0.01 m/s | 385.259 μs | 385.259 μs | 378.6 μs | 1.308 95 μm | 24.5 N |
| 0.1 m/s | 243.082 μs | 243.082 μs | 238.9 μs | 8.258 90 μm | 389 N |
| 1 m/s | 153.375 μs | 153.375 μs | 150.7 μs | 52.110 2 μm | 6162 N |

The times of contact of the runs agree with the closed form to 1 part in 10⁸; the deepest approaches agree with equation {{num:eq:hertz-approach}} to the figures shown; each pair parts at its meeting speed to 2 parts in 10¹⁰. Plotted against the time scaled by its contact, the three forces fall on one curve ({{ref:fig:hertz}}). A blow a hundred times faster is only 2.51 times shorter, since 100 to the power 1/5 is 2.51, and 250 times harder.

::: figure hertz
{{svg:ch15.hertz}}
Hertz's impact of two steel balls 25 mm in radius, from the run. Left: the force between the balls against the time, each scaled by its greatest value and its time of contact, for the speeds 0.01, 0.1 and 1 m/s: the three curves are one. Right: the time of contact against the speed of approach, on logarithmic axes; the dots are the runs, the line equation {{num:eq:hertz-time}} with steel's handbook constants, the dashed line Hertz's own rule for steel, 0.000024 R v^{−1/5} seconds with R in millimetres and v in millimetres a second, and the ring his figure of 0.00038 s.
:::

::: sim
`worlds/book/HERTZ_STEEL_BALLS.scene` writes each pair by two coordinates, the place of its middle and the gap between the spheres, so that the overlap needs no subtraction of nearly equal places; the overlap is the smooth ramp (√(g² + s²) − g)/2 of the gap g, s = 10⁻¹⁰ m, and the energy `8 / 15 * reduced * sqrt(radius / 2 * overlap) * overlap^2`, since the language takes a square root only of a quantity whose units have even powers (E405). Run by the emitted Störmer–Verlet step on doubles at 20 ns, 0.6 ms in 1 s. Written with the overlap computed from the distance of the bodies, the emitted step expanded (r − d)² into terms of 10⁻³ m² whose difference is 10⁻¹⁴ m², and the run stopped at its first step on the square root of a negative number.
:::

### The rigid body as a limit

Hertz's solution is the elastic body's answer, and it uses the static theory of elasticity during a blow, as if the stresses in each ball had time to settle at every instant. Hertz justified that: the time of contact is very small, he wrote, but very large compared with the time that elastic waves need to cross the region of contact.[@hertz1882, 168] For the balls of the table, sound in steel, 5960 m/s, crosses a ball 50 mm across in 8.4 μs,[@crc-sound] and the circle of contact at 0.01 m/s, 0.26 mm across, in 43 ns; the blow lasts 385 μs, forty-six times longer than the first and nine thousand times longer than the second. The balls ring a little after the blow, and that ringing takes a fraction of the energy that the static theory leaves out. At much higher speeds, or for long rods struck at one end, the waves are the whole story.

Equation {{num:eq:hertz-time}} shows how the rigid body arises. Make the material stiffer with everything else held: T goes as $E_r^{−2/5}$, and the deepest approach as $E_r^{−2/5}$ too. As E_r grows without bound the contact lasts no time and the balls do not press into each other at all, while the impulse they exchange stays what conservation of momentum and energy demand. The instantaneous blow of the rigid body is the limit of infinite stiffness, and since the speed of sound in a material goes as √(E/ρ), the limit of an infinite speed of sound. A rigid body is a body in which a push at one end is felt at once at the other.

The limit is singular in two ways. The rigid model fixes the outcome of a blow only once e is given, and e is what the elastic and inelastic details of the contact decide, which the limit has discarded. And with friction the rigid model can lose its answer altogether, as Painlevé's rod does. Both difficulties are worst when many contacts act at once. A box resting on a floor touches it at four corners, a stack of boxes at every face between them, a heap of sand at every grain, and each contact's push depends on all the others through the bodies they share. One contact, or two, can be worked out by hand, as the ladder's and the rod's were. Many at once are a problem of their own, of the inequalities of equation {{num:eq:unilateral}} written for every contact together and solved together.

## Problems

::: problem repose-angles computational
★ From the starts of Coulomb's ninth article, find the angle of repose of oak on oak after half a second, after two seconds and after two hours of rest, and the angle at which a sled already sliding would keep sliding at a steady speed.
::: shows
atan(586/2474) = 13.3°, atan(1106/2474) = 24.1°, atan(1116/2474) = 24.3°; a sliding sled keeps a steady speed at atan(1/9.5) = 6.0°.
:::

::: problem sled-viscous derivation
★★ Suppose the friction of Coulomb's sled grew in proportion to its speed, F = β v, with no other friction. Pulled from rest by a constant weight, how would the ratio of the times of the last two pieds and the first two of a four-pied course compare with √2 − 1? Is it the same for every weight?
::: shows
The sled approaches a steady speed v_T = P/β exponentially; x(t) = v_T (t − τ (1 − e^{−t/τ})), τ = M/β. The second half then takes a larger share of the time than √2 − 1 (it tends to 1 for a course long compared with v_T τ), and the ratio depends on the weight through v_T τ/L.
:::

::: problem bounce-total computational
★ A glass ball with e = 15/16 is dropped from 0.5 m. Find the time until it comes to rest by equation {{num:eq:bounce-time}}, the number of bounces before its rise is less than 1 mm, and the time taken by those bounces.
::: shows
T = 0.3191 s × 31 = 9.89 s; e^{2n} × 0.5 m < 0.001 m needs n > ln 500/(2 ln(16/15)) = 48.2, so the rise first falls below 1 mm after the 49th bounce. That bounce comes at t₀ (1 + 2e (1 − e⁴⁸)/(1 − e)) = 0.3191 s × 29.65 = 9.46 s, and the infinitely many bounces after it take the remaining 0.43 s.
:::

::: problem tennis-ball estimate
★★ The rules of tennis require a ball dropped from 100 inches onto a smooth, rigid block to rebound between 53 and 58 inches. What range of e does that allow, if the air is neglected? Why does the air matter more for a tennis ball than for a glass one?
::: shows
e = √(53/100) = 0.728 to √(58/100) = 0.762. A tennis ball's terminal speed is near 22 m/s and that of a glass ball one inch across near 38 m/s, so the air takes a larger share of a tennis ball's fall of 2.5 m.
:::

::: problem ladder-mass derivation
★★ Show that the result of the ladder, a top leaving the wall at two thirds of its starting height, holds for any distribution of the mass along the ladder with its centre of mass at the middle. Where does it change if the centre of mass lies at a distance c from the foot, away from the middle?
::: shows
Steps 1 to 5 of the proof never use k except in C, which drops out of the maximization. With the centre of mass at c from the foot, both ends touching, it is at ((2l − c) cos θ, c sin θ), and the energy gives $θ̇² = 2 g c (sin θ₀ − sin θ)/((2l − c)² sin²θ + c² cos²θ + k²)$. The factor in the denominator now changes with θ, so the wall still lets go where $(2l − c) sin θ θ̇$ is greatest, but at an angle that depends on c and k: for 2l = 2 m, θ₀ = 60° and k² = 0.1 m², sin θ = 0.494 sin θ₀ with c = 0.5 m and 0.760 sin θ₀ with c = 1.5 m. Two thirds belongs to c = l alone.
:::

::: problem painleve-check computational
★★ For a uniform rod at θ = 60° sliding away from its centre's foot with μ = 1.5, find p of equation {{num:eq:painleve}}. If the rod is sliding with $θ̇ = 0$, how many motions does the floor allow?
::: shows
p = 1 + 3 × 0.25 − 3 × 1.5 × 0.866 × 0.5 = −0.199 < 0. With $θ̇ = 0$, $b = −g < 0$: no N ≥ 0 satisfies the conditions, so there is no motion.
:::

::: problem sat-triangles derivation
★ Two triangles in a plane have six edge normals between them. Show that it is enough to test three directions when the triangles' edges are parallel in pairs, and give an example of two disjoint triangles that are separated along only one of their six normals.
::: shows
Parallel edges give the same normal up to sign, and the projection test along 𝐧 and −𝐧 is the same. Two long thin triangles crossed near their tips, each nearly touching the other's long edge, are separated only along the normal of the nearly touching edge.
:::

::: problem hertz-scaling estimate
★★★ Two balls of the same steel, 2.5 mm in radius, meet at 0.01 m/s. By how much is their contact shorter than for Hertz's 25 mm balls? Compare it with the time sound in steel takes to cross one of them, and say whether Hertz's static theory still holds.
::: shows
T ∝ R at a fixed speed, so 38.5 μs; sound crosses 5 mm of steel in 0.84 μs, so the blow is still 46 times longer than the crossing: the ratio T c/(2R) does not depend on R, and depends on the speed only as v^{−1/5}.
:::

## Further reading

- Charles-Augustin Coulomb, *Théorie des machines simples, en ayant égard au frottement de leurs parties, et à la roideur des cordages* (1785; reprinted Paris, Bachelier, 1821), chapters 1 and 2: the apparatus, the sleds of oak, the time of rest, and the sled timed over four feet.
- Ian M. Hutchings, "A note on Guillaume Amontons and the laws of friction" (2021): what Amontons measured, and La Hire's test of the area.
- Gaston Darboux, "Étude géométrique sur les percussions et le choc des corps" (1880): blows with friction, the normal impulse as the measure of the blow.
- Heinrich Hertz, "Ueber die Berührung fester elastischer Körper" (1882), in the English translation of his *Miscellaneous Papers* (1896): the contact of two spheres and the impact of two steel balls.
- K. L. Johnson, *Contact Mechanics* (1985), chapters 4 and 11: Hertz's theory set out in modern notation, and impact.
- Noah Cheesman, S. John Hogan and Kristian Uldall Kristiansen, "The geometry of the Painlevé paradox" (2021): the paradox and its resolution by compliance.
