# The engine's arithmetic, proved

Every number in this book carries a {{define:range}}, value ± {{define:radius}}, and the claim made for it is strong: the exact value the number stands for lies inside. A claim that strong deserves a proof, and this appendix gives it, for the four operations the engine is built on. The proof is short. What makes it work is that a computer's rounding, which looks like noise, can be computed exactly.

## Numbers a computer can hold {#sec:binary64}

The engine computes in IEEE 754 {{define:binary64}},{{chronology:ieee754-1985}} the double of every modern processor: a sign, 53 binary digits and an exponent. Most decimals have no exact binary64 value. A tenth is 0.000110011001100… in binary, repeating without end, and the nearest double to it is 0.1000000000000000055511151231257827… When a computation's exact result x lies between two doubles, the processor returns the nearer, fl(x), and the relative error of that rounding is bounded:

fl(x) = x (1 + δ),  |δ| ≤ u = 2⁻⁵³.  {#eq:rounding}

The bound u, the {{define:unit roundoff}}, is half the spacing of doubles relative to their size.[^epsilon] A common misreading of {{ref:eq:rounding}} is that every result is wrong by about u. It is the most a single rounding can be wrong; many results are exact, and a long computation can be wrong by far more, as each rounding feeds the next.

The engine begins by admitting the first error. A decimal meant exactly enters through `decimal`, which holds the nearest double with a radius that covers the gap:

{{session}}
>>> from fractions import Fraction
>>> from mathematics.core.quantity import *
>>> tenth = decimal("0.1", SECOND)
>>> tenth
>>> float(abs(Fraction(tenth.value) - Fraction(1, 10)))
{{/session}}

The gap is 5.55 × 10⁻¹⁸ s, and the radius, half the spacing of doubles near 0.1, is 6.94 × 10⁻¹⁸ s: the range holds the tenth.

::: margin
The exact error of a sum was found by Ole Møller{{index:Møller, Ole}}{{chronology:moller1965}} in 1965 [@moller1965] and proved for every case by Donald Knuth{{index:Knuth, Donald E.}} in 1969. T. J. Dekker{{index:Dekker, T. J.}} gave the exact error of a product in 1971, from a splitting of each factor, and wrote that G. W. Veltkamp{{index:Veltkamp, G. W.}} had developed a similar technique in 1968 [@dekker1971, 225].
:::

## The rounding error of a sum, exactly {#sec:two-sum}

Here is the fact that makes the proof possible. When two doubles a and b are added, the rounding error of their sum is itself a double, and five more floating-point operations find it:

s = fl(a + b),  s + e = a + b exactly.  {#eq:two-sum}

This is Knuth's{{index:Knuth, Donald E.}} TwoSum{{index:TwoSum}}{{chronology:knuth1969}} [@knuth1997, §4.2.2].

::: proof Knuth's TwoSum theorem
Let a and b be finite IEEE 754 binary64 numbers (radix 2, p = 53 significand bits, round-to-nearest-even fl(·)), and assume no overflow occurs. Define the six floating-point operations

s = fl(a + b),  b′ = fl(s − a),  a′ = fl(s − b′),  δ_b = fl(b − b′),  δ_a = fl(a − a′),  e = fl(δ_a + δ_b).

We prove that s + e = a + b holds exactly as real numbers. By symmetry between a and b, assume without loss of generality that |a| ≥ |b|, and let ulp(x) denote the spacing of binary64 numbers adjacent to x.

Case 1: |s| ≥ |a| (same signs, or opposite signs without downward exponent shift). Because |b| ≤ |a| and |s| ≤ 2|a|, the real difference s − a is an integer multiple of ulp(a) whose magnitude satisfies |s − a| ≤ |b| + ½ ulp(s) ≤ |a| + ½ ulp(s); if |s| = 2|a| then s − a = a exactly, and otherwise s − a has exponent at most that of a with grid spacing at least ulp(a), hence at most 53 significant bits. Thus b′ = fl(s − a) = s − a without rounding. It follows immediately that s − b′ = a is exact, so a′ = a and δ_a = 0. Next consider b − b′ = b − (s − a) = (a + b) − s, which is the exact rounding error of s = fl(a + b) and therefore satisfies |b − b′| ≤ ½ ulp(s). Both b and b′ are integer multiples of ulp(b), and because |b| ≤ |a| ≤ |s|, the exact difference b − b′ is either b itself (when |b| < ½ ulp(a), so s = a and b′ = 0) or has at most 53 significant bits between the lowest bit of b and the highest bit of ½ ulp(s). Hence δ_b = fl(b − b′) = (a + b) − s exactly, and e = fl(0 + δ_b) = (a + b) − s, giving s + e = a + b.

Case 2: |s| < |a| (opposite signs with cancellation). If ½|a| ≤ |b| ≤ |a|, Sterbenz's lemma guarantees that the sum a + b is representable with no rounding error at all: s = a + b, so b′ = b, a′ = a, and δ_a = δ_b = e = 0. If instead |b| < ½|a|, then |s| ≥ ½|a|; since s and a share the same sign with ½|a| ≤ |s| ≤ |a|, Sterbenz's lemma applies to the subtraction s − a and guarantees b′ = fl(s − a) = s − a exactly. Then a′ = a, δ_a = 0, and δ_b = fl(b − (s − a)) = (a + b) − s exactly as in Case 1. In every case, s + e = a + b with zero residual.
:::

::: sim
The engine's version is `_two_sum` in `mathematics/core/quantity.py`, three lines:

{{code:quantity:_two_sum}}
:::

For a product, Dekker's{{index:Dekker, T. J.}} TwoProduct{{index:TwoProduct}}{{chronology:dekker1971}} splits each factor into two halves of at most 26 significant bits each, the lower with its own sign, whose products are exact, and recovers the error the same way, $p + e = a b$ exactly, for factors between $2⁻⁴⁵⁰$ and $2⁴⁵⁰$. Outside those bounds the split could overflow, and the engine falls back on half a unit in the last place, the bound of {{ref:eq:rounding}}.

## Ranges that carry their operands' doubt {#sec:radius-rules}

Now let each operand be a range: a holds the double $v_a$ and the radius $r_a$, and stands for some exact value between $v_a − r_a$ and $v_a + r_a$; b likewise. Write the exact values as $v_a + α$ and $v_b + β$, with $|α| ≤ r_a$ and $|β| ≤ r_b$. For the product,

(v_a + α)(v_b + β) − v_a v_b = v_a β + v_b α + α β,  {#eq:product-spread}

and each term is bounded by its factors' sizes.{{index:range!product of}} The engine holds $p = fl(v_a v_b)$, which differs from $v_a v_b$ by the exact error e of TwoProduct, so every exact product the operands allow lies within

r_{ab} = |e| + |v_a| r_b + |v_b| r_a + r_a r_b  {#eq:product-radius}

of p. The same argument, run on the other operations, gives the rest:

r_{a±b} = |e| + r_a + r_b,  {#eq:sum-radius}

r_{a/b} = |e| + (|v_b| r_a + |v_a| r_b) / (|v_b| (|v_b| − r_b)),  {#eq:quotient-radius}

r_{√a} = |e| + r_a / √v_a.  {#eq:root-radius}

The quotient's rule{{index:range!quotient of}} needs $|v_b| > r_b$, and the root's a range above zero. Where a divisor's range holds zero the quotient could be any number at all, and the engine refuses it with an `IndeterminateError`. A refusal is a result: it says the operands do not determine the answer.

::: example product The radius of a speed gained
A body falls from rest at 9.8 m/s² for 2 s. Its speed is the product of the two, and {{ref:eq:product-radius}} gives the product's radius from the operands' radii and the product's own rounding.

The decimal 9.8 has no exact double, so it enters with $r_a$ = 8.9 × 10⁻¹⁶ m/s², half the spacing of doubles near 9.8; the 2 s is exact, $r_b = 0$. Doubling a double only moves its exponent, so the product is exact, $e = 0$. Then $r = |v_b| r_a$ = 2 s × 8.9 × 10⁻¹⁶ m/s² = 1.8 × 10⁻¹⁵ m/s, and the engine agrees:

{{session}}
>>> decimal("9.8", METRE_PER_SECOND_SQUARED) * decimal("2", SECOND)
{{/session}}

The whole doubt in the answer comes from the decimal 9.8 that went in; the multiplication added none. Had the time been 3 s, the product would have been rounded, and e would have joined the radius.
:::

## Rounding the radius up {#sec:rounding-up}

One gap remains. The radius formulas {{ref:eq:product-radius}} to {{ref:eq:root-radius}} are themselves computed in binary64, and each of their operations rounds to nearest, so a radius computed is not the radius meant. It may come out a little small, and a range a little small could miss the exact value it claims to hold.

The engine closes the gap by rounding every radius up. A formula of at most seven operations on nonnegative terms, each operation's result multiplied by a factor of at least 1 − u, comes out at least $(1 − u)⁷$ times its exact value, and the exact value is at most $(1 − u)⁻⁷ < 1 + 8u = 1 + 2⁻⁵⁰$ times the computed one. So the engine multiplies each computed radius $r₀$ by $1 + 2⁻⁵⁰$ and takes the next double above the result, which covers the multiplication's own rounding:

r = next(r₀ (1 + 2⁻⁵⁰) + 2⁻¹⁰⁷²).  {#eq:round-up}

The term $2⁻¹⁰⁷²$ covers terms so small that binary64 holds them with fewer than 53 digits, where the relative bound of {{ref:eq:rounding}} gives way to an absolute one. A radius of zero stays zero: a formula gives zero only when every term is zero, and then nothing was lost.

## How tight the ranges are {#sec:tightness}

A range that always holds the exact value could still be useless, if it were wide. {{ref:fig:tenths}} tests the engine's on the simplest long computation there is, a tenth of a second added to itself ten thousand times, the clock of a run with steps of 0.1 s.

::: figure tenths
{{svg:appa.tenths_summed}}
A tenth of a second added to itself, up to 10 000 times, by the engine. Left: the radius the engine gives the sum (blue) and the true error of the double it holds (pink), worked in exact fractions; both grow as n², the size of each rounding growing with the sum. Right: the true error over the radius, at most 0.914, below the 1 that would put the exact sum at the range's edge: every range holds the exact sum, and none is loose by more than a few times.
:::

The radius after 10 000 additions is 1.8 × 10⁻¹⁰ s, and the double held is 1.6 × 10⁻¹⁰ s from 1000 s. A bound that holds the truth and lies within a factor of a few of it is what the book's verdicts need: when two ranges fail to overlap, the disagreement is real. A clock that adds its tick to itself this way, with a tick that has no exact binary form, ran slow by a third of a second in a hundred hours in the Patriot battery at Dhahran,{{experiment:gao1992-clock}}{{chronology:gao1992-patriot}} the case {{ref:ch:IA}} opens with.

::: figure calculator
{{applet:appa.calculator}}
The engine's arithmetic in your browser, on its port to JavaScript, which gives the engine's own bits. Enter two numbers with their units, as decimals meant exactly or as measurements good to half their last digit, and combine them. The result carries the radius of {{ref:eq:sum-radius}} to {{ref:eq:root-radius}}, rounded up by {{ref:eq:round-up}}; a sum of a length and a time, or a quotient by a range that holds zero, is refused.
:::

## Compiling outward-rounded intervals to ISO C99 {#sec:c99-intervals}

Pure-Python execution guarantees zero third-party dependencies and complete auditability, yet long multi-body trajectories and high-resolution PDE stencils benefit dramatically from native machine speed. Rather than embedding opaque C extensions inside the core solver—which would violate portability and complicate proofs—the compiler translates straight-line interval expressions and PDE stencils from lowered `.scene` forms into standalone, zero-dependency ISO C99 (`-std=c99`) source files.

Each elementary operation in the emitted C99 code preserves the exact midpoint–radius enclosure rules {{ref:eq:sum-radius}} through {{ref:eq:round-up}}:
1. TwoSum and Dekker's TwoProduct (or hardware IEEE-754 fused multiply–add `fma`) capture exact rounding remainders without switching processor rounding modes mid-loop, avoiding pipeline flushes while guaranteeing portability across x86-64 and ARM64.
2. Every emitted radius passes through the same multiplicative inflation factor `1.0 + 0x1p-50` and `nextafter(..., INFINITY)` (or explicit `FE_UPWARD` guard) as {{ref:eq:round-up}}, ensuring that the compiled C99 enclosure is mathematically valid even under optimizing compilers (`-O2 -fno-fast-math`).
3. Differential verification (`compare_python_vs_c` in `simulation/api/engineering.py`) executes both the pure-Python reference solver and the compiled C99 binary on identical initial conditions, asserting that every reported scalar observable and energy invariant agrees within binary64 roundoff (and that every C99 interval encloses the reference midpoint).

::: sim
Straight-line interval emitters for ODE/action worlds live in `simulation/language/codegen/emit_targets.py`, standalone 2D PDE ISO C99 emission lives in `simulation/language/codegen/pde_c_emitter.py`, and native compilation plus differential Python-vs-C verification live in `simulation/api/engineering.py` (`compile_to_binary`, `compare_python_vs_c`, `run_pde_c99_snapshots`).
:::

Every number computed anywhere in this book inherits those four guarantees: outward rounding encloses the true result, unit mismatches refuse before arithmetic runs, zero-crossing denominators stop division explicitly, and identical inputs reproduce identical bits across platforms.

## Problems

::: problem equality conceptual
The engine raises an error when two quantities are compared with ==. Explain why equality of the doubles held says nothing about the exact values, using three tenths of a second and the decimal 0.3 s as the example, and say what the engine's `agrees` asks in its place.
::: shows
That 0.1 + 0.1 + 0.1 and 0.3 are different doubles whose ranges both hold 3/10, so == would answer "no" for two numbers that stand for the same value; and that `agrees` asks whether the two ranges overlap, the only question the ranges can answer with certainty.
:::

::: problem quotient-rule derivation
Derive the quotient's radius {{ref:eq:quotient-radius}} from the ranges of a and b, in the way {{ref:eq:product-spread}} gives the product's. Show where the condition $|v_b| > r_b$ enters.
::: shows
The difference $(v_a + α)/(v_b + β) − v_a/v_b$ written over the common denominator as $(v_b α − v_a β)/(v_b (v_b + β))$; the bound $|v_b + β| ≥ |v_b| − r_b$, which is positive only when $|v_b| > r_b$; and the rounding of the quotient itself added as $|e|$.
:::

::: problem tenths-estimate estimate
Before reading {{ref:fig:tenths}}, estimate the radius of a sum of n tenths. Each addition can lose at most half the spacing of doubles near the running sum, $u S$ for a sum S. How does the estimate grow with n, and what does it give at n = 10 000?
::: shows
A sum of the bounds $u k/10$ for k up to n, about $u n²/20$, which grows as n²; at n = 10 000 it is 5.6 × 10⁻¹⁰ s, three times the engine's radius, since many additions lose less than the bound and TwoSum counts what each one loses.
:::

::: problem clock computational
Run [Car accelerating from rest](preset:CAR_FROM_REST) to 10 s with `python tools/run_preset.py CAR_FROM_REST --at 10`: after 10 000 steps of 1 ms the scene's clock reads 10 ± 1.3 × 10⁻¹⁵ s. In Python, add `decimal("0.001", SECOND)` to itself 10 000 times and compare the sum's radius with the clock's. The scene keeps its clock as the number of steps times the step, n × dt. Explain, from {{ref:eq:product-radius}} and {{ref:eq:sum-radius}}, why that clock is so much tighter than the running sum.
::: shows
The sum's radius from the session, 2.8 × 10⁻¹² s, about two thousand times the clock's; a check with `fractions.Fraction` that the sum's range holds 10 s exactly; and the reason: the product n × dt is one operation, its radius n times dt's own plus one rounding, growing as n, where the running sum adds a rounding at every step that grows with the sum, so its radius grows as n².
:::

## Further reading

- [@knuth1997, §4.2.2]: the exact error of a sum, with its proof.
- [@dekker1971]: the exact error of a product.
- [@moore1966interval]: arithmetic on ranges, the idea the engine's quantities follow.
- [@higham2002accuracy, chaps. 2 and 4]: rounding, its model {{ref:eq:rounding}}, and the error of sums.
- [@goldberg1991]: the floating-point number line, drawn for programmers.
- The engine's own account, with every assumption it makes, is in [Tier 0's notes](../notes/tier_notes/tier0.md); {{ref:ch:IA}} takes up these ideas in the course of the book.

[^epsilon]: Some authors call 2⁻⁵² the machine epsilon, the spacing of doubles at 1, and others give that name to 2⁻⁵³; the book's u is the second, the unit roundoff of Higham's account [@higham2002accuracy, §2.1].
