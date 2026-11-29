# The experiments that shaped physics

The master list, in tier order (the tier whose physics the experiment tests), for the march of
`docs/project/plans/roadmap.md` ("How the work proceeds"). Each stop builds the experiments listed for its tiers as
historical presets with the apparatus, the numbers as recorded, the reduction, the sources and the σ
(`docs/project/depth.md`, "A historical experiment"); owner notes 143 and 144.

State of this list (the first sprint). Tiers 0 to 5 (Stops 1 to 3) are listed here, 43 experiments. Tiers 6 to 19
are queued below and filled in the next sprints in stop order. Five of the 43 have a dossier from a full or partial
reading of the source (`docs/lab/experiments/<KEY>.md`), one more is a second passage of the Galileo text.

## How to read the columns

- Primary source. A citation printed by Crossref (author, title, journal, volume, pages, year, DOI) is as Crossref
  gives it, checked against the title by eye; a citation marked "to confirm" or written without volume and pages comes
  from memory of the work's identity and is to be confirmed against the source before it is used. No page number is
  given from memory.
- Access. `read` is a source whose full text was opened and read in this sprint (a dossier is linked).
  `read in part` names what was left. `open` is a full text found on archive.org whose address answers 200 and whose title
  matches by search, left unread. `paywalled` is a source confirmed behind a publisher's wall. `unknown` is everything
  else: no check was made, and the publisher is named where Crossref gives one. Royal Society pages and Springer or Wiley
  pages answer 403 to a program, so "paywalled" was not confirmed for any row; the JSTOR Early Journal Content on
  archive.org (the Royal Society's *Philosophical Transactions* to 1923, among others) is the route that worked for the
  five dossiers. The rows marked `unknown` whose journal is in that collection are likely to be reachable the same way.
- Preset now. "present, by key or title" means a regular expression on the key and title found a preset of that
  name in `simulation/presets/` (558 presets); whether it is built to the depth criteria, partial, or only named is for
  the stop to judge. "none" means no key or title matched; a preset built under another name would be missed.
- Stop. The stops are derived from the milestone table of the roadmap: 1 is Tiers 0 and 1; 2 and 3 are Tiers 2 to 5
  (here 2 to 3 and 4 to 5); 4 is Tiers 6 to 8 (rotation and contact); 5 is Tiers 9 and 10; 6 and 7 are Tiers 11a to 11d
  (electromagnetism); 8 is Tier 12; 9 is Tier 13b; 10 is Tier 15 (general relativity); 11 is Tier 13a (fluids); 12 is
  Tier 14 (the quanta); 13 is Tier 19 (the stars); 14 is Tier 16; 15 is Tier 17; 16 is Tier 18. The roadmap names the
  stops by subject and not by tier, so this split is to be confirmed by the coordinator.

## Tier 0, scalar kinematics (Stop 1)

| Experimenter | Year | What it measured or showed | Primary source | Access | Accurate reproduction or translation | Preset now | Stop |
|---|---|---|---|---|---|---|---|
| Philoponus | c. 530 | Held that bodies of unequal weight fall in times nearly equal, against Aristotle's rule | Philoponus, Commentary on Aristotle's Physics (6th c.); edition and division to confirm | unknown |  | present, by key or title: ARISTOTLES_WORLD | 1 |
| Stevin and de Groot | 1586 | Dropped two lead balls, one ten times the weight of the other, from about 30 ft and heard one impact | S. Stevin, De Beghinselen der Weeghconst (Leiden, 1586), appendix; to confirm | unknown |  | none | 1 |
| [Galileo, the inclined plane](experiments/GALILEO_PLANE.md) | 1604-1638 | Rolled a bronze ball down a grooved plank and found distances grow as the squares of the times | G. Galileo, Discorsi e dimostrazioni matematiche (Leiden, 1638), Third Day; trans. H. Crew and A. de Salvio (New York, 1914), pp. 178-179 | read, [dossier](experiments/GALILEO_PLANE.md) | text read at https://archive.org/details/dialoguesconcern010660mbp | present, by key or title: GALILEOS_CHORDS | 1 |
| Galileo, folio 116v | c. 1608 | Recorded the horizontal distance of a ball leaving a ramp from several heights, the data of the parabola | Galileo, Ms. Gal. 72, f. 116v (Biblioteca Nazionale Centrale, Florence); S. Drake, Galileo at Work (Chicago, 1978); to confirm | unknown |  | present, by key or title: GALILEOS_FOLIO_116V_FLIGHTS, GALILEOS_FOLIO_116V | 1 |
| Riccioli and Grimaldi | 1640s | Timed falling bodies from towers in Bologna against a pendulum | G. B. Riccioli, Almagestum novum (Bologna, 1651); to confirm | unknown |  | none | 1 |

## Tier 1, vector kinematics (Stop 1)

| Experimenter | Year | What it measured or showed | Primary source | Access | Accurate reproduction or translation | Preset now | Stop |
|---|---|---|---|---|---|---|---|
| Galileo, the ship's cabin | 1632 | Argued that no experiment inside a uniformly moving cabin reveals the motion | G. Galileo, Dialogo sopra i due massimi sistemi (Florence, 1632), Second Day; trans. S. Drake (1953) | unknown |  | present, by key or title: PASSING_SHIPS, STONE_FROM_THE_MAST, GALILEAN_MOONS | 1 |
| Galileo, projectile motion | 1638 | Showed a projectile's path as a parabola from a uniform horizontal motion and a falling one | Discorsi (1638), Fourth Day; Crew and de Salvio trans. (1914) | unknown |  | present, by key or title: SEMI_PARABOLA | 1 |
| Benzenberg and Reich | 1802-1831 | Dropped balls down a tower and a mine shaft and found the small eastward deflection from Earth's rotation | J. F. Benzenberg, Versuche über das Gesetz des Falls (Dortmund, 1804); F. Reich, Fallversuche über die Umdrehung der Erde (Freiberg, 1832); to confirm | unknown |  | none | 1 |

## Tier 2, Newtonian dynamics (Stop 2)

| Experimenter | Year | What it measured or showed | Primary source | Access | Accurate reproduction or translation | Preset now | Stop |
|---|---|---|---|---|---|---|---|
| Atwood | 1784 | Slowed free fall with two masses over a pulley to measure acceleration against force and mass | G. Atwood, A Treatise on the Rectilinear Motion and Rotation of Bodies (Cambridge, 1784) | unknown |  | present, by key or title: ATWOODS_MACHINE | 2 |
| [Newton, resistance of fluids](experiments/NEWTON_PRINCIPIA.md) | 1687-1710 | Timed pendulums and falling balls in air and water to find the drag law | I. Newton, Principia (1687), Book II; Desaguliers's falls from St Paul's (1719); to confirm | read in part, [dossier](experiments/NEWTON_PRINCIPIA.md) | Motte trans. (1729), vol. 2, text read at https://archive.org/details/bim_eighteenth-century_principia-english-th_newton-sir-isaac_1729_2 (OCR); the experiments of Book II Section VII (Proposition 40's demonstration unread) | present, by key or title: NEWTONS_DROPS_FROM_ST_PAULS | 2 |
| [Newton, weight and mass](experiments/NEWTON_PRINCIPIA.md) | 1687 | Compared the periods of pendulum bobs of different substances and found weight proportional to mass | Principia (1687), Book III, Proposition 6; Motte trans. (1729) | read in part, [dossier](experiments/NEWTON_PRINCIPIA.md) | Motte trans. (1729), vol. 2, Book III Prop. 6, pp. 220-221, text read (OCR) | present, by key or title: NEWTONS_PENDULUM_COLLISIONS, NEWTONS_PENDULUMS | 2 |
| Bessel | 1832 | Repeated Newton's pendulum test with more substances | Bessel, "Versuche über die Kraft, mit welcher die Erde Körper von verschiedener Beschaffenheit anzieht", *Astronomische Nachrichten* 10, 97-108 (1833); DOI 10.1002/asna.18330100701 | unknown (publisher Wiley; not checked) |  | none | 2 |
| Hooke | 1678 | Stretched springs and wires and found extension proportional to load | R. Hooke, Lectures de Potentia Restitutiva (London, 1678); to confirm | unknown |  | none | 2 |
| Coulomb, torsion | 1784 | Found the torque of a twisted wire proportional to the twist | C.-A. Coulomb, Recherches théoriques et expérimentales sur la force de torsion, Mém. Acad. Sci. 1784; to confirm | unknown |  | none | 2 |

## Tier 3, work and energy (Stop 2)

| Experimenter | Year | What it measured or showed | Primary source | Access | Accurate reproduction or translation | Preset now | Stop |
|---|---|---|---|---|---|---|---|
| [Rumford](experiments/RUMFORD_CANNON.md) | 1798 | Bored a cannon under water and found heat arising without limit from friction | Rumford, "IV. An inquiry concerning the source of the heat which is excited by friction", *Philosophical Transactions of the Royal Society of London* 88, 80-102 (1798); DOI 10.1098/rstl.1798.0006 | read, [dossier](experiments/RUMFORD_CANNON.md) | text read at https://archive.org/details/jstor-106970 | none | 2 |
| Davy | 1799 | Rubbed two blocks of ice in vacuum and melted them, against the caloric theory | H. Davy, An essay on heat, light, and the combinations of light, in T. Beddoes, Contributions to physical and medical knowledge (Bristol, 1799); to confirm | unknown |  | none | 2 |
| 's Gravesande | 1720s | Dropped brass balls into clay from several heights and found the dent grows as the speed squared | W. J. 's Gravesande, Physices elementa mathematica (Leiden, 1720-21); to confirm | unknown |  | none | 2 |
| [Joule, paddle wheel](experiments/JOULE_1850.md) | 1843-1850 | Churned water with falling weights and found the heat per unit of work | Joule, "III. On the mechanical equivalent of heat", *Philosophical Transactions of the Royal Society of London* 140, 61-82 (1850); DOI 10.1098/rstl.1850.0004 | read, [dossier](experiments/JOULE_1850.md) | text read at https://archive.org/details/jstor-108427 (JSTOR Early Journal Content, OCR) | present, by key or title: JOULES_PADDLE | 2 |
| Mayer | 1842 | Calculated the mechanical equivalent of heat from the specific heats of air | J. R. Mayer, Bemerkungen über die Kräfte der unbelebten Natur, Ann. Chem. Pharm. 42 (1842); to confirm | unknown |  | none | 2 |
| Rowland | 1879 | Redid Joule's experiment with a calorimeter, finding J as a function of temperature | H. A. Rowland, On the mechanical equivalent of heat, Proc. Am. Acad. Arts Sci. 15 (1880), 75-200; to confirm | unknown |  | none | 2 |

## Tier 4, momentum and collisions (Stop 3)

| Experimenter | Year | What it measured or showed | Primary source | Access | Accurate reproduction or translation | Preset now | Stop |
|---|---|---|---|---|---|---|---|
| Wallis, Wren and Huygens | 1668-1669 | Collided pendulum bobs for the Royal Society and found the law of momentum conservation | Phil. Trans. 3 (1668-69), the three accounts; to confirm | unknown |  | none | 3 |
| [Newton, impact of pendulums](experiments/NEWTON_PRINCIPIA.md) | 1687 | Measured the speeds of colliding balls before and after, finding restitution constant for each material | Principia (1687), Scholium after the Laws of Motion; Motte trans. (1729) | read in part, [dossier](experiments/NEWTON_PRINCIPIA.md) | Motte trans. (1729), vol. 1, Scholium to the Laws, pp. 35-37, text read at https://archive.org/details/bub_gb_Tm0FAAAAQAAJ (OCR) | present, by key or title: NEWTONS_CRADLE, THREE_RESTITUTIONS, SPRINGY_NEWTONS_CRADLE | 3 |
| Robins, ballistic pendulum | 1742 | Fired a ball into a heavy pendulum and found the ball's speed from the swing | B. Robins, New Principles of Gunnery (London, 1742); to confirm | unknown |  | present, by key or title: ROBINS_PENDULUM | 3 |

## Tier 5, gravitation and integrators (Stop 3)

| Experimenter | Year | What it measured or showed | Primary source | Access | Accurate reproduction or translation | Preset now | Stop |
|---|---|---|---|---|---|---|---|
| Aristarchus | c. 270 BCE | Estimated the Sun's distance from the half-Moon angle and the Moon's from eclipse timing | Aristarchus, On the Sizes and Distances of the Sun and Moon; T. Heath, Aristarchus of Samos (Oxford, 1913) | unknown |  | none | 3 |
| Eratosthenes | c. 240 BCE | Found Earth's circumference from the noon Sun's angle at Alexandria and Syene | Cleomedes, On the Circular Motion of the Celestial Bodies, I.10; Eratosthenes's own work is lost; to confirm | unknown |  | none | 3 |
| Yi Xing and Nan Gongyue | 724 | Measured the length of a degree of the meridian at several latitudes in Tang China | Old Book of Tang (Jiu Tangshu), treatise on astronomy; to confirm | unknown |  | none | 3 |
| al-Biruni | c. 1020 | Found Earth's radius from the dip of the horizon from a mountain | al-Biruni, Kitab tahdid nihayat al-amakin (Determination of the Coordinates of Cities); J. Ali trans. (Beirut, 1967); to confirm | unknown |  | none | 3 |
| Galileo, the moons of Jupiter | 1610 | Saw four moons circling Jupiter, a miniature system | G. Galileo, Sidereus Nuncius (Venice, 1610); A. Van Helden trans. (Chicago, 1989) | unknown |  | present, by key or title: GALILEOS_MOONS_1610 | 3 |
| Tycho and Kepler | 1609 | Reduced Tycho's observations of Mars to elliptical orbits and the area law | J. Kepler, Astronomia nova (Heidelberg, 1609); W. Donahue trans. (Cambridge, 1992) | unknown |  | present, by key or title: MARS_ELLIPSE_AND_EQUANT, KEPLER_THIRD_LAW, KEPLERS_TELESCOPE | 3 |
| Richer | 1672-1673 | Found a seconds pendulum shorter at Cayenne than at Paris, a first sign of Earth's flattening | J. Richer, Observations astronomiques et physiques faites en l'isle de Caïenne (Paris, 1679); to confirm | unknown |  | none | 3 |
| Picard | 1669-1670 | Measured a degree of the meridian by triangulation, the Earth's size used by Newton | J. Picard, Mesure de la terre (Paris, 1671); to confirm | unknown |  | none | 3 |
| Bouguer and La Condamine | 1735-1744 | Measured a meridian arc in Peru and the plumb line's pull from Chimborazo | P. Bouguer, La figure de la terre (Paris, 1749); to confirm | unknown |  | none | 3 |
| [Maskelyne at Schiehallion](experiments/MASKELYNE_SCHIEHALLION.md) | 1774 | Measured a plumb line's deflection by a mountain and gave the Earth's mean density | Maskelyne, "XLIX. An account of observations made on the mountain Schehallien for finding its attraction", *Philosophical Transactions of the Royal Society of London* vol. to confirm, 500-542 (1775); DOI 10.1098/rstl.1775.0050 | read in part, [dossier](experiments/MASKELYNE_SCHIEHALLION.md) | text read at https://archive.org/details/jstor-106220 | present, by key or title: SCHIEHALLION | 3 |
| [Cavendish](experiments/CAVENDISH_1798.md) | 1798 | Measured the pull between lead spheres with a torsion balance and found the Earth's density, 5.48 | Cavendish, "XXI. Experiments to determine the density of the earth", *Philosophical Transactions of the Royal Society of London* 88, 469-526 (1798); DOI 10.1098/rstl.1798.0022 | read, [dossier](experiments/CAVENDISH_1798.md) | text read at https://archive.org/details/jstor-106988 | present, by key or title: CAVENDISH_WEIGHS_THE_EARTH, CAVENDISHS_SHELL | 3 |
| [Boys](experiments/BOYS_1895.md) | 1895 | Redid Cavendish's with a quartz fibre and small gold balls, giving G | Boys, "I. On the Newtonian constant of gravitation", *Philosophical Transactions of the Royal Society of London. (A.)* 186, 1-72 (1895); DOI 10.1098/rsta.1895.0001 | read in part, [dossier](experiments/BOYS_1895.md) | text read at https://archive.org/details/philtrans01861213 (OCR; Table I read from the page image) | none | 3 |
| Gundlach and Merkowitz | 2000 | Measured G with a torsion balance at constant angular acceleration | J. H. Gundlach and S. M. Merkowitz, Phys. Rev. Lett. 85 (2000), 2869; volume and pages from memory, to confirm | unknown |  | none | 3 |
| Halley and Clairaut | 1758 | Returned Halley's comet on a date predicted from planetary perturbations | E. Halley, A Synopsis of the Astronomy of Comets (1705); A. C. Clairaut, Théorie du mouvement des comètes (Paris, 1760; not read) | Halley read, [dossier](experiments/HALLEY_1705.md); Clairaut unread | Halley text read at archive.org (three printings, OCR) | present, by key or title: HALLEYS_COMET_RETURNS | 3 |
| Le Verrier and Galle | 1846 | Found Neptune where perturbations of Uranus pointed | U. Le Verrier, Comptes rendus 23 (1846), no. 9, pp. 428-438 (31 August) and no. 14, pp. 657-660 (5 October) | read, [dossier](experiments/LE_VERRIER_1846.md) | text read on archive.org, per-issue scans (OCR) | present, by key or title: UNSEEN_PLANET_FOUND, LE_VERRIERS_PLANET, NEPTUNE_INVERSE_PROBLEM | 3 |
| [Newton, the Moon test](experiments/NEWTON_PRINCIPIA.md) | 1687 | Compared the Moon's fall with g scaled by the inverse square of the distance | Principia (1687), Book III, Proposition 4; Motte trans. (1729) | read in part, [dossier](experiments/NEWTON_PRINCIPIA.md) | Motte trans. (1729), vol. 2, Book III Prop. 4, pp. 216-217, text read (OCR) | present, by key or title: MOON_CENTRIPETAL_AS_NEWTON, NEWTONS_MOON_TEST, NEWTONS_SUN_TO_MOON | 3 |
| Eötvös | 1890-1922 | Compared inertial and gravitational mass of different substances with a torsion balance | v. Eötvös, Pekár, Fekete, "Beiträge zum Gesetze der Proportionalität von Trägheit und Gravität", *Annalen der Physik* 373, 11-66 (1922); DOI 10.1002/andp.19223730903 | unknown (publisher Wiley; not checked) |  | none | 3 |
| Roll, Krotkov and Dicke | 1964 | Compared aluminium and gold in the Sun's field | Roll, Krotkov, Dicke, "The equivalence of inertial and passive gravitational mass", *Annals of Physics* 26, 442-517 (1964); DOI 10.1016/0003-4916(64)90259-3 | unknown (publisher Elsevier BV; not checked) |  | none | 3 |
| MICROSCOPE | 2017 | Compared titanium and platinum masses in orbit | P. Touboul et al., MICROSCOPE Mission: First Results of a Space Test of the Equivalence Principle, Phys. Rev. Lett. 119 (2017), 231101; volume and pages from memory, to confirm | unknown |  | present, by key or title: COMPOUND_MICROSCOPE | 3 |
| Lunar laser ranging | 1969 on | Timed light pulses to Apollo's reflectors, testing the Moon's orbit and the equivalence of falling | C. O. Alley et al., Apollo 11 laser ranging retro-reflector: initial measurements from the McDonald Observatory, Science 167 (1970), 458; from memory, to confirm | unknown |  | none | 3 |

## Read ahead of their stop (second sprint)

Papers read for later stops or not on the 43 rows, with the dossier: Rømer (1677 Phil. Trans. note, `ROMER_1676.md`);
Bradley (1728, `BRADLEY_1728.md`, read in full); Huygens, Horologium Oscillatorium, in part (`HUYGENS_HOROLOGIUM.md`); Boyle's
pressure-volume table (unread, because the OCR fails on the table) (`BOYLE_PV.md`). Found on archive.org with a text layer and
left unread, `open`: Halley, *A synopsis of the astronomy of comets* (1705; `synopsisofastron00hall`, and in Gregory's
*Elements*, 1715 and 1726, `bim_eighteenth-century_astronomi-physic-g_gregory-david_1715_2`); Kepler, *Astronomia nova* (1609;
`astronomianovaai00kepl`) and the *Tabulae Rudolphinae* (1627; `tabulaerudolphin00kepl`); Torricelli, *Lettere fin qui
inedite* (1864, `letterefinquiin00torrgoog`, which is a different set of letters from the 1644 letter to Ricci, and the
Ricci-Torricelli correspondence of 1644 and 1645 in the Polish Academy's edition, `rcin.org.pl.WA35_216246_12629_Art20_186894`
and neighbours). Not found by a title search on archive.org: Pascal, *Recit de la grande experience de l'equilibre des
liqueurs* (1648), Le Verrier's 1846 notes in the *Comptes rendus*, and a translation of the Horologium by Blackwell; Gallica,
Google Books, HathiTrust and the Biodiversity Heritage Library were not tried in this sprint.

Third pass (2026-11-29): Newton's Book II Proposition 40 and its Scholium read (`NEWTON_PRINCIPIA.md`); Huygens's horary foot
and the thirteen theorems of Part V read in the Latin (`HUYGENS_HOROLOGIUM.md`; Blackwell's translation, `christiaanhuygen0000huyg`, is a lending-library scan whose
text answers 401); Halley's Synopsis in three printings (`HALLEY_1705.md`); Pascal's Récit with Périer's Relation of the
Puy-de-Dôme, read on French Wikisource (`PASCAL_PERIER_1648.md`); Le Verrier's memoir of 31 August 1846 and Galle's letter, on
archive.org per-issue scans of the *Comptes rendus* (`LE_VERRIER_1846.md`; Gallica answers 403 to a program). Torricelli's
letter to Ricci of 11 June 1644: the French edition of the Torricelli-Ricci correspondence of the Polish Academy is on archive.org
under `rcin.org.pl.WA35_*` (the letters of 1645 listed by search; the one of 1644 not yet opened); French Wikisource's Pascal page cites a
translation by Thurot. Boyle's Defence has a second scan (`..._boyle-robert_1682`; its table is unopened).

## For the owner to supply

No source is confirmed paywalled yet; the first sprint read what it could reach and checked no publisher's wall. The sources below are by Crossref's record in journals whose current publisher sells access; each is a candidate until its access is checked, and the owner may place copies in `docs/project/sources/library/`. Of the 43 rows, the primary sources not in a reachable copy are:

- Elsevier BV: Roll, Krotkov and Dicke
- The Royal Society: Joule, paddle wheel, Boys
- Wiley: Bessel, Eötvös

Sources listed with "to confirm" and no publisher (the ancient texts, the seventeenth-century books and the Comptes rendus) are books or journals whose editions are to be chosen; the reproduction and translation column names the standard one where I know it. Not yet checked: the Principia (Motte's translation of 1729 is on archive.org), Stevin, Riccioli, Robins and Richer.

## Presets missing (Tiers 0 to 5)

- Stop 1: Stevin and de Groot (1586); Riccioli and Grimaldi (1640s); Benzenberg and Reich (1802-1831)
- Stop 2: Bessel (1832); Hooke (1678); Coulomb, torsion (1784); Rumford (1798); Davy (1799); 's Gravesande (1720s); Mayer (1842); Rowland (1879)
- Stop 3: Wallis, Wren and Huygens (1668-1669); Aristarchus (c. 270 BCE); Eratosthenes (c. 240 BCE); Yi Xing and Nan Gongyue (724); al-Biruni (c. 1020); Richer (1672-1673); Picard (1669-1670); Bouguer and La Condamine (1735-1744); Boys (1895); Gundlach and Merkowitz (2000); Eötvös (1890-1922); Roll, Krotkov and Dicke (1964); Lunar laser ranging (1969 on)

## Queue for the next sprints (Tiers 6 to 19)

Named so that no subject is dropped; each gets a row of the same columns in stop order.

- Stop 4 (Tiers 6 to 8): Archimedes's lever, Newton's bucket, Hadley's trade winds, Foucault's pendulum and gyroscope,
  Sagnac, Michelson and Gale, Einstein and de Haas, Amontons, Coulomb's friction, Hertz's contact, Bowden and Tabor,
  Tower and Reynolds, Euler's capstan, Galileo's scaling of strength.
- Stop 5 (Tiers 9 and 10): Mersenne, Huygens's clock and sympathetic clocks, Derham, Kater (dossier here), Chladni,
  Faraday's crispations, Melde, Scott Russell, Kundt, Buys Ballot, Lissajous, Johann Bernoulli's brachistochrone, Fermi,
  Pasta, Ulam and Tsingou, Lorenz, Hénon and Heiles.
- Stops 6 and 7 (Tiers 11a to 11d): Gilbert, Shen Kuo's compass, Gray and Dufay, Franklin, Coulomb, Cavendish's electrical
  work, Plimpton and Lawton, Volta, Oersted, Ampère, Biot and Savart, Ohm, Hall, von Klitzing, J. J. Thomson, Millikan,
  Rowland, Faraday's induction, Henry, Lenz, Arago, Weber and Kohlrausch, Maxwell's ratio of units, Hertz, Bose,
  Lebedev, Nichols and Hull, Rømer, Bradley, Fizeau, Foucault, Michelson, Michelson and Morley, Kennedy and Thorndike,
  Trouton and Noble, Ibn Sahl, Ibn al-Haytham, al-Farisi, Mozi, Snell and Descartes, Grimaldi, Newton's prism and rings,
  Bartholin and Huygens, Malus, Young, Fresnel and Arago, Herschel, Fraunhofer, Kirchhoff and Bunsen, Brewster, Faraday
  rotation, Tyndall, Raman and Krishnan.
- Stop 8 (Tier 12): Torricelli, Pascal, von Guericke, Boyle, Mariotte, Amontons, Charles and Gay-Lussac, Dalton, Black,
  Joule and Thomson, Regnault, Dulong and Petit, Andrews, Brown, Perrin, Stefan, Lummer and Pringsheim, Rubens and
  Kurlbaum, Wien, Stern's molecular beams, Eucken, Kamerlingh Onnes, Bérut on Landauer.
- Stop 9 (Tier 13b): Fizeau's moving water, Michelson and Morley, Rayleigh and Brace, Kaufmann and Bucherer, Rossi and
  Hall, Frisch and Smith, Ives and Stilwell, Alväger, Bertozzi, Cockcroft and Walton.
- Stop 10 (Tiers 15a to 15d): Pound and Rebka, Hafele and Keating, Vessot and Levine, Le Verrier on Mercury, Shapiro,
  Cassini, Gravity Probe B, LAGEOS, Eddington and Dyson, twin quasar, Hulse and Taylor, the double pulsar, Weber's
  bars, LIGO, GW170817, the Event Horizon Telescope.
- Stop 11 (Tier 13a): Archimedes's floating bodies, al-Khazini, al-Biruni's densities, Stevin, Pascal's barrels,
  Bernoulli, Hagen and Poiseuille, Reynolds's pipe, Couette, Taylor and Couette, Bénard, Magnus, Taylor's Trinity
  estimate.
- Stop 12 (Tiers 14a to 14e): Hertz, Lenard and Millikan on the photoelectric effect, Röntgen, von Laue and the
  Braggs, Compton, Davisson and Germer, G. P. Thomson, Estermann and Stern, Jönsson, Colella, Overhauser and Werner,
  Balmer, Geiger and Marsden, Bohr, Franck and Hertz, Moseley, Stark, Zeeman, Stern and Gerlach, Uhlenbeck and Goudsmit,
  Freedman and Clauser, Aspect, Hensen, Anderson, Davis, Cornell and Wieman, Meissner, Kapitza, Osheroff, Josephson,
  Becquerel, the Curies, Rutherford and Soddy, Wilson, Chadwick, Cockcroft and Walton, Hahn and Strassmann, Meitner and
  Frisch, Hess, Powell, Wu, Reines and Cowan.
- Stop 13 (Tier 19): Bessel's parallax, Hertzsprung and Russell, Eddington's mass-luminosity, Payne, Adams on Sirius B,
  Baade and Zwicky, Hewish and Bell, SN 1987A, the Chinese records of the supernova of 1054, Tycho's nova.
- Stop 14 (Tier 16): Paschen, Lamb and Retherford, Kusch and Foley, Pohl on muonic hydrogen, Ewen and Purcell, Thomas.
- Stop 15 (Tier 17): Guggenheim's coexistence curve, Greiner on the Mott transition, Gabrielse on the electron g,
  the muon g-2, the weak neutral current, J/psi, W and Z, top, the Higgs boson.
- Stop 16 (Tier 18): Slipher, Leavitt, Hubble, Lemaître, Zwicky, Rubin, Penzias and Wilson, COBE, WMAP, Planck,
  Riess and Perlmutter, Burles and Tytler, Eisenstein on the acoustic peak, Clowe on the Bullet Cluster.

The dossiers of the next sprint follow the order of the stops. Primary sources not reached are listed above only when a
check was made; the first sprint made no paywall check.
