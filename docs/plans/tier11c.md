# Plan: Tier 11c, fields that move, and the end of instantaneous action

Part of `docs/plans/tier11.md`, the index of Tier 11's four sub-tiers. Package `engine/tier11c_fields_that_move/`.
Written on 2026-10-06 from the 11c section of the draft, in the form of the finished Tier 8 plan, against 11a's and
11b's plans, Tier 5's environment (`engine/tier5_gravitation/fields.py`), Tier 9's chain and string
(`docs/plans/tier9.md`), the overview's sections 4 and 7, and the gravitational thread of
`docs/plans/beyond_tier_13.md` (on branch `claude/gallant-bardeen-orf5fm`). Assumption ids A11.33 to A11.53; data ids
D11c.n.

## In one paragraph

In 11b a current switched on in a ring pushes a charge 1 m away at once, where light needs 3.16886 ns to cross the
0.95 m from the ring's nearest point. 11c ends instantaneous action for electromagnetism. Charge conservation forces
Maxwell's displacement current; with it a changing B makes a curling E and a changing E makes a curling B, and
together they travel at c = 1/√(μ₀ ε₀), the speed Weber and Kohlrausch found among capacitors and coils in 1856 and
Fizeau and Foucault measured for light. The engine holds the field two ways, the user's choice at any moment: on a
Yee grid, E and B each a state stepped by alternating half-steps of Faraday's and Ampère–Maxwell's laws; and as the
Liénard–Wiechert field of each point charge, computed from the charge's own recorded trajectory at the moment its
light left. Fields carry energy and momentum: two charges moving at right angles push each other unequally, and the
field's momentum changes by exactly what the charges' forces leave over. Then the plan looks back over every force
the engine has, contact, joints, springs, gravitation, electromagnetism, and keeps each instantaneous model as a limit
whose error is set by the time a signal takes to cross the scene against the time in which the sources move. The
honest limit of the grid is said plainly: its dispersion has an exact formula for each plane wave, and no practical
proven bound for a scene with sources, boundaries and matter, so its truncation is a registered estimate by grid
refinement.

## The trigger, against what was measured

### What 11b does

`tests/test_tier11b_wiggle_and_wait.py::test_a_charge_one_metre_away_feels_nothing_before_light_could_reach_it`, 11b's
last commit. 11b's ring (radius 5 cm, 0.26650 μH, 1.72414 mΩ) is driven by an EMF of 1 V switched on at t = 0. Its
current starts rising at 1 V/L = 3.752 × 10⁶ A/s, and 11b's induced field at a charge 1 m away in the ring's plane,
μ₀ a² İ/(4 r²) by the ring's dipole vector potential, is 2.9471 mV/m from the first step: a force of 2.947 pN on a
1 nC charge at t = 1 ns. No influence can reach the charge before the light from the ring's nearest point,
0.95 m/c = 3.16886 ns, and none from its far side before 1.05 m/c = 3.50242 ns. The test asserts zero force at 1 ns
and at 3.1 ns, and fails.

### What nature does: the register of measured data

"Verified" says what was checked on 2026-10-06 with web search alone; every fetch was blocked, and the search budget
ran out before the items marked unverified (the index, *The data*).

| Id | Figure, as the source gives it | Source | Uncertainty stated | Verified | Used by |
|---|---|---|---|---|---|
| D11c.1 | The eclipse of Io expected on 9 November 1676 would come ten minutes late, and did; light takes about 22 minutes to cross the diameter of the Earth's orbit | O. Rømer, announced to the Académie in September and 21 November 1676; "Démonstration touchant le mouvement de la lumière", *Journal des sçavans*, December 1676 | none | the prediction, its confirmation, the 22 minutes and the Journal's printing, from search summaries; the article's day and pages from memory | ROMERS_IO |
| D11c.2 | A toothed wheel of 720 teeth chopping a beam sent 8633 m from Suresnes to Montmartre and back: 315 300 km/s, as summaries convert it | H. Fizeau, "Sur une expérience relative à la vitesse de propagation de la lumière", *C. R. Acad. Sci.* 29, 90–92 (1849) | none | the wheel, the distance, the printing and the converted figure, from search summaries; Fizeau's own figure (in leagues) and the rate of the first eclipse **to read** | FIZEAUS_WHEEL |
| D11c.3 | 298 000 km/s, accurate to about 500 km/s, by a rotating mirror | L. Foucault, *C. R. Acad. Sci.* 55, 501–503 and 792–796 (1862) | ± 500 km/s (its kind, a standard uncertainty or a limit, to read) | the figure, its uncertainty and the pages, from search summaries | the lesson's table |
| D11c.4 | Weber and Kohlrausch's ratio of units, 310 740 000 m/s (D11b.5) | as D11b.5 | as D11b.5 | as D11b.5 | the lesson's table |
| D11c.5 | Maxwell set the velocity of transverse undulations from Weber and Kohlrausch, 310 740 000 m/s, beside Fizeau's 314 858 000 and Foucault's 298 000 000 m/s, and wrote that they agree so exactly that light must be the same medium's undulations | J. C. Maxwell, "A dynamical theory of the electromagnetic field", *Phil. Trans. R. Soc.* 155, 459–512 (1865), Part VI | none | the three figures and the inference, from search summaries (M. Longair's commentary, *Phil. Trans. R. Soc. A* 373, 20140473 (2015)) | the lesson |
| D11c.6 | Electric waves in air, their length measured from the sparks of a detector moved through a hall and their frequency calculated from the oscillator's capacitance and inductance: a speed comparable to light's (about 2.8 × 10⁸ m/s, as one secondary summary gives it); along wires, about 1.6 times slower, a conflict with Maxwell's theory; repeated in a larger hall by É. Sarasin and L. de la Rive (1890–91), the two speeds equal, the conflict traced to reflections in Hertz's room | H. Hertz, "Über die Ausbreitungsgeschwindigkeit der electrodynamischen Wirkungen", *Sitzungsber. Preuss. Akad. Wiss.*, 10 February 1888, pp. 197–210; J. Z. Buchwald, C.-P. Yeang, N. Stemeroff, J. Barton and Q. Harrington, "What Heinrich Hertz discovered about electric waves in 1887–1888", *Arch. Hist. Exact Sci.* 75, 125–171 (2021) | to read | the papers and the story, from search summaries; the figures 2.8 × 10⁸ m/s and 1.6 **unverified** in a primary source | HERTZS_STANDING_WAVES |
| D11c.7 | c = 299 792 458 m/s exactly, by the definition of the metre of 1983; the last measurement before it, 299 792 456.2 ± 1.1 m/s | the 17th CGPM (1983); K. M. Evenson et al., *Phys. Rev. Lett.* 29, 1346 (1972) | ± 1.1 m/s | **unverified** (from memory) | the lesson's table |
| D11c.8 | The speed of gravity at least 7 × 10⁶ times light's, from the Moon's motion, if gravity were carried by a stream of finite speed | P.-S. Laplace, *Traité de mécanique céleste*, Vol. IV (1805), Book X, ch. VII | the bound | the bound, the volume, book and chapter, from search summaries (S. Carlip, "Aberration and the speed of gravity", *Phys. Lett. A* 267, 81 (2000), arXiv gr-qc/9909087) | LAPLACES_DELAYED_PULL |
| D11c.9 | GW170817 and GRB 170817A arrived 1.74 ± 0.05 s apart; the speed of gravitational waves equals c within −3 × 10⁻¹⁵ and +7 × 10⁻¹⁶ of it | B. P. Abbott et al. (LIGO, Virgo, Fermi GBM, INTEGRAL), "Gravitational waves and gamma-rays from a binary neutron star merger: GW170817 and GRB 170817A", *Astrophys. J. Lett.* 848, L13 (2017) | as given | the delay, its uncertainty and the bound, from search summaries | the look-back |
| D11c.10 | The speed of sound in mild steel: shear waves 3235 m/s; compression waves 5890 to 5960 m/s, depending on the table | engineering tables compiled from the *American Institute of Physics Handbook* and others | none printed | the shear figure, and the disagreement between tables, from a search summary; **unverified** in a primary table (Kaye and Laby to read) | PUSH_A_LONG_ROD's real-material note |
| D11c.11 | The aberration of starlight, about 20″, explained by the Earth's speed over light's | J. Bradley, *Phil. Trans. R. Soc.* 35, 637 (1729) | to read | **unverified** (from memory) | the look-back: the analogy Laplace used |
| D11c.12 | The pressure of light on a mirror, measured | P. Lebedew, *Ann. Phys.* 6, 433 (1901); E. F. Nichols and G. F. Hull, *Phys. Rev.* 13, 307 (1901) | to read | **unverified** (from memory) | the lesson: the field's momentum measured |

### What each model predicts beside the data

**The speed of light.** Maxwell's theory predicts 1/√(μ₀ ε₀), exactly c since the SI defines ε₀ through it; in air,
c/n with n = 1.000293 for yellow light (Edlén's formula for standard air, to source in 11d's register),
299 704.6 km/s.

| Measurement | Figure | Maxwell's prediction | Gap |
|---|---|---|---|
| Rømer, 1676 (D11c.1) | 22 minutes across the orbit's diameter | 2 AU/c = 998.01 s = 16.633 minutes (the IAU's astronomical unit, exact since 2012) | +32%: Rømer's timings and the size of the orbit known in 1676 |
| Fizeau, 1849 (D11c.2) | 315 300 km/s in air | 299 704.6 km/s | +5.2%; no uncertainty printed: his individual observations are sought for an uncertainty estimated from their scatter, labelled; until then no verdict |
| Weber and Kohlrausch, 1856 (D11c.4) | 310 740 km/s, a ratio of units | 299 792.458 km/s | +3.65% |
| Foucault, 1862 (D11c.3) | 298 000 ± 500 km/s in air | 299 704.6 km/s | −3.41 σ, "in tension", if the ± 500 is one standard deviation; "disagrees" if it is a limit of error |
| Hertz, 1888 (D11c.6) | about 2.8 × 10⁸ m/s in air (secondary) | 299 704.6 km/s | about −7%, with his oscillator's frequency calculated from its capacitance and inductance |
| Evenson et al., 1972 (D11c.7) | 299 792 456.2 ± 1.1 m/s | 299 792 458 m/s | −1.64 σ, "agrees" (the metre was then defined to make c this exact number) |

Rows whose source prints no uncertainty carry no verdict until one can be estimated from the source's own repeated
readings, labelled so; half a unit of the last printed digit is used for none of them (index, Q11.4). Maxwell's own
inference in 1865 rested on the first rows: three figures from two kinds of experiment, light's and the
bench's, within 5% of one another (D11c.5).

**Gravitation's speed.** Newton's instantaneous pull (Tier 5, A5.1) predicts that a gravitational signal from a
source 40 Mpc away (the distance of GW170817's galaxy, to read) arrives with no delay at all, about 1.3 × 10⁸ years
before the gamma rays that left with it. The two arrived 1.74 ± 0.05 s apart (D11c.9): the speed of gravity equals c
within a few parts in 10¹⁵. Laplace's model of a finite-speed pull needed at least 7 × 10⁶ c to keep the Moon's orbit
as observed (D11c.8). General relativity predicts c exactly, with the aberration Laplace feared cancelled by the
field's velocity-dependent terms (below).

**Hertz's two speeds.** Maxwell's theory predicts the same speed for waves in air and along a wire in air; Hertz's
room gave 1.6 times slower along the wire, Sarasin and de la Rive's larger hall gave equal speeds, and Buchwald and his
colleagues' replication (2021) traces the difference. The preset shows the method: standing waves against a
conducting wall, nodes λ/2 apart, c = 2 × (node spacing) × f, and what a wall's reflection does to a small room.

## The physics, and why each law must be so

**The displacement current is forced by charge conservation.** The divergence of a curl is zero. So Ampère's law,
curl B = μ₀ J, demands div J = 0 everywhere and always: charge could never pile up, and a capacitor could never charge.
Charge conservation says ∂ρ/∂t + div J = 0, and Gauss's law says ρ = ε₀ div E. Together they make J + ε₀ ∂E/∂t
divergence-free, and

    curl B = μ₀ J + μ₀ ε₀ ∂E/∂t

is the one law consistent with both (Maxwell, 1865). 11b's capacitor paradox resolves: between the plates the
current is ε₀ ∂E/∂t, and ∮ B · dl round the wire gives one answer whatever surface it bounds.

**Each field's change makes the other, and the pair travels at c.** In empty space, Faraday: curl E = −∂B/∂t;
Ampère–Maxwell: curl B = μ₀ ε₀ ∂E/∂t. Take the curl of the first and use the second:
curl curl E = −μ₀ ε₀ ∂²E/∂t², and with div E = 0, ∂²E/∂t² = (1/μ₀ ε₀) ∇²E. A wave, at 1/√(μ₀ ε₀) = 299 792 458 m/s,
from two constants measured on a bench with capacitors and coils: Weber and Kohlrausch's ratio of units, now
explained. Light is this wave (Maxwell, 1865); Hertz made it with sparks (1888).

**The field at a place is the source's past.** If the field's news travels at c, the field here and now depends on the
source where it was when the news left: at the retarded time t_r, the root of c (t − t_r) = |x − r(t_r)|. For a
source slower than light the root is unique, since g(t_r) = c (t − t_r) − |x − r(t_r)| falls strictly as t_r grows
(its slope is −c plus at most |v| < c). The potentials are the retarded integrals of charge and current (Lorenz
gauge), and for a point charge they give Liénard and Wiechert's field:

    E = (q/4π ε₀) [ (n − β)(1 − β²)/(κ³ R²) + n × ((n − β) × β̇)/(c κ³ R) ],  B = n × E/c,

evaluated at t_r, with n the unit vector from the retarded place, R the distance, β = v/c, κ = 1 − n · β. The factor
κ counts the charge's own motion during the light's flight. The first term falls as 1/R²: Coulomb's field, squashed
for a fast source. The second falls as 1/R and is proportional to the acceleration: radiation.

**A uniformly moving charge's field points to where it is now.** For constant velocity the first term, written in the
charge's present place, is Heaviside's field (1888–89):

    E = (q/4π ε₀) (1 − β²) R_p/(R_p³ (1 − β² sin² ψ)^(3/2)),

R_p the vector from the present place and ψ its angle to the velocity. It points away from the present place, though
it was sent from the retarded one: the retardation and the velocity terms cancel the aberration exactly. Its size
lies between (1 − β²) and γ times Coulomb's, so the instantaneous field errs by at most γ − 1 ≤ β²/(2(1 − β²)) along
the side and β² along the motion: within β²/(1 − β²), a proven bound (A11.48). This cancellation is the key to
gravitation's case below.

**Why radiation falls as 1/R (J. J. Thomson's kink).** A charge moving steadily and then stopped within a short time
τ: outside the sphere that light has reached since it stopped, the field lines still point to where the charge would
be had it gone on; inside, to where it is. The lines join across a shell of thickness c τ running outward at c, and
the kink in them is a field across the line of sight whose size, from the geometry alone, grows in proportion to R
relative to the Coulomb field's 1/R²: it falls as 1/R. The energy flux E²/(μ₀ c) through a sphere of area 4π R² is then
the same at every R: the energy leaves for good. Summed over directions, Larmor's power, P = q² a²/(6π ε₀ c³); for a
dipole p₀ cos ωt, ⟨P⟩ = p₀² ω⁴/(12π ε₀ c³), strongest across the dipole and zero along it (sin² θ). The ω⁴ is why the
sky is blue: air's molecules, driven by sunlight, radiate (700/450)⁴ = 5.855 times more at 450 nm than at 700 nm.

**Energy and momentum in the field.** Dot Faraday's law with B/μ₀ and Ampère–Maxwell's with E, subtract, and use
div(E × B) = B · curl E − E · curl B:

    ∂u/∂t + div S = −J · E,  u = ½ (ε₀ E² + B²/μ₀),  S = E × B/μ₀:

the field's energy changes by what flows out through its surface and what it gives the charges (Poynting, 1884). In
the same way the field holds momentum, g = ε₀ E × B = S/c² per unit volume, and the force on charges is balanced by
the change of the field's momentum and the stress across a surface. Light pushes a mirror (D11c.12).

**The third law between moving charges, settled.** 11a found the magnetic forces between two moving charges unequal
(A11.13). With the exact fields of 11c the account closes. Let q₁ = q₂ = 1 μC move at β = 0.5 at right angles, driven
at constant velocity (Tier 8's driven bodies): q₂ at the origin moving along y, q₁ at (−1 m, 0) moving along x,
toward q₂. Heaviside's field gives, with F₀ = k q²/d² = 8.98755 mN:

| | On q₁ | On q₂ |
|---|---|---|
| Electric | γ F₀ = 10.3779 mN along −x (q₂'s field across its motion) | (1 − β²) F₀ = 6.7407 mN along +x (q₁'s field along its motion) |
| Magnetic | β² γ F₀ = 2.5945 mN along −y | none (q₁'s B is zero on its line of motion) |
| Sum of the two forces | (−3.6373, −2.5945) mN: neither zero nor along the line | |

The drivers hold the velocities, so the charges' momentum is fixed; the forces' sum flows out of the field, whose
momentum ε₀ ∫ E × B dV changes at +(3.6373, 2.5945) mN. The self-momenta of the two charges are constant for uniform
motion, so the change is in the cross term ε₀ ∫ (E₁ × B₂ + E₂ × B₁) dV, which the engine encloses with ranges: boxes
over a ball of radius R_out, each box's range of the integrand times its volume; the tail beyond R_out bounded in
closed form, the integrand falling as |x|⁻⁴; and two small balls round the charges bounded in closed form, the
singular field's average over each ball's directions being finite (THIRD_LAW_FAILS_AND_THE_FIELD_PAYS; Feynman,
*Lectures* Vol. II, ch. 26 and 27).

**Radiation reaction is left out, with its size.** An accelerated charge radiates energy that its own field should take
from it. The engine shows the radiated energy in the ledger as "radiated" and does not take it from the charge
(A11.46); the fraction it would lose per radian of its motion is τ₀ ω, τ₀ = 2 k q²/(3 m c³) = 6.2664 × 10⁻²⁴ s for an
electron, 1.10 × 10⁻¹² for an electron circling in 1 T.

**In two dimensions a flash never ends.** A two-axis grid holds fields constant along z, so each charge on it is a line
of charge, its field falling as 1/r, its radiation as 1/√r. The wave equation's response to a flash in two
dimensions is proportional to H(t − r/c)/√(t² − r²/c²): nonzero at every time after the front arrives, a fading
wake. Huygens's principle, a sharp front with nothing behind it, holds in three dimensions and fails in two
(FLASH_IN_FLATLAND).

**Maxwell's equations fail under Galileo.** A plane wave E_y = E₀ f(x − c t), B_z = E₀ f(x − c t)/c, carried to a
frame moving at v along x by Galileo's rules (x′ = x − v t, t′ = t, E′ = E + v × B, B′ = B), satisfies Faraday's law
and fails Ampère–Maxwell's by (c² − (c − v)²) ∂B′/∂x′: 0.75 c² ∂B′/∂x′ at v = c/2. 13b's trigger.

**What breaks without each law.** No displacement current: Ampère's law fixes B by the currents at every instant, an
elliptic equation with no time in it, and nothing travels: 11b's quasi-static world returns (WITHOUT_DISPLACEMENT_CURRENT).
Faraday's law off: E grows steadily under the curl of a fixed B and no wave forms. Light slowed to 10 m/s: the delay
seen at human scale (SLOW_LIGHT_UNIVERSE).

## Finite propagation, for every force so far

Every interaction the engine computed before 11c acts at once across the scene. Each is the limit of a deeper law
whose influence travels at a finite speed, and each stays in the engine as that limit, with its domain and its error
bound stated. The test of an instantaneous model is one ratio: the time a signal takes to cross the scene (or the
body) over the time in which the sources change. The table is the plan's; its rows enter the readings as
`readings.propagation(scene)`, which lists every interaction in the scene with its speed, the crossing time, the
sources' shortest time scale and the ratio, flagged past the scene's tolerance with the assumption named (A11.52).

| Interaction (tier) | In the engine | Travels in nature at | The deeper model | The ratio | The instantaneous model's error | Preset |
|---|---|---|---|---|---|---|
| A contact between bodies (4, 7) | an impulse that moves the whole of a rigid body at once (A4.5, A7.5) | the speed of sound in the material; in steel about 5900 m/s for compression (D11c.10, to trace) | Tier 9's chain: masses and springs, its long-wave speed a √(k/m) | (L/c_s) over the contact's duration | the centre of mass is exact in both, the impulse being the same; each point's place differs by at most Δv L/c_s, the strain a pulse of velocity jump Δv carries times the body's length: proven for the chain | PUSH_A_LONG_ROD |
| A joint (8) | a constraint kept on velocities at once | the speed of sound in the rod | the stiff spring of Tier 9 | the same | the same bound | — |
| A spring (9) | massless: its two ends feel it at once | its own wave | the spring as a chain of its own mass (9) | m_spring/m | the period's relative error of order m_spring/(6m) (Rayleigh's m_s/3 added to the mass), its remainder estimated | Tier 9's HEAVY_SPRING, proposed |
| Gravitation (5) | Newton's pull from the source's present place (A5.1) | c, within −3 × 10⁻¹⁵ and +7 × 10⁻¹⁶ (D11c.9) | general relativity, out of the engine's scope | (r/c)/T, and (v/c)² | estimated, the bound unproven: post-Newtonian corrections of relative size (v/c)² ≈ G M/(r c²), 9.87 × 10⁻⁹ for the Earth's orbit; their measured consequence, Mercury's perihelion, waits beyond Tier 13 | LAPLACES_DELAYED_PULL |
| Coulomb's and Biot–Savart's fields (11a) | the sources' present places and velocities (A11.8) | c | Liénard–Wiechert (11c) | β and r ω/c | proven for uniform motion: β²/(1 − β²) of the field; the acceleration's share, of relative size a r/c², estimated | WIGGLE_AND_WAIT; HEAVISIDES_FIELD_POINTS_TO_NOW |
| Induction (11b) | −∂A/∂t of the present currents (A11.26) | c | the retarded potentials | ℓ/(c T) | its leading term; the rest estimated | WIGGLE_AND_WAIT |
| A circuit as one current (11b) | the ring's current the same all round at once | c along the wire | the grid's antenna | ℓ ω/c | a radiation resistance of 20 π² (C/λ)⁴ Ω for a small loop of circumference C: 2.4 × 10⁻³⁰ Ω for the trigger's ring at 10 Hz | — |

**Contact at the speed of sound.** Tier 7's impulse moves every point of a rigid body at once. A real body is a lattice
whose push travels as a compression wave, and Tier 9's chain is the engine's model of it: masses m at spacing a joined
by springs k carry long waves at a √(k/m). Push one end of a chain of length L with a sudden velocity Δv: the push
reaches the far end after L/c_s, and until then the near end has moved Δv t while the far end has not; the rigid body
moved both ends together. The centres of mass move identically in the two models, since both receive the same impulse
and the chain's springs are internal (Tier 4's theorem). The places differ by at most Δv L/c_s. With Tier 9's chain of
CHAIN_WAVE_SPEED (5 m/s) over 5 m and Δv = 0.1 m/s, the bound is 0.1 m, reached at 1 s when the front arrives; for a
25 mm steel ball given 1 m/s it is 4.2 μm. Tier 8's Newton's cradle, whose sequential solver decides by the order of
its points what comes out (Tier 8, risk 8), has its physical answer here: the push crosses the touching balls as a
pulse, and what leaves depends on the contact's force law (NEWTONS_CRADLE_AS_A_CHAIN, a proposal for Tier 9's
springs: linear springs scatter the pulse into several balls; Hertz's contact law, F ∝ δ^(3/2) (1882, to source),
keeps it nearly whole).

**Gravity at the speed of light.** Laplace (1805) asked what a pull of finite speed would do to an orbit (D11c.8). In
his model gravity is a stream flowing toward the Sun; a planet moving at v meets it at an angle v/c_g, as a runner meets
rain, and feels a part (v/c_g) F of the pull against its motion. The orbit shrinks and its mean motion grows: a secular
acceleration. Comparing it with the Moon's observed secular acceleration bounded c_g above 7 × 10⁶ c. Set c_g = c: the
Earth's orbit would lose energy at F v²/c, its radius shrinking at 2 v²/c = 5.92 m/s, 187 000 km a year. A pull toward
the source's retarded place does the opposite in a binary: each star is pulled toward where the other was, a little
behind it in their rotation, so the pull has a part along the motion, and the separation grows by 4π v/c_g of itself
each orbit, to first order. Neither happens: the orbits of the planets are stable over billions of years, and binary
pulsars shrink at the rate gravitational radiation predicts (`beyond_tier_13.md`, Tier 15d). The resolution is the one
Heaviside's field shows for a charge: a field that travels at c from a source in uniform motion points to the source's
present place, the velocity-dependent terms cancelling the aberration exactly. In electromagnetism the cancellation
holds for uniform velocity, and a charge's radiation reaction appears at order (v/c)³; in general relativity it holds
one order further, and the radiation reaction of an orbit appears at order (v/c)⁵, the quadrupole formula (Carlip,
2000, to verify the orders against the paper). So Tier 5's instantaneous pull is the right first approximation of a
pull that travels at c: its error is of relative size (v/c)², an estimate the engine labels as such, since general
relativity is out of scope. GW170817 measured the speed itself (D11c.9).

LAPLACES_DELAYED_PULL runs three binaries side by side under Tier 5's gravitation with a "what if" speed c_g = 100 v:
Newton's instantaneous pull, circular for ever; a pull toward the retarded place, the separation growing 12.6% an
orbit (4π v/c_g); a pull toward the retarded place carried forward by the retarded velocity, the analog of Heaviside's
field, circular to first order with a drift the run measures at second order. The scene borrows 11c's retarded-time
machinery for a field that keeps A5.1 by default, and is flagged in every reading as a "what if" (A11.51).

**What stays.** Every earlier preset keeps its numbers. The readings' propagation table shows, for a ball bouncing in
the Earth's pull, a light-crossing time of 3.3 × 10⁻⁷ s across a 100 m scene against a flight of seconds; for a stack
of steel boxes, a sound-crossing time of tens of microseconds against a step of 1 ms; each ratio far below the
tolerance, each model inside its domain, and the domain said.

## The mathematics

**The Yee grid.** In one axis: E_y at whole nodes i, B_z at half nodes i + ½; E at whole steps, B at half steps. In two
axes, the polarization that charges in the plane couple to: E_x at (i + ½, j), E_y at (i, j + ½), B_z at (i + ½, j + ½).
Faraday's half-step: B_z ← B_z − (dt/ds)(ΔE_y − ΔE_x) on each cell's edges. Ampère–Maxwell's half-step:
E ← E + c² (dt/ds) (curl B)_discrete − (dt/ε₀) J. The other polarization (E_z, B_x, B_y) is stepped the same way and
used for Brewster's angle at 11d. On the staggered grid the discrete divergence of the discrete curl is identically
zero (each B_z enters the divergence at a node twice with opposite signs), so with charge-conserving deposition
div E − ρ/ε₀ stays at its starting value exactly in exact arithmetic (A11.40).

**Stability and the exact dispersion of each plane wave.** A plane wave e^(i(k · x − ω t)) on the grid obeys

    (sin(ω dt/2)/(c dt))² = Σ_i (sin(k_i ds/2)/ds)²,

the scheme's exact phase error, mode by mode and direction by direction (Taflove and Hagness, ch. 4). Real ω for every
k requires the Courant number S = c dt/ds ≤ 1/√d (A11.36). The phase speed's error with N cells a wavelength:

| N | S | Along an axis | Along a diagonal |
|---|---|---|---|
| 10 | 0.5 | −1.241% | −0.415% |
| 20 | 0.5 | −0.309% | −0.103% |
| 40 | 0.5 | −0.077% | −0.026% |
| 20 | 1/√2 | −0.207% | exact |

In one axis at S = 1 the relation reads ω = c k for every k: the scheme is exact on its nodes, the discrete d'Alembert
solution (the "magic time step", as at Tier 9's string; A11.37).

**What the dispersion relation proves, and what it does not.** For a single plane wave on an unbounded (or periodic)
uniform grid, the relation gives the grid's phase error exactly, a proven fact about the scheme. For a field that is a
sum of such waves with a known spectrum (a Gaussian pulse in vacuum, its spectrum's tail below a stated level), a
bound on the field's error at time t follows by summing each mode's |e^(i(ω_grid − ω) t) − 1| over the spectrum plus
the tail: provable, and the plan proves it for the 1D and 2D vacuum pulses of the acceptance presets. A scene with
charges switched on abruptly, an absorbing layer, a conducting wall or (at 11d) matter breaks the mode analysis: the
modes couple at every boundary and source, and no practical proven bound on the field's error exists. There the
truncation is a registered estimate (A11.38): a run at half the cell and half the step at the same Courant number,
the gap scaled by 4/3 (Richardson for a second-order scheme); where the scene allows, a third run at a quarter checks
that the observed order is near 2, and the estimate is flagged when it is not. Beside it the panel reads the exact
phase error of the scene's dominant wavenumber.

**The discrete energy.** In vacuum without sources the Yee scheme keeps W = ½ Σ (ε₀ |Eⁿ|² + B^(n−½) · B^(n+½)/μ₀) ds^d
exactly. For S < 1/√d, W is positive and equivalent to the plain energy, (1 − S√d) E_plain ≤ W ≤ (1 + S√d) E_plain
(the factors derived in the notes before commit 4, from the bound on the discrete curl's norm, 2√d/ds).

**The grid's rounding, bounded by its energy** (decision D11). The grid holds plain floats in lists. Each half-step
adds rounding at most a few units of the last place times the largest field values, computed each step; the update
is a linear map that does not increase W, so an error injected at one step is carried without growth; the
accumulated rounding error in W's norm is at most the sum of the steps' injections, and turns into a bound on every
component through the equivalence above. One proven radius for the whole grid, added to every value read as a
Quantity (A11.39).

**Charge-conserving deposition.** A charge moving from one place to another within a step deposits the current whose
discrete divergence is exactly minus the change of the grid's charge density: J. Villasenor and O. Buneman, *Comput.
Phys. Commun.* 69, 306 (1992), for linear weights in two axes; T. Zh. Esirkepov, *Comput. Phys. Commun.* 135, 144
(2001), for any shape. The grid's field is interpolated to the charge with the same weights.

**The absorbing boundary.** A perfectly matched layer in its convolutional form (J. A. Roden and S. D. Gedney,
*Microw. Opt. Technol. Lett.* 27, 334 (2000); after J.-P. Berenger, *J. Comput. Phys.* 114, 185 (1994)): a layer of
cells whose coordinate is stretched into the complex plane, graded so that a wave entering is absorbed with little
reflection. Its reflection is measured by sending a test pulse into it and reading the energy that returns, declared
as the boundary's (A11.41).

**The retarded time and the recorded trajectory.** Each charge's trajectory is recorded step by step; between two
steps the place is the integrator's own polynomial (Boris's straight segment at the half-step velocity), so the
retarded time is the root of the run's own path. g(t_r) falls strictly, so a bracket of recorded steps holds one root,
and bisection on it with ranges proves its range (A11.43). For a charge whose recorded history is shorter than the
light time (the scene's start), the field is that of the charge resting at its first place for all earlier time,
and the reading says so.

**Fields of a point charge.** Liénard–Wiechert's E and B at t_r; Heaviside's field for uniform motion; the dipole's
fields for an oscillating pair; Larmor's power; ⟨S⟩ = μ₀ p₀² ω⁴ sin² θ/(32 π² c R²) at distance R in the far zone,
which begins beyond about λ/(2π).

**Field momentum enclosed.** For two charges driven at constant velocities, the interaction momentum
ε₀ ∫ (E₁ × B₂ + E₂ × B₁) dV over all space is enclosed by: boxes with ranges over a ball of radius R_out; the tail
beyond R_out, where the integrand is at most C/|x|⁴, bounded by 4π C/R_out; and balls of radius ε round each charge,
bounded by the other charge's field's largest size there times k q times 4π ε (the details in the notes before commit
11). The time integral of F₁ + F₂ between two moments is enclosed by the same arithmetic on sub-intervals.

## Numerical methods and their declared error

| What | Method | Error declared, in this engine's terms |
|---|---|---|
| A one-axis grid at S = 1 in vacuum | Yee | exact on its nodes: rounding alone, proven (A11.37, A11.39) |
| A plane wave or a Gaussian pulse in vacuum on a periodic grid | Yee | proven from the dispersion relation, mode by mode, with the spectrum's tail |
| Any other grid run (sources, absorbing layers, walls, matter) | Yee | estimated by refinement (A11.38): half cell and half step, gap × 4/3, the observed order checked; the dominant wavenumber's exact phase error read beside it. No proven bound is claimed |
| The grid's rounding | floats in lists | proven: one radius from the discrete energy (A11.39) |
| Gauss's law on the grid | the staggered identity and charge-conserving deposition | proven to rounding; the residual div E − ρ/ε₀ read and drawn |
| An absorbing layer | the convolutional PML | measured: a test pulse's reflected energy, declared |
| A conducting wall | tangential E set to zero | exact |
| Charges on the grid | Boris, fields interpolated with the deposition's weights | estimated (A5.6); the grid's self-force on a moving charge measured; a charge faster than the grid's slowest phase speed flagged (numerical Cherenkov radiation, B. B. Godfrey, *J. Comput. Phys.* 15, 504 (1974), to verify) |
| Retarded fields | Liénard–Wiechert at the bisected retarded time | proven for the recorded trajectory; the trajectory's own range is its integrator's |
| Charges under one another's retarded fields | Boris with each other's history | estimated (A5.6) |
| Two driven charges' field momentum | boxes with ranges; closed-form tail and balls | proven enclosure |
| A dipole's power through a circle | Gauss–Legendre | estimated by halving; Larmor's closed form beside it |
| The instantaneous model against the retarded | Heaviside's bound | proven for uniform motion; estimated with acceleration (A11.48) |

## Engine additions

`engine/tier11c_fields_that_move/`, the `math` module alone; its names may use 11c's words (`retarded`, `yee`,
`poynting`, `radiat…`) and avoid 11d's. Two engine agents share it: the grid (E1) and the retarded fields with the
look-back (E2).

| Module | Holds | Forced by (the failing test that opens it) |
|---|---|---|
| `yee_line.py` | `YeeLine(cells, length, boundary, courant)`: sheets of charge and current, `half_step_faraday`, `half_step_ampere`, `probe` | the trigger for sheets (commit 2) |
| `grid_rounding.py` | `GridRounding`: the discrete energy, the rounding injected per step, the one radius | a sheet's field read as a Quantity with a proven radius (commit 3) |
| `yee_plane.py` | `YeePlane(nx, ny, cell, polarization, boundary, courant)`: `paint`, `probe`, `energy`, `momentum`, `poynting`, `gauss_residual`, the curl about to be applied | PAINT_B_WATCH_E (commit 4) |
| `dispersion.py` | `phase_error(k, cell, courant, axes)`, `pulse_error_bound(spectrum, t)` | a Gaussian pulse's error proven on a periodic grid (commit 4) |
| `refinement.py` | `refined_estimate(run, factor)`, `observed_order(runs)` | the 2D truncation estimate (commit 5) |
| `boundaries.py` | `MatchedLayer(thickness, grading)`, `ConductingWall`, `Periodic`; `measure_reflection` | a pulse leaving the grid (commit 6) |
| `deposition.py` | `deposit(charge, before, after, grid)`, `interpolate(grid, at)` | a moving charge keeps Gauss's law on the grid (commit 7) |
| `retarded.py` | `Trajectory`, `retarded_time`, `lienard_wiechert`, `heaviside_field`, `RetardedField(Field)` | the trigger for point charges (commit 8) |
| `radiation.py` | `larmor_power`, `dipole_power`, `dipole_pattern`, `radiation_reaction_fraction` | RADIO_ANTENNA_RADIATES (commit 9) |
| `field_momentum.py` | `energy_density`, `poynting_vector`, `momentum_density`, `interaction_momentum` (the enclosure) | THIRD_LAW_FAILS_AND_THE_FIELD_PAYS (commit 11) |
| `propagation.py` | `crossing_ratio(size, speed, time_scale)`, `instantaneous_field_bound(beta)`, `rigid_push_bound(dv, length, sound_speed)`, `delayed_pull(kind)` for the gravitational "what if" | the look-back (commit 13) |
| `galilean.py` | `galilean_fields`, `ampere_maxwell_residual` | 13b's trigger (commit 15) |
| `assumptions.py` | A11.33 to A11.48 | commit 16 |

**Excluded, though tempting:** three-axis grids beyond tests (a 100³ grid has 25 times the cells of a 200² one and
twice the components, about a second a step in floats); matter on the grid (11d); radiation reaction (A11.46, its
bound shown); dispersive media; relativistic charges and the relativistic Boris step (13b; 11c flags a charge past
the Newtonian bound); the Darwin Lagrangian of slow charges (the retarded formulation covers its domain); general
relativity and gravitational waves (beyond Tier 13).

## Re-openings this tier forces

| Earlier tier | File, class or assumption | Change | Why | Commit title |
|---|---|---|---|---|
| 5 | A5.1's wording; the readings | instantaneous action is gravitation's assumption; electromagnetism relaxes it; the scene's G M/(r c²) shown as the size of what Newton's pull leaves out, labelled an estimate | the end of instantaneous action for electromagnetism | `tier5: instantaneous action is gravitation's assumption` |
| 4 | A4.3 | an isolated system's momentum includes its field's | the charges' forces' sum | `tier4: an isolated system's momentum includes its field's` |
| 3 | A3.5; the energy ledger | the field's energy, and "radiated" | Poynting's theorem | `tier3: the energy account includes the field's` |
| 4, 7 | A4.5, A7.5's wording | a push crosses a rigid body at once: the limit of Tier 9's chain, its bound Δv L/c_s declared where a scene states the material's sound speed | the look-back | `tier4: a rigid push is the limit of a chain`, `tier7: a rigid contact is the limit of a chain` |
| 11a | A11.8 | the instantaneous field's error bounded by A11.48 | the retarded field | `tier11a: the instantaneous field's error, bounded by 11c` |
| 11b | A11.26 | the quasi-static ratio's error bounded by A11.48 | the same | `tier11b: the quasi-static field's error, bounded by 11c` |
| 5 (simulation) | the laws registry (P6) | rows for the field's momentum and energy | A11.45 | `tier5: the laws count the field's momentum and energy` |

## Older models kept as limits

- **Coulomb's and Biot–Savart's instantaneous fields** (11a): within β²/(1 − β²) of the retarded field for a source in
  uniform motion, proven; the acceleration's share, of relative size a r/c², estimated. The instantaneous formulation
  adds the bound to its ranges each step (the overview's `model_bound` mechanism), so beside RADIO_ANTENNA_RADIATES its
  range grows past the field itself beyond r ≈ λ/(2π), where radiation dominates: the instantaneous model fails, shown
  as a range wider than the value. In WIGGLE_AND_WAIT the switch has no time scale, and the model is flagged outside
  its domain from the first step.
- **The quasi-static ring** (11b): the same bound's leading term is its ratio ℓ/(c T).
- **The lumped circuit**: one current round a ring, with a radiation resistance of 20 π² (C/λ)⁴ Ω declared.
- **Tier 5's gravitation**: A5.1 kept, the post-Newtonian estimate (v/c)² shown and labelled.
- **Rigid contacts and joints**: the chain's bound Δv L/c_s.
- **The one-axis grid** is the continuum's limit as ds → 0 at S = 1 in vacuum, exactly; the two-axis grid's, with its
  estimated truncation.
- **A line charge on the two-axis grid** stands for a point charge only qualitatively; the two pictures are labelled,
  and the retarded formulation holds the point charge.

## Assumptions to register

Engine (`engine/tier11c_fields_that_move/assumptions.py`):

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A11.33 | Maxwell's equations with the displacement current; charge is conserved, ∂ρ/∂t + div J = 0, checked on the grid | `yee_plane.YeePlane.half_step_ampere` | |
| A11.34 | Electromagnetic influence travels at c: A5.1 relaxed for electromagnetism; gravitation keeps it | `RetardedField`, `YeePlane` | A5.1, A11.8, A11.26 |
| A11.35 | On the Yee grid E and B are states on staggered places and times, stepped by alternating half-steps | `yee_line`, `yee_plane` | |
| A11.36 | The Courant number is surely at most 1/√d; a larger step is refused | `YeePlane.__init__` | |
| A11.37 | On a one-axis grid at S = 1 in vacuum the scheme is exact on its nodes | `YeeLine` | |
| A11.38 | The grid's truncation is estimated by refinement (half cell, half step, Richardson, the observed order checked); each plane wave's phase error is exact; a proven bound is claimed only for vacuum pulses of known spectrum | `refinement`, `dispersion` | |
| A11.39 | The grid holds floats; its rounding is bounded each step and summed without growth through the discrete energy | `grid_rounding.GridRounding` | |
| A11.40 | Current is deposited so that charge is conserved on the grid; Gauss's law then holds to rounding | `deposition.deposit` | |
| A11.41 | A boundary absorbs (its reflection measured and declared), conducts (tangential E zero) or wraps | `boundaries` | |
| A11.42 | A two-axis grid holds fields constant along z: its charges and currents are lines across the plane | `YeePlane` | A5.20 (point charges in a plane through space) holds in the retarded formulation |
| A11.43 | A retarded field is Liénard–Wiechert's from the charge's recorded trajectory at its retarded time, unique for \|v\| < c, bracketed and bisected | `retarded.retarded_time` | |
| A11.44 | Fields carry energy u, flowing as S = E × B/μ₀, and momentum ε₀ E × B; Poynting's theorem is checked on the grid | `field_momentum` | |
| A11.45 | Momentum and energy are promised counting the field's | `Scene.laws` | A3.5, A4.3 |
| A11.46 | No radiation reaction: a charge's own field does not act on it; the energy radiated is shown as radiated, the fraction lost per radian bounded by τ₀ ω | `radiation.radiation_reaction_fraction` | |
| A11.47 | Charges on the grid feel the field interpolated with the deposition's weights; the self-force is measured; a charge faster than the grid's slowest phase speed is flagged | `deposition.interpolate` | |
| A11.48 | An instantaneous model of the field errs by at most β²/(1 − β²) for a source in uniform motion; the acceleration's share is estimated; past the tolerance the model is flagged outside its domain | `propagation.instantaneous_field_bound` | A11.8, A11.26 |

Simulation:

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A11.49 | The electromagnetic field's formulation (instantaneous, retarded or grid) is chosen at any moment; each change starts a new stretch | `Scene.set_field_formulation` | A5.16 |
| A11.50 | A painted disturbance keeps Gauss's law: any B_z, and E only as a swirl with no divergence | `Scene.paint_field` | |
| A11.51 | A "what if" (c set by changing μ₀ ε₀, the displacement current or Faraday's law switched off, a delayed gravitational pull) is flagged in every reading | `Scene.set_speed_of_light`, `Scene.set_displacement_current`, `Scene.set_faraday`, `Scene.set_gravity_delay` | |
| A11.52 | Every interaction acting at once declares its crossing ratio in the readings; past the tolerance it is flagged with its assumption named | `readings.propagation` | |
| A11.53 | A driven charge's motion is given; its driver supplies momentum and energy from outside, booked | `Scene.add_driven_charge` | A8.9 carried |

## The Scene, the sandbox's controls and views

| Scene call | Sandbox control | Assumption |
|---|---|---|
| `set_field_formulation("electromagnetic", kind)`, kind "instantaneous", "retarded" or "grid" | EM field panel: three buttons; split view to run two at once | A11.49 |
| `add_field_grid(name, bounds, cell, polarization, boundary, courant=0.5)` | EM field panel: the grid's size, cell, polarization ("E in the plane", "E across the plane"), boundary | A11.35, A11.36, A11.41 |
| `paint_field(name, component, centre, width, amplitude)` | the B brush; the E-swirl brush | A11.50 |
| `add_probe(name, at)` | the Probe tool: a click, a graph of E and B there against time | |
| `add_source(name, kind, at, amplitude, angular_frequency, phase=0)`, kinds "dipole", "pulse", "switched current", "sheet" | the Source tool | |
| `add_driven_charge(name, charge, path)` (Tier 8's paths) | Objects panel: "Add a driven charge" | A11.53 |
| `step_half(law)` | Lesson mode: "Faraday: B from the curl of E", "Ampère–Maxwell: E from the curl of B" | A11.35 |
| `set_displacement_current(on)`, `set_faraday(on)`, `set_speed_of_light(c)`, `set_gravity_delay(kind)` | What if group, each flagged | A11.51 |
| `set_gauge("coulomb" or "lorenz")` | the potential layers' gauge | |
| `set_refinement_check(on)` | Run menu: a half-cell, half-step run beside the grid's, its estimate shown | A11.38 |

**Readings.** `readings.field_layers` gains u, S, ρ, J and the Gauss residual; `readings.grid(scene)`: the Courant
number, the cells a wavelength, the dominant wavenumber's phase error, the refinement estimate, the rounding radius,
the boundary's measured reflection; `readings.radiation(scene)`: power through a circle, the pattern, the radiated
energy so far; `readings.propagation(scene)`: the look-back's table for the scene; the energy and momentum ledgers with
the field's rows.

**Views.** The layers of the index, each toggled; the split view, E beside B on one clock, or the instantaneous
formulation beside the retarded one; the light cone of a chosen event drawn as a faint circle of radius c (t − t₀),
"the horizon of influence", so the user sees the far charge stir when the circle reaches it; field lines bent across
Thomson's kink; probes' graphs; the Poynting vector's streamlines. **Disturbing a field:** paint a bump of B_z; press
"Ampère–Maxwell" and a ring of E appears round it (the curl about to be applied drawn first, as its own layer); press
"Faraday" and a ring of B forms outside the first; run, and the rings spread at c. Drag a charge and the ripple leaves
it at c. Dark text on white.

## Presets

**The regime of each scene.** 11c's charges are driven (Tier 8's driven bodies) wherever a scene's claim is about the
fields: the antenna, the kink, the third law's account, Heaviside's field. Their motion is then the scene's choice,
the Coulomb push between them cannot change it, and the drivers' work and momentum are booked (A11.53). The test
charge of WIGGLE_AND_WAIT is held at rest and its force read. Free charges appear on the grid alone, where a scene
states its charges' Coulomb energy against their kinetic energy, as 11a's presets do.

### Acceptance (proposed), and the trigger

| Key | Scene | What it shows, with the numbers to check |
|---|---|---|
| WIGGLE_AND_WAIT | the trigger made to pass, in three formulations side by side | instantaneous: the far charge stirs at once (2.947 pN at 1 ns on 1 nC), flagged outside its domain from the first step, since a switch has no time scale and the crossing ratio ℓ/(c T) is unbounded; retarded: zero force until 3.16886 ns, the ring's far side arriving by 3.50242 ns; grid (a cell of 1 cm, S = 0.5, about 240 steps to 4 ns): the same causal front, the two-axis grid's ring a cylinder of current, labelled |
| SHEETS_IN_ONE_DIMENSION | a sheet shaken in its plane on a one-axis grid at S = 1 | its field, −K(t − \|x\|/c)/(2 ε₀ c) (Feynman, *Lectures* Vol. II, §18-4), reaches a sheet 1 m away at 3.33564 ns exactly; the grid's values equal the formula's on every node to rounding |
| RADIO_ANTENNA_RADIATES | a dipole of p₀ = 1 nC m oscillating at 100 MHz (λ = 2.9979 m), in the retarded formulation | the pattern sin² θ, zero along the dipole; the far zone beyond λ/(2π) = 0.477 m; ⟨S⟩ = 20.685 mW/m² broadside at 10 m; the total, p₀² ω⁴/(12π ε₀ c³) = 17.329 W, beside the run's flux through a circle; on the grid, a line antenna's cylindrical wave |
| PAINT_B_WATCH_E | the lesson mode on a 5 × 5 region of a two-axis grid | a bump of B_z; one Ampère–Maxwell half-step makes a ring of E round it, every number shown; the next Faraday half-step makes B outside; the rings spread at c |

### Inventive scenarios

| Key | One line, with its numbers |
|---|---|
| THIRD_LAW_FAILS_AND_THE_FIELD_PAYS | Two 1 μC charges driven at 0.5 c at right angles, 1 m apart at the moment shown: the forces on them are (−10.3779, −2.5945) mN and (6.7407, 0) mN, summing to (−3.6373, −2.5945) mN; the field's interaction momentum, enclosed by ranges, changes at +(3.6373, 2.5945) mN; the total is kept within its range. |
| HEAVISIDES_FIELD_POINTS_TO_NOW | A charge driven steadily at 0.9 c: its field lines leave its present place, though the field was sent from the retarded one; squashed into a disc across the motion, γ = 2.294 times Coulomb's at the side and 0.19 times along the line; the instantaneous field beside it, outside its domain and flagged. |
| KINKED_FIELD_LINES | A charge driven at 0.3 c and stopped within 1 ns: Thomson's kink, a shell 0.2998 m thick, runs out at c; inside it the lines point to the stopped charge, outside to where it would have been. |
| FLASH_IN_FLATLAND | A flash on the two-axis grid leaves a fading wake behind its front, 1/√(t² − r²/c²); the same flash between sheets in one axis, and from a point charge in the retarded formulation, leaves none. |
| CHOCOLATE_IN_A_MICROWAVE | A cavity with conducting walls driven at 2.45 GHz: its standing wave's hot spots 6.1182 cm apart, and c = 2 × 6.1182 cm × 2.45 GHz, measured as with a chocolate bar in a microwave oven. |
| HERTZS_STANDING_WAVES | A spark-gap oscillator facing a conducting wall at 49.965 MHz (λ = 6 m, chosen): nodes 3 m apart, c recovered as 2 × spacing × f; a small room's side walls added, the reflections shifting the nodes as in Hertz's hall (D11c.6). |
| ROMERS_IO | Tier 5's Earth and Jupiter round the Sun, Io round Jupiter; Io's eclipses seen at the Earth arrive late by the light time, the delay across the orbit's diameter 998.01 s, 16.633 min, beside Rømer's 22 minutes and his ten-minute prediction (D11c.1). |
| FIZEAUS_WHEEL | Fizeau's 720 teeth and 8633 m: the light returning through the next gap is eclipsed first at 12.054 rev/s in air, where Fizeau's 315 300 km/s would put it at 12.681 rev/s (D11c.2). |
| WITHOUT_DISPLACEMENT_CURRENT | A "what if": the term ε₀ ∂E/∂t removed. Ampère's law then fixes B by the currents at every instant, and the grid's run is replaced by the instantaneous formulation's: the far charge answers at once, nothing travels, 11b's world returns. |
| SLOW_LIGHT_UNIVERSE | A "what if": c = 10 m/s. A charge dragged by the mouse sends ripples that visibly crawl; a charge 5 m away answers 0.5 s late. |
| PHASED_ARRAY | Four dipoles λ/2 apart: a phase step of 90° between neighbours steers the beam to 30° from broadside; change the step and the beam swings. |
| WHY_THE_SKY_IS_BLUE | Dipoles driven with equal amplitudes at two frequencies: the higher radiates ω⁴ more, 5.855 times for 450 nm against 700 nm. |
| LAPLACES_DELAYED_PULL | Three binaries with a "what if" pull speed of 100 times the orbital speed: Newton's, circular; toward the retarded place, the separation growing 12.6% an orbit; toward the retarded place carried forward by the velocity, circular to first order (D11c.8). |
| PUSH_A_LONG_ROD | Tier 9's chain, 100 masses over 5 m at 5 m/s, pushed at one end with 0.1 m/s beside a rigid rod of the same mass: the far ends part by up to 0.1 m, the bound Δv L/c_s, reached at 1 s; the centres of mass agree within the ranges throughout. |
| MAXWELL_UNDER_GALILEO | A plane wave seen from a frame moving at 0.5 c by Galileo's rules: Faraday's law holds, Ampère–Maxwell's fails by 0.75 c² ∂B′/∂x′, drawn as a residual layer (13b's trigger). |

## The lesson: a chapter of the book

**Chapter: Fields that move.** Figures drawn from runs into `docs/guide/assets/tier11c/`.

1. *When does the far charge feel it?* The trigger; 11b's answer, "at once"; the question.
2. *A speed from the bench, again.* Weber and Kohlrausch's ratio; Maxwell's table of 1865. Figure: the measurements of
   c from Rømer to Evenson on one axis, each with its uncertainty where it has one.
3. *The current that charge conservation demands.* The displacement current derived; the capacitor's paradox closed.
4. *Two curls that make a wave.* The wave equation; c from μ₀ and ε₀. Interactive: PAINT_B_WATCH_E, one half-step at a
   time.
5. *The field is the source's past.* The retarded time; its uniqueness; the light cone drawn. Interactive:
   WIGGLE_AND_WAIT, three formulations.
6. *Where a moving charge's field points.* Heaviside's field; the cancellation; the instantaneous model's bound.
   Interactive: HEAVISIDES_FIELD_POINTS_TO_NOW.
7. *A kink that runs away.* Thomson's argument; 1/R; Larmor; the antenna; the blue sky. Interactive:
   RADIO_ANTENNA_RADIATES, KINKED_FIELD_LINES.
8. *Energy and momentum in empty space.* Poynting's theorem in two lines; light's pressure; the third law settled.
   Interactive: THIRD_LAW_FAILS_AND_THE_FIELD_PAYS.
9. *Hertz's room.* Standing waves, the wall, the conflict and its resolution. Interactive: HERTZS_STANDING_WAVES,
   CHOCOLATE_IN_A_MICROWAVE.
10. *Flatland's wake.* Two dimensions against three.
11. *The grid and its honest limits.* The Yee cell; the exact dispersion of each plane wave; why no proven bound for
    a scene with walls and sources; the refinement estimate. Figure: the dispersion relation's phase speed against
    direction at N = 10, 20, 40.
12. *Every force, looked back on.* The table of crossing ratios; the push down a rod; Laplace's fear and its
    resolution; GW170817. Interactive: PUSH_A_LONG_ROD, LAPLACES_DELAYED_PULL.
13. *What the model leaves out.* Matter (11d); radiation reaction; the frame of reference (13b's trigger).

**Guide pages.**

- `tier11c_fields_that_move.html`, "Two curls that make a wave": the Yee cell; a half-step at a time on a 5 × 5 grid
  with every number shown; why div curl = 0 on the staggered grid; the dispersion relation's curve against
  direction.
- `tier11c_every_force_travels.html`, "How fast does a push travel?": the look-back's table; the chain's front and
  the rigid rod's bound; Laplace's three binaries; Heaviside's field and the cancellation that keeps orbits stable.

**Notes and walkthrough.** `docs/tier_notes/tier11c.md`; `docs/walkthrough/tier11c.md`.

**Literature.** † confirmed while this plan was written.

- MIT 8.02 Spring 2002 (W. Lewin): Lecture 18, displacement current †; Lecture 22, Maxwell's equations †; Lecture 26,
  travelling waves and standing waves †; Lecture 27, resonance and destructive resonance †; Lecture 28, index of
  refraction and the Poynting vector †.
- MIT 8.03 Fall 2004 (W. Lewin): Lecture 13, electromagnetic waves and Maxwell's equations; 14, accelerated charges,
  the Poynting vector, Rayleigh scattering; 16, standing electromagnetic waves, radiation pressure; 17, wave guides,
  resonance cavities (the overview's confirmations).
- Feynman, *Lectures*, Vol. II: ch. 18 (Maxwell's equations; §18-4, a travelling field), 20 (solutions in free space),
  21 (solutions with currents and charges), 26 (Lorentz transformations of the fields; the third law), 27 (field
  energy and field momentum), 28 (electromagnetic mass); Vol. I: ch. 28 (electromagnetic radiation), 32 (radiation
  damping, light scattering). Chapter numbers from memory, to confirm.
- J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999): ch. 6 (the displacement current, the retarded Green
  function, Poynting's theorem, the conservation of momentum), 9 (radiating systems), 14 (Liénard–Wiechert, Larmor),
  16 (radiation reaction).
- Griffiths, ch. 7.3, 8, 10, 11. Purcell and Morin, ch. 5 (the fields of moving charges), 9.
- L. Susskind and A. Friedman, *Special Relativity and Classical Field Theory*: Lectures 8 (Maxwell's equations),
  9 (the Lagrangian of the field), 10 (mechanical, canonical and Noether momentum).
- A. Taflove and S. C. Hagness, *Computational Electrodynamics: The Finite-Difference Time-Domain Method*, 3rd ed.
  (2005): ch. 2 (the one-dimensional wave equation, the magic time step), 3 (the Yee algorithm), 4 (numerical
  dispersion and stability), 7 (perfectly matched layers). K. S. Yee, *IEEE Trans. Antennas Propag.* 14, 302 (1966).
  Berenger (1994); Roden and Gedney (2000); Villasenor and Buneman (1992); Esirkepov (2001); Godfrey (1974);
  C. K. Birdsall and A. B. Langdon (1991), the particle-in-cell method.
- History and theory: J. C. Maxwell (1865); J. H. Poynting, *Phil. Trans.* 175, 343 (1884); O. Heaviside, *Phil. Mag.*
  27, 324 (1889); J. Larmor, *Phil. Mag.* 44, 503 (1897); A. Liénard (1898); E. Wiechert (1900); J. J. Thomson,
  *Electricity and Matter* (1904), ch. 3; Hertz (1888); Buchwald et al. (2021); Rømer (1676); Fizeau (1849);
  Foucault (1862); Laplace (1805); S. Carlip (2000); Abbott et al. (2017). Citations not marked † were taken from
  memory and are checked when the notes are written. The register D11c.1 to D11c.12.

## Commits, in order

Two engine agents: the grid (E1, commits 2 to 7) and the retarded fields and the look-back (E2, commits 8 to 13), in
parallel after commit 1.

| # | Role | Commit title | The failing test or the check that opens it |
|---|---|---|---|
| 1 | E | `tier5: instantaneous action is gravitation's assumption` | A5.1's wording; the readings show G M/(r c²) labelled an estimate |
| 2 | E1 | `tier11c: the field on a line, stepped by Faraday and Ampère–Maxwell` | the trigger passes for sheets (marker removed): 3.33564 ns, exact on the nodes |
| 3 | E1 | `tier11c: the grid's rounding, bounded by its discrete energy` | a sheet's field read with a proven radius |
| 4 | E1 | `tier11c: the field on a plane, and each plane wave's exact dispersion` | a Gaussian pulse's error within the proven bound on a periodic grid |
| 5 | E1 | `tier11c: the grid's truncation estimated by refinement` | the observed order near 2 for a pulse leaving a source |
| 6 | E1 | `tier11c: absorbing and conducting boundaries` | a pulse into the PML returns less than its declared reflection; a wall's standing wave |
| 7 | E1 | `tier11c: charges on the grid, current deposited to keep Gauss's law` | the residual stays at rounding for a moving charge |
| 8 | E2 | `tier11c: retarded fields from a recorded trajectory` | the trigger passes for point charges: no force before 3.16886 ns |
| 9 | E2 | `tier11c: radiation, Larmor's power and the dipole's pattern` | the antenna's flux through a circle against 17.329 W |
| 10 | E2 | `tier3: the energy account includes the field's`; `tier4: an isolated system's momentum includes its field's` | Poynting's theorem on the grid; the momentum ledger's field row |
| 11 | E2 | `tier11c: field energy, momentum and the Poynting vector` | THIRD_LAW_FAILS_AND_THE_FIELD_PAYS's total kept within its enclosure |
| 12 | E2 | `tier11a: the instantaneous field's error, bounded by 11c`; `tier11b: the quasi-static field's error, bounded by 11c` | the antenna's instantaneous twin: its range grows past its value beyond λ/(2π) |
| 13 | E2 | `tier11c: every force's crossing ratio`; `tier4: a rigid push is the limit of a chain`; `tier7: a rigid contact is the limit of a chain` | PUSH_A_LONG_ROD's ends within Δv L/c_s; the centres of mass equal |
| 14 | E2 | `tier11c: a delayed pull, as a what if` | LAPLACES_DELAYED_PULL's retarded binary grows 12.6% an orbit within its declared error |
| 15 | E | `tier11c: the Galilean test of Maxwell's equations` | 13b's second trigger, a strict expected failure |
| 16 | E | `tier11c: the engine's assumptions A11.33 to A11.48` | `tests/test_tier11c_assumptions.py` |
| 17 | S | `tier5: the laws count the field's momentum and energy`; `tier11c: the grid, the retarded field, sources, probes and driven charges in the Scene` | each call of the Scene table, A11.49 to A11.53, the readings |
| 18 | V | `tier11c: the EM field panel, the brushes, probes, the lesson mode, the light cone, the new layers` | screenshots of each acceptance preset |
| 19 | P | `tier11c: the acceptance presets`; then two or three inventive presets a commit | explainers from runs |
| 20 | D | `tier11c: the notes`, `tier11c: the walkthrough`, `tier11c: a guide to two curls that make a wave`, `tier11c: a guide to how fast a push travels` | `tools/style.py scan` |
| 21 | E | `tier11c: a glass slab the grid cannot hold` (11d's trigger) | a strict expected failure |

## Risks

1. **Speed.** 22.8 ms a step for a 200 × 200 grid in floats on this machine (the overview's P10); a refinement run
   costs eight times a run (four times the cells, twice the steps). The acceptance presets are sized to stay under
   two minutes; the refinement check is a Run-menu choice.
2. **The dispersion bound.** The proven bound for vacuum pulses needs the pulse's spectrum and its tail bounded with
   ranges; if that proves costly, the presets fall back to the registered estimate, said so.
3. **The field-momentum enclosure.** Boxes with ranges over a ball of radius tens of metres round two charges is a
   heavy computation; done at a few moments only, its cost measured at commit 11.
4. **Two pictures of a charge.** A line on the grid, a point in the retarded formulation; every view labels which.
5. **Grid artefacts for fast charges**: self-force and numerical Cherenkov radiation are measured and flagged; charges
   faster than 0.3 c on the grid are flagged by default (question Q3).
6. **The gravitational "what if"** could be read as physics; every reading flags it, and the explainer says which
   pull is nature's.
7. **Unverified data.** Fizeau's own figure, Hertz's figures, Evenson's, Bradley's, Lebedew's and the steel's sound
   speed wait for a reader.

## Decisions for the owner

| Id | Question | Recommendation |
|---|---|---|
| Q1 | The grid in floats with one proven rounding radius (D11) | accept |
| Q2 | Two pictures of a charge, line and point, each labelled | keep both |
| Q3 | Flag charges on the grid faster than 0.3 c | accept, with the measured self-force shown |
| Q4 | Radiation reaction left out, its fraction τ₀ ω shown (D13) | accept |
| Q5 | No proven bound on the grid's dispersion for scenes with sources and walls: a registered estimate by refinement, a proof for vacuum pulses | accept, stated in A11.38 |
| Q6 | The gravitational "what if" (LAPLACES_DELAYED_PULL) | build it, flagged |
| Q7 | The rigid contact and joint as limits of Tier 9's chain, re-wording A4.5 and A7.5 | accept, two logged re-openings |
| Q8 | A propagation table in the readings for every scene | accept: every earlier preset shows its ratios |
| Q9 | Newton's cradle as a chain of springs, for Tier 9 | propose to Tier 9's plan |

## The triggers to leave

- **To 11d.** `tests/test_tier11c_glass_slab.py::test_a_plane_wave_meets_glass_and_four_percent_reflects`: a plane
  wave at normal incidence on a slab of refractive index 1.5; (n − 1)²/(n + 1)² = 0.04 of its energy should reflect.
  The grid holds vacuum alone: `grid.set_permittivity(region, 2.25)` raises `AttributeError`.
- **To 13b.** `tests/test_tier11c_maxwell_under_galileo.py::test_maxwells_equations_hold_in_a_frame_moving_at_half_the_speed_of_light`:
  the Ampère–Maxwell residual of the Galilean-transformed wave, 0.75 c² ∂B′/∂x′ at 0.5 c, where the test asserts zero.
