# Tier 19: stars

## The question

The Sun shines at 3.83 × 10²⁶ W. What holds the Sun up, and how hot must its centre be for a gas of ions and electrons
to push outward as hard as gravity pulls inward? Could the Sun be brighter? [The Sun as a polytrope](preset:SUN_AS_A_POLYTROPE)
answers the first two with a ball of ideal gas of the Sun's mass and radius, and
[Eddington's limit](preset:EDDINGTON_LIMIT) answers the third.

Lane (1870) asked the first question of a gas ball held up by its own heat. Emden (1907) wrote the equation for the
general index, and Eddington (1926) took the index 3 as the standard model of a star's interior.
The central temperature that results, 1.18 × 10⁷ K, is 25 per cent below the standard solar model of Bahcall et al.
(2001), 1.5696 × 10⁷ K. This tier shows the model, derives each of its steps, and says what it leaves out.

## Hydrostatic equilibrium

Take a thin spherical shell of radius r and thickness dr in a star of total mass M and density ρ(r). The shell has
weight ρ dV g, with g = G m(r)/r² and m(r) the mass inside r. The pressure difference across the shell balances it:

    dP/dr = −ρ G m(r) / r²,        dm/dr = 4π r² ρ.                              (1)

These are the two equations of structure. Gravity is Tier 5's G (A5.2); the star's gravity at each radius is the
gravity of the mass inside it, which is Tier 5's shell theorem, so no uniform g is assumed. Near the surface of the
Earth the same law gives g = GM_earth/R_earth², and the Sun's surface value is 274 m/s², as the planet's own pull.

Eliminating m by differentiating (1) and using (2):

    (1/r²) d/dr ( (r²/ρ) dP/dr ) = −4π G ρ.                                      (3)

Equation (3) is a second-order equation in P and ρ. A second relation closes it: the equation of state.

## The uniform sphere and its central pressure

For a uniform ball of density ρ̄ = 3M/(4πR³), equation (1) with m(r) = (4π/3) ρ̄ r³ gives
dP/dr = −(4π/3) G ρ̄² r. Integrating from the surface, where P = 0, to the centre:

    P_c = (2π/3) G ρ̄² R² = 3 G M² / (8 π R⁴).

For the Sun, with M = 1.989 × 10³⁰ kg and R = 6.957 × 10⁸ m, this is 1.34 × 10¹⁴ Pa. The closed form is a test of the
tier (`test_the_uniform_ball_is_the_closed_form_and_its_density_ratio_is_one`). The uniform ball is the simplest
hydrostatic model, but its density is not a polytrope's: it is the incompressible limit, n → 0 (below).

## The polytrope and the Lane–Emden equation

A polytrope has an equation of state P = K ρ^(1 + 1/n), where the index n sets the exponent. Let

    ρ = ρ_c θⁿ,   P = K ρ_c^(1+1/n) θ^(n+1),   r = α ξ,   α² = (n+1) K ρ_c^(1/n − 1) / (4π G).

Substituting into (3) gives Lane's equation (Lane 1870; Emden 1907; Chandrasekhar 1939, ch. IV):

    (1/ξ²) d/dξ ( ξ² dθ/dξ ) = −θⁿ,   θ(0) = 1,  θ'(0) = 0.                       (4)

Equation (4) has a first zero ξ₁ where the density, and so the pressure, vanish: the surface. Tier 14d's solver
(`engine/tier14d_statistics/lane_emden.py`) integrates (4) with a Richardson-extrapolated step, and returns ξ₁ and
ω_n = −ξ₁² θ'(ξ₁). From these:

- the mass M = 4π α³ ρ_c ω_n, the radius R = α ξ₁, so the density ratio is ρ_c/ρ̄ = ξ₁³/(3 ω_n);
- the central pressure P_c = K ρ_c^(1+1/n) = 4π G α² ρ_c² / (n + 1), the value that the equilibrium fixes;
- the central temperature from the ideal gas, below.

The index n = 0 is the limit P ∝ ρ^∞, the incompressible ball with ρ = ρ_c constant. Equation (4) then reads
θ'' + (2/ξ) θ' = −1, with solution θ = 1 − ξ²/6: ξ₁ = √6 and ω₀ = 2√6, so ρ_c/ρ̄ = 1, which is the uniform ball of the
previous section, with P_c = 3GM²/(8πR⁴) reproduced from the general formula. This is the closed form the code uses
for n = 0.

### The index 3 (Eddington 1926)

For n = 3, ξ₁ = 6.8968 and ω₃ = 2.0182, so ρ_c/ρ̄ = 54.18. The central density of the Sun in this model is
7.64 × 10⁴ kg/m³, and the central pressure is 1.24 × 10¹⁶ Pa. Eddington (1926, The Internal Constitution of the Stars,
ch. VI and XVI) used the index 3 because the gas with radiation pressure in the Sun's core has the adiabatic exponent
γ = 4/3 of pure radiation, which is the index n = 1/(γ − 1) = 3. The index-3 polytrope is a star whose pressure is set by
its density alone, P = K ρ^(4/3). The Sun's core is not a polytrope in detail; the model is kept as the standard first
model because its mass, radius and central pressure follow in closed form from the Lane–Emden solution.

The index 1.5 (γ = 5/3, a monatomic ideal gas) has ξ₁ = 3.6538 and ω = 2.7141; its density ratio is 5.99 and its central
temperature 7.41 × 10⁶ K. The index 3 model's central pressure is 92.6 times the uniform ball's, its density ratio 54.18
times the mean: the star is far more concentrated than a uniform ball.

## The ideal gas and the mean molecular weight

The gas is ideal, P = ρ k T / (μ m_u), with k Boltzmann's constant (Tier 12), m_u the atomic mass unit, and μ the mean
molecular weight: the mass per particle in units of m_u. With the central pressure and density of the last section,

    T_c = μ m_u P_c / (k ρ_c).

The composition sets μ. A fully ionised gas of hydrogen mass fraction X, helium Y and metals Z has, per unit mass, 2X/m_u
nuclei of hydrogen (one proton and one electron each, two particles), 3Y/(4 m_u) helium particles (one nucleus and two
electrons, three particles per 4 m_u), and Z/(2 m_u) metal particles, the standard approximation taking the metals as nuclei of mass number near 2 (one
particle per two nucleons). Summing the particles,

    1/μ = 2X + 3Y/4 + Z/2.                                                         (5)

The calculator takes μ = 0.6, the value for a gas of solar composition as the brief gives it. Equation (5) gives μ = 0.617
at X = 0.70, Y = 0.28, Z = 0.02, and μ = 0.599 at X = 0.74, Y = 0.24, Z = 0.02. The brief's Eddington opacity uses X = 0.70
(below): the two composition choices are not the same, and the calculator carries both as given. This is an open point for the owner to settle; the code takes no position.

With μ = 0.6 and the Sun's uniform-ball pressure, T_c = 6.88 × 10⁶ K. With the index 1.5 it is 7.41 × 10⁶ K, and with
the index 3, 1.176 × 10⁷ K, with the uncertainty from G's range of ±793 K. The density ratio carries the Richardson error of ω_n from Tier 14d. Bahcall et al. (2001) give the standard model's central temperature as
1.5696 × 10⁷ K; the index 3 result is 0.749 of it. The central density of the standard model is about 1.5 × 10⁵ kg/m³
(to be confirmed against the paper's table; this sprint did not read the table), against 7.64 × 10⁴ kg/m³ here.

The radiation pressure at the centre is a T⁴/3, and the check A19.1 states it as a share of the gas pressure: 4.2 × 10⁻³
for the uniform ball, 8.8 × 10⁻⁴ for the index 1.5, and 3.9 × 10⁻⁴ for the index 3. The gas is ideal to a few parts in
a thousand, so the model holds without radiation pressure entering the equation of state.

## The virial estimate as a cross-check

The virial theorem for a star in equilibrium, 2K + Ω = 0 with the gravitational energy Ω = −3GM²/((5 − n) R) for a
polytrope and K the kinetic energy, gives the volume integral of the pressure:

    3 ∫ P dV = −Ω = 3 G M² / ((5 − n) R),   so   ⟨P⟩ = 3 G M² / (4 π (5 − n) R⁴).

For the index 0 this is 0.4 P_c, the uniform ball's ratio of 2/5. For the index 3 it is 3GM²/(8πR⁴), the uniform ball's
central pressure: 1.34 × 10¹⁴ Pa. The mean temperature is then T̄ = μ m_u ⟨P⟩/(k ρ̄) = 6.88 × 10⁶ K. The model's central
temperature is 1.71 times the mean, and the ratio is P_c ρ̄/(⟨P⟩ ρ_c) = 92.6/54.18 = 1.71, the same number from the
two sides. The cross-check is the order of magnitude and the trend in n: the virial mean is 6.9 × 10⁶ K for the Sun,
and the index-3 centre is 1.7 times hotter.

## Eddington's luminosity

Radiation leaving the star at luminosity L passes through a sphere of radius r with flux F = L/(4π r²). Electrons
absorb and scatter it, and each unit mass of gas with opacity κ (area per unit mass) takes a force κF/c. Gravity pulls
it with GM/r² per unit mass. The two balance at every radius when

    κ L / (4π r² c) = G M / r²,   so   L_Edd = 4 π G M c / κ,                          (6)

which does not depend on r (Eddington 1926). A star brighter than L_Edd would blow off its outer layers, and a
star of mass M and opacity κ cannot be brighter than (6) in steady state with this opacity alone.

### The opacity of electron scattering

Thomson scattering by a free electron has cross-section σ_T = 6.6525 × 10⁻²⁹ m². A fully ionised gas has one electron
per proton in hydrogen and one per two nucleons in helium (two electrons for four nucleons). Per unit mass the electron
count is (X + Y/2 + Z/2)/m_u, which is (1 + X)/(2 m_u) when the metals are counted as helium is, each contributing one
electron per two nucleons. The mass per
electron is then 2 m_u/(1 + X), and the scattering coefficient is

    κ = σ_T (1 + X) / (2 m_u) = 0.0398 m²/kg × (1 + X)/2 = 0.0199 (1 + X) m²/kg.

The standard rounding is 0.2 cm²/g, that is 0.02 m²/kg, giving κ = 0.02 (1 + X) m²/kg (A19.2). The rounding is a
0.5 per cent systematic that the code does not carry; the value is recorded here, in full. Atoms bound to
their electrons absorb and emit by bound-free and free-free processes, which the opacity of a hot core neglects; at
10⁷ K the gas is fully ionised, so this is an assumption to check, and A19.2 names it.

### The numbers

With κ = 0.034 m²/kg at X = 0.70:

- Sun: L_Edd = 4π G M c/κ = 1.470 × 10³¹ W = 3.84 × 10⁴ L_sun. The Sun's luminosity is 2.60 × 10⁻⁵ of this limit.
- 100 solar masses: L_Edd = 3.84 × 10⁶ L_sun = 1.47 × 10³³ W. A star of this mass has a luminosity of order 10⁶ L_sun,
  an illustrative figure and not a source-checked one, which is 0.26 of the limit.

The uncertainty of L_Edd is G's relative range, carried in the `Quantity`, and the rounding of κ above.

## What the polytrope leaves out

The polytrope with n = 3 and the Lane–Emden equation (4) describe hydrostatic equilibrium and the gas law, and nothing
more. Two physical processes are missing, and the calculator's numbers carry their effects:

- Energy transport. Equilibrium does not fix how the luminosity leaves the star: the energy equation dL/dr = 4π r² ρ ε
  (nuclear generation ε), and the temperature gradient, which is radiative (dT/dr set by κ and L) or convective (set by
  the adiabat). A polytrope fixes P(ρ) and so fixes the temperature gradient implicitly, with no link to L. The index 3 has
  the adiabat P ∝ ρ^(4/3) throughout.
- Composition gradients. μ in (5) is constant here. In the Sun the hydrogen fraction falls towards the centre as helium
  is made, so μ rises there, and the central temperature falls for a given pressure. The standard model includes this
  effect; its size here is not computed.

The polytrope is therefore a model of the equilibrium of a self-gravitating gas, and a check of the sizes of the
quantities; the Sun's interior is not a polytrope in detail.

## In the simulation

Both presets are calculator presets: one body at rest, stopped after one second, with the explainer's numbers read from
the engine.

- [The Sun as a polytrope](preset:SUN_AS_A_POLYTROPE): the uniform ball, n = 1.5 and n = 3, central density,
  pressure and temperature, against the standard model.
- [Eddington's limit](preset:EDDINGTON_LIMIT): L_Edd for the Sun and for 100 solar masses, beside the Sun's luminosity.

## Assumptions

- A19.1: the polytrope's index lies in [0, 3] (`engine/tier19_stars/structure.py`); the radiation pressure at the centre
  is below 10⁻² of the gas pressure.
- A19.2: the opacity is electron scattering alone, κ = 0.02 (1 + X) m²/kg, with X in [0, 1]
  (`engine/tier19_stars/eddington.py`).

## Sources

- Lane, J. H. (1870), "On the theoretical temperature of the Sun ...", American Journal of Science, second series 50, 57.
  Not in Crossref; cited from the work; open text was not read in this sprint.
- Emden, R. (1907), Gaskugeln: Anwendungen der mechanischen Wärmetheorie auf kosmologische und meteorologische
  Probleme, Teubner, Leipzig. Not in Crossref; open text was not read in this sprint.
- Chandrasekhar, S. (1939), An Introduction to the Study of Stellar Structure, University of Chicago Press. Crossref
  returns a reissue record for this title, which is unconfirmed as the 1939 book; the book was not read in this sprint.
- Eddington, A. S. (1926), The Internal Constitution of the Stars, Cambridge University Press. Confirmed in Crossref:
  doi:10.1017/cbo9780511600005 (Cambridge Library Collection reissue, 1988).
- Bahcall, J. N., Pinsonneault, M. H. and Basu, S. (2001), "Solar Models: Current Epoch and Time Dependences,
  Neutrinos, and Helioseismological Properties", The Astrophysical Journal 555, 990. Confirmed in Crossref:
  doi:10.1086/321493. The central temperature 1.5696 × 10⁷ K is from the brief; to be confirmed in the paper's table.
  The standard model's central density is to be confirmed the same way.
- Prsa, A. et al. (2016), "Nominal values for selected solar and planetary quantities", The Astronomical Journal 152, 41,
  for the IAU 2015 solar constants (`engine/tier19_stars/units.py`).
- The Sun's luminosity, 3.828 × 10²⁶ W, and the 100 solar-mass luminosity of 10⁶ L_sun are as stated in
  `engine/tier19_stars/units.py` and the preset explainer; the latter is illustrative and unsourced.
