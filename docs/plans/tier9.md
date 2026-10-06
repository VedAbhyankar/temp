# Plan: Tier 9, oscillation and waves

Part of `docs/plans/tiers_8_to_13.md`. Package `engine/tier9_oscillation/`. Written on 2026-10-06 from the draft of
the same day, against the plan for Tier 8 (`docs/plans/tier8.md` on branch `wip/plan-tier8`; Tier 8 is planned and not
built), the engine as it stands (Tier 5's `World` and `Law` in `engine/tier5_gravitation/integrators.py`, Tier 6's
`reduced` in `engine/tier6_rotation/body.py`, Tier 1's series in `engine/tier1_vectors/angles.py`) and the
measured-data convention of `docs/DATA.md` (A0.40, `simulation/data.py`). The sections follow the overview's order. A
register of measured data, a section on finite propagation (the owner's thread: a push takes time to cross a body)
and the chapter of the book are added.

## In one paragraph

Tier 8's joint holds a block rigidly, and Tier 6 to 8's bodies pass a push from one end to the other within the step
it is applied. A real block bounces on a spring, and a real slinky released from its top keeps its bottom still for
about 0.3 s, until the news of the release arrives (Cross and Wheatland, 2012). Tier 9 adds the spring as a force
between bodies, Hooke's law earned as the first term of any smooth potential near its minimum; linear damping and a
driving force; resonance and its counterfeit, self-excitation; coupled oscillators and their normal modes; a chain of
masses that carries a push at a finite speed, v = a√(k/m), the speed of sound of the continuum it approaches; and the
first field with a state of its own, a string on a grid, stepped on the scene's clock beside the bodies. With the
chain the engine can say what a rigid body is: the limit of an elastic body whose speed of sound is infinite. The
error of that limit is proven for a uniform bar, (2/3) a τ² for a steady push and Δv τ after a blow, τ the time sound
takes to cross the body. For every linear system the integrator's error is proven, by setting the step's matrix
beside the exact flow's; at a Courant number of exactly 1 the string's scheme is exact on its nodes. The register sets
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
them is part of commit 2 (decision Q15).

### What each model predicts beside the data

g = 9.82022 m/s², the engine's Earth at its ground, unless a row says otherwise. "Plain-float run" marks a number
computed while this plan was written by a short script outside the engine (forward integration in floats, no ranges);
each is read again from the engine's own run when the preset is built.

| What is observed | The older model | Tier 9's model | Measured | What the comparison says |
|---|---|---|---|---|
| Two 1 m pendulums released together at 80° and at 2° (Galileo, D9.2) | the harmonic oscillator, T₀ = 2π√(L/g) = 2.00502 s for both: no lag | the pendulum is an oscillator whose potential is no parabola. Tier 8's exact period gives 2.28070 s and 2.00518 s, a ratio of 1.13741: the wide one falls a whole swing behind after 7.28 swings while its amplitude holds | no difference of one swing over many (Galileo); D9.3 unverified | the claim fails as stated. Air drag shrinks the wide swing and slows the lag; how much, a preset reads from runs (GALILEO_AT_EIGHTY_DEGREES) |
| Huygens's two clocks on one beam (D9.5, D9.6) | two separate pendulums: each keeps its own rate; no locking | two pendulums on a cart held by a dashpot: the in-phase mode moves the cart and the dashpot damps it; the opposite-step mode leaves the cart still and keeps its energy. Any start decays to the opposite step | the opposite step, regained within about half an hour | the linear model gives which state survives; the escapements that keep real clocks swinging are outside it (Q3) |
| Kater's seconds pendulum in London (D9.7) | the engine's Earth, a sphere that does not turn: a seconds pendulum is g/π² = 0.994996 m long | — | 39.13929 in = 0.994138 m, if the inch is 25.4 mm: g = π² L = 9.81175 m/s² | the engine's Earth pulls 863 ppm too hard at London. The Earth turns (at 51.5° N the centrifugal term, ω² R cos² φ, is 0.0131 m/s² with the sidereal rate 7.292115 × 10⁻⁵ rad/s) and it is flattened; the engine's sphere has neither. The verdict in σ waits for Kater's uncertainty and the scale's inch |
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
and labelled so in the Springs panel and the explainer (A9.20).

