---
id: schrodinger-wave-mechanics
title: Schrödinger's wave mechanics of 1926, its equivalence with matrix mechanics, and Born's probability rule
lanes: [9]
regions: [europe]
start: 1926
start_uncertainty: 0
end: 1928
end_uncertainty: 2
kind: theory
worldview: no
edges:
- builds-on: hamilton-jacobi-theory
- builds-on: bohr-atom-1913
- parallel: quantum-mechanics
tiers: [tier14a, tier14b]
chapters: []
status: survey
---

# Schrödinger's wave mechanics of 1926, its equivalence with matrix mechanics, and Born's probability rule

## Four papers, and a connecting one

Erwin Schrödinger's series "Quantisierung als Eigenwertproblem" appeared in the Annalen der Physik in four parts in 1926. Part I is in volume 79, pages 361 to 376 (DOI 10.1002/andp.19263840404); Part II is in volume 79, pages 489 to 527 (DOI 10.1002/andp.19263840602); Part III is in volume 80, pages 437 to 490 (DOI 10.1002/andp.19263851302); Part IV is in volume 81, pages 109 to 139 (DOI 10.1002/andp.19263861802). The Crossref records give these volume numbers as 384, 385 and 386, the continuous numbering of the Annalen, and the translation uses the volumes 79, 80 and 81 (Crossref records and the translation, both opened). Part I is dated as received on 27 January 1926 in the translation (opened).

Between Parts II and III Schrödinger published a fifth paper, "On the Relation between the Quantum Mechanics of Heisenberg, Born, and Jordan, and that of Schrödinger", Annalen der Physik 79 (1926), pages 734 to 756 (DOI 10.1002/andp.19263840804, Crossref record opened). Its footnote says that the two parts before it are continued "quite independently of the present paper, which is only intended to serve as a connecting link" (translation, opened).

Part I treats the hydrogen atom as a boundary-value problem. The variational problem has solutions for negative energy only at a discrete set of values, and for positive energy a continuum (opened). Part II derives the wave equation from Hamilton's principle, with the function of action W as the phase of the wave (opened). Part III carries the wave equation through perturbation theory and reaches the intensities of the Stark effect (its cross-references in the translation are opened; the body of Part III was not read in full). Part IV eliminates the energy parameter from the vibration equation, derives a real wave equation, extends the perturbation theory to perturbations that depend explicitly on time, and treats dispersion and resonance (the abstract of Part IV, opened).

## The equivalence

Schrödinger's connecting paper opens by remarking on how different the starting points are: matrices defined by algebraic equations on one side, a continuous field on configuration space on the other. It then sets out to show that "from the formal mathematical standpoint, one might well speak of the identity of the two theories" (opened). The argument has four steps, as the paper gives them.

Section 2 assigns to each function of the coordinates and momenta a matrix, through an arbitrary complete orthogonal system of functions on configuration space. The assignment is a function-symbol rule for the operators that replace each momentum by a derivative, and it reproduces the rules of Born and Heisenberg (opened). Section 3 computes the matrix of pq − qp for the well-arranged function and obtains Heisenberg's quantum relation, with the constant K = h/(2π√−1) (opened). Section 4 chooses the orthogonal system to be the proper functions of Schrödinger's equation. With that choice, Heisenberg's equations of motion are solved completely, and "the solution of the natural boundary-value problem of this differential equation is completely equivalent to the solution of Heisenberg's algebraic problem" (opened). The matrix elements that Heisenberg's theory calls transition probabilities or line intensities can be evaluated by differentiation and quadrature once the boundary-value problem is solved, and in wave mechanics they are the amplitudes of the partial oscillations of the atom's electric moment (section 1, opened).

Schrödinger's footnote on the connection records that he did not suspect a relation at the start and was "discouraged, if not repelled" by the transcendental algebra of Heisenberg's methods (opened). In modern notation the matrix element between two proper functions u_m and u_n is an integral of the form ∫ conj(u_m) q u_n dx over configuration space, which is the paper's own integral form in section 3 (derived here from sections 3 and 4).

## The origin of the wave equation

Schrödinger's footnote in the connecting paper names two sources: "My theory was inspired by L. de Broglie, Ann. de Physique (10) 3, p. 22, 1925 (Thesis, Paris, 1924), and by brief, yet infinitely far-seeing remarks of A. Einstein, Berl. Ber., 1925, p. 9" (translation, opened). The de Broglie thesis is in the Annales de Physique, series 10, volume 3, pages 22 to 128 (Crossref record opened). Einstein's note of 1925 is cited, and its text is unverified. Born's account says that Schrödinger "extended De Broglie's wave equation which referred to force-free motion, to the case where the effect of force is taken into account", imposed the conditions that the wave function be single-valued and finite, and obtained the stationary states of hydrogen as the solutions that do not extend to infinity (Born, Nobel lecture, opened).

## Born's probability rule, 1926

Born's lecture describes the situation in 1926. Schrödinger had proposed to dispense with the particle picture and to take the electron as a continuous density distribution. In Göttingen this was held to be unacceptable, because particles could be counted by scintillations or a Geiger counter and their tracks photographed in a Wilson cloud chamber (opened). Born took from Einstein the idea that the square of the amplitude of the optical wave is the probability density for the occurrence of photons, and carried it over to the wave function: the square of ψ "ought to represent the probability density for electrons" (opened; the formula in the scanned lecture is printed as an image, and the square is read from the sentence).

Born then tested the rule on collisions. An incident electron wave is partly transformed into a secondary spherical wave, and the square of the amplitude of that wave at a great distance from the scattering centre gives the relative probability of scattering as a function of direction. If the atom has stationary states, the wave equation gives the probability of exciting them, the electron being scattered with loss of energy; in this way the theory gave a basis for the Franck and Hertz experiments (opened). Wentzel derived Rutherford's formula for the scattering of alpha particles from the theory (opened, reference cited in the lecture).

Born's own paper is "Zur Quantenmechanik der Stoßvorgänge", Zeitschrift für Physik 37 (1926), pages 863 to 867 (Crossref record opened, DOI 10.1007/BF01397477). Its text was not opened, so the wording of the rule in that paper is unverified; the rule as Born describes it in 1954 is given above. Born's lecture credits Heisenberg's paper of 1927 with the swift acceptance of the statistical reading, because it showed that the particle picture could not be kept in its naive form (opened). Schrödinger's own continuous reading is treated in Part IV's final section, "On the physical significance of the field scalar" (section title in the translation, opened; the text of that section was not read, so its argument is unverified).

## The tiers this node realises

In the engine's plan, Tier 14a is "waves of matter", whose grid gives standing waves in a box with energies n² h² / (8 m L²), and whose trigger moved to the Davisson and Germer experiment (docs/plans/beyond_tier_13.md, section 3). Tier 14b is "the atom": the hydrogen levels and the Balmer ratios, which the plan sets as the test that a box's levels fail (docs/plans/beyond_tier_13.md, section 4). These are the engine's mapping and not a literature source.

## Sources

- Schrödinger, "Quantisierung als Eigenwertproblem", Part I, Annalen der Physik 79 (1926), 361 to 376, Crossref record: [https://doi.org/10.1002/andp.19263840404](https://doi.org/10.1002/andp.19263840404)
- Schrödinger, Part II, Annalen der Physik 79 (1926), 489 to 527, Crossref record: [https://doi.org/10.1002/andp.19263840602](https://doi.org/10.1002/andp.19263840602)
- Schrödinger, Part III, Annalen der Physik 80 (1926), 437 to 490, Crossref record: [https://doi.org/10.1002/andp.19263851302](https://doi.org/10.1002/andp.19263851302)
- Schrödinger, Part IV, Annalen der Physik 81 (1926), 109 to 139, Crossref record: [https://doi.org/10.1002/andp.19263861802](https://doi.org/10.1002/andp.19263861802)
- Schrödinger, "On the Relation between the Quantum Mechanics of Heisenberg, Born, and Jordan, and that of Schrödinger", Annalen der Physik 79 (1926), 734 to 756, Crossref record: [https://doi.org/10.1002/andp.19263840804](https://doi.org/10.1002/andp.19263840804)
- Schrödinger, Collected Papers on Wave Mechanics, 1928 English translation, scanned text read (all four parts and the connecting paper): [https://archive.org/details/in.ernet.dli.2015.220691](https://archive.org/details/in.ernet.dli.2015.220691)
- de Broglie, "Recherches sur la théorie des quanta", Annales de Physique (10) 3 (1925), 22 to 128, Crossref record: [https://doi.org/10.1051/anphys/192510030022](https://doi.org/10.1051/anphys/192510030022)
- Born, "Zur Quantenmechanik der Stoßvorgänge", Zeitschrift für Physik 37 (1926), 863 to 867, Crossref record: [https://doi.org/10.1007/BF01397477](https://doi.org/10.1007/BF01397477)
- Born, Nobel lecture on the statistical interpretation of quantum mechanics, 1954, text read: [https://www.nobelprize.org/uploads/2018/06/born-lecture.pdf](https://www.nobelprize.org/uploads/2018/06/born-lecture.pdf)
- Heisenberg, The Physical Principles of the Quantum Theory, English translation, 1930, scanned text read: [https://archive.org/details/in.ernet.dli.2015.166273](https://archive.org/details/in.ernet.dli.2015.166273)
