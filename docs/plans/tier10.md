# Plan: Tier 10, analytical mechanics: the Lagrangian and the Hamiltonian

Part of `docs/plans/tiers_8_to_13.md`. Package `engine/tier10_analytical/`. Written on 2026-10-06 from the draft of
the same day, against the plans for Tiers 8 and 9 (`docs/plans/tier8.md` on `wip/plan-tier8`, `docs/plans/tier9.md`),
the engine's dual numbers (`engine/tier5_gravitation/calculus.py`), the planet's real pull (A5.27, A5.28: G M = 3.986004418
× 10¹⁴ m³/s², R = 6 371 008.8 m, 9.82022 m/s² at the ground) and the measured-data convention of `docs/DATA.md` (A0.40,
`simulation/data.py`). The sections follow the overview's order, with a register of measured data, a section on
finite propagation, and the lesson planned as a chapter of the book. Every number below was computed for this plan in
plain floats from the formulas it gives, with g = 9.82022 m/s² unless a scene says otherwise; each is replaced by the
engine's own run, with its range, when the preset is built.

## In one paragraph

A double pendulum built from Tier 8's joints, released in its slow normal mode, drifts at its joints and its energy
moves with each position correction, and writing its equations of motion force by force does not scale to three
links. Tier 10 derives the equations of motion of any system from one function, L = T − U, in coordinates the user
chooses, with every derivative taken by Tier 5's nested dual numbers: exact within its range, with no step to choose.
It turns L into the Hamiltonian by the Legendre transform, steps the motion by methods that keep phase-space area, and
checks that they do by computing each step's Jacobian. It makes Noether's theorem code: a symmetry of L is found and
the quantity it keeps is promised and checked, the thread that runs through every tier. Its scenes are set against
history: Foucault's pendulum turning 11.325° an hour in the Panthéon, Shinbrot's double pendulum parting at 7.5 ± 1.5
per second, Bernoulli's brachistochrone and Huygens's tautochrone, Newton's Moon and Hall's exponent for Mercury, and
a slinky whose bottom waits for news from its top. The last shows the tier's edge: a Lagrangian of particles holds
only forces that act at once, and a delay needs a field with coordinates of its own (Tier 11c).

## The trigger, against what was measured

### What Tier 9 leaves, in this engine's terms

**The test.** `tests/test_tier9_double_pendulum.py::test_a_double_pendulum_built_from_joints_keeps_its_energy_and_its_slow_mode`
is Tier 9's last commit (`docs/plans/tier9.md`, The trigger to leave), a strict expected failure. Two 1 kg disc bobs
hang on distance joints of 1 m, the pivot to the first and the first to the second, in the Earth's pull, released in
the slow normal mode, θ₁ = 2°, θ₂ = √2 × 2°. The test asks for the energy kept within 10⁻⁹ of its start over 20 s,
each joint's length within 10⁻⁹ m, and the first bob's angular frequency, read from its crossings of the vertical,
agreeing with the slow mode's √((2 − √2) g/L) = 2.39845 rad/s. Tier 8's joints keep each length on the velocities and
move the bodies back by projection, declaring the distance moved and the energy changed (Tier 8's A8.7); the
measured drift and energy change are logged in Tier 9's notes when the test is written. This plan quotes no number for
them until that run exists.

**What the exact motion does.** The two-link Lagrangian (below), stepped by classical RK4 in floats at 0.2 ms for 20 s,
gives the slow mode's frequency from 15 crossings as 2.39820 rad/s: below the linear 2.39845 rad/s by 1.04 × 10⁻⁴ of
itself, the amplitude's own correction at 2°. A frequency read from any exact solution misses the linear value by that
much, so the test's "agreeing" holds only when the linear mode's range carries its amplitude correction (question Q3).
The energy above the resting state is 0.023928 J. Stepped at 1 ms for 20 s, RK4 keeps it within 7 × 10⁻¹⁵ J and the
implicit midpoint rule within 5.2 × 10⁻¹² J: each meets the test's 10⁻⁹, read as a fraction of that energy, with room.

**The spec's Tier 8 trigger, folded in (overview, decision D3).** "A pendulum built from a RevoluteJoint swings, but
the engine has no language yet for describing why a pendulum's period is what it is." Tier 8 already gives the single
pendulum's period from energy and an integral, 4√(L/g) K(sin(θ₀/2)) by Gauss's arithmetic-geometric mean (Tier 8's
A8.11). What stays without a derivation is every system of more than one link: the double pendulum's equations, its
normal modes, its chaos. That is Tier 10's subject.

**Why force by force does not scale.** The double pendulum by Newton's laws needs both rods' tensions as unknowns,
four equations of motion and two constraints, solved together; the triple pendulum, six and three; a pendulum on a
spring on a turntable, a fresh derivation. By Lagrange's method each is a list of places as functions of the chosen
coordinates (the embedding) and a potential: the triple pendulum is three lines, and its normal modes, √(λ g/L) with
λ the roots of λ³ − 9λ² + 18λ − 6 = 0, come out of the same machinery: 2.02064, 4.74661 and 7.85930 rad/s for equal
1 m links in the Earth's pull (TRIPLE_PENDULUM).

### What nature does: the register of measured data

Every figure below is named with its exact source. "Verified" says what was checked while this plan was written, on
2026-10-06, with web search alone: fetches of publishers' pages, arXiv, Wikipedia and university servers were blocked
in this environment, and the session's shared search budget ran out before the last entries marked "from memory"
could be checked. A figure marked unverified stays out of `simulation/datasets/` until it is checked against the
printed source (DATA.md: a number that cannot be traced to a source is left out). A published computation is labelled
"computed" and enters as a computation, set beside the engine's run and kept apart from measurements.

| Id | Figure, as the source gives it | Source | Uncertainty stated | Verified | Used by |
|---|---|---|---|---|---|
| D10.1 | The Panthéon pendulum: a 28 kg brass-coated lead bob on a 67 m wire, a swing of about 16 s; the plane of swing turning clockwise about 11.3° an hour, a full turn in about 32 hours | L. Foucault, "Démonstration physique du mouvement de rotation de la terre au moyen du pendule", *C. R. Acad. Sci. Paris* 32, 135–138 (1851), presented by Arago on 3 February 1851, after the demonstration in the meridian room of the Paris Observatory that day; the Panthéon pendulum hung a few weeks later | none | the wire, the bob, the 16 s, the 11.3° an hour and the 32 hours, from search summaries (Wikipedia, the Linda Hall Library, APS News "This month in physics history"); the paper's volume, pages and date, from booksellers' and library records. The memoir's own figures are unread | FOUCAULT_PANTHEON |
| D10.2 | The sine law: the plane turns at the Earth's rate times the sine of the latitude; none at the equator, a full turn a sidereal day at a pole | Foucault (1851), as above | (a law: no figure) | that Foucault derived and stated it, from search summaries | the lesson; FOUCAULT_BY_LATITUDE |
| D10.3 | A short Foucault pendulum, about 1.5 m, its turning measured to about 1% | H. Kamerlingh Onnes, *Nieuwe bewijzen voor de aswenteling der aarde*, doctoral thesis, Groningen (1879), suggested by Kirchhoff | "about 1%" | the thesis, its title and the accuracy, from search summaries (Wikipedia, the Nobel Foundation's biography, the KNAW biography); the measured rates **unread** | the lesson's story; FOUCAULT_BY_LATITUDE once read |
| D10.4 | A driven 26.9° S pendulum turns at 6.8 ± 0.3 ° an hour, against 6.810° an hour expected | "A short driven Foucault pendulum at 26.9° S latitude", *Revista Brasileira de Ensino de Física* (2023), SciELO | ± 0.3 °/h, its kind (σ or a range) to read | the figures and the title, from search summaries of the SciELO page and DOAJ; the authors **to read** | FOUCAULT_BY_LATITUDE |
| D10.5 | 9.89° an hour measured, within 0.5 and within 0.2 ° an hour in two settings | "A Foucault's pendulum design", *Rev. Sci. Instrum.* (2010), PubMed 21133496 | ± 0.5 and ± 0.2 °/h, their kind to read | the figures and the title, from a search summary; the authors, the latitude and the settings **to read** | FOUCAULT_BY_LATITUDE once read |
| D10.6 | A 480.3 cm pendulum's turning, and Foucault's 67 m Panthéon parameters, modelled as Airy's precession, the Coriolis turning and the support's anisotropy together; Airy's precession can cancel the Earth's and stop the turning | N. N. Salva and H. R. Salva, "Interplay between Airy and Coriolis precessions in a real Foucault pendulum", *Am. J. Phys.* 93(4) (2025), arXiv 2502.12230 | to read | the authors, the journal, the 480.3 cm and the finding, from search summaries (AIP Scilight, EBSCO, AAPT's April 2025 contents); the measured rates **to read** | AIRYS_OVAL; FOUCAULT_PANTHEON's explainer |
| D10.7 | An oval swing's apses advance: the time from one apse to the next is half a revolution's divided by 1 − (3/8) sin² α | G. B. Airy, "On the vibration of a free pendulum in an oval differing little from a straight line", read 9 May 1851, *Mem. R. Astron. Soc.* 20 (1851) | (a theory) | the title, the date and the result, from search summaries of an annotated copy (members.loria.fr/DRoegel) and of D10.6; the volume's pages **to read** | AIRYS_OVAL |
| D10.8 | Two double pendulums released alike part as e^(λt): measured λ = 7.5 ± 1.5 s⁻¹ for typical starting states; the authors' simulation of an idealized model, 7.9 ± 0.4 s⁻¹ | T. Shinbrot, C. Grebogi, J. Wisdom and J. A. Yorke, "Chaos in a double pendulum", *Am. J. Phys.* 60, 491–499 (1992) | ± 1.5 s⁻¹ and ± 0.4 s⁻¹, their kind to read | both figures, from the abstract as search summaries quote it; the apparatus (two physical pendulums: arm lengths, masses, moments of inertia), the starting states and the measuring method **to read**; a description of aluminium arms about 10.75 inches long found on a demonstration page is **unverified** as theirs | SHINBROTS_PENDULUM; DOUBLE_PENDULUM_TWINS's explainer |
| D10.9 | The challenge: the curve of quickest descent between two points; five solutions (the two Bernoullis, Newton, Leibniz, L'Hôpital), printed in *Acta Eruditorum*, May 1697 (Leibniz p. 205, Johann pp. 206–211, Jakob pp. 211–214) | Johann Bernoulli, "Problema novum ad cujus solutionem Mathematici invitantur", *Acta Eruditorum*, June 1696 | (history) | from search summaries (MacTutor, Wikipedia) | BRACHISTOCHRONE_RACE; the lesson's story |
| D10.10 | Transit times of a toy car over several paths between two points, timed to 0.001 s by an electromagnetic release and a purpose-built clock; standard deviations of about 0.001 s; the paths differing by 0.05 to 0.5 s; the cycloid fastest | F. M. Phelps III, F. M. Phelps IV, B. Zorn and J. Gormley, "An experimental study of the brachistochrone", *Eur. J. Phys.* 3, 1–4 (1982), doi 10.1088/0143-0807/3/1/001 | about 0.001 s | the method, the resolution and the spread, from the abstract; the times for each path and the track's geometry **to read** | BRACHISTOCHRONE_RACE once read |
| D10.11 | A billiard ball rolling in grooved cycloidal and straight tracks; the cycloid fastest; released from several points, it reaches the bottom at one time | "Cycloid experiment for freshmen physics labs", *Turkish J. Phys.* 42 (2018), arXiv 1702.06597 | to read | the experiment, from the abstract; the authors and the times **to read** | TAUTOCHRONE once read |
| D10.12 | The cycloid is the tautochrone: found by Huygens in 1659, proved in *Horologium Oscillatorium* (Paris, 1673); cycloidal cheeks to make a clock's pendulum keep time at any swing; clocks tried at sea in 1662 and 1686 | C. Huygens, *Horologium Oscillatorium sive de motu pendulorum* (1673) | (history) | from search summaries (Museo Galileo, Wikipedia, MacTutor) | TAUTOCHRONE; GALILEO_AND_HUYGENS |
| D10.13 | A pendulum's swing takes the same time whatever its width | G. Galileo, *Discorsi e dimostrazioni matematiche intorno a due nuove scienze* (Leiden, 1638), First Day | (a claim) | the claim, in general terms, from search summaries (Museo Galileo); his words and the widths he named **unverified** | GALILEO_AND_HUYGENS |
| D10.14 | An apse that advances 3°3′ in a revolution goes with a force inversely as the 2 4/243 power of the distance (Book I, Prop. 45, Cor. 2); the Sun's pull, computed, gives about half the Moon's apsidal motion (1°31′28″) | I. Newton, *Philosophiae Naturalis Principia Mathematica* (London, 1687) | none | the proposition, the 3°3′, the 2 4/243 and the half, from search summaries (Wikipedia, "Newton's theorem of revolving orbits"; arXiv 2310.05584's abstract); Newton's text and its page in the Cohen–Whitman translation **to read** | NEWTONS_MOON |
| D10.15 | Gravitation as the 2.00000016 power of the distance would move Mercury's perihelion as observed; the excess Newcomb found, 43″ a century, as Hall quotes it | A. Hall, "A suggestion in the theory of Mercury", *Astron. J.* 14, 49–51 (1894), dated Boston, 2 June 1894; S. Newcomb (1895) used 2.0000001612 for the four inner planets | none | the paper, its date, the exponent and Newcomb's 43″, from search summaries (the ADS scan's record; a Cambridge IAU paper); Le Verrier's figure as Hall quotes it (one summary says 88.7″) **to read**; the lunar test that ruled the exponent out, early in the twentieth century, from a summary, its author and figures **to read** | HALLS_EXPONENT |
| D10.16 | Of all central forces, only the inverse square and Hooke's law close every bounded orbit | J. Bertrand, "Théorème relatif au mouvement d'un point attiré vers un centre fixe", *C. R. Acad. Sci.* 77, 849–853 (1873), session of 20 October 1873 | (a theorem) | from search summaries (Wikipedia; arXiv 0704.2396, an English translation) | INVERSE_CUBE_UNIVERSE |
| D10.17 | The vector kept by the Kepler problem, pointing at the perihelion: known to Hermann and Johann Bernoulli (1710), Laplace (1799), Hamilton; Runge (1919); Lenz, *Z. Phys.* 24, 197–207 (1924); used by Pauli for hydrogen, *Z. Phys.* 36, 336–363 (1926) | H. Goldstein, "Prehistory of the 'Runge–Lenz' vector", *Am. J. Phys.* 43, 737–738 (1975); "More on the prehistory of the Laplace or Runge–Lenz vector", 44, 1123 (1976) | (history) | from search summaries | ECCENTRICITY_ARROW; the lesson |
| D10.18 | Each continuous symmetry of an action gives a conserved quantity (the first theorem); symmetries that depend on arbitrary functions give identities (the second) | E. Noether, "Invariante Variationsprobleme", *Nachr. Ges. Wiss. Göttingen, Math.-Phys. Kl.* 1918, 235–257, presented by F. Klein on 26 July 1918 | (a theorem) | from search summaries (EuDML; arXiv 1902.01989; arXiv 2004.09254); one summary gives the pages as 235–247, to settle from the scan | the lesson; the Noether table |
| D10.19 | A pendulum whose pivot is shaken fast enough stands upside down: for a ≪ l, stable when a Ω > √(2 g l) | A. Stephenson, "On a new type of dynamical stability", *Mem. Proc. Manchester Lit. Phil. Soc.* 52 (1908); P. L. Kapitza, "Dynamic stability of a pendulum when its point of suspension vibrates", *Zh. Eksp. Teor. Fiz.* 21, 588–597 (1951); N. N. Bogolyubov's proof (1942) | (a theory) | Kapitza's title, journal and pages; Stephenson's 1908 title (scans at tlakoba.w3.uvm.edu); the condition and Bogolyubov's proof, from search summaries. Stephenson's volume number is from memory | KAPITZA_PENDULUM |
| D10.20 | Saturn's moon Hyperion tumbles chaotically: predicted from its shape and orbit (e ≈ 0.1); lightcurves taken from the ground found its rotation not periodic. A later study's model parameters: ω₀ = 0.89 ± 0.22, e = 0.1042 | J. Wisdom, S. J. Peale and F. Mignard, "The chaotic rotation of Hyperion", *Icarus* 58, 137 (1984); J. J. Klavetter, *Astron. J.* (1989, two papers) | ω₀ ± 0.22 | the prediction and its confirmation, from search summaries (Springer, arXiv 1306.4920); the parameters from a summary of a later paper, its source **to trace**; Klavetter's volumes and pages **to read** | HYPERION_TUMBLES |
| D10.21 | The planets' motion is chaotic with a Lyapunov time of about 5 million years (computed) | J. Laskar, "A numerical experiment on the chaotic behaviour of the Solar System", *Nature* 338, 237–238 (1989) | (a computation) | from search summaries (arXiv astro-ph/0111600 and others) | the lesson: the horizon at the scale of the Solar System |
| D10.22 | A slinky hung from its top and let go: its bottom stays at rest until the collapse front from the top reaches it, about 0.3 s for real slinkies, read from high-speed films | R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", *Am. J. Phys.* 80, 1051 (2012), arXiv 1208.4629; M. G. Calkin, *Am. J. Phys.* 61, 261–264 (1993) | to read | the finding and the 0.3 s, from the abstract; each slinky's mass, stiffness and measured time **to read** | SLINKY_BOTTOM_WAITS |
| D10.23 | Measured periods of a pendulum at large amplitudes | L. P. Fulcher and B. F. Davis, "Theoretical and experimental study of the motion of the simple pendulum", *Am. J. Phys.* 44, 51–55 (1976) | to read | the paper exists; its figures **to read** | PENDULUM_LAGRANGE_AND_JOINT once read |
| D10.24 | A body dropped down a mine shaft lands east of the plumb line | F. Reich, Freiberg (1831); E. H. Hall, *Phys. Rev.* (1903) | to read | **unverified**, from memory: shaft depth, deflection and Hall's figures all untraced | EASTWARD_FALL once traced |
| D10.25 | The double pendulum's and the hanging chain's normal modes | D. Bernoulli, *Comment. Acad. Sci. Imp. Petrop.* 6 (1733, printed 1738) | (a theory) | **unverified**, from memory | the lesson's story, once traced |
| D10.26 | The phase space of a star in a galaxy's potential, regular at low energy and chaotic above about 1/8 | M. Hénon and C. Heiles, *Astron. J.* 69, 73 (1964) | (a computation) | **unverified**, from memory | HENON_HEILES |

No measurement of a double pendulum's normal-mode frequencies with a stated uncertainty was found, and no measured
Panthéon turning rate with an uncertainty. Question Q12 asks the owner how to fill those gaps.

### What each model predicts beside the data

Ω = 2π/86 164.0905 s = 7.292116 × 10⁻⁵ rad/s, the Earth's sidereal rate; φ the latitude.

| What is observed | A model with no turning Earth (Tiers 0 to 9) | Foucault's sine law, Ω sin φ | The Lagrangian in turning coordinates (Tier 10) | Measured |
|---|---|---|---|---|
| The Panthéon, 48.8462° N | the plane stays put | 11.3251 °/h; a full turn in 31.788 h; 271.80° in a solar day | the sine law in the limit of a narrow swing, with Airy's precession (3/8) ω a b/L² added for an oval of half-axes a and b: for a = 3 m, b = 1 mm, 9.59 × 10⁻⁸ rad/s, 0.17% of the turning; for b = 1 cm, 1.7% | about 11.3 °/h (D10.1), no uncertainty |
| A 26.9° S pendulum | stays put | 6.8051 °/h, anticlockwise | as the line above, its range from the run | 6.8 ± 0.3 °/h (D10.4): agrees, 0.02 of the stated uncertainty apart |
| 41.13° S, if D10.5's pendulum hung at that latitude | stays put | 9.8936 °/h | as above | 9.89 within 0.5 and within 0.2 °/h (D10.5), latitude to read |
| Groningen, 53.2189° N | stays put | 12.0468 °/h | as above | within about 1% (D10.3), rates to read |
| The bob's swing, 67 m in the Earth's real pull, turning | | | ω = 0.382559 rad/s, 16.4241 s, with the centrifugal pull's 0.0223 m/s² tilting the plumb line 0.0981° at Paris | about 16 s (D10.1) |

| What is observed | Newton's laws with the inverse square | The Lagrangian with gravitation as r⁻ⁿ (Bertrand's family) | Measured or proposed |
|---|---|---|---|
| The apse of a nearly circular orbit | fixed: 180° from perihelion to aphelion | π/√(3 − n) from perihelion to aphelion; the axis turns 2π/√(3 − n) − 2π each orbit | |
| The Moon's apse, 3°3′ a revolution | fixed | n = 3 − (360/363.05)² = 2.01673 for a nearly circular orbit | Newton's printed 2 4/243 = 2.01646 (D10.14); the gap between the two is read from Newton's text |
| Mercury's perihelion, e = 0.2056, 415.2 orbits a century | fixed | n = 2.00000016: 0.10480″ an orbit at Mercury's eccentricity (the apsidal integral computed to 10⁻¹⁵), 43.51″ a century; 43.05″ from the nearly circular formula | 43″ a century beyond the planets' pulls (Newcomb, as Hall quotes him, D10.15) |
| The Moon's perigee under Hall's exponent, e = 0.0549, 1325.55 anomalistic months a century | | 137.54″ a century more than under the inverse square | ruled out by lunar theory and observation (D10.15, to read) |
| n = 2.1, a "what if" | | 19.474° an orbit nearly circular; 19.685° at e = 0.2056; 20.882° at e = 0.5 | |

| What is observed | Newton's laws, force by force | Tier 10's Lagrangian | Measured |
|---|---|---|---|
| The brachistochrone, a bead from rest to a point 1 m lower and π/2 m along | the straight wire: 0.84034 s | the cycloid of radius 0.5 m: π√(r/g) = 0.70888 s; for a solid ball rolling on its lowest point, each time × √(7/5): 0.83876 s and 0.99431 s | the cycloid fastest (D10.10, D10.11), times to read |
| The tautochrone: released at any height on that cycloid | | reaches the bottom at 0.70888 s from every height: in the arc length s the motion is s̈ = −(g/4r) s, a linear oscillator | together (D10.11), to read |
| A circular pendulum of the same small-swing period, L = 2 m | quarter period 0.70888 s for small swings | 0.71023 s at 10°, 0.73722 s at 45°, 0.83672 s at 90° (the AGM, Tier 8) | Galileo's claim of equal times (D10.13) fails by 18% at 90° |
| Two double pendulums started alike | | λ from the run; the plan's float estimate for two 1 kg bobs on 1 m links at 120° and 120°: 1.29 s⁻¹ over 60 s, the twins 10⁻⁹ rad apart parting to 1 rad of θ₂ at 14.87 s | 7.5 ± 1.5 s⁻¹ for Shinbrot's apparatus (D10.8); the engine's figure for that apparatus waits for its dimensions |
| A slinky let go | the bottom falls at once, under any instantaneous force | N coordinates for N turns: the bottom waits for the front; for an ideal slinky of mass M and stiffness k with no rest length, the collapse takes √(M/(3k)), 0.2582 s for 0.2 kg at 1 N/m (chosen), derived below | about 0.3 s (D10.22) |
| An inverted pendulum, l = 0.2 m, its pivot shaken 2 cm at Ω | falls | Kapitza's averaged threshold √(2 g l)/a = 99.097 rad/s; the exact linear threshold (Floquet, computed here) 99.31 rad/s; about the top at 150 rad/s, 7.9623 rad/s averaged against 8.0117 rad/s exact | stands (D10.19), no figure traced |

### How the figures enter

Four datasets in `simulation/datasets/`, each figure a `measured(label, value, uncertainty, dimension, source)` with
its `Source` (citation, table or page, URL), registered in `simulation/datasets/__init__.py`:

| Module | Holds | Its first figures |
|---|---|---|
| `pendulums.py`, `PENDULUMS` | Foucault pendulums' turning rates with their latitudes; the slinky's collapse times; large-amplitude periods | D10.4 now; D10.5, D10.3, D10.6 and D10.23 once read |
| `chaos.py`, `CHAOS` | measured Lyapunov exponents | D10.8's 7.5 ± 1.5 s⁻¹ (its kind of uncertainty read first) |
| `apsides.py`, `APSIDES` | apsidal motions: the Moon's 3°3′ a revolution, Mercury's excess | D10.14 and D10.15 once read; Mercury's figures shared with the plan beyond Tier 13 (Clemence 1947), entered once |
| `descents.py`, `DESCENTS` | transit times on cycloids and lines | D10.10 and D10.11 once read |

A figure with no stated uncertainty (Foucault's "about 11.3°") is shown in the lesson as a historical statement and set
beside no prediction in σ. The verdicts of `simulation.data.compare` are statistical (A0.40); the engine's own
predictions keep their proven or estimated ranges, labelled.

<!-- The sections below are the draft of 2026-10-06, rewritten section by section in the commits that follow. -->

## The physics, and why each law must be so

**Least action.** Of all the paths from one place at one moment to another place at a later moment, the body takes
the one whose action S = ∫ L dt is stationary: changing the path by a small δq changes S by nothing at first order.
Fermat found the same rule for light (the path of least time), and Tier 11d returns to it. Why L = T − U: write
δS = ∫ (∂L/∂q δq + ∂L/∂q̇ δq̇) dt, integrate the second term by parts, and the path is stationary when
d/dt(∂L/∂q̇) = ∂L/∂q, the Euler–Lagrange equation. For L = ½ m ẋ² − U(x) it reads m ẍ = −U′(x): Newton's second law
with F = −∇U. L = T − U is the choice that reproduces Newton. With L = T + U the same equation reads m ẍ = +U′(x), and
a ball falls up (BALL_FALLS_UP).

**Why the constraint forces vanish.** In coordinates that obey the constraints (a pendulum's angle θ), every path
already keeps them, so the constraint forces, at right angles to every allowed motion (d'Alembert, Tier 8), do no
virtual work, so they drop out of the equations. The rod's tension, which Tier 8 solved for every step, is not in the equations.

**Noether's theorem.** If L does not change when a coordinate q_k is shifted (∂L/∂q_k = 0), then the Euler–Lagrange
equation reads d/dt(∂L/∂q̇_k) = 0: the momentum p_k = ∂L/∂q̇_k is kept. If L does not depend on time, the energy
function h = Σ q̇_k ∂L/∂q̇_k − L is kept. A symmetry of the laws is a conserved quantity; the engine finds the symmetry
and promises the quantity.

**The Hamiltonian and phase space.** With p = ∂L/∂q̇, H(q, p) = p · q̇ − L, and the motion is q̇ = ∂H/∂p,
ṗ = −∂H/∂q: a flow in the space of (q, p). Its divergence is ∂²H/∂q∂p − ∂²H/∂p∂q = 0 wherever H is twice
differentiable: the same equality of mixed partials that made a gradient curl-free at Tier 5 (A5.19). A flow with no
divergence keeps volume: a blob of states keeps its area while it stretches (Liouville). An integrator whose steps are
themselves Hamiltonian flows of a nearby H keeps the area exactly, and its energy oscillates about the true one and
does not drift: that is why Tier 5's symplectic Euler and Verlet kept their orbits, and why forward Euler, whose steps
grow the area by 1 + ω² dt² each, did not.

**Chaos is deterministic.** Two double pendulums started 10⁻⁹ rad apart separate as e^(λt). The laws are deterministic
(A8); the starting state is known to a range; so the future is known for a time of about ln(1/10⁻⁹)/λ = 20.7/λ, the
prediction horizon. The engine's own ranges show it: the declared range of θ₂ grows until it spans a full turn.

**Bertrand's theorem.** Of all central forces F ∝ −r^(−n), only the inverse square (n = 2) and Hooke's (n = −1) close
every bound orbit. For a nearly circular orbit the angle from perihelion to aphelion is π/√(3 − n): 180° for n = 2,
189.74° for n = 2.1 (the orbit's long axis turns by 19.47° each turn), and at n = 3 no circular orbit is stable at all:
a body spirals in or out (Cotes's spirals). The inverse square has a hidden symmetry: the Runge–Lenz vector, pointing
at the perihelion, is kept, and it is what keeps the ellipse from turning.

**What breaks without it.** L = T + U: the world runs uphill. A Lagrangian that depends on time: energy is not kept
(a swing pumped by a child). An integrator that is not symplectic: phase-space area grows, energy drifts.

## The mathematics

- **Generalized coordinates of mixed dimension.** A pendulum on a spring has (r, θ), a length and an angle. Tier 1's
  `Vector` holds one dimension (A1.4), so the coordinates are a `Coordinates` tuple of quantities, each with its own
  dimension, and a `State(q, q̇)`.
- **The Euler–Lagrange equations by nested duals.** Seed each q̇_i, read p_i = ∂L/∂q̇_i; seed again inside for the
  mass matrix M_ij = ∂²L/∂q̇_i∂q̇_j and the mixed C_ij = ∂²L/∂q̇_i∂q_j; seed q_j for ∂L/∂q_j; seed t for ∂²L/∂q̇∂t.
  Then M q̈ = ∂L/∂q − C q̇ − ∂²L/∂q̇∂t. Each derivative is exact within its range (A5.18); no step size is chosen. The
  spec asks for finite differences; the plan uses duals (decision D4), and the guide page shows finite differences'
  error, truncation against cancellation, as a "what if".
- **Kinetic energy from an embedding.** A system can be given by its masses and their places as functions of q,
  x_i(q); then ẋ_i = J_i(q) q̇ by duals, and T = ½ Σ m_i |J_i q̇|². The user writes the geometry; the engine writes T.
- **Linear solves with interval pivots.** M q̈ = rhs by Gaussian elimination in the engine's arithmetic, refusing a
  pivot whose range holds zero (A0.11): the configuration where the coordinates fail.
- **The Legendre transform.** p = ∂L/∂q̇ = M q̇ + b for the quadratic T of mechanics; H = ½ (p − b)ᵀ M⁻¹ (p − b) + U.
- **The step's Jacobian.** One integrator step as a function of (q, p), seeded by duals along each of the 2n
  coordinates: its 2n × 2n Jacobian J. The step is symplectic when Jᵀ Ω J = Ω, Ω the block matrix [[0, I], [−I, 0]];
  the engine computes Jᵀ Ω J − Ω with ranges and checks it agrees with zero. For one degree of freedom this is
  det J = 1.
- **Linearizing about an equilibrium.** M and the Hessian K of U at the equilibrium, by nested duals; the normal modes
  from det(K − ω² M) = 0, closed form for two degrees of freedom: the double pendulum's (2 ± √2) g/L.
- **The tangent map** (for the Lyapunov exponent): the step's Jacobian applied to a separation, renormalized.
- **The pendulum's exact motion** (optional, question 3): θ(t) = 2 arcsin(k sn(K(k) − ω₀ t, k)), with Jacobi's sn by
  the descending Landen transformation (Tier 8's AGM) and arcsin with a proven range.

## Numerical methods and their declared error

| What | Method | Error declared |
|---|---|---|
| Accelerations | nested duals; Gaussian elimination | exact within ranges (A10.2, A10.3) |
| Separable H, constant M (a central force, the Kepler problem, particles in a potential) | Störmer–Verlet, explicit | each step proven symplectic (its Jacobian); the truncation estimated by the half-step shadow, Richardson (A5.6) |
| Non-separable H (the double pendulum in its angles, M depending on q) | the implicit midpoint rule, symplectic and symmetric, second order; each step's equations solved by Newton's method with the duals' Jacobian | the step's solution proven to exist and be unique in a box by the Krawczyk test (interval Newton), or the step refused (A10.8); the truncation estimated by Richardson |
| Baselines | forward Euler; classical RK4 (fourth order; its steps change phase-space area) | as their own truncation estimates; the lesson sets RK4's slow energy drift beside Verlet's bounded oscillation |
| H over a long run | — | read with its range at every step; its drift under a symplectic method is bounded by backward error analysis (H̃ = H + O(dt²)), whose constants the engine does not compute: an estimate, said so |
| Chaos | the tangent map | λ estimated; the horizon read where the declared range of an angle spans 2π |
| A proven enclosure of nonlinear motion | a validated (Taylor-model) integrator | not planned (decision D8) |

## Engine additions

`engine/tier10_analytical/`:

- `coordinates.py`: `Coordinates` (names and dimensions), `State`.
- `lagrangian.py`: `LagrangianSystem(coordinates, potential, kinetic=None, embedding=None, masses=None,
  depends_on_time=False)`; `kinetic_from_embedding`; `accelerations(state, t)`; `momenta(state)`;
  `energy_function(state)`; `places(state)` (the embedding, for drawing).
- `linear.py`: `solve(matrix, right)`, `determinant(matrix)`, interval pivots.
- `hamiltonian.py`: `hamiltonian(system, q, p)`, `velocities(system, q, p)`, `hamilton_equations(system)`.
- `integrators.py`: `stormer_verlet`, `implicit_midpoint` (with `krawczyk(step_equations, box)`), `forward_euler`,
  `rk4`; `step_jacobian(step, q, p)`; `symplectic_defect(jacobian)`; `area_ratio(jacobian)`.
- `noether.py`: `ignorable_coordinates(system, region)` (a slope along q_k exactly zero, radius zero, over a box of
  states); `promised_quantities(system)`.
- `chaos.py`: `separation_growth(system, state, dt, steps)`, `horizon(range_history)`.
- `catalog.py`: named systems with their parameters: pendulum, double pendulum, spring pendulum, bead on a spinning
  hoop, central force with exponent n, bead on a cycloid and on a line, a pendulum with a shaken pivot, a 2D
  oscillator on a turntable, a pumped swing.
- `phase_cloud.py`: `PhaseCloud(system, centre, spread, count)`, many states stepped together, its area read by its
  boundary's polygon. (The word "ensemble" is Tier 12's in the architecture test, so Tier 10 says "cloud".)
- `assumptions.py`.

**Excluded:** symbolic differentiation (the spec forbids a computer-algebra system); nonholonomic constraints (a
rolling coin); rigid bodies in three axes; Hamilton–Jacobi theory; canonical transformations beyond the step's
Jacobian; field Lagrangians (11c's lesson mentions the Maxwell Lagrangian, with no code); RATTLE in Cartesian
coordinates (named in the lesson as what Tier 8's joints approximate).

## Re-openings this tier forces

| Earlier tier | What | Why | Commit |
|---|---|---|---|
| 5 | `calculus.py`: `sin`, `cos` and `exp` of dual numbers at every level of nesting, d sin u = cos u du, as `calculus.sqrt` does | every Lagrangian with an angle has sines and cosines of the coordinates | `tier5: dual numbers carry sines, cosines and exponentials` |
| 2 | A2.10's statement: the scene's frame is inertial; rotating coordinates are a Lagrangian's choice, whose Coriolis and centrifugal terms come from L | FOUCAULT_ON_A_TURNTABLE | `tier2: the frame is inertial; rotating coordinates are a choice of coordinates` |
| 5 (simulation) | `Scene.set_gravitation_exponent(n)` (the thread's INVERSE_CUBE_UNIVERSE), with A5.29: "The gravitation exponent is 2 unless a scene chooses another, which the Laws table flags" | Bertrand's theorem in the sandbox | `tier5: a "what if" exponent for gravitation` |

## Older models kept as limits

- **Tier 8's joint pendulum** is set beside the Lagrangian pendulum: the joint's violation, measured each step, bounds
  how far it strays (PENDULUM_LAGRANGE_AND_JOINT).
- **The small-angle normal modes** of the double pendulum are the linear limit of the full Lagrangian; their error
  is bounded as Hooke's law's is (Tier 9): by the cubic terms of the potential over the visited angles.
- **Tier 5's Kepler closed forms** are the n = 2 case of the central-force system; at n ≠ 2 the Kepler calculator is
  flagged outside its domain (the Runge–Lenz vector turns).

## Assumptions to register

Engine:

- **A10.1** A system is given by generalized coordinates, each with its dimension, and L = T − U.
- **A10.2** The Euler–Lagrange equations are derived by nested dual numbers, each derivative exact within its range.
- **A10.3** The mass matrix must be surely invertible; a pivot whose range holds zero refuses the state.
- **A10.4** Constraints are holonomic and absorbed in the coordinates, fixed or given functions of time.
- **A10.5** H = p · q̇ − L; kept when L does not depend on time.
- **A10.6** A coordinate whose slope in L is exactly zero over the reachable states is ignorable, and its momentum is
  promised kept (Noether).
- **A10.7** A symplectic step keeps phase-space area: each step's Jacobian is checked, Jᵀ Ω J agreeing with Ω.
- **A10.8** An implicit step's solution is proven to exist and be unique in a box by the Krawczyk test, or the step
  is refused.
- **A10.9** Truncation is estimated by Richardson's rule (A5.6); the prediction horizon is read where an angle's
  declared range spans a full turn.
- **A10.10** Equal starting states give equal runs (A0.4); states 10⁻⁹ rad apart separate as the run measures.

Simulation:

- **A10.11** A system lives in a scene by name, drawn by its embedding, stepped on the scene's clock.
- **A10.12** A system's laws come from its Lagrangian's symmetries: each ignorable coordinate's momentum, and the
  energy function where L does not depend on time.
- **A10.13** A cloud of states in phase space is stepped together and its area read.

## The Scene, the sandbox's controls and views

| Scene call | Sandbox control |
|---|---|
| `add_system(name, kind, parameters, start)` from the catalogue, or `add_system(name, coordinates=…, embedding=…, masses=…, potential=…, start=…)` | Systems panel: the catalogue, each parameter typed; the start dragged in the view |
| `set_system_integrator(name, method)` | Systems panel: Störmer–Verlet, implicit midpoint, forward Euler, RK4 |
| `add_twin(name, coordinate, offset)` | Systems panel: "Add a twin 10⁻⁹ apart" |
| `add_phase_cloud(name, system, centre, spread, count)` | Phase view: drag a disc of states |
| `set_coordinates_frame(name, angular_velocity)` (rotating coordinates) | Systems panel: "Seen from a turntable turning at" |
| `set_lagrangian_sign(name, sign)` ("what if" L = T + U, flagged by A10.1) | Systems panel, under What if |
| `set_gravitation_exponent(n)` | Environment panel, gravitation's group, under What if |

Views: the phase plane (q against p) with the cloud and its area; a Poincaré section for the double pendulum; the
Noether table (each coordinate, ignorable or not, its momentum and whether kept); the separation of twins on a log
scale against time, its slope λ; the action of the true path beside wiggled paths (for the guide page); the systems
drawn by their embeddings in the plane view.

A free-form Lagrangian editor is decision D16: the catalogue first, then an editor with a small parser of arithmetic,
sin, cos, sqrt and exp over the named coordinates (no `eval`).

## Presets

### The spec's acceptance scenarios

| Key | Scene | What it shows |
|---|---|---|
| PENDULUM_LAGRANGE_AND_JOINT | a Lagrangian pendulum beside Tier 8's revolute pendulum, 1 m, at 5° and at 90° | at 5° both give 2.00598 s; at 90° the Lagrangian pendulum's period agrees with the AGM's 2.36661 s and its energy holds within its range, while the joint pendulum's violation and energy drift are read beside it |
| DOUBLE_PENDULUM_TWINS | two double pendulums released at 120° and 120°, the second's first angle 10⁻⁹ rad more | they move as one for seconds, then part: the separation's slope on the log graph is λ, and the horizon 20.7/λ is read; each run's own declared range spans a full turn at about the same moment |
| HAMILTONIAN_KEPT | a pendulum at 60° for 10⁵ steps under forward Euler, RK4 and Störmer–Verlet | Euler's H climbs; RK4's drifts slowly; Verlet's oscillates in a band that does not grow; each Verlet step's Jacobian proven symplectic |

### Wacky scenarios

| Key | What it shows, and why it is vivid |
|---|---|
| INVERSE_CUBE_UNIVERSE | a "what if" universe: gravitation as r^(−n). n = 2: the ellipse closes. n = 2.1: its axis turns 19.47° each orbit, a rosette. n = 3: the circular orbit nudged by 1% spirals into the sun or escapes (Cotes's spirals). Bertrand's theorem, and why our solar system's orbits close |
| BRACHISTOCHRONE_RACE | beads down a cycloid and down a straight wire from the same top to a point 1 m lower and 1.571 m along: the cycloid arrives at 0.70888 s, the straight wire at 0.84034 s; the shortest path is the slower one |
| TAUTOCHRONE | three beads released at three heights on the same cycloid arrive at the bottom together, at 0.70888 s (Huygens, 1673) |
| BEAD_ON_A_SPINNING_HOOP | a hoop of radius 0.5 m spun faster and faster: below 4.4318 rad/s the bead rests at the bottom; above, the bottom becomes unstable and the bead climbs to a side; at 6 rad/s it settles at 56.94° and swings about it at 5.028 rad/s. The symmetric state is lost: a pitchfork bifurcation |
| KAPITZA_PENDULUM | a 0.2 m pendulum whose pivot is shaken by 2 cm at 150 rad/s stands on its head and swings about the top at 7.96 rad/s; below 99.1 rad/s it falls (Kapitza, 1951) |
| LIOUVILLE_BLOB | 2000 pendulum states in a disc of phase space: under Störmer–Verlet the blob shears into a thin spiral filament, its area unchanged; under forward Euler at ω dt = 0.1 each step grows the area by 1.01, 20 959 times in 1000 steps |
| BALL_FALLS_UP | a "what if": L = T + U. The ball released at rest rises with acceleration g; the lesson's derivation of why L is T − U |
| FOUCAULT_ON_A_TURNTABLE | a mass on a spring swinging along a line, seen from a turntable turning at 0.1 rad/s: its line of swing turns backwards at 0.1 rad/s. The Coriolis force appears in the equations from L in turning coordinates, with no force typed |
| SWING_PUMPED | a pendulum whose length shortens by 5% at the bottom of each swing and lengthens at each end: its swing grows. L depends on time, and the energy function's row says it is not promised (Noether) |
| RUNGE_LENZ_ARROW | the Kepler ellipse with its Runge–Lenz vector drawn: fixed at n = 2, turning at n = 2.1; the hidden symmetry made visible |
| MERRY_GO_ROUND_IN_ITS_OWN_FRAME | Tier 8's merry-go-round pendulum as a two-coordinate Lagrangian in turning coordinates: the centrifugal term is its "gravity", ω² R, and its period 3.1416 s comes out of L |

## The lesson

- **The story.** Tier 9's double pendulum leaks energy at its joints. Is there a way to get the motion without ever
  computing the rod's pull?
- **Why it must be so.** Least action and why L = T − U; why the constraints vanish; Noether's symmetry and quantity;
  phase-space flow without divergence, from the same equality of mixed partials as Tier 5's curl-free gradient; why
  symplectic steps keep orbits.
- **What if.** L = T + U; gravitation as r^(−2.1) and r^(−3); an integrator that grows phase-space area.
- **The numbers.** 2.36661 s at 90°; 19.47° of turning per orbit at n = 2.1; 0.70888 s against 0.84034 s; 4.4318
  rad/s and 56.94°; the horizon 20.7/λ.
- **Guide page.** `docs/guide/pages/tier10_least_action.html`, "The action, its stationary path, and Noether's
  quantities": the action of a thrown ball's true path beside wiggled paths; the Euler–Lagrange equation derived by
  dual numbers on a worked pendulum; finite differences' error against the step size (the "V"); a step's Jacobian
  and its determinant under three integrators.
- **Literature.** L. Susskind, *Classical Mechanics: The Theoretical Minimum*, Stanford 2011: Lecture 3 (the
  Lagrangian, least action, the Euler–Lagrange equations), 4 (symmetry and conservation laws), 5 and 6 (the
  Hamiltonian, Hamilton's equations), 7 (Liouville's theorem), 8 (Poisson brackets, angular momentum). MIT 8.223
  (IAP 2017) and 8.09 (Fall 2014) lecture notes. L. D. Landau and E. M. Lifshitz, *Mechanics*, §2 (least action),
  §§6 to 9 (conservation laws), §15 (Kepler), §30 (motion in a rapidly oscillating field). R. P. Feynman, *Lectures*,
  Vol. II, ch. 19 (the principle of least action). E. Noether, "Invariante Variationsprobleme", Nachr. Ges. Wiss.
  Göttingen (1918). J. Bertrand, C. R. Acad. Sci. 77, 849 (1873). P. L. Kapitza, Zh. Eksp. Teor. Fiz. 21, 588
  (1951). J. Bernoulli, Acta Eruditorum (1696): the brachistochrone. C. Huygens, *Horologium Oscillatorium* (1673): the
  tautochrone. E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, ch. VI (symplectic methods,
  the implicit midpoint rule) and IX (backward error analysis). R. Krawczyk, Computing 4, 187 (1969); R. E. Moore,
  R. B. Kearfott and M. J. Cloud, *Introduction to Interval Analysis* (SIAM, 2009), ch. 8.

## Commits, in order

1. The trigger exists (Tier 9's last commit).
2. `tier5: dual numbers carry sines, cosines and exponentials` (re-opening).
3. `tier10: a system in generalized coordinates, its accelerations from L by nested duals` — the trigger's double
   pendulum, rebuilt as a Lagrangian system, keeps its energy and its joints (it has none); the slow mode agrees.
4. `tier10: linear solves with interval pivots`.
5. `tier10: kinetic energy from an embedding`.
6. `tier10: Störmer–Verlet, each step proven symplectic`.
7. `tier10: the implicit midpoint rule, its step proven by the Krawczyk test`.
8. `tier10: the Hamiltonian, by the Legendre transform`.
9. `tier10: Noether's ignorable coordinates, found and promised`.
10. `tier10: separation, the Lyapunov estimate and the horizon`.
11. `tier10: a cloud of states and its area`.
12. `tier10: the catalogue of systems`.
13. `tier10: the engine's assumptions A10.1 to A10.10`.
14. `tier2: the frame is inertial; rotating coordinates are a choice of coordinates` and `tier5: a "what if"
    exponent for gravitation` (re-openings).
15. `tier10: systems, twins and clouds in the Scene`, A10.11 to A10.13.
16. `tier10: the sandbox's Systems panel, the phase view, the Noether table and the twins' graph`.
17. `tier10: the spec's presets`; the wacky presets, two or three a commit.
18. `tier10: the notes`, `tier10: the walkthrough`, `tier10: a guide to least action`.
19. (decision D16) `tier10: a Lagrangian typed in the sandbox`.
20. `tier10: two charged pith balls hang straight down` — 11a's trigger, a strict xfail.

## Risks, and questions for the owner

- **Duals in place of finite differences** departs from the spec's text (decision D4). Question 1.
- **The Krawczyk test** may fail at large steps or near singular configurations; the step is then refused, and the
  scene must say why. Question 2: refuse, or halve the step and declare it?
- **Jacobi's sn as the pendulum's calculator** (proven θ(t) at any amplitude) costs a module of special functions.
  Question 3: build it, or validate the large-angle pendulum by its period and energy alone?
- **Speed.** The double pendulum's step evaluates L with nested duals of two levels on four seeds: a few hundred
  Quantity operations, about a millisecond. A cloud of 2000 states for 1000 steps takes minutes. Question 4: the
  cloud's size.

## The trigger to leave

`tests/test_tier10_charged_pith_balls.py`, the spec's trigger, in two tests:

- `test_two_charged_pith_balls_on_threads_hang_apart`: two 1 g balls on 0.5 m threads from one point, each given
  50 nC. Coulomb's law would push them apart until tan θ = F/(m g): each thread at 7.55° from the vertical, the balls
  0.1314 m apart, pushed by 1.30 mN. Tier 10 has no charge: `scene.set_charge(ball, …)` raises `AttributeError`.
- `test_two_particles_leaving_one_place_in_opposite_directions_curve_to_opposite_sides`: in a uniform magnetic field
  a particle's path curves one way and its reverse the other. Any Lagrangian of Tier 10, L = T − U(q), gives both
  particles the same force −∇U at the shared place, so both curve to the same side. A force that depends on the
  velocity and does no work has no U(q): the test fails for every Tier 10 system.
