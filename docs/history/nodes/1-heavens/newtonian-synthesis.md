---
id: newtonian-synthesis
title: The Newtonian synthesis
lanes: [1, 2]
regions: [latin-europe, europe]
start: 1687
start_uncertainty: 0
end: 1915
end_uncertainty: 10
kind: worldview
worldview: yes
edges:
- builds-on: galilean-mechanics
- builds-on: keplerian-astronomy
- refutes: cartesian-vortex-theory
- transmitted-to: continental-analytical-mechanics
tiers: [2, 3, 4, 5]
chapters: [04-force-and-mass, 07-universal-gravitation, 08-the-long-run]
status: survey
---

# The Newtonian synthesis

## One law for the Moon and the stone

In 1687 Joseph Streater printed in London, by order of the Royal Society, *Philosophiae naturalis principia
mathematica* by Isaac Newton. Its three books derive, from three laws of motion and one law of force,
the motions of the planets and their moons, the comets, the tides, the precession of the equinoxes and the figure of
the Earth. A second edition carried a preface by its editor, Roger Cotes, and a third appeared in 1726. Andrew Motte's English translation appeared in 1729; Émilie du Châtelet's French translation, with her
commentary, was printed after her death, its title page reading "par feue Madame la Marquise du Chastellet".

The node is the worldview the book founded: bodies with mass, moving in absolute space and time, accelerated by
forces that obey the third law, one of them a gravitation between every two particles of matter, inversely as the
square of their distance. It held the heavens and terrestrial motion in one account from the 1690s to the early
twentieth century, through the analytical mechanics of the eighteenth century, until general relativity contained it
as the limit of weak fields and slow bodies.

## What came before

Two bodies of result stood apart before 1687. Kepler's three laws described the planets' orbits as ellipses, with
equal areas in equal times and periods whose squares go as the cubes of the mean distances. Galileo's kinematics
described a falling and a projected body near the ground: uniform acceleration, the parabola, the odd numbers. The
physical account that held the Continent was Descartes's, in which a planet is carried by a vortex of subtle
matter and all action is by contact. The close of Newton's second book examines such vortices and their periods,
and his third book puts a force in their place.

## The content in its own form

### Laws and rules

The Laws of Motion open the book in the form of the definitions that precede them: a quantity of matter (mass) as
density times volume, a quantity of motion (momentum) as mass times velocity, and forces impressed. The second law
states that the change of motion is proportional to the motive force impressed and takes place along the straight
line in which the force acts. Newton's change of motion is the change of momentum in a given impulse; the modern
form, F = d(m v)/dt for a body, and m a = F at constant mass, is a later restatement in the calculus and in
vectors. The
book's third book opens with four "Rules of Reasoning in Philosophy". In Motte's translation the first reads: "We are
to admit no more causes of natural things than such as are both true and sufficient to explain their appearances."
The fourth: "In experimental philosophy we are to look upon propositions collected by general induction from
phænomena as accurately or very nearly true, notwithstanding any contrary hypotheses that may be imagined, till such
time as other phænomena occur, by which they may either be made more accurate, or liable to exceptions." The rule
ends: "This rule we must follow, that the argument of induction may not be evaded by hypotheses."

### The Moon test

Book III, Proposition IV, joins the Moon to the stone. Newton takes the Moon's mean distance as 60 Earth radii,
its sidereal period as 27 days 7 hours 43 minutes, and the Earth's circumference as 123 249 600 Paris feet "as the
French have found by mensuration" (Picard's survey). A Moon deprived of its motion and let fall would describe in one
minute "nearly 15 1/12 Paris feet". The force grows as the inverse square of the distance, 60 × 60 times greater at
the surface, and a body falls in one second 1/3600 of its fall in a minute under the same force; so a stone at the
surface should fall 15 1/12 Paris feet in one second, which is what Huygens's pendulum gave. In modern form, the
Moon's centripetal acceleration a_M = 4π² r_M / T² and the surface value g should satisfy

    g / a_M = (r_M / R_E)² = 3600.

With Newton's inputs, r_M = 60 × 19 615 800 Paris feet and T = 39 343 min, the fall in the first minute,
½ a_M (60 s)², is 15.01 Paris feet before Newton's correction for the Sun's pull. The inputs themselves carry the
uncertainty: Newton lists Moon distances of 56½ to 60⅖ Earth radii from his sources, and the inferred fall goes as
the cube of the distance assumed. Westfall (1973) argued that the agreement printed in the second and third editions,
"a precision of about 1 part in 3000", was obtained by adjusting the corrections, "the fudge factor, manipulated with
unparalleled skill by the unsmiling Newton". The argument of the proposition needs the agreement within the spread of
the distances, which holds; the sixth figure is rhetoric.

### The figure of the Earth

Book III, Proposition XIX, computes the shape of a rotating fluid Earth of uniform density. Newton balances two
columns of water, one from the pole and one from the equator to the centre, and finds the equatorial diameter to the
polar "as 230 to 229", the equator higher than the poles by 85 472 Paris feet, about 17 miles. In modern terms the
flattening is f = (a − b)/a = 1/230 = 0.00435. Proposition XX then predicts that weight increases from the equator to
the poles nearly as the square of the sine of the latitude, and that the length of a degree of latitude increases in
the same proportion: a degree measured near the pole is longer than one in France.

## The evidence, and the test of the shape

The prediction ran against the measurements of the Paris Observatory and Cassini's figure of the Earth. By order of
the king, one expedition measured a degree under the equator, in Peru, and another under the polar circle.
Maupertuis, Clairaut, Camus, Le Monnier, Outhier and Celsius measured an arc of the meridian between Tornio and
Kittis, their observations dated from October 1736 to May 1737. The amplitude of the arc,
from the zenith distances of stars at both ends, was 57′ 28.67″, the mean of two determinations, and its length
55 023.47 toises; the degree that cuts the polar circle came out 57 437.9 toises, 377.9 toises longer than Picard's
degree in France, 57 060 toises. They noted that Picard had made no correction for the aberration of starlight,
unknown in his time; with it, his degree becomes 56 925 toises, shorter than theirs by 512 toises. And their degree
differed by 950 toises from what Cassini's measures in his book on the size and figure of the Earth required
(Maupertuis 1738).

The degree near the pole is longer, so the Earth is flattened at the poles. Du Châtelet's commentary states the
outcome a decade later: the measurements of the French academicians "ont justifié la théorie de M. Newton sur la
figure de la terre, dont l'aplatissement vers les pôles est à présent généralement reconnu", while the measures of
Lapland and Peru gave a larger flattening than Newton's figure. Of the French error she writes "nous avons réparé notre faute". She adds that Clairaut, in his book on the
figure of the Earth, showed Newton's assumption of an elliptical spheroid to be legitimate, and that the second assumption,
a homogeneous Earth, is doubtful, since Newton himself suspected the matter of the Earth to grow denser toward its
centre (du Châtelet 1759, Exposition abrégée du système du monde). The modern flattening is 0.003353, 1/298.3 (NASA,
Earth fact sheet): Newton's 1/230 was 30 per cent too large for the reason she gives.

The return of Halley's comet supplied the second public test. Clairaut, with Joseph Lalande and Madame Lepaute,
computed step by step the pulls of Jupiter and Saturn on the comet for six months and announced in November
1758 a perihelion passage on 15 April 1759. The farmer Johann Palitzsch recovered the comet near Dresden on
25 December 1758; it passed perihelion one month earlier than predicted (Marsden, NASA report). A month in a period of
about 75½ years is one part in 900.

## Worldview: what exists, what is conserved, what was trusted

The world of the *Principia* holds particles with mass in absolute space and absolute time, and forces between them.
Momentum is conserved in every interaction, by the third law. Newton's Corollary IV to the laws reads, in Motte's
translation: "the common centre of gravity of all bodies acting upon each other (excluding outward actions and
impediments) is either at rest, or moves uniformly in a right line". Energy appears only
later as a conserved quantity of the system, through Leibniz's vis viva and the controversy over it, which du
Châtelet entered in her *Institutions de physique* of 1740 with 's Gravesande's experiment of balls dropped into clay
(chapter XXI).

The cause of gravity was left open. Newton wrote to Richard Bentley on 25 February 1692/3 that "one
body may act upon another at a distance through a vacuum without the mediation of any thing else ... is to me so
great an absurdity that I beleive no man who has in philosophical matters any competent faculty of thinking can ever
fall into it. Gravity must be caused by an agent acting constantly according to certain laws, but whether this agent
be material or immaterial is a question I have left to the consideration of my readers." The *Principia* states the
law and its consequences without a mechanism, and Cotes's preface to the second edition describes the method of those
who "frame no hypotheses, nor receive them into philosophy otherwise than as questions whose truth may be disputed".
The heuristic is the fourth rule: a law collected from phenomena stands until phenomena correct it.

## Achievements and limits

The synthesis gave a single law for falling bodies, the Moon, the planets, the comets and the tides; it predicted the
flattening of the Earth and the delay of Halley's comet, and its eighteenth-century successors derived the
planets' mutual perturbations from it. Its reign ended at its two edges, the motion of the planets in the strongest
fields of the solar system and the electrodynamics of moving bodies, which the nodes `general-relativity` and
`special-relativity` survey with their evidence. The Newtonian theory survives as the limit of both: for speeds small
beside c and gravitational potentials small beside c², relativity's predictions differ from it by terms of order
v²/c².

## Transmission and reception

The *Principia* met resistance on the Continent, where the vortex theory and the demand for contact action held.
Its reception in France turned on the figure of the Earth and on translations. Du Châtelet translated the third
edition in the 1740s and added a commentary that opens with an "Exposition abrégée du système du monde". Zinsser
(2001) describes how she gave her
own description of the System of the World, analytical solutions to key disputed points of the theory of gravitation,
and summaries of Clairaut's essay on the shape of the Earth and Daniel Bernoulli's on the tides; her translation
remains the standard French one. Her analytical solutions recast Newton's geometrical propositions in the analytical form in which the
Continent's eighteenth-century mechanics developed the theory.

## Historiography

The modern study of the *Principia* in English rests on the translation and guide of Cohen and Whitman (1999).
Westfall's article of 1973 opened the question of how Newton presented precision. On du Châtelet, Zinsser and the essays collected by Hagengruber (2012) place her between Leibniz
and Newton, as a metaphysician as well as a translator.

The literature's biases are visible. The synthesis is often told as the work of one man, with the reception
compressed into a few names, and the women who carried it, du Châtelet and Madame Lepaute among them, entered the
story late. The English-language literature favours the *Principia* in Motte's English, and the
Continental transformation of the theory into analytical mechanics is often told as a sequel. The worldview's
end is easily dated by the theories that replaced it, and its persistence as the working physics of engineering and
spaceflight is taken for granted.

## In the engine and the book

The engine realises this node across four tiers: Tier 2's body with a mass and the second law, Tier 3's work and
energy, Tier 4's momentum and the third law, and Tier 5's universal gravitation, with the force acting at a distance
at once (spec A5). The book's chapter 4 (`04-force-and-mass`) tells the laws, chapter 7 (`07-universal-gravitation`)
works the Moon test from Newton's numbers, and chapter 8 (`08-the-long-run`) runs orbits for many periods. Two runs
would complete the node: a rotating, self-gravitating fluid relaxed to its figure, its flattening set beside Newton's
1/230 and the measured 1/298; and Halley's comet stepped through the pulls of Jupiter and Saturn from 1682 to 1759,
its perihelion date set beside Clairaut's 15 April and the observed 13 March.

## Sources

### Primary sources (editions, translations, scans)

- I. Newton, *Philosophiae naturalis principia mathematica* (London: Streater, for the Royal Society, 1687). Scan:
  <https://archive.org/details/philosophiaenat00newt>
- I. Newton, *The Mathematical Principles of Natural Philosophy*, trans. A. Motte, 2 vols. (London: Benjamin Motte,
  1729). Vol. 1 (Cotes's preface): <https://archive.org/details/bub_gb_Tm0FAAAAQAAJ>; vol. 2 (Book III, Rules of
  Reasoning, Propositions IV, XIX and XX): <https://archive.org/details/bub_gb_6EqxPav3vIsC>
- I. Newton, *Philosophiae naturalis principia mathematica*, 3rd ed. (1726), Latin with I. Bruce's annotated English
  translation: <https://www.17centurymaths.com/contents/newtoncontents.html>
- I. Newton, letter to Richard Bentley, 25 February 1692/3, Trinity College Library, Cambridge, MS 189.R.4.47,
  ff. 7–8; Newton Project transcription: <https://www.newtonproject.ox.ac.uk/view/texts/normalized/THEM00258>
- I. Newton, *Principes mathématiques de la philosophie naturelle*, trans. with commentary by É. du Châtelet, vol. 2
  (Paris: Desaint & Saillant, Lambert, title page dated 1756): <https://archive.org/details/bub_gb_BsZbAAAAQAAJ>;
  the 1759 issue of vol. 2, with the "Exposition abrégée du système du monde":
  <https://archive.org/details/NewtonDuChastelletPrincipesMathmatiquesDeLaPhilosophieNaturelle>
- É. du Châtelet, *Institutions de physique* (Paris, 1740), chapter XXI: <https://archive.org/details/institutionsdeph00duch>
- P.-L. M. de Maupertuis et al., *La figure de la terre, déterminée par les observations ... faites par ordre du roy
  au cercle polaire* (Paris, 1738): <https://archive.org/details/lafiguredelater00maupgoog>

### Secondary scholarship

- I. Newton, *The Principia: The Authoritative Translation and Guide*, trans. I. B. Cohen and A. Whitman (Berkeley:
  University of California Press, 1999; reissued 2016), <https://doi.org/10.1525/9780520964815>
- R. S. Westfall, "Newton and the Fudge Factor", *Science* 179 (1973): 751–758,
  <https://doi.org/10.1126/science.179.4075.751>
- J. P. Zinsser, "Translating Newton's *Principia*: The Marquise du Châtelet's revisions and additions for a French
  audience", *Notes and Records of the Royal Society of London* 55 (2001): 227–245,
  <https://doi.org/10.1098/rsnr.2001.0140>
- R. Hagengruber (ed.), *Emilie du Châtelet between Leibniz and Newton* (Dordrecht: Springer, 2012),
  <https://doi.org/10.1007/978-94-007-2093-0>
- B. G. Marsden, "Comet Halley and History", NASA Technical Reports Server document 19800003728, pp. 179ff.:
  Clairaut's prediction and the recovery of 1758,
  <https://ntrs.nasa.gov/api/citations/19800003728/downloads/19800003728.pdf>

### Modern values

- NASA Goddard Space Flight Center, Earth fact sheet (flattening 0.003353):
  <https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html>
