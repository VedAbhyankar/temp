# Tier 17b: quantum electrodynamics as calculators

## The trigger

A spinning charge carries a magnetic moment,

$$
\mu = g\,\frac{q}{2m}\,S.
$$

For the electron, Dirac's equation fixes $g = 2$, so its anomaly $a_e = (g - 2)/2$ is zero. Measurement disagrees. Fan, Myers, Sukra and Gabrielse (Phys. Rev. Lett. 130, 071801, 2023, eq. 6) print $g/2$ = 1.001 159 652 180 59 (13) [0.13 ppt], so $a_e$ = 0.001 159 652 180 59 with a standard uncertainty of 1.3e-13. The figure and its source are in `simulation/datasets/electron_anomaly.py` and in `docs/guides/data.md`.

Measured against $a_e = 0$, the figure is 8.9e9 sigma away. The trigger is that gap.

## Schwinger's correction and the series in $\alpha/\pi$

Schwinger (Phys. Rev. 73, 416, 1948) computed the first correction from the field the electron makes as it moves, the photon it emits and reabsorbs: $a_e = \alpha/2\pi$. The result is quoted here with its source. Its derivation needs the renormalised vertex function, which this tier does not build. The series that follows is written in $\alpha/\pi$:

$$
a_e = \sum_n A_n \left(\frac{\alpha}{\pi}\right)^n, \qquad A_1 = \tfrac12.
$$

It is a perturbation series: the term in $(\alpha/\pi)^n$ collects the Feynman diagrams with $n$ photon loops (7 at order two, 72 at order three, 891 at order four). Each coefficient is a pure number, the same for any lepton, as long as only electron loops enter; $\alpha/\pi$ = 0.002 32 makes each order about 400 times smaller than the one before.

$$
A_2 = \frac{197}{144} + \frac{\pi^2}{12} - \frac{\pi^2}{2}\ln 2 + \frac34\,\zeta(3)
$$

(Petermann, Nucl. Phys. 5, 677, 1958; Sommerfield, Phys. Rev. 107, 328, 1957). The module computes it from this closed form, with $\zeta(3)$ from the series

$$
\zeta(3) = \frac52\sum_{n\ge1}\frac{(-1)^{n+1}}{n^3\binom{2n}{n}},
$$

whose error after $n$ terms is below the first term left out. The computed value agrees with -0.328 478 965 579 193 to 3e-16. $A_3$ = 1.181 241 456 is the decimal Laporta and Remiddi (Phys. Lett. B 379, 283, 1996) print. Its closed form is long, and the module uses the printed decimal.

The coefficients are for the mass-independent terms only (assumption A17b.1). Terms that depend on the lepton masses are outside the series, and the series refuses any order without a coefficient.

## The gap at each order

$\alpha$ is CODATA 2022's, $\alpha^{-1}$ = 137.035 999 177 (21) (Tiesinga et al., Rev. Mod. Phys. 97, 025002, 2025). Its uncertainty is not negligible here. Since $\alpha = 1/N$, $\delta\alpha = \alpha^2\,\delta N$, and the series inherits $|\partial a_e/\partial\alpha|\,\delta\alpha$. At one loop this is $(\alpha/2\pi)(\delta\alpha/\alpha)$, about 1.78e-13. The theory's sigma is therefore comparable to the measured one, and the gap is taken against $\sqrt{\sigma_{\mathrm{measured}}^2 + \sigma_{\mathrm{theory}}^2}$, about 2.2e-13. Dirac's $g = 2$ has no $\alpha$ in it, so its row is taken against the measured sigma alone.

The figures below are the series in binary64: estimates, their rounding far below the digits shown. The gap column is each truncation's distance before its model error (item 72); the paragraph after the table carries it.

| Prediction | $a_e$ | Theory minus measurement | Gap in $\sigma$, before the model error |
|---|---|---|---|
| Dirac, $g = 2$ | 0 | -1.16e-3 | 8.9e9 |
| $\alpha/2\pi$ (one loop) | 0.001 161 409 732 | +1.76e-6 (+0.15 %) | 7.97e6 |
| + $A_2(\alpha/\pi)^2$ | 0.001 159 637 427 | -1.48e-8 | 6.7e4 |
| + $A_3(\alpha/\pi)^3$ | 0.001 159 652 231 | +5.1e-11 | 230 |

Each order closes the gap. A truncated series carries its first omitted term as its model error (item 72): at one loop $A_2(\alpha/\pi)^2$ = -1.77e-6, at two $A_3(\alpha/\pi)^3$ = +1.48e-8, at three $A_4(\alpha/\pi)^4$ = -5.57e-11. Each is the size of the gap it leaves, so with it carried each order agrees with the measurement, and no order is refuted; without it, order $\alpha^3$ lies 230 sigma away.

The residual, +5.07e-11, is of the size of the $\alpha^4$ term: $(\alpha/\pi)^4$ = 2.91e-11, and $A_4$ = -1.912 245 764 (Laporta 2017, as Aoyama, Kinoshita and Nio list it, Phys. Rev. D 97, 036001, 2018, eq. 9), so the term is -5.57e-11. The terms not computed here, with the values that paper prints:

- the $\alpha^4$ term, -5.57e-11; the residual becomes -5.0e-12;
- the $\alpha^5$ term, $A_5$ = 6.675 (192) (eq. 16 of the same paper; its abstract prints 6.678), +4.5e-13; the residual becomes -4.6e-12;
- the muon and tau loops, whose lepton masses are outside A17b.1's mass-independent terms: +2.747 6e-12 (eq. 5);
- the hadronic contribution, +1.692 7 (120)e-12, and the weak, +0.030 53 (23)e-12 (eq. 17).

Added to the order-three value, these leave a residual of -0.9e-13, or -0.4 sigma against the combined 2.2e-13: the terms outside the series close the gap.

The agreement is in part built in. CODATA 2022 fixes $\alpha$ by a least-squares fit whose inputs include this $a_e$ measurement as well as the atom-recoil values from rubidium and caesium, which disagree with each other by several sigma; a test of QED independent of the measurement takes $\alpha$ from an atom-recoil value alone.

## Klein–Nishina and its Thomson limit

A photon of energy $E = k\,m_e c^2$ scattering from a free electron has the Klein–Nishina cross-section (Klein and Nishina, Z. Phys. 52, 853, 1929):

$$
\frac{\sigma}{r_e^2} = 2\pi\left[\frac{1+k}{k^2}\,B(k) + \frac{\ln(1+2k)}{2k} - \frac{1+3k}{(1+2k)^2}\right], \qquad B(k) = \frac{2(1+k)}{1+2k} - \frac{\ln(1+2k)}{k}.
$$

$B(k)$ is a difference of terms of order one whose result is of order $k^2$. Below $k = 0.25$ the module sums $B$ as its own power series,

$$
B(k) = \sum_{n\ge2}(-1)^n\,\frac{n-1}{n+1}\,(2k)^n,
$$

which avoids the cancellation. At low energy,

$$
\frac{\sigma}{\sigma_T} = 1 - 2k + \frac{26}{5}k^2,
$$

and $\sigma_T = 8\pi r_e^2/3$ is the Thomson limit. The module's value is within 1e-12 of that limit at $k = 10^{-13}$. At high energy the cross-section tends to

$$
\sigma \to \frac{\pi r_e^2\left(\ln 2k + \tfrac12\right)}{k},
$$

which the tests check to 0.2 per cent at $k = 10^4$.

## In the simulation

The sandbox does not yet show the trigger or the cross-section. Presets and explainers are later work.

## Sources

- Schwinger, Phys. Rev. 73, 416 (1948), doi:10.1103/PhysRev.73.416.
- Petermann, Nucl. Phys. 5, 677 (1958), doi:10.1016/0029-5582(58)90065-8.
- Sommerfield, Phys. Rev. 107, 328 (1957), doi:10.1103/PhysRev.107.328.
- Laporta and Remiddi, Phys. Lett. B 379, 283 (1996), doi:10.1016/0370-2693(96)00439-X.
- Aoyama, Kinoshita and Nio, Phys. Rev. D 97, 036001 (2018), doi:10.1103/PhysRevD.97.036001; arXiv:1712.06060, eqs. 5, 9, 16, 17.
- Fan, Myers, Sukra and Gabrielse, Phys. Rev. Lett. 130, 071801 (2023), doi:10.1103/PhysRevLett.130.071801; arXiv:2209.13084, eq. (6).
- Tiesinga, Mohr, Newell and Taylor, CODATA 2022, Rev. Mod. Phys. 97, 025002 (2025), doi:10.1103/RevModPhys.97.025002.
- Klein and Nishina, Z. Phys. 52, 853 (1929), doi:10.1007/BF01366453.

The specification's Literature Map has no row for quantum electrodynamics, so these are the primary papers, cited by equation or page. The lecture-level pointers that rule 7 asks for are not available, and the owner should name a text for this tier.

The presets of this tier that the sections above do not link, each a world to run: [The electron's $g - 2$: the QED series to order 3 beside Fan's 2023 measurement](preset:ELECTRON_ANOMALY); [Kusch and Foley, 1948: the anomaly found by the atomic beam](preset:KUSCH_FOLEY_1948); [The Klein-Nishina cross-section against the photon's energy](preset:KLEIN_NISHINA_SWEEP); [Thomson's cross-section breaks down by half at the electron's rest energy](preset:THOMSON_BREAKDOWN); [A universe with ten times the fine-structure constant: the anomaly's series still converges](preset:ALPHA_TEN_TIMES).
