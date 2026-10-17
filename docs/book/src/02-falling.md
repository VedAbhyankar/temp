# Falling

Among Galileo's{{index:Galilei, Galileo!inclined plane experiment}} working papers on motion, bound today as manuscript 72 of the Biblioteca Nazionale Centrale in Florence, is a sheet whose reverse side, folio 107v, carries a small table of three columns. The middle column counts from 1 to 8. The left column holds the squares of those counts, 1, 4, 9 and so on to 64. The right column holds eight distances, in the small unit Galileo called the *punto*: 33 as Drake{{index:Drake, Stillman}} reads the first, 32 as the electronic edition transcribes it, then 130, 298, 526, 824, 1192, 1620 and 2104.[@galileo-ms72, fol. 107v, C01; @drake1975music, 100–101, as quoted by R. Pisano and V. Cioci (2018)] The page states no apparatus, no date and no uncertainty. Drake reads the distances as those covered in equal times by a ball rolling from rest down a gently inclined plane, and the left column as Galileo's own comparison of them with the squares of the times;[@drake1978galileo, 86–91; @naylor1980projectile, 555–557] Renn, Damerow, Rieger and Camerota have read the same table as the heights of a hanging chain, a reading they call incompatible with Drake's.[@vergaracaffarelli2005, 8–9]

{{ref:ch:1}} made numbers that know their own error, and every one of them stood still. A falling ball's place changes at every instant, and the table on the folio is the oldest record of how. It asks what law a falling body obeys, and how well eight numbers written four hundred years ago, without a stated error, can establish it. The law, once found, speaks of rates, of speed at an instant, and a computer can only take steps; so the folio leads to a second question, how a computation that steps can follow a law of rates and say how far its steps have strayed. The chapter follows the law in the order of its history, from the folio to Galileo's published proof, and the steps in the order of their logic.

::: sim
The chapter's computed numbers are read as the book is built from `tools/book_figures/ch02.py`, on the arithmetic of Tier 0 (`engine/tier0_kinematics_scalar/`) and the scenes of its presets.

{{session}}
>>> import math
>>> from book_figures import ch01, ch02
>>> from book_figures.ch0_marks import number
{{/session}}
:::

## Eight distances on folio 107v {#sec:folio}

The table below sets out the folio's table as the electronic edition of the manuscript transcribes it, with the distances divided by the first. Galileo{{index:Galilei, Galileo!inclined plane experiment}} marked four of the distances with a sign, 130 and 1192 with a minus and 298 and 526 with a plus. The signs stand where a distance falls short of, or exceeds, a multiple of the first distance by the square of the time: 130 is a little less than 4 × 33 = 132, and 298 a little more than 9 × 33 = 297.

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

The margins of the sheet show how the distances were measured. Several of them are written out as a whole number of sixties and a remainder: 298 as 4 × 60 + 58, 526 as 8 × 60 + 46, 824 as 13 × 60 + 44, and 1189, three punti short of the 1192 in the table, as 19 × 60 + 49.[@galileo-ms72, fol. 107v, C02–C05] This is the arithmetic, Drake{{index:Drake, Stillman}} argues, of someone who laid a rule of 60 punti end to end along the groove and read the remainder off its divisions.[@drake1975music, 101, as quoted in @vergaracaffarelli2005, 2–3] A reading of such a rule is good to about a punto at each end, and the eight distances, read this way, carry an error of a few punti that the page does not state. Another block on the same sheet lists the odd numbers 1, 3, 5, …, 15.[@galileo-ms72, fol. 107v, C08] {{ref:sec:area}} shows why they belong beside the table.

::: margin
The *punto* is the unit of Galileo's{{index:Galilei, Galileo!inclined plane experiment}} measurements on this and other folios. Drake{{index:Drake, Stillman}} measured a line that folio 166r gives as 180 punti and found it 174 mm long, a punto of 29/30 mm; 180 divisions of Galileo's proportional compass, measured by Thomas Settle{{index:Settle, Thomas B.}}, span 169 mm, about 0.94 mm each, the value Drake used later;[@drake1975music, 101, as quoted in @vergaracaffarelli2005, 2–3; @drake1990pioneer, 10] Vergara Caffarelli{{index:Vergara Caffarelli, Roberto}} argues for 2.29 mm, a 240th of a Florentine braccio.[@vergaracaffarelli2005, 7] The analysis in this chapter uses ratios, which need no value for it.
:::

Two features of the table make it a test of a law and more than a record. The times are counted in equal units, so whatever the unit was, the time of the n-th entry is n units. And the comparison Galileo{{index:Galilei, Galileo!inclined plane experiment}} wrote down, distance against the square of the time, is a comparison of ratios: neither the length of a punto nor the length of his unit of time enters it. The fourth column of the table shows the ratios running 1, 3.94, 9.03, 15.94, 24.97, 36.12, 49.09 and 63.76 against the squares 1, 4, 9, 16, 25, 36, 49 and 64.

## The law of squares tested against the folio {#sec:squares-test}

The claim the folio supports is that the distance d covered from rest grows as the square of the time,

d = k n²,  {#eq:squares}

with one constant k for the plane, in punti per unit of time squared. {{ref:ch:1}} set the rule for a table printed without an uncertainty: its σ is unknown, and a comparison with it decides nothing until a σ is found ({{ref:sec:1/measured}}). Galileo{{index:Galilei, Galileo!inclined plane experiment}} gives no σ for these distances, and the reading of a 60-punti rule gives only a rough idea of one. The last resort is the scatter of the table about a model, which estimates σ and, by that estimate, gives up the right to test the model it was read about. Fitted in logarithms, the law of squares gives k = {{eval:number(ch02.fit_107v("33"), 4)}} punti per unit squared, and the readings scatter about it by {{eval:number(100 * ch02.measured_107v("33")[0].sigma.value / ch02.measured_107v("33")[0].value.value, 2)}} % of each distance.

That σ cannot test equation {{num:eq:squares}}. It can test a rival. The plainest rival is uniform speed, d = c n, under which the distances would grow in proportion to the time. Fitted the same way it gives c = {{eval:number(ch02.fit_107v("33", 1), 3)}} punti per unit time, and set against the readings with the σ of the scatter it disagrees at every one, by {{eval:number(ch02.verdicts_107v("33")[3][7], 2)}}σ at the fourth time and by {{eval:number(ch02.verdicts_107v("33")[7][7], 2)}}σ at the eighth. {{ref:fig:folio}} draws both models through the eight readings.

::: figure folio
{{svg:ch02.folio_107v}}
The distances on folio 107v grow as the square of the time, and a uniform speed misses them by tens of standard uncertainties. Left: the eight distances (dots), the law of squares {{eval:number(ch02.fit_107v("33"), 4)}} n² punti fitted to them (the solid curve), and the uniform speed {{eval:number(ch02.fit_107v("33", 1), 3)}} n punti fitted the same way (the dashed line). Right: each distance less the law of squares, in punti, with a bar of ± σ, the scatter of the table about the law, 0.61 % of each distance; the rings are the same residuals with the first distance read as 32, for which the fit gives {{eval:number(ch02.fit_107v("32"), 4)}} n².
:::

A sharper question is whether the power of the time is 2, or only close to 2. A fit of d = c n^b in logarithms gives b with its own standard uncertainty from the scatter about the fitted line, and the answer depends on how the first number of the folio is read. Read as 33, as Stillman Drake{{index:Drake, Stillman}} read it, the folio gives b = {{eval:number(ch02.exponent_107v("33")[0], 5)}} ± {{eval:number(ch02.exponent_107v("33")[1], 2)}}, {{eval:number((ch02.exponent_107v("33")[0] - 2) / ch02.exponent_107v("33")[1], 1)}}σ from 2: the folio agrees with the law of squares. Read as 32, as the electronic edition transcribes it, the folio gives b = {{eval:number(ch02.exponent_107v("32")[0], 5)}} ± {{eval:number(ch02.exponent_107v("32")[1], 2)}}, {{eval:number((ch02.exponent_107v("32")[0] - 2) / ch02.exponent_107v("32")[1], 2)}}σ from 2, a tension by the thresholds of {{ref:ch:1}}. One digit of one reading, a difference of a single punto in the shortest distance, moves the verdict across a threshold, because the first distance is the smallest and a punto is 3 % of it. A table without a stated uncertainty answers a sharp question only as well as its least certain reading, and the verdict on the power of the time must be reported with the reading it assumes.

The folio fixes the power of the time and says nothing of why it should be 2. Galileo's answer, published thirty years later, was a definition about speed: the speed grows by equal amounts in equal times. To state it, and to test it, one must say what the speed of a body is at an instant, and that notion has a famous difficulty.

## Speed at an instant {#sec:instant}

Galileo{{index:Galilei, Galileo!inclined plane experiment}} published the law in 1638, in the Third Day of his *Two New Sciences*{{index:Galilei, Galileo!Two New Sciences}}{{chronology:galileo1638-discorsi}}, as a definition followed by theorems. The definition reads, in Crew and de Salvio's translation: "A motion is said to be equally or uniformly accelerated when, starting from rest, its momentum (*celeritatis momenta*) receives equal increments in equal times."[@galileo1914twonew, 169] His *momentum* is the degree of speed a body has at a moment, and his increments are increments of that degree. A speed is a distance over a time, and at a single instant the body covers no distance in no time. What, then, is its speed?

The difficulty is older than Galileo. Aristotle{{index:Aristotle}} reports an argument of Zeno's{{index:Zeno of Elea}}{{index:Zeno's paradox}} that the quickest runner can never overtake the slowest, since the pursuer must first reach the point the pursued started from, so that the slower always holds a lead.[@aristotle-physics, 6.9, 239b14–29] The tortoise and the factor of ten belong to the usual retelling, and are not in Aristotle's words. Take Achilles, ten times as fast as a tortoise given a head start: he must first reach the place the tortoise started from; by then it has moved on, and he must reach its new place, and so without end. Infinitely many tasks, the argument runs, cannot be completed, so he never draws level. The same argument would forbid speaking of the speed at an instant, which is approached through infinitely many ever shorter stretches of time.

The argument fails on one fact: infinitely many steps can take a finite time. Let Achilles run at 10 m/s and the tortoise at 1 m/s with 100 m of start. Achilles reaches the tortoise's successive places at 10, 11, 11.1 and 11.11 s, each stage a tenth as long as the last. The sum of the first n stages is

s_n = 10 s × (1 + 1/10 + … + 1/10ⁿ⁻¹) = (100/9 s)(1 − 1/10ⁿ),  {#eq:zeno}

which multiplying out by 1 − 1/10 confirms, and it falls short of 100/9 s = 11.111… s by (100/9 s)/10ⁿ. The shortfall is below any positive bound one names, from some n on: below 1 ms once 10ⁿ exceeds 11 112, at n = 5. That is the meaning of a *limit*:{{index:limit}} a sequence $s_n$ has the limit L when, for every positive ε, there is an N such that $|s_n − L|$ < ε for every n ≥ N. The stages have the limit 100/9 s, and Achilles draws level then. The relative motion gives the same number in one line: the gap of 100 m closes at 10 − 1 = 9 m/s.

::: sim
[Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE) runs the race at a step of 1 ms. The scene's watches catch Achilles at the tortoise's four successive places, each validated in a window 2 ms wide, and its meeting watch notices the meeting at 11.112 s in a window from 11.111 to 11.112 s, holding the calculator's 100/9 s (A0.21, A0.30).
:::

The speed at an instant is a limit of the same kind. A body on a line has a position x(t). Over a stretch of time h after t it moves x(t + h) − x(t), and the quotient of that change by h, [x(t + h) − x(t)]/h, is its average velocity over the stretch. The *velocity* at t is the limit of that quotient as h shrinks toward zero, a number v such that for every positive ε there is a δ with the quotient within ε of v for every h with 0 < |h| < δ. The *acceleration* is the same limit taken of the velocity. These are the derivatives

v = dx/dt,  a = dv/dt.  {#eq:rates}

For a body whose position is x(t) = c t², with c a constant, the quotient is computed in full:

[c (t + h)² − c t²]/h = [2c t h + c h²]/h = 2c t + c h.  {#eq:quotient-ct2}

It differs from 2c t by c h, which is below any ε once |h| < ε/|c|: the velocity is 2c t, and the acceleration, by the same quotient taken of 2c t, is 2c. The term c h is what an average over a stretch of length h gets wrong, and it falls in proportion to h. A computation that takes steps of length h works with quotients of this kind, and that term is the first sign of the error it must declare.

Galileo's{{index:Galilei, Galileo!inclined plane experiment}} definition, mapped to these rates, says that a is constant.

| In Galileo's definition | In modern form | What changes |
|---|---|---|
| the momentum, degree of speed, at a moment | the velocity v = dx/dt at t | carried over; the moment made precise as a limit |
| equal increments in equal times | dv/dt = a, a constant | carried over unchanged |
| starting from rest | v = 0 at t = 0 | carried over; the modern form allows any v₀ |
| a definition, to be tested by its consequences | a law of motion, under the pull of gravity | reinterpreted: {{ref:ch:4}} gives a its cause |

## From speed to distance {#sec:area}

The folio measures distances, and the definition speaks of speeds. To compare them one must pass from a velocity to the distance it carries a body, and the passage is a second limit. Cut the time from 0 to t into n equal steps of length dt = t/n, and suppose for a moment that the body keeps through each step the velocity it had at the step's start. Under a constant acceleration that velocity, in step k, is v₀ + a k dt, and the distance covered is the sum

S_n = Σ_{k=0}^{n−1} (v₀ + a k dt) dt = v₀ t + a dt² n(n − 1)/2 = v₀ t + ½ a t² − ½ a t dt,  {#eq:left-sum}

using 0 + 1 + … + (n − 1) = n(n − 1)/2 and n dt = t. The same sum with the velocity at each step's end gives v₀ t + ½ a t² + ½ a t dt. The true distance lies between the two for a body whose speed grows, since the body moves faster than the first and slower than the second throughout each step. Both sums differ from v₀ t + ½ a t² by ½ a t dt, which falls below any bound as dt shrinks, so the distance is their common limit:

x(t) = x₀ + v₀ t + ½ a t²,  v(t) = v₀ + a t.  {#eq:position}

The limit of such sums is the *definite integral* of the velocity from 0 to t, written ∫₀ᵗ v(s) ds, and on a graph of v against time it is the area under the line, a trapezium of base t and heights v₀ and v₀ + a t. From rest the area is a triangle of base t and height a t, and the distance fallen is ½ a t², which is equation {{num:eq:squares}} with k = ½ a τ², τ being the unit of time. Galileo{{index:Galilei, Galileo!inclined plane experiment}} reached the same result through his first theorem: the distance covered from rest under uniform acceleration equals the distance covered in the same time at a uniform speed equal to the mean of the first and last speeds.[@galileo1914twonew, 173–174] The mean speed times the time is the trapezium's area.

The argument assumed that the body's position is the integral of its velocity: that a body whose speed lies between two values over a step moves a distance between those values times the step. The derivative of equation {{num:eq:position}}, by the quotient of {{ref:eq:quotient-ct2}}, is v₀ + a t, so the position is a function whose derivative is the velocity, an *antiderivative*. That an antiderivative and the definite integral agree is the *fundamental theorem of the calculus*,{{index:fundamental theorem of the calculus}} and it is proved for the motions of this chapter in {{ref:sec:mathematics}}, from the mean value theorem; it is also the fact that makes the answer unique, since two positions with the same velocity at every instant differ by a constant. The passage from the step sums to the integral is the passage from the discrete to the continuous, and equation {{num:eq:left-sum}} bounds the error of stopping short: ½ a t dt.

Eliminating t between the two parts of equation {{num:eq:position}} gives a third relation, in which the time does not appear. From t = (v − v₀)/a,

v² = v₀² + 2a(x − x₀).  {#eq:speed-place}

The *odd numbers* follow at once. From rest, the distance covered in the n-th unit of time is

½ a τ² (n² − (n − 1)²) = ½ a τ² (2n − 1),  {#eq:odd}

so the distances covered in successive equal times stand as 1 : 3 : 5 : 7 : …. Galileo{{index:Galilei, Galileo!inclined plane experiment}} proves in his second theorem that the distances covered from rest stand as the squares of the times, and states as its first corollary that the distances covered in successive equal times stand "as the series of odd numbers, 1, 3, 5, 7".[@galileo1914twonew, 174–175] {{ref:fig:odd}} draws the corollary as Galileo drew it, as areas under a straight line of speed against time, for a fall under the Earth's pull at its surface ({{ref:sec:pull}}). The differences of folio 107v, 33, 97, 168, 228, 298, 368, 428 and 484 punti, stand to the first as 1 : 2.94 : 5.09 : 6.91 : 9.03 : 11.2 : 13.0 : 14.7, which is why the odd numbers sit on the same sheet.

::: figure odd
{{svg:ch02.odd_numbers}}
The distances fallen in successive seconds are the areas of successive strips under the straight line of speed against time, and they stand as the odd numbers. The line is v = g t for the Earth's pull at its surface, g = {{eval:number(ch02.G_R.value, 6)}} m/s²; each shaded strip is labelled with the distance fallen in that second, with the odd multiple of ½ g it equals beneath.
:::

Galileo{{index:Galilei, Galileo!inclined plane experiment}} also weighed the rival definition, a speed growing in proportion to the distance fallen, the natural guess before him and for a time his own.[@galileo1914twonew, 167] Simplicio states it: "a falling body acquires force [*vires*] in its descent, its velocity increasing in proportion to the space". Salviati answers that under this rule a body would cover eight feet and four feet in the same time, "possible only in the case of instantaneous [discontinuous] motion".[@galileo1914twonew, 167–168] The modern form of the argument is short. Speed in proportion to distance is the equation

dx/dt = κ x,  {#eq:rival}

with κ a positive constant and x the distance fallen, zero at the start. Its only solution from x = 0 is x = 0 at every time, which {{ref:sec:mathematics}} proves from the mean value theorem. A body at rest under this rule never begins to fall. Galileo's equal increments in equal times have no such trap: equation {{num:eq:position}} starts at rest and moves at once.

## Why a rolling ball keeps the law {#sec:plane}

The folio records a ball rolling down a plane, and the law concerns a body falling freely. Galileo's{{index:Galilei, Galileo!inclined plane experiment}} account of the apparatus explains how the one stands for the other. A board "about 12 cubits long, half a cubit wide, and three finger-breadths thick" had a channel cut along its edge, "a little more than one finger in breadth", made "very straight, smooth, and polished" and lined with parchment, down which they rolled "a hard, smooth, and very round bronze ball". One end was raised "some one or two cubits above the other". Time was measured by the weight of water that ran through a thin pipe from a large vessel while the ball descended, the water "weighed, after each descent, on a very accurate balance". With such trials "repeated a full hundred times", Galileo reports, "we always found that the spaces traversed were to each other as the squares of the times, and this was true for all inclinations of the plane".[@galileo1914twonew, 178–179] {{ref:fig:apparatus}} draws the apparatus to the dimensions he gives.

::: figure apparatus
{{svg:ch02.plane_apparatus}}
Galileo's inclined plane and water clock, drawn to the dimensions of the Third Day. The board is 12 cubits long; its upper end is raised one cubit (solid) or two (dashed), so that the plane rises at about 4.8° or 9.6°. The dimension lines give the board's length and the two heights; the inset gives the board's section, half a cubit wide and three finger-breadths thick, with the channel a little more than a finger wide cut along its edge. At the upper end a vessel of water drains through a thin pipe into a cup on a balance while the ball rolls, and the weight of water collected is the time.
:::

The same passage gives the one statement of precision in the record: the descent was timed repeatedly "with an accuracy such that the deviation between two observations never exceeded one-tenth of a pulse-beat".[@galileo1914twonew, 179] It is a statement about the spread of repeated readings, and it is stated in a unit, the pulse-beat, whose length in seconds Galileo{{index:Galilei, Galileo!inclined plane experiment}} does not give. For a descent of a few pulse-beats it means a timing good to a few per cent, which agrees in size with the scatter of folio 107v. Thomas Settle{{index:Settle, Thomas B.}} rebuilt the apparatus in 1961 and reported that it reproduces the law of squares at this precision.[@settle1961experiment]

The plane slows the fall without changing its law. A body on a plane inclined at θ to the horizontal moves along the plane with an acceleration that is a fixed fraction of free fall: g sin θ for a body that slides without friction, and a further fixed fraction of that for a ball that rolls, which {{ref:ch:10}} derives from the ball's rotation. A constant fraction changes the constant k of equation {{num:eq:squares}} and leaves the power of the time at 2. Folio 107v therefore tests the law without the inclination, the length of the punto or the unit of time: each enters k alone.

The plane is Galileo's{{index:Galilei, Galileo!inclined plane experiment}} experiment. A more famous story has him drop balls of different weights from the Leaning Tower of Pisa before the assembled faculty. It rests on a single account, written by his last pupil, Vincenzo Viviani{{index:Viviani, Vincenzo}}, in 1654, a dozen years after Galileo's death, and Galileo's own writings do not mention it; historians differ on whether it took place, and if so in what form.[@viviani1717racconto; @segre1989viviani; @cooper1935tower, 14] A drop from a height is attested earlier and elsewhere. Simon Stevin{{index:Stevin, Simon}} wrote in 1605 that he and Jan Cornets de Groot{{index:Groot, Jan Cornets de}} had once let two lead balls, one ten times heavier than the other, fall together thirty feet onto a board, and that the two sounds seemed one.[@stevin1605hypomnemata, 151–152] The report is often dated 1586, the year of his *Beghinselen der Weeghconst*; the passage is in the *Anhang* printed with his collected mathematical writings of 1605, and the date of the drop itself he does not give.[@cooper1935tower, 20] That bodies of different weight fall alike is taken in this chapter as the record shows it; why nature obeys it is the question of {{ref:ch:4}}.

::: sim
A body without a mass is given its acceleration directly, the same for every body (A0.14), and a body with a mass falls under the planet's pull, which gives each the same acceleration by A5.27; {{ref:ch:4}} tells the experiments that support the equality.
:::

## The pull at the ground {#sec:pull}

The folio's constant belongs to one plane. A body falling freely near the ground has its own, the acceleration g of the law, and the question of its value turns at once into a question of where the body is. Near the Earth a body is pulled toward the Earth's centre, and {{ref:ch:7}} shows that the pull falls off as the inverse square of the distance r from the centre, g(r) = G M/r², with G M the product of the constant of gravitation and the Earth's mass. At the Earth's mean radius R it is, from the measured G M and R,

g_R = G M/R² = {{eval:ch01.written(ch02.G_R, ".7g")}}.  {#eq:surface-pull}

A ball at a height h above the ground feels g_R (R/(R + h))², which is less. The bound on the difference takes one line: for x ≥ 0, (1 + x)²(1 − 2x) = 1 − 3x² − 2x³ ≤ 1, so 1/(1 + x)² ≥ 1 − 2x, and with x = h/R

g_R (1 − 2h/R) ≤ g(R + h) ≤ g_R.  {#eq:pull-bound}

Over a drop from 20 m the pull changes by at most 2 g_R h/R = {{eval:ch01.written(ch02.g_model_error(), "g")}}, six parts in a million of itself. A constant acceleration is the limit of the real pull as the height of the fall becomes small beside the radius of the planet, and equation {{num:eq:pull-bound}} is the error of taking the limit. The chapter's falls are taken at the constant g_R, with that error carried beside every result that rests on it.

The pull at a real place is measured, and it differs from g_R. In 1817 Henry Kater{{index:Kater, Henry}} swung a reversible pendulum in a room in Portland Place, London, and found the length of a pendulum that swings once a second, reduced to a vacuum and to the level of the sea, to be 39.13860 inches by Shuckburgh's scale, the mean of twelve sets of experiments.[@kater1818pendulum] A pendulum of length L swings with the period 2π √(L/g), as {{ref:ch:13}} derives, so a seconds pendulum, of period 2 s, has g = π² L: {{eval:ch01.written(ch02.kater_pull()[0], ".6g")}} at London, with a standard uncertainty of {{eval:number(ch02.kater_pull()[1].value, 2)}} m/s² from the scatter of the twelve runs. The scales Kater measured against differ among themselves by 3.7 parts in 10⁵, an error the scatter does not hold. The measured pull lies {{eval:number(ch02.G_R.value - ch02.kater_pull()[0].value, 2)}} m/s² below g_R, hundreds of times the uncertainty of either, because the Earth turns and is flattened at its poles, and a real place feels both effects; {{ref:ch:7}} and {{ref:ch:10}} take them up. The 9.80665 m/s² of {{ref:ch:1}} is a third figure, a value fixed by convention for the standard acceleration of gravity and measured nowhere.

::: sim
`simulation.uniform_field.surface_pull("earth")` is equation {{num:eq:surface-pull}} from the planet record, G M = {{eval:ch01.written(ch02.earth_gm(), ".10g")}} (TT-compatible, IERS Conventions 2010) and R = 6 371 008.8 m (A5.27); `uniform_field_model_error` is the bound 2 g_R h/R, carried as the model error of a uniform field (owner's item 72). Kater's twelve runs are the record `KATER` in `simulation/datasets/seconds_pendulum.py`. [Ball dropped from 20 m](preset:BALL_DROP) lets a ball fall under the planet's pull with `scene.set_planet("earth")`; the run reports the turning of the Earth, left out of the scene, as at most 0.034 m/s².
:::

## The motion in closed form, and the moment of arrival {#sec:calculator}

Equation {{num:eq:position}} answers two kinds of question about a body under a constant acceleration: where it is at a given time, and when it reaches a given place. The second is a quadratic. A body reaches x when

p t² + q t + r = 0,  p = ½ a,  q = v₀,  r = x₀ − x,  {#eq:quadratic}

and the school formula, t = (−q ± √(q² − 4pr))/(2p), loses digits whenever 4pr is small beside q². In that case √(q² − 4pr) is close to |q|, and one of the two roots is the difference of two nearly equal numbers, in which the leading digits cancel and the rounding of each survives, as {{ref:sec:1/dependency}} found for 1.000000000000001 − 1. The cure avoids the subtraction. Form

k = −½ (q + sign(q) √(q² − 4pr)),  {#eq:stable-roots}

a sum of two numbers of the same sign, and take the roots as k/p and r/k. Their product is r/p, as the product of the roots of a quadratic must be, so the second root comes from the first with no cancellation. A body resting at a place for all time has no moment of arriving there; an acceleration whose range holds zero leaves the quadratic unable to tell a parabola from a line, and the question is refused.

A ball thrown up at 20 m/s under the Earth's pull shows the difference. It is 1 μm above the hand twice: on the way up after about 50 nanoseconds, and on the way down after {{eval:number(ch02.thrown_root()[2][1].value, 4)}} s. The school formula in binary64 gives the first moment as {{eval:repr(ch02.thrown_root()[0])}} s. Worked to sixty digits, the moment is {{eval:f"{ch02.thrown_root()[1]:.12g}"}} s: the school formula is wrong in its eighth figure, having lost eight of its sixteen digits to the cancellation. Equation {{num:eq:stable-roots}}, computed with ranges, gives {{eval:ch01.written(ch02.thrown_root()[2][0])}}, and its range holds the sixty-digit value. For a ball dropped from 20 m the same formula gives the landing at {{eval:number(ch02.landing("0.001")[4], 10)}} s.

The closed form evaluated with ranges is called here the *calculator*: it says where a body under a constant acceleration is, and when it arrives, from the formulas, and it is the reference every step of a simulation is checked against.

::: sim
`closed_form.position_at`, `velocity_at` and `times_at_position` in `engine/tier0_kinematics_scalar/closed_form.py` are equations {{num:eq:position}} and {{num:eq:stable-roots}} with ranges (A0.18); a body resting at a place has no moment of arrival (A0.19), and an acceleration whose range holds zero is refused (A0.11). The calculator moves no body. Under the planet's pull the scene's calculator follows each body at its constant pull, its error bounded by the pull's variation (A5.28).
:::

## Forward Euler and the error it declares {#sec:euler}

A simulation must follow motions whose acceleration changes as the body moves, for which no closed form is known. It builds the motion from the rates, a step at a time. The simplest rule is *forward Euler*{{index:Euler, Leonhard!forward Euler method}}{{index:forward Euler}}: over a step of length dt, move the body at the velocity it has at the start of the step, then change the velocity at the acceleration it has:

x ← x + v dt,  v ← v + a dt.  {#eq:euler}

The rule is the step sum of {{ref:sec:area}} made into a computation. After n steps, at t = n dt, Euler's velocity during step k is v₀ + a k dt, and its place is the left sum of equation {{num:eq:left-sum}},

x_n = x₀ + v₀ t + ½ a t² − ½ a t dt.  {#eq:euler-lag}

Under a constant acceleration the velocity update is exact, and the position misses by ½ a t dt: Euler trails a body that speeds up and leads one that slows down, by an amount in proportion to dt. Over one step the true motion moves the body v dt + ½ a dt² and Euler v dt, so each step leaves out

½ a dt²  {#eq:truncation}

of position, and the n steps leave out n × ½ a dt² = ½ a t dt, the lag of equation {{num:eq:euler-lag}}.

A range that is to hold the true motion must hold that miss. Each step therefore moves both ends of the position's range outward by ½ |a| dt², the most equation {{num:eq:truncation}} can leave out: the method *declares* its error. After every step the range is checked against the calculator's, and a run whose ranges fail to overlap has broken a bound and stops. {{ref:fig:euler}} shows the declaration at work on a coarse step. Under a constant acceleration the declared bound is attained: the true place lies at the edge of every range.

::: figure euler
{{svg:ch02.euler_steps}}
Forward Euler's heights for a ball dropped from 20 m under the Earth's pull, stepped every 0.25 s, lag the calculator's parabola by a growing amount, and each declared range reaches to the parabola. The dots joined by a dotted staircase are Euler's heights, each with its range as a bar; the solid curve is the calculator. At 2 s Euler gives {{eval:number(ch02._drop("0.25", 9)[8][1], 4)}} ± {{eval:number(ch02._drop("0.25", 9)[8][2], 4)}} m and the calculator {{eval:number(ch02._drop("0.25", 9)[8][3], 3)}} m, at the lower edge of the range: the lag ½ g t dt is the declared radius. The shaded strip lies below the ground, which stops nothing in this run.
:::

::: sim
`Particle1D.step` in `engine/tier0_kinematics_scalar/particle.py` is equation {{num:eq:euler}}, and `widened_by(½ |a| dt²)` declares its error (A0.16); after every step the scene checks each body's range against the calculator's and stops with a `ValidationError` if they fail to overlap (A0.29). The tests remove the declared error from a step and run the dropped ball: the first step fails its check. The ground stops nothing at Tier 0 (A0.31).
:::

Without the declaration a run would still print numbers, each wrong by up to ½ a t dt and each claiming the precision of its rounding alone, the Patriot's clock again ({{ref:sec:1/patriot}}). The declaration makes a simulated number a statement about the motion.

## Halving the step, and the landing's window {#sec:halving}

Equation {{num:eq:euler-lag}} says that the error at a fixed time is in proportion to dt: halve the step and the error halves. A method whose error at a fixed time shrinks as the first power of the step is of the *first order*. A car from rest at 2 m/s² for 10 s falls short of the calculator's 100 m by ½ × 2 × 10 × dt = 10 dt metres: {{eval:number(-ch02.car_errors()[0][1], 3)}} m at dt = 0.1 s, {{eval:number(-ch02.car_errors()[3][1], 3)}} m at 0.01 s and {{eval:number(-ch02.car_errors()[6][1], 3)}} m at 0.001 s ({{ref:fig:first-order}}).

::: figure first-order
{{svg:ch02.first_order}}
Forward Euler's error at a fixed time is in proportion to the step size, a line of slope one on logarithmic scales. The dots are the car from rest under 2 m/s², stepped to 10 s at dt = 0.1, 0.05, 0.02, 0.01, 0.005, 0.002 and 0.001 s, each labelled with its error for every third step size; the rings around the dots are the declared radii, equal to the size of the error at every step size; the dashed line is ½ a t dt = 10 dt m.
:::

::: sim
[Car accelerating from rest](preset:CAR_FROM_REST) runs the car at 0.001 s; [Euler's error, step by step](preset:EULER_ERROR_GROWS) draws the error step by step in the sandbox. `ch02.car_errors` in `tools/book_figures/ch02.py` steps the car with `Particle1D` at each step size.
:::

A step also limits how precisely an event can be timed. A ball dropped from a height h lands when its height reaches zero, and a computation that steps can notice that only at the end of a step. By equation {{num:eq:euler-lag}} with v₀ = 0, Euler's height is h − ½ g t (t − dt), which reaches zero at

t* = (dt + √(dt² + 8h/g))/2 ≈ √(2h/g) + dt/2,  {#eq:late}

so the landing is noticed at the end of the step that contains t*, between half a step and one and a half steps after the true moment. A run can claim no finer timing, and it can prove a window for the event. The window opens at the last step at which the ball's range lay wholly above the ground and closes at the first at which it lay wholly below; the motion is continuous, so the ball crossed the ground in between. The event is *validated* when the window holds the calculator's moment.

{{ref:fig:landing}} collects six step sizes for a drop from 20 m under the Earth's pull. At 0.25 s the landing is noticed at {{eval:number(ch02.landing("0.25")[1], 4)}} s in a window from {{eval:number(ch02.landing("0.25")[2], 4)}} to {{eval:number(ch02.landing("0.25")[3], 4)}} s; at 0.1 s at {{eval:number(ch02.landing("0.1")[1], 4)}} s, in {{eval:number(ch02.landing("0.1")[2], 4)}} to {{eval:number(ch02.landing("0.1")[3], 4)}} s; at 0.001 s at {{eval:number(ch02.landing("0.001")[1], 4)}} s, in {{eval:number(ch02.landing("0.001")[2], 4)}} to {{eval:number(ch02.landing("0.001")[3], 4)}} s. Every window holds the calculator's {{eval:number(ch02.landing("0.001")[4], 6)}} s, and every event is validated. The window shrinks with the step, as the error does.

::: figure landing
{{svg:ch02.landing_windows}}
The dropped ball's landing is noticed late, and the window proven for it holds the true moment at every step size. For each step size from 0.25 s to 0.001 s, the dot is the moment the landing is noticed, the shaded box the proven window, and the short upright tick t*, where Euler's height reaches zero by equation {{num:eq:late}}. The long upright line is the calculator's moment, {{eval:number(ch02.landing("0.001")[4], 5)}} s. At 0.0125 s the window is {{eval:number(ch02.landing("0.0125")[2], 5)}} to {{eval:number(ch02.landing("0.0125")[3], 5)}} s.
:::

::: sim
[Ball dropped from 20 m](preset:BALL_DROP) is the drop, at a step of 0.001 s under `set_planet("earth")`, with the uniform field's model error, {{eval:ch01.written(ch02.g_model_error(), "g")}}, carried beside it; `ch02.landing_rows` runs it at each step size. The scene notices an event at the end of the step that crosses it (A0.27), proves its window by continuity (A0.21, A0.28) and validates it against the calculator (A0.30). [Halving the time step](preset:HALVING_THE_STEP) runs the drop at 0.1 s and lets the reader halve the step.
:::

{{ref:fig:landing-applet}} runs the same watch in the browser at any of four heights and seven steps.

::: figure landing-applet
{{applet:ch02.landing}}
The landing is noticed at the end of the step that contains t*, and its proven window holds the calculator's moment whatever the step; choose a height and a step size and watch the window move. The chart draws Euler's heights with their ranges beside the calculator's parabola and shades the window; the readout gives the noticed moment, the window, the calculator's moment with its range, t* from equation {{num:eq:late}}, and the verdict.
:::

The steps approach the motion as the step shrinks, as Zeno's stages approach their limit and the step sums approach the integral: at a fixed time the error of equation {{num:eq:euler-lag}} goes to zero with dt, and the range declared at each step holds the true place on the way. All of this happens on a line. A ball thrown at an angle moves along the ground and up at once, and one number cannot hold its position. {{ref:ch:3}} asks what a position must be to hold both, why the two motions do not disturb each other, and what a passenger on a steadily moving ship can learn of its motion.

## The mathematics of the chapter: the mean value theorem and what it carries {#sec:mathematics}

Three claims of the chapter rest on one theorem. {{ref:sec:area}} took the position of a body to be the integral of its velocity, and took that position to be the only one with that velocity from a given start; it also claimed that the rival law dx/dt = κx holds a body at rest forever. Each follows from the mean value theorem, which in turn rests on the completeness of the real line proved in {{ref:ch:1}} ({{ref:sec:1/reals}}). The proofs are given here in order.

A function f is *continuous* at c when for every positive ε there is a δ with |f(x) − f(c)| < ε whenever |x − c| < δ. A function with a derivative at c is continuous there, since f(c + h) − f(c) = h × [f(c + h) − f(c)]/h, the product of a number going to zero and a quotient going to f′(c).

The first result is that a function f continuous on a closed interval [a, b] is bounded there. Suppose it were not. Halve the interval; f is unbounded on at least one half, and halving that half again, and so on, gives nested closed intervals, each of half the width of the last, on each of which f is unbounded. By the nested-interval theorem of {{ref:ch:1}} they hold one point c. Continuity at c gives a δ with |f(x) − f(c)| < 1 for |x − c| < δ, and once the intervals are narrower than δ they lie inside that stretch, where f is bounded by |f(c)| + 1, which contradicts their choice.

The second is that f attains its greatest value on [a, b]. Its values are bounded above, and the cut of the real numbers whose upper class is the set of upper bounds of those values is produced by one number M, their least upper bound. If f(x) < M everywhere on [a, b], then 1/(M − f(x)) is continuous there, and unbounded, since f comes as close to M as one likes; that contradicts the first result. So f(c) = M at some c. The least value is attained in the same way.

The third is Rolle's theorem. If f is continuous on [a, b], has a derivative at every point between a and b, and f(a) = f(b), then f′(c) = 0 at some c between them. If f is constant, every c serves. Otherwise f takes a value above or below f(a) somewhere, and its greatest or its least value is attained at a point c strictly inside. At a greatest value the quotient [f(c + h) − f(c)]/h is at most 0 for h > 0 and at least 0 for h < 0, so its limit, f′(c), is both at most and at least 0. A least value is the mirror case.

The fourth is the *mean value theorem*.{{index:mean value theorem}} Under the same conditions without f(a) = f(b), some c between a and b has

f′(c) = [f(b) − f(a)]/(b − a):  {#eq:mean-value}

the slope of the tangent at c equals the slope of the chord from (a, f(a)) to (b, f(b)). The proof applies Rolle's theorem to g(x) = f(x) − f(a) − (x − a)[f(b) − f(a)]/(b − a), which has g(a) = g(b) = 0 and g′(x) = f′(x) − [f(b) − f(a)]/(b − a).

Three consequences give the chapter what it used. A function whose derivative is zero at every point of an interval is constant there, since by equation {{num:eq:mean-value}} f(b) − f(a) = f′(c)(b − a) = 0 for any two of its points; so two positions with the same velocity at every instant differ by a constant, and from a given start they agree.

The position is the integral of the velocity. Let x have the derivative v = v₀ + a s on [0, t], with a ≥ 0, and cut [0, t] into n steps of length dt with ends $t_k$ = k dt. On each step equation {{num:eq:mean-value}} gives $x(t_{k+1}) − x(t_k) = v(ξ_k) dt$ for some $ξ_k$ inside it, and since v rises, $v(t_k) ≤ v(ξ_k) ≤ v(t_{k+1})$. Summing the steps, x(t) − x(0) lies between the left sum of equation {{num:eq:left-sum}} and the right sum, for every n. Both tend to v₀ t + ½ a t², so x(t) − x(0) equals that limit, the definite integral. For a < 0 the inequalities reverse and the conclusion is the same.

The rival law holds a body at rest. Let dx/dt = κ x with κ > 0 and x(0) = 0, and take T with κ T < 1. By the second result |x| has a greatest value M on [0, T], at some s. By equation {{num:eq:mean-value}}, x(s) = x(s) − x(0) = s κ x(ξ) for some ξ between 0 and s, so M = |x(s)| ≤ T κ M, and M(1 − κ T) ≤ 0, which forces M = 0. Then x(T) = 0, and the same argument on [T, 2T], [2T, 3T] and onward gives x = 0 at every time.

## Problems

::: problem ratios conceptual
Folio 107v gives distances in punti and times in an unknown unit. Explain why the table can test the law of squares without the length of the punto, the unit of time, the inclination of the plane, or the fact that the ball rolls.
::: shows
That each of these enters only the constant k of equation {{num:eq:squares}}, a common factor of every distance, and that the law concerns the ratios of the distances to the first, n², from which a common factor cancels.
:::

::: problem rival-start conceptual
Under the rival rule of equation {{num:eq:rival}}, a body given a small head start x(0) = 1 mm falls. Describe its motion, and explain why the rule fails for a body let go from rest.
::: shows
That from any positive start the body moves away, its speed κ times its distance, so it speeds up as it goes; and that from x(0) = 0 the body stays at 0 for ever, by the proof of {{ref:sec:mathematics}}: a body at rest never starts, which is Galileo's objection in modern form.
:::

::: problem cube-quotient derivation
Compute the quotient [x(t + h) − x(t)]/h for x(t) = c t³ as in equation {{num:eq:quotient-ct2}}, find the velocity as its limit, and give the error of the quotient at a step h.
::: shows
The quotient 3c t² + 3c t h + c h², its limit 3c t², and the error 3c t h + c h², which falls in proportion to h for small h.
:::

::: problem odd-derive derivation
Show from equation {{num:eq:position}} that the distances covered from rest in successive equal times stand as the odd numbers, and check the differences of folio 107v against 33 × (2n − 1).
::: shows
Equation {{num:eq:odd}} from n² − (n − 1)² = 2n − 1, and the differences 33, 97, 168, 228, 298, 368, 428, 484 set beside 33, 99, 165, 231, 297, 363, 429, 495.
:::

::: problem lag-derive derivation
Derive equation {{num:eq:euler-lag}} by summing Euler's moves, and show that under a constant acceleration the declared reach after n steps, n × ½ |a| dt², equals the size of the lag exactly.
::: shows
The sum of k from 0 to n − 1 as n(n − 1)/2, the lag ½ a t dt, and n × ½ |a| dt² = ½ |a| (n dt) dt.
:::

::: problem pull-bound derivation
Prove equation {{num:eq:pull-bound}}, and find the height from which a drop would change the pull by one part in a thousand.
::: shows
(1 + x)²(1 − 2x) = 1 − 3x² − 2x³ ≤ 1 for x ≥ 0, so (R/(R + h))² ≥ 1 − 2h/R; and 2h/R = 10⁻³ at h = R/2000, about 3.2 km.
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

::: problem enough-steps estimate
How small must dt be for forward Euler to place a ball dropped from 20 m within 1 mm of the calculator at 2 s, and how many steps does that take?
::: shows
½ g t dt ≤ 1 mm with g = {{eval:number(ch02.G_R.value, 4)}} m/s², giving dt ≤ {{eval:number(0.002 / (2 * ch02.G_R.value), 2)}} s and about 2 × 10⁴ steps.
:::

::: problem rounding-floor estimate
Each Euler step also rounds the position, by up to about u x with u = 2⁻⁵³ ({{ref:ch:1}}). Estimate the step size at which the accumulated rounding of a 2 s fall from 20 m equals the truncation ½ g t dt, and what this says about making dt ever smaller.
::: shows
Rounding of order (t/dt) u x against ½ g t dt, equal near dt ≈ √(2 u x/g) ≈ 2 × 10⁻⁸ s; below it a smaller step adds rounding faster than it removes truncation.
:::

::: problem kater-g estimate
From Kater's seconds pendulum, 39.13860 inches at London, find g by g = π² L, and set it beside g_R of equation {{num:eq:surface-pull}}. By how many of Kater's standard uncertainties do they differ, and what does the difference measure?
::: shows
g = {{eval:number(ch02.kater_pull()[0].value, 6)}} m/s² against {{eval:number(ch02.G_R.value, 6)}} m/s², a difference of {{eval:number(ch02.G_R.value - ch02.kater_pull()[0].value, 2)}} m/s², about {{eval:number((ch02.G_R.value - ch02.kater_pull()[0].value) / ch02.kater_pull()[1].value, 2)}} σ; the turning of the Earth and its flattening, which a sphere at rest leaves out.
:::

::: problem halving computational
Load [Halving the time step](preset:HALVING_THE_STEP), and run it at 0.1, 0.05, 0.025 and 0.0125 s. Record the noticed landing and its window at each, and check each against equation {{num:eq:late}}.
::: shows
The noticed moments {{eval:number(ch02.landing("0.1")[1], 4)}}, {{eval:number(ch02.landing("0.05")[1], 4)}}, {{eval:number(ch02.landing("0.025")[1], 4)}} and {{eval:number(ch02.landing("0.0125")[1], 5)}} s, the windows of {{ref:fig:landing}}, each holding the calculator's moment, and t* = {{eval:number(ch02.t_star(0.1), 5)}}, {{eval:number(ch02.t_star(0.05), 5)}}, {{eval:number(ch02.t_star(0.025), 5)}} and {{eval:number(ch02.t_star(0.0125), 5)}} s, each inside the step that noticed the landing.
:::

::: problem folio-fit computational
Fit d = c n^b to folio 107v in logarithms, once with the first distance read as 33 and once as 32, and find b with its standard uncertainty from the scatter about the fitted line. State each verdict on b = 2 by the thresholds of {{ref:ch:1}}.
::: shows
b = {{eval:number(ch02.exponent_107v("33")[0], 5)}} ± {{eval:number(ch02.exponent_107v("33")[1], 2)}} (agreement) and b = {{eval:number(ch02.exponent_107v("32")[0], 5)}} ± {{eval:number(ch02.exponent_107v("32")[1], 2)}} (tension), and the remark that the σ in each case is read from the table's own scatter.
:::

::: problem zeno-run computational
Run [Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE) and read its five events. Then give the tortoise 0.5 m/s and predict the meeting from the relative motion.
::: shows
The catches at 10, 11, 11.1 and 11.11 s and the meeting in 11.111 to 11.112 s; with the tortoise at 0.5 m/s, the gap closes at 9.5 m/s and the meeting comes at 100/9.5 = 10.526 s.
:::

## Further reading

- Galileo Galilei, *Dialogues Concerning Two New Sciences*, translated by Henry Crew and Alfonso de Salvio (Macmillan, 1914), Third Day, pp. 160–180: the definition of uniformly accelerated motion, the refutation of speed in proportion to distance, the mean-speed theorem, the law of squares and the inclined plane.
- The electronic representation of Galileo's manuscript Ms. Gal. 72 (Biblioteca Nazionale Centrale, Florence; Istituto e Museo di Storia della Scienza; Max Planck Institute for the History of Science), folio 107v: the table and the calculations in its margins.
- Stillman Drake, *Galileo at Work: His Scientific Biography* (University of Chicago Press, 1978), pp. 86–91: the reading of folio 107v.
- Thomas B. Settle, "An Experiment in the History of Science", *Science* 133 (1961), 19–23: the inclined plane rebuilt.
- Henry Kater, "An Account of Experiments for Determining the Length of the Pendulum Vibrating Seconds in the Latitude of London", *Philosophical Transactions* 108 (1818), 33–102: the reversible pendulum and its twelve runs.
- MIT 18.03, *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method": the first-order error of forward Euler.
