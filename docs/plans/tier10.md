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

#### The test

`tests/test_tier9_double_pendulum.py::test_a_double_pendulum_built_from_joints_keeps_its_energy_and_its_slow_mode`
is Tier 9's last commit (`docs/plans/tier9.md`, The trigger to leave), a strict expected failure. Two 1 kg disc bobs
hang on distance joints of 1 m, the pivot to the first and the first to the second, in the Earth's pull, released in
the slow normal mode, θ₁ = 2°, θ₂ = √2 × 2°. The test asks for the energy kept within 10⁻⁹ of its start over 20 s,
each joint's length within 10⁻⁹ m, and the first bob's angular frequency, read from its crossings of the vertical,
agreeing with the slow mode's √((2 − √2) g/L) = 2.39845 rad/s. Tier 8's joints keep each length on the velocities and
move the bodies back by projection, declaring the distance moved and the energy changed (Tier 8's A8.7); the
measured drift and energy change are logged in Tier 9's notes when the test is written. This plan quotes no number for
them until that run exists.

#### What the exact motion does

The two-link Lagrangian (below), stepped by classical RK4 in floats at 0.2 ms for 20 s,
gives the slow mode's frequency from 15 crossings as 2.39820 rad/s: below the linear 2.39845 rad/s by 1.04 × 10⁻⁴ of
itself, the amplitude's own correction at 2°. A frequency read from any exact solution misses the linear value by that
much, so the test's "agreeing" holds only when the linear mode's range carries its amplitude correction (question Q3).
The energy above the resting state is 0.023928 J. Stepped at 1 ms for 20 s, RK4 keeps it within 7 × 10⁻¹⁵ J and the
implicit midpoint rule within 5.2 × 10⁻¹² J: each meets the test's 10⁻⁹, read as a fraction of that energy, with room.

#### The spec's Tier 8 trigger, folded in (overview, decision D3)

"A pendulum built from a RevoluteJoint swings, but
the engine has no language yet for describing why a pendulum's period is what it is." Tier 8 already gives the single
pendulum's period from energy and an integral, 4√(L/g) K(sin(θ₀/2)) by Gauss's arithmetic-geometric mean (Tier 8's
A8.11). What stays without a derivation is every system of more than one link: the double pendulum's equations, its
normal modes, its chaos. That is Tier 10's subject.

#### Why force by force does not scale

The double pendulum by Newton's laws needs both rods' tensions as unknowns,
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
| D10.3 | A short Foucault pendulum, about 1.5 m, its turning measured to about 1% | H. Kamerlingh Onnes, *Nieuwe bewijzen voor de aswenteling der aarde*, doctoral thesis, Groningen (1879), suggested by Kirchhoff | "about 1%" | the thesis, its title and the accuracy, from search summaries (Wikipedia, the Nobel Foundation's biography, the KNAW biography); the measured rates unread | the lesson's story; FOUCAULT_BY_LATITUDE once read |
| D10.4 | A driven 26.9° S pendulum turns at 6.8 ± 0.3 ° an hour, against 6.810° an hour expected | "A short driven Foucault pendulum at 26.9° S latitude", *Revista Brasileira de Ensino de Física* (2023), SciELO | ± 0.3 °/h, its kind (σ or a range) to read | the figures and the title, from search summaries of the SciELO page and DOAJ; the authors to read | FOUCAULT_BY_LATITUDE |
| D10.5 | 9.89° an hour measured, within 0.5 and within 0.2 ° an hour in two settings | "A Foucault's pendulum design", *Rev. Sci. Instrum.* (2010), PubMed 21133496 | ± 0.5 and ± 0.2 °/h, their kind to read | the figures and the title, from a search summary; the authors, the latitude and the settings to read | FOUCAULT_BY_LATITUDE once read |
| D10.6 | A 480.3 cm pendulum's turning, and Foucault's 67 m Panthéon parameters, modelled as Airy's precession, the Coriolis turning and the support's anisotropy together; Airy's precession can cancel the Earth's and stop the turning | N. N. Salva and H. R. Salva, "Interplay between Airy and Coriolis precessions in a real Foucault pendulum", *Am. J. Phys.* 93(4) (2025), arXiv 2502.12230 | to read | the authors, the journal, the 480.3 cm and the finding, from search summaries (AIP Scilight, EBSCO, AAPT's April 2025 contents); the measured rates to read | AIRYS_OVAL; FOUCAULT_PANTHEON's explainer |
| D10.7 | An oval swing's apses advance: the time from one apse to the next is half a revolution's divided by 1 − (3/8) sin² α | G. B. Airy, "On the vibration of a free pendulum in an oval differing little from a straight line", read 9 May 1851, *Mem. R. Astron. Soc.* 20 (1851) | (a theory) | the title, the date and the result, from search summaries of an annotated copy (members.loria.fr/DRoegel) and of D10.6; the volume's pages to read | AIRYS_OVAL |
| D10.8 | Two double pendulums released alike part as e^(λt): measured λ = 7.5 ± 1.5 s⁻¹ for typical starting states; the authors' simulation of an idealized model, 7.9 ± 0.4 s⁻¹ | T. Shinbrot, C. Grebogi, J. Wisdom and J. A. Yorke, "Chaos in a double pendulum", *Am. J. Phys.* 60, 491–499 (1992) | ± 1.5 s⁻¹ and ± 0.4 s⁻¹, their kind to read | both figures, from the abstract as search summaries quote it; the apparatus (two physical pendulums: arm lengths, masses, moments of inertia), the starting states and the measuring method to read; a description of aluminium arms about 10.75 inches long found on a demonstration page is unverified as theirs | SHINBROTS_PENDULUM; DOUBLE_PENDULUM_TWINS's explainer |
| D10.9 | The challenge: the curve of quickest descent between two points; five solutions (the two Bernoullis, Newton, Leibniz, L'Hôpital), printed in *Acta Eruditorum*, May 1697 (Leibniz p. 205, Johann pp. 206–211, Jakob pp. 211–214) | Johann Bernoulli, "Problema novum ad cujus solutionem Mathematici invitantur", *Acta Eruditorum*, June 1696 | (history) | from search summaries (MacTutor, Wikipedia) | BRACHISTOCHRONE_RACE; the lesson's story |
| D10.10 | Transit times of a toy car over several paths between two points, timed to 0.001 s by an electromagnetic release and a purpose-built clock; standard deviations of about 0.001 s; the paths differing by 0.05 to 0.5 s; the cycloid fastest | F. M. Phelps III, F. M. Phelps IV, B. Zorn and J. Gormley, "An experimental study of the brachistochrone", *Eur. J. Phys.* 3, 1–4 (1982), doi 10.1088/0143-0807/3/1/001 | about 0.001 s | the method, the resolution and the spread, from the abstract; the times for each path and the track's geometry to read | BRACHISTOCHRONE_RACE once read |
| D10.11 | A billiard ball rolling in grooved cycloidal and straight tracks; the cycloid fastest; released from several points, it reaches the bottom at one time | "Cycloid experiment for freshmen physics labs", *Turkish J. Phys.* 42 (2018), arXiv 1702.06597 | to read | the experiment, from the abstract; the authors and the times to read | TAUTOCHRONE once read |
| D10.12 | The cycloid is the tautochrone: found by Huygens in 1659, proved in *Horologium Oscillatorium* (Paris, 1673); cycloidal cheeks to make a clock's pendulum keep time at any swing; clocks tried at sea in 1662 and 1686 | C. Huygens, *Horologium Oscillatorium sive de motu pendulorum* (1673) | (history) | from search summaries (Museo Galileo, Wikipedia, MacTutor) | TAUTOCHRONE; GALILEO_AND_HUYGENS |
| D10.13 | A pendulum's swing takes the same time whatever its width | G. Galileo, *Discorsi e dimostrazioni matematiche intorno a due nuove scienze* (Leiden, 1638), First Day | (a claim) | the claim, in general terms, from search summaries (Museo Galileo); his words and the widths he named unverified | GALILEO_AND_HUYGENS |
| D10.14 | An apse that advances 3°3′ in a revolution goes with a force inversely as the 2 4/243 power of the distance (Book I, Prop. 45, Cor. 2); the Sun's pull, computed, gives about half the Moon's apsidal motion (1°31′28″) | I. Newton, *Philosophiae Naturalis Principia Mathematica* (London, 1687) | none | the proposition, the 3°3′, the 2 4/243 and the half, from search summaries (Wikipedia, "Newton's theorem of revolving orbits"; arXiv 2310.05584's abstract); Newton's text and its page in the Cohen–Whitman translation to read | NEWTONS_MOON |
| D10.15 | Gravitation as the 2.00000016 power of the distance would move Mercury's perihelion as observed; the excess Newcomb found, 43″ a century, as Hall quotes it | A. Hall, "A suggestion in the theory of Mercury", *Astron. J.* 14, 49–51 (1894), dated Boston, 2 June 1894; S. Newcomb (1895) used 2.0000001612 for the four inner planets | none | the paper, its date, the exponent and Newcomb's 43″, from search summaries (the ADS scan's record; a Cambridge IAU paper); Le Verrier's figure as Hall quotes it (one summary says 88.7″) to read; the lunar test that ruled the exponent out, early in the twentieth century, from a summary, its author and figures to read | HALLS_EXPONENT |
| D10.16 | Of all central forces, only the inverse square and Hooke's law close every bounded orbit | J. Bertrand, "Théorème relatif au mouvement d'un point attiré vers un centre fixe", *C. R. Acad. Sci.* 77, 849–853 (1873), session of 20 October 1873 | (a theorem) | from search summaries (Wikipedia; arXiv 0704.2396, an English translation) | INVERSE_CUBE_UNIVERSE |
| D10.17 | The vector kept by the Kepler problem, pointing at the perihelion: known to Hermann and Johann Bernoulli (1710), Laplace (1799), Hamilton; Runge (1919); Lenz, *Z. Phys.* 24, 197–207 (1924); used by Pauli for hydrogen, *Z. Phys.* 36, 336–363 (1926) | H. Goldstein, "Prehistory of the 'Runge–Lenz' vector", *Am. J. Phys.* 43, 737–738 (1975); "More on the prehistory of the Laplace or Runge–Lenz vector", 44, 1123 (1976) | (history) | from search summaries | ECCENTRICITY_ARROW; the lesson |
| D10.18 | Each continuous symmetry of an action gives a conserved quantity (the first theorem); symmetries that depend on arbitrary functions give identities (the second) | E. Noether, "Invariante Variationsprobleme", *Nachr. Ges. Wiss. Göttingen, Math.-Phys. Kl.* 1918, 235–257, presented by F. Klein on 26 July 1918 | (a theorem) | from search summaries (EuDML; arXiv 1902.01989; arXiv 2004.09254); one summary gives the pages as 235–247, to settle from the scan | the lesson; the Noether table |
| D10.19 | A pendulum whose pivot is shaken fast enough stands upside down: for a ≪ l, stable when a Ω > √(2 g l) | A. Stephenson, "On a new type of dynamical stability", *Mem. Proc. Manchester Lit. Phil. Soc.* 52 (1908); P. L. Kapitza, "Dynamic stability of a pendulum when its point of suspension vibrates", *Zh. Eksp. Teor. Fiz.* 21, 588–597 (1951); N. N. Bogolyubov's proof (1942) | (a theory) | Kapitza's title, journal and pages; Stephenson's 1908 title (scans at tlakoba.w3.uvm.edu); the condition and Bogolyubov's proof, from search summaries. Stephenson's volume number is from memory | KAPITZA_PENDULUM |
| D10.20 | Saturn's moon Hyperion tumbles chaotically: predicted from its shape and orbit (e ≈ 0.1); lightcurves taken from the ground found its rotation not periodic. A later study's model parameters: ω₀ = 0.89 ± 0.22, e = 0.1042 | J. Wisdom, S. J. Peale and F. Mignard, "The chaotic rotation of Hyperion", *Icarus* 58, 137 (1984); J. J. Klavetter, *Astron. J.* (1989, two papers) | ω₀ ± 0.22 | the prediction and its confirmation, from search summaries (Springer, arXiv 1306.4920); the parameters from a summary of a later paper, its source to trace; Klavetter's volumes and pages to read | HYPERION_TUMBLES |
| D10.21 | The planets' motion is chaotic with a Lyapunov time of about 5 million years (computed) | J. Laskar, "A numerical experiment on the chaotic behaviour of the Solar System", *Nature* 338, 237–238 (1989) | (a computation) | from search summaries (arXiv astro-ph/0111600 and others) | the lesson: the horizon at the scale of the Solar System |
| D10.22 | A slinky hung from its top and let go: its bottom stays at rest until the collapse front from the top reaches it, about 0.3 s for real slinkies, read from high-speed films | R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", *Am. J. Phys.* 80, 1051 (2012), arXiv 1208.4629; M. G. Calkin, *Am. J. Phys.* 61, 261–264 (1993) | to read | the finding and the 0.3 s, from the abstract; each slinky's mass, stiffness and measured time to read | SLINKY_BOTTOM_WAITS |
| D10.23 | Measured periods of a pendulum at large amplitudes | L. P. Fulcher and B. F. Davis, "Theoretical and experimental study of the motion of the simple pendulum", *Am. J. Phys.* 44, 51–55 (1976) | to read | the paper exists; its figures to read | PENDULUM_LAGRANGE_AND_JOINT once read |
| D10.24 | A body dropped down a mine shaft lands east of the plumb line | F. Reich, Freiberg (1831); E. H. Hall, *Phys. Rev.* (1903) | to read | unverified, from memory: shaft depth, deflection and Hall's figures all untraced | EASTWARD_FALL once traced |
| D10.25 | The double pendulum's and the hanging chain's normal modes | D. Bernoulli, *Comment. Acad. Sci. Imp. Petrop.* 6 (1733, printed 1738) | (a theory) | unverified, from memory | the lesson's story, once traced |
| D10.26 | The phase space of a star in a galaxy's potential, regular at low energy and chaotic above about 1/8 | M. Hénon and C. Heiles, *Astron. J.* 69, 73 (1964) | (a computation) | unverified, from memory | HENON_HEILES |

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

## The physics, and why each law must be so

### The action, and the path a body takes

For a path q(t) between a place at t₀ and a place at t₁, the action is
S[q] = ∫ L(q, q̇, t) dt from t₀ to t₁. Hamilton's principle: the true path makes S stationary, so that changing the
path by any small δq(t) that vanishes at both ends changes S by nothing at first order. Write the change,
δS = ∫ (∂L/∂q δq + ∂L/∂q̇ δq̇) dt; integrate the second term by parts; the boundary term [∂L/∂q̇ δq] vanishes because δq
does at the ends; and δS = ∫ (∂L/∂q − d/dt ∂L/∂q̇) δq dt. This is zero for every δq only when the bracket is zero at
every moment: the Euler–Lagrange equation, d/dt(∂L/∂q̇_i) = ∂L/∂q_i, one for each coordinate.

### Stationary, and least only for short paths

For a body of mass m thrown straight up for τ = 1 s, wiggle its true
path by ε sin(π t/τ). The term linear in ε integrates to zero, and S(ε) = S₀ + m π² ε²/(4τ): a 1 kg ball wiggled by
10 cm costs 0.024674 J s, whatever g is. The true path is a minimum. For an oscillator, L = ½ m ẋ² − ½ k x², the same
wiggle gives S(ε) − S₀ = (m τ ε²/4)(π²/τ² − ω²): positive while τ < π/ω, negative beyond. A path longer than half a
period is a saddle of the action: for a 1 m pendulum's small swings, ω = 3.13372 rad/s, past 1.00251 s (C. G. Gray and
E. F. Taylor, "When action is not least", *Am. J. Phys.* 75, 434 (2007), listed among MIT 8.223's resources). The
lesson says "the principle of stationary action" and shows the saddle (WIGGLED_PATHS).

### Why L = T − U

For one body, L = ½ m |ẋ|² − U(x) gives ∂L/∂ẋ = m ẋ and ∂L/∂x = −∇U, and the Euler–Lagrange
equation reads m ẍ = −∇U: Newton's second law for a force with a potential (Tier 5's F = −∇U). The derivation fixes the
sign between T and U. With L = T + U the same steps give m ẍ = +∇U, and a ball released at rest rises at g
(BALL_FALLS_UP). Why the kinetic term is ½ m v² (L. D. Landau and E. M. Lifshitz, *Mechanics*, §§3–4): space is the
same everywhere and in every direction, so a free body's L depends on v² alone; Galileo's ship (Tier 2) asks that a
boost by a velocity V change L by a total time derivative, which leaves the equations unchanged, and of all functions
of v² only a multiple of v² does that. Two Lagrangians that differ by a constant factor or by a total derivative dF/dt
give the same motion: the freedom Noether's theorem uses below.

### Why the constraint forces drop out

In coordinates that obey the constraints (a pendulum's angle θ), every varied
path keeps them. An ideal constraint's force is at right angles to every motion the constraint allows (d'Alembert,
Tier 8's A8.5), so it does no virtual work, and it is absent from δS. The rod's tension, which Tier 8 solves every step,
is recovered after the motion when wanted: T = m(ℓ θ̇² + g cos θ) for the pendulum, Lagrange's multiplier, read beside
Tier 8's joint force (A8.10).

### Euler–Lagrange in any coordinates

S is a number attached to a path, whatever coordinates describe it, so the
Euler–Lagrange equations keep their form under any change q → Q(q, t). The engine lets the user choose coordinates for
that reason, and turning coordinates bring their own terms with no force typed.

### Turning coordinates, and Foucault's sine law

Let x = R(Ω t) y, where x is a place in the scene's inertial frame
(A2.10) and y the same place in a frame turning at Ω. Then ẋ = R(ẏ + Ω × y) and
T = ½ m |ẏ|² + m ẏ · (Ω × y) + ½ m |Ω × y|². The Euler–Lagrange equations give
m ÿ = −∇U − 2 m Ω × ẏ − m Ω × (Ω × y): the Coriolis and centrifugal forces, out of the kinetic energy. The middle term
of T is linear in the velocity, of the same form as a charge's q ẏ · A in a magnetic field with A = (m/q) Ω × y
(Larmor's theorem): the Coriolis force turns a path as a magnetic field turns a charge's, and does no work. On the
ground at latitude φ, the vertical part of the Earth's Ω is Ω sin φ. For a narrow swing in the horizontal plane, with
z = x + i y, the equation is z̈ + 2 i Ω sin φ ż + ω² z = 0, whose solutions are e^(−i Ω sin φ t) times a swing at
ω′ = √(ω² + Ω² sin² φ): the plane turns at Ω sin φ, clockwise in the north. Seen from the inertial frame the plane is
carried round the latitude's circle without twisting and comes back turned by the solid angle the local vertical
sweeps in a sidereal day, 2π(1 − sin φ); the ground has turned by 2π, so the ground sees the plane turn by 2π sin φ:
271.06° in Paris, 271.80° in a solar day. The engine's planet does not turn
(A5.27); Tier 10 makes its turning a choice of the scene (re-opening, below), and the Panthéon's 11.3251° an hour comes
out of L with no Coriolis force typed (FOUCAULT_PANTHEON).

### Airy's oval

A spherical pendulum whose bob traces a narrow oval of half-axes a and b has apses that advance at
(3/8) ω a b/L², in the sense the bob goes round, with no Earth turning at all (D10.7). It is the pendulum's form of
Bertrand's question below: in a potential that is not exactly that of a linear oscillator, an orbit does not close.
For the Panthéon (ω = 0.382559 rad/s) with a = 3 m, b = 1 mm adds 9.59 × 10⁻⁸ rad/s to the Earth's 5.49057 × 10⁻⁵ rad/s,
0.17%; b = 1 cm adds 1.7%. Released from rest, a Foucault pendulum starts with b = 0;
the Earth's turning then opens an oval of b ≈ Ω sin φ a/ω = 0.43 mm on a 3 m swing (AIRYS_OVAL).

### Noether's theorem (1918, D10.18)

If a continuous family of changes q → q + ε δq leaves L unchanged up to a total
derivative, δL = ε dF/dt, then Q = Σ (∂L/∂q̇_i) δq_i − F is constant along every true path. The proof is three lines:
dQ/dt = Σ [d/dt(∂L/∂q̇_i) δq_i + ∂L/∂q̇_i δq̇_i] − dF/dt; by the Euler–Lagrange equation the first term is ∂L/∂q_i δq_i;
so dQ/dt = δL/ε − dF/dt = 0. Each conservation law of the earlier tiers is one symmetry:

| Symmetry of L | The quantity kept | Where the engine first showed it | Broken in a preset by |
|---|---|---|---|
| Shift in time (no t in L) | the energy function h = Σ q̇_i ∂L/∂q̇_i − L | Tier 3 | SWING_PUMPED (ℓ depends on t) |
| Shift of every body along an axis | the momentum along it | Tier 4 | the planet's pull; a pivot (Tier 8) |
| Turning every place about a point | the angular momentum about it | Tier 5 | taxicab space (Tier 5); a pendulum's pivot off the centre |
| A boost by V (δL = d/dt(M V · x_cm)) | M x_cm − P t: the centre of mass moves steadily | Tier 2's ship | drag (Tier 9) |
| A shift along g in a uniform field (δL = M g · a, a total derivative of M g · a t) | P − M g t | Tier 5 (the overview's UNIFORM_FIELD_KEEPS_P_MINUS_MGT) | the planet's pull, which is not uniform |
| The shift of one coordinate that L does not contain | its momentum p_k | Tier 10: the bead's azimuth, Kepler's φ | a coordinate L contains |
| A change mixing places and velocities (the Kepler problem's hidden symmetry) | the eccentricity vector, pointing at the perihelion | Tier 10 | any exponent n ≠ 2 (INVERSE_CUBE_UNIVERSE, HALLS_EXPONENT) |

A system with n coordinates and n independent quantities kept, each pair with zero Poisson bracket, moves regularly on
tori (Liouville and Arnold). The Kepler problem has more than it needs: its orbits close. The double pendulum has one,
its energy, for two coordinates: nothing forbids chaos, and chaos comes. Noether's second theorem, about symmetries
that depend on arbitrary functions of time and place, makes charge conservation an identity of Maxwell's equations,
11c's thread.

### The energy function, and the spec's "H = T + U"

The spec writes "the Hamiltonian H = T + U". Euler's theorem on
homogeneous functions gives Σ q̇_i ∂T/∂q̇_i = 2T when T is a quadratic form in the q̇, and then h = 2T − (T − U) = T + U.
That holds when the places do not depend on t through the coordinates. In turning coordinates T = T₂ + T₁ + T₀, its
parts of degree two, one and zero in the q̇, and h = T₂ − T₀ + U: Jacobi's integral. It is kept because L has no t;
T + U in the turning frame is not kept. For the bead on a hoop spun at a steady rate, h = ½ m R² θ̇² − ½ m R² Ω² sin² θ −
m g R cos θ is kept while the bead's energy rises and falls with the motor's work. The plan corrects the term: H is
the Legendre transform of L, equal to T + U for coordinates fixed in an inertial frame.

### The Hamiltonian and phase space

With p_i = ∂L/∂q̇_i, define H(q, p, t) = Σ p_i q̇_i − L. Its differential, with
the Euler–Lagrange equation ṗ_i = ∂L/∂q_i, is dH = Σ (q̇_i dp_i − ṗ_i dq_i) − ∂L/∂t dt, so q̇_i = ∂H/∂p_i and
ṗ_i = −∂H/∂q_i: a first-order flow in the 2n-dimensional space of states (q, p). Each state has one path through it
(A0.4, spec A8).

### Liouville: the flow keeps volume

The flow's divergence is Σ (∂q̇_i/∂q_i + ∂ṗ_i/∂p_i) =
Σ (∂²H/∂q_i∂p_i − ∂²H/∂p_i∂q_i) = 0 wherever H is twice continuously differentiable: the equality of mixed partials
that made a gradient curl-free at Tier 5 (A5.19). A flow with no divergence keeps volume: d/dt det Φ = (div) det Φ = 0
for its Jacobian Φ. More is kept. With Ω = [[0, I], [−I, 0]], the Jacobian obeys Φ̇ = Ω ∇²H Φ, and
d/dt(Φᵀ Ω Φ) = Φᵀ (∇²H Ωᵀ Ω + Ω Ω ∇²H) Φ = Φᵀ (∇²H − ∇²H) Φ = 0, since Ωᵀ Ω = I and Ω Ω = −I: the flow is symplectic,
Φᵀ Ω Φ = Ω, which keeps the sum of the areas projected on each (q_i, p_i) plane. The whole reason is that the Hessian
∇²H is symmetric. In one degree of freedom symplectic means area-keeping; in more it says more than volume. A blob of
pendulum states shears into a filament and keeps its area (LIOUVILLE_BLOB). Phase-space area has the dimension of
action, J s.

### Why a symplectic integrator keeps H near its value

A step that is itself a symplectic map is, by backward error
analysis, the exact flow over one step of a modified Hamiltonian H̃ = H + h^p H_p + …, an asymptotic series that,
truncated well, holds for times exponentially long in 1/h (E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical
Integration*, 2nd ed. (2006), ch. IX). The run keeps H̃ nearly, so H oscillates within O(h^p) of its start and does not
drift. A method that is not symplectic has no such H̃, and its error in H accumulates in proportion to the time.
Forward Euler grows the oscillator's phase-space area by exactly 1 + ω² h² each step, and its energy with it. For the
oscillator the modified energy of Störmer–Verlet is known in closed form, H̃ = p²/(2m) + ½ k (1 − (ω h/2)²) q², kept
exactly, so H stays within (ω h)²/(4 − (ω h)²) of H̃: a proven bound. A 1 m pendulum released at 60° (H₀ = −4.91011 J
per kg, the energy zero at the pivot), stepped by each method, as this plan's float runs give:

| Step | Forward Euler | Classical RK4 | Störmer–Verlet |
|---|---|---|---|
| 1 ms, 10⁵ steps (100 s) | H up by 110% at 100 s; over the top at 253 s | down by 9.6 × 10⁻¹³ of H₀ | within 2.25 × 10⁻⁶ of H₀, the band not growing |
| 0.05 s (ω h = 0.157), 10⁵ steps (5000 s) | over the top at 4.6 s (92 steps) | down by 1.43 × 10⁻⁴ at 50 s, 1.44 × 10⁻³ at 500 s, 1.43 × 10⁻² at 5000 s: in proportion to the time | within 5.63 × 10⁻³, the band not growing |

At 1 ms RK4 holds H closer than Verlet for 100 s; Verlet's band stays put while RK4's error grows, and at 0.05 s RK4's
loss passes Verlet's band after about 2000 s. The lesson states the structural claim exactly: symplectic methods win
over long times, at any step small enough to be stable.

### Poincaré's section

A system of two coordinates at a fixed energy moves on a three-dimensional surface in its
four-dimensional phase space. Recording (θ₂, p₂) each time θ₁ crosses zero upward reduces the motion to a map of a
plane to itself, which keeps area. Regular motion draws closed curves, the sections of tori that survive a small
perturbation (the theorem of Kolmogorov, Arnold and Moser); chaotic motion fills a region with scattered points. The
double pendulum's section is drawn at the energies of releases from 10°, 60°, 90° and 120°, the curves giving way to a
scattered sea as the energy rises (DOUBLE_PENDULUM_SECTION; Hénon and Heiles's galaxy, D10.26).

### Chaos is deterministic

The laws give one future for each exact start (spec A8, A0.4). A start known to a range
δ₀ has a future known to δ₀ e^(λt), λ the largest Lyapunov exponent, until the range spans the whole motion: the
prediction horizon, ln(Δ/δ₀)/λ, with Δ the size of the motion. Two pendulums 10⁻⁹ rad apart: ln(10⁹) = 20.723, so
the horizon is 20.723/λ; for Shinbrot's apparatus, λ = 7.5 s⁻¹ (D10.8), 2.76 s. For the planets, λ = 1/(5 million
years) (D10.21, computed): an error of a few metres today grows to the size of the orbits in a hundred million years.
The engine's own declared range of θ₂ grows at the same λ and shows the horizon in each run.

### Bertrand's theorem and the eccentricity vector

In a central field F = −k/rⁿ, a nearly circular orbit of radius
r₀ oscillates in r at ω_r and turns at ω_φ, with ω_r/ω_φ = √(3 − n) (from the effective potential U + ℓ²/(2 m r²),
its curvature at r₀). The angle from perihelion to aphelion is π/√(3 − n): 180° for n = 2, 189.737° for n = 2.1, the
long axis turning 19.474° each orbit. An orbit closes when √(3 − n) is rational; Bertrand proved (D10.16) that every
bounded orbit closes only for n = 2 and n = −1 (Hooke's force, the ratio 2). The inverse square has a hidden symmetry:
the vector A = p × L − m k r̂, pointing at the perihelion with size m k e, is kept, and its Poisson bracket with H is
zero; for n ≠ 2 it turns at the rate the apse turns. Hall's exponent n = 2.00000016 (D10.15) turns Mercury's by
0.10480″ an orbit, 43.51″ a century, the excess Newcomb found; it would also turn the Moon's perigee by 137.54″ a century
more, which lunar theory and observation ruled out. Newton (D10.14) read the Moon's 3°3′ a revolution as an exponent
near 2 + 4/243, and traced it to the Sun's pull, whose first-order effect gave him half. General relativity's answer for
Mercury is the plan beyond Tier 13.

### The brachistochrone and the tautochrone

Bernoulli's argument (D10.9): a bead that has fallen y moves at
v = √(2 g y); light crossing layers whose speed is √(2 g y) takes the quickest path, and Snell's law, sin α/v constant,
then gives the cycloid. In Tier 10's terms, the time T[y] = ∫ √(1 + y′²)/√(2 g y) dx is an action whose L has no x,
and the Beltrami identity, L − y′ ∂L/∂y′ constant, integrates to the cycloid x = r(φ − sin φ), y = r(1 − cos φ). On
the cycloid, the arc length from the bottom s and the height above it obey y = s²/(8r), so U = m g s²/(8r): a linear
oscillator in s with ω = √(g/(4r)). Every release reaches the bottom in a quarter period, π√(r/g) = 0.70888 s for
r = 0.5 m: the tautochrone. The circle is not one: a pendulum of the same small-swing period (L = 4r = 2 m) takes
0.71023 s from 10°, 0.73722 s from 45°, 0.83672 s from 90°. Huygens hung his clocks' pendulums between cycloidal
cheeks for that reason (D10.12): the evolute of a cycloid is a cycloid.

### The bead on a spinning hoop

L = ½ m R² (θ̇² + Ω² sin² θ) + m g R cos θ, θ from the bottom. Its effective
potential, −m g R cos θ − ½ m R² Ω² sin² θ, has its minimum at the bottom while Ω < √(g/R) = 4.43175 rad/s for
R = 0.5 m; above, the bottom is a maximum and two minima appear at cos θ = g/(R Ω²): 56.937° at 6 rad/s, where the bead
swings at Ω sin θ = 5.02840 rad/s. The symmetric state is lost although the laws keep their symmetry: a pitchfork
bifurcation.

### The pendulum that stands on its head (D10.19)

A pivot shaken up and down as a cos Ω t, with Ω far above the
pendulum's own frequency, adds an averaged potential ¼ m a² Ω² sin² θ (Landau and Lifshitz, *Mechanics*, §30). The top
becomes a minimum when a² Ω² > 2 g l. For l = 0.2 m, a = 2 cm: Ω > 99.097 rad/s; at 150 rad/s the pendulum swings
about the top at √(a² Ω²/(2l²) − g/l) = 7.9623 rad/s. The averaging is a limit (a ≪ l, Ω ≫ ω₀): Floquet's multiplier
over one period of the exact linear equation, computed for this plan, puts the threshold at 99.31 rad/s and the
frequency at 150 rad/s at 8.0117 rad/s.

### The swing pumped by its rider

A rider who stands at the bottom of each swing and squats at each end changes the
length ℓ: L = ½ m (ℓ̇² + ℓ² θ̇²) + m g ℓ cos θ depends on t through ℓ(t), and h is no longer kept. Shortening the
rope by 5% at the bottom at once keeps the angular momentum about the pivot, m ℓ² θ̇, so the speed rises by 1/0.95,
and lengthening it at an end, where the bob is at rest, costs nothing: 1 − cos θ grows by (1/0.95)³ = 1.16635 each half
swing, 10° becoming 10.80°, 11.67°, 12.61°. Landau and Lifshitz, §27, treat the smooth form, parametric resonance.

### What breaks without it

L = T + U: a released ball rises at g. L with t in it: the energy function is not kept, and
the swing grows. An integrator that is not symplectic: the blob's area grows by 1.01 each step under forward Euler at
ω h = 0.1, 20 959 times in 1000 steps, and H with it. An exponent other than 2: the orbit's axis turns, a rosette.
Turning coordinates without their T₁ term: a Foucault pendulum whose plane stays put on a turning Earth. A force with
a delay written into L: there is no such L, the next section's subject.

## Finite propagation: what a Lagrangian of particles cannot hold

### Where Tier 10 assumes action at once

Every Lagrangian of interacting bodies that Tier 10 builds has a potential
U(x₁(t), …, x_N(t), t): the energy of the interaction at the moment t depends on the bodies' places at that same
moment. Gravitation between bodies is Tier 5's A5.1 (the spec's A5) in this form; a massless spring between two bodies
(Tier 9) and a rigid rod (Tier 8's joint, absorbed into the coordinates here) pass a pull from one end to the other at
once: the rigid rod is a body with an infinite speed of sound. Tier 10 states this as A10.15 and keeps it everywhere
it builds a Lagrangian of particles.

### Why no Lagrangian of point particles alone can carry a delayed force

1. The first reason lies in the state. The Euler–Lagrange equations of L(q, q̇, t) are second-order equations: the places and velocities at
   one moment, 2n numbers, fix the whole future. A force on body 2 at t that depends on body 1's place at t − r/c makes
   the future depend on body 1's path over the whole interval from t − r/c to t: a function, infinitely many numbers.
   No finite list of coordinates holds it. The numbers that are missing are the coordinates of whatever carries the
   news: a field's values at each place, or the links of a chain.
2. The second lies in the momentum. If body 1 pushes body 2 now and body 2's push reaches body 1 later, the bodies' total momentum
   changes between the two with no outside force: the third law fails in time. Noether's theorem holds for any action
   unchanged by a shift of every place, so the momentum that is kept must include more than the bodies'. In
   electromagnetism it is the field's, ε₀ ∫ E × B dV (11c).
3. The third is the record of the actions that have tried. A. D. Fokker (*Z. Phys.* 58, 386 (1929); one search summary gives the volume as 28, to settle) and J. A. Wheeler and R. P. Feynman (*Rev. Mod.
   Phys.* 17, 157 (1945), from memory; 21, 425–433 (1949), "Classical electrodynamics in terms of direct interparticle action")
   wrote an action for charges alone, with interactions half retarded and half advanced. It is a double integral over
   two whole world lines, of a form that no ∫ L(q(t), q̇(t), t) dt takes; its equations need each body's past and
   future, and its conserved quantities are integrals over the histories, which are the field's momentum and energy in
   another form.
4. The fourth is a theorem. D. G. Currie, T. F. Jordan and E. C. G. Sudarshan, "Relativistic invariance and Hamiltonian theories
   of interacting particles", *Rev. Mod. Phys.* 35, 350–375 (1963): in a Hamiltonian theory whose canonical coordinates
   are the particles' places and whose equations hold in every inertial frame, the particles cannot interact.

The four routes say one thing: a delay needs degrees of freedom of its own.

### The mechanical model, in Tier 10's own terms

Tier 9's chain is N masses joined by springs; its continuum limit,
the string, has the Lagrangian density ℒ = ½ μ ẏ² − ½ T y′², whose Euler–Lagrange equation is the wave equation at
√(T/μ). Two masses at the two ends of a chain feel each other's pull after the travel time along it. Written as one
Lagrangian of all N + 2 coordinates, the system is a Tier 10 system like any other, and Noether's momentum includes the
chain's. Remove the chain's coordinates by solving for them, and the force between the end masses becomes a force with
a delay and a memory, which no L of the two end masses' coordinates gives.

A slinky is that chain hung in the Earth's pull (SLINKY_BOTTOM_WAITS). Take an ideal slinky, mass M, stiffness k for
the whole coil, no length when unloaded, hung at rest and let go. Label its material by the fraction ξ of mass above a
point. At rest, the tension at ξ carries the mass below, M g (1 − ξ), and the stretch is dx/dξ = (M g/k)(1 − ξ). After
the release a front runs down; above it the coils have closed and move together, below it nothing has heard and nothing
moves. The total momentum changes at the rate M g, gravity's pull on the whole (the top is free), so the collapsed part,
mass M ξ_f, has momentum M g t. It sits at the front, at the resting position of ξ_f, so its speed is
(M g/k)(1 − ξ_f) dξ_f/dt. Equating, t dt = (M/k) ξ_f (1 − ξ_f) dξ_f, and the front reaches the bottom at
t_c = √(M/(3k)): 0.2582 s for 0.2 kg at 1 N/m (chosen figures). Until then the bottom does not move, as Cross and
Wheatland filmed (D10.22, about 0.3 s). The derivation is checked against Calkin's (1993) when that paper is read. A
massless spring in its place would move the bottom at once: the instantaneous model is the limit M → 0, where the
travel time √(M/(3k)) goes to zero.

### Where the field takes over

11c gives electromagnetism a Lagrangian with the field's values as coordinates:
L = ∫ [(ε₀/2)(E² − c² B²) − ρ φ + J · A] dV plus each charge's kinetic term, whose Euler–Lagrange equations are
Maxwell's (L. Susskind, *Special Relativity and Classical Field Theory*, Stanford 2012, Lecture 9). C. G. Darwin's
Lagrangian, "The dynamical motions of charged particles", *Phil. Mag.* 39, 537–551 (1920), is the instantaneous
approximation of the retarded interaction to order v²/c²: the older model kept as a limit, with its order of error
named, and it fails at order v³/c³, where radiation begins. Gravitation keeps A5.1 in this project (the plan beyond
Tier 13 takes up general relativity). The owner's thread through the tiers: a rigid body's push at once (Tiers 6 to 8)
gives way to contact forces at the speed of sound (the slinky, here), electromagnetism at the speed of light by
retarded fields and the grid (11c), and gravitation at the speed of light beyond Tier 13.

### In the engine

A `LagrangianSystem` takes U as a function of the coordinates and t alone, so a delayed force cannot
be written into one (A10.15). The Laws table lists, for each system, its instantaneous couplings, and for a chain the
travel time along it.

## The mathematics

### Generalized coordinates of mixed dimension

A spring pendulum has (r, θ), a length and an angle. Tier 1's `Vector`
holds one dimension (A1.4), so the coordinates are a `Coordinates` record, a name and a dimension for each, and a state
is `State(q, q̇, t)` in Lagrange's form or `PhaseState(q, p, t)` in Hamilton's, each component a Quantity with its range.

### The Euler–Lagrange equations by nested dual numbers

Expanding d/dt(∂L/∂q̇_i) gives
Σ_j M_ij q̈_j = ∂L/∂q_i − Σ_j C_ij q̇_j − ∂²L/∂q̇_i∂t, with M_ij = ∂²L/∂q̇_i∂q̇_j and C_ij = ∂²L/∂q̇_i∂q_j. Each
derivative is one evaluation of L at a state seeded by Tier 5's duals (A5.18): the q̇_i and q̇_j seeds nested for M,
the q̇_i and q_j seeds for C, the q_i seed for ∂L/∂q_i, the q̇_i and t seeds for the last term. For n coordinates that is
n(n + 1)/2 + n² + 2n evaluations, 11 for the double pendulum. Each derivative is exact within its range: there is no
step to choose and no truncation. The spec asks for finite differences (Tier 10, Math/code introduced, and the
appendix's growth table): this is a departure from its text, said here as rule 8 asks (decision D4 of the overview).
Its reason in the engine's terms: a central difference (L(q + h) − L(q − h))/(2h) has a truncation error of order h²
times L's third derivative, which the engine cannot bound without a third derivative, and a cancellation error of order
ε |L|/h, which grows as h shrinks; the dual number gives the derivative with its rounding counted, the method Tier 5
already uses for every gradient, divergence and curl. The guide page shows the difference quotient's error against h,
the "V" of truncation and cancellation, as a "what if".

### Kinetic energy from an embedding

A system is given by the places of its masses as functions of the coordinates
and time, x_k(q, t), and for a body that turns, its orientation α_k(q, t) and moment of inertia I_k. One seed gives
each velocity exactly as a directional derivative: evaluating x_k at (q + e q̇, t + e) gives ẋ_k as the slope, so
ẋ_k = Σ_j (∂x_k/∂q_j) q̇_j + ∂x_k/∂t in one pass. Then T = Σ_k [½ m_k (ẋ_k · ẋ_k) + ½ I_k α̇_k²], written in vector
notation, the dot of Tier 3. The user writes the geometry; the engine writes T. The nesting is three deep for M (the
embedding's seed inside the two q̇ seeds); the duals' tags keep the levels apart (A5.18).

### Linear solves with interval pivots

M q̈ = rhs is solved by Cholesky's factorization, M = Gᵀ G, in the engine's
arithmetic: each pivot is a range, and a pivot whose range reaches zero or below refuses the state (A0.11, A10.3).
That is where the coordinates fail: a spherical pendulum's azimuth at the pole, a bead's coordinate where the wire's
slope is infinite. The double pendulum's determinant, m₂ ℓ₁² ℓ₂² (m₁ + m₂ sin²(θ₁ − θ₂)), is never zero.

### The Legendre transform

For a Lagrangian quadratic in the velocities, L = ½ q̇ᵀ M q̇ + bᵀ q̇ + L₀(q, t), the momenta
are p = M q̇ + b, the velocities q̇ = M⁻¹(p − b), and H = ½ (p − b)ᵀ M⁻¹ (p − b) − L₀. A Lagrangian built from an
embedding is quadratic by construction; one typed by hand is checked: its third derivatives in the q̇ agree with zero
at the state, or it is refused (A10.4).

### Hamilton's equations, Poisson brackets and Noether's charges by duals

∂H/∂p and ∂H/∂q by one seed each. The
Poisson bracket {f, g} = Σ (∂f/∂q_i ∂g/∂p_i − ∂f/∂p_i ∂g/∂q_i), for f and g functions of the state; for a quantity with
no t, dQ/dt = {Q, H}. For a symmetry given as a family G_ε of changes of the coordinates (a shift of one coordinate, a
shift of every place along an axis, a turn about a point, a boost), one dual seed in ε gives δq = dG_ε(q)/dε and
δL = dL(G_ε(q), d/dt G_ε(q), t)/dε at ε = 0, and Noether's charge is Q = p · δq − F. A slope that is exactly zero, its
value and its radius both zero, means the symmetry holds by the form of L: L never sees ε. A slope that only agrees
with zero within its range, at the states checked, is evidence at those states, labelled so (A10.6).

### The step's Jacobian

One step z₀ ↦ z₁ in (q, p), seeded by duals along each of the 2n components of z₀, gives its
2n × 2n Jacobian Φ. The step is symplectic when Φᵀ Ω Φ = Ω; the engine computes the defect Φᵀ Ω Φ − Ω with ranges and
checks that every entry's range holds zero (A10.7). For n = 1 this is det Φ = 1. For the implicit midpoint rule the
Jacobian is the Cayley transform (I − (h/2) Ω ∇²H)⁻¹ (I + (h/2) Ω ∇²H) at the midpoint, symplectic for any symmetric
∇²H, computed by the engine's linear solve.

### Equilibria and normal modes

An equilibrium solves ∂U_eff/∂q = 0, found by Newton's method with the duals'
Jacobian and proven unique in a box by the Krawczyk test (below), or given in closed form (the hoop's cos θ = g/(R Ω²)).
With K the Hessian of U_eff and M the mass matrix there, the normal modes solve det(K − ω² M) = 0. For two coordinates
the roots are closed forms, the double pendulum's ω² = (2 ± √2) g/L; for three, the cubic's roots are bracketed by
bisection on the sign of its range, a proven bracket: the triple pendulum's λ³ − 9λ² + 18λ − 6 = 0 has roots 0.41577,
2.29428 and 6.28995.

### A mode's amplitude correction (question Q3)

The frequency of a finite swing in one mode differs from the linear one
by a term in the square of the amplitude, set by the third and fourth derivatives of L at the equilibrium (Lindstedt and
Poincaré). Nested duals four deep give those derivatives exactly; the correction for the trigger's 2° slow mode is the
computed −1.04 × 10⁻⁴ of the frequency, to be matched.

### The tangent map and the Lyapunov exponent

A small separation δz is carried by Φ each step. Benettin's method: step
two twins, measure their separation every τ, record ln(|δ|/δ₀), and pull the twin back to δ₀ along the same direction;
λ ≈ (1/(N τ)) Σ ln(|δ_k|/δ₀). Read over successive windows, the spread of the estimates is shown beside it.

### A Poincaré section's points

The section is a function σ(z), zero on the section (σ = θ₁ for the double pendulum,
crossed upward). Where σ changes sign within a step, the crossing is found by bisection on the step's cubic Hermite
interpolant (places and velocities at both ends), its window proven within the interpolant, and the point (θ₂, p₂)
read there.

### The implicit midpoint rule and the Krawczyk test

The step z₁ = z₀ + h Ω ∇H((z₀ + z₁)/2) is an equation
F(z₁) = 0. Newton's method with the duals' Jacobian F′ = I − (h/2) Ω ∇²H solves it to rounding. To prove the solution:
take a box X = c ± r about the Newton iterate c, with r ten times the last correction plus rounding; let Y be the
inverse of F′(c) computed in floats; compute K(X) = c − Y F(c) + (I − Y F′(X))(X − c), with F′(X) evaluated on the box
itself (a Quantity with the box's radius is the box, so the engine's arithmetic gives an enclosure). If K(X) lies inside
X, F has exactly one zero in X (R. Krawczyk, *Computing* 4, 187 (1969); R. E. Moore, R. B. Kearfott and M. J. Cloud,
*Introduction to Interval Analysis*, SIAM (2009), ch. 8). The step's range is then K(X).

### Phase-space area of a cloud

The cloud's boundary is a closed polygon of states, each stepped. Where two neighbours
separate by more than a set fraction of the cloud's size (measured in the system's own units, a length scale and a
momentum scale), the point between their starting states is added and stepped from the start, so the polygon follows
the filament as it folds. The area is the shoelace sum, of dimension J s; its error is estimated by the polygon with
every second point. For a linear system the area changes by det Φ exactly.

### The action of a path

S = ∫ L dt by Simpson's rule on a sampled path, its error estimated by halving the
sampling: for WIGGLED_PATHS and the guide.

### Rigid bodies in a Lagrangian

A body that turns enters the embedding by its centre and its orientation. Shinbrot's
physical pendulums (two arms with their own moments of inertia) and Hyperion's spin in its orbit are written so, the
second in the planar spin-orbit model, θ̈ + (ω₀²/2)(a/r)³ sin 2(θ − f) = 0, where f is the true anomaly of the orbit
(given in closed form by Kepler's equation, Tier 5's calculator) and ω₀² = 3(B − A)/C.

## Numerical methods and their declared error

| What | Method | Error declared, in this engine's terms |
|---|---|---|
| Accelerations from L | nested duals; Cholesky with interval pivots | proven: exact within the ranges (A10.2, A10.3) |
| Momenta, H, Poisson brackets, symmetry slopes, normal modes | duals; closed forms; proven brackets | proven |
| Baseline steps | classical RK4 in generalized coordinates; forward Euler | RK4 estimated by Richardson's rule with p = 4 (A5.6); forward Euler as at Tiers 0 to 5 |
| Separable H with constant M (central forces, particles in a potential, Hénon and Heiles, a bead on the cycloid in its arc length) | Störmer–Verlet, explicit | each step's symplecticity checked by its Jacobian (A10.7); truncation estimated by Richardson with p = 2; for linear systems proven: Tier 9's energy-norm bound for the state, and H within (ω h)²/(4 − (ω h)²) of the modified H̃; angular momentum under a central force kept exactly, a proven property of the method (a quadratic invariant qᵀ C p), read with its rounding |
| H not separable (M depending on q: the pendula, the hoop, Foucault's pendulum, the swing) | implicit midpoint rule, Newton with the duals' Jacobian | each step's solution proven to exist and be unique in a box by the Krawczyk test (A10.8); symplecticity checked; truncation estimated by Richardson with p = 2; every quadratic invariant kept exactly (G. J. Cooper, *IMA J. Numer. Anal.* 7, 1 (1987), from memory), so a linear system's H is kept to rounding |
| H over a long run | read with its range every step | under a symplectic step its oscillation without drift is a theorem (backward error analysis) whose constants the engine does not compute: labelled estimated; proven for linear systems as above |
| A cloud's area | adaptive boundary polygon | estimated, against the polygon of every second point; det Φ exactly for linear systems |
| The Lyapunov exponent | twins and the tangent map, Benettin's renormalization | a finite-time estimate, with its spread over windows |
| The prediction horizon | the moment the declared range of an angle spans 2π | built on the declared range, itself estimated by Richardson: labelled estimated |
| A Poincaré section's points | bisection on the Hermite interpolant | the crossing's window proven within the interpolant; the interpolant's own error estimated |
| A mode's frequency at finite amplitude | the linear mode plus Lindstedt's correction (Q3) | the correction exact within its range; the next order estimated |
| Kapitza's averaged potential | averaging | an estimate of the motion; the exact linear threshold from Floquet's multiplier, the Jacobian of one period's run, its range the integrator's |
| A system in the planet's real pull | U = −G M m/r in three axes | the planet's pull itself, with no uniform-field model error (A5.27) |
| A proven enclosure of nonlinear motion | a validated Taylor-model integrator | not planned (overview, decision D8) |

### dt

Every preset runs at a step where Richardson's estimate of the integrator's error is below the range of the
quantity it shows (the owner's directive), except the presets whose subject is the integrator itself: HAMILTONIAN_KEPT's
coarse run at 0.05 s and LIOUVILLE_BLOB's forward Euler at ω h = 0.1, each labelled a "what if".

### Honest limits

The truncation of a nonlinear step is estimated, as at Tier 5. The bounded oscillation of H under a
symplectic step is proven for linear systems and estimated for the rest. Chaos itself limits what any range can hold:
past the horizon the engine's ranges cover the whole motion, and it says so.

## Engine additions

`engine/tier10_analytical/`, the `math` module alone, nothing from a later tier. Names avoid the words the architecture
test reserves for later tiers: Tier 11's `charge`, `electr…`, `magnet…`, `lorentz`; Tier 12's `ensemble`, `entropy`,
`temperature`, `pressure`; Tier 13's `fluid`, `stokes`; and the sub-tier rows the overview proposes for 11b to 11d,
whose 11b row holds `lenz`. So the Laplace–Runge–Lenz vector is `eccentricity_vector` in code, a cloud of states is a
`PhaseCloud`, and the names for Liouville's flow avoid `fluid`.

| Module | Holds | Forced by (the failing test that opens it) |
|---|---|---|
| `coordinates.py` | `Coordinates(names, dimensions)`; `State(q, q_dot, t)`; `PhaseState(q, p, t)`, each component a Quantity | the trigger, rebuilt as a Lagrangian system (commit 4) |
| `lagrangian.py` | `LagrangianSystem(coordinates, potential, kinetic=None, embedding=None, masses=None, inertias=None, depends_on_time=False, sign=1)`; `kinetic_energy(state)` (from the embedding by one directional seed); `accelerations(state)`; `momenta(state)`; `energy_function(state)`; `places(state)` for drawing | the same |
| `linear.py` | `cholesky(matrix)` with interval pivots; `solve(matrix, right)`; `determinant(matrix)` | the same: the double pendulum's 2 × 2 mass matrix |
| `integrators.py` | `rk4(system, state, dt)` and `forward_euler` as baselines; `stormer_verlet` (separable H, constant M); `implicit_midpoint` (any H); `step_jacobian(step, phase_state)`; `symplectic_defect(jacobian)`; `area_ratio(jacobian)` | RK4 by the trigger (commit 4); Störmer–Verlet by HAMILTONIAN_KEPT's test (commit 8): a 1 m pendulum at 60°, 10⁵ steps of 0.05 s, H in a band that does not grow, which RK4 fails (it loses 1.43%); the implicit midpoint rule by the same test on the double pendulum, whose H Störmer–Verlet refuses (A10.9) |
| `krawczyk.py` | `krawczyk(equations, jacobian, box)`: the proven box, or none | the implicit step's proof (commit 10) |
| `hamiltonian.py` | `HamiltonianSystem.from_lagrangian(system)`: `hamiltonian(phase_state)`, `velocities(phase_state)`, `forces(phase_state)` (−∂H/∂q), `is_separable()`, the Legendre transform and its inverse | HAMILTONIAN_KEPT (commit 8) |
| `noether.py` | `Shift(coordinate)`, `Translation(axis)`, `Turn(about)`, `Boost(axis)`, `TimeShift()`; `symmetry_slope(system, symmetry, state)`; `charge(system, symmetry, state)`; `promised_quantities(system)` | a bead on a turning hoop's Jacobi integral promised and kept while its energy is not; Kepler's φ momentum promised; the pumped swing's energy function not promised (commit 12) |
| `brackets.py` | `poisson_bracket(f, g, system, phase_state)` | the eccentricity vector's bracket with H agrees with zero at n = 2 and surely differs from zero at n = 2.1 (commit 13) |
| `central.py` | `CentralPower(strength, exponent)`, U = −k r^(1−n)/(n − 1) for n ≠ 1; `eccentricity_vector(system, phase_state)` | INVERSE_CUBE_UNIVERSE's test: at n = 2.1 the long axis turns 19.474° an orbit, nearly circular (commit 13) |
| `modes.py` | `equilibrium(system, guess)`, proven by the Krawczyk test or given; `normal_modes(system, equilibrium)` for two and three coordinates; `mode_correction(system, equilibrium, mode, amplitude)` (question Q3) | the trigger's slow mode 2.39845 rad/s, and the triple pendulum's 2.02064, 4.74661, 7.85930 rad/s (commit 11) |
| `frames.py` | `turning_embedding(embedding, angular_velocity)`: x = R(Ω t) y; `on_turning_planet(embedding, planet_gm, radius, rate, latitude)` | FOUCAULT_PANTHEON's test: the plane turns at 11.3251° an hour within its range (commit 16) |
| `chaos.py` | `twin_separation(system, state, offset, dt, steps)`; `lyapunov_estimate(...)` by Benettin's renormalization; `horizon(range_history)` | DOUBLE_PENDULUM_TWINS's test, the spec's second scenario (commit 14) |
| `section.py` | `PoincareSection(function, upward=True)`; `crossings(run)`, each with its window | the section map keeps area: a small triangle of section points, carried round once, keeps its area within its estimate (commit 17) |
| `cloud.py` | `PhaseCloud(system, centre, spread, count)`, its adaptive boundary; `area()` with its estimate | LIOUVILLE_BLOB's test: under Störmer–Verlet the area holds within its estimate for 1000 steps; under forward Euler at ω h = 0.1 it grows by 1.01 a step (commit 18) |
| `action.py` | `action(system, path, start, end, samples)` by Simpson's rule, its error estimated | WIGGLED_PATHS's test: S(ε) − S₀ = m π² ε²/(4τ), 0.024674 J s for 1 kg wiggled 10 cm over 1 s (commit 19) |
| `catalog.py` | named systems, each a function returning a `LagrangianSystem` with its parameters: `pendulum`, `double_pendulum`, `triple_pendulum`, `spring_pendulum`, `spherical_pendulum`, `physical_double_pendulum`, `bead_on_hoop`, `bead_on_cycloid` (in its arc length), `bead_on_line`, `shaken_pivot_pendulum`, `pumped_swing`, `central_power`, `foucault_pendulum`, `oscillator_on_turntable`, `spin_orbit`, `henon_heiles`, `chain` | each entry by its preset's test: commit 20, then the preset commits |
| `assumptions.py` | A10.1 to A10.16 | commit 21 |

### Excluded, though tempting

- symbolic differentiation (the spec forbids a computer-algebra system), and finite differences for the derivatives of L,
  which the guide page shows as a "what if";
- nonholonomic constraints (a coin rolling without slipping): Tier 8's rolling is a contact with friction;
- dissipation in a Lagrangian (Rayleigh's function): Tier 9's damping stays a force of Tier 9; Tier 10's systems are
  conservative or driven by a given function of time;
- velocity-dependent potentials beyond turning coordinates: a charge's q v · A is 11a's, and the trigger to leave;
- Hamilton–Jacobi theory, action-angle variables and canonical perturbation theory (MIT 8.09, Chapters 4 and 5): no
  Tier 10 scenario needs them; the lesson names them;
- canonical transformations beyond the step's Jacobian and the Poisson bracket;
- field Lagrangians in code (11c builds them), and a force with a typed delay (its "what if" belongs to 11c's lesson,
  question Q9);
- RATTLE in Cartesian coordinates, named in the lesson as the method Tier 8's projection approximates;
- a fourth-order composition of symplectic steps (Yoshida's triple jump), until a test needs one: the trigger passes
  with the implicit midpoint rule within 5.2 × 10⁻¹² J;
- rigid bodies turning in three axes (Euler's equations): Hyperion enters in the planar spin-orbit model;
- relativistic Lagrangians (13b).

## Re-openings this tier forces

Each is its own commit, prefixed with the earlier tier's number and logged in that tier's notes under "Re-openings"
(CLAUDE.md, rule 5).

| Earlier tier | File, class or assumption | Change | Why | Commit title |
|---|---|---|---|---|
| 5 | `calculus.py` | `sin`, `cos`, `exp` and `log` of dual numbers at every level of nesting, d sin u = cos u du, d exp u = exp u du, d log u = du/u, as `calculus.sqrt` does; the Quantity versions of `exp` and `log` are Tier 9's (`tier9: exp and log with proven ranges`) | every Lagrangian with an angle; r^(1−n) for n = 2.1 and Hall's 2.00000016 | `tier5: dual numbers carry sines, cosines, exponentials and logarithms` |
| 2 | A2.10's statement and its check | the scene's frame is inertial; turning coordinates are a choice of coordinates whose Coriolis and centrifugal terms come from L. The check that can fail (HANDOVER, item 4): a body at rest in the inertial frame, read in turning coordinates, breaks the first law until those terms are counted | FOUCAULT_PANTHEON, EASTWARD_FALL, MERRY_GO_ROUND_IN_ITS_OWN_FRAME | `tier2: the frame is inertial; turning coordinates are a choice of coordinates` |
| 5 (simulation) | `Scene.set_planet`, A5.27; new A5.30 | `set_planet("earth", turning=True, latitude=φ)`: the planet turns at its sidereal rate, 7.292116 × 10⁻⁵ rad/s; A5.27 restated, "the planet does not turn unless the scene says so", with the turning's largest effects named as the limit of every earlier ground preset: the centrifugal pull Ω² R cos φ, at most 0.0339 m/s², and the Coriolis pull 2 Ω \|v\|, at most 1.458 × 10⁻⁴ m/s² for each m/s | the Panthéon; the owner's directive that every idealization be named with its limit | `tier5: a planet may turn` |
| 5 (simulation) | `Scene.set_gravitation_exponent(n)`; new A5.29, "the gravitation exponent is 2 unless a scene chooses another, which the Laws table flags" | Bertrand's theorem and Hall's exponent in the sandbox | INVERSE_CUBE_UNIVERSE, HALLS_EXPONENT | `tier5: a "what if" exponent for gravitation` |
| 9 (only if the owner chooses it, question Q3) | `tests/test_tier9_double_pendulum.py` | the frequency assertion compares with the slow mode's frequency at 2°, its amplitude correction included | an exact solution's frequency is 1.04 × 10⁻⁴ below the linear 2.39845 rad/s | `tier9: the double pendulum's frequency carries its amplitude correction` |

No re-opening of Tier 8 or Tier 9's engine: a chain, a spring or a joint pendulum enters Tier 10 as a new Lagrangian
system, and the old ones stay as they are, set beside it.

## Older models kept as limits

Each older model stays, derived from Tier 10's as a limit with its error bounded or estimated, and a preset outside its
domain fails the check in the sandbox.

- Newton's equations in Cartesian coordinates. A system of free bodies whose coordinates are their Cartesian
  places has M = diag(m), C = 0, and Euler–Lagrange gives m ẍ = −∇U: Tier 5's World's accelerations. A test runs two
  bodies in mutual gravitation both ways and finds the accelerations agree within their ranges at every step.
- Tier 8's joint pendulum beside the Lagrangian pendulum (PENDULUM_LAGRANGE_AND_JOINT). At 5° both give 2.0059769 s.
  At 90° the joint pendulum's period also agrees with the AGM's 2.3666091 s within its declared range (Tier 8's plan,
  PENDULUM_SWINGS_WIDE). The spec's first acceptance scenario says the constraint solver "starts to break down" at large
  angles; for one link, Tier 8's plan validates the joint pendulum at 90° (PENDULUM_SWINGS_WIDE), and this plan says
  so as rule 8 asks. What differs is the error's form: the joint pendulum carries a violation, measured each step,
  and an energy moved by each position correction; the Lagrangian pendulum has neither, its accelerations proven and its H in a band that does not grow. For
  two links (the trigger) the difference is the one the test measures.
- The small-angle normal modes are the linear limit of the full Lagrangian. Their error at amplitude A is of order
  A², measured in each run, and bounded by Lindstedt's correction where the owner chooses it (Q3): −1.04 × 10⁻⁴ of the
  slow mode's frequency at 2°.
- Galileo's isochronous pendulum is the k → 0 limit of the AGM period (Tier 8's A8.11); on the cycloid it is exact
  at every amplitude.
- Tier 5's Kepler closed forms are the n = 2 case of `CentralPower`. At n ≠ 2 the Kepler calculator is flagged
  outside its domain, and the eccentricity vector's turning is the measure of how far.
- A planet that does not turn is the limit Ω → 0 of the turning planet. Its error is bounded by the centrifugal
  pull, Ω² R cos φ ≤ 0.0339 m/s², and the Coriolis pull, 2 Ω |v|: a body dropped 20 m at Paris lands 1.29 mm east of
  the plumb line, and one dropped 158.5 m at Freiberg (50.92° N) 27.6 mm east (EASTWARD_FALL; the measurement D10.24 is
  untraced).
- The uniform field stays the limit of the planet's pull near the ground, with Tier 5's bound g h²/R (A5.21);
  Tier 10's systems near the ground use U = −G M m/r.
- An instantaneous coupling is the limit of a chain whose mass goes to zero: the slinky's collapse time √(M/(3k))
  goes to zero with M, and its bottom then moves at once. For charges, Darwin's Lagrangian is the limit at 11c, to order
  v²/c².
- Kapitza's averaged potential is the limit a ≪ l, Ω ≫ ω₀ of the exact motion: threshold 99.097 rad/s against
  Floquet's 99.31 rad/s for l = 0.2 m, a = 2 cm.
- A narrow Foucault swing: the sine law is the limit b → 0 of the oval; Airy's precession (3/8) ω a b/L² is its
  first correction.
- Forward Euler and RK4 stay as baselines, each with its own declared error, in the Systems panel's integrator list.

## Assumptions to register

Ids continue the registry's pattern: engine and simulation share the tier's numbers (HANDOVER, section 7).

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A10.1 | A system is given by generalized coordinates, each with its dimension, and L = T − U; the "what if" L = T + U is flagged | `lagrangian.LagrangianSystem.__init__` | |
| A10.2 | The Euler–Lagrange equations are derived by nested dual numbers, each derivative exact within its range | `lagrangian.LagrangianSystem.accelerations` | the spec's finite differences (a departure, D4) |
| A10.3 | The mass matrix is surely positive definite: a Cholesky pivot whose range reaches zero refuses the state | `linear.cholesky` | |
| A10.4 | L is quadratic in the velocities (by construction from an embedding; checked for one typed by hand); constraints are holonomic and absorbed in the coordinates, fixed or given functions of time | `lagrangian.LagrangianSystem`, `hamiltonian.HamiltonianSystem.from_lagrangian` | |
| A10.5 | H is the Legendre transform of L; it equals T + U where the places do not depend on t; it is kept where L has no t (in turning coordinates, Jacobi's integral) | `hamiltonian.HamiltonianSystem.hamiltonian` | the spec's "H = T + U", corrected |
| A10.6 | A symmetry is promised when the slope of L along it is exactly zero by L's form; a slope that only agrees with zero is evidence at the states checked; the quantity promised is Noether's charge | `noether.promised_quantities`, `noether.symmetry_slope` | |
| A10.7 | A symplectic step's Jacobian is checked: every entry of Φᵀ Ω Φ − Ω agrees with zero, or the step is flagged | `integrators.symplectic_defect` | |
| A10.8 | An implicit step's solution is proven to exist and be unique in a box by the Krawczyk test, or the step is refused (or halved, Q4) | `krawczyk.krawczyk`, `integrators.implicit_midpoint` | |
| A10.9 | Störmer–Verlet is used only where H is separable with a constant mass matrix | `integrators.stormer_verlet` | |
| A10.10 | Truncation is estimated by Richardson's rule (A5.6), and proven for linear systems | `integrators` with the scene's shadow run | A5.6 carried |
| A10.11 | Equal starting states give equal runs (A0.4); a twin's separation and the Lyapunov exponent are read from runs; the horizon is read where an angle's declared range spans 2π | `chaos.horizon` | |
| A10.12 | Turning coordinates are a choice of coordinates: the scene's frame stays inertial, and the turning's terms come from L | `frames.turning_embedding` | A2.10, restated |
| A10.13 | A Poisson bracket that agrees with zero at the states checked is evidence there, labelled so | `brackets.poisson_bracket` | |
| A10.14 | A section's crossing lies within the window found on the step's Hermite interpolant | `section.PoincareSection.crossings` | |
| A10.15 | Interactions in a Lagrangian act at once: U depends on the coordinates at one moment and on t alone; a delay needs a field's coordinates | `lagrangian.LagrangianSystem.__init__` (the potential's signature) | spec A5, A5.1; relaxed for electromagnetism at 11c |
| A10.16 | A central force r⁻ⁿ with n ≠ 2 is a "what if"; the eccentricity vector is promised only at n = 2 | `central.CentralPower` | A5.29 |

Simulation:

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A10.17 | A system lives in a scene by name, drawn by its embedding, stepped on the scene's clock by its own integrator | `Scene.add_system`, `Scene.set_system_integrator` | |
| A10.18 | A system's laws come from its Lagrangian's symmetries (A10.6): each promised charge is checked every step, and a broken promise is flagged | `Scene.laws`, `readings.symmetries` | A5.16 |
| A10.19 | A cloud of states is stepped together and its area read with its estimate | `Scene.add_phase_cloud` | |
| A10.20 | A twin starts a set offset from its system, and their separation is read every step | `Scene.add_twin` | |
| A10.21 | A system's start is dragged in the view where its catalogue entry inverts its embedding; otherwise it is typed | `Scene.set_system_start` | |

## The Scene, the sandbox's controls and views

Every choice is a Scene call and a sandbox control (the owner's directive). Calls a scene must make before a run say
so; the rest work at any moment, and each change starts a new stretch for the laws (A5.16).

| Scene call | Sandbox control | Assumption |
|---|---|---|
| `add_system(name, kind, parameters, start)`, `kind` from the catalogue | Systems panel: "Add a system", the catalogue as a list with a small drawing of each; each parameter typed with its unit | A10.17 |
| `add_system(name, coordinates=…, embedding=…, masses=…, inertias=…, potential=…, start=…)` | the Lagrangian editor (decision D16, the tier's last commit) | A10.1, A10.4, A10.15 |
| `set_system_start(name, q, q_dot)` | drag a bob in the plane view, for catalogue entries that invert their embedding; type the coordinates otherwise | A10.21 |
| `set_system_integrator(name, method, dt=None)`: "stormer-verlet", "implicit-midpoint", "rk4", "forward-euler" | Systems panel, the integrator list; Störmer–Verlet greyed for a system whose H is not separable, its tooltip saying why | A10.7 to A10.9 |
| `set_system_frame(name, angular_velocity)`: turning coordinates | Systems panel: "Seen from a turntable turning at …" | A10.12 |
| `set_planet("earth", turning=True, latitude=φ)` (re-opening of Tier 5) | Environment panel, the planet's group: "The planet turns", "Latitude" | A5.30 |
| `set_lagrangian_sign(name, sign)` | Systems panel, under What if: "L = T + U" | A10.1 |
| `set_gravitation_exponent(n)` (re-opening of Tier 5) | Environment panel, gravitation's group, under What if | A5.29, A10.16 |
| `add_twin(name, of, coordinate, offset)` | Systems panel: "Add a twin 10⁻⁹ rad apart", the offset editable | A10.20 |
| `add_phase_cloud(name, system, centre, spread, count)` | Phase view: drag a disc of states | A10.19 |
| `add_section(name, system, coordinate, value, upward=True)` | Section view: the coordinate and the value that define it | A10.14 |
| `watch_crossing(system, coordinate, value)` | Watches menu: "when θ₁ crosses 0" | |

### Readings

`readings.systems(scene)`: each system's coordinates, velocities and momenta, H or Jacobi's integral with
its range, the integrator's declared error and the last step's symplectic defect. `readings.symmetries(scene)`, the
Noether table: each symmetry checked, whether exactly (by L's form) or as evidence at the states checked, its charge,
and whether it is kept. `readings.phase(scene, name)`: H on a grid of (q, p) computed by the simulation for the
contours, the trajectory, each cloud and its area with its estimate. `readings.section(scene, name)`: the section's
points with their windows. `readings.twins(scene)`: the separation, the Lyapunov estimate in each window, the horizon.
`readings.action(scene, name)`: S along the true path and along wiggled paths. `readings.evidence(scene, preset)`: the
measured rows of DATA.md, each with its verdict.

### Views

The plane view draws each system by its embedding: rods, bobs, a hoop, a cycloidal wire; Foucault's
pendulum seen from above, the swing's trace on the floor and a compass rose that turns with the ground. The phase view
plots q across and p up, with H's contours (level sets drawn by the view from the simulation's grid), the separatrix
marked, and each cloud with its area. The section view plots a section's points, coloured by the run's energy. The
twins graph plots log₁₀ of the separation against time, with the fitted slope and the horizon. Further graphs: H − H₀
for each integrator side by side (HAMILTONIAN_KEPT); the hoop's equilibrium angle against Ω, the pitchfork; the
effective potentials of the hoop and of Kapitza's pendulum; S(ε) for wiggled paths; the normal modes' shapes as bars.
The Noether table sits beside the Laws table. Dark text on white, as every view.

## Presets

Each preset is built by the Scene's public calls alone; every number below is computed from the formulas in this plan,
and each explainer quotes the run's own, with its range. A preset whose subject is measured carries `evidence` rows
(DATA.md).

### The spec's acceptance scenarios

| Key | Scene | What it shows, with the numbers to check |
|---|---|---|
| PENDULUM_LAGRANGE_AND_JOINT | a 1 m Lagrangian pendulum beside Tier 8's revolute pendulum, at 5° and at 90°, in the Earth's pull | at 5° both swing in 2.0059769 s (the AGM); at 90° in 2.3666091 s, the small-angle 2.0050222 s missing by 18%; the rod's tension from Lagrange's multiplier, m(ℓ θ̇² + g cos θ), agrees with the joint's force; the joint's violation and the energy each correction moves are read beside a Lagrangian pendulum that has neither; Fulcher and Davis's measured periods beside both, once read (D10.23) |
| DOUBLE_PENDULUM_TWINS | two double pendulums, 1 kg bobs on 1 m links, released at 120° and 120°, the twin's first angle 10⁻⁹ rad more | they move as one for seconds, then part: the plan's float run gives λ ≈ 1.29 s⁻¹ over 60 s and 1 rad of θ₂ apart at 14.87 s, the horizon 20.723/λ ≈ 16 s; each run's own declared range of θ₂ spans a full turn near the same moment; Shinbrot's measured 7.5 ± 1.5 s⁻¹ for his apparatus is quoted, and compared in SHINBROTS_PENDULUM |
| HAMILTONIAN_KEPT | a 1 m pendulum at 60°, stepped by forward Euler, RK4 and Störmer–Verlet at 1 ms for 10⁵ steps, and the same at 0.05 s as a "what if" | at 1 ms: Euler's H up 110% at 100 s; RK4 within 10⁻¹² of H₀; Verlet within 2.25 × 10⁻⁶, its band not growing. At 0.05 s: Euler over the top at 4.6 s; RK4 losing 1.43 × 10⁻⁴ of H₀ each 50 s, 1.43% at 5000 s; Verlet within 0.563%, the band not growing; each Verlet step's Jacobian checked symplectic |

### Inventive scenarios

| Key | One line, with its numbers |
|---|---|
| FOUCAULT_PANTHEON | Foucault's pendulum as it hung (D10.1): a 28 kg bob on 67 m at 48.8462° N on a turning Earth in its real pull. It swings in 16.4241 s, and its plane turns clockwise at 11.3251° an hour, a full turn in 31.788 h, with no Coriolis force typed: L in the ground's coordinates holds it. Set beside Foucault's "about 11.3°", a historical statement with no uncertainty. |
| FOUCAULT_BY_LATITUDE | One pendulum at the pole (15.0411° an hour), in Paris, at 26.9° S (6.8051° an hour, anticlockwise) and on the equator (none). The 26.9° S row is set beside 6.8 ± 0.3 ° an hour (D10.4): agrees. |
| AIRYS_OVAL | The Panthéon pendulum on a planet that does not turn, released into an oval of a = 3 m, b = 1 cm: its apses advance at 9.59 × 10⁻⁷ rad/s, (3/8) ω a b/L², with no Earth turning at all. On the turning Earth that adds 1.7% to the sine law: why Foucault's demonstrators release from rest (D10.6, D10.7). |
| EASTWARD_FALL | A ball dropped 20 m at Paris on the turning Earth lands 1.29 mm east of the plumb line; one dropped 158.5 m at Freiberg, 27.6 mm. Coriolis's force from L. The historical shaft measurements wait to be traced (D10.24). |
| WIGGLED_PATHS | A 1 kg ball thrown up for 1 s, its path wiggled by ε sin(π t/τ): S rises by m π² ε²/(4τ), 0.024674 J s at 10 cm, a minimum. A 1 m pendulum's small swing over 1.5 s, wiggled the same way: S falls, since 1.5 s is past half a period (1.00251 s), a saddle. |
| BALL_FALLS_UP | A "what if": L = T + U. The ball released at rest rises at 9.82022 m/s²; the Laws table names A10.1; the explainer derives why the sign must be minus. |
| BRACHISTOCHRONE_RACE | Beads from rest down a cycloid and a straight wire to a point 1 m lower and π/2 m along: the cycloid arrives at 0.70888 s, the straight wire at 0.84034 s, the shortest path the slower. A rolling ball (k = 2/5) takes each × √(7/5): 0.83876 s and 0.99431 s, set beside Phelps's measured times once read (D10.10). |
| TAUTOCHRONE | Three beads released at three heights on one cycloid of radius 0.5 m reach the bottom together at 0.70888 s: in its arc length the bead is a linear oscillator, its error proven (Tier 9's bound). |
| GALILEO_AND_HUYGENS | A circular pendulum of 2 m beside Huygens's cycloidal pendulum of the same small-swing period, released at 10°, 45° and 90°: the circle's quarter swing takes 0.71023, 0.73722 and 0.83672 s, the cycloid's 0.70888 s at every width. Galileo's claim (D10.13) beside Huygens's cheeks (D10.12). |
| BEAD_ON_A_SPINNING_HOOP | A hoop of 0.5 m spun up slowly: below 4.43175 rad/s the bead rests at the bottom; above, the bottom turns unstable and the bead climbs; at 6 rad/s it settles at 56.937° and swings about it at 5.0284 rad/s. Jacobi's integral is kept and the bead's energy is not: the motor works. |
| KAPITZA_PENDULUM | A 0.2 m pendulum whose pivot is shaken by 2 cm at 150 rad/s stands on its head and swings about the top at 8.0117 rad/s (Kapitza's average: 7.9623); slowed below 99.31 rad/s (the average: 99.097) it falls. |
| LIOUVILLE_BLOB | A disc of pendulum states in phase space: under Störmer–Verlet it shears into a filament and keeps its area within the estimate; under forward Euler at ω h = 0.1 the area grows by 1.01 each step, 20 959 times in 1000 steps. The cloud's size is question Q6. |
| INVERSE_CUBE_UNIVERSE | Gravitation as r⁻ⁿ: at n = 2 the ellipse closes; at n = 2.1 its axis turns 19.474° an orbit, a rosette; at n = 3 a circular orbit nudged by 1% spirals into the sun or away (Cotes's spirals). Bertrand's theorem (D10.16), and why the Solar System's orbits nearly close. |
| ECCENTRICITY_ARROW | The Kepler ellipse with its eccentricity vector drawn at the focus: fixed at n = 2, its bracket with H agreeing with zero; turning at n = 2.1, its bracket surely nonzero. The hidden symmetry made visible (D10.17). |
| HALLS_EXPONENT | Mercury about the Sun for a century under Hall's 2.00000016 (D10.15): its perihelion turns 0.10480″ an orbit, 43.51″ in 415.2 orbits, the excess Newcomb found. The Moon under the same law: its perigee 137.54″ a century beyond the inverse square's, which lunar theory ruled out. |
| NEWTONS_MOON | Newton's reading of the Moon's apse (D10.14): an orbit whose apse advances 3°3′ a revolution has, for a nearly circular orbit, n = 2.01673; Newton printed 2 4/243. The run shows the rosette for each. |
| DOUBLE_PENDULUM_SECTION | Poincaré sections of the double pendulum at the energies of releases from 10°, 60°, 90° and 120°: closed curves giving way to a scattered sea. |
| TRIPLE_PENDULUM | Three 1 kg bobs on 1 m links, built in three lines of embedding: normal modes 2.02064, 4.74661 and 7.85930 rad/s, released in the slowest and then from 90°. |
| SPRING_PENDULUM | A bob on a spring 1 m long at rest (natural length 0.75 m), its bounce at twice its swing, 6.26745 against 3.13372 rad/s: started bouncing, it trades its bounce for a swing and back. |
| SWING_PUMPED | A 2.5 m swing whose rider squats by 5% at each end and stands at the bottom: each half swing raises 1 − cos θ by 1.16635, 10° growing to 10.80°, 11.67°, 12.61°. L depends on t, and the Noether table shows the energy function unpromised. |
| MERRY_GO_ROUND_IN_ITS_OWN_FRAME | Tier 8's merry-go-round pendulum (a 0.5 m rope on a 2 m disc turning at 1 rad/s) as a Lagrangian in turning coordinates: the centrifugal term is its gravity, ω² R; small swings take π s, a 5° swing 3.14309 s. |
| HYPERION_TUMBLES | Saturn's moon Hyperion in the planar spin-orbit model, ω₀ = 0.89, e = 0.1042 (D10.20): its section at each periapse passage shows a chaotic sea around the synchronous spin, and a twin parts within orbits. Set beside Wisdom's prediction and Klavetter's lightcurves, once read. |
| HENON_HEILES | A star in Hénon and Heiles's galactic potential: sections at E = 1/12, 1/8 and 1/6, regular curves dissolving (D10.26, untraced: the energies are the classic ones, from memory). |
| SLINKY_BOTTOM_WAITS | A slinky of 40 turns, 0.2 kg, stiffness 1 N/m (chosen), as 40 coordinates in the Earth's pull: let go, its bottom does not move until the front arrives at √(M/(3k)) = 0.2582 s, beside a massless spring whose bottom moves at once. Cross and Wheatland filmed about 0.3 s for real slinkies (D10.22). The lesson's model of finite propagation. |
| SHINBROTS_PENDULUM | Once D10.8's apparatus is read: two physical pendulums with Shinbrot's arms, released as he released them, twins 10⁻⁹ rad apart; the engine's λ with its spread beside the measured 7.5 ± 1.5 s⁻¹. |

## The lesson: a chapter of the book

The owner asked for the lessons as a rigorous, richly illustrated, interactive book, from the undergraduate to the
graduate level. Tier 10's chapter is `docs/tier_notes/tier10.md`, in STYLE.md's structure, with its figures drawn from
the engine's numbers and its applets in the guide pages.

### The story

A double pendulum built from joints drifts at its joints, and its equations, written force by force,
take a page that a third link would triple. A pendulum hung in the Panthéon in 1851 turned its plane 11.3° an hour with
no force anyone could point to. The question: is there one rule from which every motion follows, in whatever
coordinates suit it, and what does that rule say a body cannot do?

### Sections, each earned (why it must be so, what if, the numbers)

1. "One function in place of forces" covers the action, its stationary path, why L = T − U (and the ball that falls up),
   stationary and least, the wiggled paths.
2. "Coordinates of your choosing" shows that constraints drop out; turning coordinates bring Coriolis and the centrifugal pull;
   Foucault's sine law as a solid angle; Airy's oval; the eastward fall.
3. "Symmetry and what it keeps" covers Noether's theorem, proved in three lines; the table of every symmetry the tiers met;
   Jacobi's integral on the spinning hoop; the swing that gains energy because its L knows the time.
4. "Phase space" covers the Hamiltonian; Liouville's theorem from a symmetric Hessian; the blob that keeps its area; why
   symplectic steps keep H in a band and RK4's error grows.
5. "Order and chaos" covers the double pendulum's twins, the Lyapunov exponent, the horizon; Poincaré's sections;
   Hyperion; the Solar System's 5 million years.
6. "Orbits that close" covers Bertrand's theorem, the eccentricity vector and its hidden symmetry, Newton's Moon, Hall's
   exponent for Mercury.
7. "Quickest descent and equal time" covers Bernoulli's challenge and his light; Huygens's cycloid; Galileo's claim set
   against both.
8. "Stability made by motion" covers the hoop's pitchfork and Kapitza's pendulum standing on its head.
9. "What a Lagrangian of particles cannot hold" covers action at once; why a delay needs a field's coordinates; the slinky's
   bottom waiting; the step to 11c.
10. "The edge" covers two charged pith balls hang straight down, and no U(q) bends a path by its velocity: the trigger to
    leave.

### Figures, drawn from runs by a script (`tools/build_guide.py`'s pattern; assets are local files)

| Figure | From |
|---|---|
| S(ε) for the thrown ball and for the pendulum past half a period: a parabola and a saddle | WIGGLED_PATHS |
| The cycloid, the line and the circle with the three beads' positions at equal times | BRACHISTOCHRONE_RACE, GALILEO_AND_HUYGENS |
| Foucault's trace on the Panthéon's floor over an hour, and the rate against latitude with the measured points | FOUCAULT_PANTHEON, FOUCAULT_BY_LATITUDE |
| The latitude's cone of the vertical over a day, its solid angle 2π(1 − sin φ) | computed |
| The pendulum's phase portrait with its separatrix, and the blob's filament at 0, 250, 500, 1000 steps | LIOUVILLE_BLOB |
| H − H₀ for forward Euler, RK4 and Störmer–Verlet on one graph, at 1 ms and at 0.05 s | HAMILTONIAN_KEPT |
| The twins' log-separation against time, its slope and the horizon | DOUBLE_PENDULUM_TWINS |
| Poincaré sections at four energies | DOUBLE_PENDULUM_SECTION |
| Rosettes at n = 2, 2.1, 2.5 and 3, and the eccentricity vector's direction against time | INVERSE_CUBE_UNIVERSE, ECCENTRICITY_ARROW |
| The hoop's pitchfork: equilibrium angle against Ω | BEAD_ON_A_SPINNING_HOOP |
| Kapitza's effective potential at 80, 99 and 150 rad/s | KAPITZA_PENDULUM |
| The slinky's turns against time, the front and the still bottom | SLINKY_BOTTOM_WAITS |
| The difference quotient's error against h, the "V", beside the dual's exact derivative | the guide's computation |

### Applets (in the guide pages, with `applets.js` as the existing pages use; each applet's numbers at its default settings are checked against the engine's by the guide's build test)

- In "Draw a path", drag the control points of a thrown ball's path; S updates; the true path's S is marked; switch to the
  oscillator and pass half a period to see the saddle.
- In "Phase plane", click to start a pendulum; drag a blob of states; choose the integrator; read the area.
- In "Foucault at any latitude", a slider for φ; the rate, the turn's period and the cone's solid angle.
- In "Bertrand's rosettes", a slider for n; the orbit and the angle from perihelion to aphelion.
- In "The race", drag the end point; the cycloid's, the line's and the circle's times.
- In "The difference quotient's V", a slider for h; the error of (L(q + h) − L(q − h))/(2h) on a log scale, the dual's
  derivative beside it.

### Guide page

`docs/guide/pages/tier10_least_action.html`, "The action, its stationary path, and Noether's
quantities": the wiggled paths and the saddle; the Euler–Lagrange equations of the double pendulum derived by nested
duals, every seed shown; the difference quotient's error as a "what if"; Noether's three-line proof worked on the hoop;
a step's Jacobian and its symplectic defect under three integrators, as a table. A second page, if the owner wants the
phase-space material on its own (question Q11): `docs/guide/pages/tier10_phase_space.html`, "Phase space, symplectic
steps and the horizon".

### Notes and walkthrough

`docs/tier_notes/tier10.md` (the story, each law's why, what if and numbers, then the
reference material: assumptions, measured results, the register, what was left out, departures from the spec, the
trigger to leave, the concept-to-code table, the literature); `docs/walkthrough/tier10.md`, preset by preset, every
number worked by hand beside the sandbox's.

### Literature

† marks what was checked while this plan was written; the rest is checked when the notes are written.

- MIT 8.223, Classical Mechanics II, January IAP 2017 (Prof. Matthew Evans†; typed student notes, those for Lectures
  7, 9 and 12 not posted†): Lec. 1 introduction and 8.01 refresher†; 2 building up to the principle of least action†;
  3 the principle and the Lagrangian workflow†; 4 the mechanics of Lagrangians†; 5 a full example and the conservation
  of energy†; 6 the conservation of momentum and the centre of mass†; 8 Kepler's laws†; 10 oscillators†; 14 tricky
  potentials†; 15 introduction to Hamiltonian mechanics†; 16 Poisson brackets†; 17 canonical transforms†;
  18 connections†; the course's external resource "When action is not least"†.
- MIT 8.09, Classical Mechanics III, Fall 2014, lecture notes by chapter: 1 a review of analytical mechanics†;
  2 rigid body dynamics†; 3 vibrations and oscillations†; 4 canonical transformations, Hamilton–Jacobi and action-angle
  variables; 5 perturbation theory; 7 chaos and nonlinear dynamics (the instructor and Chapters 4 to 7 from memory).
- L. Susskind, *Classical Mechanics*, Stanford, Fall 2011 (theoreticalminimum.com): Lec. 3, 10 October 2011†, the
  Lagrangian, least action, the Euler–Lagrange equations; 4, 17 October†, symmetry and conservation laws; 5† the
  Hamiltonian; 6† Hamilton's equations; 7, 7 November†, the flow in phase space, Liouville's theorem; 8, 14 November†,
  Poisson brackets, angular momentum and symmetries; 9, 21 November†, electric and magnetic forces (a charge's
  Lagrangian: the trigger to leave); 10, 28 November†, particles and fields. The book, L. Susskind and G. Hrabovsky,
  *The Theoretical Minimum* (2013), Lectures 6 to 11†.
- L. Susskind, *Special Relativity and Classical Field Theory* (2012), Lec. 9, the Lagrangian for Maxwell's equations
  (the overview's †): the finite-propagation section's pointer.
- L. D. Landau and E. M. Lifshitz, *Mechanics*, 3rd ed.: §2 least action; §§3–4 Galileo's principle and the free
  particle's L; §§6–9 conservation laws; §§14–15 the central field and Kepler; §27 parametric resonance; §30 a rapidly
  oscillating field; §§40–46 Hamilton's equations, Poisson brackets, canonical transformations, Liouville.
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 19, the principle of least
  action.
- H. Goldstein, C. Poole and J. Safko, *Classical Mechanics*, 3rd ed. (2002): ch. 2 (variational principles, the
  brachistochrone), 3 (the central force, Bertrand's theorem, the Laplace–Runge–Lenz vector), 8 and 9 (Hamilton's
  equations, canonical transformations, Liouville), 11 (chaos). V. I. Arnold, *Mathematical Methods of Classical
  Mechanics*, 2nd ed. (1989), ch. 3, 4, 8, 9.
- E. Hairer, C. Lubich and G. Wanner, *Geometric Numerical Integration*, 2nd ed. (2006): ch. I (the pendulum and Kepler
  as examples), VI (symplectic integration, the implicit midpoint rule), IX (backward error analysis). R. Krawczyk
  (1969); R. E. Moore, R. B. Kearfott and M. J. Cloud (2009), ch. 8; G. Benettin, L. Galgani, A. Giorgilli and
  J.-M. Strelcyn, *Meccanica* 15, 9 (1980), Lyapunov exponents; G. J. Cooper (1987).
- History: the register D10.1 to D10.26; J.-L. Lagrange, *Mécanique analytique* (1788); W. R. Hamilton, "On a general
  method in dynamics", *Phil. Trans. R. Soc.* (1834, 1835); H. Poincaré, *Les méthodes nouvelles de la mécanique
  céleste* (1892–1899); C. G. Gray and E. F. Taylor (2007).
- Finite propagation: A. D. Fokker (1929); J. A. Wheeler and R. P. Feynman (1945, 1949†); D. G. Currie, T. F. Jordan
  and E. C. G. Sudarshan (1963)†; C. G. Darwin (1920)†.

## Commits, in order

Each commit starts from a failing test, written before the code, and carries CLAUDE.md's message. Roles as in the
overview: the engine (E), the simulation (S), the sandbox (V), the presets (P), the notes, walkthrough and guide (D),
and a data role (R). A re-opening of an earlier tier is its own commit, before the commit that needs it.

| # | Role | Commit title | The failing test or the check that opens it |
|---|---|---|---|
| 1 | P | `tier9: a double pendulum's joints leak` (Tier 9's last commit) | `tests/test_tier9_double_pendulum.py`, a strict expected failure, its docstring logging the drift measured under Tier 8's joints |
| 2 | R | `tier10: the measured data, each figure traced to its source` | `simulation/datasets/pendulums.py`, `chaos.py`, `apsides.py`, `descents.py`; a test that every figure has a `Source` with its table or page; what cannot be traced stays out, and the notes say so (Q12) |
| 3 | E | `tier5: dual numbers carry sines, cosines, exponentials and logarithms` | d sin u, d cos u, d exp u, d log u at two levels of nesting, each against its closed form within its range |
| 4 | E | `tier10: a system in generalized coordinates, its accelerations from L by nested duals` | the trigger passes: the double pendulum as a Lagrangian system with a hand-written T, Cholesky with interval pivots, RK4 at 1 ms for 20 s; the expected-failure marker removed in this commit; run time profiled (Q2) |
| 5 | E | `tier10: kinetic energy from an embedding` | the double pendulum's T from its two places equals the hand-written T within ranges; the triple pendulum in three lines |
| 6 | E | `tier10: Newton's equations are Euler–Lagrange in Cartesian coordinates` | two bodies in mutual gravitation: accelerations equal to Tier 5's World's within ranges, every step |
| 7 | E | `tier10: the Lagrangian pendulum beside Tier 8's joint pendulum` | the spec's first scenario: 2.0059769 s at 5° and 2.3666091 s at 90° within ranges; the rod's tension equal to the joint's force within ranges |
| 8 | E | `tier10: the Hamiltonian by the Legendre transform, and Störmer–Verlet with each step's Jacobian checked` | the spec's third scenario: the 60° pendulum at 0.05 s for 10⁵ steps keeps H in a band that does not grow; RK4 fails it |
| 9 | E | `tier10: a proven band for H under Störmer–Verlet in a linear system` | an oscillator's H̃ = p²/(2m) + ½ k (1 − (ω h/2)²) q² kept to rounding; H within (ω h)²/(4 − (ω h)²) of it |
| 10 | E | `tier10: the implicit midpoint rule, each step proven by the Krawczyk test` | the double pendulum's H kept in a band at 10⁵ steps; Störmer–Verlet refuses it (A10.9); a step whose box fails is halved or refused (Q4) |
| 11 | E | `tier10: equilibria and normal modes` | the trigger's 2.39845 rad/s and the triple pendulum's 2.02064, 4.74661, 7.85930 rad/s, proven brackets; Lindstedt's correction if the owner chooses it (Q3) |
| 12 | E | `tier10: Noether's charges, found and promised` | the hoop's Jacobi integral promised and kept while its energy is not; a central force's φ momentum promised; the pumped swing's energy function not promised |
| 13 | E | `tier10: central forces as r^-n, the eccentricity vector and Poisson brackets` | at n = 2.1 the axis turns 19.474° an orbit nearly circular; the bracket of the eccentricity vector with H agrees with zero at n = 2 and surely differs at 2.1 |
| 14 | E | `tier10: twins, the Lyapunov estimate and the horizon` | the spec's second scenario: twins 10⁻⁹ rad apart at 120° part, λ positive with its spread; at 10° λ near zero |
| 15 | E | `tier2: the frame is inertial; turning coordinates are a choice of coordinates` | A2.10's wording; a body at rest in the inertial frame, read in turning coordinates, breaks the first law until the Coriolis and centrifugal terms are counted |
| 16 | E | `tier10: turning coordinates and a turning planet's ground` | the Panthéon pendulum's plane turns at 11.3251° an hour within its range; a 20 m drop at Paris lands 1.29 mm east |
| 17 | E | `tier10: Poincaré sections` | a triangle of section points keeps its area after one return, within its estimate |
| 18 | E | `tier10: a cloud of states and its area` | under Störmer–Verlet the area holds for 1000 steps within its estimate; under forward Euler at ω h = 0.1 it grows by 1.01 a step |
| 19 | E | `tier10: the action of a path` | S(ε) − S₀ = m π² ε²/(4τ) for the thrown ball; the pendulum's S falls past half a period |
| 20 | E | `tier10: the catalogue of systems` | each entry builds and steps; the hoop's 4.43175 rad/s, the cycloid's 0.70888 s, Kapitza's 99.31 rad/s from Floquet's multiplier |
| 21 | E | `tier10: the engine's assumptions A10.1 to A10.16` | `tests/test_tier10_assumptions.py`, in the form of `tests/test_tier5_assumptions.py`, finds each enforcer citing its id |
| 22 | S | `tier5: a planet may turn` | A5.27 restated, A5.30 registered; `set_planet("earth", turning=True, latitude=…)`; the turning's bounds listed in the Assumptions panel of every ground preset |
| 23 | S | `tier5: a "what if" exponent for gravitation` | A5.29; the Laws table flags n ≠ 2 |
| 24 | S | `tier10: systems, twins, clouds and sections in the Scene` | each call of the Scene table, A10.17 to A10.21, the readings |
| 25 | S | `tier10: the laws a system keeps, from its symmetries` | the Noether table's rows in the laws registry (prerequisite P6); a broken promise flagged; interactions at once listed (A10.15) |
| 26 | V | `tier10: the Systems panel, the phase and section views, the twins' graph and the Noether table` | `tools/screenshot.py sandbox` on each acceptance preset; a bob dragged to a new start |
| 27 | P | `tier10: the spec's presets` | the three, each explainer's numbers read from runs (`tools/run_preset.py`) |
| 28 | P | `tier10: …`, two or three inventive presets a commit, Foucault's first | each with its explainer and, where measured, its evidence rows |
| 29 | D | `tier10: the notes`, `tier10: the walkthrough`, `tier10: a guide to least action` (and the phase-space page, Q11), the figures' script, the README's status | `tests/test_tier10_notes.py`; `tools/style.py scan` |
| 30 | V | `tier10: a Lagrangian typed in the sandbox` (decision D16) | a typed L for the spring pendulum gives the catalogue's accelerations within ranges; a parser of arithmetic, sin, cos, sqrt, exp and log over the named coordinates, with no `eval` |
| 31 | E | `tier10: two charged pith balls hang straight down` | 11a's trigger, a strict expected failure (below) |

## Risks

1. Run time. A Quantity addition costs 1.13 µs and a multiplication 2.03 µs (overview, P10), and a dual operation
   several of each. The double pendulum's accelerations take 11 evaluations of L, with T from the embedding three
   duals deep: some hundreds of Quantity operations each, a few milliseconds an acceleration, RK4's four a step. The
   trigger's 20 s at 1 ms is 20 000 steps: minutes, near the budget (D18). The implicit midpoint rule adds Newton's
   iterations and the Krawczyk test on a box. Mitigation: profile at commit 4; let a catalogue entry give M(q) and the
   other terms in closed form, checked against the duals in a test; replay the Jacobians in plain floats with one bound
   on their rounding, the pattern of decision D11 (Q2).
2. The Krawczyk test on wide boxes. F′ evaluated on a box overestimates through dependency and through the sines of
   wide angles; a box too wide fails the test and the step is refused. Mitigation: boxes ten times the last Newton
   correction; the mean-value form; Tier 9's reduction of angles by whole turns (Q4).
3. Large numbers on a turning planet. The Panthéon's pivot moves at 306 m/s with the Earth's surface while its bob
   swings at about 1 m/s, so the inertial T has a large constant part. The embedding is written about the pivot in the
   ground's frame, and the term m (Ω × R_pivot) · ẏ, a total time derivative, is dropped from L: the equations are
   unchanged and the rounding stays at the swing's scale.
4. The trigger's frequency (Q3): an exact solution misses the linear mode by 1.04 × 10⁻⁴.
5. Chaos and ranges. Past the horizon a chaotic run's declared ranges cover the whole motion, and Richardson's
   estimate says nothing more. The Laws table marks a run past its horizon, and the explainers say so.
6. Unverified data. Shinbrot's apparatus, Phelps's times, Fulcher and Davis's periods, Kamerlingh Onnes's rates,
   Salva and Salva's figures, the eastward fall, Bernoulli's modes, Hénon and Heiles's energies: until each is read,
   its preset runs on chosen figures, labelled, and its evidence rows are empty (Q12).
7. Applets that compute. The guide's applets compute in JavaScript, as the existing pages do; each applet's numbers
   at its default settings are checked against the engine's in the guide's build test, so a drift between the two is
   caught.
8. Words the architecture test reserves. The eccentricity vector is named so in code because the proposed 11b row
   holds `lenz`; a name that trips a later tier's word fails the architecture test when that row is added.
9. Scope. Hyperion and Hénon and Heiles's galaxy reach beyond the spec's mechanics; each enters as a catalogue
   system of two coordinates or one, with no new engine class.

## Decisions for the owner

| Id | Question | Recommendation |
|---|---|---|
| Q1 | Derivatives of L by nested duals where the spec says finite differences (overview, D4) | Duals: exact within ranges, and already in Tier 5; finite differences shown in the guide as a "what if" with their truncation and cancellation |
| Q2 | The run-time budget per preset (D18) | profile first (commit 4); closed forms for catalogue entries, checked against the duals; the trigger's run under 2 minutes |
| Q3 | The trigger's frequency check: an exact solution's slow mode at 2° is 2.39820 rad/s, 1.04 × 10⁻⁴ below the linear 2.39845 rad/s | compute Lindstedt's correction by duals four deep, so the linear mode's range carries it and Tier 9's test stays as written; the alternative re-opens Tier 9's test to a tolerance of 2 × 10⁻⁴ |
| Q4 | A step whose Krawczyk box fails | halve the step up to three times, each halving logged and its error declared; then refuse, naming A10.8 |
| Q5 | The symplectic check: every step (2n seeds a step) or every Nth | every step for one and two coordinates; every 100th for more, labelled so in the readings |
| Q6 | The cloud's size (the draft's 2000 states) | an adaptive boundary of 64 to 512 points for the area, and 200 interior points drawn |
| Q7 | A planet that turns (re-opening Tier 5): do the earlier ground presets widen their ranges by the turning's bounds, or name them? | name them in each ground preset's Assumptions panel with the bound, ranges unchanged: the scene's planet does not turn by choice; widening would change every ground preset's numbers |
| Q8 | Jacobi's sn as the pendulum's calculator at any amplitude (the draft's question 3) | no: the AGM period (Tier 8) and H's band validate the large-angle pendulum |
| Q9 | A force with a typed delay as a "what if" | at 11c, beside the retarded field, on 11c's recorded trajectories; Tier 10 shows the chain and the slinky |
| Q10 | Two corrections to the spec's text, as rule 8 asks: "H = T + U" holds only for coordinates fixed in an inertial frame; and the spec's first scenario says the constraint solver breaks down at large angles, where Tier 8's plan validates its one-link pendulum at 90° | accept both restatements in the notes' departures |
| Q11 | A second guide page, "Phase space, symplectic steps and the horizon" | yes: the phase-space material is the tier's hardest part after the action |
| Q12 | The data no search reached: D10.3, D10.5, D10.6, D10.8's apparatus, D10.10, D10.11, D10.14's text, D10.15's lunar test, D10.20's parameters, D10.22's slinkies, D10.23 to D10.26; and no measured double-pendulum mode frequency or Panthéon rate with an uncertainty | an agent with access to publishers and archive scans traces them before commit 2; for the double pendulum's modes, the owner's own measurement (a two-bar pendulum filmed at 240 frames a second, twenty releases, the protocol written as its source) |
| Q13 | The Lagrangian editor (overview, D16) | the catalogue first; the editor as the tier's last commit before the trigger to leave |
| Q14 | `eccentricity_vector` in code for the Laplace–Runge–Lenz vector | accept |
| Q15 | Hyperion and Hénon and Heiles, beyond the spec's mechanics | accept as inventive presets with no new engine class |

## The trigger to leave

`tests/test_tier10_charged_pith_balls.py`, the spec's trigger, in two tests written in Tier 10's vocabulary and failing
there; 11a's register traces the history (Coulomb's torsion balance of 1785, whose readings search summaries give as
separations of 36°, 18° and 8.5° under torsions of 36°, 144° and 575.5°).

- `test_two_charged_pith_balls_on_threads_hang_apart`. Two 1 g balls hang on 0.5 m threads from one point in the
  Earth's pull, each given 50 nC. Coulomb's law would push them apart until tan θ = F/(m g), with F = k q²/(2ℓ sin θ)²
  and k = 8.9875517923 × 10⁹ N m²/C²: each thread at 7.5499° from the vertical, the balls 0.13139 m apart, pushed by
  1.3016 mN. Tier 10 has no charge: `scene.set_charge(ball, …)` raises `AttributeError`, and every Tier 10 Lagrangian
  of the pair, built from the bodies' masses and the planet's pull, hangs them straight down.
- `test_two_particles_leaving_one_place_curve_to_opposite_sides`. In a uniform magnetic field two particles leaving
  one place with opposite velocities feel opposite forces, q v × B and −q v × B. In the scene's inertial frame, any
  Lagrangian of Tier 10, L = T − U(q, t) with T the bodies' kinetic energy, gives both the same force −∇U at the shared
  place, so both are pushed to the same side. Turning coordinates are the one place a Tier 10 L holds a term linear in
  the velocity, and there the Coriolis force does push opposite velocities to opposite sides, as a magnetic field would
  (Larmor's theorem). That term belongs to the coordinates: it vanishes in the inertial frame, and it is the same for
  every body whatever its charge. So the test is set in the inertial frame, and adds a second pair: two particles with
  equal velocities and opposite charges, which a magnetic field bends opposite ways and no turning of coordinates bends
  apart. A force that depends on a body's charge and velocity and does no work has no U(q, t): the test fails for every
  Tier 10 system.

11a adds charge, Coulomb's law and the Lorentz force, whose velocity-dependent part enters a Lagrangian as q v · A
(Susskind, Classical Mechanics, Lecture 9): a potential that depends on the velocity, the step past Tier 10's U(q, t).
