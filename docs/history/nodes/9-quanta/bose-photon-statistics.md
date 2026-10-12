---
id: bose-photon-statistics
title: Bose's count of light quanta in 1924, and Einstein's ideal gas of 1924 to 1925
lanes: [9, 5]
regions: [india, europe]
start: 1924
start_uncertainty: 0
end: 1925
end_uncertainty: 0
kind: theory
worldview: no
edges:
- builds-on: planck-radiation-law
- builds-on: light-quanta
- builds-on: boltzmann-statistical-mechanics
- transmitted-to: bose-einstein-statistics
tiers: []
chapters: []
status: survey
---

# Bose's count of light quanta in 1924, and Einstein's ideal gas of 1924 to 1925

This node covers the derivation and its first extension. The later career of the statistics, the condensate and its
experiments are told in the node bose-einstein-statistics.

## Bose's letter and paper

Satyendra Nath Bose wrote to Albert Einstein on 4 June 1924, asking him to translate and forward a paper on the
hypothesis of light quanta that was enclosed with the letter (Enric Pérez, 2010, Table 1 and p. 6). Einstein
translated it and sent it to the Zeitschrift für Physik. The journal received it about 2 July 1924, and it was
published in December 1924 (Pérez, Table 1). The Crossref record gives the title "Plancks Gesetz und
Lichtquantenhypothese", volume 26, pages 178 to 181, issued December 1924 (checked through the DOI). Pérez reports that
the editors of the Philosophical Magazine had earlier rejected the manuscript, citing two accounts (Blanpied 1972 and
Wali 2006) that were not opened here (unverified).

Einstein's footnote to the published paper, as Pérez quotes it from page 181 of the paper, reads: "In my opinion
Bose's derivation of the Planck formula signifies an important advance. The method used also yields the quantum theory
of the ideal gas, as I will work out in detail elsewhere." Pérez gives the German original and this translation. Bose's
own text was not opened in full. The publisher's page shows only a fragment, which says that the quanta of a
macroscopically defined radiation distributed among these cells give the entropy and so all the thermodynamic
properties of the radiation; the start of the sentence is not visible there (unverified in its full form).

## The count, in Bose's terms

The mode count was the first part of Planck's law that Bose's paper derived in a new way. Pérez (pp. 6 to 7) states
the point: Bose's paper gives, for the first time, the factor 8πν²V dν / c³ starting from the quantisation of energy,
as the number of cells for frequencies between ν and ν + dν, and the number of modes of the field in wave terms. The
prefactor had been derived before only classically. Einstein's own remark of 1916, which Pérez quotes, said that the
constant needed an exact theory of electrodynamic and mechanical processes, and used Rayleigh's limit of high
temperatures in the meantime.

Bose divided the six-dimensional phase space of a light quantum into cells of volume h³. He then calculated the
probability of a macroscopic state, taking as a microstate only the number of quanta in each cell, and not which
quanta were in which cell (Pérez, p. 7). Pérez's summary is that Bose used the orthodox methods inherited from
Boltzmann, applied to this counting. The change from the counting of distinct quanta to the counting of numbers per
cell is the step that Einstein's extension used, as Pérez's account shows.

In modern notation (derived here from the count alone), the number of ways to place N indistinguishable quanta
in A cells is

W = (N + A − 1)! / (N! (A − 1)!).

Maximising the entropy k log W at fixed energy, with the number of quanta free, gives a mean occupation
1 / (e^{hν/kT} − 1) per cell. Multiplied by the cell count 8πν²V dν / c³, it gives the energy density of Planck's
law, which is Pérez's equation 2. The freedom in the number of quanta is the reason the photon's chemical potential is
zero; that step is derived here and is not in Pérez's text.

## Einstein's ideal gas, 1924 to 1925

Einstein applied the same method to a gas of atoms with a fixed number of particles, which Pérez calls the quantum
theory of the monatomic ideal gas (QTMIG). Pérez's Table 1 gives the sequence of its three papers. The first was
presented to the Prussian Academy of Sciences on 10 July 1924 and published on 20 September 1924. The second was signed
in December 1924, presented on 8 January 1925 and published on 9 February 1925. The third was presented on 29 January
1925 and published on 5 March 1925. Einstein's three papers were not read here, so the details below rest on
Pérez's account and on the derivation given in modern form.

With the number of atoms fixed, a chemical potential μ enters, and the mean occupation of a state of energy ε is
(derived here)

n(ε) = 1 / (e^{(ε − μ)/kT} − 1), with μ ≤ 0.

Pérez describes Einstein's "initial success in extending Bose's results" and the prediction of what came to be called
the Bose–Einstein condensation. The third paper, Pérez notes, omits any combinatorial argument and deduces the
distribution of kinetic energy from macroscopic properties. The condensation itself, and the figure for the critical
temperature that follows from the uniform gas, are in the node bose-einstein-statistics, and are not repeated here.

## Due to Bose

Pérez writes that Bose's discovery is nowadays presented mostly as "a striking example of serendipity", because its
author was not fully aware of the significance of the step he was taking. Pérez disputes that reading for Einstein,
whose quick translation and footnote show that he saw the method's reach. The paper itself contains the mode count
from the quantum, the cell of volume h³, and the counting of quanta per cell, all of which Einstein's extension used.
Whether Bose understood his departure from Boltzmann's counting, and how far the credit for the statistics should be
shared, is a debate that the literature conducts in English and Bengali sources; the Bengali and Indian side was not
opened here (unverified).

## Sources

- S. N. Bose, "Plancks Gesetz und Lichtquantenhypothese", Zeitschrift für Physik 26 (1924), pp. 178 to 181, record
  (Crossref): [https://doi.org/10.1007/BF01327326](https://doi.org/10.1007/BF01327326)
- Publisher page for the same paper, read for the fragment of its text and its bibliographic details:
  [https://link.springer.com/article/10.1007/BF01327326](https://link.springer.com/article/10.1007/BF01327326)
- Enric Pérez, "Einstein's quantum theory of the monatomic ideal gas: non-statistical arguments for a new statistics",
  arXiv:1004.5567 (2010), full text, read for the chronology of 1924 and 1925, Einstein's footnote, Bose's cells and
  the formula of the black-body law: [https://arxiv.org/pdf/1004.5567](https://arxiv.org/pdf/1004.5567)
