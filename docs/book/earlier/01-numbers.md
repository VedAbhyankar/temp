# Numbers that know their own error

In June 1710 two glass globes were let fall together from the top of St Paul's Church in London, one full of quicksilver and the other of air. Newton recorded the trial among the experiments on the resistance of the air in the second edition of his *Principia*: the globes "described a height of 220 English feet", a pendulum "oscillating to seconds" was let go at the instant they were, and the globes of quicksilver reached the ground in 4 seconds.[@newton1846principles, Book II, Prop. 40, Scholium, Exper. 13, 351–352]{{index:St Paul's, drops from}} Newton then wrote that the times "must be corrected", because by Galileo's theory such globes fall 220 feet "in only 3″ 42‴", and he blamed the table that released them.

Every idea this chapter builds is in that record. The number 220 is a number of feet, and the number 4 a number of seconds: what does it mean to be a number of something? The time was read from a pendulum that beats once a second: how far can a reading of "4" be from the time the globe took? Galileo's theory gave 3 seconds and 42 thirds, a third being a sixtieth of a second: how can a theory give a time for a height, and how much of the answer can be found before any theory of motion is written? And when a measured 4 and a predicted 3.7 differ, are they in disagreement, or is the difference within what the reading can tell? The chapter answers these in that order, and on the way it meets a computer, which is one more instrument with a finest division of its own. The order is logical; the history of each idea is told where the argument reaches it.

::: sim
Every computed number in this chapter is worked out as the book is built, by the functions of `tools/book_figures/ch01.py` on the arithmetic of `mathematics/quantity.py`; the text reads each value from them.

{{session}}
>>> import math
>>> from fractions import Fraction
>>> from book_figures import ch01
>>> from book_figures.ch0_marks import number
{{/session}}
:::

## Two hundred and twenty feet in four seconds {#sec:stpauls}

The apparatus was simple, and Newton describes every part of it ({{ref:fig:stpauls}}). A wooden table hung on iron hinges along one side, and its other side rested on a wooden pin. The two globes lay on the table. An iron wire ran from the pin down to the ground, and a pull on it drew the pin out, so that the table swung down on its hinges and the globes dropped off it. "At the same instant, with the same pull of the iron wire that took out the pin, a pendulum oscillating to seconds was let go, and began to oscillate."[@newton1846principles, 351–352] The time of each fall was counted on that pendulum.

::: figure stpauls
{{svg:ch01.stpauls_setup}}
The apparatus of the drop of June 1710, as Newton describes it. The table at the top of the church is hinged on the left and rests on a wooden pin on the right; one pull on the iron wire, from the ground, draws the pin and lets go the pendulum beating seconds. The globes fall along the dashed line, through the height marked at the right: 220 English feet, which is {{eval:number(ch01.height_metres().value, 5)}} m. The parts and their order are as the source gives them; the outline of the cathedral marks the place and is drawn to no scale.
:::

Six pairs were dropped. The table below gives the six globes of quicksilver as Newton prints them: weight in grains, diameter in inches, and time of falling in seconds. A grain is a unit of weight, 7000 of them to the pound avoirdupois. Three times are printed "4", one "4 −" and two "4 +", which we read as "a little under four" and "a little over four". The six globes of air, glass shells about 5 inches across weighing from 483 to 642 grains, took 8, 8¼ or 8½ seconds.

| Globe | Weight, grains | Diameter, inches | Time of falling, as printed |
|---|---|---|---|
| 1 | 908 | 0.8 | 4 |
| 2 | 983 | 0.8 | 4 − |
| 3 | 866 | 0.8 | 4 |
| 4 | 747 | 0.75 | 4 + |
| 5 | 808 | 0.75 | 4 |
| 6 | 784 | 0.75 | 4 + |

These are the numbers we have to work with. The weights differ by almost a third, from 747 to 983 grains, and the times do not differ at all at the fineness the table prints. The globes of air, a little lighter than those of quicksilver (483 to 642 grains against 747 to 983) and six times wider, took twice as long. And the times of the heavy globes are longer than the 3″ 42‴ that Galileo's theory gives. Before any of this can be weighed, each number has to be understood as what it is: a measurement, made with an instrument, in a unit.

## A number and a unit {#sec:quantity}

A *physical quantity* is a property of a body or a process that has a size: the height of a fall, the time it takes, the weight of a globe. The *International Vocabulary of Metrology*, the dictionary the world's measurement laboratories agree on, defines a quantity as a "property of a phenomenon, body, or substance, where the property has a magnitude that can be expressed as a number and a reference".[@jcgm2012vim, 1.1] The reference is usually a *unit*: a quantity of the same kind, "defined and adopted by convention, with which any other quantity of the same kind can be compared to express the ratio of the two quantities as a number".[@jcgm2012vim, 1.9]{{index:unit}}

A measurement is that comparison, made by experiment.[@jcgm2012vim, 2.1]{{index:measurement}} To measure a length you lay the unit along it, again and again, and count ({{ref:fig:compare}}). Three whole feet fit along the rod in the figure, and a remainder is left over; the scale's finer marks, quarters of a foot, place the end of the remainder between the marks for 3¼ and 3½ feet. The result of a measurement is therefore a number, the ratio of the quantity to the unit, together with the unit that ratio was taken against. We write the height of the fall as

h = 220 ft,  {#eq:height}

which means the number 220 times the unit foot. A quantity is the product of the two. The number alone, 220, says nothing about the height until the unit is named: 220 metres would be a different height, and 220 seconds a different kind of quantity altogether.

::: figure compare
{{svg:ch01.unit_comparison}}
Measuring is comparing with a unit. The rod above the scale is the length measured. The unit, one foot, is laid off along it three times, the bars above it; the scale's quarter-foot ticks then catch the end of the rod between 3¼ ft and 3½ ft, the shaded stretch. Its width, a quarter of a foot, is the finest division the scale has, the least count of {{ref:sec:least-count}}.
:::

Units can be changed, and the change is a multiplication by one. The international foot is defined as exactly 0.3048 metre,[@nist2008sp811, B.6, B.8] so the quotient 0.3048 m / 1 ft is a quotient of two equal quantities, which is the number 1. Multiplying the height by it changes nothing but the way the height is written:

h = 220 ft × (0.3048 m)/(1 ft) = 67.056 m.  {#eq:feet-to-metres}

The units are treated as factors, and ft divided by ft is 1. The step uses the modern foot. The foot of 1710 was the length of a standard bar kept in London, and how many metres it held is a separate measurement, which this conversion leaves out.

The metre and the second are now fixed by constants of nature. Since 2019 the second has been defined by taking the frequency of a particular transition of the caesium-133 atom to be exactly 9 192 631 770 per second, and the metre by taking the speed of light in vacuum to be exactly 299 792 458 metres per second.[@bipm2019si, 2.3.1] A unit defined in this way can be realised in any laboratory that can count the oscillations of caesium and time a beam of light, and every such laboratory then holds the same unit. The pendulum at St Paul's was the observers' own standard of time, and the record of 1710 rests on how well it kept to the second.

Numbers will be pictured as points on a line, and a little language for collections of them will be needed. A *set* is a collection of objects, called its members; x ∈ S says that x is a member of the set S. The *real numbers* are the points of a line on which a point has been chosen for 0 and another for 1: each point stands at a distance from 0 measured in units of the length from 0 to 1, to the right for a positive number and to the left for a negative one. Their set is written ℝ. Between any two points of the line lie infinitely many others. Which points the line contains, and why it has no gaps, is a question this chapter takes up in {{ref:sec:reals}}; until then the line is the picture of the numbers a measurement can give.

::: sim
`decimal("220", DIMENSIONLESS) * decimal("0.3048", METRE)` in `mathematics/quantity.py` gives the height in metres as {{eval:ch01.written(ch01.height_metres())}}, the range {{eval:ch01.ends(ch01.height_metres())}}; the exact 67.056 lies inside it. A quantity holds its number in the SI unit of its dimension (A0.5, A0.6), so a height entered in feet is converted once, by a factor written out. `ch01.height_metres` in `tools/book_figures/ch01.py`.
:::

## The least count {#sec:least-count}

Every instrument has a finest division. A rule marked in quarters of a foot cannot tell 3.3 ft from 3.4 ft; both ends fall between the same two marks. The finest division an instrument's scale shows is its *least count*,{{index:least count}} the name the makers of instruments give to what the *International Vocabulary* calls the resolution of a displaying device, the "smallest difference between displayed indications that can be meaningfully distinguished".[@jcgm2012vim, 4.15]

The pendulum at St Paul's beat whole seconds. The observers judged fractions of a beat, and the table shows how finely: the globes of air are timed at 8, 8¼ and 8½ seconds, so times were read to the quarter of a second. The least count of the timing was a quarter second. To say exactly what that implies about the time of a fall we need two pieces of mathematics: the distance between two numbers, and the stretch of the line between two of them.

The *absolute value* of a real number x, written |x|, is its distance from 0:

|x| = x  if x ≥ 0,   |x| = −x  if x < 0.  {#eq:abs}

So |3| = 3 and |−3| = 3, and |x| is never negative. The distance between two numbers x and v is |x − v|: the distance from 4 to 3.875 is |3.875 − 4| = 0.125.

A *closed interval* [a, b], for numbers a ≤ b, is the set of all real numbers from a to b, the two ends included:

[a, b] = {x ∈ ℝ : a ≤ x ≤ b}.  {#eq:interval}

The braces are read "the set of all x in ℝ such that". An interval can also be named by its *midpoint* v = (a + b)/2 and its half-width r = (b − a)/2, its {{define:radius}}: [a, b] = [v − r, v + r]. The two ways of writing it are joined by a small theorem, which we use on almost every page from here on.

The theorem is this: for any real x and v and any r ≥ 0,

|x − v| ≤ r  exactly when  v − r ≤ x ≤ v + r.  {#eq:abs-interval}

Write y = x − v; we show that |y| ≤ r exactly when −r ≤ y ≤ r, and adding v to each part of the second statement gives equation {{num:eq:abs-interval}}. Suppose first that y ≥ 0. Then |y| = y, so |y| ≤ r says y ≤ r; and −r ≤ 0 ≤ y holds anyway, because r ≥ 0. Suppose next that y < 0. Then |y| = −y, so |y| ≤ r says −y ≤ r, which is y ≥ −r; and y < 0 ≤ r holds anyway. In both cases |y| ≤ r is the same statement as −r ≤ y ≤ r. The theorem lets you pass freely between "x is within r of v" and "x lies in the interval from v − r to v + r".

Now the reading. Let the marks of a scale stand at the multiples of its least count c: 0, c, 2c, 3c, and so on. A true value x that lies on the scale lies between two neighbouring marks, kc ≤ x ≤ (k + 1)c. Its distances to those two marks, x − kc and (k + 1)c − x, add up to c, so the smaller of them is at most c/2. A reading that takes the nearer mark therefore satisfies

|x − R| ≤ c/2,  {#eq:reading}

where R is the reading, and by equation {{num:eq:abs-interval}} the true value lies in [R − c/2, R + c/2]. A reading to the nearest mark stands for an interval one least count wide, centred on the reading. We call an interval that is known to hold the number it stands for a {{define:range}} of that number.

::: example readings The readings at St Paul's as ranges
The task is to turn the printed times of the six globes of quicksilver into ranges, and to see what they say about Galileo's 3″ 42‴.

The strategy is to apply equation {{num:eq:reading}} with c = ¼ s, and to read the signs − and + as information about which side of the mark the fall ended. A time printed "4" was nearer to 4 s than to 3¾ or 4¼, so the fall took between 4 − ⅛ and 4 + ⅛ seconds: the range [3.875, 4.125] s. A time printed "4 −" was a little under four seconds and still nearer to 4 than to 3¾, which leaves [3.875, 4] s; "4 +" leaves [4, 4.125] s ({{ref:fig:reading}}). Galileo's theory gives 3 seconds and 42 thirds, 3 + 42/60 = 3.7 s, and 3.7 lies in none of the three ranges: it is 0.175 s below the lowest end, 3.875 s.

What this signifies is that the printed record and the theory differ by more than the reading can account for. A difference of 0.3 s, measured with a least count of 0.25 s, is larger than the ⅛ s the reading allows on either side. Newton drew the same conclusion and looked for a cause outside the reading, the slowness of the hinged table. The ranges say nothing about such a cause: a range from a least count holds the true time only if the reading was the only source of error, and a table that held the globes back for a moment adds an error of another kind.
:::

::: figure reading
{{svg:ch01.reading_scale}}
A reading to the nearest quarter second stands for a range one least count wide. The axis is ruled in quarter seconds; the bracket below it marks the least count, ¼ s. The shaded bars are the three printed readings as ranges: "4" as [3.875, 4.125] s, "4 −" as [3.875, 4] s and "4 +" as [4, 4.125] s. The dashed line is Galileo's time for 220 feet, 3″ 42‴, worked in {{ref:ex:fall-scale}} as {{eval:number(ch01.predicted_exact(220), 4)}} s; it lies below all three ranges.
:::

The least count is a bound on one error, the error of reading the scale. It is no bound on the others: the moment the pendulum was let go against the moment the globes left the table, the observer's judgement of when a globe struck the ground, the pendulum's own rate against the second. A reading's range holds the true time when the reading is the largest error, and a careful experimenter's work is to make it so, or to bound the rest. Newton's 18 thirds for the table is an estimate of one of the other errors, and he gives no bound on it.

::: sim
The record `ST_PAULS` in `simulation/datasets/st_pauls.py` holds the twelve globes as Newton prints them. It reads a quarter-second reading as within ⅛ s of the true time, a stated maximum, and "4 −" and "4 +" as within ¼ s of 4 s, a wider reading than this section's, kept there because Newton does not say how far under or over four a "−" or a "+" may be (A0.40). `ch01.reading` in `tools/book_figures/ch01.py` holds this section's ranges, built with `Quantity.from_ends`, which checks that the value lies between the ends (A0.8). [Newton's drops from St Paul's](preset:NEWTONS_DROPS_FROM_ST_PAULS) runs the twelve globes through the air.
:::

## Dimensions {#sec:dimensions}

A height and a time are quantities of different kinds, and the difference is more than a difference of units. A height can be expressed in feet or in metres, and a change of unit multiplies its number by a fixed factor; no factor turns a height into a time. The kind of a quantity is its *dimension*.{{index:dimension}} Mechanics needs three base dimensions: length, written L, time T and mass M. Every other quantity of mechanics has a dimension that is a product of powers of these three; the *International Vocabulary* defines the dimension as the "expression of the dependence of a quantity on the base quantities of a system of quantities as a product of powers of factors corresponding to the base quantities, omitting any numerical factor".[@jcgm2012vim, 1.7] A speed, a length divided by a time, has dimension L T⁻¹. The steady rate at which a falling body gains speed, its acceleration g, is a speed gained per unit time, so its dimension is L T⁻². Electromagnetism adds a fourth base dimension, electric current I, and the study of heat a fifth, temperature Θ:

[q] = L^a T^b M^c I^d Θ^e,  {#eq:dimension}

where [q] is read "the dimension of q" and the exponents a to e are numbers.

The dimension says how a quantity's number changes when the units change. Make the unit of length λ times larger, for some number λ > 0: a yard in place of a foot is λ = 3. Every length then has a number λ times smaller, 220 ft being 73⅓ yd. A speed, a length over a time, has a number λ times smaller too, and an area, a length times a length, λ² times smaller. In general, if the unit of length is made λ times larger and the unit of time τ times larger, a quantity of dimension Lᵃ Tᵇ has its number divided by λᵃ τᵇ. The acceleration g, of dimension L T⁻², has its number divided by λ τ⁻², that is, multiplied by τ²/λ.

A law of physics states a relation between quantities, and it must hold whatever units are chosen: the units are a human convention, and the fall of a globe does not depend on whether the observers counted in feet or in yards. This one requirement forces every law to add, subtract and equate only quantities of one dimension. To see why, ask what "a length plus a time" could be.

Take a length x and a time y, and suppose their sum x + y were a quantity of some dimension Lᵃ Tᵇ, so that making the unit of length λ times larger divided its number by λᵃ. The number of x + y in the new units is x/λ + y, because the length changes and the time does not; it must also be (x + y)/λᵃ, for every length x and every time y. Take a fall of no duration, y = 0: then x/λ = x/λᵃ, so λᵃ = λ. Take no length, x = 0: then y = y/λᵃ, so λᵃ = 1. Both cannot hold for λ = 3, since 3 ≠ 1. A length plus a time has no dimension, and so it is no quantity. The same argument, with the exponents in place of 1 and 0, shows that two quantities can be added only when their dimensions are equal.

The last step used a fact worth proving, because the argument of {{ref:sec:analysis}} rests on it: if λ > 1 and λᵃ = λᵇ, then a = b. It follows from the way the power λᵏ grows with k. A *function* is a rule that gives, for each number of some set, one number: here the rule k ↦ λᵏ, which gives for each exponent k the power λᵏ. A function f *rises* on a set if s < t implies f(s) < f(t) for any two of its members, and *falls* if s < t implies f(s) > f(t). The function k ↦ λᵏ rises for any λ > 1. For a whole number k > 0, λᵏ is a product of k factors each larger than 1, and so larger than 1; for a fraction k = p/q with p and q positive whole numbers, λᵏ is the positive number whose q-th power is λᵖ, and λᵏ > 1 too, since λᵏ ≤ 1 would give $λ^p = (λ^k)^q$ ≤ 1, against the whole-number case; a negative power λ⁻ᵏ is 1/λᵏ, positive like every power of λ; and for s < t, $λ^t = λ^s λ^{t−s}$ > λˢ, because $λ^{t−s}$ > 1 and λˢ > 0. A rising function never takes one value twice, so λᵃ = λᵇ forces a = b.

A law therefore has one dimension in all its terms, and an equation between quantities is *dimensionally consistent*. The rule also limits what a function such as the sine can be given. Its value at x is approached by the sums x, x − x³/6, x − x³/6 + x⁵/120, and so on; if x were a length, the second sum would subtract a length cubed from a length, which the rule refuses. The argument of a sine, a logarithm or an exponential is a pure number, of dimension 1.

::: example twenty-plus-two A length plus a time, in two systems of units
The task is to see, on numbers, why 20 m + 2 s names no quantity.

The strategy is to compute the "sum" in two systems of units and ask whether one quantity could have both numbers. In metres and seconds the numbers add to 22. In centimetres and seconds the length is 2000 and the time still 2, and the numbers add to 2002. If the sum were a quantity of dimension Lᵃ Tᵇ, passing from metres to centimetres would multiply its number by 100ᵃ, so 22 × 100ᵃ = 2002, which needs 100ᵃ = 91. Now pass from metres to decimetres, λ = 1/10 in the notation above: the numbers become 200 and 2, the sum 202, and 22 × 10ᵃ = 202 needs 10ᵃ = 9.18…. But 100ᵃ = (10ᵃ)², and 9.18² = 84.3, which is not 91.

What this signifies is that the numbers 22, 2002 and 202 change with the units in a way no single quantity can. The sum is an artefact of the units chosen. A computation that adds a length to a time produces a number, and the number means nothing.
:::

A check of dimensions catches a law that adds unlike quantities. It does not catch two numbers of one kind written in different units, and the record shows what that can cost. On 23 September 1999 NASA's Mars Climate Orbiter fired its engine to enter orbit around Mars and was not heard from again. The Mishap Investigation Board found that a ground program, "Small Forces", had written the impulses of the craft's thruster firings into a file in pound-force seconds where the interface specification required newton seconds, so that the navigation software underestimated each impulse by a factor of 4.45.[@mco1999phase1, 6, 14, 16] The orbit determined from the undersized impulses placed the craft higher than it was. The estimates made afterwards put its closest approach to Mars at 57 km, against 80 km as the lowest it could survive ({{ref:fig:mco}}).[@mco1999phase1, 13–14] A pound-force second and a newton second are both impulses, of one dimension, and the file passed every check of dimension. One unit for each dimension, and conversions written out as factors of one, as in equation {{num:eq:feet-to-metres}}, keep such a number from being read in the wrong unit: 1 lbf = 0.45359237 kg × 9.80665 m/s², both factors exact by definition,[@nist2008sp811, 53 nn22–23] which as quantities gives {{eval:ch01.written(ch01.pound_force())}}, the range {{eval:ch01.ends(ch01.pound_force())}}, holding the exact 4.4482216152605 N. The board's 4.45 is that factor rounded to three figures.

::: figure mco
{{svg:ch01.mco_periapsis}}
The Mars Climate Orbiter's first closest approach to Mars fell, estimate by estimate, below the altitude the craft could survive. Each bar is one altitude of the Mishap Investigation Board's Phase I report, labelled at the left with what it is and at its end with its value. The last trajectory correction aimed for 226 km; orbit determination in the week before gave 150 to 170 km, the lighter part of its bar; an hour before orbit insertion, 110 km. The dashed upright line and its bar mark 80 km, the lowest altitude the craft could survive; the bottom bar is the estimate made afterwards with the small forces read in newton seconds, 57 km.
:::

::: sim
`Dimension` in `mathematics/quantity.py` holds the five exponents of equation {{num:eq:dimension}}; adding quantities of different dimensions raises `DimensionError` (A0.5, A0.6). Current entered with the fields (A0.41) and temperature with many bodies (A0.42). [The Mars Climate Orbiter's impulses](preset:MARS_CLIMATE_ORBITER) gives two craft the same file of thruster firings, one read in lbf s as flown and one read in N s as navigated; the second receives each impulse short by the share {{eval:number(ch01.unmodelled_share().value, 4)}}, 1 − 1/4.4482216152605, and falls behind the first. The board's figures are the record `MARS_CLIMATE_ORBITER` in `simulation/datasets/mars_climate_orbiter.py`.
:::

## What the dimensions say about a fall {#sec:analysis}

Consistency of dimensions is a constraint on every law, and a constraint can be used to find a law. Suppose you know nothing about how bodies fall except a list of what the time of a fall could depend on. Galileo's claim, which {{ref:ch:5}} examines, is that every body near the ground gains speed at one steady rate, the acceleration g, whatever it is made of. Then the time t of a fall from rest through a height h, with the air left out, can depend on h, on g and perhaps on the mass m of the body, and on nothing else. Write the dependence as a function:

t = f(h, g, m).  {#eq:fall-function}

The function f is unknown. The requirement that the relation hold in every system of units is enough to find almost all of it.

Change the units. Make the unit of length λ times larger, the unit of time τ times larger and the unit of mass μ times larger. The number of the height becomes h/λ, of the mass m/μ, and of the acceleration g τ²/λ, by its dimension L T⁻²; the time's number becomes t/τ. The relation holds in the new units as well, so for every choice of λ, τ and μ,

f(h/λ, g τ²/λ, m/μ) = f(h, g, m)/τ.  {#eq:fall-units}

Now choose the units to suit the fall. Take the unit of length to be the height itself, λ = h. Take the unit of mass to be the body's mass, μ = m. Take the unit of time so that the acceleration's number becomes 1: g τ²/λ = 1, which with λ = h gives τ = √(h/g). In these units every argument of f is 1, and equation {{num:eq:fall-units}} reads f(1, 1, 1) = f(h, g, m)/√(h/g). Call the number f(1, 1, 1) by the name C. Then

t = C √(h/g).  {#eq:fall-scaling}

The constant C is the time, in the units just chosen, that a body takes to fall through one unit of height under one unit of acceleration. The argument cannot give its value; nothing in the list of dimensions fixes it. Everything else in the law it does fix.

The mass has dropped out. No other quantity in the list carries the dimension M, so nothing could cancel the kilograms of m, and the time cannot depend on it.[^mass] The time grows as the square root of the height: a fall four times as high takes twice as long. And a fall under a weaker pull takes longer, as one over the square root of g.

[^mass]: The conclusion rests on the list. It assumes that g is one number for every body, which is Galileo's claim, tested since by Newton's pendulums and, in 2022, by the MICROSCOPE satellite to about a part in 10¹⁵ ({{ref:ch:4}}). Dimensions alone cannot tell whether nature obeys the claim; they can only say what follows if it does.

A list that leaves out a quantity on which the fall depends gives a wrong law, and the globes of air show it. They are light for their size, and the air they push aside slows them. Add to the list the density of the air ρₐ, the mean density of the globe ρ, and the globe's diameter D. The mass then leaves the list as a separate entry, since a globe's mass is fixed by its mean density and its diameter. The same change of units, with the unit of mass now chosen so that the globe's density has the number 1, leaves the two ratios ρₐ/ρ and D/h unchanged, since each is a quotient of two quantities of one dimension. The law becomes

t = √(h/g) F(ρₐ/ρ, D/h),  {#eq:fall-air}

with F an unknown function of two pure numbers. Newton's own figures give the ratio of densities for a globe of air: its weight in vacuo, 502 3/10 grains, against the weight of an equal bulk of air, 19 3/10 grains,[@newton1846principles, 352] so ρₐ/ρ ≈ 1/{{eval:number(float(Fraction(5023, 193)), 3)}}. For a globe of quicksilver 0.8 inches across, the same bulk of air weighs (0.8/5)³ × 19.3 grains, about {{eval:number(0.8**3 / 125 * 19.3, 2)}} grains, against 908: the ratio is about 1 in {{eval:format(round(908 / (0.8**3 / 125 * 19.3), -2), ',.0f').replace(',', ' ')}}. Where the ratio is so small, F is close to its value at zero, the constant C; where it is a twenty-sixth, the air takes a hand, and dimensions alone cannot say how large.

::: example fall-scale Predicting a fall from one second of falling
The task is to predict, from equation {{num:eq:fall-scaling}} alone, how long a heavy globe takes to fall 220 feet, and to check the prediction against the record of 1710.

The strategy is to remove both unknowns, C and g, by comparing two falls at one place. Equation {{num:eq:fall-scaling}} for two heights h₁ and h₂ at one place gives t₂/t₁ = √(h₂/h₁), since C and g are the same for both:

t₂ = t₁ √(h₂/h₁).  {#eq:fall-ratio}

Newton gives one fall to start from: a heavy body falling in vacuo "will in one second of time describe 193⅓ inches".[@newton1846principles, 352] Take t₁ = 1 s and h₁ = 193⅓ in. For h₂ = 220 ft = 2640 in, the ratio of heights is 2640 × 3/580 = {{eval:number(float(Fraction(2640 * 3, 580)), 6)}}, and t₂ is 1 s times its square root, {{eval:number(ch01.predicted_exact(220), 5)}} s, which is 3 seconds and {{eval:number((ch01.predicted_exact(220) - 3) * 60, 3)}} thirds: Galileo's 3″ 42‴ as Newton states it, to the nearest third. The same law gives the distance fallen in 4 s as 4² × 193⅓ in = {{eval:number(float(16 * ch01._FIRST_SECOND_INCHES / 12), 5)}} ft, which Newton prints as 257 feet.

What this signifies is that the law of the square root, found from dimensions alone, carries one measured fall to any other height. It predicts {{eval:number(ch01.predicted_exact(220), 4)}} s for 220 feet. The record has 4 s, read to the nearest quarter second, and {{ref:ex:readings}} showed that the prediction lies outside every reading's range. Either the law is wrong, or something in the experiment slowed the globes. The globes of quicksilver are more than ten thousand times denser than the air they push aside, so the ratio in equation {{num:eq:fall-air}} is small for them; and Newton blamed the table: he judged the times "prolonged about 18‴", 0.3 s, which is the whole difference between 4″ and 3″ 42‴.[@newton1846principles, 352] Deciding between these needs ranges carried through a subtraction and a division, which is the arithmetic of the next section.
:::

::: figure scaling
{{svg:ch01.fall_scaling}}
The time of a fall grows as the square root of the height, and one measured fall fixes the curve. The curve is equation {{num:eq:fall-ratio}} through Newton's fall of 193⅓ inches in the first second, the dot at the lower left. The bar at 220 ft is the reading "4" of the globes of quicksilver as the range [3.875, 4.125] s, and the ring below it is the time Newton found after taking off 18 thirds for the table, 3.7 s; the curve passes {{eval:number(ch01.predicted_exact(220), 4)}} s, below the bar and through the ring. The bar at 272 ft is the leaden globe of 1719, "about four seconds and ¼", read as [4.125, 4.375] s, beside the curve's {{eval:number(ch01.predicted_exact(272), 4)}} s. The upper bar at 220 ft is the globes of air, 8 to 8½ s, far from the curve: their fall depends on the ratio of densities in equation {{num:eq:fall-air}}, which the curve leaves out.
:::

::: sim
`ch01.predicted_time` in `tools/book_figures/ch01.py` works equation {{num:eq:fall-ratio}} on quantities, the square root rounded outward, and gives {{eval:ch01.written(ch01.predicted_time(220))}} for 220 ft and {{eval:ch01.written(ch01.predicted_time(272))}} for 272 ft. The figures 193⅓ inches and 18 thirds are Newton's, held as statements without σ in `ST_PAULS` (A0.40).
:::

## Ranges through arithmetic {#sec:ranges}

A range holds the number it stands for. A computation takes numbers in and gives a number out, and if its inputs are known only by their ranges, so is its output. The task of this section is to find, for each operation of arithmetic, a range for the result from the ranges of the operands, and to prove that it holds the true result. The rule each operation must keep is the *inclusion property*:{{index:inclusion property}} if each operand's range holds the exact value it stands for, the result's range holds the exact result. Write a range by its lower end l and its upper end u, [l, u].

The sum is the simplest case. If x lies in [$l_a$, $u_a$] and y in [$l_b$, $u_b$], then $l_a$ ≤ x ≤ $u_a$ and $l_b$ ≤ y ≤ $u_b$, and adding the two left inequalities and the two right ones gives

l_a + l_b ≤ x + y ≤ u_a + u_b.  {#eq:sum-ends}

A sum's range is its operands' ranges laid end to end ({{ref:fig:sum}}): its width is the sum of their widths. No smaller range will do, because x = $l_a$, y = $l_b$ and x = $u_a$, y = $u_b$ are allowed and reach both ends.

The negative of a number in [l, u] lies in [−u, −l], since multiplying an inequality by −1 reverses it: l ≤ x gives −x ≤ −l, and x ≤ u gives −u ≤ −x. A difference is a sum with a negative, so

l_a − u_b ≤ x − y ≤ u_a − l_b.  {#eq:difference-ends}

The lower end of a difference takes the upper end of what is subtracted. You might expect a difference of two ranges to be narrower than either, since the numbers are taken away from each other; its width is the sum of the two widths, the same as for the sum.

::: figure sum
{{svg:ch01.range_sum}}
Ranges add end to end, and subtract end against the opposite end. The two upper bars are the ranges a = [1.5, 2.5] and b = [3.75, 4.25] on the line below. The third bar is a + b = [5.25, 6.75], whose width is the width 1 of a followed by the width 0.5 of b, drawn beneath it. The lowest is b − a = [3.75 − 2.5, 4.25 − 1.5] = [1.25, 2.75], as wide as the sum.
:::

Written by midpoint and radius, the rule for the sum says that the radii add. This form rests on an inequality used everywhere in mathematics, the *triangle inequality*:{{index:triangle inequality}}

|x + y| ≤ |x| + |y|.  {#eq:triangle}

The proof uses equation {{num:eq:abs-interval}} twice. With v = 0 and r = |x| it gives −|x| ≤ x ≤ |x|, and likewise −|y| ≤ y ≤ |y|. Adding, −(|x| + |y|) ≤ x + y ≤ |x| + |y|, and equation {{num:eq:abs-interval}} read the other way says |x + y| ≤ |x| + |y|. The name comes from the plane, where it says that one side of a triangle is no longer than the other two together. Now let x = $v_a$ + $e_a$ and y = $v_b$ + $e_b$, with errors |$e_a$| ≤ $r_a$ and |$e_b$| ≤ $r_b$. Then x + y = ($v_a$ + $v_b$) + ($e_a$ + $e_b$), and the error of the sum obeys |$e_a$ + $e_b$| ≤ |$e_a$| + |$e_b$| ≤ $r_a$ + $r_b$: the sum is $v_a$ + $v_b$ with radius $r_a$ + $r_b$.

A product spreads further, and its ends need an argument. The argument uses the functions of {{ref:sec:dimensions}}, and one fact about them: a function that rises on an interval [l, u] takes its least value at l and its greatest at u. For any x in the interval, l ≤ x ≤ u, and if l < x the rising function gives f(l) < f(x), while if l = x the two are equal; so f(l) ≤ f(x), and in the same way f(x) ≤ f(u). A falling function takes its greatest value at l and its least at u. Either way, the values of a rising or falling function on [l, u] lie between its values at the two ends.

Hold y fixed. Then x ↦ x y is a straight-line function of x: it rises if y > 0, falls if y < 0, and is constant if y = 0. So for every x in [$l_a$, $u_a$], the product x y lies between $l_a$ y and $u_a$ y. Each of these is in turn a straight-line function of y, so $l_a$ y lies between $l_a$ $l_b$ and $l_a$ $u_b$, and $u_a$ y between $u_a$ $l_b$ and $u_a$ $u_b$. The product x y therefore lies between the least and the greatest of the four *corner* products,

l_{ab} = min(l_a l_b, l_a u_b, u_a l_b, u_a u_b),  u_{ab} = max(l_a l_b, l_a u_b, u_a l_b, u_a u_b),  {#eq:product-ends}

and since each corner is a product the operands allow, no smaller range holds every product. {{ref:fig:rectangle}} draws the product of a = 3 ± 0.4 and b = 2 ± 0.3 as an area. The greatest corner is 3.4 × 2.3 = 7.82, the least 2.6 × 1.7 = 4.42, and the range [4.42, 7.82] lies unevenly about the product of the midpoints, 6, reaching 1.82 above it and 1.58 below. A range carried by its two ends keeps that unevenness; one carried by a midpoint and a radius must give the larger reach to both sides.

::: figure rectangle
{{svg:ch01.product_rectangle}}
The product of two ranges is fixed by its corners. The operands are a = 3 ± 0.4 and b = 2 ± 0.3, drawn as the sides of a rectangle of area ab = 6. The shaded strips along the top and the right are the areas |a| $r_b$ = 0.9 and |b| $r_a$ = 0.8 by which the greatest corner, 3.4 × 2.3 = 7.82, exceeds ab, with the small corner square $r_a$ $r_b$ = 0.12. At the least corner, 2.6 × 1.7 = 4.42, the two strips are taken away and the square comes back, so the range reaches 1.58 below 6 and 1.82 above it. The lines beneath give the product as the quantities compute it, {{eval:ch01.ends(ch01.product_box(), 4)}}, written {{eval:ch01.written(ch01.product_box(), "g")}}.
:::

A quotient x/y is x times 1/y, so it needs only the range of 1/y. On numbers above zero, y ↦ 1/y falls: if 0 < s < t, dividing both sides by the positive number s t gives 1/t < 1/s. So for y in [$l_b$, $u_b$] with $l_b$ > 0, the reciprocal lies in [1/$u_b$, 1/$l_b$], and the same holds, by the same proof, for a range wholly below zero. A divisor whose range holds zero is another matter. Near zero, 1/y takes values of any size, positive and negative, and no range holds them all: such a division is refused. A measured time [3.875, 4.125] s can divide a height; a measured difference [−0.1, 0.2] s cannot.

The same reasoning gives the range of any function that rises or falls. If f rises on [l, u], then f(x) lies in [f(l), f(u)] for every x in [l, u]; if it falls, in [f(u), f(l)]. The square root rises on the numbers from 0 up: for 0 ≤ s < t, if √s were at least √t, multiplying the inequality by itself would give s ≥ t. So √x for x in [l, u], with l ≥ 0, lies in [√l, √u]. The function t ↦ h/t² for a fixed h > 0 falls for t > 0: for 0 < s < t we have s² < s t < t², so 1/t² < 1/s², and multiplying by h keeps the order. {{ref:fig:monotone}} draws it for the height of St Paul's and carries the reading [3.875, 4.125] s to the range of h/t², whose ends are the images of the reading's two ends taken in reverse order.

::: figure monotone
{{svg:ch01.monotone_map}}
A falling function carries a range to the range between the images of its ends, taken in reverse. The curve is h/t² for h = {{eval:number(ch01.height_metres().value, 5)}} m, the height of St Paul's, against the time t. The shaded stretch on the time axis is the reading [3.875, 4.125] s; the dashed lines carry its two ends up to the curve and across, where the shaded stretch on the other axis is the range {{eval:ch01.ends(ch01.pull_over_c2(), 4)}} m/s². The longer time gives the smaller value.
:::

By equation {{num:eq:fall-scaling}}, h/t² = g/C², so the reading of 1710 fixes the quotient g/C² to the range {{eval:ch01.ends(ch01.pull_over_c2(), 4)}} m/s², if the reading is the only error. The two unknowns of the law appear only as this quotient, and one measurement cannot separate them.

::: example stpauls-check The record of 1710 against the law of the square root
The task is to compare the time measured for the globes of quicksilver with the time {{ref:ex:fall-scale}} predicted, first as printed and then with Newton's correction, and to say in each case whether the two can be equal.

The strategy is to form the quotient of the measured time by the predicted one, as a range, and to ask whether it holds 1. The measured time is the reading "4", [3.875, 4.125] s. The predicted time is {{eval:ch01.written(ch01.predicted_time(220))}}, a range so narrow that only its rounding shows. Both ranges lie above zero, so the quotient takes its corners, by equation {{num:eq:product-ends}} with the reciprocal's range: its least value is the least time over the greatest prediction, its greatest the greatest time over the least prediction. It is {{eval:ch01.ends(ch01.time_ratio(), 5)}}. Every number in it exceeds 1 by at least {{eval:number(ch01.time_ratio().lower - 1, 2)}}: the measured time, as read, is longer than the prediction by between {{eval:number(100 * (ch01.time_ratio().lower - 1), 2)}} and {{eval:number(100 * (ch01.time_ratio().upper - 1), 3)}} per cent.

Now take off Newton's 18 thirds, 0.3 s. Newton found them as the excess of 4″ over 3″ 42‴ and took them off the times of the globes of air.[@newton1846principles, 352] By equation {{num:eq:difference-ends}} with an exact 0.3, the corrected time is {{eval:ch01.ends(ch01.corrected_time(), 4)}} s. Its quotient by the prediction is {{eval:ch01.ends(ch01.time_ratio(True), 5)}}, which holds 1.

What this signifies is that the arithmetic of ranges turns a comparison into a statement that is true or false at the precision of the inputs. As printed, the record and the law cannot be equal: no time the reading allows and no time the prediction allows give a quotient of 1. With the correction they can, and they must: the 18 thirds are the difference between the reading and the prediction, so taking them off the reading returns the prediction by construction. The agreement after the correction tests nothing about the law. The correction is a hypothesis about the table, which the globes of quicksilver cannot test, since they supplied it; Newton tested it on the globes of air, and a second height with its own release, Exper. 14, gives another check ({{ref:prob:p-exper14}}). The prediction rests in turn on Newton's 193⅓ inches, also printed without a range. How a number with no stated range enters such a judgement is a question for {{ref:sec:measured}}.
:::

::: sim
`Quantity.__add__`, `__sub__`, `__mul__`, `__truediv__` and `sqrt` in `mathematics/quantity.py` compute equations {{num:eq:sum-ends}}, {{num:eq:difference-ends}} and {{num:eq:product-ends}}, the quotient's corners and the root's ends, each end rounded outward so that the machine's own rounding cannot break the inclusion property (A0.8; {{ref:sec:reals}}). A divisor whose range holds zero, or a root's argument that may be negative, raises `IndeterminateError` (A0.11). `ch01.time_ratio` and `ch01.corrected_time` in `tools/book_figures/ch01.py` give the ranges of {{ref:ex:stpauls-check}}; `ch01.pull_over_c2` the range of h/t².
:::

## Measured numbers {#sec:measured}

Three kinds of number have entered the chapter, and their errors are of different kinds. The foot is 0.3048 m by definition; the time 3.695 s for 220 ft was computed from other numbers; the time "4" was read from a pendulum.

A *defined* number is exact by agreement. Since 20 May 2019 the second and the metre have been fixed by the caesium frequency and the speed of light,[@bipm2019si, 2.3.1] and the standard acceleration of gravity is the conventional 9.80665 m/s².[@nist2008sp811, 53 n23] Such a number has no error of its own. It acquires one only when it is written in a form that cannot hold it, which {{ref:sec:line}} takes up.

A *computed* number inherits its error from its inputs. The arithmetic of {{ref:sec:ranges}} carries their ranges through every operation, and the result's range holds the exact result whenever the inputs' ranges hold theirs.

A *measured* number is the hard case. A reading of the pendulum at St Paul's carries two kinds of error. The error of reading the scale is bounded by half the least count, as {{ref:sec:least-count}} proved. The others, the release of the table, the observer's judgement of the moment of striking, have no bound that the record states. Repeating a measurement shows them: when the same quantity is measured again and again, the readings scatter, and the scatter is the visible part of the errors that differ from one reading to the next.

Exper. 13 is such a repetition. Six globes of quicksilver fell from one height, and by {{ref:sec:analysis}} their times should be the same: the mass drops out, and the ratio of the air's density to the globe's, about one ten-thousandth for each of them, leaves F in equation {{num:eq:fall-air}} at its value for zero. The six readings are the six measurements of one time.

From n readings q₁, q₂, …, qₙ of one quantity, the best estimate is their *mean*,

q̄ = (q₁ + q₂ + … + qₙ)/n,  {#eq:mean}

the estimate the *Guide to the Expression of Uncertainty in Measurement* prescribes for repeated observations.[@jcgm2008gum, 4.2.1] Each reading departs from the mean by qₖ − q̄, and the departures, positive and negative, sum to zero, since Σ qₖ = n q̄. Their squares do not cancel. The *experimental variance* is the sum of the squared departures divided by n − 1,

s² = Σₖ (qₖ − q̄)²/(n − 1),  {#eq:variance}

and its positive square root s, the *experimental standard deviation*, measures how far a single reading typically lies from the mean.[@jcgm2008gum, 4.2.2] The divisor is n − 1 because the mean was fitted to the same readings and lies closer to them than the unknown true value does.[^n-minus-one] The mean of n readings scatters less than one reading: the *Guide* takes s²/n as the variance of the mean,[@jcgm2008gum, 4.2.3] so its standard deviation is s/√n.

[^n-minus-one]: The identity Σ (qₖ − μ)² = Σ (qₖ − q̄)² + n(q̄ − μ)², for any number μ, follows by writing qₖ − μ = (qₖ − q̄) + (q̄ − μ), squaring, and summing: the cross terms add to 2(q̄ − μ) Σ (qₖ − q̄) = 0. Take μ the true value and σ² the average of each (qₖ − μ)², so that the sum about the truth averages nσ². The sum about the mean is smaller by n(q̄ − μ)², and that term averages σ²: with eₖ = qₖ − μ, n(q̄ − μ) = Σ eₖ, and n²(q̄ − μ)² = Σ eₖ² + Σ eⱼeₖ over the pairs j ≠ k; each eₖ² averages σ², and for independent errors centred on zero each product eⱼeₖ averages zero, since whatever eₖ is, eⱼ averages zero; so n²(q̄ − μ)² averages nσ² and n(q̄ − μ)² averages σ². The sum about the mean averages (n − 1)σ², and dividing it by n − 1 gives σ² on average.

A *standard uncertainty*{{index:standard uncertainty}} σ is the uncertainty of a result "expressed as a standard deviation",[@jcgm2008gum, 2.3.1]{{chronology:gum1993}} and s/√n is the standard uncertainty that a set of repeated readings gives its mean.

::: example globes The six globes as repeated readings
The task is to find the mean time of the six globes of quicksilver and its standard uncertainty from their scatter.

The strategy is to give each printed reading a number, the midpoint of the range {{ref:ex:readings}} found for it, and to apply equations {{num:eq:mean}} and {{num:eq:variance}}. A time printed "4" becomes 4 s; "4 −", the range [3.875, 4] s, becomes 3.9375 s; "4 +" becomes 4.0625 s. The six numbers, in Newton's order, are 4, 3.9375, 4, 4.0625, 4 and 4.0625 s. Their sum is 24.0625 s, and the mean is {{eval:number(float(ch01.globe_mean()[0]), 5)}} s, which is 385/96 s exactly. The departures from it are −0.0104 s three times, −0.0729 s once and +0.0521 s twice; their squares sum to 0.01107 s², and dividing by n − 1 = 5 gives s² = 0.00221 s², so s = {{eval:number(ch01.mean_scatter(ch01.globe_times())[1], 2)}} s. The mean's standard deviation is s/√6 = {{eval:number(ch01.mean_scatter(ch01.globe_times())[2], 2)}} s.

What this signifies is that the scatter of the six is smaller than the least count. The readings were made to the nearest quarter second, and a scale that reads to a quarter second hides any scatter finer than its marks: six falls whose times differed by a twentieth of a second would mostly have been read alike. A scatter found below the least count says more about the scale than about the falls, and the reading's own error has to be counted another way.
:::

A least count gives a bound, |x − R| ≤ c/2, and a bound is the whole of what the scale states. To set it beside a scatter, the bound has to be turned into a standard deviation. The *Guide* does this by supposing that, with nothing known beyond the bound, the true value is equally likely to lie anywhere within it, a *rectangular distribution* of half-width a, and assigns the variance a²/3.[@jcgm2008gum, 4.3.7] For a reading to the nearest mark, a = c/2 and the variance is c²/12, the standard uncertainty c/√12 ≈ 0.29 c.[@jcgm2008gum, F.2.2.1]

The figure a²/3 can be found on numbers alone, without any theory of probability. Divide the interval [−a, a] into N equal cells and put one value at the middle of each, so that the values are spread evenly across the interval ({{ref:fig:cells}}). The k-th value is

xₖ = −a + (2k − 1)a/N = a(2k − 1 − N)/N,  k = 1, 2, …, N.  {#eq:cells}

Their mean is zero: the values for k and for N + 1 − k are equal and opposite. Their mean square is a²/N³ times the sum of (2k − 1 − N)², and that sum needs two older sums. The first, 1 + 2 + … + N = N(N + 1)/2, follows from writing the sum forward and backward and adding: each of the N columns adds to N + 1. The second comes from the identity (k + 1)³ − k³ = 3k² + 3k + 1: summing it from k = 1 to N, the left side telescopes to (N + 1)³ − 1, so 3 Σ k² = (N + 1)³ − 1 − 3N(N + 1)/2 − N. The right side has the factor N + 1, since −1 − N = −(N + 1): it is (N + 1)[(N + 1)² − 1 − 3N/2] = (N + 1)(N² + N/2) = N(N + 1)(2N + 1)/2. Dividing by 3,

1² + 2² + … + N² = N(N + 1)(2N + 1)/6.  {#eq:squares}

Now expand (2k − (N + 1))² = 4k² − 4(N + 1)k + (N + 1)² and sum each term: 4 N(N + 1)(2N + 1)/6 − 4(N + 1) N(N + 1)/2 + N(N + 1)². Taking out N(N + 1) leaves (4N + 2)/3 − 2(N + 1) + (N + 1) = (N − 1)/3. The sum is N(N + 1)(N − 1)/3, and the mean square of the N values is

(1/N) Σ xₖ² = a² (N² − 1)/(3N²).  {#eq:uniform-variance}

For two values, at ±a/2, it is a²/4; for sixteen, {{eval:number(float(ch01.uniform_variance(16)[1]), 4)}} a². As N grows, (N² − 1)/N² approaches 1 and the mean square approaches a²/3. The *Guide*'s variance for a rectangular distribution is the mean square of values spread evenly across the bound, in the limit of many values.

::: figure cells
{{svg:ch01.uniform_cells}}
Values spread evenly across a least count have a standard deviation that approaches a/√3. Each row is the interval from −a to a, a being half the least count, cut into N equal cells, N = 2, 4, 8 and 16 from the top; the dots are the values at the middles of the cells. The bar above each row runs from 0 to the standard deviation of its values, √((N² − 1)/(3N²)) a, written at its right. The dashed line is a/√3, the limit the bars approach.
:::

For the pendulum's quarter second, c/√12 = {{eval:number(ch01.least_count_sigma(), 3)}} s, larger than the scatter s = {{eval:number(ch01.mean_scatter(ch01.globe_times())[1], 2)}} s of {{ref:ex:globes}}. Each reading's error of reading is a separate draw from the quarter-second cell it fell in, so for six readings the variance of the mean is a sixth of one reading's, and the standard uncertainty of the mean is {{eval:number(ch01.least_count_sigma(), 3)}}/√6 = {{eval:number(ch01.globe_mean()[1], 2)}} s. The mean time of Exper. 13, as printed, is {{eval:number(float(ch01.globe_mean()[0]), 4)}} s with standard uncertainty {{eval:number(ch01.globe_mean()[1], 2)}} s.

The division by √6 is a model, and it has to be stated: it treats the six errors of reading as independent, each spread evenly over its own cell. Had the six falls taken one and the same time, every reading would have carried the same error, averaging would not reduce it, and the mean's standard uncertainty would be one reading's, {{eval:number(ch01.least_count_sigma(), 3)}} s. The printed "4 −" and "4 +" show that the falls were not all read alike, which is the ground for the independent model; the two models bracket the case, and {{ref:sec:verdict}} judges the record under both.

That figure leaves out the errors the six falls share. A table that held every pair of globes back for the same moment adds the same error to every reading, and averaging does nothing to it. Such an error is *systematic*. Newton's 18 thirds is his estimate of one, and its size is not in the scatter of the six.

The case with no least-count problem is a long run of fine readings. In 1817 Henry Kater swung a reversible pendulum, a bar with a knife edge near each end, in a room in Portland Place, London, and measured the length of the simple pendulum that beats seconds there. He made twelve sets of experiments, lettered A to M, each reduced to a vacuum and to 62 °F.[@kater1818pendulum, table of the twelve experiments]{{index:Kater, Henry}}

::: example kater-mean Kater's twelve runs
The task is to find the mean of Kater's twelve lengths and the standard uncertainty that their scatter gives it.

The strategy is equations {{num:eq:mean}} and {{num:eq:variance}} on the twelve printed lengths in inches: 39.13857, 39.13822, 39.13804, 39.13803, 39.13837, 39.13842, 39.13831, 39.13840, 39.13834, 39.13825, 39.13819 and 39.13829 ({{ref:fig:kater}}). Their mean is {{eval:number(float(ch01.kater_stats()[1]), 8)}} in, which Kater prints as 39.13829. The experimental standard deviation of one run is s = {{eval:number(ch01.kater_stats()[2], 2)}} in, and the mean's is s/√12 = {{eval:number(ch01.kater_stats()[3], 2)}} in, a little over one part in a million of the length. The largest departure of a run from the mean is {{eval:number(float(ch01.kater_stats()[4]), 2)}} in, inside the "about 0,0003 of an inch" that Kater's own survey of his sources of error allows.[@kater1818pendulum, table of the twelve experiments]

What this signifies is that the mean is known to about 4.5 × 10⁻⁵ in from the scatter alone, on the reading that the twelve runs are independent. That standard uncertainty covers the errors that changed from run to run. It does not cover the scale: the length reduced to the level of the sea is 39.13860 in by Sir George Shuckburgh's scale, the one the runs were read on, and the same pendulum measured against General Roy's scale and against Bird's Parliamentary standard gives 39.13717 and 39.13842 in, a spread of 3.7 parts in 10⁵, more than thirty times the scatter of the mean. The scatter measures the repeatability of the work, and the scales measure what an inch was.
:::

::: figure kater
{{svg:ch01.kater_runs}}
The mean of many readings is known better than any one of them. The dots are Kater's twelve lengths of the seconds pendulum, in hundred-thousandths of an inch above 39.138 in, against the letters of his twelve sets of experiments. The horizontal line is their mean. The pale band is the mean ± s, the scatter of a single run; the dark band is the mean ± s/√12, the standard uncertainty of the mean.
:::

A measured number therefore enters a computation with its best estimate and its standard uncertainty, and every statement that rests on it is a statement of probability: values far from the estimate are improbable, and how improbable depends on the errors being understood. The Newtonian constant of gravitation as CODATA recommended it in 2022 is

G = 6.674 30(15) × 10⁻¹¹ m³ kg⁻¹ s⁻²,  {#eq:G}

the digits in parentheses giving σ in the last two places, 0.000 15 × 10⁻¹¹.[@mohr2025codata] A figure printed with no uncertainty at all is a fourth case. Newton's 193⅓ inches for the first second and his 18 thirds for the table are such figures: they are statements, held with their σ unknown, and a judgement that rests on them holds only as far as they can be trusted. Printed digits are no measure of precision in general. Boyle's table of 1662, read as though each figure were good to half a unit in its last digit, departs from Boyle's own law by many times that half unit; {{ref:ch:21}} finds the table's σ from its own scatter.

::: sim
`simulation.data.measured` holds a measured figure with its σ and its source; with kind "maximum" it reads a stated bound a as a rectangular distribution, σ = a/√3 (A0.40). `KATER` in `simulation/datasets/seconds_pendulum.py` holds the twelve runs and computes the mean's σ as s/√12 on the engine's ranges. `ch01.globe_mean`, `ch01.mean_scatter` and `ch01.kater_stats` in `tools/book_figures/ch01.py` give this section's numbers, the means and variances in exact fractions and the square roots in binary64. G is the record `CODATA_2022["gravitational constant"]` in `physics/kinematics/records.py`, {{eval:ch01.written(ch01.gravitation().value, "g")}} with σ = {{eval:number(ch01.gravitation().sigma.value, 2)}} in SI units. A figure with no σ is a `stated` record, and `compare` returns "undecided" beside it.
:::

## The computer as an instrument {#sec:line}

The ranges of {{ref:sec:ranges}} were worked as if every end could be written down exactly. A computer that carries them stores each end as one of the numbers it can hold, and those numbers are the marks of a scale with a finest division, as the pendulum's quarter seconds were.

### Place value in base ten and base two

The decimal numeral 67.056, the height of St Paul's in metres, is a sum of multiples of powers of ten, one for each place:

67.056 = 6 × 10¹ + 7 × 10⁰ + 0 × 10⁻¹ + 5 × 10⁻² + 6 × 10⁻³.  {#eq:place-ten}

Each place is worth ten of the place to its right, and each digit runs from 0 to 9, one less than ten. Nothing in the scheme needs the number ten except the count of digits. With two digits, 0 and 1, and each place worth two of the place to its right, the same scheme writes every number in *base two*, or *binary*. A computer uses base two because a circuit holds two states reliably, a high voltage and a low one.

The whole part is found by taking out the largest power of two that fits, then the next: 67 = 64 + 2 + 1 = 2⁶ + 2¹ + 2⁰, so 67 = 1000011₂, the subscript marking base two. The fraction part is found by doubling. If a number x below 1 is written 0.b₁b₂b₃…₂, then 2x = b₁.b₂b₃…₂: doubling moves the point one place right, so the whole part of 2x is the first binary digit, and the fraction part of 2x has the remaining digits. Doubling 0.056 gives 0.112, so b₁ = 0; then 0.224, 0.448 and 0.896, three more zeros; then 1.792, so b₅ = 1, and the doubling goes on from 0.792. Twenty-four doublings give

67.056 = 1000011.000011100101011000000100…₂.  {#eq:height-binary}

The digits do not end. A decimal that ends can have a binary expansion that does not, and the reason is a fact about fractions.

A ruler divided into Q equal parts carries the fractions k/Q as its marks. A fraction p/q stands on a mark of that ruler whenever q divides Q, since then p/q = (pQ/q)/Q and pQ/q is a whole number. {{ref:fig:ticks}} draws the rulers for Q = 2, 3, 4, 5, 8 and 10 between 0 and 1 and marks 1/10 on each. It stands on a mark of the ruler of tenths and on no mark of the others. A number that misses every mark still lies between two neighbouring ones, and the ruler gives it a range one spacing wide.

::: figure ticks
{{svg:ch01.fraction_ticks}}
Fractions are the marks of rulers, and a ruler's spacing sets how closely it can bracket a number. Each row is a ruler from 0 to 1 divided into q equal parts, q = 2, 3, 4, 5, 8 and 10 from top to bottom, its spacing written at the left. The circle on each row is 1/10: filled on the one row where it stands on a mark, the ruler of tenths, and hollow on the rows where it falls between two marks, which then form the range that holds it.
:::

The converse needs a property of whole numbers. Let p and q be whole numbers with no common factor above 1, and among all the positive numbers of the form a p + b q, with a and b whole numbers of either sign, let d be the least. Divide p by d: p = k d + r with 0 ≤ r < d. Then r = p − k(a p + b q) is again of the form a p + b q, and it is smaller than d, so it is not positive: r = 0, and d divides p. In the same way d divides q, so d = 1, and 1 = a p + b q for some a and b. Now suppose q divides p Q. Then Q = a p Q + b q Q, a sum of two multiples of q, so q divides Q. Applied to a mark: if p/q in lowest terms equals k/Q, then p Q = k q, q divides p Q, and so q divides Q. A fraction in lowest terms therefore stands on the ruler of spacing 1/Q exactly when its denominator divides Q.

A binary numeral with m places after the point is a mark of the ruler of spacing 2⁻ᵐ, so a fraction has a binary expansion that ends exactly when its denominator in lowest terms divides some power of two. An odd prime r dividing that denominator would divide 2ᵐ = 2 × 2ᵐ⁻¹, and by the property just proved, since r shares no factor with 2, it would divide 2ᵐ⁻¹, and so on down to 2, which it cannot divide. A fraction in lowest terms has an ending binary expansion exactly when its denominator is a power of two. The height is 67.056 = 8382/125 in lowest terms, and 125 = 5³: its expansion in equation {{num:eq:height-binary}} never ends. The same holds for a tenth.

::: example tenth-binary A tenth in binary
The task is to write 1/10 in base two and to find where its digits repeat.

The strategy is the doubling rule. Double 1/10 to get 2/10: less than 1, so the first binary place is 0. Double again, 4/10, place 0; again, 8/10, place 0; again, 16/10, place 1, and 6/10 carries on. From 6/10 the doublings give 12/10 (1, leaving 2/10), 4/10 (0), 8/10 (0) and 16/10 (1, leaving 6/10). The remainder 6/10 has come back, and every doubling from here repeats the last four:

1/10 = 0.000110011001100110011…₂.  {#eq:tenth-binary}

What this signifies is that a number any schoolchild writes in two symbols has no finite form in base two. Cutting the expansion after k places gives the mark just below 1/10 on the ruler of spacing 2⁻ᵏ ({{ref:fig:ruler}}), and 1/10 lies less than one spacing above it.
:::

::: figure ruler
{{svg:ch01.binary_ruler}}
The binary ruler halves its spacing at each level, and 1/10 falls between two marks at every level. The marks from 0 to 1 are drawn to 1/64, each level half as tall as the level before; 1/10 is the dashed upright line. Below, 1/10 cut after 4, 5, 8 and 23 binary places, worked in exact fractions: each cut is the mark just below 1/10 on the ruler of that level. The 23-place cut, 838860/2²³ = 0.0999999046, is the register of {{ref:sec:patriot}}.
:::

### The float: a number and a power of two

The numbers of physics span many powers of ten: G is 6.674 × 10⁻¹¹ in SI units, and the distance to the Moon is 3.8 × 10⁸ m. A ruler with one spacing everywhere either has too coarse a spacing for G or too few marks to reach the Moon. A *logarithmic scale* places each positive number x at the distance log₁₀ x from the point for 1, so that equal lengths stand for equal ratios: every factor of ten, a *decade*, has the same length, and a fixed length on the scale is a fixed relative precision ({{ref:fig:log}}).

::: figure log
{{svg:ch01.log_scale}}
On a logarithmic scale a number's place is its common logarithm, so equal lengths are equal ratios. Top: the decades from 10⁻¹² to 10², with the dots for G = 6.674 × 10⁻¹¹ (in m³ kg⁻¹ s⁻²), 0.1 and g = 9.80665 placed by their logarithms, −10.18, −1 and 0.9915. Bottom: the decade from 1 to 10 magnified, joined to the top by dashed leaders, its marks crowding toward 10; g's dot sits at 0.9915 of the decade's length.
:::

A binary scale with the same property is a *floating-point* format. It writes a number as

x = ± (1.b₁b₂…b_{p−1})₂ × 2ᵉ,  {#eq:float-form}

a *significand* of p significant bits, the first of them 1, times a power of two with a whole-number *exponent* e. The point floats: the exponent says where it stands. The numbers with one exponent fill one *binade*, the stretch from 2ᵉ to 2ᵉ⁺¹. Inside it two neighbours differ in their last bit, whose weight is $2^{−(p−1)}$ in the significand and so $2^{e−p+1}$ on the line: the binade is a ruler of that spacing, and the spacing doubles from one binade to the next ({{ref:fig:binades}}). Divided by the size of the numbers it separates, which lie between 2ᵉ and 2ᵉ⁺¹, the spacing lies between $2^{−p}$ and $2^{−p+1}$, whatever e is: the logarithmic scale's equal relative precision, kept to within a factor of two.

::: figure binades
{{svg:ch01.binades}}
A binary floating-point format packs the same count of numbers into every binade, so its spacing doubles from one binade to the next. The toy format here has three significant bits. Between ¼ and 4 each binade holds four numbers, the marks of the first kind in the key, with the spacing written above each binade: 1/16, ⅛, ¼ and ½. Below ¼ the subnormal numbers, the marks of the second kind, carry the spacing 1/16 down to 0. The format binary64 has the same pattern with 2⁵² numbers in each binade.
:::

Near zero the format has a choice. If the leading bit must be 1, the numbers stop at the smallest one with the least exponent, ¼ in the toy format, and a gap opens between it and 0 four times as wide as the spacing just above it. The alternative fills the gap: with the exponent held at its least value and the leading bit allowed to be 0, the numbers continue down to 0 at the spacing of the binade above them. These are the *subnormal* numbers;{{index:subnormal numbers}} the numbers with leading bit 1 are the *normal* ones.

A real number between two marks of a format must be stored as one of them. The default rule of the standard described at the end of this section is the rule of the pendulum's observer: take the nearer mark. The stored number of a real x is written fl(x), and the distance from fl(x) to x is at most half the spacing, by the argument of equation {{num:eq:reading}} with the spacing as the least count.

::: example height-eight The height of St Paul's on a ruler of eight bits, by hand
The task is to store the height 67.056 m in a format with p = 8 significant bits, and to bound the error.

The strategy is to write the height as a significand and a power of two, and to round the significand at its eighth bit. From equation {{num:eq:height-binary}}, 67.056 = 1000011.000011100…₂ = 1.000011000011100…₂ × 2⁶, since moving the point six places left divides by 2⁶ = 64. The binade is the stretch from 64 to 128, and its spacing for p = 8 is $2^{6−8+1}$ = 2⁻¹ = ½ m. The first eight bits, 1.0000110₂ × 2⁶, are 67; the next mark up is 67.5. The height lies 0.056 m above 67 and 0.444 m below 67.5, so the nearer mark is 67, and fl(67.056) = 67 m on this ruler ({{ref:fig:height-bits}}). The error is 0.056 m, within half the spacing, ¼ m. Divided by the height, it is 8.4 × 10⁻⁴, within 2⁻⁸ = 3.9 × 10⁻³, the relative bound the format's binades guarantee.

What this signifies is that a floating-point number is a reading to the nearest mark, and everything {{ref:sec:least-count}} proved of readings holds of it. The stored 67 stands for the range [66.75, 67.25] m, one spacing wide, which holds the true 67.056. With p = 53, the format of the rest of this book, the same height is stored {{eval:number(-ch01.height_float()[1], 2)}} m below 67.056, and the spacing there is $2^{6−52}$ = {{eval:number(ch01.height_float()[2], 2)}} m.
:::

::: figure height-bits
{{svg:ch01.height_bits}}
A floating-point number is a reading to the nearest mark. The scale is the binade from 64 to 128 of a format with eight significant bits, drawn from 64 to 72, its marks half a metre apart. The upright line is the height of St Paul's, 67.056 m; the nearer mark is 67, and the shaded range, 67 ± ¼ m, is what the stored 67 answers for.
:::

### The unit in the last place, and the unit roundoff

The spacing of a format where a float x lies is its *unit in the last place*,{{index:ulp}} ulp(x). In binary64, p = 53, so a number between 2ᵉ and 2ᵉ⁺¹ has

ulp(x) = 2^{e−52}.  {#eq:ulp}

The ulp is the format's least count at x. Rounding to the nearer mark moves a number by at most half an ulp, and divided by the size of the number, which is at least 2ᵉ, half an ulp is at most $2^{e−53}/2^e$ = 2⁻⁵³. Every real x between the least and the greatest normal number therefore obeys the *standard model* of rounding,

fl(x) = x(1 + δ),  |δ| ≤ u = 2⁻⁵³,  {#eq:standard-model}

where u ≈ 1.11 × 10⁻¹⁶ is the *unit roundoff*.{{index:unit roundoff}} For the height, ulp(67.056) = 2⁻⁴⁶ and the relative error is {{eval:number(-ch01.height_float()[1] / 67.056, 2)}}, well inside u.

### One number in four forms

One number runs through the whole book: the standard acceleration of gravity, 9.80665 m/s², fixed by convention, exact by definition, and the conversion factor between the kilogram-force and the newton.[@nist2008sp811, 53 n23] It is a convention; the pull of the Earth at a real place differs from it by a few parts in a thousand, more at the equator and less at the poles. Here it serves as a number that appears in four forms, which must be told apart before any of them is used.

The *exact real number* is the ratio 980665/100000, which in lowest terms is 196133/20000. Its denominator, 20000 = 2⁵ × 5⁴, holds the prime 5.

The *written decimal* is the string of digits 9.80665, a name for that real number in base ten. It is exact as written, because the decimal ruler of spacing 10⁻⁵ has a mark at it.

The *float* is the number of the machine's format that stands for it. Since 196133/20000 has the factor 5 in its denominator, no mark of a binary ruler equals it, and binary64 holds the nearer of the two marks around it:

fl(9.80665) = 5520653160719109 × 2⁻⁴⁹,  {#eq:g-float}

which in decimal, its digits grouped in threes, is {{eval:ch01.exact_decimal(float(ch01.G_EXACT))}}, below the real by {{eval:number(-ch01.g_float_gap()[0], 3)}}. {{ref:fig:bits}} draws its 64 bits as the machine holds them: one bit for the sign, eleven for the exponent and fifty-two for the significand. The number lies between 2³ and 2⁴, so ulp(9.80665) = 2⁻⁴⁹ = {{eval:number(2.0**-49, 3)}}, and the real lies {{eval:number(-ch01.g_float_gap()[0] / 2.0**-49, 2)}} ulp above the stored float.

::: figure bits
{{svg:ch01.g_bits}}
The binary64 number nearest 9.80665, bit by bit, read from the machine. The first cell is the sign, 0 for positive. The next eleven hold the exponent with a bias of 1023: 10000000010₂ = 1026, so the power of two is 2³, and 9.80665 lies in the binade from 8 to 16. The last fifty-two are the significand's bits after its leading 1, which the format implies and does not store. Each kind of field is labelled above or below its cells; a cell is shaded dark where its bit is 1. Together they give 5520653160719109 × 2⁻⁴⁹, the exact decimal written beneath.
:::

The *quantity* is what the machine knows about the real number once it has stored the float: a range, with a unit. The real lies within half an ulp of fl(9.80665), and the machine records that it lies within half an ulp. The ends of a range must themselves be floats, so half an ulp either side, which lands midway between two floats, is moved outward to the float beyond. The quantity's ends are the two neighbours of the stored float ({{ref:fig:four}}): g is the range {{eval:ch01.ends(ch01.g_quantity())}} m/s², with the stored float as the value a computation uses when it needs one number.

::: figure four
{{svg:ch01.four_ways}}
The exact real, its binary64 neighbours, and the quantity that holds the real, on one line magnified ten million billion times. Positions are in units of 10⁻¹⁶ m/s² from the real number 980665/100000, which the written decimal 9.80665 names; the arrow from below points at it. The three upright marks are binary64 numbers: fl(9.80665), {{eval:number(-ch01.g_float_gap()[0] * 1e16, 3)}} below the real, and its neighbours one spacing of {{eval:number(2.0**-49 * 1e16, 4)}} to either side. The shaded bar is the quantity, which runs from the float below fl(9.80665) to the float above it and reaches across the real number.
:::

A range written on a page in the form v ± r must hold the range the machine holds. The radius is written to two significant digits, as the *Guide* recommends for an uncertainty,[@jcgm2008gum, 7.2.6] rounded up so that the written stretch [v − r, v + r], read back exactly, holds the two stored ends. With the value to seventeen figures the quantity reads {{eval:ch01.written(ch01.g_quantity())}}; to six, {{eval:ch01.written(ch01.g_quantity(), "g")}}. The proof that the written stretch holds the stored one takes three lines. Let the stored ends be l and u and the printed value m′. Every x in [l, u] has x − m′ ≤ u − m′ and m′ − x ≤ m′ − l, so |x − m′| is at most the larger of u − m′ and m′ − l; rounding that larger distance up to two significant digits gives an r′ at least as large, and then every x in [l, u] lies within r′ of m′. The comparison is made in exact fractions, since m′, l and u are all exact rationals. When the larger distance exceeds |m′|, the range holds numbers of both signs, and it is written |x| ≤ B with B the larger of |l| and |u|, rounded up.

::: sim
`decimal("9.80665", METRE_PER_SECOND_SQUARED)` in `mathematics/quantity.py` parses the string exactly, rounds it once to the nearest binary64 number, and stores that value with the ends value ∓ ulp/2, each rounded outward (A0.10, A0.8); a decimal with an exact binary form, such as 0.5, gets both ends equal to its value. `written_range` writes the radius to two digits rounded up so that the text holds the ends, proved in exact rationals in its docstring (A0.8). `ch01.binary_digits("67.056", 24)` gives the 24 places of equation {{num:eq:height-binary}}, {{eval:ch01.binary_digits("67.056", 24)}}; `ch01.height_bits`, `ch01.four_ways` and `ch01.g_bits` in `tools/book_figures/ch01.py` read this section's numbers as the book is built.
:::

### Why IEEE 754 binary64

"Floating-point numbers in binary" leaves four things open: how many bits the significand and the exponent get, how a result that falls between two floats is rounded, what happens below the smallest normal number, and whether two machines computing the same operation must agree. Before 1985 each line of computers answered these in its own way. Kahan{{index:Kahan, William}} recalled the arithmetic of the 1960s and 1970s in an interview of 1998: some machines had numbers that behaved as non-zero in a comparison and as zero in a multiplication, and "on another computer, multiplying a number by 1.0 could lop off its last four bits".[@severance1998kahan] On such machines the bound of equation {{num:eq:standard-model}} held on some and failed on others. The IEEE standard for binary floating-point arithmetic, IEEE 754,{{index:IEEE 754}} fixes all four, and this book computes in its format of 64 bits, *binary64*.{{index:binary64}}

The widths come first. Binary64 gives the exponent 11 bits and the significand 53 significant bits, 52 of them stored.[@kahan1997status, 2] Its normal numbers run from 2.2 × 10⁻³⁰⁸ to 1.8 × 10³⁰⁸, its unit roundoff is 1.11 × 10⁻¹⁶, and it carries 15 to 17 significant decimal digits.[@kahan1997status, 4] The 32-bit format has a significand of 24 bits, and in it 9.80665 rounds to {{eval:repr(ch01.binary32(9.80665))}}, too large by {{eval:number(ch01.binary32(9.80665) - 9.80665, 2)}} m/s². Over the 3.7 s of the fall from St Paul's, an error δg in g moves the predicted place by ½ δg t², which is {{eval:number(0.5 * (ch01.binary32(9.80665) - 9.80665) * 3.7**2, 2)}} m in binary32 and {{eval:number(-0.5 * ch01.g_float_gap()[0] * 3.7**2, 2)}} m in binary64, beside a least count of the height that was a fraction of a foot.

The rounding rule comes second. Every operation the standard covers, the sum, difference, product, quotient and square root among them, "must be Correctly Rounded": the result is the exact result rounded once.[@kahan1997status, 3] By default it is rounded to the nearer float, and a result exactly halfway between two floats goes to the one whose last bit is 0. At 2⁵³ = 9007199254740992 the spacing of binary64 is 2. The sum 2⁵³ + 1 lies halfway between 2⁵³ and 2⁵³ + 2, and it rounds to 2⁵³, whose significand ends in 0; 2⁵³ + 3 rounds up, to 2⁵³ + 4. Ties go down as often as up, and Kahan gives the reason: "Besides its lack of statistical bias, this choice has a subtle advantage; it prevents prolonged drift during slowly convergent iterations".[@kahan1997status, 3] As a quantity, the integer 2⁵³ + 1 is the range from 2⁵³ to 2⁵³ + 2, which holds it.

The third answer concerns the gap at zero. Below 2⁻¹⁰²² binary64 continues with the subnormal numbers, spaced 2⁻¹⁰⁷⁴ apart, down to the smallest positive number, 4.9 × 10⁻³²⁴.[@kahan1997status, 4] Take x = 3 × 10⁻³⁰⁸ and y = 2.5 × 10⁻³⁰⁸, two different normal numbers. Their difference, {{eval:number(3e-308 - 2.5e-308, 16)}}, is smaller than the least normal number and is held as a subnormal. A format that set it to zero would report x − y = 0 while x ≠ y. Kahan describes the gain: gradual underflow "got rid of the anomalous possibility that predicates X==Y and X-Y == 0.0 might disagree for finite (tiny) operands".[@severance1998kahan]

The fourth answer makes a computation reproducible. Since each operation is the exact result rounded by one fixed rule, the sum of the binary64 numbers nearest 0.1 and 0.2 is 0.30000000000000004441…, the float written {{eval:(0.1 + 0.2).hex()}} in hexadecimal, on every machine that conforms. A computation written as a fixed sequence of binary64 operations gives the same bits wherever it runs, and every figure in this book can be recomputed by any reader to the last digit; a compiler that keeps intermediate results in a wider format, or reorders a sum, changes the sequence and the result.[@kahan1997status, 4]

The standard has a history of its own. In 1976 Intel began to design a floating-point coprocessor, the i8087, and John Palmer, who managed the effort, recruited Kahan as a consultant to design its arithmetic. Meetings convened under the IEEE to bring order to the arithmetics of the new microprocessors; the second, in November 1977, drew Kahan, and with his student Jerome Coonen and the visiting professor Harold Stone he wrote a draft, called "K-C-S", which the working group p754 adopted as its basis.[@severance1998kahan] The standard was approved in 1985{{chronology:ieee754-1985}} as IEEE Std 754-1985, though by Kahan's account it had become "a de facto standard" a year before.[@severance1998kahan; @kahan1997status, 1] Kahan received the ACM's Turing Award in 1989.[@severance1998kahan] The revision of 2008 renamed the formats: the 64-bit format, called double in 1985, became binary64.[@wg14n1778, v, 6] IEEE Std 754-2019, a minor revision of the 2008 edition, was approved on 13 June 2019.[@ieee754-2019page]

With the standard, one rounding is bounded. Many roundings are another matter. The binary64 number stored for 0.1 is 3602879701896397/2⁵⁵, larger than a tenth by {{eval:number(ch01.tenth_gap()[0], 3)}} ({{ref:fig:tenth}}). Adding it to the stored 0.2 gives {{eval:repr(0.1 + 0.2)}}; adding it to a running total ten times gives {{eval:repr(ch01.running_total(0.1, 10))}}. Each addition rounds once, and the roundings accumulate. A machine that counted tenths of a second for a hundred hours shows what the accumulation can cost.

::: figure tenth
{{svg:ch01.near_one_tenth}}
The exact tenth lies between two binary64 numbers, and the range of the decimal 0.1 reaches across to hold it. Positions are in units of 10⁻¹⁸ from 1/10, marked by the arrow from below. The three upright marks are binary64 numbers: the one stored for 0.1, {{eval:number(ch01.tenth_gap()[0] * 1e18, 3)}} above the tenth, and its neighbours one spacing of {{eval:number(ch01.tenth_gap()[2] * 1e18, 4)}} to either side. The shaded bar is the quantity of the decimal 0.1, from the float below the stored one to the float above it.
:::

## A clock that ran slow {#sec:patriot}

On 25 February 1991 a Patriot missile battery at Dhahran,{{experiment:gao1992-clock}}{{chronology:gao1992-patriot}} in Saudi Arabia, failed to track an incoming Iraqi Scud{{index:Patriot missile}} and did not fire at it. The missile struck a barracks and killed twenty-eight American soldiers. A year later the United States General Accounting Office traced the failure to a number that every computation in the battery had trusted: the time since the system was switched on. The battery had been running for about a hundred hours, and its clock was a third of a second wrong.[@gao1992patriot, 1, 9, 15]

The Patriot's computer kept time by counting tenths of a second in an integer register, and to use the time in its tracking equations it multiplied the count by 1/10, held in a register 24 bits wide.[@gao1992patriot, 5] The register kept the first 23 places of equation {{num:eq:tenth-binary}} after the point and dropped the rest: it chopped, keeping the mark below. Robert Skeel{{index:Skeel, Robert}} worked out the number it held: 0.1 × (1 − 2⁻²⁰), smaller than a tenth by 0.1 × 2⁻²⁰ = {{eval:number(float(ch01.tick_loss()), 3)}} s.[@skeel1992patriot] Each tick of the clock therefore lost that much, and after n ticks the clock was behind by

Δt = n × 0.1 × 2⁻²⁰ s.  {#eq:patriot}

In one hour the clock counts 36 000 tenths, and equation {{num:eq:patriot}} gives a loss of {{eval:number(1000 * ch01.patriot_lag(1), 3)}} ms; in a hundred hours, {{eval:number(ch01.patriot_lag(100), 4)}} s. Appendix II of the GAO's report tabulates the inaccuracy after 1, 8, 20, 48, 72 and 100 hours of running, to four places of seconds.[@gao1992patriot, 15, Appendix II] Equation {{num:eq:patriot}}, worked in exact fractions and rounded to four places, reproduces {{eval:ch01.patriot_digits_agree()[0]}} of the {{eval:ch01.patriot_digits_agree()[1]}} printed figures digit for digit ({{ref:fig:patriot}}). The report gives its figures no uncertainty; they were computed from the register, and they are checked here as statements, digit by digit.

::: figure patriot
{{svg:ch01.patriot_clock}}
The time lost by the Patriot's clock grew in proportion to the hours it had run, as the chopped tenth predicts. The dots are the six inaccuracies printed in Appendix II of the GAO's report; those from 8 hours on are labelled with the shift of the radar's range gate the report gives beside them, from 55 m after eight hours to 687 m after a hundred. The straight line is equation {{num:eq:patriot}}, n tenths times 0.1 × 2⁻²⁰ s, worked in exact fractions; it passes through every dot. The shaded stretch begins at 20 hours, past which the report finds that the range gate missed the Scud; the battery at Dhahran had run for about 100.
:::

A third of a second appears small. A Scud flew at about Mach 5, 3750 miles an hour by the report's figure, and the radar looked for it where its last detected position and its velocity said it would next be.[@gao1992patriot, 5–6] The report gives the shift of that predicted place, the range gate, as 687 m after 100 hours. Analysis of data from Israeli batteries had shown a shift of 20 % after 8 hours, and the Patriot Project Office stated that the system does not track a Scud when the shift reaches 50 %: past about 20 hours of continuous running, the radar looked in the wrong place.[@gao1992patriot, 7–8]

Tracking depends on the time between two radar pulses, a difference of two clock readings, and a clock that runs slow by a steady fraction, here 2⁻²⁰, makes every interval short by that same fraction: about a microsecond in a second, which is harmless. Skeel found what had made the error count. The software had been patched to convert the clock more accurately, and the patch reached some of the places in the program that needed it and missed others. One pulse's time was converted the old way and the other's the new way, and, in Skeel's words, "the error no longer cancelled".[@skeel1992patriot] The difference of two readings carried the whole error of one of them.

::: sim
[The Patriot's clock at Dhahran](preset:PATRIOT_CLOCK) holds the tenth in 23 binary places with `Scene.set_clock_register` and runs a Scud and its range gate side by side for 100 hours; the GAO's figures are the record `PATRIOT` in `simulation/datasets/patriot.py`, held as `stated` records with no σ (A0.40). At the report's 3750 miles an hour, {{eval:number(ch01.scud_metres_per_second().value, 5)}} m/s, the gate's shift after 100 hours is {{eval:number(ch01.scud_metres_per_second().value * ch01.patriot_lag(100), 4)}} m, against the 687 m the report prints; the report does not say which speed its column assumed.
:::

The register erred in one direction at every tick, so its error grew in proportion to the count. A clock that rounds to nearest and adds its step to a running total, t ← t + d with d the stored tenth, errs in both directions, and its error can be bounded. Let $s_k$ be the total after k additions and $E_k$ = $s_k$ − k d its accumulated rounding, with E₀ = 0. The k-th addition rounds the exact sum $s_{k−1}$ + d, and by equation {{num:eq:standard-model}} it moves it by at most u times its size, which is at most k d + $|E_{k−1}|$. So

|E_k| ≤ |E_{k−1}| + u (k d + |E_{k−1}|) = (1 + u)|E_{k−1}| + u k d.  {#eq:sum-step}

Applying equation {{num:eq:sum-step}} n times, each earlier term is multiplied by 1 + u once for each later addition, and since every factor (1 + u)ⁿ⁻ᵏ is at most (1 + u)ⁿ,

|E_n| ≤ u d Σₖ₌₁ⁿ k (1 + u)ⁿ⁻ᵏ ≤ (1 + u)ⁿ u d n(n + 1)/2.  {#eq:sum-bound}

The last factor is close to 1: multiplying out (1 + u)ⁿ gives, for each k, the term uᵏ once for each way of choosing k of the n factors, at most nᵏ ways, so (1 + u)ⁿ ≤ 1 + nu + (nu)² + … = 1/(1 − nu), which for every n below 10¹¹ exceeds 1 by less than 1.2 × 10⁻⁵. The bound grows as the square of the number of steps. At n = 3.6 × 10⁶, a hundred hours of tenths, it is {{eval:number(ch01.sum_bound(3600000), 2)}} s. The loop run in binary64 is off from n/10 by {{eval:number(ch01.clock_rows()[1], 2)}} s, inside the bound because roundings of opposite sign partly cancel; the stored tenth's own excess over 1/10 adds n × 5.6 × 10⁻¹⁸ s, 2 × 10⁻¹¹ s, which is far smaller. A clock that computes t = n × d rounds once, however large n is ({{ref:fig:clocks}}).

::: figure clocks
{{svg:ch01.three_clocks}}
Three clocks counting tenths of a second accumulate their errors at three rates. The errors are drawn on logarithmic scales, each worked against the exact count n/10 in fractions. The straight line rising from the left is the Patriot's register, n × 0.1 × (1 − 2⁻²⁰), which loses 9.5 × 10⁻⁸ s at every tick, in proportion to n. The line with dots is binary64 with 0.1 added to a running total n times; its error grows faster than n, as equation {{num:eq:sum-bound}} allows, and reaches {{eval:number(ch01.clock_rows()[1], 2)}} s at 3.6 million tenths. The shaded band is the range of the product n × 0.1, with 0.1 held as the quantity of {{ref:fig:tenth}}: its value is exact at every checkpoint, and its range grows as n times that of 0.1, to {{eval:number(ch01.clock_rows()[3], 2)}} s to either side at 3.6 million. The key names the three.
:::

::: example patriot-range The clock after a hundred hours, as a range
The task is to find what the Patriot's clock would have shown after 100 hours had its register kept its tenth as a range.

The strategy is to hold both marks of the 23-place ruler around 1/10, the one the register kept and the one above it, and to multiply the count by that range. The marks are 838860/2²³ and 838861/2²³ s, a range one spacing, 2⁻²³ s, wide that holds 1/10 exactly ({{ref:fig:ruler}}). A hundred hours is n = 3 600 000 tenths, a whole number held exactly. By equation {{num:eq:product-ends}} with both factors positive, the product's ends are n times each end: the clock reads {{eval:ch01.ends(ch01.chopped_clock(100), 12)}} s, written {{eval:ch01.written(ch01.chopped_clock(100), ".9g")}}. The exact time, 360 000 s, lies inside.

What this signifies is that the range itself states that the clock could be wrong by nearly half a second, and a tracking program reading it would have known its time to no better than the Scud's flight over several hundred metres. With the tenth entered as the binary64 quantity of {{ref:fig:tenth}}, the same product carries the range ± {{eval:number(ch01.clock_rows()[3], 2)}} s. In each case the number carries its error with it, and a reader of the number can see how far to trust it.
:::

{{ref:fig:clock-applet}} runs such a clock in the browser on the same arithmetic. With a step of 0.125 s or 1/64 s, both binary fractions, the running sum keeps perfect time for a million steps, since every partial sum is itself a binary64 number. With 0.1 s or 0.01 s it drifts at once.

::: figure clock-applet
{{applet:ch01.clock}}
A clock stepping by dt keeps exact time only when dt is a binary fraction; choose the step and the number of steps, and compare the clocks. The readout gives the exact time, the running binary64 sum with its error, the product n × dt with its range, and whether that range holds the exact time, compared in exact rationals. The chart draws how the errors grow with the number of steps: a line for the sum, a band for the product's range, and dots for the product's error, which sit on the floor of the chart when they are zero.
:::

::: sim
The scene's clock is the product n × dt, worked out afresh at each step (A0.22), so it rounds once at any n. `ch01.three_clocks` in `tools/book_figures/ch01.py` runs the three clocks to 3.6 × 10⁶ tenths and compares each with n/10 in `fractions.Fraction`; the range drawn is `n * decimal("0.1", SECOND)`, `ch01.chopped_clock` the product with the 23-place range, and `ch01.sum_bound` evaluates equation {{num:eq:sum-bound}}.
:::

## Knowing a number by its bounds {#sec:reals}

Every answer so far has had one shape. The time of a fall is known by the two ends of a reading; a tenth is held between two marks of a binary ruler; 9.80665 is known by the two floats around it. In each case a number nobody can write down exactly is known by bounds that can be written. Whether that is a sound way to know a number, and what number the bounds then fix, is a question much older than the computer.

The Greek geometers met it first, with lengths. The diagonal of a square and its side have no common measure: no fraction p/q is the ratio of the one to the other, since p² = 2q² would make p² even, so p even (an odd number's square is odd), p = 2p′; then q² = 2p′², and q is even too. Halving both gives a smaller pair q, p′ with the same property, and whole numbers cannot be halved for ever, so no such fraction exists. A ratio that no fraction states can still be compared with every fraction, and found larger than some and smaller than others. Book V of Euclid's *Elements* defines when two ratios of magnitudes are the same; an anonymous scholium to the book, perhaps by Proclus, reports that "some say" it is "the discovery of Eudoxus, the teacher of Plato".{{index:Eudoxus}}[@euclid1908elements, 112] In Heath's translation, Definition 5 reads:

> Magnitudes are said to be in the same ratio, the first to the second and the third to the fourth, when, if any equimultiples whatever be taken of the first and third, and any equimultiples whatever of the second and fourth, the former equimultiples alike exceed, are alike equal to, or alike fall short of, the latter equimultiples respectively taken in corresponding order.[@euclid1908elements, V Def. 5, 114]

In modern notation, with a, b, c and d the four magnitudes and m and n any positive whole numbers, the ratios a : b and c : d are the same when

m a > n b ⇔ m c > n d,  {#eq:eudoxus}

and likewise with = and with < in place of >. Read on the number line, m a > n b says that the ratio a/b exceeds the fraction n/m. Two ratios are the same when every fraction falls on the same side of both: a ratio is fixed by which marks of every ruler lie below it and which above. The mapping keeps the comparison with all fractions. It reinterprets what is compared: Euclid compares magnitudes of one kind and nowhere calls a ratio a number. What the modern form adds is the ratio as a point of a line of numbers, on which arithmetic can be done. Heath, in his note on the definition, sets it beside Dedekind's theory below and finds "an exact correspondence, almost coincidence".[@euclid1908elements, 124]

Archimedes{{index:Archimedes}} carried such bounds through a long computation, in Proposition 3 of *Measurement of a Circle*. In Heath's translation:

> The ratio of the circumference of any circle to its diameter is less than 3 1/7 but greater than 3 10/71.[@archimedes-circle, Prop. 3, 93]

::: example archimedes-table Archimedes's table of doublings
The task is to follow Archimedes's bounds on the ratio of circumference to diameter through his four doublings of the hexagon, and to see that every rounding he made kept its bound on the safe side.

The strategy is his.{{chronology:archimedes-circle}} He drew regular polygons outside and inside a circle, starting from the hexagon and doubling the number of sides four times to 96 ({{ref:fig:archimedes}}). The circle's circumference lies between the two perimeters. For the outer polygons he bounds the ratio of the circle's radius to the polygon's half-side from below; for the inner ones he bounds the ratio of a chord to the side it subtends from above. Both ratios are, in modern terms, the *cotangent* of half the angle a side subtends at the centre (in a right triangle, the cotangent of an angle is the side next to it divided by the side opposite); for n sides that half-angle is 180°/n, and the ratio is cot(180°/n), and each doubling takes the bound at n sides to one at 2n by the theorem that the bisector of an angle of a triangle divides the opposite side in the ratio of the sides about the angle.[@archimedes-circle, 94–98] He starts from 265/153 < √3 < 1351/780, with no word on how he found them,[@archimedes-circle, 93–95] and at every stage replaces a square root by a fraction on the safe side. The table gives his figures as Heath prints them, each beside the cotangent it bounds, worked to seven places.

| Sides | Outside: radius to half-side, more than | cot(180°/n) | Inside: chord to side, less than |
|---|---|---|---|
| 6 | 265 : 153 = {{eval:ch01.arch(0, 1)}} | {{eval:ch01.arch(0, 2)}} | 1351 : 780 = {{eval:ch01.arch(0, 3)}} |
| 12 | 571 : 153 = {{eval:ch01.arch(1, 1)}} | {{eval:ch01.arch(1, 2)}} | 2911 : 780 = {{eval:ch01.arch(1, 3)}} |
| 24 | 1162⅛ : 153 = {{eval:ch01.arch(2, 1)}} | {{eval:ch01.arch(2, 2)}} | 1823 : 240 = {{eval:ch01.arch(2, 3)}} |
| 48 | 2334¼ : 153 = {{eval:ch01.arch(3, 1)}} | {{eval:ch01.arch(3, 2)}} | 1007 : 66 = {{eval:ch01.arch(3, 3)}} |
| 96 | 4673½ : 153 = {{eval:ch01.arch(4, 1)}} | {{eval:ch01.arch(4, 2)}} | 2016⅙ : 66 = {{eval:ch01.arch(4, 3)}} |

Every outer figure lies below the cotangent and every inner one above it, at each of the five stages. Where he simplified a ratio along the way (5924¾ : 780 to 1823 : 240, 3661 9/11 : 240 to 1007 : 66), he chose the new terms so that the bound stayed on its side. From the last row, the outer 96-gon's perimeter is to the diameter less than 96 × 153 : 4673½ = 14688 : 4673½, and, since the diameter is the hypotenuse of the right triangle on the chord and the side, the diameter is to the side less than 2017¼ : 66, 2017¼ being Archimedes's bound from above on √(2016⅙² + 66²), so the inner 96-gon's perimeter is to the diameter more than 96 × 66 : 2017¼ = 6336 : 2017¼.

What this signifies is that the proposition is a range, [223/71, 22/7], of width 1/497 = 0.002012, that holds π = 3.141593, computed with every rounding moved away from the number it bounds. Archimedes's two statements, "less than" and "greater than", become the two ends of one range; his ratio of circumference to diameter becomes the real number π; his choice of 265/153 and 1351/780 for √3 carries over unchanged as the rule this section proves below.
:::

::: figure archimedes
{{svg:ch01.archimedes_bounds}}
Archimedes's bound on π is a range, proven by polygons. Left: a circle between an inscribed hexagon, whose perimeter is 3 diameters, and a circumscribed one, 2√3 = 3.46 diameters; Archimedes doubled the sides four times, to 96. Right: the range he proved, from 3 10/71 = 3.140845 to 3 1/7 = 3.142857, the ratios his 96-gons gave, 6336 : 2017¼ = 3.140910 and 14688 : 4673½ = 3.142827, and π = 3.141593, dashed, inside both. The positions are worked in exact fractions.
:::

Richard Dedekind{{index:Dedekind, Richard}} made the bracketing a definition. Lecturing on the calculus at the Polytechnic in Zürich in the autumn of 1858, he found that he could prove the theorem that a quantity which grows without exceeding a bound approaches a limit only by appeal to geometric intuition, and he resolved to find "a purely arithmetic and perfectly rigorous foundation for the principles of infinitesimal analysis". He succeeded, by his own date, on 24 November 1858, and published the result in 1872 as *Stetigkeit und irrationale Zahlen*.[@dedekind1901essays, 1–3]{{chronology:dedekind-1872}} A *cut* is any division of the rational numbers into two classes A₁ and A₂ such that every number of A₁ is less than every number of A₂. Every rational number produces a cut, and some cuts are produced by none. For a positive integer D that is no square, put into A₂ every positive rational whose square exceeds D, and into A₁ every other rational. No rational has the square D, and neither class has an extreme member: for any positive x in A₁, the number

y = x(x² + 3D)/(3x² + D)  {#eq:dedekind}

is larger than x and still has its square below D.[@dedekind1901essays, 13–15] Both take a line of algebra: y − x = 2x(D − x²)/(3x² + D), positive since x² < D; and multiplying out gives D(3x² + D)² − x²(x² + 3D)² = (D − x²)³, so D − y² = (D − x²)³/(3x² + D)², positive too. With D = 2 and x = 7/5 = 1.4, equation {{num:eq:dedekind}} gives y = 1393/985 = 1.4142132, whose square falls short of 2 by 1.03 × 10⁻⁶. Dedekind's step is then a definition: "Whenever, then, we have to do with a cut (A₁, A₂) produced by no rational number, we create a new, an irrational number α, which we regard as completely defined by this cut".[@dedekind1901essays, 15] The real number √2 is the cut: the set of fractions below it and the set above. Every range of rationals [a, b] with a in A₁ and b in A₂ holds it.

Two other constructions appeared in the same year. Georg Cantor{{index:Cantor, Georg}} built a real number from a sequence of rationals whose terms come closer together than any positive rational from some index on.[@cantor1872ausdehnung, 123–124]{{chronology:cantor-1872}} Charles Méray{{index:Méray, Charles}} had published an arithmetic theory of the irrational numbers on the same plan in 1869, the earliest rigorous one in print, which was not recognised at the time.[@oconnor-meray] Eduard Heine{{index:Heine, Eduard}}{{chronology:heine-1872}} published a full account of numbers built this way in 1872, mainly from ideas, his preface says, that he had received by word of mouth from Karl Weierstrass{{index:Weierstrass, Karl}}, and from Cantor's sequences (our translation).[@heine1872elemente, 172–173] In 1888 Dedekind set his own theory beside "the two theories, different from it and from each other, which have been proposed by Weierstrass and G. Cantor, and which likewise are perfectly rigorous".[@dedekind1901essays, 36]

Nested intervals came into the argument through Cantor in 1874.{{chronology:cantor-1874}} To prove that any given sequence of real numbers misses some number in every interval, he built intervals each of which encloses all those that follow it (our translation), and found a number in all of them that is no term of the sequence.[@cantor1874eigenschaft, 260–261] The principle he used, that a sequence of closed intervals each inside the one before has a point in all of them, is the property of the line that decimal expansions rest on: √2 lies in [1, 2], in [1.4, 1.5], in [1.41, 1.42], and in every interval of the sequence, and it is the one number that does ({{ref:fig:nested}}).

::: figure nested
{{svg:ch01.nested_root_two}}
The square root of 2 is the one point in a sequence of nested intervals, one decimal digit to each. Each row is an interval drawn at the scale that gives it the same width: [1, 2], [1.4, 1.5], [1.41, 1.42], [1.414, 1.415] and [1.4142, 1.4143], each a tenth of the one above, the dashed lines marking which tenth. The upright mark, √2 = 1.414213562373…, lies inside every one.
:::

The principle holds on Dedekind's line, and a few lines prove it. Dedekind took the continuity of the line to be the statement that every cut of the real numbers is produced by exactly one real number α, the greatest of the lower class or the least of the upper.[@dedekind1901essays, 20] Let [a₁, b₁], [a₂, b₂], … be closed intervals, each inside the one before. Put into the lower class every x that lies below some aₙ, and into the upper class every other number. Every bₘ is in the upper class, since each aₙ is at most bₘ (for n ≤ m because aₙ ≤ aₘ ≤ bₘ, for n > m because aₙ ≤ bₙ ≤ bₘ), and every member of the lower class lies below some aₙ and so below every member of the upper. The cut is produced by one number α. It cannot be the greatest of the lower class: a number below some aₘ has a larger number, halfway to aₘ, still below it. So α is the least of the upper class. Being in the upper class, α is at least every aₙ; being its least member, α is at most every bₘ. It lies in every interval. If the widths bₙ − aₙ shrink below any positive bound, it is the only such number, since two numbers in every interval would hold the widths above the distance between them.{{index:nested intervals}}

The binary rulers make this concrete, and with it the passage from the machine's discrete numbers to the continuous line. Fix a positive real x, and for each precision p take the bracket of floats with p significant bits around it. A ruler of p + 1 bits has every mark of the ruler of p bits and one more between each pair, so each bracket lies inside the one before, and its width, the spacing $2^{e−p+1}$ of x's binade, halves at each step. By the theorem x is the one number inside every bracket: the real line is what the floats become as their precision grows without end, and each finite precision leaves x known to within one spacing. Binary64 stops at p = 53, and the quantity of {{ref:sec:line}}, from the float below fl(x) to the float above, holds its bracket.

Archimedes did by hand what the machine must do at every step: carry a pair of bounds through a computation and, at each operation, choose the result's bounds on the side that keeps the bracket true. The rule was found twice, independently, in 1958. Teruo Sunaga{{index:Sunaga, Teruo}}{{chronology:sunaga-1958}} began from the computation of √2: "the figure 1 here denotes the interval [1, 2] which contains all the real numbers from 1 to 2. Similarly, the numeral 1.4 denotes the interval [1.4, 1.5], 1.41 denotes [1.41, 1.42], etc."[@sunaga1958theory, 29–30] He drew the conclusion that "the concept of an interval is more fundamental than that of a real number", and carried it into physics: it is better to say "A body exists in interval X when time is in interval T".[@sunaga1958theory, 30] A rounded numeral such as 1.414, he wrote, "should be regarded as denoting the interval [1.4135, 1.4145]" ({{ref:fig:line}}).[@sunaga1958theory, 30] Ramon Moore{{index:Moore, Ramon E.}}, by his own later account as E. R. Hansen reports it, conceived interval arithmetic in the spring of 1958 and published *Interval Analysis* in 1966{{chronology:moore-1966}}, the book with which, in Hansen's words, interval analysis "is often said to have begun".[@hansen2001moore; @moore1966interval]

::: figure line
{{svg:ch01.number_line}}
A written decimal read as a range, at two magnifications. Top: the line from 0 to 3, marked in tenths; the shaded bar above it is the numeral 1.4 read as [1.4, 1.5], radius 0.05, and the short upright mark below it is √2 = 1.41421…, inside the bar. Bottom: the stretch from 1.4130 to 1.4150, magnified a thousand times and joined to the top line by dashed leaders; the shaded bar is the rounded numeral 1.414 read as [1.4135, 1.4145], radius 0.0005, with √2 still inside.
:::


The rule is *outward rounding*:{{index:outward rounding}} a computed lower end is rounded down, to the mark at or below it, and a computed upper end is rounded up, to the mark at or above it. Every rounding of a bound then moves it away from the number it bounds, and the inclusion property of {{ref:sec:ranges}} survives the machine. The proof is one line for each end. If the exact lower end is L and the stored lower end is the mark at or below L, the stored end is at most L, which is at most every value the range must hold; the upper end is the mirror image. A machine that rounds to nearest can reach the same marks: the nearest float s to an exact end lies within half a spacing of it, so the float one step below s lies below the exact end, and one step above s lies above it. One step down from a computed lower end and one step up from a computed upper end give floats that hold the exact ends.

::: example outward-time Galileo's time on a ruler of eight bits, rounded outward
The task is to compute the time to fall 220 ft, t = 1 s × √(2640 in / 193⅓ in), on the eight-bit ruler of {{ref:ex:height-eight}}, with every end rounded outward, and to check that the range holds the exact value.

The strategy is to carry the two ends separately through the quotient and the root. The exact quotient is 2640 × 3/580 = 13.6551…, in the binade from 8 to 16, where eight bits give the spacing 2⁻⁴ = 1/16. Its marks below and above are {{eval:float(ch01.outward_chain()[0][0])}} and {{eval:float(ch01.outward_chain()[0][1])}}, so the quotient's range is [{{eval:float(ch01.outward_chain()[0][0])}}, {{eval:float(ch01.outward_chain()[0][1])}}]. The square root rises, so by {{ref:sec:ranges}} the root lies between the roots of the two ends: √13.625 = 3.6912… and √13.6875 = 3.6997…. These lie in the binade from 2 to 4, spacing 2⁻⁶ = 1/64. Rounding the lower root down gives 236/64 = {{eval:float(ch01.outward_chain()[1][0])}}, and rounding the upper root up gives 237/64 = {{eval:float(ch01.outward_chain()[1][1])}}. The time is the range [{{eval:float(ch01.outward_chain()[1][0])}}, {{eval:float(ch01.outward_chain()[1][1])}}] s ({{ref:fig:outward}}).

What this signifies is that the range holds the exact time, {{eval:number(ch01.outward_chain()[2], 6)}} s, although no step was exact: each rounding moved an end outward, and the inclusion property held at every step. The range also holds Galileo's 3″ 42‴ = 3.7 s; eight bits cannot tell the law's time from Galileo's figure. In binary64 the same chain gives {{eval:ch01.written(ch01.predicted_time(220))}}, a range 10¹³ times narrower, which still holds the exact time and excludes 3.7 s.
:::

::: figure outward
{{svg:ch01.outward_root}}
A range rounded outward at every step still holds the exact value. The scale is the binade from 2 to 4 of a format with eight significant bits, its marks 1/64 apart and labelled as sixty-fourths. The shaded range is Galileo's time for 220 ft computed on this ruler, its lower end rounded down and its upper end rounded up at each step. The solid upright line is the exact time; the dashed line is 3″ 42‴, 3.7 s, inside the same range.
:::

A quantity of this kind is a *scalar*: one number with its range and its unit, such as a time, a mass or the length of a path. {{ref:ch:3}} builds a vector from scalars, one for each axis of a frame, and a scalar times a vector multiplies each component by the scalar, by the corner rule of equation {{num:eq:product-ends}} rounded outward. A time t = 0.1 s, held as the decimal's quantity, times a velocity v = (3, 4) m/s, whose components are exact, gives a displacement whose components are {{eval:ch01.written(ch01.scaled_velocity()[2][0])}} and {{eval:ch01.written(ch01.scaled_velocity()[2][1])}}. The second is the range of t scaled by 4, a power of two, so its ends are exact multiples of t's; the first is t scaled by 3, whose corner products round and move outward.

::: sim
`Quantity.__add__`, `__mul__`, `__truediv__` and `sqrt` in `mathematics/quantity.py` compute equations {{num:eq:sum-ends}} and {{num:eq:product-ends}} and the quotient's and the root's corners, each end rounded outward; the proofs stand in their comments (A0.8). The step is saved where Knuth's TwoSum or Dekker's TwoProduct, which recover a rounding's error exactly, shows that the rounding already went outward. `ch01.outward_chain` and `ch01.toy_round` in `tools/book_figures/ch01.py` work the eight-bit example in exact fractions; `ch01.predicted_time` the binary64 one.
:::

## True, false or undecided {#sec:verdict}

The chapter opened on a comparison: the globes of quicksilver took "4" seconds, and Galileo's theory gave 3″ 42‴. With the readings as ranges, the prediction as a computed range, and the mean as a measured number with its standard uncertainty, the comparison can now be made, and its result has three possible values.

A statement about numbers known only by ranges, such as "x < y" with x in [$l_x$, $u_x$] and y in [$l_y$, $u_y$], is *true* when every pair of values the ranges allow satisfies it, *false* when no pair does, and *undecided* otherwise.{{index:decision rule}} The definition says what can be concluded: a true statement holds of the exact numbers whatever they are, since they lie in the ranges; a false one fails of them; an undecided one may go either way, and only narrower ranges can settle it.

For "x < y" the rule reduces to two comparisons of ends, and the proof is short:

"x < y" true ⇔ u_x < l_y,   "x < y" false ⇔ l_x ≥ u_y.  {#eq:decide-less}

If $u_x$ < $l_y$, then every allowed x is at most $u_x$ and every allowed y at least $l_y$, so x ≤ $u_x$ < $l_y$ ≤ y: the statement holds for every pair. Conversely, if it holds for every pair, it holds for the pair x = $u_x$, y = $l_y$, both allowed, so $u_x$ < $l_y$. In the same way, if $l_x$ ≥ $u_y$ then x ≥ $l_x$ ≥ $u_y$ ≥ y for every pair, and no pair satisfies x < y; and if no pair does, the allowed pair x = $l_x$, y = $u_y$ fails it, so $l_x$ ≥ $u_y$. Every other case leaves some pair that satisfies the statement and some that does not ({{ref:fig:decide}}).

::: figure decide
{{svg:ch01.decision_cases}}
The verdict on x < y depends only on the ends of the two ranges. In each pair the upper bar is the range of x and the lower the range of y, with their ends written at the right. Top: x's upper end lies below y's lower end, and every pair of values satisfies x < y. Middle: x's lower end is at or above y's upper end, and no pair does. Bottom: the ranges overlap, some pairs satisfy x < y and some do not, and the verdict is undecided.
:::

Equality is the hardest statement to make true. "x = y" holds for every pair only when both ranges are the same single point, and it fails for every pair exactly when the ranges are disjoint. Two quantities {{define:agrees|agree}} when their ranges overlap, each one's lower end at or below the other's upper end:

l_a ≤ u_b  and  l_b ≤ u_a.  {#eq:agree}

Agreement is the test that equality is not false. Disjoint ranges prove that the numbers they stand for differ, since each range holds its own number. Overlapping ranges show that the computation found no difference at its precision. The sum 0.1 + 0.2 shows the two tests apart. In binary64 the comparison 0.1 + 0.2 == 0.3 is false: the sum is {{eval:repr(0.1 + 0.2)}} and the stored 0.3 is 0.299999999999999988898. As quantities, the decimal 0.1 plus the decimal 0.2 is the range {{eval:ch01.ends(ch01.tenths_summed()[0])}}, and the decimal 0.3 is {{eval:ch01.ends(ch01.tenths_summed()[1])}}. The ranges overlap, so the two agree, and both hold the exact 3/10 ({{ref:fig:agree}}).

::: figure agree
{{applet:ch01.agree}}
Binary64's == and the agreement of ranges give different verdicts on the same sums; type three decimals a, b and c and compare them. The readout sets the floating-point test a + b == c beside the agreement of the quantity a + b with the quantity c, and checks in exact rationals that the sum's range holds the exact sum of the two decimals as written.
:::

A measured number has a standard uncertainty in place of a range, and the rule takes a statistical form. A prediction P is compared with a measurement m of standard uncertainty σ by their separation in standard uncertainties, z = |P − m|/σ; when the prediction is itself a range, the least z the range allows is taken. The two *agree* when the least separation is at most 3σ, *disagree* when it exceeds 5σ, and stand *in tension* between ({{ref:fig:verdicts}}). For a normal distribution, the bell-shaped spread that the sum of many small independent errors takes, a deviation beyond 3σ in either direction has a probability of 0.27 %, and one beyond 5σ in a given direction about 3 in 10⁷, the threshold physics asks before it announces a discovery; {{ref:ch:C}} derives both ({{ref:sec:C/coverage}}). Each verdict of this kind is labelled statistical: a measurement proves no range, and a separation beyond 5σ makes agreement improbable without excluding it.

::: figure verdicts
{{svg:ch01.verdicts}}
A prediction is judged by how many standard uncertainties its range lies from a measurement. The axis counts σ, with the measured value at zero on the dashed line; the shaded bands are the stretches of agreement (within 3σ), tension (3σ to 5σ) and disagreement (beyond 5σ), each named above. Each bar is a prediction's range, labelled at its left with its verdict and the least separation the range allows. The figure illustrates the rule and holds no measured figure.
:::

::: example judged-1710 Exper. 13 judged
The task is to judge the record of 1710 against the law of the square root, by ranges and by standard uncertainties, before and after Newton's correction of 18 thirds.

The strategy is to apply equation {{num:eq:decide-less}} to the ranges of {{ref:ex:stpauls-check}}, and the rule in σ to the mean of {{ref:ex:globes}}. By ranges, the reading "4" is [3.875, 4.125] s and the prediction {{eval:ch01.written(ch01.predicted_time(220))}}; the upper end of the prediction lies below the lower end of the reading, so "the prediction is less than the reading" is true, and "the reading equals the prediction" is false. After the correction the reading is {{eval:ch01.ends(ch01.corrected_time(), 4)}} s, which holds the prediction: equality is undecided, and the ranges agree. By standard uncertainties, the mean of the six readings is {{eval:number(float(ch01.globe_mean()[0]), 4)}} s with σ = {{eval:number(ch01.globe_mean()[1], 2)}} s, and the prediction lies {{eval:number(ch01.globe_verdict().least, 3)}}σ below it: the verdict is "{{eval:ch01.globe_verdict().verdict}}". Under the model of one error shared by the six readings, σ = {{eval:number(ch01.least_count_sigma(), 3)}} s, the separation is {{eval:number((float(ch01.globe_mean()[0]) - ch01.predicted_exact(220)) / ch01.least_count_sigma(), 2)}}σ, in tension. With 0.3 s taken off, the separation is {{eval:number(ch01.globe_verdict(True).least, 2)}}σ, and the verdict is "{{eval:ch01.globe_verdict(True).verdict}}" ({{ref:fig:verdict-1710}}).

What this signifies is that the record as printed contradicts the law at the precision of its readings: by ranges, with no model of the errors at all, and in σ under either model of the errors of reading. Newton's correction removes the contradiction by construction. His 18 thirds are the difference 4″ − 3″ 42‴ itself, inferred from these globes on the assumption that the law holds and laid on the table; taken off the same globes, they return the law's time, and the separation that remains is the mean's excess over 4 s plus the gap between 3.7 s and the exact {{eval:number(ch01.predicted_exact(220), 4)}} s. The agreement after the correction therefore tests nothing, and its verdict "agrees" says only that the arithmetic is consistent. The record of 1710 cannot by itself establish the law; given the law, it measures the table's delay. A test of the law needs a delay found some other way, or a second height released the same way.
:::

::: figure verdict-1710
{{svg:ch01.verdict_1710}}
The mean time of Exper. 13 lies far from the law's prediction as printed, and close to it once Newton's 18 thirds are taken off. Each row is the mean of the six readings, the dot, with bands of 1, 3 and 5 standard uncertainties, darkest at 1σ; the upper row is the mean as printed, the lower the mean less 0.3 s. The dashed upright line is the time the law of the square root predicts for 220 ft from Newton's 193⅓ inches in the first second.
:::

::: sim
`agrees(a, b)` in `mathematics/quantity.py` is equation {{num:eq:agree}}, computed as whether the range of a − b holds zero, and `==` between two quantities raises an error (A0.9). `simulation.data.compare` returns the verdict in σ and the least separation (A0.40); `ch01.globe_verdict` in `tools/book_figures/ch01.py` applies it to the mean of Exper. 13, and `ch01.decide_less` is equation {{num:eq:decide-less}}. A run is validated in the sense of the overlap: its ranges overlap the calculator's at every step (A0.29), and a run whose ranges separate has broken an error bound, which stops it.
:::

### What a range cannot know

A range holds the exact value, and that is the whole of its promise. It does not promise to be narrow, and it does not record where it came from.

Take x = 2 ± 0.1 m. One number less itself is zero whatever its range, so x − x is exactly 0 m. Now form y = x × 1, which has the same value and the same range, and compute y − x. Arithmetic one operation at a time sees two quantities, each anywhere within its range, and returns a range holding every difference they allow, written {{eval:ch01.written(ch01.dependency()[1]).replace('|x|', '|y − x|')}}: the radius is larger than the value, zero, and the range is written as a bound on the size of the number. The verdict on "y − x = 0" is undecided, although the exact answer is 0, because nothing in a range records that y was made from x. This is the *dependency problem* of interval arithmetic,{{index:dependency problem}} the price of an arithmetic that works one operation at a time.[@moore1966interval] The same effect turns (0.1 + 0.2) − 0.2 into {{eval:ch01.written(ch01.tenths_summed()[2])}}, a range {{eval:number(ch01.tenths_summed()[2].radius / ch01.tenth().radius, 2)}} times as wide as that of the 0.1 it began from.

A range can also hold the truth and be too wide to use. The difference of two decimals that agree in their first fifteen figures, 1.000000000000001 − 1, is {{eval:ch01.written(ch01.cancellation(), "g")}}: the exact answer, 10⁻¹⁵, lies inside, and the radius is {{eval:number(ch01.cancellation().radius / ch01.cancellation().value, 2)}} of the value. The subtraction cancelled fifteen of the sixteen figures each input was known to, and the rounding of each input, small beside 1, is large beside the difference. An undecided verdict can come from the computation as well as from the measurement.

::: sim
`Quantity.__sub__` returns exactly zero for a quantity less itself (A0.20) and treats every other pair as independent. `written_range` writes a range whose radius exceeds its value as |x| ≤ B, so a loose range cannot pass as a zero.
:::

The record of 1710 has been read as far as numbers alone can read it. The heights and times are quantities with units; each reading is a range one least count wide; the dimensions of the problem give t = C √(h/g), with the mass gone and the time growing as the square root of the height; the ranges and the standard uncertainties carry the record through the arithmetic and judge it. One thing the dimensions could not give is the constant C, and the record cannot separate it from g, since it fixes only their quotient g/C². To find C you need a law of how speed is gained, and a measurement that sees the fall at more than one moment. {{ref:ch:5}} finds both on a sheet of Galileo's working notes, folio 107v, with eight distances measured four hundred years ago.

## Problems

::: problem p-convert computational
(★) Convert the height of Exper. 14, 272 English feet, and Kater's seconds pendulum, 39.13860 inches, to metres, each by multiplying by one. Say whether each result is exact.
::: shows
272 ft × (0.3048 m/1 ft) = {{eval:number(ch01.answers()["272ft"], 6)}} m and 39.13860 in × (0.0254 m/1 in) = {{eval:number(ch01.answers()["kater_m"], 8)}} m; both factors are exact by definition, so both products are exact as decimals.
:::

::: problem p-air-reading computational
(★) One globe of air is timed at 8¼ s on the quarter-second scale. Give the range its reading stands for, and the standard uncertainty that a rectangular distribution over that range assigns it.
::: shows
The range [8.125, 8.375] s, by equation {{num:eq:reading}} with c = ¼ s; the standard uncertainty c/√12 = {{eval:number(ch01.answers()["air_sigma"], 3)}} s.
:::

::: problem p-consistent conceptual
(★) Which of these are dimensionally consistent, for h a height, t a time and g an acceleration: h = g t, t = √(h/g), h = ½ g t², h = g t³? For each that is not, say which dimensions fail to match.
::: shows
t = √(h/g) and h = ½ g t² are consistent. h = g t sets L against L T⁻¹; h = g t³ sets L against L T.
:::

::: problem p-binary computational
(★) Write 0.375 and 0.2 in base two by the doubling rule. Which has an ending expansion, and why, by the theorem of {{ref:sec:line}}?
::: shows
0.375 = 0.011₂, ending, since 0.375 = 3/8 and 8 = 2³; 0.2 = 0.001100110011…₂, the block 0011 repeating from the first place, since 0.2 = 1/5 and 5 is no power of two.
:::

::: problem p-exper14 computational
(★★) Exper. 14 dropped a leaden globe 272 ft in "about four seconds and ¼", read here as [4.125, 4.375] s. Using the reading "4", [3.875, 4.125] s, for 220 ft, find the range of the ratio of the two times, and say whether it holds the ratio √(272/220) that the law of the square root predicts.
::: shows
The quotient's corners give [4.125/4.125, 4.375/3.875] = [{{eval:number(ch01.answers()["ratio_low"], 4)}}, {{eval:number(ch01.answers()["ratio_high"], 4)}}], which holds √(272/220) = {{eval:number(ch01.answers()["ratio_272"], 5)}}; the two readings agree with the law, at a precision too coarse to test it hard.
:::

::: problem p-positive-product derivation
(★★) Prove from the inequalities alone, without the four corners, that if 0 < $l_a$ ≤ x ≤ $u_a$ and 0 < $l_b$ ≤ y ≤ $u_b$, then $l_a$ $l_b$ ≤ x y ≤ $u_a$ $u_b$, and that no narrower range holds every product.
::: shows
Multiplying $l_a$ ≤ x by the positive $l_b$ and $l_b$ ≤ y by the positive x gives $l_a$ $l_b$ ≤ x $l_b$ ≤ x y, and likewise above; the ends are reached at x = $l_a$, y = $l_b$ and at x = $u_a$, y = $u_b$.
:::

::: problem p-cells derivation
(★★) Show that five values at the middles of five equal cells of [−a, a] have mean square a²(5² − 1)/(3 × 5²), by writing the five values and summing their squares. For a = ⅛ s, half the pendulum's least count, give the mean square and its square root, and compare the root with c/√12.
::: shows
The values are −4a/5, −2a/5, 0, 2a/5, 4a/5; their squares sum to 40a²/25, and divided by 5 they give 8a²/25 = 24a²/75. For a = ⅛ s, {{eval:number(ch01.answers()["five_var"], 3)}} s², root 0.0707 s, a little under c/√12 = {{eval:number(ch01.answers()["air_sigma"], 3)}} s.
:::

::: problem p-ulp computational
(★★) Find ulp(x) in binary64 for the height of St Paul's, 67.056 m, and for G = 6.674 30 × 10⁻¹¹ in SI units. Divide each by x and check that both relative spacings lie between 2⁻⁵³ and 2⁻⁵².
::: shows
67.056 lies between 2⁶ and 2⁷, so ulp = 2⁻⁴⁶ = {{eval:number(ch01.answers()["ulp_height"], 3)}} m, relative 2.1 × 10⁻¹⁶; G lies between 2⁻³⁴ and 2⁻³³, so ulp = 2⁻⁸⁶ = {{eval:number(ch01.answers()["ulp_G"], 3)}}, relative 1.9 × 10⁻¹⁶. Both lie between 2⁻⁵³ = 1.1 × 10⁻¹⁶ and 2⁻⁵² = 2.2 × 10⁻¹⁶.
:::

::: problem p-patriot48 computational
(★★) Use equation {{num:eq:patriot}} to find the Patriot clock's lag after 48 hours, and compare it with the GAO's printed 0.1648 s.
::: shows
48 hours is 1 728 000 tenths; the lag is 1 728 000 × 0.1 × 2⁻²⁰ s = {{eval:number(ch01.answers()["lag48"], 6)}} s, which rounds to 0.1648 s, the printed figure.
:::

::: problem p-third computational
(★★) On the eight-bit ruler, store 1/3 as a range rounded outward. Give the ends as fractions and check that 1/3 lies between them.
::: shows
1/3 lies in the binade from ¼ to ½, spacing 2⁻⁹; 1/3 = 170⅔/512, so the ends are 170/512 = {{eval:ch01.answers()["third_low"]}} and {{eval:ch01.answers()["third_high"]}}, and 170/512 < 1/3 < 171/512.
:::

::: problem p-decide conceptual
(★★) With the reading "4" taken as [3.875, 4.125] s and the corrected reading as [3.575, 3.825] s, give the verdict, true, false or undecided, on each of: "the reading exceeds the prediction"; "the corrected reading exceeds the prediction"; "the corrected reading exceeds 3.5 s", with the prediction as in {{ref:ex:judged-1710}}.
::: shows
True, since 3.875 exceeds the prediction's upper end; undecided, since the prediction lies inside [3.575, 3.825]; true, since 3.575 > 3.5. Each by equation {{num:eq:decide-less}}.
:::

::: problem p-pendulum estimate
(★★★) By dimensions, a pendulum of length L beats once in a time K √(L/g), K a pure number, and by equation {{num:eq:fall-scaling}} a body falls through h in C √(h/g). Newton gives 193⅓ in for the fall in the first second, and Kater's pendulum beats seconds in London at 39.13860 in. Find K/C from these two figures alone, and compare it with π/√2, the value the laws of {{ref:ch:5}} and of the pendulum give. Which figure limits the comparison?
::: shows
Both times are 1 s at one place, so K √L = C √h and K/C = √(193⅓/39.13860) = {{eval:number(math.sqrt(580 / 3 / 39.13860), 5)}}, against π/√2 = {{eval:number(math.pi / math.sqrt(2), 5)}}, a difference of 0.05 %. Kater's length is known to about one part in a million from its scatter; Newton's 193⅓ in carries no stated uncertainty, and it limits the comparison.
:::

::: problem p-hour-sum computational
(★★★) Evaluate the bound of equation {{num:eq:sum-bound}} for a running sum of fl(0.1) over one hour of tenths, n = 36 000, and compute the sum in binary64 by a loop. Compare the loop's error against 3600 s with the bound.
::: shows
The bound is {{eval:number(ch01.answers()["sum_bound_hour"], 2)}} s; the loop's error against 3600 s is {{eval:number(ch01.answers()["sum_loop_hour"], 3)}} s, inside it.
:::

## Further reading

- Isaac Newton, *The Mathematical Principles of Natural Philosophy*, Book II, Proposition 40, Scholium, Experiments 13 and 14, in Motte's translation as revised by Chittenden (1846): the drops from St Paul's, with their tables.
- JCGM 100:2008, the *Guide to the Expression of Uncertainty in Measurement*, sections 2.3, 4.2 and 4.3 and Annex F: the mean, the experimental variance, the rectangular distribution and the resolution of a display.
- Henry Kater, "An Account of Experiments for Determining the Length of the Pendulum Vibrating Seconds in the Latitude of London", *Philosophical Transactions* 108 (1818): twelve runs, reduced and compared on three scales.
- U.S. General Accounting Office, *Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi Arabia* (1992), and Robert Skeel's short analysis of it in *SIAM News* (1992): the clock, the range gate and the patch that broke the cancellation.
- Euclid, *Elements*, Book V, in Heath's translation with his notes (1908), and Archimedes, *Measurement of a Circle*, in Heath's edition (1897): ratios by comparison with every fraction, and π bracketed by polygons, with every square root rounded on the safe side.
- Richard Dedekind, *Continuity and Irrational Numbers* (1872), in Beman's translation (1901): the cut, with its proof that √D produces no rational cut, in twenty pages.
- Teruo Sunaga, "Theory of an Interval Algebra and Its Application to Numerical Analysis" (1958), and Ramon E. Moore, *Interval Analysis* (1966): arithmetic on intervals, the inclusion property and the dependency problem.
- William Kahan, *Lecture Notes on the Status of IEEE Standard 754* (1997), and Charles Severance's interview with him (1998): what the standard fixes and why, from its principal architect.
- David Goldberg, "What Every Computer Scientist Should Know About Floating-Point Arithmetic" (1991), and Nicholas J. Higham, *Accuracy and Stability of Numerical Algorithms* (2nd ed., 2002), Chapters 2 and 4: rounding, the standard model and the error of summation, with proofs.
- Mars Climate Orbiter Mishap Investigation Board, *Phase I Report* (1999): how a unit, with its dimension correct, lost a spacecraft.
