# Falling

Among Galileo's{{index:Galilei, Galileo!inclined plane experiment}} working papers on motion, bound today as manuscript 72 of the Biblioteca Nazionale Centrale in Florence, is a sheet whose reverse side, folio 107v, carries a small table of three columns. The middle column counts from 1 to 8. The left column holds the squares of those counts, 1, 4, 9 and so on to 64. The right column holds eight distances, in the small unit Galileo called the *punto*: 33 as Drake{{index:Drake, Stillman}} reads the first, 32 as the electronic edition transcribes it, then 130, 298, 526, 824, 1192, 1620 and 2104.[@galileo-ms72, fol. 107v, C01; @drake1975music, 100–101, as quoted by R. Pisano and V. Cioci (2018)] The page states no apparatus, no date and no uncertainty. Drake reads the distances as those covered in equal times by a ball rolling from rest down a gently inclined plane, and the left column as Galileo's own comparison of them with the squares of the times;[@drake1978galileo, 86–91; @naylor1980projectile, 555–557] Renn, Damerow, Rieger and Camerota have read the same table as the heights of a hanging chain, a reading they call incompatible with Drake's.[@vergaracaffarelli2005, 8–9]

The table poses the two questions of this chapter. The first is what law a falling body obeys, and how well eight numbers written four hundred years ago, without a stated error, can establish it. The second is how a motion whose speed changes at every instant can be computed from its rates, by steps of finite length, with a proof of how far the steps have strayed. The first question has a history, and the chapter follows it: the folio, the mean-speed rule of the fourteenth century, and Galileo's published theorems, each in its author's own form and then mapped to the modern equation. The second has a logic, and the chapter follows that: the derivative and the definite integral as limits, the fundamental theorem that joins them, and the first numerical method, forward Euler, whose error at a fixed time is computed exactly and shrinks as the step does.

## Eight distances on folio 107v {#sec:folio}

The table below sets out the table as the electronic edition of the manuscript transcribes it, with the distances divided by the first. Galileo{{index:Galilei, Galileo!inclined plane experiment}} marked four of the distances with a sign, 130 and 1192 with a minus and 298 and 526 with a plus. The signs stand where a distance falls short of, or exceeds, a multiple of the first distance by the square of the time: 130 is a little less than 4 × 33 = 132, and 298 a little more than 9 × 33 = 297.

| Time | Square of the time | Distance, punti | Distance ÷ first (first = 33) | Sign on the folio |
|---|---|---|---|---|
| 1 | 1 | 33 or 32 | 1.00 | |
| 2 | 4 | 130 | 3.94 | − |
| 3 | 9 | 298 | 9.03 | + |
| 4 | 16 | 526 | 15.94 | + |
| 5 | 25 | 824 | 24.97 | |
| 6 | 36 | 1192 | 36.12 | − |
| 7 | 49 | 1620 | 49.09 | |
| 8 | 64 | 2104 | 63.76 | |

The margins of the sheet show how the distances were measured. Several of them are written out as a whole number of sixties and a remainder: 298 as 4 × 60 + 58, 526 as 8 × 60 + 46, 824 as 13 × 60 + 44, and 1189, three punti short of the 1192 in the table, as 19 × 60 + 49.[@galileo-ms72, fol. 107v, C02–C05] This is the arithmetic, Drake{{index:Drake, Stillman}} argues, of someone who laid a rule of 60 punti end to end along the groove and read the remainder off its divisions.[@drake1975music, 101, as quoted in @vergaracaffarelli2005, 2–3] A reading of such a rule is good to about a punto at each end, and the eight distances, read this way, carry an error of a few punti that the page does not state. Another block on the same sheet lists the odd numbers 1, 3, 5, …, 15.[@galileo-ms72, fol. 107v, C08] {{ref:sec:galileo}} shows why they belong beside the table.

::: margin
The *punto* is the unit of Galileo's{{index:Galilei, Galileo!inclined plane experiment}} measurements on this and other folios. Drake{{index:Drake, Stillman}} measured a line that folio 166r gives as 180 punti and found it 174 mm long, a punto of 29/30 mm; 180 divisions of Galileo's proportional compass, measured by Thomas Settle{{index:Settle, Thomas B.}}, span 169 mm, about 0.94 mm each, the value Drake used later;[@drake1975music, 101, as quoted in @vergaracaffarelli2005, 2–3; @drake1990pioneer, 10] Vergara Caffarelli{{index:Vergara Caffarelli, Roberto}} argues for 2.29 mm, a 240th of a Florentine braccio.[@vergaracaffarelli2005, 7] The analysis in this chapter uses ratios, which need no value for it.
:::

Two features of the table make it a test of a law and more than a record. The times are counted in equal units, so whatever the unit was, the time of the n-th entry is n units. And the comparison Galileo{{index:Galilei, Galileo!inclined plane experiment}} wrote down, distance against the square of the time, is a comparison of ratios: neither the length of a punto nor the length of his unit of time enters it. The fourth column of the table shows the ratios running 1, 3.94, 9.03, 15.94, 24.97, 36.12, 49.09 and 63.76 against the squares 1, 4, 9, 16, 25, 36, 49 and 64.

## The law of squares tested against the folio {#sec:squares-test}

The claim the folio supports is that the distance d covered from rest grows as the square of the time,

d = k n²,  {#eq:squares}

with one constant k for the plane, in punti per unit of time squared. {{ref:ch:1}} set the rule for a measured table printed without an uncertainty: its σ is unknown, and a comparison with it decides nothing until a σ is found. Galileo{{index:Galilei, Galileo!inclined plane experiment}} gives no σ for these distances, and the reading of a 60-punti rule gives only a rough idea of one. The last resort is the scatter of the table about a model. It estimates σ, and by that estimate it gives up the right to test the model it was read about.

The fit is made in logarithms. Taking the logarithm of equation {{num:eq:squares}} gives ln d = ln k + 2 ln n, a straight line in ln n with a known slope, so ln k is the mean of ln dₙ − 2 ln nₙ over the eight readings. The mean gives k = 32.94 punti per unit squared, and the readings scatter about 32.94 n² by 0.61 % of each distance, the root mean square of the eight relative residuals with one degree of freedom spent on k. A fit in logarithms weighs each reading by its relative error, which suits a rule read at both ends: a misreading of a punto matters as much at 33 as a misreading of sixty punti at 2104 would.

That σ cannot test equation {{num:eq:squares}}. It can test a rival. Before Galileo{{index:Galilei, Galileo!inclined plane experiment}}, and for a time by his own admission, the natural guess was that a falling body moves at a speed that grows with the distance it has fallen.[@galileo1914twonew, 167] {{ref:sec:galileo}} shows that guess to be impossible. The plainest rival is uniform speed, d = c n, under which the distances would grow in proportion to the time. Fitted the same way it gives c = 124 punti per unit time, and set against the readings with the σ of the scatter it disagrees at every one, by 9.4σ at the fourth time and by 87σ at the eighth. {{ref:fig:folio}} draws both models through the eight readings.

::: figure folio
{{svg:ch02.folio_107v}}
The distances on folio 107v grow as the square of the time, and a uniform speed misses them by tens of standard uncertainties. Left: the eight distances (blue dots), the law of squares 32.94 n² punti fitted to them (pink), and the uniform speed 124 n punti fitted the same way (dashed). Right: each distance less the law of squares, in punti, with a bar of ± σ, the scatter of the table about the law, 0.61 % of each distance; the amber rings are the same residuals with the first distance read as 32, for which the fit gives 32.81 n².
:::

A sharper question is whether the power of the time is 2, or only close to 2. A straight line fitted by least squares to the eight points (ln n, ln d) gives the power b of d = c n^b as its slope, with a standard uncertainty from the scatter about the line, the residual sum of squares over six degrees of freedom divided by Σ(ln n − mean)². The answer depends on how the first number of the folio is read. Read as 33, as Stillman Drake{{index:Drake, Stillman}} read it, the folio gives

b = 2.0024 ± 0.0034,  {#eq:power}

0.7σ from 2: the folio agrees with the law of squares. Read as 32, as the electronic edition transcribes it, the folio gives b = 2.0141 ± 0.0036, 3.9σ from 2, in tension by the thresholds of {{ref:ch:1}} (agreement within 3σ, disagreement beyond 5σ). One digit of one reading, a difference of a single punto in the shortest distance, moves the verdict across a threshold, because the first distance is the smallest and a punto is 3 % of it. The lesson concerns the table more than the law. A table without a stated uncertainty answers a sharp question only as well as its least certain reading, and the verdict on the power of the time must be reported with the reading it assumes.

::: sim
`fit_107v`, `measured_107v`, `exponent_107v` and `verdicts_107v` in `tools/book_figures/ch02.py` make these fits as the book is built. The σ comes from `simulation.data.scatter_estimated`, which marks a σ read from a table's own scatter so that it can test a rival model; the model it was read about stays untested by it (A0.40); the verdicts are `simulation.data.compare`. The presets [Distances as the squares of the times](preset:TIMES_SQUARED) and [The odd numbers](preset:ODD_NUMBERS) show the law on a free fall under 9.8 m/s² from 4.9, 19.6 and 44.1 m; a preset in punti with the folio's eight readings as its evidence is listed as missing in `docs/plans/historical_presets.md`.
:::

The comparison {{ref:sec:1/measured}} called for is complete: a proven prediction, a measurement with an estimated σ, and a verdict in standard uncertainties, labelled statistical, with the basis of its σ stated. Galileo's{{index:Galilei, Galileo!inclined plane experiment}} own statement of his precision comes in his published account of the experiment, and {{ref:sec:plane}} reads it.

## The mean-speed rule before Galileo {#sec:merton}

The law of the folio had a prehistory of three centuries. At Oxford in the 1330s a rule was found that historians call the Merton theorem: the distance travelled in any period by a body moving under uniform acceleration is the same as if the body had moved at a uniform speed equal to its speed at the midpoint of the period.[@kirschner2025oresme, §2.6] The rule was stated for "uniformly difform" motion, a speed that changes by equal amounts in equal times, in the language of the latitude of forms, in which a quality such as heat or speed has an intensity that can vary from place to place or from instant to instant.

Nicole Oresme{{index:Oresme, Nicole}} (died 1382) gave the rule its first proof, by a figure. In his *Tractatus de configurationibus qualitatum et motuum* he drew the extension of a quality, for a motion its time, as a base line, the *longitudo*, and its intensity at each point, for a motion the speed at each instant, as a perpendicular raised on the base, the *latitudo*. The perpendiculars together make a figure, the *configuratio* of the quality.[@kirschner2025oresme, §2.6] A uniform speed makes a rectangle; a speed growing uniformly from zero makes a right triangle; and the rule says that the triangle and the rectangle on the same base with the height of the triangle's midpoint have the same area. Some scholars hold that Oresme's figures shaped the kinematics that followed, Galileo's among it; the influence is argued, and no passage of Galileo's cites Oresme.[@kirschner2025oresme, §2.6] The same treatise sums infinite series by figures, among them 1/2 + 2/4 + 3/8 + 4/16 + … = 2, and Oresme appears to have given a rule for every series of the form a + a/m + a/m² + …, with m a whole number of at least 2, the kind of sum {{ref:sec:zeno}} needs.[@kirschner2025oresme, §2.6]

The rule's two terms translate directly. For a speed v(t) = v₀ + a t on a period from 0 to T, the speed at the midpoint is v(T/2) = v₀ + ½ a T, and the mean of the first and last speeds is ½(v₀ + v₀ + a T), the same number. A fall from rest for 2 s under 9.8 m/s² ends at 19.6 m/s; the speed at 1 s is 9.8 m/s, and 9.8 m/s held for 2 s covers 19.6 m. The modern statement of the rule is the area under the speed line, which {{ref:sec:integral}} defines as a limit of sums.

## Galileo's definition and theorems, in his own form {#sec:galileo}

Galileo{{index:Galilei, Galileo!inclined plane experiment}} published the law in 1638, in the Third Day of his *Discorsi e dimostrazioni matematiche, intorno à due nuove scienze*{{index:Galilei, Galileo!Two New Sciences}}{{chronology:galileo1638-discorsi}}, the *Two New Sciences*, as a definition followed by theorems, written in Latin inside an Italian dialogue. The definition reads, in Crew and de Salvio's translation: "A motion is said to be equally or uniformly accelerated when, starting from rest, its momentum (*celeritatis momenta*) receives equal increments in equal times."[@galileo1914twonew, 169] The *momentum* of the translation is Galileo's degree of speed, the speed a body has at an instant; the word carries none of its later meaning of mass times velocity.

Theorem I is the mean-speed rule, proved by a figure ({{ref:fig:theorem-one}}). In the translation:

> The time in which any space is traversed by a body starting from rest and uniformly accelerated is equal to the time in which that same space would be traversed by the same body moving at a uniform speed whose value is the mean of the highest speed and the speed just before acceleration began.[@galileo1914twonew, 173]

Galileo lets the line AB stand for the time and EB, at right angles to it, for the highest speed reached; the parallels to BE drawn from equidistant points of AB stand for the growing speeds. F bisects EB, and the parallelogram AGFB is equal to the triangle AEB, "since the side GF bisects the side AE at the point I": the triangle IEF, which the parallelogram leaves out, equals the triangle GIA, which it adds, and the trapezium AIFB is common. "The sum of all the parallels contained in the quadrilateral is equal to the sum of those contained in the triangle AEB", and so the uniform motion at half the highest speed covers the same space CD in the same time.[@galileo1914twonew, 173–174]

::: figure theorem-one
{{svg:ch02.galileo_theorem_one}}
Galileo's Theorem I sets the triangle of growing speeds equal to the parallelogram of the mean speed, because the triangle cut off above (amber, AGI) equals the triangle added beside (pink, IEF). Left: the figure with Galileo's letters, time AB running down the page, the highest speed EB, F the midpoint of EB, I the midpoint of AE, and the space CD the body covers; dotted, a few of the parallels that stand for the speeds. Right: the same figure turned into a modern graph of speed against time for a fall of 2 s under 9.8 m/s², where the speed reaches 19.6 m/s, the mean speed is 9.8 m/s, and the area under either line is 19.6 m.
:::

Theorem II is the law of squares. In the Latin of 1638:

> Si aliquod mobile motu uniformiter accelerato descendat ex quiete, spatia, quibuscunque temporibus ab ipso peracta, sunt inter se in duplicata ratione eorundem temporum: nempe ut eorundem temporum quadrata.[@galileo1638discorsi, 171]

"The spaces described by a body falling from rest with a uniformly accelerated motion are to each other as the squares of the time-intervals employed in traversing these distances."[@galileo1914twonew, 174] The proof joins Theorem I to a proposition on uniform motion: the spaces covered by two uniform motions stand in a ratio compounded of the ratio of the speeds and the ratio of the times. By Theorem I each accelerated motion covers the space of a uniform motion at half its highest speed; the highest speeds stand as the times; so the spaces stand in the ratio of the times compounded with itself, the *duplicate ratio*, which is the ratio of the squares.[@galileo1914twonew, 174–175] Corollary I follows:

> Hinc manifestum est, quod, si fuerint quotcunque tempora aequalia consequenter sumpta a primo instanti seu principio lationis, … ipsa spatia erunt inter se ut numeri impares ab unitate; scilicet ut 1, 3, 5, 7.[@galileo1638discorsi, 172]

"If we take any equal intervals of time whatever, counting from the beginning of the motion, … these spaces will bear to one another the same ratio as the series of odd numbers, 1, 3, 5, 7."[@galileo1914twonew, 175] Galileo gives the reason in arithmetic: the odd numbers are the differences of the successive squares. Then he states the pair of series that the folio sets side by side: "while, therefore, during equal intervals of time the velocities increase as the natural numbers, the increments in the distances traversed during these equal time-intervals are to one another as the odd numbers beginning with unity."[@galileo1914twonew, 176]

The modern form of the three statements is a pair of equations for a body on a line with position x(t), velocity v(t) and a constant acceleration a, which {{ref:sec:ftc}} derives:

v(t) = v₀ + a t,  {#eq:velocity}

x(t) = x₀ + v₀ t + ½ a t²,  {#eq:position}

where x₀ and v₀ are the position and the velocity at t = 0. From rest at the origin, x = ½ a t², and two times t₁ and t₂ give x₂/x₁ = (t₂/t₁)², Theorem II. The distance covered in the n-th of equal intervals τ is

½ a τ² (n² − (n − 1)²) = ½ a τ² (2n − 1),  {#eq:odd}

Corollary I. The table maps Galileo's terms to these.

| Galileo, 1638 | The modern form | What happened to it |
|---|---|---|
| the line AB, the time | the t axis | carried over |
| a parallel to BE, a degree of speed (*gradus velocitatis*) at an instant | the velocity v(t), a derivative ({{ref:sec:derivative}}) | reinterpreted: an instant's speed defined as a limit |
| "equal increments in equal times" | a = dv/dt constant | carried over, with a given a value and a unit, m/s² |
| "the sum of all the parallels" in the triangle | the definite integral of v over the time, the area under the speed line ({{ref:sec:integral}}) | reinterpreted: a sum of infinitely many lines becomes a limit of finite sums of rectangles |
| the speed at half the highest (Theorem I) | ½(v₀ + v) = v(T/2) | carried over, for any v₀ |
| spaces in the duplicate ratio of the times (Theorem II) | x₂/x₁ = (t₂/t₁)², from x = ½ a t² | carried over |
| spaces as the odd numbers (Corollary I) | equation {{num:eq:odd}} | carried over |
| — | the factor ½ a, a constant with units | added: Galileo compares spaces only with spaces and times with times |
| — | x₀ and v₀, a start anywhere at any speed | added |

The last two rows mark the largest change. Galileo{{index:Galilei, Galileo!inclined plane experiment}}, in the tradition of Euclid's fifth book, forms a ratio only between magnitudes of one kind, a space to a space, a time to a time; a speed times a time is never formed, and the law has no constant. The modern equation multiplies quantities of different dimensions, metres per second squared by seconds squared, and gets metres, which {{ref:ch:1}}'s dimensions keep straight. The ratio form loses nothing that the folio could test, since the folio holds ratios too.

{{ref:fig:odd}} draws Corollary I as Galileo drew it, as areas under a straight line of speed against time. The differences of folio 107v, 33, 97, 168, 228, 298, 368, 428 and 484 punti, stand to the first as 1 : 2.94 : 5.09 : 6.91 : 9.03 : 11.2 : 13.0 : 14.7, which is why the odd numbers sit on the same sheet.

::: figure odd
{{svg:ch02.odd_numbers}}
The distances fallen in successive seconds are the areas of successive strips under the straight line of speed against time, and they stand as the odd numbers. The line is v = g t for g = 9.8 m/s²; each strip is labelled with the distance fallen in that second by equation {{num:eq:position}}, 4.9, 14.7, 24.5 and 34.3 m, which are 1, 3, 5 and 7 times 4.9 m.
:::

::: sim
`closed_form.position_at` and `closed_form.velocity_at` in `engine/tier0_kinematics_scalar/closed_form.py` evaluate equations {{num:eq:velocity}} and {{num:eq:position}} with ranges (A0.18); the sandbox calls this the calculator, the closed-form motion beside every run, and checks each step against it. The figure functions `ch02.galileo_theorem_one` and `ch02.odd_numbers` read their distances from it. A body's acceleration is given outright and is the same for every body (A0.14).
:::

Galileo{{index:Galilei, Galileo!inclined plane experiment}} also weighed the rival definition, a speed growing in proportion to the distance fallen, and found it impossible. Simplicio states it: "a falling body acquires force [*vires*] in its descent, its velocity increasing in proportion to the space". Salviati answers that under this rule a body would cover eight feet and four feet in the same time, "possible only in the case of instantaneous [discontinuous] motion".[@galileo1914twonew, 167–168] In modern form, speed in proportion to distance is the equation

dx/dt = κ x,  {#eq:rival}

with κ a constant and x the distance fallen, zero at the start. {{ref:ex:rival-zero}} proves that x = 0 at every time is its only solution from x(0) = 0: a body at rest under this rule never begins to fall. Galileo's{{index:Galilei, Galileo!inclined plane experiment}} equal increments in equal times have no such trap: equation {{num:eq:position}} starts at rest and moves at once.

## Why a rolling ball keeps the law {#sec:plane}

The folio records a ball rolling down a plane, and the law concerns a body falling freely. Galileo's{{index:Galilei, Galileo!inclined plane experiment}} account of the apparatus explains how the one stands for the other. A board "about 12 cubits long, half a cubit wide, and three finger-breadths thick" had a channel cut along its edge, "a little more than one finger in breadth", made "very straight, smooth, and polished" and lined with parchment, down which they rolled "a hard, smooth, and very round bronze ball". One end was raised "some one or two cubits above the other". Time was measured by the weight of water that ran through a thin pipe from a large vessel while the ball descended, the water "weighed, after each descent, on a very accurate balance". With such trials "repeated a full hundred times", Galileo reports, "we always found that the spaces traversed were to each other as the squares of the times, and this was true for all inclinations of the plane".[@galileo1914twonew, 178–179]

The same passage gives the one statement of precision in the record: the descent was timed repeatedly "with an accuracy such that the deviation between two observations never exceeded one-tenth of a pulse-beat".[@galileo1914twonew, 179] It is a statement about the spread of repeated readings, and it is stated in a unit, the pulse-beat, whose length in seconds Galileo{{index:Galilei, Galileo!inclined plane experiment}} does not give. For a descent of a few pulse-beats it means a timing good to a few per cent, which agrees in size with the scatter of folio 107v. Thomas Settle{{index:Settle, Thomas B.}} rebuilt the apparatus in 1961.[@settle1961experiment]

The plane slows the fall without changing its law. A body on a plane inclined at θ to the horizontal moves along the plane with an acceleration that is a fixed fraction of free fall: g sin θ for a body that slides without friction, and a further fixed fraction of that for a ball that rolls, which {{ref:ch:10}} derives from the ball's rotation. A constant fraction changes the constant k of equation {{num:eq:squares}} and leaves the power of the time at 2. That is why folio 107v tests the law without the inclination, the length of the punto or the unit of time: each enters k alone. Drake's reconstruction, a plane a little over 2100 punti long raised 60 punti, an angle of 1.7°, gives a sense of how slow the fall was made: sin 1.7° = 0.030, so even sliding the ball would have gained speed thirty-four times more slowly than in free fall.[@drake1990pioneer, 10]

A constant acceleration is itself an idealization with a stated limit. The Earth's pull falls off as the inverse square of the distance from its centre, so that at a height h above the ground it is weaker than at the ground by the factor (R/(R + h))² ≈ 1 − 2h/R. For a fall from 20 m, with the Earth's mean radius R = 6.371 × 10⁶ m, the pull changes by 2h/R = 6.3 × 10⁻⁶ of itself over the fall, a part in 160 000.

The plane is Galileo's{{index:Galilei, Galileo!inclined plane experiment}} experiment. A more famous story has him drop balls of different weights from the Leaning Tower of Pisa before the assembled faculty. It rests on a single account, written by his last pupil, Vincenzo Viviani{{index:Viviani, Vincenzo}}, in 1654, a dozen years after Galileo's death, and Galileo's own writings do not mention it; historians differ on whether it took place, and if so in what form.[@viviani1717racconto; @segre1989viviani; @cooper1935tower, 14] A drop from a height is attested earlier and elsewhere. Simon Stevin{{index:Stevin, Simon}} wrote in 1605 that he and Jan Cornets de Groot{{index:Groot, Jan Cornets de}} had once let two lead balls, one ten times heavier than the other, fall together thirty feet onto a board, and that the two sounds seemed one.[@stevin1605hypomnemata, 151–152] The report is often dated 1586, the year of his *Beghinselen der Weeghconst*; the passage is in the *Anhang* printed with his collected mathematical writings of 1605, and the date of the drop itself he does not give.[@cooper1935tower, 20] Why bodies of different weight fall alike is the question of {{ref:ch:4}}.

::: sim
A body in the scenes of the first two chapters is given its acceleration directly, the same for a heavy body and a light one (A0.14), and held through each step (A0.15). The planet's real pull, G M/r² toward the Earth's centre, arrives with gravitation: `scene.set_planet("earth")` (A5.27) uses `EARTH_RADIUS` = 6 371 008.8 m from `engine/tier5_gravitation/units.py`. The preset [Masses fall together](preset:MASSES_FALL_TOGETHER) is the nearest to the tower story; no experiment is on record to match.
:::

## The derivative as a limit {#sec:derivative}

Galileo's{{index:Galilei, Galileo!inclined plane experiment}} degree of speed at an instant needs a definition, since in an instant a body covers no distance. A body on a line has a position x(t). Over a stretch of time from t to t + h it moves x(t + h) − x(t), and the quotient

(x(t + h) − x(t))/h  {#eq:secant}

is its *average velocity* over the stretch, the slope of the secant through two points of the graph of x against t. The *velocity* at t is the number this quotient approaches as h shrinks toward zero, when such a number exists:

v(t) = dx/dt = lim_{h→0} (x(t + h) − x(t))/h.  {#eq:derivative}

The limit has a precise meaning. A number L is the limit of a quotient q(h) as h goes to 0 when, for every tolerance ε > 0, there is a δ > 0 such that |q(h) − L| < ε for every h with 0 < |h| < δ. The quotient need never equal L, and at h = 0 it is undefined; the limit concerns its values near 0. Augustin-Louis Cauchy{{index:Cauchy, Augustin-Louis}} made the derivative this limit in his lectures at the École polytechnique, printed in 1823: as the two differences "approach the limit zero indefinitely and simultaneously, the ratio itself may converge toward another limit, either positive or negative. This limit, when it exists, has a definite value for each particular value of x; but it varies with x."[@cauchy1823resume, 3rd lesson, 9] He called the new function the *fonction dérivée*, the derived function, and wrote it f′(x). The acceleration is the derivative of the velocity in the same sense,

a(t) = dv/dt = lim_{h→0} (v(t + h) − v(t))/h.  {#eq:rates}

::: example secant-sequence The velocity of a falling body at 1 s, as a limit
A body falls from rest under 9.8 m/s², so that the distance fallen is x(t) = 4.9 t² metres with t in seconds. The question is its velocity at t = 1 s, found from the definition, equation {{num:eq:derivative}}, and checked against a sequence of secants.

The strategy is to compute the quotient for a general h, in exact algebra, then to take the limit. The quotient is (4.9(1 + h)² − 4.9)/h = 4.9(2h + h²)/h = 9.8 + 4.9h for every h ≠ 0. Its values for h = 1, 0.5, 0.1, 0.01 and 0.001 s are 14.7, 12.25, 10.29, 9.849 and 9.8049 m/s ({{ref:fig:secants}}). Each differs from 9.8 by 4.9h, so for a tolerance ε any δ ≤ ε/4.9 serves: the quotient lies within 0.001 m/s of 9.8 m/s whenever 0 < |h| < 2.0 × 10⁻⁴ s. The limit is 9.8 m/s, and the same algebra at a general t gives (4.9(t + h)² − 4.9t²)/h = 9.8t + 4.9h, so v(t) = 9.8t, a straight line, and its own quotient (9.8(t + h) − 9.8t)/h = 9.8 for every h gives a = 9.8 m/s² at once.

What this signifies is that the limit is a statement about real numbers, and a machine that computes the quotient at a small h meets the rounding of {{ref:ch:1}}. In binary64 the quotient at h = 10⁻⁸ s comes out 9.800000011495 m/s against the exact 9.800000049 m/s, wrong by 3.8 × 10⁻⁸; at h = 10⁻¹² s it is 9.80016 m/s, wrong by 1.6 × 10⁻⁴; at h = 10⁻¹⁴ s, 9.770 m/s. The rounding of x(1 + h), about 10⁻¹⁵ m, is divided by h, so the error of the computed quotient is about 4.9h + 10⁻¹⁵/h metres per second, smallest near h ≈ 10⁻⁸ s, the square root of the unit roundoff in order of magnitude. The derivative is taken in exact algebra; a difference quotient on a machine is an approximation with two errors, one that shrinks with h and one that grows.
:::

::: figure secants
{{svg:ch02.secants}}
The secants of x = 4.9 t² from the point at 1 s turn toward the tangent as the second point closes in, and their slopes, 14.7, 12.25 and 10.29 m/s for Δt = 1, 0.5 and 0.1 s, approach the tangent's 9.8 m/s. The pink curve is the distance fallen from rest under 9.8 m/s²; each secant's slope is (x(1 + Δt) − x(1))/Δt, computed with ranges.
:::

## The definite integral as a limit of sums {#sec:integral}

The derivative goes from the position to the velocity. The reverse question, how far a body goes when its velocity is known at every instant, is answered by a sum. Over a time in which the velocity is constant the distance is velocity times time. Cut the interval from 0 to T into n equal parts of length Δt = T/n, with ends tₖ = k Δt; on each part, take the velocity as constant at its value at the start, v(tₖ). The distance is then approximately the *left sum*

L_n = Σ_{k=0}^{n−1} v(tₖ) Δt,  {#eq:left-sum}

the area of n rectangles under the graph of v against t. Taking the velocity at the end of each part gives the *right sum* $R_n = Σ_{k=1}^{n} v(tₖ) Δt$. When the sums approach one number as n grows without bound, whatever the points at which v is taken within each part, that number is the *definite integral* of v from 0 to T,

∫₀^T v(t) dt = lim_{n→∞} Σ_{k=0}^{n−1} v(tₖ) Δt.  {#eq:integral}

The definite integral is a number, the area under the graph between two stated limits; its variable t is a dummy, which any letter can replace. Cauchy{{index:Cauchy, Augustin-Louis}} defined it in 1823 by exactly the left sum: he divides the interval into elements, multiplies "each element by the value of f(x) corresponding to the origin of that same element", and shows that as the elements shrink and their number grows the sum "will end by reaching a certain limit, which will depend only on the form of the function f(x) and on the extreme values x₀, X attributed to the variable x. This limit is what is called a definite integral."[@cauchy1823resume, 21st lesson, 81, 83] The sign ∫, he adds, replaces the letter S of a sum to show "no longer a sum of products … but the limit of a sum of this kind", and the limits written below and above the sign are, he says, Fourier's notation.[@cauchy1823resume, 21st lesson, 84]

::: example sums-for-falling The distance fallen in 2 s, as a limit of sums
A body falls from rest with v(t) = 9.8 t m/s. The question is the distance it falls in the first 2 s, found from equation {{num:eq:integral}}.

The strategy is to compute both sums for every n in closed form and to take the limit. With Δt = 2/n and tₖ = 2k/n, the left sum is $L_n = Σ_{k=0}^{n−1} 9.8 (2k/n)(2/n) = (39.2/n²) Σ_{k=0}^{n−1} k$. The sum of the first n − 1 whole numbers is n(n − 1)/2, which we see by writing the sum forward and backward and adding the two term by term: each of the n − 1 pairs sums to n. So $L_n$ = 19.6 (1 − 1/n) metres, and the same computation from k = 1 to n gives $R_n$ = 19.6 (1 + 1/n) metres.

The numbers follow. For n = 1 the left sum is 0 m, the body taken at rest for the whole 2 s, and the right sum 39.2 m. For n = 4 they are 14.7 and 24.5 m; for n = 16, 18.375 and 20.825 m; for n = 1000, 19.5804 and 19.6196 m ({{ref:fig:sums}}). Since v grows, the left sum lies below the area and the right sum above it, and the two differ by 39.2/n m, which goes to zero. Every choice of points within the parts gives a sum between the two, so all of them approach 19.6 m, and ∫₀² 9.8 t dt = 19.6 m.

What this signifies is that Galileo's "sum of all the parallels", a sum of infinitely many lines, has become a limit of finite sums of rectangles, each of which is computed. Each $L_n$ is a lower bound and each $R_n$ an upper bound on the distance, a range of half-width 19.6/n m around 19.6 m, so the limit is bracketed at every n as {{ref:ch:1}}'s Archimedes bracketed π.
:::

::: figure sums
{{svg:ch02.riemann_sums}}
The area under the speed line v = 9.8 t over 2 s is bracketed by sums of rectangles, and the bracket closes as the parts shrink. Left: four parts of 0.5 s, the left sum (blue, each part at its starting speed) 14.7 m, the right sum (amber outlines, each at its final speed) 24.5 m. Right: sixteen parts of 0.125 s, 18.375 m and 20.825 m. The area itself is 19.6 m.
:::

::: sim
`ch02.left_sums` in `tools/book_figures/ch02.py` computes each left sum by stepping a body from rest with `Particle1D.step` in `engine/tier0_kinematics_scalar/particle.py`: forward Euler's place after n steps is the left sum of the velocity ({{ref:sec:euler}}). For n = 100 it gives 19.404 m with a declared radius of 0.196 m, a range whose upper end is the right sum, 19.6 m being its edge.
:::

## The fundamental theorem, and the equations of uniform acceleration {#sec:ftc}

The derivative and the definite integral, defined by two different limits, undo each other. Let f be continuous, and let $Φ(t) = ∫_{t₀}^{t} f(s) ds$ be the definite integral taken from a fixed lower limit t₀ to a variable upper limit t, a function of t. Then Φ has a derivative at every t, and

dΦ/dt = f(t).  {#eq:ftc}

We can see why. The difference Φ(t + h) − Φ(t) is the integral of f over the short interval from t to t + h, which lies between h times the least and h times the greatest value of f on that interval. Divided by h, it lies between that least and that greatest value, and as h shrinks both close on f(t), since f is continuous. Cauchy{{index:Cauchy, Augustin-Louis}} states the result in these words: "the integral, considered as a function of x, has for its derivative the function f(x) contained under the sign ∫ in this integral."[@cauchy1823resume, 26th lesson, 101]

An *antiderivative* of f is any function F with dF/dt = f. Two antiderivatives of the same f differ by a constant, since their difference has derivative zero everywhere on an interval, and a function whose derivative is zero on an interval is constant there. The family of all of them, F(t) + C with C an arbitrary constant, is the *indefinite integral* ∫ f(t) dt; Cauchy gives it that name and notation in the same lesson.[@cauchy1823resume, 26th lesson, 103] The indefinite integral is a function with a constant left open; the definite integral is a number. The theorem joins them: Φ is one antiderivative, so any antiderivative F differs from it by a constant, and since Φ(t₀) = 0,

∫_{t₀}^{t₁} f(s) ds = F(t₁) − F(t₀).  {#eq:ftc-eval}

This is the *fundamental theorem of the calculus*: a definite integral, defined as a limit of sums, is evaluated by finding any antiderivative and subtracting its values at the two limits.

The equations of uniform acceleration follow, each passage between the two kinds of integral said as it is made. The velocity is an antiderivative of the acceleration, so by equation {{num:eq:ftc-eval}}, from 0 to t,

v(t) − v₀ = ∫₀^t a ds = a t,

since a s is an antiderivative of the constant a (the indefinite integral a s + C, its constant cancelled in the difference). This is equation {{num:eq:velocity}}. The position is an antiderivative of the velocity, and the indefinite integral of v₀ + a s is v₀ s + ½ a s² + C; the definite integral from 0 to t is its difference between the limits,

x(t) − x₀ = ∫₀^t (v₀ + a s) ds = v₀ t + ½ a t²,

equation {{num:eq:position}}. The constant of each indefinite integral is fixed by the state at t = 0, x₀ and v₀; a different start changes the constants and leaves the motion's shape. For the fall of {{ref:ex:sums-for-falling}}, v₀ = 0, a = 9.8 m/s² and t = 2 s give x = 19.6 m, the limit of the sums.

Eliminating t between equations {{num:eq:velocity}} and {{num:eq:position}} gives a third relation, in which the time does not appear. From the first, t = (v − v₀)/a; put into the second, x − x₀ = v₀(v − v₀)/a + (v − v₀)²/(2a) = (v² − v₀²)/(2a), so

v² = v₀² + 2a(x − x₀).  {#eq:speed-place}

A ball let go from 20 m under 9.8 m/s² meets the ground at |v| = √(2 × 9.8 × 20) = 19.80 m/s, the speed the landing below confirms.

::: example rival-zero The rival rule from rest
Under the rival rule of equation {{num:eq:rival}}, dx/dt = κx, a body starts at x(0) = 0. The question is whether it can ever leave.

The strategy is to find a quantity the rule keeps constant. Let y(t) = x(t) $e^{−κt}$. By the product rule and dx/dt = κx, dy/dt = κx $e^{−κt}$ − κx $e^{−κt}$ = 0 at every t, so y is constant, equal to its value at t = 0, x(0) = 0. Since $e^{−κt}$ is never zero, x(t) = 0 at every time. From a head start x(0) = 1 mm the same argument gives x(t) = 1 mm × $e^{κt}$: with κ = 1 s⁻¹ the body is at 2.7 mm after 1 s and 22 m after 10 s.

What this signifies is that a speed proportional to the distance fallen leaves a body at rest for ever, and a body given any start runs away exponentially. Salviati's objection in 1638 is this uniqueness, argued from the ratio of distances; the modern proof needs the derivative and the fact that a function with zero derivative is constant.
:::

## When a body reaches a place {#sec:calculator}

The closed-form motion answers two kinds of question: where a body is at a given time, from equations {{num:eq:velocity}} and {{num:eq:position}}, and when it reaches a given place. The second is a quadratic. A body reaches x when

p t² + q t + r = 0,  p = ½ a,  q = v₀,  r = x₀ − x,  {#eq:quadratic}

and the school formula, t = (−q ± √(q² − 4pr))/(2p), loses digits whenever 4pr is small beside q². In that case √(q² − 4pr) is close to |q|, and one of the two roots is the difference of two nearly equal numbers, in which the leading digits cancel and the rounding of each survives. A stable formula avoids the subtraction. It forms

k = −½ (q + sign(q) √(q² − 4pr)),  {#eq:stable-roots}

a sum of two numbers of the same sign, and takes the roots as k/p and r/k. Their product is r/p, as the product of the roots of a quadratic must be, so the second root comes from the first with no cancellation. A body resting at a place for all time has no moment of arriving there, and an acceleration whose range holds zero leaves a parabola indistinguishable from a line, so that no root can be proven.

A ball thrown up at 20 m/s under −9.8 m/s² shows the difference. It is 1 μm above the hand twice: on the way up after about 50 nanoseconds, and on the way down after 4.08 s. The school formula in binary64 gives the first moment as 5.00000005118 × 10⁻⁸ s. Worked to fifty digits, the moment is 5.00000006125 × 10⁻⁸ s: the school formula is wrong in its eighth figure, having lost eight of its sixteen digits to the cancellation. Equation {{num:eq:stable-roots}} with ranges gives 5.000000061250001 × 10⁻⁸ s with a radius of 1.2 × 10⁻²³ s, and its range holds the fifty-digit value. For a ball dropped from 20 m under 9.8 m/s² the same formula gives the landing at

t = 2.020305089104421 ± 9.2 × 10⁻¹⁶ s,  v = −19.79899 m/s.  {#eq:landing}

::: sim
`closed_form.times_at_position` in `engine/tier0_kinematics_scalar/closed_form.py` solves equation {{num:eq:quadratic}} by `_real_roots`, equation {{num:eq:stable-roots}}, with ranges. It returns no moment for a body that rests at the place for all time (A0.19) and raises `IndeterminateError` when the acceleration's range holds zero (A0.11). The landing of equation {{num:eq:landing}} is the event row of [Ball dropped from 20 m](preset:BALL_DROP) (`python tools/run_preset.py BALL_DROP --at 1 2 2.02`).
:::

## Forward Euler, the first integrator {#sec:euler}

The closed form of equation {{num:eq:position}} exists because the acceleration is known in advance as a function of time, a constant. When the acceleration depends on where the body is and how fast it moves, as a spring's pull or the drag of the air does, no closed form need exist, and the motion must be built from its rates, a step at a time. Leonhard Euler{{index:Euler, Leonhard!forward Euler method}} described the method in 1768: hold the rate constant over a small interval, advance by the rate times the interval, and repeat from the new point.[@euler1768institutiones, §650] For a body on a line the rule, *forward Euler*{{index:forward Euler}}, moves the body over a step of length dt at the velocity it has at the start of the step, then changes the velocity at the acceleration it has:

x ← x + v dt,  v ← v + a dt.  {#eq:euler}

The rule is chosen first for three reasons, each a property that can be checked. It is *explicit*: the new state is computed from the old one alone, with no equation to solve, which an implicit rule such as backward Euler requires at every step. It is a one-step method, needing nothing of the history before the step. And its error under a constant acceleration can be computed exactly, so that what an integrator leaves out can be seen in numbers before any method is trusted on a motion with no closed form. Its cost is a first-order error, derived below, which Euler himself foresaw: the errors at the single points are small, "yet meanwhile the errors in the individual points are joined together, and even if they are much smaller, on account of the multitude of these they add up".[@euler1768institutiones, §652]

Under a constant acceleration the velocity update is exact, and the position update misses a definite amount. Over one step the true motion moves the body by v dt + ½ a dt², by equation {{num:eq:position}}, and Euler moves it by v dt, so each step leaves out

½ a dt²  {#eq:truncation}

of position, the step's *truncation error*. The misses add. After n steps, at t = n dt, Euler's velocity during step k is v₀ + a k dt, and we sum the moves:

x_n = x₀ + Σ_{k=0}^{n−1} (v₀ + a k dt) dt = x₀ + v₀ t + ½ a t² − ½ a t dt.  {#eq:euler-lag}

The sum is the left sum of equation {{num:eq:left-sum}} for the velocity v₀ + a s: forward Euler computes Cauchy's sum, and the definite integral of {{ref:sec:integral}} is its limit as dt shrinks. Euler's place lags the true one by ½ a t dt: it trails a body that speeds up and leads one that slows down, by an amount in proportion to dt.

::: example euler-four-steps Four steps of a falling ball
A ball is let go from 20 m and falls under a = −9.8 m/s², stepped by forward Euler with dt = 0.25 s. The question is its height after each of the first four steps, beside the true height 20 − 4.9 t² m.

The strategy is to apply equation {{num:eq:euler}} by hand. Step 1 moves the ball at its starting velocity, zero, so it stays at 20 m, and the velocity becomes −2.45 m/s. Step 2 moves it by −2.45 × 0.25 = −0.6125 m, to 19.3875 m, and the velocity becomes −4.90 m/s. Step 3 moves it by −1.225 m, to 18.1625 m; step 4 by −1.8375 m, to 16.325 m. The true heights at 0.25, 0.5, 0.75 and 1 s are 19.69375, 18.775, 17.24375 and 15.1 m.

What this signifies is that the gaps, 0.30625, 0.6125, 0.91875 and 1.225 m, grow in proportion to the time, 1.225 m per second, which is ½ × 9.8 × 0.25 = 1.225 m/s, as equation {{num:eq:euler-lag}} says. Each gap is the sum of the steps' truncation errors, 0.30625 m apiece.
:::

A computed place can carry a bound on what the steps left out. Each step adds ½ |a| dt², the most equation {{num:eq:truncation}} can leave out, to the radius of the position's range, so that the range still holds the true motion; under a constant acceleration the bound is attained, and the true place lies at the edge of every range. {{ref:fig:euler}} shows the bound at work on a coarse step. Without it a run would still print numbers, each wrong by up to ½ a t dt and each claiming the precision of its rounding alone. With it, a computed number is a statement about the motion.

::: figure euler
{{svg:ch02.euler_steps}}
Forward Euler's heights for a ball dropped from 20 m, stepped every 0.25 s, lag the exact parabola by a growing amount, and each declared range reaches exactly to the parabola. The blue dots are Euler's heights with their ranges as bars; the pink curve is the closed form, 20 − 4.9 t² m. At 2 s Euler gives 2.85 ± 2.45 m and the closed form 0.40 m, at the lower edge of the range: the lag ½ × 9.8 × 2 × 0.25 = 2.45 m is the declared radius. The shaded strip lies below the ground, which stops nothing in this scene.
:::

::: sim
`Particle1D.step` in `engine/tier0_kinematics_scalar/particle.py` is equation {{num:eq:euler}}: it widens the position's range by `0.5 * abs(a) * dt * dt` (A0.16), holds a through the step (A0.15) and refuses a step that is not surely positive (A0.17). After every step the scene checks each body's range against the calculator's and stops with a `ValidationError` if they fail to overlap (A0.29). Tier 0's tests remove the declared error from a step and run the dropped ball: the first step fails its check. The ground stops nothing in these scenes (A0.31). [Euler's error, step by step](preset:EULER_ERROR_GROWS) draws the gap step by step.
:::

## Halving the step, Richardson's estimate, and the landing's window {#sec:halving}

Equation {{num:eq:euler-lag}} says that the error at a fixed time is in proportion to dt: halve the step and the error halves. A method whose error at a fixed time shrinks as the first power of the step is of the *first order*. A car from rest under 2 m/s² runs for 10 s to 100 m; its Euler place falls short by ½ × 2 × 10 × dt = 10 dt metres: 1 m at dt = 0.1 s, 0.5 m at 0.05 s, 0.1 m at 0.01 s, and 0.010 m at 0.001 s. {{ref:fig:first-order}} draws seven step sizes.

::: figure first-order
{{svg:ch02.first_order}}
Forward Euler's error at a fixed time is in proportion to the step size, a line of slope one on logarithmic scales. The dots are the car from rest under 2 m/s², stepped to 10 s at dt = 0.1, 0.05, 0.02, 0.01, 0.005, 0.002 and 0.001 s; its error is −1, −0.5, −0.2, −0.1, −0.05, −0.02 and −0.01 m. The rings, on the dots, are the declared radii, equal to the size of the error at every step size; the dashed line is ½ a t dt = 10 dt m.
:::

An error of known order can be estimated, and removed, from two runs. If the computed place at step dt is X(dt) = x + C dt, with x the true place and C a constant, then X(dt/2) = x + C dt/2, and the combination

x = 2 X(dt/2) − X(dt)  {#eq:richardson}

cancels the error. Lewis Fry Richardson{{index:Richardson, Lewis Fry}} proposed this extrapolation in 1911 for an error in the square of the step, integrating "for several different values of h" and extrapolating "on the supposition that the error is of this form".[@richardson1911approximate, 310–311] The car's two runs give X(0.1) = 99.0 m and X(0.05) = 99.5 m, so 2 × 99.5 − 99.0 = 100.0 m, the true place. The cancellation is exact here because the error is exactly C dt, with C = −½ a t = −10 m/s; for an acceleration that changes, the error has further terms in dt², dt³, …, and equation {{num:eq:richardson}} removes the first of them only. The result is then an estimate of the true place, and the difference X(dt/2) − X(dt) an estimate of the error of X(dt/2), both resting on the assumed form of the error.

A step size also limits how precisely an event can be timed. A landing is noticed at the end of the first step whose height is below the ground. By equation {{num:eq:euler-lag}} with v₀ = 0, Euler's height from h under g is h − ½ g t (t − dt), which reaches zero at

t* = (dt + √(dt² + 8h/g))/2 ≈ √(2h/g) + dt/2,  {#eq:late}

so the landing is noticed at the end of the step that contains t*, between half a step and one and a half steps after the true moment. A computation can therefore prove a window for the event and claim nothing finer. The window opens at the last step boundary at which the ball's range lay wholly above the ground, and closes at the first at which it lay wholly below. The height is a continuous function of time, so by the intermediate value theorem it passed through zero between the two boundaries: the true landing lies inside the window.

At dt = 0.25 s the landing is noticed at 2.25 s in a window from 2.0 to 2.5 s; at 0.1 s at 2.10 s, in 2.0 to 2.2 s; at 0.05 s at 2.05 s, in 2.0 to 2.1 s; at 0.001 s at 2.021 s, in 2.020 to 2.022 s ({{ref:fig:landing}}). Every window holds the closed form's 2.0203051 s of equation {{num:eq:landing}}. The window shrinks with the step, as the error does.

::: figure landing
{{svg:ch02.landing_windows}}
The dropped ball's landing is noticed late, and the window proven for it holds the true moment at every step size. For each step size from 0.25 s to 0.001 s, the dot is the moment the landing is noticed, the blue box the proven window, and the amber tick t*, where Euler's height reaches zero by equation {{num:eq:late}}. The pink line is the closed form's moment, 2.0203 s. At 0.0125 s the window is 2.0125 to 2.0375 s.
:::

{{ref:fig:landing-applet}} times the same landing in the browser at any of four heights and seven steps.

::: figure landing-applet
{{applet:ch02.landing}}
The landing is noticed at the end of the step that contains t*, and its proven window holds the true moment whatever the step; choose a height and a step size and watch the window move. The chart draws Euler's heights with their ranges beside the exact parabola and shades the window; the readout gives the noticed moment, the window, the closed form's moment with its range, t* from equation {{num:eq:late}}, and the verdict.
:::

::: sim
[Car accelerating from rest](preset:CAR_FROM_REST) runs the car at the preset's 0.001 s, where the sandbox reads 99.990 ± 0.010 m. Richardson's combination, made with ranges from the runs at 0.1 and 0.05 s, gives 100.0000 ± 2.0 m: range arithmetic adds the two declared radii, since it cannot know that the two errors cancel. The scene notices an event at the end of the step that crosses it (A0.27), proves its window from the ranges at the step boundaries (A0.21, A0.28), and marks it validated when the window holds the calculator's moment (A0.30); `ch02.landing_rows` runs [Ball dropped from 20 m](preset:BALL_DROP) with `scene.set_step_size` at six step sizes, and [Halving the time step](preset:HALVING_THE_STEP) lets the reader halve the step from 0.1 s. Every event is validated.
:::

## Zeno's race and the limit of the steps {#sec:zeno}

Equation {{num:eq:euler-lag}} says that the computed motion approaches the true one as dt approaches zero, and the derivative and the integral are themselves such limits. The oldest objection to all three is Zeno's{{index:Zeno of Elea}}{{index:Zeno's paradox}}. Aristotle{{index:Aristotle}} reports it without a tortoise: in a race the quickest runner can never overtake the slowest, since the pursuer must first reach the point the pursued started from, so that the slower always holds a lead.[@aristotle-physics, 6.9, 239b14–29] The tortoise and the factor of ten belong to the usual retelling. Take Achilles, ten times as fast as a tortoise given a head start: he must first reach the place the tortoise started from; by then it has moved on, and he must reach its new place, and so without end. Infinitely many tasks, the argument runs, cannot be completed, so he never draws level.

The argument fails on one fact: infinitely many steps can take a finite time. Let Achilles run at 10 m/s and the tortoise at 1 m/s with 100 m of start. Achilles reaches the tortoise's successive places at 10, 11, 11.1 and 11.11 s, each stage a tenth as long as the last. After k stages the time is the partial sum

S_k = 10 s × (1 + 1/10 + … + 1/10^{k−1}) = (100/9 s)(1 − 10^{−k}),  {#eq:partial-sums}

found by multiplying the sum by 1/10 and subtracting: every term but the first and the last cancels. The partial sums increase toward 100/9 s and differ from it by (100/9 s) × $10^{−k}$. For any tolerance ε there is a stage beyond which every partial sum lies within ε of 100/9 s: within 1 ms from the fifth stage on, where the gap is 0.11 ms, and within 1 ns from the tenth. That is the meaning of

10 s × (1 + 1/10 + 1/100 + …) = 10 s / (1 − 1/10) = 100/9 s = 11.111 s,  {#eq:zeno}

the limit of the partial sums, a finite time. The relative motion gives the same number in one line: the gap of 100 m closes at 10 − 1 = 9 m/s. The series is Oresme's{{index:Oresme, Nicole}} a + a/m + a/m² + … with a = 10 s and m = 10, whose sum is a/(1 − 1/m).

A limit is the value a sequence of ever finer approximations closes in on, and it exists when, as here, the corrections shrink fast enough. Euler's steps form such a sequence at a fixed time. With n steps to a time T, dt = T/n, and the error ½ a T dt = ½ a T²/n goes to zero as n grows: for the ball falling from 20 m, ½ × 9.8 × 2² /n = 19.6/n m at 2 s, within 1 mm from n = 19 600 steps on. The secants of {{ref:sec:derivative}}, the sums of {{ref:sec:integral}} and Achilles's stages are three sequences of the same kind, each closing on its limit by a margin that can be stated at every stage.

::: sim
[Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE) runs the race: the scene's watches catch Achilles at the four places, each validated in a window 2 ms wide, and its meeting watch notices the meeting at 11.112 s in a window from 11.111 to 11.112 s, holding the calculator's 100/9 s. Space and time are taken as continuous, with no smallest length or duration (A0.2); the step is the only discreteness, and it is chosen.
:::

## What the fall establishes {#sec:fall-conclusion}

Galileo's{{index:Galilei, Galileo}} eight distances on folio 107v grow as the square of the time. Read as Drake{{index:Drake, Stillman}} read them, they give a power of 2.0024 ± 0.0034, with a σ estimated from their own scatter, so that the verdict on the power rests on that estimate and on the reading of the first distance; a uniform speed misses them by tens of standard uncertainties. Galileo's{{index:Galilei, Galileo}} law, equal increments of speed in equal times, was proved by him through the mean-speed rule of the fourteenth century and stated as ratios of like magnitudes; its modern form adds a constant with units and an arbitrary start, and reinterprets his degrees of speed as derivatives and his sum of parallels as a definite integral. The derivative and the definite integral are limits, of quotients and of sums, and the fundamental theorem joins them, turning the equal increments into equations {{num:eq:velocity}} to {{num:eq:speed-place}}. Forward Euler builds the same motion from steps, computes in effect a left sum, leaves out ½ a dt² in each step, carries that bound in its range, and so holds the true motion at every step; its error is of the first order, removable by Richardson's combination when its form is known, and an event it notices is proven to lie in a window that holds the true moment.

All of this happens on a line. A ball thrown at an angle moves along the ground and up at once, and one number cannot hold its position. {{ref:ch:3}} asks what a position must be to hold both, why the two motions do not disturb each other, and what a passenger on a steadily moving ship can learn of its motion.

## Problems

::: problem ratios conceptual
Folio 107v gives distances in punti and times in an unknown unit. Explain why the table can test the law of squares without the length of the punto, the unit of time, the inclination of the plane, or the fact that the ball rolls.
::: shows
That each of these enters only the constant k of equation {{num:eq:squares}}, a common factor of every distance, and that the law concerns the ratios of the distances to the first, n², from which a common factor cancels.
:::

::: problem galileo-map conceptual
Galileo states Theorem II as "the spaces … are to each other as the squares of the time-intervals". Say which parts of x = x₀ + v₀t + ½at² his statement contains, which it leaves out, and why a statement in ratios cannot contain them.
::: shows
That the ratio x₂/x₁ = (t₂/t₁)² survives from x = ½at², that x₀, v₀ and the constant ½a with its unit are absent, and that a ratio of spaces to spaces and times to times cancels every constant factor and forms no product of a speed and a time.
:::

::: problem mean-speed derivation
Show that the Merton rule (the speed at the midpoint of the period) and Galileo's Theorem I (the mean of the first and the last speed) give the same uniform speed for any uniformly accelerated motion, and that a body moving at either speed for the whole period covers the distance of equation {{num:eq:position}}.
::: shows
v(T/2) = v₀ + ½aT = ½(v₀ + (v₀ + aT)), and (v₀ + ½aT)T = v₀T + ½aT², the distance from equation {{num:eq:position}} at t = T.
:::

::: problem rival-start conceptual
Under the rival rule of equation {{num:eq:rival}}, a body given a small head start x(0) = 1 mm falls. Describe its motion, and explain why the rule fails for a body let go from rest.
::: shows
The solution x = x(0) $e^{κt}$, which grows without bound from any positive start, and the solution x = 0 for all t from x(0) = 0, unique because x $e^{−κt}$ has derivative zero: a body at rest never starts, which is Galileo's objection in modern form.
:::

::: problem odd-derive derivation
Show from equation {{num:eq:position}} that the distances covered from rest in successive equal times stand as the odd numbers, and check the differences of folio 107v against 33 × (2n − 1).
::: shows
Equation {{num:eq:odd}} from n² − (n − 1)² = 2n − 1, and the differences 33, 97, 168, 228, 298, 368, 428, 484 set beside 33, 99, 165, 231, 297, 363, 429, 495.
:::

::: problem secant-limit derivation
For x(t) = 4.9 t², find the quotient (x(2 + h) − x(2))/h in closed form, its limit as h goes to 0, and a δ such that the quotient lies within 0.01 m/s of the limit whenever 0 < |h| < δ.
::: shows
The quotient 19.6 + 4.9h, the limit 19.6 m/s, and δ = 0.01/4.9 ≈ 2.0 × 10⁻³ s, or any smaller δ.
:::

::: problem sums-derive derivation
For v(t) = a t on [0, T] cut into n equal parts, derive the left and right sums, show that they differ by a T²/n, and find the n at which a fall of 2 s under 9.8 m/s² is bracketed to within 1 cm.
::: shows
$L_n$ = ½aT²(1 − 1/n) and $R_n$ = ½aT²(1 + 1/n) from Σk = n(n − 1)/2; $R_n$ − $L_n$ = aT²/n = 39.2/n m; and n ≥ 3920 for a bracket of width 1 cm, or n ≥ 1960 for the limit within 1 cm of each sum.
:::

::: problem ftc-passages derivation
Derive equation {{num:eq:position}} from a constant acceleration by two integrations, and say at each step whether the integral used is definite or indefinite and where its constant is fixed.
::: shows
The indefinite integral of a, a t + C₁, with C₁ = v₀ from v(0) = v₀ (or the definite integral from 0 to t by equation {{num:eq:ftc-eval}}); the indefinite integral of v₀ + a t, v₀t + ½at² + C₂, with C₂ = x₀; and the equivalence of the two routes through the fundamental theorem.
:::

::: problem lag-derive derivation
Derive equation {{num:eq:euler-lag}} by summing Euler's moves, and show that under a constant acceleration the declared radius after n steps, n × ½ |a| dt², equals the size of the lag exactly.
::: shows
The sum of k from 0 to n − 1 as n(n − 1)/2, the lag ½ a t dt, and n × ½ |a| dt² = ½ |a| (n dt) dt.
:::

::: problem late-landing derivation
Derive equation {{num:eq:late}}, and show that the landing is noticed between half a step and one and a half steps after the true moment √(2h/g), to first order in dt.
::: shows
Euler's height h − ½ g t (t − dt) set to zero and solved; the expansion t* ≈ √(2h/g) + dt/2; and the noticed moment, the first step boundary at or after t*, which lies in [t*, t* + dt).
:::

::: problem vieta derivation
Show that the roots of equation {{num:eq:quadratic}} are k/p and r/k, with k from equation {{num:eq:stable-roots}}, and say which root the school formula computes badly when 4pr is small beside q².
::: shows
That (k/p)(r/k) = r/p and k/p + r/k = −q/p, the product and the sum of the roots; and that the root formed from −q + sign(q)√(q² − 4pr) subtracts nearly equal numbers.
:::

::: problem richardson estimate
Forward Euler gives the dropped ball's height at 2 s as 2.85 m at dt = 0.25 s and 1.625 m at dt = 0.125 s. Apply equation {{num:eq:richardson}}, compare with the exact height, and estimate the error of the run at 0.125 s from the two runs alone.
::: shows
2 × 1.625 − 2.85 = 0.40 m, the exact 20 − 4.9 × 4 = 0.40 m; and the estimated error 1.625 − 0.40 = 1.225 m, equal to ½ × 9.8 × 2 × 0.125 m, since the error here is exactly proportional to dt.
:::

::: problem enough-steps estimate
How small must dt be for forward Euler to place a ball dropped from 20 m within 1 mm of the exact motion at 2 s, and how many steps does that take?
::: shows
½ g t dt ≤ 1 mm, giving dt ≤ 1.0 × 10⁻⁴ s and about 2 × 10⁴ steps.
:::

::: problem rounding-floor estimate
Each Euler step also rounds the position, by up to about u x with u = 2⁻⁵³ ({{ref:ch:1}}). Estimate the step size at which the accumulated rounding of a 2 s fall from 20 m equals the truncation ½ g t dt, and what this says about making dt ever smaller.
::: shows
Rounding of order (t/dt) u x against ½ g t dt, equal near dt ≈ √(2 u x/g) ≈ 2 × 10⁻⁸ s; below it a smaller step adds rounding faster than it removes truncation, as the difference quotient of {{ref:ex:secant-sequence}} does below h ≈ 10⁻⁸ s.
:::

::: problem halving computational
Load [Halving the time step](preset:HALVING_THE_STEP), and run it at 0.1, 0.05, 0.025 and 0.0125 s. Record the noticed landing and its window at each, and check each against equation {{num:eq:late}}.
::: shows
The noticed moments 2.10, 2.05, 2.05 and 2.0375 s, the windows of {{ref:fig:landing}}, each holding 2.0203 s, and t* = 2.0709, 2.0455, 2.0328 and 2.0266 s, each inside the step that noticed the landing.
:::

::: problem folio-fit computational
Fit d = c n^b to folio 107v in logarithms, once with the first distance read as 33 and once as 32, and find b with its standard uncertainty from the scatter about the fitted line. State each verdict on b = 2 by the thresholds of {{ref:ch:1}}.
::: shows
b = 2.0024 ± 0.0034 (0.7σ from 2, agreement) and b = 2.0141 ± 0.0036 (3.9σ, tension), and the remark that the σ in each case is read from the table's own scatter.
:::

::: problem zeno-run computational
Run [Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE) and read its five events. Then give the tortoise 0.5 m/s, predict the meeting from the relative motion, and find the stage after which the partial sums lie within 1 ms of it.
::: shows
The catches at 10, 11, 11.1 and 11.11 s and the meeting in 11.111 to 11.112 s; with the tortoise at 0.5 m/s, the gap closes at 9.5 m/s and the meeting comes at 100/9.5 = 10.526 s; the stages shrink by 1/20, the gap after k stages is 10.526 × $20^{−k}$ s, below 1 ms from k = 4.
:::

## Further reading

- Galileo Galilei, *Discorsi e dimostrazioni matematiche, intorno à due nuove scienze* (Leiden: Elsevier, 1638), Third Day, pp. 170–172 for the Latin of Theorems I and II and Corollary I; and in Henry Crew and Alfonso de Salvio's translation, *Dialogues Concerning Two New Sciences* (Macmillan, 1914), pp. 160–180: the definition of uniformly accelerated motion, the refutation of speed in proportion to distance, the mean-speed theorem, the law of squares and the inclined plane.
- The electronic representation of Galileo's manuscript Ms. Gal. 72 (Biblioteca Nazionale Centrale, Florence; Istituto e Museo di Storia della Scienza; Max Planck Institute for the History of Science), folio 107v: the table and the calculations in its margins.
- Stillman Drake, *Galileo: Pioneer Scientist* (University of Toronto Press, 1990), chapter 1: his reading of folio 107v and his reconstruction of the plane.
- Roberto Vergara Caffarelli, "How Long Is Galileo's Punctus?" (2005): the length of the punto, and the rival readings of folio 107v.
- Stefan Kirschner, "Nicole Oresme", *The Stanford Encyclopedia of Philosophy* (revised 2025), §2.6: Oresme's configurations, the Merton theorem and his sums of series.
- Augustin-Louis Cauchy, *Résumé des leçons … sur le calcul infinitésimal* (1823), the third, twenty-first and twenty-sixth lessons: the derivative as a limit, the definite integral as the limit of a sum, and the integral as a function of its upper limit.
- MIT 18.03, *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method": the first-order error of forward Euler.
