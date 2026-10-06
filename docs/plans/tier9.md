# Plan: Tier 9, oscillation and waves

Part of `docs/plans/tiers_8_to_13.md`. Package `engine/tier9_oscillation/`. Written on 2026-10-06 from the draft of
the same day, against the plan for Tier 8 (`docs/plans/tier8.md` on branch `wip/plan-tier8`; Tier 8 is planned and not
built), the engine as it stands (Tier 5's `World` and `Law` in `engine/tier5_gravitation/integrators.py`, Tier 6's
`reduced` in `engine/tier6_rotation/body.py`, Tier 1's series in `engine/tier1_vectors/angles.py`) and the
measured-data convention of `docs/DATA.md` (A0.40, `simulation/data.py`). The sections follow the overview's order. A
register of measured data, a section on finite propagation (the owner's thread: a push takes time to cross a body)
and the chapter of the book are added.

## In one paragraph

Tier 8's joint holds a block rigidly, and the bodies of Tiers 6 to 8 pass a push from one end to the other within the
step it is applied. A real block bounces on a spring, and a real slinky released from its top keeps its bottom still for
about 0.3 s, until the news of the release arrives (Cross and Wheatland, 2012). Tier 9 adds the spring as a force
between bodies, Hooke's law earned as the first term of any smooth potential near its minimum; linear damping and a
driving force; resonance and its counterfeit, self-excitation; coupled oscillators and their normal modes; a chain of
masses that carries a push at a finite speed, v = a√(k/m), the speed of sound of the continuum it approaches; and the
first field with a state of its own, a string on a grid, stepped on the scene's clock beside the bodies. With the
chain the engine can say what a rigid body is: the limit of an elastic body whose speed of sound is infinite. The
error of that limit is proven for a uniform bar, (2/3) a τ² for a steady push and Δv τ after a blow, τ the time sound
takes to cross the body. For every linear system the integrator's error is proven, by setting the step's matrix
beside the exact flow's; at a Courant number of exactly 1 the string's scheme is exact on its nodes. The linear model
is kept as the small-amplitude limit: every check of a finite swing against a linear formula carries the amplitude's
correction, exact by the arithmetic-geometric mean where the period has a closed form. The register sets
each law beside what was measured: Galileo's pendulums at 80°, Huygens's clocks, Kater's pendulum, the Tacoma Narrows
bridge, London's Millennium Bridge, the speed of sound in steel, aluminium and air, and the falling slinky.

## The trigger, against what was measured

### What Tier 8 does

**The block on a joint.** `tests/test_tier8_hung_from_a_spring.py::test_a_block_pulled_down_and_released_bounces_with_a_period_of_0_628_s`
is Tier 8's last commit (Tier 8's plan, commit 32), a strict expected failure written in Tier 8's vocabulary. A 1 kg
block hangs in the Earth's pull from a ceiling by a distance joint (`scene.add_distance_joint`), its length the length
at which a 100 N/m spring would hang the block: the spring's rest length plus the static stretch m g/k = 0.0982022 m,
with g = 9.82022 m/s². Pulled down 5 cm and released, the spring would carry the block through x(t) = −0.05 cos 10t m
about that place, with the period 2π√(m/k) = 0.62832 s. The test asserts that the block's height changes by more
than 4 cm within 0.32 s, half a period. The joint's projection puts the block back on the joint's circle at the first
step (Tier 8's plan, A8.7), and its height then changes by the joint's violation alone, which Tier 8's Joints panel
reads each step; the test's docstring logs that figure, measured, when Tier 8 runs. Soft constraints are forbidden at
Tier 8 (spec, Tier 8, "Explicitly forbidden"), so no Tier 8 call can make the block bounce.

**The push that crosses a body within one step (a second trigger, proposed).** Every body from Tier 6 on is rigid.
Tier 7's impulse at a contact point changes the whole body's velocity in the step it is applied (A7.5); Tier 8's
joints pass a pull along a chain of links within one solve. The owner's directive names the idealization: a rigid
body moves at once, as if its speed of sound were infinite. A second strict expected failure, written in Tier 8's
vocabulary, makes the idealization a failing test:
`tests/test_tier8_falling_chain.py::test_the_bottom_of_a_hanging_chain_stays_still_until_the_release_reaches_it`.
Forty discs of 6.25 g (0.25 kg in all) hang from a fixed point, each joined to the next by a distance joint, at the
heights the turns of an ideal slinky of 0.25 kg and 1 N/m would have: from 0 to 1.2275 m above the bottom disc,
spaced as the hanging spring's stretch, (i m g)/(39 k) for the i-th gap from the bottom. At t = 0 the top joint is
removed. A chain of rigid links in free fall carries no tension, so every disc falls at g from the first step: the
bottom disc has dropped 1 mm at 14.27 ms, 12.28 mm at 0.05 s and 0.409 m at 0.2887 s. The test asserts that the bottom
disc stays within 1 mm of its place for 0.25 s, as an elastic chain's bottom does (the ideal slinky's collapse time is
√(M/(3k)) = 0.2887 s, derived below) and as a real slinky's does (D9.18). Under Tier 8 it fails at the step after
14.27 ms. Whether to add this second trigger is decision Q4.

### What nature does: the register of measured data

Every figure below is named with its exact source. "Verified" says what was checked while this plan was written, on
2026-10-06, with web search alone. Every fetch the session tried (arXiv, the publishers, the University of Sydney,
the AIP's servers, a handbook reprint, an early-modern text archive) was blocked by the environment's egress policy,
and the session's search budget ran out before every lead was followed (who measured the sound speed Newton set
beside his prediction, Hooke's own weights, the slinkies' table). A figure marked unverified stays out of
`simulation/datasets/` until it is checked against the printed source (DATA.md: a number that cannot be traced to a
source is left out).

| Id | Figure or claim, as the source gives it | Source | Uncertainty stated | Verified | Used by |
|---|---|---|---|---|---|
| D9.1 | Pendulums of one length swing in equal times whatever their arcs, the "admirable property" | G. Galileo to Guidobaldo del Monte, Padua, 29 November 1602 | (a claim) | the letter, its date and its claim, from search summaries drawing on the Museo Galileo | the lesson's story |
| D9.2 | Two pendulums of one length, one swinging through arcs of more than 80°, the other through a few degrees, keep the same count, differing by no whole swing and no part of one | G. Galileo, *Discorsi e dimostrazioni matematiche intorno a due nuove scienze* (Leiden, 1638), First Day; S. Drake, "New light on a Galilean claim about pendulums", *Isis* 66, 92–95 (1975), who sets an 80° swing beside a 2° one; R. Ariotti, "Galileo on the isochrony of the pendulum", *Isis* 59 (1968) | none | the claim, its angles and the two papers, from search summaries; the page and the wording of the *Discorsi* unverified | GALILEO_AT_EIGHTY_DEGREES |
| D9.3 | A replication: pendulums started at 80° and 10° kept the same count through 30 swings, which took 1¾ minutes | a search summary whose source was not identified | none | **unverified** | none until traced |
| D9.4 | Galileo's pendulum experiments repeated in 2006 with an apparatus close to the one he describes, with computer models and the texts | P. Palmieri, "A phenomenology of Galileo's experiments with pendulums", *Brit. J. Hist. Sci.* 42(4), 479–513 (2009) | to read | the paper and its method, from search summaries; its counts and amplitudes unverified | the lesson |
| D9.5 | Two pendulum clocks hung from one beam fall into opposite step; disturbed, they return to it, within about half an hour; "an odd kind of sympathy" | C. Huygens to his father Constantijn, 26 February 1665; to R. Moray for the Royal Society, 27 February 1665 (*Œuvres complètes*, vol. V, *Correspondance 1664–1665*) | none | the letters, their dates, the phrase and the opposite step, from search summaries; the half hour from one summary | HUYGENS_CLOCKS |
| D9.6 | A replica of the pair, the clocks on a platform on wheels free to roll along a track, the swings recorded by lasers: the opposite step, for the most part, and the same step not | M. Bennett, M. F. Schatz, H. Rockwood and K. Wiesenfeld, "Huygens's clocks", *Proc. R. Soc. Lond. A* 458, 563–579 (2002) | to read | the paper and its apparatus, from search summaries and a Georgia Tech release; its rates and times unverified | HUYGENS_CLOCKS |
| D9.7 | The pendulum beating seconds at London: 39.13929 inches of Sir George Shuckburgh Evelyn's standard scale | H. Kater, "An account of experiments for determining the length of the pendulum vibrating seconds in the latitude of London", *Phil. Trans. R. Soc.* 108, 33–102 (1818), read 29 January 1818 | to read | the figure, the scale and the paper, from two search summaries | KATERS_PENDULUM, once the scale's inch is traced |
| D9.8 | The same pendulum in a vacuum, at sea level, at 62 °F: 39.13858 inches from knife edge to knife edge | Kater (1818), as quoted in "Gravitational conundrum: confusing clock-rate measurements on the 'First Fleet' from England to Australia", arXiv 2211.11441 (2022) | none seen | the figure from a search summary of that paper; which of D9.7 and D9.8 is Kater's final reduced figure **unverified**; E. Sabine (1829) and F. Baily (1832) later corrected the reduction to a vacuum | the lesson, once traced |
| D9.9 | Tacoma Narrows, 7 November 1940: the last oscillations twisted at 12 cycles a minute, a period of 5 s (0.2 Hz), timed by stopwatch | F. B. Farquharson (published 1949), as cited by D. W. Olson, S. F. Wolf and J. M. Hook, "The Tacoma Narrows Bridge collapse", *Physics Today* 68(11), 64 (2015) | none | the figures and their attribution from search summaries of Olson et al. and of other secondary sources; Farquharson's report unread | TACOMA_TWIST |
| D9.10 | The same morning: wind of 38 mph early, 42 mph (19 m/s) by 10:00; the vertical waves turned to twisting a few minutes after 10:00; about 700 cycles of twist in the hour before the fall; a 600 ft length of deck fell at 11:02 | the same, and secondary summaries | none | from search summaries | TACOMA_TWIST |
| D9.11 | Vertical waves before the twist at 36 to 38 cycles a minute (0.60 to 0.63 Hz) | Olson et al. (2015), as summarised | none | **unverified**: one summary printed "cycles per second" beside "0.60–0.63 Hz" | none until traced |
| D9.12 | Vortices shed by a 42 mph wind at about 1 Hz, far from the 0.2 Hz twist; the twist was a self-excited oscillation whose growth rose with the wind, and no resonance | K. Y. Billah and R. H. Scanlan, "Resonance, Tacoma Narrows bridge failure, and undergraduate physics textbooks", *Am. J. Phys.* 59(2), 118–124 (1991) | (the 1 Hz is an estimate from a Strouhal number) | the figures and the argument, from search summaries | TACOMA_TWIST; the lesson |
| D9.13 | London's Millennium Bridge, opened 10 June 2000, swayed sideways under its crowds. First lateral modes: 0.49 Hz (central span), 0.77 Hz (south span), 1.05 Hz (north span). Any bridge with a lateral frequency below about 1.3 Hz is at risk under enough walkers. 37 viscous dampers and 52 inertial dampers were fitted from May 2001 to January 2002; the bridge reopened on 22 February 2002 | P. Dallard, A. J. Fitzpatrick, A. Flint, S. Le Bourva, A. Low, R. M. Ridsdill Smith and M. Willford, "The London Millennium Footbridge", *The Structural Engineer* 79(22) (2001); S. H. Strogatz, D. M. Abrams, A. McRobie, B. Eckhardt and E. Ott, "Crowd synchrony on the Millennium Bridge", *Nature* 438, 43–44 (2005) | none seen | the frequencies, dates and dampers from a search summary of an encyclopaedia citing Dallard et al.; the 1.3 Hz from the paper's abstract; Dallard's pages, modal masses, damping ratios and force per walker **unverified** | MILLENNIUM_BRIDGE_CROWD |
| D9.14 | A critical crowd of 160 to 180 walkers, above which they fall into step with the deck | a later paper's summary of the Millennium Bridge's tests | none | **unverified** at the source | the lesson, once traced |
| D9.15 | Speeds of sound at room temperature, in m/s, as plane longitudinal (bulk), plane shear, and extensional in thin rods: rolled aluminium 6420, 3040, 5000; mild steel 5960, 3235, 5200; Armco iron 5960, 3240, 5200; stainless steel 347 5790, 3100, 5000 | the *CRC Handbook of Chemistry and Physics*, table "Speed of sound in various media" (51st edition, as reprinted by reference sites) | none printed | each row from search summaries of two reprints of the table; the edition and page **unverified** | STEEL_ROD_PUSHED, RIGID_LIMIT, the materials (A9.20) |
| D9.16 | Dry air at 0 °C and 101.325 kPa: 331.29 m/s, replacing the long-quoted 331.45 m/s; the maximum uncertainty about 200 ppm | G. S. K. Wong, "Speed of sound in standard air", *J. Acoust. Soc. Am.* 79(5), 1359–1366 (1986) | a maximum, 200 ppm | the figure, the conditions and the uncertainty, from the abstract as summarised | NEWTONS_SOUND_IN_AIR |
| D9.17 | The Paris Academy's measurement of 1738: 332 m/s | as summarised from an encyclopaedia's history; the figure in toises and the observers **unverified** | none | from a search summary | the lesson, once traced |
| D9.18 | A slinky hung from its top and released: its bottom stays at rest until the collapsing top reaches it; the collapse time is typically about 0.3 s | R. C. Cross and M. S. Wheatland, "Modeling a falling slinky", *Am. J. Phys.* 80(12), 1051–1060 (2012), arXiv 1208.4629; after M. G. Calkin, "Motion of a falling spring", *Am. J. Phys.* 61(3), 261–264 (1993) | to read from the paper's tables | the finding and the 0.3 s, from the abstract as summarised; the two slinkies' masses, stiffnesses and measured collapse times **unverified** | FALLING_SLINKY; the second trigger |
| D9.19 | Newton's prediction of the speed of sound in air, 979 ft/s, from the air's springiness under Boyle's law; the third edition raises it to 1142 ft/s by a correction for the "crassitude" of the air's particles | I. Newton, *Principia*, Book II, Props. 48–50 and the scholium (3rd ed., 1726) | none | the two figures and the correction from search summaries (MathPages; *Acoustics Today*, January 2009); the measurement Newton set beside them, and who made it, **unverified** | NEWTONS_SOUND_IN_AIR (Newton's prediction alone) |
| D9.20 | Newton's cradle: the line of balls breaks up at the first collision, small gaps opening between them, and over many swings all the balls come to move in phase; a simulation with a finite elastic response and viscoelastic losses agrees with measured velocities | S. Hutzler, G. Delaney, D. Weaire and F. MacLeod, "Rocking Newton's cradle", *Am. J. Phys.* 72(12), 1508–1516 (2004); F. Herrmann and P. Schmälzle, "Simple explanation of a well-known collision experiment", *Am. J. Phys.* 49(8), 761–764 (1981); E. J. Hinch and S. Saint-Jean, "The fragmentation of a line of balls by an impact", *Proc. R. Soc. Lond. A* 455 (1999) | to read | the findings from abstracts as summarised; the measured velocities **unverified** | SPRINGY_NEWTONS_CRADLE |
| D9.21 | Pendulum waves: 15 pendulums, a 60 s cycle, the longest swinging 51 times in it and each shorter one once more, the shortest 65 times | R. E. Berg, "Pendulum waves: a demonstration of wave motion using pendula", *Am. J. Phys.* 59(2), 186–187 (1991) | (a design) | from search summaries and Harvard's lecture-demonstration page | PENDULUM_WAVE |
| D9.22 | "Ut tensio sic vis": the power of a spring is in proportion to its stretch; published as an anagram in 1676, solved in 1678 | R. Hooke, *Lectures de Potentia Restitutiva, or of Spring* (London, 1678) | none | the statement and the dates from search summaries; Hooke's weights and extensions **unverified** | the lesson |
| D9.23 | A spring's own mass adds about a third of itself to the load it carries, measured on partial springs of n of N coils | Lord Rayleigh, *The Theory of Sound*, vol. 1 (1877) (section to verify); "Influence of the mass of the spring on its static and dynamic effects", *Am. J. Phys.* 47, 1076–1078 (1979) (authors Galloni and Kohen; initials unverified); "Effective mass of an oscillating spring", *The Physics Teacher* 45(2), 100 (2007) (authors and year read from a catalogue record) | to read | the third from search summaries; the measured periods **unverified** | MASSIVE_SPRING |
| D9.24 | A wine glass broken by sound, on camera | W. Lewin, MIT 8.03 Fall 2004, Lecture 10, "Exam 1 Review, Breaking Wine Glass with Sound" | none | the lecture's title, from a course listing; the glass's frequency and the sound's level **unverified** | WINE_GLASS_BREAKS |
| D9.25 | The trigger's state under Tier 8: the joint's violation, and the block's height for 0.32 s | this engine, Tier 8's commit 32 | the run's ranges | logged when Tier 8 runs | the trigger's docstring |

No measurement of a mass on a spring with a stated uncertainty was traced. D9.23's papers hold such data; tracing
them is part of commit 3 (decision Q15).

### What each model predicts beside the data

g = 9.82022 m/s², the engine's Earth at its ground, unless a row says otherwise. "Plain-float run" marks a number
computed while this plan was written by a short script outside the engine (forward integration in floats, no ranges);
each is read again from the engine's own run when the preset is built.

| What is observed | The older model | Tier 9's model | Measured | What the comparison says |
|---|---|---|---|---|
| Two 1 m pendulums released together at 80° and at 2° (Galileo, D9.2) | the harmonic oscillator, T₀ = 2π√(L/g) = 2.00502 s for both: no lag | the pendulum is an oscillator whose potential is no parabola. Tier 8's exact period gives 2.28070 s and 2.00518 s, a ratio of 1.13741: the wide one falls a whole swing behind after 7.28 swings while its amplitude holds | no difference of one swing over many (Galileo); D9.3 unverified | the claim fails as stated. Air drag shrinks the wide swing and slows the lag; how much, a preset reads from runs (GALILEO_AT_EIGHTY_DEGREES) |
| Huygens's two clocks on one beam (D9.5, D9.6) | two separate pendulums: each keeps its own rate; no locking | two pendulums on a cart held by a dashpot: the in-phase mode moves the cart and the dashpot damps it; the opposite-step mode leaves the cart still and keeps its energy. Any start decays to the opposite step | the opposite step, regained within about half an hour | the linear model gives which state survives; the escapements that keep real clocks swinging are outside it (Q3) |
| Kater's seconds pendulum in London (D9.7) | the engine's Earth, a sphere that does not turn: a seconds pendulum is g/π² = 0.994996 m long | — | 39.13929 in = 0.994138 m, if the inch is 25.4 mm: g = π² L = 9.81175 m/s², a figure for infinitely small arcs if Kater's reduction to them is confirmed (to verify; at 5° the arc alone changes g by 9.53 × 10⁻⁴) | the engine's Earth pulls 863 ppm too hard at London. The Earth turns (at 51.5° N the centrifugal term, ω² R cos² φ, is 0.0131 m/s² with the sidereal rate 7.292115 × 10⁻⁵ rad/s) and it is flattened; the engine's sphere has neither. The verdict in σ waits for Kater's uncertainty and the scale's inch |
| Tacoma Narrows' twist (D9.9, D9.12) | resonance: a drive at the 1 Hz vortex shedding on a 0.2 Hz mode holds the twist at 1/\|1 − 25\| = 1/24 of the drive's static twist, with no growth | self-excitation: a wind moment in step with the twist's rate, a damping below zero, grows the twist as e^(σt) at the mode's own 0.2 Hz | twist at 0.2 Hz, growing with the wind; 700 cycles in the hour before the fall | resonance fails on the frequency; self-excitation agrees in kind. Its rate σ needs the deck's aerodynamic coefficients, untraced: chosen in the preset |
| The Millennium Bridge's sway (D9.13, D9.14) | walkers who ignore the deck: sideways forces in random phases add as √N, and the sway grows smoothly with the crowd | walkers whose sideways push follows the deck's velocity: a damping −N c_w that cancels the deck's own at N_c = 2 ζ ω M/c_w; no sway below N_c, growth above | sway above a critical crowd, 160 to 180 (unverified) | the threshold's form agrees. Its number needs the span's modal mass M, damping ratio ζ and the force per walker c_w (Dallard et al., unverified): chosen until traced |
| A 1 m mild steel bar pushed at one end | rigid: the far end moves in the step the push begins | a chain of masses and springs whose continuum speed is the bar speed: the far end is still for τ = L/c = 192.31 µs | bar speed 5200 m/s (D9.15) | the chain is built from the bar speed itself; a prediction of the bar speed needs Young's modulus and the density, traced separately (Q15) |
| Sound in dry air at 0 °C (D9.16) | Newton's: the air's stiffness is its pressure (Boyle's law), v = √(p/ρ) = 280.016 m/s at 101.325 kPa and 1.29226 kg/m³ | Laplace's: the stiffness is γ p, γ = 7/5 for a gas of two-atom molecules: 331.320 m/s | 331.29 m/s, 200 ppm at most (Wong) | with the 200 ppm read as a rectangular bound (σ = 0.0383 m/s, Q6), Newton's disagrees by 1340 σ and Laplace's agrees, 0.78 σ apart. Why squeezing heats the air, and so stiffens it, is Tier 12's subject: the thread is noted there. The density uses the molar mass of dry air, 28.9647 g/mol (to trace) |
| The falling slinky's bottom (D9.18) | rigid (Tiers 6 to 8): it falls at once, ½ g t², 0.409 m by 0.2887 s | the ideal slinky (Calkin's model, a chain of zero rest length): still until t_c = √(M/(3k)) = 0.2887 s for M = 0.25 kg and k = 1 N/m (chosen); a plain-float chain of 40 masses: 0.2925 s | still until about 0.3 s | the comparison in σ waits for the paper's table (Q15) |
| Newton's cradle, three steel balls touching, one coming in at v₀ (D9.20) | rigid impulses (Tier 7): one ball out at v₀, or what the solver's order gives (Tier 8's NEWTONS_CRADLE) | springy balls (plain-float runs): with Hooke's contacts the three leave at (−0.130, 0.150, 0.980) v₀; with Hertz's, force ∝ compression^(3/2), at (−0.071, 0.076, 0.995) v₀ | the line breaks up at the first collision | agreement in kind; the measured velocities to read |
| The trigger's block on a 100 N/m spring | the joint: no bounce | Hooke's law: 0.62832 s. With the spring's own mass m_s = 0.1 kg, Rayleigh's third gives 0.638705 s and the exact chain 0.638772 s | the third, measured (D9.23, to read) | Rayleigh's third errs by μ²/45 in ω², μ = m_s/m, to leading order: 2.1 × 10⁻⁴ here |

### How the figures enter

Two datasets in `simulation/datasets/`, each figure a `measured()` or `quoted()` entry with its `Source` (citation,
table or page, URL), as `constants.py` does:

- `sound.py`, `SOUND`: D9.15's rows (each material's three speeds) and D9.16's air.
- `oscillators.py`, `OSCILLATORS`: D9.9's 12 cycles a minute, D9.13's three lateral frequencies, and Kater's length
  (D9.7) once the scale's inch is traced.

The rules of DATA.md apply, with three points the owner decides:

1. **Trailing zeros.** A handbook figure with no uncertainty enters through `quoted()`, half a unit of its last
   digit. "5200 m/s" has two readings: ±0.5 m/s, or ±50 m/s if its zeros only fill places. The CRC table prints its
   speeds to tens or hundreds; question Q7 proposes half a unit of the last nonzero digit for an integer that ends in
   zeros, flagged in the source's note.
2. **A maximum uncertainty.** Wong's 200 ppm is a bound, which DATA.md's two kinds (standard and probable) do not
   cover. The Guide to the Expression of Uncertainty in Measurement (JCGM 100:2008, §4.3.7) reads a bound a with no
   other knowledge as a rectangular distribution, σ = a/√3. Question Q6 proposes a third kind, "maximum", in
   `simulation.data.measured`: a logged re-opening of Tier 0's data convention (A0.40).
3. **Claims without figures.** Galileo's and Huygens's statements enter the lesson as statements, beside the models'
   predictions, and beside no σ.

A preset that names a real structure or material takes its figure from a dataset; every other parameter is "chosen"
and labelled so in the Springs panel and the explainer (A9.21).

## The physics, and why each law must be so

**Why Hooke's law is everywhere.** Any smooth potential U(x) with a minimum at x₀ has U′(x₀) = 0, and Taylor's
theorem with Lagrange's remainder gives U(x) = U(x₀) + ½ U″(x₀) δ² + (1/6) U‴(ξ) δ³, with δ = x − x₀ and ξ between x₀
and x. The force is −U′(x) = −U″(x₀) δ − ½ U‴(ξ′) δ²: near its minimum every potential is a parabola, and every force
is Hooke's, F = −k δ with k = U″(x₀), wrong by at most ½ max|U‴| δ² over the range the body visits. A pendulum
(U = m g L (1 − cos θ), so k = m g L in newton metres per radian), a molecule's bond, a ruler twanged on a desk and a
bridge's deck all oscillate for this one reason. Hooke found the law in springs and stated it as "ut tensio sic vis"
(D9.22); Taylor's series says why it holds for anything near rest, and where it ends.

The planet's pull is itself a spring. Along the vertical, g(r) = G M/r² changes by −2g/R a metre, so a body hung at
its rest point feels, beside its spring, a stiffness of −2 m g/R. For the trigger's 1 kg block that is
−3.08 × 10⁻⁶ N/m, a part in 3.2 × 10⁷ of the spring's 100 N/m, and it lengthens the period by 1.5 × 10⁻⁸ of itself.
The harmonic calculator in the planet's pull uses k − 2 m g/R and declares the pull's further variation over the
region visited, as A5.28 does for every stretch.

**Why the period does not depend on the amplitude, and when it does.** Under F = −k x, doubling the amplitude doubles
the force at every point of the path, so the motion through the doubled path is the same motion scaled:
x(t) = A cos(ωt + φ) with ω = √(k/m) for every A. The scaling holds for the parabola alone. Under F = −c x³ the force
at twice the distance is eight times larger, and the period halves when the amplitude doubles, T ∝ 1/A
(ANHARMONIC_CLOCK). A pendulum's potential flattens away from the bottom, U = m g L (θ²/2 − θ⁴/24 + …), so its period
lengthens with its amplitude: T/T₀ = 1 + θ₀²/16 + 11 θ₀⁴/3072 + …, exactly 2K(sin(θ₀/2))/π by Tier 8's
arithmetic-geometric mean. The ratio is 1.000076 at 2°, 1.001907 at 10°, 1.017409 at 30° and 1.137493 at 80°.

Galileo wrote in 1602 that pendulums of one length keep equal time whatever their arcs (D9.1), and in 1638 that a
swing of more than 80° keeps the count of a swing of a few degrees (D9.2). At 80° the claim fails by 13.7% a swing:
two 1 m pendulums released together at 80° and 2° part by a whole swing after 7.28 swings, if the wide one kept its
amplitude. Huygens found the curve on which the period does not change at all, the cycloid (*Horologium
Oscillatorium*, 1673): along it the potential is exactly ½ k s² in the arc length s. A bead held to a curve needs
generalized coordinates, so the cycloid's clock is a preset for Tier 10's plan (noted under decisions).

**The linear model is the small-amplitude limit, in every check.** Each frequency the linear model gives is the limit
of a finite swing's frequency as the amplitude goes to zero. A check that sets a run at a finite amplitude beside a
linear formula (T = 2π√(L/g), ω = √(k/m), a coupled mode) carries the difference in its range, or uses an amplitude
whose difference is bounded below the declared error and says so (A9.23, A9.24). Three cases arise:

1. *The law is exactly linear*: a spring along its own line (SPRING_AND_MASS, a chain's or a bar's longitudinal
   waves), a dashpot, a drive. No correction; in the planet's pull the pull's own variation is bounded by A5.28.
2. *The period has a closed form that the arithmetic-geometric mean computes with a proven range*: the pendulum,
   T = 4√(L/g) K(sin(θ₀/2)) (Tier 8); the cubic spring F = −k x − c x³, T = 4K(κ)/√(ω₀² + (c/m)A²) with
   κ² = (c/m)A²/(2(ω₀² + (c/m)A²)), and the pure cubic's T = 4K(1/√2)/(A√(c/m)) = 7.41630/(A√(c/m)); a deck turned
   against two edge springs that stay vertical, whose potential (k b²/8)(1 − cos 2θ) is a pendulum's in 2θ.
3. *Several coupled coordinates, or a spring whose stretch depends on the geometry* (coupled pendulums, Huygens's cart,
   the elastic pendulum, a spring pendulum): Lindstedt and Poincaré's method gives the correction as a term in the
   square of the amplitude. Tier 9 estimates it from two runs, at the amplitude and at half of it, since the
   correction scales as A²; Tier 10 computes Lindstedt's term by nested dual numbers with a proven range (Tier 10's
   plan, question Q3).

The sizes decide which checks need it. A pendulum's period is longer than the linear one by 1.90 × 10⁻⁵ of itself at
1°, 7.62 × 10⁻⁵ at 2° and 4.76 × 10⁻⁴ at 5°. Tier 10's plan computed the double pendulum's slow mode at 2° from an
exact solution as 2.39820 rad/s, 1.04 × 10⁻⁴ below the linear 2.39845 rad/s, which the trigger to leave must allow
for. Kater's g needs the factor (2K/π)², 1 + 9.53 × 10⁻⁴ at 5°: larger than the 863 ppm between the engine's Earth and
Kater's London, so KATERS_PENDULUM carries it exactly (Kater reduced his own periods to infinitely small arcs; his
reduction is to verify).

**Energy and the phase plane.** For F = −k x the energy E = ½ m v² + ½ k x² is kept, so the state (x, v) runs round an
ellipse of semi-axes A and ω A. In the plane of x and p = m v the ellipse encloses 2π E/ω, the oscillator's action.
Forward Euler multiplies that area by 1 + ω² dt² a step (Tier 5's climbing energy). Symplectic Euler and Verlet keep it
exactly, since each step's matrix has determinant 1 ((1 − h²) + h² for symplectic Euler, (1 − h²/2)² + h²(1 − h²/4) for
Verlet, h = ω dt), and so they run round a nearby ellipse. The phase plane is where Tier 10's Liouville theorem is
first seen.

**Damping.** A force against the velocity, −b v, takes energy at the rate b v². The motion m ẍ + b ẋ + k x = 0 has
solutions e^(λt) with λ² + 2γλ + ω₀² = 0, γ = b/(2m), so λ = −γ ± √(γ² − ω₀²):

- two complex roots when γ < ω₀: the swing decays inside the envelope e^(−γt) at ω_d = √(ω₀² − γ²);
- one double root when γ = ω₀: x = (A + B t) e^(−γt), the quickest return with no overshoot (critical damping);
- two real roots when γ > ω₀: a slow creep back, at the smaller rate γ − √(γ² − ω₀²).

The quality factor Q = ω₀/(2γ) is, for light damping, 2π times the energy stored over the energy lost in a cycle.
Linear damping is itself a model with a domain. A small sphere moving slowly through a liquid feels Stokes's drag,
6π η r v, linear in v. A pendulum's bob in air moves at a Reynolds number in the thousands and feels a drag near
½ ρ C A v²; its amplitude falls as A₀/(1 + c A₀ t), first faster than an exponential and later slower. A9.3 names the
linear model, and each preset's explainer says where it applies.

**Resonance.** A drive F₀ cos Ωt brings the motion to the steady state x = A cos(Ωt − δ) with
A = (F₀/m)/√((ω₀² − Ω²)² + (2γΩ)²) and tan δ = 2γΩ/(ω₀² − Ω²): in step below ω₀, a quarter cycle behind at ω₀,
opposite above. At Ω = ω₀ the drive is in step with the velocity, so every push adds energy: the power absorbed,
averaged over a cycle, peaks at F₀²/(4 m γ) and, for light damping, halves at Ω = ω₀ ± γ. With no damping the growth
follows from energy alone. Over a cycle of amplitude A the drive does work π F₀ A, so the energy ½ m ω₀² A² grows at
½ F₀ ω₀ A, and dA/dt = F₀/(2 m ω₀): 0.05 m a second for 1 N on 1 kg at 10 rad/s. Off resonance from rest,
x = (F₀/(m(ω₀² − Ω²)))(cos Ωt − cos ω₀t), beats whose size is bounded by 2F₀/(m|ω₀² − Ω²|).

**Self-excitation, resonance's counterfeit.** A force in step with the velocity, +c v, is a damping below zero: the
roots move to the right half of the plane, and the motion grows as e^((c/(2m) − γ)t) at the structure's own frequency,
from any small start, with no outside rhythm. Resonance needs a drive at the structure's frequency and grows linearly
with no damping, or levels off with it. Self-excitation needs a steady source that the motion itself gates, and grows
exponentially until something nonlinear stops it: a bowed violin string, a squealing brake and a flag in the wind are
of this kind. So was the Tacoma Narrows bridge. Its deck twisted at 0.2 Hz (D9.9), while the vortices the 42 mph wind
shed came at about 1 Hz (D9.12), and a 1 Hz drive on a 0.2 Hz mode holds the twist at 1/24 of the drive's static
twist. The wind fed the twist through the twist's own motion (Billah and Scanlan's self-excitation). The textbook story
of resonance fails on the frequency, and TACOMA_TWIST shows both models beside the measured 0.2 Hz.

**A crowd on a bridge.** A walker pushes the ground sideways once a stride, near 1 Hz, half the pace frequency. Dallard
et al. found the sideways force related to the deck's own movement (D9.13): to first order each walker adds a damping
below zero, −c_w, where c_w is the walker's force per unit of deck velocity. N walkers cancel the span's own damping,
2 ζ ω M for a span of modal mass M and damping ratio ζ, at N_c = 2 ζ ω M/c_w; beyond N_c any sway grows. Strogatz et
al. modelled each walker as a phase oscillator drawn toward the deck's rhythm, and found the sway and the walkers'
synchrony arising together at a critical crowd. The linear model is Tier 9's (MILLENNIUM_BRIDGE_CROWD); the phase
oscillators are a stretch (Q10).

**Normal modes, from symmetry.** Two equal pendulums joined by a spring are unchanged when the two are swapped. Under
that swap a motion is either symmetric (both swing together, the spring never stretched: ω₁ = √(g/L)) or
antisymmetric (they swing opposite, and the spring adds 2k/m: ω₂ = √(g/L + 2k/m)). Every small motion is a sum of the
two; at a finite amplitude each mode's frequency shifts by a term in the amplitude's square (case 3 above). When one pendulum starts alone the sum beats, and the swing passes from one pendulum to the other in
π/(ω₂ − ω₁). For 1 m pendulums of 1 kg and a 0.5 N/m spring, ω₁ = 3.13372 rad/s and ω₂ = 3.28941 rad/s, and the swing
has passed across at 20.18 s and is back at 40.36 s (COUPLED_PENDULUM_BEATS).

**Huygens's clocks, by the same symmetry.** Two equal pendulums hang from a cart that rolls on a level track, held to a
wall by a dashpot. Swapping the pendulums leaves the system as it was, so its motions split again into symmetric and
antisymmetric ones. In the antisymmetric motion the pendulums' pulls on the cart cancel, the cart stays still, the
dashpot does nothing, and the mode keeps its energy (less the pendulums' own losses). In the symmetric motion both
pendulums pull the cart the same way, the cart moves, and the dashpot takes energy every swing. Whatever the start,
the symmetric part dies first, and what remains is the opposite step Huygens saw (D9.5, D9.6). Real clocks keep
swinging because their escapements give each pendulum a kick a swing; a model with the kicks needs a nonlinear drive
(Q3).

**Waves, from Newton's second law.** In a chain of masses m joined by springs k at spacing a, each mass obeys
m ẍ_j = k(x_(j+1) − 2x_j + x_(j−1)). As a → 0 with k a and m/a held fixed, the right side becomes k a² ∂²x/∂s², and
the chain obeys the wave equation ∂²x/∂t² = v² ∂²x/∂s² with v = a√(k/m). Why that speed: k a is a force (newtons) and
m/a a mass per length (kilograms per metre), and the only speed the two make is the root of their ratio. Lagrange took
this road in 1759: he treated a string as N beads on a massless thread, solved the N equations exactly, and let N grow
(*Recherches sur la nature et la propagation du son*, *Miscellanea Taurinensia* I). Tier 9 follows him with a chain of
N masses whose normal modes are exact closed forms, which approach the string's as N grows. D'Alembert had found the
string's general solution, f(s − vt) + g(s + vt), in 1747.

**Why discreteness slows short waves, and why a crystal has a highest note.** A wave e^(i(qja − ωt)) solves the chain's
equation when ω = 2√(k/m) sin(qa/2). Long waves (qa ≪ 1) travel at a√(k/m); short ones slower, the group speed being
a√(k/m) cos(qa/2); and no wave oscillates faster than ω_max = 2√(k/m), where neighbouring masses move in opposite step.
Driven above ω_max, the chain answers with a motion that alternates in sign from mass to mass and dies away: the
ratio from one mass to the next is −e^(−κa), with cosh κa = 2(Ω/ω_max)² − 1. At 1.1 ω_max each mass moves 0.412 times
as far as the one before it (CHAIN_HIGHEST_NOTE). A crystal's atoms make such a chain, and its highest frequency of
vibration is this one.

**Why a pulse reflects upright from a free end, inverted from a fixed end, and partly from a junction.** At a fixed end
the displacement is always zero; the solution of the wave equation that keeps it zero is the incoming pulse plus an
inverted image arriving from beyond the end. At a free end the slope is always zero, and the image is upright. At a
junction of two chains each carries waves with an impedance, the force a travelling wave exerts per unit of velocity:
Z = k a/v = √(k m) for a chain, ρ A c for a bar. A pulse arriving from chain 1 is reflected with the amplitude
R = (Z₁ − Z₂)/(Z₁ + Z₂) and passed on with T = 2Z₁/(Z₁ + Z₂), and the energy is shared as R² + (Z₂/Z₁) T² = 1. From a
light chain into one four times as heavy (Z₂ = 2Z₁), a third of the pulse comes back inverted and 8/9 of the energy
goes on (TWO_ROPES). A fixed end is Z₂ → ∞ (R = −1) and a free end Z₂ → 0 (R = +1). The same algebra gives the light
reflected by glass at normal incidence in 11d, (n₁ − n₂)/(n₁ + n₂).

### A push takes time: the speed of sound and the rigid body

This is the owner's thread, and Tier 9 is where the delay of a mechanical force first becomes simulatable.

**The delay.** A push on one end of a chain reaches mass j after j a/v, and nothing reaches it sooner. A rigid body,
as Tiers 6 to 8 build it, passes the push to every point within the step: its speed of sound is infinite. Tier 9 can
simulate both, and so can say how far apart they are.

**The bar speed.** A thin bar of Young's modulus E and density ρ, cut into slices of length a and section A, is a
chain with k a = E A and m/a = ρ A, so its sound travels at v = √(E/ρ), the bar speed. In a wide solid the sideways
squeeze is resisted as well, and the bulk speed is higher: 5960 m/s against 5200 m/s for mild steel (D9.15). A chain
is a thin bar, and the presets take the bar speed.

**The rigid body as a limit, with its error proven.** For a uniform bar of length L and sound speed c, with τ = L/c
the time sound takes to cross it (derivations under *The mathematics*):

- pushed by a steady force at one end from rest, every point stays within (2/3) a τ² of the rigid body's motion,
  a = F/M, and its velocity within a τ;
- struck by a blow that gives it the velocity Δv, every point stays within Δv τ of the rigid body's motion; its
  velocity does not stay near the rigid one, and for a time τ after the blow a pulse of velocity crosses the bar.

As c → ∞ both bounds vanish: the rigid body is the limit, and the error of the limit is proven for a bar. Set beside
a step: the rigid body's error under a steady push, (2/3) a τ², is below forward Euler's own truncation, ½ a dt², when
τ < (√3/2) dt, so a body shorter than 0.87 c dt behaves rigidly within the integrator's error. At dt = 1 ms in mild
steel, c dt = 5.2 m: Tier 7's 0.4 m box takes τ = 76.9 µs to cross, 0.077 of a step. A 1 m steel bar pushed at
1000 m/s² (a 1 kg bar pushed with 1000 N) stays within 24.65 µm of the rigid motion, and its far end is still for
192.31 µs. A slinky is never rigid at any usable step.

**The falling slinky.** A slinky hung from its top stretches under its own weight: at a point with a mass fraction ξ
of the slinky below it, the tension is M g ξ. Released, the top falls and the turns collapse onto it, but below the
collapse front the tension is still exactly the weight below, so every turn there is in balance and stays still. The
bottom hangs motionless while the slinky's centre of mass falls at g, until the front arrives, after
t_c = √(M/(3k)) for an ideal slinky of mass M and stiffness k (derived below): 0.2887 s for 0.25 kg and 1 N/m, while
a rigid body's bottom would have fallen 0.409 m. Cross and Wheatland filmed real slinkies and found the bottom still
for the collapse time, typically about 0.3 s (D9.18). For a spring of zero rest length the transverse and longitudinal
waves travel at the same speed (a segment of length a carries the tension T = k a, which gives the transverse speed
√(T a/m) = a√(k/m), the longitudinal one), so a slinky's sideways shake and its release travel together.

**Newton's cradle of springy balls.** Two balls of equal mass exchange their velocities exactly, whatever the law of
their elastic contact: in one dimension, momentum and kinetic energy kept leave no other answer. Three or more balls in
contact do not: the push reaches the far ball as a wave whose tail drags the middle balls along, and the line breaks up
(D9.20). With Hooke's contacts three balls leave at (−0.130, 0.150, 0.980) v₀ (plain-float run). Two elastic spheres
press on each other with Hertz's law, a force proportional to the compression to the power 3/2 (H. Hertz, J. reine
angew. Math. 92, 156 (1882); to verify), which makes the pulse compact (V. F. Nesterenko's solitary wave, 1983; to
verify): with it the three leave at (−0.071, 0.076, 0.995) v₀, nearer the ideal (SPRINGY_NEWTONS_CRADLE).

**Which assumption this re-opens, and how the older model is kept.** No tier registers rigidity. The overview
(section 5.2) lists "a contact acts at once across a rigid body" (A4.5, A4.9, A7.5 to A7.10) as an implicit assumption
to be registered at 13b. Tier 9 is where it can first be relaxed by simulation, so Tier 9 registers it, as a
re-opening of Tier 6 (A6.14, "a rigid body passes a push across itself at once"), and gives it its limit; 13b then
adds that no sound speed may exceed c. CLAUDE.md, rule 8 asks for such a move to be said with its code-level reason:
Tier 9's chain is the first class in the engine that can carry a push at a finite speed, so the overview's row moves
from 13b to Tier 9. The older model is kept whole. Every rigid body stays rigid unless the scene builds it as a chain;
a body given a material declares its crossing time τ and adds the rigid limit's bound to its ranges (A9.14, A9.20); a
body with no material is flagged "speed of sound not given: rigid by assumption (A6.14)" in the Assumptions panel.

**Sound in air, and Newton's prediction.** The chain's law v = √(stiffness/inertia) holds in air as in steel. Newton
took the air's stiffness from Boyle's law, p V constant, so the stiffness is the pressure p, and found 979 ft/s
(D9.19); at 0 °C and 101.325 kPa the same reasoning gives √(p/ρ) = 280.02 m/s. A squeezed parcel of air warms, which
stiffens it by γ = c_p/c_v = 7/5 (Laplace, 1816): √(γp/ρ) = 331.32 m/s, against Wong's 331.29 m/s (D9.16). The wave
law was right; the stiffness was wrong. Why heat stiffens a gas is Tier 12's subject, so NEWTONS_SOUND_IN_AIR takes γ
as given and names the thread.

**What breaks without it.** A cubic spring: clocks that run fast when wound hard. No damping at resonance: the
amplitude grows until something breaks (WINE_GLASS_BREAKS). A damping below zero: a bridge that shakes itself apart in
a steady wind. A spring stiffer along x than along y: its pull no longer points at its anchor, and angular momentum is
lost (ANISOTROPIC_SPRING, the thread's rotation row). An infinite speed of sound: a slinky whose bottom falls at once,
and a cradle whose balls never part.

## The mathematics

**exp and log with proven ranges** (`functions.py`). exp by range reduction, x = n ln 2 + r with |r| ≤ ½ ln 2, its
Taylor series summed until the next term is below 10⁻²⁰, the remainder bounded by the next term over (1 − |r|), and
ln 2's own range carried n times; log by the series of atanh in (x − 1)/(x + 1). They are needed for e^(−γt), e^(σt)
and the decay of a wave above a chain's highest frequency.

**Closed forms** (`closed_form.py`), each a calculator for a stretch:

| Motion | Closed form |
|---|---|
| harmonic | x = x₀ cos ωt + (v₀/ω) sin ωt |
| under-damped | x = e^(−γt)(x₀ cos ω_d t + ((v₀ + γ x₀)/ω_d) sin ω_d t) |
| critical | x = e^(−γt)(x₀ + (v₀ + γ x₀) t) |
| over-damped | x = (x₀ λ₂ − v₀)/(λ₂ − λ₁) e^(λ₁t) + (v₀ − x₀ λ₁)/(λ₂ − λ₁) e^(λ₂t), λ₁,₂ = −γ ± √(γ² − ω₀²) |
| driven, steady | A cos(Ωt − δ), A and δ as above, plus the free motion that matches the start |
| driven at resonance, undamped | (F₀/(2 m ω₀)) t sin ω₀t plus the free motion |
| two coupled pendulums | the sum of the two modes, ω₁ = √(g/L), ω₂ = √(g/L + 2k/m) |
| a chain's normal modes | below |
| the ideal slinky | the bottom still until t_c = √(M/(3k)); the front's mass fraction ξ_f(t) from (1 − ξ_f) ξ_f dξ_f = −(k/M) t dt, below |
| a spring with mass | ω = β √(k/m_s) with β tan β = m_s/m (bisection with ranges), beside Rayleigh's √(k/(m + m_s/3)) |
| a cubic spring's period | T = 4K(κ)/√(ω₀² + (c/m)A²), κ² = (c/m)A²/(2(ω₀² + (c/m)A²)), K by the AGM (Tier 8's `elliptic`) |
| a twist against two vertical edge springs | the pendulum's period in 2θ: T = (2K(sin θ₀)/π) × 2π/ω₀ |
| a mode at finite amplitude (case 3) | the linear frequency, widened by the correction estimated from runs at A and A/2 (A9.23) |

The critical case must be computed as its own formula: the over-damped one divides by λ₂ − λ₁, whose range holds zero
near γ = ω₀. The calculator decides the regime on the range of γ − ω₀, and where that range holds zero it computes
both neighbouring formulas and declares the wider (A9.15).

**The chain's normal modes.** N masses, springs k, spacing a; the sines and cosines from Tier 1, reduced by whole
turns:

| Ends | Frequencies | Shapes (mass j = 1 … N) |
|---|---|---|
| both fixed | ω_n = 2√(k/m) sin(nπ/(2(N + 1))), n = 1 … N | sin(n j π/(N + 1)) |
| both free | ω_n = 2√(k/m) sin(nπ/(2N)), n = 0 … N − 1 | cos(n π (j − ½)/N) |
| fixed, then free | ω_n = 2√(k/m) sin((2n − 1)π/(2(2N + 1))), n = 1 … N | sin((2n − 1) j π/(2N + 1)) |

The shapes are orthogonal (for fixed ends, Σ_j sin(n j π/(N + 1)) sin(n′ j π/(N + 1)) = ½(N + 1) δ_nn′), so any state's
mode amplitudes are its projections (`chain.mode_amplitudes`), and the chain's calculator is the sum of the modes, each
a harmonic closed form: exact within its ranges.

**Dispersion and the long-wave limit.** ω = 2√(k/m) sin(qa/2), group speed a√(k/m) cos(qa/2). Since
1 − cos(qa/2) ≤ (qa)²/8, the group speed's relative error against the continuum's is at most (qa)²/8: proven, and the
window the chain's calculator gives a pulse's arrival.

**The string on a grid.** D'Alembert's solution f(s − vt) + g(s + vt); the leapfrog scheme
u_j^(n+1) = 2u_j^n − u_j^(n−1) + r²(u_(j+1)^n − 2u_j^n + u_(j−1)^n), with r = v dt/ds the Courant number. At r = 1 it
reads u_j^(n+1) + u_j^(n−1) = u_(j+1)^n + u_(j−1)^n. Every sampled solution satisfies it: in units where ds = v dt = 1,
u_j^n = f(j − n) + g(j + n), and both sides equal f(j − n − 1) + f(j − n + 1) + g(j + n + 1) + g(j + n − 1). The scheme
is a second-order recurrence, so a start taken from the exact solution gives the exact solution on the nodes for every
step. For a string plucked from rest the start is exact as well: u_j^1 = ½(u_(j+1)^0 + u_(j−1)^0), since u^(−1) = u^1
by time symmetry. Below r = 1 each Fourier mode e^(i(ks − ωt)) obeys sin(ω dt/2) = r sin(k ds/2): the scheme's phase
error, exact, mode by mode. At r = 1 the mode with k ds = π has a double root of its amplification polynomial,
(z + 1)² = 0, so an error in that mode grows linearly with the number of steps: the string's rounding radius grows by
at most one rounding a step, declared (A9.9).

**The chain under Verlet is the string.** Verlet's positions obey x^(n+1) − 2x^n + x^(n−1) = (dt²/m) F(x^n). For the
chain, F_j = k(x_(j+1) − 2x_j + x_(j−1)), so with dt = a/v (a the spacing), dt² k/m = 1 and Verlet's recurrence is
leapfrog's at r = 1, bit for bit. Verlet's phase error, which runs short waves fast, cancels the chain's dispersion,
which runs them slow, at this one step: the stepped chain carries the continuum's waves exactly on its masses. The same identity places Verlet's
stability limit for the chain, ω_max dt < 2 with ω_max = 2v/a, at dt < a/v: Courant, Friedrichs and Lewy's condition
(Math. Ann. 100, 32 (1928)). A test checks the identity (THE_EXACT_STEP).

**The proven bound for a linear system** (`linear.py`). Write a state as y = (x, v) and its energy norm
‖y‖_E = √(vᵀ M v + xᵀ K x). For M symmetric positive definite and K symmetric positive semidefinite, the generalized
eigenvectors split the motion into modes, and in each mode's coordinates (ω_i q_i, q̇_i) the energy norm is Euclidean.
The exact motion over a step, φ, keeps ‖·‖_E (rotates each mode); the three integrators act mode by mode, since each
uses M⁻¹K alone. Let Φ be one step. The global error obeys e_(n+1) = φ e_n + (Φ − φ) y_n, with y_n the run's own state,
so ‖e_(n+1)‖_E ≤ ‖e_n‖_E + ‖Φ − φ‖_E ‖y_n‖_E. Per mode, with h = ω dt ≤ 1, each entry of Φ − φ is an alternating
series with shrinking terms, bounded by its first, and the spectral norm by √(‖·‖₁ ‖·‖∞):

| Integrator | Φ − φ for one mode | ‖Φ − φ‖ ≤ |
|---|---|---|
| velocity Verlet | [[1 − h²/2 − cos h, h − sin h], [sin h − h + h³/4, 1 − h²/2 − cos h]], entries at most h⁴/24, h³/6, h³/12 + h⁵/120, h⁴/24 | (h³/6)(1 + h/4) |
| symplectic Euler | [[1 − h² − cos h, h − sin h], [sin h − h, 1 − cos h]], entries at most h²/2 + h⁴/24, h³/6, h³/6, h²/2 | (h²/2)(1 + h/3 + h²/12) |
| forward Euler | [[1 − cos h, h − sin h], [sin h − h, 1 − cos h]], entries at most h²/2, h³/6, h³/6, h²/2 | (h²/2)(1 + h/3) |

Each bound was checked against the exact spectral norm at a thousand values of h in (0, 1]: the largest ratio is
0.99975 for Verlet, 0.9999999 for symplectic Euler (tight at small h) and 0.99967 for forward Euler.

Each bound grows with h, so the system's bound is the bound at h = ω_max dt, with ω_max² ≤ max_i Σ_j |K_ij|/m_i
(Gershgorin's theorem on M⁻¹K; 4k/m for a chain, its exact supremum). A free system's zero modes (a free chain's
translation) are stepped exactly by all three integrators and are carried outside the norm. The draft's constant,
(ω dt)³/6 for Verlet, drops the h⁴/24 terms on the diagonal and is too small: at h = 0.1 the norm is 1.66791 × 10⁻⁴,
above h³/6 = 1.66667 × 10⁻⁴ and below (h³/6)(1 + h/4) = 1.70833 × 10⁻⁴.

With damping the modes split only when the damping matrix shares them (proportional damping). In general Φ and the
exact flow exp(hA) are computed as matrices with ranges, exp by its Taylor series with the remainder bounded by
‖hA‖^(p+1)/(p + 1)! × 1/(1 − ‖hA‖/(p + 2)), and ‖·‖_E taken through the Cholesky factor of the energy's matrix; the
exact flow of a damped system shrinks the energy (dE/dt = −vᵀ C v ≤ 0), so ‖exp(hA)‖_E ≤ 1 and the same sum bounds the
error. For a scene that does not change, both matrices are fixed and are computed once per step size. A drive adds a
local error of the scheme for a force that depends on time; its bound in terms of the drive's derivatives is derived in
the notes before the code (commit 11) and estimated by Richardson until then.

**The rigid limit, proven for a uniform bar.** Take a bar of length L, density ρ, section A, sound speed c, mass
M = ρ A L, free at both ends, at rest at t = 0, and its displacement u(s, t).

- *A steady push F at s = 0.* Write u = ½ a t² + φ(s) + w(s, t) with a = F/M. The quasi-static profile solves
  φ″ = a/c² with φ′(0) = −a L/c² (the end carries F) and φ′(L) = 0 (the far end is free):
  φ(s) = a((s − L)²/(2c²) − L²/(6c²)), its mean zero so that ½ a t² is the centre of mass's motion. Then w solves the
  wave equation with free ends, w(s, 0) = −φ(s) and w_t(s, 0) = 0, and d'Alembert's formula with the even, 2L-periodic
  extension Φ of −φ gives w = ½(Φ(s − ct) + Φ(s + ct)), so |w| ≤ max|φ| = a L²/(3c²). Hence
  |u − ½ a t²| ≤ 2a L²/(3c²) = (2/3) a τ², and |u_t − a t| ≤ c max|φ′| = a L/c = a τ.
- *A blow.* An impulse J at s = 0 gives the bar the velocity Δv = J/M as a whole. Write u = Δv t + w, where w starts
  at zero with the velocity (J/(ρA)) δ(s) − Δv. With ψ its even, 2L-periodic extension,
  w = (1/2c) ∫ from s − ct to s + ct of ψ. Over a period the deltas give 2J/(ρA) and the uniform part −2L Δv, which
  cancel; the running integral of ψ is a sawtooth whose values lie within ±J/(ρA), so |w| ≤ J/(ρAc) = Δv τ.
- *A chain under a steady push*, the engine's model. In the centre of mass's frame the springs' compressions s obey
  ½ k|s − δ|² + (internal kinetic energy) = ½ k|δ|², where δ_i = i m a/k, with a = F/M the acceleration, is the
  quasi-static compression of the spring that carries i masses. So |s| ≤ 2|δ|, each mass's velocity differs from a t
  by at most √(k|δ|²/m), and each pair of masses' distance changes by at most 2√(N − 1)|δ|, which tends to
  (2/√3) a τ² as N grows.

A plain-float run of a 1 m mild steel bar as 50 masses (c = 5200 m/s, a = 1000 m/s²) stays within 19.10 µm of the
rigid motion, inside the bar's 24.65 µm. Its velocity rings up to 0.280 m/s from the rigid one: above the bar's
a τ = 0.192 m/s, because the chain's short waves ring where the bar's do not, and below the chain's proven 0.789 m/s.
The far end first moves at 153 µs in that run, earlier than τ = 192.31 µs, by the chain's spreading of the front; the
watch on the far end reads it from the engine's run.

**The ideal slinky's collapse time.** Calkin's model: a spring of mass M, stiffness k and zero rest length, hung from
its top. With ξ the fraction of the mass below a point, the tension is M g ξ, the stretch of the slice dξ is
M g ξ dξ/k, so the height above the bottom is h(ξ) = M g ξ²/(2k), and the slinky is M g/(2k) long. After the release
the collapsed top is a lump at the front ξ_f, and the turns below the front are still. The only outside force is the
weight, so the lump's momentum is M g t: M(1 − ξ_f) dh(ξ_f)/dt = −M g t, that is (1 − ξ_f) ξ_f dξ_f = −(k/M) t dt.
Integrating from ξ_f = 1 at t = 0 to ξ_f = 0, the left side gives −1/6, and t_c² = M/(3k). The centre of mass, at
M g/(6k) above the bottom, falls by ½ g t_c² = M g/(6k) in the same time: a check. Near the top the front moves at the
linear wave speed √(k/M) in mass fraction a second; near the bottom it moves faster, since the lump arrives on turns
barely stretched, and each turn it gathers joins it inelastically. In a chain of N masses the masses that meet stick by
Tier 4's perfectly inelastic collision (A9.13). Plain-float chains give 0.2440 s for 10 masses, 0.2947 s for 20 and
0.2925 s for 40, against the continuum's 0.2887 s for M = 0.25 kg and k = 1 N/m.

**A spring with mass.** A spring of mass m_s and stiffness k, fixed at the top, carrying m at the bottom, is a bar with
c = L √(k/m_s). Its lowest frequency solves β tan β = μ, μ = m_s/m, ω = β √(k/m_s). Expanding β tan β = β² + β⁴/3 +
2β⁶/15 + … and inverting, β² = μ − μ²/3 + (4/45) μ³ − …, while Rayleigh's third gives β² = μ/(1 + μ/3) = μ − μ²/3 +
μ³/9 − …: the two differ by μ³/45, so Rayleigh's ω² errs by μ²/45 of itself to leading order. For the trigger's spring
given 0.1 kg: the exact period 0.638772 s, Rayleigh's 0.638705 s, the massless 0.628319 s; the difference in ω² is
2.10 × 10⁻⁴, against μ²/45 = 2.22 × 10⁻⁴. The exact root is computed by bisection with ranges, so the calculator needs
no series.

## Numerical methods and their declared error

| What | Method | Error declared, in this engine's terms |
|---|---|---|
| A linear system with no drive: springs, dashpots, chains | velocity Verlet, symplectic Euler or forward Euler (Tier 5's three) | proven: (h³/6)(1 + h/4), (h²/2)(1 + h/3 + h²/12), (h²/2)(1 + h/3) times ‖y_n‖_E a step at h = ω_max dt ≤ 1, summed over the steps against the run's own state; for general damping, the step's matrix against exp(hA), both with ranges (A9.6) |
| A driven linear system | the same | the autonomous part proven; the drive's part derived in the notes before the code (commit 11), estimated by Richardson until then |
| Stability | ω_max dt < 2 for Verlet and symplectic Euler; for a chain, c dt < a | refused beyond, the refusal naming A9.7. Forward Euler has no stable step for an undamped oscillator (its eigenvalues have size √(1 + h²)); it runs, with its proven and growing bound |
| Nonlinear springs (cubic, Hertz's contacts, the elastic pendulum) and the pendulum's sine | velocity Verlet | estimated: the half-step shadow scaled by Richardson's 4/3 (A5.6) |
| Masses that meet (the slinky's coils) | at the end of a step, a spring shorter than its solid length joins its two masses by Tier 4's perfectly inelastic collision | the overshoot within the step is a lag, declared as Tier 7's is (A7.10): the distance the pair closed past the solid length and the velocity the step gave them meanwhile (A9.13) |
| The string at r = 1 | leapfrog | exact on the nodes; the rounding radius grows by at most one rounding a step (A9.9) |
| The string at r < 1 | leapfrog | the dispersion relation's exact phase error for the pulse's dominant wavenumber, and beside it a run at half ds and half dt (an estimate) |
| The string's small slopes | read each step | the largest \|∂u/∂s\|; above 0.1 the linear wave equation is flagged outside its domain (A9.11) |
| The rigid limit | the bar's bounds with τ = L/c | proven for a uniform bar under a steady push or a blow; for a body of another shape, the bound with its longest dimension as L, labelled estimated (A9.14) |
| A chain's normal modes; the slinky's collapse time; a spring with mass | closed forms with Tier 1's sines; bisection for β tan β = μ | proven within their ranges |
| The harmonic calculator in the planet's pull | stiffness k − 2 m g/R | the pull's further variation over the region visited, as A5.28 |
| A frequency or period set beside a linear formula at a finite amplitude | the amplitude correction (A9.23) | exact within its range where the AGM gives the period (the pendulum, the cubic spring, the deck's twist); estimated from runs at the amplitude and at its half for coupled coordinates and geometric springs; or the amplitude chosen so that the correction lies below the declared error, the check saying which (A9.24) |
| Rayleigh's third | μ²/45 to leading order | the exact root is the calculator; the third is shown beside it as a limit |

Honest limits: nonlinear oscillators carry estimated ranges, as Tier 5's orbits do; the rigid limit's bound is proven
for a bar alone; a driven system's ranges are estimated until the drive's local bound is derived.

## Engine additions

`engine/tier9_oscillation/`, the `math` module alone, nothing from a later tier. Names avoid the words the
architecture test reserves for later tiers (Tier 10's `lagrang…` and `hamilton…`; Tier 12's `temperature`, `pressure`,
`entropy` and `thermo…`): the air's stiffness enters as a bulk modulus, and Lagrange's chain is cited in the notes
alone. The spec's `CoupledOscillatorChain` is built from primitives already in hand (Tier 2's particles, Tier 5's
`World`, Tier 9's `Spring`), as the spec asks; it is a builder and a calculator, and adds no new force mechanism.

| Module | Holds | Forced by (the failing test that opens it) |
|---|---|---|
| `functions.py` | `exp`, `log`, each with a proven range | the damped calculator's envelope e^(−2t) (commit 6) |
| `spring.py` | `Spring(first, second, stiffness, rest_length, anchors, cubic=0, breaking_stretch=None)`: `force_on(body)`, `energy()`, `stretch()`; `SpringField(Field)`, Tier 5's environment field whose members are pairs, in either formulation (the force by Hooke's law, or −∇ of ½ k (ℓ − ℓ₀)²); `Dashpot(first, second, damping, source=None)`; `drag(body, damping)`; `ContactSpring(first, second, stiffness, law)`, pushing only, by Hooke's law or Hertz's (Q8) | the trigger (commit 5); the dashpots of DAMPED_THREE_WAYS (commit 10); SOFT_FLOOR and the springy cradle (commit 14) |
| `driving.py` | `DrivingForce(amplitude, angular_frequency, phase, direction)`, a force that depends on time | RESONANCE (commit 10) |
| `closed_form.py` | `harmonic`, `damped` (its regime decided on ranges, A9.15), `driven_steady`, `resonant_growth`, `beats`, `coupled_pair`, `slinky_collapse_time`, `spring_with_mass` (bisection for β tan β = μ), `cubic_period` and `twist_period` (by the AGM), `amplitude_correction` (A9.23) | each acceptance scenario (commits 5, 7, 10); the cubic clock's period at 1 cm, 0.741630 s (commit 7) |
| `linear.py` | `LinearWorld(World)`, Tier 5's `World` for a linear law with its truncation proven: `step_matrix(method, dt)`, `exact_flow(dt)` (by modes, or exp(hA) by its Taylor series with ranges), `local_bound`, `energy_norm`, `highest_frequency` (Gershgorin); a step with ω_max dt ≥ 2 refused (A9.7) | SPRING_AND_MASS validated within proven ranges (commit 11) |
| `chain.py` | `chain(count, mass, stiffness, spacing, ends, rest_length=None, solid_length=None)`, Tier 2's particles joined by Springs; `normal_modes(ends)`, `mode_amplitudes(state)`, `chain_state(t)` (the calculator), `dispersion(q)`, `group_speed(q)`, `impedance()`, `meet(pair)` (Tier 4's sticking collision at the solid length) | CHAIN_WAVE_SPEED (commit 12); the slinky (commit 13) |
| `string.py` | `String(cells, length, speed, ends)`, the first field with a state of its own: displacements on the nodes as floats with one rounding radius (Q2); `step(dt)`, `courant(dt)`, `dispersion(k, dt)`, `pluck(at, width, height)`, `energy()`, `largest_slope()` | the exactness at r = 1 (commit 20) |
| `rigid_limit.py` | `crossing_time(length, sound_speed)`, `steady_push_bound(acceleration, crossing)`, `blow_bound(velocity_change, crossing)`, `rigid_within_step(crossing, dt)` | the 1 m steel bar's far end, still for 192 µs, and its bound (commit 16) |
| `assumptions.py` | A9.1 to A9.16, A9.23 | commit 21 |

`LinearWorld` subclasses Tier 5's `World` from Tier 9, which the architecture test allows (a later tier imports an
earlier one), so Tier 5 needs no re-opening for the proven bound. Its velocity-dependent forces do need one (below):
the `Law` that the `World` steps takes positions alone today. Velocity Verlet with a linear dashpot is made explicit by
solving the step's linear equation for the new velocity exactly: in one dimension v₁ = (v₀ + (h/2)(a₀ + a_x(x₁)))/(1 +
(h/2) b/m), with a₀ the whole acceleration at the start and a_x(x₁) the spring's alone at the new place; the notes
write the general matrix case. Its step matrix is then known, and the proven bound applies.

**Excluded, though tempting:**

- membranes and grids in two axes: 11c's Yee grid is the next grid, forced there;
- absorbing ends for the string: fixed, free and periodic ends serve Tier 9's scenarios;
- torsion springs: a twist is made by two springs at a deck's edges (TACOMA_TWIST);
- an elastic solid in two axes with shear springs (an earthquake's P and S waves): no scenario in the spec needs it;
- an escapement for clocks (Q3), and walkers as phase oscillators (Q10, a stretch);
- quadratic air drag: A9.3 names linear damping's domain, and the drag of a fast bob waits for a scene;
- nonlinear wave equations beyond the cubic spring and Hertz's contacts; shock waves (the slinky's collapse front is
  modelled by masses that meet and stick);
- a bead held to a curve (the cycloid's clock): Tier 10's generalized coordinates;
- electromagnetic waves (11c); sound in a gas from its molecules (Tier 12).

## Re-openings this tier forces

Each is its own commit, prefixed with the earlier tier's number and logged in that tier's notes under *Re-openings*
(CLAUDE.md, rule 5).

| Earlier tier | File, class or assumption | Change | Why | Commit title |
|---|---|---|---|---|
| 0 (simulation) | `simulation.data.measured`; A0.40 | a third kind of uncertainty, "maximum": σ = a/√3, the rectangular distribution of JCGM 100:2008, §4.3.7 (Q6) | Wong's 200 ppm is a bound | `tier0: a stated maximum uncertainty becomes a standard uncertainty` |
| 1 | `reduced(angle)` moves from `tier6_rotation/body.py` to `tier1_vectors/angles.py`; Tier 6 imports it from there | an oscillator's phase ωt passes Tier 1's ±8 rad limit in under a second at ω = 10 rad/s; reduction by whole turns is Tier 1's mathematics | the harmonic calculator | `tier1: angles reduced by whole turns before their series` |
| 5 | `integrators.Law.accelerations` and `fields.Field.forces` may take the velocities; `World` passes them; A5.5 and A5.6 reworded | drag and dashpots depend on velocity; 11a's Lorentz force will too | DAMPED_THREE_WAYS | `tier5: a law of motion may depend on the bodies' velocities` |
| 6 | new A6.14, "a rigid body passes a push across itself at once (its speed of sound is infinite)", cited at the lines where `RigidBody.apply_force_at` and `RigidBody.step` (`tier6_rotation/body.py`) move the whole body | the rigid limit, the owner's thread; the overview had placed it at 13b | STEEL_ROD_PUSHED | `tier6: a rigid body passes a push across itself at once, stated` |
| 7 | A7.5's statement | the impulse at a point changes the whole body's velocity at once: the rigid limit A6.14, its error declared where the body has a material (A9.14, A9.20) | the same | `tier7: an impulse changes a whole body at once, the rigid limit` |
| 4 | A4.5's statement | "a collision is instant" becomes the limit τ → 0 of a contact spring, its error \|v\| τ in place and \|a\| τ in velocity | SOFT_FLOOR | `tier4: an instant collision is the limit of a contact spring` |
| 8 (planned) | A8.4, A8.5 of Tier 8's plan | a joint is the limit k → ∞ of a spring, its length's error m g/k; Tier 8's plan defers this limit to Tier 9 | RIGID_ROD_FROM_A_SPRING | `tier8: a joint is the stiff limit of a spring` |
| 3 | A3.5, the energy account | the ledger books spring energy, a dashpot's heat and a drive's work | DAMPED_THREE_WAYS, RESONANCE | `tier3: the energy account books springs, dashpots and drives` |

Two changes to the overview follow, made by whoever keeps it (this plan's agent edits `tier9.md` alone): section 5.2's
row "A contact acts at once across a rigid body" moves from 13b to Tier 9, registered as A6.14 and bounded by A9.14;
and section 7's row "Instantaneous signal across a rigid body" splits in two, an elastic body at Tier 9 (sound speed
finite) and 13b (no sound speed above c). The laws registry (prerequisite P6) gains rows from Tier 9 without a
re-opening: a drive and a fed dashpot open the system, and the Laws table flags energy "fed from outside" with the
source the scene names.

## Older models kept as limits

- **Hooke's law** is the small-amplitude limit of a smooth potential: |U(x) − U(x₀) − ½ U″(x₀) δ²| ≤ max|U‴| |δ|³/6
  over the visited range, and the force's error is at most ½ max|U‴| δ². For a spring F = −k x − c x³ (k = 100 N/m,
  c = 10⁴ N/m³, chosen) the cubic term is 10⁻⁴ of Hooke's at 1 mm and equals it at 10 cm. The exact period, by the
  AGM, is 3.75 × 10⁻⁵ shorter than the harmonic 0.628319 s at 1 mm and 0.476802 s at 10 cm, 24.1% shorter: the
  harmonic calculator, widened by the bound, passes at 1 mm and fails at 10 cm (ANHARMONIC_CLOCK).
- **The linear normal mode** is the small-amplitude limit of a finite swing (A9.23): exact by the AGM for the pendulum,
  the cubic spring and the deck's twist, estimated from a half-amplitude run for coupled coordinates. The double
  pendulum's slow mode at 2° sits 1.04 × 10⁻⁴ below the linear one (Tier 10's plan); a coupled pendulum's mode at 1°,
  about 1.9 × 10⁻⁵.
- **The small-angle pendulum** is the harmonic limit of Tier 8's exact period: Galileo's 80° (GALILEO_AT_EIGHTY_DEGREES)
  is where it fails, by 13.7% a swing.
- **The rigid joint** (Tier 8) is the limit k → ∞ of a spring: the static stretch m g/k, 0.982 mm for 1 kg on 10⁴ N/m,
  bounds the joint's length error, and the spring's own period, 2π√(m/k) = 62.8 ms, is short beside a 2 s swing.
  RIGID_ROD_FROM_A_SPRING runs a spring pendulum beside Tier 8's joint pendulum: they agree within the bound at
  10⁴ N/m and part at 100 N/m, where the stretch is 9.82 cm.
- **The point contact** (Tiers 4 and 7) is the limit of a stiff contact spring: the contact lasts π√(m*/k) with no
  other force, and (π + 2 atan(g/(ω v)))/ω, ω = √(k/m*), for a body arriving at v in a pull g, since the motion in
  contact is harmonic about the point where the spring holds the weight. During it the body moves at most |v| τ and
  other forces change its velocity by at most |a| τ. SOFT_FLOOR: a 1 kg ball dropped from 0.5 m (3.13372 m/s) onto a
  floor of 1000 N/m stays in contact 0.105593 s, 6.3% longer than π√(m/k) = 0.0993459 s, and the impulse model's
  bounce time misses by that much; on a floor of 10⁷ N/m the contact lasts 0.994086 ms, within the run's ranges.
- **The continuum wave speed** is the long-wave limit of the chain: the group speed's relative error is at most
  (qa)²/8 (DISPERSION_RACE shows it fail for a pulse two masses wide).
- **The rigid body** is the limit c → ∞ of an elastic one, with (2/3) a τ² and Δv τ proven for a bar (A9.14);
  RIGID_LIMIT shows the band shrink as τ².
- **The massless spring** is the limit m_s ≪ m: it errs by about μ/3 in ω², and Rayleigh's third by μ²/45, μ = m_s/m
  (MASSIVE_SPRING).
- **The ideal slinky's continuum** is the limit N → ∞ of the chain: the collapse time's convergence is measured
  (0.2440, 0.2947, 0.2925 s for 10, 20, 40 masses against 0.2887 s in plain-float runs) and estimated in the ranges.

## Assumptions to register

The id A6.13 was taken by Tier 6's turning frame before this tier was built; the rigid limit is registered as A6.14, and
this plan names it so throughout.

Ids continue the registry's pattern: engine and simulation share the tier's numbers (HANDOVER, section 7).

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A9.1 | Hooke's law: a spring pulls its two ends along the line between them with k(ℓ − ℓ₀) (plus c(ℓ − ℓ₀)³ with a cubic term), equal and opposite | `spring.Spring.force_on` | |
| A9.2 | A spring has no mass and stores ½ k (ℓ − ℓ₀)² (plus ¼ c (ℓ − ℓ₀)⁴); a spring with mass is a chain | `spring.Spring.energy` | |
| A9.3 | Damping is linear: a dashpot's force is −b times the relative velocity along its line, drag is −b v; b is surely at least zero unless the scene names the outside source that feeds it | `spring.Dashpot.__init__`, `spring.drag` | spec A7 (closed system), flagged where fed |
| A9.4 | A driving force F₀ cos(Ωt + φ) depends on time and comes from outside: energy is not promised while it acts | `driving.DrivingForce` | spec A7, flagged |
| A9.5 | exp and log carry proven ranges | `functions.exp`, `functions.log` | |
| A9.6 | A linear system's truncation is proven: the step's matrix against the exact flow's, each with ranges; the global error is at most the sum of the local bounds against the run's own state | `linear.LinearWorld.step` | A5.6's estimate, for linear laws |
| A9.7 | Verlet and symplectic Euler are stable for ω_max dt < 2, ω_max bounded by Gershgorin's theorem; a larger step is refused | `linear.highest_frequency`, `linear.LinearWorld.step` | |
| A9.8 | The string is a field with a state of its own: displacements on N + 1 nodes, held as floats with one rounding radius, stepped by leapfrog on the scene's clock | `string.String` | the overview's point 2 of 4.1: a field that is a function of the sources' present places |
| A9.9 | The Courant number is surely at most 1; at exactly 1 the scheme is exact on the nodes, and the rounding radius grows by at most one rounding a step | `string.String.step` | |
| A9.10 | A string's ends are fixed (u = 0), free (∂u/∂s = 0, by a mirrored node) or joined (periodic) | `string.String.__init__` | |
| A9.11 | Small slopes: the string's tension is constant; outside \|∂u/∂s\| ≤ 0.1 the linear wave equation is flagged | `string.String.largest_slope` | |
| A9.12 | A contact spring pushes and cannot pull: by Hooke's law, or Hertz's (a force proportional to the compression to the power 3/2), while compressed, and with no force apart | `spring.ContactSpring.force_on` | A4.5, A7.6 for scenes that choose it |
| A9.13 | Masses of a chain whose spring falls below its solid length meet and stick by Tier 4's perfectly inelastic collision; the overshoot within the step is declared as a lag | `chain.meet` | |
| A9.14 | A rigid body is the limit c → ∞ of an elastic one: a uniform bar's points stay within (2/3) a τ² of the rigid motion under a steady push and within Δv τ after a blow, τ = L/c; for other shapes the same with the longest dimension, estimated | `rigid_limit.steady_push_bound`, `rigid_limit.blow_bound` | A6.14 |
| A9.15 | A damped oscillator's closed form decides its regime on the range of γ − ω₀; where that range holds zero, both neighbouring forms are computed and the wider declared | `closed_form.damped` | |
| A9.16 | A chain's normal modes are its calculator: closed forms with Tier 1's sines, the shapes orthogonal, the mode amplitudes by projection | `chain.normal_modes`, `chain.mode_amplitudes` | |
| A9.23 | The linear model is the small-amplitude limit: a frequency or period set beside a finite-amplitude run carries its amplitude correction, exact by the AGM for the pendulum, the cubic spring and the twist against vertical springs, estimated from a run at half the amplitude for coupled coordinates and geometric springs; or the amplitude is chosen so that the correction's bound lies below the declared error | `closed_form.amplitude_correction`, `closed_form.cubic_period`, `closed_form.twist_period` | the harmonic closed form's domain; the spec's "within tolerance" for SHM |

Simulation:

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A9.17 | Springs, dashpots and drives are named and change at any moment; each change starts a new stretch for the laws | `Scene.add_spring`, `Scene.add_dashpot`, `Scene.set_driving_force`, `Scene.remove_spring` | A5.16 |
| A9.18 | A spring or dashpot between two bodies is internal: it promises momentum and angular momentum, and energy unless a dashpot or a drive acts; a spring to a fixed point promises energy alone | `Scene.laws` | |
| A9.19 | A string's energy, ½ Σ μ ds u̇² + ½ Σ T (Δu)²/ds, is read and checked each step | `readings.strings` | |
| A9.20 | A body's material gives its bar speed of sound, from the dataset; the rigid limit's bound enters the body's ranges; a body with no material is rigid by assumption, and flagged | `Scene.set_material`, `simulation.rigidity` | A6.14 |
| A9.21 | A parameter a preset takes from a real structure or material is measured, from a dataset with its source; every other is chosen, and labelled so | the presets' builders, `readings.springs` | A0.40 |
| A9.22 | A wave's arrival is a watch: the moment a body first moves farther than a stated distance, its window from the step | `Scene.watch_arrival` | A0.27 |
| A9.24 | A harmonic calculator's stretch is widened by its amplitude correction (A9.23); a check whose correction exceeds its tolerance is flagged "outside the linear domain", and a check that relies on a small amplitude states the bound it used | the Scene's harmonic stretch, `readings.laws` | A9.23 |

The Tier 6 re-opening adds A6.14, "A rigid body passes a push across itself at once: its speed of sound is
infinite", enforced where `RigidBody` moves the whole body in a step, relaxed where a scene builds a body as a chain
(Tier 9), bounded by A9.14.

## The Scene, the sandbox's controls and views

Every choice is a Scene call and a sandbox control (the owner's directive). Calls a scene must make before a run say
so; the rest work at any moment.

| Scene call | Sandbox control | Assumption |
|---|---|---|
| `add_spring(name, first_id, stiffness, second_id=None, rest_length=None, anchor_first=None, anchor_second=None, cubic=0, breaking_stretch=None)`; with no second body the spring is tied to a fixed point at `anchor_second` | Spring tool: click a body, then another body or empty space; the anchors where clicked, draggable; stiffness, rest length, cubic term and breaking stretch in the Springs panel | A9.1, A9.17 |
| `add_dashpot(name, first_id, damping, second_id=None, source=None)`, `set_drag(object_id, damping)`; a damping below zero needs a `source` ("wind", "walkers") | Springs panel, Dashpots group; Inspector, Drag | A9.3 |
| `set_driving_force(object_id, name, amplitude, angular_frequency, phase=0, direction=None)` | Inspector, Forces: a "Driving" kind beside the constant ones | A9.4 |
| `set_contact_spring(first_id, second_id, stiffness, law="hooke")`, law "hooke" or "hertz"; `set_contact_model(kind)` for the whole scene, "impulse" (Tier 7's) or "spring" | Environment, Contacts: "Impulse (rigid)" or "Spring", with Hooke's or Hertz's law and a stiffness | A9.12 |
| `add_chain(name, count, start, end, mass, stiffness, ends, rest_length=None, solid_length=None)` | Objects panel: "Add a chain", with its count, length, masses, stiffness and ends | A9.13, A9.16 |
| `add_bar(name, length, mass, material, count, start, direction)`: a chain whose continuum speed is the material's bar speed | Objects panel: "Add a bar", with a material menu read from the dataset | A9.20, A9.21 |
| `add_slinky(name, mass, stiffness, count, top)`: a chain of zero rest length and zero solid length, hung in balance from a spring to `top` | Objects panel: "Add a slinky" | A9.13 |
| `add_string(name, length, cells, wave_speed, ends, courant=1)`, `pluck(name, at, width, height)`, `set_string_ends(name, left, right)` | Objects panel: "Add a string"; Pluck tool: drag the string into a shape; its ends in its group | A9.8 to A9.11 |
| `set_material(object_id, material)`, `materials()` | Inspector, Material: "rigid" (the default) or a material from the dataset, its bar speed and source shown | A9.20, A6.14 |
| `remove_spring(name)`, `springs()`, `spring(name)` | Springs panel: each spring's stretch, force and energy; a remove button (which releases a slinky) | A9.17 |
| `resonance_curve(object_id, frequencies)` (copies run as `compare_step_sizes` runs them) | Graphs: a Resonance tab | A9.4 |
| `watch_arrival(object_id, distance)`; `watch_stretch(spring_name, value)` | Watches menu | A9.22 |
| `modes(chain_name)`: each normal mode's frequency and energy | Mode bars | A9.16 |
| the integrator (`set_integrator`, Tier 5) with its stable limit shown | Run strip: "largest stable step" beside dt, from ω_max by Gershgorin; a refused dt names A9.7 | A9.7 |

**Readings.** `readings.springs(scene)`: each spring's stretch, force, energy, and whether its parameters are measured
or chosen (A9.21). `readings.modes(scene, chain)`: each mode's frequency and energy. `readings.strings(scene)`: each
string's energy and largest slope (A9.11, A9.19). `readings.rigidity(scene)`: each body's material, bar speed, crossing
time τ, τ/dt, the declared band, and the flag "rigid by assumption" for a body with no material (A9.20).
`readings.linear_bound(scene)`: the proven global error so far, body by body (A9.6). `readings.energy_ledger(scene)`
gains spring energy, a dashpot's heat and a drive's work. `readings.symmetries(scene)` gains rows: a drive breaks time
translation, a spring to a fixed point breaks translation, an anisotropic spring breaks rotation, drag breaks Galilean
boosts and time reversal.

**Views.**

- Springs drawn as coils whose turns spread with the stretch; a dashpot as a piston; a contact spring as a short coil
  between touching balls, drawn while compressed.
- A chain coloured by each mass's displacement; a string as a curve with its nodes.
- The space-time view: the place along a chain, bar or string against time, the displacement as a diverging wash, with
  the lines s = s₀ ± v t drawn from a push. The front of a wave runs along them: the sound's cone, which 13b's light
  cone repeats.
- Mode bars: the energy in each normal mode.
- The phase plane, x against v: a harmonic motion an ellipse, a damped one a spiral inward, a self-excited one a spiral
  outward. Tier 10 builds on it.
- The resonance curve and the phase lag against Ω.
- The rigid limit's band: a body with a material is drawn with a faint band of its declared deviation, and its τ is
  shown beside dt in the Inspector.
- The energy graph with the springs' energy beside the kinetic, and the dashpots' heat.

Dark text on white, as every view.

## Presets

Each preset is built by the Scene's public calls alone, in the Earth's real pull where gravity matters
(`set_planet("earth")`, g = 9.82022 m/s² at the ground). Every number below is computed from the formulas in this plan;
a "plain-float run" is a script written for this plan; each explainer quotes the engine's own run.

### The spec's acceptance scenarios

| Key | Scene | What it shows, with the numbers to check |
|---|---|---|
| SPRING_AND_MASS | 1 kg hung from a 100 N/m spring in the Earth's pull, pulled 0.1 m below its rest point (0.0982022 m below the spring's unstretched end) and released | x(t) = −0.1 cos 10t m about the rest point, period 0.62832 s (the pull's gradient lengthens it by 1.5 × 10⁻⁸ of itself, inside the ranges); validated every step against the calculator under symplectic Euler (the spec's) and Verlet, within the proven bound (A9.6); the spring acts along its own line, so the law is exactly linear and the 0.1 m amplitude needs no correction (A9.23, case 1) |
| DAMPED_THREE_WAYS | three copies with b = 4, 20 and 50 kg/s | under-damped (γ = 2 s⁻¹, ω_d = 9.79796 rad/s, Q = 2.5, inside e^(−2t)); critical (the quickest return with no overshoot); over-damped (roots −2.0871 s⁻¹ and −47.913 s⁻¹); the dashpot's heat in the ledger equals the energy lost |
| RESONANCE | 1 N at Ω = 10 rad/s on the undamped spring, beside Ω = 8 rad/s | the first grows by 0.05 m a second; the second beats within 2F₀/(m\|ω₀² − Ω²\|) = 0.0556 m, its beat period π s |
| CHAIN_WAVE_SPEED | chains of 10, 25, 50 and 100 masses over 5 m, k a = 25 N and m/a = 1 kg/m, plucked at one end | a pulse's speed, from arrival watches at two masses, approaches 5 m/s as the masses multiply, each within (qa)²/8 of the long-wave speed for the pulse's dominant wavenumber |

### Against the register: the historical scenes

| Key | One line, with its numbers |
|---|---|
| GALILEO_AT_EIGHTY_DEGREES | Two 1 m pendulums (Tier 8's revolute joints) released together at 80° and 2°: periods 2.28070 s and 2.00518 s; the wide one is a whole swing behind after 7.28 swings. With drag (chosen) the wide swing shrinks and the lag gathers more slowly, read from runs. The harmonic calculator is flagged outside its domain at 80°; Galileo's claim (D9.2) and Palmieri's replication (D9.4) in the explainer. |
| HUYGENS_CLOCKS | Two 0.25 m pendulums of 0.1 kg hang from a 1 kg cart free to roll, held to a wall by a 0.5 kg/s dashpot (all chosen); one released at 5°, the other at rest. The symmetric part dies at a rate read from runs, and the opposite step remains (the check is the phase; the modes' frequencies at 5° carry their correction, case 3); without the dashpot the swing passes back and forth for ever. Huygens's letters (D9.5) and the Georgia Tech replica (D9.6) beside it. |
| KATERS_PENDULUM | A bar with two knife edges (revolute joints, one used at a time) and a sliding mass (chosen sizes). The user slides the mass until the two periods agree (a watch on their difference); then g = 4π² ℓ/T² × (2K(sin(θ₀/2))/π)², ℓ the knife edges' distance, whatever the bar's inertia, the factor the swing's amplitude correction (1 + 9.53 × 10⁻⁴ at 5°, exact by the AGM): the engine's Earth returns 9.82022 m/s² within the run's ranges. Kater's London figure beside it (D9.7): 9.81175 m/s² if his inch is 25.4 mm, and the engine's Earth "disagrees", naming the Earth's turning and its shape. |
| TACOMA_TWIST | A deck section pinned at its middle (a revolute joint), held by two edge springs set so that its small twist is 0.2 Hz (D9.9); at a finite twist the period lengthens exactly as a pendulum's in 2θ (1.0077 times at 10°, 1.0313 at 20°), and each run reports its frequency with that correction. Run A: a torque at 1 Hz, the vortices' frequency (D9.12); the twist settles at 1/24 of the torque's static twist. Run B: a wind torque in step with the twist's rate (a dashpot below zero, source "wind", chosen); the twist grows as e^(σt) at 0.2 Hz. Run C: damping added; the twist dies. The measured 0.2 Hz beside each. |
| MILLENNIUM_BRIDGE_CROWD | A span's sideways mode at 0.77 Hz (the south span, D9.13), its modal mass and damping ratio chosen; N walkers, each a dashpot of −c_w (source "walkers", chosen). Below N_c the sway dies, above it grows; N_c read from the run and from 2ζωM/c_w. A second run adds a dashpot for the dampers fitted in 2001–02, raising N_c. |
| PENDULUM_WAVE | Berg's design (D9.21): fifteen pendulums of 0.34429 m down to 0.21195 m (the small-angle lengths) swinging 51 to 65 times in 60 s: travelling waves, standing patterns, apparent disorder, and at 60 s every bob in a line again. Released at 2°, each period is 7.62 × 10⁻⁵ of itself longer than the small-angle one, so the line at 60 s is late by 4.57 ms, which the window of the realignment watch carries (A9.23). A second run at 15° with the small-angle lengths fails to realign (the longest loses 0.258 s, a fifth of its period, in 60 s); a third with lengths from Tier 8's exact period realigns. |
| WINE_GLASS_BREAKS | A spring with a breaking stretch of 5 cm, driven at resonance by 1 N: the envelope reaches 5 cm at t = 2 m ω₀ x/F₀ = 1.0 s, and the stretch itself first reaches it at 1.06455 s, where the watch fires and the spring is removed. Lewin's glass (D9.24) in the explainer. |

### A push takes time

| Key | One line, with its numbers |
|---|---|
| FALLING_SLINKY | A slinky of 0.25 kg and 1 N/m (chosen) as 40 masses, hung in balance (1.2275 m long), released at its top: the bottom's arrival watch fires at the collapse time (0.2887 s in the continuum, 0.2925 s for 40 masses in a plain-float run), while the centre of mass falls at g throughout. Beside it, Tier 8's chain of rigid links (the second trigger), whose bottom falls at once, 0.409 m by 0.2887 s. Cross and Wheatland's 0.3 s (D9.18) in the explainer. |
| STEEL_ROD_PUSHED | A 1 m, 1 kg bar of mild steel (5200 m/s, D9.15) as 50 masses, pushed at one end by 1000 N, stepped at c dt/a = 0.2: the space-time view shows the front crossing at 5200 m/s; the far end's arrival watch fires near τ = 192.31 µs; afterwards every mass stays within 24.65 µm of the rigid motion (A9.14), 19.10 µm at most in the plain-float run. |
| RIGID_LIMIT | The same push on three 1 kg, 1 m bars, of mild steel (5200 m/s), rolled aluminium (5000 m/s) and a soft material (50 m/s, chosen), beside a rigid body: the declared bands are 24.65 µm, 26.67 µm and 0.2667 m; the soft bar is no rigid body. At dt = 1 ms, Tier 7's 0.4 m steel box crosses in 0.077 of a step. |
| SPRINGY_NEWTONS_CRADLE | Three and five steel balls touching, on contact springs. Hooke's law: three leave at (−0.130, 0.150, 0.980) v₀ and five at (−0.132, −0.075, −0.031, 0.296, 0.942) v₀. Hertz's: (−0.071, 0.076, 0.995) v₀ and (−0.071, −0.030, −0.014, 0.127, 0.989) v₀ (plain-float runs). Two balls exchange exactly under either law. Tier 8's rigid cradle beside it, and Hutzler et al.'s break-up (D9.20). |
| NEWTONS_SOUND_IN_AIR | A column of air at 0 °C as a chain whose stiffness is the air's bulk modulus, isothermal (p, Newton's) or adiabatic (γ p, Laplace's): pulses cross 100 m in 0.35712 s and 0.30182 s. Wong's 331.29 m/s (D9.16) beside them: Newton's disagrees by 1340 σ, Laplace's agrees at 0.78 σ. γ = 7/5 is given; Tier 12 earns it. |
| MASSIVE_SPRING | The trigger's block on a spring of 0.1 kg built as a chain of 20 masses: the period read from the run, beside the massless 0.628319 s, Rayleigh's 0.638705 s and the exact 0.638772 s; the measured third (D9.23) once traced. |
| THE_EXACT_STEP | A chain of 50 masses stepped by Verlet at dt = a/v, beside a string of 50 cells at r = 1, both plucked alike: their nodes agree bit for bit. At dt = 0.9 a/v the chain's pulse sheds a ringing tail; at 1.01 a/v the step is refused (A9.7). |

### Inventive scenes

| Key | One line, with its numbers |
|---|---|
| PULSE_REFLECTS | A chain of 100 masses fixed at the left and free at the right: a pulse comes back upright from the free end and inverted from the fixed one, the images of the lesson made visible. |
| TWO_ROPES | A light chain joined to one four times as heavy (Z₂ = 2Z₁): a third of the pulse comes back inverted, two thirds go on, and 8/9 of the energy passes; reversed, the pulse comes back upright. The algebra 11d reuses for glass. |
| CHAIN_HIGHEST_NOTE | The first mass of a 50-mass chain driven at 0.9 and at 1.1 times 2√(k/m): below, a wave travels at 0.436 of the long-wave speed (cos(qa/2) with sin(qa/2) = 0.9); above, the motion alternates and dies, each mass moving 0.412 times as far as the one before. A crystal's highest note. |
| ELASTIC_PENDULUM_SWAP | A 1 kg bob on a spring of 39.2809 N/m and rest length 0.75 m (1.00 m hanging), so the spring's frequency is twice the swing's: it starts bouncing and turns to swinging, then back, energy passing between two motions with no outside help. The swap is itself an effect of the amplitude: its period is read from runs and estimated, case 3 of A9.23. |
| COUPLED_PENDULUM_BEATS | Two 1 m pendulums of 1 kg joined by a 0.5 N/m spring: one starts alone at 2° (each mode then swings at 1°); its whole swing has passed to the other at 20.18 s and is back at 40.36 s in the linear model. Each mode's frequency at 1° sits about 1.9 × 10⁻⁵ of itself below the linear one; the shift of the beat time is estimated from a second run at 1° and carried in the watch's window (A9.23, case 3). |
| PLUCKED_AT_A_FIFTH | A string plucked at a fifth of its length: the mode bars show the 5th, 10th and 15th harmonics silent, since sin(nπ/5) = 0 for them (Young's rule; his passage in Phil. Trans. 90 (1800) to read). |
| ANHARMONIC_CLOCK | A "what if": Hooke's law made cubic, F = −c x³ (1 kg, c = 10⁶ N/m³, chosen). Two clocks wound to 1 cm and 2 cm tick at 0.741630 s and 0.370815 s, exactly by the AGM: the second runs twice as fast. A second run, F = −k x − c x³ (100 N/m, 10⁴ N/m³), shows the harmonic calculator passing at 1 mm (the exact period 3.75 × 10⁻⁵ shorter) and failing at 10 cm (0.476802 s against 0.628319 s). |
| DISPERSION_RACE | The same sharp pulse on a 20-mass chain stepped finely and on a string at r = 1: on the string it keeps its shape exactly; on the chain it spreads into a ringing tail, the short waves lagging. |
| ANISOTROPIC_SPRING | A mass on springs of 100 N/m along x and 64 N/m along y draws a Lissajous figure of 5 to 4 that closes every π s; the Laws table shows angular momentum changing, the broken symmetry named. |
| RIGID_ROD_FROM_A_SPRING | A spring pendulum beside Tier 8's joint pendulum, both released at 5°: at 10⁴ N/m they agree within the static stretch, 0.982 mm, and their periods within the joint pendulum's exact period (AGM) widened by the spring's estimated share; at 100 N/m they part. |
| SOFT_FLOOR | A 1 kg ball dropped from 0.5 m onto a floor of 1000 N/m stays in contact 0.105593 s (the weight lengthens the half swing π√(m/k) = 0.0993459 s by 6.3%, exactly, since the contact is linear), and Tier 7's impulse misses its bounce by that much; at 10⁷ N/m the contact lasts 0.994086 ms and the impulse agrees within the run's ranges. |

## The lesson: a chapter of the book

The owner asked for the lessons as a rigorous, richly illustrated, interactive book, from undergraduate to graduate.
Tier 9's chapter, "Springs, swings and the speed of a push", lives in `docs/tier_notes/tier9.md` (the story and the
laws, in STYLE.md's shape) and in its guide page (the hardest parts, with figures and applets). Every diagram is drawn
by the guide's build script from the engine's own numbers (`tools/build_guide.py`); every applet is a local HTML page
whose physics is the guide's JavaScript port of the engine's, checked against the engine by the port's test, and whose
numbers are read from runs. Each section below names its question, its diagrams and its applet.

| Section | The question, and why it must be so | Diagrams | Applet |
|---|---|---|---|
| 9.1 The bounce a joint cannot give | Tier 8's block hangs still. Where does a bounce come from, and why does every bounce look alike? | the block on a joint and on a spring, the spring's x(t) beside the joint's flat line, from the trigger's run | |
| 9.2 Every minimum is a parabola | Taylor's theorem with its remainder; Hooke's anagram (D9.22); the planet's pull as a spring | the pendulum's U(θ) with its parabola and the band ½ max\|U‴\| δ² | drag the amplitude; the parabola's error and the calculator's verdict |
| 9.3 Why the period does not care, and when it does | scaling; Galileo's two claims (D9.1, D9.2) and their failure at 80°; Huygens's cycloid as Tier 10's | T/T₀ against amplitude from the AGM, with 2°, 10°, 30° and 80° marked | two pendulums at amplitudes the reader sets, with a swing counter |
| 9.4 The phase plane | energy as an ellipse; the action 2πE/ω; why Euler spirals out | the ellipse under each integrator, from runs | drag the starting state, choose the integrator, watch the area |
| 9.5 Damping in three regimes | the characteristic roots of a quadratic; Q; where linear damping holds | the roots' path as b grows from 0 to 50 kg/s: round the circle \|λ\| = ω₀, meeting on the real axis at b = 20 kg/s; the three x(t) | a slider for b |
| 9.6 Resonance | energy fed in step with the velocity; the linear growth; beats | amplitude and phase lag against Ω for Q = 2.5, 10 and 50; the growth at resonance; beats at 8 rad/s | a slider for Ω, with the steady response and the power absorbed; Lewin's glass (D9.24) |
| 9.7 Resonance's counterfeit | a damping below zero; Tacoma (D9.9 to D9.12) and the Millennium Bridge (D9.13, D9.14) | the forced response at 1 Hz (1/24) beside the self-excited growth at 0.2 Hz, the measured 0.2 Hz marked; the threshold N_c | sliders for the wind and the crowd, crossing zero damping |
| 9.8 Two pendulums and a spring | symmetry picks the modes; beats; Huygens's cart (D9.5, D9.6) | the two mode shapes; the swing passing across; the cart still in the opposite step | a coupling slider with each mode's energy; a cart-damping slider |
| 9.9 From beads to a string | Newton's second law for a chain; Lagrange's limit (1759); the only speed k a and m/a make | the modes of chains of 3, 10 and 50 beside the string's sine; ω(q) with the continuum's line | a slider for N, with a pulse |
| 9.10 Ends and junctions | images; impedance; the light reflected by glass as the same algebra | the images at a fixed and a free end; R and T against Z₂/Z₁ | an impedance slider |
| 9.11 The exact step | d'Alembert's solution on the grid; the dispersion relation; the chain under Verlet as the string; Courant's condition | the stencil and the characteristics through the grid at r = 1; sin(ω dt/2) = r sin(k ds/2) for r = 0.5, 0.9 and 1 | a Courant slider, with a pulse |
| 9.12 A push takes time | the bar speed; the rigid body as the limit c → ∞, its two bounds proven; the slinky; the springy cradle; Newton's air and Laplace's (D9.15 to D9.20) | the steel bar's space-time diagram, the front at c beside the rigid body's line; the slinky's frames, the bottom still until 0.29 s; the cradle's outgoing velocities under Hooke and Hertz; the rigid band against τ/dt | a bar with a material menu and a length slider, showing τ and the band; the slinky's release |
| 9.13 What the integrator leaves out, proven | the energy norm; the three per-mode bounds; the step's matrix against the exact flow's | each bound against h with the measured error beneath it, from runs | |
| 9.14 Reference | the assumptions A9.1 to A9.22 and A6.14; the measured results; what was left out; departures from the spec; the trigger to leave; concept to code; the literature | | |

**Guide page.** `docs/guide/pages/tier9_waves.html`, "From a chain of masses to the wave equation, and a push that
takes time": the chain's dispersion curve beside the string's; the proof that r = 1 is exact, and the chain under
Verlet at that step; the images at the two ends and the impedance at a junction; the rigid limit's two proofs for a
bar and the chain's energy bound, with the plain-float check replaced by the engine's run; the slinky's collapse time;
the energy-norm argument with the three per-mode bounds and the corrected constant.

**Notes and walkthrough.** `docs/tier_notes/tier9.md` in the structure of STYLE.md (the story, then each law's why,
what if and numbers, then the reference material); `docs/walkthrough/tier9.md`, preset by preset, every number worked
by hand beside the sandbox's.

**Literature.** † marks what was checked while this plan was written (lecture titles from the course listings); the
rest is checked when the notes are written.

- MIT 8.03 Fall 2004 (W. Lewin), full video: Lec. 1 † "Periodic Oscillations, Physical Pendulum" (Kater's pendulum);
  Lec. 2 † "Beats, Damped Free Oscillations, Quality Q"; Lec. 3 † "Driven Oscillations With Damping, Steady State
  Solutions, Resonance"; Lec. 4 † "Forced Oscillations, Power at Resonance, Transient Phenomena"; Lec. 5 † "Coupled
  Oscillators"; Lec. 6 † "Driven Coupled Oscillators, Steady State & Transient Solutions"; Lec. 7 † "Many Coupled
  Oscillators, Wave Equation, Transverse Traveling Pulses and Waves"; Lec. 8 † "Traveling Waves, Standing Waves,
  Longitudinal Waves, Energy in Waves"; Lec. 9 † "Sound Cavities, Resonance Frequencies, Musical Instruments";
  Lec. 10 † "Exam 1 Review, Breaking Wine Glass with Sound"; Lec. 11, Fourier analysis (title to confirm); Lec. 12 †
  "Dispersion, Phase Velocity, Group Velocity".
- MIT 8.01 Fall 1999 (W. Lewin): Lec. 10, Hooke's law, springs, pendulums, simple harmonic motion (the overview's †).
- MIT 18.03 Spring 2010 (A. Mattuck): Lec. 9 † "Solving Second-order Linear ODE's with Constant Coefficients: The
  Three Cases"; Lec. 10 † "Continuation: Complex Characteristic Roots; Undamped and Damped Oscillations"; Lec. 14 †
  "Interpretation of the Exceptional Case: Resonance"; Lec. 17 † "Finding Particular Solutions via Fourier Series;
  Resonant Terms; Hearing Musical Sounds"; the course notes' Appendix B, found in searches on the Tacoma bridge (its
  content to read).
- MIT 18.085 Fall 2008 (G. Strang): Lec. 8 † "Springs and Masses"; Lec. 9 † "Oscillation".
- MIT 18.303 Fall 2006: the lecture notes on the one-dimensional wave equation (lectures 10 to 15) †: its derivation,
  normal modes and waves on a finite string; the finite-difference material to confirm.
- D. Shiffman, *The Nature of Code*, ch. 3, "Oscillation" †: angles and angular motion, trigonometry, polar
  coordinates, amplitude and period, waves, forces at angles (the pendulum), springs.
- Numerical analysis: R. Courant, K. Friedrichs and H. Lewy, Math. Ann. 100, 32 (1928); E. Hairer, C. Lubich and
  G. Wanner, *Geometric Numerical Integration*, 2nd ed. (2006), ch. I (the harmonic oscillator under Störmer–Verlet);
  JCGM 100:2008, §4.3.7; A. Lindstedt (1882) and H. Poincaré, *Les méthodes nouvelles de la mécanique céleste*,
  vol. I (1892), for the amplitude correction of a mode (cited from memory, to verify).
- History and data: the register D9.1 to D9.25; J.-L. Lagrange, *Recherches sur la nature et la propagation du son*
  (1759) †; J. le R. d'Alembert (1747); C. Huygens, *Horologium Oscillatorium* (1673); P.-S. Laplace (1816) on the
  speed of sound; Lord Rayleigh, *The Theory of Sound* (1877); H. Hertz (1882); E. Sabine (1829) and F. Baily (1832) on
  Kater's reduction to a vacuum †; D. Song, W. Kim, O.-K. Kwon and H. Choi, "Vertical and torsional vibrations before
  the collapse of the Tacoma Narrows Bridge in 1940", J. Fluid Mech. (2022) †; B. Eckhardt et al., "Modeling walker
  synchronization on the Millennium Bridge", Phys. Rev. E (2007) (from a listing; to read).

## Commits, in order

Each commit starts from a failing test, written before the code, and carries CLAUDE.md's message. Roles as in the
overview: the engine (E), the simulation (S), the sandbox (V), the presets (P), the notes, walkthrough and guide (D),
and a data role (R). A re-opening of an earlier tier is its own commit, before the commit that needs it.

| # | Role | Commit title | The failing test or the check that opens it |
|---|---|---|---|
| 1 | E | `tier8: a joint cannot bounce` (Tier 8's last commit), and, if the owner agrees (Q4), `tier8: a hanging chain falls all at once` | `tests/test_tier8_hung_from_a_spring.py` and `tests/test_tier8_falling_chain.py`, strict expected failures, their docstrings logging Tier 8's measured behaviour |
| 2 | S | `tier0: a stated maximum uncertainty becomes a standard uncertainty` (Q6) | `measured(..., kind="maximum")` gives σ = a/√3; Wong's 200 ppm becomes 0.0383 m/s |
| 3 | R | `tier9: the sound and oscillator datasets, each figure traced to its source` | `simulation/datasets/sound.py` and `oscillators.py`; a test that every figure has a `Source` with its table or page. D9.3, D9.8, D9.11, D9.14, D9.18's table, D9.19's measurement, D9.20's velocities, D9.22, D9.23 and the bars' E and ρ are traced first (Q15); what cannot be traced stays out and is said in the notes |
| 4 | E | `tier1: angles reduced by whole turns before their series` | cos 10t at t = 1 s, an angle of 10 rad, computed with its range; Tier 6's tests unchanged |
| 5 | E | `tier9: a spring, Hooke's law, as a field of the environment` | the trigger passes with a spring in place of the joint; the block's x(t) against the harmonic closed form, ranges estimated for now |
| 6 | E | `tier9: exp and log with proven ranges` | e^(−2t) at t = 3 s holds the true value in its range |
| 7 | E | `tier9: the oscillator's closed forms` | the three regimes decided on ranges; at b = 20 kg/s the critical form, computed directly; the cubic clock's period at 1 cm, 0.741630 s by the AGM, and the amplitude correction of A9.23 for the pendulum at 2° |
| 8 | E | `tier5: a law of motion may depend on the bodies' velocities` | a dashpot's force in a `World`; Tier 5's tests unchanged |
| 9 | S | `tier3: the energy account books springs, dashpots and drives` | the dashpot's heat equals the energy lost in DAMPED_THREE_WAYS |
| 10 | E | `tier9: damping and driving` | the under-damped envelope e^(−2t); the resonant growth of 0.05 m a second |
| 11 | E | `tier9: the proven bound for linear systems` | SPRING_AND_MASS's ranges proven, holding the closed form for 10 s under Verlet and symplectic Euler; the bound checked against the exact spectral norm. The drive's local bound is derived in the notes before the code |
| 12 | E | `tier9: a chain of masses and its normal modes` | the spec's chain scenario; the modes' frequencies for three end conditions against the run's spectrum |
| 13 | E | `tier9: masses that meet, for a slinky` | the chain's bottom still until the collapse time, within the run's window |
| 14 | E | `tier9: contact springs, by Hooke's law and Hertz's` (Q8) | two balls exchange exactly; three part as the plain-float runs gave |
| 15 | E | `tier6: a rigid body passes a push across itself at once, stated` | A6.14 cited on the lines that move a whole body; the assumptions test finds it |
| 16 | E | `tier9: the rigid body as the limit of an elastic one` | the steel bar's far end still for its crossing time; every mass within (2/3) a τ² of the rigid motion |
| 17 | E | `tier7: an impulse changes a whole body at once, the rigid limit` | A7.5's wording, citing A6.14 and A9.14 |
| 18 | E | `tier4: an instant collision is the limit of a contact spring` | A4.5's wording; SOFT_FLOOR's contact time against the impulse's lag |
| 19 | E | `tier8: a joint is the stiff limit of a spring` | the joint's length range widened by m g/k where a scene names a stiffness |
| 20 | E | `tier9: the string, a field with a state of its own` | the exactness at r = 1 over 10⁶ steps, the rounding radius within one rounding a step; the chain under Verlet at dt = a/v equal to the string bit for bit |
| 21 | E | `tier9: the engine's assumptions A9.1 to A9.16 and A9.23` | `tests/test_tier9_assumptions.py`, in the form of `tests/test_tier5_assumptions.py`, finds each enforcer citing its id |
| 22 | S | `tier9: springs, dashpots, drives, chains, bars, slinkies, strings and materials in the Scene` | each call of the Scene table, with A9.17 to A9.22, A9.24 and the readings; a harmonic stretch at 5° widened by its amplitude correction, and one at 80° flagged outside the linear domain |
| 23 | S | `tier9: the rigid limit's bound in every body's ranges` | a body with a material carries the band; one with none is flagged |
| 24 | V | `tier9: the sandbox's spring tool, chains, strings, mode bars, the phase plane and the space-time view` | `tools/screenshot.py sandbox` on each acceptance preset |
| 25 | P | `tier9: the spec's presets` | the four, each explainer's numbers read from runs (`tools/run_preset.py`) |
| 26 | P | `tier9: the historical presets, against the register` | GALILEO_AT_EIGHTY_DEGREES, HUYGENS_CLOCKS, KATERS_PENDULUM, TACOMA_TWIST, MILLENNIUM_BRIDGE_CROWD, PENDULUM_WAVE, WINE_GLASS_BREAKS, each with its `evidence` rows |
| 27 | P | `tier9: a push takes time, in presets` | FALLING_SLINKY, STEEL_ROD_PUSHED, RIGID_LIMIT, SPRINGY_NEWTONS_CRADLE, NEWTONS_SOUND_IN_AIR, MASSIVE_SPRING, THE_EXACT_STEP |
| 28 | P | `tier9: …`, the inventive scenes, two or three a commit | each with its explainer |
| 29 | D | `tier9: the notes`, `tier9: the walkthrough`, `tier9: a guide to the chain, the exact step and a push that takes time`, the README's status | `tests/test_tier9_notes.py`; `tools/style.py scan` |
| 30 | E | `tier9: a double pendulum's joints leak` | Tier 10's trigger, a strict expected failure, its frequency assertion carrying the amplitude correction (below) |

## Risks

1. **Run time.** A Quantity addition costs 1.13 µs and a multiplication 2.03 µs (overview, P10). A spring's force is
   about a dozen Quantity operations, so a 100-mass chain costs near 3 ms a force evaluation and Verlet takes one a
   step: CHAIN_WAVE_SPEED's 100 masses over a 1 s crossing at dt = 1 ms is about 3 s; the steel bar's 1 ms of motion
   at c dt/a = 0.2 is 1300 steps of 50 masses, about 2 s. The general proven route, matrices of 2n × 2n with ranges,
   costs n³ per product; chains take their modes in closed form, and the matrix route is kept for systems of up to
   ten bodies (D18).
2. **The proven bound's size.** The bound grows linearly with the number of steps. For SPRING_AND_MASS at dt = 1 ms
   (h = 0.01) it reaches 1.7 × 10⁻³ of the state's energy norm after 10 s, 0.17 mm on a 10 cm swing, about four times
   Verlet's own phase error. At dt = 0.1 ms it is 1.7 µm. The presets keep dt small enough that the bound stays below
   what each explainer reads (the owner's directive on dt).
3. **Unverified data.** Every fetch of a primary source was blocked and the search budget ran out. Until D9.3, D9.8,
   D9.11, D9.14, D9.18's table, D9.19's measurement, D9.20's velocities, D9.22 and D9.23 are traced, the presets that
   would use them run on chosen parameters, labelled so, and their explainers say what is missing.
4. **The marginal mode at r = 1.** The alternating mode is a double root of the amplification polynomial, so its errors
   grow linearly; the string's rounding radius carries that growth. A run of 10⁶ steps measures it (commit 20).
5. **The slinky's meetings.** Near the bottom the collapse front moves fast in mass, and several pairs may meet in one
   step; the lag each declares may be large. Measured at commit 13; a finer step near the collapse time if needed.
6. **Hertz's contacts.** The force grows as the compression to the power 3/2, whose range near zero compression holds
   zero; the moment of first contact within a step is estimated, as Tier 7's lag is.
7. **Kater's scale.** The comparison's verdict depends on the inch of Shuckburgh's scale; until it is traced the preset
   shows the figure and names the conversion as unverified.
8. **Chosen coefficients for self-excitation.** TACOMA_TWIST's wind and MILLENNIUM_BRIDGE_CROWD's walkers use chosen
   coefficients; the comparison with the data is about the frequency and the kind of growth, and the explainers say so.
9. **`LinearWorld` and Tier 5's private methods.** The subclass needs the step's matrix, which Tier 5's `World`
   computes inside `_advance`. If a public hook is needed, that is a logged Tier 5 re-opening of its own.
10. **Tier 8 unbuilt.** The pendulum presets (Galileo, Huygens, Kater, Tacoma's pinned deck, the rigid rod) use Tier 8's
    joints; if Tier 8's calls change when it is built, those presets follow.

## Decisions for the owner

| Id | Question | Recommendation |
|---|---|---|
| Q1 | The proven linear bound for which integrators | all three: the derivation covers forward Euler too, whose bound grows with its state |
| Q2 | The string's displacements held as floats with one rounding radius (as 11c's grid, D11) | accept |
| Q3 | Huygens's clocks without escapements, the cart's damping choosing the opposite step | accept; an escapement as a stretch |
| Q4 | A second trigger in Tier 8's vocabulary, the hanging chain whose bottom falls at once | accept: it makes the owner's thread on finite propagation a failing test |
| Q5 | Materials carry the bar speed alone, from the handbook's thin-rod column, with the bulk column shown beside it | accept |
| Q6 | A third kind of uncertainty, "maximum", σ = a/√3 (JCGM 100:2008, §4.3.7) | accept, as a Tier 0 re-opening |
| Q7 | A handbook integer ending in zeros ("5200 m/s"): half a unit of its last nonzero digit | accept, flagged in the source's note |
| Q8 | Hertz's contact law at Tier 9, beside Hooke's | yes: the springy cradle of steel balls needs it, and it is a spring's law |
| Q9 | A damping below zero, allowed when the scene names its outside source (wind, walkers) | yes, the Laws table flagging energy as fed from outside |
| Q10 | The Millennium Bridge's walkers: Dallard's linear negative damping first, Strogatz's phase oscillators a stretch | accept |
| Q11 | A6.14 registered at Tier 6 and bounded at Tier 9, the overview's row moved from 13b | accept (CLAUDE.md, rule 8: Tier 9's chain is the first class that carries a push at a finite speed) |
| Q12 | Kater against the engine's Earth, which does not turn: shown as a disagreement naming the Earth's turning and shape, with a turning Earth left for Tier 10's rotating coordinates | accept |
| Q13 | Newton's and Laplace's air at Tier 9, with γ given and Tier 12 earning it | accept; Tier 12's plan gains the thread |
| Q14 | A body with no material: rigid by assumption, flagged in the Assumptions panel and carrying no error | accept |
| Q15 | Who traces the unverified data, and where a measured mass on a spring comes from | an agent with library access for the papers and the handbook; for the spring, the papers of D9.23, or the owner's own measurement (a phone's accelerometer, twenty trials, the protocol written down as its source) |
| Q16 | The cycloid's clock (Huygens, 1673) as a Tier 10 preset | accept; noted for Tier 10's plan |
| Q17 | The drive's local error: derived in the notes before commit 11, or estimated by Richardson | derive it first; the estimate stands until then |
| Q18 | How a finite amplitude enters a check against a linear formula (A9.23): exact by the AGM where the period has a closed form, estimated from a half-amplitude run for coupled coordinates, or an amplitude small enough that the correction is bounded below the declared error | exact wherever the AGM gives it (the pendulum, the cubic spring, the twist); the half-amplitude estimate elsewhere until Tier 10's Lindstedt term, proven by nested duals, replaces it (Tier 10's plan, Q3); every check states which it used |

## The trigger to leave

`tests/test_tier9_double_pendulum.py::test_a_double_pendulum_built_from_joints_keeps_its_energy_and_its_slow_mode`.
Two 1 kg disc bobs on distance joints of 1 m (the pivot to the first, the first to the second), in the Earth's pull,
released in the slow normal mode, θ₁ = 2° and θ₂ = √2 × 2°. The test asserts three things: the energy kept within
10⁻⁹ of its start over 20 s; each joint's length within 10⁻⁹ m; and the first bob's angular frequency, from its
crossings, agreeing with the slow mode at 2°. The linear mode is √((2 − √2) g/L) = 2.39845 rad/s; an exact solution
at 2° swings at 2.39820 rad/s, 1.04 × 10⁻⁴ below it (Tier 10's plan, Q3). At Tier 9 the assertion takes the linear
value with a tolerance of 2 × 10⁻⁴ of it, which holds that correction (A9.23); Tier 10's Lindstedt term, proven by
nested duals, then narrows it, as Tier 10's plan proposes. The joint solver's residual and its position correction
exceed the first two tolerances by orders of magnitude; the measured numbers are logged in Tier 9's notes. Deriving the double
pendulum's equations by hand, joint by joint, is the error-prone route the spec names, and a triple pendulum does not
scale (spec, Tier 9). The measured data for Tier 10's register start from the double pendulum's chaos measured on a
real one (T. Shinbrot, C. Grebogi, J. Wisdom and J. A. Yorke, "Chaos in a double pendulum", Am. J. Phys. 60, 491
(1992); cited from memory, to verify).
