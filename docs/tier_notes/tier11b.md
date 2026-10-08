# Tier 11b: induction, and circuits as lumped elements

A magnet of 1 A m² moves at 1 m/s along the axis of a ring of copper wire. The ring is 5 cm in radius, bent from wire 1 mm in radius. In Tier 11a a ring is a loop whose current is whatever the user types: it reads 0 A, and the magnet passes through it untouched. Copper on a laboratory bench does something else. The ring carries 15.6 mA when the magnet is 10 cm away and 125 mA when it is 2.5 cm away, it pushes the magnet back with 0.422 μN, and it grows warm ([the trigger: a magnet carried into a ring](preset:MAGNET_INTO_A_RING)). Tier 11a has no law that turns a moving magnet into a current.

This tier adds that law, Faraday's, and what follows from it: the flux through a ring, the electric field that a changing magnetic field makes, Lenz's law as the conservation of energy, rings whose current is a state of the scene with a resistance and an inductance, rings coupled through their shared flux, the energy a current keeps in its field and the heat its resistance makes, and circuits of lumped coils, resistors and capacitors. Every field is still the field of the sources' present state: the quasi-static limit, its domain stated and its ratio read in every run (A11.26).

## Faraday's question

### A current makes a magnet; can a magnet make a current?

In 1820 Ørsted saw a current turn a compass needle, and within months Ampère and Biot and Savart had the law of the field a current makes (Tier 11a). The converse was the obvious question of the decade, and for eleven years nobody found the answer, because everybody looked for a steady effect. A steady current in one coil laid beside a second coil, joined to a galvanometer, gives no current in the second. Faraday tried it in 1831 with two helices of copper wire wound together on one cylinder of wood, one joined to a galvanometer and the other to a battery: in his words, "not the slightest sensible deflection of the galvanometer needle could be observed" (*Experimental Researches in Electricity*, First Series, Phil. Trans. R. Soc. 122, 125 (1832), §§6–7; D11b.1, read in the printed text, the Internet Archive's scan `philtrans01461252`).

### The iron ring, 29 August 1831

Faraday then wound his coils on iron. His own description (First Series, §27, read in the same scan): "A welded ring was made of soft round bar-iron, the metal being seven-eighths of an inch in thickness, and the ring six inches in external diameter. Three helices were put round one part of this ring, each containing about twenty-four feet of copper wire one twentieth of an inch thick." On the other half went "about sixty feet of similar copper wire in two pieces", the helix B, joined by copper wires to a galvanometer three feet away. The wires of A were joined end to end and to a battery of ten pairs of plates four inches square.

What he saw (§28): at the moment the battery was joined, the galvanometer "was immediately affected", far more than in any trial on wood, "but though the contact was continued, the effect was not permanent, for the needle soon came to rest in its natural position." On breaking the contact the needle "was again powerfully deflected, but in the contrary direction to that induced in the first instance."

Three facts are in that report. A current that changes in one circuit drives a current in another. A steady current drives nothing. The pulse at the break is opposite to the pulse at the make. Faraday printed no number for either swing, so the register holds his ring's diameter, 6 inches, with an unknown uncertainty, and the pattern beside it (D11b.1, `simulation/datasets/induction.py`).

[Faraday's ring, in air](preset:FARADAYS_RING) rebuilds the experiment with the iron left out, because ferromagnetism belongs to Tier 11d. Two coaxial copper rings 5 cm in radius stand 5 cm apart. A battery of 1 mV is joined to the first at t = 0 and broken at 2 ms. The run reads:

| t | Battery's coil | Galvanometer's coil |
|---|---|---|
| 0.1 ms | 0.277 A, rising | −18.28 mA, the pulse at make |
| 0.5 ms | 0.5568 A | −6.82 mA |
| 1.9 ms | 0.579996 A, steady | −3.4 μA, nothing while steady |
| 2.1 ms | 0.3006 A, falling | +18.34 mA, the pulse at break |
| 4 ms | below 3 μA | below 3 μA |

The two pulses are equal and opposite, and the charge through the second ring in each is M ΔI₁/R = 8.31 μC (the derivation is in *Two rings and a symmetric number*, below). Faraday's iron multiplied his mutual inductance by roughly the iron's permeability, a factor of hundreds; the air-cored rings keep his pattern and lose the size.

## One current, two explanations

### The ring moves through the magnet's field

Carry a ring through a magnet's field at a velocity v. Every charge q in the wire moves with the ring and feels Tier 11a's Lorentz force q v × B. Added round the ring, the push per unit charge, the EMF, is

    ℰ = ∮ (v × B) · dl.

In a time dt each element dl of the ring sweeps a small parallelogram, a ribbon of area (v dt) × dl. The ring at t, the ring at t + dt and the ribbon make a closed surface. The total flux of B out of any closed surface is zero, since B has no source (div B = 0, A11.9). So the flux through the ring at t + dt exceeds the flux at t by the flux through the ribbon, its area oriented to continue the ring's own (Griffiths, §7.1.3):

    dΦ = ∮ B · ((v dt) × dl).

The triple product turns over as B · (v × dl) = dl · (B × v) = −(v × B) · dl, so dΦ = −dt ∮ (v × B) · dl, and

    ℰ = −dΦ/dt.

A current flows, and the law that drives it is the Lorentz force alone (A11.20).

### The magnet moves past a ring at rest

Now hold the ring still and carry the magnet. No charge in the ring moves, so v × B is zero on every one of them. Faraday saw the same current all the same: in his ring nothing moved at all, and the field of the first coil grew and shrank. Some force pushes the charges round, and on charges at rest the only force is an electric one. So a changing B must make an electric field E, and the same current requires

    ∮ E · dl = −dΦ/dt = −∫ ∂B/∂t · dA,

for every ring, which by Stokes's theorem holds at every place as

    curl E = −∂B/∂t.

The two cases give one current by two laws: the Lorentz force on moving charges, and an electric field made by a changing magnetic one. Einstein opened "Zur Elektrodynamik bewegter Körper" (Ann. Phys. 17, 891 (1905)) with exactly this asymmetry: the current depends on the relative motion alone, and the theory explains it twice. Tier 13b's relativity makes the two one law; this tier shows the two.

The flux rule, ℰ = −dΦ/dt, covers both cases for a ring of fixed shape. Where the conductor is a sliding bar or a spinning disc the circuit of the rule is ill defined, and the EMF is computed as ∮ (v × B) · dl over the conductor's moving material (Feynman, *Lectures*, Vol. II, §17-2; A11.20).

### The numbers of the trigger

For a point magnet of moment p on the axis of a ring of radius a, a height z from its plane, B on the axis gives the flux through the ring in closed form (A11.19):

    Φ(z) = μ₀ p a²/(2 (a² + z²)^(3/2)).

At z = 10 cm with p = 1 A m² and a = 5 cm it is 1.12397 μWb. Carried at v = dz/dt, the EMF is −Φ′(z) v, with

    |Φ′(z)| = (3/2) μ₀ p a² z/(a² + z²)^(5/2):

26.9753 μV at 10 cm. The slope of |Φ′| vanishes where (a² + z²) = 5 z², at z = a/2 = 2.5 cm, and there the EMF peaks at 215.802 μV. The engine computes the flux both ways, by the closed form and by ∮ A · dl round the ring with 11a's vector potential, and the two agree within their ranges (A11.19).

### A field with no source

The induced E has a curl. By Stokes's theorem a field with a curl does work round a closed loop, so it is the gradient of no potential, and its lines close on themselves with no charge at either end. It is the first field of this kind in the engine; every electric field of Tier 11a ended on charges (A11.5 holds for static fields, and A11.25 adds the other part). In the Coulomb gauge it is E = −∂A/∂t, with A the vector potential of the changing sources. A magnet carried at v is also an electric dipole, p = v × m/c² to first order in v/c, and its field, −∇φ, is as large as −∂A/∂t near the magnet. The engine leaves it out (A11.25). Its potential is φ = p · r/(4π ε₀ r³) = v · A, and since (v · ∇)A = ∇(v · A) − v × B for a constant v, the kept −∂A/∂t = (v · ∇)A and the left-out −∇φ sum to E = −v × B, the field the moving frame's transformation gives to first order. The left-out part is a gradient, so its work round any closed loop is zero and it changes no ring's EMF; it would push a charge near a moving magnet, and no Tier 11b scene puts a charge there. The whole field of a moving magnet comes from transforming E and B between frames, in Tier 13b.

A long solenoid of radius R whose field inside rises at a steady rate Ḃ shows it most plainly. Take a circle of radius ρ about the axis. By symmetry E runs round the circle with one size, so ∮ E · dl = 2π ρ E. The flux inside is π ρ² B for ρ < R and π R² B for ρ > R, where the field outside is zero. Faraday's law gives

    E = −(ρ/2) Ḃ inside,   E = −(R²/(2ρ)) Ḃ outside.

Outside the solenoid B is zero at every place, and E is not: a charge there is pushed round by a field it feels while it sits in no magnetic field at all. For a solenoid of radius 5 cm rising at 1 T/s, a charge 10 cm from the axis feels 12.5 mV/m. The engine computes this field in closed form, and its curl by duals agrees with −Ḃ inside and with zero outside at every sample place (`engine/tier11b_induction/induced_field.py`, A11.25).

## Lenz's law, and the universe where it is reversed

### Why the minus sign

The induced current opposes the change of flux that drives it: a magnet carried toward a ring is pushed back, and one carried away is pulled after (H. F. E. Lenz, Ann. Phys. Chem. 31, 483 (1834), D11b.3, the citation from memory). The sign follows from the conservation of energy. Were it the other way, a magnet nudged toward a ring would drive a current that pulled it in faster, driving more current, pulling harder: kinetic energy and heat from nothing. Faraday's minus sign is fixed by energy, and Lenz's law is its statement in words (A11.21).

In the trigger the ring's current is −15.6 mA at 10 cm: by the right-hand rule round the axis it makes a field pointing at the approaching magnet's north pole, two north poles facing, and they repel. The push on the magnet is I Φ′(z), 0.42205 μN. The ring turns the work done against that push into heat, and the run's ledger shows every joule of it (below).

### What breaks without it

[Lenz's law reversed](preset:LENZ_REVERSED) runs the trigger with the sign of Faraday's law flipped: a bend of A11.21, `scene.bend("A11.21", -1)`, which the Laws table names as it withdraws energy (A0.43), flagged in every reading (A11.32). A ring's own current now feeds itself: in place of L dI/dt = −R I the ring obeys L dI/dt = +R I, and any current grows as e^(t/τ) with τ = L/R = 0.15457 ms, doubling every τ ln 2 = 0.107 ms. The run reads:

| t | Ring's current | Heat | Ledger |
|---|---|---|---|
| 0.5 ms | −0.383 A | 18.2 nJ | gap −36.4 nJ, BROKEN |
| 1.0 ms | −10.12 A | | |
| 1.5 ms | −257.6 A | 8.84 mJ | |
| 2.0 ms | −6543 ± 58 A | 5.704 J | gap −11.41 J, BROKEN |

From 0.5 ms to 1 ms the current grows 26.4 times, beside e^(0.5 ms/τ) = 25.4 from the self-feeding alone, the magnet's EMF adding its 27.8 μV. The magnet's carrier has done 27.9 μJ of work, and the ring has made 5.7 J of heat. A ring in that universe is an amplifier with no supply. Our universe's sign is the one in which a ring opposes every change, and that is why a magnet slows as it falls past copper.

## Where the energy goes

### A ring's own inductance

A ring's own current threads its own flux, Φ_self = L I, and a change in it drives an EMF −L dI/dt that opposes the change (J. Henry, Am. J. Sci. 22, 403 (1832), D11b.4, from memory: a long coil's spark at the break is larger than a short wire's). For a thin ring of radius a bent from wire of radius b, its current spread evenly through the wire, the self-inductance is

    L = μ₀ a (ln(8a/b) − 7/4),

the leading term of an expansion in b/a; the next term, of relative size (b/a)² ln(a/b), is declared as its error (A11.22). With the current on the wire's surface, as at high frequency, −2 replaces −7/4. The trigger's ring has L = 0.26650 μH. Its resistance is the resistivity of annealed copper, 1/58 Ω mm²/m at 20 °C (the International Annealed Copper Standard, D11b.6), times its length over its section: R = ρ 2πa/(π b²) = 1.72414 mΩ. Its time constant is τ = L/R = 0.15457 ms.

### The ring's current, exactly over a step

Round the ring, Kirchhoff's loop law with the induced EMF ℰ(t) reads

    L dI/dt + R I = ℰ(t).

Over a step h with ℰ held at its value at the step's start, the equation is linear with constant coefficients, and its solution is exact:

    I(t + h) = I(t) e^(−h/τ) + (ℰ(t)/R)(1 − e^(−h/τ)).

The EMF changes within the step. Write the true solution as the same formula plus the convolution of the change, (1/L) ∫₀ʰ e^(−(h−s)/τ) (ℰ(t + s) − ℰ(t)) ds. Bound |ℰ(t + s) − ℰ(t)| by s max|ℰ̇|. The kernel e^(−(h−s)/τ) is at most 1, giving max|ℰ̇| h²/(2L); and the integral of s e^(−(h−s)/τ)/L is at most h τ/L = h/R, giving max|ℰ̇| h/R. The step's declared error is the smaller,

    |ΔI| ≤ max|ℰ̇| min(h²/(2L), h/R),

a proven bound once max|ℰ̇| over the step is bounded (A11.24). For the trigger at h = 10 μs it is 2.8 μA beside 15.6 mA.

When τ is short beside the time over which ℰ changes, the current follows ℰ/R with a lag. The same convolution, run from the start, gives |I − ℰ/R| ≤ (L/R²) max|ℰ̇| once the start's transient has decayed. For the trigger, (L/R²) max|ℰ̇| = 1.35 mA beside a peak of 125.17 mA: a ring with no inductance, I = ℰ/R, is the limit τ → 0 of this one, its error 1.08% here.

### The energy in the field

To raise a ring's current from 0 to I the source does work against the self-EMF, ∫ L I dI = ½ L I². The current gives it back when it stops. A long solenoid shows where it sits: L = μ₀ n² A ℓ and B = μ₀ n I, so

    ½ L I² = (B²/(2μ₀)) A ℓ,

the energy density B²/(2μ₀) times the volume the field fills. This is the first energy the engine keeps in a field and in no body. Henry's spark at the break is that energy released. For coupled rings the field's energy is ½ Σᵢⱼ Lᵢⱼ Iᵢ Iⱼ, with L the matrix of self and mutual inductances.

The resistance turns current into heat at R I² per second (Joule's law; A11.27). The induction's energy account (A11.31) books four rows: the work the pushes did on the bodies, the work the sources did, the heat, and the field's gain. In the trigger at t = 0.1 s, with the magnet at 10 cm, the run reads heat 7.559 nJ, field ½ L I² = 32.30 pJ, and −7.589 nJ of work by the push on the magnet. The gap, −2 pJ, lies inside its range. At 0.175 s, with the magnet at 2.5 cm, the heat is 647.6 nJ and the push's work −649.5 nJ, the field holding 2.087 nJ. The ring's current there is −125.157 ± 0.0011 mA beside ℰ/R = 125.165 mA: at the EMF's peak the EMF stands still for a moment, and the lag closes.

The account closes to a few parts in 10⁴ of its rows. The residue is the share of the one step between a ring's EMF and its push on the magnet: the scene reads the current at a step's end and pushes the magnet with it through the next step (A11.30), and a run at half the step halves it.

## Two rings and a symmetric number

The flux that ring 1 sends through ring 2 per ampere of its current is the mutual inductance M₂₁. Neumann's formula writes it as a double integral round both rings,

    M = (μ₀/4π) ∮∮ dl₁ · dl₂ / r₁₂,

symmetric in the two rings, so M₁₂ = M₂₁: the flux the first sends through the second per ampere equals the flux the second sends through the first. For two coaxial circles of radii a and b, a distance d apart, Maxwell evaluated it with the complete elliptic integrals (*Treatise*, 1873, Vol. 2, art. 701):

    M = μ₀ √(ab) [(2/k − k) K(k) − (2/k) E(k)],   k² = 4ab/((a + b)² + d²),

with K and E computed by Tier 11a's arithmetic–geometric mean with proven ranges (A11.23). For Faraday's ring in air, a = b = 5 cm and d = 5 cm, M = 24.704 nH, and the coupling M/L = 0.0927.

Round each ring Kirchhoff's law now reads L₁ dI₁/dt + M dI₂/dt + R I₁ = ℰ₁, and the same for ring 2. The pulse in ring 2 carries a charge ∫ I₂ dt. Integrate ring 2's equation over the make, from I₁ = 0 to I₁ = ℰ₁/R and back to I₂ = 0: the L₂ term integrates to zero, so R ∫ I₂ dt = −M ΔI₁, and the charge is −M ΔI₁/R = −24.704 nH × 0.58 A/1.72414 mΩ = −8.31 μC. The break gives +8.31 μC. Equal areas, opposite signs, whatever the rings' own time constants: Faraday's pattern follows from M's symmetry and the loop law.

The matrix of inductances is symmetric and positive definite, because ½ Iᵀ L I is the field's energy and the field's energy is positive. The engine checks it by a Cholesky factorization carried out with ranges, and refuses a matrix whose definiteness its ranges leave open (A11.23). Coupled rings are stepped by the implicit midpoint rule, second order and stable for every step, its error estimated by a run at half the step (A5.6).

[A transformer of two coils in air](preset:TRANSFORMER) bunches ten turns of the trigger's ring and a hundred turns 1 cm away. Bunched turns multiply the inductances: L₁ = 10² L = 26.650 μH, L₂ = 100² L = 2.6650 mH, M = 10 × 100 × 0.107693 μH = 107.69 μH, and the coupling k = M/√(L₁ L₂) = 0.4041. Driven with 1 V at 100 000 rad/s into a load of 100 Ω, the steady state of the two loop equations gives a load voltage of 1.6523 V. The ideal transformer's ratio, N₂/N₁ = 10, needs k = 1, no resistance and no load. The run reads a secondary current peaking at 16.595 mA, 1.6595 V across the load, 0.4% above the steady value; the residue is the primary's own transient, which dies with L₁/R₁ = 1.55 ms. Iron raises k close to 1, which is why every power transformer has an iron core.

## Brakes made of copper

### The bar on rails

A bar of length ℓ and mass m slides on two rails through a field B across their plane, the circuit closed through a resistance R. Its charges ride with it at v and feel q v × B: an EMF B ℓ v, a current B ℓ v/R, and a force on that current, B ℓ times it, against the motion:

    m dv/dt = −(B² ℓ²/R) v,   v(t) = v₀ e^(−t/τ),   τ = m R/(B² ℓ²).

The bar coasts ∫ v dt = v₀ τ in all, and the heat ∫ R I² dt = (B² ℓ²/R) ∫ v² dt = ½ m v₀², its whole kinetic energy.

[The eddy brake: a bar on rails](preset:BAR_ON_RAILS_BRAKES) launches 0.1 kg and 0.2 m at 2 m/s through 0.5 T with 0.01 Ω: τ = 0.1 s, and it coasts 0.2 m. The run reads v = 0.736127 m/s at 0.1 s beside 2/e = 0.735759 m/s, and at 0.5 s v = 0.0134557 m/s and x = 0.198854 m, the heat 0.200091 J beside 0.199991 J. The run's brake is set from the bar's speed at each step's start, a lag of h/τ = 10⁻³ per step, which shows as 0.05% in the heat.

The scene's own energy law reads this account. Tier 3's energy of the bodies, kinetic plus potential, is joined by three rows: the rings' field energy, the Joule heat, and less the work the sources did (A11.31). With them the bar's energy is kept: at 0.1 s the kinetic energy is 0.0270941 J, the heat 0.173047 J, and their sum falls short of the start's 0.2 J by 1.41 × 10⁻⁴ J. That gap is the one step between an EMF and its push: the push found at a step's end acts through the next, so the bodies' energy trails the heat by one step's work, k v² h = 4 × 10⁻⁴ J at the start and less as the bar slows. The law is read as kept within that step's work plus a hundredth of what the account moves. Where a magnet is carried at a given velocity, a hand does work the scene does not see, and the law is withheld with that reason; with Lenz reversed it is withheld as the what if it is. Momentum is withheld in every induction scene: the rails, the rings and the pipe push from outside the bodies.

### A magnet falling down a copper pipe

Drop a neodymium magnet down a vertical copper pipe and it takes many seconds to come out the bottom. Copper is attracted by no magnet; the brake is induction alone. Y. Levin, F. L. da Silveira and F. B. Rizzato timed it (Am. J. Phys. 74, 815 (2006), §III, read in their arXiv text, physics/0603270v2): a pipe 1.7 m long, inner radius 7.85 mm, wall 1.9 mm, resistivity 1.75 × 10⁻⁸ Ω m; a magnet of 6 g, 6.35 mm in radius and 6.35 mm high; one magnet passes in 22.9 s.

Treat the pipe's wall as a stack of rings, each a slice of height dz at radius a. The magnet falls slowly, so each ring's L/R is short beside the time the magnet takes to pass it, and each ring carries ℰ/R (the resistive limit, its error (L/R²) max|ℰ̇|). A ring at height z below the magnet sees ℰ = v |Φ′(z)| and has the resistance 2π a/(σ w dz) for a wall of thickness w and conductivity σ. The power the stack turns into heat is

    P = Σ ℰ²/R = v² σ w/(2π a) ∫ Φ′(z)² dz.

With Φ′(z)² = (9/4) μ₀² p² a⁴ z²/(a² + z²)⁵ and the integral over the whole axis

    ∫ z²/(a² + z²)⁵ dz = 5π/(128 a⁷)

(the substitution z = a tan θ turns it into a⁻⁷ ∫ sin²θ cos⁶θ dθ over (−π/2, π/2), which is 5π/128), the power is

    P = (45/1024) μ₀² p² σ w v²/a⁴.

The drag is P/v, proportional to v: F = k v. The magnet falls at the terminal speed v_t = m g/k, where the drag balances the Earth's pull. For a wall of finite thickness, the rings in layers from radius a₁ to a₂, the sum over layers replaces w/a⁴ by ∫ da/a⁴ = (1/3)(a₁⁻³ − a₂⁻³) (A11.29).

Levin's paper gives no magnetic moment; it gives the field at the centre of a magnet's flat face, measured with a teslameter, 393 mT for one magnet (their Table I), which the preset does not yet use. A magnet 6.35 mm in radius and 6.35 mm high magnetized to a remanence of 1.3 T has p = B_r V/μ₀ = 0.832 A m², and the volume 0.804 cm³ times the density of sintered NdFeB, about 7.5 g/cm³ (from memory), gives 6.0 g, matching their mass. [A magnet falling down a copper pipe](preset:MAGNET_DOWN_A_COPPER_PIPE) takes that moment, labelled chosen. The run reads 3.469 cm/s at 5 ms and 6.532 cm/s at 0.1 s, its terminal speed. At that speed the pipe takes 1.7 m/(6.532 cm/s) = 26.0 s, beside Levin's 22.9 s. The thin-wall formula, at the wall's mean radius 8.8 mm, gives 25.1 s. A moment of 0.779 A m², a remanence of 1.22 T, reproduces 22.9 s. The verdict is undecided: the paper states no uncertainty on its times, and the moment is chosen (A0.40). Their face field read through their own model of a uniformly magnetized cylinder, B = (μ₀ M/2) d/√(d² + r²), gives μ₀ M = 1.11 T and p = 0.712 A m², and since the point dipole's drag grows as p², the ring stack would then give 8.9 cm/s and 19 s, an estimate by that scaling and not a run. The point dipole is the reason for the gap: the magnet is 6.35 mm long in a pipe 7.85 mm in radius, and Levin's own finite-size correction brings their computed speed, 7.3 cm/s, to their measured 7.4 cm/s (their Table I). Rebuilding the preset on the face field is listed in `docs/sources/TO_READ.md`. Switch induction off and the magnet falls at g, 4.9 cm in 0.1 s.

Every joule the Earth's pull gives the magnet beyond its kinetic energy is heat: at 0.1 s the rings have made 0.347 mJ, equal to the work of the push.

## Machines

### The generator

A ring of area A spun at ω about a diameter in a field B threads a flux B A cos ωt, and Faraday's law gives an EMF B A ω sin ωt. Its current is set by the impedance √(R² + (ωL)²) and lags the EMF by atan(ωL/R). The mean heat is ½ R I₀², and the field's torque on the ring's current opposes the spin with a mean power equal to it: whatever turns the ring pays for the heat.

[A ring spun in a field](preset:SPINNING_RING_GENERATOR) spins the trigger's ring 50 times a second in 0.01 T. The EMF's amplitude is B π a² ω = 24.674 mV, the impedance 1.7262 mΩ, the current's amplitude 14.294 A and its lag 2.78°. At 25 ms the EMF peaks and the run reads 14.275 ± 0.005 A, the calculator's I₀ cos 2.78° = 14.277 A. After two whole turns at 40 ms the heat is 7.0456 mJ, a mean 0.17614 W, beside the source's 7.0467 mJ.

### The betatron

The induced field round a rising flux pushes a charge round a circle with no electrode anywhere. D. W. Kerst built the first machine to use it in 1940. By the paper's account, as search summaries give it, he accelerated electrons to 2.3 MeV with the electric field that accompanies a changing magnetic field alone, on stable circular orbits in a tube 7.5 cm in radius (Phys. Rev. 58, 841 (1940), D11b.9; the paper is unread, so its words are not quoted here, and its figures are listed in `docs/sources/TO_READ.md`).

Two conditions keep a charge q on a circle of radius r while it gains speed. The guide field B_g on the orbit bends it: p = q B_g r. The induced field round the orbit pushes it along: dp/dt = q E, with E = (1/(2π r)) dΦ/dt by Faraday's law. Both hold together when

    dΦ/dt = 2π r² dB_g/dt,

that is, when the field on the orbit is half the mean field inside it. A field uniform inside the orbit fails the condition by a factor of two, and the charge spirals in; the extra flux must come from a core. Neither condition mentions the mass or the form of p, so the betatron condition holds at any speed.

[The betatron](preset:BETATRON) builds it with two ramped solenoids: a guide field 0.2 m in radius rising at 100 T/s, and a core 5 cm in radius rising at (7.5/5)² × 100 = 225 T/s. On the orbit each gives 3.75 V/m. A proton starts at rest 7.5 cm from the axis, and its speed grows as (e/m) Ḃ_g r t:

| t | Distance from the axis | Speed, run | Speed, calculator | Kinetic energy | Turns |
|---|---|---|---|---|---|
| 0.05 ms | 0.0750022 m | 35 920.1 m/s | 35 920.6 m/s | 6.735 eV | 1.91 |
| 0.1 ms | 0.0750092 m | 71 837 m/s | 71 841.2 m/s | 26.94 eV | 7.62 |
| 0.2 ms | 0.07504 ± 0.0035 m | 143 647 m/s | 143 682 m/s | 107.71 eV | 30.49 |

The orbit keeps its radius within the run's ranges while the proton's energy grows sixteenfold. Boris steps it every 40 ns; the proton's place lags the calculator's by 0.047 rad of the 191.6 rad it turns, a phase error that falls with the square of the step. Energy, momentum and angular momentum are withheld in this scene: the induced field's work is paid by whatever ramps the solenoids (A11.17).

Kerst's 2.3 MeV electrons on a 7.5 cm orbit need p = e B r with p c = √(T² + 2 T m c²) = 2.7642 MeV, a guide field of 0.12294 T at the orbit. Newton's p = √(2 m T) gives 1.5331 MeV/c, a field of 0.06819 T, and a speed of 3.000 c. The field Kerst used decides between the two; it is unread, so the verdict is undecided (A0.40). Relativity's speed for his electrons, 0.98333 c, is Tier 13b's.

## Circuits as lumped elements

### The circuit is Tier 9's oscillator

A coil, a resistor and a capacitor in one loop obey Kirchhoff's loop law with the capacitor's voltage q/C:

    L q̈ + R q̇ + q/C = ℰ(t).

This is Tier 9's damped oscillator with L for the mass, R for the damping and 1/C for the stiffness (A11.28). Every result of Tier 9 carries over: the natural frequency 1/√(LC), the quality factor Q = (1/R)√(L/C), the decay time 2L/R, the resonance where the drive's frequency meets the natural one. Energy passes between the capacitor's electric field, ½ q²/C, and the coil's magnetic field, ½ L I².

[Energy sloshing between a coil and a capacitor](preset:LC_SLOSH) joins a 1 μF capacitor charged to 1 V to a 1 mH coil with no resistance. The charge swings as q₀ cos ωt, q₀ = 1 μC, at ω = 31 622.8 rad/s, 5.03292 kHz, and the current's amplitude is ω q₀ = 31.623 mA. A quarter period on, at 50 μs, the run reads I = −31.6211 mA and the coil's field holding 0.499947 μJ of the capacitor's 0.5 μJ; a whole period on, q = 0.999954 μC, back where it began, with no heat booked. At 0.4 ms the current differs from the calculator's by 3 μA, the phase of about 10⁻⁴ rad the implicit midpoint rule gathers over 800 steps.

[A circuit driven at its resonance](preset:RLC_RESONANCE) takes 1 mH, 10 Ω and 1 μF, driven by 1 V at 1/√(LC) = 31 623 rad/s. The coil's and the capacitor's reactances cancel, ωL = 1/(ωC) = 31.623 Ω, so the steady current is ℰ/R = 0.1 A in phase with the drive. The envelope builds as 1 − e^(−t R/(2L)), 2L/R = 0.2 ms, and Q = 3.1623. The run reads I = 40.19 mA at 2 ms with the drive at 402.0 mV, I/ℰ = 0.09997 per ohm, and a stored energy of 5.0 μJ, ½ L I₀² for I₀ = 0.1 A. The source has given 89.42 μJ and the resistor has made 84.41 μJ of heat.

### Why a circuit may be drawn as lumped elements

Kirchhoff's loop law says the voltages round a loop sum to zero. With induction that is false as a statement about the electric field: ∮ E · dl = −dΦ/dt. A circuit diagram keeps the loop law by putting every changing flux inside one element, the coil, and writing its effect as a voltage L dI/dt across the coil's two ends. This is the lumped model, and it rests on three conditions:

1. The changing magnetic flux threads the coils alone, so the wires between elements see none.
2. The electric field of the charge lives between the capacitor's plates alone.
3. The current is one number round the loop: every element passes the same current at the same moment.

The third is the quasi-static limit. A change of current at one end of the loop reaches the other end at about the speed of light, so the current is one number only while light crosses the circuit in a time short beside the time over which the current changes: ℓ ≪ c T, or ℓ ≪ λ/2π with λ = c/f the wavelength at the circuit's frequency. The engine reads the ratio ε = ℓ/(c T) in every run and flags it past the scene's tolerance (A11.26). For the trigger, a scene 0.1 m across and a magnet that changes the flux over 0.05 s, ε = 6.67 × 10⁻⁹. For the transformer at 100 000 rad/s, T = 1/ω = 10 μs and ε = 3.3 × 10⁻⁵. For the mains at 50 Hz λ is 6000 km, and a house's wiring is lumped. At 100 MHz λ is 3 m, a circuit 30 cm long has ε near 0.6, and the lumped model fails: the wires radiate, and the current differs from one end of a wire to the other.

### The capacitor's paradox

Ampère's law, ∮ B · dl = μ₀ I through a surface bounded by the loop, gives two answers at a charging capacitor. A flat surface pierced by the wire carries the current I. A surface bulging between the plates, bounded by the same loop, carries no current at all. Two answers for one loop mean Ampère's law is incomplete for changing currents. This tier states the contradiction and leaves it: Tier 11c's displacement current resolves it.

## A speed from the bench

In 1855 and 1856 R. Kohlrausch and W. Weber measured one charge twice: by the force it gives another charge, its electrostatic measure, and by the swing it gives a galvanometer's magnet as it flows, its electromagnetic measure. The ratio of the two measures has the dimensions of a speed. Maxwell quoted their result in 1865 as 310 740 000 metres per second, "the number of electrostatic units in one electromagnetic unit of electricity" (J. C. Maxwell, "A Dynamical Theory of the Electromagnetic Field", Phil. Trans. R. Soc. 155, 459 (1865), §96, p. 499, read in the Internet Archive's scan `philtrans00041514`; D11b.5). In SI units the ratio is 1/√(ε₀ μ₀), which is exactly c = 299 792 458 m/s, since ε₀ μ₀ c² = 1 is how ε₀ is defined (A11.2). Their figure is 3.65% high. Their own uncertainty is unread, so the figure is history with the gap stated, and the verdict is undecided (A0.40).

Nothing in this tier says why a ratio of two bench constants, one from a balance of charges and one from a galvanometer, should be a speed at all, or why it should be the speed Fizeau measured for light. That is the question Tier 11c answers.

## The simulation

The scene holds rings, lumped coils, magnets carried by bodies, ramped solenoids, bars on rails and copper tubes as one system (`simulation/induction.py`, A11.30). Each step it reads the bodies that carry magnets at the step's two ends, and computes the flux through each ring and its rate. A ring alone takes the exact step above, with the EMF's rate bounded from the step's two ends. Rings that couple, coils with capacitors and bunched turns take the implicit midpoint rule, the external EMF taken as a straight line between the step's two ends. The currents at the step's end push the magnets and the rings' carriers through the next step, a named force "induction" on each body. The push and the EMF are thus one step apart; the ledger reads the gap this leaves, and a run at half the step halves it.

The ledger promises energy counting the field's energy and the heat (A11.31). A "what if", Lenz reversed or the inductance ignored or induction switched off, is named in every reading (A11.32). Every Scene call is a sandbox control:

| Scene call | What it does |
|---|---|
| `add_ring(name, centre, radius, wire_radius, turns=1, load=None, axis=None)` | a copper ring, a coil of bunched turns, a load closing it |
| `add_coil(name, inductance, resistance, capacitance=None, charge=None)` | a lumped coil, with a capacitor charged to q |
| `drive_ring(name, emf, switched_on_at, switched_off_at)`, `drive_ring_alternating(name, amplitude, angular_frequency)` | a battery or an alternating source in a ring |
| `carry_magnet(name, moment, carried_by)` | a point magnet on a body |
| `ramp_solenoid(name, centre, radius, rate)` | a long solenoid whose field rises steadily |
| `add_bar_on_rails(name, body, length, field, resistance)`, `add_copper_tube(name, magnet, inner, outer)` | the two brakes |
| `set_induction(on)`, `set_lenz_sign(sign)`, `set_inductance_what_if(on)`, `set_superconducting(name)` | the what ifs, and a ring with no resistance |

## What the model leaves out

Every field is the field of the sources' present state (A11.26). A current switched on in a ring reaches a charge one metre away in the first step, and light needs 3.17 ns to cover the 0.95 m from the ring's nearest point: that is Tier 11c's trigger. Iron, and every material that magnetizes, is Tier 11d's: Faraday's ring and every transformer here are air-cored, and weaker by the iron's permeability. A ring with no resistance keeps its flux, which is all this tier claims of a superconductor; the Meissner effect is outside it. Eddy currents are computed where the scene is symmetric about an axis, so the paths are circles; a sheet's currents need a solve over the sheet, and the bar on rails stands for the linear brake. The skin effect enters through the choice of −7/4 or −2 in L alone. Charges faster than a few percent of c wait for Tier 13b.

## Reference

### Assumptions

| Id | Title |
|---|---|
| **A11.19** | Flux through a ring |
| **A11.20** | Faraday's law |
| **A11.21** | Lenz's law |
| **A11.22** | A ring's resistance and self-inductance |
| **A11.23** | Mutual inductance of coaxial rings |
| **A11.24** | A ring's exact step |
| **A11.25** | The induced electric field |
| **A11.26** | The quasi-static limit |
| **A11.27** | Joule heat is booked |
| **A11.28** | A circuit is a damped oscillator |
| **A11.29** | Eddy currents as rings |
| **A11.30** | Induction in a scene |
| **A11.31** | The induction's energy account |
| **A11.32** | What ifs are flagged |

Each is stated in full in `engine/tier11b_induction/assumptions.py` and `simulation/induction_assumptions.py`, with the code that enforces it, citing its id on the line of the check, and the tests that check it.

### Measured results and their verdicts

| Measurement | Theory | Verdict |
|---|---|---|
| Faraday's ring, 1831: a pulse at make, an opposite pulse at break, none while steady | two pulses of equal and opposite charge, M ΔI₁/R | the pattern agrees; no figure printed, so no σ |
| Weber and Kohlrausch's ratio, 3.1074 × 10⁸ m/s | c = 299 792 458 m/s | 3.65% high; their uncertainty unread, undecided (A0.40) |
| Levin, da Silveira and Rizzato's 22.9 s through 1.7 m of pipe | 26.0 s, the ring stack with a chosen moment of 0.832 A m² | undecided: no stated uncertainty, and the moment chosen |
| Kerst's 2.3 MeV electrons on an orbit of 7.5 cm | a guide field of 0.12294 T (p from relativity) or 0.06819 T (Newton's p) | undecided (A0.40): his field unread |

### Left out

The presets the plan names and this tier has not built yet: MAGNET_AND_CONDUCTOR, FARADAY_DISC, RING_PENDULUM_THROUGH_A_MAGNET, JUMPING_RING, MAGNET_LEVITATES_OVER_A_PERFECT_RING and TWO_BENCH_CONSTANTS_MAKE_A_SPEED. MacLatchy, Backman and Bogan's pipe (Am. J. Phys. 61, 1096 (1993)), Lenz's paper, Henry's and Thomson's reports, and Weber and Kohlrausch's own determinations are unread (`docs/sources/TO_READ.md`).

### Departures from the plan

1. The copper tube's data are Levin, da Silveira and Rizzato's (2006), whose figures were found; MacLatchy's (1993) wait to be read. The preset is MAGNET_DOWN_A_COPPER_PIPE.
2. The quasi-static ratio of the trigger reads 6.67 × 10⁻⁹ with the magnet's time taken as the ring's radius over its speed, 0.05 s, and the scene's size as the ring's diameter; the plan's 3.3 × 10⁻⁹ took 0.1 s.
3. The transformer, the driven circuit and the generator are presets beside the plan's list.
4. The plan re-opens Tier 5's `Field` and `Environment.forces` so that a field may read the clock. The charges' Boris step sums its fields in `simulation/charges.py`, apart from Tier 5's Environment, so the clock entered there, a re-opening of Tier 11a's simulation (commit `tier11a: a charge's sources may read the clock`).
5. The plan's Tier 3 re-opening, the energy account booking the field's energy and the Joule heat, is made in the scene's energy law (`Scene.laws`, `Scene._system_totals`, `readings.system`): the rows join the bodies' energy, and the law is kept to one step's work, the lag between an EMF and its push.
6. BETATRON accelerates a proton on Kerst's orbit radius with chosen ramps; his electrons are relativistic, and the comparison is set as two predictions of his unread field.

### The trigger to leave

`tests/test_tier11b_wiggle_and_wait.py::test_a_charge_one_metre_away_feels_nothing_before_light_could_reach_it`. A ring of radius 5 cm driven by an EMF switched on at t = 0, and a test charge at rest 1 m from its centre, in its plane. No influence can reach the charge before 0.95 m/c = 3.16886 ns. In this tier the induced field −∂A/∂t is the field of the ring's present current, and it reaches the charge in the first step.

### Concept to code

| Concept | Code |
|---|---|
| Flux through a ring; mutual and self inductance | `engine/tier11b_induction/flux.py` |
| A ring's exact step, its heat and energy | `engine/tier11b_induction/ring.py` |
| The ring and the magnet pushing each other | `engine/tier11b_induction/magnet_and_ring.py` |
| Coupled rings, the implicit midpoint rule | `engine/tier11b_induction/network.py` |
| Capacitors; the series RLC circuit | `engine/tier11b_induction/circuit.py` |
| The induced electric field; the ramped solenoid | `engine/tier11b_induction/induced_field.py` |
| Motional EMF: rails, discs, spinning rings | `engine/tier11b_induction/motional.py` |
| Eddy currents as a stack of rings | `engine/tier11b_induction/eddy.py` |
| The field's energy | `engine/tier11b_induction/field_energy.py` |
| Coils of turns, the transformer | `engine/tier11b_induction/transformer.py` |
| The quasi-static ratio | `engine/tier11b_induction/quasi_static.py` |
| Induction in the Scene | `simulation/induction.py` |
| The dataset | `simulation/datasets/induction.py` |

### Literature

- MIT 8.02, Electricity and Magnetism, Walter Lewin, Spring 2002: Lecture 16 (electromagnetic induction, Faraday's law, Lenz's law), Lecture 17 (motional EMF and dynamos, eddy currents, magnetic braking), Lecture 19 (levitation and superconductivity), Lecture 20 (inductance, RL circuits, magnetic field energy), Lecture 24 (transformers, car coils, RC circuits), Lecture 25 (driven LRC circuits and resonance).
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II: ch. 16 (induced currents), ch. 17 (the laws of induction; §17-2, the exceptions to the flux rule), ch. 23 (cavity resonators, the limit of the lumped circuit); the chapter numbers from memory.
- E. M. Purcell and D. J. Morin, *Electricity and Magnetism*, 3rd ed. (2013), ch. 7; D. J. Griffiths, *Introduction to Electrodynamics*, 4th ed. (2017), ch. 7; J. D. Jackson, *Classical Electrodynamics*, 3rd ed. (1999), §5.15 to §5.18.
- M. Faraday, *Experimental Researches in Electricity*, First Series, Phil. Trans. R. Soc. 122, 125 (1832); H. F. E. Lenz, Ann. Phys. Chem. 31, 483 (1834); J. Henry, Am. J. Sci. 22, 403 (1832); J. C. Maxwell, *A Treatise on Electricity and Magnetism* (1873), Vol. 2, art. 701; E. B. Rosa and F. W. Grover, Bull. Bur. Stand. 8, 1 (1912); A. Einstein, Ann. Phys. 17, 891 (1905), the introduction.
- Y. Levin, F. L. da Silveira and F. B. Rizzato, Am. J. Phys. 74, 815 (2006); M. Longair, Phil. Trans. R. Soc. A 373, 20140473 (2015).
