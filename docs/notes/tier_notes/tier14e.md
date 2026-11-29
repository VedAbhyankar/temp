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
solved in pure Python by Gauss elimination with partial pivoting (`physics/quantum/nuclei/semf.py`).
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
- H. Bateman, "The solution of a system of differential equations occurring in the theory of radioactive
  transformations", Proceedings of the Cambridge Philosophical Society 15, 423 (1910). The chains' solution (14e.2).
- E. Rutherford and F. Soddy, "The cause and nature of radioactivity", Philosophical Magazine (6) 4, 370 (1902),
  doi:10.1080/14786440209462856 (the DOI as the publisher lists it; the page returned 403 Forbidden; unread). The
  thorium X regrowth of 1902, unread.
- Adelberger, E. G. et al., "Solar fusion cross sections II: the pp chain and CNO cycles", Reviews of Modern Physics
  83, 195 (2011), arXiv:1004.2318: S₁₁(0) = (4.01 ± 0.04) × 10⁻²² keV b (Table 1), S'/S = (11.2 ± 0.1) MeV⁻¹ (Eq. 19),
  read from the HTML version, section III.
- Bahcall, J. N., Pinsonneault, M. H. and Basu, S., The Astrophysical Journal 555, 990 (2001), arXiv:astro-ph/0010346,
  Table 5, row "Standard": the centre (T_c, ρ_c, X_c) and the zero-age composition (also in the dataset SUN).
- Gamow, G., "Zur Quantentheorie des Atomkernes", Zeitschrift für Physik 51, 204 (1928), doi:10.1007/BF01343196: the
  tunnelling factor, as in Tier 14e.1.
- Cleveland, B. T. et al., The Astrophysical Journal 496, 505 (1998), doi:10.1086/305343: the Homestake rate, read from
  the abstract.
- SNO Collaboration, arXiv:nucl-ex/0204008 (2002): the 8B fluxes, read from the abstract (the journal reference is not
  read in this build).
- Borexino Collaboration, Nature 512, 383 (2014), doi:10.1038/nature13702: the pp flux, (6.6 ± 0.7) × 10¹⁰ cm⁻² s⁻¹, read from
  a 2015 slide summary; the paper's text not read.
- Named, unread in this build: Rolfs and Rodney, Cauldrons in the Cosmos (1988), for the Gamow-peak width; Bahcall and
  Ulrich (1988), for the luminosity constraint.

## Decay chains (14e.2)

Radium's daughters are not a single half-life. A chain of members, each decaying to the next, has the solution Bateman
gave in 1910: for distinct constants λ_i,

N_k(t) = N_0(0) (∏_{i<k} λ_i) Σ_{i≤k} e^(−λ_i t) / ∏_{j≤k, j≠i} (λ_j − λ_i),

with the daughters at zero at t = 0. The trigger is radon-222: absent at the start, it grows in as radium-226 decays,
and in secular equilibrium holds radium's activity. One half-life cannot say that. The solver is
`physics/quantum/nuclei/chains.py`; its checks are A14e.4 (a linear chain with distinct constants, refused by name
when two constants are equal, and transient equilibrium only with the daughter's constant the larger) and A14e.5 (the
rounding of the sum, estimated as the magnitudes of its terms times 2⁻⁵³). The solution agrees with a fourth-order
Runge–Kutta integration of the radon chain over 40 days (5 s steps) to 1.8 × 10⁻¹³ relative, in every member.

The half-lives are NUBASE 2020's, read from the saved table by `simulation/datasets/decay_chains.py`, each with its
printed σ. The figures the presets quote are computed from them; each range is first order: the extremes over the
members' half-lives moved one at a time by their printed σ, the cross terms not in it.

- Radon ingrowth (radium-226 1600 y ± 7 y, radon-222 3.8215 d ± 0.0002 d). Radon's activity over radium's at t = 0
  is 0.165882 after one day, 0.499999 (range 0.499981 to 0.500017) after one radon half-life, and 0.998985 after ten.
  In secular equilibrium radon's activity over radium's own is 1 + λ_Ra/λ_Rn = 1.0000065, range 1.0000065 to 1.0000066:
  radium's decay is the daughter's lag.
- Thorium X (thorium-228 1.9125 y ± 0.0007 y, radium-224 3.6316 d ± 0.0014 d). Separated at t = 0, radium-224's
  activity over thorium-228's is 0.500799 (range 0.500665 to 0.500932) after one radium half-life; the naive value is 0.5: the
  parent's decay during the regrowth, λ_Th/λ_Ra = 0.52 per cent. It is 0.904188 after 12.1 days.
- Barium and lanthanum (barium-140 12.7534 d ± 0.0021 d, lanthanum-140 40.289 h ± 0.004 h). The transient limit
  λ_La/(λ_La − λ_Ba) = 1.151581, range 1.151552 to 1.151609. The activities are equal at ln(λ_La/λ_Ba)/(λ_La − λ_Ba)
  = 5.6554 days. Secular equilibrium needs the daughter's constant smaller; here it is the larger, so the activities
  are equal only at the crossing.
- Uranium-238 to radium-226 (five members, NUBASE 2020). Thorium-234 over uranium-238 is 0.994758 (range 0.994730 to
  0.994785) after 182.625 days, the closed form 1 − 2^(−t/T) with uranium's decay negligible. After a million years
  uranium-234 is 0.940639 (range 0.940229 to 0.941049) of uranium-238's activity, thorium-230 0.914364 and radium-226
  0.913803. Protactinium-234m, 1.159 minutes ± 0.011 minutes as NUBASE 2020 prints its isomer row, is left out of the
  chain: with it in the chain, every quoted ratio changes by less than 10⁻¹¹ (pinned by the tests).

The rounding of each figure is below 2 × 10⁻¹⁶ of the parent's initial activity (A14e.5), at every time quoted.

### Not read: Rutherford and Soddy's thorium X curves (1902)

The paper is *Philosophical Magazine* (6) 4, 370 (1902),
doi:10.1080/14786440209462856, part II at pp. 569 to 585, doi:10.1080/14786440209462881, reprinted in the *Collected
Papers* (1962), vol. 1, pp. 472 to 494. From this build the publisher's page returns 403 Forbidden, and no scan of the
volume was reached. The thorium X preset therefore quotes no historical figure: no 1902 point, no least count, no
comparison. Adding them needs the paper's table of activities against time, read with its uncertainty.

The chain presets carry no evidence rows, since no measured ingrowth curve is held: their figures are the modern
solution alone, set beside the printed half-lives' uncertainties.

## The Sun's proton–proton chain (14e.3)

A tunnelling rate for one pair of protons is not an energy per second for a star. The Sun shines at L = 3.828 × 10²⁶ W
(IAU 2015, exact), and the question is whether the centre burns hydrogen fast enough. Four steps answer it. The Gamow
peak: E_G = 2 μc² (π α Z₁ Z₂)² = 493.1 keV for pp, with μc² = m_p/2, and at the standard model's centre (T_c = 15.696
× 10⁶ K, Bahcall, Pinsonneault and Basu 2001, Table 5) the peak is E₀ = (kT/2)^(2/3) E_G^(1/3) = 6.087 keV, width
Δ = (4/√3)(E₀ kT)^(1/2) = 6.63 keV. The reactivity: <σv> = (8/(πμ))^(1/2) (kT)^(−3/2) ∫ S(E) exp(−E/kT − √(E_G/E)) dE,
which is 1.595 × 10⁻⁴³ cm³ s⁻¹, with S(E) = S₀ (1 + (S'/S) E), S₀ = (4.01 ± 0.04) × 10⁻²² keV b and S'/S = (11.2 ± 0.1)
MeV⁻¹ (Adelberger et al. 2011, Table 1 and Eq. 19). The energy: the chain releases 26.731 MeV per four protons, from the
atomic masses (4m_p − m_α + 2m_e), in two pp fusions, so 13.366 MeV per fusion before its neutrino, and the rate per unit
mass is ε = ½ (Xρ/m_p)² <σv> Q_f / ρ. At the centre (X = 0.3397, ρ = 1.527 × 10⁵ kg m⁻³) this is 10.75 erg g⁻¹ s⁻¹,
against the Sun's mean 1.93. The luminosity: the integral of ε over an n = 3 polytrope of the Sun's mass and radius, at
the zero-age μ = 0.6135 (Tier 14d's Lane–Emden solution, ξ₁ = 6.896849, ω₃ = 2.018236), gives 1.7035 × 10²⁶ W, 0.4450
of L_sun, and 1.8527 at the centre's μ_c = 0.8549. The Sun's luminosity is reached at μ = 0.7370, a centre at
1.4447 × 10⁷ K. The neutrinos: the photon power of L_sun requires a pp neutrino flux at the Earth between 6.36 and 6.56
× 10¹⁰ cm⁻² s⁻¹ (two per cycle, each neutrino between 0 and the endpoint 0.4202 MeV, from the masses).

The ranges: the S₀ uncertainty moves the reactivity by ±1.0 per cent, the slope's by 0.07 per cent; the first omitted term
of the S-factor, (S'/S)² E², is carried as the model error, +0.69 per cent (A14e.6). The Simpson sums on N and 2N
intervals agree to 1.2 × 10⁻¹³ relative, and the luminosity's quadrature to 6 × 10⁻¹⁴ (Richardson's estimates, A14e.6
and A14e.7). The centre's energy rate is 10.65 to 10.83 erg g⁻¹ s⁻¹; the luminosity 0.441 to 0.448 L_sun, and the
photon power 0.431 L_sun at the lower end.

The model's disagreement with the Sun is stated in full. The polytrope's centre is at 1.2026 × 10⁷ K, against the
standard model's 1.5696 × 10⁷ K; the luminosity's slope in μ, d ln L / d ln μ = 4.30, then gives about 1.4 L_sun at the
standard model's temperature (a sensitivity estimate, no model run). So the factor of 2.2 by which the polytrope
falls short is mostly the polytrope's centre temperature; the rate law is sound: the rate at the standard centre is 5.6 times
the Sun's mean.

The records: `simulation/datasets/solar_neutrinos.py` holds the Homestake rate, 2.56 ± 0.16 (stat) ± 0.16 (syst) SNU
(Cleveland et al. 1998, doi:10.1086/305343; total 0.226 SNU), and SNO's 8B fluxes, the charged-current 1.76 ± 0.05 ±
0.09 × 10⁶ cm⁻² s⁻¹ and the neutral-current 5.09 (+0.44, −0.43) (+0.46, −0.43) × 10⁶ cm⁻² s⁻¹ (arXiv:nucl-ex/0204008,
read from the abstract; the neutral-current total is symmetrised to 0.62, a labelled estimate). Their least count is the
printed digit, 0.01. The one measured pp flux is Borexino's, (6.6 ± 0.7) × 10¹⁰ cm⁻² s⁻¹ (Borexino Collaboration, Nature 512, 383 (2014),
doi:10.1038/nature13702): its total uncertainty as a 2015 slide summary gives it, read by search; the paper's text was not read (the stat and syst split not read). Against the luminosity constraint's range, the midpoint 6.46 × 10¹⁰ with a
rectangular standard uncertainty of 0.06 × 10¹⁰ (the evidence row of PP_NEUTRINO_FLUX). The constraint counts every cycle's two neutrinos as pp neutrinos, as if every cycle ran through pp-I. In the standard solar model a pep, ⁷Be, ⁸B, hep or CNO neutrino stands in for one pp neutrino in its cycle, and their fluxes sum to 0.56 × 10¹⁰ cm⁻² s⁻¹ (Vinyoles et al. 2017, ApJ 835, 202, Table 6, B16-GS98: ⁷Be 4.93 × 10⁹, pep 1.44 × 10⁸, ¹³N 2.78 × 10⁸, ¹⁵O 2.05 × 10⁸, ⁸B 5.46 × 10⁶), 8.6 per cent of the constraint. That share is the model error of the constraint read as the pp flux, a sourced estimate carried beside the comparison (item 72): with Borexino's 0.70 × 10¹⁰ and the range's 0.06 × 10¹⁰ in quadrature, the combined standard uncertainty is 0.90 × 10¹⁰, and the two differ by 0.14 × 10¹⁰, 0.16 standard uncertainties: they agree. Borexino's figure is
UNVERIFIED against the paper (docs/project/sources/TO_READ.md). The SNO and Homestake figures measure other fluxes and carry no verdict here. Bahcall's
pp prediction was not read from its source in this build.

The chain's presets are in the section below. Not built in this slice: an alternate universe with a stronger Coulomb
barrier (it needs its own charges and S-factor, which are not on record), and a breakdown preset (a centre whose peak lies above
30 keV is refused by the solver, so no scene could be built there).

## Presets

The two calculators of 14e.1 set no body moving; their readings are the numbers above. The four chain calculators
of 14e.2 are below: each sets one nucleus at rest, and its explainer's numbers are computed by the chains module.

- [Binding energy per nucleon: the AME 2020 curve beside the fitted formula](preset:BINDING_ENERGY_CURVE)
- [Alpha decay by tunnelling: 24 decades of half-life](preset:ALPHA_DECAY_GAMOW)
- [Radium's daughters: radon-222 grows in and holds radium's activity](preset:RADON_INGROWTH)
- [Thorium X regrows after separation: the apparatus of 1902](preset:THORIUM_X_RECOVERY)
- [Barium-140 and lanthanum-140: transient equilibrium, 1.152 times the parent](preset:BARIUM_LANTHANUM_TRANSIENT)
- [Uranium-238 and thorium-234: the secular equilibrium of the uranium series' head](preset:URANIUM_238_EARLY_CHAIN)
- [The pp reaction at the Sun's centre: the Gamow peak at 6.09 keV and the energy rate](preset:PP_CHAIN_GAMOW_PEAK)
- [The Sun's luminosity from an n = 3 core: 0.45 of it at the zero-age composition](preset:SOLAR_CORE_LUMINOSITY)
- [The pp neutrino flux the Sun's photons require: 6.4 × 10¹⁰ per square centimetre per second, beside Borexino's](preset:PP_NEUTRINO_FLUX)

The trigger's test is `tests/test_tier14e_trigger.py`; the formula's is `tests/test_tier14e_semf.py`;
the alpha decay's is `tests/test_tier14e_alpha.py`; the chains' are `tests/test_tier14e_chains.py` and
`tests/test_tier14e_chain_presets.py`.

## Not in this tier

Tier 14e's plan also names the reaction network's rates. The decay chains (14e.2) and the Sun's proton–proton chain
(14e.3) are built above; the thorium X apparatus is not (see its section).
