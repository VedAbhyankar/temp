# Numbers that know their own error

On 25 February 1991 a Patriot missile battery at Dhahran,{{experiment:gao1992-clock}}{{chronology:gao1992-patriot}} in Saudi Arabia, failed to track an incoming Iraqi Scud{{index:Patriot missile}} and did not fire at it. The missile struck a barracks and killed twenty-eight American soldiers. A year later the United States General Accounting Office traced the failure to a number that every computation in the battery had trusted: the time since the system was switched on. The battery had been running for about a hundred hours, and its clock was a third of a second wrong.[@gao1992patriot, 1, 9, 15]

Nothing in the computer recorded the error. The time it held after a hundred hours carried as many digits as the time after one, and every digit looked as certain as every other. A number that is to be trusted must carry something more than its digits. This chapter asks what, and follows the question where it leads: into how a machine holds and rounds a number, into a problem of mathematics more than two thousand years old, what it means to know a number only by bounds on either side of it, and into an arithmetic that carries such bounds through every step of a computation. The history is told where it answered the question.

::: sim
Every computed number in this chapter is worked out as the book is built, by the functions of `tools/book_figures/ch01.py` on the arithmetic of `engine/tier0_kinematics_scalar/quantity.py`; the text reads each value from them.

{{session}}
>>> import math
>>> from fractions import Fraction
>>> from book_figures import ch01
>>> from book_figures.ch0_marks import number
{{/session}}
:::

## A clock that ran slow {#sec:patriot}

The Patriot's computer kept time by counting tenths of a second in an integer register. To use the time in its tracking equations it converted the count n into seconds by multiplying by 1/10, and it held 1/10 in a register 24 bits wide. One tenth has no exact binary form. In base two it is the repeating fraction

1/10 = 0.000110011001100110011001100…₂,  {#eq:tenth-binary}

the subscript marking base two, and the register kept its first 23 places after the point. Robert Skeel{{index:Skeel, Robert}} worked out the number it held: 0.1 × (1 − 2⁻²⁰), smaller than a tenth by 0.1 × 2⁻²⁰ = {{eval:number(float(ch01.tick_loss()), 3)}} s.[@skeel1992patriot] Each tick of the clock therefore lost that much, and after n ticks the clock was behind by

Δt = n × 0.1 × 2⁻²⁰ s.  {#eq:patriot}

In one hour the clock counts 36 000 tenths, and equation {{num:eq:patriot}} gives a loss of {{eval:number(1000 * ch01.patriot_lag(1), 3)}} ms; in a hundred hours, {{eval:number(ch01.patriot_lag(100), 4)}} s. Appendix II of the GAO's report tabulates the inaccuracy after 1, 8, 20, 48, 72 and 100 hours of running, to four places of seconds. Equation {{num:eq:patriot}}, worked in exact fractions and rounded to four places, reproduces {{eval:ch01.patriot_digits_agree()[0]}} of the {{eval:ch01.patriot_digits_agree()[1]}} printed figures digit for digit ({{ref:fig:patriot}}).[@gao1992patriot, 15]

::: figure patriot
{{svg:ch01.patriot_clock}}
The time lost by the Patriot's clock grew in proportion to the hours it had run, as the chopped tenth predicts. The dots are the six inaccuracies printed in Appendix II of the GAO's report; those from 8 hours on are labelled with the shift of the radar's range gate the report gives beside them, from 55 m after eight hours to 687 m after a hundred. The straight line is equation {{num:eq:patriot}}, n tenths times 0.1 × 2⁻²⁰ s, worked in exact fractions; it passes through every dot. The shaded stretch begins at 20 hours, past which the report finds that the range gate missed the Scud; the battery at Dhahran had run for about 100.
:::

A third of a second appears small. A Scud flew at about Mach 5, 3750 miles an hour by the report's figure, and the radar looked for it where its last detected position and its velocity said it would next be.[@gao1992patriot, 5–6] The report gives the shift of that predicted place, the range gate, as 687 m after 100 hours. Analysis of data from Israeli batteries had shown a shift of 20 % after 8 hours, and the Patriot Project Office stated that the system does not track a Scud when the shift reaches 50 %: past about 20 hours of continuous running, the radar looked in the wrong place.[@gao1992patriot, 7–8]

Tracking depends on the time between two radar pulses, a difference of two clock readings, and a clock that runs slow by a steady fraction, here 2⁻²⁰, makes every interval short by that same fraction: about a microsecond in a second, which is harmless. Skeel{{index:Skeel, Robert}} found what had made the error count. The software had been patched to convert the clock more accurately, and the patch reached some of the places in the program that needed it and missed others. One pulse's time was converted the old way and the other's the new way, and, in Skeel's words, "the error no longer cancelled".[@skeel1992patriot] The difference of two readings carried the whole error of one of them.

::: sim
[The Patriot's clock at Dhahran](preset:PATRIOT_CLOCK) holds the tenth in 23 binary places with `Scene.set_clock_register` and runs a Scud and its range gate side by side for 100 hours; the GAO's figures are the record `PATRIOT` in `simulation/datasets/patriot.py`. At the report's 3750 miles an hour, {{eval:number(ch01.scud_metres_per_second().value, 5)}} m/s, the gate's shift after 100 hours is {{eval:number(ch01.scud_metres_per_second().value * ch01.patriot_lag(100), 4)}} m, against the 687 m the report prints; the report does not say which speed its column assumed.
:::

Two things are left open by the story. The first is why a machine built to compute could not hold a tenth of a second, a number any schoolchild writes in two symbols. The second is what the register could have held beside its value that would have shown, at every hour, how far its time might have drifted. The first is a question about what a machine can hold at all.

## What a ruler can hold {#sec:line}

A real number is drawn as a point on a line. Choose a point for 0 and a point for 1; every other number then has its place, at a distance from 0 in units of the length from 0 to 1, to the right for a positive number and to the left for a negative one. Between any two points of the line lie infinitely many others, and no ruler marks them all. A ruler divided into q equal parts carries the fractions k/q as its ticks, spaced 1/q apart; a finer ruler has a larger q.

Which numbers stand on the ticks of a ruler is a question about whole numbers. A fraction p/q stands on a tick of the ruler of spacing 1/Q whenever q divides Q, since then p/q = (pQ/q)/Q and pQ/q is a whole number. {{ref:fig:ticks}} draws the rulers for q = 2, 3, 4, 5, 8 and 10 between 0 and 1 and marks 1/10 on each. It stands on a tick of the ruler of tenths and on no tick of the others: on the ruler of fifths it lies halfway between 0 and 1/5, on the ruler of eighths at 0.8 of the way from 0 to 1/8. A number that misses every tick still lies between two adjacent ones, and the ruler gives it a stretch of the line one spacing wide, from the tick below to the tick above, that is sure to hold it.

::: figure ticks
{{svg:ch01.fraction_ticks}}
Fractions are the ticks of rulers, and a ruler's spacing sets how closely it can bracket a number. Each row is a ruler from 0 to 1 divided into q equal parts, q = 2, 3, 4, 5, 8 and 10 from top to bottom, its spacing written at the left. The circle on each row is 1/10: filled on the one row where it stands on a tick, the ruler of tenths, and hollow on the rows where it falls between two ticks, which then form the stretch that holds it.
:::

That stretch is the object this book computes with. A closed interval [a, b] is the set of all the real numbers x with a ≤ x ≤ b. When an interval is known to hold a particular number, the number it stands for, the book calls it a {{define:range}} of that number. It is written either by its two ends or by its midpoint v = (a + b)/2 and its half-width r = (b − a)/2, the {{define:radius}}:

[a, b] = [v − r, v + r].  {#eq:range}

A written decimal is a tick of a decimal ruler, and read as the record of a measurement it stands for a range. The numeral 1.4, taken as the stretch of every number whose decimal expansion begins 1.4, is the range [1.4, 1.5], with midpoint 1.45 and radius 0.05; the square root of 2, 1.41421…, lies inside it ({{ref:fig:line}}). Magnified a thousand times, the rounded numeral 1.414 reads as [1.4135, 1.4145], every number that rounds to it, with radius 0.0005; √2 lies inside that too. A truncated numeral claims the stretch to its right, a rounded one the stretch centred on it, and a number printed on a page seldom says which reading it intends.

::: figure line
{{svg:ch01.number_line}}
A written decimal read as a range, at two magnifications. Top: the line from 0 to 3, ticked in tenths; the shaded bar above it is the numeral 1.4 read as [1.4, 1.5], radius 0.05, and the short upright mark below it is √2 = 1.41421…, inside the bar. Bottom: the stretch from 1.4130 to 1.4150, magnified a thousand times and joined to the top line by dashed leaders; the shaded bar is the rounded numeral 1.414 read as [1.4135, 1.4145], radius 0.0005, with √2 still inside.
:::

A computer's rulers are binary: their ticks halve, the half, then the quarters between, then the eighths ({{ref:fig:ruler}}). A number written with k binary places after the point, $0.b_1 b_2 … b_k$ in base two, is a tick of the ruler of spacing 2⁻ᵏ, and its value is the sum of the places that hold a 1, $b_1/2 + b_2/4 + … + b_k/2^k$; 3/8 = 0.011₂ is one. A tenth is on none of these rulers. If 1/10 were k/2ᵐ for whole numbers k and m, then 2ᵐ = 10k would be a multiple of 5. The powers of two leave the remainders 1, 2, 4, 3, 1, 2, 4, 3, … on division by 5, the cycle repeating because each remainder is twice the last reduced by 5, and 0 is never among them.

::: figure ruler
{{svg:ch01.binary_ruler}}
The binary ruler halves its spacing at each level, and 1/10 falls between two ticks at every level. The ticks from 0 to 1 are drawn to 1/64, each level half as tall as the level before; 1/10 is the dashed upright line. Below, 1/10 cut after 4, 5, 8 and 23 binary places, worked in exact fractions: each cut is the tick just below 1/10 on the ruler of that level. The 23-place cut, 838860/2²³ = 0.0999999046, is the Patriot's register.
:::

The binary digits of a tenth are found by doubling. Double 1/10 to get 2/10: less than 1, so the first binary place is 0. Double again, 4/10, place 0; again, 8/10, place 0; again, 16/10, place 1, and 6/10 carries on. From 6/10 the doublings give 12/10 (1, leaving 2/10), 4/10 (0), 8/10 (0), 16/10 (1, leaving 6/10), and the remainder has returned to a value it held before, so the pattern 0011 repeats forever: equation {{num:eq:tenth-binary}}. Cutting the expansion after k places gives the tick just below 1/10 on the ruler of spacing 2⁻ᵏ, and 1/10 lies less than one spacing above it.

The Patriot's first question has its answer here. The register was a binary ruler of spacing 2⁻²³, and a tenth fell between its ticks 838860/2²³ and 838861/2²³. The register kept the lower tick and dropped the upper. The two ticks together are a range of width 2⁻²³ = {{eval:number(2.0**-23, 3)}} that holds 1/10 exactly, and they begin an answer to the second question: a register that kept both would have held a statement of how far its tenth could be from the true one.

The register's ruler had one spacing everywhere, and the numbers of physics span many powers of ten. A tenth of a second sits well on a ruler of spacing 2⁻²³. The Newtonian constant of gravitation, 6.674 × 10⁻¹¹ in SI units, lies below its first tick, and the distance to the Moon in metres, 3.8 × 10⁸, lies beyond its last. A computation that uses all three needs a ruler whose spacing grows with the numbers it marks.

## Numbers of every size {#sec:sizes}

A *logarithmic scale* places each positive number x at the distance log₁₀ x from the point for 1, so that equal lengths stand for equal ratios: 1 to 2 is as long as 5 to 10, and every factor of ten, a *decade*, has the same length. {{ref:fig:log}} draws one from 10⁻¹² to 10², with G, a tenth and the standard acceleration of gravity, 9.80665 m/s², placed on it.

::: figure log
{{svg:ch01.log_scale}}
On a logarithmic scale a number's place is its common logarithm, so equal lengths are equal ratios. Top: the decades from 10⁻¹² to 10², with the dots for G = 6.674 × 10⁻¹¹ (in m³ kg⁻¹ s⁻²), 0.1 and g = 9.80665 placed by their logarithms, −10.18, −1 and 0.9915. Bottom: the decade from 1 to 10 magnified, joined to the top by dashed leaders, its ticks crowding toward 10; g's dot sits at 0.9915 of the decade's length.
:::

::: example log-read Reading a logarithmic scale
A number sits at 0.9915 of the way across the decade from 1 to 10 of {{ref:fig:log}}. The task is to read it, and to say how precisely a reading can be made.

The strategy is to undo the logarithm. A place p of the way across the decade from 10ᵏ to 10ᵏ⁺¹ stands for 10ᵏ⁺ᵖ. Here k = 0 and p = 0.9915, so the number is $10^{0.9915}$ = 9.806. A reading off a printed scale is good to about a tenth of a millimetre, a fixed length, and on a decade 100 mm long that is 0.001 of the decade, which stands for a factor $10^{0.001}$ = 1.0023. The reading is then 9.806 with a relative uncertainty of about 0.23 %, the range [9.78, 9.83] in round figures, which holds g = 9.80665.

What this signifies is that a logarithmic scale gives every number the same relative precision. A fixed length on it is a fixed ratio, so the scale reads 10⁻¹¹ and 10 to the same number of significant figures.
:::

A binary ruler with the same property is a *floating-point* format. It writes a number as

x = ± (1.b₁b₂…b_{p−1})₂ × 2ᵉ,  {#eq:float-form}

a *significand* of p significant bits, the first of them 1, times a power of two with a whole-number *exponent* e. The point floats: the exponent says where it stands. The numbers with one exponent fill one *binade*, the stretch from 2ᵉ to 2ᵉ⁺¹. Inside it two neighbours differ in their last bit, whose weight is $2^{−(p−1)}$ in the significand and so $2^{e−p+1}$ on the line: the binade is a ruler of that spacing. From one binade to the next the spacing doubles. Divided by the size of the numbers it separates, which lie between 2ᵉ and 2ᵉ⁺¹, the spacing lies between $2^{−p}$ and $2^{−p+1}$, whatever e is. That is the logarithmic scale's equal relative precision, drawn in binary and kept to within a factor of two. {{ref:fig:binades}} draws a toy format with p = 3, four numbers to a binade: from 1 to 2 they are 1, 1.25, 1.5 and 1.75, a quarter apart; from 2 to 4, half apart.

::: figure binades
{{svg:ch01.binades}}
A binary floating-point format packs the same count of numbers into every binade, so its spacing doubles from one binade to the next. The toy format here has three significant bits. Between ¼ and 4 each binade holds four numbers, the marks of the first kind in the key, with the spacing written above each binade: 1/16, ⅛, ¼ and ½. Below ¼ the subnormal numbers, the marks of the second kind, carry the spacing 1/16 down to 0. The format used in the rest of this book, binary64, has the same pattern with 2⁵² numbers in each binade.
:::

Near zero the format has a choice. If the leading bit must be 1, the numbers stop at the smallest one with the least exponent, 1/4 in the toy format, and a gap opens between it and 0 four times as wide as the spacing just above it. The alternative fills the gap: with the exponent held at its least value and the leading bit allowed to be 0, the numbers (0.b₁b₂)₂ × 2⁻² continue down to 0 at the spacing of the binade above them. These are the *subnormal* numbers;{{index:subnormal numbers}} the numbers with leading bit 1 are the *normal* ones. {{ref:sec:binary64}} shows what the gap would cost.

A floating-point number is a tick on this ruler, and a real number between two ticks must be stood for by one of them. Which tick, and what the machine then knows about the real number it stands for, can be followed on a single number carried through every form it takes.

## One number in four forms {#sec:four}

One number runs through the whole book: the standard acceleration of gravity, 9.80665 m/s², fixed by convention, exact by definition, and the conversion factor between the kilogram-force and the newton.[@nist2008sp811, 53 n23] It is a convention. The pull of the Earth at a real place differs from it by up to half a percent, and the book takes that pull from the planet wherever a body falls. Here it serves as a number, one that appears in four forms which must be told apart before any of them is used.

The *exact real number* is the ratio 980665/100000, which in lowest terms is 196133/20000. It is a point of the number line. Its denominator, 20000 = 2⁵ × 5⁴, holds the prime 5.

The *written decimal* is the string of digits 9.80665: a name for that real number in base ten, with five places after the point. It is exact as written, because the decimal ruler of spacing 10⁻⁵ has a tick at it. The same number has other names, 9.806650 and 196133/20000; the string is the name, and the real is what it names.

The *float* is the number of the machine's format that stands for it. The format this book computes in is *binary64*, the floating-point format of {{ref:sec:sizes}} with p = 53 significant bits; {{ref:sec:binary64}} says why. Since 196133/20000 has the factor 5 in its denominator, no tick of a binary ruler equals it, and the format holds the nearer of the two ticks around it. That tick is the real number's *rounded value*, written fl(x) for a real x:

fl(9.80665) = 5520653160719109 × 2⁻⁴⁹,  {#eq:g-float}

which in decimal, its digits grouped in threes, is {{eval:ch01.exact_decimal(float(ch01.G_EXACT))}}, below the real by {{eval:number(-ch01.g_float_gap()[0], 3)}}. {{ref:fig:bits}} draws its 64 bits as the machine holds them: one bit for the sign, eleven for the exponent and fifty-two for the significand.

::: figure bits
{{svg:ch01.g_bits}}
The binary64 number nearest 9.80665, bit by bit, read from the machine. The first cell is the sign, 0 for positive. The next eleven hold the exponent with a bias of 1023: 10000000010₂ = 1026, so the power of two is 2³, and 9.80665 lies in the binade from 8 to 16. The last fifty-two are the significand's bits after its leading 1, which the format implies and does not store. Each kind of field is labelled above or below its cells; a cell is shaded dark where its bit is 1. Together they give 5520653160719109 × 2⁻⁴⁹, the exact decimal written beneath.
:::

The spacing of the format where a float x lies has a name, the *unit in the last place*{{index:ulp}} of x, ulp(x). In binary64 a number between 2ᵉ and 2ᵉ⁺¹ has, by the spacing of {{ref:sec:sizes}} with p = 53,

ulp(x) = 2^{e−52}.  {#eq:ulp}

The number 9.80665 lies between 2³ and 2⁴, so ulp(9.80665) = 2⁻⁴⁹ = {{eval:number(2.0**-49, 3)}}: the float below fl(9.80665) and the float above it each lie that far from it. The real number lies {{eval:number(-ch01.g_float_gap()[0], 3)}} above fl(9.80665) and {{eval:number(ch01.g_float_gap()[1], 3)}} below the next float, so the nearer tick is the lower one, at {{eval:number(-ch01.g_float_gap()[0] / 2.0**-49, 2)}} ulp. Rounding to the nearer tick never moves a number by more than half the spacing, half an ulp. Divided by the size of the number, which is at least 2ᵉ, half an ulp is at most $2^{e−53}/2^e$ = 2⁻⁵³. Every real x between the least and the greatest normal number therefore obeys the *standard model* of rounding,

fl(x) = x(1 + δ),  |δ| ≤ u = 2⁻⁵³,  {#eq:standard-model}

where u ≈ 1.11 × 10⁻¹⁶ is the *unit roundoff*.{{index:unit roundoff}} For g the relative error is δ = {{eval:number(ch01.g_float_gap()[0] / 9.80665, 3)}}, about half of u.

::: figure four
{{svg:ch01.four_ways}}
The exact real, its binary64 neighbours, and the quantity that holds the real, on one line magnified ten million billion times. Positions are in units of 10⁻¹⁶ m/s² from the real number 980665/100000, which the written decimal 9.80665 names; the arrow from below points at it. The three upright marks are binary64 numbers: fl(9.80665), {{eval:number(-ch01.g_float_gap()[0] * 1e16, 3)}} below the real, and its neighbours one spacing of {{eval:number(2.0**-49 * 1e16, 4)}} to either side. The shaded bar is the quantity, which runs from the float below fl(9.80665) to the float above it and reaches across the real number.
:::

The *quantity* is what the machine knows about the real number once it has stored the float: a range, with a unit. The real lies within half an ulp of fl(9.80665), on one side or the other, and the machine records only that it lies within half an ulp. The ends of a range must themselves be floats, so that the machine can hold them; half an ulp either side of fl(9.80665) lands midway between two floats, and each end is moved outward to the float beyond. The quantity's ends are the two neighbours of the stored float ({{ref:fig:four}}): the quantity g is the range {{eval:ch01.ends(ch01.g_quantity())}} m/s². The real number lies inside, a little above the middle. Every quantity in this book carries its two ends in this way, together with a value inside them, here fl(9.80665), that a computation uses when it needs one number.

A range written on a page in the form v ± r must hold the range the machine holds. The radius is written to two significant digits, as the international *Guide to the Expression of Uncertainty in Measurement* recommends for an uncertainty,[@jcgm2008gum, 7.2.6] and both figures are chosen so that the written stretch [v − r, v + r], read back exactly, holds the two stored ends; the radius is rounded up to its two digits. Written with the value to seventeen significant figures, the quantity above reads {{eval:ch01.written(ch01.g_quantity())}}; written to six, {{eval:ch01.written(ch01.g_quantity(), "g")}}. The second radius is larger because the shorter midpoint, 9.80665, lies a little above the middle of the range, so the written stretch must reach farther below it. Both hold the range, and both hold the real number.

The four forms answer four questions. The real number is what the definition fixes. The decimal is how the definition is written. The float is what the machine stores and computes with. The quantity is what the machine knows about the real number after storing it: a stretch that holds it, with its unit.

::: sim
`decimal("9.80665", METRE_PER_SECOND_SQUARED)` in `engine/tier0_kinematics_scalar/quantity.py` parses the string exactly, rounds it once to the nearest binary64 number, and stores that value with the ends value ∓ ulp/2, each rounded outward (A0.10, A0.8); a decimal with an exact binary form, such as 0.5, gets both ends equal to its value. `written_range` writes the radius to two digits rounded up so that the text holds the ends, proved in exact rationals in its docstring (A0.8). Each value is held in the SI unit of its dimension (A0.5, A0.6). `ch01.four_ways` and `ch01.g_bits` in `tools/book_figures/ch01.py` read these numbers from the module as the book is built.
:::

The bound |δ| ≤ u was derived from one assumption: that the machine rounds to the nearer tick. A machine that chops, as the Patriot's register did, keeps the tick below and errs by up to a whole spacing, always in one direction. Which rule a machine follows, and how many bits it keeps, are choices, and for most of the history of computing each manufacturer made them differently.

## Why IEEE 754 binary64 {#sec:binary64}

"Floating-point numbers in binary" leaves four things open: how many bits the significand and the exponent get, how a result that falls between two floats is rounded, what happens below the smallest normal number, and whether two machines computing the same operation must agree. Before 1985 each line of computers answered these in its own way. Kahan{{index:Kahan, William}} recalled the arithmetic of the 1960s and 1970s in an interview of 1998: some machines had numbers that behaved as non-zero in a comparison and as zero in a multiplication, and "on another computer, multiplying a number by 1.0 could lop off its last four bits".[@severance1998kahan] On such machines the bound of equation {{num:eq:standard-model}} held on some and failed on others, and a range computed on one could not be trusted on the next. The IEEE standard for binary floating-point arithmetic, IEEE 754,{{index:IEEE 754}} fixes all four, and this book computes in its format of 64 bits, *binary64*.{{index:binary64}} Each of its four answers can be weighed on a number.

The widths come first. Binary64 gives the exponent 11 bits and the significand 53 significant bits, 52 of them stored; Kahan's table of the formats lists the same widths for the format he calls Double.[@kahan1997status, 2] Its normal numbers run from 2.2 × 10⁻³⁰⁸ to 1.8 × 10³⁰⁸, its unit roundoff is 1.11 × 10⁻¹⁶, and it carries 15 to 17 significant decimal digits.[@kahan1997status, 4] The 32-bit format has a significand of 24 bits, and in it 9.80665 rounds to {{eval:repr(ch01.binary32(9.80665))}}, too large by {{eval:number(ch01.binary32(9.80665) - 9.80665, 2)}} m/s². A body falling for 10 s under that g lands ½ × {{eval:number(ch01.binary32(9.80665) - 9.80665, 2)}} × 10² = {{eval:number(50 * (ch01.binary32(9.80665) - 9.80665), 2)}} m away from where the exact g puts it; in binary64 the same displacement is ½ × {{eval:number(-ch01.g_float_gap()[0], 2)}} × 10² = {{eval:number(-50 * ch01.g_float_gap()[0], 2)}} m. Every computation in this book carries its errors in ranges, and 53 bits keep the part that rounding contributes narrow beside every other source of error a physical computation meets.

The rounding rule comes second. Every operation the standard covers, the sum, difference, product, quotient and square root among them, "must be Correctly Rounded": the result is the exact result rounded once.[@kahan1997status, 3] By default it is rounded to the nearer float, which is the rule equation {{num:eq:standard-model}} assumed, and a result exactly halfway between two floats goes to the one whose last bit is 0. At 2⁵³ = 9007199254740992 the spacing of binary64 is 2. The sum 2⁵³ + 1 lies halfway between 2⁵³ and 2⁵³ + 2, and it rounds to 2⁵³, whose significand ends in 0; 2⁵³ + 3 lies halfway between 2⁵³ + 2 and 2⁵³ + 4 and rounds up, to 2⁵³ + 4. Ties therefore go down as often as up. Kahan gives the reason: "Besides its lack of statistical bias, this choice has a subtle advantage; it prevents prolonged drift during slowly convergent iterations".[@kahan1997status, 3] The Patriot's register showed the drift the other choice produces: every conversion chopped, and every one erred in the same direction ({{ref:sec:patriot}}).

The third answer concerns the gap at zero. Below 2⁻¹⁰²² binary64 continues with the subnormal numbers of {{ref:sec:sizes}}, spaced 2⁻¹⁰⁷⁴ apart, down to the smallest positive number, 4.9 × 10⁻³²⁴.[@kahan1997status, 4] Take x = 3 × 10⁻³⁰⁸ and y = 2.5 × 10⁻³⁰⁸, two different normal numbers. Their difference, {{eval:repr(3e-308 - 2.5e-308)}}, is smaller than the least normal number and is held as a subnormal. A format that set it to zero would report x − y = 0 while x ≠ y, and a program that tests x − y before dividing by it would divide by zero. Kahan describes the gain: gradual underflow "got rid of the anomalous possibility that predicates X==Y and X-Y == 0.0 might disagree for finite (tiny) operands".[@severance1998kahan] For ranges the subnormals do a second service. Their spacing is fixed, so a rounding among them errs by at most half of 2⁻¹⁰⁷⁴, an absolute bound that holds where the relative bound u of equation {{num:eq:standard-model}} does not.

The fourth answer makes a computation reproducible. Since each operation is the exact result rounded by one fixed rule, the sum of the binary64 numbers nearest 0.1 and 0.2 is 0.30000000000000004441…, the float written {{eval:(0.1 + 0.2).hex()}} in hexadecimal, on every machine that conforms. A computation written as a fixed sequence of binary64 operations gives the same bits wherever it runs, and every figure in this book can be recomputed by any reader to the last digit. The guarantee covers the operations as performed: a compiler that keeps intermediate results in a wider format, or reorders a sum, changes the sequence, and with it the result.[@kahan1997status, 4]

The standard has a history of its own. In 1976 Intel began to design a floating-point coprocessor, the i8087, and John Palmer, who managed the effort, recruited Kahan as a consultant to design its arithmetic. Meetings convened under the aegis of the IEEE to bring order to the arithmetics of the new microprocessors; the second, in November 1977, drew Kahan, and with his student Jerome Coonen and the visiting professor Harold Stone he wrote a draft, called "K-C-S", which the working group p754 adopted as its basis.[@severance1998kahan] The standard was approved in 1985{{chronology:ieee754-1985}} as IEEE Std 754-1985, though by Kahan's account it had become "a de facto standard" a year before.[@severance1998kahan; @kahan1997status, 1] Kahan received the ACM's Turing Award in 1989.[@severance1998kahan] The revision of 2008 renamed the formats: the 64-bit format, called double in 1985, became binary64, beside binary32 and binary128.[@wg14n1778, v, 6] IEEE Std 754-2019, a minor revision of the 2008 edition, was approved on 13 June 2019.[@ieee754-2019page]

With the standard, one rounding is bounded. Many roundings are a second matter. The binary64 number stored for 0.1 is 3602879701896397/2⁵⁵, larger than a tenth by {{eval:number(ch01.tenth_gap()[0], 3)}} ({{ref:fig:tenth}}). Adding it to the stored 0.2 gives {{eval:repr(0.1 + 0.2)}}; adding it to a running total ten times gives {{eval:repr(sum([0.1] * 10))}}. Each addition rounds once, and the roundings accumulate.

::: figure tenth
{{svg:ch01.near_one_tenth}}
The exact tenth lies between two binary64 numbers, and the range of the decimal 0.1 reaches across to hold it. Positions are in units of 10⁻¹⁸ from 1/10, marked by the arrow from below. The three upright marks are binary64 numbers: the one stored for 0.1, {{eval:number(ch01.tenth_gap()[0] * 1e18, 3)}} above the tenth, and its neighbours one spacing of {{eval:number(ch01.tenth_gap()[2] * 1e18, 4)}} to either side. The shaded bar is the quantity of the decimal 0.1, from the float below the stored one to the float above it.
:::

How fast they accumulate is a short calculation, on a clock that adds its step to a running total, t ← t + d, with d the stored tenth. Let $s_k$ be the total after k additions and $E_k$ = $s_k$ − k d its accumulated rounding, with E₀ = 0. The k-th addition rounds the exact sum $s_{k−1}$ + d, and by equation {{num:eq:standard-model}} it moves it by at most u times its size, which is at most k d + $|E_{k−1}|$. So

|E_k| ≤ |E_{k−1}| + u (k d + |E_{k−1}|) = (1 + u)|E_{k−1}| + u k d.  {#eq:sum-step}

Applying {{ref:eq:sum-step}} n times, each earlier term is multiplied by 1 + u once for each later addition, and

|E_n| ≤ u d Σₖ₌₁ⁿ k (1 + u)ⁿ⁻ᵏ ≤ (1 + u)ⁿ u d n(n + 1)/2.  {#eq:sum-bound}

The last factor is at most $e^{nu}$, which for every n below 10¹¹ exceeds 1 by less than 1.2 × 10⁻⁵. The bound grows as the square of the number of steps. At n = 3.6 × 10⁶, a hundred hours of tenths, it is {{eval:number(ch01.sum_bound(3600000), 2)}} s, and n d itself lies n × {{eval:number(ch01.tenth_gap()[0], 3)}} = {{eval:number(3600000 * ch01.tenth_gap()[0], 2)}} s from the exact n/10. The loop run in binary64 is off from n/10 by {{eval:number(ch01.clock_rows()[1], 2)}} s, inside the sum of the two because roundings of opposite sign partly cancel. A clock that computes t = n × d rounds once, however large n is. {{ref:fig:clocks}} sets three clocks side by side: the Patriot's register, the running sum, and the product n × d carried as a range, whose value lands on the exact count of tenths at every checkpoint and whose range, {{eval:number(ch01.clock_rows()[3], 2)}} s to either side after a hundred hours, bounds how far it could have strayed.

::: figure clocks
{{svg:ch01.three_clocks}}
Three clocks counting tenths of a second accumulate their errors at three rates. The errors are drawn on logarithmic scales, each worked against the exact count n/10 in fractions. The straight line rising from the left is the Patriot's register, n × 0.1 × (1 − 2⁻²⁰), which loses 9.5 × 10⁻⁸ s at every tick, in proportion to n. The line with dots is binary64 with 0.1 added to a running total n times; its error grows faster than n, as equation {{num:eq:sum-bound}} allows, and reaches {{eval:number(ch01.clock_rows()[1], 2)}} s at 3.6 million tenths. The shaded band is the range of the product n × 0.1, with 0.1 held as the quantity of {{ref:fig:tenth}}: its value is exact at every checkpoint, and its range grows as n times that of 0.1, to {{eval:number(ch01.clock_rows()[3], 2)}} s to either side at 3.6 million. The key names the three.
:::

::: sim
The scene's clock is the product n × dt, worked out afresh at each step (A0.22), so it rounds once at any n. `ch01.three_clocks` in `tools/book_figures/ch01.py` runs the three clocks to 3.6 × 10⁶ tenths and compares each with n/10 in `fractions.Fraction`; the range drawn is `n * decimal("0.1", SECOND)`, and `ch01.sum_bound` evaluates equation {{num:eq:sum-bound}}.
:::

{{ref:fig:clock-applet}} runs such a clock in the browser on the same arithmetic. With a step of 0.125 s or 1/64 s, both binary fractions, the running sum keeps perfect time for a million steps, since every partial sum is itself a binary64 number. With 0.1 s or 0.01 s it drifts at once.

::: figure clock-applet
{{applet:ch01.clock}}
A clock stepping by dt keeps exact time only when dt is a binary fraction; choose the step and the number of steps, and compare the clocks. The readout gives the exact time, the running binary64 sum with its error, the product n × dt with its range, and whether that range holds the exact time, compared in exact rationals. The chart draws how the errors grow with the number of steps: a line for the sum, a band for the product's range, and dots for the product's error, which sit on the floor of the chart when they are zero.
:::

Every answer so far has had one shape. A tenth is on no binary ruler, and it is held between two ticks of one; 9.80665 is on no binary ruler, and its quantity is the two floats around it; a running sum strays, and a bound fences how far. In each case a number the machine cannot hold is known by bounds the machine can. Whether that is a sound way to know a number, and what number the bounds then fix, is a question much older than the computer.

## Knowing a number by its bounds {#sec:reals}

The Greek geometers met the question first, with lengths. The diagonal of a square and its side have no common measure: no fraction p/q is the ratio of the one to the other, since p² = 2q² would need p even, then q even, and so on without end. A ratio that no fraction states could still be compared with every fraction, and found larger than some and smaller than others; and that comparison, two thousand years later, became the definition of a real number. The story is the answer to the question {{ref:sec:binary64}} left, and it is told here in its own order.

Book V of Euclid's *Elements* defines when two ratios of magnitudes are the same. An anonymous scholium to the book, perhaps by Proclus, reports that "some say" it is "the discovery of Eudoxus, the teacher of Plato".{{index:Eudoxus}}[@euclid1908elements, 112] In Heath's translation, Definition 5 reads:

> Magnitudes are said to be in the same ratio, the first to the second and the third to the fourth, when, if any equimultiples whatever be taken of the first and third, and any equimultiples whatever of the second and fourth, the former equimultiples alike exceed, are alike equal to, or alike fall short of, the latter equimultiples respectively taken in corresponding order.[@euclid1908elements, V Def. 5, 114]

Each fraction n/m here is a tick, and the definition says which ticks lie below a ratio and which above. In modern notation, with a, b, c and d the four magnitudes and m and n any positive whole numbers, the ratios a : b and c : d are the same when

m a > n b ⇔ m c > n d,  {#eq:eudoxus}

and likewise with = and with < in place of >. Read on the number line, m a > n b says that the ratio a/b exceeds the fraction n/m. The definition therefore compares a ratio with every fraction at once: two ratios are the same when every fraction falls on the same side of both. A ratio is fixed by which ticks of every ruler lie below it and which above, the very information a pair of ticks gives about a tenth at one level of the binary ruler. The mapping keeps the comparison with all fractions and the whole numbers it is stated in. It reinterprets what is compared: Euclid compares magnitudes of one kind, two lengths or two areas, and nowhere calls a ratio a number. What the modern form adds is the ratio as a point of a line of numbers, a real number a/b on which arithmetic can be done. Heath, in his note on the definition, sets it beside Dedekind's theory below and finds "an exact correspondence, almost coincidence".[@euclid1908elements, 124]

Archimedes{{index:Archimedes}} applied the bracketing to the circle, in Proposition 3 of *Measurement of a Circle*. In Heath's translation:

> The ratio of the circumference of any circle to its diameter is less than 3 1/7 but greater than 3 10/71.[@archimedes-circle, Prop. 3, 93]

{{chronology:archimedes-circle}}He drew regular polygons of 96 sides outside and inside a circle, starting from the hexagon and doubling the number of sides four times ({{ref:fig:archimedes}}). The circle's circumference lies between the two perimeters, and he bounded each perimeter by a ratio of whole numbers, worked by hand at every doubling: the inscribed 96-gon's perimeter exceeds the diameter in the ratio 6336 : 2017¼, and the circumscribed one's falls short of the ratio 14688 : 4673½.[@archimedes-circle, 95–98] Each square root along the way is replaced by a fraction on the safe side. He starts from 265/153 < √3 < 1351/780, with no word on how he found them,[@archimedes-circle, 93–95] and uses the lower bound where the circumscribed polygon needs a quantity too small and the upper one where the inscribed polygon needs a quantity too large, so that every rounding widens the bracket. Each time he replaced a number he could not compute exactly by one he could, he moved it outward, away from the side the bound protects. The table maps the statement to its modern form.

| In Archimedes's proposition | In modern form | What changes |
|---|---|---|
| the ratio of the circumference to the diameter | the number π = C/d | carried over as a ratio; reinterpreted as a real number |
| less than 3 1/7 | π < 22/7 = 3.142857… | the upper end of a range |
| greater than 3 10/71 | π > 223/71 = 3.140845… | the lower end of a range |
| polygons of 96 sides outside and inside | 96 sin(π/96) < π < 96 tan(π/96) | the method, now written with sines |
| 265/153 and 1351/780 for √3, each on its safe side | rounding outward | carried over unchanged |
| two statements, "less than" and "greater than" | one range [223/71, 22/7], midpoint 3.141851, radius 0.001006 | added: the range as one object |

The range has width 1/497 = 0.002012 and holds π = 3.141593. The proposition is a computation with a proven error bound, more than two thousand years before the standard model.

::: figure archimedes
{{svg:ch01.archimedes_bounds}}
Archimedes's bound on π is a range, proven by polygons. Left: a circle between an inscribed hexagon (blue), whose perimeter is 3 diameters, and a circumscribed one (amber), 2√3 = 3.46 diameters; Archimedes doubled the sides four times, to 96. Right: the range he proved, from 3 10/71 = 3.140845 to 3 1/7 = 3.142857 (blue), the ratios his 96-gons gave, 6336 : 2017¼ = 3.140910 and 14688 : 4673½ = 3.142827 (amber), and π = 3.141593 (pink, dashed) inside both. The positions are worked in exact fractions.
:::

Richard Dedekind{{index:Dedekind, Richard}} made the bracketing a definition. Lecturing on the calculus at the Polytechnic in Zürich in the autumn of 1858, he found that he could prove the theorem that a quantity which grows without exceeding a bound approaches a limit only by appeal to geometric intuition, and he resolved to find "a purely arithmetic and perfectly rigorous foundation for the principles of infinitesimal analysis". He succeeded, by his own date, on 24 November 1858, and published the result in 1872 as *Stetigkeit und irrationale Zahlen*, its preface dated 20 March 1872.[@dedekind1901essays, 1–3]{{chronology:dedekind-1872}} A *cut* is any division of the rational numbers into two classes A₁ and A₂ such that every number of A₁ is less than every number of A₂. Every rational number produces a cut, and Dedekind showed that some cuts are produced by none. For a positive integer D that is no square, put into A₂ every positive rational whose square exceeds D, and into A₁ every other rational. No rational has the square D, and neither class has an extreme member: for any positive x in A₁, the number

y = x(x² + 3D)/(3x² + D)  {#eq:dedekind}

is larger than x and still has its square below D.[@dedekind1901essays, 13–15] With D = 2 and x = 7/5 = 1.4, whose square 1.96 is below 2, equation {{num:eq:dedekind}} gives y = 1393/985 = 1.4142132, whose square falls short of 2 by 1.03 × 10⁻⁶; applied again it gives a fraction within 10⁻¹⁹ of √2 from below. Dedekind's step is then a definition: "Whenever, then, we have to do with a cut (A₁, A₂) produced by no rational number, we create a new, an irrational number α, which we regard as completely defined by this cut".[@dedekind1901essays, 15] The real number √2 is the cut: the set of fractions below it and the set above. Every range of rationals [a, b] with a in A₁ and b in A₂ holds it, and the cut is what all of them share.

Two other constructions appeared in the same year. Georg Cantor{{index:Cantor, Georg}} built a real number from a sequence of rationals a₁, a₂, … whose terms come closer together than any positive rational ε from some index on, $|a_{n+m} − a_n| < ε$ for every m: of such a sequence he wrote "Die Reihe (1) hat eine bestimmte Grenze b" ("the sequence (1) has a definite limit b"), the words to mean no more than that property, with a sign b attached to it.[@cantor1872ausdehnung, 123–124] Such sequences are now called Cauchy sequences.{{chronology:cantor-1872}} Charles Méray{{index:Méray, Charles}} had published an arithmetic theory of the irrational numbers on the same plan three years before, in 1869, the earliest rigorous one in print; it was not recognised at the time, and Cantor's is the work that shaped the subject.[@oconnor-meray] Eduard Heine{{index:Heine, Eduard}}{{chronology:heine-1872}} published a full account of numbers built this way in the same year, and his preface says who did what. The principles of Karl Weierstrass{{index:Weierstrass, Karl}} had spread through his lectures and copied lecture notes and had not been published by Weierstrass in an authentic form; Heine's paper set out mainly ideas he had received by word of mouth from others, Weierstrass above all; and he took from Cantor the idea of introducing the general numbers by these sequences, which he found a fortunate development of the original manner, in which the numbers are determined by the multiples of certain magnitudes contained in them, infinitely many (our translation).[@heine1872elemente, 172–173] Dedekind, reading Heine's and Cantor's papers as he finished his own, judged that Cantor's axiom agreed with what he called the essence of continuity.[@dedekind1901essays, 3] In 1888 he set his own theory beside "the two theories, different from it and from each other, which have been proposed by Weierstrass and G. Cantor, and which likewise are perfectly rigorous".[@dedekind1901essays, 36]

Nested intervals came into the argument through Cantor in 1874.{{chronology:cantor-1874}} To prove that any given sequence of real numbers misses some number in every interval, he took the first two terms of the sequence inside an interval (α … β), then the first two inside the interval they bound, and so on, producing intervals each of which encloses all those that follow it (in our translation); the lower ends increase and the upper ends decrease, each toward a limit, and a number between the limits lies in every interval and is no term of the sequence.[@cantor1874eigenschaft, 260–261] The principle he used, that a sequence of closed intervals each inside the one before has a point in all of them, is the property of the real line the decimal expansions of {{ref:fig:nested}} rest on: √2 lies in [1, 2], in [1.4, 1.5], in [1.41, 1.42], and in every interval of the sequence, and it is the one number that does.

::: figure nested
{{svg:ch01.nested_root_two}}
The square root of 2 is the one point in a sequence of nested intervals, one decimal digit to each. Each row is an interval drawn at the scale that gives it the same width: [1, 2], [1.4, 1.5], [1.41, 1.42], [1.414, 1.415] and [1.4142, 1.4143], each a tenth of the one above, the dashed lines marking which tenth. The pink mark, √2 = 1.414213562373…, lies inside every one.
:::

The principle Cantor used holds on Dedekind's line, and a few lines prove it. Dedekind took the continuity of the line to be the statement that every cut of the real numbers, a division into a lower class and an upper class with every member of the lower less than every member of the upper, is produced by exactly one real number α, the greatest of the lower class or the least of the upper.[@dedekind1901essays, 20] Let [a₁, b₁], [a₂, b₂], … be closed intervals, each inside the one before. Put into the lower class every x that lies below some aₙ, and into the upper class every other number. Every bₘ is in the upper class, since each aₙ is at most bₘ (for n ≤ m because aₙ ≤ aₘ ≤ bₘ, for n > m because aₙ ≤ bₙ ≤ bₘ), and every member of the lower class lies below some aₙ and so below every member of the upper. The cut is produced by one number α. It cannot be the greatest of the lower class: a number below some aₘ has a larger number, halfway to aₘ, still below it. So α is the least of the upper class. Being in the upper class, α is at least every aₙ; being its least member, α is at most every bₘ. It lies in every interval. If the widths bₙ − aₙ shrink below any positive bound, it is the only such number, since two numbers in every interval would hold the widths above the distance between them.{{index:nested intervals}}

The binary rulers of {{ref:sec:sizes}} make this concrete, and with it the passage from the machine's discrete numbers to the continuous line. Fix a positive real x, and for each precision p take the bracket of floats with p significant bits around it: the float at or below x and the next one above. A ruler of p + 1 bits has every tick of the ruler of p bits and one more between each pair, so each bracket lies inside the one before, and its width, the spacing $2^{e−p+1}$ of x's binade, halves at each step. By the theorem x is the one number inside every bracket: the real line is what the floats become as their precision grows without end, and each finite precision leaves x known to within one spacing of its binade. Binary64 stops at p = 53. Its bracket is one ulp wide, and the quantity of {{ref:sec:four}}, from the float below fl(x) to the float above, holds that bracket: the error of replacing the line by the grid is bounded at the stage where the machine stops.

Peter Gustav Lejeune Dirichlet{{index:Dirichlet, P. G. Lejeune}} built none of these constructions, and his part in the story is the one Dedekind recorded. In the preface of *Was sind und was sollen die Zahlen?* (1888), Dedekind wrote that from his point of view it is self-evident "that every theorem of algebra and higher analysis, no matter how remote, can be expressed as a theorem about natural numbers, — a declaration I have heard repeatedly from the lips of Dirichlet", adding that to carry the reduction out in every proof would be a "wearisome circumlocution", "just as far from Dirichlet's thought".[@dedekind1901essays, 35] Dirichlet stated the programme, as Dedekind reports it; Dedekind, Cantor, Heine and Weierstrass carried it out for the real numbers.

Archimedes did by hand what the machine must do at every step. He carried a pair of bounds through a long computation of square roots, sums and ratios, and at each operation chose the result's bounds on the side that kept the bracket true. A computer that holds every number by its two ends needs the same choice made for each of its operations, by a rule it can follow without judgement.

## Arithmetic on ranges {#sec:ranges}

The rule was found twice, independently, in the same year. Teruo Sunaga{{index:Sunaga, Teruo}}{{chronology:sunaga-1958}}, in a paper received in February 1958, began from the computation of √2: "the figure 1 here denotes the interval [1, 2] which contains all the real numbers from 1 to 2. Similarly, the numeral 1.4 denotes the interval [1.4, 1.5], 1.41 denotes [1.41, 1.42], etc."[@sunaga1958theory, 29–30] Those are the nested intervals of {{ref:fig:nested}}, and the readings of a numeral drawn in {{ref:fig:line}}. From them he drew the conclusion that "the concept of an interval is more fundamental than that of a real number", and that a rounded numeral such as 1.414 "should be regarded as denoting the interval [1.4135, 1.4145]". He carried the idea into physics: it is better to describe a physical quantity by an interval and say "A body exists in interval X when time is in interval T", in place of a point at an instant.[@sunaga1958theory, 30] Ramon Moore{{index:Moore, Ramon E.}}, by his own later account as E. R. Hansen reports it, conceived interval arithmetic in the spring of 1958; he described its implementation on a computer in a Lockheed report of January 1959, wrote his doctoral dissertation on it at Stanford in 1962, and published *Interval Analysis* in 1966{{chronology:moore-1966}}, the book with which, in Hansen's words, interval analysis "is often said to have begun".[@hansen2001moore; @moore1966interval] Sunaga's intervals and Moore's carry their two ends, as the quantities of this book do.

Every operation must keep one rule, the *inclusion property*:{{index:inclusion property}} if each operand's range holds the exact value it stands for, the result's range holds the exact result. Write a range [l, u] by its lower end l and its upper end u. The task for each operation is then to find, from the operands' ends, two floats that are sure to lie below and above every exact result the operands allow, and the machine's own rounding must not spoil the guarantee.

Rounding is handled once for all the operations. An end is computed in binary64, which rounds it to the nearer float s. If the exact end lies below s, it lies nearer to s than to the float below s, since s is the nearer of the two; so the float below s lies below the exact end. One step down from a computed lower end, and one step up from a computed upper end, therefore give floats that hold the exact ends. This is *outward rounding*,{{index:outward rounding}} Archimedes's choice of 265/153 and 1351/780 made by rule: every rounding of a bound moves it away from the number it bounds, so a range can only widen. Where the machine can tell that its rounding already went outward, the step can be saved, and {{ref:ch:IA}} shows how it tells.

The sum is the simplest case. If x lies in [$l_a$, $u_a$] and y in [$l_b$, $u_b$], then x + y lies in [$l_a$ + $l_b$, $u_a$ + $u_b$], since adding the inequalities $l_a$ ≤ x ≤ $u_a$ and $l_b$ ≤ y ≤ $u_b$ gives

l_a + l_b ≤ x + y ≤ u_a + u_b:  {#eq:sum-ends}

a sum's range is its operands' ranges laid end to end. The ends are then rounded outward. The negative of [l, u] is [−u, −l], exactly, and a difference is a sum with a negative.

A product spreads further, and its ends need a short argument. Hold y fixed: x y is then a straight-line function of x, and on [$l_a$, $u_a$] a straight line takes its least and greatest values at the ends. So for each y the extremes are at x = $l_a$ or x = $u_a$, and the same argument with x held at either end puts them at y = $l_b$ or y = $u_b$. The least and the greatest of x y over both ranges are among the four *corner* products,

l_{ab} = min(l_a l_b, l_a u_b, u_a l_b, u_a u_b),  u_{ab} = max(l_a l_b, l_a u_b, u_a l_b, u_a u_b),  {#eq:product-ends}

each rounded outward. {{ref:fig:rectangle}} draws the product of a = 3 ± 0.4 and b = 2 ± 0.3 as an area. The greatest corner is 3.4 × 2.3 = 7.82, the least 2.6 × 1.7 = 4.42, and the range [4.42, 7.82] lies unevenly about the product of the values, 6, reaching 1.82 above it and 1.58 below. A range carried as a midpoint and one radius must give the larger reach to both sides and so claims [4.18, 7.82]; a range carried by its two ends keeps the narrower side.

::: figure rectangle
{{svg:ch01.product_rectangle}}
The product of two ranges is fixed by its corners. The operands are a = 3 ± 0.4 and b = 2 ± 0.3, drawn as the sides of a rectangle of area ab = 6. The shaded strips along the top and the right are the areas |a| $r_b$ = 0.9 and |b| $r_a$ = 0.8 by which the greatest corner, 3.4 × 2.3 = 7.82, exceeds ab, with the small corner square $r_a$ $r_b$ = 0.12. At the least corner, 2.6 × 1.7 = 4.42, the two strips are taken away and the square comes back, so the range reaches 1.58 below 6 and 1.82 above it. The lines beneath give the product as the quantities compute it, {{eval:ch01.ends(ch01.product_box(), 4)}}, written {{eval:ch01.written(ch01.product_box(), "g")}}.
:::

A quotient x/y follows the same pattern, provided no value of the divisor's range is zero. For fixed y the quotient is a straight-line function of x; for fixed x, on either side of zero, it rises or falls steadily with y. Its extremes are again at the corners, the four quotients of the ends. A divisor whose range holds zero allows quotients of any size, and no range holds them all: such a division is refused. A square root rises steadily on the numbers from zero up, so the root of [l, u] lies in [√l, √u], each end rounded outward, and a range that reaches below zero is refused, since some of the numbers it holds have no real root.

::: sim
`Quantity.__add__`, `__mul__`, `__truediv__` and `sqrt` in `engine/tier0_kinematics_scalar/quantity.py` compute equations {{num:eq:sum-ends}} and {{num:eq:product-ends}} and the quotient's and the root's corners, each end rounded outward; the proofs stand in their comments (A0.8). The step is saved where Knuth's TwoSum or Dekker's TwoProduct shows that the rounding already went outward ({{ref:ch:IA}}). A divisor whose range holds zero, or a root's argument that may be negative, raises `IndeterminateError` (A0.11). The radius printed with a quantity is derived from its ends, the larger of value − lower and upper − value, each rounded up.
:::

::: example fall-time A range through a computation
A ball falls from rest through a height h under the standard acceleration g = 9.80665 m/s², and the time of the fall is t = √(2h/g). The formula is taken here as given; {{ref:ch:2}} derives it from Galileo's measurements, and only its arithmetic matters now. The question is how the range of t is built, operation by operation, and how it changes when h is measured.

The strategy is to enter each number as what it is and to follow the ends through the operations: g, then 2h, then 2h/g, then its square root ({{ref:fig:growth}}). Take first h = 20 m exactly. The quantity g is the range of {{ref:sec:four}}, {{eval:ch01.written(ch01.g_quantity())}}. The product 2h = 40 m is exact. The quotient 40/g takes the corners of g's two ends and rounds each outward, giving {{eval:ch01.written(ch01._fall_chains()[0][3])}}. Its square root gives t = {{eval:ch01.written(ch01._fall_chains()[0][4])}}, good to fifteen significant figures. Now let h be measured, 20 m ± 5 mm. Entered as a quantity it is written {{eval:ch01.written(ch01._fall_chains()[1][0], "g")}}: the radius 0.005 has no exact binary form, its float lies a little above it, the ends are rounded outward, and the two-digit radius is rounded up to hold them. Then 2h is {{eval:ch01.written(ch01._fall_chains()[1][2], "g")}}, the quotient {{eval:ch01.written(ch01._fall_chains()[1][3], "g")}}, and the fall time {{eval:ch01.written(ch01._fall_chains()[1][4], "g")}}. Rounding now contributes about one part in 10¹² of the range; the measurement contributes the rest.

What this signifies is that a range answers for every source of error put into it and for nothing else. With exact inputs it bounds the rounding, and fifteen figures of a fall time say nothing about a falling ball: a ball timed in a laboratory is timed to perhaps a millisecond, and the pull of the Earth at a real place differs from the standard g by up to half a percent. With a measured input it carries the measurement through: 0.025 % of h gives 0.0125 % of t, half the relative spread, as the square root halves it. How well the inputs are known is the question of {{ref:sec:measured}}.
:::

::: figure growth
{{svg:ch01.interval_growth}}
A range grows, or stays put, as it passes through a computation. The bars are the radii of the five quantities on the way to the fall time t = √(2h/g), on a logarithmic scale, with g held as the quantity of the decimal 9.80665; a radius of zero sits on the floor. The bars of the first kind in the key take h = 20 m exactly: 2h has radius 0, 2h/g {{eval:number(ch01._fall_chains()[0][3].radius, 2)}} s² and t {{eval:number(ch01._fall_chains()[0][4].radius, 2)}} s. The bars of the second kind take h = 20 m ± 5 mm: 2h has radius {{eval:number(ch01._fall_chains()[1][2].radius, 2)}} m, 2h/g {{eval:number(ch01._fall_chains()[1][3].radius, 2)}} s² and t {{eval:number(ch01._fall_chains()[1][4].radius, 2)}} s.
:::

Two quantities {{define:agrees|agree}} when their ranges overlap, that is, when each one's lower end lies at or below the other's upper end:

l_a ≤ u_b  and  l_b ≤ u_a.  {#eq:agree}

Agreement is the test of equality between quantities, and it is one-sided. Disjoint ranges prove that the numbers they stand for differ, since each holds its own. Overlapping ranges show only that the computation found no difference at its precision: they may stand for one number, or for two that differ by less than the overlap. The sum 0.1 + 0.2 shows the two tests apart. In binary64 the comparison 0.1 + 0.2 == 0.3 is false: the sum is {{eval:repr(0.1 + 0.2)}} and the stored 0.3 is 0.299999999999999988898. As quantities, the decimal 0.1 plus the decimal 0.2 is the range {{eval:ch01.ends(ch01.tenths_summed()[0])}}, and the decimal 0.3 is {{eval:ch01.ends(ch01.tenths_summed()[1])}}. The ranges overlap, so the two agree, and both hold the exact 3/10. {{ref:fig:agree}} repeats the comparison for any three decimals.

::: figure agree
{{applet:ch01.agree}}
Binary64's == and the agreement of ranges give different verdicts on the same sums; type three decimals a, b and c and compare them. The readout sets the floating-point test a + b == c beside the agreement of the quantity a + b with the quantity c, and checks in exact rationals that the sum's range holds the exact sum of the two decimals as written.
:::

::: sim
`agrees(a, b)` in `engine/tier0_kinematics_scalar/quantity.py` is equation {{num:eq:agree}}, computed as whether the range of a − b holds zero, and `==` between two quantities raises an error (A0.9). A run is validated in the sense of the overlap: its ranges overlap the calculator's at every step (A0.29), and a run whose ranges separate has broken an error bound, which stops it.
:::

A quantity of this kind is a *scalar*: one number with its range and its unit, such as a time, a mass or the length of a path. {{ref:ch:3}} builds a vector from scalars, one for each axis of a frame, and a scalar times a vector multiplies each component by the scalar, by the corner rule of equation {{num:eq:product-ends}}. A time t = 0.1 s, held as the decimal's quantity, times a velocity v = (3, 4) m/s, whose components are exact, gives a displacement whose components are {{eval:ch01.written(ch01.scaled_velocity()[2][0])}} and {{eval:ch01.written(ch01.scaled_velocity()[2][1])}}. The second is the range of t scaled by 4, a power of two, so its ends are exact multiples of t's and its radius four times t's. The first is the range of t scaled by 3; each corner product rounds, its ends move outward, and its radius comes out a little wider than three times t's. The length of v, the square root of the sum of its squared components, is {{eval:ch01.written(ch01.scaled_velocity()[3])}} exactly, and the length of t v is {{eval:ch01.written(ch01.scaled_velocity()[4])}}, again a scalar with a range. The four forms of {{ref:sec:four}} hold for every component: a component is a real number, written as a decimal, stored as a float, and known as a quantity.

The Patriot's second question now has its answer. Suppose the register had kept its tenth as a range, the two ticks of {{ref:sec:line}}, [838860/2²³, 838861/2²³] s, and the clock had multiplied the count by that range. After a hundred hours, 3.6 million tenths, the clock would have read {{eval:ch01.ends(ch01.chopped_clock(100), 12)}} s, written {{eval:ch01.written(ch01.chopped_clock(100), ".9g")}}. The exact time, 360 000 s, lies inside, and the range itself states that the clock could be wrong by nearly half a second. A tracking program reading that range would have known its time to no better than the Scud's flight over several hundred metres. With the tenth entered as the decimal's quantity of {{ref:fig:tenth}}, the same product carries the range ± {{eval:number(ch01.clock_rows()[3], 2)}} s. In each case the number carries its error with it, and a reader of the number can see how far to trust it.

A range answers for every rounding a computation makes. It cannot answer for a number that is right in every digit and wrong in kind.

## A number of something {#sec:dimensions}

On 23 September 1999 NASA's Mars Climate Orbiter fired its engine to enter orbit around Mars and was not heard from again. The Mishap Investigation Board found that a ground program, "Small Forces", had written the impulses of the craft's thruster firings into a file in pound-force seconds where the interface specification required newton seconds, so that the navigation software underestimated each impulse by a factor of 4.45.[@mco1999phase1, 6, 14, 16] The orbit determined from the undersized impulses placed the craft higher than it was. The estimates made afterwards put its closest approach to Mars at 57 km, against 80 km as the lowest it could survive ({{ref:fig:mco}}).[@mco1999phase1, 13–14] Every number in the file may have been right to its last digit. What it lacked was the statement of what it was a number of.

::: figure mco
{{svg:ch01.mco_periapsis}}
The Mars Climate Orbiter's first closest approach to Mars fell, estimate by estimate, below the altitude the craft could survive. Each bar is one altitude of the Mishap Investigation Board's Phase I report, labelled at the left with what it is and at its end with its value. The last trajectory correction aimed for 226 km; orbit determination in the week before gave 150 to 170 km, the lighter part of its bar; an hour before orbit insertion, 110 km. The dashed upright line and its bar mark 80 km, the lowest altitude the craft could survive; the bottom bar is the estimate made afterwards with the small forces read in newton seconds, 57 km.
:::

A number in physics is a number of something. Every quantity has a *dimension*, a product of powers of the base dimensions,

[q] = L^a T^b M^c I^d Θ^e,  {#eq:dimension}

with whole exponents: length L, time T and mass M for mechanics, electric current I, and temperature Θ. A quantity is held in the SI unit of its dimension, metres, seconds, kilograms, amperes, kelvins and their products, so that its number says how many of that unit it holds. Three rules follow from what a dimension means. Quantities add, subtract and compare only when their dimensions are equal, so 20 m + 2 s is refused, and so is a comparison of a length with a time. Products and quotients add and subtract the exponents, so a length divided by a time squared is an acceleration, L T⁻². And a function such as the sine takes only a dimensionless argument: its value at an angle x is approached by the sums x, x − x³/6, x − x³/6 + x⁵/120, …, which add powers of x, and a length could not be added to a length cubed.

A check of dimensions would have passed the orbiter's file. A pound-force second and a newton second are both impulses, of dimension M L T⁻¹. What the check cannot see is a unit. One unit for each dimension, and no other, closes that door: a value in pound-force seconds can then enter a computation only through a conversion written out, 1 lbf = 0.45359237 kg × 9.80665 m/s², both factors exact by definition.[@nist2008sp811, 53 nn22–23] As quantities their product is {{eval:ch01.written(ch01.pound_force())}}, the range {{eval:ch01.ends(ch01.pound_force())}}, which holds the exact 4.4482216152605 N; the board's 4.45 is that factor rounded to three figures. The second factor is the g of {{ref:sec:four}}.

::: sim
`Dimension` in `engine/tier0_kinematics_scalar/quantity.py` holds the five exponents; adding quantities of different dimensions raises `DimensionError` (A0.5, A0.6). Current entered with the fields (A0.41) and temperature with many bodies (A0.42). [The Mars Climate Orbiter's impulses](preset:MARS_CLIMATE_ORBITER) gives two craft the same file of thruster firings, one read in lbf s as flown and one read in N s as navigated; the second receives each impulse short by the share {{eval:number(ch01.unmodelled_share().value, 4)}}, 1 − 1/4.4482216152605, and falls behind the first. The board's figures are the record `MARS_CLIMATE_ORBITER` in `simulation/datasets/mars_climate_orbiter.py`.
:::

The rules are also a tool for finding a law. Suppose that the time t a body takes to fall from rest through a height h depends on h and on the acceleration g of falling bodies, and on nothing else. Then t = C h^α g^β for some dimensionless number C and exponents α and β, and the dimensions of the two sides must match:

T = L^α (L T⁻²)^β = L^{α+β} T^{−2β}.  {#eq:dimension-match}

Matching the powers of T gives β = −½, and matching the powers of L gives α = −β = ½. The fall time is therefore

t = C √(h/g).  {#eq:fall-scaling}

Without solving any equation of motion, equation {{num:eq:fall-scaling}} says that a fall four times as high takes twice as long, that the mass of the body cannot enter (no other quantity could cancel its kilograms), and that a fall on the Moon, where g is six times smaller, takes √6 times as long from the same height. It is the form of the formula used in {{ref:ex:fall-time}}, found from the dimensions alone. Walter Lewin{{index:Lewin, Walter}} opens MIT's introductory mechanics course with this argument and tests it by dropping an apple from 3.000 m and from 1.500 m.[@lewin1999lecture1] What dimensions cannot supply is the number C; {{ref:ch:2}} finds it from the law of fall, C = √2.

A range answers for rounding, and a dimension with one unit answers for kind. Both concern what the computation does with its inputs. The inputs themselves, when they come from measurement, bring an error of another sort.

## Numbers from measurement {#sec:measured}

Three kinds of number enter a physical computation, and their errors are of different kinds.

A *definition* is exact by agreement. The standard acceleration of gravity is the conventional value 9.80665 m/s²;[@nist2008sp811, 53 n23] the speed of light has been exact since 1983, and the Planck constant, which now defines the kilogram, since 20 May 2019.[@bipm2019si, 119, 128, 148] A definition enters as a decimal, and its range covers only the gap to binary, as in {{ref:sec:four}}.

A *computed* number has a range that holds its exact value, by the arithmetic of {{ref:sec:ranges}}, so long as its inputs' ranges hold theirs.

A *measured* number has no such range. A length measured many times gives results that scatter, and no finite set of readings fixes a stretch the true length is sure to lie in. What a careful experimenter reports is a best estimate and a *standard uncertainty*{{index:standard uncertainty}} σ, the standard deviation of the distribution from which the estimate is drawn, by the conventions of the *Guide to the Expression of Uncertainty in Measurement*{{chronology:gum1993}}.[@jcgm2008gum, §2.3.1] The Newtonian constant of gravitation, as CODATA recommended it in 2022, is

G = 6.674 30(15) × 10⁻¹¹ m³ kg⁻¹ s⁻²,  {#eq:G}

where the digits in parentheses give σ in the last two places, 0.000 15 × 10⁻¹¹.[@mohr2025codata] A measurement says that values far from 6.674 30 × 10⁻¹¹ are improbable, and how improbable, if the experiment's errors are understood. It cannot exclude them.

A measured figure therefore enters a computation with a range of 3σ either side, and every statement that rests on it is a statement of probability. A theory's prediction is compared with a measurement by counting their separation in standard uncertainties, z = |P − m|/σ, and since a prediction is itself a range, the least z the range allows is taken. The two *agree* when the least separation is at most 3σ, *disagree* when it exceeds 5σ, and stand *in tension* between ({{ref:fig:verdicts}}). For a normal distribution a deviation beyond 3σ in either direction has a probability of 0.27 %, and one beyond 5σ in a given direction about 3 in 10⁷, the threshold physics asks before it announces a discovery; {{ref:ch:C}} derives both from the normal distribution ({{ref:sec:C/coverage}}). Each verdict is labelled statistical, since a measurement proves no range.

::: figure verdicts
{{svg:ch01.verdicts}}
A prediction is judged by how many standard uncertainties its range lies from a measurement. The axis counts σ, with the measured value at zero on the dashed line; the shaded bands are the stretches of agreement (within 3σ), tension (3σ to 5σ) and disagreement (beyond 5σ), each named above. Each bar is a prediction's range, labelled at its left with its verdict and the least separation the range allows. The figure illustrates the rule and holds no measured figure.
:::

::: sim
`simulation.data.measured` holds a measured figure with its σ and its source, its range at 3σ (A0.40), and `simulation.data.compare` returns the verdict and the least separation in σ; `ch01.verdicts` draws three of its verdicts. G is the record `CODATA_2022["gravitational constant"]` in `engine/tier0_kinematics_scalar/records.py`, {{eval:ch01.written(ch01.gravitation().value, "g")}} with σ = {{eval:number(ch01.gravitation().sigma.value, 2)}} in SI units.
:::

A figure printed without any uncertainty is the hardest case, and the chapter's first table is one. The GAO's six inaccuracies are printed to four places of seconds with no statement of their precision, and they were themselves computed from the register. Read as measurements they cannot be given a σ, and set beside a prediction they give no verdict: they are statements. What can be checked is their digits, and {{ref:sec:patriot}} checked them: the register's lag, rounded to four places, reproduces every one. Printed digits are a habit of writing and no measure of precision in general. Boyle's table of 1662, read as though each figure were good to half a unit in its last digit, disagrees with Boyle's own law at 7 to 8σ. Such a figure is held with its σ unknown, and its comparisons stay undecided until a σ is found: from the source's own statement of its precision, from the scatter of repeated readings, or from the scatter of a table about a model, which cannot then test that model.

::: sim
The Patriot's six figures are `stated` records in `simulation/datasets/patriot.py`, with no σ, and `compare` returns "undecided" beside any prediction (A0.40). `quoted("2.02", SECOND)` reads a figure as good to half a unit of its last digit, 2.015 to 2.025 s, for a source that says its digits are its precision. Boyle's 7 to 8σ is worked in `docs/DATA.md`.
:::

## What a range cannot know {#sec:dependency}

A range holds the exact value, and that is the whole of its promise. It does not promise to be narrow, and it does not record where it came from.

Take x = 2 ± 0.1 m. One number less itself is zero whatever its range, so x − x is exactly 0 m. Now form y = x × 1, which has the same value and the same range, and compute y − x. Arithmetic one operation at a time sees two quantities, each anywhere within its range, and returns a range holding every difference they allow, written {{eval:ch01.written(ch01.dependency()[1])}}: the radius is larger than the value, zero, and the range is written as a bound on the size of the number. The range holds the truth, and it is as wide as it would be had x and y been measured independently, because nothing in a range records that y was made from x. This is the *dependency problem* of interval arithmetic,{{index:dependency problem}} the price of an arithmetic that works one operation at a time.[@moore1966interval] The same effect turns (0.1 + 0.2) − 0.2 into {{eval:ch01.written(ch01.tenths_summed()[2])}}, a range {{eval:number(ch01.tenths_summed()[2].radius / ch01.tenth().radius, 2)}} times as wide as that of the 0.1 it began from, {{eval:ch01.written(ch01.tenth())}}.

A range can also hold the truth and be too wide to use. The difference of two decimals that agree in their first fifteen figures, 1.000000000000001 − 1, is {{eval:ch01.written(ch01.cancellation(), "g")}}: the exact answer, 10⁻¹⁵, lies inside, and the radius is {{eval:number(ch01.cancellation().radius / ch01.cancellation().value, 2)}} of the value. Each input was known to sixteen figures, and the subtraction cancelled fifteen of them; the rounding of each input, small beside 1, is large beside the difference. A range is as good as the computation that made it, and a computation that subtracts nearly equal numbers spends its precision.

::: sim
`Quantity.__sub__` returns exactly zero for a quantity less itself (A0.20) and treats every other pair as independent. `written_range` writes a range whose radius exceeds its value as |x| ≤ B (the owner's item 42), so a loose range cannot pass as a zero.
:::

The question the chapter opened with has its answer, and the answer has its edges. A number that is to be trusted carries its range, the two ends that hold its exact value, kept true through every operation by rounding outward; it carries its dimension, in one unit; and if it was measured, it carries its standard uncertainty, which makes every verdict on it a statement of probability. The range does not know where its number came from, and it widens wherever a computation repeats a quantity or cancels one against another. The Patriot's clock, with its tenth held as a range, would have shown nearly half a second of doubt after a hundred hours, and the orbiter's file, with one unit per dimension, could not have been read in the wrong one.

None of this yet says anything about motion. A falling body's place changes at every instant, and a computer can only take steps. {{ref:ch:2}} opens on a page of Galileo's{{index:Galilei, Galileo}} working notes, eight distances measured four hundred years ago without a digit of stated error, and asks what law a falling body obeys, and how a computation that takes steps can follow it with a bound on how far its steps have strayed.

## The mathematics of the chapter {#sec:mathematics}

Two results the chapter uses are proved here in full, since their proofs would have broken the line of the argument where they were used.

The first says which fractions stand on a ruler's ticks. {{ref:sec:line}} showed that p/q is a tick of the ruler of spacing 1/Q when q divides Q, and that 1/10 is on no binary ruler. The converse of the first, for a fraction in lowest terms, rests on a property of whole numbers. Let p and q be whole numbers with no common factor above 1, and among all the positive numbers of the form a p + b q, with a and b whole numbers of either sign, let d be the least. Divide p by d: p = k d + r with 0 ≤ r < d. Then r = p − k(a p + b q) is again of the form a p + b q, and it is smaller than d, so it is not positive: r = 0, and d divides p. In the same way d divides q, so d = 1, and 1 = a p + b q for some a and b. Now suppose q divides p Q. Then Q = a p Q + b q Q, a sum of two multiples of q, so q divides Q. Applied to a tick: if p/q in lowest terms equals k/Q, then p Q = k q, q divides p Q, and so q divides Q. A fraction in lowest terms therefore stands on the ruler of spacing 1/Q exactly when its denominator divides Q. On the binary ruler of spacing 2⁻ᵐ this asks q to divide 2ᵐ. An odd prime r dividing q would then divide 2 × 2ᵐ⁻¹, and by the same property, since r shares no factor with 2, it would divide 2ᵐ⁻¹, and so on down to 2, which it cannot divide. The denominator has no odd prime factor: a fraction in lowest terms stands on some binary ruler exactly when its denominator is a power of two.

The second says that a written range holds the stored one. A quantity stored with ends l and u is written m′ ± r′, where m′ is the value printed to the digits chosen and r′ a two-digit decimal. The text stands for the stretch [m′ − r′, m′ + r′]. Every x in [l, u] has x − m′ ≤ u − m′ and m′ − x ≤ m′ − l, so |x − m′| is at most the larger of u − m′ and m′ − l. Rounding that larger distance up to two significant digits gives an r′ at least as large, and then every x in [l, u] lies within r′ of m′: the written stretch holds the stored one. The comparison is made in exact fractions, since m′, l and u are all exact rationals, so no rounding enters the proof. When the larger distance exceeds the size of m′, the range holds zero and numbers of either sign, and it is written as |x| ≤ B with B the larger of |l| and |u|, rounded up, which holds every x in [l, u] since |x| is at most the larger of |l| and |u| there.

## Problems

::: problem binary-steps conceptual
A running sum of 0.125 s steps keeps exact time for a million steps, and a running sum of 0.1 s steps drifts at once. Which property of the step decides this?
::: shows
That a fraction in lowest terms is a binary64 number (within range and precision) exactly when its denominator is a power of two ({{ref:sec:mathematics}}); that 0.125 = 1/8 is one, so every partial sum k/8 below 2⁵⁰ is itself exact and no addition rounds; and that 1/10 has the factor 5 in its denominator, so its stored value is already off and every addition can round.
:::

::: problem four-forms conceptual
Carry 0.1 s through the four forms of {{ref:sec:four}}: name the exact real, the written decimal, the binary64 float and the quantity, and say which of them the Patriot's register held.
::: shows
The real 1/10; the string 0.1; fl(0.1) = 3602879701896397/2⁵⁵, {{eval:number(ch01.tenth_gap()[0], 3)}} above 1/10; the quantity, from the float below fl(0.1) to the float above, {{eval:ch01.ends(ch01.tenth())}} s; and that the register held a fifth object, the 23-place cut 0.1 × (1 − 2⁻²⁰), below the real by 9.54 × 10⁻⁸, with no range at all.
:::

::: problem overlap conceptual
Two ranges overlap. Does it follow that the numbers they stand for are equal? Two ranges are disjoint. Does it follow that the numbers differ?
::: shows
The asymmetry of the agreement condition, equation {{num:eq:agree}}: disjoint ranges prove a difference, since each holds its exact value; overlapping ranges prove nothing either way, and show only that the computation found no difference at its precision.
:::

::: problem units conceptual
The Mars Climate Orbiter's impulses had the right dimension and the wrong unit. Give another pair of units of one dimension that could be confused in the same way, and state the rule of units that prevents the confusion.
::: shows
Any two units of one dimension (feet and metres, hours and seconds, electronvolts and joules), and the rule of one unit per dimension, under which a value in another unit can enter only through a conversion written out.
:::

::: problem cancel conceptual
Explain why the Patriot's clock error was harmless while both pulse times were converted the same way, and why it mattered once they were converted differently.
::: shows
That both readings lost the same fraction 2⁻²⁰ of their value, so their difference was short by 2⁻²⁰ of itself, about a microsecond in a second; and that with one reading chopped and the other converted accurately, the difference carried the whole loss of the chopped reading, 0.34 s after 100 hours.
:::

::: problem dirichlet conceptual
Say what Dedekind, Cantor, Heine, Weierstrass and Dirichlet each contributed to the arithmetic of the real numbers, by the sources of {{ref:sec:reals}}.
::: shows
Dedekind's cuts (found 1858, published 1872); Cantor's sequences of rationals whose terms draw together (1872) and his nested intervals (1874); Heine's account of 1872 built on Cantor's sequences and on Weierstrass's lectures; Weierstrass's own theory, spread through lectures and notes and unpublished by him; and Dirichlet's remark, reported by Dedekind, that every theorem of analysis can be expressed as one about natural numbers, with no construction of his own.
:::

::: problem ulp-tenth derivation
Find ulp(0.1) in binary64 from equation {{num:eq:ulp}}, and show that fl(0.1) lies within half an ulp of 1/10. Then find ulp(0.1) and fl(0.1) in the toy format of {{ref:fig:binades}}.
::: shows
That 0.1 lies between 2⁻⁴ and 2⁻³, so ulp(0.1) = 2⁻⁵⁶ = 1.39 × 10⁻¹⁷, and |fl(0.1) − 1/10| = 5.55 × 10⁻¹⁸ < 6.94 × 10⁻¹⁸; and that in the toy format 0.1 lies below ¼ among the subnormal numbers, spaced 1/16, so fl(0.1) = 1/8 by rounding to nearest, an error of 0.025, 0.4 of the spacing.
:::

::: problem ties derivation
Round 2⁵³ + 1, 2⁵³ + 3, 2⁵³ + 5 and 2⁵³ + 7 to binary64 by the rule of ties to even, and show that the four roundings sum to zero. What would they sum to if every tie were rounded up? What range must a quantity give the exact integer 2⁵³ + 1?
::: shows
That the spacing at 2⁵³ is 2, so each lies halfway between two floats; 2⁵³ + 1 goes down to 2⁵³ (−1), 2⁵³ + 3 up to 2⁵³ + 4 (+1), 2⁵³ + 5 down to 2⁵³ + 4 (−1), 2⁵³ + 7 up to 2⁵³ + 8 (+1), each to the float whose significand is even; the sum 0; +4 with every tie rounded up; and a range from the float 2⁵³ to the float 2⁵³ + 2, which holds it, written {{eval:ch01.written(ch01.big_integer(), ".17g")}}.
:::

::: problem archimedes-root derivation
Show that 265/153 < √3 < 1351/780, the bounds Archimedes used without explanation, by squaring, and find how far each lies from √3. Then show that the range [223/71, 22/7] has the midpoint 3.141851 and the radius 0.001006, and that it holds π.
::: shows
265² = 70225 < 3 × 153² = 70227 and 1351² = 1825201 > 3 × 780² = 1825200; the distances 2.5 × 10⁻⁵ and 4.9 × 10⁻⁷; the midpoint (223/71 + 22/7)/2 = 3123/994 and the radius 1/994, with |π − 3123/994| = 2.6 × 10⁻⁴ < 1/994.
:::

::: problem dedekind-map derivation
Show that Dedekind's map, equation {{num:eq:dedekind}}, satisfies y − x = 2x(D − x²)/(3x² + D) and D − y² = (D − x²)³/(3x² + D)², so that for x > 0 with x² < D the number y is larger than x and still below √D. Apply it to D = 3 from x = 17/10.
::: shows
The two identities expanded; their signs for x² < D; and y = 17(289 + 900)/(10(867 + 300)) = 20213/11670 = 1.7320480…, whose square falls short of 3 by about 9.8 × 10⁻⁶.
:::

::: problem corners derivation
Find the range of the product of a = −1 ± 2 and b = 3 ± 1 by the corner rule, equation {{num:eq:product-ends}}, and say which corner gives each end. Then find the ends of a difference a − b from equation {{num:eq:sum-ends}}.
::: shows
The ends [−3, 1] and [2, 4]; the corners −6, −12, 2 and 4, so the range [−12, 4], the lower end from $l_a$ $u_b$ and the upper from $u_a$ $u_b$, as the quantities give it, {{eval:ch01.ends(ch01.corner_example(), 3)}}; and the difference [$l_a$ − $u_b$, $u_a$ − $l_b$] = [−7, −1].
:::

::: problem pendulum-dimensions derivation
Suppose that the period T of a pendulum depends on its length L, the acceleration g of falling bodies and the mass m of its bob. Show by matching dimensions, as in equation {{num:eq:dimension-match}}, that T = C √(L/g) and that the mass cannot enter. What does the argument leave undetermined, and why can the amplitude of the swing enter without changing the dimensions?
::: shows
The exponents of L, T and M matched separately, with the mass's exponent forced to zero because no other quantity carries kilograms; the undetermined dimensionless C; and that an amplitude given as an angle is dimensionless, so C may depend on it (as {{ref:ch:13}} shows it does).
:::

::: problem sum-clock derivation
Unroll equation {{num:eq:sum-step}} to obtain equation {{num:eq:sum-bound}}, and show that the bound exceeds the product clock's one rounding, half an ulp of n d, by a factor that grows in proportion to n.
::: shows
The sum Σ k (1 + u)ⁿ⁻ᵏ written out from n applications of the step, each factor (1 + u)ⁿ⁻ᵏ at most (1 + u)ⁿ, and Σ k = n(n + 1)/2; half an ulp of n d bounded by u n d; and the ratio (1 + u)ⁿ (n + 1)/2.
:::

::: problem log-estimate estimate
On a logarithmic scale with decades 50 mm long, how far apart are the marks for the Earth's mean radius, 6.371 × 10⁶ m, and the Moon's mean distance, 3.844 × 10⁸ m? Read the distance back as a ratio.
::: shows
log₁₀(3.844 × 10⁸/6.371 × 10⁶) = log₁₀ 60.34 = 1.781 decades, 89 mm; and $10^{1.781}$ = 60.4, the Moon at about sixty Earth radii.
:::

::: problem drift-estimate estimate
A computation steps a clock by 0.01 s with t ← t + dt in binary64. Estimate from equation {{num:eq:sum-bound}} after how many steps its accumulated rounding could reach 1 ms, and how long a run that is; then compare with the clock of {{ref:fig:clock-applet}}.
::: shows
A step count of order 10⁷ from u d n²/2 = 10⁻³ s with d = 0.01 s (n ≈ 4 × 10⁷, about 4.2 × 10⁵ s, nearly five days of simulated time), and the observation that the applet's error is smaller, because roundings of opposite sign cancel.
:::

::: problem closing-speed estimate
The GAO's table gives a range-gate shift of 687 m after 100 hours, when the time's inaccuracy was 0.3433 s. Treating the shift as the inaccuracy times the speed at which the target closed, find that speed and compare it with the report's figure of Mach 5, 3750 miles an hour.
::: shows
A closing speed of 687/0.3433 = 2.0 km/s, set beside 3750 miles an hour = 1.68 km/s, and the remark that the report does not say which speed its table assumed.
:::

::: problem chopped-range estimate
Hold the Patriot's tenth as the range of its two ticks, [838860/2²³, 838861/2²³] s, and find the clock's range after 8 hours. At 3750 miles an hour, how far could the Scud have moved in the width of that range?
::: shows
After 288 000 tenths the range {{eval:ch01.ends(ch01.chopped_clock(8), 10)}} s, of width 288 000 × 2⁻²³ = 0.034 s, which holds the exact 28 800 s; and 0.034 s × 1676.4 m/s, about 58 m, against the 55 m the GAO prints for the gate's shift at 8 hours.
:::

::: problem drop-ranges computational
Evaluate `sqrt(2 * quoted("20.000", METRE) / decimal("9.80665", METRE_PER_SECOND_SQUARED))` in Python, with `quoted`, `decimal` and `sqrt` from the arithmetic of {{ref:sec:ranges}}, and compare the range with that of {{ref:ex:fall-time}} for h = 20 m ± 5 mm.
::: shows
The height read to the millimetre, {{eval:ch01.written(ch01.quoted_height(), "g")}}; the fall time {{eval:ch01.ends(ch01.fall_time_quoted(), 8)}} s, ten times narrower than with 5 mm, since a square root halves a relative spread and the spread of h is ten times smaller.
:::

::: problem dependency computational
In Python, with `x = Quantity(2.0, METRE, 0.1)`, evaluate `x - x`, `x * 1.0 - x` and `(x + x) - 2 * x`, and account for each range.
::: shows
Zero exactly for the first (one number less itself), {{eval:ch01.written(ch01.dependency()[1])}} for the second (two ranges of 0.1 m laid end to end, and the rounding of the ends), and {{eval:ch01.written(ch01.dependency()[2])}} for the third (two ranges of 0.2 m), each a true range that forgets where its operands came from.
:::

::: problem summed-decimals computational
Add `decimal("0.1", SECOND)` to a running total 10⁵ times, and compare the result's radius with that of `100000 * decimal("0.1", SECOND)`. Which is wider, by roughly how much, and why do both hold the exact 10⁴ s?
::: shows
The sum's radius, {{eval:number(ch01.ia_summation_rows()[-1][3], 2)}} s, against the product's, {{eval:number((100000 * ch01.tenth()).radius, 2)}} s; the explanation that every addition in the loop rounds both ends outward on a growing total, by equation {{num:eq:sum-ends}}, while the product rounds once; and that both ranges hold their exact values by the inclusion property, so both hold 10⁴ s.
:::

## Further reading

- U.S. General Accounting Office, *Patriot Missile Defense: Software Problem Led to System Failure at Dhahran, Saudi Arabia* (1992), and Robert Skeel's short analysis of it in *SIAM News* (1992): the clock, the range gate and the patch that broke the cancellation.
- Euclid, *Elements*, Book V, in Heath's translation with his notes (1908), and Archimedes, *Measurement of a Circle*, in Heath's edition (1897): ratios by comparison with every fraction, and π bracketed by polygons, with every square root rounded on the safe side.
- Richard Dedekind, *Continuity and Irrational Numbers* (1872), in Beman's translation (1901): the cut, with its proof that √D produces no rational cut, in twenty pages.
- Teruo Sunaga, "Theory of an Interval Algebra and Its Application to Numerical Analysis" (1958), and Ramon E. Moore, *Interval Analysis* (1966): arithmetic on intervals, the inclusion property and the dependency problem.
- William Kahan, *Lecture Notes on the Status of IEEE Standard 754* (1997), and Charles Severance's interview with him (1998): what the standard fixes and why, from its principal architect.
- David Goldberg, "What Every Computer Scientist Should Know About Floating-Point Arithmetic" (1991), and Nicholas J. Higham, *Accuracy and Stability of Numerical Algorithms* (2nd ed., 2002), Chapters 2 and 4: rounding, the standard model and the error of summation, with proofs.
- Mars Climate Orbiter Mishap Investigation Board, *Phase I Report* (1999): how a unit, with its dimension correct, lost a spacecraft.
- MIT 8.01, *Physics I: Classical Mechanics*, Fall 1999, Walter Lewin, Lecture 1, "Units, Dimensions, and Scaling Arguments": dimensional analysis of a fall, with the apple dropped from two heights.
- JCGM 100:2008, the *Guide to the Expression of Uncertainty in Measurement*: standard uncertainty and its propagation.
