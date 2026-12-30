# Data and its uncertainty

In 1798 Henry Cavendish{{index:Cavendish, Henry}} reported the mean density of the Earth as 5.48 times that of water, the average of 29 determinations made with a torsion balance.[@cavendish1798, 469]{{experiment:cavendish1798-density}} The figure carries no statement of how far it might be wrong. Its 29 readings, which Stigler{{index:Stigler, Stephen M.}} reproduces, run from 4.88 to 5.85, and that spread says a great deal about the 5.48: how well it was measured, and therefore whether Newton's law, with today's constant of gravitation, agrees with it.[@stigler1977robust] The chapter on universal gravitation gave the answer, 1.6 standard uncertainties, and called the two in agreement. This appendix gives the rules behind that sentence.

Every number in this book is one of two kinds. A computed number carries a *range* whose radius the engine proves: the exact value lies inside, and the interlude on numbers in a machine and Appendix A give the proof. A measured number carries a *standard uncertainty*, a statement about a distribution of values, which no proof can turn into a bound. The rules for the second kind are those of the *Guide to the Expression of Uncertainty in Measurement*, the GUM (JCGM 100:2008), with its vocabulary in the *International Vocabulary of Metrology*, the VIM (JCGM 200:2012). The appendix gives those rules in brief, each traced to its clause; shows how the engine applies them under one assumption, A0.40; and works them on the data Parts I to IV use: Cavendish's{{index:Cavendish, Henry}} densities, Galileo's{{index:Galilei, Galileo}} folios 107v and 116v, and Newton's{{index:Newton, Isaac}} pendulum collisions. It proceeds in logical order and closes with the history.

## The measurand and the result {#sec:measurand}

A measurement begins with a statement of what is to be measured. The VIM calls it the {{define:measurand}}, the "quantity intended to be measured", and notes that specifying it requires knowledge of the kind of quantity and of the state of the body that carries it.[@jcgm2012vim, 2.3] Cavendish's{{index:Cavendish, Henry}} measurand is the mean density of the whole Earth, which he reached through the acceleration that a large lead ball gives a small one beside it; Galileo's{{index:Galilei, Galileo}} on folio 107v is the way the distance rolled grows with the time.

The GUM states the aim and its limit in two sentences: the objective of a measurement is to determine the value of the measurand, and the result is "only an approximation or estimate" of that value, complete "only when accompanied by a statement of the uncertainty" of the estimate.[@jcgm2008gum, 3.1.1, 3.1.2] The uncertainty itself it defines as a "parameter, associated with the result of a measurement, that characterizes the dispersion of the values that could reasonably be attributed to the measurand".[@jcgm2008gum, 2.2.3] The parameter may be a standard deviation, a multiple of one, or the half-width of an interval with a stated level of confidence.

The definition speaks of the values that could reasonably be attributed to the measurand, a spread of values. The VIM explains the choice. In the older "Error Approach" the aim was an estimate as close as possible to a single true value, with random and systematic errors treated apart and "only an upper limit of the absolute value of the total error" estimated; in the "Uncertainty Approach" of the GUM, the information from a measurement "only permits assignment of an interval of reasonable values to the measurand".[@jcgm2012vim, Introduction] The error of a result, its measured value less the true value, is unknowable, since the true value is.[@jcgm2012vim, 2.11, 2.16] An uncertainty is computed from what is known: the scatter of readings, a calibration, a bound a source states.

When the parameter is a standard deviation, it is the result's {{define:standard uncertainty}}, written u or, in this book, σ.[@jcgm2008gum, 2.3.1] The engine's `simulation.epistemic.data.Measurement` holds a measured value with its σ and its source, and every measured figure in the book enters through it (A0.40).

## Type A: the scatter of repeated readings {#sec:type-a}

The GUM sorts the ways of finding a standard uncertainty into two. A {{define:Type A evaluation}} is "by the statistical analysis of series of observations", and a {{define:Type B evaluation}} by any other means.[@jcgm2008gum, 2.3.2, 2.3.3] The two names describe how the number was found. The GUM's first source, Recommendation INC-1 (1980), warns that the older division into "random" and "systematic" uncertainties has "not always a simple correspondence" with them.[@jcgm2008gum, 0.7]

The simplest Type A evaluation is that of a mean of n independent readings q₁, …, q_n of one quantity. The best estimate is their mean,

q̄ = (1/n) Σ_{k=1}^{n} q_k,  {#eq:mean}

and the scatter of the readings about it is estimated by the experimental variance,

s²(q) = (1/(n − 1)) Σ_{k=1}^{n} (q_k − q̄)².  {#eq:variance}

The divisor n − 1 counts the *degrees of freedom*: the n deviations q_k − q̄ sum to zero, so only n − 1 of them are free, and with this divisor the expectation of s² is the variance σ² of the distribution the readings are drawn from.[@jcgm2008gum, 4.2.2, 4.2.6] The mean scatters less than one reading does. If the readings are independent with variance σ², the variance of their sum is n σ², and dividing the sum by n divides its variance by n², so the variance of the mean is σ²/n. Its estimate gives the standard uncertainty of the mean,

u(q̄) = s(q)/√n,  {#eq:mean-uncertainty}

which the GUM calls the experimental standard deviation of the mean.[@jcgm2008gum, 4.2.3]

::: example cavendish-type-a Cavendish's{{index:Cavendish, Henry}} 29 determinations
The task is a standard uncertainty for Cavendish's{{index:Cavendish, Henry}} mean density, which he did not state. His 29 readings are repeated observations of one measurand, so equations {{num:eq:mean}} to {{num:eq:mean-uncertainty}} apply, with the change of wire after the sixth reading as the one thing that could break their independence.

The 29 values, as printed, have the mean 5.448 and the standard deviation s = 0.221; with n = 29, equation {{num:eq:mean-uncertainty}} gives u = 0.221/√29 = 0.041, on 28 degrees of freedom. Cavendish{{index:Cavendish, Henry}} averaged the third reading, 4.88, as if it were 5.88, which raises the mean to his 5.48 (5.482 by the same arithmetic). The engine computes both in `tools/book_figures/ch07.py` and holds the first as a measurement:

{{session}}
>>> from book_figures.ch07 import cavendish_numbers
>>> printed, averaged, density, verdict = cavendish_numbers()
>>> verdict.measurement
{{/session}}

The result signifies that Cavendish's{{index:Cavendish, Henry}} balance, read 29 times, fixed the density to about 0.75 %: a figure his paper implies and does not print. The σ rests on the scatter of his own readings, the second basis `docs/guides/data.md` admits for a σ a source omits.
:::

## Type B: what a source states {#sec:type-b}

A Type B evaluation turns other information into a standard deviation: a stated σ, an interval with a level of confidence, a bound. The GUM gives a rule for each.[@jcgm2008gum, 4.3.3–4.3.7] Each assumes a distribution for the values the measurand could have, and the rule is that distribution's standard deviation.

A source that states its uncertainty as a multiple of σ is divided by the multiple: a mass standard "240 µg at the three standard deviation level" has u = 80 µg.[@jcgm2008gum, 4.3.3] A source that states an interval with a level of confidence of 90, 95 or 99 percent is read as a normal distribution and divided by 1.64, 1.96 or 2.58.[@jcgm2008gum, 4.3.4] An interval that holds the value with probability one half is the oldest case, the *probable error* of nineteenth-century astronomy, PE.{{define:probable error}} For a normal distribution with mean µ and standard deviation σ, a half of the probability lies within µ ± z σ where Φ(z) = 3/4, Φ being the normal distribution function. That z is the distribution's upper quartile, 0.6745, so

σ = PE / 0.6745 = 1.4826 PE.  {#eq:probable-error}

The GUM's own rule is u = 1.48 a for an interval of half-width a with a level of confidence of 50 percent.[@jcgm2008gum, 4.3.5]

::: sim
The engine holds the quartile as `QUARTILE`, 0.6744897501960817, with a radius that covers its rounding, and `measured(..., kind="probable")` makes the conversion (A0.40).
:::

A source that states only bounds, a value "within ± a", carries no information on where within them the value lies. The GUM reads it as a *rectangular* distribution, of density 1/(2a) between the bounds and zero outside.[@jcgm2008gum, 4.3.7] Its variance is

u² = (1/(2a)) ∫_{−a}^{a} x² dx = a²/3,  so  u = a/√3.  {#eq:rectangular}

The engine's `kind="maximum"` divides by √3. The GUM's example is a handbook's coefficient of thermal expansion of copper, 16.52 × 10⁻⁶ °C⁻¹, whose error "should not exceed 0.40 × 10⁻⁶ °C⁻¹"; equation {{num:eq:rectangular}} gives u = 0.23 × 10⁻⁶ °C⁻¹.[@jcgm2008gum, 4.3.7] Both conversions, worked by the engine on the GUM's examples (the machinist's length of 10.11 mm with a probable error of 0.04 mm, from 4.3.5; the dimension of the coefficient is left out, as `measured` takes the figures as they are printed):

{{session}}
>>> from mathematics.core.quantity import DIMENSIONLESS, METRE
>>> from simulation.epistemic.data import Source, measured
>>> gum = Source("JCGM 100:2008", where="4.3.5 and 4.3.7, the examples")
>>> measured("a machined length", "0.01011", "0.00004", METRE, gum, kind="probable").sigma
>>> measured("copper's expansion, per degree", "16.52e-6", "0.40e-6", DIMENSIONLESS, gum, kind="maximum").sigma
{{/session}}

A figure printed with no uncertainty at all is the hard case. The digits a source prints are a habit of writing, and the GUM gives no rule that reads a σ from them. `docs/guides/data.md` sets an order: the source's own statement of its precision elsewhere in the text; the scatter of repeated readings; the scatter of a table about a model. Without any of these the engine holds the figure with its σ unknown, as `stated(...)`, and every comparison with it is undecided (A0.40). Newton's{{index:Newton, Isaac!collision experiments}} ratios of restitution, "about 5 to 9" for wool and "about 15 to 16" for glass, are held so.[@newton1729, Axioms, Scholium]{{experiment:newton1687-collisions}}

## Least squares, and a σ from a table's scatter {#sec:least-squares}

A table of readings at different settings, Galileo's{{index:Galilei, Galileo}} distances at eight times, holds one reading at each setting, and equation {{num:eq:variance}} needs repeated readings of one quantity. Such a table is evaluated by Type A through a model fitted to it by the {{define:method of least squares}}.[@jcgm2008gum, 4.2.5] Legendre{{index:Legendre, Adrien-Marie}} named the method in 1805: of all the principles for distributing the errors among more equations than unknowns, "there is none more general, more exact, and more easy of application" than "rendering the sum of squares of the errors a minimum", which establishes "a sort of equilibrium" among them.[@legendre1805nouvelles, 72–75]{{chronology:legendre1805-least-squares}}

Folio 107v's distances d_k at times n_k are tested against the power law d = c nᵇ, which is a straight line in logarithms, v = ln c + b u, with u_k = ln n_k and v_k = ln d_k. The sum of the squared residuals, Σ (v_k − ln c − b u_k)², is least where its derivatives in ln c and in b vanish. The first condition puts the line through the point of means (ū, v̄); the second then gives the slope,

b = S_{uv} / S_{uu},  S_{uu} = Σ (u_k − ū)²,  S_{uv} = Σ (u_k − ū)(v_k − v̄).  {#eq:slope}

The slope is a weighted sum of the v_k, with weights (u_k − ū)/S_{uu}, so if each v_k scatters independently with variance σ², the variance of b is σ² Σ (u_k − ū)²/S_{uu}² = σ²/S_{uu}. The table states no σ, and the residuals r_k about the fitted line give its estimate on n − 2 degrees of freedom, since the line used two parameters:[@jcgm2008gum, G.3.3]

u(b) = √( Σ r_k² / ((n − 2) S_{uu}) ).  {#eq:slope-uncertainty}

This is `simulation.datasets.galileo.power_law`. A σ found from the scatter about a model measures how well the readings follow that model, and so it cannot test the model it was fitted to: the circularity `docs/guides/data.md` names in its third rule. The power law with a free b is a different model from the law of squares, b = 2, and from a uniform speed, b = 1, so its σ can test both.

::: example folio-107v The power of the time on folio 107v
The task is to fit b to Galileo's{{index:Galilei, Galileo}} eight distances, 32 (or 33), 130, 298, 526, 824, 1192, 1620 and 2104 punti at the times 1 to 8, and to find its standard uncertainty.[@galileo-ms72, fol. 107v, C01]

The logarithms of the times give S_{uu} = 3.4633. With the first distance read as 32, equation {{num:eq:slope}} gives b = 2.01414; the residuals in logarithms run from −0.0087 to +0.0124, and their sum of squares over 6 degrees of freedom gives a scatter of 0.0068, 0.68 % of each distance. Equation {{num:eq:slope-uncertainty}} then gives u(b) = 0.0068/√3.4633 = 0.0036. Read as 33, as Drake{{index:Drake, Stillman}} reads it, the same steps give b = 2.0024 ± 0.0034.[@drake1978galileo, 86–91]

The result signifies that a single punto in the shortest distance moves b by three times its own σ. {{ref:ch:5}} draws the consequence for the verdict on the law of squares, and {{ref:sec:verdicts}} gives the verdicts.
:::

## The law of propagation {#sec:propagation}

Most results are computed from several measured inputs. The GUM writes the computation as a measurement model, y = f(x₁, …, x_N), and gives the result's {{define:combined standard uncertainty}} for independent inputs as[@jcgm2008gum, 5.1.2]

u_c²(y) = Σ_{i=1}^{N} (∂f/∂x_i)² u²(x_i).  {#eq:propagation}

The derivation is a first-order Taylor expansion. A small change δx_i in each input changes the result by δy = Σ (∂f/∂x_i) δx_i, to first order. If the δx_i are independent, with means zero and variances u²(x_i), the variance of a sum of independent terms is the sum of their variances, and the variance of c δx is c² times that of δx, which gives equation {{num:eq:propagation}}. The GUM calls it the {{define:law of propagation of uncertainty}}, and the partial derivatives *sensitivity coefficients*.[@jcgm2008gum, 5.1.2, 5.1.3] Correlated inputs add covariance terms; a model whose curvature matters over the inputs' spread adds second-order terms, which the GUM gives for normal inputs.

For a product or a quotient of powers, y = x₁^{p₁} x₂^{p₂} ⋯, each sensitivity coefficient is p_i y/x_i, and equation {{num:eq:propagation}} becomes a sum of relative variances:

(u_c(y)/y)² = Σ p_i² (u(x_i)/x_i)².  {#eq:relative}

::: example cavendish-g Cavendish's{{index:Cavendish, Henry}} G
The task is the constant of gravitation implied by Cavendish's{{index:Cavendish, Henry}} density, with its standard uncertainty. The chapter on universal gravitation writes the Earth's surface pull as g = G (4/3) π R³ ρ/R²; with today's measured G M of the Earth in place of g R², the density gives G = 3 G M / (4π R³ ρ). Equation {{num:eq:relative}} applies, with the powers 1 for G M, −3 for R and −1 for ρ.

The relative uncertainty of the IERS's G M is 8 × 10⁵ / 3.986 × 10¹⁴ = 2 × 10⁻⁹, and the engine takes the Earth's mean radius, 6 371 008.8 m, as exact, so the whole uncertainty comes from ρ: u(ρ)/ρ = 0.041/5.448 = 0.75 %. With ρ = 5.448 times the density of water, G = 6.754 × 10⁻¹¹ m³ kg⁻¹ s⁻², and u_c(G) = 0.0075 × 6.754 × 10⁻¹¹ = 0.051 × 10⁻¹¹ m³ kg⁻¹ s⁻². CODATA's 2018 value is 6.674 30(15) × 10⁻¹¹ m³ kg⁻¹ s⁻².[@tiesinga2021codata] The difference of two independent results has the variance of the sum of their variances, VIM's criterion for compatibility,[@jcgm2012vim, 2.47] so the two lie (6.754 − 6.674) / √(0.051² + 0.00015²) = 1.6 standard uncertainties apart.

The result signifies that Cavendish's{{index:Cavendish, Henry}} experiment, read as a measurement of G, gives 6.75 ± 0.05 × 10⁻¹¹ m³ kg⁻¹ s⁻², 1.2 % above today's value and in agreement with it, at the 1.6σ of the chapter on universal gravitation. Cavendish wrote no G; the figure is the book's, worked from his readings.
:::

Equation {{num:eq:propagation}} and the engine's radius rules (Appendix A, equations {{num:eq:A/product-radius}} and {{num:eq:A/sum-radius}}) both carry the doubt in the inputs into a result, and they differ in kind. The radius of a product adds the inputs' contributions, |v_b| r_a + |v_a| r_b, because the worst case lets both errors take their extremes together. The law of propagation adds their squares, because independent errors seldom reach their extremes together, and the spread of their sum grows as the square root of the sum of squares. For two inputs of equal relative doubt the radius is √2 times the combined uncertainty scaled the same way; for many inputs the ratio grows as the square root of their number.

## The coverage factor and the 3σ range {#sec:coverage}

A standard uncertainty is a standard deviation; an interval that holds most of the values the measurand could have is a multiple of it. The GUM calls the multiple the {{define:coverage factor}} k and the interval's half-width the {{define:expanded uncertainty}},[@jcgm2008gum, 2.3.5, 2.3.6, 6.2.1]

U = k u_c(y),  Y = y ± U.  {#eq:expanded}

What fraction p of the values the interval holds depends on the distribution. For a normal distribution the fraction within k standard deviations of the mean is

p = erf(k/√2),  {#eq:coverage}

which gives 68.27 % for k = 1, 95.45 % for k = 2 and 99.73 % for k = 3, the GUM's Table G.1.[@jcgm2008gum, Table G.1] The GUM recommends k between 2 and 3, and for a distribution that is near normal with many effective degrees of freedom takes k = 3 to give "approximately 99 percent".[@jcgm2008gum, 6.3.1, 6.3.3] It also insists that the factor be stated, since multiplying by a constant "provides no new information".[@jcgm2008gum, 6.2.3]

::: sim
The engine's measured range is the expanded uncertainty with k = 3: `Measurement.range` widens the value by `SIGMAS` = 3 standard uncertainties either side (A0.40). It is the range a measured figure carries when it enters a scene, as the CODATA value of G does.
:::

{{ref:fig:coverage}} draws what an expanded uncertainty with k = 3 holds for the two distributions the Type B rules assume.

::: figure coverage
{{svg:appc.coverage}}
A normal distribution of standard deviation σ (blue) and a rectangular distribution of the same σ (pink, dashed), with the share of the normal within ±1σ, ±2σ and ±3σ shaded: 68.27 %, 95.45 % and 99.73 %, from equation {{num:eq:coverage}}. The rectangular distribution ends at ±√3σ, so every interval wider than ±1.732σ holds all of it, and ±1σ holds 57.7 %. The engine's measured range, ±3σ, holds 99.73 % of a normal distribution and all of a rectangular one.
:::

The fraction depends on the tails of the distribution, which a measurement knows least. The GUM states it plainly: a level of confidence near 1 is "rather uncertain", for want of knowledge of the distribution in its "extreme portions".[@jcgm2008gum, 6.2.3] A range at 3σ is a statement about probability that rests on an assumed distribution, and the next two sections keep it apart from a proven range for that reason.

## Agreement counted in standard uncertainties {#sec:verdicts}

To compare a theory with a measurement is to ask whether the measured value and the predicted one could belong to the same measurand. The VIM's name for the answer is *metrological compatibility*: two results are compatible when the absolute difference of their values is "smaller than some chosen multiple of the standard measurement uncertainty of that difference".[@jcgm2012vim, 2.47] The engine chooses two multiples. For a prediction P and a measured value m of standard uncertainty σ it counts the separation

z = |P − m| / σ,  {#eq:separation}

and, since a prediction is itself a range, takes the least z that the prediction's range allows. The verdict of `simulation.epistemic.data.compare` is that the two *agree* when the least z is at most 3, *disagree* when it exceeds 5, and stand *in tension* between (A0.40). The thresholds are those of {{ref:ch:P2}}: under a normal distribution a deviation beyond 3σ either way has a probability of 0.27 %, and one beyond 5σ in a given direction 2.9 × 10⁻⁷, the significance particle physics has long asked before it announces a discovery.[@lyons2013discovering] Each verdict is labelled statistical.

{{ref:fig:verdicts}} sets the book's measured data with a σ beside their predictions. Cavendish's density agrees with Newton's law at 1.6σ. The power of the time on folio 107v agrees with the law of squares at 0.7σ with its first distance read as 33, and stands in tension with it at 3.9σ read as 32; a uniform speed misses it by 278σ. The power of the height on folio 116v agrees with the semi-parabola, b = ½, at 1.0σ, and disagrees with a distance in proportion to the height at 33σ.

::: figure verdicts
{{svg:appc.verdicts_on_data}}
The verdicts of `simulation.epistemic.data.compare` on the measured data of Parts I to III that carry a standard uncertainty, each dot the least separation the prediction's range allows, on a logarithmic scale: green within 3σ (agrees), amber between 3σ and 5σ (in tension), pink beyond 5σ (disagrees). Cavendish's σ is Type A from his 29 readings; the folios' σ come from their scatter about a power law with a free power, which tests any one power.
:::

Two kinds of measured figure take no verdict in σ. A bound is an *upper limit*: Newton{{index:Newton, Isaac!collision experiments}} found the changes of motion in his pendulum collisions equal "without an error of 3 inches" in descents of at least 8 feet, which the engine reads as unequal by at most 1/32 of the motion; a prediction beside it is allowed when some value it allows lies at or below the bound, and excluded otherwise (A0.40).[@newton1729, Axioms, Scholium] The third law predicts zero inequality, and is allowed. A figure with its σ unknown, Newton's 5 to 9, gives the verdict "undecided", which the engine prints as such.

The rule is a convention, and its weak points are those of its inputs. A σ estimated too small turns agreement into tension; the VIM notes that an incompatible result means either that "its measurement uncertainty was assessed as being too small" or that the measurand changed.[@jcgm2012vim, 2.47] Folio 107v shows the first case in miniature: the verdict turns on one reading of one punto.

::: figure verdict-applet
{{applet:appc.verdict}}
The verdict of `simulation.epistemic.data.compare`, worked in your browser on the port of the engine's arithmetic. Choose a measurement from the book's data and a prediction, then move the prediction by whole and half standard uncertainties: the readout gives the separation at the values and the least separation the prediction's range allows, and the verdict changes at 3σ and at 5σ. Look at Cavendish's own 5.48 beside the mean of his readings as printed: 0.8σ apart.
:::

## A measured range and a proven range {#sec:two-kinds}

The engine's computed numbers and its measured numbers both carry an interval, and the two intervals make claims of different kinds. A computed range, the radius of Appendix A, is a theorem: every exact value the inputs allow lies inside, rounding included, with certainty. A measured range at 3σ is the expanded uncertainty of {{ref:eq:expanded}}: the values that could reasonably be attributed to the measurand lie inside with a probability near 99.73 %, if the distribution assumed is right. The first is checked by `agrees`, whose answer is certain because two proven ranges that do not overlap cannot both hold the same value. The second is checked by `compare`, whose answer is a statement about probability, and is labelled so.

The engine keeps them apart in three places. A measurement proves no range, so a measured figure that enters a scene enters as its 3σ range and the scene's results inherit a range that is proven to hold every value the 3σ range allows, and no more than that. A comparison of a prediction with a measurement takes the prediction's proven range whole, and asks about the least separation within it; the measurement's σ alone sets the scale. And a verdict is never printed without its label, statistical.

{{ref:fig:two-ranges}} draws both for one quantity. The density of the Earth that Newton's law gives from CODATA's G and the IERS's G M is 5.5134 with a proven radius of 0.0004, set by the uncertainties of G and G M at 3σ and carried through the engine's arithmetic; Cavendish's measured range is 5.448 ± 0.123. The first is a hard interval, the second the central 99.73 % of a normal curve.

::: figure two-ranges
{{svg:appc.two_ranges}}
Cavendish's mean density as a measured range (blue): the normal distribution of his mean, σ = 0.041, its ±1σ marked, and the range at k = 3, 5.448 ± 0.123, shaded. The pink line is the density the engine computes from Newton's law with CODATA's G and the IERS's G M, 5.5134, whose proven radius of 0.0004 is narrower than the line. The proven range lies 1.6σ from the measured value: agreement, a statistical verdict.
:::

The difference matters most where it is easiest to forget. A theory's prediction computed with a measured constant inherits that constant's range at 3σ, which the engine then treats as proven. The proof holds for the arithmetic: every value the 3σ range allows gives a result inside the result's range. It does not make the constant's range certain, and the engine states that the range is not certain, by citing A0.40 wherever a measured constant enters, as Tier 5's units of gravitation do (A5.2).

## A short history {#sec:history}

The method behind {{ref:sec:least-squares}} was published by Adrien-Marie Legendre{{index:Legendre, Adrien-Marie}} in 1805, as an appendix to his *Nouvelles méthodes pour la détermination des orbites des comètes*, and named there.[@legendre1805nouvelles, 72–75] Carl Friedrich Gauss{{index:Gauss, Carl Friedrich}} gave it a foundation in probability in 1809, in the *Theoria motus*. He took as an axiom that the arithmetic mean of several observations "made under the same circumstances and with equal care" is the most probable value, deduced from it the law of errors now called normal, and called its constant h "the measure of precision of the observations"; in modern notation the law is φ(Δ) = (h/√π) e^{−h²Δ²} with h = 1/(σ√2).[@gauss1857theory, art. 177, 257–259]{{chronology:gauss1809-theoria}} He wrote that his principle, "which we have made use of since the year 1795, has lately been published by Legendre", dating Legendre's work 1806.[@gauss1857theory, art. 186, 270] The probable error, the measure in which the nineteenth century's sources state their precision, is dated to Friedrich Wilhelm Bessel{{index:Bessel, Friedrich Wilhelm}} in 1815 by a chronology that cites Stigler's{{index:Stigler, Stephen M.}} history of statistics; Bessel's paper and Stigler's page are unread here.[@verduin-stathist]{{chronology:bessel1815-probable-error}}

Raymond Birge{{index:Birge, Raymond T.}} carried the method to the constants of physics. His "Probable Values of the General Physical Constants" opened the first volume of the *Reviews of Modern Physics* in 1929,[@birge1929probable] and his paper of 1932 on the calculation of errors by least squares gave its name to the *Birge ratio*, R_B = √(χ²/ν), which compares the scatter of several results with the scatter their stated uncertainties lead one to expect.[@birge1932calculation; @bodnar2021bayesian, 3]{{chronology:birge1932-errors}} CODATA's adjustments of the constants report it beside χ²: the 2010 adjustment's 160 data gave R_B = 0.88 on 77 degrees of freedom.[@mohr2012codata, §I.B]

The rules this appendix follows date from 1977, when the International Committee for Weights and Measures (CIPM), "recognizing the lack of international consensus on the expression of uncertainty in measurement", asked the BIPM to address the problem. The BIPM sent a questionnaire to 32 national laboratories, of which 21 replied by early 1979, and convened a working group of experts from 11 of them in October 1980. Its Recommendation INC-1 (1980) set out the method in five paragraphs: components of Type A and Type B, both characterized by variances, combined by "the usual method for the combination of variances", expressed as standard deviations, and any multiplying factor "always" stated.[@jcgm2008gum, Foreword, 0.7, A.1]{{chronology:inc1-1980}} The CIPM approved it in 1981 and reaffirmed it in 1986. The detailed guide was referred to the International Organization for Standardization, and its working group produced the GUM, published in 1993 and corrected and reprinted in 1995;[@jcgm2012vim, Introduction]{{chronology:gum1993}} JCGM 100:2008 is that text with corrections to ten subclauses.[@jcgm2008gum, Foreword] The VIM of 2008, reissued with minor corrections as JCGM 200:2012, gives the vocabulary this appendix uses.

## Global uncertainty quantification: Sobol sequences and ANOVA sensitivity {#sec:sobol-uq}

The first-order propagation rule of {{ref:sec:propagation}} works cleanly when input uncertainties are small and the physical model f(X₁, …, X_d) is smooth and nearly linear across the input box. When parameters vary over wide engineering tolerances, cross nonlinear thresholds (such as a bifurcation, resonance, or shock), or interact multiplicatively, local partial derivatives ∂f/∂X_i at the nominal point miss both curvature and cross-coupling.

*Global Uncertainty Quantification (UQ)* treats the uncertain parameters X = (X₁, …, X_d) as independent random variables drawn across their joint probability domain and propagates the full nonlinear model Y = f(X). Rather than drawing pseudo-random Monte Carlo samples—whose quadrature error shrinks slowly as O(N^{−1/2})—*Quasi-Monte Carlo (QMC)* samples low-discrepancy *Sobol sequences* in [0, 1]^d (mapped to Gaussian or uniform parameter distributions via the inverse CDF), filling high-dimensional parameter space evenly so integration error shrinks near O((ln N)^d / N).

To identify *which* uncertain input parameter drives the variance of an output observable Y = f(X), Sobol (1993) proved that any square-integrable function on [0, 1]^d admits a unique orthogonal *Hoeffding–Sobol ANOVA decomposition*

f(X) = f₀ + ∑_{i=1}^d f_i(X_i) + ∑_{1 ≤ i < j ≤ d} f_{ij}(X_i, X_j) + … + f_{1…d}(X₁, …, X_d),  {#eq:anova-decomp}

where f₀ = E[Y] and every higher-order term has zero mean over each of its arguments: ∫₀¹ f_{i₁…i_s} dX_{i_k} = 0. Because distinct terms are mutually orthogonal in L², squaring and integrating decomposes the total output variance cleanly into non-negative partial variances:

Var(Y) = ∑_{i=1}^d V_i + ∑_{1 ≤ i < j ≤ d} V_{ij} + … + V_{1…d},

where V_i = Var(E[Y | X_i]) is the variance over X_i of the conditional expectation averaged over all other inputs X_{−i}. Dividing by total variance Var(Y) defines two complementary global sensitivity metrics for every input parameter X_i:
- *First-order (main-effect) Sobol index:* S_i = V_i / Var(Y), measuring the fraction of output variance explained by X_i acting alone.
- *Total-effect Sobol index:* S_{Ti} = 1 − Var(E[Y | X_{−i}]) / Var(Y), measuring the total variance contribution of X_i together with *all* of its nonlinear interactions with other inputs.

Always 0 ≤ S_i ≤ S_{Ti} ≤ 1, with ∑_i S_i ≤ 1 (equality holds if and only if the model is strictly additive with zero cross-interactions). The difference S_{Ti} − S_i quantifies interaction strength directly, while any parameter with S_{Ti} ≪ 1 can safely be fixed at its nominal value without affecting the predictive error budget.

::: sim
Pure-Python Quasi-Monte Carlo Sobol sampling, percentile credible intervals (5th/50th/95th), and Saltelli first-order and total-effect Sobol indices live in `simulation/api/engineering.py` (`uq_scene`, `sensitivity_analysis`) alongside low-discrepancy generators in `mathematics/spectral/montecarlo.py`.
:::

## Conclusion {-}

A measured number carries a standard uncertainty, a standard deviation of the values that could reasonably be attributed to the measurand, found by Type A from the scatter of readings or by Type B from what a source states. The law of propagation carries it through a computation to first order, and the coverage factor k = 3 turns it into the engine's measured range, which holds 99.73 % of a normal distribution. A comparison of a prediction with a measurement counts their separation in standard uncertainties, agreement within 3 and disagreement beyond 5, and is labelled statistical. On the book's data the rules give Cavendish's{{index:Cavendish, Henry}} density a σ of 0.041 and agreement with Newton's law at 1.6σ, and give folio 107v a verdict on the law of squares that turns on one punto. A computed range is a proven bound and a measured range a statement about probability; the engine keeps the two apart wherever a measured constant enters a computation.

## Problems

::: problem n-minus-one derivation
Show that the expectation of Σ (q_k − q̄)² for n independent readings of variance σ² is (n − 1) σ², and so that equation {{num:eq:variance}} estimates σ² without bias.
::: shows
The identity Σ (q_k − q̄)² = Σ (q_k − µ)² − n (q̄ − µ)²; the expectations n σ² and n (σ²/n); their difference (n − 1) σ².
:::

::: problem quartile derivation
A probable error is the half-width of the interval that holds half of a normal distribution. Find the factor in equation {{num:eq:probable-error}} from a table of the normal distribution function, and show that the GUM's rule u = 1.48 a for a 50 % interval is the same rule.
::: shows
Φ(z) = 0.75 at z = 0.6745; 1/0.6745 = 1.4826; the GUM's 1.48 as that factor to three figures.
:::

::: problem triangular derivation
A source states that a value lies within ± a and is more likely near the middle than near the ends. Find the standard uncertainty if its distribution is triangular, of density (a − |x|)/a² on [−a, a], and compare it with the rectangular reading of equation {{num:eq:rectangular}}.
::: shows
The variance 2 ∫₀^a x² (a − x)/a² dx = a²/6, so u = a/√6 = 0.41 a, against a/√3 = 0.58 a; the GUM's equation (9b).
:::

::: problem radius-versus-propagation conceptual
A speed is computed as a distance over a time, each measured with a relative standard uncertainty of 1 %. Give the relative combined standard uncertainty of the speed by equation {{num:eq:relative}}, and the relative radius the engine's quotient rule gives the speed when each input enters as its 3σ range. Explain why the second is larger than three times the first, and what each figure claims.
::: shows
u_c/v = √2 % = 1.41 %, so 3u_c/v = 4.2 %; the radius about 6.2 %, the sum of the two 3 % radii divided by 1 − 0.03; the radius is a proven bound for every pair of inputs in the 3σ ranges, both at their extremes at once, while 3u_c is a statistical interval for independent errors.
:::

::: problem cavendish-wire computational
Cavendish changed the wire of his balance after the sixth reading. Split the 29 values of `CAVENDISH_VALUES` in `tools/book_figures/ch07.py` into the first 6 and the last 23, find each group's mean and its Type A standard uncertainty, and compare the two means with each other by equation {{num:eq:separation}}, the σ of their difference from both. Does the change of wire show in the data?
::: shows
The two means with their uncertainties from equation {{num:eq:mean-uncertainty}}; the σ of the difference as the root of the sum of squares; the separation in σ with the verdict by the engine's thresholds, and the remark that six readings give a σ itself uncertain, on 5 degrees of freedom.
:::

::: problem folio-116v-fit computational
Fit d = c hᵇ to folio 116v's five distances, 800, 1172, 1328, 1340 and 1500 punti at heights 300, 600, 800, 828 and 1000 punti, by equations {{num:eq:slope}} and {{num:eq:slope-uncertainty}}, and give the verdicts on b = ½ and b = 1 with `simulation.epistemic.data.compare`.
::: shows
b = 0.515 ± 0.015 on 3 degrees of freedom; 1.0σ from ½, agreement; 33σ from 1, disagreement; the same numbers as `GALILEO["Folio 116v, the power of the height"]`.
:::

## Further reading

- [@jcgm2008gum, clauses 2 to 6 and Annex G]: the Guide itself, short and exact; Clause 8 gives its procedure in one page.
- [@jcgm2012vim, chap. 2]: the vocabulary of measurement, with the Error and the Uncertainty Approaches set side by side in its introduction.
- [@legendre1805nouvelles, 72–75]: the method of least squares, named, in four pages.
- [@gauss1857theory, arts. 172–186]: the normal law of errors, and least squares derived from it.
- [@stigler1977robust]: Cavendish's readings and others, used to test estimators on real data.
- [@mohr2012codata]: a modern least-squares adjustment of the constants, with the Birge ratio at work.
- The engine's conventions for measured data are `docs/guides/data.md`; the assumption they rest on, A0.40, is in `simulation/epistemic/assumptions.py`, and the code is `simulation/epistemic/data.py`.
