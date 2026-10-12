---
id: babylonian-mathematical-astronomy
title: Babylonian mathematical astronomy
lanes: [1, 13, 14, 2]
regions: [mesopotamia]
start: -652
start_uncertainty: 1
end: 75
end_uncertainty: 10
kind: tradition
worldview: no
edges:
- parallel: merton-calculators
- builds-on: babylonian-observational-astronomy
- parallel: oresme-latitude-of-forms
- builds-on: babylonian-sexagesimal-computation
tiers: [0]
chapters: [02-falling]
status: survey
---

# Babylonian mathematical astronomy

## The tradition and its records

From the seventh century BCE to the first century CE, a small body of scribes attached to the Esagila temple in
Babylon and to the Rēš temple in Uruk kept a nightly record of the sky and, from about the fourth century BCE, computed
the positions of the Moon and the planets in advance from arithmetic rules. These two activities left two corpora of
cuneiform tablets, and the node covers both, because the second was built on the first.

The first is the "regular watch" (Akkadian "naṣāru ša ginê"), the texts modern scholars call the astronomical diaries.
About 1000 of them survive, nearly all from Babylon and nearly all in the British Museum, dated from 652 to 60 BCE, most
of them from 380 to 60 BCE. Each covers six months, sometimes four or seven. A month's section records, day by day, the
Moon's and planets' passages by a set of reference stars (the "Normal Stars"), the planets' first and last
appearances and their stations, six time intervals between the rising and setting of the Moon and the Sun near full
and new moon (the "Lunar Six"), solstices and equinoxes, the weather; and, beside the sky, the market price of six
commodities, the level of the Euphrates and the events of the day (Ossendrijver 2018, lecture 2). Around the diaries
sit derived texts: eclipse reports from 747 BCE, Goal-Year texts from 236 BCE, almanacs.

The second corpus is the mathematical astronomy proper: about 350 tables of computed positions and phenomena (the
Moon about half of them, the five planets nearly all the rest, the Sun about 1 per cent) and about 110 procedure texts
that give the rules for computing them, written about 380 to 50 BCE, some 370 from Babylon and 90 from Uruk
(Ossendrijver 2018, lecture 3). Otto Neugebauer edited the tables in *Astronomical Cuneiform Texts* (1955, "ACT"),
and Mathieu Ossendrijver the procedure texts in 2012.

## The problem: predicting phenomena at the horizon

The scribes predicted events: the dates and zodiacal places of a planet's first appearance before sunrise, its first
station, its opposition, its second station and its last appearance (the "synodic phenomena"), and the dates of new
and full moon and of eclipses. These events mattered for the calendar, since the Babylonian month began with the first
appearance of the lunar crescent at sunset (Ossendrijver 2018, lecture 2). A continuous orbit in space appears nowhere in the texts; the object
of prediction is the sequence of discrete phenomena.

The first method was empirical and rests on the diaries. A Goal-Year text gathers, for a "goal year" Y, the
observations made one period earlier: Jupiter's synodic phenomena from year Y − 71 and its passages by Normal Stars
from Y − 83, Venus from Y − 8, Mercury from Y − 46, Saturn from Y − 59, Mars from Y − 79 and Y − 47, and the Moon's
eclipses and Lunar Six from Y − 18 (Hunger 2006, introduction, pp. IX–X). Each interval is a whole number of years
after which the planet's phenomena recur near the same dates and places: 71 years hold 65 synodic cycles of Jupiter
(Ossendrijver 2018, lecture 2). The method predicts, and it explains nothing; it requires a record kept for more than
eight decades.

## The content: step functions and zigzag functions

The mathematical astronomy replaced the look-up of an earlier year by a rule that generates each phenomenon from the
last. Two families of rules are known, called System A and System B since Neugebauer.

### System A: a step function of zodiacal position

A Jupiter table from Uruk (ACT 600, written 194 BCE, now split between the Louvre and Istanbul) lists the first
stations of Jupiter for the years 199 to 139 BCE, each one zodiacal sign and degree. The procedure behind it, from a
compendium of Jupiter rules from Babylon (BM 34081+), reads: "From 25 Gemini until 30 Scorpion you add 30. From 30
Scorpion until [25] Gemini you add 36." (Ossendrijver 2018, lecture 3). In modern form, the synodic arc Δλ, the
distance in longitude from one phenomenon to the next of the same kind, is a step function of the longitude λ:

    Δλ(λ) = 30°  for 85° ≤ λ < 240°,
    Δλ(λ) = 36°  otherwise,

with longitudes counted from 0° Aries (25 Gemini = 2 × 30° + 25° = 85°; 30 Scorpio = 7 × 30° + 30° = 240°). Across
the arc of 155° the planet advances 30° per cycle, across the remaining 205° it advances 36°. The number of synodic
cycles in one return of Jupiter to the same star follows from the two zones:

    N = 155/30 + 205/36 = 1955/180 = 391/36 = 10.8611.

The rule therefore carries a period relation: 391 synodic cycles in 36 sidereal revolutions. With the modern mean
periods, a sidereal period of 4332.589 days and a synodic period of 398.88 days (NASA, Jupiter fact sheet), the ratio
is 4332.589/398.88 = 10.8619, where the rounding of 398.88 to two decimals allows ±0.0001. The scheme's ratio lies
0.0008 below it, 0.007 per cent. Over the 36 revolutions the relation spans, 391 × 398.88 days = 427.0 years, the
difference accumulates to 0.028 of a synodic cycle, about 11 days. The arithmetic of the two zones is worked here from
the numbers of the procedure; the period relation it implies is the scheme's, the comparison with the modern periods
is ours.

### System B: the linear zigzag function

A lunar table of System B lists, line by line for consecutive conjunctions, the Sun's progress in longitude in the
preceding month. Its values change by a constant 0;18° per line (0.3°), rising to a fixed maximum and falling to a fixed
minimum. Neugebauer (1957, ch. V, pp. 111–114) recovered the extremes:

    M = 30;1,59°,   m = 28;10,39,40°,   d = 0;18°,

where the sexagesimal notation a;b,c means a + b/60 + c/60². A sequence on straight lines of slope ±d between M and m
is a "linear zigzag function". Its period P, the number of lines from one maximum to the next, is

    P = 2(M − m)/d = 2 × 1;51,19,20 / 0;18 = 12;22,8,53,20 lunar months = 12.369136 months.

This is the length of the year in synodic months, and, written as a ratio, 810 years = 10 019 months. The Sun's
progress in longitude per month, rising and falling about the mean 29;6,19,20° = 29.1054°, is the scheme's model of the
Sun's varying speed: the anomaly that modern theory assigns to the Earth's elliptical orbit appears here as a
piecewise-linear oscillation of the monthly increment. A Greek papyrus of the Roman period from Oxyrhynchus repeats
the same function: its first column runs 28;12,21°, 28;30,21°, 28;48,21°, 29;6,21°, rising by
0;18° per line with the unabbreviated parameters of the Babylonian tablets (Jones 2002, pp. 168–169).

The year length implied by P can be set beside the modern values. The NASA fact sheets give a synodic month of 29.53
days, a tropical year of 365.242 days and a sidereal year of 365.256 days. The ratios are 12.36851 and 12.36898, and
the rounding of the month to 29.53 days moves either by ±0.0021. System B's 12.36914 lies within that interval of both.
Neugebauer cautions that the parameters need not record an 810-year observing campaign: the increment d is a round
number chosen for convenience in computing, and the precision of P reflects that of M − m (1957, pp. 113–114).

### Area under a velocity graph: the Jupiter trapezoids

In 2016 Ossendrijver published a reading of five tablets from Babylon, dated 350 to 50 BCE, that changed the
established picture of this astronomy as purely arithmetical. One text (BM 40054, "Text A") gives Jupiter's daily
displacement after its first appearance:

> The White Star (= Jupiter): on the day of its (1st) appearance its displacement is 0;12, until 1,0 (= 60) days
> 0;9,30. You add 0;12 and 0;9,30, it is 0;21,30. You multiply it by 0;30 (= 1/2), it is 0;10,45. You multiply it by
> 1,0 (= 60) days, it is 10;45.

The daily displacement falls linearly from v₀ = 0;12°/day (0.2°/day) to v₆₀ = 0;9,30°/day (0.1583°/day) over 60
days, and the distance covered is

    D = 60 d × (v₀ + v₆₀)/2 = 60 × 0;10,45 = 10;45° = 10.75°.

Four other tablets (Texts B to E) state the same computation geometrically. Text B: "[0;12] is the large side, 0;9,30 is
the small side ... the sides of the trapezoid you add, you compute half of it and you [multiply it by sixty (days)], it
is 10;45, the area." It goes on to bisect the trapezoid, to find when Jupiter has covered half the 10;45°: the
dividing velocity is 0;10,49,20°/day and the time 28;15,42 days (Ossendrijver 2016; 2018, lecture 3). Both values follow
from the Old Babylonian rule for cutting a trapezoid into two of equal area, a transversal of length
v_c = √((v₀² + v₁²)/2): with the tablet's numbers v_c = 0.180374°/day = 0;10,49,20, and the time at which the velocity
reaches it, t_c = 60 d × (v₀ − v_c)/(v₀ − v₆₀) = 28.2617 days = 28;15,42 days. The tablet's sexagesimal digits are
reproduced to the last place given.

In modern terms the scribes computed the displacement of a uniformly decelerating body as the area under its
velocity-time graph, x = ∫ v dt, the area of a trapezoid for a linear v(t). Ossendrijver calls the figure a trapezoid
in "time-velocity space". The tablets draw no graph, and James Evans judged it "far from clear that the Babylonian
scribes would have seen it that way", while granting them "an instinctual grasp of the mean-speed theorem" (quoted in
Physics World, 2016). The geometric technique itself is certain: the tablets name
the sides, the area and the bisection. The same mean-speed rule, distance = (v₀ + v₁)/2 × t, was stated at Merton
College in the fourteenth century and proved geometrically by Nicole Oresme in his *Tractatus de configurationibus
qualitatum et motuum*; nothing connects the two, and the comparison is one of content (Ossendrijver 2016).

## Worldview and heuristics

The texts contain no physical cause for the motions they predict, no spheres and no forces. Celestial phenomena
were signs. The omen series *Enūma Anu Enlil* ("When Anu and Enlil") reads, in its twentieth tablet on lunar
eclipses: "If an eclipse occurs in month III, day 14: a powerful king who won renown will die" (Ossendrijver 2018,
lecture 2). The diaries' juxtaposition of sky, prices and river levels served a search for correlations between them. A procedure
text from Uruk (SpTU I 94, about 330 BCE) prescribes observing first and last appearances, stations and brightness to
predict the market rate of barley (Ossendrijver 2018, lecture 2). Francesca Rochberg (2004) argues that these
"celestial sciences" must be read within that divinatory culture, without forcing them into a modern image of
science.

The invariants the scribes trusted were periods: whole numbers of years in which a planet's phenomena recur (the
Goal-Year intervals), and ratios of whole numbers of cycles built into the parameters of Systems A and B. Prediction
was a matter of exact arithmetic on those periods, in sexagesimal place value with fractions carried to many places.
The heuristic is phenomenological in the strict sense: a function of time or of longitude that reproduces the
recorded phenomena, with no model of what moves.

## Achievements and limits

The tradition produced the earliest quantitative, predictive and tested description of a natural regularity that
survives: tables of lunar and planetary phenomena whose parameters encode the length of the year, the month and the
planetary periods to a few parts in 10⁵. It produced a dated record of observations covering six centuries.
Stephenson, Morrison and Hohenkerk (2016) analysed over 180 Babylonian eclipse timings, made with some form of clock,
probably a water clock, among the records from 720 BCE onward that give the lengthening of the mean solar day:
+1.8 ms per century on average, against +2.3 ms per century predicted from tidal friction alone. They estimate that
fewer than 10 per cent of the original Babylonian records survive. Its limits follow from its object: the schemes predict phenomena and positions along the zodiac and
contain no distances, no latitude theory of comparable precision, and no geometry of the system as a whole. The
step and zigzag functions approximate smooth variations by straight segments, and their errors are those of a
piecewise-linear fit to a sinusoid.

## Transmission

Babylonian parameters and methods reached Greek astronomy. Neugebauer showed in 1988 that a Greek papyrus of the first
century CE (P. Colker) contains a run of System B's lunar function G, and concluded that there were people studying
Babylonian astronomy "from ephemerides written in Greek, thus without the need to consult cuneiform tablets" (quoted
in Ossendrijver 2018, lecture 4). Jones (2002) published two further papyri from Roman Egypt with System B columns
in the cuneiform format, zodiacal signs written after the degrees, two centuries after the last cuneiform
tables. Demotic ostraca of the first century CE, probably from Thebes, give procedures for Mercury in System A
(Ossendrijver 2018, lecture 4). Ptolemy's *Almagest* cites Babylonian timings of lunar eclipses from 721 to
382 BCE, several of them acquired by Hipparchus in the late second century BCE (Stephenson et al. 2016). The path into
Hipparchus and Ptolemy is the subject of the node `hellenistic-astronomy`.

## Historiography

The decipherment began with two Jesuits, Joseph Epping and Johann Strassmaier, whose paper of 1881 identified lunar
and planetary tables; Franz Kugler extended it from 1900 to 1924 (Neugebauer 1957, ch. V; Ossendrijver 2018,
lecture 3). Neugebauer's ACT (1955) and his *History of Ancient Mathematical Astronomy* (1975) fixed the field's
terms, among them the "arithmetic view": in his words, the ephemerides had been computed "exclusively by means of intricate difference sequences", "with no attempt of a
geometric representation" (HAMA, quoted in Ossendrijver 2018, lecture 3). The trapezoid
texts of 2016 qualify that view. Abraham Sachs and Hermann Hunger edited the diaries from 1988; Hunger and David
Pingree surveyed the whole field in 1999.

Three biases of the literature are visible. The corpus comes almost entirely from a few temple archives, acquired by
the British Museum in the late nineteenth century (one lot of about 800 tablets arrived on 25 June 1881), so its
chronological spread reflects survival and purchase.
Early historians measured the texts against Greek geometrical astronomy and found them lacking in "theory"; Rochberg's
work answers that frame. And the field is small: most tablets have been read by one or two scholars, and a new
tablet can overturn a general claim, as BM 40054 did.

## In the engine and the book

The trapezoid computation is Tier 0's kinematics: a body without a mass whose velocity falls at a constant rate, its
displacement the area under v(t), x = v₀t + ½at², with v₀ = 0.2°/day and a = (0.1583 − 0.2)/60 = −6.94 × 10⁻⁴ °/day².
At t = 60 days that gives 12° − 1.25° = 10.75°, the tablet's 10;45. A preset that runs Jupiter's 60 days and bisects
the trapezoid, with the tablet's numbers in the explainer, would set the oldest surviving use of the rule beside
Galileo's odd numbers in chapter 2, `02-falling`. The period relations are a test for Tier 5's orbits: a two-body
run of the Sun, the Earth and Jupiter returns the synodic period, and the count of synodic cycles in 36 revolutions
can be checked against the scheme's 391.

## Sources

### Primary sources (editions and translations)

- O. Neugebauer, *Astronomical Cuneiform Texts: Babylonian Ephemerides of the Seleucid Period for the Motion of the Sun,
  the Moon, and the Planets*, 3 vols. (London: Lund Humphries, for the Institute for Advanced Study, 1955). Catalogue
  record: <https://nabucco.acdh.oeaw.ac.at/archiv/bibliography/detail/978>
- M. Ossendrijver, *Babylonian Mathematical Astronomy: Procedure Texts* (New York: Springer, 2012),
  <https://doi.org/10.1007/978-1-4614-3782-6>
- H. Hunger, with materials by A. J. Sachs, *Astronomical Diaries and Related Texts from Babylonia*, vol. VI, *Goal Year
  Texts* (Vienna: Österreichische Akademie der Wissenschaften, 2006), introduction pp. IX–X: the Goal-Year intervals.
  Scan: <https://archive.org/details/hunger-adart>
- M. Ossendrijver, "Ancient Babylonian astronomers calculated Jupiter's position from the area under a time-velocity
  graph", *Science* 351 (2016): 482–484, <https://doi.org/10.1126/science.aad8085>

### Secondary scholarship

- M. Ossendrijver, *The Sky over Ancient Iraq: Babylonian Astronomy in Context*, Rostovtzeff Lectures, ISAW, 2018.
  Lecture 2, diaries and Goal-Year methods: <https://userpage.fu-berlin.de/ossendrijver/isaw-2.pdf>; lecture 3, the
  corpus, Jupiter's System A and the trapezoid texts: <https://userpage.fu-berlin.de/ossendrijver/isaw-3.pdf>;
  lecture 4, transmission to Egypt: <https://userpage.fu-berlin.de/ossendrijver/isaw-4.pdf>
- M. Ossendrijver, "Bisecting the trapezoid: tracing the origins of a Babylonian computation of Jupiter's motion",
  *Archive for History of Exact Sciences* 72 (2018): 145–189, <https://doi.org/10.1007/s00407-018-0204-4>
- M. Ossendrijver, "New Results on a Babylonian Scheme for Jupiter's Motion along the Zodiac", *Journal of Near
  Eastern Studies* 76 (2017): 231–247, <https://doi.org/10.1086/693459>
- O. Neugebauer, *The Exact Sciences in Antiquity*, 2nd ed. (Providence: Brown University Press, 1957), ch. V,
  pp. 111–114: System B's solar zigzag function. Scan (controlled lending):
  <https://archive.org/details/exactsciencesina00neug>
- O. Neugebauer, *A History of Ancient Mathematical Astronomy* (Berlin: Springer, 1975),
  <https://doi.org/10.1007/978-3-642-61910-6>
- H. Hunger and D. Pingree, *Astral Sciences in Mesopotamia* (Leiden: Brill, 1999),
  <https://doi.org/10.1163/9789004294134>
- F. Rochberg, *The Heavenly Writing: Divination, Horoscopy, and Astronomy in Mesopotamian Culture* (Cambridge:
  Cambridge University Press, 2004), <https://doi.org/10.1017/CBO9780511617409>
- A. Jones, "Babylonian Lunar Theory in Roman Egypt: Two New Texts", in *Under One Sky: Astronomy and Mathematics in the
  Ancient Near East* (2002), pp. 167–174,
  <https://archive.nyu.edu/jspui/bitstream/2451/59878/2/Jones%202002%20Bab%20lunar%20theory%20in%20Egypt%20UOS.pdf>

- "Babylonian astronomers used abstract geometry to track Jupiter", *Physics World*, 28 January 2016: the comments
  of J. Evans and F. Rochberg, <https://physicsworld.com/a/babylonian-astronomers-used-abstract-geometry-to-track-jupiter/>
- F. R. Stephenson, L. V. Morrison and C. Y. Hohenkerk, "Measurement of the Earth's rotation: 720 BC to AD 2015",
  *Proceedings of the Royal Society A* 472 (2016): 20160404, <https://doi.org/10.1098/rspa.2016.0404>; open text:
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC5247521/>

### Modern values

- NASA Goddard Space Flight Center, Jupiter fact sheet (sidereal period 4332.589 d, synodic period 398.88 d):
  <https://nssdc.gsfc.nasa.gov/planetary/factsheet/jupiterfact.html>; Moon fact sheet (synodic period 29.53 d):
  <https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html>; Earth fact sheet (tropical year 365.242 d,
  sidereal year 365.256 d): <https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html>

### Carried from the merged node `babylonian-systems-a-b`

- Hermann Hunger and John M. Steele, The Babylonian Astronomical Compendium MUL.APIN (Routledge, 2018): [https://www.routledge.com/The-Babylonian-Astronomical-Compendium-MULAPIN/Hunger-Steele/p/book/9781315168722](https://www.routledge.com/The-Babylonian-Astronomical-Compendium-MULAPIN/Hunger-Steele/p/book/9781315168722)

### Carried from the merged node `babylonian-jupiter-kinematics`

- Ossendrijver, M., the same article, author's copy. [PDF](https://userpage.fu-berlin.de/ossendrijver/ossendrijver-2016-science-all.pdf)
