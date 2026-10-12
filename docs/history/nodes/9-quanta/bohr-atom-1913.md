---
id: bohr-atom-1913
title: Bohr's atom of 1913, its stationary states, the Balmer formula and the Franck–Hertz experiment of 1914
lanes: [9, 3, 4]
regions: [europe]
start: 1913
start_uncertainty: 0
end: 1925
end_uncertainty: 1
kind: theory
worldview: no
edges:
- builds-on: planck-radiation-law
- builds-on: light-quanta
- builds-on: spectral-analysis
- parallel: einstein-specific-heat-1907
- builds-on: rutherford-nuclear-atom
tiers: []
chapters: []
status: survey
---

# Bohr's atom of 1913, its stationary states, the Balmer formula and the Franck–Hertz experiment of 1914

## The paper and its three parts

Niels Bohr's "On the constitution of atoms and molecules" was printed in the Philosophical Magazine in volume 26 in three parts. Part I is pages 1 to 25, dated July 1913 (Crossref record, opened; DOI 10.1080/14786441308634955). Part II is pages 476 to 502, dated September 1913; its record was not found in this sprint (unverified). Part III is pages 857 to 875, dated November 1913, and its Crossref record gives the article number LXXIII (opened; DOI 10.1080/14786441308635031). Bohr's short letter "The Spectra of Helium and Hydrogen" appeared in Nature 92 (1913), pp. 231 to 232, in the same year (Crossref record, opened). The text of none of the three parts was opened, so each statement below about their content is (unverified), except where it is derived here.

## The postulates, as the paper is reported to state them

The model has three elements in the form the literature usually gives (unverified as the paper's wording). An electron moves in an orbit about the nucleus without radiating while it is in one of certain stationary states. Radiation is emitted when the electron passes from one stationary state to another, at a frequency ν given by hν = E_n − E_m. The angular momentum of an orbit in a stationary state is a whole multiple of h/2π.

The first postulate is a departure from classical electrodynamics, which predicts that an accelerating electron radiates continuously. The second is the light-quantum relation of 1905 applied to an atom. The third is a rule for choosing which orbits are allowed, and the paper gives no derivation of it beyond the fit it makes to the spectrum (unverified).

## The hydrogen levels, derived here

Take a circular orbit of radius r and speed v about a nucleus of charge e, with the electron mass m much smaller than the nuclear mass. The Coulomb force supplies the centripetal force,

m v² / r = e² / (4π ε₀ r²).

The quantum rule is m v r = nħ, with ħ = h/2π and n = 1, 2, 3, and so on. Solving the two equations gives the radius r_n = n² · 4π ε₀ ħ² / (m e²) and the speed v_n = e² / (2 ε₀ h n). The total energy E = ½ m v² − e² / (4π ε₀ r) then equals

E_n = − m e⁴ / (8 ε₀² h² n²).

The coefficient m e⁴ / (8 ε₀² h²) is 2.18 × 10⁻¹⁸ J, which is 13.6 eV, when the standard values of the constants are used (derived here; the constant values were not read from a source in this sprint, so the values are unverified as to their source).

A transition from level m to level n emits the frequency ν = (E_m − E_n) / h, and so the wave number is

1/λ = R (1/n² − 1/m²), with R = m e⁴ / (8 ε₀² h³ c)

(derived here). The numerical value of R is about 1.097 × 10⁷ per metre (derived here from the constants above; unverified as a measured value).

## The Balmer formula

The lines of hydrogen that Johann Jakob Balmer fitted in 1885 are the transitions to n = 2, with m = 3, 4, 5 and so on (unverified: Balmer's paper was not opened, and his own form was given in wavelengths). Setting n = 2 in the formula above gives 1/λ = R (1/4 − 1/m²), so the wavelength is λ = 4m² / (R (m² − 4)). The constant 4/R is 364.6 nm, the coefficient Balmer fitted, and that agreement is derived here from the formula, with Balmer's value taken from the literature (unverified).

The Balmer lines were recorded in the spectra described in the node spectral-analysis, which set out the method of identifying a substance by its lines. The Bohr model read the same lines as the signature of one atom's transitions.

## The Franck–Hertz experiment of 1914

James Franck and Gustav Hertz reported in 1914 on collisions between electrons and the molecules of mercury vapour, and on the ionisation potential of mercury. The title of the 1914 paper, "Über Zusammenstöße zwischen Elektronen und den Molekülen des Quecksilberdampfes und die Ionisierungsspannung desselben", is given by a Crossref record of a later reprint, Physikalische Blätter 23 (1967), pp. 294 to 301 (opened; DOI 10.1002/phbl.19670230702). The 1914 record itself was not found, so its volume and pages are unverified.

The experiment's claim, as the literature reports it, is that electrons accelerated through mercury vapour lose energy only in discrete amounts, and that a first loss occurs at about 4.9 eV (unverified: the figure was not read from the paper). A mercury line at a wavelength of 253.7 nm is the light of that energy: hc/λ = 1239.84 eV·nm / 253.7 nm = 4.89 eV (derived here from the wavelength and the constant hc). The two numbers agree, and the agreement is the check that the energy loss is the energy of an emitted quantum (derived here).

Franck and Hertz shared the Nobel Prize in Physics for 1925 (the Nobel Prize pages were reached; their text did not load through the proxy, so the year is unverified as a citation).

## What the model achieved, and where it stopped

The model gave the energies of hydrogen's stationary states, the Balmer series and the Rydberg constant from the constants of the electron, and it gave the energy of a quantum of the first mercury line from an experiment on electrons (derived here from the model and the numbers above). It did not give the spectrum of atoms with more than one electron, nor the fine structure and the Zeeman splitting of the lines (unverified). The quantisation rule was a postulate, and the old quantum theory in which it stood was replaced by quantum mechanics in 1925 and 1926 (unverified: no secondary work was opened).

The model used Rutherford's nucleus, a concentrated positive charge about which the electrons move. The nuclear atom is the subject of its own node, which lies on lane 10 and is not yet in the tree (unverified as to its date and content here).

## Sources

- Niels Bohr, "On the constitution of atoms and molecules", Philosophical Magazine 26 (1913), Part I, pp. 1 to 25, Crossref record read through the Crossref API: [https://doi.org/10.1080/14786441308634955](https://doi.org/10.1080/14786441308634955)
- Niels Bohr, "On the constitution of atoms and molecules", Philosophical Magazine 26 (1913), Part III, pp. 857 to 875, Crossref record: [https://doi.org/10.1080/14786441308635031](https://doi.org/10.1080/14786441308635031)
- Niels Bohr, "The Spectra of Helium and Hydrogen", Nature 92 (1913), pp. 231 to 232, Crossref record: [https://doi.org/10.1038/092231d0](https://doi.org/10.1038/092231d0)
- James Franck and Gustav Hertz, "Über Zusammenstöße zwischen Elektronen und den Molekülen des Quecksilberdampfes und die Ionisierungsspannung desselben", as reprinted in Physikalische Blätter 23 (1967), pp. 294 to 301, Crossref record: [https://doi.org/10.1002/phbl.19670230702](https://doi.org/10.1002/phbl.19670230702)
