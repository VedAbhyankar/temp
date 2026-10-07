# Falling

Among Galileo's{{index:Galilei, Galileo!inclined plane experiment}} working papers on motion, bound today as manuscript 72 of the Biblioteca Nazionale Centrale in Florence, is a sheet whose reverse side, folio 107v, carries a small table of three columns. The middle column counts from 1 to 8. The left column holds the squares of those counts, 1, 4, 9 and so on to 64. The right column holds eight distances, in the small unit Galileo called the *punto*: 33 as Drake{{index:Drake, Stillman}} reads the first, 32 as the electronic edition transcribes it, then 130, 298, 526, 824, 1192, 1620 and 2104.[@galileo-ms72, fol. 107v, C01; @drake1975music, 100–101, as quoted by R. Pisano and V. Cioci (2018)] The page states no apparatus, no date and no uncertainty. Drake reads the distances as those covered in equal times by a ball rolling from rest down a gently inclined plane, and the left column as Galileo's own comparison of them with the squares of the times;[@drake1978galileo, 86–91; @naylor1980projectile, 555–557] Renn, Damerow, Rieger and Camerota have read the same table as the heights of a hanging chain, a reading they call incompatible with Drake's.[@vergaracaffarelli2005, 8–9]

The table poses the two questions this chapter answers. The first is what law a falling body obeys, and how well eight numbers written four hundred years ago, without a stated error, can establish it. The second is the question {{ref:ch:1}} left open: how a computer, which can only take steps of finite length, can follow a motion whose speed changes at every instant, and prove how far its steps have strayed. The answer to the first is the law of uniformly accelerated motion; the answer to the second is the engine's first integrator, forward Euler, with its error declared at every step and checked against the law in closed form. The chapter treats the law in the order of its history, from the folio to Galileo's{{index:Galilei, Galileo!inclined plane experiment}} published proof, and the method in the order of its logic, from one step to the limit of infinitely many.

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

The margins of the sheet show how the distances were measured. Several of them are written out as a whole number of sixties and a remainder: 298 as 4 × 60 + 58, 526 as 8 × 60 + 46, 824 as 13 × 60 + 44, and 1189, three punti short of the 1192 in the table, as 19 × 60 + 49.[@galileo-ms72, fol. 107v, C02–C05] This is the arithmetic, Drake{{index:Drake, Stillman}} argues, of someone who laid a rule of 60 punti end to end along the groove and read the remainder off its divisions.[@drake1975music, 101, as quoted in @vergaracaffarelli2005, 2–3] A reading of such a rule is good to about a punto at each end, and the eight distances, read this way, carry an error of a few punti that the page does not state. Another block on the same sheet lists the odd numbers 1, 3, 5, …, 15.[@galileo-ms72, fol. 107v, C08] {{ref:sec:uniform-acceleration}} shows why they belong beside the table.

::: margin
The *punto* is the unit of Galileo's{{index:Galilei, Galileo!inclined plane experiment}} measurements on this and other folios. Drake{{index:Drake, Stillman}} measured a line that folio 166r gives as 180 punti and found it 174 mm long, a punto of 29/30 mm; 180 divisions of Galileo's proportional compass, measured by Thomas Settle{{index:Settle, Thomas B.}}, span 169 mm, about 0.94 mm each, the value Drake used later;[@drake1975music, 101, as quoted in @vergaracaffarelli2005, 2–3; @drake1990pioneer, 10] Vergara Caffarelli{{index:Vergara Caffarelli, Roberto}} argues instead for 2.29 mm, a 240th of a Florentine braccio.[@vergaracaffarelli2005, 7] The analysis in this chapter uses ratios, which need no value for it.
:::

Two features of the table make it a test of a law and more than a record. The times are counted in equal units, so whatever the unit was, the time of the n-th entry is n units. And the comparison Galileo{{index:Galilei, Galileo!inclined plane experiment}} wrote down, distance against the square of the time, is a comparison of ratios: neither the length of a punto nor the length of his unit of time enters it. The fourth column of the table shows the ratios running 1, 3.94, 9.03, 15.94, 24.97, 36.12, 49.09 and 63.76 against the squares 1, 4, 9, 16, 25, 36, 49 and 64.

## The law of squares tested against the folio {#sec:squares-test}

The claim the folio supports is that the distance d covered from rest grows as the square of the time,

d = k n²,  {#eq:squares}

with one constant k for the plane, in punti per unit of time squared. {{ref:ch:1}} set the rule for a measured table printed without an uncertainty: its σ is unknown, and a comparison with it decides nothing until a σ is found (A0.40). Galileo{{index:Galilei, Galileo!inclined plane experiment}} gives no σ for these distances, and the reading of a 60-punti rule gives only a rough idea of one. The engine's last resort is the scatter of the table about a model, which estimates σ and, by that estimate, gives up the right to test the model it was read about. Fitted in logarithms, as the engine reads the scatter of a table, the law of squares gives k = 32.94 punti per unit squared, and the readings scatter about it by 0.61 % of each distance.

That σ cannot test equation {{ref:eq:squares}}. It can test a rival. Before Galileo{{index:Galilei, Galileo!inclined plane experiment}}, and for a time by his own admission, the natural guess was that a falling body moves at a speed that grows with the distance it has fallen.[@galileo1914twonew, 167] {{ref:sec:uniform-acceleration}} shows that guess to be impossible. The plainest rival is uniform speed, d = c n, under which the distances would grow in proportion to the time. Fitted the same way it gives c = 124 punti per unit time, and set against the readings with the σ of the scatter it disagrees at every one, by 9.4σ at the fourth time and by 87σ at the eighth. {{ref:fig:folio}} draws both models through the eight readings.

::: figure folio
{{svg:ch02.folio_107v}}
The distances on folio 107v grow as the square of the time, and a uniform speed misses them by tens of standard uncertainties. Left: the eight distances (blue dots), the law of squares 32.94 n² punti fitted to them (pink), and the uniform speed 124 n punti fitted the same way (dashed). Right: each distance less the law of squares, in punti, with a bar of ± σ, the scatter of the table about the law, 0.61 % of each distance; the amber rings are the same residuals with the first distance read as 32, for which the fit gives 32.81 n².
:::

A sharper question is whether the power of the time is 2, or only close to 2. A fit of d = c n^b in logarithms gives b with its own standard uncertainty from the scatter about the fitted line, and the answer depends on how the first number of the folio is read. Read as 33, as Stillman Drake{{index:Drake, Stillman}} read it, the folio gives

b = 2.0024 ± 0.0034,  {#eq:power}

0.7σ from 2: the folio agrees with the law of squares. Read as 32, as the electronic edition transcribes it, the folio gives b = 2.0141 ± 0.0036, 3.9σ from 2, which the engine's thresholds call a tension. One digit of one reading, a difference of a single punto in the shortest distance, moves the verdict across a threshold, because the first distance is the smallest and a punto is 3 % of it. The lesson concerns the table more than the law. A table without a stated uncertainty answers a sharp question only as well as its least certain reading, and the verdict on the power of the time must be reported with the reading it assumes.

The comparison {{ref:sec:1/measured}} called for is complete: a proven prediction, a measurement with an estimated σ, and a verdict in standard uncertainties, labelled statistical, with the basis of its σ stated. Galileo's{{index:Galilei, Galileo!inclined plane experiment}} own statement of his precision comes in his published account of the experiment, and {{ref:sec:plane}} reads it.

## Equal increments of speed in equal times {#sec:uniform-acceleration}

Galileo{{index:Galilei, Galileo!inclined plane experiment}} published the law in 1638, in the Third Day of his *Two New Sciences*{{index:Galilei, Galileo!Two New Sciences}}{{chronology:galileo1638-discorsi}}, as a definition followed by theorems. The definition reads, in Crew and de Salvio's translation: "A motion is said to be equally or uniformly accelerated when, starting from rest, its momentum (*celeritatis momenta*) receives equal increments in equal times."[@galileo1914twonew, 169] In modern terms the definition concerns two rates. A body on a line has a position x(t). Its *velocity* v is the rate at which the position changes, and its *acceleration* a the rate at which the velocity changes:

v = dx/dt,  a = dv/dt.  {#eq:rates}

Each rate is a limit. Over a short stretch of time Δt the body moves Δx, and Δx/Δt is its average velocity over the stretch; the velocity at t is the value that average approaches as Δt shrinks toward zero. Galileo's{{index:Galilei, Galileo!inclined plane experiment}} definition says that a is constant. Then the velocity grows in proportion to the time, and the position is the sum of the velocity over time, the area under the line of v against t:

v(t) = v₀ + a t,  {#eq:velocity}

x(t) = x₀ + v₀ t + ½ a t²,  {#eq:position}

where x₀ and v₀ are the position and the velocity at t = 0. From rest, the area is a triangle of base t and height a t, and the distance fallen is ½ a t², which is equation {{ref:eq:squares}} with k = ½ a τ², τ being the unit of time. Galileo{{index:Galilei, Galileo!inclined plane experiment}} reached the same result through his first theorem: the distance covered from rest under uniform acceleration equals the distance covered in the same time at a uniform speed equal to the mean of the first and last speeds.[@galileo1914twonew, 173–174] Eliminating t between equations {{ref:eq:velocity}} and {{ref:eq:position}} gives a third relation, in which the time does not appear:

v² = v₀² + 2a(x − x₀).  {#eq:speed-place}

The *odd numbers* follow at once. From rest, the distance covered in the n-th unit of time is

½ a τ² (n² − (n − 1)²) = ½ a τ² (2n − 1),  {#eq:odd}

so the distances covered in successive equal times stand as 1 : 3 : 5 : 7 : …. Galileo{{index:Galilei, Galileo!inclined plane experiment}} proves in his second theorem that the distances covered from rest stand as the squares of the times, and states as its first corollary that the distances covered in successive equal times stand "as the series of odd numbers, 1, 3, 5, 7".[@galileo1914twonew, 174–175] {{ref:fig:odd}} draws the corollary as Galileo drew it, as areas under a straight line of speed against time, with the calculator's numbers for a fall at 9.8 m/s². The differences of folio 107v, 33, 97, 168, 228, 298, 368, 428 and 484 punti, stand to the first as 1 : 2.94 : 5.09 : 6.91 : 9.03 : 11.2 : 13.0 : 14.7, which is why the odd numbers sit on the same sheet.

::: figure odd
{{svg:ch02.odd_numbers}}
The distances fallen in successive seconds are the areas of successive strips under the straight line of speed against time, and they stand as the odd numbers. The line is v = g t for g = 9.8 m/s²; each strip is labelled with the calculator's distance for that second, 4.9, 14.7, 24.5 and 34.3 m, which are 1, 3, 5 and 7 times 4.9 m.
:::

Galileo{{index:Galilei, Galileo!inclined plane experiment}} also weighed the rival definition, a speed growing in proportion to the distance fallen, and found it impossible. Simplicio states it: "a falling body acquires force [*vires*] in its descent, its velocity increasing in proportion to the space". Salviati answers that under this rule a body would cover eight feet and four feet in the same time, "possible only in the case of instantaneous [discontinuous] motion".[@galileo1914twonew, 167–168] The modern form of the argument is short. Speed in proportion to distance is the equation

dx/dt = κ x,  {#eq:rival}

with κ a constant and x the distance fallen, zero at the start. Its solutions are x = x(0) e^{κt}, and for a body that starts at x = 0 the only solution is x = 0 at every time. A body at rest under this rule never begins to fall. Galileo's{{index:Galilei, Galileo!inclined plane experiment}} equal increments in equal times have no such trap: equation {{ref:eq:position}} starts at rest and moves at once.

The engine's calculator is these three equations. For a body given a constant acceleration it works out {{ref:eq:velocity}}, {{ref:eq:position}} and the moments a body reaches a place, each with its range (A0.18). It never moves a body. It is the reference every step of the simulation is checked against, and {{ref:sec:calculator}} describes how it finds the moments.

## Why a rolling ball keeps the law {#sec:plane}

The folio records a ball rolling down a plane, and the law concerns a body falling freely. Galileo's{{index:Galilei, Galileo!inclined plane experiment}} account of the apparatus explains how the one stands for the other. A board "about 12 cubits long, half a cubit wide, and three finger-breadths thick" had a channel cut along its edge, "a little more than one finger in breadth", made "very straight, smooth, and polished" and lined with parchment, down which they rolled "a hard, smooth, and very round bronze ball". One end was raised "some one or two cubits above the other". Time was measured by the weight of water that ran through a thin pipe from a large vessel while the ball descended, the water "weighed, after each descent, on a very accurate balance". With such trials "repeated a full hundred times", Galileo reports, "we always found that the spaces traversed were to each other as the squares of the times, and this was true for all inclinations of the plane".[@galileo1914twonew, 178–179]

The same passage gives the one statement of precision in the record: the descent was timed repeatedly "with an accuracy such that the deviation between two observations never exceeded one-tenth of a pulse-beat".[@galileo1914twonew, 179] It is a statement about the spread of repeated readings, the second of the engine's sources of σ (`docs/DATA.md`), and it is stated in a unit, the pulse-beat, whose length in seconds Galileo{{index:Galilei, Galileo!inclined plane experiment}} does not give. For a descent of a few pulse-beats it means a timing good to a few per cent, which agrees in size with the scatter of folio 107v. Thomas Settle{{index:Settle, Thomas B.}} rebuilt the apparatus in 1961 and reported that it reproduces the law of squares at this precision.[@settle1961experiment]

The plane slows the fall without changing its law. A body on a plane inclined at θ to the horizontal moves along the plane with an acceleration that is a fixed fraction of free fall: g sin θ for a body that slides without friction, and a further fixed fraction of that for a ball that rolls, which {{ref:ch:10}} derives from the ball's rotation. A constant fraction changes the constant k of equation {{ref:eq:squares}} and leaves the power of the time at 2. That is why folio 107v tests the law without the inclination, the length of the punto or the unit of time: each enters k alone.

The plane is Galileo's{{index:Galilei, Galileo!inclined plane experiment}} experiment. A more famous story has him drop balls of different weights from the Leaning Tower of Pisa before the assembled faculty. It rests on a single account, written by his last pupil, Vincenzo Viviani{{index:Viviani, Vincenzo}}, in 1654, a dozen years after Galileo's death, and Galileo's own writings do not mention it; historians differ on whether it took place, and if so in what form.[@viviani1717racconto; @segre1989viviani; @cooper1935tower, 14] A drop from a height is attested earlier and elsewhere. Simon Stevin{{index:Stevin, Simon}} wrote in 1605 that he and Jan Cornets de Groot{{index:Groot, Jan Cornets de}} had once let two lead balls, one ten times heavier than the other, fall together thirty feet onto a board, and that the two sounds seemed one.[@stevin1605hypomnemata, 151–152] The report is often dated 1586, the year of his *Beghinselen der Weeghconst*; the passage is in the *Anhang* printed with his collected mathematical writings of 1605, and the date of the drop itself he does not give.[@cooper1935tower, 20] That bodies of different weight fall alike is the assumption the engine builds in at this tier (A0.14); why nature obeys it is the question of {{ref:ch:4}}.

## The calculator: the motion in closed form {#sec:calculator}

The calculator answers two kinds of question about a body under a constant acceleration: where it is at a given time, from equations {{ref:eq:velocity}} and {{ref:eq:position}}, and when it reaches a given place. The second is a quadratic. A body reaches x when

p t² + q t + r = 0,  p = ½ a,  q = v₀,  r = x₀ − x,  {#eq:quadratic}

and the school formula, t = (−q ± √(q² − 4pr))/(2p), loses digits whenever 4pr is small beside q². In that case √(q² − 4pr) is close to |q|, and one of the two roots is the difference of two nearly equal numbers, in which the leading digits cancel and the rounding of each survives. The calculator avoids the subtraction. It forms

k = −½ (q + sign(q) √(q² − 4pr)),  {#eq:stable-roots}

a sum of two numbers of the same sign, and takes the roots as k/p and r/k. Their product is r/p, as the product of the roots of a quadratic must be, so the second root comes from the first with no cancellation. A body resting at a place for all time has no moment of arriving there, and the calculator gives none (A0.19); an acceleration whose range holds zero leaves it unable to tell a parabola from a line, and it refuses (A0.11).

A ball thrown up at 20 m/s under −9.8 m/s² shows the difference. It is 1 μm above the hand twice: on the way up after about 50 nanoseconds, and on the way down after 4.08 s. The school formula in binary64 gives the first moment as 5.00000005118 × 10⁻⁸ s. Worked to fifty digits, the moment is 5.00000006125 × 10⁻⁸ s: the school formula is wrong in its eighth figure, having lost eight of its sixteen digits to the cancellation. The calculator gives 5.000000061250001 × 10⁻⁸ s with a radius of 1.2 × 10⁻²³ s, and its range holds the fifty-digit value. For the dropped ball of [Ball dropped from 20 m](preset:BALL_DROP) the same formula gives the landing at

t = 2.020305089104421 ± 9.2 × 10⁻¹⁶ s,  v = −19.79899 m/s.  {#eq:landing}

## Forward Euler and the error it declares {#sec:euler}

A simulation cannot evaluate equation {{ref:eq:position}} for a motion whose acceleration it does not know in advance; it must build the motion from the rates, a step at a time. The simplest rule, which the engine uses at this tier, is *forward Euler*{{index:Euler, Leonhard!forward Euler method}}{{index:forward Euler}}: over a step of length dt, move the body at the velocity it has at the start of the step, then change the velocity at the acceleration it has:

x ← x + v dt,  v ← v + a dt.  {#eq:euler}

Under a constant acceleration the velocity update is exact, and the position update misses a definite amount. Over one step the true motion moves the body by v dt + ½ a dt², by equation {{ref:eq:position}}, and Euler moves it by v dt, so each step leaves out

½ a dt²  {#eq:truncation}

of position. The misses add. After n steps, at t = n dt, Euler's velocity during step k is v₀ + a k dt, and we sum the moves:

x_n = x₀ + Σ_{k=0}^{n−1} (v₀ + a k dt) dt = x₀ + v₀ t + ½ a t² − ½ a t dt.  {#eq:euler-lag}

Euler's place lags the true one by ½ a t dt: it trails a body that speeds up and leads one that slows down, by an amount in proportion to dt.

The engine leaves the lag in place and declares it. Each step adds ½ |a| dt², the most equation {{ref:eq:truncation}} can leave out, to the radius of the position, so that the range still holds the true motion (A0.16), and after every step the scene checks each body's range against the calculator's and stops with a `ValidationError` if they fail to overlap (A0.29). {{ref:fig:euler}} shows the declaration at work on a coarse step. Under a constant acceleration the declared bound is attained: the true place lies at the edge of every range.

::: figure euler
{{svg:ch02.euler_steps}}
Forward Euler's heights for a ball dropped from 20 m, stepped every 0.25 s, lag the calculator's parabola by a growing amount, and each declared range reaches exactly to the parabola. The blue dots are Euler's heights with their ranges as bars; the pink curve is the calculator, 20 − 4.9 t² m. At 2 s Euler gives 2.85 ± 2.45 m and the calculator 0.40 m, at the lower edge of the range: the lag ½ × 9.8 × 2 × 0.25 = 2.45 m is the declared radius. The shaded strip lies below the ground, which stops nothing at this tier (A0.31).
:::

Without the declaration a run would still print numbers, each wrong by up to ½ a t dt and each claiming the precision of its rounding alone. The engine's tests remove the declared error from a step and run the dropped ball: the first step fails its check (A0.29). The declaration is what makes a simulated number a statement about the motion.

## Halving the step, and the landing's window {#sec:halving}

Equation {{ref:eq:euler-lag}} says that the error at a fixed time is in proportion to dt: halve the step and the error halves. A method whose error at a fixed time shrinks as the first power of the step is of the *first order*. [Car accelerating from rest](preset:CAR_FROM_REST) runs a car from rest at 2 m/s² for 10 s, and its Euler place falls short of the calculator's 100 m by ½ × 2 × 10 × dt = 10 dt metres: 1 m at dt = 0.1 s, 0.1 m at 0.01 s, and 0.010 m at the preset's 0.001 s, where the sandbox reads 99.990 ± 0.010 m. {{ref:fig:first-order}} draws seven step sizes; [Euler's error, step by step](preset:EULER_ERROR_GROWS) draws the error step by step in the sandbox.

::: figure first-order
{{svg:ch02.first_order}}
Forward Euler's error at a fixed time is in proportion to the step size, a line of slope one on logarithmic scales. The dots are the car from rest under 2 m/s², stepped to 10 s at dt = 0.1, 0.05, 0.02, 0.01, 0.005, 0.002 and 0.001 s; its error is −1, −0.5, −0.2, −0.1, −0.05, −0.02 and −0.01 m. The rings, on the dots, are the declared radii, equal to the size of the error at every step size; the dashed line is ½ a t dt = 10 dt m.
:::

A step size also limits how precisely an event can be timed. The scene notices the dropped ball's landing at the end of the first step whose height is below the ground (A0.27). By equation {{ref:eq:euler-lag}} with v₀ = 0, Euler's height from h under g is h − ½ g t (t − dt), which reaches zero at

t* = (dt + √(dt² + 8h/g))/2 ≈ √(2h/g) + dt/2,  {#eq:late}

so the landing is noticed at the end of the step that contains t*, between half a step and one and a half steps after the true moment. The scene therefore proves a window for the event and claims nothing finer. The window opens at the last step boundary at which the ball's range lay wholly above the ground, and closes at the first at which it lay wholly below; the motion is continuous, so the ball crossed the ground in between (A0.21, A0.28). The event is *validated* when the window holds the calculator's moment (A0.30).

[Halving the time step](preset:HALVING_THE_STEP) runs the drop at 0.1 s and lets the reader halve the step. {{ref:fig:landing}} collects six step sizes. At 0.25 s the landing is noticed at 2.25 s in a window from 2.0 to 2.5 s; at 0.1 s at 2.10 s, in 2.0 to 2.2 s; at 0.05 s at 2.05 s, in 2.0 to 2.1 s; at the preset's own 0.001 s at 2.021 s, in 2.020 to 2.022 s. Every window holds the calculator's 2.0203051 s of equation {{ref:eq:landing}}, and every event is validated. The window shrinks with the step, as the error does.

::: figure landing
{{svg:ch02.landing_windows}}
The dropped ball's landing is noticed late, and the window the scene proves for it holds the true moment at every step size. For each step size from 0.25 s to 0.001 s, the dot is the moment the landing is noticed, the blue box the proven window, and the amber tick t*, where Euler's height reaches zero by equation {{ref:eq:late}}. The pink line is the calculator's moment, 2.0203 s. At 0.0125 s the window is 2.0125 to 2.0375 s.
:::

{{ref:fig:landing-applet}} runs the same watch in the browser at any of four heights and seven steps.

::: figure landing-applet
{{applet:ch02.landing}}
The landing is noticed at the end of the step that contains t*, and its proven window holds the calculator's moment whatever the step; choose a height and a step size and watch the window move. The chart draws Euler's heights with their ranges beside the calculator's parabola and shades the window; the readout gives the noticed moment, the window, the calculator's moment with its range, t* from equation {{ref:eq:late}}, and the verdict.
:::

## Zeno's race and the limit of the steps {#sec:zeno}

Equation {{ref:eq:euler-lag}} says that the simulated motion approaches the true one as dt approaches zero, and the definition of velocity in equation {{ref:eq:rates}} is itself such a limit. The oldest objection to both is Zeno's{{index:Zeno of Elea}}{{index:Zeno's paradox}}. Aristotle{{index:Aristotle}} reports it without a tortoise: in a race the quickest runner can never overtake the slowest, since the pursuer must first reach the point the pursued started from, so that the slower always holds a lead.[@aristotle-physics, 6.9, 239b14–29] The tortoise and the factor of ten belong to the usual retelling, and are not in Aristotle's words. Take Achilles, ten times as fast as a tortoise given a head start: he must first reach the place the tortoise started from; by then it has moved on, and he must reach its new place, and so without end. Infinitely many tasks, the argument runs, cannot be completed, so he never draws level.

The argument fails on one fact: infinitely many steps can take a finite time. In [Achilles and the tortoise](preset:ACHILLES_AND_THE_TORTOISE), Achilles runs at 10 m/s and the tortoise at 1 m/s with 100 m of start. Achilles reaches the tortoise's successive places at 10, 11, 11.1 and 11.11 s, each stage a tenth as long as the last, and the stages sum to the geometric series

10 s × (1 + 1/10 + 1/100 + …) = 10 s / (1 − 1/10) = 100/9 s = 11.111 s.  {#eq:zeno}

The scene's watches catch Achilles at all four places, each validated in a window 2 ms wide, and its meeting watch notices the meeting at 11.112 s in a window from 11.111 to 11.112 s, holding the calculator's 100/9 s. The relative motion gives the same number in one line: the gap of 100 m closes at 10 − 1 = 9 m/s.

A limit is the value a sequence of ever finer approximations closes in on, and it exists when, as here, the corrections shrink fast enough. Euler's steps form such a sequence at a fixed time: the error of equation {{ref:eq:euler-lag}} goes to zero with dt, and the simulated place approaches the calculator's as Zeno's{{index:Zeno of Elea}} stages approach 100/9 s. The engine takes space and time as continuous, with no smallest length or duration (A0.2); the step is the only discreteness, and it is chosen.

## What the fall establishes {#sec:fall-conclusion}

Galileo's{{index:Galilei, Galileo}} eight distances on folio 107v grow as the square of the time. Read as Drake{{index:Drake, Stillman}} read them, they give a power of 2.0024 ± 0.0034, with a σ estimated from their own scatter, so that the verdict on the power rests on that estimate and on the reading of the first distance. A uniform speed misses them by tens of standard uncertainties. The law that accounts for them, equal increments of speed in equal times, gives the motion in closed form, equations {{ref:eq:velocity}} to {{ref:eq:speed-place}}, and the calculator evaluates it with proven ranges, finding the moments by a formula that cancels nothing. Forward Euler builds the same motion from steps, leaves out ½ a dt² in each, declares it, and so carries a range that holds the true motion at every step; its error is of the first order, and an event it notices is proven to lie in a window that holds the true moment.

All of this happens on a line. A ball thrown at an angle moves along the ground and up at once, and one number cannot hold its position. {{ref:ch:3}} asks what a position must be to hold both, why the two motions do not disturb each other, and what a passenger on a steadily moving ship can learn of its motion.

## Problems

::: problem ratios conceptual
Folio 107v gives distances in punti and times in an unknown unit. Explain why the table can test the law of squares without the length of the punto, the unit of time, the inclination of the plane, or the fact that the ball rolls.
::: shows
That each of these enters only the constant k of equation {{ref:eq:squares}}, a common factor of every distance, and that the law concerns the ratios of the distances to the first, n², from which a common factor cancels.
:::

::: problem rival-start conceptual
Under the rival rule of equation {{ref:eq:rival}}, a body given a small head start x(0) = 1 mm falls. Describe its motion, and explain why the rule fails for a body let go from rest.
::: shows
The solution x = x(0) e^{κt}, which grows without bound from any positive start, and the solution x = 0 for all t from x(0) = 0: a body at rest never starts, which is Galileo's objection in modern form.
:::

::: problem odd-derive derivation
Show from equation {{ref:eq:position}} that the distances covered from rest in successive equal times stand as the odd numbers, and check the differences of folio 107v against 33 × (2n − 1).
::: shows
Equation {{ref:eq:odd}} from n² − (n − 1)² = 2n − 1, and the differences 33, 97, 168, 228, 298, 368, 428, 484 set beside 33, 99, 165, 231, 297, 363, 429, 495.
:::

::: problem lag-derive derivation
Derive equation {{ref:eq:euler-lag}} by summing Euler's moves, and show that under a constant acceleration the declared radius after n steps, n × ½ |a| dt², equals the size of the lag exactly.
::: shows
The sum of k from 0 to n − 1 as n(n − 1)/2, the lag ½ a t dt, and n × ½ |a| dt² = ½ |a| (n dt) dt.
:::

::: problem late-landing derivation
Derive equation {{ref:eq:late}}, and show that the landing is noticed between half a step and one and a half steps after the true moment √(2h/g), to first order in dt.
::: shows
Euler's height h − ½ g t (t − dt) set to zero and solved; the expansion t* ≈ √(2h/g) + dt/2; and the noticed moment, the first step boundary at or after t*, which lies in [t*, t* + dt).
:::

::: problem vieta derivation
Show that the roots of equation {{ref:eq:quadratic}} are k/p and r/k, with k from equation {{ref:eq:stable-roots}}, and say which root the school formula computes badly when 4pr is small beside q².
::: shows
That (k/p)(r/k) = r/p and k/p + r/k = −q/p, the product and the sum of the roots; and that the root formed from −q + sign(q)√(q² − 4pr) subtracts nearly equal numbers.
:::

::: problem enough-steps estimate
How small must dt be for forward Euler to place a ball dropped from 20 m within 1 mm of the calculator at 2 s, and how many steps does that take?
::: shows
½ g t dt ≤ 1 mm, giving dt ≤ 1.0 × 10⁻⁴ s and about 2 × 10⁴ steps.
:::

::: problem rounding-floor estimate
Each Euler step also rounds the position, by up to about u x with u = 2⁻⁵³ ({{ref:ch:1}}). Estimate the step size at which the accumulated rounding of a 2 s fall from 20 m equals the truncation ½ g t dt, and what this says about making dt ever smaller.
::: shows
Rounding of order (t/dt) u x against ½ g t dt, equal near dt ≈ √(2 u x/g) ≈ 2 × 10⁻⁸ s; below it a smaller step adds rounding faster than it removes truncation.
:::

::: problem halving computational
Load [Halving the time step](preset:HALVING_THE_STEP), and run it at 0.1, 0.05, 0.025 and 0.0125 s. Record the noticed landing and its window at each, and check each against equation {{ref:eq:late}}.
::: shows
The noticed moments 2.10, 2.05, 2.05 and 2.0375 s, the windows of {{ref:fig:landing}}, each holding 2.0203 s, and t* = 2.0709, 2.0455, 2.0328 and 2.0266 s, each inside the step that noticed the landing.
:::

::: problem folio-fit computational
Fit d = c n^b to folio 107v in logarithms, once with the first distance read as 33 and once as 32, and find b with its standard uncertainty from the scatter about the fitted line. State each verdict on b = 2 by the engine's thresholds.
::: shows
b = 2.0024 ± 0.0034 (0.7σ from 2, agreement) and b = 2.0141 ± 0.0036 (3.9σ, tension), and the remark that the σ in each case is read from the table's own scatter.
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
- MIT 18.03, *Differential Equations*, Spring 2010, Arthur Mattuck, Lecture 2, "Euler's Numerical Method": the first-order error of forward Euler.
- The engine's own account: Tier 0's notes, `docs/tier_notes/tier0.md`, Sections 2 and 5 and the reference on proving an event's window.
