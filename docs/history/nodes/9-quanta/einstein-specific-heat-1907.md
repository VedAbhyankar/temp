---
id: einstein-specific-heat-1907
title: Einstein's quantum theory of the specific heat of solids, 1907
lanes: [9, 5]
regions: [europe]
start: 1907
start_uncertainty: 0
end: 1912
end_uncertainty: 1
kind: theory
worldview: no
edges:
- builds-on: planck-radiation-law
- builds-on: light-quanta
- builds-on: boltzmann-statistical-mechanics
- parallel: bohr-atom-1913
tiers: []
chapters: []
status: survey
---

# Einstein's quantum theory of the specific heat of solids, 1907

## The problem: heat capacity at low temperature

The heat capacity of a body is the heat needed to raise its temperature by one degree. Near room temperature the molar heat capacity of most solid elements was found to be about three times the gas constant R, the rule of Dulong and Petit of 1819 (unverified: the 1819 paper was not opened). Classical statistical mechanics gives the same value from equipartition. A solid of N atoms, each vibrating about its place in three directions, has 3N oscillating degrees of freedom, and each carries a mean energy kT, so the energy is 3NkT and the molar heat capacity is 3R (derived here from equipartition, as the classical account states it). The disagreement lies at low temperature, where measured heat capacities of solids fall below 3R (unverified: the low-temperature data were not read here). That fall was the anomaly the 1907 paper set out to explain.

## Einstein's step

Einstein's paper "Die Plancksche Theorie der Strahlung und die Theorie der spezifischen Wärme" was printed in the Annalen der Physik in 1907. The Crossref record gives volume 327, pages 180 to 190, issued 1907. A reprint in the Annalen's 2005 centenary issue carries the bracket "AdP 22, 180 (1907)", which gives the same first page in the fourth series (Crossref record, opened). The paper's text was not opened, so the content below is (unverified) where it is attributed to the paper.

The argument, as the literature reports it, treats each atom of a solid as an independent oscillator of one frequency ν, and takes the energy of each oscillator to be quantised in steps of hν, as Planck had taken it for the oscillators of the cavity walls (unverified in its wording). The mean energy of such an oscillator is then the Planck form E = hν / (e^{hν/kT} − 1) (unverified as Einstein's own form; it is the second factor of the law in the node planck-radiation-law).

Given that mean energy, the heat capacity follows by differentiation. Write x = hν/kT, let N_A be the Avogadro constant and R = N_A k. One mole has 3N_A oscillators, so its energy is U = 3N_A hν / (e^x − 1). Since dx/dT = −x/T and d/dx of 1/(e^x − 1) is −e^x / (e^x − 1)², the derivative is

C = dU/dT = 3R · x² e^x / (e^x − 1)²

(derived here). Two limits follow from the formula.

- High temperature, x going to 0: e^x / (e^x − 1)² tends to 1/x², so C tends to 3R, the Dulong and Petit value (derived here).
- Low temperature, x growing without bound: C tends to 3R x² e^{−x}, which falls to zero exponentially (derived here).

The formula therefore returns the classical value where the classical value was measured, and it predicts the fall at low temperature.

## What the model assumed, and its limit

The model gives every atom the same frequency ν, and that one value fixes the temperature at which the heat capacity leaves 3R. The measured low-temperature fall is a power law in T and not an exponential (unverified: the measured exponent was not read here). Debye's treatment of 1912, which gives the oscillators a continuous spectrum of frequencies up to a cut-off, reproduces a power law (unverified: Debye's paper was not opened). The single frequency is therefore the first simplification that later work had to remove. The model keeps its form as the limit of a solid whose atoms share one frequency.

The classical limit is a statement of the same kind as the one the radiation law gives. When hν is small against kT, the mean energy tends to kT and the heat capacity to 3R, so the quantum model returns the classical result where quanta are small (derived here).

## Place in the history of the quantum

Einstein's paper applied to matter the quantisation that Planck's black-body law had applied to radiation. The paper of 1905 on light quanta (light-quanta) took the energy of the radiation field in quanta. The paper of 1907 took the energy of the atoms of a solid in quanta. The two uses have the same form and differ in what is quantised (derived here from the two expressions). Whether the paper is the first application of the quantum to matter, as the historiography usually says, was not checked against the sources here (unverified).

Measurements of the specific heat of solids at low temperature, made by Nernst and his group around 1911, were read in the literature as support for the form of the Einstein function (unverified: not opened). The paper was corrected in the same volume, and Crossref records the correction at page 800 (opened as a record; its text was not read).

## Sources

- Albert Einstein, "Die Plancksche Theorie der Strahlung und die Theorie der spezifischen Wärme", Annalen der Physik 327 (1907), pp. 180 to 190, Crossref record read through the Crossref API: [https://doi.org/10.1002/andp.19063270110](https://doi.org/10.1002/andp.19063270110). The DOI page itself did not load through the proxy.
- The same paper, reprinted in the Annalen der Physik 517 (2005), pp. 280 to 291, Crossref record: [https://doi.org/10.1002/andp.2005517s120](https://doi.org/10.1002/andp.2005517s120)
- Einstein's correction to the paper, Annalen der Physik 327 (1907), p. 800, Crossref record: [https://doi.org/10.1002/andp.19073270415](https://doi.org/10.1002/andp.19073270415)
