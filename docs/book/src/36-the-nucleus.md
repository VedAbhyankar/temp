# The nucleus

In 1909, Hans Geiger and Ernest Marsden aimed a beam of alpha particles from a radon source at a gold foil 400 nm thick and counted the scintillations flashed on a zinc-sulfide screen placed in front of the foil. Roughly one alpha particle in eight thousand bounced backward by more than 90°. J. J. Thomson's model of the atom—a diffuse sphere of positive charge of radius R_atom ~ 10⁻¹⁰ m studded with electrons—gave an electric field far too weak to reverse a 5.5 MeV alpha particle in a single pass; multiple random small deflections of order 10⁻² rad across ~10³ atomic layers produce a Gaussian angular distribution whose probability of reaching 90° is smaller than 10⁻¹⁰⁰⁰. Ernest Rutherford (1911) saw the only resolution: the entire positive charge Z e and almost all the mass of the atom sit inside a compact nucleus whose radius lies below 10⁻¹⁴ m.

Understanding that compact core requires four interconnected pieces of physics: the hyperbolic Coulomb orbit that maps the nuclear size, the balance of short-range strong cohesion, electrostatic repulsion, and Fermi-gas exclusion that governs binding energies and fission across the nuclide chart, quantum barrier penetration that spans twenty-four orders of magnitude in alpha-decay lifetimes, and the coupled rate equations that track radioactive chains from parent to daughter.

## Rutherford's differential cross section {#sec:rutherford}

Consider a projectile of charge Z₁ e, mass m, and asymptotic speed v₀ (kinetic energy E = ½ m v₀²) approaching a heavy, effectively stationary target nucleus of charge Z₂ e along a straight line offset from the target by the *impact parameter* b. The two nuclei repel via the Coulomb potential

V(r) = Z₁ Z₂ e² / (4 π ε₀ r) = κ / r,   κ = Z₁ Z₂ e² / (4 π ε₀) > 0.

Before solving the orbit, compute the distance of closest approach d₀ in a head-on collision (b = 0). At the turning point r = d₀, the projectile comes momentarily to rest and all initial kinetic energy converts into electrostatic potential energy:

E = κ / d₀   ⇒   d₀ = Z₁ Z₂ e² / (4 π ε₀ E).  {#eq:rutherford-d0}

For a 5.5 MeV alpha particle (Z₁ = 2) hitting a gold nucleus (Z₂ = 79), evaluating {{num:eq:rutherford-d0}} with e² / (4 π ε₀) = 1.439 96 MeV fm gives

d₀ = (2 × 79 × 1.439 96 MeV fm) / (5.5 MeV) = 41.4 fm = 4.14 × 10⁻¹⁴ m.

Because the measured gold scattering obeyed the point-charge Coulomb law all the way to backscattering, the gold nuclear radius had to be substantially smaller than 41 fm—four orders of magnitude smaller than the atom itself.

For a general impact parameter b > 0, both energy E and angular momentum L = m v₀ b = b √(2 m E) are conserved. In polar coordinates (r, φ) centred on the target nucleus, the orbit equation of Chapter 10 uses the Binet substitution u(φ) = 1 / r. Since r² φ̇ = L / m, transforming time derivatives to angle derivatives gives dr/dt = −(L / m) du/dφ and d²r/dt² = −(L² / m²) u² d²u/dφ². Substituting into the radial equation of motion m (r̈ − r φ̇²) = +κ / r² (positive sign for repulsion) yields

d²u/dφ² + u = −m κ / L².

Choosing the polar axis φ = 0 along the symmetry line passing through the point of closest approach (where du/dφ = 0 and u is maximal), the general solution is

u(φ) = 1 / r(φ) = (m κ / L²) (e_orb cos φ − 1),

where e_orb > 1 is the eccentricity of the repulsive hyperbola. To determine e_orb in terms of E and L, evaluate total energy at closest approach φ = 0, where ṙ = 0 and u₀ = (m κ / L²)(e_orb − 1):

E = L² u₀² / (2 m) + κ u₀ = (m κ² / (2 L²)) (e_orb − 1)² + (m κ² / L²) (e_orb − 1) = (m κ² / (2 L²)) (e_orb² − 1).

Solving for e_orb² and substituting L² = 2 m E b² and κ = E d₀ gives

e_orb² = 1 + 2 E L² / (m κ²) = 1 + (2 E)(2 m E b²) / (m E² d₀²) = 1 + (2 b / d₀)².

The incoming and outgoing asymptotes occur where r → ∞, meaning u(φ) → 0, which fixes the asymptote angle φ_∞ by

cos φ_∞ = 1 / e_orb.

::: proof Exact Rutherford scattering formula
By symmetry about the closest-approach axis φ = 0, the incoming trajectory approaches from angle −φ_∞ and recedes along +φ_∞. A straight undeflected ray would continue through angle π, so the net scattering deflection angle θ between the incoming and outgoing asymptotes is

θ = π − 2 φ_∞   ⇒   φ_∞ = (π − θ) / 2.

Taking the cosine of both sides connects θ directly to the eccentricity:

cos φ_∞ = cos(π / 2 − θ / 2) = sin(θ / 2) = 1 / e_orb.

Square both sides and invert to eliminate e_orb:

csc²(θ / 2) = e_orb² = 1 + (2 b / d₀)².

Apply the trigonometric identity csc²(θ / 2) − 1 = cot²(θ / 2) and take the positive square root (since b > 0 and 0 < θ < π):

2 b / d₀ = cot(θ / 2)   ⇒   b(θ) = (d₀ / 2) cot(θ / 2).  {#eq:rutherford-b}

Now map the incoming flux to the outgoing solid angle. Particles striking the target within the thin concentric ring between impact parameters b and b + |db| cross an annular area dσ = 2 π b |db| and scatter into the solid-angle band dΩ = 2 π sin θ |dθ| between angles θ and θ + dθ. The differential cross section is therefore

dσ / dΩ = (2 π b |db|) / (2 π sin θ |dθ|) = (b / sin θ) |db / dθ|.

Differentiate {{num:eq:rutherford-b}} with respect to θ using d(cot u)/du = −csc² u and the chain rule du/dθ = ½:

db / dθ = −(d₀ / 4) csc²(θ / 2) = −d₀ / (4 sin²(θ / 2)).

Expand sin θ = 2 sin(θ / 2) cos(θ / 2) and substitute both b(θ) and |db/dθ|:

dσ / dΩ = [(d₀ / 2) (cos(θ / 2) / sin(θ / 2)) / (2 sin(θ / 2) cos(θ / 2))] · [d₀ / (4 sin²(θ / 2))].

The factor cos(θ / 2) cancels identically between numerator and denominator, collecting all factors of 2 into (1/2)(1/2)(1/4) = 1/16 and all sines into sin⁴(θ / 2):

dσ / dΩ = (d₀ / 4)² csc⁴(θ / 2) = [Z₁ Z₂ e² / (16 π ε₀ E)]² csc⁴(θ / 2).  {#eq:rutherford}

Geiger and Marsden (1913) measured alpha counts across angles from 5° to 150°—spanning five orders of magnitude in intensity—and verified the csc⁴(θ / 2) angular law, the Z₂² target-charge dependence, and the E⁻² energy dependence across gold, silver, and copper foils. Remarkably, the exact quantum Coulomb scattering amplitude reproduces {{num:eq:rutherford}} identically without any ħ correction.
:::

## Nuclear binding and the semi-empirical mass formula {#sec:semf}

::: figure nuclear-binding-curve
{{svg:ch35.binding_energy_curve}}
Binding energy per nucleon B(A, Z*)/A along the valley of stability from the Bethe–Weizsäcker liquid-drop formula beside atomic-mass evaluation benchmarks, peaking near iron-56.
:::

Precision mass spectrometry (AME 2020) shows that every bound nucleus of Z protons and N = A − Z neutrons has a smaller rest mass M_nuc(Z, A) than the sum of its separated constituents. That mass defect defines the *nuclear binding energy*

B(Z, A) = [Z m_p + N m_n − M_nuc(Z, A)] c² = [Z M(¹H) + N m_n − M_atom(Z, A)] c²,

where adding Z electron masses to both terms lets us compute B directly from tabulated neutral atomic masses (neglecting electron binding energies of order a few keV compared with hundreds of MeV). Dividing by mass number A reveals a striking empirical fact: for almost all nuclei with A ≥ 12, the binding energy per nucleon B / A lies near a flat plateau of 8.0 to 8.8 MeV, peaking at ⁵⁶Fe (8.790 MeV/nucleon) and ⁶²Ni (8.795 MeV/nucleon) before drifting gradually down to 7.591 MeV/nucleon at ²³⁵U.

If every nucleon attracted every other nucleon across the whole nucleus, the number of interacting pairs A(A − 1)/2 would make B grow as A² and B / A grow linearly with A. The observed constancy of B / A proves that the strong nuclear force *saturates*: each nucleon binds only to its immediate neighbours within a range of ~1.5 fm. Electron-scattering measurements of nuclear charge distributions confirm that nuclear matter is nearly incompressible, with radius

R = r₀ A^{1/3},   r₀ ≈ 1.2 fm,

so that the nuclear volume V = (4 / 3) π R³ = (4 / 3) π r₀³ A grows strictly proportionally to A, fixing a universal interior nucleon density ρ₀ = A / V ≈ 0.17 nucleons/fm³.

In 1935, Carl Friedrich von Weizsäcker and Hans Bethe modelled this incompressible nuclear liquid drop—supplemented by the Fermi-gas Pauli exclusion principle from Chapter 35—to construct the *semi-empirical mass formula* (SEMF) for B(Z, A) out of five distinct physical terms:

B(Z, A) = a_V A − a_S A^{2/3} − a_C Z(Z − 1) A^{−1/3} − a_A (A − 2 Z)² / A + δ(Z, A).  {#eq:semf}

Let us derive the exact functional dependence and physical origin of every single term.

1. Volume cohesion (+a_V A). Because the strong force saturates to a fixed coordination number of nearest neighbours, each interior nucleon contributes a constant positive binding energy a_V ≈ 15.75 MeV, giving a total volume term +a_V A.

2. Surface tension (−a_S A^{2/3}). Nucleons residing on the outer boundary of the drop have neighbours on only one side and therefore miss roughly half of their cohesive bonds. The number of surface nucleons is proportional to the surface area 4 π R² = 4 π r₀² A^{2/3}, subtracting a surface energy penalty −a_S A^{2/3} with a_S ≈ 17.80 MeV.

3. Electrostatic Coulomb repulsion (−a_C Z(Z − 1) A^{−1/3}). Unlike the short-range strong force, the Coulomb repulsion acts between every pair of protons across the entire nuclear diameter. Model the nuclear charge Q = Z e as uniformly distributed through a sphere of radius R = r₀ A^{1/3} with constant charge density ρ_e = Q / ((4 / 3) π R³). Build the sphere concentrically from radius r = 0 to r = R: when the inner sphere has radius r, it encloses charge

q(r) = (4 / 3) π r³ ρ_e = Q (r / R)³.

Adding a thin spherical shell of thickness dr brings in charge dq = 4 π r² ρ_e dr = 3 Q (r² / R³) dr from infinity to the surface potential φ(r) = q(r) / (4 π ε₀ r), requiring electrostatic work

dU_C = [q(r) / (4 π ε₀ r)] dq = [Q (r / R)³ / (4 π ε₀ r)] · [3 Q (r² / R³) dr] = [3 Q² / (4 π ε₀ R⁶)] r⁴ dr.

Integrating from r = 0 to r = R evaluates the electrostatic self-energy of a uniform charged sphere:

U_C = [3 Q² / (4 π ε₀ R⁶)] ∫_0^R r⁴ dr = [3 Q² / (4 π ε₀ R⁶)] · (R⁵ / 5) = (3 / 5) Q² / (4 π ε₀ R).

This continuous expression includes the unphysical self-repulsion of each individual proton with itself. Since Z protons form Z(Z − 1) / 2 distinct pairs (which is Z(Z − 1) / Z² of the continuous pair count), replacing Z² by Z(Z − 1) removes the self-energy cleanly:

E_C = (3 / 5) [Z(Z − 1) e² / (4 π ε₀ r₀)] A^{−1/3} = a_C Z(Z − 1) A^{−1/3}.

Evaluating the theoretical prefactor at r₀ = 1.20 fm yields a_C = (3 / 5)(1.439 96 MeV fm) / (1.20 fm) = 0.720 MeV; empirical fits give a_C = 0.711 MeV, corresponding to r₀ = 1.215 fm—a direct check of our uniform-sphere integral.

4. Neutron–proton asymmetry (−a_A (A − 2 Z)² / A). Even in the absence of Coulomb repulsion, nuclear forces favour equal numbers of protons and neutrons (Z = N = A / 2) because protons and neutrons are distinct spin-½ fermions filling separate Fermi seas inside the same nuclear volume V = (4 / 3) π r₀³ A. From {{ref:ch:35}} (the Fermi momentum and degeneracy pressure relations), a non-relativistic degenerate Fermi gas of K spin-½ fermions of mass m_N in volume V has total zero-point kinetic energy

U_kin(K) = (3 / 5) K E_F = (3 / 10) (ħ² / m_N) (3 π²)^{2/3} K^{5/3} V^{−2/3}.

Summing the separate proton (K = Z) and neutron (K = N) kinetic energies inside V = V₀ A (with V₀ = (4 / 3) π r₀³) gives

U_kin(Z, N) = C (Z^{5/3} + N^{5/3}) / A^{2/3},   C = (3 / 10) (ħ² / m_N) (3 π² / V₀)^{2/3}.

Introduce the dimensionless neutron excess parameter η = (N − Z) / A = (A − 2 Z) / A, so that N = (A / 2)(1 + η) and Z = (A / 2)(1 − η). Substituting into U_kin gives

U_kin = C · 2^{−5/3} A [(1 + η)^{5/3} + (1 − η)^{5/3}].

Expand both powers around η = 0 using the binomial series (1 ± η)^α = 1 ± α η + ½ α(α − 1) η² ± … with α = 5 / 3 and ½ α(α − 1) = ½ (5 / 3)(2 / 3) = 5 / 9:

(1 + η)^{5/3} = 1 + (5 / 3) η + (5 / 9) η² + O(η³),

(1 − η)^{5/3} = 1 − (5 / 3) η + (5 / 9) η² + O(η³).

Adding the two series cancels every odd power of η identically:

(1 + η)^{5/3} + (1 − η)^{5/3} = 2 + (10 / 9) η² + O(η⁴).

Recognizing that the symmetric-matter Fermi energy is E_{F,0} = (ħ² / (2 m_N)) (3 π² / (2 V₀))^{2/3} ≈ 33 MeV (so C · 2^{−5/3} · 2 = (3 / 5) E_{F,0}), the excess kinetic energy paid for creating neutron–proton asymmetry is

ΔU_kin = (3 / 5) E_{F,0} · (5 / 9) A η² = ⅓ E_{F,0} (A − 2 Z)² / A ≈ (11 MeV) (A − 2 Z)² / A.

The isospin-dependent strong interaction adds a nearly equal potential penalty (proton–neutron pairs experience a slightly deeper attraction than like-nucleon pairs), bringing the total empirical asymmetry coefficient to a_A ≈ 23.70 MeV.

5. Spin pairing (+δ(Z, A)). Like nucleons in the same spatial orbital lower their energy when their spins couple antiparallel to total spin zero. Consequently, even-Z even-N nuclei are extra bound (+a_P A^{−1/2}), odd-Z odd-N nuclei are less bound (−a_P A^{−1/2}), and odd-A nuclei carry δ = 0, with a_P ≈ 11.18 MeV.

::: example ch35-ex2 Binding energy of ⁵⁶Fe versus ²³⁵U and the fission Q-value
Using the standard SEMF parameters a_V = 15.75 MeV, a_S = 17.80 MeV, a_C = 0.711 MeV, a_A = 23.70 MeV, and a_P = 11.18 MeV, compute each term of {{num:eq:semf}} for ⁵⁶Fe (Z = 26, N = 30, even–even) and ²³⁵U (Z = 92, N = 143, even–odd):

For ⁵⁶Fe (A = 56, A^{1/3} = 3.8259, A^{2/3} = 14.637, A − 2 Z = 4):
- Volume: +15.75 × 56 = +882.00 MeV
- Surface: −17.80 × 14.637 = −260.54 MeV
- Coulomb: −0.711 × (26 × 25) / 3.8259 = −120.80 MeV
- Asymmetry: −23.70 × 16 / 56 = −6.77 MeV
- Pairing: +11.18 / √56 = +1.49 MeV
Total B(⁵⁶Fe) = 495.38 MeV, so B / A = 8.846 MeV/nucleon (compared with the exact AME 2020 measurement 492.260 MeV, or 8.7904 MeV/nucleon—accurate to 0.6 per cent).

For ²³⁵U (A = 235, A^{1/3} = 6.1710, A^{2/3} = 38.081, A − 2 Z = 51):
- Volume: +15.75 × 235 = +3701.25 MeV
- Surface: −17.80 × 38.081 = −677.84 MeV
- Coulomb: −0.711 × (92 × 91) / 6.1710 = −964.55 MeV
- Asymmetry: −23.70 × 2601 / 235 = −262.31 MeV
- Pairing: 0 MeV
Total B(²³⁵U) = 1796.55 MeV, so B / A = 7.645 MeV/nucleon (exact AME 2020 value: 1783.865 MeV, or 7.5909 MeV/nucleon). Notice how the Coulomb penalty grows to nearly 1 GeV in uranium, pulling B / A down by 1.20 MeV/nucleon below iron.

Now compute the prompt energy release Q of thermal-neutron fission n + ²³⁵U → ¹⁴¹Ba + ⁹²Kr + 3 n. Evaluating {{num:eq:semf}} for the two daughter nuclei gives:
- ¹⁴¹Ba (Z = 56, A = 141): 2220.75 − 482.22 − 420.69 − 141.40 + 0 = 1176.44 MeV (B / A = 8.344 MeV)
- ⁹²Kr (Z = 36, A = 92): 1449.00 − 362.77 − 198.40 − 103.04 + 1.17 = 785.96 MeV (B / A = 8.543 MeV)

Because energy is released when products are more tightly bound than reactants,
Q = B(¹⁴¹Ba) + B(⁹²Kr) − B(²³⁵U) = 1176.44 + 785.96 − 1796.55 = 165.85 MeV.

The exact AME 2020 masses give Q = 173.2 MeV promptly, with subsequent beta decays of the neutron-rich fission fragments raising the total energy per fission event to roughly 200 MeV—tens of millions of times larger than any chemical bond. The Coulomb term alone drops from 964.6 MeV to 420.7 + 198.4 = 619.1 MeV, releasing 345 MeV of electrostatic energy that more than pays for the 167 MeV of extra surface area created by splitting one drop into two.
:::

## Alpha decay as quantum tunnelling (Gamow 1928) {#sec:gamow}

Heavy nuclei above lead relieve their electrostatic stress by emitting a tightly bound ⁴He nucleus (an alpha particle, B = 28.30 MeV). By 1911, Hans Geiger and John Nuttall had discovered an astonishing empirical law: alpha-decay half-lives span more than twenty-four orders of magnitude—from 3.0 × 10⁻⁷ s for ²¹²Po (Q_α = 8.954 MeV) to 1.40 × 10¹⁰ yr = 4.4 × 10¹⁷ s for ²³²Th (Q_α = 4.082 MeV)—even though the kinetic energy Q_α of the emitted alpha particle varies by barely a factor of two. Even more bafflingly, Rutherford's scattering experiments proved that the Coulomb barrier at the nuclear surface R ~ 9 fm stands near 25 to 30 MeV high; a 4 MeV alpha particle has nowhere near enough classical energy to climb over the wall.

In 1928, George Gamow—and independently Ronald Gurney and Edward Condon—resolved both puzzles in one stroke through quantum tunnelling. Outside the nuclear contact radius R, a preformed alpha particle (charge Z_α = 2, reduced mass μ = m_α m_d / (m_α + m_d)) moves in the repulsive Coulomb potential of the daughter nucleus (charge Z_d e):

V(r) = 2 Z_d e² / (4 π ε₀ r)   (r > R).

The barrier lies above the decay energy Q_α everywhere between the nuclear edge r = R and the outer classical turning point r = b where V(b) = Q_α:

b = 2 Z_d e² / (4 π ε₀ Q_α).

Writing V(r) = Q_α (b / r), the classically forbidden region R ≤ r ≤ b has local imaginary wave number κ(r) = (1 / ħ) √(2 μ [V(r) − Q_α]).

::: proof WKB Gamow tunnelling integral and the Geiger–Nuttall law
In the Wentzel–Kramers–Brillouin (WKB) approximation, the amplitude of the wave function attenuates across the barrier by exp(−G), so the barrier transmission probability is T ≈ exp(−2 G), where the *Gamow exponent* is

G = (1 / ħ) ∫_R^b √(2 μ [V(r) − Q_α]) dr = (√(2 μ Q_α) / ħ) ∫_R^b √(b / r − 1) dr.

Evaluate the integral exactly by the trigonometric substitution

r = b cos² φ,   dr = −2 b cos φ sin φ dφ.

Check the limits of integration:
- at the outer turning point r = b, cos² φ = 1, so φ = 0;
- at the nuclear radius r = R, cos² φ₀ = R / b, so φ₀ = arccos(√(R / b)).

Rewrite the square root using 1 / cos² φ − 1 = tan² φ (positive on 0 ≤ φ ≤ φ₀ < π/2):

√(b / r − 1) = √(1 / cos² φ − 1) = tan φ = sin φ / cos φ.

Substitute both the integrand and dr, reversing the integration limits to absorb the minus sign in dr:

∫_R^b √(b / r − 1) dr = ∫_{φ₀}^0 (sin φ / cos φ) (−2 b cos φ sin φ dφ) = 2 b ∫_0^{φ₀} sin² φ dφ.

Apply the half-angle identity 2 sin² φ = 1 − cos(2 φ) and integrate term by term:

2 b ∫_0^{φ₀} sin² φ dφ = b ∫_0^{φ₀} [1 − cos(2 φ)] dφ = b [φ − ½ sin(2 φ)]_0^{φ₀} = b (φ₀ − sin φ₀ cos φ₀).

Substitute back cos φ₀ = √(R / b) and sin φ₀ = √(1 − R / b) to obtain the exact closed-form Gamow exponent:

G = (√(2 μ Q_α) b / ħ) [arccos(√(R / b)) − √((R / b)(1 − R / b))].  {#eq:gamow-exact}

To extract the Geiger–Nuttall scaling, set x = √(R / b) ≪ 1 (typically R / b ~ 0.15–0.35) and expand both terms in powers of x:

arccos x = π / 2 − x − x³ / 6 − O(x⁵),

x √(1 − x²) = x (1 − x² / 2 − O(x⁴)) = x − x³ / 2 − O(x⁵).

Subtracting the second series from the first yields

arccos x − x √(1 − x²) = π / 2 − 2 x + ⅓ x³ + O(x⁵).

Keep the leading two terms and substitute b = 2 Z_d e² / (4 π ε₀ Q_α) along with the asymptotic relative speed v = √(2 Q_α / μ) (so √(2 μ Q_α) / Q_α = 2 / v):

2 G ≈ [4 π Z_d e² / (4 π ε₀ ħ v)] − 4 √(4 μ Z_d e² R / (4 π ε₀ ħ²)) = [2 π Z_d Z_α e² / (4 π ε₀ ħ v)] − 4 √(2 μ Z_d Z_α e² R / (4 π ε₀ ħ²)).

With assault frequency f₀ ~ v_in / (2 R) ~ 10²¹ s⁻¹, the decay constant is λ = f₀ exp(−2 G) and the half-life is t_{1/2} = (ln 2 / f₀) exp(+2 G). Taking base-10 logarithms yields the Geiger–Nuttall law:

log₁₀ t_{1/2} = [2 π Z_d e² √(2 μ) / (4 π ε₀ ħ ln 10)] (1 / √Q_α) + const = A Z_d / √Q_α + B.
:::

The numbers reveal why a factor-of-two shift in Q_α transforms microseconds into billions of years. Evaluate the exact WKB formula {{num:eq:gamow-exact}} with R = 1.2 (A_d^{1/3} + 4^{1/3}) fm for two real alpha emitters:
- For ²¹²Po → ²⁰⁸Pb + α (Z_d = 82, A_d = 208, Q_α = 8.954 MeV): R = 9.01 fm, b = 26.37 fm, giving 2 G = 32.29 and transmission probability exp(−2 G) = 9.52 × 10⁻¹⁵.
- For ²³⁸U → ²³⁴Th + α (Z_d = 90, A_d = 234, Q_α = 4.270 MeV): R = 9.30 fm, b = 60.70 fm, giving 2 G = 87.98 and transmission probability exp(−2 G) = 6.21 × 10⁻³⁹.

The ratio of transmission probabilities is exp(87.98 − 32.29) = exp(55.69) = 1.53 × 10²⁴, matching the 10²⁴ ratio between the half-lives of ²³⁸U (4.47 × 10⁹ yr = 1.41 × 10¹⁷ s) and ²¹²Po (2.99 × 10⁻⁷ s) directly from first-principles quantum mechanics.

::: figure gamow-geiger-nuttall-fig
{{svg:ch35.gamow_geiger_nuttall}}
Exact WKB Gamow tunneling curve log₁₀(t_{1/2} / s) versus the Coulomb parameter Z_d / √(Q_α / MeV) from {{num:eq:gamow-exact}} (blue line, evaluated at Z_d = 88, r₀ = 1.20 fm) overlaid with six measured alpha emitters spanning 24 orders of magnitude from ²¹²Po (0.30 μs) to ²³²Th (1.4 × 10¹⁰ yr).
:::

## Radioactive decay chains and Bateman's rate equations {#sec:bateman}

Because quantum tunnelling is a memoryless Poisson process, each radioactive nucleus of species k decays during an infinitesimal interval dt with constant probability λ_k dt, where λ_k = ln(2) / t_{1/2,k} is the *decay constant*. When a parent population N₁(t) decays into a daughter N₂(t), which itself decays into N₃(t) and onward down a serial chain, the populations obey the coupled linear first-order differential equations

dN₁/dt = −λ₁ N₁,   dN_k/dt = λ_{k−1} N_{k−1} − λ_k N_k   (k ≥ 2).  {#eq:bateman}

Begin with the fundamental two-species link N₁ → N₂ starting from a pure parent sample N₁(0) = N₀, N₂(0) = 0. Solving the first equation by separation of variables gives

dN₁ / N₁ = −λ₁ dt   ⇒   ln(N₁(t) / N₀) = −λ₁ t   ⇒   N₁(t) = N₀ exp(−λ₁ t).

Substitute N₁(t) into the daughter equation and move the homogeneous term to the left:

dN₂/dt + λ₂ N₂ = λ₁ N₀ exp(−λ₁ t).

This is a linear first-order ODE with integrating factor μ(t) = exp(∫ λ₂ dt) = exp(λ₂ t). Multiply every term by exp(λ₂ t) and recognize the left-hand side as an exact product derivative:

exp(λ₂ t) (dN₂/dt) + λ₂ exp(λ₂ t) N₂ = d/dt [exp(λ₂ t) N₂(t)] = λ₁ N₀ exp((λ₂ − λ₁) t).

Integrate both sides from t' = 0 to t' = t assuming λ₁ ≠ λ₂, using N₂(0) = 0:

exp(λ₂ t) N₂(t) − 0 = λ₁ N₀ ∫_0^t exp((λ₂ − λ₁) t') dt' = [λ₁ N₀ / (λ₂ − λ₁)] [exp((λ₂ − λ₁) t) − 1].

Multiply through by exp(−λ₂ t) to obtain the exact daughter population at every instant:

N₂(t) = N₀ [λ₁ / (λ₂ − λ₁)] [exp(−λ₁ t) − exp(−λ₂ t)].  {#eq:bateman2}

Because N₂(0) = 0 and N₂(t) → 0 as t → ∞ while N₂(t) > 0 for all t > 0, the daughter population rises to a single maximum at a unique peak time t_max. To find t_max, differentiate {{num:eq:bateman2}} with respect to t and set dN₂/dt = 0:

dN₂/dt = N₀ [λ₁ / (λ₂ − λ₁)] [−λ₁ exp(−λ₁ t_max) + λ₂ exp(−λ₂ t_max)] = 0.

Since the prefactor is non-zero, the bracket must vanish:

λ₁ exp(−λ₁ t_max) = λ₂ exp(−λ₂ t_max)   ⇒   exp((λ₁ − λ₂) t_max) = λ₁ / λ₂.

Taking the natural logarithm of both sides isolates the exact peak time:

t_max = ln(λ₁ / λ₂) / (λ₁ − λ₂).  {#eq:bateman-tmax}

Notice that {{num:eq:bateman-tmax}} is strictly positive whether λ₁ > λ₂ (both numerator and denominator positive) or λ₁ < λ₂ (both negative), and by L'Hôpital's rule approaches 1 / λ as λ₁ → λ₂ (Problem {{ref:prob:ch35-p3}}).

::: proof Exact multi-species Bateman solution and secular equilibrium
For an arbitrary chain of k species with initial conditions N₁(0) = N₀ and N_j(0) = 0 for all j ≥ 2, take the Laplace transform Ñ_j(s) = ∫_0^∞ e^{−s t} N_j(t) dt of {{num:eq:bateman}}:

(s + λ₁) Ñ₁(s) = N₀,   (s + λ_j) Ñ_j(s) = λ_{j−1} Ñ_{j−1}(s)   (j ≥ 2).

Solving recursively from j = 1 up to k yields

Ñ_k(s) = N₀ (∏_{j=1}^{k−1} λ_j) / ∏_{j=1}^k (s + λ_j).

When all decay constants λ₁, …, λ_k are distinct, partial-fraction decomposition gives

1 / ∏_{j=1}^k (s + λ_j) = ∑_{i=1}^k c_i / (s + λ_i),

where the residue c_i is obtained by multiplying through by (s + λ_i) and evaluating at s = −λ_i:

c_i = 1 / ∏_{m ≠ i} (λ_m − λ_i).

Inverting each simple pole (s + λ_i)⁻¹ → exp(−λ_i t) yields Harry Bateman's (1910) general closed form:

N_k(t) = N₀ (∏_{j=1}^{k−1} λ_j) ∑_{i=1}^k [exp(−λ_i t) / ∏_{m ≠ i} (λ_m − λ_i)].

For k = 2, this immediately recovers {{num:eq:bateman2}}. Two asymptotic regimes govern laboratory and geophysical chains:
- When the parent is vastly longer-lived than the daughter (λ₁ ≪ λ₂), over timescales λ₂⁻¹ ≪ t ≪ λ₁⁻¹ the fast transient exp(−λ₂ t) decays away while exp(−λ₁ t) ≈ 1 and λ₂ − λ₁ ≈ λ₂. Equation {{num:eq:bateman2}} simplifies to λ₂ N₂(t) ≈ λ₁ N₁(t) [1 − exp(−λ₂ t)] → λ₁ N₁(t): the daughter activity A₂ = λ₂ N₂ locks onto the parent activity A₁ = λ₁ N₁, a state called *secular equilibrium*.
- When λ₁ < λ₂ without λ₁ ≪ λ₂, for t ≫ λ₂⁻¹ the ratio of activities approaches the constant A₂ / A₁ → λ₂ / (λ₂ − λ₁) > 1 (*transient equilibrium*).
:::

::: example ch35-ex1 Secular ingrowth of radon-222 from radium-226
From NUBASE 2020, ²²⁶Ra has t_{1/2,1} = 5.049 22 × 10¹⁰ s (~1600 yr, λ₁ = 1.3728 × 10⁻¹¹ s⁻¹) and its gaseous alpha daughter ²²²Rn has t_{1/2,2} = 330 177.6 s (3.8215 d, λ₂ = 2.0993 × 10⁻⁶ s⁻¹), giving λ₁ / λ₂ = 6.539 × 10⁻⁶.

1. Peak radon population time from {{num:eq:bateman-tmax}}:
   t_max = ln(6.539 × 10⁻⁶) / (1.3728 × 10⁻¹¹ − 2.0993 × 10⁻⁶) s = (−11.9377) / (−2.0993 × 10⁻⁶) s = 5.687 × 10⁶ s = 65.82 d.
2. Activity ratio after exactly ten radon half-lives (t = 3.3018 × 10⁶ s = 38.215 d):
   Secular equilibrium predicts A₂ / A₁ = λ₂ N₂ / (λ₁ N₁) = 1 − 2⁻¹⁰ = 0.999 023.
   Integrating the full four-species chain ²²⁶Ra → ²²²Rn → ²¹⁸Po → ²¹⁴Pb yields A₂ / A₁ = 0.998 985, differing by only 3.8 × 10⁻⁵—precisely the tiny depletion of radium during those thirty-eight days.
:::

::: sim
`worlds/equations/RADON_INGROWTH.scene` integrates the stiff four-species Bateman system using `equation` rows and NUBASE 2020 half-lives (`DECAY_CHAINS`), reproducing the activity ratio 0.998 985 at t = 10 t_{1/2}(Rn). `worlds/films/FLAGSHIP_RUTHERFORD_SCATTERING.scene` renders a four-probe Coulomb scattering fan at 60 fps. Nuclear binding masses and 15 even-even alpha emitters live in `NUCLEI` (AME 2020) and `ALPHA_DECAY` (NUBASE 2020).
:::

Rutherford's scattering fan, the liquid-drop binding curve, Gamow's barrier exponent, and Bateman's chains carry quantum mechanics straight into the atomic core. Yet everything from Chapter 33 onward still rested on a non-relativistic wave equation that treats space and time asymmetrically and leaves spin's factor g = 2 inserted by hand. Chapter 37 finally reconciles quantum mechanics with special relativity—producing Dirac's equation, antiparticles, vacuum fluctuations, and the running gauge couplings of the Standard Model.

## Problems

::: problem ch35-p1 estimate
Compute the valley of beta stability Z*(A) by setting ∂B/∂Z = 0 at fixed A in {{num:eq:semf}} (omitting the pairing term δ and approximating Z(Z − 1) ≈ Z²), show that Z*(A) = A / [2 + (a_C / (2 a_A)) A^{2/3}], evaluate Z* for A = 56 and A = 235, and explain why stable heavy nuclei require an increasing excess of neutrons over protons.
:::

::: problem ch35-p2 derivation
Using the exact Gamow integral {{num:eq:gamow-exact}} of Section {{ref:sec:gamow}}, calculate the ratio of alpha-decay half-lives for ²¹²Po (Q_α = 8.954 MeV, Z_d = 82, A_d = 208) and ²³⁸U (Q_α = 4.270 MeV, Z_d = 90, A_d = 234) assuming equal pre-exponential assault frequencies and R = 1.2 (A_d^{1/3} + 4^{1/3}) fm.
:::

::: problem ch35-p3 derivation
Evaluate the degenerate limit λ₁ = λ₂ = λ in Bateman's chain both by taking the limit λ₂ → λ₁ of {{num:eq:bateman2}} using L'Hôpital's rule and by solving dN₂/dt + λ N₂ = λ N₀ e^{−λ t} directly via the integrating factor e^{λ t}. Prove that N₂(t) = N₀ λ t e^{−λ t} and locate the exact peak time t_max = 1 / λ.
:::

## Notes and references

- E. Rutherford, "The Scattering of α and β Particles by Matter and the Structure of the Atom", *Phil. Mag.* 21, 669–688 (1911); H. Geiger and E. Marsden, *Phil. Mag.* 25, 604–623 (1913).
- H. Bateman, "The solution of a system of differential equations occurring in the theory of radioactive transformations", *Proc. Cambridge Phil. Soc.* 15, 423–427 (1910).
- G. Gamow, "Zur Quantentheorie des Atomkernes", *Zeitschrift für Physik* 51, 204–212 (1928); R. W. Gurney and E. U. Condon, *Nature* 122, 439 (1928).
- C. F. v. Weizsäcker, *Zeitschrift für Physik* 96, 431–458 (1935); H. A. Bethe and R. F. Bacher, *Rev. Mod. Phys.* 8, 82–229 (1936).
- M. Wang et al. (AME 2020), *Chinese Physics C* 45, 030003 (2021); F. G. Kondev et al. (NUBASE 2020), *Chinese Physics C* 45, 030001 (2021).
