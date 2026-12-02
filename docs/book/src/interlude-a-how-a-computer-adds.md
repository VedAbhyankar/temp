# How a computer adds

{{ref:ch:3}} found that a displacement needs no origin. The step from A to B is (3, 1) m whether the two places are measured from O or from O′, since the origin drops out of a difference of positions. Hold the positions as binary64 numbers and the statement fails. Take a ball rolling across a table at 1 mm/s, stepped every 0.01 s: each step carries it 10 μm, and 10⁵ steps carry it a metre. Run it twice: once with the positions measured from the corner of the table, and once from an origin one astronomical unit away along the x axis.

::: sim
The interlude's computed numbers are read as the book is built from `tools/book_figures/inta.py` and `tools/book_figures/ch01.py`, on Python's binary64 floats, `fractions.Fraction` for exact checks, and the arithmetic of `mathematics/quantity.py` and `mathematics/vector.py`.

{{session}}
>>> from book_figures import inta, ch01
>>> from book_figures.ch0_marks import number
{{/session}}
:::

Measured from the corner of the table, its x coordinate after the last step is {{eval:repr(inta.crawler_rows()[-1][2])}} m, short of 1 m by {{eval:number(1 - inta.crawler_rows()[-1][2], 2)}} m. Measured from an origin one astronomical unit away along the x axis, the ball's x coordinate never changes. Every one of the 10⁵ additions returns the number it started from, and the ball sits still.

The two runs do the same arithmetic on the same steps. They differ in the size of the number each step is added to, and that size decides what one addition can keep. This interlude takes the addition apart. It shows what the machine does with the bits of two numbers, how much one rounding can lose, and how a few more operations find exactly what was lost, so that the loss can be carried forward or bounded. {{ref:ch:1}} drew the binary64 numbers, named their spacing ulp(x) and the rounding to the nearer of them fl(x), proved that one rounding moves a number by at most u = 2⁻⁵³ of its size, and built ranges whose ends are rounded outward by one step. It used three facts it left unproved: that a computer can tell which way a sum or a product was rounded, that ends rounded with that knowledge hold every exact result, and that a radius computed from a formula is covered when it is multiplied by 1 + 2⁻⁵⁰ and moved up. The proofs are here, each resting on the ones before it, each worked on a number. The order is logical; the people who found each result, Sterbenz, Dekker, Møller, Knuth, Kahan, and Ogita, Rump and Oishi, enter where the argument reaches their work.

## A step that vanishes {#sec:vanish}

The astronomical unit is a defined length. The International Astronomical Union fixed it in 2012 as "a conventional unit of length equal to 149 597 870 700 m exactly", in agreement with the value of its system of 2009, which had been an average of the estimates then current, 149 597 870 700 m ± 3 m.[@iau2012b2, noting 5, recommends 1] As a whole number of metres below 2⁵³ it is a binary64 number exactly, and the ball's first position, measured from an origin 1 au away, is stored without error.

::: example lost-step The step lost at one astronomical unit
The task is to add the step d = 10 μm to x = 1 au = 149 597 870 700 m in binary64 and find what is kept.

The strategy is to find the spacing of the binary64 numbers where x lies and to compare the step with half of it. The powers of two around x are 2³⁷ = 137 438 953 472 and 2³⁸ = 274 877 906 944, so x lies in the binade from 2³⁷ m to 2³⁸ m. By {{ref:ch:1}}, equation {{num:eq:1/ulp}}, the spacing there is ulp(x) = 2^{37−52} m = 2⁻¹⁵ m = {{eval:number(inta.math.ulp(inta.AU) * 1e6, 4)}} μm. The exact sum x + d lies between x and its upper neighbour x + 2⁻¹⁵ m, {{eval:number(inta.STEP / inta.math.ulp(inta.AU), 3)}} of the way across, and the midpoint between them is {{eval:number(inta.math.ulp(inta.AU) * 0.5e6, 4)}} μm above x. The step falls short of the midpoint, so the nearer binary64 number is x itself: fl(x + d) = x ({{ref:fig:vanish}}).

What this signifies is that the whole step is the rounding error of the sum. An addition can lose at most half the spacing at its result, and at 1 au half the spacing is larger than the step. Near the corner of the table, where x is below a metre, the spacing is below 2⁻⁵² m = 2.2 × 10⁻¹⁶ m, and the same step is kept to sixteen figures.
:::

::: figure vanish
{{svg:inta.vanishing_step}}
A step of 10 μm added to 1 au falls between two binary64 numbers and rounds back to the one it started from. The upright marks are the binary64 numbers from 1 au − 2q to 1 au + 2q, with q = 2⁻¹⁵ m the spacing there; the dashed mark is the midpoint between 1 au and the number above it; the short mark is the exact sum 1 au + 10 μm, nearer to 1 au.
:::

The ball's motion is the sum of its steps, and so the question of the run from 1 au is the question of the run from the table, at a larger scale. Each addition of a step to a position keeps the leading bits of the sum and drops the rest. Whether the dropped part can be found, and what can be done with it once found, depends on how the machine adds; the next three sections take an addition and a multiplication apart.

## A number and its quantum {#sec:fields}

A binary64 number is stored in 64 bits, one for the sign, eleven for the exponent and fifty-two for the fraction. {{ref:ch:1}} drew the bits of 9.80665 ({{ref:fig:1/bits}}); {{ref:fig:fields}} draws those of the tenth, beside its decimal and its binary expansion. The decimal 0.1 names the fraction 1/10, whose binary expansion repeats the block 0011 without end, and binary64 keeps 53 bits of it.

::: figure fields
{{svg:inta.float_fields}}
The tenth in four representations. The decimal 0.1 is the exact fraction 1/10; its binary expansion repeats 0011 without end; the binary64 number nearest it is stored as a sign bit, 11 bits of exponent and 52 of fraction; and those bits stand for 0.10000 00000 00000 00555 11151 23125 78270 21181 58340 45410 15625 exactly, 5.55 × 10⁻¹⁸ above 1/10.
:::

A nonzero binary64 number x is

x = (−1)^σ × 1.f₁f₂…f₅₂ × 2^E  {#eq:normal}

for a *normal* number, −1022 ≤ E ≤ 1023, with the sign bit σ, the 52 bits of the fraction f, and the exponent E stored as E + 1023 in 11 bits. The leading 1 of the significand is implied and not stored, so the significand has p = 53 bits for the price of 52. David Goldberg's{{index:Goldberg, David}} survey records that the idea was first published in 1967 and that Knuth{{index:Knuth, Donald E.}} attributes it to Konrad Zuse{{index:Zuse, Konrad}}, whose Z1 of 1938, built of mechanical parts, and Z3 of 1941, built of relays, already worked in binary floating point, the Z1 without storing the leading bit of its normalized mantissas.[@goldberg1991; @rojas2014z1, 2–3, 5] For the tenth, the stored exponent field is 01111111011₂ = 1019, so E = −4, and the significand is 1.1001 1001 … 1001 1010₂: the repeating block, cut after 53 bits and rounded up in its last place, which is why the stored number lies above 1/10. For the astronomical unit the exponent field is 10000100100₂ = 1060, so E = 37, and its significand, written in hexadecimal, is 1.16a5d2d36₁₆ followed by zeros: a whole number of metres has nothing past the place 2⁰, and 1 au needs 38 bits.

Between 2^E and 2^{E+1} the numbers are evenly spaced, 2^{E−52} apart; this spacing is ulp(x) for every x in that stretch, and every binary64 number there is a whole multiple of it. Below 2⁻¹⁰²² the exponent field holds 0, the leading bit is 0, and the numbers are *subnormal*: whole multiples of 2⁻¹⁰⁷⁴, the smallest positive number, spaced 2⁻¹⁰⁷⁴ apart down to zero. Every binary64 number x is thus a whole multiple of its {{define:quantum of a float|quantum}},

q(x) = 2^{max(E, −1022) − 52},  {#eq:quantum}

and the quantum never decreases as |x| grows. The quantum of 1 au is 2⁻¹⁵ m, that of the tenth 2⁻⁵⁶, that of 1 m 2⁻⁵² m. Every proof below counts quanta: a number that is a whole multiple of some power of two 2^k, and that needs no more than 53 bits counted from 2^k, is a binary64 number, if 2^k is at least 2⁻¹⁰⁷⁴ and the number is within the range of the format. {{ref:fig:spacing}} draws how the spacing grows with the size of the number.

::: figure spacing
{{svg:inta.spacing}}
The spacing of the binary64 numbers doubles at every power of two, and relative to the numbers it stays between u and 2u. The staircase is ulp(x) for x from 1/8 to 8, from Python's `math.ulp`; the dashed and dotted lines are 2u|x| and u|x|, with u = 2⁻⁵³. At 1 the spacing is 2⁻⁵² = 2.2 × 10⁻¹⁶.
:::

The IEEE 754 standard fixes what the operations return: the exact result of a sum, difference, product, quotient or square root of two binary64 numbers, rounded to the nearest binary64 number, a tie going to the neighbour whose last significand bit is 0.[@ieee754-2019; @kahan1997status, 3] We write fl(x) for that rounding of an exact real x, as {{ref:ch:1}} did. Two of its properties carry every proof below. It leaves a binary64 number where it is: fl(y) = y. And it keeps order: if x ≤ x′ then fl(x) ≤ fl(x′), since a nearest neighbour of the larger number cannot lie below a nearest neighbour of the smaller.

## Addition, bit by bit {#sec:addition}

An addition of two binary64 numbers proceeds in four moves. The operand with the smaller exponent has its significand shifted right until the exponents match; the significands are added exactly; the sum is shifted to bring its leading 1 to the front, adjusting the exponent; and the result is rounded to p bits. The first move explains the step lost at 1 au. The step 10 μm is 1.31 × 2⁻¹⁷ m, so its leading bit stands at the place 2⁻¹⁷; aligned to the exponent of 1 au, whose last kept place is 2⁻¹⁵, every one of its bits lies past the last place the sum may keep, and the first of them is worth less than half of that place. The rounding drops all of them.

::: example toy-sum An addition in a format of four bits
The task is to add 3.25 and 0.6875 in a toy format whose significands have p = 4 bits, small enough to hold every bit in view.

The strategy is the four moves. In binary, 3.25 = 1.101₂ × 2¹ and 0.6875 = 1.011₂ × 2⁻¹. The second is shifted two places right, to 0.01011₂ × 2¹. The significands add exactly to 1.11111₂ × 2¹ = 3.9375, which has six bits. Its two neighbours in the format are 3.75 = 1.111₂ × 2¹ and 4 = 1.000₂ × 2²; the exact sum lies 0.1875 above the first and 0.0625 below the second, so it rounds to 4, the carry moving it into the next binade ({{ref:fig:toy-add}}).

What this signifies is that the error s − (a + b) = 0.0625 = 1.000₂ × 2⁻⁴ is itself a number of the format, one bit long. Sections {{ref:sec:lemmas}} and {{ref:sec:fast-two-sum}} prove that the error of a sum rounded to nearest is always a number of the format.
:::

::: figure toy-add
{{svg:inta.toy_addition}}
3.25 + 0.6875 in a format whose significands have four bits. The columns are the places 2² to 2⁻⁴. The operand 0.6875 = 1.011₂ × 2⁻¹ is shifted two places to the exponent of 3.25 = 1.101₂ × 2¹; the exact sum, 3.9375 = 1.11111₂ × 2¹, has six bits; kept to four it rounds up to 4 = 1.000₂ × 2², the carry moving it into the next power of two. The error s − (a + b) is 2⁻⁴ = 0.0625.
:::

::: example tenths-sum The sum of a tenth and two tenths
The task is to carry out 0.1 + 0.2 in binary64 bit by bit and find why the result prints as 0.30000000000000004.

The strategy is the same four moves on 53 bits ({{ref:fig:b64-add}}). The tenth has exponent −4 and the stored 0.2 exponent −3, so the tenth is shifted one place right. The exact sum of the two stored numbers carries into the place 2⁻², and its bits past the 53 that the result may keep are 1 0 0: exactly half a place. The tie goes to the neighbour whose last bit is 0, which is the one above. The stored 0.1 and 0.2 both lie above 1/10 and 2/10; their exact sum is 0.30000 00000 00000 01665 33453 69377 34810 63544 75021 36230 46875; and the rounding sends it up, to 0.30000 00000 00000 04440 89209 85006 26161 69452 66723 63281 25, 2⁻⁵⁵ = 2.78 × 10⁻¹⁷ above the exact sum.

What this signifies is that the printed 0.30000000000000004 is the shortest decimal that reads back to those 64 bits, and the stored 0.3 is the neighbour below them, 0.29999 99999 99999 98889 77697 53748 43459 57636 83319 09179 6875. Each of the three numbers is the exact value of its bits; the decimals printed for them are names.
:::

::: figure b64-add
{{svg:inta.b64_addition}}
0.1 + 0.2 in binary64, bit by bit. The columns are the places 2⁻² to 2⁻⁵⁷. The tenth, with exponent −4, is shifted one place to the exponent of 0.2; the exact sum carries into the place 2⁻², and its bits past the 53 that s may keep (shaded) are 1 0 0, exactly half a place. The tie goes to the even neighbour, which is the one above: s = 0.30000000000000004, and s − (0.1 + 0.2) = 2⁻⁵⁵ = 2.78 × 10⁻¹⁷.
:::

## Multiplication, bit by bit {#sec:multiplication}

A multiplication multiplies the significands as whole numbers, adds the exponents, brings the leading 1 to the front, and rounds. Two significands of p bits have a product of 2p − 1 or 2p bits, so the rounding discards up to p bits, where an addition of two numbers of one sign discards the bits of the smaller operand that fall past the larger's last place.

::: example toy-product A product in four bits, and the tenth squared
The task is to multiply 1.625 by 1.375 in the toy format of four bits, and then the stored tenth by itself in binary64, and to find each product's error.

The strategy is to multiply the significands exactly and round. In the toy format 1.101₂ × 1.011₂ = 10.001111₂ = 2.234375, eight bits; kept to four the product is 10.01₂ = 2.25, and the error ab − p = −2⁻⁶ is one bit ({{ref:fig:toy-mul}}). In binary64 the significand of the stored 0.1, as a whole number, is m = 7 205 759 403 792 794, so 0.1 = m × 2⁻⁵⁶; then m² = 51 922 968 585 348 282 049 912 486 326 436 has 106 bits, and the product 0.1 × 0.1 = m² × 2⁻¹¹² keeps the leading 53 of them. The result prints as 0.010000000000000002, and the exact product of the two stored tenths lies 8.33 × 10⁻¹⁹ below it, 0.48 of its ulp.

What this signifies is that a product's error, like a sum's, is a short number: in the toy format a single bit, in binary64 the 53 bits of m² that the rounding dropped, with their sign. {{ref:sec:lemmas}} proves it a binary64 number whenever no underflow intervenes.
:::

::: figure toy-mul
{{svg:inta.toy_product}}
1.625 × 1.375 in a format of four significand bits. The significands 1.101₂ and 1.011₂ multiply to 10.001111₂ = 2.234375, eight bits; kept to four bits the product is 10.01₂ = 2.25, and the error ab − p = −2⁻⁶ is a single bit, a number of the format.
:::

## What one rounding can cost {#sec:standard-model}

{{ref:ch:1}} proved the bound on one rounding in its relative form, equation {{num:eq:1/standard-model}}: for an exact result x between the least and the greatest normal number, fl(x) = x(1 + δ) with |δ| ≤ u = 2⁻⁵³. Its absolute form is the one the proofs below use. Let x be the exact result of an operation, with 2^E ≤ |x| < 2^{E+1} and E ≥ −1022. Its two binary64 neighbours are ulp(x) = 2^{E−52} apart, and the nearer is at most half that away:

|fl(x) − x| ≤ ½ ulp(x) = 2^{E−53} ≤ 2⁻⁵³ |x|.  {#eq:one-rounding}

For 0.1 + 0.2 the error 2⁻⁵⁵ is half the ulp there, 2⁻⁵⁴, the tie of {{ref:ex:tenths-sum}}, so δ = 2⁻⁵⁵/x = 9.25 × 10⁻¹⁷, below u = 1.11 × 10⁻¹⁶. For the step at 1 au the error is the whole step, 10 μm, against a bound of 2⁻¹⁶ m = 15.3 μm, and relative to the sum it is 6.7 × 10⁻¹⁷: a loss that is total for the step and tiny for the position. Equation {{num:eq:one-rounding}} measures an error against the result; it says nothing about the operands, and the smaller operand can vanish whole inside the bound.

Below 2⁻¹⁰²² the relative bound fails: the spacing stays at 2⁻¹⁰⁷⁴ however small x is, so a result near 2⁻¹⁰⁷⁴ can be wrong by half of itself. The absolute bound still holds, as |fl(x) − x| ≤ 2⁻¹⁰⁷⁵. A sum or difference never rounds in that range: the operands are whole multiples of 2⁻¹⁰⁷⁴, so is their exact sum, and every multiple of 2⁻¹⁰⁷⁴ below 2⁻¹⁰²² is a binary64 number.

::: sim
`mathematics/quantity.py` checks as it loads that the machine rounds as these sections assume (A0.7): 1 + 2⁻⁵³ must round to 1 (a tie, to even), (1 + 2⁻⁵²) + 2⁻⁵³ to 1 + 2⁻⁵¹ (a tie, to even, upward), 2⁵³ + 1 to 2⁵³, and 2⁵² + 1 must be exact. A machine that fails any of the four raises `ArithmeticError` before a range is computed. A rounding below the normal range is bounded by `_half_ulp`, max(ulp(x)/2, 2⁻¹⁰⁷⁴) (A0.8): half of 2⁻¹⁰⁷⁴ is no binary64 number, and the smallest positive number bounds it from above.
:::

## Three lemmas {#sec:lemmas}

Every exact recovery of an error below rests on three facts. In each, a and b are binary64 numbers and no operation overflows.

The first is Pat Sterbenz's{{index:Sterbenz, Pat H.}} lemma. Sterbenz's *Floating-Point Computation* (Prentice-Hall, 1974) was by Goldberg's account in 1991 one of the few books on the subject, and long out of print.[@goldberg1991, Introduction] His Theorem 4.3.1 reads, in his notation for a format of base r and p digits: "if A ≥ B ≥ A/2 > 0, then A ⊖ B is exact. That is, A ⊖ B = A − B".[@sterbenz1974floating, 138]{{chronology:sterbenz1974}} In ours: if b/2 ≤ a ≤ 2b, then a − b is a binary64 number, so the subtraction is exact.[@goldberg1991, Theorem 11] The proof is a count of quanta. Take 0 < b ≤ a ≤ 2b (the case a < b exchanges the roles and the sign). Both a and b are whole multiples of the quantum of b, since a is at least b and its quantum is no finer. So a − b is a whole multiple of the quantum of b, and 0 ≤ a − b ≤ b. A whole multiple of the quantum of b that lies between 0 and b needs no more bits than b has, so it is a binary64 number. Sterbenz states the lemma for a format with a guard digit, the extra digit an adder keeps during the alignment; IEEE arithmetic returns the correctly rounded result, which for an exact difference is the difference itself.

::: example sterbenz-ruler Sterbenz's lemma on a ruler of four bits
The task is to see the lemma at work, and to see it fail, in the toy format of four bits.

The strategy is to draw the format's numbers and lay the difference against them ({{ref:fig:sterbenz}}). Take b = 1.375 = 1.011₂, whose quantum is 1/8, and a = 2.5 = 1.010₂ × 2¹, within a factor of two of b. The difference a − b = 1.125 = 9 × 1/8 is a whole number of b's quantum and at most b, and 1.125 = 1.001₂ is a number of the format. Now take a = 3.5 = 1.110₂ × 2¹, more than 2b = 2.75. The difference 2.125 = 17 × 1/8 is again a whole number of eighths, but it exceeds b, and in the binade from 2 to 4 the format's numbers are a quarter apart: 2.125 falls between 2 and 2.25, and the subtraction must round.

What this signifies is that the hypothesis a ≤ 2b keeps the difference inside the bits b already has. Past it, the difference needs one bit more than the format holds.
:::

::: figure sterbenz
{{svg:inta.sterbenz}}
Sterbenz's lemma on a ruler of four significand bits. The tick marks are the format's numbers, an eighth apart from 1 to 2 and a quarter apart from 2 to 4. Top: b = 1.375 and a = 2.5, with a ≤ 2b; the bar from 0 is a − b = 1.125, which ends on a mark. Bottom: a = 3.5, beyond 2b; the bar a − b = 2.125 ends between the marks 2 and 2.25.
:::

The second: the rounding error of a sum is a binary64 number. Let |a| ≥ |b|, s = fl(a + b), and r = (a + b) − s. Since a is itself a binary64 number and s is the nearest one to a + b,

|r| = |a + b − s| ≤ |a + b − a| = |b|.  {#eq:error-small}

The error is never larger than the smaller operand; at 1 au it equals it. If a and b have opposite signs and |b| ≥ |a|/2, Sterbenz's lemma makes a + b exact and r = 0. Otherwise |a + b| ≥ |b| (for the same signs |a + b| ≥ |a|; for opposite signs with |b| < |a|/2, |a + b| > |a|/2 > |b|), so |s| ≥ |b| by monotonicity, and the quanta of a and of s are at least the quantum of b. All three of a, b and s are then whole multiples of the quantum of b, and so is r. A whole multiple of the quantum of b no larger than |b| is a binary64 number, which proves the claim.

The third: the rounding error of a product is a binary64 number, if no underflow occurs. Let a = M_a 2^{k_a} and b = M_b 2^{k_b} with integer significands below 2⁵³. Then ab = M_a M_b 2^{k_a + k_b} is a whole multiple of 2^{k_a + k_b}, and so is p = fl(ab), whose quantum is at least 2⁵² × 2^{k_a + k_b}, since ab is at least 2¹⁰⁴ × 2^{k_a + k_b} for significands of 53 bits. The error ab − p is a whole multiple of 2^{k_a + k_b} no larger than ½ ulp(p) ≤ 2⁵³ × 2^{k_a + k_b} in size, at most 2⁵³ quanta: a binary64 number, if its exponent lies in the normal range. For tiny operands it can fall below 2⁻¹⁰⁷⁴ and be lost.

## Dekker's correction: what a sum lost, given order {#sec:fast-two-sum}

T. J. Dekker{{index:Dekker, T. J.}} of the Mathematical Centre in Amsterdam wrote up the method first as the Centre's Report MR 118/70, and *Numerische Mathematik* received the paper, "A floating-point technique for extending the available precision", on 26 July 1971; part of the work was done while he visited the Bell Telephone Laboratories at Murray Hill.[@dekker1971, 224]{{chronology:dekker1971}} His question was how to compute in twice the precision a machine offers using only the machine's own floating-point operations, with no wider accumulator and no integer arithmetic on the significands. He named the application he wanted most: "An important application (in fact, the main incentive for this research), is the calculation of the doublelength scalar product of two vectors of singlelength floating-point numbers".[@dekker1971, 225] The scalar product is the dot product of {{ref:ch:3}}, a sum of products, and {{ref:sec:dot}} returns to it.

Dekker's apparatus was a set of definitions and two machines. He wrote a floating-point number as x = m_x β^{e_x}, an integer mantissa times a power of the base β, and the system R as all such numbers with |m_x| < M. He called an operation *faithful* if its result is one of the two numbers of R next to the exact result, and *optimal*, or properly rounding, if it is a nearest one, either neighbour being allowed at a tie.[@dekker1971, 226–227] His technique needs conditions on the arithmetic which, he wrote, the General Electric 635 and the Philips Electrologica X8 fulfilled, both machines with optimal addition and subtraction.[@dekker1971, 225, 227] For z = fl(x + y) he sought the correction zz with z + zz = x + y exactly, and gave it, his (4.4), as two statements of ALGOL 60, `z := x + y; zz := y - (z - x)`.[@dekker1971, 228] His Theorem (4.7) proves that zz is exact when the base is 2 or 3, the mantissa's bound M is a multiple of the base, addition is optimal, subtraction faithful, and the exponent of x is at least that of y.[@dekker1971, 228] He reports that "similar formulas have been used by Møller (1965), Kahan (1965), Babuška (1968) and Knuth (1969) for reducing the error in calculating the sum of several terms".[@dekker1971, 225]

Mapped to the modern form, Dekker's x, y, z and zz are our a, b, s and e; his optimal addition is IEEE rounding to nearest, which fixes the tie he left free; his condition on exponents becomes |a| ≥ |b|, which implies it. What carries over unchanged is the formula and the claim. What IEEE adds is the subnormal numbers: Dekker warned that in a format whose numbers must all be normalized the correction can underflow and be lost, and with gradual underflow a sum never underflows ({{ref:sec:standard-model}}).[@dekker1971, 229] Let |a| ≥ |b| and s = fl(a + b). Two more operations find the rounding error exactly:

z = fl(s − a),  e = fl(b − z),  {#eq:fast-two-sum}

and then s + e = a + b exactly. Goldberg gives the formula to Dekker and to Knuth's Theorem C, and it has come to be called Fast2Sum{{index:TwoSum}}.[@goldberg1991; @boldo2017robustness] A computation of this kind, which returns a rounded result together with its exact error as a pair of floats, is an {{define:error-free transformation}}.[@ogita2005accurate, §1]

The proof shows that both subtractions are exact; then z = s − a, e = b − z = (a + b) − s, and e is the whole rounding error. By the symmetry of rounding under a change of sign we may take a > 0.

If b ≥ 0, then a ≤ a + b ≤ 2a, and since a and 2a are binary64 numbers, monotonicity gives a ≤ s ≤ 2a. Sterbenz's lemma makes s − a exact. If b < 0 and |b| ≥ a/2, Sterbenz's lemma makes a + b exact, so s = a + b, z = b and e = 0. If b < 0 and |b| < a/2, then a/2 < a + b < a and a/2 ≤ s ≤ a, and Sterbenz's lemma again makes s − a exact. In every case z = s − a, and b − z = r, the rounding error of the sum, which the second lemma proves is a binary64 number; the last subtraction is exact as well.

::: example fast-two-sum-worked What Fast2Sum returns, and when it fails
The task is to run Fast2Sum on the first step at 1 au, on 0.1 + 0.2, and on 10¹⁶ + 1 in both orders.

The strategy is to follow {{ref:eq:fast-two-sum}} operation by operation. At 1 au, a = 149 597 870 700 m and b = 10 μm: s = a, z = s − a = 0, and e = b − 0 = 10 μm, the whole step, as {{ref:ex:lost-step}} found it lost. For 0.1 + 0.2, taken as a = 0.2 and b = 0.1, s = 0.30000000000000004; z = s − 0.2 = 0.10000000000000003 exactly, the part of b the sum kept; and e = 0.1 − z = −2⁻⁵⁵ = −2.78 × 10⁻¹⁷, the part it dropped. For a = 10¹⁶ and b = 1, s = 10¹⁶ (a tie, to the even neighbour), z = 0 and e = 1 ({{ref:fig:two-sum-bits}}). With the order reversed, a = 1 and b = 10¹⁶, s = 10¹⁶, z = fl(10¹⁶ − 1) = 10¹⁶ (another tie), and e = fl(10¹⁶ − 10¹⁶) = 0.

What this signifies is that the precondition matters. With |a| < |b| the step z = s − a was inexact, since s and a are far from the factor of two Sterbenz's lemma asks for, and Fast2Sum reports no error where the error was 1. With the order |a| ≥ |b|, the single bit of e sits one place past the last place of s, and s + e is the exact sum.
:::

::: figure two-sum-bits
{{svg:inta.two_sum_bits}}
The sum and its exact error, bit by bit on one axis of places. For 0.1 + 0.2, s = 0.30000000000000004 and e = −2⁻⁵⁵, one bit past s's last place; for 10¹⁶ + 1, s = 10¹⁶ and e = +1, again one place past s's last bit, 2¹. In both, s + e is the exact sum of the stored operands, checked in exact fractions.
:::

## TwoSum: what a sum lost, in any order {#sec:two-sum}

Comparing |a| with |b| before every addition costs a branch, and a branch hinders a compiler's optimization of a loop.[@ogita2005accurate, §1] Six operations without a branch find the error for any a and b:

s = fl(a + b),  t = fl(s − a),  {#eq:two-sum}

a′ = fl(s − t),  δ_a = fl(a − a′),

δ_b = fl(b − t),  e = fl(δ_a + δ_b).  {#eq:two-sum-error}

This is TwoSum. Dekker gives it as his formula (4.16), reached by applying his own correction twice, and reports it as equivalent to Møller's "process A" of 1965 and to Knuth's formula of 1969, calling the theorem that it returns the exact error the "Theorem of Møller-Knuth".{{chronology:moller1965}}{{chronology:knuth1969}} Møller's own result is weaker, under weaker assumptions on the addition; Knuth's, Theorem B of his *Seminumerical Algorithms*, assumes rounding to nearest and excludes overflow and underflow, and Dekker refers his readers to Knuth for its proof.[@dekker1971, 230–231; @moller1965; @knuth1997, §4.2.2] Ole Møller's{{index:Møller, Ole}} paper of 1965 in *BIT* bears its aim in its title, "Quasi double-precision in floating point addition".[@moller1965] Ogita, Rump and Oishi credit the branch-free algorithm of 6 operations to Knuth's book of 1969, and measure Dekker's algorithm with its comparison as up to 50 % slower on the machines of 2005.[@ogita2005accurate, §1]

We prove it in two cases.

If |a| ≥ |b|, the first two lines are Fast2Sum's: t = s − a exactly. Then s − t = a, a binary64 number, so a′ = a and δ_a = 0; δ_b = b − t is Fast2Sum's exact e; and e = fl(0 + δ_b) = δ_b.

If |b| > |a|, take b > 0 by symmetry. We show that every operation after the first is exact. Suppose a ≥ 0. Then a + b ≥ 2a and a + b ≥ b, so s ≥ 2a and s ≥ b by monotonicity; and a + b ≤ 2b gives s ≤ 2b. The exact s − a lies between s/2 and s, both binary64 numbers, so t lies there too, and Sterbenz's lemma makes s − t exact: a′ = s − t. Also b/2 ≤ s/2 ≤ t ≤ s ≤ 2b, so b − t is exact. Suppose instead a < 0, with |a| < b. If |a| ≥ b/2, Sterbenz's lemma gives s = a + b, then t = fl(b) = b, a′ = a, and δ_a = δ_b = e = 0, the sum having been exact. If |a| < b/2, then b/2 < a + b < b, so b/2 ≤ s ≤ b, and |a| < a + b gives |a| ≤ s; the exact s − a = s + |a| lies between s and 2s, so t does too, and s − t is exact; and b/2 ≤ s ≤ t ≤ 2s ≤ 2b makes b − t exact.

In each sub-case δ_a = a − (s − t) = t − (s − a), which is the rounding error of the sum fl(s + (−a)) = t with its sign reversed; by the second lemma it is a binary64 number, so its subtraction is exact. Finally δ_a + δ_b = a + b − s, the rounding error of the first sum, again a binary64 number, so the last addition is exact and e = (a + b) − s.

::: example two-sum-order TwoSum in the order that defeated Fast2Sum
The task is to run TwoSum on a = 1 and b = 10¹⁶, where Fast2Sum reported no error, and on a = 10¹⁶ and b = 1.

The strategy is to follow the six operations and name the case of the proof at each ({{ref:fig:two-sum-flow}}). With a = 1 and b = 10¹⁶ we are in the case |b| > |a| with a ≥ 0: s = 10¹⁶, t = fl(10¹⁶ − 1) = 10¹⁶, a′ = s − t = 0, δ_a = 1 − 0 = 1, δ_b = 10¹⁶ − 10¹⁶ = 0, and e = 1. With a = 10¹⁶ and b = 1 the first case holds: s = 10¹⁶, t = 0, a′ = 10¹⁶, δ_a = 0, δ_b = 1, and e = 1 again.

What this signifies is that the order of the operands no longer matters. The extra two operations recover, in δ_a, the part of a that the subtraction s − a lost when a was the smaller operand.
:::

::: figure two-sum-flow
{{svg:inta.two_sum_flow}}
TwoSum's six operations on a = 1 and b = 10¹⁶, each box an operation and its result, each arrow an operand it reads. The two dashed boxes round: s keeps 10¹⁶ of the exact 10¹⁶ + 1, and t keeps 10¹⁶ of the exact 10¹⁶ − 1. The four solid boxes are exact, as the proof's case |b| > |a| with a ≥ 0 says, and the last of them returns e = 1, the whole of what the first addition lost.
:::

Sylvie Boldo, Stef Graillat and Jean-Michel Muller have since proved that both algorithms return a faithful approximation of the error under the directed roundings as well, and that TwoSum is almost immune to overflow when the first addition does not overflow.[@boldo2017robustness] {{ref:fig:two-sum}} runs TwoSum on numbers the reader types.

::: figure two-sum
{{applet:inta.twosum}}
TwoSum finds exactly what a sum lost, and Dekker's product exactly what a product lost; type two numbers and compare. The readout gives the rounded sum s and TwoSum's e, checks s + e = a + b in exact rationals, sets beside them the naive (a + b) − a − b, and does the same for the product p and its error f, for operands between 2⁻⁴⁵⁰ and 2⁴⁵⁰. Try 0.1 and 0.2, 1e16 and 1, then 1 and 1e16, then 149597870700 and 0.00001.
:::

::: sim
`_two_sum` in `mathematics/quantity.py` is {{ref:eq:two-sum}} and {{ref:eq:two-sum-error}} in three lines, `s = a + b`, `t = s - a`, `(a - (s - t)) + (b - t)`, chosen for its lack of a branch. A sum's ends use the sign of the exact e it returns (A0.8), so a sum that rounds nothing, 20 m + 2 m, keeps its ends where they fall, [22, 22] m.
:::

## TwoProduct: what a product lost {#sec:two-product}

By the third lemma, the error of p = fl(ab) is a binary64 number. Two ways find it.

### By a fused multiply-add

A *fused multiply-add* computes fl(ab + c), the exact ab + c rounded once. With c = −p,

p = fl(ab),  e = fl(ab − p),  {#eq:two-product-fma}

and since ab − p is a binary64 number, its rounding leaves it alone: e = ab − p exactly. Ogita, Rump and Oishi give it as their Algorithm 3.5, TwoProductFMA, two operations, for processors with the instruction, "as in the Intel Itanium and many other processors".[@ogita2005accurate, §3] The hypothesis is the third lemma's, no underflow, and |ab| ≥ 2⁻⁹⁶⁹ suffices: ab lies below 2¹⁰⁶ × 2^{k_a + k_b}, so the error's quantum 2^{k_a + k_b} exceeds 2⁻¹⁰⁷⁵ and is at least 2⁻¹⁰⁷⁴. For 0.1 × 0.1, Python's `math.fma(0.1, 0.1, -p)` returns e = −8.326672684688674 × 10⁻¹⁹.

### By splitting

Without the instruction, each factor is split into two halves whose products are exact. With C = 2²⁷ + 1,

c = fl(C a),  a_hi = fl(c − fl(c − a)),  {#eq:split}

a_lo = fl(a − a_hi).  {#eq:split-low}

The split is Dekker's formula (6.1), with the constant 2^{t₁} + 1 of his (6.2), for t₁ the larger half of the significand's bits.[@dekker1971, 234] He showed that the obvious constant 2^{t₁} fails: for some significands the head it produces does not fit in half the bits, or is not rounded to them. Goldberg gives the split to him; Dekker writes that G. W. Veltkamp{{index:Veltkamp, G. W.}} had developed a similar technique in 1968, with a slightly modified algorithm for the product.[@dekker1971, 225, 234; @goldberg1991, Theorem 6]

The claim is that a_hi is a whole multiple of 2^{E−25} with |a − a_hi| ≤ 2^{E−26}, where 2^E ≤ |a| < 2^{E+1}; that a_lo = a − a_hi exactly; and so that a_hi has at most 26 significant bits and a_lo at most 26 with its sign. Scaling by a power of two changes nothing in the absence of overflow and underflow, so take a an integer, 2⁵² ≤ a < 2⁵³, where the claim reads: a_hi is a multiple of 2²⁷ within 2²⁶ of a.

Then C a = 2²⁷ a + a lies between 2⁷⁹ and 2⁸⁰ + 2⁵³. Suppose first that C a < 2⁸⁰. The binary64 numbers there are the multiples of 2²⁷, and 2²⁷ a is one of them, so c = 2²⁷ a + ā, with ā a multiple of 2²⁷ nearest a, |ā − a| ≤ 2²⁶. Next, c − a = 2²⁷ a + (ā − a) lies within half a spacing of 2²⁷ a, so fl(c − a) = 2²⁷ a, or, at a tie |ā − a| = 2²⁶, possibly 2²⁷ a ± 2²⁷. Then c − fl(c − a) is ā, or ā ∓ 2²⁷ = a ∓ 2²⁶ at the tie: in every case a multiple of 2²⁷ within 2²⁶ of a, of at most 27 bits and so exact. That is a_hi. Suppose instead that C a ≥ 2⁸⁰, which happens for a ≥ 2⁵³ − 2²⁶ + 1. The spacing from 2⁸⁰ up is 2²⁸, so c is a multiple of 2²⁸ within 2²⁷ of C a, and c − a = 2²⁷ a + (c − C a) lies within 2²⁷ of 2²⁷ a: no higher than 2²⁷ (a + 1) ≤ 2⁸⁰, and no lower than 2⁸⁰ − 2⁵³. Below 2⁸⁰ the spacing is 2²⁷, so fl(c − a) is a multiple of 2²⁷ within 2²⁶ of c − a, and c − fl(c − a) = a + [(c − a) − fl(c − a)] is a multiple of 2²⁷ within 2²⁶ of a. It is below 2⁵³ + 2²⁶, so as a multiple of 2²⁷ it is at most 2⁵³, of at most 27 bits, and the subtraction is exact. That is a_hi in this case too. Finally a − a_hi is an integer of size at most 2²⁶, exact. A multiple of 2²⁷ up to 2⁵³ is k × 2²⁷ with k ≤ 2²⁶, so a_hi has at most 26 significant bits, and |a_lo| ≤ 2²⁶ has at most 26.

::: example split-tenth The tenth split in two
The task is to split the stored 0.1 by {{ref:eq:split}} and {{ref:eq:split-low}} and check that the halves add back to it.

The strategy is to carry out the three operations and read the bits of each result. The product c = fl((2²⁷ + 1) × 0.1) prints as 13421772.9 and fl(c − 0.1) as 13421772.8, and their difference gives the head and the tail:

| Part | Value | Bits |
|---|---|---|
| a_hi | 0.09999999962747097 | 1.1001 1001 1001 1001 1001 1001 1₂ × 2⁻⁴, 26 bits |
| a_lo | 3.7252903539730653 × 10⁻¹⁰ | 1.1001 1001 1001 1001 1001 101₂ × 2⁻³², 24 bits |

What this signifies is that the head is the tenth's first 26 bits and the tail the rest, rounded where the head ended; their sum is the stored 0.1 exactly, checked in exact fractions, and each part times a part of another number fits in 52 bits.
:::

The products of the halves have at most 26 + 26 = 52 bits and are exact. The error of p is then accumulated in an order that keeps every partial sum exact:

e = ((a_hi b_hi − p) + a_hi b_lo + a_lo b_hi) + a_lo b_lo,  {#eq:two-product}

the sums taken from left to right. Dekker gives this order in his §5 as the algorithm for exact multiplication due to Veltkamp (1968), one multiplication more and one addition fewer than his own.[@dekker1971, 234] The proof, in the scaled form with a and b integers between 2⁵² and 2⁵³, follows the quanta. The product ab lies below 2¹⁰⁶, p is a multiple of 2⁵², and |ab − p| ≤ 2⁵³; the halves satisfy |a_hi| ≤ 2⁵³ and |a_lo| ≤ 2²⁶, and likewise for b. The first partial sum, a_hi b_hi − p, is a multiple of 2⁵² (a_hi b_hi is a multiple of 2⁵⁴), and it equals (ab − p) − (a_hi b_lo + a_lo b_hi + a_lo b_lo), at most 2⁵³ + 2⁸⁰ + 2⁵² in size: fewer than 2²⁹ quanta, exact. Adding a_hi b_lo, a multiple of 2²⁷, leaves (ab − p) − (a_lo b_hi + a_lo b_lo), a multiple of 2²⁷ at most 2⁵³ + 2⁷⁹ + 2⁵² in size: fewer than 2⁵³ quanta, exact. Adding a_lo b_hi leaves (ab − p) − a_lo b_lo = (a_hi b_hi + a_hi b_lo + a_lo b_hi) − p, again a multiple of 2²⁷, at most 2⁵³ + 2⁵² in size: exact. Adding a_lo b_lo leaves ab − p, a binary64 number by the third lemma. Every operation of {{ref:eq:two-product}} is exact, and e = ab − p.

For 0.1 × 0.1 the four partial sums are −7.45 × 10⁻¹¹, −3.73 × 10⁻¹¹, −9.71 × 10⁻¹⁹ and −8.326672684688674 × 10⁻¹⁹: the last equals the fused multiply-add's e, bit for bit. The split pays for its 17 operations with two hypotheses: C a must not overflow, which |a| < 2⁹⁹⁶ ensures, and the low products must not underflow.

::: sim
`_two_product` in `quantity.py` is {{ref:eq:split}}, {{ref:eq:split-low}} and {{ref:eq:two-product}}, with `_SPLITTER = 134217729.0` (2²⁷ + 1). It applies them only to operands between 2⁻⁴⁵⁰ and 2⁴⁵⁰ (`_SAFE_LOW`, `_SAFE_HIGH`), where neither hypothesis can fail; outside that band it returns no error, and the product's rounding is bounded by half an ulp, the bound of {{ref:eq:one-rounding}} (A0.8). The split is used in place of `math.fma` so that the JavaScript port in `docs/lab/guide/quantity.js`, where no fused multiply-add exists, gives the same bits. A quotient or a square root has no short exact error in general; the arithmetic tests whether the quotient times the divisor, or the root squared, gives back the operand exactly by `_two_product`, and otherwise moves each end one step outward (A0.8). For 3 ÷ 7 the result 0.42857142857142855 is inexact, and its range is {{eval:ch01.ends(inta.three_sevenths())}}, the two floats either side of it.
:::

## Long sums, and a position stepped {#sec:summation}

A body stepped through time is a long sum. Each step of {{ref:ch:2}}'s forward Euler adds v dt to the position, and after n steps the position is the starting place plus n increments, each rounded as it is added. Goldberg puts the general case plainly: "Many problems, such as numerical integration and the numerical solution of differential equations involve computing sums with many terms. Because each addition can potentially introduce an error as large as .5 ulp, a sum involving thousands of terms can have quite a bit of rounding error."[@goldberg1991, Theorem 8] Dekker names Møller (1965), Kahan (1965), Babuška (1968) and Knuth (1969) as having used formulas like his own "for reducing the error in calculating the sum of several terms".[@dekker1971, 225]

A running total t ← fl(t + x) rounds once per addition, each time by at most u times the total so far, so n additions of the same x can drift by up to about u n² x/2, the bound {{ref:ch:1}} proved for the Patriot's clock (equation {{num:eq:1/sum-bound}}). William Kahan{{index:Kahan, William}} proposed in 1965 to carry each addition's error forward and take it from the next term.[@kahan1965remarks; @goldberg1991, Theorem 8]{{chronology:kahan1965}} In the form Goldberg gives as his Theorem 8,

y = x − c,  t′ = t + y,  {#eq:kahan}

c = (t′ − t) − y,  t = t′,  {#eq:kahan-carry}

with c = 0 at the start. The correction c is Fast2Sum's error with its sign reversed, exact whenever the running total is at least as large as the term. Goldberg proves that the compensated sum of n numbers x_j is the exact sum of the numbers x_j (1 + δ_j) with |δ_j| ≤ 2u + O(n u²), so that its error is at most (2u + O(n u²)) Σ |x_j|, a bound that does not grow with n until n u is of order 1; the plain sum perturbs x_j by up to (n − j) u.[@goldberg1991, Theorem 8] The method is called {{define:compensated summation}}.[@ogita2005accurate, §1]

::: example crawler-carried The crawling ball, its lost part carried
The task is to step the ball of the opening from 1 au, 10⁵ steps of 10 μm, with the position held by the compensated sum of {{ref:eq:kahan}} and {{ref:eq:kahan-carry}}, and to compare it with the plain sum, with the same run from the table's corner, and with a range.

The strategy is to run the four and compare each with the exact distance, n × 10 μm, in exact fractions ({{ref:fig:crawler}}). The plain sum from 1 au moves 0 m at every step, as {{ref:ex:lost-step}} found for the first. In the compensated sum the first step gives t′ = t and c = (t′ − t) − y = −10 μm: the lost step is held in c. The second step adds y = 10 μm − c = 20 μm, past the midpoint at 15.26 μm, so the position moves up a whole spacing, 30.52 μm, and c = 10.52 μm holds the excess. The third adds y = −0.52 μm, which is lost and carried in its turn. The position moves one spacing in about every three steps, the carried part is never more than half a spacing by {{ref:eq:one-rounding}}, and after the last step the compensated position is {{eval:number(inta.crawler_rows()[-1][4], 6)}} m from where it began, the binary64 number nearest 1 au + 1 m. From the table's corner the plain sum is off by {{eval:number(1 - inta.crawler_rows()[-1][2], 2)}} m. Held as a range from 1 au, with each end summed and rounded outward by the sign of TwoSum's error, the position's lower end stays at 1 au, since every rounding of the lower end went down by the step, and its upper end moves one spacing at every step, to {{eval:number(inta.crawler_rows()[-1][6], 4)}} m: the range [0, {{eval:number(inta.crawler_rows()[-1][6], 4)}}] m holds the exact 1 m at every step.

What this signifies is that three remedies stand to the same loss. The compensated sum recovers the lost part and puts it back. The range keeps the value where the plain arithmetic left it and proves how far the truth may lie from it, here wider than the motion itself. The third remedy is the one {{ref:ch:3}} licenses: a displacement needs no origin, so the position can be held from an origin near the motion, where the spacing of the numbers is small beside the step.
:::

::: figure crawler
{{svg:inta.crawler}}
A ball crawling a metre in steps of 10 μm, its place held four ways. The distance moved is drawn against the number of steps, worked in exact fractions. The dashed line is the exact distance, n × 10 μm, which the run from the table's corner follows to within 2 × 10⁻¹² m; the flat line on the axis is the plain sum from 1 au, which never moves; the solid line along the exact one is the compensated sum from 1 au; the shaded wedge is the range from 1 au, from its lower end, which stays at 0, to its upper end, {{eval:number(inta.crawler_rows()[-1][6], 4)}} m at the last step.
:::

The same three behaviours show on the sum of tenths that ran the Patriot's clock in {{ref:ch:1}}. {{ref:fig:summation}} sets them side by side for 0.1 added n times. The plain sum drifts, to {{eval:number(inta.summation_rows()[-1][1], 2)}} after 10⁵ additions. Kahan's sum lands on the binary64 number nearest n/10 at every checkpoint. The range's value drifts with the plain sum, and its ends, {{eval:number(inta.summation_rows()[-1][3], 2)}} from the value after 10⁵ additions, hold the exact n/10 at every checkpoint. A clock that computes the time as the product n × dt rounds once, whatever n, and avoids the long sum.

::: figure summation
{{svg:inta.summation}}
A plain running sum drifts, a compensated sum does not, and a range holds the exact total while drifting with the plain sum. The errors of adding 0.1 to a running total n times, against the exact n/10, worked in exact fractions: plain binary64, the line with dots, reaching {{eval:number(inta.summation_rows()[-1][1], 2)}} at n = 10⁵, and Kahan's compensated sum, whose error is zero at every checkpoint and whose dots sit along the floor. The blue line without dots is the reach of the range of the decimal 0.1 added n times, the larger distance from its value to an end, {{eval:number(inta.summation_rows()[-1][3], 2)}} at 10⁵, above the plain sum's error at every n. The key names the three.
:::

::: sim
The scene's clock is the product n × dt (A0.22), and a `Quantity` sum adds the lower ends and the upper ends, each rounded outward by the sign of TwoSum's error (A0.8), beside the plain running total as its value; the blue line of {{ref:fig:summation}} is `decimal("0.1")` added n times. `inta.crawler_rows` in `tools/book_figures/inta.py` steps the ball four ways, the range as `Quantity(149597870700.0, METRE)` plus `Quantity(1e-05, METRE)` 10⁵ times.
:::

## Sums of products: the dot product and the length {#sec:dot}

A dot product is a sum of products, a · b = a₁b₁ + a₂b₂ + … + a_N b_N, and every term rounds twice, once in its product and once in its sum. The length of a vector is the square root of the dot product of the vector with itself. {{ref:ch:3}} used both: it took the length by Pythagoras, equation {{num:eq:3/euclid}}, proved that a turn leaves it unchanged, equation {{num:eq:3/rotation-invariant}}, and differentiated T · T = 1 to show that the unit tangent turns at right angles to itself. Each is an identity of real numbers. In binary64 the identity holds only to within the roundings of the products and sums that compute it.

Turn the displacement (5, 0) m through each whole degree from 0° to 90°, compute its components 5 cos α and 5 sin α in binary64, and take the length √(x² + y²) in binary64. At {{eval:sum(1 for r in inta.turned_rows() if r[1] != 0)}} of the 91 angles the result misses 5 m by one spacing, 2⁻⁵⁰ m = 8.9 × 10⁻¹⁶ m, above or below ({{ref:fig:turned}}). The angle in radians, its cosine and sine, the components, the squares, their sum and the root are each rounded, each within half a spacing of its own result; at these 91 angles they never combine to more than one spacing at 5 m. The range of the length, from the squares' ranges and the root's, holds 5 m at every angle.

::: figure turned
{{svg:inta.turned_lengths}}
A turned displacement keeps its length in the real numbers and loses it by a spacing in binary64. For (5, 0) m turned through each whole degree from 0° to 90°, the dots are √(x² + y²) computed in binary64, less 5 m, in units of 2⁻⁵⁰ m, the spacing at 5 m; the bars are the range of the length of the stored components, which reaches across 5 m at every angle.
:::

The roundings of a dot product matter most where its terms cancel, since an error that is small beside each term can be large beside their sum. A dot product near zero is a test of right angles, and its sign a decision. The distance from the origin to a moving body changes at the rate given by d(r · r)/dt = 2 r · v, by the product rule {{ref:ch:3}} used on T · T, so the sign of r · v says whether the body is moving away from the origin or toward it.

::: example approach-sign Moving away, or toward?
The task is to decide the sign of r · v for a body at r = (1 + 2⁻⁵², −1) m moving at v = (1 − 2⁻⁵³, 1) m/s, all four components binary64 numbers.

The strategy is to compute the two products and their sum three ways. The exact dot product is (1 + 2⁻⁵²)(1 − 2⁻⁵³) − 1 = 2⁻⁵³ − 2⁻¹⁰⁵, a little over 1.11 × 10⁻¹⁶ m²/s, and positive: the body is moving away. In binary64 the first product, 1 + 2⁻⁵³ − 2⁻¹⁰⁵, lies just below the midpoint between 1 and its upper neighbour 1 + 2⁻⁵², and rounds to 1 ({{ref:fig:approach}}); the second product is −1 exactly; and the sum is {{eval:repr(inta.approach()[0])}}, which says the body is at its closest. The range of r · v, from the products' corners rounded outward and the sum's ends, is {{eval:ch01.ends(inta.approach()[3])}} m²/s: it excludes a negative value, so "the body is moving toward the origin" is false, and it holds 0, so "the body is moving away" is undecided by the verdicts of {{ref:sec:1/verdict}}. Keeping the first product's exact error e = 2⁻⁵³ − 2⁻¹⁰⁵, by TwoProduct, and adding it to the sum of the rounded products gives {{eval:number(inta.approach()[1], 4)}} m²/s, the exact value.

What this signifies is that one rounding of one product decided the sign of the answer, and the error-free transformation of that product restored it. The range did its own work: it did not claim a sign it could not prove.
:::

::: figure approach
{{svg:inta.approach_bits}}
The first product of r · v, exact, rounded and its error, bit by bit from the place 2⁰ to 2⁻¹⁰⁵, a filled cell for a 1. The exact product has a 1 at 2⁰ and fifty-two 1s from 2⁻⁵⁴ to 2⁻¹⁰⁵, just short of the midpoint 2⁻⁵³; the rounded product keeps the 1 at 2⁰; the error is the fifty-two 1s, a binary64 number. The plain sum of the two products is 0; with the error kept it is 2⁻⁵³ − 2⁻¹⁰⁵.
:::

Takeshi Ogita, Siegfried Rump{{index:Rump, Siegfried M.}} and Shin'ichi Oishi made this the rule for a whole dot product in 2005.{{chronology:ogita2005}} Their Algorithm 5.3, Dot2, computes each product with its error by TwoProduct, adds the rounded products by TwoSum, collects the errors of both in one running float s, and returns the rounded products' sum plus s, rounded once.[@ogita2005accurate, §5] They prove that if n u < 1 and no underflow occurs, its result satisfies

|res − x · y| ≤ u |x · y| + γ_n² |x| · |y|,  γ_n = n u/(1 − n u),  {#eq:dot2}

where |x| · |y| is the dot product of the vectors of the components' sizes.[@ogita2005accurate, Proposition 5.5] The first term is the one rounding of the result; the second is what the error terms themselves lose, of order u² times the size of the terms. The result is as accurate as a dot product computed in twice the working precision and rounded once at the end, which is what Dekker asked for in 1971. For the body above, n = 2, and Dot2 returns the exact 2⁻⁵³ − 2⁻¹⁰⁵.

::: sim
`Vector.dot` in `mathematics/vector.py` adds the component products as quantities, each product's corners rounded outward by TwoProduct's error and each sum's ends by TwoSum's (A0.8, A1.6); it carries no Dot2. `Vector.magnitude` squares each component by its range's ends, cuts the sum of squares at zero (A1.3), and takes the root of the two ends. `inta.turned_rows` and `inta.approach` in `tools/book_figures/inta.py` give this section's numbers, and `inta.dot2` is Algorithm 5.3 with the fused multiply-add for TwoProduct.
:::

## Intervals, rounded outward {#sec:intervals}

{{ref:ch:1}} carried a number by the two ends of its range, proved that a sum's ends are the sums of the ends and a product's the least and greatest of its four corner products, and rounded each computed end outward by one step of the format, to the float below a lower end and above an upper one. The rule holds every exact result, and it widens a range at every operation, including the operations that round nothing. The error-free transformations give a sharper rule, which widens a range only where something was lost.

The exact operations on intervals are

[a_lo, a_hi] + [b_lo, b_hi] = [a_lo + b_lo, a_hi + b_hi],  {#eq:interval-ops}

[a_lo, a_hi] × [b_lo, b_hi] = [min P, max P],  {#eq:interval-product}

with P the four products a_lo b_lo, a_lo b_hi, a_hi b_lo and a_hi b_hi. Computed in binary64, the endpoints round. The *inclusion property*, that the computed interval holds every result the operands allow, needs each lower endpoint rounded down and each upper one rounded up. We write ∇(x) for the largest binary64 number at most x and Δ(x) for the smallest at least x. If α ∈ [a_lo, a_hi] and β ∈ [b_lo, b_hi], then a_lo + b_lo ≤ α + β ≤ a_hi + b_hi, and ∇(a_lo + b_lo) ≤ a_lo + b_lo, a_hi + b_hi ≤ Δ(a_hi + b_hi) by definition, so α + β ∈ [∇(a_lo + b_lo), Δ(a_hi + b_hi)]. For the product, αβ lies between the least and the greatest of the four corner products, since the product is linear in each factor separately and so takes its extremes at the corners; rounding the least down and the greatest up keeps it inside.

Rounding to nearest at the endpoints fails the property. Add [1, 1] and [2⁻⁶⁰, 2⁻⁶⁰]: both endpoints of the sum are fl(1 + 2⁻⁶⁰) = 1, the interval [1, 1] is returned, and the exact sum 1 + 2⁻⁶⁰ lies outside it. Rounding upward returns [1, 1 + 2⁻⁵²], which holds it.

### Directed rounding from an error-free transformation

The IEEE standard defines, beside rounding to nearest, the roundings toward −∞, toward +∞ and toward zero;[@boldo2017robustness, §2] Python's floats and JavaScript's numbers offer no way to select them, and round every operation to nearest. TwoSum supplies the directed roundings of a sum from rounding to nearest:

Δ(a + b) = s for e ≤ 0,  s⁺ for e > 0;  {#eq:directed}

∇(a + b) = s for e ≥ 0,  s⁻ for e < 0,  {#eq:directed-down}

with s⁺ and s⁻ the binary64 numbers just above and just below s, and s and e from {{ref:eq:two-sum}} and {{ref:eq:two-sum-error}}. The proof: s + e = a + b exactly. If e ≤ 0, then s ≥ a + b, and a binary64 number y with a + b ≤ y < s would lie nearer to a + b than s does, against the choice of s; so s is the least binary64 number at or above a + b. If e > 0, then s < a + b, and s⁺ lies above a + b, since otherwise s⁺ would lie between s and a + b and be nearer; no binary64 number lies between s and s⁺, so s⁺ is the least at or above a + b. The case of ∇ is the mirror image. The same holds for a product with e from {{ref:eq:two-product}}.

::: example tenths-enclosed The sum of a tenth and two tenths, enclosed
The task is to give the narrowest interval with binary64 ends that holds the exact sum of the stored 0.1 and 0.2.

The strategy is {{ref:eq:directed}} and {{ref:eq:directed-down}} with TwoSum's e ({{ref:fig:directed}}). From {{ref:ex:tenths-sum}}, s = 0.30000000000000004 and e = −2⁻⁵⁵ < 0. So Δ(a + b) = s, and ∇(a + b) = s⁻, the binary64 number just below s, which is {{eval:repr(inta.answers()["tenth_pair"][1])}}, the stored 0.3. The interval is [{{eval:repr(inta.answers()["tenth_pair"][1])}}, {{eval:repr(inta.answers()["tenth_pair"][0])}}], two neighbouring binary64 numbers, and the exact sum lies inside it, 2⁻⁵⁵ below its upper end.

What this signifies is that the error's sign said which way the sum had rounded, and one end needed no widening at all. The one-step rule of {{ref:ch:1}} would have returned [s⁻, s⁺], twice as wide.
:::

::: figure directed
{{svg:inta.directed_rounding}}
The sum of the stored 0.1 and 0.2, enclosed two ways. The upright marks are three neighbouring binary64 numbers, 2⁻⁵⁴ apart: s⁻, the stored 0.3; s, the rounded sum; and s⁺. The exact sum lies halfway between s⁻ and s, where the tie sent it up. TwoSum's e = −2⁻⁵⁵ is negative, so s is an upper end and s⁻ a lower one, and the enclosure is the blue bar, one spacing wide; the grey bar, one step outward on each side of s, is two spacings wide.
:::

The one-step rule encloses, and it widens intervals that needed no widening: 20 + 2 with that rule is [22 − 3.6 × 10⁻¹⁵, 22 + 3.6 × 10⁻¹⁵], where {{ref:eq:directed}}, seeing e = 0, returns [22, 22]. Through a long computation in which many operations are exact (sums of small integers, products by powers of two), the one-step rule widens at every step and the error-free rule only where something was lost.

### The value inside, and a radius written

A quantity carries, besides its two ends, one value inside them: the plain floating-point result of the same operations on the values, so that a computation with ranges follows, step for step, the arithmetic a computation without them would do. A product's value is fl($v_a v_b$), which lies in the box of the two ranges and so between the least and the greatest corner. Its ends are found from the corners alone. Each corner product p is computed with its exact error e by TwoProduct, {{ref:eq:two-product}}; p is a lower bound on the exact corner when e ≥ 0 and the float below p is one when e < 0, and the upper end is the mirror, by the argument of {{ref:eq:directed}}. The least lower bound of the four corners is the product's lower end, the greatest upper bound its upper end. A quotient's corners are found the same way, the corner q = fl(x/y) kept as it is where TwoProduct shows that q y equals x exactly and moved one step outward otherwise, which encloses since rounding to nearest moves q by less than a step. A square root's ends are the roots of the argument's ends, each treated the same way.

A radius, the half-width of the range, is read from the ends: the larger of v − l and u − v, each difference rounded up by the sign of its TwoSum error. It is a derived number and enters no operation. A range can also be carried as a midpoint and a radius, the form whose speed and accuracy Siegfried Rump analysed in 1999, showing that it overestimates the endpoint form by a factor of at most 1.5 in radius.[@rump1999fast] Its rules give the radius of a sum as |e| + $r_a$ + $r_b$ and of a product as |e| + $|v_a|$ $r_b$ + $|v_b|$ $r_a$ + $r_a$ $r_b$, and they keep a range even about its midpoint where the exact one is uneven: (3 ± 0.4) × (2 ± 0.3) by those rules is 6 ± 1.82, the stretch [4.18, 7.82], while the corners give [4.42, 7.82] ({{ref:ch:1}}, {{ref:fig:1/rectangle}}). The ranges of this book are carried by their ends.

### Why every radius is rounded up

Some radii are computed from a formula: a numerical method's declared error, the half unit of the last digit of a quoted figure. Such a radius is added to a range, and its own rounding must be covered. Every such radius is rounded up in three moves: multiplied by 1 + 2⁻⁵⁰, increased by 2⁻¹⁰⁷², and moved to the next binary64 number above. The proof takes the moves in turn. A formula of at most seven operations on nonnegative terms has, by {{ref:ch:1}}'s equation {{num:eq:1/standard-model}}, each operation's exact result multiplied by a factor 1 + δ with |δ| ≤ u, so the computed radius r̂ is at least r (1 − u)⁷, with r the formula's exact value, and

r ≤ r̂ (1 − u)⁻⁷ < r̂ (1 + 8u) = r̂ (1 + 2⁻⁵⁰),  {#eq:growth}

since (1 − u)⁻⁷ = 1 + 7u + 28u² + …, and the margin u left by 8u exceeds the higher terms by a factor of about 2⁵³/28. A term below 2⁻¹⁰²² rounds absolutely, by at most 2⁻¹⁰⁷⁵ in each of seven operations, a total below 2⁻¹⁰⁷², the second move. The multiplication and the addition of the first two moves round once more each, downward by at most half an ulp of the result; the step to the next number up adds a whole ulp and covers both. A radius of zero stays zero, since a formula of nonnegative terms is exactly zero only when every term is. Without the moves a formula can fall short: with a = 0 ± 1 and b = 0 ± 2⁻⁶⁰, the sum's radius 1 + 2⁻⁶⁰ rounds to 1, and the stretch [−1, 1] misses a possible exact sum.

::: example chain-of-four A range through four operations
The task is to carry one range through 0.1, then + 0.2, × 3, − 0.9, each operand a decimal meant exactly, and to see what the last result can and cannot say.

The strategy is to hold each decimal as its range, the two floats around its stored value where the decimal has no binary form, and to apply the rules above at each step ({{ref:fig:chain}}). The decimal 0.1 enters as {{eval:ch01.written(inta.chain_rows()[0][1])}}; + 0.2 gives {{eval:ch01.written(inta.chain_rows()[1][1])}}; × 3 gives {{eval:ch01.written(inta.chain_rows()[2][1])}}; − 0.9 gives {{eval:ch01.written(inta.chain_rows()[3][1])}}. The exact answer is 0, and the value held is {{eval:number(inta.chain_rows()[-1][3], 2)}}.

What this signifies is that every range held its exact result, and that the last one reaches farther from zero than its value does. The subtraction cancelled the leading digits, and the ends, carried from the earlier steps, now bound a number smaller than their own width: the cancellation of {{ref:ch:1}}'s last section, seen step by step.
:::

::: figure chain
{{svg:inta.interval_chain}}
One range carried through four operations, drawn about the exact result. Each bar runs from the range's lower end to its upper end, less the exact value, in units of 10⁻¹⁶; the dot on it is the value held; the dashed line is the exact result. The decimal 0.1 enters as {{eval:ch01.written(inta.chain_rows()[0][1])}}; + 0.2 gives {{eval:ch01.written(inta.chain_rows()[1][1])}}; × 3 gives {{eval:ch01.written(inta.chain_rows()[2][1])}}; − 0.9 gives {{eval:ch01.written(inta.chain_rows()[3][1])}}, whose exact value is 0. Every range holds its exact result, checked in exact fractions.
:::

::: sim
A `Quantity` in `mathematics/quantity.py` holds `value`, `lower` and `upper`; its arithmetic computes the ends as above, `_sum_up`, `_corner_low` and `_corner_high` applying {{ref:eq:directed}} and its product form, and the value is the plain float result, so a run with ranges follows the same floating-point arithmetic as a run without (A0.4). `radius` reads the half-width from the ends. `_up` is the three moves, with `_GROWTH = 1 + 2⁻⁵⁰` and `_TINY = 2⁻¹⁰⁷²`, used where a radius comes from a formula, as in `quoted`; `_down` is the lower bound of a positive result, multiplied by 1 − 2⁻⁵⁰ and stepped down (A0.8). A quantity less itself is exactly zero (A0.20). The four ranges of {{ref:fig:chain}} are `decimal("0.1")`, `+ decimal("0.2")`, `* decimal("3")` and `- decimal("0.9")`, all dimensionless.
:::

What these facts bound is rounding, the error of storing a result in 53 bits. The ball at 1 au lost its motion to rounding alone; the ball on the table lost {{eval:number(1 - inta.crawler_rows()[-1][2], 2)}} m in a metre, and a range would hold that loss. A step of forward Euler loses far more to its method than to its arithmetic: ½ |a| dt² a step, {{ref:ch:2}} found, against half a spacing at the position. That error belongs to the method and the motion, and {{ref:ch:IB}} treats it. With rounding bounded and its losses found exactly where they matter, every number of a motion is a proven range. The motions themselves have so far been given: a ball falls at g by assumption, and a stone goes round because a string is assumed. What makes a body's velocity change is the question of {{ref:part:II}}.

## Problems

::: problem tie conceptual
(★) Explain why 10¹⁶ + 1 rounds to 10¹⁶ in binary64, while 10¹⁶ + 3 rounds to 10¹⁶ + 4.
::: shows
That the spacing between 2⁵³ and 2⁵⁴ is 2, so 10¹⁶ + 1 lies halfway between 10¹⁶ and 10¹⁶ + 2 and the tie goes to the even significand, 10¹⁶ (whose significand, 5 × 10¹⁵, is even); and that 10¹⁶ + 3 lies halfway between 10¹⁶ + 2 and 10¹⁶ + 4, and the even one is 10¹⁶ + 4.
:::

::: problem lost-from computational
(★) A step of 10 μm is added to a binary64 position x ≥ 0 m. Find the least power of two 2^k m from which the step is lost whole, and the spacing there. Is the step kept exactly below 2^k?
::: shows
Half the spacing must exceed 10 μm: at 2^k the spacing is 2^{k−52}, and the least k with 2^{k−53} > 10⁻⁵ m is k = {{eval:inta.answers()["lost_from"]}}, where the spacing is {{eval:number(inta.answers()["ulp_lost_from"] * 1e6, 4)}} μm; 1 au lies above 2³⁷ m. Below 2^k the step is kept, rounded to the spacing there: at 2³⁶ m the spacing is 15.3 μm and x + 10 μm rounds to x + 15.3 μm, a step half again too long.
:::

::: problem toy-sum-again computational
(★) In the format of four significand bits of {{ref:fig:toy-add}}, add 1.5 = 1.100₂ × 2⁰ and 0.09375 = 1.100₂ × 2⁻⁴ bit by bit, round, and find the error. Is the error a number of the format?
::: shows
The alignment by four places, the exact sum 1.10011₂ = 1.59375, its neighbours 1.5 and 1.625 (the cut bits 011 lie past the place 2⁻³), the rounding to the nearer, 1.625, which lies 0.03125 away against 0.09375, and the error 1.625 − 1.59375 = 2⁻⁵, one bit, a number of the format.
:::

::: problem sterbenz-fail conceptual
(★) Give two binary64 numbers x and y with x > 2y whose difference is not a binary64 number, and say which step of the proof of Sterbenz's lemma fails.
::: shows
For example x = 1 and y = 2⁻⁶⁰, whose difference, sixty ones after the binary point, needs 60 bits; the step that fails is the bound x − y ≤ y, which kept the difference within the bits of y at the quantum of y.
:::

::: problem fast-two-sum derivation
(★★) Carry the proof of {{ref:eq:fast-two-sum}} through for a = 1 and b = 2⁻⁶⁰, naming the case of the proof, and list s, z and e. Then run it with the operands exchanged and say which step is inexact.
::: shows
The case b ≥ 0: s = 1, z = 0 exactly, e = 2⁻⁶⁰, and s + e = a + b. Exchanged, s = 1, z = fl(1 − 2⁻⁶⁰) = 1 (inexact), e = 0: the error is lost.
:::

::: problem two-sum-case derivation
(★★) Follow the proof of {{ref:eq:two-sum}} and {{ref:eq:two-sum-error}} for a = −0.3 and b = 1, naming each sub-case and checking each claimed exactness in exact fractions.
::: shows
The case |b| > |a| with a < 0 and |a| < b/2; s = {{eval:repr(inta.answers()["two_sum_case"][0])}} (as stored), t = {{eval:repr(inta.answers()["two_sum_case"][1])}}, a′ = {{eval:repr(inta.answers()["two_sum_case"][2])}}, δ_a = {{eval:number(inta.answers()["two_sum_case"][3], 4)}} and δ_b = {{eval:repr(inta.answers()["two_sum_case"][4])}}, each shown exact, and e = {{eval:number(inta.answers()["two_sum_case"][5], 4)}} = (a + b) − s, with s + e checked against a + b with `fractions.Fraction`.
:::

::: problem split derivation
(★★) Work the split {{ref:eq:split}} and {{ref:eq:split-low}} on a = 1/3 (as stored): give c, fl(c − a), a_hi and a_lo, count the significant bits of each part, and check a_hi + a_lo = a exactly.
::: shows
c = {{eval:repr(inta.answers()["split_third"][0])}}, fl(c − a) = {{eval:repr(inta.answers()["split_third"][1])}}, a_hi = {{eval:repr(inta.answers()["split_third"][2])}} with at most 26 significant bits, and a_lo = {{eval:number(inta.answers()["split_third"][3], 6)}}, negative, with at most 26; their exact sum is the stored third.
:::

::: problem directed-rounding derivation
(★★) Prove {{ref:eq:directed-down}}, and say why the rule needs the sign of e and no more of it.
::: shows
The argument mirrored: e ≥ 0 means s ≤ a + b, and a binary64 number in (s, a + b] would lie nearer to a + b than s does; e < 0 means s > a + b, and s⁻ lies below a + b, since otherwise it would be nearer. Only the side of s on which a + b lies enters, and that is the sign of e.
:::

::: problem dot-sign computational
(★★) For r = (1 + 2⁻⁵², 1) m and v = (1 + 2⁻⁵², −1 − 2⁻⁵¹) m/s, find r · v exactly, in plain binary64, with the first product's exact error kept, and as a range. Which of the four says that the body is moving away from the origin, and which proves it?
::: shows
The first product is 1 + 2⁻⁵¹ + 2⁻¹⁰⁴, which rounds to 1 + 2⁻⁵¹; the second is −1 − 2⁻⁵¹ exactly. The exact r · v is 2⁻¹⁰⁴ = {{eval:number(inta.approach(inta.SQUARED)[2], 3)}} m²/s; the plain sum is {{eval:repr(inta.approach(inta.SQUARED)[0])}}; with the error kept the sum is {{eval:number(inta.approach(inta.SQUARED)[1], 3)}} m²/s, exact, and positive; the range is {{eval:ch01.ends(inta.approach(inta.SQUARED)[3])}} m²/s. The sum with its error kept is exact, by the proof of TwoProduct, and so says and proves that the body is moving away; the plain sum says it is at its closest; the range proves only that it is not moving toward the origin.
:::

::: problem growth-margin derivation
(★★★) Show that (1 − u)⁻⁷ < 1 + 8u for u = 2⁻⁵³, and find the largest number of operations n for which (1 − u)⁻ⁿ < 1 + 8u still holds.
::: shows
The expansion 1 + 7u + 28u² + …, below 1 + 8u since 28u² is far below u; and that (1 − u)⁻ⁿ ≈ 1 + nu + n(n + 1)u²/2 stays below 1 + 8u for n up to 7 and fails at n = 8, since 8u + 36u² > 8u.
:::

::: problem kahan-estimate estimate
(★★) Estimate after how many additions of 0.1 a plain running sum's drift could reach 1 μs if each addition is a step of a clock in seconds, and compare with a clock that computes n × dt.
::: shows
u n²/20 = 10⁻⁶ s gives n of order 4 × 10⁵, about eleven hours of tenths; the product n × dt rounds once, whatever n, so its error stays at u n dt.
:::

::: problem twosum-run computational
(★★) In Python, with `from mathematics.quantity import _two_sum, _two_product`, find the errors of 1e16 + 1, 0.1 + 0.2, 149597870700 + 1e-05 and 0.1 × 0.1, compare the last with `math.fma(0.1, 0.1, -0.1 * 0.1)`, and check each identity with `fractions.Fraction`.
::: shows
e = 1, −2.78 × 10⁻¹⁷, 10⁻⁵ (the whole step) and −8.33 × 10⁻¹⁹, the fused multiply-add's error equal to the split's bit for bit, and Fraction(s) + Fraction(e) equal to Fraction(a) + Fraction(b), or Fraction(a) × Fraction(b), exactly.
:::

::: problem crawler-run computational
(★★★) Step the ball of {{ref:ex:crawler-carried}} 10⁵ times from 1 au as a plain sum, as Kahan's compensated sum, and as a `Quantity`, and from 0 m as a plain sum. Compare each with 1 m in exact fractions, and say which result a reader of the number alone could trust, and why.
::: shows
The plain sum from 1 au moves 0 m; the compensated sum {{eval:number(inta.crawler_rows()[-1][4], 6)}} m, the binary64 number nearest 1 au + 1 m; the range [0, {{eval:number(inta.crawler_rows()[-1][6], 4)}}] m about a value that has not moved; the plain sum from the table {{eval:repr(inta.crawler_rows()[-1][2])}} m. Only the range says how far its own value may be from the truth; the compensated sum is nearer the truth and carries no proof of it.
:::

## Further reading

- T. J. Dekker, "A floating-point technique for extending the available precision", *Numerische Mathematik* 18 (1971), 224–242: exact addition, the split, Veltkamp's product, the theorem of Møller and Knuth, and doublelength arithmetic in ALGOL 60.
- David Goldberg, "What Every Computer Scientist Should Know About Floating-Point Arithmetic", *ACM Computing Surveys* 23, no. 1 (1991), 5–48: rounding, Sterbenz's lemma (Theorem 11), the exact product (Theorem 6) and Kahan's summation (Theorem 8), with proofs.
- Takeshi Ogita, Siegfried M. Rump and Shin'ichi Oishi, "Accurate Sum and Dot Product", *SIAM Journal on Scientific Computing* 26, no. 6 (2005), 1955–1988: TwoSum, the split and TwoProduct as error-free transformations, the fused multiply-add form, and sums and dot products of twice the working precision.
- Pat H. Sterbenz, *Floating-Point Computation* (Prentice-Hall, 1974): the arithmetic of the decade before IEEE 754, with the lemma on exact subtraction.
- Sylvie Boldo, Stef Graillat and Jean-Michel Muller, "On the Robustness of the 2Sum and Fast2Sum Algorithms", *ACM Transactions on Mathematical Software* 44, no. 1 (2017): the two algorithms under directed rounding and near overflow.
- Donald E. Knuth, *The Art of Computer Programming*, vol. 2, *Seminumerical Algorithms* (3rd ed., 1997), §4.2.2: the accuracy of floating-point arithmetic and the exact error of a sum.
- Nicholas J. Higham, *Accuracy and Stability of Numerical Algorithms* (2nd ed., SIAM, 2002), chaps. 2 and 4: the standard model and summation.
- Ramon E. Moore, *Interval Analysis* (Prentice-Hall, 1966), and Siegfried M. Rump, "Fast and parallel interval arithmetic", *BIT* 39 (1999): intervals by endpoints and by midpoint and radius.
- Appendix A gives the rules of the ranges in brief, with sessions run in Python.
