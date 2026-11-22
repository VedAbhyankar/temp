# Falling

Chapter 1 ended on a constant it could not find. The dimensions of a fall give its time as t = C √(h/g), with the mass gone and the time growing as the square root of the height, and they leave C, the time to fall one unit of height under one unit of acceleration, undetermined. The globes dropped from St Paul's in 1710 cannot fix it either: one time for one height fixes only the quotient g/C² ({{ref:sec:1/ranges}}). To find C you need to know how a falling body gains its speed, and a record that sees a fall at more than one moment.

Such a record survives. Among Galileo's{{index:Galilei, Galileo!inclined plane experiment}} working papers on motion, bound today as manuscript 72 of the Biblioteca Nazionale Centrale in Florence, is a sheet whose reverse side, folio 107v, carries eight distances covered by a ball in eight equal times. This chapter reads the folio, and to read it builds what the folio's numbers demand: speed over a stretch of time, then speed at an instant, then the rate at which speed itself changes, then the passage back from a rate to the motion it produces. With those in hand, the law of the folio follows from one assumption about how speed is gained, the constant C comes out as √2, and the law is judged against Galileo's own numbers. The second half of the chapter asks how a computer, which can only take steps, follows such a law, and how far its steps stray. The order is logical; the history of each idea, Zeno's, Oresme's and Galileo's, is told where the argument reaches it.

::: sim
The chapter's computed numbers are read as the book is built from `tools/book_figures/ch02.py`, on the arithmetic of `mathematics/quantity.py` and the motions of `physics/kinematics/`; numbers that rest on no measured figure, such as the folio's ranges from its least count, are worked there in exact fractions.

{{session}}
>>> import math
>>> from fractions import Fraction
>>> from book_figures import ch01, ch02
>>> from book_figures.ch0_marks import number
{{/session}}
:::

## Eight distances on folio 107v {#sec:folio}

The folio carries a small table of three columns. The middle column counts from 1 to 8. The left column holds the squares of those counts, 1, 4, 9 and so on to 64. The right column holds eight distances, in the small unit Galileo{{index:Galilei, Galileo!inclined plane experiment}} called the *punto*: 33 as Drake{{index:Drake, Stillman}} reads the first, 32 as the electronic edition of the manuscript transcribes it, then 130, 298, 526, 824, 1192, 1620 and 2104.[@galileo-ms72, fol. 107v, C01; @drake1975music, 100–101, as quoted by R. Pisano and V. Cioci (2018)] Galileo marked four of the distances with a sign, 130 and 1192 with a minus and 298 and 526 with a plus. The page states no apparatus, no date and no uncertainty.

| Time | Square of the time | Distance, punti | Sign on the folio |
|---|---|---|---|
| 1 | 1 | 33 or 32 | |
| 2 | 4 | 130 | − |
| 3 | 9 | 298 | + |
| 4 | 16 | 526 | + |
| 5 | 25 | 824 | |
| 6 | 36 | 1192 | − |
| 7 | 49 | 1620 | |
| 8 | 64 | 2104 | |

The signs stand where a distance falls short of, or exceeds, the first distance times the square of the time: 130 is a little less than 4 × 33 = 132, and 298 a little more than 9 × 33 = 297. Galileo, it seems, was comparing his distances with the squares, and marking which way each one missed.

Stillman Drake read the sheet as the record of an experiment. In his reconstruction, a grooved inclined plane "slightly over 2100 punti long had been tilted 60 punti, to an angle of 1.7 degrees with the horizontal", a bronze ball descended the groove from rest, "repeatedly, while Galileo divided the time into 8 equal intervals, probably by singing a tune at beats of 0.55 second each", and the third column records where the ball was at the end of each interval.[@drake1990pioneer, 10] The tilt, the beat and the song are Drake's inferences; the page gives none of them. Renn, Damerow, Rieger and Camerota have read the same table as the heights of a hanging chain, a reading they call incompatible with Drake's.[@vergaracaffarelli2005, 8–9] This chapter follows Drake's reading, which the folio's margins support, and says where an argument rests on it.

The margins show how the distances were measured. Several of them are written out as a whole number of sixties and a remainder: 298 as 4 × 60 + 58, 526 as 8 × 60 + 46, 824 as 13 × 60 + 44, and 1189, three punti short of the 1192 in the table, as 19 × 60 + 49.[@galileo-ms72, fol. 107v, C02–C05] This is the arithmetic, Drake{{index:Drake, Stillman}} argues, of someone who laid a rule of 60 punti end to end along the groove and read the remainder off its divisions.[@drake1975music, 101, as quoted in @vergaracaffarelli2005, 2–3] Another block on the same sheet lists the odd numbers 1, 3, 5, …, 15.[@galileo-ms72, fol. 107v, C08] {{ref:sec:odd}} shows why they belong beside the table.

::: margin
The *punto* is the unit of Galileo's{{index:Galilei, Galileo!inclined plane experiment}} measurements on this and other folios. Drake{{index:Drake, Stillman}} measured a line that folio 166r gives as 180 punti and found it 174 mm long, a punto of 29/30 mm; 180 divisions of Galileo's proportional compass, measured by Thomas Settle{{index:Settle, Thomas B.}}, span 169 mm, about 0.94 mm each, the value Drake used later;[@drake1975music, 101, as quoted in @vergaracaffarelli2005, 2–3; @drake1990pioneer, 10] Vergara Caffarelli{{index:Vergara Caffarelli, Roberto}} argues for 2.29 mm, a 240th of a Florentine braccio.[@vergaracaffarelli2005, 7] The analysis in this chapter uses ratios, which need no value for it.
:::

Galileo published an account of such trials in 1638, in the Third Day of his *Two New Sciences*, and it describes an apparatus larger and steeper than Drake's reconstruction. A board "about 12 cubits long, half a cubit wide, and three finger-breadths thick" had a channel cut along its edge, "a little more than one finger in breadth", made "very straight, smooth, and polished" and lined with parchment, down which they rolled "a hard, smooth, and very round bronze ball". One end was raised "some one or two cubits above the other". Time was measured by the weight of water that ran through a thin pipe from a large vessel while the ball descended, the water "weighed, after each descent, on a very accurate balance".[@galileo1914twonew, 178–179] {{ref:fig:apparatus}} draws it to the dimensions he gives. The folio is the older record and the one with numbers; the account of 1638 tells what kind of apparatus produced numbers of this kind.

::: figure apparatus
{{svg:ch02.plane_apparatus}}
Galileo's inclined plane and water clock, drawn to the dimensions of the Third Day. The board is 12 cubits long; its upper end is raised one cubit (solid) or two (dashed), so that the plane rises at about 4.8° or 9.6°. The dimension lines give the board's length and the two heights; the inset gives the board's section, half a cubit wide and three finger-breadths thick, with the channel a little more than a finger wide cut along its edge. At the upper end a vessel of water drains through a thin pipe into a cup on a balance while the ball rolls, and the weight of water collected is the time.
:::

Two features make the table a test of a law and more than a list. The times are counted in equal units, so whatever the unit was, the time of the n-th entry is n units. And a comparison of distances with squares is a comparison of ratios: the distance at time n divided by the distance at time 1, set beside n² = n²/1². Neither the length of a punto nor the length of the beat enters a ratio of two distances or of two times. The question the folio puts is whether these ratios are the squares of the times, and how well eight numbers written four centuries ago, with no stated error, can say.

Before a ratio can be judged, each distance needs a range ({{ref:sec:1/least-count}}). If Drake is right about the rule, its finest division was one punto, so its least count was 1 punto, and a remainder read to the nearest division is within half a punto of the true remainder. That bounds one error out of several. Laying the rule end to end, 35 times for the last distance, adds an error at every joint; marking where the ball was at the end of a beat adds another, of a size the page does not record. The ranges from the least count are therefore the narrowest the record allows, and they hold the true distances only if the reading of the rule was the largest error.

::: example folio-ranges The folio's distances as ranges, and their ratios to the first
The task is to turn each distance into the range its least count allows, and to find the range of its ratio to the first distance.

The strategy is the reading lemma of {{ref:sec:1/least-count}} with c = 1 punto, then the quotient of two ranges ({{ref:sec:1/ranges}}). The distance 2104 punti becomes [2103.5, 2104.5] punti, and the first distance, read as 33, becomes [32.5, 33.5]. Both ranges lie above zero, so the quotient's least value is the least numerator over the greatest denominator, 2103.5/33.5 = {{eval:number(float(ch02.folio_ranges()[7][4]), 5)}}, and its greatest the greatest numerator over the least denominator, 2104.5/32.5 = {{eval:number(float(ch02.folio_ranges()[7][5]), 5)}}. The square of the time, 64, lies inside. The same arithmetic for every row gives:

| Time n | n² | Ratio to the first, as a range (first read 33) |
|---|---|---|
| 2 | 4 | [{{eval:number(float(ch02.folio_ranges()[1][4]), 4)}}, {{eval:number(float(ch02.folio_ranges()[1][5]), 4)}}] |
| 3 | 9 | [{{eval:number(float(ch02.folio_ranges()[2][4]), 4)}}, {{eval:number(float(ch02.folio_ranges()[2][5]), 4)}}] |
| 4 | 16 | [{{eval:number(float(ch02.folio_ranges()[3][4]), 4)}}, {{eval:number(float(ch02.folio_ranges()[3][5]), 4)}}] |
| 5 | 25 | [{{eval:number(float(ch02.folio_ranges()[4][4]), 4)}}, {{eval:number(float(ch02.folio_ranges()[4][5]), 4)}}] |
| 6 | 36 | [{{eval:number(float(ch02.folio_ranges()[5][4]), 4)}}, {{eval:number(float(ch02.folio_ranges()[5][5]), 4)}}] |
| 7 | 49 | [{{eval:number(float(ch02.folio_ranges()[6][4]), 4)}}, {{eval:number(float(ch02.folio_ranges()[6][5]), 4)}}] |
| 8 | 64 | [{{eval:number(float(ch02.folio_ranges()[7][4]), 4)}}, {{eval:number(float(ch02.folio_ranges()[7][5]), 4)}}] |

Every range holds the square. Read as 32, the first distance is [31.5, 32.5], and the ranges of the ratios at the times {{eval:", ".join(str(r[0]) for r in ch02.folio_ranges("32") if not r[4] <= r[0] ** 2 <= r[5])}} exclude the square: at time 3 the ratio lies in [297.5/32.5, 298.5/31.5] = [{{eval:number(float(ch02.folio_ranges("32")[2][4]), 4)}}, {{eval:number(float(ch02.folio_ranges("32")[2][5]), 4)}}], above 9.

What this signifies is that a comparison carried through one reading is only as good as that reading. Every ratio here is divided by the first distance, the shortest on the page, where one punto is 3 % of the whole; a change of one punto in it decides whether the ranges hold the squares. The verdict "the ranges agree" under the reading 33 is the decision rule of {{ref:sec:1/verdict}} applied to ranges that hold the truth only if the least count bounds every error, which {{ref:ex:folio-speeds}} will show it does not. A sounder test uses all eight distances at once, with an uncertainty found from the record ({{ref:sec:squares-test}}).
:::

::: sim
`ch02.folio_ranges` in `tools/book_figures/ch02.py` gives the ranges and quotients of {{ref:ex:folio-ranges}} in exact fractions; the folio's figures are its record `ch02.FOLIO`, with the transcription's 32 and Drake's 33 kept side by side, and the inclined plane is drawn by `ch02.plane_apparatus` from the dimensions of the Third Day.
:::

## How fast: the average speed {#sec:average}

The folio records where the ball was. The question it raises, how fast the ball went, needs a definition.

The simplest motion is the one Galileo calls uniform: a body that covers equal distances in equal times, whatever the times. Its *speed*{{index:speed}} is the distance it covers divided by the time it takes, the same number for any stretch of the motion: a ball that rolls 60 punti in each beat has a speed of 60 punti per beat, and a car that covers 100 m in each 4 s has a speed of 25 m/s. A speed is a length divided by a time, of dimension L T⁻¹ ({{ref:sec:1/dimensions}}).

The ball on the folio covers more in each beat than in the one before, so the quotient depends on the stretch over which it is taken. To keep track of which stretch, write the ball's position along the groove at time t as x(t), a function of the time in the sense of {{ref:sec:1/dimensions}}: for each time, one position. Over the stretch from t₁ to t₂ the ball moves Δx = x(t₂) − x(t₁), the Greek Δ (delta) read "the change in", in the time Δt = t₂ − t₁. Its *average velocity*{{index:velocity!average}} over the stretch is

v̄ = Δx/Δt = (x(t₂) − x(t₁))/(t₂ − t₁).  {#eq:average}

On a line, a change of position can be positive or negative, toward one end or the other, and the average velocity carries that sign; its size, without the sign, is the average speed. The ball on the folio moves one way only, so here the two are equal.

A picture makes the definition geometric. Draw a graph with the time on the horizontal axis and the position on the vertical one, and mark each moment's position as a point: the motion becomes a curve, the *position-time graph*. This is a change of representation. The ball itself moves along a line, the groove; a picture of its path would be a straight stroke with the eight positions marked on it, and would hide when it reached each one. The position-time graph lays the time out as a second axis, so that the path, which is one-dimensional, becomes a curve in a plane, and the time of every position can be read off. On this graph, the average velocity of equation {{num:eq:average}} is the rise of the straight line joining two points, Δx, over its run, Δt: the *slope* of the *chord* between them ({{ref:fig:chords}}).

::: figure chords
{{svg:ch02.folio_chords}}
On a position-time graph the average speed over a stretch is the slope of the chord across it. The dots are folio 107v's eight distances, the first read as 33, against the time in Galileo's units, with the start at the hollow circle; the solid broken line joins them, one chord for each unit of time, and the number beside each chord is its slope, the distance covered in that unit, in punti per unit. The chords steepen from 33 to 484. The dashed chord spans all eight units; its slope, 263 punti per unit, is the average over the whole run.
:::

::: example folio-speeds The folio's average speeds, and how they grow
The task is to find the ball's average speed over each of the eight units of time, how much it grows from one unit to the next, and how far the least count lets those numbers move.

The strategy is equation {{num:eq:average}} with Δt = 1 unit, so that each average speed is the distance covered in that unit, $d_n − d_{n−1}$, with d₀ = 0 at the start. The speeds, in punti per unit, are {{eval:", ".join(str(int(s)) for _, s, _ in ch02.average_speeds())}}. Each later speed is a difference of two readings, and by the rule for a difference ({{ref:sec:1/ranges}}) its range is as wide as the two readings' ranges laid end to end: within 1 punto per unit of the printed value, and the first, a single reading less an exact zero, within ½. The gain of the speed from one unit to the next is a difference of two speeds, $d_{n+1} − 2d_n + d_{n−1}$, which takes three readings and lies within ½ + 1 + ½ = 2 of its printed value. The seven gains are {{eval:", ".join(str(int(s)) for _, s, _ in ch02.speed_increments())}} punti per unit per unit. Their sum telescopes: (s₂ − s₁) + (s₃ − s₂) + … + (s₈ − s₇) = s₈ − s₁ = 484 − 33 = 451, the intermediate speeds cancelling in pairs, so their mean is 451/7 = {{eval:number(float(sum(s for _, s, _ in ch02.speed_increments()) / 7), 4)}}.

What this signifies is twofold. The speed grows by roughly the same amount in each unit of time, about 64 punti per unit, which is the pattern Galileo later took as his definition of a fall ({{ref:sec:derivative}}). And the gains spread from 56 to 71, a spread of 15 where the least count allows each to move by 2 at most. The least count cannot account for that spread: the joints of the rule, the marking of the ball's place at the end of a beat and the beat itself carry errors several times larger than half a punto. The ranges of {{ref:ex:folio-ranges}}, which held the squares, were too narrow to hold the truth, and their agreement says less than it seemed to. How large these other errors are is a question the scatter of the table answers in {{ref:sec:squares-test}}.
:::

An average over a whole unit blurs what happens within it: the ball moves slower than 97 punti per unit at the start of the second unit and faster at its end. The folio's question, and Galileo's definition, are about the speed at each moment, and a moment has no length over which to divide.

::: sim
`ch02.average_speeds` and `ch02.speed_increments` in `tools/book_figures/ch02.py` give {{ref:ex:folio-speeds}}'s differences and their half-widths in exact fractions; `ch02.folio_chords` draws {{ref:fig:chords}} from them.
:::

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

The argument assumed that a body whose speed lies between two values over a step moves a distance between those values times the step, and that the position so found is the only one the velocity allows. The derivative of equation {{num:eq:position}}, by the quotient of {{ref:eq:quotient-ct2}}, is v₀ + a t, so the position is a function whose derivative is the velocity, an *antiderivative*. That an antiderivative and the limit of the step sums agree is the *fundamental theorem of the calculus*,{{index:fundamental theorem of the calculus}} and both assumptions rest on one theorem about derivatives, which in turn rests on the completeness of the real line found in {{ref:sec:1/reals}}. The proof is short enough to give here, in four steps.

A function f is *continuous* at c when for every positive ε there is a δ with |f(x) − f(c)| < ε whenever |x − c| < δ. A function with a derivative at c is continuous there, since f(c + h) − f(c) = h × [f(c + h) − f(c)]/h, the product of a number going to zero and a quotient going to f′(c). The first step is that a function continuous on a closed interval [a, b] is bounded there. Suppose it were not. Halve the interval; f is unbounded on at least one half, and halving that half again, and so on, gives nested closed intervals, each half as wide as the last, on each of which f is unbounded. By the nested-interval theorem they hold one point c. Continuity at c gives a δ with |f(x) − f(c)| < 1 for |x − c| < δ, and once the intervals are narrower than δ they lie inside that stretch, where f is bounded by |f(c)| + 1, against their choice.

The second step is that f attains its greatest value on [a, b]. Its values are bounded above, and the cut of the real numbers whose upper class is the set of upper bounds of those values is produced by one number M, their least upper bound. If f(x) < M everywhere on [a, b], then 1/(M − f(x)) is continuous there and unbounded, since f comes as close to M as one likes, against the first step. So f(c) = M at some c, and the least value is attained in the same way.

The third step is Rolle's theorem. If f is continuous on [a, b], has a derivative at every point between a and b, and f(a) = f(b), then f′(c) = 0 at some c between them. If f is constant, every c serves. Otherwise its greatest or its least value is attained at a point c strictly inside. At a greatest value the quotient [f(c + h) − f(c)]/h is at most 0 for h > 0 and at least 0 for h < 0, so its limit, f′(c), is both at most and at least 0. The last step is the *mean value theorem*:{{index:mean value theorem}} under the same conditions without f(a) = f(b), some c between a and b has

f′(c) = [f(b) − f(a)]/(b − a),  {#eq:mean-value}

the slope of the tangent at c equal to the slope of the chord from (a, f(a)) to (b, f(b)). Rolle's theorem applied to g(x) = f(x) − f(a) − (x − a)[f(b) − f(a)]/(b − a), which has g(a) = g(b) = 0, gives it.

Both assumptions follow. A function whose derivative is zero at every point of an interval is constant there, since by equation {{num:eq:mean-value}} f(b) − f(a) = f′(c)(b − a) = 0 for any two of its points; so two positions with the same velocity at every instant differ by a constant, and from a given start they agree. And the position is the limit of the step sums. Let x have the derivative v = v₀ + a s on [0, t], with a ≥ 0, and cut [0, t] into n steps of length dt with ends $t_k$ = k dt. On each step equation {{num:eq:mean-value}} gives $x(t_{k+1}) − x(t_k) = v(ξ_k) dt$ for some $ξ_k$ inside it, and since v rises, $v(t_k) ≤ v(ξ_k) ≤ v(t_{k+1})$. Summing the steps, x(t) − x(0) lies between the left sum of equation {{num:eq:left-sum}} and the right sum, for every n. Both tend to v₀ t + ½ a t², so x(t) − x(0) is that limit, the definite integral; for a < 0 the inequalities reverse and the conclusion stands. The passage from the step sums to the integral is a passage from the discrete to the continuous, and equation {{num:eq:left-sum}} bounds the error of stopping short: ½ a t dt.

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

with κ a positive constant and x the distance fallen, zero at the start. Its only solution from x = 0 is x = 0 at every time, and the mean value theorem proves it. Take T with κ T < 1. By the second step above |x| has a greatest value M on [0, T], at some s, and by equation {{num:eq:mean-value}} x(s) = x(s) − x(0) = s κ x(ξ) for some ξ between 0 and s, so M = |x(s)| ≤ T κ M, and M(1 − κ T) ≤ 0, which forces M = 0. Then x(T) = 0, and the same argument on [T, 2T], [2T, 3T] and onward gives x = 0 at every time. A body at rest under this rule never begins to fall. Galileo's equal increments in equal times have no such trap: equation {{num:eq:position}} starts at rest and moves at once.

## Why a rolling ball keeps the law {#sec:plane}

The folio records a ball rolling down a plane, and the law concerns a body falling freely. Galileo's account of 1638 ({{ref:sec:folio}}, {{ref:fig:apparatus}}) ends on the claim that joins them: with such trials "repeated a full hundred times", "we always found that the spaces traversed were to each other as the squares of the times, and this was true for all inclinations of the plane".[@galileo1914twonew, 178–179]

The same passage gives the one statement of precision in the record: the descent was timed repeatedly "with an accuracy such that the deviation between two observations never exceeded one-tenth of a pulse-beat".[@galileo1914twonew, 179] It is a statement about the spread of repeated readings, and it is stated in a unit, the pulse-beat, whose length in seconds Galileo{{index:Galilei, Galileo!inclined plane experiment}} does not give. For a descent of a few pulse-beats it means a timing good to a few per cent, which agrees in size with the scatter of folio 107v. Thomas Settle{{index:Settle, Thomas B.}} rebuilt the apparatus in 1961 and reported that it reproduces the law of squares at this precision.[@settle1961experiment]

The plane slows the fall without changing its law. A body on a plane inclined at θ to the horizontal moves along the plane with an acceleration that is a fixed fraction of free fall: g sin θ for a body that slides without friction, and a further fixed fraction of that for a ball that rolls, which {{ref:ch:10}} derives from the ball's rotation. A constant fraction changes the constant k of equation {{num:eq:squares}} and leaves the power of the time at 2. Folio 107v therefore tests the law without the inclination, the length of the punto or the unit of time: each enters k alone.

The plane is Galileo's{{index:Galilei, Galileo!inclined plane experiment}} experiment. A more famous story has him drop balls of different weights from the Leaning Tower of Pisa before the assembled faculty. It rests on a single account, written by his last pupil, Vincenzo Viviani{{index:Viviani, Vincenzo}}, in 1654, a dozen years after Galileo's death, and Galileo's own writings do not mention it; historians differ on whether it took place, and if so in what form.[@viviani1717racconto; @segre1989viviani; @cooper1935tower, 14] A drop from a height is attested earlier and elsewhere. Simon Stevin{{index:Stevin, Simon}} wrote in 1605 that he and Jan Cornets de Groot{{index:Groot, Jan Cornets de}} had once let two lead balls, one ten times heavier than the other, fall together thirty feet onto a board, and that the two sounds seemed one.[@stevin1605hypomnemata, 151–152] The report is often dated 1586, the year of his *Beghinselen der Weeghconst*; the passage is in the *Anhang* printed with his collected mathematical writings of 1605, and the date of the drop itself he does not give.[@cooper1935tower, 20] That bodies of different weight fall alike is taken in this chapter as the record shows it; why nature obeys it is the question of {{ref:ch:4}}.

::: sim
A body without a mass is given its acceleration directly, the same for every body (A0.14), and a body with a mass falls under the planet's pull, which gives each the same acceleration by A5.27; {{ref:ch:4}} tells the experiments that support the equality.
:::

## The pull at the ground {#sec:pull}

The folio's constant belongs to one plane. A body falling freely near the ground has its own, the acceleration g of the law, and the question of its value turns at once into a question of where the body is. Near the Earth a body is pulled toward the Earth's centre, and {{ref:ch:7}} shows that the pull falls off as the inverse square of the distance r from the centre, g(r) = G M/r², with G M the product of the constant of gravitation and the Earth's mass. At the Earth's mean radius R it is, from the measured G M and R,

g_R = G M/R²,  {#eq:surface-pull}

which comes to {{eval:ch01.written(ch02.G_R, ".7g")}}.
A ball at a height h above the ground feels $g_R$ (R/(R + h))², which is less. The bound on the difference takes one line: for x ≥ 0, (1 + x)²(1 − 2x) = 1 − 3x² − 2x³ ≤ 1, so 1/(1 + x)² ≥ 1 − 2x, and with x = h/R

g_R (1 − 2h/R) ≤ g(R + h) ≤ g_R.  {#eq:pull-bound}

Over a drop from 20 m the pull changes by at most 2 $g_R$ h/R = {{eval:ch01.written(ch02.g_model_error(), "g")}}, six parts in a million of itself. A constant acceleration is the limit of the real pull as the height of the fall becomes small beside the radius of the planet, and equation {{num:eq:pull-bound}} is the error of taking the limit. The falls that follow are taken at the constant $g_R$, with that error carried beside every result that rests on it.

The pull at a real place is measured, and it differs from $g_R$. In 1817 Henry Kater{{index:Kater, Henry}} swung a reversible pendulum in a room in Portland Place, London, and found the length of a pendulum that swings once a second, reduced to a vacuum and to the level of the sea, to be 39.13860 inches by Shuckburgh's scale, the mean of twelve sets of experiments.[@kater1818pendulum] A pendulum of length L swings with the period 2π √(L/g), as {{ref:ch:13}} derives, so a seconds pendulum, of period 2 s, has g = π² L: {{eval:ch01.written(ch02.kater_pull()[0], ".6g")}} at London, with a standard uncertainty of {{eval:number(ch02.kater_pull()[1].value, 2)}} m/s² from the scatter of the twelve runs. The scales Kater measured against differ among themselves by 3.7 parts in 10⁵, an error the scatter does not hold. The measured pull lies {{eval:number(ch02.G_R.value - ch02.kater_pull()[0].value, 2)}} m/s² below $g_R$, hundreds of times the uncertainty of either, because the Earth turns and is flattened at its poles, and a real place feels both effects; {{ref:ch:7}} and {{ref:ch:10}} take them up. The 9.80665 m/s² of {{ref:ch:1}} is a third figure, a value fixed by convention for the standard acceleration of gravity and measured nowhere.

::: sim
`simulation.uniform_field.surface_pull("earth")` is equation {{num:eq:surface-pull}} from the planet record, G M = {{eval:ch01.written(ch02.earth_gm(), ".10g")}} (TT-compatible, IERS Conventions 2010) and R = 6 371 008.8 m (A5.27); `uniform_field_model_error` is the bound 2 $g_R$ h/R, carried as the model error of a uniform field (owner's item 72). Kater's twelve runs are the record `KATER` in `simulation/datasets/seconds_pendulum.py`. [Ball dropped from 20 m](preset:BALL_DROP) lets a ball fall under the planet's pull with `scene.set_planet("earth")`; the run reports the turning of the Earth, left out of the scene, as at most 0.034 m/s².
:::

## The motion in closed form, and the moment of arrival {#sec:calculator}

Equation {{num:eq:position}} answers two kinds of question about a body under a constant acceleration: where it is at a given time, and when it reaches a given place. The second is a quadratic. A body reaches x when

p t² + q t + r = 0,  p = ½ a,  q = v₀,  r = x₀ − x,  {#eq:quadratic}

and the school formula, t = (−q ± √(q² − 4pr))/(2p), loses digits whenever 4pr is small beside q². In that case √(q² − 4pr) is close to |q|, and one of the two roots is the difference of two nearly equal numbers, in which the leading digits cancel and the rounding of each survives, as {{ref:sec:1/verdict}} found for 1.000000000000001 − 1. The cure avoids the subtraction. Form

k = −½ (q + sign(q) √(q² − 4pr)),  {#eq:stable-roots}

a sum of two numbers of the same sign, and take the roots as k/p and r/k. Their product is r/p, as the product of the roots of a quadratic must be, so the second root comes from the first with no cancellation. A body resting at a place for all time has no moment of arriving there; an acceleration whose range holds zero leaves the quadratic unable to tell a parabola from a line, and the question is refused.

A ball thrown up at 20 m/s under the Earth's pull shows the difference. It is 1 μm above the hand twice: on the way up after about 50 nanoseconds, and on the way down after {{eval:number(ch02.thrown_root()[2][1].value, 4)}} s. The school formula in binary64 gives the first moment as {{eval:number(ch02.thrown_root()[0], 12)}} s. Worked to sixty digits, the moment is {{eval:f"{ch02.thrown_root()[1]:.12g}"}} s: the school formula is wrong in its eighth figure, having lost eight of its sixteen digits to the cancellation. Equation {{num:eq:stable-roots}}, computed with ranges, gives {{eval:ch01.written(ch02.thrown_root()[2][0])}}, and its range holds the sixty-digit value. For a ball dropped from 20 m the same formula gives the landing at {{eval:number(ch02.landing("0.001")[4], 10)}} s.

The closed form evaluated with ranges is called here the *calculator*: it says where a body under a constant acceleration is, and when it arrives, from the formulas, and it is the reference every step of a simulation is checked against.

::: sim
`closed_form.position_at`, `velocity_at` and `times_at_position` in `physics/kinematics/line_closed_form.py` are equations {{num:eq:position}} and {{num:eq:stable-roots}} with ranges (A0.18); a body resting at a place has no moment of arrival (A0.19), and an acceleration whose range holds zero is refused (A0.11). The calculator moves no body. Under the planet's pull the scene's calculator follows each body at its constant pull, its error bounded by the pull's variation (A5.28).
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
`Particle1D.step` in `physics/kinematics/line_particle.py` is equation {{num:eq:euler}}, and `widened_by(½ |a| dt²)` declares its error (A0.16); after every step the scene checks each body's range against the calculator's and stops with a `ValidationError` if they fail to overlap (A0.29). The tests remove the declared error from a step and run the dropped ball: the first step fails its check. The ground stops nothing at Tier 0 (A0.31).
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

## Further reading

- Galileo Galilei, *Dialogues Concerning Two New Sciences*, translated by Henry Crew and Alfonso de Salvio (Macmillan, 1914), Third Day, pp. 160–180: the definition of uniformly accelerated motion, the refutation of speed in proportion to distance, the mean-speed theorem, the law of squares and the inclined plane.
- The electronic representation of Galileo's manuscript Ms. Gal. 72 (Biblioteca Nazionale Centrale, Florence; Istituto e Museo di Storia della Scienza; Max Planck Institute for the History of Science), folio 107v: the table and the calculations in its margins.
- Stillman Drake, *Galileo at Work: His Scientific Biography* (University of Chicago Press, 1978), pp. 86–91: the reading of folio 107v.
- Thomas B. Settle, "An Experiment in the History of Science", *Science* 133 (1961), 19–23: the inclined plane rebuilt.
- Henry Kater, "An Account of Experiments for Determining the Length of the Pendulum Vibrating Seconds in the Latitude of London", *Philosophical Transactions* 108 (1818), 33–102: the reversible pendulum and its twelve runs.
- MIT 18.03, *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method": the first-order error of forward Euler.
