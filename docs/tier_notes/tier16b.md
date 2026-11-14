# Tier 16b: the fine structure of hydrogen

Units are SI for the constants and $\mathrm{cm^{-1}}$ for the levels, the spectroscopist's unit: a wavenumber, $1\ \mathrm{cm^{-1}} = 29.979$ GHz for the frequency of light with that wavenumber. The levels are energies above the ground state unless a line says otherwise, and $E_{nj}$ denotes a Dirac level with principal number $n$ and total angular momentum $j$.

## The trigger

Tier 14b's Schrödinger levels depend on $n$ alone (A14b.3: no spin and no fine structure). The $n = 2$ doublet of hydrogen therefore has no splitting in Tier 14b: $2P_{3/2} - 2P_{1/2} = 0\ \mathrm{cm^{-1}}$. NIST's Atomic Spectra Database gives $0.3658881\ \mathrm{cm^{-1}}$ for the same pair (Kramida 2010, H I levels 82259.2850014 and 82258.9191133 $\mathrm{cm^{-1}}$). The trigger is `tests/test_tier16b_fine_structure.py`, written in Tier 14b's vocabulary.

The splitting is $0.3659\ \mathrm{cm^{-1}}$, about 11 GHz. The same $n = 2$ levels are the upper levels of the Lyman-alpha line, and the doublet is the fine structure of that level.

The run [HYDROGEN_FINE_STRUCTURE](preset:HYDROGEN_FINE_STRUCTURE) draws the $n = 2$ and $n = 3$ levels as Schrödinger, Dirac and Dirac with $a_e$ give them, with NIST's splittings beside them. The reader sees Schrödinger's zero lie $7 \times 10^5$ standard uncertainties from NIST's 10 969 MHz, and Dirac plus $a_e$ agree with it, while Dirac alone is short by 1692 standard uncertainties.

## Sommerfeld's formula and Dirac's levels

Sommerfeld (1916) took the relativistic Kepler orbits of an electron about a fixed charge and quantised them with the radial quantum number $n_r$ and the azimuthal number $k$. The quantum number $k$ is the one that Dirac's total angular momentum takes: $k = j + 1/2$, with $k$ running from 1 to $n$. With $n = n_r + k$, Sommerfeld's energy is

$$
E_{nj} = mc^2\left[1 + \left(\frac{\alpha}{n_r + \sqrt{k^2 - \alpha^2}}\right)^2\right]^{-1/2}, \qquad n_r = n - k,
$$

which in Dirac's notation, with $\delta = j + 1/2 = k$, is

$$
E_{nj} = mc^2\left[1 + \left(\frac{\alpha}{n - \delta + \sqrt{\delta^2 - \alpha^2}}\right)^2\right]^{-1/2}.
$$

Dirac (1928) wrote the first-order equation of Tier 16a's Dirac section for an electron in the Coulomb potential, and solved it for the stationary states. His eigenvalues are the same expression. The two coincide: Sommerfeld's formula and Dirac's levels are one function of $n$ and $j$, which is A16b.2's statement. Sommerfeld's $k$ is Dirac's $\delta$, so both give $2S_{1/2}$ and $2P_{1/2}$ the same $k = 1$, and the same energy.

The energy here is the total energy, rest energy included. The binding energy $E_{nj} - mc^2$ is the quantity the tests and the table use, in $\mathrm{cm^{-1}}$ after dividing by $hc$.

## The expansion to order $\alpha^4$

Write

$$
x = \left(\frac{\alpha}{n - \delta + \sqrt{\delta^2 - \alpha^2}}\right)^2.
$$

Then $E_{nj} = mc^2(1 + x)^{-1/2}$. Expand the square root for small $\alpha$:

$$
\sqrt{\delta^2 - \alpha^2} = \delta - \frac{\alpha^2}{2\delta} + O(\alpha^4),
$$

so $n - \delta + \sqrt{\delta^2 - \alpha^2} = n - \alpha^2/(2\delta) + O(\alpha^4)$, and

$$
x = \frac{\alpha^2}{n^2}\left(1 + \frac{\alpha^2}{n\delta}\right) + O(\alpha^6).
$$

The expansion of $(1 + x)^{-1/2}$ is $1 - x/2 + 3x^2/8$. Substituting $x$, to order $\alpha^4$,

$$
E_{nj} - mc^2 = -mc^2\left[\frac{\alpha^2}{2n^2} + \frac{\alpha^4}{2n^3}\left(\frac{1}{\delta} - \frac{3}{4n}\right)\right] + O(\alpha^6\,mc^2).
$$

The first term $\alpha^2/(2n^2)$ is the Bohr energy of Tier 14b, a function of $n$ alone; it is the same for every $j$. The $\alpha^4$ term carries the $j$-dependence through $1/\delta$, and it carries the relativistic correction (the $-3/(4n)$ part, which depends on $n$ alone).

## The $n = 2$ splitting

The figures of this lesson are the engine's closed forms in binary64: estimates, each splitting a difference of energies about $10^5$ times larger, so its rounding stays below $10^{-10}$ of it, far below the last digit shown, and the distances in $\sigma$ statistical (A0.40).

For $n = 2$, the two levels $2P_{3/2}$ and $2P_{1/2}$ have $\delta = 2$ and $\delta = 1$. The $\alpha^4$ bracket is $(1/\delta - 3/8)$: $1/8$ for $\delta = 2$ and $5/8$ for $\delta = 1$. The difference is

$$
E(2P_{3/2}) - E(2P_{1/2}) = -mc^2\,\frac{\alpha^4}{16}\left(\frac18 - \frac58\right) = \frac{mc^2\alpha^4}{32}.
$$

The $\alpha^2$ term cancels, and so does the $3/(4n)$ part, because both levels share $n$. The splitting at this order is $mc^2\alpha^4/32$, with $m$ replaced by the reduced mass $\mu$ (A16b.1): $\mu c^2\alpha^4/32 = 10\,943.32$ MHz $= 0.3650300\ \mathrm{cm^{-1}}$.

The exact Dirac value with $\mu$, from the closed form, is $0.3650421\ \mathrm{cm^{-1}}$ (10 943.69 MHz). The two differ by $1.2 \times 10^{-5}\ \mathrm{cm^{-1}}$, a relative $3.3 \times 10^{-5}$. That relative difference is of order $\alpha^2$ ($\alpha^2 = 5.3 \times 10^{-5}$), so it is the next order in $\alpha$, which this tier does not expand. The code computes the exact closed form; the expansion is the check.

## The residual budget

The table reads each term in the splitting $2P_{3/2} - 2P_{1/2}$ against NIST's $0.3658881\ \mathrm{cm^{-1}}$. Its standard uncertainty is $5 \times 10^{-7}\ \mathrm{cm^{-1}}$, or 14.99 kHz, from the two level uncertainties the ASD prints ($3 \times 10^{-7}$ and $4 \times 10^{-7}\ \mathrm{cm^{-1}}$) added in quadrature; their correlation is not printed, so this is an estimate. The residual is the theory less NIST. Three agree within the standard uncertainty; five disagree.

| Theory | Splitting | Residual against NIST | In standard uncertainties |
|---|---|---|---|
| Schrödinger (Tier 14b, A14b.3) | 0 $\mathrm{cm^{-1}}$ | −10 969.05 MHz | $-7.3 \times 10^5\,\sigma$ |
| Dirac, with $\mu$ (A16b.1) | 0.3650421 $\mathrm{cm^{-1}}$ = 10 943.69 MHz | −25.361 MHz (−8.46 × 10⁻⁴ $\mathrm{cm^{-1}}$) | −1692 σ |
| Dirac plus $a_e$ (A16b.3) | 0.3658878 $\mathrm{cm^{-1}}$ = 10 969.04 MHz | −7.9 kHz (−2.6 × 10⁻⁷ $\mathrm{cm^{-1}}$) | −0.53 σ |

The Dirac residual of −25.361 MHz comes from the electron's magnetic anomaly, $a_e = 1.15965 \times 10^{-3}$ (Fan, Myers, Sukra and Gabrielse 2023, Tier 0's record `G_FACTOR_ANOMALY`, read by Tiers 16b and 17b alike). The Dirac equation gives $g_s = 2$ exactly, and $a_e$ is the measured departure from that value; the equation itself is sound at this order. The anomaly accounts for 25.353 MHz of the 25.361 MHz. What is left, −7.9 kHz, is of the size the outside terms are expected to have: the recoil and radiative terms that A16b.1 and A16b.3 bound, of scale $\alpha(Z\alpha)^6\,mc^2/n^3 = 5.7 \times 10^{-7}\ \mathrm{cm^{-1}}$ (17 kHz) at $n = 2$, and the recoil scale $(m/M)^2\alpha^4\,mc^2 = 3.5 \times 10^{-6}\ \mathrm{cm^{-1}}$ (104 kHz). The check in `check_recoil_scale` refuses any residual beyond their sum.

The run [HYDROGEN_RESIDUAL_BUDGET](preset:HYDROGEN_RESIDUAL_BUDGET) reads this table one line at a time, with each line's figure from the engine. The reader sees the −25.361 MHz of Dirac's residual, then the anomaly's +25.353 MHz take it to −7.9 kHz, which is −0.53 standard uncertainties and inside the recoil and QED scales of 104 kHz and 17 kHz.

## The anomaly's factor on the spin–orbit term

The Pauli reduction of the Dirac equation to order $(v/c)^2$ has, for the electron in a central potential $V(r)$, the spin–orbit term

$$
H_{\mathrm{so}} = (g_s - 1)\,\frac{1}{2m^2c^2}\,\frac{1}{r}\frac{dV}{dr}\,\mathbf{L}\cdot\mathbf{S},
$$

with $g_s$ the electron's g-factor. The factor $g_s/2$ comes from the electron's magnetic moment in the field of its own motion, and $-1/2$ from Thomas precession, so the two add to $(g_s - 1)/2$. With Dirac's $g_s = 2$ the factor is 1. With $g_s = 2(1 + a_e)$ it is $1 + 2a_e$.

For the Coulomb potential, $V = -\alpha\hbar c/r$, so $(1/r)(dV/dr) = \alpha\hbar c/r^3$. For $l = 1$, the expectation value of $1/r^3$ is $1/(n^3 l(l + 1/2)(l + 1)\,a^3) = 1/(24\,a^3)$ at $n = 2$, with the Bohr radius $a = \hbar/(\mu c\alpha)$. The orbit's $\mathbf{L}\cdot\mathbf{S}$ differs between $j = 3/2$ and $j = 1/2$ by $(3/2)\hbar^2$. The spin–orbit splitting is then

$$
(g_s - 1)\,\frac{\alpha^4\mu^3c^2}{32\,m^2},
$$

which is $\mu c^2\alpha^4/32$ for $g_s = 2$ with $\mu \approx m$. The anomaly's factor $2a_e$ on the term adds

$$
\frac{a_e\,\alpha^4\mu^3c^2}{16\,m^2} = 25.353\ \mathrm{MHz}.
$$

At $l = 1$ the other two terms of the Pauli reduction do not split the doublet: the relativistic kinetic correction depends on $n$ and $l$ alone, and the Darwin term acts only on states with $l = 0$. The whole order-$\alpha^4$ splitting of $2P$ is the spin–orbit term's, so the anomaly's $2a_e$ is the entire anomaly correction at this order.

The same factor, scaled by $8/n^3$, gives the $n = 3$ doublet its anomaly of 7.512 MHz. The run [HYDROGEN_FINE_STRUCTURE](preset:HYDROGEN_FINE_STRUCTURE) shows Dirac plus $a_e$ at $n = 3$ at 3250.090 MHz, 9.9 kHz above the ASD's 3P levels. The reader sees that row marked undecided, since the lines query prints no uncertainty for those levels.

## The Lamb shift

In Dirac's levels, $2S_{1/2}$ and $2P_{1/2}$ are one level: both have $n = 2$ and $j = 1/2$, and $E_{nj}$ does not depend on $l$ (A16b.2). The Dirac part of $2S_{1/2} - 2P_{1/2}$ is therefore exactly zero.

The measured shift is 1057.845 MHz (Lundeen and Pipkin 1981, as CODATA quotes it, 1057.845(9) MHz). Lamb and Retherford (1947) found it by microwave methods in 1947, the first measurement that the 2S and 2P levels differ. The ASD's levels give $2S_{1/2} - 2P_{1/2} = 0.0352860\ \mathrm{cm^{-1}} = 1057.847$ MHz, within 0.24 of the measurement's uncertainty.

The residual is the whole shift, 1057.845 MHz: Dirac's levels cannot give it. The radiative corrections (the electron's self-energy and the vacuum polarisation) shift the s states more than the p states, and they are not in the Dirac equation. They are Tier 17b's work, and `lamb_residual_mhz` holds the residual until then.

The run [LAMB_SHIFT_RESIDUAL](preset:LAMB_SHIFT_RESIDUAL) shows Dirac's zero beside the measured 1057.845 MHz and the ASD's 1057.847 MHz. The reader sees both rows marked "disagrees", at 117 538 and 117 620 standard uncertainties, and the ASD's value 0.24 standard uncertainties from the measurement.

## Literature

Sommerfeld, A., 1916, Zur Quantentheorie der Spektrallinien, Annalen der Physik 356, 1–94, doi:10.1002/andp.19163561702 (checked against Crossref).

Dirac, P. A. M., 1928, The quantum theory of the electron, Proceedings of the Royal Society A 117, 610, doi:10.1098/rspa.1928.0023 (checked against Crossref).

Lamb, W. E. and Retherford, R. C., 1947, Fine structure of the hydrogen atom by a microwave method, Physical Review 72, 241–243, doi:10.1103/PhysRev.72.241 (checked against Crossref).

Lundeen, S. R. and Pipkin, F. M., 1981, Measurement of the Lamb shift in hydrogen, n = 2, Physical Review Letters 46, 232–235, doi:10.1103/PhysRevLett.46.232 (checked against Crossref; the value is as CODATA quotes it, the text not read).

Kramida, A., 2010, A critical compilation of experimental data on spectral lines and energy levels of hydrogen, deuterium, and tritium, Atomic Data and Nuclear Data Tables 96, 586–644, doi:10.1016/j.adt.2010.05.001 (checked against Crossref); NIST Atomic Spectra Database, version 5.12, H I.

Eides, M. I., Grotch, H. and Shelyuto, V. A., 2001, Physics Reports 342, 63 (the recoil and radiative scales; the DOI was not checked).

Tiesinga, E. et al., 2021, CODATA recommended values of the fundamental physical constants: 2018, Reviews of Modern Physics 93, 025010 (the DOI was not checked).

## What is not in the tier

The recoil coefficient beyond the reduced mass, the radiative corrections (the Lamb shift and the $\alpha(Z\alpha)^6$ terms), the hyperfine structure, and the derivation of $a_e$ are not in Tier 16b. The assumptions that bound them are A16b.1 (reduced mass, recoil bounded), A16b.2 (levels depend on $n$ and $j$ alone) and A16b.3 (the anomaly at leading order, as measured). Their registry is `engine/tier16b_fine_structure/assumptions.py`; Tier 16a's four assumptions are registered beside them in `docs/ASSUMPTIONS.md`.
