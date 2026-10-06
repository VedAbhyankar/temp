# Numbers that know their own error

On 25 February 1991{{chronology:dhahran1991}} a Patriot{{index:Patriot missile}} missile battery at Dhahran, in Saudi Arabia, failed to track an incoming Iraqi Scud and did not fire at it. The missile struck a barracks and killed twenty-eight American soldiers. A year later{{chronology:gao1992-patriot}} the United States General Accounting Office traced the failure to a number that every computation in the battery had trusted: the time since the system was switched on. The battery had been running for about a hundred hours, and its clock was a third of a second wrong.[@gao1992patriot, 1, 9, 15]

Nothing in the computer recorded the error. The time it held after a hundred hours carried as many digits as the time after one, and every digit looked as certain as every other. This chapter asks what a number computed by a machine must carry so that whoever uses it knows how far to trust it, and it builds the engine's answer: a number that holds, beside its value, a proven bound on its error. Everything that follows in the book rests on that answer. The engine that runs beside the book computes with such numbers and nothing else, and every figure is drawn from them.

The chapter proceeds from the machine to the physics. It first reconstructs the Patriot's arithmetic ({{ref:sec:patriot}}), then describes the finite set of numbers a computer holds and how it rounds to them ({{ref:sec:binary64}}). It defines the *range* of a number, an interval proven to hold the exact value, and derives how ranges pass through arithmetic ({{ref:sec:ranges}}). It then adds the dimension a physical number carries ({{ref:sec:dimensions}}), separates the measured numbers, whose uncertainty is statistical, from the computed ones, whose ranges are proven ({{ref:sec:measured}}), and closes on a motion carried by the arithmetic and on what a range cannot know ({{ref:sec:at-work}} and {{ref:sec:dependency}}).

## A clock that ran slow {#sec:patriot}

The Patriot's computer kept time by counting tenths of a second in an integer register. To use the time in its tracking equations it converted the count n into seconds by multiplying by 1/10, and it held 1/10 in a register 24 bits wide. One tenth has no exact binary form. In base two it is the repeating fraction

1/10 = 0.000110011001100110011001100…₂,  {#eq:tenth-binary}

the subscript marking base two, and the register kept its first 23 places after the point. Robert Skeel{{index:Skeel, Robert}}{{chronology:skeel1992}} worked out the number it held: 0.1 × (1 − 2⁻²⁰), smaller than a tenth by 0.1 × 2⁻²⁰ = 9.54 × 10⁻⁸.[@skeel1992patriot] Each tick of the clock therefore lost 9.54 × 10⁻⁸ of a second, and after n ticks the clock was behind by

Δt = n × 0.1 × 2⁻²⁰ s.  {#eq:patriot}

In one hour the clock counts 36 000 tenths, and equation {{ref:eq:patriot}} gives a loss of 3.43 ms; in a hundred hours it gives 0.3433 s. Appendix II of the GAO's report tabulates the inaccuracy after 1, 8, 20, 48, 72 and 100 hours of running{{experiment:gao1992-clock}}, and every figure in it agrees with equation {{ref:eq:patriot}} to the last digit printed ({{ref:fig:patriot}}).[@gao1992patriot, 15]

::: figure patriot
{{svg:ch01.patriot_clock}}
The time lost by the Patriot's clock grew in proportion to the hours it had run, exactly as the chopped tenth predicts. The blue dots are the inaccuracies printed in Appendix II of the GAO's report, each labelled with the shift of the radar's range gate the report gives for it, from 7 m after one hour to 687 m after a hundred. The pink line is the loss of equation {{ref:eq:patriot}}, n tenths times 0.1 × 2⁻²⁰ s, worked in exact fractions. In the shaded stretch, past about 20 hours, the shift exceeds half the gate and, by the report, the battery no longer tracks a Scud; the battery at Dhahran had run for about 100 hours.
:::

A third of a second appears small. A Scud flew at about Mach 5, 3750 miles an hour by the report's figure, and the radar looked for it where its last detected position and its velocity said it would next be.[@gao1992patriot, 5–6] The report gives the shift of that predicted place, the range gate, as 687 m after 100 hours. Analysis of data from Israeli batteries had shown a shift of 20 % after 8 hours, and the Patriot Project Office stated that the system does not track a Scud when the shift reaches 50 %: past about 20 hours of continuous running, the radar looked in the wrong place.[@gao1992patriot, 7–8]

One further fact explains why so small an error mattered at all. Tracking depends on the time between two radar pulses, a difference of two clock readings, and a clock that runs slow by a steady fraction, here 2⁻²⁰, makes every interval short by that same fraction: about a microsecond in a second, which is harmless. Skeel found what had made the error count. The software had been patched to convert the clock more accurately, and the patch reached some of the places in the program that needed it and missed others. One pulse's time was converted the old way and the other's the new way, and, in Skeel's words, "the error no longer cancelled".[@skeel1992patriot] The difference of two readings carried the whole error of one of them.

Every number in that computer was held as though it were exact. None carried a statement of how far it might lie from the truth, so no part of the program could notice that the error in a difference had grown to the size of the target. Nothing in the arithmetic was mysterious: the error was 2⁻²⁰ of the time, and it could have been known in advance. The engine of this book computes that bound at every operation and writes it into the number.

## The numbers a computer holds {#sec:binary64}

A computer holds a finite set of numbers. The engine uses IEEE 754 binary64{{index:binary64}}, the format of Python's `float` and of almost every scientific program written since the standard was adopted in 1985{{chronology:ieee754-1985}}.[@ieee754-2019] A binary64 number is a sign, an integer significand m and an exponent e,

x = ± m × 2^{e−52},  2⁵² ≤ m < 2⁵³,  {#eq:binary64}

for the normal numbers, with e from −1022 to 1023. Below 2⁻¹⁰²² the significand may be smaller and the spacing stays at 2⁻¹⁰⁷⁴: these are the {{define:subnormal number|subnormal}} numbers. Every binary64 number is therefore a fraction whose denominator is a power of two, and a fraction in lowest terms whose denominator has any other prime factor has no binary64 form at all. Neither 1/10 = 1/(2 × 5) nor 1/3 nor 9.8 can be held.

Between 2^k and 2^{k+1} the binary64 numbers are evenly spaced, 2^{k−52} apart. That spacing is the {{define:ulp|unit in the last place}}, ulp(x), of a number x in that stretch: 2.2 × 10⁻¹⁶ at 1, 1.4 × 10⁻¹⁷ at 0.1, and 5.8 × 10⁻¹¹ at 360 000. Relative to their size the numbers are equally dense everywhere; in absolute terms they thin out as they grow. A result that is not itself a binary64 number is rounded to the nearest one, and a tie goes to the one whose last bit is even.{{index:rounding!to nearest, ties to even}} The rounded result fl(x) lies at most half a spacing from x, and relative to x that bound reads

fl(x) = x(1 + δ),  |δ| ≤ u = 2⁻⁵³ ≈ 1.11 × 10⁻¹⁶,  {#eq:standard-model}

for every x in the normal range. The number u is the {{define:unit roundoff}}. Equation {{ref:eq:standard-model}}, the {{define:standard model}} of floating-point arithmetic, is the whole of what the hardware promises about one operation: it forms the exact sum, difference, product, quotient or square root of two binary64 numbers and rounds it once.[@higham2002accuracy, chap. 2] {{ref:ch:IA}} proves the bound and builds on it.

The number stored for 0.1 is 3602879701896397/2⁵⁵, which in decimal is 0.1000000000000000055511151231257827021181583404541015625, larger than a tenth by 5.55 × 10⁻¹⁸ ({{ref:fig:tenth}}). Rounding is as small as equation {{ref:eq:standard-model}} says, and it does not go away. Adding 0.1 to 0.2 gives 0.30000000000000004; adding 0.1 to a running total ten times gives 0.9999999999999999. Neither result is a fault of the hardware. Each addition rounds once, and the roundings accumulate.

::: figure tenth
{{svg:ch01.near_one_tenth}}
The exact tenth lies between two binary64 numbers, and the range the engine gives the decimal 0.1 reaches across to hold it. The positions are drawn in units of 10⁻¹⁸ from 1/10: the number stored for 0.1 lies 5.55 above the tenth and the next number below it 8.33 under it, the spacing there being 13.88. The blue bar is the engine's range for `decimal("0.1")`, the stored value ± 6.94, half the spacing.
:::

How fast they accumulate is a short calculation. A clock that adds its step to a running total, t ← t + dt, rounds at every step, and each rounding is at most u times the total so far. After k steps of a tenth of a second the total is close to k/10, so the k-th addition is off by at most u × k/10 seconds. We add these bounds over n steps:

|Σ error| ≤ u (1 + 2 + … + n)/10 = u n(n + 1)/20.  {#eq:sum-bound}

The bound grows as the square of the number of steps. At n = 3.6 × 10⁶, a hundred hours of tenths, it is 7 × 10⁻⁵ s; the loop run in binary64 is off by 1.2 × 10⁻⁵ s, smaller than the bound because roundings of opposite sign partly cancel. A clock that computes t = n × dt rounds once, however large n is. The engine's scene keeps its clock that way, the time after n steps of a run being the product n × dt worked out afresh at each step (A0.22). {{ref:fig:clocks}} sets the three clocks side by side: the Patriot's register, the running sum, and the engine's product, whose value lands on the exact count of tenths at every checkpoint and whose range, ± 4.5 × 10⁻¹¹ s after a hundred hours, bounds how far it could have strayed.

::: figure clocks
{{svg:ch01.three_clocks}}
Three clocks counting tenths of a second accumulate their errors at three different rates. The errors are drawn on logarithmic scales, each worked against the exact count n/10 in fractions. The amber line is the Patriot's register, n × 0.1 × (1 − 2⁻²⁰), which loses 9.5 × 10⁻⁸ s at every tick, in proportion to n. The pink line is binary64 with 0.1 added to a running total n times; its error grows faster than n, as equation {{ref:eq:sum-bound}} allows, and reaches 1.2 × 10⁻⁵ s at 3.6 million tenths. The blue band is the range of the engine's clock, n × decimal("0.1"): its value is exact at every checkpoint, and its declared radius grows as n times the radius of 0.1, to ± 4.5 × 10⁻¹¹ s at 3.6 million.
:::

The Patriot's register differs from binary64 in a second way, and the figure shows its effect. The register chopped, discarding every bit past its last place, so every conversion erred in one direction and the errors added without cancellation. Binary64 rounds to the nearest number, so its roundings fall on either side and partly cancel. A world in which every computer chopped would be one in which every long sum drifted at the full rate of its worst case. The IEEE standard makes rounding to nearest, ties to even, the default; William Kahan{{index:Kahan, William}} remarks in his lecture notes on the standard that rounding toward zero "resembles the way many old machines now long gone used to round".[@kahan1997status, 18]

{{ref:fig:clock-applet}} runs such a clock in the browser on the engine's own arithmetic. With a step of 0.125 s or 1/64 s, both binary fractions, the running sum keeps perfect time for a million steps, since every partial sum is itself a binary64 number. With 0.1 s or 0.01 s it drifts at once.

::: figure clock-applet
{{applet:ch01.clock}}
A clock stepping by dt keeps exact time only when dt is a binary fraction; choose the step and the number of steps, and compare the clocks. The readout gives the exact time, the running binary64 sum with its error, the engine's product n × dt with its range, and whether that range holds the exact time, compared in exact rationals. The chart draws how the errors grow with the number of steps: pink for the sum, the blue band for the engine's range, and blue dots for the engine's error, which sit on the floor of the chart when they are zero.
:::

## A range, and how it passes through arithmetic {#sec:ranges}

The engine's answer to the Patriot's clock is a number that carries its own error bound. A `Quantity` holds a binary64 value v, a dimension and a {{define:radius}} r ≥ 0, and it stands for every real number in the interval

[v − r, v + r],  {#eq:range}

which the book calls its {{define:range}}. The engine's promise, assumption A0.8, is that the exact value a quantity stands for lies in its range after every operation, every rounding counted. A quantity typed as a whole number or a binary fraction, 20 m or 0.5 s, has radius zero. A decimal that binary cannot hold enters through `decimal("0.1", SECOND)`, with half the spacing at 0.1 as its radius, 6.94 × 10⁻¹⁸ s, which covers the gap of 5.55 × 10⁻¹⁸ s to the exact tenth (A0.10).

Each operation must then give its result a range that holds every exact result its operands allow. We begin with a sum. Let the operands stand for $v_a + α$ and $v_b + β$, where $|α| ≤ r_a$ and $|β| ≤ r_b$. The machine computes $s = fl(v_a + v_b)$, and a short sequence of further additions, Knuth's TwoSum{{index:TwoSum}}, recovers the exact rounding error $e = (v_a + v_b) − s$ as a binary64 number ({{ref:ch:IA}} proves that it does). The exact result is then

(v_a + α) + (v_b + β) = s + e + α + β,  {#eq:sum-spread}

which lies within |e| + |α| + |β| of s. The radius of a sum is therefore

r_{a+b} = |e| + r_a + r_b:  {#eq:sum-radius}

a sum's range is its operands' ranges laid end to end, with its own rounding added. A product spreads further. With $p = fl(v_a v_b)$ and its exact error e found by Dekker's TwoProduct{{index:TwoProduct}},

(v_a + α)(v_b + β) = p + e + v_a β + v_b α + α β,  {#eq:product-spread}

and the last three terms are largest, over every α and β the ranges allow, at a corner of the ranges, where they reach

r_{ab} = |e| + |v_a| r_b + |v_b| r_a + r_a r_b.  {#eq:product-radius}

{{ref:fig:rectangle}} draws equation {{ref:eq:product-radius}} as an area. A quotient and a square root follow the same pattern, the operation's own rounding first and the spread of the operands after it:

r_{a÷b} = ρ + (|v_b| r_a + |v_a| r_b)/(|v_b|(|v_b| − r_b)),  r_{√a} = ρ + r_a/√v_a,  {#eq:quotient-root}

where ρ is zero when the result is exact and half an ulp of the result when it is not. The quotient's rule holds only when $|v_b| > r_b$; a divisor whose range reaches zero leaves the quotient unbounded, and the engine refuses it (A0.11).

The radius formulas are themselves evaluated in binary64, and rounding could make a computed radius smaller than the exact bound it stands for. The engine therefore multiplies every radius by 1 + 2⁻⁵⁰, adds 2⁻¹⁰⁷² for terms too small for that factor to cover, and moves the result one binary64 step up. {{ref:ch:IA}} proves that this covers every rounding a radius formula can suffer.

::: figure rectangle
{{svg:ch01.product_rectangle}}
The radius of a product is the area of three strips around the product of the values. The operands are a = 3 ± 0.4 and b = 2 ± 0.3. The largest exact product their ranges allow, 3.4 × 2.3 = 7.82, exceeds ab = 6 by the strips |b| r_a = 0.8, |a| r_b = 0.9 and r_a r_b = 0.12, the terms of equation {{ref:eq:product-radius}}. The engine's product prints the same 1.82, raised in its last digits by the upward rounding of the radius.
:::

::: example fall-time The time to fall 20 m
A ball falls from rest through h = 20 m under a constant acceleration g = 9.8 m/s². {{ref:ch:2}} derives that the fall takes t = √(2h/g). The question here is how far rounding can have moved the computed value from the exact consequence of these inputs.

The strategy is to enter each number as what it is and let the engine carry the ranges. The height of 20 m is exact. The acceleration of 9.8 m/s² is a decimal that binary cannot hold: the binary64 number nearest 9.8 exceeds it by 7.1 × 10⁻¹⁶, and `decimal("9.8", METRE_PER_SECOND_SQUARED)` gives it the radius 8.9 × 10⁻¹⁶ m/s², half the spacing there. The product 2h = 40 m is exact. The quotient 40/9.8 = 4.0816… s² is rounded once and spreads the range of g by equation {{ref:eq:quotient-root}}, and the square root spreads it again. The engine prints

t = 2.0203050891044216 ± 6.2 × 10⁻¹⁶ s,  {#eq:fall-time}

the range running from 2.0203050891044207 s to 2.0203050891044225 s.

The computation is good to fifteen significant figures, and the range certifies it. Every one of those figures is a statement about the computation and none is a statement about a falling ball: a ball dropped in a laboratory is timed to perhaps a millisecond, and the acceleration of falling bodies varies by about half a percent over the Earth's surface. The range answers exactly one question, how far rounding has moved the computed number from the exact consequence of its inputs. How well the inputs themselves are known is the separate question of {{ref:sec:measured}}.
:::

Two quantities {{define:agrees|agree}} when their ranges overlap, that is, when

|v_a − v_b| ≤ r_a + r_b,  {#eq:agree}

and agreement is the engine's one test of equality (A0.9). A comparison of two quantities with `==` raises an error, because the question has no proven answer: two overlapping ranges may stand for equal numbers or for numbers that differ by less than the overlap. Agreement is therefore one-sided. Disjoint ranges prove that the numbers they stand for differ; overlapping ranges show only that the computation found no difference at its precision. A run of the simulation is validated in exactly this sense: its ranges overlap the calculator's at every step (A0.29), and a run whose ranges separate has broken an error bound, which stops it.

The sum met in {{ref:sec:binary64}} shows the two tests apart. In binary64 the comparison 0.1 + 0.2 == 0.3 is false: the sum is 0.30000000000000004 and the stored 0.3 is 0.299999999999999988898. In the engine, `decimal("0.1") + decimal("0.2")` is 0.30000000000000004 ± 4.9 × 10⁻¹⁷ and `decimal("0.3")` is 0.3 ± 2.8 × 10⁻¹⁷; the ranges overlap, so the two agree, and both hold the exact 3/10, as they must. {{ref:fig:agree}} repeats the comparison for any three decimals.

::: figure agree
{{applet:ch01.agree}}
Binary64's == and the engine's agreement give different verdicts on the same sums; type three decimals a, b and c and compare them. The readout sets the floating-point test a + b == c beside the engine's agreement of decimal(a) + decimal(b) with decimal(c), and checks in exact rationals that the sum's range holds the exact sum of the two decimals as written.
:::

## Dimensions {#sec:dimensions}

A number in physics is a number of something. The engine gives every quantity a {{define:dimension}}, a product of powers of the base dimensions,

[q] = L^a T^b M^c I^d Θ^e,  {#eq:dimension}

with whole exponents: length L, time T and mass M for the mechanics of the first parts of the book, electric current I, which the engine added when its tier on fields opened (A0.41), and temperature Θ, added with its tier on many bodies (A0.42). It holds every value in the SI unit of its dimension: metres, seconds, kilograms, amperes, kelvins and their products (A0.5, A0.6). Three rules follow from what a dimension means. Quantities add, subtract and compare only when their dimensions are equal, so 20 m + 2 s is refused with a `DimensionError`, and so is a comparison of a length with a time. Products and quotients add and subtract the exponents, so a length divided by a time squared is an acceleration, L T⁻². And a function such as the sine takes only a dimensionless argument, since its series adds powers of the argument, x − x³/3! + …, which would otherwise add a length to a length cubed.

The rules are a tool in their own right.{{index:dimensional analysis}} Suppose that the time t a body takes to fall from rest through a height h depends on h and on the acceleration g of falling bodies, and on nothing else. Then t = C h^α g^β for some dimensionless number C and exponents α and β, and the dimensions of the two sides must match:

T = L^α (L T⁻²)^β = L^{α+β} T^{−2β}.  {#eq:dimension-match}

Matching the powers of T gives β = −½, and matching the powers of L gives α = −β = ½. The fall time is therefore

t = C √(h/g).  {#eq:fall-scaling}

Without solving any equation of motion, equation {{ref:eq:fall-scaling}} says that a fall four times as high takes twice as long, that the mass of the body cannot enter (no other quantity could cancel its kilograms), and that a fall on the Moon, where g is six times smaller, takes √6 times as long from the same height. Walter Lewin{{index:Lewin, Walter}} opens MIT's introductory mechanics course with this argument and tests it by dropping an apple from 3.000 m and from 1.500 m{{experiment:lewin1999-apple}}.[@lewin1999lecture1] What dimensions cannot supply is the number C. {{ref:ch:2}} finds it from the law of fall: C = √2.

A dimension check catches one kind of error and only that kind. On 23 September 1999{{chronology:mco1999}} NASA's Mars Climate Orbiter{{index:Mars Climate Orbiter}} fired its engine to enter orbit around Mars and was not heard from again. The Mishap Investigation Board found that a ground program, "Small Forces", had written the impulses of the craft's thruster firings into a file in pound-force seconds where the interface specification required newton seconds, so that the navigation software underestimated each impulse by a factor of 4.45.[@mco1999phase1, 6, 14, 16] The orbit determined from the undersized impulses placed the craft higher than it was. The estimates made afterwards put its closest approach to Mars at 57 km, against 80 km as the lowest it could survive{{experiment:mco1999-periapsis}} ({{ref:fig:mco}}).[@mco1999phase1, 13–14]

::: figure mco
{{svg:ch01.mco_periapsis}}
The Mars Climate Orbiter's first closest approach to Mars fell, estimate by estimate, below the altitude the craft could survive. The altitudes are those of the Mishap Investigation Board's Phase I report. The last trajectory correction aimed for 226 km; orbit determination in the following week gave 150 to 170 km, and an hour before orbit insertion 110 km. The lowest altitude the craft could survive was 80 km (dashed). Navigation estimates made afterwards, with the small forces read in newton seconds, gave 57 km.
:::

A pound-force second and a newton second are both impulses, of dimension M L T⁻¹, and a check of dimensions passes either. What the check cannot see is a unit. The engine closes that door by having one unit for each dimension and no other (A0.6). A value in pound-force seconds can enter it only through a conversion written in the code, 1 lbf = 0.45359237 kg × 9.80665 m/s², both factors exact by definition,[@nist2008sp811, 53 nn22–23] and the engine's own product of the two decimals is 4.4482216152605 N with a radius of 10⁻¹⁵ N. A conversion that has not been written is a number that cannot be typed.

## Measured numbers {#sec:measured}

Three kinds of number enter a physical computation, and the engine keeps them apart.

A *definition* is exact by agreement. The standard acceleration of gravity is the conventional value 9.80665 m/s²;[@nist2008sp811, 53 n23] the speed of light has been exact since 1983{{chronology:lightspeed1983}}, and the Planck constant, which now defines the kilogram, since 20 May 2019{{chronology:si2019}}.[@bipm2019si, 119, 128, 148] A definition enters the engine through `decimal`, whose radius covers only the gap to binary.

A *computed* number is the engine's own, and its range is proven, by {{ref:sec:binary64}} and {{ref:sec:ranges}}.

A {{define:measured number|measured}} number is a statement about a distribution. A length measured many times gives results that scatter, and a careful experimenter reports a best estimate and a {{define:standard uncertainty}} σ, the standard deviation of the distribution from which the estimate is drawn, by the conventions of the *Guide to the Expression of Uncertainty in Measurement*.[@jcgm2008gum, §2.3.1] The Newtonian constant of gravitation,{{index:Newtonian constant of gravitation}} as CODATA recommended it in 2018{{experiment:codata2018-g}}, is

G = 6.674 30(15) × 10⁻¹¹ m³ kg⁻¹ s⁻²,  {#eq:G}

where the digits in parentheses give σ in the last two places, 0.000 15 × 10⁻¹¹.[@tiesinga2021codata] No interval is proven to hold the true value of G. A measurement says that values far from 6.674 30 × 10⁻¹¹ are improbable, and how improbable, if the experiment's errors are understood; it cannot exclude them.

The engine therefore gives a measured figure a range of 3σ either side for use in a scene, and compares a theory's prediction with a measurement statistically (A0.40). The separation of a prediction P from a measured value m is counted in standard uncertainties, z = |P − m|/σ, and since a prediction is itself a range the engine takes the least z that the range allows. The verdict is that the two *agree* when the least separation is at most 3σ, {{define:disagree}} when it exceeds 5σ, and stand {{define:in tension}} between ({{ref:fig:verdicts}}). For a normal distribution a deviation beyond 3σ in either direction has a probability of 0.27 %, and one beyond 5σ in a given direction about 3 in 10⁷, the threshold physics asks before it announces a discovery. Each verdict is labelled statistical, since a measurement proves no range.

::: figure verdicts
{{svg:ch01.verdicts}}
A prediction is judged by how many standard uncertainties its proven range lies from a measurement. The axis counts σ, with the measured value at zero; each blue bar is a prediction's proven range, labelled with the verdict `simulation.data.compare` returns for it and the least separation the range allows (A0.40). The figure illustrates the rule and holds no measured figure.
:::

A figure printed without any uncertainty is the hardest case. Its printed digits are a habit of writing and no measure of its precision: Boyle's{{index:Boyle, Robert}} table of 1662, read as though each figure were good to half a unit in its last digit, disagrees with Boyle's own law at 7 to 8σ (`docs/DATA.md`). The engine therefore holds such a figure with its σ unknown, and its comparisons are {{define:undecided}} until a σ is found: from the source's own statement of its precision, from the scatter of repeated readings, or from the scatter of a table about a model, which cannot then test that model. `quoted("2.02", SECOND)`, which reads a figure as good to half a unit of its last digit, 2.015 to 2.025 s, is kept for a figure whose source says that its digits are its precision. {{ref:ch:2}} meets the difficulty at once, in Galileo's own measurements, which carry no stated uncertainty.

## A motion carried by the arithmetic {#sec:at-work}

Before the book turns from arithmetic to physics, the arithmetic can be seen carrying a motion. [Ball dropped from 20 m](preset:BALL_DROP) lets a ball fall from rest under an acceleration of −9.8 m/s², stepped every millisecond. Beside the simulated ball the scene keeps the {{define:calculator}}, the closed-form motion of the ball, and checks the two against each other at every step. At 1 s the sandbox reads

x = 15.1049 ± 0.0049 m (simulation),  x = 15.1 ± 1.7 × 10⁻¹⁵ m (calculator).  {#eq:drop-one-second}

The calculator's radius is rounding alone, a few units in the fifteenth figure. The simulation's is larger by twelve orders of magnitude, and rounding is a negligible part of it: it is the error the stepping method declares it has left out, 0.0049 m after a thousand steps, which {{ref:ch:2}} derives. The two ranges overlap, so the step is validated. The ball is noticed below the ground at the end of the step at 2.021 s, and the window the scene proves for the landing, 2.020 to 2.022 s, holds the calculator's moment of 2.0203050891 s: the landing is validated as well.

A range thus carries two errors of very different sizes in one bound: the rounding of the arithmetic, which this chapter has treated, and the truncation of the method, which is the subject of the next.

## What a range cannot know {#sec:dependency}

A range holds the exact value, and that is the whole of its promise. It does not promise to be narrow, and it does not record where it came from.

Take x = 2 ± 0.1 m. The engine knows that x − x is exactly zero: one number, less itself, is zero whatever its range (A0.20). Now form y = x × 1, which has the same value and the same range, and compute y − x. The engine sees two quantities, each anywhere within its range, and returns 0 ± 0.2 m. The range holds the truth, and it is as wide as it would be had x and y been measured independently, because nothing in a range records that y was made from x. This is the {{define:dependency problem}} of interval arithmetic,{{index:interval arithmetic}} the price of an arithmetic that works one operation at a time.[@moore1966interval] The same effect turns (0.1 + 0.2) − 0.2 into 0.10000000000000003 ± 6.2 × 10⁻¹⁷, a range nine times as wide as that of the 0.1 it began from.

A range can also hold the truth and be too wide to use. The engine sums the sine's series term by term ({{ref:ch:3}}); at an angle of 8 rad the terms climb to several hundred before they cancel to a sine below 1, every rounding along the way is counted, and the range comes out some two thousand times as wide as near zero. A range is as good as the computation that made it, and {{ref:ch:IA}} shows how the engine keeps its ranges tight where it can.

## What the arithmetic establishes {#sec:conclusion}

The chapter set out to say what a computed number must carry, and the answer is now in place. A computer holds a finite set of binary fractions and rounds every result to the nearest of them, with a relative error of at most 2⁻⁵³ in each operation. A number can carry a range, value ± radius, and the radius formulas of equations {{ref:eq:sum-radius}} to {{ref:eq:quotient-root}}, rounded upward, keep the exact value inside the range through every operation. Dimensions keep metres from seconds, and one unit per dimension keeps pounds from newtons. Measured numbers stand apart: their uncertainty is statistical, and a prediction is judged against them in standard uncertainties. The Patriot's clock, recomputed this way, would have carried a range of 4.5 × 10⁻¹¹ s after a hundred hours, holding the exact time; and its difference of two readings, converted two different ways, would have carried its whole error in its radius.

None of this says anything yet about motion. {{ref:ch:2}} opens on a page of Galileo's working notes, eight distances measured four hundred years ago without a single digit of stated error, and asks two questions of them: what law a falling body obeys, and how a computer that can only take steps can follow a motion that changes at every instant, with a proof of how far its steps have strayed.

## Problems

::: problem binary-steps conceptual
A running sum of 0.125 s steps keeps exact time for a million steps, and a running sum of 0.1 s steps drifts at once. Which property of the step decides this?
::: shows
That a fraction in lowest terms is a binary64 number (within range and precision) exactly when its denominator is a power of two; that 0.125 = 1/8 is one, so every partial sum k/8 below 2⁵⁰ is itself exact and no addition rounds; and that 1/10 has the factor 5 in its denominator, so its stored value is already off and every addition can round.
:::

::: problem overlap conceptual
Two ranges overlap. Does it follow that the numbers they stand for are equal? Two ranges are disjoint. Does it follow that the numbers differ?
::: shows
The asymmetry of the agreement condition, equation {{ref:eq:agree}}: disjoint ranges prove a difference, since each holds its exact value; overlapping ranges prove nothing either way, and show only that the computation found no difference at its precision.
:::

::: problem units conceptual
The Mars Climate Orbiter's impulses had the right dimension and the wrong unit. Give another pair of units of one dimension that could be confused in the same way, and state what in the engine prevents the confusion.
::: shows
Any two units of one dimension (feet and metres, hours and seconds, electronvolts and joules), and the engine's rule of one unit per dimension (A0.6), under which a value in another unit can enter only through a conversion written in the code.
:::

::: problem cancel conceptual
Explain why the Patriot's clock error was harmless while both pulse times were converted the same way, and why it mattered once they were converted differently.
::: shows
That both readings lost the same fraction 2⁻²⁰ of their value, so their difference was short by 2⁻²⁰ of itself, about a microsecond in a second; and that with one reading chopped and the other converted accurately, the difference carried the whole loss of the chopped reading, 0.34 s after 100 hours.
:::

::: problem difference-radius derivation
Derive the radius of a difference, $r_{a−b}$, from equation {{ref:eq:sum-spread}}, and show that it equals the radius of a sum. Then show that the exact spread of (a + α)(b + β) − ab over the ranges is reached at a corner of the ranges, so that equation {{ref:eq:product-radius}} is the least radius a product with no rounding could have.
::: shows
The difference written as the sum of a and −b, whose range is a's mirrored; and for the product, that a function linear in each of α and β separately takes its extreme values at the ends of each range, where |aβ + bα + αβ| reaches $|a| r_b + |b| r_a + r_a r_b$ when the signs of α and β match those of b and a.
:::

::: problem pendulum-dimensions derivation
Suppose that the period T of a pendulum depends on its length L, the acceleration g of falling bodies and the mass m of its bob. Show by matching dimensions, as in equation {{ref:eq:dimension-match}}, that T = C √(L/g) and that the mass cannot enter. What does the argument leave undetermined, and why can the amplitude of the swing enter without changing the dimensions?
::: shows
The exponents of L, T and M matched separately, with the mass's exponent forced to zero because no other quantity carries kilograms; the undetermined dimensionless C; and that an amplitude given as an angle is dimensionless, so C may depend on it (as {{ref:ch:13}} shows it does).
:::

::: problem sum-clock derivation
Show that the bound of equation {{ref:eq:sum-bound}} on a summed clock is u n(n + 1)/20, and that it exceeds the product clock's worst rounding, half an ulp of n/10, by a factor that grows in proportion to n.
::: shows
The arithmetic series summed exactly; half an ulp of n/10 bounded by u n/10; and the ratio (n + 1)/2.
:::

::: problem drift-estimate estimate
A simulation steps a clock by 0.01 s with t ← t + dt in binary64. Estimate from equation {{ref:eq:sum-bound}} after how many steps its accumulated rounding could reach 1 ms, and how long a run that is; then compare with the clock of {{ref:fig:clock-applet}}.
::: shows
A step count of order 10⁶ from u n²/200 = 10⁻³ s (n ≈ 4 × 10⁶, about eleven hours of simulated time), and the observation that the applet's error is smaller, because roundings of opposite sign cancel.
:::

::: problem closing-speed estimate
The GAO's table gives a range-gate shift of 687 m after 100 hours, when the time's inaccuracy was 0.3433 s. Treating the shift as the inaccuracy times the speed at which the target closed, find that speed and compare it with the report's figure of Mach 5, 3750 miles an hour.
::: shows
A closing speed of 687/0.3433 = 2.0 km/s, set beside 3750 miles an hour = 1.68 km/s, and the remark that the report does not say which speed its table assumed.
:::

::: problem drop-ranges computational
Load [Ball dropped from 20 m](preset:BALL_DROP) in the sandbox and read the ball's position and its radius at 1 s and 2 s. Then evaluate `sqrt(2 * decimal("20", METRE) / decimal("9.8", METRE_PER_SECOND_SQUARED))` in Python, and explain why the calculator's radius is so much smaller than the simulation's.
::: shows
The simulation's radii, 0.0049 m at 1 s and 0.0098 m at 2 s, which are the declared truncation of the stepping method; the calculator's radii, of order 10⁻¹⁵ m, which are rounding alone; and the fall time of equation {{ref:eq:fall-time}} reproduced with its range.
:::

::: problem dependency computational
In Python, with `x = Quantity(2.0, METRE, 0.1)`, evaluate `x - x`, `x * 1.0 - x` and `(x + x) - 2 * x`, and account for each radius.
::: shows
Zero exactly for the first (A0.20, one number less itself), 0.2 m for the second (two ranges of 0.1 m laid end to end), and 0.4 m for the third (two ranges of 0.2 m), each a true range that forgets where its operands came from.
:::

::: problem summed-decimals computational
Add `decimal("0.1", SECOND)` to a running total 10⁵ times, and compare the result's radius with that of `100000 * decimal("0.1", SECOND)`. Which is wider, by roughly how much, and why do both hold the exact 10⁴ s?
::: shows
The sum's radius, of order 10⁻¹⁰ s, against the product's, about 7 × 10⁻¹³ s; the explanation that every addition in the loop adds its own rounding, by equation {{ref:eq:sum-radius}}, on a growing total while the product rounds once; and that both are proven ranges, so both hold 10⁴ s.
:::

## Further reading

- U.S. General Accounting Office, *Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi Arabia* (1992), and Robert Skeel's short analysis of it in *SIAM News* (1992): the clock, the range gate and the patch that broke the cancellation.
- Mars Climate Orbiter Mishap Investigation Board, *Phase I Report* (1999): how a unit, with its dimension correct, lost a spacecraft.
- MIT 8.01, *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin, Lecture 1, "Units, Dimensions, and Scaling Arguments": dimensional analysis of a fall, with the apple dropped from two heights.
- David Goldberg, "What Every Computer Scientist Should Know About Floating-Point Arithmetic" (1991): binary representation, rounding and the error of sums, with proofs.
- Nicholas J. Higham, *Accuracy and Stability of Numerical Algorithms* (2nd ed., 2002), Chapters 2 and 4: the standard model and the error of summation.
- JCGM 100:2008, the *Guide to the Expression of Uncertainty in Measurement*: standard uncertainty and its propagation.
- Ramon E. Moore, *Interval Analysis* (1966): arithmetic on intervals, the idea behind the engine's ranges, and the dependency problem.
- The engine's own account of its arithmetic: Tier 0's notes, `docs/tier_notes/tier0.md`, the guide to dimensions and error ranges, `docs/guide/correctness.html`, and {{ref:ch:IA}}.
