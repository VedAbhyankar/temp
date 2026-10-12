---
id: bose-einstein-statistics
title: Bose–Einstein statistics and the condensate
lanes: [9, 5]
regions: [india, europe]
start: 1924
start_uncertainty: 0
end: 1995
end_uncertainty: 0
kind: paradigm
worldview: no
edges:
- builds-on: planck-radiation-law
- builds-on: light-quanta
- builds-on: boltzmann-statistical-mechanics
- transmitted-to: quantum-mechanics
- transmitted-to: superfluidity
tiers: [12, 14d]
chapters: []
status: survey
---

# Bose–Einstein statistics and the condensate

## Bose's letter and paper

Satyendra Nath Bose taught physics at the University of Dacca in 1924 [unverified: no biography was opened]. He wrote
to Albert Einstein on 4 June 1924, asking him to translate and forward an enclosed paper on the hypothesis of light
quanta (Pérez 2010, Table 1 and p. 6). Einstein translated it and sent it to the *Zeitschrift für Physik*, which
received it about 2 July 1924 and published it in December 1924 as "Plancks Gesetz und Lichtquantenhypothese",
volume 26, pages 178 to 181 (Pérez, Table 1; title, volume, pages and issue month checked through Crossref).

Einstein's footnote to the published paper, as Pérez quotes it from page 181 with the German original, reads: "In my
opinion Bose's derivation of the Planck formula signifies an important advance. The method used also yields the
quantum theory of the ideal gas, as I will work out in detail elsewhere." Bose's own text was not opened in full. The
publisher's page shows a fragment, which says that the quanta of a macroscopically defined radiation distributed
among these cells give the entropy and so all the thermodynamic properties of the radiation; the start of the
sentence is not visible there (unverified in its full form).

The node is the counting rule that paper introduced, its extension by Einstein to a gas of atoms and the
condensation he predicted from it, the counterpart rule for particles that exclude one another, and the seventy
years to the condensate's production in 1995.

## The problem: Planck's law without classical electrodynamics

Planck's law of 1900 [unverified: Planck's paper was not opened here; the formula is the standard one, and the node
planck-radiation-law surveys it] gives the energy density of radiation per unit frequency,

u(ν, T) = (8πhν³ / c³) · 1 / (e^{hν/kT} − 1).

Every derivation before Bose's had two parts. The factor 8πν²/c³, the number of modes of the field per unit volume
and frequency, came from classical electrodynamics: standing waves in a cavity, with two polarisations. The factor
hν/(e^{hν/kT} − 1), the mean energy of each mode, came from a quantum hypothesis. Pérez (pp. 6 to 7) quotes
Einstein's remark of 1916 that the prefactor needed an exact theory of electrodynamic and mechanical processes, and
that Rayleigh's limit of high temperatures served in the meantime. Einstein's light quanta of 1905 treated
radiation as particles for some purposes, but the mode count still came from waves.

## The count, in Bose's terms

Pérez (pp. 6 to 7) states the point of the paper: it gives, for the first time, the factor 8πν²V dν / c³ starting
from the quantisation of energy, as the number of cells for frequencies between ν and ν + dν. Bose divided the
six-dimensional phase space of a light quantum into cells of volume h³. In modern form (derived here), a quantum of
frequency ν has momentum p = hν/c; the phase-space volume V · 4πp² dp, divided by h³ and doubled for the two states
of polarisation, gives the number of cells

A = 2 · V · 4πp² dp / h³ = 8πVν² dν / c³,

the mode count recovered with no reference to waves. Bose then calculated the probability of a macroscopic state,
taking as a microstate only the number of quanta in each cell, and not which quanta were in which cell (Pérez,
p. 7). Pérez's summary is that Bose used the orthodox methods inherited from Boltzmann, applied to this counting.
The change from counting distinct quanta to counting numbers per cell is the step that Einstein's extension used.

In modern notation (derived here from the count alone), the number of ways to place N indistinguishable quanta in A
cells is

W = (N + A − 1)! / (N! (A − 1)!).

Maximising the entropy k ln W at fixed energy, with the number of quanta free, gives a mean occupation
1/(e^{hν/kT} − 1) per cell; multiplied by the cell count, it gives the energy density of Planck's law, Pérez's
equation 2. The freedom in the number of quanta is why the chemical potential of photons is zero; that step is
derived here and is not in Pérez's text.

## Einstein's gas of atoms and the condensation

Einstein applied the same method to a gas of atoms with a fixed number of particles, the quantum theory of the
monatomic ideal gas, in three papers to the Prussian Academy. Pérez's Table 1 gives the sequence: the first
presented on 10 July 1924 and published on 20 September 1924; the second signed in December 1924, presented on
8 January 1925 and published on 9 February 1925; the third presented on 29 January 1925 and published on 5 March
1925 (the first two reprinted in *Akademie-Vorträge*, pp. 237–257, checked through Crossref). Pérez notes that the
third paper omits any combinatorial argument and deduces the distribution of kinetic energy from macroscopic
properties. With N fixed a chemical potential μ enters [unverified: the 1924 and 1925 texts were not opened; the
formulas below are derived here in modern notation], and the mean occupation of a state of energy ε becomes

n(ε) = 1 / (e^{(ε − μ)/kT} − 1), with μ ≤ 0.

The derivation of the condensation, in modern form, runs as follows. The number of atoms in excited states of a box
of volume V is at most its value at μ = 0:

N_exc ≤ V (2πmkT/h²)^{3/2} ζ(3/2), ζ(3/2) = 2.612.

Below the temperature at which this bound equals N, the remaining atoms must occupy the lowest state. Writing
λ = h / √(2πmkT) for the thermal de Broglie wavelength and n = N/V, the condition is n λ³ = ζ(3/2), so

T_c = (2πħ² / (m k)) · (n / 2.612)^{2/3}.

Einstein called the macroscopic occupation of the lowest state a condensation without attractive forces
[unverified: the phrase in the 1925 paper was not re-opened]; Pérez describes his "initial success in extending
Bose's results" and the prediction of what came to be called Bose–Einstein condensation.

## Indistinguishability given physical standing

Bose's count was a counting rule. Its consequence is a physical claim: two quanta of the same kind and state are not
two arrangements but one, so that exchanging them changes nothing. This is a mathematical quantity, a way of
weighting configurations, given physical standing because it reproduced Planck's law; the warrant at first was the
fit to one curve. The evidence later separated the rule from its origin. Quantum mechanics gave it a basis in the
symmetry of the wave function under exchange; the condensates of 1995 tested its strongest prediction, a
macroscopic population of one state, in a gas of atoms.

## Fermi and Dirac's counterpart

In 1926 Enrico Fermi, at Florence [unverified], quantised the ideal monatomic gas with Pauli's exclusion principle: no more than
one particle per state [unverified: only the title and pages were opened] (Fermi 1926, *Zeitschrift für Physik* 36, pp. 902–912). Paul Dirac, at Cambridge [unverified], derived the
same statistics and its counterpart from the symmetry of wave functions in "On the theory of quantum mechanics"
(Dirac 1926, *Proceedings of the Royal Society* A 112, pp. 661–677): wave functions symmetric under exchange give
Bose's count, antisymmetric ones give occupation 1/(e^{(ε − μ)/kT} + 1). The abstract of Dirac's paper, opened
through Crossref, frames the work as extending the new mechanics to systems of more than one electron.

## London and helium II

Liquid helium below 2.17 K, helium II, flows without measurable viscosity through narrow channels [unverified: no source on helium II's λ point or flow was opened]. In 1938 Fritz
London proposed that the λ transition of helium is Bose–Einstein condensation, modified by the interactions of a
liquid (London 1938, *Nature* 141, pp. 643–644, "The λ-Phenomenon of Liquid Helium and the Bose-Einstein
Degeneracy"; title and pages checked through Crossref). The ideal-gas formula above, with helium's liquid density
0.145 g/cm³ (n = 2.18 × 10²⁸ m⁻³) and m = 4.0026 u, gives T_c = 3.13 K, against the observed λ point of 2.17 K
[unverified: the 0.145 g/cm³ density and the figure London himself printed were not re-opened]. The agreement in
order of magnitude was London's argument; the factor of 1.4 is the measure of the interactions the ideal gas leaves
out.

## The condensate of 1995

At JILA in Boulder [unverified: affiliation not opened], Mike Anderson, Jason Ensher, Michael Matthews, Carl Wieman and Eric Cornell cooled rubidium-87
atoms "confined by magnetic fields and evaporatively cooled" (abstract). In their abstract, "the condensate fraction first
appeared near a temperature of 170 nanokelvin and a number density of 2.5 × 10¹² per cubic centimeter and could be
preserved for more than 15 seconds", with three signatures: a narrow peak at zero velocity on top of a broad thermal
distribution, an abrupt rise of the peak's fraction as the temperature fell, and an anisotropic velocity distribution
in the peak, that of the trap's ground state (Anderson et al. 1995, *Science* 269, pp. 198–201). Wolfgang
Ketterle's group at MIT [unverified: affiliation not opened] reported condensation in sodium in November 1995 (Davis et al. 1995, *Physical Review
Letters* 75, pp. 3969–3973), and Randall Hulet's group at Rice [unverified: affiliation not opened] reported evidence for lithium-7 [unverified: the element is not in the title opened], whose interactions
are attractive (Bradley et al. 1995, *Physical Review Letters* 75, pp. 1687–1690). The atom numbers of the sodium
condensates are not given here because the paper's abstract was not opened.

The abstract assigns both figures to one stage, the onset: "the condensate fraction first appeared near a
temperature of 170 nanokelvin and a number density of 2.5 × 10¹² per cubic centimeter". It names no density for the
condensate's peak or for the cloud before evaporation. The uniform-gas criterion applied to the two onset figures
does not close. With n = 2.5 × 10¹⁸ m⁻³ and T = 170 nK, λ = h/√(2πmkT) = 0.454 μm and nλ³ = 0.23, a factor of 11
below 2.612; the uniform formula at that density gives T_c = 34 nK, and at 170 nK it requires n = 2.8 × 10¹³ cm⁻³.
In a harmonic trap the criterion for the whole cloud becomes kT_c = ħω̄ (N/ζ(3))^{1/3}, with ζ(3) = 1.202, but the
local condition at the centre stays n(0)λ³ = 2.612, so the trap does not remove the factor of 11. The abstract
alone cannot say whether its density is a mean over the cloud or the peak, or what uncertainty it carries; the
paper's body, which would say, was not opened [unverified: the meaning and uncertainty of the 2.5 × 10¹² cm⁻³
figure]. The plain statement is that the published onset figures, taken as a peak density, give a phase-space
density of 0.23 where the ideal-gas theory requires 2.612. Cornell, Wieman and Ketterle shared the 2001
Nobel Prize in Physics [unverified: the Nobel announcement was not opened].

## Historiography

Bose's recognition is its own debate. Pérez reports that the editors of the *Philosophical
Magazine* had rejected the manuscript before Bose sent it to Einstein, citing Blanpied (1972) and Wali (2006), which
were not opened here [unverified]. Pérez writes that the discovery is mostly presented as "a striking example of
serendipity", its author unaware of the step he was taking, and disputes that reading for Einstein, whose quick
translation and footnote show that he saw the method's reach; the statistics carries both names, and the particles that obey it are
called bosons, a name Dirac proposed [unverified]; Bose received no Nobel Prize. Indian historians and physicists have
argued that the derivation's novelty, the counting of indistinguishable quanta, was Bose's and that Einstein's
extension to atoms took the larger share of the credit; others note that Bose did not himself claim
indistinguishability as a principle and that the physical reading came from Einstein and later from quantum
mechanics. The second question is what Bose understood his count to mean, and whether he saw its departure from
Boltzmann's statistics. The literature is written mostly in English from European sources; the Dacca side, the
university, its library and Bose's correspondence in Bengali, is thinly covered [unverified: no secondary work on
Bose's recognition was opened in this sprint].

## In the engine and the book

Tier 12's statistical mechanics realises the counting: a simulation can place N quanta among A cells by the three
rules (distinguishable, Bose's, exclusion) and show the occupation curves that result, with Planck's law recovered
from Bose's. Tier 14d's quantum gases realise the condensation: an ideal gas in a box or a harmonic trap with the
ground-state fraction 1 − (T/T_c)^{3/2} read from the run, set beside helium's λ point and the JILA figures above,
with the mismatch of the uniform criterion shown. No chapter of the book tells the node yet.

## Sources

### Primary sources

- S. N. Bose, "Plancks Gesetz und Lichtquantenhypothese", *Zeitschrift für Physik* 26 (1924): 178–181,
  <https://doi.org/10.1007/BF01327326>
- A. Einstein, "Quantentheorie des einatomigen idealen Gases", *Sitzungsberichte der Preußischen Akademie der
  Wissenschaften* (1924), and "Zweite Abhandlung" (1925); reprinted in *Albert Einstein: Akademie-Vorträge*
  (Weinheim: Wiley-VCH, 2005), pp. 237–244 and 245–257, <https://doi.org/10.1002/3527608958.ch27>,
  <https://doi.org/10.1002/3527608958.ch28>
- E. Fermi, "Zur Quantelung des idealen einatomigen Gases", *Zeitschrift für Physik* 36 (1926): 902–912,
  <https://doi.org/10.1007/BF01400221>
- P. A. M. Dirac, "On the theory of quantum mechanics", *Proceedings of the Royal Society of London A* 112 (1926):
  661–677, <https://doi.org/10.1098/rspa.1926.0133>
- F. London, "The λ-Phenomenon of Liquid Helium and the Bose-Einstein Degeneracy", *Nature* 141 (1938): 643–644,
  <https://doi.org/10.1038/141643a0>
- M. H. Anderson, J. R. Ensher, M. R. Matthews, C. E. Wieman and E. A. Cornell, "Observation of Bose-Einstein
  Condensation in a Dilute Atomic Vapor", *Science* 269 (1995): 198–201,
  <https://doi.org/10.1126/science.269.5221.198>
- K. B. Davis, M.-O. Mewes, M. R. Andrews, N. J. van Druten et al., "Bose-Einstein Condensation in a Gas of Sodium
  Atoms", *Physical Review Letters* 75 (1995): 3969–3973, <https://doi.org/10.1103/PhysRevLett.75.3969>
- C. C. Bradley, C. A. Sackett, J. J. Tollett and R. G. Hulet, "Evidence of Bose-Einstein Condensation in an Atomic
  Gas with Attractive Interactions", *Physical Review Letters* 75 (1995): 1687–1690,
  <https://doi.org/10.1103/PhysRevLett.75.1687>

- Publisher page for Bose's paper, read for the fragment of its text and its bibliographic details:
  <https://link.springer.com/article/10.1007/BF01327326>

### Secondary scholarship

- E. Pérez, "Einstein's quantum theory of the monatomic ideal gas: non-statistical arguments for a new statistics",
  arXiv:1004.5567 (2010), full text, read for the chronology of 1924 and 1925, Einstein's footnote, Bose's cells and
  the formula of the black-body law: <https://arxiv.org/pdf/1004.5567>

### Constants

- CODATA 2018 values of ħ, k and the atomic mass constant, NIST: <https://physics.nist.gov/cuu/Constants/>
