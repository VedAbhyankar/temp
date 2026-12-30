# Numbers in a machine

The recipe at the end of {{ref:ch:5}} follows a fall from rest by addition alone. In each beat the speed gains a fixed amount, and the distance gains the mean of the speeds at the beat's start and end, times the beat. In a uniform pull the recipe is exact: by Galileo's first theorem a uniformly accelerated body covers in each beat what the mean speed would cover, so the recipe's distances are those of the law, ½ g t², at the end of every beat.

Give the recipe to a machine. Take the pull to be g = 9.80665 m/s², the standard value of the acceleration of free fall, and the beat to be a tenth of a second. Ten beats make a second, and the machine's distances at the end of each of the first four seconds, beside the law's, are these:

| t, s | the machine's distance, m | ½ g t², m |
|---|---|---|
| 1 | 4.903325 | 4.903325 |
| 2 | 19.6133 | 19.6133 |
| 3 | 44.129924999999986 | 44.129925 |
| 4 | 78.45319999999997 | 78.4532 |

The machine prints each number with as many digits as it takes to tell that number from its neighbours, and the third and fourth are wrong in the sixteenth figure. Galileo's odd numbers fail in the same place. The distances covered in the four seconds, divided by the first, should be 1, 3, 5 and 7; the machine gives 1, 3, 4.999999999999997 and 6.9999999999999964.

None of this is an error of the recipe, which is exact here. It is an error of the arithmetic: a machine holds only certain numbers, and every result that falls between two of them is moved to one of them. What a computed number is worth depends on which numbers those are and how the machine chooses among them.

::: sim
The interlude's numbers are computed as the book is built, from `tools/book_figures/inta.py`, with Python's floats, which are binary64 numbers, `fractions.Fraction` for exact checks, and the arithmetic of `mathematics/core/quantity.py`. `inta.recipe_rows("0.1")` runs the recipe of the table in binary64, in exact fractions of the decimals 9.80665 and 0.1, and as enclosures; `inta.recipe_ratios("0.1")` gives the four quotients.

{{session}}
>>> import math
>>> from fractions import Fraction
>>> from book_figures import inta
>>> from book_figures.ch0_marks import number
>>> [repr(row[1]) for row in inta.recipe_rows("0.1")]
>>> [repr(q) for q in inta.recipe_ratios("0.1")]
{{/session}}
:::

## Numbers a machine can hold {#sec:binary64}

We write numbers in base ten by place value: 9.80665 means 9 + 8/10 + 0/100 + 6/1000 + 6/10⁴ + 5/10⁵. A machine writes them in base two, each place worth half the place to its left, and it keeps only a fixed number of places. It keeps a number in the form of a significand and a power of two, so that the kept places start at the number's leading digit, as a scientist writes 1.4960 × 10¹¹ m:

x = ± 1.f₁f₂…f₅₂ × 2^E.  {#eq:float}

Here each fᵢ is a binary digit, 0 or 1, and the significand 1.f₁f₂…f₅₂ lies from 1 up to (but not including) 2. The format called {{index:binary64}}binary64, the one nearly every computer uses for its ordinary arithmetic, stores such a number in 64 bits:

1. one bit for the sign;
2. eleven bits for the exponent E, which runs from −1022 to 1023;
3. fifty-two bits for the digits f₁ to f₅₂.

The leading 1 of the significand is not stored, since every number written in the form of equation {{num:eq:float}} has it, so the significand has 53 binary digits for the price of 52. (Below 2⁻¹⁰²² the leading digit is allowed to be 0, so that the numbers run down evenly to zero; those numbers play no part in what follows.)

Between two neighbouring powers of two the binary64 numbers are evenly spaced. If 2ᴱ ≤ |x| < 2ᴱ⁺¹, changing the last digit f₅₂ by one changes x by 2ᴱ × 2⁻⁵², so the numbers there are 2ᴱ⁻⁵² apart. We call this the {{index:spacing of binary64 numbers}}spacing at x and write it ulp(x), for "unit in the last place":

ulp(x) = 2^{E−52}  for  2^E ≤ |x| < 2^{E+1}.  {#eq:ulp}

At 1 the spacing is 2⁻⁵² = 2.2 × 10⁻¹⁶; at 2 it doubles, and at ½ it halves. Relative to the size of the numbers it stays between 2⁻⁵³ and 2⁻⁵² ({{ref:fig:spacing}}). Half the larger of these, u = 2⁻⁵³ = 1.11 × 10⁻¹⁶, is the {{index:unit roundoff}}unit roundoff, and it recurs below.

::: figure spacing
{{svg:inta.spacing}}
The spacing of the binary64 numbers doubles at every power of two, and relative to the numbers it stays between u and 2u. The staircase is ulp(x) for x from 1/8 to 8; the dashed and dotted lines are 2u|x| and u|x|, with u = 2⁻⁵³. At 1 the spacing is 2⁻⁵² = 2.2 × 10⁻¹⁶.
:::

A number that is not a whole multiple of the spacing where it lies is not a binary64 number, and most decimals are not. The beat of the recipe is the first casualty.

::: example tenth The tenth in binary64
The task is to find the binary64 number nearest to 1/10 and how far it lies from 1/10.

The strategy is to find the power of two below 1/10, read off the spacing there, and count how many spacings 1/10 is.

1. 2⁻⁴ = 0.0625 ≤ 0.1 < 0.125 = 2⁻³, so E = −4.
2. By equation {{num:eq:ulp}} the spacing there is 2⁻⁴⁻⁵² = 2⁻⁵⁶ = 1.388 × 10⁻¹⁷.
3. In spacings, 1/10 is 2⁵⁶/10 = 72 057 594 037 927 936/10 = 7 205 759 403 792 793.6.
4. The nearest whole number of spacings is 7 205 759 403 792 794, 0.4 of a spacing above.
5. The stored tenth is therefore 7 205 759 403 792 794 × 2⁻⁵⁶, which is exactly 0.1000000000000000055511151231257827021181583404541015625.
6. It lies above 1/10 by 0.4 × 2⁻⁵⁶ = 5.55 × 10⁻¹⁸.

The same steps for the pull: 2³ ≤ 9.80665 < 2⁴, the spacing is 2⁻⁴⁹ = 1.776 × 10⁻¹⁵, 9.80665 is 5 520 653 160 719 109.3248 spacings, and the stored number, 5 520 653 160 719 109 spacings, lies below 9.80665 by 0.3248 of a spacing, 5.77 × 10⁻¹⁶ m/s².

What this signifies is that the recipe's inputs were wrong before any arithmetic began, the beat by five parts in 10¹⁷ and the pull by six parts in 10¹⁷. When the machine prints 0.1, it prints the shortest decimal that names its stored number.
:::

The spacing grows with the size of the numbers, and a fixed step can vanish against a large one. A position measured from the Sun is a number near the astronomical unit, defined since 2012 as exactly 149 597 870 700 m;[@iau2012b2, recommends 1] it is a whole number of metres below 2⁵³, so the machine holds it exactly.

::: example lost-step A step of 10 μm added to 1 au
The task is to add 10 μm to 1 au in binary64 and find what the sum keeps.

The strategy is to find the spacing at 1 au and compare the step with half of it.

1. 1 au = 1.495 978 707 × 10¹¹ m.
2. 2³⁷ = 1.374 × 10¹¹ and 2³⁸ = 2.749 × 10¹¹, so 2³⁷ ≤ 1 au < 2³⁸ and the exponent is E = 37.
3. The spacing there is 2³⁷⁻⁵² = 2⁻¹⁵ m = 30.52 μm.
4. The exact sum lies between 1 au and the number above it, 10/30.52 = 0.328 of the way across; the midpoint between them is 15.26 μm above 1 au.
5. The step, 10 μm, is less than 15.26 μm, so the nearer binary64 number is 1 au itself: the step rounds away ({{ref:fig:vanish}}).

What this signifies is that the whole step is lost in one addition, while the sum is correct to 7 parts in 10¹⁷. Near a table's corner, where a position is below a metre, the spacing is below 2⁻⁵² m and the same step is kept to about one part in 10¹¹. A displacement needs no origin; a binary64 position does.
:::

::: figure vanish
{{svg:inta.vanishing_step}}
A step of 10 μm added to 1 au falls between two binary64 numbers and rounds back to the one it started from. The upright marks are the binary64 numbers from 1 au − 2q to 1 au + 2q, with q = 2⁻¹⁵ m = 30.52 μm the spacing there; the dashed mark is the midpoint between 1 au and the number above it; the short coloured mark is the exact sum, 1 au + 10 μm, nearer to 1 au.
:::

Before 1985 each make of computer had its own format and its own rules for rounding, and a program that gave one answer on one machine gave another elsewhere. In 1976 Intel began to design a floating-point coprocessor for its 8086 microprocessor, and its John Palmer persuaded the company that it needed a standard "to prevent different boxes with 'Intel' on the outside from computing disparate results inside". William Kahan of Berkeley{{index:Kahan, William}}, with his student Jerome Coonen and the visiting Harold Stone, prepared a draft specification for the IEEE's working group on floating point, which met from 1977; the standard, IEEE 754, was adopted in 1985, a year after it had become, in Kahan's recollection, a de facto standard.[@severance1998kahan] Binary64 is that standard's double format, kept in its revision of 2019.[@ieee754-2019]

## Rounding to nearest {#sec:rounding}

The standard also fixes what an operation returns. In David Goldberg's{{index:Goldberg, David}} account: "The IEEE standard requires that the result of addition, subtraction, multiplication and division be exactly rounded. That is, the result must be computed exactly and then rounded to the nearest floating-point number (using round to even)." The square root is held to the same rule.[@goldberg1991, "Operations"] We write fl(x) for the binary64 number nearest to the exact real x. When x lies exactly halfway between two of them, the tie goes to the one whose last digit f₅₂ is 0, the "even" one, so that ties are not all broken the same way.

Two properties of fl carry every argument below:

1. it leaves a binary64 number where it is: fl(y) = y;
2. it keeps order: if x ≤ x′, then fl(x) ≤ fl(x′).

And one bound measures what it costs. Let 2ᴱ ≤ |x| < 2ᴱ⁺¹. The two binary64 numbers on either side of x are ulp(x) apart, and the nearer is at most half that away:

|fl(x) − x| ≤ ½ ulp(x) = 2^{E−53} ≤ 2⁻⁵³ |x| = u |x|.  {#eq:one-rounding}

The last step uses 2ᴱ ≤ |x|. A single operation therefore moves its exact result by at most u of its size, about one part in 10¹⁶. The bound is relative to the result: in {{ref:ex:lost-step}} the error, 10 μm, is the whole of the smaller operand, and still only 6.7 × 10⁻¹⁷ of the sum.

A machine adds two binary64 numbers in four steps:

1. shift the significand of the operand with the smaller exponent right until the exponents match;
2. add the significands exactly;
3. shift the sum until its leading 1 is in front, adjusting the exponent;
4. round to 53 bits.

The steps are easiest to follow in a format small enough to see whole.

::: example toy-sum An addition in a format of four bits
The task is to add 3.25 and 0.6875 in a format whose significands have four binary digits.

The strategy is the four steps, with every digit in view ({{ref:fig:toy-add}}).

1. In binary, 3.25 = 1.101₂ × 2¹ and 0.6875 = 1.011₂ × 2⁻¹. The second has the smaller exponent and is shifted two places right, to 0.01011₂ × 2¹.
2. The significands add exactly: 1.101₂ + 0.01011₂ = 1.11111₂, so the exact sum is 1.11111₂ × 2¹ = 3.9375.
3. The leading 1 is already in front.
4. Kept to four digits, the neighbours of 3.9375 in the format are 1.111₂ × 2¹ = 3.75 and 1.000₂ × 2² = 4. The exact sum lies 0.1875 above the first and 0.0625 below the second, so it rounds to 4, and the carry moves it into the next power of two.

What this signifies is that the error of the sum, 4 − 3.9375 = 0.0625 = 1.000₂ × 2⁻⁴, is itself a number of the format, one digit long. {{ref:sec:eft}} proves that this always happens.
:::

::: figure toy-add
{{svg:inta.toy_addition}}
3.25 + 0.6875 in a format whose significands have four binary digits. The columns are the places 2² to 2⁻⁴. The operand 0.6875 = 1.011₂ × 2⁻¹ is shifted two places to the exponent of 3.25 = 1.101₂ × 2¹; the exact sum, 3.9375 = 1.11111₂ × 2¹, has six digits; kept to four it rounds up to 4 = 1.000₂ × 2². The error of the sum is 2⁻⁴ = 0.0625.
:::

::: example tenths-sum A tenth and two tenths
The task is to add the stored 0.1 and the stored 0.2 in binary64 and find why the result prints as 0.30000000000000004.

The strategy is to count everything in units of 2⁻⁵⁶, the spacing at the tenth, and then in the spacing at the result.

1. By {{ref:ex:tenth}}, the stored 0.1 is 7 205 759 403 792 794 × 2⁻⁵⁶. The stored 0.2 is twice it, 14 411 518 807 585 588 × 2⁻⁵⁶, since doubling changes only the exponent.
2. Their exact sum is 21 617 278 211 378 382 × 2⁻⁵⁶.
3. The sum lies between 2⁻² = 0.25 and 2⁻¹ = 0.5, so the spacing there is 2⁻²⁻⁵² = 2⁻⁵⁴, four units of 2⁻⁵⁶.
4. In spacings the sum is 21 617 278 211 378 382/4 = 5 404 319 552 844 595.5: exactly halfway between 5 404 319 552 844 595 and 5 404 319 552 844 596 spacings.
5. The tie goes to the even neighbour, 5 404 319 552 844 596 × 2⁻⁵⁴ = 0.3000000000000000444089209850062616169452667236328125.
6. The rounding moved the sum up by half a spacing, 2⁻⁵⁵ = 2.78 × 10⁻¹⁷.

What this signifies is that the result is the binary64 number above the one the machine prints as 0.3, which is 5 404 319 552 844 595 × 2⁻⁵⁴, 0.29999999999999998889… The shortest decimal that names the result is 0.30000000000000004. Each of the three stored numbers is the exact value of its bits; the decimals printed for them are names.
:::

The recipe's first beat makes the same kind of loss in a product. The gain in speed is g dt, the product of the stored pull and the stored beat. The machine returns 0.980665, which stands for 0.98066500000000000891731…, and the exact product of the two stored numbers lies 1.22 × 10⁻¹⁷ below it, 0.11 of the spacing there. Every beat of the recipe makes five such roundings, and each is bounded by equation {{num:eq:one-rounding}}. The bound says how large a loss can be. It does not say what the loss was, and for that the machine must be made to tell.

## Finding what a rounding lost {#sec:eft}

The error of a sum rounded to nearest is a number the machine can hold, so it can be computed exactly. Claim: if a and b are binary64 numbers, s = fl(a + b), and nothing overflows, then r = (a + b) − s is a binary64 number.

The error is never larger than the smaller operand, and it is made of the same small units that operand is made of.

::: proof The error of a sum is a binary64 number
Every binary64 number is a whole multiple of the spacing where it lies, and the spacing never shrinks as numbers grow. Write q for the spacing at b, and take |a| ≥ |b|.

1. The error is no larger than b. Since a is a binary64 number and s is the nearest one to a + b, |a + b − s| ≤ |a + b − a| = |b|.
2. If a and b have opposite signs and |b| ≥ |a|/2, the sum a + b is itself a binary64 number (by Sterbenz's lemma, below), so s = a + b and r = 0.
3. Otherwise |a + b| ≥ |b|, so |s| ≥ |b| by the order property of fl, and the spacings at a and at s are at least q. Then a, b and s are all whole multiples of q, and so is r = a + b − s.
4. A whole multiple of q no larger than |b| in size needs no more binary digits than b has, so it is a binary64 number.

Sterbenz's lemma: if b/2 ≤ a ≤ 2b, with a and b binary64 numbers, then a − b is a binary64 number, so the machine's subtraction is exact. Take 0 < b ≤ a ≤ 2b. Both a and b are whole multiples of the spacing at b, since a ≥ b; so is a − b; and 0 ≤ a − b ≤ b. A whole multiple of the spacing at b between 0 and b is a binary64 number, by the argument of step 4. Pat Sterbenz{{index:Sterbenz, Pat H.}} proved it as Theorem 4.3.1 of his *Floating-Point Computation* of 1974.[@sterbenz1974floating, 138; @goldberg1991, Theorem 11]
:::

T. J. Dekker{{index:Dekker, T. J.}} of the Mathematical Centre in Amsterdam found two more operations that compute r. His paper in *Numerische Mathematik*, received on 26 July 1971, sought to compute in twice the precision a machine offers with only its own floating-point operations, and he named its purpose: "the calculation of the doublelength scalar product of two vectors of singlelength floating-point numbers".[@dekker1971, 224–225] He wrote his methods in ALGOL 60.

::: forms Dekker 1971, formula (4.4) and Theorem (4.7)
`z := x + y; zz := y − (z − x)`

"If R has the form (2.2), where β = 2 or 3 and M is a multiple of β, floating-point addition is optimal and subtraction faithful", and the exponent of x is at least that of y, then z + zz = x + y exactly.[@dekker1971, 228]
::: modern
s = fl(a + b),  z = fl(s − a),  e = fl(b − z),  with |a| ≥ |b|; then s + e = a + b exactly.

Dekker's x, y, z and zz are our a, b, s and e. His R is the set of numbers with a whole-number mantissa below M times a power of the base β, the form of equation {{num:eq:float}} with β = 2. His "optimal" addition returns a nearest number of R, which IEEE rounding to nearest is, with the tie fixed; "faithful" subtraction returns one of the two neighbours, which rounding to nearest also does. His condition on exponents follows from |a| ≥ |b|.
:::

The three lines are now called Fast2Sum{{index:Fast2Sum}}. A computation of this kind, which returns a rounded result together with its exact rounding error as a second binary64 number, is an {{define:error-free transformation}}.[@ogita2005accurate, §1]

::: proof Fast2Sum returns the exact error
It is enough to show that both subtractions are exact: then z = s − a, and e = b − z = (a + b) − s = r, the error of the sum, which is a binary64 number by the claim above, so the last subtraction is exact too. Changing the signs of both a and b changes the signs of s, z and e, so take a > 0.

1. b ≥ 0. Then a ≤ a + b ≤ 2a, so a ≤ s ≤ 2a by the order property, and s − a is exact by Sterbenz's lemma.
2. b < 0 and |b| ≥ a/2. Then a + b is exact by Sterbenz's lemma, s = a + b, z = b and e = 0.
3. b < 0 and |b| < a/2. Then a/2 < a + b < a, so a/2 ≤ s ≤ a, and s − a is exact by Sterbenz's lemma.
:::

::: example fast-two-sum-worked Fast2Sum on three sums
The task is to run Fast2Sum on 1 au + 10 μm, on 0.2 + 0.1, and on 1 + 10¹⁶ in both orders.

The strategy is to follow the three lines one operation at a time.

1. a = 149 597 870 700 m, b = 10 μm: s = a by {{ref:ex:lost-step}}; z = s − a = 0; e = b − 0 = 10 μm. The lost step comes back whole.
2. a = 0.2, b = 0.1: s = 0.30000000000000004 by {{ref:ex:tenths-sum}}; z = s − 0.2 = 0.10000000000000003, exact since 0.2 ≤ s ≤ 0.4, the part of b the sum kept; e = 0.1 − z = −2⁻⁵⁵ = −2.78 × 10⁻¹⁷, the part it dropped, with the sign that says the sum was rounded up.
3. a = 10¹⁶, b = 1: the spacing at 10¹⁶ is 2, so 10¹⁶ + 1 is a tie and s = 10¹⁶; z = 0; e = 1.
4. a = 1, b = 10¹⁶, against the condition |a| ≥ |b|: s = 10¹⁶; z = fl(10¹⁶ − 1) = 10¹⁶, another tie; e = fl(10¹⁶ − 10¹⁶) = 0. The error 1 is missed.

What this signifies is that the condition on the order matters. With the larger operand first, s + e is the exact sum in every case.
:::

A test of which operand is larger costs a branch in every addition. Ole Møller{{index:Møller, Ole}} in 1965 and Donald Knuth{{index:Knuth, Donald E.}} in 1969 gave six operations that find the error in either order, the algorithm now called TwoSum{{index:TwoSum}}:[@moller1965; @knuth1997, §4.2.2; @ogita2005accurate, §1]

s = fl(a + b),  t = fl(s − a),  e = fl(fl(a − fl(s − t)) + fl(b − t)).  {#eq:two-sum}

Here t is the part of b that the sum kept, s − t the part of a it kept, and the last line adds what each operand lost. Dekker gives the same formula, reached by applying his own correction twice, and calls the result the "Theorem of Møller-Knuth".[@dekker1971, 230–231]

::: proof TwoSum returns the exact error
Take |a| ≥ |b| first. The first two operations are those of Fast2Sum, so t = s − a exactly; then s − t = a, the term a − (s − t) is 0, b − t is Fast2Sum's exact error, and e is that error.

Now take |b| > |a|, and by symmetry b > 0. Each operation after the first is exact:

1. a ≥ 0. Then b ≤ a + b ≤ 2b and a + b ≥ 2a, so s ≥ 2a, s ≥ b and s ≤ 2b. The exact s − a lies between s/2 and s, both binary64 numbers, so t does too, and s − t is exact by Sterbenz's lemma. Also b/2 ≤ t ≤ 2b, so b − t is exact.
2. a < 0 and |a| ≥ b/2. Then a + b is exact, t = b, s − t = a, and every term of e is 0.
3. a < 0 and |a| < b/2. Then b/2 ≤ s ≤ b and |a| ≤ s, so the exact s − a lies between s and 2s, and so does t; s − t is exact, and b/2 ≤ t ≤ 2b makes b − t exact.

In each case a − (s − t) = t − (s − a), the error of the rounding fl(s − a) = t with its sign reversed, which is a binary64 number by the claim, so its subtraction is exact; and the sum of the two terms is a + b − s, the error of the first sum, again a binary64 number, so the last addition is exact.
:::

A product loses more. Two significands of 53 digits have a product of up to 106 digits, and the rounding keeps 53. The error is still a binary64 number, if the operands are neither tiny nor huge: write a = A 2ⁱ and b = B 2ʲ with whole numbers A and B below 2⁵³; then ab and fl(ab) are both whole multiples of 2ⁱ⁺ʲ, so their difference is too, and it is at most half a spacing at the product, which is at most 2⁵³ of those units, so it fits in 53 digits. Dekker computed it with operations of the format alone, by splitting each operand into two halves of 26 digits each with the constant 2²⁷ + 1, so that every partial product of halves is exact.[@dekker1971, 234] Many processors offer a fused multiply-add, which forms a b + c exactly and rounds once; with it the error of p = fl(ab) is a single operation,[@ogita2005accurate, §3]

e = fl(a b − p),  {#eq:two-product}

exact because a b − p is a binary64 number and fl leaves such a number where it is. The two methods are called TwoProduct{{index:TwoProduct}}. For the first beat of the recipe, TwoProduct on the stored g and dt gives e = −1.2175538355307939 × 10⁻¹⁷: the computed gain 0.980665 is too large by that much.

::: sim
`_two_sum` in `mathematics/core/quantity.py` is equation {{num:eq:two-sum}} as the engine computes it, and `_two_product` is Dekker's split, refused (its error returned as `None`) for an operand outside 2⁻⁴⁵⁰ to 2⁴⁵⁰, where the split could overflow or the error underflow. The module checks as it loads that the machine rounds to nearest with ties to even (A0.7): 1 + 2⁻⁵³ must give 1, (1 + 2⁻⁵²) + 2⁻⁵³ must give 1 + 2⁻⁵¹, and 2⁵³ + 1 must give 2⁵³, and results below the normal range must be kept; a machine that fails any of them raises `ArithmeticError` before any enclosure is computed.

{{session}}
>>> from mathematics.core.quantity import _two_sum, _two_product
>>> _two_sum(149597870700.0, 1e-05)
>>> _two_sum(0.2, 0.1)
>>> _two_product(9.80665, 0.1)
{{/session}}
:::

## Rounding outward {#sec:outward}

An error-free transformation finds what one operation lost. Through a long computation it is simpler to carry, beside each number, an interval [l, h] with binary64 ends that is proven to hold the exact value: an {{index:enclosure}}enclosure. Teruo Sunaga{{index:Sunaga, Teruo}} set out an algebra of such intervals in 1958, and Ramon Moore{{index:Moore, Ramon E.}} made it a method of numerical analysis in his *Interval Analysis* of 1966.[@sunaga1958theory; @moore1966interval]

The exact rules follow from the order of the real numbers. If α lies in [aₗ, aₕ] and β in [bₗ, bₕ], then

α + β ∈ [aₗ + bₗ, aₕ + bₕ],  α − β ∈ [aₗ − bₕ, aₕ − bₗ],  {#eq:interval-sum}

since the sum increases with each term and the difference increases with α and decreases with β. A product a b is linear in a for fixed b and linear in b for fixed a, so over the rectangle of the two intervals it takes its least and greatest values at the corners:

α β ∈ [min P, max P],  P the four products aₗ bₗ, aₗ bₕ, aₕ bₗ, aₕ bₕ.  {#eq:interval-product}

Computed in binary64, the ends round, and rounding to nearest can lose the exact value. Add [1, 1] and [2⁻⁶⁰, 2⁻⁶⁰]. Both ends of the sum are fl(1 + 2⁻⁶⁰) = 1, since 2⁻⁶⁰ is far below half the spacing at 1, and the computed interval [1, 1] misses the exact sum 1 + 2⁻⁶⁰. Every lower end must be rounded down and every upper end up. Write ∇(x) for the largest binary64 number at or below x and Δ(x) for the smallest at or above it. Then ∇(aₗ + bₗ) ≤ aₗ + bₗ and aₕ + bₕ ≤ Δ(aₕ + bₕ), and the interval [∇(aₗ + bₗ), Δ(aₕ + bₕ)] holds every sum the operands allow. This is {{define:outward rounding}}.

The standard defines roundings toward −∞ and +∞ beside rounding to nearest, but many languages give no way to select them. TwoSum gives them anyway, because the sign of the error says which way the sum was rounded. With s and e from equation {{num:eq:two-sum}}, and s⁻ and s⁺ the binary64 numbers just below and just above s,

Δ(a + b) = s if e ≤ 0, s⁺ if e > 0;  ∇(a + b) = s if e ≥ 0, s⁻ if e < 0.  {#eq:directed}

::: proof The sign of the error gives the directed roundings
Since s + e = a + b exactly:

1. If e ≤ 0, then s ≥ a + b. A binary64 number y with a + b ≤ y < s would lie nearer to a + b than s does, against the choice of s, so s is the least binary64 number at or above a + b: Δ(a + b) = s.
2. If e > 0, then s < a + b, and s⁺ ≥ a + b, since otherwise s⁺ would lie between s and a + b and be nearer. No binary64 number lies between s and s⁺, so Δ(a + b) = s⁺.

The two cases of ∇ are their mirror image. The same holds for a product, with e from TwoProduct.
:::

::: example tenths-enclosed The sum of a tenth and two tenths, enclosed
The task is to give the narrowest interval with binary64 ends that holds the exact sum of the stored 0.1 and 0.2.

The strategy is equation {{num:eq:directed}} with the error from {{ref:ex:fast-two-sum-worked}}.

1. s = 0.30000000000000004 and e = −2⁻⁵⁵, so e < 0.
2. Δ(a + b) = s, since e ≤ 0.
3. ∇(a + b) = s⁻, since e < 0; s⁻ is 5 404 319 552 844 595 × 2⁻⁵⁴, the number printed as 0.3.
4. The enclosure is [0.3, 0.30000000000000004], two neighbouring binary64 numbers, with the exact sum halfway between them ({{ref:fig:directed}}).

What this signifies is that one end needed no widening. Moving each end one step outward, without asking which way the sum was rounded, would also enclose, with an interval of two spacings in place of one.
:::

::: figure directed
{{svg:inta.directed_rounding}}
The sum of the stored 0.1 and 0.2, enclosed two ways. The upright marks are three neighbouring binary64 numbers, 2⁻⁵⁴ apart: s⁻, the number printed as 0.3; s, the rounded sum; and s⁺. The exact sum lies halfway between s⁻ and s, where the tie sent it up. TwoSum's error e = −2⁻⁵⁵ is negative, so s is an upper end and s⁻ a lower one, and the enclosure is the blue bar, one spacing wide; the grey bar, one step outward on each side of s, is two spacings wide.
:::

A decimal that the machine cannot hold enters as an enclosure of its own. The tenth lies between the stored 0.1, which is above it by {{ref:ex:tenth}}, and the binary64 number below that, 0.09999999999999999. From there the rules carry the enclosure through every operation, each product's four corners rounded outward by the sign of TwoProduct's error. The machine can also carry one number inside the interval: the plain binary64 result of the same operations, so that a computation with enclosures follows, step for step, the arithmetic of the same computation without them.

::: sim
A `Quantity` in `mathematics/core/quantity.py` holds `value`, `lower` and `upper`: the plain binary64 result and the two ends of its enclosure. `_sum_up` is equation {{num:eq:directed}} for an upper end, and `_corner_low` and `_corner_high` apply it to a product's corners with TwoProduct's error (A0.8). `decimal("0.1", DIMENSIONLESS)` enters a decimal as the stored number with one step outward on each side, since the reading of a decimal does not report which way it rounded; it is wider than the narrowest enclosure by a step.

{{session}}
>>> from mathematics.core.quantity import Quantity, decimal, DIMENSIONLESS, METRE
>>> x = Quantity(149597870700.0, METRE) + Quantity(1e-05, METRE)
>>> x.value, x.lower, x.upper
>>> q = decimal("0.1", DIMENSIONLESS) + decimal("0.2", DIMENSIONLESS)
>>> q.value, q.lower, q.upper
{{/session}}

The position 1 au + 10 μm keeps the plain value 1 au, and its enclosure reaches one spacing up, to hold the step that the value lost.
:::

## The stepped fall {#sec:stepped}

The recipe of the opening can now be run three ways: in binary64; in exact fractions of the decimals 9.80665 and 0.1, which is the recipe's own answer and therefore the law's; and with enclosures that start from the decimals and round every end outward. At the end of each second:

| t, s | binary64, m | exact, m | enclosure, m |
|---|---|---|---|
| 1 | 4.903325 | 4.903325 | [4.903324999999995, 4.903325000000006] |
| 2 | 19.6133 | 19.6133 | [19.613299999999963, 19.613300000000038] |
| 3 | 44.129924999999986 | 44.129925 | [44.12992499999989, 44.129925000000114] |
| 4 | 78.45319999999997 | 78.4532 | [78.45319999999977, 78.45320000000022] |

Every enclosure holds the exact distance, and its plain value is the binary64 distance. The binary64 distance at 4 s is 3.3 × 10⁻¹⁴ m short, between two and three spacings at 78 m, which are 1.42 × 10⁻¹⁴ m apart.

A finer beat means more additions, and more roundings. With a beat of a millisecond the recipe takes 4000 beats to reach 4 s, and its distance is 78.45320000000358 m, now 3.6 × 10⁻¹² m long. An estimate of the worst case: the distance stays below 2⁷ = 128 m, so the spacing at it is at most 2⁻⁴⁶ m and each addition to it loses at most half of that, 7.1 × 10⁻¹⁵ m; 4000 additions lose at most

4000 × 7.1 × 10⁻¹⁵ m = 2.8 × 10⁻¹¹ m,

before counting the roundings of the speed, which the distance inherits. The actual error is an eighth of that, because the roundings fall on both sides and partly cancel; it even changes sign near the 2400th beat. The enclosure, which assumes nothing about cancellation, grows to a half-width of {{eval:number(inta.recipe_errors("0.001", 4, 4000)[-1][2], 2)}} m ({{ref:fig:stepped}}).

::: figure stepped
{{svg:inta.stepped_fall_rounding}}
The rounding of a fall stepped every millisecond, against the intervals that hold it, on a logarithmic scale of metres. The dots are the error of the recipe run in binary64, against the recipe run in exact fractions; they rise to 3.6 × 10⁻¹² m at 4 s, and dip where the error changes sign near the 2400th beat. The blue line is the half-width of the enclosure of the exact recipe, always above the dots, {{eval:number(inta.recipe_errors("0.001", 4, 4000)[-1][2], 2)}} m at 4 s. The dotted staircase is half the spacing at the distance, the most one addition can lose. The open circles, at the four whole seconds, are the half-widths of the enclosures proven for the same fall in the Earth's real pull stepped by a general method, {{eval:number((inta.run_answer("fall_4")[2] - inta.run_answer("fall_4")[1]) / 2, 2)}} m at 4 s, some forty thousand times wider: there the error of the method sets the width.
:::

The loss can also be carried forward. William Kahan proposed in 1965 to keep, beside a running total, the error of its last addition, and to take it from the next term.[@kahan1965remarks; @goldberg1991, Theorem 8] With a total s and a carried correction c, starting at 0, each term x is added in four operations:

1. y = fl(x − c), the term less what the last addition lost;
2. t = fl(s + y), the new total;
3. c = fl(fl(t − s) − y), what this addition lost, with its sign reversed: Fast2Sum's error, exact while the total is at least as large as the term;
4. s = t.

This is {{index:compensated summation}}compensated summation. Applied to the recipe's distance alone, it changes almost nothing: the distance at 4 s is still {{eval:number(inta.recipe_compensated(speed_too=False)[1], 2)}} m long, because the error is mostly inherited from the speed, itself a long sum of gains. Applied to both sums, the speed's and the distance's, it returns {{eval:repr(inta.recipe_compensated()[0])}} m, the binary64 number nearest the exact distance, {{eval:number(-inta.recipe_compensated()[1], 2)}} m below it, a third of a spacing. The compensated recipe is still a sequence of roundings, and only an enclosure proves where the exact value lies.

Galileo's odd numbers are the sharpest check on all this, since they hold exactly for the law. From the recipe in binary64 at a millisecond the quotients of the four seconds' distances by the first are 1, 3.0000000000000075, 5.000000000000277 and 7.0000000000006315: the odd numbers, to the arithmetic's precision.

A real fall near the Earth meets a second departure from the odd numbers, and a larger one, because the pull is not uniform. At a distance r from the Earth's centre the pull is G M/r², and a body let go at r₀ that has fallen d is pulled by

g = G M/(r₀ − d)² = g₀ (1 − d/r₀)⁻² ≈ g₀ (1 + 2d/r₀),  {#eq:growing-pull}

with g₀ = G M/r₀² the pull at the start. The distance obeys d″ = g₀ (1 + 2d/r₀). Its first approximation is d = ½ g₀ t², and the correction ε that the growing pull adds obeys

ε″ = (2g₀/r₀) × ½ g₀ t² = g₀² t²/r₀,  so  ε = g₀² t⁴/(12 r₀),

the two integrations starting from ε = ε′ = 0. The distance fallen is then

d(t) = ½ g₀ t² (1 + k t²),  k = g₀/(6 r₀).  {#eq:fall-growing}

The distance covered in the n-th second, divided by the distance in the first, is

((2n − 1) + k (n⁴ − (n − 1)⁴))/(1 + k) ≈ (2n − 1) + k (n⁴ − (n − 1)⁴ − (2n − 1)),  {#eq:quotients}

to first order in k. For n = 2, 3 and 4 the extra terms are 12k, 60k and 168k. A ball let go from rest 100 m above a sphere with the Earth's mass and mean radius starts at r₀ = 6 371 108.8 m with g₀ = {{eval:number(inta.planet_check()[0], 7)}} m/s², so k = {{eval:number(inta.planet_check()[1], 5)}} per second squared, and the quotients should be

3 + 12k = {{eval:number(inta.planet_check()[2][0], 10)}},  5 + 60k = {{eval:number(inta.planet_check()[2][1], 10)}},  7 + 168k = {{eval:number(inta.planet_check()[2][2], 10)}}.

The terms left out are of order k² and (d/r₀)², below 10⁻¹⁰ for this fall. The growing pull moves the third quotient by 1.5 × 10⁻⁵, some fifty million times more than the arithmetic of a millisecond's beat moves it.

::: sim
`worlds/book/STEPPED_FALL.scene` lets a ball of 1 kg go from rest 100 m above the ground, in the Earth's pull computed from the planet's mass at the ball's place, stepped every millisecond by the general solver with every number carried as an enclosure. Nothing in the program states Galileo's rule or a closed form; it asks for the distances at the ends of the first four seconds and their quotients. `tools/book_figures/inta_runs.py` runs it and records the answers in `inta_runs.json`:

| answer | value | enclosure |
|---|---|---|
| fallen by 1 s, m | {{eval:repr(inta.run_answer("fall_1")[0])}} | [{{eval:repr(inta.run_answer("fall_1")[1])}}, {{eval:repr(inta.run_answer("fall_1")[2])}}] |
| fallen by 4 s, m | {{eval:repr(inta.run_answer("fall_4")[0])}} | [{{eval:repr(inta.run_answer("fall_4")[1])}}, {{eval:repr(inta.run_answer("fall_4")[2])}}] |
| second second ÷ first | {{eval:repr(inta.run_answer("ratio_2")[0])}} | [{{eval:repr(inta.run_answer("ratio_2")[1])}}, {{eval:repr(inta.run_answer("ratio_2")[2])}}] |
| third second ÷ first | {{eval:repr(inta.run_answer("ratio_3")[0])}} | [{{eval:repr(inta.run_answer("ratio_3")[1])}}, {{eval:repr(inta.run_answer("ratio_3")[2])}}] |
| fourth second ÷ first | {{eval:repr(inta.run_answer("ratio_4")[0])}} | [{{eval:repr(inta.run_answer("ratio_4")[1])}}, {{eval:repr(inta.run_answer("ratio_4")[2])}}] |

Each enclosure of a quotient holds the value of equation {{num:eq:quotients}}: {{eval:number(inta.planet_check()[2][0], 10)}}, {{eval:number(inta.planet_check()[2][1], 10)}} and {{eval:number(inta.planet_check()[2][2], 10)}}. The first-second distance of equation {{num:eq:fall-growing}}, ½ g₀ (1 + k) = {{eval:repr(inta.planet_check()[3])}} m, lies inside the first enclosure. The quotients exceed 3, 5 and 7 by the growing pull and by nothing else the enclosures can see. The enclosure of the distance at 1 s is {{eval:number(inta.run_answer("fall_1")[2] - inta.run_answer("fall_1")[1], 2)}} m wide, against 5 × 10⁻¹³ m for the enclosure of the recipe's arithmetic at the same moment: the rest is the error the method of stepping declares for itself, which Interlude B takes up. The run takes {{eval:inta.run_record()["seconds"]}} s. Where long multi-body runs require native speed without surrendering enclosures, `simulation/language/codegen/emit_targets.py` compiles the identical TwoSum/TwoProduct midpoint–radius rules into standalone zero-dependency ISO C99 (`-std=c99`), verified differentially against pure Python by `compare_python_vs_c` in `simulation/api/engineering.py`.
:::

For a stepped motion, then, the arithmetic is the smaller part of the error, and the part that is known exactly. The larger part comes from replacing the motion by steps, and it depends on the law and on the method of stepping.

## Problems

::: problem spacing-at-g computational
Find the spacing of the binary64 numbers at 9.80665, at 100 and at 6 371 008.8, and the largest step that can be added to a height of 6 371 008.8 m and be lost entirely.
::: shows
2⁻⁴⁹, 2⁻⁴⁶ and 2⁻³⁰ (6 371 008.8 lies between 2²² and 2²³); a step of at most half the last, 2⁻³¹ m = 4.7 × 10⁻¹⁰ m, is lost (a step of exactly half is lost only when the tie goes to the even neighbour, which is the starting number when its last digit is 0).
:::

::: problem toy-product computational
Multiply 1.625 by 1.375 in the format of four binary digits of {{ref:ex:toy-sum}}. Find the rounded product and its error, and show that the error is a number of the format.
::: shows
1.101₂ × 1.011₂ = 10.001111₂ = 2.234375; kept to four digits, 10.01₂ = 2.25; the error 2.234375 − 2.25 = −2⁻⁶, one digit.
:::

::: problem odd-numbers-uniform derivation
Show that the recipe of {{ref:ch:5}}, run in exact arithmetic with a uniform gain g dt per beat, gives ½ g (n dt)² after n beats, and that the distances in successive equal blocks of beats stand as 1 : 3 : 5 : 7.
::: shows
By induction: the speed after n beats is n g dt, the gain in the n-th beat is ½ ((n − 1) + n) g dt², and the sum of the first n gains is ½ n² g dt². The distance in the m-th block of N beats is ½ g (N dt)² (m² − (m − 1)²) = ½ g (N dt)² (2m − 1).
:::

::: problem directed-product derivation
Show that if p = fl(ab) and e = ab − p exactly, then ∇(ab) = p when e ≥ 0 and the binary64 number below p when e < 0. Use it to enclose the product of the stored 9.80665 and the stored 0.1, given that TwoProduct returns e = −1.2175538355307939 × 10⁻¹⁷.
::: shows
The argument of equation {{num:eq:directed}} with p for s; e < 0, so Δ(ab) = p = 0.980665 and ∇(ab) is the number below it, and the enclosure is one spacing, 1.11 × 10⁻¹⁶, wide.
:::

::: problem pull-from-higher estimate
Repeat the estimate of equation {{num:eq:fall-growing}} for a ball let go from 1000 m. By how much does the third second's distance divided by the first exceed 5, and how many seconds of fall would make the departure from Galileo's rule reach one part in a thousand?
::: shows
k = g₀/(6 r₀) with r₀ = R + 1000 m, nearly the same, 2.57 × 10⁻⁷ s⁻², so the excess is 60k = 1.5 × 10⁻⁵; the extra term grows as about 4n³k for the n-th second over 2n − 1, so 2n²k ≈ 10⁻³ near n = 44 s, by which time the ball would have fallen about 9.5 km, beyond 1000 m: the rule holds to better than a part in a thousand for any fall from that height.
:::

## Further reading

- David Goldberg, "What Every Computer Scientist Should Know About Floating-Point Arithmetic", *ACM Computing Surveys* 23 (1991): still the clearest account of rounding to nearest and its consequences, with proofs.
- William Kahan, *Lecture Notes on the Status of IEEE Standard 754 for Binary Floating-Point Arithmetic* (1997): why the standard chose what it chose.
- T. J. Dekker, "A Floating-Point Technique for Extending the Available Precision", *Numerische Mathematik* 18 (1971): short and complete.
- Takeshi Ogita, Siegfried M. Rump and Shin'ichi Oishi, "Accurate Sum and Dot Product", *SIAM Journal on Scientific Computing* 26 (2005): how far error-free transformations reach.
- Ramon E. Moore, R. Baker Kearfott and Michael J. Cloud, *Introduction to Interval Analysis* (2009): the modern textbook of enclosures.
