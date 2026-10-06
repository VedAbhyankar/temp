# Plan: Tier 11b, induction, in the quasi-static limit

Part of `docs/plans/tier11.md`, the index of Tier 11's four sub-tiers. Package `engine/tier11b_induction/`. Written on
2026-10-06 from the 11b section of the draft, in the form of the finished Tier 8 plan, against 11a's plan
(`docs/plans/tier11a.md`), Tier 9's plan (its damped oscillator, `docs/plans/tier9.md`) and the measured-data
convention of `docs/DATA.md` (A0.40). Assumption ids A11.19 to A11.32; data ids D11b.n.

## In one paragraph

A magnet carried at 1 m/s toward a ring of copper wire drives a current round the ring, and the current pushes the
magnet back; in 11a a loop carries the current the user types, and the ring sits dark. 11b adds the magnetic flux
through a ring; Faraday's law, earned from two thought experiments that give one current two explanations; Lenz's
law as the conservation of energy; rings whose current is a state of the scene, with a resistance and a
self-inductance, coupled to one another by Maxwell's mutual inductance of two circles; the energy kept in a ring's
field and the heat its resistance makes; capacitors, which turn a ring into Tier 9's damped oscillator; and the
induced electric field, the first field of the environment whose lines close on themselves and end on no charge.
Eddy currents in a copper tube become a stack of rings, an eddy-current brake the engine can compute. Every field is
still the field of the sources' present state: the quasi-static limit, with its domain stated and its ratio read in
every run. The data: Faraday's ring of 29 August 1831, and Weber and Kohlrausch's 1856 ratio of the electric and the
magnetic units of charge, a speed, 3.107 × 10⁸ m/s, which 11b measures again on its own bench and leaves as a
question for 11c.

## The trigger, against what was measured

### What 11a does

`tests/test_tier11a_magnet_into_a_ring.py::test_a_magnet_pushed_into_a_copper_ring_drives_a_current`, 11a's last
commit. A point magnet of moment p = 1 A m² moves at 1 m/s along the axis of a ring of radius a = 5 cm, bent from
copper wire of radius b = 1 mm. When the magnet is z from the ring's plane the flux through the ring is

    Φ(z) = μ₀ p a²/(2 (a² + z²)^(3/2)),

1.12397 × 10⁻⁶ Wb at z = 10 cm. It changes at |dΦ/dt| = v |dΦ/dz| = (3/2) μ₀ p a² z v/(a² + z²)^(5/2) = 26.9753 μV
there, and at most 215.802 μV, where z = a/2 = 2.5 cm. The ring's resistance with the annealed-copper standard
(D11b.6) is 1.72414 mΩ, and its self-inductance with the current spread through the wire is 0.26650 μH, so its time
constant L/R = 0.15457 ms is short beside the 0.05 s the magnet takes to cross a ring's radius: the current follows
the EMF over R, 15.646 mA at 10 cm and 125.17 mA at its peak, within (L/R²) max|dEMF/dt| = 1.35 mA (below,
*Older models kept as limits*). The current pushes the magnet back with I |dΦ/dz| = 0.42205 μN at 10 cm, and the ring
turns 0.42205 μW into heat. In 11a the ring is a `Loop` whose current the user sets: it reads 0 A, and the test fails.

### What nature does: the register of measured data

"Verified" says what was checked on 2026-10-06 with web search alone; every fetch was blocked and the session's
search budget ran out before the items marked unverified were reached (the index, *The data*).

| Id | Figure, as the source gives it | Source | Uncertainty stated | Verified | Used by |
|---|---|---|---|---|---|
| D11b.1 | An iron ring about 6 inches across, wound with coils of copper wire on its two halves; one coil joined to a battery, the other to a galvanometer: at the moment the battery's circuit was made, a transitory current in the galvanometer, and at the moment it was broken, a transitory current the other way; none while the battery's current was steady | M. Faraday, laboratory diary, 29 August 1831; "Experimental Researches in Electricity", First Series, *Phil. Trans. R. Soc.* 122, 125–162 (1832), read 24 November 1831 | none (no figure) | the date, the ring's size and the transient at make and at break, from search summaries (the Royal Institution's account); the Phil. Trans. pages from memory | FARADAYS_RING; the lesson |
| D11b.2 | A copper disc turned between the poles of a magnet gives a steady current between its axle and its rim | M. Faraday, the same series, autumn 1831 | none | **unverified** (from memory; the paragraph to locate) | FARADAY_DISC |
| D11b.3 | The current induced flows in the direction whose electrodynamic action opposes the motion that induced it | H. F. E. Lenz, *Ann. Phys. Chem.* 31, 483 (1834) | none | **unverified** (from memory) | the lesson; LENZ_REVERSED |
| D11b.4 | A coil's own current, broken, makes a spark larger than a short wire's: self-induction | J. Henry, *Am. J. Sci.* 22, 403 (1832) | none | **unverified** (from memory) | the lesson |
| D11b.5 | The ratio of the electromagnetic to the electrostatic unit of charge, a speed: 3.107 × 10⁸ m/s, quoted by Maxwell (1865) as 310 740 000 metres per second | R. Kohlrausch and W. Weber, experiment of 1855–56, printed as "Elektrodynamische Maassbestimmungen insbesondere Zurückführung der Stromintensitäts-Messungen auf mechanisches Maass", *Abh. Königl. Sächs. Ges. Wiss.* (1857) | to read | the figure and Maxwell's quotation, from search summaries (the Royal Society's commentary by M. Longair on Maxwell's 1865 paper, *Phil. Trans. R. Soc. A* 373, 20140473 (2015)); their paper's title and printing from memory, and the factor √2 between Weber's constant and this ratio **unverified** | TWO_BENCH_CONSTANTS_MAKE_A_SPEED; 11c's lesson |
| D11b.6 | The International Annealed Copper Standard: resistivity 1/58 Ω mm²/m at 20 °C | the IACS, adopted 1913 (US Bureau of Standards Circular 31) | a definition | **unverified** (from memory) | every copper ring |
| D11b.7 | A magnet dropped through a vertical copper tube falls at a steady speed far below free fall; the speed measured against the tube's wall thickness | C. S. MacLatchy, P. Backman and L. Bogan, "A quantitative magnetic braking experiment", *Am. J. Phys.* 61, 1096 (1993) | to read | **unverified** (from memory) | MAGNET_THROUGH_A_COPPER_TUBE |
| D11b.8 | A ring of aluminium over a coil carrying alternating current leaps off | E. Thomson, 1887 | none | **unverified** (from memory) | JUMPING_RING |
| D11b.9 | Electrons accelerated to 2.3 MeV by the induced field of a rising magnetic flux | D. W. Kerst, *Phys. Rev.* 58, 841 (1940) | to read | **unverified** (from memory) | BETATRON |

### What each model predicts beside the data

**Faraday's ring.** Faraday's law with a mutual inductance M between the two coils predicts an EMF −M dI₁/dt in the
second: a pulse while the battery's current rises and another, of the same area M ΔI₁ and the opposite sign, while it
falls; nothing while it is steady. Faraday saw exactly that pattern (D11b.1). He printed no figure, so the lesson sets
the pattern beside the run, with no verdict. The iron that made his pulses large is outside 11b (ferromagnetism), and
the preset rebuilds the experiment with two coaxial rings in air, 5 cm in radius and 5 cm apart:
M = 24.704 nH by Maxwell's formula, a coupling M/L = 0.0927.

**A speed from the bench.** Weber and Kohlrausch measured one charge twice: by the force it gives another charge (its
electrostatic measure) and by the swing it gives a galvanometer's magnet as it flows (its electromagnetic measure).
The ratio of the two measures has the dimensions of a speed. In SI it is 1/√(ε₀ μ₀), exactly c = 299 792 458 m/s
since ε₀ μ₀ c² = 1 is how ε₀ is defined. Their 3.1074 × 10⁸ m/s is 3.65% high. Their own uncertainty is to be read
(D11b.5). DATA.md's `quoted()`, half a unit of the last printed digit, would claim thousands of σ, a verdict on the
printing, and the plan uses it for no historical figure (index, Q11.4): their paper's individual determinations are
sought, to estimate an uncertainty from their scatter, labelled so; until they are read, the figure is history with
the gap stated and no verdict. The comparison 11b makes is different: 11b has no
account of why a ratio of two bench constants should be a speed at all, or why it should be the speed Fizeau measured
for light (11c's register). The lesson leaves that as the chapter's last question.

**The magnet in a copper tube.** For a thin tube (radius a, wall w ≪ a, conductivity σ) and a dipole p falling slowly
along its axis, each ring of the wall carries the current its EMF drives through its resistance, and the drag is

    F = 45 μ₀² p² σ w v/(1024 a⁴)

(derived below), so the magnet falls at the terminal speed v_t = 1024 a⁴ m g/(45 μ₀² p² σ w). MacLatchy, Backman and
Bogan measured terminal speeds against the wall's thickness (D11b.7, to read); the preset sets the ring-stack run and
the thin-tube formula beside their figures once read.

## The physics, and why each law must be so

**Faraday's law from two thought experiments.**

1. Move a ring through a magnet's field. Every charge in the wire moves with the ring at v and feels q v × B (11a's
   Lorentz force). Added round the ring, the push per unit charge is ∮ (v × B) · dl, and a little geometry shows this
   is −dΦ/dt, the rate at which the flux through the ring changes as it moves. A current flows; nothing new is needed.
2. Hold the ring still and move the magnet. No charge in the ring moves, so v × B is zero on every one. Faraday (1831)
   saw the same current. So a changing B must make an electric field that pushes charges round the ring:
   ∮ E · dl = −dΦ/dt, and at each place curl E = −∂B/∂t.

The two cases give one current by two laws: the Lorentz force on moving charges, and an electric field made by a
changing magnetic one. Einstein opened "Zur Elektrodynamik bewegter Körper" (*Ann. Phys.* 17, 891 (1905)) with this
asymmetry: the phenomenon depends on the relative motion alone, and the theory explains it twice
(MAGNET_AND_CONDUCTOR). 13b answers it; 11b shows it.

The "flux rule", EMF = −dΦ/dt, covers both cases for a ring of fixed shape. Where the conductor is a disc or a sliding
contact the rule's circuit is ill defined, and the EMF is computed as ∮ (v × B) · dl over the conductor's moving
material (Feynman, *Lectures* Vol. II, §17-2). The Faraday disc is the standard example: the flux through any circuit
drawn through it does not change, and it gives a steady EMF of ½ B ω a² (FARADAY_DISC).

**An electric field with no source.** The induced E has a curl. By Stokes's theorem a field with a curl does work
round a closed loop, so it is the gradient of no potential, and its lines close on themselves: no charge sits at
either end. In the Coulomb gauge it is E = −∂A/∂t, where A is the vector potential of the changing currents and
moving magnets (11a gives A for each source). The environment's first field of this kind is drawn as closed loops of
arrows round a changing B (the induced-E layer), and its curl, computed by duals, agrees with −∂B/∂t at every sample.

**Lenz's law is energy conservation.** The induced current opposes the change of flux that drives it: the magnet
approaching a ring is pushed back. Were it the other way, a magnet nudged toward a ring would make a current that
pulled it in faster, making more current, pulling harder: kinetic energy from nothing. Faraday's minus sign is
therefore fixed by the conservation of energy, and LENZ_REVERSED runs the world with the sign flipped and the Laws
table reading energy BROKEN.

**Self-inductance and the field's energy.** A ring's own changing current changes its own flux and opposes the change:
an EMF −L dI/dt. To start a current I the source does work ∫ L I dI = ½ L I², which the current returns when it stops:
the energy sits in the magnetic field, B²/(2μ₀) per unit volume (a long solenoid shows it: L = μ₀ n² A ℓ, B = μ₀ n I,
so ½ L I² = (B²/(2μ₀)) A ℓ). This is the first energy the engine keeps in a field and not in a body; 11c makes it
general. Henry's spark (D11b.4) is that energy released when a circuit opens.

**Mutual inductance is symmetric.** The flux one ring sends through another per ampere, M₁₂, equals the flux the
second sends through the first per ampere, M₂₁: Neumann's formula, M = (μ₀/4π) ∮∮ dl₁ · dl₂/r₁₂, is symmetric in the
two rings. For two coaxial circles Maxwell evaluated it with complete elliptic integrals (*Treatise*, 1873, Vol. 2,
art. 701, from memory), which 11a computes by the AGM.

**The circuit is an oscillator.** A ring with a capacitor obeys L q̈ + R q̇ + q/C = EMF, Tier 9's damped oscillator
with L for the mass, R for the damping and 1/C for the stiffness. Energy passes between the capacitor's electric field
and the coil's magnetic field at ω = 1/√(LC): 5.03292 kHz for 1 mH and 1 μF (LC_SLOSH).

**Eddy currents.** A solid conductor in a changing field carries currents wherever the induced EMF finds a closed path.
Where the scene is symmetric about an axis (a magnet moving along a tube's axis) those paths are circles round the
axis, and the conductor is a stack of rings, each with its resistance and its inductance: the engine's eddy currents
(A11.29). Each ring heats; the magnet slows; its lost energy is the rings' heat. For slow motion (each ring's L/R
short beside the time the magnet takes to pass it) each ring carries EMF/R, and summing the heat gives the thin
tube's drag: with a ring of height dz carrying EMF v |dΦ/dz| through a resistance 2π a/(σ w dz),

    P = v² σ w/(2π a) ∫ (dΦ/dz)² dz = v² σ w μ₀² p² (9 a³/(8π)) ∫ z²/(a² + z²)⁵ dz = (45/1024) μ₀² p² σ w v²/a⁴,

using ∫ z²/(a² + z²)⁵ dz = 5π/(128 a⁷) over the whole axis. The drag is P/v.

**The quasi-static limit.** Every field in 11b is computed from the sources' present currents and places, as if the
field knew at once what the sources did. That holds while light crosses the scene in a time short beside the time in
which the sources change: the ratio ε = ℓ/(c T), ℓ the scene's size and T the shortest time over which a source
changes. For the trigger, a 10 cm scene and a magnet that changes the flux over 0.1 s: ε = 3.3 × 10⁻⁹. For LC_SLOSH at
5 kHz in a 10 cm scene: 1.7 × 10⁻⁶. The ratio is read in every run and flagged past the scene's tolerance (A11.26); 11c
bounds the error it measures.

**Ampère's law at a charging capacitor.** ∮ B · dl = μ₀ I through any surface bounded by the loop: a surface pierced by
the wire carries I, one passing between the plates carries nothing. Two answers for one loop. 11b states the
contradiction and leaves it: 11c's displacement current resolves it.

**What breaks without each law.** No Faraday's law: no generator, no transformer, the ring dark. Lenz reversed:
perpetual acceleration (LENZ_REVERSED). No self-inductance: a current switched on would jump to EMF/R in no time,
and a circuit broken would stop its current with no spark. Induction switched off: the magnet falls through the copper
tube at g.

## The mathematics

**Flux.** Φ = ∫ B · dA over a surface bounded by the ring = ∮ A · dl round it (Stokes; Tier 5's curl). For a dipole on
the ring's axis, the closed form above. For a dipole off the axis, ∮ A · dl with A = (μ₀/4π) p × r̂/r²: an integral of
the angle round the ring, in closed form through K and E, or by Gauss–Legendre quadrature with its error estimated by
halving the panels (A11.19).

**Mutual and self inductance.** Two coaxial circles of radii a and b, d apart:
M = μ₀ √(ab) [(2/k − k) K(k) − (2/k) E(k)], k² = 4ab/((a + b)² + d²), K and E by the AGM with proven ranges. A thin
ring of radius a from wire of radius b ≪ a, its current uniform through the wire: L = μ₀ a (ln(8a/b) − 7/4); with the
current on the wire's surface (high frequency), −2 in place of −7/4. The formula is the leading term of an expansion
in b/a; the next term, of relative size (b/a)² ln(a/b), is declared as its error (E. B. Rosa and F. W. Grover,
"Formulas and tables for the calculation of mutual and self-inductance", *Bull. Bur. Stand.* 8, 1 (1912), to verify
the coefficient before commit 3).

**A ring's current, exactly over a step.** L dI/dt + R I = ε(t), τ = L/R. Over a step h with the EMF held at its value
at the step's start, the solution is exact:

    I(t + h) = I(t) e^(−h/τ) + (ε(t)/R)(1 − e^(−h/τ)),

with Tier 9's exponential and its proven range. The EMF's change within the step adds at most
(1/L) ∫₀ʰ e^(−(h−s)/τ) |ε(t + s) − ε(t)| ds ≤ max|ε̇| min(h²/(2L), h/R): a proven bound, given a proven bound on ε̇ over
the step (from the magnet's motion worked with ranges). For the trigger at h = 10 μs it is 2.8 μA against 15.6 mA. A
ring with R = 0 keeps its flux: L I + Φ_external is constant, exactly (A11.22).

**Coupled rings.** L dI/dt + R I = ε with L the matrix of self and mutual inductances. L is symmetric and positive
definite, since ½ Iᵀ L I is the field's energy; the engine checks it by a Cholesky factorization carried out with
ranges and refuses a matrix whose definiteness its ranges leave open (A11.23). The step is the implicit midpoint rule,
second order and stable for every h, its error estimated by a run at half the step (A5.6).

**A magnet and a ring.** The force on the magnet along the axis is I dΦ/dz with the sign that opposes the relative
motion; the ring feels the opposite force. Two closed circuits push each other with equal and opposite total forces
(Neumann's energy, ½ M I₁ I₂ differentiated by either one's place), so momentum is kept between them (A11.31).

**The induced field of a ramped solenoid.** A long solenoid of radius R whose field rises at Ḃ: inside, E = −(r/2) Ḃ
round circles; outside, E = −(R²/(2r)) Ḃ, a field where B is zero. The betatron condition: a charge on a circle of
radius r keeps its radius while the field there is half the mean field inside the circle.

**Motional EMF.** A bar of length ℓ and mass m sliding on rails through B, closing a circuit of resistance R: the EMF
B ℓ v drives B ℓ v/R, whose force −B² ℓ² v/R slows it: v(t) = v₀ e^(−t/τ), τ = m R/(B² ℓ²), and it coasts v₀ τ in all.
A disc of radius a spinning at ω in B, its axle and rim joined: EMF = ½ B ω a². A ring of area A spinning at ω in B:
EMF = B A ω sin ωt, its current lagging by atan(ω L/R).

## Numerical methods and their declared error

| What | Method | Error declared, in this engine's terms |
|---|---|---|
| A ring's current | the exact exponential step for an EMF held through the step | proven: max\|ε̇\| min(h²/(2L), h/R) |
| A ring with no resistance | flux kept, L I + Φ_ext constant | proven: rounding alone |
| A magnet and a ring together | the magnet by velocity Verlet, the ring by its exact step, alternated | estimated from a run at half the step (A5.6) |
| Several coupled rings | the implicit midpoint rule; L checked positive definite with ranges | estimated from a run at half the step |
| Flux and mutual inductance of coaxial rings | closed forms, K and E by the AGM | proven |
| Flux through a ring from an off-axis source | Gauss–Legendre on ∮ A · dl | estimated by halving the panels |
| Self-inductance of a thin ring | the leading term | its next term declared (A11.22) |
| A copper tube | a stack of rings, refined in height until two refinements agree; each ring in the resistive limit with its bound (L/R²) max\|ε̇\| | estimated by refinement; the resistive limit's error proven |
| The induced field of a solenoid; motional EMFs | closed forms | proven |
| The quasi-static limit | — | the ratio ℓ/(c T) read and flagged (A11.26); its error bounded at 11c |

## Engine additions

`engine/tier11b_induction/`, the `math` module alone; names may use 11b's words (`induct…`, `flux`, `emf`, `lenz`)
and avoid 11c's and 11d's.

| Module | Holds | Forced by (the failing test that opens it) |
|---|---|---|
| `flux.py` | `flux_of_dipole_through_ring`, `flux_through_ring` (∮ A · dl from any 11a source), `mutual_inductance_of_rings`, `self_inductance_of_ring` | the trigger's flux (commit 2) |
| `ring.py` | `Ring(centre, axis, radius, wire_radius, resistivity)`, its current a state; `step(h, emf, emf_rate_bound)`, the exact step and its declared error; `heat()`, `energy()` | the trigger (commit 3) |
| `magnet_and_ring.py` | the force between a magnet and a ring, equal and opposite; `CoupledRun`, Verlet for the magnet and the exact step for the ring | the ring pushing the magnet back (commit 4) |
| `network.py` | `CoupledRings`: the inductance matrix, its Cholesky with ranges, the implicit midpoint step | FARADAYS_RING (commit 5) |
| `circuit.py` | `Capacitor`; `series_rlc`, Tier 9's damped oscillator in L, R and 1/C | LC_SLOSH (commit 6) |
| `induced_field.py` | `InducedField(Field)`: −∂A/∂t from the sources' rates; `SolenoidRamp` | a charge beside a ramped solenoid (commit 7) |
| `motional.py` | `motional_emf(conductor, velocity, B)`, `bar_on_rails`, `faraday_disc_emf`, `spinning_ring_emf` | FARADAY_DISC; BAR_ON_RAILS_BRAKES (commit 8) |
| `eddy.py` | `TubeOfRings(radius, wall, length, conductivity, rings)`, `thin_tube_drag` | MAGNET_THROUGH_A_COPPER_TUBE (commit 9) |
| `quasi_static.py` | `quasi_static_ratio(size, time_scale)` | the ratio read (commit 10) |
| `assumptions.py` | A11.19 to A11.29 | commit 11 |

**Excluded, though tempting:** the displacement current, retardation and radiation (11c); ferromagnetism,
hysteresis and iron cores (Faraday's ring and the jumping ring are rebuilt in air); a superconductor's Meissner effect
(a ring with R = 0 keeps its flux, which is all 11b claims); eddy currents in a conductor without axial symmetry (a
sheet's currents need a solve over the sheet, and the bar on rails stands for the linear brake); a general network
solver (Kirchhoff's laws over a graph of resistors); transformers beyond coupled rings; skin effect beyond the choice
of −7/4 or −2 in L.

## Re-openings this tier forces

| Earlier tier | File, class or assumption | Change | Why | Commit title |
|---|---|---|---|---|
| 9 | `DampedOscillator` | its coefficients in any units whose ratios are consistent (henries, ohms and inverse farads besides kilograms, N s/m and N/m) | an LC circuit is Tier 9's oscillator | `tier9: the damped oscillator in any consistent units` |
| 5 | `Field`, `Environment.forces` | a field reads the scene's clock and its sources' rates of change | the induced field depends on dA/dt | `tier5: a field may read the clock and its sources' rates` |
| 3 (simulation) | the energy ledger (the laws registry, P6) | rows for magnetic energy, ½ Σ L_ij I_i I_j, and Joule heat | a ring's field holds energy; its resistance makes heat | `tier3: the energy account books magnetic energy and Joule heat` |

## Older models kept as limits

- **11a's static fields** are the limit of 11b's as the sources stop changing: the induced field is −∂A/∂t, zero when
  nothing moves.
- **A ring with no inductance**, I = EMF/R, is the limit τ = L/R ≪ the EMF's time scale. From the solution as a
  convolution, |I − ε/R| ≤ (L/R²) max|ε̇| once the start's transient has decayed: a proven bound. For the trigger,
  1.35 mA against a peak of 125.17 mA, 1.08%.
- **A perfect conductor** is the limit R → 0: the flux through the ring is kept. MAGNET_LEVITATES_OVER_A_PERFECT_RING
  shows it.
- **The thin tube's closed form** is the limit of the ring stack as w/a → 0 and the rings' height → 0, each ring in the
  resistive limit: the preset shows both, and their gap at the chosen tube's w/a = 0.2.
- **The quasi-static field** is the limit of 11c's for ℓ ≪ c T; 11c bounds it.

## Assumptions to register

Engine (`engine/tier11b_induction/assumptions.py`):

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A11.19 | The flux through a ring is ∫ B · dA = ∮ A · dl over its own circle | `flux.flux_through_ring` | |
| A11.20 | Faraday's law: the EMF round a ring of fixed shape is −dΦ/dt; a sliding or spinning conductor's EMF is ∮ (v × B) · dl over its moving material | `ring.Ring.step`, `motional.motional_emf` | |
| A11.21 | Lenz's law: the sign of the induced EMF opposes the change, fixed by Faraday's minus; a reversal is a "what if" | `ring.Ring.step` | |
| A11.22 | A ring has a resistance (its resistivity at the dataset's temperature, times its length over its section) and a self-inductance (the thin-wire formula, its next term declared); its current is a state; L dI/dt + R I = EMF; with R = 0 its flux is kept | `ring.Ring` | |
| A11.23 | Rings couple through mutual inductances by Maxwell's formula; the inductance matrix is checked positive definite with ranges | `network.CoupledRings` | |
| A11.24 | A ring's step is exact for an EMF held through the step; the EMF's change within the step is bounded by max\|ε̇\| min(h²/(2L), h/R) and declared | `ring.Ring.step` | |
| A11.25 | The induced electric field is −∂A/∂t of the changing sources, in the Coulomb gauge: a field with a curl and no source | `induced_field.InducedField` | A11.5 (a static E has no curl) holds for static fields alone |
| A11.26 | The quasi-static limit: fields are those of the sources' present state; the ratio ℓ/(c T) is read and flagged above the scene's tolerance | `quasi_static.quasi_static_ratio` | relaxed at 11c |
| A11.27 | A ring's Joule heat, R I², leaves the mechanical and magnetic energy and is booked | `ring.Ring.heat` | |
| A11.28 | A capacitor is a lumped C; a ring with a capacitor is Tier 9's damped oscillator with L, R and 1/C | `circuit.series_rlc` | |
| A11.29 | An axisymmetric conductor's eddy currents are rings coaxial with the source, refined until two refinements agree; a conductor without that symmetry is refused | `eddy.TubeOfRings` | |

Simulation:

| Id | Statement, one line | Enforced at | Relaxes or re-opens |
|---|---|---|---|
| A11.30 | Rings, capacitors, magnets carried by bodies and ramped solenoids are named and changed at any moment; each change starts a new stretch | `Scene.add_ring`, `Scene.add_magnet`, `Scene.ramp_solenoid` | A5.16 |
| A11.31 | Energy is promised counting the rings' magnetic energy and Joule heat; momentum among magnets and rings, whose total forces are equal and opposite | `Scene.laws` | A3.5, A11.17 |
| A11.32 | A "what if" (Lenz reversed, a ring's inductance ignored where it matters) is flagged in every reading | `Scene.set_lenz_sign`, `Scene.set_inductance_what_if` | |

## The Scene, the sandbox's controls and views

| Scene call | Sandbox control | Assumption |
|---|---|---|
| `add_ring(name, centre, radius, wire_radius, material="copper", axis=None, capacitor=None, carried_by=None)` | the Ring tool; Charges and currents panel: each ring's current, flux, EMF, heat | A11.22, A11.30 |
| `drive_ring(name, emf, switched_on_at=0)`, `drive_ring_alternating(name, amplitude, angular_frequency)` | the ring's row: a source | A11.24 |
| `add_magnet(name, at, moment, carried_by=body_id)` (11a's call, carried by a body) | the Magnet tool, dropped on a body | A11.11 |
| `ramp_solenoid(name, centre, radius, rate)` | the Solenoid tool | A11.25 |
| `add_bar_on_rails(name, …)`, `add_disc(name, centre, radius, spin, field)`, `add_copper_tube(name, …)` | Objects panel | A11.20, A11.29 |
| `set_induction(on)`, `set_lenz_sign(sign)`, `set_inductance_what_if(on)`, `set_superconducting(name)` | What if group, each flagged | A11.21, A11.32 |
| `watch_current(name, value)` | Watches menu | |

**Readings.** `readings.rings(scene)`: each ring's current, flux, EMF, heat so far and magnetic energy, with ranges.
`readings.quasi_static(scene)`: the scene's size, its sources' shortest time scale and their ratio. The energy ledger
gains the magnetic and Joule rows.

**Views.** A ring drawn with an arrow for its current, its thickness growing with |I|, and a glow for its heat. The
induced-E layer: closed loops of arrows round a changing B, the first field the user sees whose lines end nowhere;
toggled beside E's static part, so the two parts of E are seen separately and together. The flux through a ring as a
number and a graph against time. **Disturbing a field:** drag a magnet toward a ring and the induced-E loops appear at
once round the changing B, the ring's current rising with its time constant; ramp a solenoid with a slider and watch
the loops grow outside it, where B is zero. The status bar shows the quasi-static ratio. Dark text on white.

## Presets

### Acceptance (proposed: the spec's Tier 11 has none for induction), and the trigger

| Key | Scene | What it shows, with the numbers to check |
|---|---|---|
| MAGNET_INTO_A_RING | the trigger made to pass, h = 10 μs | 15.646 mA at 10 cm and 125.17 mA at 2.5 cm, within the declared step error (2.8 μA) and the inductive lag (1.35 mA at most); the ring pushes the magnet back with 0.42205 μN at 10 cm; the heat equals the work against that push |
| RL_RISE | the trigger's ring driven by an EMF of 1 mV switched on at t = 0 | I(t) = 0.58000 A (1 − e^(−t/0.15457 ms)), the magnetic energy ½ L I² reaching 44.826 nJ |
| LC_SLOSH | 1 mH and 1 μF, charged to 1 V, R = 0 | energy passes between the capacitor and the coil at 5.03292 kHz; with R = 10 Ω, Q = 3.1623 and the amplitude decays with 2L/R = 0.2 ms |
| FARADAYS_RING | Faraday's experiment in air: two coaxial rings 5 cm in radius, 5 cm apart; a battery switched on and off in the first | a pulse in the second at make and an equal and opposite one at break, each of area M ΔI₁ with M = 24.704 nH; none while the current is steady (D11b.1) |

### Inventive scenarios

| Key | One line, with its numbers |
|---|---|
| MAGNET_THROUGH_A_COPPER_TUBE | The eddy-current brake: a magnet of 0.955 A m² and 7.5 g (a 1 cm³ magnet with a remanence of 1.2 T, chosen) falls through a copper tube of radius 7.5 mm and wall 1.5 mm. The ring stack gives its terminal speed; the thin-tube formula gives 4.232 cm/s; MacLatchy's measurements beside them once read (D11b.7). Each ring's L/R = 0.22 ms beside the 0.18 s the magnet takes to pass a radius: the resistive limit holds. With induction off the magnet falls at g. |
| BAR_ON_RAILS_BRAKES | A 0.1 kg bar 0.2 m long on rails through 0.5 T, the circuit 0.01 Ω, launched at 2 m/s: it slows as e^(−t/0.1 s) and coasts 0.2 m; the heat booked is 0.2 J, its whole kinetic energy. The linear eddy brake in its exact form. |
| LENZ_REVERSED | A "what if": the trigger with the induced EMF's sign flipped. The magnet is drawn into the ring and speeds up; energy reads BROKEN, A11.21 named. |
| MAGNET_AND_CONDUCTOR | Einstein's asymmetry: a ring carried past a resting magnet and a magnet carried past a resting ring, at the same relative speed, give the same current; the readings name the cause in each, v × B on the ring's charges and the induced E. |
| FARADAY_DISC | A copper disc of radius 0.1 m spinning at 100 rad/s in 0.5 T makes a steady ½ B ω a² = 0.25 V between rim and axle; the flux through any circuit drawn through the disc stays the same, the flux rule's exception (D11b.2). |
| SPINNING_RING_GENERATOR | The trigger's ring spinning at 50 Hz in 0.01 T: an EMF of amplitude 24.674 mV, the current lagging by 2.78°, the mean heat 0.176 W, equal to the mean torque times the spin; the dynamo's energy account closed. |
| RING_PENDULUM_THROUGH_A_MAGNET | Waltenhofen's idea with rings: a closed copper ring on a pendulum swings through a magnet's field and stops within a few swings, its energy turned to heat; the same ring cut swings on. |
| JUMPING_RING | Elihu Thomson's ring (D11b.8) rebuilt in air: a ring above a coil carrying alternating current. Its current lags its EMF by atan(ω L/R), so through each cycle the repulsion wins over the attraction, and the mean push grows with the coil's current; the run finds the current at which it passes the ring's weight and the ring rises; with L = 0 (a "what if") the push averages to zero. |
| BETATRON | A proton on a circle in a solenoid whose field rises at 1 T/s: the induced E alone, 0.05 V/m at 0.1 m, speeds it up with no charge anywhere to push it; it keeps its radius when the field there is half the mean field inside (chosen numbers; Kerst's electrons, D11b.9, are relativistic and wait for 13b). |
| MAGNET_LEVITATES_OVER_A_PERFECT_RING | The trigger's ring with R = 0 keeps its flux at zero as a magnet descends: its current, −Φ/L, repels the magnet with (Φ/L)\|dΦ/dz\|, at most 7.877 mN, at 1.89 cm. A real 1 A m² magnet (about 7.5 g of NdFeB, 73.65 mN of weight) is ten times too heavy and falls through: one ring is too weak. Over a disc of concentric perfect rings (A11.29 with R = 0) the repulsion grows with the rings, and the run finds the disc that floats it and the height. |
| TWO_BENCH_CONSTANTS_MAKE_A_SPEED | Weber and Kohlrausch's measurement in the sandbox: one capacitor's charge measured by the force between charges and by the swing of a ballistic galvanometer as it discharges; the ratio of the two measures comes out 299 792 458 m/s within the ranges, beside their 3.107 × 10⁸ m/s (D11b.5). The explainer ends on the question: why should two bench constants make a speed? |

## The lesson: a chapter of the book

**Chapter: Fields that change, and the currents they drive.** Each figure drawn by a script from a run into
`docs/guide/assets/tier11b/`; each preset link opens the sandbox.

1. *A magnet, a ring, and nothing.* 11a's dark ring; Faraday's question of 1831: a current makes a magnetic field;
   can a magnetic field make a current? Figure: the trigger's EMF against the magnet's distance, peaking at a/2.
2. *Faraday's ring.* The make and the break, the pulses of equal area; the iron left out and said. Interactive:
   FARADAYS_RING, the switch.
3. *One current, two explanations.* The two thought experiments; curl E = −∂B/∂t; Einstein's opening paragraph.
   Interactive: MAGNET_AND_CONDUCTOR.
4. *A field with no source.* The induced E's closed loops; Stokes; no potential. Figure: the induced-E layer round a
   ramped solenoid, inside and outside.
5. *Lenz, or why the magnet is pushed back.* Energy conservation fixing a sign. Interactive: LENZ_REVERSED.
6. *Where the energy goes.* Self-inductance; ½ L I²; B²/(2μ₀); Joule heat. Figure: the ledger of BAR_ON_RAILS_BRAKES,
   kinetic energy turning to heat.
7. *Two rings and a symmetric number.* Mutual inductance by Neumann and Maxwell; the AGM again.
8. *The circuit is Tier 9's oscillator.* LC_SLOSH; the energy passing between two fields.
9. *Brakes made of copper.* The tube as a stack of rings; the thin-tube formula derived; the eddy brake; the ring
   pendulum. Figure: the magnet's speed against time, reaching its terminal speed.
10. *Machines.* The Faraday disc and the flux rule's exception; the spinning ring; the jumping ring; the betatron.
11. *A speed from the bench.* Weber and Kohlrausch, 1856; the sandbox's own measurement; the question for 11c.
12. *What the model leaves out.* The quasi-static ratio; the capacitor's paradox; iron; the field's travel.

**Guide page.** `docs/guide/pages/tier11b_induction.html`, "A field with no source": the induced E round a ramped
solenoid computed by duals, its curl beside −∂B/∂t at chosen places, every number shown; the flux of a dipole
through a ring worked by ∮ A · dl and by ∫ B · dA, the two agreeing; the thin tube's integral done step by step.

**Notes and walkthrough.** `docs/tier_notes/tier11b.md` as the chapter; `docs/walkthrough/tier11b.md` preset by
preset.

**Literature.** † confirmed while this plan was written.

- MIT 8.02 Spring 2002 (W. Lewin): Lecture 16, electromagnetic induction, Faraday's law, Lenz's law †; Lecture 17,
  motional EMF and dynamos, eddy currents, magnetic braking †; Lecture 19, levitation and superconductivity among its
  demonstrations †; Lecture 20, inductance, RL circuits, magnetic field energy †; Lecture 24, transformers, car coils,
  RC circuits †; Lecture 25, driven LRC circuits and resonance †.
- Feynman, *Lectures*, Vol. II: ch. 16 (induced currents), 17 (the laws of induction; §17-2, exceptions to the flux
  rule), 23 (cavity resonators, for the LC circuit's limit). Chapter numbers from memory, to confirm.
- Purcell and Morin, ch. 7 (electromagnetic induction). Griffiths, ch. 7. Jackson, ch. 5 (§5.15 to §5.18,
  quasi-static fields, inductance, the energy of currents).
- A. Einstein, "Zur Elektrodynamik bewegter Körper", *Ann. Phys.* 17, 891 (1905), the introduction.
- J. C. Maxwell, *A Treatise on Electricity and Magnetism* (1873), Vol. 2, art. 701 (the mutual inductance of two
  circles); E. B. Rosa and F. W. Grover (1912).
- The register D11b.1 to D11b.9.

## Commits, in order

| # | Role | Commit title | The failing test or the check that opens it |
|---|---|---|---|
| 1 | R | `tier11b: the induction datasets` | D11b.1 to D11b.9 with sources; D11b.2 to D11b.9 traced first |
| 2 | E | `tier11b: flux through a ring` | a dipole on the axis: 1.12397 × 10⁻⁶ Wb at 10 cm, by the closed form and by ∮ A · dl |
| 3 | E | `tier11b: a ring with resistance and inductance, stepped exactly` | the trigger passes (marker removed): 15.646 mA at 10 cm |
| 4 | E | `tier11b: the ring pushes the magnet back` | the push equals the heat over the speed; momentum kept between them |
| 5 | E | `tier11b: coupled rings by Maxwell's mutual inductance` | FARADAYS_RING's two pulses, equal and opposite |
| 6 | E | `tier9: the damped oscillator in any consistent units`; `tier11b: capacitors, and the circuit as Tier 9's oscillator` | LC_SLOSH at 5.03292 kHz |
| 7 | E | `tier5: a field may read the clock and its sources' rates`; `tier11b: the induced field, a field with no source` | the induced E's curl agrees with −∂B/∂t round a ramped solenoid |
| 8 | E | `tier11b: motional EMF on rails and discs` | the bar coasts v₀ τ = 0.2 m |
| 9 | E | `tier11b: eddy currents as a stack of rings` | the ring stack's drag approaches the thin-tube formula as w/a → 0 |
| 10 | E | `tier11b: the quasi-static ratio, read` | the trigger's ratio 3.3 × 10⁻⁹ |
| 11 | E | `tier11b: the engine's assumptions A11.19 to A11.29` | `tests/test_tier11b_assumptions.py` |
| 12 | S | `tier3: the energy account books magnetic energy and Joule heat` | BAR_ON_RAILS_BRAKES' ledger closes |
| 13 | S | `tier11b: rings, magnets on bodies, solenoids and brakes in the Scene` | each call of the Scene table, A11.30 to A11.32 |
| 14 | V | `tier11b: the Ring and Solenoid tools, the induced-E layer, the flux graph` | screenshots of each acceptance preset |
| 15 | P | `tier11b: the acceptance presets`; then two or three inventive presets a commit | explainers from runs |
| 16 | D | `tier11b: the notes`, `tier11b: the walkthrough`, `tier11b: a guide to a field with no source` | `tools/style.py scan` |
| 17 | E | `tier11b: a charge one metre away feels a current switched on at once` (11c's trigger) | a strict expected failure |

## Risks

1. **The thin-wire inductance** is an asymptotic formula; its next term's coefficient must be verified (Rosa and
   Grover) before the trigger's declared error relies on it.
2. **Stiffness.** Coupled rings with time constants far below the step are handled by the implicit midpoint rule; its
   error estimate needs the half-step run, doubling the cost of FARADAYS_RING.
3. **The copper tube** is outside the thin-tube formula at the chosen w/a = 0.2; the preset shows the gap, and the
   ring stack's refinement in the radial direction (rings in layers through the wall) is part of commit 9.
4. **Unverified data.** D11b.2 to D11b.9 wait for a reader; Weber and Kohlrausch's own uncertainty decides how their
   3.65% is shown.
5. **Ferromagnetism left out.** Faraday's ring and Thomson's jumping ring both used iron; the presets say plainly that
   theirs are air-cored and weaker.

## Decisions for the owner

| Id | Question | Recommendation |
|---|---|---|
| Q1 | The copper tube: the thin-tube formula, the ring stack, or both against MacLatchy's data | both, the gap shown |
| Q2 | Rings coupled to one another (Faraday's ring) or each ring alone with magnets | coupled, with the implicit midpoint rule, its error estimated |
| Q3 | The step for the trigger | h = 10 μs: the declared step error 2.8 μA, below the test's tolerance |
| Q4 | A ring with R = 0 (flux kept) without the Meissner effect | accept, named "a perfect ring", the superconductor's own physics said to be outside 11b |
| Q5 | Weber and Kohlrausch's figure without its uncertainty read | an uncertainty estimated from the scatter of their individual determinations, labelled, once their paper is read; until then history with the 3.65% gap and no verdict; `quoted()` alone never |

## The trigger to leave

`tests/test_tier11b_wiggle_and_wait.py::test_a_charge_one_metre_away_feels_nothing_before_light_could_reach_it`. A ring
of radius 5 cm in the plane, driven by an EMF switched on at t = 0; a test charge at rest 1 m from the ring's centre,
in the ring's plane. The ring's nearest point is 0.95 m from the charge, so no influence can reach it before
0.95 m/c = 3.16886 ns, and none from the far side before 1.05 m/c = 3.50242 ns. In 11b the induced field −∂A/∂t is
the field of the ring's present current, and it reaches the charge in the first step: at t = 1 ns the force on the
charge is nonzero. The test asserts zero force at 1 ns and at 3.1 ns, and fails.
