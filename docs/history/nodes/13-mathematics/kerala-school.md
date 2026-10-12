---
id: kerala-school
title: The Kerala school of astronomy and mathematics
lanes: [13, 1]
regions: [india]
start: 1380
start_uncertainty: 40
end: 1600
end_uncertainty: 50
kind: school
worldview: no
edges:
- builds-on: aryabhatiya
- parallel: tycho-brahe-observations
- parallel: copernican-heliocentrism
- builds-on: siddhantic-astronomy
- builds-on: bhaskara-instantaneous-speed
tiers: [5]
chapters: [interlude-b-truncation-rounding-and-the-declared-error]
status: survey
---

# The Kerala school of astronomy and mathematics

## A lineage on the Nīlā river

Between the late fourteenth and the seventeenth centuries a line of teachers and pupils in central Kerala, on the
south-western coast of India, produced infinite series for the inverse tangent, the sine and the cosine, a sine
table correct to the third sexagesimal place, a revised model of the planets, and a Malayalam textbook that proves
its results. The line begins with Mādhava of Saṅgamagrāma (about 1340–1425). His pupil Parameśvara of Vaṭaśśeri
(about 1360–1455) revised the planetary parameters from observation; Nīlakaṇṭha Somayājī reports that Parameśvara
observed eclipses for 55 years. Nīlakaṇṭha himself (1444–1545) studied astronomy under Parameśvara's son Dāmodara,
and Jyeṣṭhadeva, his younger contemporary, wrote the *Gaṇita-yukti-bhāṣā*, "rationales in mathematical astronomy",
about 1530 (Ramasubramanian and Sriram 2011, introduction). Mādhava's own surviving works are minor; the series are
his because every later Kerala author attributes them to him, and the *Yuktibhāṣā* names him for the arctangent
series explicitly. A. K. Bag (1979) dates Mādhava to about 1400 from an epoch used in his *Veṇvāroha*, and reports that later
writers called him a golavid, an expert on the sphere; Bag's chapter on trigonometry lists the series with their
proofs and names the *Yuktibhāṣā* as quoting Mādhava (the *Yuktibhāṣā* volume 2 scan opened for that check was not
readable as text: unverified there, and verified here from the 2008 edition).

The school's texts are Sanskrit verse, except the *Yuktibhāṣā*, written in Malayalam prose. The *Tantrasaṅgraha* of
Nīlakaṇṭha, about 430 verses in eight chapters, gives its own dates in the kaṭapayādi letter-numerals of its first and
last verses: Kali days 1 680 548 and 1 680 553 from the epoch of 17/18 February 3102 BCE, which are 22 and 27 March
1500 CE in the Gregorian calendar. Five days of composition, in 1500; the year 1501 sometimes given for the work is
off by one. Its commentaries, the *Laghu-vivṛti* and *Yukti-dīpikā* of Śaṅkara Vāriyar, and the *Yuktibhāṣā* carry the
explanations.

## The problem: precise sines for astronomy

Indian astronomy since Āryabhaṭa (499 CE) computed with Rsines, R sin θ, tabulated at 24 arcs, multiples of 225′,
with R the radius in arcminutes. Every true longitude, eclipse and planetary latitude passed through such tables,
and their precision bounded the astronomy's. Āryabhaṭa's table gives whole minutes. The Kerala astronomers wanted the
sine of any arc to any precision, and the circumference of a circle from its diameter. Both problems reduce to
expressing an arc through its sine, cosine or tangent.

## The series in their own form and in modern notation

### The circumference

Charles M. Whish, of the East India Company's civil service on the Madras establishment, presented the Kerala
texts in a paper read on 15 December 1832 and printed by the Royal Asiatic Society in 1834. He translated a verse that
gives the circumference:

> Multiply the diameter by 4, and from it subtract and add alternately the quotients obtained by dividing four
> times the diameter by the odd numbers 3, 5, 7, 9, 11, &c. (Whish 1834)

In modern notation, with C the circumference and d the diameter,

    C = 4d (1 − 1/3 + 1/5 − 1/7 + ...),   that is   π/4 = Σ (−1)^k / (2k + 1).

The series converges slowly: twenty terms leave an error of 0.05 in π. The verse goes on with a correction to the
last term, and a second verse, which Whish also translates, makes it "more complete": take the even number next
greater than the last odd divisor, and add or subtract a fraction formed from it. In modern form, with n terms
taken and S_n their sum, the corrected value is

    π/4 ≈ S_n + (−1)^n f(n),

with three corrections of increasing accuracy given in the Kerala texts:

    f₁(n) = 1/(4n),    f₂(n) = n/(4n² + 1),    f₃(n) = (n² + 1)/(n(4n² + 5)).

The rules of Whish's two verses, worked out, give f₂ and f₃; f₁ is the simplest of the family in the
reconstruction of Harikrishna, Rao and Bhat (2026). The numbers below are computed here. After n = 20 terms the error in π is −5.0 × 10⁻² uncorrected,
3.1 × 10⁻⁵ with f₁, −7.7 × 10⁻⁸ with f₂ and 4.3 × 10⁻¹⁰ with f₃. The corrections are the leading terms of an
asymptotic expansion of the remainder, and with them a few dozen terms give π to the precision of a sine table.

### The arctangent, the sine and the cosine

The general series of which the first is a case gives an arc from its sine and cosine. Whish translates it from the
*Tantrasaṅgraha*'s tradition: the first quotient is the sine times the radius over the cosine; each further quotient
comes from multiplying by the square of the sine over the square of the cosine; the quotients are divided in turn by
the odd numbers 1, 3, 5, 7, ...; and the difference of the sums of odd and even places is the arc (Whish 1834). In
modern notation, with t = tan θ and |t| ≤ 1,

    θ = t − t³/3 + t⁵/5 − t⁷/7 + ...

With t = 1, the arc of 45°, it returns the circumference series. Whish's text also gives the instruction to use the
cosine in place of the sine when the sine is the larger, which keeps |t| ≤ 1 where the series converges.

For the sine, Śaṅkara Vāriyar quotes 24 Rsines in kaṭapayādi verses that he attributes to Mādhava, each to the
third sexagesimal place, and Ramasubramanian and Sriram (2011, ch. 2) show that they follow from the series

    sin θ = θ − θ³/3! + θ⁵/5! − θ⁷/7! + θ⁹/9! − θ¹¹/11! + ...

taken to the term in θ¹¹. The first Rsine is 224′ 50″ 22‴. With R = 21600′/2π = 3437.74677′ (the verses give
R = 3437′ 44″ 48‴, within 0.4‴ of it), R sin 225′ = 224.839396′ = 224′ 50″ 21.8‴, which rounds to Mādhava's figure.
The series truncated at θ¹¹ errs by 0.7‴ at θ = 90°, the worst case in the table. The cosine series,
cos θ = 1 − θ²/2! + θ⁴/4! − ..., accompanies it in the same tradition.

## The proofs of the Yuktibhāṣā

The *Yuktibhāṣā* is a book of upapatti, demonstrations. Its derivation of the circumference series, as the edition of
Sarma, Ramasubramanian, Srinivas and Sriram (2008, §6.3) presents it and Harikrishna, Rao and Bhat (2026) restate it,
runs as follows. Take a circle of unit radius and the tangent at a point E; mark on the tangent, from E, a length 1
(an eighth of the circumscribed square's perimeter), and divide it into n equal parts at points A₁, ..., Aₙ. Join
each Aᵢ to the centre O; the hypotenuse OAᵢ has length kᵢ = √(1 + (i/n)²). Similar triangles give the half-chord of
the small arc between the hypotenuses OAᵢ and OAᵢ₊₁:

    bᵢ = (1/n) / (kᵢ kᵢ₊₁) ≈ (1/n) / (1 + (i/n)²).

The arc from E to the end of the tangent, an eighth of the circumference, is the sum of the bᵢ as n grows without
bound. Each term is expanded as a geometric series,

    1/(1 + x²) = 1 − x² + x⁴ − ...,

and the sums of equal powers of the integers are needed, Σ i^p for i up to n. The text shows that for large n
this sum approaches n^(p+1)/(p + 1) (the samaghāta-saṅkalita), so that

    π/4 = 1 − 1/3 + 1/5 − ...

In modern language the argument is the integral ∫₀¹ dx/(1 + x²) evaluated term by term, with the limit of a sum taken
before calculus had a name. The *Yuktibhāṣā* derives the end corrections, the sine and cosine series and the
arctangent series in the same manner.

## Nīlakaṇṭha's planetary model

The Indian planetary model before 1500 placed each planet with two corrections, the manda (the equation of centre)
and the śīghra (the anomaly from the Sun). For Mercury and Venus the manda correction was applied to the mean Sun,
and their latitudes were computed from a different quantity than those of Mars, Jupiter and Saturn. Nīlakaṇṭha
argued that a planet's latitude must depend on the deflection of the planet itself, and he applied the manda
correction for Mercury and Venus to the quantity the tradition called their śīghrocca, which corresponds to the
mean heliocentric planet. One treatment of latitude then covered all five planets.

In his commentary on the *Āryabhaṭīya* and two short works, the *Golasāra* and *Siddhānta-darpaṇa*, he described the
geometry this implies: the five planets move on eccentric orbits, inclined to the ecliptic, about the mean Sun,
which moves about the Earth. He deduced from the computational scheme that Mercury and Venus go round the Sun, and
that the period of their motion about it is the period of their latitude. Ramasubramanian and Sriram (2011,
appendix F) show that for longitudes and latitudes his model approximates Kepler's, with orbits about the mean Sun
in place of the true Sun, and they note that Tycho Brahe proposed the same arrangement of the system, on different
grounds, in the late sixteenth century.

The modern statement in heliocentric terms, a planet's latitude computed from its heliocentric position, is the
translators'. Nīlakaṇṭha's own framework stays geocentric, and his cosmology rests on what the computation requires.

## Worldview and heuristics

The school's astronomy is computational and observational. Parameśvara's 55 years of eclipse observations stand for
its rule that parameters are revised until computation and observation agree; the system he built on them is
called Dṛggaṇita. Proof in the *Yuktibhāṣā* serves explanation and assurance: a result is given with its upapatti, and
the text names the steps that are approximations made exact in the limit. The invariant the school relied on is
geometrical: the circle, its tangent and the similar triangles inside it, which carry every series.

## Achievements and limits

The established results are the series for π, the arctangent, the sine and the cosine, their correction terms, the
proof by summation of the circumference series, Mādhava's sine table, and Nīlakaṇṭha's revision of the planetary
model. These are agreed among the specialists who have edited the texts (Whish 1834; Rajagopal and Rangachari 1978;
Sarma et al. 2008; Ramasubramanian and Sriram 2011; Plofker 2009). The series are bound to geometry and to
trigonometric functions; the school has no general notion of a function, no derivative as an operation applied to
any function, and no fundamental theorem joining summation to tangents. Its mathematics served a sine table and a
planetary model, and it remained within a regional tradition of manuscripts.

## The transmission question

Whether the Kerala series reached Europe before Gregory, Newton and Leibniz is unsettled. The case for it is
circumstantial. In 2007 G. G. Joseph announced "strong circumstantial evidence" that the results passed to Jesuit
missionaries in Kerala, pointing to Jesuit requests for information on calendars and to the presence of
mathematically trained Jesuits in the region (University of Manchester, 2007; Almeida and Joseph 2004). The case
against is the absence of documents: a later search of Jesuit correspondence and reports found no translation or
transmission of anything beyond superficial scientific knowledge, and Joseph wrote that it was "hard to help feeling
disappointed that this hypothesis ultimately came to nothing" (as reported in *The Wire Science*). As the scholarship
stands, the series are established as Kerala's, their priority over the European series is established by date, and
their transmission is a hypothesis without documentary support.

## Historiography

Whish's paper of 1834 introduced the series to Europe and asserted that their invention "has originated in Malabar"
and was then unknown east of the Ghats (Whish 1834). It had little effect: the reigning account of Indian
mathematics long held that nothing of interest followed Bhāskara II in the twelfth century (*The Wire Science*).
Rajagopal and Rangachari's papers in the *Archive for History of Exact Sciences* (1978, 1986) returned to the texts; K. V. Sarma's editions made the texts available; and the
translations with mathematical notes by Ramasubramanian, Srinivas and Sriram set the modern standard. Plofker's
*Mathematics in India* (2009) places the school in the Sanskrit tradition and discusses what the verses attributed
to Mādhava say and what the commentaries add.

The biases run both ways. A Eurocentric history passed over the school for a century and a half after Whish, and
Joseph has argued that East-to-West transmission is held to a higher standard of evidence than the reverse. Claims
of Indian priority for the calculus as a whole overstate what the texts contain. The specialists' position states
the series as established, the proofs as present, the calculus as a general theory as absent, and the transmission as
unproven.

## In the engine and the book

The book's Interlude B treats truncation, the part of an exact result a computation leaves out, and the engine's
declared error, which carries a bound on it. The Kerala corrections are an early worked case of estimating the
remainder of a truncated series and cancelling its leading part, and a table of the four errors above at n = 20
belongs beside the interlude's own examples. Nīlakaṇṭha's model is a test for Tier 5: an orbit run of Mercury and Venus about the Sun, seen
from the Earth, reproduces the latitude behaviour his revision explained, and the same run shows the geocentric and
heliocentric descriptions as two frames of one motion.

## Sources

### Primary sources (editions, translations, scans)

- K. Ramasubramanian and M. S. Sriram, *Tantrasaṅgraha of Nīlakaṇṭha Somayājī*, translation with explanatory notes
  (London: Springer, 2011), <https://doi.org/10.1007/978-0-85729-036-6>
- K. V. Sarma, *Gaṇita-Yukti-Bhāṣā (Rationales in Mathematical Astronomy) of Jyeṣṭhadeva*, with explanatory notes by
  K. Ramasubramanian, M. D. Srinivas and M. S. Sriram, 2 vols. (New Delhi: Hindustan Book Agency, 2008),
  <https://doi.org/10.1007/978-93-86279-37-8>
- C. M. Whish, "On the Hindú Quadrature of the Circle, and the Infinite Series of the Proportion of the Circumference
  to the Diameter Exhibited in the Four Śástras, the Tantra Sangraham, Yucti Bháshá, Carana Padhati, and
  Sadratnamála", *Transactions of the Royal Asiatic Society of Great Britain and Ireland* 3 (1834): 509–523,
  <https://doi.org/10.1017/S0950473700001221>; scan: <https://archive.org/details/jstor-25581775>

### Secondary scholarship

- C. T. Rajagopal and M. S. Rangachari, "On an untapped source of medieval Keralese mathematics", *Archive for
  History of Exact Sciences* 18 (1978): 89–102, <https://doi.org/10.1007/BF00348142>
- C. T. Rajagopal and M. S. Rangachari, "On medieval Kerala mathematics", *Archive for History of Exact Sciences* 35
  (1986): 91–99, <https://doi.org/10.1007/BF00357622>
- K. Plofker, *Mathematics in India* (Princeton: Princeton University Press, 2009),
  <https://doi.org/10.1515/9781400834075>; reviewed by J. Hannah, *Aestimatio* 7 (2010): 45–53,
  <https://jps.library.utoronto.ca/index.php/aestimatio/article/download/25924/19064>
- D. F. Almeida and G. G. Joseph, "Eurocentrism in the History of Mathematics: the Case of the Kerala School", *Race
  & Class* 45 (2004): 45–59, <https://doi.org/10.1177/0306396804043866>
- University of Manchester, "Indians predated Newton 'discovery' by 250 years" (press release, 2007):
  <https://www.manchester.ac.uk/about/news/indians-predated-newton-discovery-by-250-years/>
- "Madhava and the uninfluential discovery of calculus", *The Wire Science*:
  <https://science.thewire.in/society/history/madhava-and-the-uninfluential-discovery-of-calculus/>
- Harikrishna V. J., V. Rao and S. Bhat, "Madhava's Pi-Series in the Modern Context" (preprint, 2026),
  <https://arxiv.org/abs/2602.14484>

### Carried from the merged node `kerala-school-astronomy`

- Ganita-Yukti-Bhasa (Rationales in Mathematical Astronomy) of Jyesthadeva, volume I, Springer, 2008: [https://doi.org/10.1007/978-93-86279-36-1](https://doi.org/10.1007/978-93-86279-36-1)
- Nilakantha Somasutvan, Tantrasamgraha, edited by K. Sambasiva Sastri (Trivandrum Sanskrit Series, 1958), in the Digital Library of India: [https://archive.org/details/in.ernet.dli.2015.485530](https://archive.org/details/in.ernet.dli.2015.485530)

### Carried from the merged node `kerala-series`

- A. K. Bag, Mathematics in Ancient and Medieval India (Varanasi: Chaukhambha Orientalia, 1979), full text read: [archive.org](https://archive.org/details/culture-and-history-of-mathematics-k.-v.-sarma-k.-ramasubramanian-m.-d.-srinivas)
- K. V. Sarma, K. Ramasubramanian, M. D. Srinivas and M. S. Sriram, Ganita Yukti Bhasa (Rationales in Mathematical Astronomy) of Jyesthadeva, Volume 2 (opened; the scanned text is not readable as OCR): [archive.org](https://archive.org/details/ganitayuktibhasasarmak.v.ramasubramaniank.srinivasm.d.sriramm.s.vol2_733_K)
