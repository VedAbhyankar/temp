---
id: quantum-mechanics
title: Quantum mechanics in its matrix form, 1925 to 1930, and its reading
lanes: [9]
regions: [europe]
start: 1925
start_uncertainty: 0
end: 1930
end_uncertainty: 2
kind: theory
worldview: no
edges:
- builds-on: bohr-atom-1913
- builds-on: spectral-analysis
- builds-on: hamiltonian-mechanics
- parallel: schrodinger-wave-mechanics
tiers: [tier14b, tier14c]
chapters: []
status: survey
---

# Quantum mechanics in its matrix form, 1925 to 1930, and its reading

## The problem at the start of 1925

Bohr's atom of 1913 (node bohr-atom-1913) gave the levels of hydrogen and the Balmer lines, but it gave no rule for atoms with more than one electron, and its orbits were postulated, with no mechanics of their motion that computed them. Max Born's Nobel lecture of 1954 describes the Göttingen work of 1924 and 1925 as an attempt to distil the mechanics of the atom from experimental results, with a transition probability and an amplitude attached to each transition, and says that "the logical difficulty became ever sharper" (Born, Nobel lecture, opened). Born reports that in the summer of 1925 Werner Heisenberg "banished the picture of electron orbits with definite radii and periods of rotation", insisted that the theory be built from square arrays of transition amplitudes, and found a multiplication rule for such arrays by guesswork fitted to known examples, applied successfully to the harmonic and the anharmonic oscillator (opened).

## The papers of 1925 and 1926

Heisenberg's paper, "Über quantentheoretische Umdeutung kinematischer und mechanischer Beziehungen", appeared in Zeitschrift für Physik 33 (1925), pages 879 to 893 (Crossref record opened; text not opened). Born received the manuscript and, after a week of thought, recognised the arrays as matrices, in the sense of the algebra he had learned from Professor Rosanes at Breslau. He found that the matrix form of Heisenberg's quantum condition agreed on the diagonal and that the remaining elements must be zero (Born, opened).

The paper by Born and Pascual Jordan, "Zur Quantenmechanik", Zeitschrift für Physik 34 (1925), pages 858 to 888 (Crossref record opened), contained, in Born's words, "the most important principles of quantum mechanics including its extension to electrodynamics" (Born, opened). The three-author paper, "Zur Quantenmechanik II", Zeitschrift für Physik 35 (1926), pages 557 to 615, with Heisenberg, "brought the formal side of the investigation to a definite conclusion" (Crossref record and Born, opened). Born reports that Wolfgang Pauli then calculated the stationary energy values of hydrogen by the matrix method and found agreement with Bohr's formulae; Pauli's paper is cited by Born in Zeitschrift für Physik 36 (1926) (Born, opened; Pauli's text not opened).

## The commutator

Born states the decisive property in plain words: coordinates and momenta cannot be represented by ordinary numbers, and "the product depends upon the order of multiplication", so that they are "non-commuting" (Born, opened). Schrödinger's connecting paper of 1926, section 3, writes Heisenberg's quantum relation for the well-arranged function pq − qp with the constant K set to h/(2π√−1), that is h/(2πi). For normalised proper functions the matrix of that function is diagonal, with the constant on the diagonal and zero elsewhere (Schrödinger, opened in the 1928 translation). With ħ = h/2π, the relation reads pq − qp = h/(2πi) = −iħ, so that qp − pq = iħ in the order usual now (derived here from the constant as Schrödinger writes it).

Paul Dirac reached the same rules from a different starting point. Born reports that Dirac, after a lecture of Heisenberg's in Cambridge, "discovered the tool for himself and worked out the theory of such non-commutating symbols" (Born, opened), in his paper of 1925 in the Proceedings of the Royal Society, volume 109, pages 642 to 653 (Crossref record opened; text not opened). That Dirac drew on the classical Poisson bracket for the same role is the usual account (unverified: the text was not opened). The term "q-numbers" for these symbols is Dirac's usage in the same literature (unverified: the text was not opened).

## De Broglie's waves as the bridge

Matrix mechanics contained no waves. Louis de Broglie's thesis, "Recherches sur la théorie des quanta", Annales de Physique (10) 3 (1925), pages 22 to 128, gave every electron a wave whose wavelength is fixed by Planck's constant and the electron's mass (Crossref record opened; the thesis is dated 1924 in Schrödinger's footnote, opened; Born, opened). Born says the thesis was well known in Göttingen, and that a letter from Clinton Davisson in 1925, on electrons reflected from metal surfaces, led Franck and Born to suspect that the curves were the lattice spectra of de Broglie's waves; a pupil, Elsasser, gave the first preliminary support, and Davisson and Germer and G. P. Thomson confirmed it by systematic experiment (Born, opened). Born adds that the Göttingen group did not apply the idea to the electrons of atoms: "This was left to Schrödinger" (opened). That route is the node schrodinger-wave-mechanics.

## The uncertainty relation, 1927

Heisenberg's paper, "Über den anschaulichen Inhalt der quantentheoretischen Kinematik und Mechanik", appeared in Zeitschrift für Physik 43 (1927), pages 172 to 198 (Crossref record opened; the text of the paper was not opened). Its argument is reproduced in Heisenberg's own book of 1930, The Physical Principles of the Quantum Theory, in English translation, where section I states the relation for the position and momentum of an electron: a position known to within Δx is a wave packet of that extent, and a packet of that extent requires a spread of wavelengths, so that the spreads of position and momentum obey Δx·Δp_x ≥ h (equation (1), opened). The book says that any use of the words "position" and "velocity" with an accuracy beyond that bound "is just as meaningless as the use of words whose sense is not defined" (opened). It adds that the relations can also be deduced from the mathematical scheme without the wave picture (opened).

The bound in that form is a statement with h. The modern bound on the standard deviations is σ_x σ_p ≥ ħ/2, which is h/4π; the sharper form for standard deviations is credited in the book's footnote to Kennard, Zeitschrift für Physik 44 (1927), whose text is unread (unverified). The book's wave-packet reading draws on Niels Bohr's principle that processes can be visualised as waves or as particles, which the book cites as Nature 121 (1928), pages 580 to 590 (Crossref record opened; Bohr's text not opened).

## The reading that came to be called Copenhagen

The book's third section states Bohr's concept of complementarity: the wave and corpuscular pictures have "the same approximate validity", and they are "complementary and mutually exclusive aspects of atomic phenomena" (Heisenberg 1930, opened). The book says that a causal description requires observation without appreciable disturbance, and that in atomic physics observation cannot be made that way, so that exact causality and a geometric description cannot both hold (opened). Born's lecture gives the statistical reading of the wave function as the abandonment of "the naive concept of reality" that treats electrons as grains of sand, which have at each instant a definite position and velocity (Born, opened). The name "Copenhagen" for this reading is not in any text opened for this node, and its first use is unverified.

## What the matrix form achieved, and its limit

The matrix form gave the energies of the oscillator and of hydrogen, and the matrix elements that are the amplitudes of transitions. Its limit, in Born's account, is that the matrices "obviously only covered oscillatory processes" (Born, opened). Born and Norbert Wiener, in a paper cited as Zeitschrift für Physik 36 (1926), replaced the matrix by the general concept of an operator to describe aperiodic processes, and the result still missed the interpretation of the wave function, which Born then took from Schrödinger's method (Born, opened; the Born and Wiener paper was not opened). The matrix and operator language is the one used in the Hilbert-space form of the book of 1930, in which the position operator is a diagonal matrix in one representation and a transformation connects it to another (Heisenberg 1930, opened). The abstract axioms of that theory are the subject of lane 13 (node hilbert-spaces-and-functional-analysis).

## Sources

- Heisenberg, "Über quantentheoretische Umdeutung kinematischer und mechanischer Beziehungen", Zeitschrift für Physik 33 (1925), 879 to 893, Crossref record: [https://doi.org/10.1007/BF01328377](https://doi.org/10.1007/BF01328377)
- Born and Jordan, "Zur Quantenmechanik", Zeitschrift für Physik 34 (1925), 858 to 888, Crossref record: [https://doi.org/10.1007/BF01328531](https://doi.org/10.1007/BF01328531)
- Born, Heisenberg and Jordan, "Zur Quantenmechanik II", Zeitschrift für Physik 35 (1926), 557 to 615, Crossref record: [https://doi.org/10.1007/BF01379806](https://doi.org/10.1007/BF01379806)
- Dirac, "The fundamental equations of quantum mechanics", Proceedings of the Royal Society A 109 (1925), 642 to 653, Crossref record: [https://doi.org/10.1098/rspa.1925.0150](https://doi.org/10.1098/rspa.1925.0150)
- de Broglie, "Recherches sur la théorie des quanta", Annales de Physique (10) 3 (1925), 22 to 128, Crossref record: [https://doi.org/10.1051/anphys/192510030022](https://doi.org/10.1051/anphys/192510030022)
- Heisenberg, "Über den anschaulichen Inhalt der quantentheoretischen Kinematik und Mechanik", Zeitschrift für Physik 43 (1927), 172 to 198, Crossref record: [https://doi.org/10.1007/BF01397280](https://doi.org/10.1007/BF01397280)
- Bohr, "The Quantum Postulate and the Recent Development of Atomic Theory", Nature 121 (1928), 580 to 590, Crossref record: [https://doi.org/10.1038/121580a0](https://doi.org/10.1038/121580a0)
- Heisenberg, The Physical Principles of the Quantum Theory, English translation by Carl Eckart and Frank C. Hoyt, 1930, scanned text read: [https://archive.org/details/in.ernet.dli.2015.166273](https://archive.org/details/in.ernet.dli.2015.166273)
- Born, Nobel lecture on the statistical interpretation of quantum mechanics, 1954, text read: [https://www.nobelprize.org/uploads/2018/06/born-lecture.pdf](https://www.nobelprize.org/uploads/2018/06/born-lecture.pdf)
- Schrödinger, Collected Papers on Wave Mechanics, 1928 English translation, scanned text read (the connecting paper and its footnotes): [https://archive.org/details/in.ernet.dli.2015.220691](https://archive.org/details/in.ernet.dli.2015.220691)
