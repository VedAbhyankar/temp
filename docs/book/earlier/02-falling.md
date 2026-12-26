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

The page does not say what the signs mean. Two of them fit a comparison with the first distance times the square of the time: 130, marked minus, is a little less than 4 × 33 = 132, and 298, marked plus, a little more than 9 × 33 = 297. The other two do not fit it: 526, marked plus, is less than 16 × 33 = 528, and 1192, marked minus, is more than 36 × 33 = 1188. The squares stand in the column beside the distances.

Stillman Drake read the sheet as the record of an experiment. In his reconstruction, a grooved inclined plane "slightly over 2100 punti long had been tilted 60 punti, to an angle of 1.7 degrees with the horizontal", a bronze ball descended the groove from rest, "repeatedly, while Galileo divided the time into 8 equal intervals, probably by singing a tune at beats of 0.55 second each", and the third column records where the ball was at the end of each interval.[@drake1990pioneer, 10] The tilt, the beat and the song are Drake's inferences; the page gives none of them. Renn, Damerow, Rieger and Camerota have read the same table as the heights of a hanging chain, a reading they call incompatible with Drake's.[@vergaracaffarelli2005, 8–9] This chapter follows Drake's reading, which the folio's margins support, and says where an argument rests on it.

The margins show how the distances were measured. Several of them are written out as a whole number of sixties and a remainder: 298 as 4 × 60 + 58, 526 as 8 × 60 + 46, 824 as 13 × 60 + 44, and 1189, three punti short of the 1192 in the table, as 19 × 60 + 49.[@galileo-ms72, fol. 107v, C02–C05] This is the arithmetic, Drake{{index:Drake, Stillman}} argues, of someone who laid a rule of 60 punti end to end along the groove and read the remainder off its divisions.[@drake1975music, 101, as quoted in @vergaracaffarelli2005, 2–3] Another block on the same sheet lists the odd numbers 1, 3, 5, …, 15.[@galileo-ms72, fol. 107v, C08] {{ref:sec:odd}} shows why they belong beside the table.

Galileo published an account of such trials in 1638, in the Third Day of his *Two New Sciences*, and it describes an apparatus larger and steeper than Drake's reconstruction. A board "about 12 cubits long, half a cubit wide, and three finger-breadths thick" had a channel cut along its edge, "a little more than one finger in breadth", made "very straight, smooth, and polished" and lined with parchment, down which they rolled "a hard, smooth, and very round bronze ball". One end was raised "some one or two cubits above the other". Time was measured by the weight of water that ran through a thin pipe from a large vessel while the ball descended, the water "weighed, after each descent, on a very accurate balance".[@galileo1914twonew, 178–179] {{ref:fig:apparatus}} draws it to the dimensions he gives. The folio is the older record and the one with numbers; the account of 1638 tells what kind of apparatus produced numbers of this kind.

::: figure apparatus
{{svg:ch02.plane_apparatus}}
Galileo's inclined plane and water clock, drawn to the dimensions of the Third Day. The board is 12 cubits long; its upper end is raised one cubit (solid) or two (dashed), so that the plane rises at about 4.8° or 9.6°. The dimension line below the floor gives the board's length and the two uprights the heights, with the bronze ball resting on the solid board; the inset gives the board's section, half a cubit wide and three finger-breadths thick, with the channel a little more than a finger wide cut along its edge. At the upper end a vessel of water drains through a thin pipe into a cup on a balance while the ball rolls, and the weight of water collected is the time.
:::

Two features make the table a test of a law and more than a list. The times are counted in equal units, so whatever the unit was, the time of the n-th entry is n units. And a comparison of distances with squares is a comparison of ratios: the distance at time n divided by the distance at time 1, set beside n² = n²/1². Neither the length of a punto nor the length of the beat enters a ratio of two distances or of two times. The question the folio puts is whether these ratios are the squares of the times, and how well eight numbers written four centuries ago, with no stated error, can say.

Before a ratio can be judged, each distance needs a range ({{ref:sec:1/least-count}}). If Drake is right about the rule, its finest division was one punto, so its least count was 1 punto, and a remainder read to the nearest division is within half a punto of the true remainder. That bounds one error out of several. Laying the rule end to end, 35 times for the last distance, adds an error at every joint; marking where the ball was at the end of a beat adds another, of a size the page does not record. The ranges from the least count are therefore the narrowest the record allows, and they hold the true distances only if the reading of the rule was the largest error.

::: margin
The *punto* is the unit of Galileo's{{index:Galilei, Galileo!inclined plane experiment}} measurements on this and other folios. Drake{{index:Drake, Stillman}} measured a line that folio 166r gives as 180 punti and found it 174 mm long, a punto of 29/30 mm; 180 divisions of Galileo's proportional compass, measured by Thomas Settle{{index:Settle, Thomas B.}}, span 169 mm, about 0.94 mm each, the value Drake used later;[@drake1975music, 101, as quoted in @vergaracaffarelli2005, 2–3; @drake1990pioneer, 10] Vergara Caffarelli{{index:Vergara Caffarelli, Roberto}} argues for 2.29 mm, a 240th of a Florentine braccio.[@vergaracaffarelli2005, 7] The analysis in this chapter uses ratios, which need no value for it.
:::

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
On a position-time graph the average speed over a stretch is the slope of the chord across it. The dots are folio 107v's eight distances, the first read as 33, against the time in Galileo's units, with the start at the hollow circle; the solid broken line joins them, one chord for each unit of time, and the number beside each chord is its slope, the distance covered in that unit, in punti per unit. The chords steepen from 33 to 484. The dashed chord spans all eight units; its slope, 263 punti per unit, written along it, is the average over the whole run.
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

## Speed at an instant {#sec:instant}

Galileo{{index:Galilei, Galileo!inclined plane experiment}} defined his law by the speed a body has at a moment, its *degree of speed*, and said that it grows by equal amounts in equal times ({{ref:sec:derivative}}). A speed is a distance over a time. At a single instant the body covers no distance in no time, and 0/0 is no number. The difficulty is old, and its oldest form is a race.

Aristotle{{index:Aristotle}} reports an argument of Zeno's{{index:Zeno of Elea}}{{index:Zeno's paradox}} that "in a race the quickest runner can never overtake the slowest, since the pursuer must first reach the point whence the pursued started, so that the slower must always hold a lead".[@aristotle-physics, 6.9, 239b14–29] The tortoise and the factor of ten belong to the usual retelling, and are not in Aristotle's words. Let Achilles run at 10 m/s after a tortoise that runs at 1 m/s with 100 m of start. Achilles reaches the tortoise's starting place after 10 s; by then the tortoise is 10 m further on, and he takes 1 s to reach that place; by then it is 1 m further, and he takes 0.1 s; and so on. Each stage is a tenth as long as the one before, and there is no last stage. Infinitely many tasks, the argument runs, cannot be completed, so Achilles never draws level. The same argument would forbid a speed at an instant, which can be approached only through infinitely many ever shorter stretches of time.

The argument fails on one fact: infinitely many stages can take a finite time. Achilles ends his n-th stage at the time

s_n = 10 s × (1 + 1/10 + 1/10² + … + 1/10ⁿ⁻¹).  {#eq:zeno-sum}

A sum of powers of one number r has a closed form. Multiply 1 + r + r² + … + rⁿ⁻¹ by 1 − r: every power from r to rⁿ⁻¹ appears once with a plus sign and once with a minus sign, and only 1 − rⁿ survives. So for r ≠ 1,

1 + r + r² + … + rⁿ⁻¹ = (1 − rⁿ)/(1 − r),  {#eq:geometric}

and with r = 1/10 the stages end at

s_n = (100/9 s)(1 − 1/10ⁿ).  {#eq:zeno}

Every $s_n$ falls short of 100/9 s = 11.111… s, by (100/9 s)/10ⁿ, and the shortfall shrinks by ten at each stage.

::: example zeno-stages Achilles's stages as nested ranges
The task is to show that the stages close on one moment, and to find how many stages bring Achilles within a millisecond of it.

The strategy is to hold the moment by ranges, as {{ref:sec:1/reals}} held √2. The first stages end at {{eval:", ".join(str(float(s)) for _, s, _ in ch02.zeno_stages(4))}} s. Whatever the moment T at which Achilles draws level, it comes after every stage ends, since at the end of each stage the tortoise still holds a lead; and it comes no later than 100/9 s, since at that time Achilles has run 1000/9 m and the tortoise 100 m + 100/9 m = 1000/9 m. So T lies in each of the ranges [$s_n$, 100/9 s]. Each range lies inside the one before, since $s_n$ grows with n, and their widths, (100/9 s)/10ⁿ, become smaller than any positive number. By the nested-interval theorem of {{ref:sec:1/reals}} exactly one number lies in all of them, and 100/9 s does, so T = 100/9 s. The range is narrower than 1 ms once 10ⁿ exceeds 100/9 × 1000 = 11 111.1…, which first happens at n = 5: the fifth stage ends {{eval:number(float(ch02.zeno_stages(5)[4][2]) * 1000, 3)}} ms before the meeting.

What this signifies is that "infinitely many stages" and "a finite time" are compatible: the stages pack themselves into the stretch before 100/9 s, ever more tightly ({{ref:fig:zeno}}). The relative motion gives the same moment in one line: the gap of 100 m closes at 10 − 1 = 9 m/s, and 100 m divided by 9 m/s is 100/9 s.
:::

::: figure zeno
{{svg:ch02.zeno_race}}
Zeno's stages pack into a finite time. Left: the race on a position-time graph, Achilles's line rising at 10 m/s from the origin and the tortoise's at 1 m/s from 100 m; the dot where they cross is the meeting at 100/9 s. Right: the shaded box of the left panel, 1.5 s wide and 15 m tall, enlarged to fill its own frame; the hollow circles are the ends of the first three stages, at 10, 11 and 11.1 s, crowding toward the meeting, and every later stage ends between the third circle and the dot. The ends of stages 2 and 3 and the meeting lie too close to label beside their marks, so each is named on a leader line to its mark.
:::

The example uses a pattern that recurs in every passage from steps to a continuum, so it gets a name. A sequence of numbers $s_1, s_2, s_3, …$ has the *limit*{{index:limit}} L when for every positive number ε (epsilon), however small, there is a place N in the sequence beyond which every term lies within ε of L: |$s_n$ − L| < ε for every n ≥ N. One then writes $s_n$ → L, read "$s_n$ tends to L". Zeno's sums have the limit 100/9 s: given ε, take N with (100/9 s)/10ᴺ < ε. A sequence has at most one limit, since two limits L and L′ would both lie within ε of the far terms, and so within 2ε of each other for every ε, which forces L = L′. The nested ranges of the example are one way of finding a limit, and the definition says what is found.

::: sim
[Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE) runs the race at a step of 1 ms. The scene's watches catch Achilles at the tortoise's four successive places, each validated in a window 2 ms wide, and its meeting watch notices the meeting at 11.112 s in a window from 11.111 to 11.112 s, holding the calculator's 100/9 s (A0.21, A0.30). `ch02.zeno_stages` gives the stages' ends and shortfalls in exact fractions.
:::

The speed at an instant is a limit of the same kind, taken of average velocities over shrinking stretches. The folio suggests a body whose distance from rest grows as the square of the time, x(t) = c t², with c a constant of dimension L T⁻². Take c = {{eval:number(ch02.G_R.value / 2, 4)}} m/s², half the Earth's pull at its mean radius, $g_R$, which {{ref:sec:pull}} finds from the Earth's measured G M and its radius, and ask for the speed at t = 1 s.

Over the stretch from t to t + h the average velocity is the *difference quotient*

(x(t + h) − x(t))/h = (c(t + h)² − c t²)/h = (2c t h + c h²)/h = 2c t + c h,  {#eq:quotient-ct2}

since (t + h)² = t² + 2th + h² by multiplying out. The division by h is allowed for every h other than zero, and h may be negative: a stretch that ends at t, from t + h to t, gives the same quotient with h < 0.

::: example fall-speed The speed of a falling body at one second
The task is to find the speed at t = 1 s of the body x = c t² from average velocities over shrinking stretches, and to hold it in a range at every step.

The strategy is to take stretches of length h after the instant and before it. By equation {{num:eq:quotient-ct2}} the quotient after is 2c t + c h and the quotient before is 2c t − c h. With c = {{eval:number(ch02.G_R.value / 2, 4)}} m/s² and t = 1 s the quotients, worked in exact fractions on the value of c, are:

| Stretch h, s | Average velocity before, m/s | Average velocity after, m/s |
|---|---|---|
| 1 | {{eval:number(float(ch02.fall_quotients()[0][2]), 7)}} | {{eval:number(float(ch02.fall_quotients()[0][1]), 7)}} |
| 0.1 | {{eval:number(float(ch02.fall_quotients()[1][2]), 7)}} | {{eval:number(float(ch02.fall_quotients()[1][1]), 7)}} |
| 0.01 | {{eval:number(float(ch02.fall_quotients()[2][2]), 7)}} | {{eval:number(float(ch02.fall_quotients()[2][1]), 7)}} |
| 0.001 | {{eval:number(float(ch02.fall_quotients()[3][2]), 7)}} | {{eval:number(float(ch02.fall_quotients()[3][1]), 7)}} |

Every row is a range [2c t − c h, 2c t + c h] that holds 2c t = {{eval:number(ch02.G_R.value, 7)}} m/s; each lies inside the one above it, and its width 2c h shrinks with h. By the argument of {{ref:ex:zeno-stages}}, one number lies in all of them, 2c t.

What this signifies is that the speed at an instant is fixed by averages without ever dividing by zero: an average over a stretch after the instant overstates it, an average over a stretch before understates it, and the two close on it ({{ref:fig:secants}}). The error of an average over a stretch h is c h, in proportion to h. A computation that steps in time works with averages of this kind, and the term c h will reappear as its error ({{ref:sec:euler}}).
:::

::: figure secants
{{svg:ch02.secants}}
Chords of x = c t² from t = 1 s close on the tangent there. The solid curve is the distance fallen, c t² with c = {{eval:number(ch02.G_R.value / 2, 4)}} m/s²; the large dot is t = 1 s. The dashed lines are the chords to the points 1, 0.5 and 0.25 s later, the dots on the curve, their slopes written in the key; the solid line through the large dot is the tangent, of slope 2c t, which the chords approach as the stretch shrinks.
:::

The limit as h shrinks needs a definition of its own, since h runs over a continuum of values and not a sequence. A quotient Q(h), defined for h near zero but not at zero, has the limit L as h tends to zero when for every positive ε there is a positive δ (delta) such that |Q(h) − L| < ε for every h with 0 < |h| < δ. For the quotient of equation {{num:eq:quotient-ct2}}, |Q(h) − 2c t| = c|h|, which is below ε once |h| < ε/c: δ = ε/c serves. The *velocity*{{index:velocity}} of a body at the instant t is the limit, as h tends to zero, of its average velocity over the stretch from t to t + h. The body x = c t² has the velocity 2c t, and at 1 s that is {{eval:number(ch02.G_R.value, 6)}} m/s.

## The derivative {#sec:derivative}

The limit just taken is the central operation of the calculus, and it applies to any quantity that changes with another. For a function f of t, the *derivative*{{index:derivative}} of f at t is

f′(t) = lim_{h→0} (f(t + h) − f(t))/h,  {#eq:derivative}

where it exists. Two notations are in use: f′(t), and df/dt, which recalls the quotient of a small change in f by a small change in t; for a function of time a dot is also written, ẋ = dx/dt. The derivative has the dimension of f over that of t, since it is a limit of such quotients: a position's derivative is a velocity, L T⁻¹. On the graph of f it is the slope of the tangent at t, the line the chords close on.

Two rules let derivatives be built from simpler ones, and both rest on Chapter 1's triangle inequality ({{ref:eq:1/triangle}}). The first: if Q₁(h) → L₁ and Q₂(h) → L₂, then Q₁(h) + Q₂(h) → L₁ + L₂. Given ε, choose δ₁ with |Q₁ − L₁| < ε/2 for 0 < |h| < δ₁, and δ₂ likewise for Q₂, and let δ be the smaller of the two. For 0 < |h| < δ both hold, and

|(Q₁ + Q₂) − (L₁ + L₂)| ≤ |Q₁ − L₁| + |Q₂ − L₂| < ε/2 + ε/2 = ε.  {#eq:limit-sum}

The second: if Q(h) → L and k is a constant, then k Q(h) → k L, since |kQ − kL| = |k| |Q − L|, which is below ε once |Q − L| < ε/|k| (for k ≠ 0; for k = 0 both sides are zero). The difference quotient of f + g is the sum of the quotients of f and g, and that of k f is k times that of f. So

(f + g)′ = f′ + g′,  (k f)′ = k f′.  {#eq:linear}

Three derivatives are all this chapter needs, and each is a short computation of a quotient.

- A constant, f(t) = a: the quotient is (a − a)/h = 0 for every h, so f′(t) = 0.
- The time itself, f(t) = t: the quotient is (t + h − t)/h = 1 for every h, so f′(t) = 1.
- The square, f(t) = t²: the quotient is (2t h + h²)/h = 2t + h, which differs from 2t by |h|, below ε once |h| < ε; so f′(t) = 2t.

By equation {{num:eq:linear}}, the function a + b t + c t², with a, b and c constants, has the derivative 0 + b × 1 + c × 2t:

(a + b t + c t²)′ = b + 2c t.  {#eq:quadratic-derivative}

{{ref:fig:slopes}} draws the square with four of its tangents, and the slopes of those tangents against the time: they lie on the line 2t.

::: figure slopes
{{svg:ch02.slopes_of_squares}}
The derivative of t² is 2t. Left: the curve y = t² and its tangents at t = −1.5, −0.5, 0.5 and 1.5, each a short line through the dot where it touches. Right: the slope of each tangent against t, the four dots, on the line 2t; the numbers are the slopes, −3, −1, 1 and 3.
:::

The derivative can be taken again. The derivative of the velocity is the *acceleration*{{index:acceleration}}, the rate at which the velocity changes, of dimension L T⁻²:

v = dx/dt,  a = dv/dt.  {#eq:rates}

Galileo{{index:Galilei, Galileo!inclined plane experiment}} published his law in 1638, in the Third Day of his *Two New Sciences*{{index:Galilei, Galileo!Two New Sciences}}{{chronology:galileo1638-discorsi}}, as a definition followed by theorems. The definition reads, in Crew and de Salvio's translation: "A motion is said to be equally or uniformly accelerated when, starting from rest, its momentum (*celeritatis momenta*) receives equal increments in equal times."[@galileo1914twonew, 169] His *momentum* is the degree of speed a body has at a moment, and his increments are increments of that degree. Mapped to the rates of equation {{num:eq:rates}}, the definition says that the acceleration is constant.

| In Galileo's definition | In modern form | What changes |
|---|---|---|
| the momentum, degree of speed, at a moment | the velocity v = dx/dt at t | carried over; the moment made precise as a limit |
| equal increments in equal times | dv/dt = a, a constant | carried over unchanged |
| starting from rest | v = 0 at t = 0 | carried over; the modern form allows any v₀ |
| a definition, to be tested by its consequences | a law of motion, under the pull of gravity | reinterpreted: {{ref:ch:4}} gives a its cause |

::: example folio-rates The rates of a motion that grows as the square of the time
The task is to find the velocity and the acceleration of a body whose distance from rest is x = c t², and to set the acceleration beside the folio's gains of speed.

The strategy is equation {{num:eq:quadratic-derivative}} with its first two constants zero: the velocity is v = 2c t. The velocity's derivative, by equation {{num:eq:linear}} and the derivative of t, is 2c × 1, so the acceleration is a = 2c, the same at every time. A distance that grows as the square of the time has a constant acceleration, twice the constant c. On the folio, measured in punti and Galileo's units of time, the first distance gives c ≈ 33 punti per unit squared and so a ≈ 66 punti per unit squared. The folio's own gains of speed per unit, {{ref:ex:folio-speeds}}, average {{eval:number(float(sum(s for _, s, _ in ch02.speed_increments()) / 7), 4)}}. They are differences over whole units, and for x = c t² they are exact: the gain over one unit, c(n + 1)² − 2c n² + c(n − 1)², is 2c for every n, as multiplying out shows.

What this signifies is that the law of squares and Galileo's definition are linked in one direction already: distances as the squares of the times imply equal increments of speed in equal times. Galileo argued in the other direction, from the definition to the squares, and that direction needs a way back from a rate to the motion.
:::

::: sim
`derivative` in `mathematics/exponential.py` evaluates a function once on a dual number, a value carried with its slope, and applies at each operation the rules of equation {{num:eq:linear}} and their companions for products and quotients (A5.18). Applied to x = ½ g t² at 1 s with the Earth's pull at its mean radius, it gives {{eval:ch01.written(ch02.dual_speed())}}, the range of g itself: no step h is taken, so the derivative carries no error of the kind c h. `ch02.fall_quotients` gives the table of {{ref:ex:fall-speed}}.
:::

## From a rate back to the motion {#sec:mvi}

Galileo's definition gives the acceleration, and the folio records positions. To pass from one to the other you need to know what a rate tells about the quantity it is the rate of. Intuition says a great deal: a car whose speedometer reads between 9 and 11 m/s for 5 s has gone between 45 and 55 m, and a quantity whose rate of change is zero does not change. Both statements are true, and both need a proof, because a derivative is a statement about each instant separately, while a distance gained is a statement about a whole stretch. The proof uses the property of the real line that Chapter 1 built: nested intervals close on a point ({{ref:sec:1/reals}}).

The first step is a fact about chords. Let a < c < b, and write the slope of the chord of f over [a, b] as [f(b) − f(a)]/(b − a). Then, with λ = (b − c)/(b − a),

(f(b) − f(a))/(b − a) = λ (f(b) − f(c))/(b − c) + (1 − λ) (f(c) − f(a))/(c − a).  {#eq:chord-mean}

To check it, multiply out: λ times the first slope is [f(b) − f(c)]/(b − a), since the factors b − c cancel, and 1 − λ = (c − a)/(b − a), so the second term is [f(c) − f(a)]/(b − a); the two add to [f(b) − f(a)]/(b − a). The number λ lies between 0 and 1, so the chord over [a, b] is a *weighted mean* of the chords on either side of c, and lies between them: if both are at least K, so is the whole, since λ K + (1 − λ) K = K. For c the midpoint, λ = ½, and the chord over the whole is the plain mean of the chords over the two halves, so at least one half has a chord as steep as the whole, and at least one a chord no steeper.

The theorem is the *mean value inequality*{{index:mean value inequality}}. Let f have a derivative at every point of [a, b] (at the two ends, the limit taken from inside). If m ≤ f′(x) ≤ M at every x of [a, b], then

m ≤ (f(b) − f(a))/(b − a) ≤ M.  {#eq:mean-value}

We prove the right-hand inequality; the left one is the same argument with every inequality reversed. Write K for the chord's slope over [a, b], and suppose that K > M. Halve [a, b]. By the fact just proved, one of the halves has a chord of slope at least K; call it [a₁, b₁]. Halve it, and keep a half whose chord has slope at least K; call it [a₂, b₂]; and so on. The intervals are nested and closed, and the n-th has width (b − a)/2ⁿ, which becomes smaller than any positive number. By the nested-interval theorem one point c lies in all of them ({{ref:fig:bisection}}).

Now use the derivative at c. Take any ε > 0. By the definition of f′(c) there is a δ such that every difference quotient [f(c + h) − f(c)]/h with 0 < |h| < δ lies within ε of f′(c). Once the n-th interval is narrower than δ, both its ends lie within δ of c. The chord from c to $b_n$ is such a quotient, with h = $b_n$ − c, and so is the chord from $a_n$ to c, with h = $a_n$ − c < 0, since [f($a_n$) − f(c)]/($a_n$ − c) = [f(c) − f($a_n$)]/(c − $a_n$). By equation {{num:eq:chord-mean}}, the chord over [$a_n$, $b_n$] is a weighted mean of these two (or equals one of them, if c is an end), and so it also lies within ε of f′(c). That chord has slope at least K. So f′(c) > K − ε, for every ε > 0, and therefore f′(c) ≥ K > M, against the assumption that f′ ≤ M everywhere. The supposition K > M is false, and K ≤ M.

::: figure bisection
{{svg:ch02.chord_bisection}}
Bisection finds a point whose tangent is no steeper than the chord. Top: a smooth curve over [0, 4], its chord (dashed), and the tangent (solid) at the point c on which the halving closes. Bottom: the intervals of the bisection, the whole [0, 4] at the top and each row a half of the row above, chosen so that its chord is no steeper than the chord over [0, 4]; the numbers at the right are the slopes of their chords, and the dotted upright line is c. This run keeps the halves no steeper than the chord, the mirror image of the proof's choice; it finds a tangent of slope {{eval:number(ch02.bisection_rows()[2], 4)}} against the chord's {{eval:number(ch02.bisection_rows()[3], 4)}}.
:::

Two consequences carry the rest of the chapter. First, a function whose derivative is zero at every point of an interval is constant there: with m = M = 0, the chord between any two of its points has slope zero, so the function has the same value at both. Second, two functions with the same derivative on an interval differ by a constant there, since their difference has the derivative zero. A rate and one value of the quantity fix the quantity.[^mvt]

[^mvt]: The stronger statement, that some point c has f′(c) equal to the chord's slope, is the *mean value theorem*. It needs more of the structure of the line (that a continuous function on a closed interval reaches its greatest value), and nothing in this chapter rests on it: every use here is an inequality.

Apply them to uniform acceleration. Suppose dv/dt = a, a constant, and v = v₀ at t = 0. The function v₀ + a t has the derivative a, by equation {{num:eq:quadratic-derivative}}, the same as v; so v and v₀ + a t differ by a constant, and at t = 0 they differ by v₀ − v₀ = 0. Suppose next that dx/dt = v and x = x₀ at t = 0. The function x₀ + v₀ t + ½ a t² has the derivative v₀ + a t, by the same equation, which is v; so x and x₀ + v₀ t + ½ a t² differ by a constant, and at t = 0 by nothing. Uniform acceleration from a given start has one motion, and only one:

x(t) = x₀ + v₀ t + ½ a t²,  v(t) = v₀ + a t.  {#eq:position}

From rest at the origin, x = ½ a t²: the distance grows as the square of the time. Galileo's definition gives the law of the folio.

::: example speedometer A speed known within a range bounds the distance
The task is to bound the distance a car covers in 5 s if its speed is known at every instant to lie between 9 and 11 m/s.

The strategy is equation {{num:eq:mean-value}} with f the car's position, a = 0 and b = 5 s, m = 9 m/s and M = 11 m/s: the chord's slope, the distance over 5 s, lies between 9 and 11 m/s, so the distance lies in [45, 55] m ({{ref:fig:speedometer-range}}). Both ends can be reached, by a car that holds 9 m/s throughout and by one that holds 11 m/s.

What this signifies is that the mean value inequality is the arithmetic of ranges ({{ref:sec:1/ranges}}) carried over to rates: a range for a rate, held over a stretch of time, gives a range for the change. A computation that follows a motion by steps, knowing the velocity in each step only by a range, bounds its positions in exactly this way ({{ref:sec:euler}}).
:::

::: figure speedometer-range
{{svg:ch02.speedometer}}
A speed known within [9, 11] m/s bounds the distance within [45, 55] m at 5 s. The distance is on the vertical axis, the time on the horizontal. The solid blue line is the distance of a car that holds 11 m/s throughout, 11 t, and the dashed blue line that of a car that holds 9 m/s, 9 t; the shaded wedge between them holds every motion whose speed stays within the range. The pink curve is one such car, whose speed is 10 + sin(1.5 t) m/s, and its dot is its distance at 5 s, {{eval:number(ch02.speedometer_numbers()[5], 4)}} m. The blue bar at 5 s is the range [45, 55] m, the two lines' distances there.
:::

::: sim
`ch02.bisection_rows` in `tools/book_figures/ch02.py` runs the halving of {{ref:fig:bisection}} on a curve chosen for the drawing, in binary64; the proof needs no computation. `closed_form.position_at` and `velocity_at` in `physics/kinematics/line_closed_form.py` are equation {{num:eq:position}}, evaluated with ranges (A0.18).
:::

## Distance as an area {#sec:area}

The same law can be reached by another road, older than the derivative and closer to how a computer works: adding up the distance covered in many short steps.

Start with uniform speed. A body moving at v for a time t covers v t. Draw its speed against the time: a horizontal line at height v from 0 to t. The distance v t is the area of the rectangle under the line, height v times width t. The units agree: an area on this graph is a speed times a time, metres per second times seconds, which is metres. This is another change of representation. On a position-time graph a distance is a height; on a speed-time graph a distance is an area, and a speed is a height.

A changing speed can be treated a step at a time. Cut the time from 0 to t into n equal steps of length dt = t/n, with ends $t_k$ = k dt for k = 0, 1, …, n. Suppose the speed v rises through the motion, as a falling body's does. Throughout step k the speed lies between its value at the step's start, $v(t_k)$, and at its end, $v(t_{k+1})$. By the mean value inequality, the distance covered in the step lies between $v(t_k)$ dt and $v(t_{k+1})$ dt. Adding the n steps, the distances in the steps add up to the whole, x(t) − x(0), since each intermediate position is added once and taken away once; and the bounds add up to

L_n = Σ_{k=0}^{n−1} v(t_k) dt  and  R_n = Σ_{k=1}^{n} v(t_k) dt,  {#eq:riemann}

the *left sum* and the *right sum*, the areas of n thin rectangles under the speed graph and of n rectangles that reach above it ({{ref:fig:rectangles}}). So $L_n$ ≤ x(t) − x(0) ≤ $R_n$ for every n. The two sums share every term except the first of the left and the last of the right, so

R_n − L_n = [v(t) − v(0)] dt,  {#eq:sum-gap}

which shrinks in proportion to the width of a step. The distance is held in a range whose width goes to zero.

::: figure rectangles
{{svg:ch02.rectangles}}
The area under a speed line is held between rectangles that lie under it and rectangles that reach over it. Each panel is the speed v = g t of a body falling from rest for 2 s, the solid line, with the time cut into 4, 8 and 16 steps. The darker rectangles are the left sum, each as tall as the speed at its step's start; the pale outlined rectangles on top of them complete the right sum, each as tall as the speed at its step's end. The sums are written under each panel; the area under the line, ½ g t², is written at the foot and lies between every pair.
:::

For a speed that grows at a constant rate, v = v₀ + a t, the sums can be worked in closed form. In step k the speed at the start is v₀ + a k dt, so

L_n = Σ_{k=0}^{n−1} (v₀ + a k dt) dt = v₀ n dt + a dt² (0 + 1 + … + (n − 1)),

which is v₀ t + a dt² n(n − 1)/2, using n dt = t and the sum 1 + 2 + … + N = N(N + 1)/2 with N = n − 1, which Chapter 1 proved by writing the sum forward and backward ({{ref:sec:1/measured}}). Since a dt² n²/2 = ½ a t² and a dt² n/2 = ½ a t dt,

L_n = v₀ t + ½ a t² − ½ a t dt,  R_n = v₀ t + ½ a t² + ½ a t dt.  {#eq:left-sum}

The right sum follows from equation {{num:eq:sum-gap}}, with v(t) − v(0) = a t.

::: example fall-sums The distance fallen in 2 s, by rectangles
The task is to hold the distance a body falls from rest in 2 s between left and right sums of 4, 8 and 16 steps, with the Earth's pull at its mean radius, g = {{eval:ch01.written(ch02.G_R, ".7g")}} ({{ref:sec:pull}}).

The strategy is equation {{num:eq:left-sum}} with v₀ = 0, a = g and t = 2 s, worked with ranges. With 4 steps of 0.5 s the left sum is {{eval:number(ch02.fall_sums(4)[1].value, 5)}} m and the right {{eval:number(ch02.fall_sums(4)[2].value, 5)}} m; with 8 steps of 0.25 s, {{eval:number(ch02.fall_sums(8)[1].value, 5)}} m and {{eval:number(ch02.fall_sums(8)[2].value, 5)}} m; with 16 steps of 0.125 s, {{eval:number(ch02.fall_sums(16)[1].value, 5)}} m and {{eval:number(ch02.fall_sums(16)[2].value, 5)}} m. The widths of the three ranges are g t dt = {{eval:number(ch02.fall_sums(4)[2].value - ch02.fall_sums(4)[1].value, 4)}}, {{eval:number(ch02.fall_sums(8)[2].value - ch02.fall_sums(8)[1].value, 4)}} and {{eval:number(ch02.fall_sums(16)[2].value - ch02.fall_sums(16)[1].value, 4)}} m, halving with the step. Every range holds ½ g t² = {{eval:ch01.written(ch02.fall_sums(4)[3])}}.

What this signifies is that the distance is pinned between two computable numbers whose gap is known in advance and can be made as small as one likes. The left sum is the distance a body would cover if it kept, through each step, the speed it had at the step's start; it falls short by ½ g t dt, a lag in proportion to the step. That rule, run as a computation, is the first integrator of {{ref:sec:euler}}, and its lag is its error.
:::

The sums for 1, 2, 4, 8, … steps form nested ranges. Halving a step replaces one rectangle of the left sum by two whose heights are at least as great, the speed rising, so the left sums grow as the steps halve; in the same way the right sums shrink. The ranges [$L_n$, $R_n$] for n = 1, 2, 4, 8, … are therefore nested, and their widths go to zero by equation {{num:eq:sum-gap}}, so one number lies in all of them. That number is the *definite integral*{{index:definite integral}} of v from 0 to t, written

∫₀ᵗ v(s) ds,  {#eq:integral}

the sign ∫ an elongated S for the sum it is the limit of, s the time running through the steps, and ds the step shrunk to nothing. For a speed that falls through the motion every inequality reverses and the same argument holds. The definition uses only the values of v; the argument before it proved that the distance x(t) − x(0) lies in every range [$L_n$, $R_n$], so it is that one number:

x(t) − x(0) = ∫₀ᵗ v(s) ds.  {#eq:ftc}

The change of a quantity is the integral of its rate. This is the *fundamental theorem of the calculus*,{{index:fundamental theorem of the calculus}} proved here for any rate that only rises or only falls over the stretch, which covers every motion in this chapter; it joins the two halves of the subject, the derivative of {{ref:sec:derivative}} and the area of this section. For v = v₀ + a t both sums tend to v₀ t + ½ a t², so the integral is v₀ t + ½ a t², the distance equation {{num:eq:position}} found by the other road.

The passage from the sums to the integral is a passage from the discrete to the continuous, and equation {{num:eq:sum-gap}} bounds the error of stopping short: [v(t) − v(0)] dt. Zeno's stages approach their limit in the same way, by ranges that close on it.

## The mean speed theorem {#sec:mean-speed}

A body that speeds up uniformly from v₀ to v₁ covers, in a time t, the distance it would cover in the same time at the steady mean speed ½(v₀ + v₁). The rule was known three centuries before Galileo. The historians O'Connor and Robertson call it Merton's theorem and credit Nicole Oresme{{index:Oresme, Nicole}} (born in 1323, died in 1382, Master of Theology in 1355 and later Bishop of Lisieux) with its first proof.[@oconnor-oresme] Oresme, they write, "proposed the use of a graph for plotting a variable magnitude whose value depends on another variable", and in his *De configurationibus qualitatum et motuum*, which Marshall Clagett edited and translated, he found the equivalence between tabulating values and graphing them.[@oconnor-oresme; @clagett1968oresme] The speed-time graph of {{ref:sec:area}} is such a graph, and the proof is a matter of its areas.

Galileo{{index:Galilei, Galileo!Two New Sciences}} gives the rule as the first theorem of his uniformly accelerated motion: the time in which a body starting from rest and uniformly accelerated covers a distance equals the time in which it would cover the same distance at a uniform speed equal to the mean of its greatest speed and the speed at the start.[@galileo1914twonew, 173] Mapped to the modern form, his equality of times for one distance is an equality of distances for one time, since at a uniform speed the distance and the time are in proportion: the accelerated body covers d in the time t exactly when d equals the mean speed times t; his starting speed is zero, the modern one any v₀; and the area under the graph, which he draws as a triangle of parallel lines, is the definite integral of {{ref:sec:area}}.

The theorem is this: under uniform acceleration from v₀ to v₁ = v₀ + a t over the time t, the distance covered is

d = ½ (v₀ + v₁) t.  {#eq:mean-speed}

The first proof is Oresme's kind, by a figure ({{ref:fig:mean-speed}}). The speed-time graph is a straight line from height v₀ to height v₁, and the distance is the area of the trapezium under it, by {{ref:sec:area}}. At the middle time, t/2, the line stands at v₀ + a t/2 = ½(v₀ + v₀ + a t) = ½(v₀ + v₁), the mean speed. Draw the horizontal line at the mean speed. It cuts off a triangle of the trapezium above it, over the second half of the time, and leaves a triangle of the rectangle below it unfilled, over the first half. Both are right triangles with a horizontal side t/2 and an upright side a t/2, the gain of speed in half the time: the first because v₁ − ½(v₀ + v₁) = ½(v₁ − v₀) = a t/2, the second because ½(v₀ + v₁) − v₀ = a t/2 likewise. Equal triangles have equal areas, so moving the cut-off triangle into the gap turns the trapezium into the rectangle of height ½(v₀ + v₁) and width t, and the two have the same area.

The second proof is by the integral. By equation {{num:eq:ftc}} and the sums of {{ref:sec:area}}, the distance is v₀ t + ½ a t² = t (v₀ + ½ a t) = t × ½(v₀ + v₀ + a t) = ½ (v₀ + v₁) t.

::: figure mean-speed
{{svg:ch02.mean_speed}}
A trapezium under a uniformly rising speed has the area of the rectangle at the mean speed. The solid line is the speed of a ball thrown straight down at 5 m/s, rising at g for 2 s; the shaded trapezium under it is the distance fallen. The dashed horizontal line is the mean speed. The solid triangle above it on the right is cut off from the trapezium; the dashed triangle below it on the left is the gap in the rectangle; the two are equal, each with sides of 1 s and g × 1 s.
:::

::: example thrown-down A ball thrown down, by the mean speed
The task is to find how far a ball thrown straight down at 5 m/s falls in 2 s under the Earth's pull, by the mean speed theorem, and to check it against equation {{num:eq:position}}.

The strategy is to find the final speed, the mean speed and the distance, each as a quantity with its range. The final speed is v₁ = v₀ + g t = 5 m/s + g × 2 s = {{eval:ch01.written(ch02.thrown_down()[1])}}. The mean speed is ½(v₀ + v₁) = {{eval:ch01.written(ch02.thrown_down()[2])}}, and the distance is that times 2 s, {{eval:ch01.written(ch02.thrown_down()[3])}}. Equation {{num:eq:position}}, v₀ t + ½ g t², gives {{eval:ch01.written(ch02.thrown_down()[4])}}, the same range.

What this signifies is that a uniformly accelerated motion over any stretch can be replaced, for the distance, by a uniform one at the speed it has at the middle of the stretch. The two proofs give the rule for different reasons: one because two triangles are equal, the other because the integral of a straight line is a quadratic. A step-by-step computation can use the rule: a step taken at the speed of the step's middle has no lag at all under a constant acceleration, by equation {{num:eq:mean-speed}} applied to the step.
:::

From rest, v₀ = 0 and v₁ = a t, and the mean speed theorem gives the *law of squares*{{index:law of squares}}:

d = ½ a t².  {#eq:law-squares}

With it the constant Chapter 1 left is found. A body falling from rest through the height h under an acceleration g takes the time t with h = ½ g t², so t = √(2h/g) = √2 × √(h/g): the constant of {{ref:eq:1/fall-scaling}} is C = √2 = {{eval:number(math.sqrt(2), 6)}}, the time in which a body falls through one unit of height under one unit of acceleration. With C known, Newton's own figure for the first second, 193⅓ inches in vacuo ({{ref:ex:1/fall-scale}}), gives the acceleration: g = 2 × 193⅓ in/s² = {{eval:number(float(2 * Fraction(580, 3) * Fraction(254, 10000)), 5)}} m/s², the inch being exactly 0.0254 m. And the reading "4" of 1710, [3.875, 4.125] s for 220 ft, gives g = 2h/t² in the range {{eval:ch01.ends(2.0 * ch01.pull_over_c2(), 4)}} m/s², below Newton's figure: the table's delay of {{ref:sec:1/verdict}} again, now seen in g.

The law of squares is the claim the folio was compared with. Two things remain before the folio can judge it: the pattern of the distances in successive equal times, which the odd numbers on the same sheet record ({{ref:sec:odd}}), and an uncertainty for the distances that the record supports ({{ref:sec:squares-test}}).

::: sim
`ch02.thrown_down` in `tools/book_figures/ch02.py` works {{ref:ex:thrown-down}} on quantities, with the Earth's pull at its mean radius from `simulation.uniform_field.surface_pull` (A5.27); `ch02.fall_sums` gives the sums of {{ref:ex:fall-sums}}. `Particle1D.step` in `physics/kinematics/line_particle.py` moves a body by the left sum's rule, its speed at each step's start held through the step ({{ref:sec:euler}}).
:::

## The odd numbers {#sec:odd}

Beside its table, folio 107v carries a short column of the odd numbers 1, 3, 5, 7, 9, 11, 13, 15.[@galileo-ms72, fol. 107v, C08] Their place on the sheet becomes plain once you ask a different question of the law of squares: not how far the body has gone since the start, but how far it goes during each unit of time taken on its own.

Let the unit of time be τ, and let the body start from rest under the constant acceleration a. By equation {{num:eq:law-squares}}, at the end of the n-th unit it has covered ½ a τ² n², and at the end of the unit before, ½ a τ² (n − 1)². During the n-th unit alone it covers the difference,

½ a τ² (n² − (n − 1)²) = ½ a τ² (2n − 1),  {#eq:odd}

since (n − 1)² = (n − 1)(n − 1) = n² − n − n + 1 = n² − 2n + 1, and n² less that is 2n − 1. The distances covered in successive equal times therefore stand as 1 : 3 : 5 : 7 : …, the odd numbers, whatever the acceleration and whatever the unit. Galileo{{index:Galilei, Galileo!inclined plane experiment}} proves in his second theorem that the distances covered from rest stand as the squares of the times, and draws as its first corollary that the distances covered in successive equal times stand "as the series of odd numbers, 1, 3, 5, 7".[@galileo1914twonew, 174–175] {{ref:fig:odd}} draws the corollary as he drew it, as areas under a straight line of speed against time, for a fall under the Earth's pull at its surface ({{ref:sec:pull}}).

::: figure odd
{{svg:ch02.odd_numbers}}
The distances fallen in successive seconds are the areas of successive strips under the straight line of speed against time, and they stand as the odd numbers. The line is v = g t for the Earth's pull at its surface, g = {{eval:number(ch02.G_R.value, 6)}} m/s²; each shaded strip is labelled with the distance fallen in that second, with the odd multiple of ½ g it equals beneath; the first strip is too low to hold the two lines, and its label stands above its top corner.
:::

You might take the odd numbers for a second law beside the squares. They are the same law, said by differences, and the passage runs back the other way as well. Suppose the distances in n successive units are δ, 3δ, 5δ, …, (2n − 1)δ for some length δ. The distance at the end of the n-th unit is their sum, δ (1 + 3 + … + (2n − 1)). Each term 2k − 1 is twice k less one, so the sum is twice the sum of 1 to n less n ones, and the sum of 1 to n is n(n + 1)/2 ({{ref:sec:1/measured}}):

1 + 3 + … + (2n − 1) = 2 × n(n + 1)/2 − n = n² + n − n = n².  {#eq:odd-sum}

The odd numbers add up to the squares. {{ref:fig:odd-squares}} shows the same fact without algebra: a square of side n − 1 is turned into a square of side n by laying a strip along its top and down its side, n cells along the top and n − 1 down the side, 2n − 1 cells in all.

::: figure odd-squares
{{svg:ch02.odd_squares}}
The odd numbers add up to the squares. Each L-shaped strip holds 2n − 1 unit cells, n along its top row and n − 1 down its side, and it wraps the square of side n − 1 into the square of side n; the sums 1, 1 + 3, 1 + 3 + 5 and so on stand at the right, each the square of the number of strips.
:::

The converse says less than it seems to. Odd-numbered distances in whole units fix the distances at the ends of the units, and nothing between them: a body could cover 1, 3, 5 and 7 units in four successive seconds moving at a steady speed within each second and changing it abruptly at each tick ({{ref:prob:p-staircase}}). The law of squares at every moment follows only if the odd numbers hold for every choice of the unit. Then they hold for the unit τ/q for every whole number q, so the law ½ a t² holds at every time p τ/q, every fraction of the first unit. A body that moves only forward has a rising distance ({{ref:sec:1/ranges}}), and any time t lies between two such times p and p′, as close to it as you please on either side, so the distance at t lies between ½ a p² and ½ a p′², a nested pair of ranges that close on ½ a t². Galileo's own proof goes the first way, from equal increments of speed to the squares and then to the odd numbers, and that is the order of this chapter.

::: example folio-odd The folio's distances in each unit against the odd numbers
The task is to find the distance the folio's ball covered in each unit of time, with its range from the least count, and to compare its ratio to the first distance with the odd number 2n − 1.

The strategy is the difference of two ranges and then a quotient ({{ref:sec:1/ranges}}). Each reading lies within ½ punto of its true value, so the difference of two readings lies within 1 punto of the written difference: in the eighth unit, 2104 − 1620 = 484 punti stands for [483, 485]. Dividing by the first distance, [32.5, 33.5], gives the ratio's least value 483/33.5 and its greatest 485/32.5. For the second unit the numerator 130 − 33 contains the first reading itself, so the ratio is taken as 130/33 − 1 and the first reading is not counted twice.

| Unit n | Distance in the unit, punti | Ratio to the first, as a range | 2n − 1 |
|---|---|---|---|
| 2 | [{{eval:int(ch02.odd_rows()[1][1][0])}}, {{eval:int(ch02.odd_rows()[1][1][1])}}] | [{{eval:number(float(ch02.odd_rows()[1][2][0]), 4)}}, {{eval:number(float(ch02.odd_rows()[1][2][1]), 4)}}] | 3 |
| 3 | [{{eval:int(ch02.odd_rows()[2][1][0])}}, {{eval:int(ch02.odd_rows()[2][1][1])}}] | [{{eval:number(float(ch02.odd_rows()[2][2][0]), 4)}}, {{eval:number(float(ch02.odd_rows()[2][2][1]), 4)}}] | 5 |
| 4 | [{{eval:int(ch02.odd_rows()[3][1][0])}}, {{eval:int(ch02.odd_rows()[3][1][1])}}] | [{{eval:number(float(ch02.odd_rows()[3][2][0]), 4)}}, {{eval:number(float(ch02.odd_rows()[3][2][1]), 4)}}] | 7 |
| 5 | [{{eval:int(ch02.odd_rows()[4][1][0])}}, {{eval:int(ch02.odd_rows()[4][1][1])}}] | [{{eval:number(float(ch02.odd_rows()[4][2][0]), 4)}}, {{eval:number(float(ch02.odd_rows()[4][2][1]), 4)}}] | 9 |
| 6 | [{{eval:int(ch02.odd_rows()[5][1][0])}}, {{eval:int(ch02.odd_rows()[5][1][1])}}] | [{{eval:number(float(ch02.odd_rows()[5][2][0]), 4)}}, {{eval:number(float(ch02.odd_rows()[5][2][1]), 4)}}] | 11 |
| 7 | [{{eval:int(ch02.odd_rows()[6][1][0])}}, {{eval:int(ch02.odd_rows()[6][1][1])}}] | [{{eval:number(float(ch02.odd_rows()[6][2][0]), 4)}}, {{eval:number(float(ch02.odd_rows()[6][2][1]), 4)}}] | 13 |
| 8 | [{{eval:int(ch02.odd_rows()[7][1][0])}}, {{eval:int(ch02.odd_rows()[7][1][1])}}] | [{{eval:number(float(ch02.odd_rows()[7][2][0]), 4)}}, {{eval:number(float(ch02.odd_rows()[7][2][1]), 4)}}] | 15 |

The ranges hold the odd number in every unit but the {{eval:", ".join(("eighth" if r[0] == 8 else str(r[0])) for r in ch02.odd_rows() if not r[2][0] <= r[3] <= r[2][1])}}, where 484 punti falls short of 15 × 33 = 495 by more than the least count allows.

What this signifies is that the odd numbers on the sheet are the law of squares read unit by unit, and that the folio follows them as closely as its first reading lets a single comparison say. The miss in the eighth unit is the scatter beyond the least count that {{ref:ex:folio-speeds}} found in the speeds, seen again; a verdict on the law needs every reading at once and an uncertainty that the record supports, which is the work of {{ref:sec:squares-test}}.
:::

The law of squares yields one more relation, in which the time does not appear. From v = v₀ + a t, with a ≠ 0, the time is t = (v − v₀)/a; put it into x − x₀ = v₀ t + ½ a t² and collect the terms over 2a. The numerator multiplies out as 2v₀v − 2v₀² + v² − 2v₀v + v₀², in which the terms in v₀v cancel, and

x − x₀ = (2v₀(v − v₀) + (v − v₀)²)/(2a) = (v² − v₀²)/(2a),

so that

v² = v₀² + 2a(x − x₀).  {#eq:speed-place}

From rest the speed grows as the square root of the distance covered ({{ref:fig:speed-place}}).

::: figure speed-place
{{svg:ch02.speed_place}}
The same motion drawn against the time and against the place. Left: the speed of a body thrown down at 5 m/s under $g_R$, v = 5 m/s + $g_R$ t, the pink line with a dot every half second to 2 s; the shaded area under it, the distance gone, is {{eval:number(ch02.speed_place_numbers()[0][-1][2], 4)}} m. Right: the square of the speed against the distance gone, the same five instants as dots; they lie on one straight line, pink, which meets the vertical axis at v₀² = 25 m²/s² and has the slope 2a = {{eval:number(ch02.speed_place_numbers()[1], 4)}} m/s², as equation {{num:eq:speed-place}} says.
:::

Galileo{{index:Galilei, Galileo!inclined plane experiment}} also weighed the rival definition, a speed growing in proportion to the distance fallen, the natural guess before him and for a time his own.[@galileo1914twonew, 167] Simplicio states it: "a falling body acquires force [*vires*] in its descent, its velocity increasing in proportion to the space". Salviati answers that under this rule a body would cover eight feet and four feet in the same time, "possible only in the case of instantaneous [discontinuous] motion".[@galileo1914twonew, 167–168] The modern form of the argument is short. Speed in proportion to distance is the equation

dx/dt = κ x,  {#eq:rival}

and its only solution from x = 0 is x = 0 at every time, which the mean value inequality proves. A rule for the derivative of a square is needed first: y = x² has the derivative 2x dx/dt. Its quotient is [x(t + h)² − x(t)²]/h = [x(t + h) + x(t)] × [x(t + h) − x(t)]/h. The second factor tends to dx/dt; the first tends to 2x(t), since x(t + h) − x(t) is h times a quotient that stays near dx/dt, and so tends to zero; and a product of two factors that tend to limits A₀ and B₀ tends to A₀B₀, by the triangle inequality applied to AB − A₀B₀ = A(B − B₀) + B₀(A − A₀). Under the rival rule, then, y′ = 2κ x² = 2κ y ≥ 0, so by equation {{num:eq:mean-value}} with m = 0, y never falls. Take T with 2κT < 1. On [0, T], y ≤ y(T), so y′ = 2κ y ≤ 2κ y(T), and equation {{num:eq:mean-value}} gives y(T) − y(0) ≤ 2κ y(T) T, which with y(0) = 0 is y(T)(1 − 2κT) ≤ 0. Since y(T) ≥ 0 and 1 − 2κT > 0, y(T) = 0, and a quantity that never falls, from 0 at the start to 0 at T, is 0 throughout [0, T]. The same argument on [T, 2T], [2T, 3T] and onward gives x = 0 at every time. A body at rest under this rule never begins to fall. Galileo's equal increments in equal times have no such trap: equation {{num:eq:position}} starts at rest and moves at once ({{ref:fig:rival}}).

::: figure rival
{{svg:ch02.rival_rule}}
The rival rule against the law of squares on the folio's data. Left: distance against time; the blue dots are the eight distances of folio 107v, the pink curve the law of squares, k n² punti with k = {{eval:number(ch02.rival_numbers()[1], 4)}}, the thick amber line along the axis the only solution of the rival rule that starts at x = 0 (x = 0 at every time), and the dashed grey curve the rule's solution from the first reading, its growth rate fitted so that it ends on the last. Right: the same data as the average speed in each unit, the distance gone in it, against the mean of its two distances; the pink curve is the law's speed in the same coordinates, rising as the square root of the distance, and the dashed grey line is the rival's, speed proportional to distance, with the slope {{eval:number(ch02.rival_numbers()[2], 3)}} per unit of time fitted through the origin by least squares.
:::

::: sim
`ch02.odd_rows` in `tools/book_figures/ch02.py` gives the ranges of {{ref:ex:folio-odd}} in exact fractions from the record `ch02.FOLIO`; `ch02.odd_numbers` draws the strips under v = g t from `closed_form.position_at`, and `ch02.odd_squares` the strips of {{ref:fig:odd-squares}}.
:::

## The law of squares tested against the folio {#sec:squares-test}

The claim the folio is to judge is that the distance covered from rest grows as the square of the time,

d = k n²,  {#eq:squares}

with one constant k for the plane, in punti per unit of time squared. {{ref:ch:1}} set the rule for such a judgement: a prediction and a reading agree when they lie within 3σ of each other, disagree beyond 5σ, and stand in tension between ({{ref:sec:1/verdict}}). The rule needs a σ for each reading, and Galileo{{index:Galilei, Galileo!inclined plane experiment}} wrote none. A σ for the folio is therefore a model of its errors, and the verdict is only as good as the model. Each model must say how its σ is formed, what it assumes, and what it is able to test; three are open.

The first is the least count alone. On Drake's reading, a distance of d punti was measured by laying the 60-punti rule down d ÷ 60 whole times and reading the remainder, m placements in all, with m one more than the whole number of sixties in d. Take each placement to put its mark within half a punto of the right place, the error spread evenly and independent of the others: its σ is the rectangular ½/√3 = 1/√12 punto of {{ref:sec:1/measured}}. The variances of independent errors add,[^variances-add] so a distance built of m placements has σ = √(m/12) punti: {{eval:number(ch02.model_sigmas("least count")[0], 2)}} punto for the first distance, one placement, and {{eval:number(ch02.model_sigmas("least count")[7], 3)}} punti for the last, 36 placements. The model leaves out the error in the moment at which each place was marked. It is the narrowest σ the record allows.

[^variances-add]: If a sum E = c₁e₁ + c₂e₂ + … + cₘeₘ is formed from independent errors eₖ, each centred on zero with variance σₖ², then E² = Σ cₖ²eₖ² + Σ cⱼcₖeⱼeₖ over the pairs j ≠ k. Each eₖ² averages σₖ², and each product eⱼeₖ averages zero, by the argument of {{ref:sec:1/measured}} for the variance of the mean: whatever eₖ is, eⱼ averages zero. So E² averages Σ cₖ²σₖ², the variance of E. With every cₖ = 1 and every σₖ² = 1/12, m placements give m/12.

The second model takes the timing from the account of 1638, the one statement of precision in the record: the descent was timed repeatedly "with an accuracy such that the deviation between two observations never exceeded one-tenth of a pulse-beat".[@galileo1914twonew, 179] Two readings whose errors spread evenly over a width w can differ by as much as w, so the statement sets w at most a tenth of a pulse-beat, and the σ of one timing is w/√12. The model assumes that the folio's unit was one pulse-beat, a length in seconds that Galileo does not give, and that its marks were timed as well as the trials of 1638. A mark made late by δt finds the ball further on by its speed times δt, and the speed at time n is 2kn by the derivative of k n² ({{ref:sec:derivative}}); the second-order part, k δt², is at most 33 × 0.05² ≈ 0.08 punto and is left out. So a timing error adds 2kn × 0.1/√12 punti of σ at time n, combined with the least count's by the rule of the footnote. The scale k is taken as the last reading over 64, 2104/64 = 32.9 punti per unit squared; it sets only the size of σ. This model gives {{eval:number(ch02.model_sigmas("beat")[0], 3)}} punti at the first time and {{eval:number(ch02.model_sigmas("beat")[7], 3)}} at the eighth. Its relative σ falls as 1/n, since a fixed error of timing matters less to a long descent. "Never exceeded" bounds the largest deviation, so this σ is an upper value.

The third model is the table's own scatter. Read about the fitted law, the eight distances scatter by {{eval:number(100 * ch02.measured_107v("33")[0].sigma.value / ch02.measured_107v("33")[0].value.value, 2)}} % of each distance, and that spread can serve as σ. The model takes the errors independent and each the same fraction of its distance; the fraction is the root of the mean square of the eight relative separations (dₙ − k n²)/(k n²), with 8 − 1 in the divisor for the one constant fitted, the n − 1 of {{ref:sec:1/measured}}. But a σ read from the scatter about a law is fitted to the readings it is meant to judge: the law agrees with the readings by construction, and a separation measured by it tests nothing about the law. It can test a rival, and it can test the drift described below, about a more general line.

To compare a model with the readings, the constant k must first be found from them. Weigh each reading by 1/σₙ² and choose k to make the sum S(k) = Σ (dₙ − k n²)²/σₙ² least. Multiplied out, S(k) = A k² − 2B k + C with A = Σ n⁴/σₙ², B = Σ dₙ n²/σₙ² and C = Σ dₙ²/σₙ², and completing the square gives S(k) = A (k − B/A)² + C − B²/A. The first term is never negative and is zero only at k = B/A, so

k = Σ dₙ n²/σₙ² ÷ Σ n⁴/σₙ²,  {#eq:weighted-k}

the *weighted least-squares* value. A reading with a small σ counts for more. One number has then been taken from eight readings, and the separations from k n² run a little smaller than the errors themselves, the n − 1 of {{ref:sec:1/measured}} in another form.

Separations from k n² test the curve reading by reading. The sharp question is whether d/n² is the same number at every time, as the law says. A power other than 2 in place of the square, or any law that is not the squares, makes qₙ = dₙ/n² drift with n. Fit to the eight values of q a straight line q = k + s (n − n̄), with weights wₙ = 1/σ(qₙ)², σ(qₙ) = σₙ/n², and n̄ = Σ wₙ n/Σ wₙ, the weighted mean time. For a fixed slope s, the best k is the weighted mean q̄ = Σ wₙ qₙ/Σ wₙ by the completing of the square just made, since Σ wₙ (n − n̄) = 0. What remains, Σ wₙ [(qₙ − q̄) − s (n − n̄)]², is again a quadratic in s, least at

s = Σ wₙ (n − n̄)(qₙ − q̄) ÷ Σ wₙ (n − n̄)².  {#eq:drift}

The slope is a sum Σ cₙ qₙ with cₙ = wₙ (n − n̄)/Σ wⱼ (j − n̄)², the part in q̄ dropping out because Σ wₙ (n − n̄) = 0. By the rule of the footnote its variance is Σ cₙ² σ(qₙ)² = Σ wₙ (n − n̄)²/[Σ wₙ (n − n̄)²]², so σₛ = 1/√(Σ wₙ (n − n̄)²). The law of squares predicts s = 0, and the decision rule compares s with zero in units of σₛ. Under the third model the line is drawn with equal weights, since the scatter is the same fraction of every distance, and σₛ comes from the scatter of q about the line itself, with 8 − 2 = 6 in the divisor for the two constants fitted; that σ is not fitted to the law of squares, which is the line's special case s = 0, and so it can judge it.

::: example folio-judged The folio judged under three models
The task is to judge the law of squares, and the rival of uniform speed d = c n, against the eight readings under each model, with the first distance read as 33 and as 32.

The strategy is equation {{num:eq:weighted-k}} for k (and its like, Σ dₙ n/σₙ² ÷ Σ n²/σₙ², for c), the separation zₙ = (dₙ − k n²)/σₙ of each reading, and equation {{num:eq:drift}} for the drift. The first distance is read as 33 unless stated.

| Model | σ₁, σ₈, punti | k | Largest separation from k n² | Least separation from c n | Drift s/σₛ, first read 33; 32 |
|---|---|---|---|---|---|
| Least count | {{eval:number(ch02.model_test("least count")["sigma"][0], 2)}}, {{eval:number(ch02.model_test("least count")["sigma"][7], 3)}} | {{eval:number(ch02.model_test("least count")["k"], 5)}} | {{eval:number(ch02.model_test("least count")["zmax"], 3)}}σ | {{eval:number(ch02.model_test("least count")["zu_min"], 3)}}σ | {{eval:number(ch02.drift_test("least count")[3], 2)}}; {{eval:number(ch02.drift_test("least count", "32")[3], 2)}} |
| A tenth of a beat | {{eval:number(ch02.model_test("beat")["sigma"][0], 3)}}, {{eval:number(ch02.model_test("beat")["sigma"][7], 3)}} | {{eval:number(ch02.model_test("beat")["k"], 5)}} | {{eval:number(ch02.model_test("beat")["zmax"], 2)}}σ | {{eval:number(ch02.model_test("beat")["zu_min"], 2)}}σ | {{eval:number(ch02.drift_test("beat")[3], 2)}}; {{eval:number(ch02.drift_test("beat", "32")[3], 2)}} |
| The scatter | {{eval:number(ch02.measured_107v("33")[0].sigma.value, 2)}}, {{eval:number(ch02.measured_107v("33")[7].sigma.value, 3)}} | {{eval:number(ch02.fit_107v("33"), 5)}} | none: fitted | {{eval:number(min(r[7] for r in ch02.verdicts_107v("33")), 2)}}σ | {{eval:number(ch02.drift_test("scatter")[3], 2)}}; {{eval:number(ch02.drift_test("scatter", "32")[3], 2)}} |

Under the least count, {{eval:sum(1 for z in ch02.model_test("least count")["z"] if 3 < abs(z) <= 5)}} of the eight readings stand between 3σ and 5σ from k n², in tension, and none beyond 5σ. Either the law fails there or the model is too narrow. {{ref:ex:folio-speeds}} has already shown the record scattering beyond its least count in a comparison that assumes no law, so the model is the suspect: it leaves out the timing. Its drift, {{eval:number(100 * ch02.drift_test("least count")[4], 2)}} % of k over the record, is {{eval:number(abs(ch02.drift_test("least count")[3]), 2)}}σ from zero: it agrees. A wider σ of the same shape would only shrink that separation; the two wider models change the weights as well, and the drift agrees under each of them too (the table), so this verdict does not rest on the choice of model.

Under a tenth of a beat, every reading lies within {{eval:number(ch02.model_test("beat")["zmax"], 2)}}σ of k n²: they agree, and by so wide a margin that the model's σ is plainly an upper value, as "never exceeded" said it would be. Uniform speed, fitted the same way, misses every reading by at least {{eval:number(ch02.model_test("beat")["zu_min"], 2)}}σ: it disagrees. The separation goes inversely as the σ of the timing, which carries nearly all of the σ, and two assumptions fix that σ. If the folio's unit was not one pulse-beat but u pulse-beats, the σ of timing in units scales by 1/u, and the least separation stays beyond 5σ while u exceeds 5/{{eval:number(ch02.model_test("beat")["zu_min"], 2)}}, about 0.6. And the rectangular σ, w/√12, is the σ of an error spread evenly over its width; an error confined to the same width w has at most the σ w/2, all of it at the two ends, √3 times larger, which brings the least separation to {{eval:number(ch02.model_test("beat")["zu_min"] / math.sqrt(3), 2)}}σ, just inside tension. The verdict under this model is therefore a disagreement on its two stated assumptions; the scatter's verdict below, which assumes neither, is the firmer.

Under the scatter, the law of squares cannot be judged by its separations. Uniform speed, a rival, can: a σ fitted to the squares is, if anything, too wide for it. It misses every reading by {{eval:number(min(r[7] for r in ch02.verdicts_107v("33")), 2)}}σ or more, and the drift agrees with zero for either reading of the first distance. The second reading of the first distance, 32 for 33, changes no verdict in the table.

What this signifies is that the folio's verdict rests on the model and survives the change of model. Under every stated σ the drift of d/n² agrees with zero, and under every stated σ uniform speed disagrees. The verdicts are statistical in the sense of {{ref:sec:1/verdict}}, and they rest on Drake's reading of the sheet as the record of an experiment with a rule of 60 punti and equal times.
:::

::: figure folio
{{svg:ch02.folio_107v}}
The distances on folio 107v grow as the square of the time, and a uniform speed misses them. Left: the eight distances (dots), the law of squares {{eval:number(ch02.fit_107v("33"), 4)}} n² punti fitted to them (the solid curve), and the uniform speed {{eval:number(ch02.fit_107v("33", 1), 3)}} n punti fitted the same way (the dashed line). Right: each distance less the law of squares, in punti, with a bar of ± σ, the scatter of the table about the law, {{eval:number(100 * ch02.measured_107v("33")[0].sigma.value / ch02.measured_107v("33")[0].value.value, 2)}} % of each distance; the rings are the same residuals with the first distance read as 32, for which the fit gives {{eval:number(ch02.fit_107v("32"), 4)}} n².
:::

::: figure folio-models
{{svg:ch02.folio_models}}
The same eight residuals from the law of squares under each model of the folio's errors, each with the bar of ± σ that the model gives. Left, the least count: the bars are under 2 punti, and three residuals stand beyond 3σ. Middle, a tenth of a beat: the bars grow with the time and hold every residual well inside one σ. Right, the table's own scatter: the bars are fitted to the residuals and judge nothing about the law.
:::

::: sim
`ch02.model_sigmas`, `ch02.model_test` and `ch02.drift_test` in `tools/book_figures/ch02.py` form the three models' σ, the weighted fits of equations {{num:eq:weighted-k}} and {{num:eq:drift}} and the separations of {{ref:ex:folio-judged}}; the third model's σ is `simulation.data.scatter_estimated`, which labels a σ read from a table's scatter as such (A0.40), and its verdicts are `simulation.data.compare`.
:::

## Why a rolling ball keeps the law {#sec:plane}

The folio records a ball rolling down a plane, and the law concerns a body falling freely. Galileo's{{index:Galilei, Galileo!inclined plane experiment}} account of 1638 ({{ref:sec:folio}}, {{ref:fig:apparatus}}) ends on the claim that joins them: with such trials "repeated a full hundred times", "we always found that the spaces traversed were to each other as the squares of the times, and this was true for all inclinations of the plane".[@galileo1914twonew, 178–179]

Why should a plane keep the law of free fall? Picture the ball at any point of a straight plane. The plane looks the same there as at every other point: the same slope, the same surface, the same pull of the Earth, which over the plane's 60 punti of rise changes by less than 2 g h/R ({{ref:sec:pull}}), a few parts in 10⁸. The ball itself differs from point to point only in its speed, and if the acceleration does not depend on the speed, as it does not when no air and no rubbing resist the motion in proportion to the speed, nothing in the situation singles out one point or one moment: whatever acceleration the ball has along the plane, it has the same at every point and every moment. A constant acceleration from rest gives the law of squares by {{ref:sec:mean-speed}}. The plane changes the constant and leaves the power of the time at 2.

The value of the constant needs more. The pull on the ball points straight down, and only its part along the plane drives the ball along it ({{ref:fig:plane-forces}}). The plane makes a right triangle with the level, its length the long side, its rise the side opposite the angle θ at the foot and its run along the level the side beside it. Write sin θ, the *sine* of the angle, for the rise over the length, and cos θ, its *cosine*, for the run over the length. Now split the pull g into two parts at right angles, one along the plane and one square to it, so that g is the long side of a right triangle whose two short sides are the parts (the dashed triangle of the figure). This triangle has the plane's angles: g is upright and the part square to the plane is square to the plane's length, so the angle between them is the angle between the upright and the plane's square, which is θ. Triangles with the same angles have their sides in the same ratios, so the part along the plane is g × rise/length = g sin θ, and the part into it is g × run/length = g cos θ. That an acceleration may be split so, each part acting along its own direction as if the other were absent, is taken here as an assumption; it is the vector resolution that {{ref:ch:3}} defines and tests. The part into the plane, g cos θ, is met by the plane's push and moves the ball nowhere. A body that slides without friction down a fixed plane therefore accelerates at g sin θ, on four assumptions: the plane does not move, nothing rubs, the pull is the same over the plane, and the pull splits as just said.

::: figure plane-forces
{{svg:ch02.plane_forces}}
The pull on a ball resting on an inclined plane, split into the part along the plane and the part into it. The plane is drawn at 25° for legibility; Drake's plane rises 60 punti in 2100, about 1.6° (he gives 1.7°). The long arrow is the pull g; the arrow down the slope is its part g sin θ along the plane, which drives the ball; the arrow into the plane is g cos θ, which the plane's push meets. The dashed lines close the right triangle of which g is the long side.
:::

A ball that rolls has less. Part of the plane's pull goes into setting the ball spinning, and a solid ball of uniform density that rolls without slipping on its equator keeps 5/7 of g sin θ. In a groove it rolls on two edges, on a circle of radius ρ smaller than its own radius r, spins faster for the same speed, and keeps less: the fraction 1/(1 + (2/5) r²/ρ²), with ρ² = r² − (w/2)² for a groove of width w. A groove as wide as the ball's radius leaves {{eval:number(ch02.groove_factor(1.0), 3)}}, 15/23, of g sin θ. These fractions are derived in {{ref:ch:12}}, from the moment of inertia of {{ref:ch:10}}; nothing here rests on their values, only on their being constant, which the argument from the sameness of the plane already gives. Rolling without slipping assumes that the ball's point of contact does not slide, so that the friction there does no work; it fails on a plane steep enough to make the ball skid.

Drake's{{index:Drake, Stillman}} reconstruction can be checked against these numbers, though not tested by them. A rise of 60 punti in 2100 gives sin θ = {{eval:number(ch02.plane_numbers()[0], 4)}}, and a solid ball rolling on its equator accelerates at 5/7 × g × {{eval:number(ch02.plane_numbers()[0], 4)}} = {{eval:number(ch02.plane_numbers()[1], 4)}} m/s². The folio's k = {{eval:number(ch02.plane_numbers()[2], 4)}} punti per unit squared is ½ a in those units, so the unit of time would be √(2k × punto/a): {{eval:number(ch02.plane_numbers()[3][1], 3)}} s for a punto of 0.94 mm and {{eval:number(ch02.plane_numbers()[3][0], 3)}} s for 29/30 mm, beside the beat of 0.55 s that Drake proposed.[@drake1990pioneer, 10] The folio gives neither the tilt nor the beat, and the ball in a groove keeps less than 5/7, so the agreement shows that the reconstruction hangs together and no more.

Thomas Settle{{index:Settle, Thomas B.}} rebuilt the apparatus of 1638 in 1961.[@settle1961experiment] The plane is Galileo's experiment. A more famous story has him drop balls of different weights from the Leaning Tower of Pisa before the assembled faculty. It rests on a single account, written by his last pupil, Vincenzo Viviani{{index:Viviani, Vincenzo}}, in 1654, a dozen years after Galileo's death, and Galileo's own writings do not mention it; historians differ on whether it took place, and if so in what form.[@viviani1717racconto; @segre1989viviani; @cooper1935tower, 14] A drop from a height is attested earlier and elsewhere. Simon Stevin{{index:Stevin, Simon}} wrote in 1605 that he and Jan Cornets de Groot{{index:Groot, Jan Cornets de}} had once let two lead balls, one ten times heavier than the other, fall together thirty feet onto a board, and that the two sounds seemed one.[@stevin1605hypomnemata, 151–152] The report is often dated 1586, the year of his *Beghinselen der Weeghconst*; the passage is in the *Anhang* printed with his collected mathematical writings of 1605, and the date of the drop itself he does not give.[@cooper1935tower, 20] That bodies of different weight fall alike is taken in this chapter as the record shows it; why nature obeys it is the question of {{ref:ch:4}}.

::: sim
A body without a mass is given its acceleration directly, the same for every body (A0.14), and a body with a mass falls under the planet's pull, which gives each the same acceleration by A5.27; {{ref:ch:4}} tells the experiments that support the equality. `ch02.plane_numbers` and `ch02.groove_factor` in `tools/book_figures/ch02.py` give the plane's numbers; the rolling ball itself is the scene of {{ref:ch:12}}.
:::

## The pull at the ground {#sec:pull}

The folio's constant belongs to one plane. A body falling freely near the ground has its own, the acceleration g of the law, and the question of its value turns at once into a question of where the body is. Near the Earth a body is pulled toward the Earth's centre, and the chapter on universal gravitation shows that the pull falls off as the inverse square of the distance r from the centre, g(r) = G M/r², with G M the product of the constant of gravitation and the Earth's mass. At the Earth's mean radius R it is, from the measured G M and R,[^mean-radius]

g_R = G M/R²,  {#eq:surface-pull}

which comes to {{eval:ch01.written(ch02.G_R, ".7g")}}, the pull of a sphere that does not turn, at no particular place on the Earth.

[^mean-radius]: G M is the figure of the IERS Conventions (2010), Table 1.1, in the form for clocks on the Earth's surface.[@petit2010iers] R = 6 371 008.8 m stands for a flattened Earth by a sphere: it is (2a + b)/3, the mean of the three semi-axes of the reference ellipsoid GRS80, whose equatorial semi-axis a is 6 378 137 m and polar semi-axis b 6 356 752.3 m. It belongs to a model, nothing measured it, and it carries no σ: the range of $g_R$ is that of G M, and $g_R$ is the pull of the model.

A ball at a height h above the ground feels $g_R$ (R/(R + h))², which is less. The bound on the difference takes one line: for x ≥ 0, (1 + x)²(1 − 2x) = 1 − 3x² − 2x³ ≤ 1, so 1/(1 + x)² ≥ 1 − 2x, and with x = h/R

g_R (1 − 2h/R) ≤ g(R + h) ≤ g_R.  {#eq:pull-bound}

Over a drop from 20 m the pull changes by at most 2 $g_R$ h/R = {{eval:ch01.written(ch02.g_model_error(), "g")}}, six parts in a million of itself. A constant acceleration is the limit of the real pull as the height of the fall becomes small beside the radius of the planet, and equation {{num:eq:pull-bound}} is the error of taking the limit ({{ref:fig:pull-height}}). The falls that follow are taken at the constant $g_R$, with that error carried beside every result that rests on it.

::: figure pull-height
{{svg:ch02.pull_with_height}}
The pull falls off with height, and a uniform field is its limit near the ground. The solid curve is $g_R$ (R/(R + h))² from the ground to 2000 km; the dashed line is the lower bound $g_R$ (1 − 2h/R) of equation {{num:eq:pull-bound}}, and the dotted line the uniform field $g_R$, the upper bound. Over the first kilometre the three cannot be told apart at this scale: the gap between the bounds is 2 $g_R$ h/R, about 3 mm/s² per kilometre.
:::

The pull at a real place is measured, and there are two ways to do it. The first times a fall: by the law of squares, g = 2h/t² for a body dropped from rest through the height h. A drop of 1 m takes 0.45 s, and an error of 0.01 s in that time is an error of 2 × 0.01/0.45, about 4 %, in g, since g goes as 1/t² and a small relative change in t is doubled in t². The record of 1710 gave g only to about 6 % for this reason ({{ref:sec:mean-speed}}). The second way times a motion that repeats. A pendulum swings back and forth with a period T that does not depend, for small swings, on how far it swings, and a pendulum of length L has

T = 2π √(L/g),  {#eq:pendulum-period}

which {{ref:ch:13}} derives. The period can be found to great precision by counting many swings and dividing, and the error of the count is spread over all of them. A *seconds pendulum* beats once a second, so that its full period is 2 s, and for it g = 4π² L/T² = π² L. The difficulty moves to the length. A real pendulum is a bar or a bob of some size, and its L is the length of an ideal pendulum with all its mass at one point, which no ruler sees. Henry Kater's{{index:Kater, Henry}} reversible pendulum of 1817 removes it: a bar is hung in turn from two knife edges facing each other ({{ref:fig:kater}}), and a weight is moved until the periods about the two are equal; then the distance between the edges is L, a theorem of Huygens that {{ref:ch:13}} proves. Kater swung his in a room in Portland Place, London, and found the length of the seconds pendulum, reduced to a vacuum and to the level of the sea, to be 39.13860 inches by Shuckburgh's scale, the mean of twelve sets of experiments.[@kater1818pendulum]

::: figure kater
{{svg:ch02.kater_pendulum}}
Kater's reversible pendulum and the lengths he measured with it. Left, drawn without a scale: a bar with a knife edge near each end, the two edges facing each other a distance L apart, a heavy weight at the lower end and a weight, in blue, that slides along the bar; it is moved until the periods T₁ about edge 1 and T₂ about edge 2 are equal, and then L is the length of the seconds pendulum. Right: the twelve experiments A to M, each a blue dot, as the length in vacuo less 39.138 inches in units of 10⁻⁵ inch; the blue line is their mean, 39.13829 inches, and the pale band its standard uncertainty, {{eval:number(ch02.kater_runs()[2], 2)}} inches. The three pink marks are the mean reduced to the level of the sea, 39.13860 inches by Shuckburgh's scale, 39.13842 by Bird's and 39.13717 by Roy's; the three scales differ by far more than the runs scatter.
:::

::: example kater-g The pull at London from Kater's pendulum
The task is to find g at London from Kater's seconds pendulum, with its standard uncertainty, and to compare it with $g_R$.

The strategy is to turn the length into metres, apply g = π² L, and carry the scatter of the twelve runs and the doubt about the scale separately. The inch is exactly 0.0254 m, so L = 39.13860 × 0.0254 m = {{eval:number(ch02.kater_example()[1], 8)}} m, taking Shuckburgh's inch for the modern one. Then g = π² × {{eval:number(ch02.kater_example()[1], 8)}} m/s² = {{eval:number(ch02.kater_example()[2], 7)}} m/s². The twelve runs scatter about their mean with a standard uncertainty of the mean ({{ref:sec:1/measured}}, the runs taken as independent) that gives {{eval:number(ch02.kater_example()[3], 2)}} m/s² in g, since g is π² times L and σ scales with it. The scales of the day differ among themselves: Roy's scale gives 39.13717 in for the same length, {{eval:number((39.13860 - 39.13717) / 39.13860, 2)}} of it less, and that difference, carried into g, is {{eval:number(ch02.kater_example()[2] * (39.13860 - 39.13717) / 39.13860, 2)}} m/s², about thirty times the scatter. The scatter of the runs does not hold it, since every run was measured against the same scale. No σ of Shuckburgh's scale is recorded; taking the difference from Roy's as an estimate of the scale's standard uncertainty, a labelled estimate, the scale gives σ ≈ {{eval:number(ch02.kater_example()[2] * (39.13860 - 39.13717) / 39.13860, 2)}} m/s², and the scatter adds nearly nothing to it.

So g at London is {{eval:number(ch02.kater_example()[2], 5)}} m/s² with σ ≈ {{eval:number(ch02.kater_example()[2] * (39.13860 - 39.13717) / 39.13860, 1)}} m/s², about four parts in 10⁵. It lies {{eval:number(ch02.G_R.value - ch02.kater_example()[2], 2)}} m/s² below $g_R$, many times either uncertainty.

What this signifies is that the pull at a place is not the pull at the mean radius. The Earth turns, so a body on its surface needs part of the pull to be carried round in a circle, and the Earth is flattened at its poles, so that a place's distance from the centre depends on its latitude; the chapter on universal gravitation and {{ref:ch:10}} take both up. The 9.80665 m/s² of {{ref:ch:1}} is a third figure, a value fixed by convention for the standard acceleration of gravity and measured nowhere. The falls of this chapter and its problems are taken under $g_R$: they are the falls of no particular place. A fall at London goes at Kater's g, {{eval:number(ch02.G_R.value - ch02.kater_example()[2], 2)}} m/s² less, which shortens every distance fallen in a given time by {{eval:number((ch02.G_R.value - ch02.kater_example()[2]) / ch02.G_R.value * 1e4, 1)}} parts in 10⁴ and lengthens every time of fall through a given height by half as much, since t goes as 1/√g.
:::

::: sim
`simulation.uniform_field.surface_pull("earth")` is equation {{num:eq:surface-pull}} from the planet record, G M = {{eval:ch01.written(ch02.earth_gm(), ".10g")}} (TT-compatible, IERS Conventions 2010) and R = 6 371 008.8 m (A5.27); `uniform_field_model_error` is the bound 2 $g_R$ h/R, carried as the model error of a uniform field (owner's item 72). Kater's twelve runs are the record `KATER` in `simulation/datasets/seconds_pendulum.py`, read by `ch02.kater_pull`. [Ball dropped from 20 m](preset:BALL_DROP) lets a ball fall under the planet's pull with `scene.set_planet("earth")`; the run reports the turning of the Earth, left out of the scene, as at most 0.034 m/s².
:::

## The motion in closed form, and the moment of arrival {#sec:calculator}

Equation {{num:eq:position}} answers two kinds of question about a body under a constant acceleration: where it is at a given time, and when it reaches a given place. The first is arithmetic. The second asks for the time t at which x₀ + v₀ t + ½ a t² equals a given x, which is the quadratic

p t² + q t + r = 0,  p = ½ a,  q = v₀,  r = x₀ − x.  {#eq:quadratic}

The school formula for its roots comes from completing the square. With p ≠ 0, divide by p and add q²/(4p²) to both sides: t² + (q/p) t + q²/(4p²) = q²/(4p²) − r/p, which is (t + q/(2p))² = (q² − 4pr)/(4p²). When D = q² − 4pr is negative the left side, a square, cannot equal it, and the body never reaches x; otherwise t + q/(2p) = ±√D/(2p), and

t = (−q ± √D)/(2p).  {#eq:school-roots}

Multiplying the two roots, (−q + √D)(−q − √D)/(4p²) = (q² − D)/(4p²) = 4pr/(4p²) = r/p: the product of the roots is r/p.

You might expect the formula to be as good as the arithmetic it is done in. It is not, whenever 4pr is small beside q². Then √D is close to |q|, and one of the two roots is the difference of two nearly equal numbers, in which the leading digits cancel and only the rounding of each survives, as {{ref:sec:1/verdict}} found for 1.000000000000001 − 1. The cure avoids the subtraction. Form

k = −½ (q + sign(q) √D),  {#eq:stable-roots}

a sum of two numbers of the same sign, in which nothing cancels, and take the roots as k/p and r/k. The first is a root of equation {{num:eq:school-roots}}, the one whose two terms have the same sign; the second follows from it because the product of the roots is r/p. A body resting at a place for all time has no moment of arriving there; an acceleration whose range holds zero leaves the quadratic unable to tell a parabola from a line, and the question is refused.

::: example thrown-root A ball thrown up, 1 μm above the hand
The task is to find when a ball thrown straight up at 20 m/s under the Earth's pull is 1 μm above the hand, by the school formula in binary64 and by equation {{num:eq:stable-roots}} with ranges.

The strategy is to set the quadratic, compute both ways, and compare with the root worked to sixty digits. Upward is positive, so p = −½ $g_R$, q = 20 m/s and r = −10⁻⁶ m, and 4pr = 2 $g_R$ × 10⁻⁶ ≈ 2 × 10⁻⁵ m²/s² is tiny beside q² = 400 m²/s². The ball is at the level twice ({{ref:fig:roots}}): on the way up after about 50 nanoseconds, and on the way down after {{eval:number(ch02.thrown_root()[2][1].value, 5)}} s. The school formula in binary64 gives the first moment as {{eval:number(ch02.thrown_root()[0], 12)}} s. Worked to sixty digits, the moment is {{eval:number(float(ch02.thrown_root()[1]), 12)}} s: the school formula is wrong in its ninth figure, having lost some eight of its sixteen digits to the cancellation. Equation {{num:eq:stable-roots}}, computed with ranges, gives {{eval:ch01.written(ch02.thrown_root()[2][0])}}, and its range holds the sixty-digit value.

What this signifies is that the formula and the computation are different things: an exact formula, done in finite arithmetic, can lose most of its digits, and the loss is seen only by doing the arithmetic with ranges or to more digits. For a ball dropped from 20 m the same stable formula gives the landing at {{eval:number(ch02.landing("0.001")[4], 10)}} s.
:::

::: figure roots
{{svg:ch02.roots}}
The ball thrown up at 20 m/s is 1 μm above the hand at two moments. The solid curve is its height, 20 t − ½ $g_R$ t²; the dashed line is the level, indistinguishable from the hand at this scale; the dots mark the two roots, the first some 50 ns after the throw and the second as the ball comes down.
:::

The closed form evaluated with ranges is called here the *calculator*: it says where a body under a constant acceleration is, and when it arrives, from the formulas, and it is the reference every step of a simulation is checked against.

::: sim
`closed_form.position_at`, `velocity_at` and `times_at_position` in `physics/kinematics/line_closed_form.py` are equations {{num:eq:position}} and {{num:eq:stable-roots}} with ranges (A0.18); a body resting at a place has no moment of arrival (A0.19), and an acceleration whose range holds zero is refused (A0.11). The calculator moves no body. Under the planet's pull the scene's calculator follows each body at its constant pull, its error bounded by the pull's variation (A5.28). `ch02.thrown_root` works {{ref:ex:thrown-root}}.
:::

## Forward Euler and the error it declares {#sec:euler}

A simulation must follow motions whose acceleration changes as the body moves, for which no closed form is known. It builds the motion from the rates, a step at a time. The simplest rule is *forward Euler*{{index:Euler, Leonhard!forward Euler method}}{{index:forward Euler}}: over a step of length dt, move the body at the velocity it has at the start of the step, then change the velocity at the acceleration it has:

x ← x + v dt,  v ← v + a dt.  {#eq:euler}

The rule is the left sum of {{ref:sec:area}} made into a computation, and under a constant acceleration its result can be found exactly. After k steps the velocity is v₀ + k a dt, which is the true velocity at k dt: the velocity update adds the true change a dt at each step. The place after n steps, at t = n dt, is x₀ plus the sum of the velocities at the starts of the steps times dt,

x_n = x₀ + Σ_{k=0}^{n−1} (v₀ + a k dt) dt,

which is x₀ + v₀ n dt + a dt² (0 + 1 + … + (n − 1)). The sum 0 + 1 + … + (n − 1) is (n − 1)n/2 ({{ref:sec:1/measured}}), so a dt² (n − 1)n/2 = ½ a (n dt)² − ½ a (n dt) dt, and with n dt = t

x_n = x₀ + v₀ t + ½ a t² − ½ a t dt.  {#eq:euler-lag}

The position misses by ½ a t dt: Euler trails a body that speeds up and leads one that slows down, by an amount in proportion to dt. Over one step the true motion moves the body v dt + ½ a dt² and Euler v dt, so each step leaves out

½ a dt²  {#eq:truncation}

of position, and the n steps leave out n × ½ a dt² = ½ a t dt, the lag of equation {{num:eq:euler-lag}}.

::: example euler-hand Three steps of Euler by hand
The task is to step a ball dropped from 20 m under the Earth's pull by forward Euler at dt = 0.25 s for three steps, and to compare each place with the calculator's.

The strategy is equation {{num:eq:euler}} with a = −$g_R$, upward positive, starting from x = 20 m and v = 0. The first step moves the ball at its starting velocity, zero, so x stays at 20 m, and v becomes −$g_R$ × 0.25 s = {{eval:number(ch02.euler_hand()[1][3], 5)}} m/s. The second moves it at that velocity for 0.25 s, to {{eval:number(ch02.euler_hand()[2][2], 6)}} m, and so on:

| Step | t, s | Euler's x, m | Euler's v, m/s | Calculator's x, m | Euler less calculator, m |
|---|---|---|---|---|---|
| 1 | 0.25 | {{eval:number(ch02.euler_hand()[1][2], 6)}} | {{eval:number(ch02.euler_hand()[1][3], 5)}} | {{eval:number(ch02.euler_hand()[1][4], 6)}} | {{eval:number(ch02.euler_hand()[1][5], 4)}} |
| 2 | 0.5 | {{eval:number(ch02.euler_hand()[2][2], 6)}} | {{eval:number(ch02.euler_hand()[2][3], 5)}} | {{eval:number(ch02.euler_hand()[2][4], 6)}} | {{eval:number(ch02.euler_hand()[2][5], 4)}} |
| 3 | 0.75 | {{eval:number(ch02.euler_hand()[3][2], 6)}} | {{eval:number(ch02.euler_hand()[3][3], 5)}} | {{eval:number(ch02.euler_hand()[3][4], 6)}} | {{eval:number(ch02.euler_hand()[3][5], 4)}} |

The last column grows as ½ $g_R$ t dt: at 0.75 s, ½ × {{eval:number(ch02.G_R.value, 6)}} × 0.75 × 0.25 = {{eval:number(0.5 * ch02.G_R.value * 0.75 * 0.25, 4)}} m.

What this signifies is that Euler's error is not random: under a constant acceleration it is the exact lag of equation {{num:eq:euler-lag}}, and each step adds ½ $g_R$ dt² = {{eval:number(0.5 * ch02.G_R.value * 0.0625, 4)}} m to it, the amount of equation {{num:eq:truncation}}.
:::

A range that is to hold the true motion must hold that miss. Each step therefore moves both ends of the position's range outward by ½ |a| dt², the most equation {{num:eq:truncation}} can leave out: the method *declares* its error. After every step the range is checked against the calculator's, and a run whose ranges fail to overlap has broken a bound and stops. {{ref:fig:euler}} shows the declaration at work on a coarse step. Under a constant acceleration the declared bound is attained: the true place lies at the edge of every range.

::: figure euler
{{svg:ch02.euler_steps}}
Forward Euler's heights for a ball dropped from 20 m under the Earth's pull, stepped every 0.25 s, lag the calculator's parabola by a growing amount, and each declared range reaches to the parabola. The dots joined by a dotted staircase are Euler's heights, each with its range as a bar; the solid curve is the calculator. At 2 s Euler gives {{eval:number(ch02._drop("0.25", 9)[8][1], 4)}} ± {{eval:number(ch02._drop("0.25", 9)[8][2], 4)}} m and the calculator {{eval:number(ch02._drop("0.25", 9)[8][3], 3)}} m, at the lower edge of the range: the lag ½ g t dt is the declared radius. The shaded strip lies below the ground, which stops nothing in this run.
:::

::: sim
`Particle1D.step` in `physics/kinematics/line_particle.py` is equation {{num:eq:euler}}, and `widened_by(½ |a| dt²)` declares its error (A0.16); after every step the scene checks each body's range against the calculator's and stops with a `ValidationError` if they fail to overlap (A0.29). The tests remove the declared error from a step and run the dropped ball: the first step fails its check. The ground stops nothing at Tier 0 (A0.31). `ch02.euler_hand` works {{ref:ex:euler-hand}} in plain binary64.
:::

Without the declaration a run would still print numbers, each wrong by up to ½ a t dt and each claiming the precision of its rounding alone, the Patriot's clock again ({{ref:sec:1/patriot}}). The declaration makes a simulated number a statement about the motion.

## Halving the step, and the landing's window {#sec:halving}

Equation {{num:eq:euler-lag}} says that the error at a fixed time is in proportion to dt: halve the step and the error halves. A method whose error at a fixed time shrinks as the first power of the step is of the *first order*.

The proportion gives a way to remove the error without knowing the answer. Write X for the true place at the time t and x(dt) for Euler's. Under a constant acceleration x(dt) = X − C dt exactly, with C = ½ a t; then x(dt/2) = X − C dt/2, and twice the second less the first is

X = 2 x(dt/2) − x(dt),  {#eq:richardson}

which is called Richardson's extrapolation. Under a smooth acceleration that changes, the error at a fixed time is C dt plus a part that shrinks as dt², a result this chapter states and does not prove or use, and equation {{num:eq:richardson}} removes the first and leaves the second. It then gives an estimate of the true place, and the declared range remains the bound that holds.

::: example car-steps The car from rest at seven steps
The task is to step a car from rest at 2 m/s² to 10 s at seven step sizes, to compare each error with ½ a t dt, and to extrapolate.

The strategy is equation {{num:eq:euler}} with x₀ = v₀ = 0, against the calculator's 100 m. The predicted error is ½ × 2 × 10 × dt = 10 dt metres. The runs fall short by {{eval:number(-ch02.car_errors()[0][1], 3)}} m at dt = 0.1 s, {{eval:number(-ch02.car_errors()[3][1], 3)}} m at 0.01 s and {{eval:number(-ch02.car_errors()[6][1], 3)}} m at 0.001 s, ten times dt at each, and the declared radius equals the error at every step size ({{ref:fig:first-order}}). At 0.1 s Euler gives {{eval:number(ch02.richardson_car()[0], 15)}} m and at 0.05 s {{eval:number(ch02.richardson_car()[1], 15)}} m; equation {{num:eq:richardson}} gives {{eval:number(ch02.richardson_car()[2], 16)}} m.

What this signifies is that a first-order error is known in its form before the run, so two runs fix it. The extrapolation misses 100 m only by the rounding of the runs' additions in binary64, {{eval:number(100 - ch02.richardson_car()[2], 2)}} m.
:::

::: figure first-order
{{svg:ch02.first_order}}
Forward Euler's error at a fixed time is in proportion to the step size, a line of slope one on logarithmic scales. The dots are the car from rest under 2 m/s², stepped to 10 s at dt = 0.1, 0.05, 0.02, 0.01, 0.005, 0.002 and 0.001 s, each labelled with its error for every third step size; the rings around the dots are the declared radii, equal to the size of the error at every step size; the dashed line is ½ a t dt = 10 dt m.
:::

::: sim
[Car accelerating from rest](preset:CAR_FROM_REST) runs the car at 0.001 s; [Euler's error, step by step](preset:EULER_ERROR_GROWS) draws the error step by step in the sandbox. `ch02.car_errors` in `tools/book_figures/ch02.py` steps the car with `Particle1D` at each step size, and `ch02.richardson_car` extrapolates.
:::

A step also limits how precisely an event can be timed. A ball dropped from a height h lands when its height reaches zero, and a computation that steps can notice that only at the end of a step. By equation {{num:eq:euler-lag}} with v₀ = 0 and a = −g, Euler's height is h − ½ g t² + ½ g t dt = h − ½ g t (t − dt). It reaches zero where t² − t dt − 2h/g = 0, a quadratic whose positive root, by equation {{num:eq:school-roots}}, is

t* = (dt + √(dt² + 8h/g))/2 ≈ √(2h/g) + dt/2,  {#eq:late}

the approximation holding when dt² is small beside 8h/g. The landing is noticed at the end of the step that contains t*, between half a step and one and a half steps after the true moment. A run can claim no finer timing, and it can prove a window for the event. The window opens at the last step at which the ball's range lay wholly above the ground and closes at the first at which it lay wholly below; the motion is continuous, so the ball crossed the ground in between. The event is *validated* when the window holds the calculator's moment.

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

## Problems

::: problem p-fifth-second derivation
(★) Prove from the law of squares that a body falling from rest covers, in its n-th second, 2n − 1 times what it covers in its first. How far does it fall in its fifth second under $g_R$, the air left out?
::: shows
By equation {{num:eq:odd}} with τ = 1 s, the n-th second holds ½ g (2n − 1); the fifth holds 9 × ½ $g_R$ = {{eval:number(ch02.answers()["fifth_second"], 5)}} m.
:::

::: problem p-ten-seconds computational
(★) Add the distances of the first ten seconds of a fall from rest as odd multiples of ½ $g_R$, and check the total against the law of squares.
::: shows
1 + 3 + … + 19 = 100 by equation {{num:eq:odd-sum}}, so the total is 100 × ½ $g_R$ = {{eval:number(ch02.answers()["first_ten"], 5)}} m, which is ½ $g_R$ (10 s)².
:::

::: problem p-staircase conceptual
(★★) Describe a motion from rest that covers 1, 3, 5 and 7 units in four successive seconds and is not uniformly accelerated. Draw its speed against time beside that of a uniform acceleration.
::: shows
A body that moves at 1 unit/s through the first second, 3 units/s through the second, 5 through the third and 7 through the fourth: its speed is a staircase, its distances at the whole seconds are 1, 4, 9 and 16, and between the ticks it moves at a steady speed, so its distance is not ½ a t² at, for example, half a second (½ unit against ¼ unit for the acceleration of 2 units/s² that gives the same squares).
:::

::: problem p-drake-plane computational
(★) A solid ball rolls on its equator from rest down a plane that rises 60 punti in 2100. Taking a punto as 0.94 mm and the pull as $g_R$, find its acceleration along the plane and the time it takes to roll the whole 2100 punti.
::: shows
sin θ = 60/2100, a = (5/7) $g_R$ sin θ = {{eval:number(ch02.answers()["plane_a"], 4)}} m/s²; the plane is 1.974 m long, so t = √(2 × 1.974 m / a) = {{eval:number(ch02.answers()["plane_time"], 4)}} s.
:::

::: problem p-groove derivation
(★★) A ball of radius r rolls in a groove of width w = r, touching both edges. Find the radius ρ of the circle it rolls on and the fraction of g sin θ it keeps, using 1/(1 + (2/5) r²/ρ²).
::: shows
The edges are w/2 = r/2 either side of the ball's lowest point, so ρ² = r² − (r/2)² = (3/4) r² and r²/ρ² = 4/3; the fraction is 1/(1 + 8/15) = 15/23 = {{eval:number(ch02.answers()["groove_w_r"], 4)}}.
:::

::: problem p-beat-sigma computational
(★★) Under the model of a tenth of a beat, find the σ of the folio's first and last distances, and show that the relative σ from the timing alone is 2σₜ/n. Why does uniform speed fail by more under this model at the first and last times than in the middle?
::: shows
{{eval:number(ch02.answers()["beat_sigma1"], 3)}} and {{eval:number(ch02.answers()["beat_sigma8"], 3)}} punti. The timing part is 2kn σₜ and the distance k n², so the ratio is 2σₜ/n. The fitted line c n crosses the parabola near the middle times, so its misses are least there; its least separation is {{eval:number(ch02.answers()["beat_zu_min"], 2)}}σ.
:::

::: problem p-tower computational
(★) How much less is the pull 300 m above the mean radius than at it? Check the answer against the bound 2 $g_R$ h/R.
::: shows
$g_R$ − $g_R$ (R/(R + h))² = {{eval:number(ch02.answers()['tower_drop'], 5)}} m/s², just under the bound {{eval:number(ch02.answers()['tower_bound'], 5)}} m/s², as equation {{num:eq:pull-bound}} requires.
:::

::: problem p-pendulum-length computational
(★) What is the length of a seconds pendulum where g is the standard 9.80665 m/s²? By how much would g be misjudged if that length were read 1 mm too long?
::: shows
L = g/π² = {{eval:number(ch02.answers()["pendulum_L"], 6)}} m; g = π² L, so 1 mm of length is π² × 0.001 = {{eval:number(ch02.answers()["pendulum_dg"], 3)}} m/s² of g.
:::

::: problem p-landing computational
(★★) A ball is thrown straight up at 15 m/s from 1.5 m above the ground. When does it land? Use equation {{num:eq:stable-roots}} and say what the other root means.
::: shows
p = −½ $g_R$, q = 15 m/s, r = 1.5 m; the roots are {{eval:number(ch02.answers()["land"], 5)}} s and a negative time, the moment before the throw at which the same parabola, run backward, would have left the ground.
:::

::: problem p-euler-car computational
(★) Step a car from rest at 2 m/s² by forward Euler with dt = 1 s for three steps. Compare its place with the calculator's and with the lag ½ a t dt.
::: shows
Places 0, 2 and {{eval:number(ch02.answers()["euler_x3"], 3)}} m after one, two and three steps, against 9 m; the lag is ½ × 2 × 3 × 1 = {{eval:number(ch02.answers()["euler_lag3"], 2)}} m.
:::

::: problem p-richardson computational
(★★) Run the drop under $g_R$ for 2 s by forward Euler at dt = 0.1 s and 0.05 s, counting the distance fallen. Extrapolate by equation {{num:eq:richardson}} and compare with ½ $g_R$ t².
::: shows
{{eval:number(ch02.answers()["rich_01"], 8)}} m and {{eval:number(ch02.answers()["rich_005"], 8)}} m; 2 × the second less the first is {{eval:number(ch02.answers()["rich_est"], 10)}} m, against ½ $g_R$ (2 s)² = {{eval:number(ch02.answers()["exact_2s"], 10)}} m.
:::

::: problem p-backward-euler derivation
(★★★) A variant of the rule changes the velocity first and moves the body at the new velocity: v ← v + a dt, x ← x + v dt. Prove that under a constant acceleration it leads the true motion by ½ a t dt, and find its place for the car from rest at 2 m/s² after 10 s at dt = 0.1 s.
::: shows
The velocity during step k is now v₀ + (k + 1) a dt, and the sum over k from 0 to n − 1 gives v₀ t + a dt² n(n + 1)/2 = v₀ t + ½ a t² + ½ a t dt. The car stands at {{eval:number(ch02.answers()["backward_car"], 4)}} m.
:::

::: problem p-late derivation
(★★★) For the drop from 20 m at dt = 0.1 s, find t* from equation {{num:eq:late}} and the moment the landing is noticed, and say how far each lies from √(2h/$g_R$).
::: shows
t* = {{eval:number(ch02.answers()["tstar_01"], 5)}} s, noticed at the end of the step that contains it, {{eval:number(ch02.answers()["notice_01"], 3)}} s; the calculator's moment is {{eval:number(ch02.landing("0.001")[4], 5)}} s, so t* is about half a step late and the noticing about {{eval:number(ch02.answers()["notice_01"] - ch02.landing("0.001")[4], 2)}} s late.
:::

## Further reading

- Galileo Galilei, *Dialogues Concerning Two New Sciences*, translated by Henry Crew and Alfonso de Salvio (Macmillan, 1914), Third Day, pp. 160–180: the definition of uniformly accelerated motion, the refutation of speed in proportion to distance, the mean-speed theorem, the law of squares and the inclined plane.
- The electronic representation of Galileo's manuscript Ms. Gal. 72 (Biblioteca Nazionale Centrale, Florence; Istituto e Museo di Storia della Scienza; Max Planck Institute for the History of Science), folio 107v: the table and the calculations in its margins.
- Stillman Drake, *Galileo at Work: His Scientific Biography* (University of Chicago Press, 1978), pp. 86–91: the reading of folio 107v.
- Thomas B. Settle, "An Experiment in the History of Science", *Science* 133 (1961), 19–23: the inclined plane rebuilt.
- Henry Kater, "An Account of Experiments for Determining the Length of the Pendulum Vibrating Seconds in the Latitude of London", *Philosophical Transactions* 108 (1818), 33–102: the reversible pendulum and its twelve runs.
- MIT 18.03, *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method": the first-order error of forward Euler.
