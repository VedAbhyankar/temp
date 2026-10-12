---
id: planck-radiation-law
title: Planck's black-body law of 1900 and the quantum of action
lanes: [9, 5]
regions: [europe]
start: 1900
start_uncertainty: 0
end: 1925
end_uncertainty: 1
kind: theory
worldview: no
edges:
- builds-on: boltzmann-statistical-mechanics
- transmitted-to: light-quanta
tiers: []
chapters: []
status: survey
---

# Planck's black-body law of 1900 and the quantum of action

## The problem: radiation in equilibrium with matter

A body at temperature T gives off and takes in radiation, and in a closed cavity with walls at one temperature the
radiation settles into a state that depends on T alone. Gustav Kirchhoff's paper of 1860 on the relation between the
emitting and absorbing powers of bodies, printed in the Annalen der Physik at pages 275 to 301 and translated by F.
Guthrie in the Philosophical Magazine 20 (1860), pp. 1 to 21, is the starting point of the problem. The Internet
Archive record of the paper gives its title, pages and translation, but its body was not read here, so Kirchhoff's own
statement of the law (unverified) is not given. What Planck's book reports of it was read: Kirchhoff called a black
body one that lets all incident rays enter without surface reflection and does not let them leave again, a body that
must satisfy three independent conditions (Planck 1914, the footnote citing Pogg. Ann. 109, p. 275).

The spectrum of that radiation, the energy per unit volume at each frequency, was the quantity to find. Wien's law of
1896 fitted the short-wavelength end of the measured curve (unverified: Wien's paper was not opened). Lord Rayleigh's
law fitted the long-wavelength end. Planck's 1914 book states Rayleigh's law as the distribution that "is obtained for
radiation in statistical equilibrium with material molecules by means of the classical dynamics, and without
introducing the hypothesis of quanta", and cites Rayleigh's paper in the Philosophical Magazine 49 (1900), p. 539, and
J. H. Jeans's alternative derivation in the same journal 10 (1905), p. 91 (both cited as Planck gives them; neither
paper was opened). In modern notation the Rayleigh form is 8πν²kT/c³ per unit frequency and volume. It rises without
limit at high frequency, and that is the reason classical theory could not be the whole account.

## Planck's interpolation of 1900

In 1900 Planck published two notes in the Verhandlungen der Deutschen Physikalischen Gesellschaft, "Ueber eine
Verbesserung der Wien'schen Spektralgleichung" (vol. 2, pp. 202 to 204) and "Zur Theorie des Gesetzes der
Energieverteilung im Normalspektrum" (vol. 2, pp. 237 to 245), and in 1901 the full paper "Ueber das Gesetz der
Energieverteilung im Normalspektrum" in the Annalen der Physik. The Crossref record of the 1901 paper gives Annalen der
Physik volume 309, pages 553 to 563, dated 1901 (checked through the DOI). Planck's 1914 book lists the papers in its
bibliography with the same pages, and gives the Annalen volume as the fourth series, volume 4 (unverified: the
equivalence of the two volume numbers was not checked against a third source).

The law, in the form Bose's paper of 1924 wrote for it (as Enric Pérez reproduces the formula, 2010, eq. 2), gives the
energy density per unit frequency as the mode count times the mean energy of one oscillator:

r(ν, T) dν = (8πν²/c³) · hν/(e^{hν/kT} − 1) · dν.

The first factor counts the modes of the field per unit volume and frequency. The second is the mean energy of an
oscillator at frequency ν and temperature T. Setting h to zero in the second factor gives kT, and the law becomes
Rayleigh's. Setting hν/kT large gives the exponential Wien form. Both limits follow from the formula by expansion and
are derived here from the formula alone.

Planck's 1914 book gives the argument that fixes the second factor. Starting from the entropy, which he writes as
S = k log W + const., with k a universal constant (the book's equation 162 and the sections around it), Planck takes
the energy of an oscillator to change only in steps. The text reads: the oscillator "emits only at a moment when its
energy of vibration is just equal to an integral multiple n of the elementary quantum e = hν, and then it always emits
its whole energy of vibration ne". The book's account of the probability W, and of which states are counted, is the
part of the argument the literature reads most closely (unverified here, as the modern commentaries were not opened).

## The quantum of action

The constant h is the quantum of action of the title. The book's general formula, numbered (276), reduces for a
vanishingly small h to Rayleigh's formula (283): "for a vanishingly small value of the quantity element of action, h,
the general formula (276) degenerates into Rayleigh's formula (283)" (Planck 1914). The classical law is therefore the
limit of the quantum law as h goes to zero, and that relation is how Planck's text itself stated the departure from
classical physics. The numerical value of h is not given here (unverified: no measured value was read in this sprint).

The derivation is in two parts, and Bose's paper of 1924 later separated them: the factor 8πν²/c³ is a count of
modes that needs no quantum, and the factor hν/(e^{hν/kT} − 1) is the mean energy that needs one. Planck's 1900 papers
did not separate them, and their derivation of the counting is the point at which the next node, Bose's, begins.

## Reception and what followed

Einstein's paper of 1905 on the light quantum, the subject of the node light-quanta, is the next step in the
history of the quantum, and its use of the black-body spectrum is (unverified) here, since the paper was not reread for
this node. Planck's own account of his 1900 step as a formal device, and
the reception of the quantum as a discontinuity in energy or only in its exchange, are debates in the historiography
(unverified: no secondary work was opened). The engine does not yet realise this node. A simulation of standing waves
in a cavity, with the mode count and the mean energy plotted apart, would show the two factors that the node
separates.

## Sources

- Max Planck, "Ueber das Gesetz der Energieverteilung im Normalspectrum", Annalen der Physik 309 (1901), pp. 553 to 563,
  DOI record (Crossref): [https://doi.org/10.1002/andp.19013090310](https://doi.org/10.1002/andp.19013090310)
- Max Planck, The Theory of Heat Radiation (English edition, 1914), full text on the Internet Archive, read for the
  quotations, the equation numbers (162, 276, 283), the bibliography of 1900 and 1901 and the reports of Kirchhoff,
  Rayleigh and Jeans: [https://archive.org/details/theoryofheatradi0000plan](https://archive.org/details/theoryofheatradi0000plan)
- Gustav Robert Kirchhoff, "Ueber das Verhältniss zwischen dem Emissionsvermögen und dem Absorptionsvermögen der
  Körper für Wärme und Licht", Annalen der Physik, pp. 275 to 301 (1860), record and translation reference only (body
  not read): [https://archive.org/details/gustavrobertkirchhoff186001](https://archive.org/details/gustavrobertkirchhoff186001)
- Enric Pérez, "Einstein's quantum theory of the monatomic ideal gas: non-statistical arguments for a new statistics",
  arXiv:1004.5567 (2010), full text, read for the formula of the black-body law: [https://arxiv.org/pdf/1004.5567](https://arxiv.org/pdf/1004.5567)
