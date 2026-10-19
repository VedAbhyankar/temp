# Tier 14e: the nucleus weighs less than its parts

## The trigger

A nucleus weighs less than the protons and neutrons it is made of. In Tier 2's words, a mass is a
quantity a body keeps, and in Tier 13b's, E = mc² gives it an energy. The missing mass,
$\Delta m = Z m_p + N m_n - M$(nucleus), times c², is the binding energy B. It is not small: for ⁴He it is
28.3 MeV, against 4 nucleons of about 938 MeV each, a fraction of 0.76 per cent.

The trigger is a table. For ²H, ⁴He, ¹²C, ⁵⁶Fe, ⁶²Ni, ²⁰⁸Pb, ²³⁵U and ²³⁸U the mass defect, from the
AME 2020 atomic masses, is positive, and B/A peaks at $A = 56$ to 62. The test is
`tests/test_tier14e_trigger.py`; the peak is ⁶²Ni at 8.79456 MeV per nucleon, ⁵⁶Fe at 8.79036.

## Binding energy from atomic masses

The AME tabulates each atom's mass excess $\Delta$(atom) = M − A u, in keV. For a nucleus of Z protons
and N neutrons,


$$
B = Z\cdot\Delta(¹H) + N\cdot\Delta(n) - \Delta(\text{atom}).
$$


The hydrogen atom holds one electron, so the Z electrons appear on both sides and cancel: the
electrons are counted (A14e.1). Their own binding is not subtracted. That neglect is what the
assumption states, and what the engine checks: the Thomas–Fermi estimate of a neutral atom's
electron binding, 0.7687 $Z^{(7/3)}$ hartree (Lieb, 1981), must stay under 0.01 MeV per nucleon. For
²³⁸U it is 0.8 MeV in total, 0.003 MeV per nucleon.

The uncertainties add in quadrature, which assumes the AME's values are independent. The AME's
least-squares adjustment leaves correlations between them, which the table does not print, so
the quadrature is an approximation, stated as one.

Eight nuclei, from the table, in MeV:

| nucleus | B | B/A | $\sigma(B/A)$ |
|---|---|---|---|
| ²H | 2.2246 | 1.112283 | $2 \times 10^{-7}$ |
| ⁴He | 28.2957 | 7.073916 | $2 \times 10^{-7}$ |
| ¹²C | 92.1617 | 7.680145 | $2 \times 10^{-7}$ |
| ⁵⁶Fe | 492.2600 | 8.790356 | $5 \times 10^{-6}$ |
| ⁶²Ni | 545.2624 | 8.794556 | $7 \times 10^{-6}$ |
| ²⁰⁸Pb | 1636.4302 | 7.867453 | $6 \times 10^{-6}$ |
| ²³⁵U | 1783.8650 | 7.590915 | $5 \times 10^{-6}$ |
| ²³⁸U | 1801.6900 | 7.570126 | $6 \times 10^{-6}$ |

The ¹²C mass excess is zero by definition, the unified mass unit being a twelfth of its atom's
mass: it enters as a definition, with no uncertainty.

The rise and fall is the curve the trigger names. B/A climbs from ²H to ⁵⁶Fe and ⁶²Ni, and falls
to ²³⁸U. Fusion of light nuclei and fission of heavy ones both move nucleons toward the peak, and
release the difference. Two deuterons making ⁴He release $28.2957 - 2 \times 2.2246 = 23.8465$ MeV.

## The semi-empirical formula

Weizsäcker (1935) gave the binding of a nucleus as the sum of terms, each with a picture behind
it. Bethe and Bacher (1936) reviewed them and their Fermi-gas origin. The formula, with the
coefficients fitted here, is


$$
B(A, Z) = a_V A - a_S A^{(2/3)} - a_C Z(Z - 1)/A^{(1/3)} - a_A (A - 2Z)^2/A + \delta(A, Z),
$$


with $\delta = +a_P$/$\sqrt{A}$ for even Z and even N, −$a_P$/$\sqrt{A}$ for odd Z and odd N, and 0 for odd A. Each term:

- Volume, $a_V A$. Nuclear forces saturate: each nucleon binds to a fixed number of neighbours, so
  the binding of the whole grows with the number of nucleons.
- Surface, −$a_S A^{(2/3)}$. A nucleon at the surface has fewer neighbours. The surface area of a
  sphere of radius $R = r_0 A^{(1/3)}$ is proportional to $A^{(2/3)}$, so the loss is that term.
- Coulomb, −$a_C Z(Z - 1)/A^{(1/3)}$. Protons repel. A uniformly charged sphere of charge $Ze$ and
  radius $R$ has electrostatic energy $(3/5) Z^2 k/R$, with $k = e^2/(4\pi\epsilon_0)$. Here $R = r_0 A^{(1/3)}$, so the
  energy is $(3/5) k Z^2/(r_0 A^{(1/3)})$, a $Z^2/A^{(1/3)}$ with $a = 3k/(5r_0)$. With $r_0 = 1.2$ fm, $a = 0.72$ MeV,
  close to the fitted 0.695. The $Z(Z - 1)$ form replaces $Z^2$ by the number of proton pairs.
- Asymmetry, −$a_A$ (A − 2Z)²/A. $A - 2Z = N - Z$. In a Fermi gas the neutrons and protons fill
  separate Fermi seas. An excess of one kind raises the kinetic energy by a quantity quadratic in
  (N − Z)/A, so the term is (N − Z)²/A. The bulk Fermi-gas value of the coefficient, a third of the
  Fermi energy, is about 13 MeV. The fitted $a_A = 22.5$ MeV is larger: the surface contributes to
  the asymmetry, and that refinement is not derived here.
- Pairing, $\delta$. Nucleons of one kind pair with opposite spins, and an even number of them gains
  an energy of order $\Delta$/$\sqrt{A}$, with $\Delta$ the pairing gap. Even–even nuclei are bound more, odd–odd less.

### The fit

The formula is linear in its five coefficients, so least squares reduces to the normal equations,
solved in pure Python by Gauss elimination with partial pivoting (`engine/tier14e_nuclei/semf.py`).
The fit is unweighted: the residuals are of order a megaelectronvolt, far above every measured
uncertainty, so weights would favour only the most precise nuclides. The rows are the 2484
measured nuclides of AME 2020 with $A \ge 16$; extrapolated rows, marked '#', are left out, since a
fit to them would be circular.

The coefficients, in MeV: $a_V = 15.41375$, $a_S = 16.86018$, $a_C = 0.69524$, $a_A = 22.49747$,
$a_P = 12.02782$. The residual RMS on the fitted rows is 3.313 MeV in B. The formula's own peak is
at $A = 58 (Z = 26)$, with $B/A = 8.8317$ MeV: near the measured peak, which is the test's 56 to 62.

Against the five heavy nuclei the formula is high for ⁵⁶Fe (+0.021 MeV per nucleon), ⁶²Ni (+0.031),
²³⁵U (+0.017) and ²³⁸U (+0.022), and low for ²⁰⁸Pb (−0.049).

The formula is a model with an error of its own, and a comparison carries it. The unweighted fit is
the right estimator here: each row's uncertainty is the formula's error, about 3 MeV, beside a
measured $\sigma$ of keV or less, so the rows' total uncertainties are nearly equal, and weighting by the
measured $\sigma$ alone would hand the fit to the few most precise nuclides. The residuals' standard
deviation, with $2484 - 5 = 2479$ degrees of freedom, is 3.316 MeV in B: the formula's standard
uncertainty, 3.316 MeV / A in B/A, which enters each comparison in quadrature with the measured $\sigma$
(A0.40). Then ⁵⁶Fe lies $0.36\sigma$ from the formula, ⁶²Ni $0.59\sigma$, ²³⁵$U 1.23\sigma$ and ²³⁸$U 1.56\sigma$, and ²⁰⁸Pb
$3.07\sigma$, in tension. The five nuclei belong to the fitted set, so the verdict says whether a nucleus
is typical of the formula's scatter; ²⁰⁸Pb, doubly magic $(Z = 82, N = 126)$, is bound 10.2 MeV more
than the formula gives. The formula is fitted for $A \ge 16$ only
(A14e.2), and it has no shell term. The shell effects are the next section's business, and the
Po-210 discussion below.

## Gamow's tunnelling

An alpha particle inside a nucleus has, in the nucleus's potential, a kinetic energy Q, the
decay's Q-value. Outside the nucleus the Coulomb repulsion of the daughter, $V(r) = 2$ $Z_d k / r$,
rises above Q. The alpha has to pass through the barrier. Gamow (1928) and Gurney and Condon
(1928) treated the passage quantum mechanically.

Take the alpha as preformed, with $l = 0$, and the barrier from the well's edge R to the outer
turning point $r_t = 2$ $Z_d k / Q$ (A14e.3). In one dimension, the WKB approximation gives a
transmission probability


$$
P = \exp(-2G), G = \int_R^{r_t} \sqrt{2\mu(V(r) - Q)} \mathrm{dr} / \hbar,
$$


with $\mu$ the alpha–daughter reduced mass. The exponent is the classical action of the forbidden
region, so the approximation holds when the barrier varies slowly over the alpha's de Broglie
wavelength, which it does here.

The integral can be done in closed form. With $V - Q = Q(r_t - r)/r$, the substitution $r = r_t \sin^2\theta$
gives


$$
G = \sqrt{2\mu Q} r_t/\hbar \cdot [\pi/2 - \arcsin \sqrt{R/r_t} - \sqrt{(R/r_t)(1 - R/r_t)}].
$$


The lesson's engine does not use this form to compute G. It integrates numerically, with a
substitution $r = r_t - (r_t - R)s^2$ that makes the integrand smooth, by Simpson's rule on N and 2N
intervals with Richardson extrapolation. The stated error is |$S_2N$ − $S_N|/15$, and the test checks
the numerical G against the closed form.

The half-life is $t½ = \ln 2 / (\nu P)$. The assault frequency $\nu$ is a labelled estimate, v/(2R), with
$v = c$ sqrt$(2Q/m_{\alpha} c^2)$ the alpha's speed in the well. It is not derived.

### The Geiger–Nuttall line

At $R \to 0$ the bracket tends to $\pi/2$, so $G \to \pi Z_d k$ sqrt$(2\mu c^2/Q)/(\hbar c)$. The half-life then gives


$$
\log_{10} t½ = \text{const} + 2 \log_{10}(e) \cdot G,
$$


and so $\log_{10}$ t½ is a straight line in $Z_d$/$\sqrt{Q}$, with slope $2 \log_{10}(e) \pi k$ sqrt$(2\mu c^2)/(\hbar c)$. With
$\mu c^2 \approx 3659$ MeV for a daughter of mass number 208, the slope is 1.703. Geiger and Nuttall (1911)
found by measurement that $\log \lambda$, the decay constant's logarithm, is linear in $\log$ R, R the alpha's
range in air. The form in Z/$\sqrt{Q}$ is the later one, the form Gamow's theory gives; the lesson tests
that form. To first order in $\sqrt{R/r_t}$ the bracket is $\pi/2 - 2\sqrt{R/r_t}$, so


$$
G \approx G_0 - 4 \sqrt{\mu c^2 Z_d k R} / \hbar c,
$$


a correction that does not depend on Q but grows with $Z_d$ and R. Among the fifteen emitters $Z_d$
and A rise with $Z_d$/$\sqrt{Q}$, so the correction tilts the line: the model's own line has slope 1.489.
The measured line, fitted to the fifteen emitters, has slope 1.455 and residual RMS 0.60 decades.

### The one-parameter model

The well's radius is $R = r0$ $A^{(1/3)}$, with A the parent's mass number. Its one parameter, r0, is
fitted by least squares on $\log_{10}$ t½ over the fifteen even-even emitters. The fit gives $r0 = 1.476$ fm.

The model is not exact. Its residuals, $\log_{10}$ of model over measured half-life, in decades:

| emitter | Q (MeV) | residual |
|---|---|---|
| ²¹⁰Po | 5.4075 | −1.237 |
| ²¹²Po | 8.9542 | −0.339 |
| ²¹⁴Po | 7.8335 | −0.137 |
| ²¹⁶Po | 6.9063 | −0.071 |
| ²²⁰Rn | 6.4047 | +0.107 |
| ²²²Rn | 5.5904 | +0.109 |
| ²²⁴Ra | 5.7889 | +0.065 |
| ²²⁶Ra | 4.8707 | +0.135 |
| ²²⁸Th | 5.5202 | +0.132 |
| ²³⁰Th | 4.7700 | +0.189 |
| ²³²Th | 4.0816 | +0.321 |
| ²³⁴U | 4.8575 | +0.110 |
| ²³⁶U | 4.5730 | +0.168 |
| ²³⁸U | 4.2699 | +0.294 |
| ²⁴²Pu | 4.9842 | −0.006 |

The half-lives run over 24.2 decades, from ²¹²Po's 294.4 ns to ²³²Th's 14.0 Gy, $2.9 \times 10^{-7}$ s to
$4.4 \times 10^{17}$ s, $\log_{10}$ t½ from −6.53 to +17.65. Fourteen emitters lie within 0.34 decades, and the RMS
of their residuals is 0.18 decades. Over all fifteen the RMS is 0.36, and with one fitted parameter,
fourteen degrees of freedom, the residuals' standard deviation is 0.378 decades: the model's
standard uncertainty in $\log_{10}$ t½. The comparison is made in decades, where the model's error
lives; the measured $\sigma$ carried to the logarithm, $\sigma/(t \ln 10)$, is below $10^{-3}$ decades, and the two
enter in quadrature (A0.40). Each emitter is judged against the model fitted to the other fourteen,
with their scatter: a member's own residual inside the scatter would shrink its distance. Fourteen
emitters agree, within $0.94\sigma$; ²¹⁰Po, against the others' scatter of 0.168 decades, lies $7.85\sigma$ from the
model, and disagrees.

The half-lives are NUBASE 2020's ground states, with the alpha branch printed as 100 per cent
(Kondev et al., 2021). ²³⁸U is printed as $4.463 \pm 0.003$ Gy in that edition.

### Po-210

²¹⁰Po is the one emitter that disagrees, at −1.24 decades, $7.85\sigma$ against the other fourteen: its measured half-life, 138.4 days,
is about seventeen times the model's. The model has no shell term, and ²¹⁰Po's parent has a closed
neutron shell, $N = 126$. The shell structure, which Mayer (1948) and Haxel, Jensen and Suess (1949)
identified as the magic numbers, changes the alpha's preformation: a closed-shell parent holds
its alpha less readily. That is the known shell effect the liquid-drop picture lacks, and the sign
agrees, since the measured decay is slower than the model. Wang, Qian, Ren et al. (2017) deduce
the preformation probability as the ratio of measured to calculated decay width across the
isotones $N = 124$ to 130 and find that the $N = 126$ and $Z = 82$ closures strongly affect the alpha's
formation; the size of the hindrance for ²¹⁰Po is not taken from their paper here.

## Literature

- C. F. von Weizsäcker, "Zur Theorie der Kernmassen", Zeitschrift für Physik 96, 431 (1935),
  doi:10.1007/BF01337700 (confirmed on Crossref). The five-term binding formula.
- H. A. Bethe and R. F. Bacher, "Nuclear physics A: stationary states of nuclei", Reviews of Modern
  Physics 8, 82 (1936), doi:10.1103/RevModPhys.8.82 (confirmed on Crossref). The review of the
  formula and its Fermi-gas terms.
- G. Gamow, "Zur Quantentheorie des Atomkernes", Zeitschrift für Physik 51, 204 (1928),
  doi:10.1007/BF01343196 (confirmed on Crossref). The tunnelling of the alpha.
- R. W. Gurney and E. U. Condon, "Wave mechanics and radioactive disintegration", Nature 122, 439
  (1928), doi:10.1038/122439a0 (confirmed on Crossref). The same tunnelling, applied at once.
- H. Geiger and J. M. Nuttall, "The ranges of the $\alpha$ particles from various radioactive substances
  and a relation between range and period of transformation", Philosophical Magazine 22, 613 (1911),
  doi:10.1080/14786441008637156 (confirmed on Crossref). The decay constant against the range.
- R.-Y. Wang, Y.-B. Qian, Z.-Z. Ren et al., "Signatures of shell evolution in alpha decay across the
  N = 126 shell closure", Chinese Physics C 41, 064103 (2017), doi:10.1088/1674-1137/41/6/064103
  (abstract read). The closed shells' effect on the alpha's preformation.
- M. G. Mayer, "On closed shells in nuclei", Physical Review 74, 235 (1948), doi:10.1103/PhysRev.74.235
  (confirmed on Crossref). The magic numbers and the shell model.
- O. Haxel, J. H. D. Jensen and H. E. Suess, "On the 'magic numbers' in nuclear structure", Physical
  Review 75, 1766 (1949), doi:10.1103/PhysRev.75.1766.2 (confirmed on Crossref).
- M. Wang et al., "The AME 2020 atomic mass evaluation (II)", Chinese Physics C 45, 030003 (2021),
  doi:10.1088/1674-1137/abddaf (confirmed on Crossref). The mass excesses.
- F. G. Kondev et al., "The NUBASE2020 evaluation of nuclear physics properties", Chinese Physics C
  45, 030001 (2021), doi:10.1088/1674-1137/abddae (confirmed on Crossref). The half-lives.
- E. H. Lieb, "Thomas–Fermi and related theories of atoms and molecules", Reviews of Modern Physics
  53, 603 (1981), doi:10.1103/RevModPhys.53.603 (confirmed on Crossref). The Thomas–Fermi estimate of
  the electron binding, the leading term of an asymptotic series and no bound on it (audit D14).

## Presets

The two calculators of this tier set no body moving; their readings are the numbers above.

- [Binding energy per nucleon: the AME 2020 curve beside the fitted formula](preset:BINDING_ENERGY_CURVE)
- [Alpha decay by tunnelling: 24 decades of half-life](preset:ALPHA_DECAY_GAMOW)

The trigger's test is `tests/test_tier14e_trigger.py`; the formula's is `tests/test_tier14e_semf.py`;
the alpha decay's is `tests/test_tier14e_alpha.py`.

## Not in this tier

Tier 14e's plan also names the Sun's proton–proton chain, the decay chains, and the luminosity and
neutrino flux. None of them is built here: this tier is the nucleus's binding and its alpha decay.
