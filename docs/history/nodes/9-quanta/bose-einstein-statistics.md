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
- builds-on: planck-quantum-hypothesis
- builds-on: einstein-light-quanta
- builds-on: boltzmann-statistical-mechanics
- transmitted-to: fermi-dirac-statistics
- transmitted-to: quantum-mechanics
- transmitted-to: superfluidity
tiers: [12, 14d]
chapters: []
status: survey
---

# Bose–Einstein statistics and the condensate

## A derivation from Dacca

Satyendra Nath Bose taught physics at the University of Dacca in 1924 [unverified: no biography was opened]. He wrote a short paper deriving Planck's law
of black-body radiation, sent it to Albert Einstein in Berlin with a letter asking him to arrange its publication,
and Einstein translated it into German [unverified: the printed byline was not opened] and placed it in the *Zeitschrift für Physik*, where it appeared in December
1924 as "Plancks Gesetz und Lichtquantenhypothese" (Bose 1924, vol. 26, pp. 178–181; title, volume, pages and
issue month checked through Crossref). The letter's date, 4 June 1924, and Einstein's translator's note praising the
derivation as an important advance are reported in the secondary literature [unverified: neither the letter nor the
printed note was opened in this sprint].

The node is the counting rule that paper introduced, its extension by Einstein to a gas of atoms and the
condensation he predicted from it, the counterpart rule for particles that exclude one another, and the seventy
years to the condensate's production in 1995.

## The problem: Planck's law without classical electrodynamics

Planck's law of 1900 [unverified: Planck's paper was not opened; the formula is the standard one] gives the energy density of radiation per unit frequency,

u(ν, T) = (8πhν³ / c³) · 1 / (e^{hν/kT} − 1).

Every derivation before Bose's had two parts. The factor 8πν²/c³, the number of modes of the field per unit volume
and frequency, came from classical electrodynamics: standing waves in a cavity, with two polarisations. The factor
hν/(e^{hν/kT} − 1), the mean energy of each mode, came from a quantum hypothesis. Einstein's light quanta of 1905
treated radiation as particles for some purposes, but the mode count still came from waves. The derivation mixed two
pictures.

## The counting in its own form

Bose counted the states of a light quantum directly in phase space. A quantum of frequency ν has momentum p = hν/c.
The phase-space volume of quanta in a volume V with momentum between p and p + dp is V · 4πp² dp; divided into cells
of volume h³, and doubled for the two states of polarisation, it gives the number of cells

A = 2 · V · 4πp² dp / h³ = 8πVν² dν / c³,

the mode count recovered with no reference to waves. The step that departed from Boltzmann's statistics came next.
Bose did not ask how many ways distinct quanta could be placed in the cells; he asked how many quanta each cell holds,
and counted the arrangements as the numbers p₀, p₁, p₂, … of cells holding 0, 1, 2, … quanta [unverified: Bose's text was not opened (Springer and archive.org gave no full text); the notation is as reported, and the counting below is derived here]. In modern language,
the count for N quanta among A cells is

W = (N + A − 1)! / (N! (A − 1)!),

the number of ways to distribute indistinguishable objects. Maximising ln W under fixed total energy, with the
number of quanta left free, gives a mean occupation 1/(e^{hν/kT} − 1) per cell, and with the cell count above,
Planck's law. The free number of quanta is why the chemical potential of photons is zero.

## Einstein's gas of atoms and the condensation

Einstein applied the same count to atoms of mass m, whose number is fixed, in two papers to the Prussian Academy:
"Quantentheorie des einatomigen idealen Gases" (1924) and its second part (1925) (Einstein 1924, 1925; reprinted in
*Akademie-Vorträge*, pp. 237–257, checked through Crossref). With N fixed a chemical potential μ enters [unverified: the 1924 and 1925 texts were not opened; the formulas below are derived here in modern notation], and the mean
occupation of a state of energy ε becomes

n(ε) = 1 / (e^{(ε − μ)/kT} − 1), with μ ≤ 0.

The derivation of the condensation, in modern form, runs as follows. The number of atoms in excited states of a box
of volume V is at most its value at μ = 0:

N_exc ≤ V (2πmkT/h²)^{3/2} ζ(3/2), ζ(3/2) = 2.612.

Below the temperature at which this bound equals N, the remaining atoms must occupy the lowest state. Writing
λ = h / √(2πmkT) for the thermal de Broglie wavelength and n = N/V, the condition is n λ³ = ζ(3/2), so

T_c = (2πħ² / (m k)) · (n / 2.612)^{2/3}.

Einstein called the macroscopic occupation of the lowest state a condensation without attractive forces
[unverified: the phrase in the 1925 paper was not re-opened].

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

Bose's recognition is its own debate. His paper was rejected, by some accounts, by the *Philosophical Magazine*
before he sent it to Einstein [unverified]; the statistics carries both names, and the particles that obey it are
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

### Constants

- CODATA 2018 values of ħ, k and the atomic mass constant, NIST: <https://physics.nist.gov/cuu/Constants/>
