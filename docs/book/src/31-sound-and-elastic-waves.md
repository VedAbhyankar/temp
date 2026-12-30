# Sound and elastic waves

Strike one end of a brass rod or clap inside a stone gallery and a disturbance crosses the medium far faster than any bulk wind carries the material itself. The air molecules near the hands oscillate by fractions of a micrometre around their equilibrium positions, yet the compression pulse reaches a listener a hundred metres away in less than a third of a second. A wave transmits momentum and energy through local elastic restoring forces while the medium itself stays near its mean place.

In Book II, Proposition 49 of the *Principia* (1687), Isaac Newton constructed the first quantitative theory of sound in air. Modelling the gas as a one-dimensional chain of elastic pulses obeying Robert Boyle's isothermal law p / ρ = const, he derived a speed c_N = √(p₀/ρ₀). At standard atmospheric pressure p₀ = 101 325 Pa and dry-air density ρ₀ = 1.2929 kg/m³ at 0 °C, Newton's formula yields

c_N = √(101 325 / 1.2929) m/s = 279.95 m/s.

Measurements told a different story. French academicians timing the interval between the flash and the report of cannon fired across measured baselines near Paris obtained speeds close to 331.4 m/s at 0 °C—leaving Newton's prediction 51.5 m/s, or 15.5 per cent, too low. Newton speculated in later editions about the finite volume of air particles and suspended water vapour, without resolving the discrepancy. More than a century elapsed before Pierre-Simon Laplace (1816) located the missing physics in thermodynamics. When a sound wave compresses a parcel of air, its temperature rises slightly; when the wave rarefies it half a period later, its temperature falls. At audible frequencies, adjacent crests and troughs are far too wide apart for heat conduction to equalize their temperatures during a single cycle. The compression is therefore adiabatic (p ρ⁻γ = const) with heat-capacity ratio γ = c_p / c_v = 7/5 for diatomic gases. The stiffer adiabatic response multiplies the wave speed by √γ = √1.400 = 1.18322, raising 279.95 m/s to 331.24 m/s and matching modern measurements to two parts in ten thousand.

This chapter derives the linear acoustic wave equation line by line from mass conservation, Euler's momentum law, and thermodynamics; constructs d'Alembert's general solution and the standing-wave eigenmodes of pipes; tracks acoustic energy flow, impedance mismatch, Doppler shifts, and supersonic Mach cones; and extends the theory to isotropic elastic solids, where shear stiffness splits mechanical waves into distinct longitudinal and transverse families.

## Linearized acoustics and the wave equation {#sec:acoustic-wave}

Consider a compressible, inviscid fluid occupying space with mass density ρ(x, t), pressure p(x, t), and velocity field u(x, t). From the continuum mechanics of {{ref:ch:16}}, conservation of mass and Newton's second law for a fluid element take the Euler form

∂ρ/∂t + ∇ · (ρ u) = 0,  {#eq:ac-mass}

ρ (∂u/∂t + (u · ∇) u) = −∇p.  {#eq:ac-mom}

In one spatial dimension along the x axis, with velocity component u(x, t), these two nonlinear partial differential equations read

∂ρ/∂t + ∂(ρ u)/∂x = 0,   ρ (∂u/∂t + u ∂u/∂x) = −∂p/∂x.

Equations {{num:eq:ac-mass}} and {{num:eq:ac-mom}} hold for shocks, explosions, and winds of arbitrary amplitude. Ordinary sound sits in the small-amplitude regime around a uniform, quiescent equilibrium state characterized by constant density ρ₀, constant pressure p₀, and zero mean velocity u₀ = 0. Write the disturbed fields as

ρ(x, t) = ρ₀ + ρ'(x, t),   p(x, t) = p₀ + p'(x, t),   u(x, t) = u'(x, t),

where the acoustic fluctuations satisfy |ρ'| ≪ ρ₀, |p'| ≪ p₀, and |u'| ≪ c, with c the characteristic propagation speed to be determined. For convenience we drop the prime on u and write u directly for the small acoustic particle velocity, since the background velocity vanishes identically.

We now substitute these perturbed fields into the one-dimensional conservation laws and expand every term explicitly. Starting with mass conservation,

∂(ρ₀ + ρ')/∂t + ∂[(ρ₀ + ρ') u]/∂x = 0.

Because ρ₀ is constant in both space and time, ∂ρ₀/∂t = 0 and ∂(ρ₀ u)/∂x = ρ₀ ∂u/∂x. Expanding the remaining product gives

∂ρ'/∂t + ρ₀ ∂u/∂x + ∂(ρ' u)/∂x = 0.

Compare the magnitudes of the second and third terms. For a disturbance of wavelength λ and velocity amplitude U, ∂(ρ₀ u)/∂x has scale ρ₀ U / λ, while ∂(ρ' u)/∂x has scale ρ' U / λ. Their ratio is |ρ'|/ρ₀ ≪ 1. The nonlinear product ∂(ρ' u)/∂x is second-order small and drops out in the linear approximation, leaving

∂ρ'/∂t + ρ₀ ∂u/∂x = 0.

Turning to Euler's one-dimensional momentum equation, substitute ρ = ρ₀ + ρ' and p = p₀ + p':

(ρ₀ + ρ') (∂u/∂t + u ∂u/∂x) = −∂(p₀ + p')/∂x.

Since p₀ is spatially uniform, ∂p₀/∂x = 0. Multiplying out the left-hand side yields four terms:

ρ₀ ∂u/∂t + ρ' ∂u/∂t + ρ₀ u ∂u/∂x + ρ' u ∂u/∂x = −∂p'/∂x.

Let us estimate the size of every term on the left relative to the leading inertia term ρ₀ ∂u/∂t, which has scale ρ₀ ω U for angular frequency ω = 2π c / λ.
1. The term ρ' ∂u/∂t has ratio |ρ'|/ρ₀ ≪ 1 to the leading term.
2. The convective acceleration ρ₀ u ∂u/∂x has scale ρ₀ U² / λ = (U / c) (ρ₀ c U / λ), so its ratio to ρ₀ ω U is of order U / c ≪ 1 (the acoustic Mach number).
3. The cubic term ρ' u ∂u/∂x is smaller by (|ρ'|/ρ₀)(U/c).

Dropping all terms of second and third order in the small fluctuations leaves the linearized momentum equation ρ₀ ∂u/∂t = −∂p'/∂x, or in three dimensions

ρ₀ ∂u/∂t + ∇p' = 0.  {#eq:ac-u}

The pair ∂ρ'/∂t + ρ₀ ∇ · u = 0 and {{num:eq:ac-u}} contains three scalar unknowns in 1D (ρ', p', u) and needs a thermodynamic equation of state linking p' to ρ'. Because heat transfer between neighbouring fluid elements is negligible at audible frequencies, each fluid parcel evolves at constant specific entropy s. Expanding the equation of state p = p(ρ, s) in a Taylor series around ρ₀ at fixed s gives

p(ρ₀ + ρ', s) = p₀ + (∂p/∂ρ)_s ρ' + ½ (∂²p/∂ρ²)_s (ρ')² + …

Retaining the first-order term defines the squared isentropic sound speed c² = (∂p/∂ρ)_s and yields the linear constitutive relation

p' = c² ρ'.

The quantity K_s = ρ₀ (∂p/∂ρ)_s = ρ₀ c² is the isentropic bulk modulus of the medium: it measures the fractional pressure increase required to produce a given fractional compression −ΔV/V = ρ'/ρ₀. Substituting ρ' = p' / c² into the linearized mass equation ∂ρ'/∂t + ρ₀ ∇ · u = 0 and multiplying through by c² produces the pressure–velocity system

∂p'/∂t + ρ₀ c² ∇ · u = 0,  {#eq:ac-p}

paired with {{num:eq:ac-u}}.

::: proof Derivation of the three-dimensional acoustic wave equation and Laplace speed
To eliminate the velocity field u between {{num:eq:ac-p}} and {{num:eq:ac-u}}, differentiate {{num:eq:ac-p}} partially with respect to time t:

∂²p'/∂t² + ρ₀ c² ∂(∇ · u)/∂t = 0.

Next take the spatial divergence of {{num:eq:ac-u}} and multiply by c²:

ρ₀ c² ∇ · (∂u/∂t) + c² ∇ · (∇p') = 0.

For smooth acoustic fields, mixed partial derivatives commute, so ∂(∇ · u)/∂t = ∇ · (∂u/∂t), and the divergence of the gradient is the Laplacian ∇ · (∇p') = ∇²p'. Subtracting the second equation from the first cancels the velocity term identically and yields the three-dimensional scalar wave equation

∂²p'/∂t² − c² ∇²p' = 0.

Taking the curl of {{num:eq:ac-u}} gives ρ₀ ∂(∇ × u)/∂t = −∇ × (∇p') = 0, since the curl of any gradient vanishes identically. Thus linearized sound waves in an inviscid fluid are strictly irrotational (∇ × u = 0) if the fluid begins irrotational. Introducing a scalar velocity potential φ such that u = ∇φ reduces {{num:eq:ac-u}} to ∇(ρ₀ ∂φ/∂t + p') = 0, so p' = −ρ₀ ∂φ/∂t (absorbing any spatially uniform function of time into φ). Substituting u = ∇φ and p' = −ρ₀ ∂φ/∂t into {{num:eq:ac-p}} shows that φ obeys the identical wave equation ∂²φ/∂t² − c² ∇²φ = 0.

To compute c explicitly for an ideal gas of molar mass M and constant molar heat capacities C_v and C_p = C_v + R, start from the first law of thermodynamics for one mole of gas undergoing a reversible adiabatic change (δQ = 0):

dU = C_v dT = −p dV.

Differentiating the ideal-gas law p V = R T gives R dT = p dV + V dp, so dT = (p dV + V dp)/R. Substituting this expression into C_v dT = −p dV gives

(C_v / R) (p dV + V dp) = −p dV.

Multiply both sides by R and collect the p dV terms:

C_v V dp + (C_v + R) p dV = 0.

Using Mayer's identity C_p = C_v + R and defining the adiabatic index γ = C_p / C_v, divide through by C_v p V:

dp / p + γ dV / V = 0.

Because the mass of the parcel is fixed, its density ρ = M / V satisfies dρ/ρ = −dV/V. Substituting dV/V = −dρ/ρ gives

dp / p − γ dρ / ρ = 0.

Integrating yields ln p − γ ln ρ = const, or Laplace's adiabatic gas law

p ρ⁻γ = const.

Differentiating p ρ⁻γ = const directly with respect to ρ gives ρ⁻γ (dp/dρ) − γ p ρ⁻γ⁻¹ = 0; dividing by ρ⁻γ isolates the isentropic derivative

(∂p/∂ρ)_s = γ p / ρ.

Evaluating at equilibrium (p₀, ρ₀) and applying p₀ / ρ₀ = R T / M gives Laplace's sound speed:

c = √(γ p₀ / ρ₀) = √(γ R T / M).

In Newton's isothermal calculation, T is held fixed in p V = R T, so p / ρ = const, giving (∂p/∂ρ)_T = p₀ / ρ₀ and K_T = p₀. Replacing the isothermal bulk modulus K_T = p₀ by the adiabatic bulk modulus K_s = γ p₀ multiplies c by √γ. For dry diatomic air at T = 273.15 K (γ = 1.400, p₀ = 101 325 Pa, ρ₀ = 1.2929 kg/m³), Newton's formula yields c_N = √(101 325 / 1.2929) = 279.95 m/s, falling short by 15.48 per cent, whereas Laplace's formula gives c = √(1.400 × 101 325 / 1.2929) = 331.24 m/s, agreeing with Wong's (1986) standard-air measurement 331.29 ± 0.07 m/s within 0.02 per cent.
:::

Why does the adiabatic approximation work so well for audible sound? Compare two length scales at frequency f = ω/(2π). During one wave period, heat diffuses across a thermal diffusion length l_th = √(α_th / ω), where α_th = κ / (ρ₀ c_p) ≈ 1.9 × 10⁻⁵ m²/s is the thermal diffusivity of air at 0 °C. Meanwhile, a hot crest and its neighbouring cold trough sit half a wavelength apart, at distance λ/2 = c / (2 f). At f = 1000 Hz (ω = 6283 rad/s), we find

l_th = √(1.9 × 10⁻⁵ / 6283) m = 55.0 μm,   λ/2 = 331.24 / 2000 m = 165.6 mm.

The ratio l_th / (λ/2) is 3.3 × 10⁻⁴: heat diffuses less than one three-thousandth of the distance between crest and trough in a single cycle. Only when l_th approaches λ/2—near the crossover frequency f_cross = c² / (2π α_th) ≈ 9.2 × 10⁸ Hz, close to the molecular collision frequency in air—would sound cross over toward Newton's isothermal regime, and at that frequency viscous and thermal attenuation extinguish the wave within a single wavelength.

## d'Alembert's solution and wave propagation {#sec:dalembert}

::: figure acoustic-pulse-fdtd
{{svg:ch30.acoustic_pulse_propagation}}
A Gaussian pressure pulse at rest in a rigid 2 m duct splits into two counter-propagating acoustic fronts at c = 343 m/s, integrated by the pure-Python staggered FDTD solver.
:::

In one spatial dimension, the acoustic wave equation reduces to

∂²p'/∂t² − c² ∂²p'/∂x² = 0.  {#eq:wave-1d}

Jean le Rond d'Alembert discovered in 1747 that {{num:eq:wave-1d}} can be integrated completely by factoring the differential operator into two first-order operators, ∂²/∂t² − c² ∂²/∂x² = (∂/∂t − c ∂/∂x)(∂/∂t + c ∂/∂x). Equivalently, change from laboratory coordinates (x, t) to the two characteristic coordinates

ξ = x − c t,   η = x + c t.

A curve of constant ξ moves to the right at speed +c, while a curve of constant η moves to the left at speed −c. Apply the multivariable chain rule to express ∂/∂x and ∂/∂t in terms of ∂/∂ξ and ∂/∂η. Since ∂ξ/∂x = 1, ∂η/∂x = 1, ∂ξ/∂t = −c, and ∂η/∂t = +c, we have

∂/∂x = (∂ξ/∂x) ∂/∂ξ + (∂η/∂x) ∂/∂η = ∂/∂ξ + ∂/∂η,

∂/∂t = (∂ξ/∂t) ∂/∂ξ + (∂η/∂t) ∂/∂η = −c ∂/∂ξ + c ∂/∂η.

Apply each operator a second time to compute the second derivatives explicitly. For x:

∂²/∂x² = (∂/∂ξ + ∂/∂η)(∂/∂ξ + ∂/∂η) = ∂²/∂ξ² + 2 ∂²/(∂ξ ∂η) + ∂²/∂η².

For t:

∂²/∂t² = (−c ∂/∂ξ + c ∂/∂η)(−c ∂/∂ξ + c ∂/∂η) = c² ∂²/∂ξ² − 2 c² ∂²/(∂ξ ∂η) + c² ∂²/∂η².

Now form ∂²p'/∂t² − c² ∂²p'/∂x² by multiplying the x equation by c² and subtracting it from the t equation:

∂²p'/∂t² − c² ∂²p'/∂x² = c²(∂²p'/∂ξ² − ∂²p'/∂ξ²) + c²(−2 − 2) ∂²p'/(∂ξ ∂η) + c²(∂²p'/∂η² − ∂²p'/∂η²) = −4 c² ∂²p'/(∂ξ ∂η).

Both pure second derivatives cancel identically. Since c ≠ 0, the wave equation {{num:eq:wave-1d}} becomes the elementary mixed-derivative equation

∂²p' / (∂ξ ∂η) = 0.

Integrate first with respect to η at fixed ξ: the partial derivative ∂p'/∂ξ must be independent of η, so ∂p'/∂ξ = F(ξ) for some arbitrary single-variable function F. Next integrate with respect to ξ at fixed η, letting f(ξ) be an antiderivative of F(ξ) and g(η) the arbitrary integration "constant" with respect to ξ (which can depend on η). Returning to x and t yields d'Alembert's general solution:

p'(x, t) = f(x − c t) + g(x + c t).  {#eq:dalembert}

The term f(x − c t) retains the same value whenever x − c t stays constant, so its profile translates rigidly in the +x direction at speed c without changing shape. The term g(x + c t) translates rigidly in the −x direction at speed c. Every one-dimensional acoustic disturbance in an unbounded uniform medium is the linear superposition of a right-travelling wave and a left-travelling wave.

Given initial pressure p'(x, 0) = P₀(x) and initial rate of change ∂p'/∂t(x, 0) = Q₀(x) along the entire real line, d'Alembert's representation determines f and g explicitly. Evaluating {{num:eq:dalembert}} and its time derivative at t = 0 yields two equations for f(x) and g(x):

f(x) + g(x) = P₀(x),

−c f'(x) + c g'(x) = Q₀(x).

Divide the second equation by c and integrate from an arbitrary reference point x₀ to x:

−f(x) + g(x) = (1/c) ∫_{x₀}^x Q₀(s) ds + C,

where C = g(x₀) − f(x₀) is a constant. Adding and subtracting this identity with f(x) + g(x) = P₀(x) isolates f and g:

f(x) = ½ P₀(x) − (1/(2 c)) ∫_{x₀}^x Q₀(s) ds − ½ C,

g(x) = ½ P₀(x) + (1/(2 c)) ∫_{x₀}^x Q₀(s) ds + ½ C.

Evaluating f at x − c t and g at x + c t and summing causes the arbitrary constant C and the reference point x₀ to cancel identically, collapsing the difference of integrals into one integral from x − c t to x + c t:

p'(x, t) = ½ [P₀(x − c t) + P₀(x + c t)] + (1/(2 c)) ∫_{x−ct}^{x+ct} Q₀(s) ds.  {#eq:dalembert-ivp}

Two physical consequences leap straight out of {{num:eq:dalembert-ivp}}. First, if an initial localized pressure bump P₀(x) is released from rest (Q₀ = 0), it splits symmetrically into two half-height pulses moving in opposite directions at speed c. Second, the pressure at (x, t) depends solely on initial data inside the closed interval [x − c t, x + c t], called the *domain of dependence* of (x, t). No acoustic signal can outrun speed c, in stark contrast to the diffusion equation of {{ref:ch:30}}, whose Gaussian kernel responds instantaneously at arbitrarily large distances.

## Acoustic energy balance, impedance, and pipe modes {#sec:impedance}

::: figure organ-pipe-modes
{{svg:ch30.standing_modes_organ_pipe}}
Normalized standing pressure profiles for closed (rigid-end, cosine) and open (zero-excess-pressure, sine) acoustic pipes.
:::

The coupled first-order system {{num:eq:ac-p}}–{{num:eq:ac-u}} obeys an exact local conservation law for mechanical energy. Take the dot product of {{num:eq:ac-u}} with u and multiply {{num:eq:ac-p}} by p' / (ρ₀ c²):

ρ₀ u · ∂u/∂t + u · ∇p' = 0,

(p' / (ρ₀ c²)) ∂p'/∂t + p' (∇ · u) = 0.

Rewrite the two time derivatives using the product rule: ρ₀ u · ∂u/∂t = ∂(½ ρ₀ |u|²)/∂t and (p' / (ρ₀ c²)) ∂p'/∂t = ∂(p'² / (2 ρ₀ c²))/∂t. Add the two equations together:

∂/∂t [½ ρ₀ |u|² + p'² / (2 ρ₀ c²)] + (u · ∇p' + p' ∇ · u) = 0.

By the vector product rule, u · ∇p' + p' ∇ · u = ∇ · (p' u). Defining the acoustic energy density e_ac—the sum of kinetic energy density ½ ρ₀ |u|² and compressional potential energy density p'² / (2 ρ₀ c²)—and the acoustic intensity (energy flux vector) I as

e_ac = ½ ρ₀ |u|² + p'² / (2 ρ₀ c²),   I = p' u,  {#eq:ac-energy}

we obtain the local continuity equation for acoustic energy:

∂e_ac/∂t + ∇ · I = 0.  {#eq:ac-balance}

Integrating {{num:eq:ac-balance}} over any fixed control volume V and applying Gauss's divergence theorem confirms that the rate of decrease of acoustic energy inside V equals the net power (the surface integral of p' u · dS over ∂V) done by the pressure field across the boundary ∂V.

Now evaluate u_x, e_ac, and I for a pure right-travelling plane wave p'(x, t) = f(x − c t). Substituting p' into the one-dimensional momentum equation ρ₀ ∂u_x/∂t = −∂p'/∂x gives

ρ₀ ∂u_x/∂t = −f'(x − c t).

Notice that differentiating p'(x, t) = f(x − c t) with respect to t yields ∂p'/∂t = −c f'(x − c t), so −f'(x − c t) = (1/c) ∂p'/∂t. Therefore

ρ₀ ∂u_x/∂t = (1/c) ∂p'/∂t.

Integrating with respect to time and setting the steady background velocity to zero gives the exact plane-wave impedance relation:

u_x = +p' / (ρ₀ c)   (right-going wave),   u_x = −p' / (ρ₀ c)   (left-going wave),

where the minus sign for a left-going wave g(x + c t) arises because ∂g/∂t = +c g'(x + c t). The proportionality factor

Z = ρ₀ c

is the *specific acoustic impedance* of the medium, measured in kg m⁻² s⁻¹, a unit called the rayl after Lord Rayleigh. In a progressive plane wave, kinetic energy density equals compressional potential energy density at every instant and every point: ½ ρ₀ u_x² = ½ ρ₀ (p' / (ρ₀ c))² = p'² / (2 ρ₀ c²). Thus e_ac = p'² / (ρ₀ c²), and the energy flux is I_x = p' u_x = p'² / Z = c e_ac: the wave transports its entire energy density at speed c. For a harmonic wave p'(x, t) = P₀ cos(k x − ω t), the time average of cos² over a cycle is ½, so the mean acoustic intensity is ⟨I⟩ = P₀² / (2 Z). Because human hearing spans twelve orders of magnitude in intensity, acoustic levels are reported on the logarithmic decibel scale L_I = 10 log₁₀(⟨I⟩ / I₀) relative to the threshold reference I₀ = 10⁻¹² W/m².

What happens when a plane wave travelling along +x in medium 1 (density ρ₁, speed c₁, impedance Z₁ = ρ₁ c₁) strikes a flat interface at x = 0 separating it from medium 2 (density ρ₂, speed c₂, impedance Z₂ = ρ₂ c₂)? In the region x < 0, the total field is a sum of the incident right-going wave p_i(x − c₁ t) and a reflected left-going wave p_r(x + c₁ t); in the region x > 0, only a transmitted right-going wave p_t(x − c₂ t) propagates away from the boundary:

p₁(x, t) = p_i(x − c₁ t) + p_r(x + c₁ t),   u₁(x, t) = (1 / Z₁) [p_i(x − c₁ t) − p_r(x + c₁ t)],

p₂(x, t) = p_t(x − c₂ t),   u₂(x, t) = (1 / Z₂) p_t(x − c₂ t).

Two physical boundary conditions hold at the interface x = 0 for all times t. First, the pressure must be continuous across the interface, p₁(0, t) = p₂(0, t), because a finite pressure jump across a sheet of zero mass would produce an infinite acceleration. Second, the normal particle velocity must be continuous, u₁(0, t) = u₂(0, t), so the two media neither open a vacuum gap nor interpenetrate. Writing p_i, p_r, p_t for their values at x = 0 gives a 2 × 2 linear system:

p_i + p_r = p_t,

(p_i − p_r) / Z₁ = p_t / Z₂.

Substitute p_t = p_i + p_r from the first equation into the second and multiply through by Z₁ Z₂:

Z₂ (p_i − p_r) = Z₁ (p_i + p_r).

Collect p_r terms on the left and p_i terms on the right:

(Z₂ + Z₁) p_r = (Z₂ − Z₁) p_i.

Dividing by (Z₂ + Z₁) p_i yields the pressure reflection coefficient R_p = p_r / p_i, and substituting back into p_t = p_i + p_r = (1 + R_p) p_i gives the pressure transmission coefficient T_p = p_t / p_i:

T_p = 1 + (Z₂ − Z₁) / (Z₂ + Z₁) = (Z₂ + Z₁ + Z₂ − Z₁) / (Z₂ + Z₁) = 2 Z₂ / (Z₂ + Z₁).

To find the fraction of incident power reflected and transmitted, form the intensity ratios R_I = |I_r| / I_i = (p_r² / Z₁) / (p_i² / Z₁) = R_p² and T_I = I_t / I_i = (p_t² / Z₂) / (p_i² / Z₁) = (Z₁ / Z₂) T_p²:

R_p = (Z₂ − Z₁) / (Z₂ + Z₁),   T_p = 2 Z₂ / (Z₂ + Z₁),   R_I = R_p²,   T_I = 4 Z₁ Z₂ / (Z₁ + Z₂)².  {#eq:ac-rt}

Check energy conservation directly by summing the numerators of R_I and T_I over the common denominator (Z₁ + Z₂)²:

(Z₂ − Z₁)² + 4 Z₁ Z₂ = (Z₂² − 2 Z₁ Z₂ + Z₁²) + 4 Z₁ Z₂ = Z₂² + 2 Z₁ Z₂ + Z₁² = (Z₁ + Z₂)².

Therefore R_I + T_I = 1 holds identically for all positive impedances. Notice two striking limits of {{num:eq:ac-rt}}:
- When medium 2 is a rigid wall (Z₂ → ∞), normal velocity vanishes at the wall (u = 0, so ∂p'/∂n = 0 from {{num:eq:ac-u}}), R_p → +1, T_p → 2 (pressure doubles right at the rigid wall because incident and reflected crests add in phase), and R_I = 1.
- When medium 2 is an open pressure-release boundary (Z₂ → 0), acoustic pressure vanishes at the boundary (p' = 0), R_p → −1 (a compression reflects as a rarefaction with a π phase flip), T_p → 0, and R_I = 1.
- Only when the impedances match (Z₂ = Z₁) does reflection vanish completely (R_p = 0, T_I = 1). The middle-ear ossicles and the flared bell of a brass horn exist to bridge large impedance mismatches.

Confining a one-dimensional air column between two boundaries at x = 0 and x = L traps waves into discrete standing normal modes.

::: proof Eigenfrequencies of closed-closed, open-open, and closed-open acoustic pipes
Seek separable standing-wave solutions of {{num:eq:wave-1d}} in the product form p'(x, t) = X(x) T(t). Substituting into ∂²p'/∂t² = c² ∂²p'/∂x² gives

X(x) T''(t) = c² X''(x) T(t).

Divide both sides by c² X(x) T(t) to separate the variables:

T''(t) / (c² T(t)) = X''(x) / X(x).

Because the left side depends solely on t and the right side depends solely on x, both sides must equal a constant. For oscillatory solutions bounded in time, write that constant as −k² with k > 0 (defining ω = c k). This produces two ordinary differential equations:

T''(t) + ω² T(t) = 0,   X''(x) + k² X(x) = 0,

with general spatial solution X(x) = A cos(k x) + B sin(k x) and derivative X'(x) = −A k sin(k x) + B k cos(k x). Notice from ρ₀ ∂u_x/∂t = −∂p'/∂x that velocity antinodes sit where pressure nodes sit, and velocity nodes sit where ∂p'/∂x = 0 (pressure antinodes), shifted by a quarter wavelength.

1. Closed-closed pipe (rigid walls at x = 0 and x = L): u_x = 0 at both ends requires X'(0) = 0 and X'(L) = 0. Evaluating X'(0) = B k = 0 forces B = 0 (for k > 0). Then X'(L) = −A k sin(k L) = 0 with A ≠ 0 requires sin(k L) = 0, so k L = n π for n = 1, 2, 3, …. Thus

   X_n(x) = cos(n π x / L),   λ_n = 2 L / n,   f_n = ω_n / (2π) = n c / (2 L).

2. Open-open pipe (open ends at x = 0 and x = L): ideal pressure release requires X(0) = 0 and X(L) = 0. Evaluating X(0) = A = 0 leaves X(x) = B sin(k x). Then X(L) = B sin(k L) = 0 with B ≠ 0 again requires sin(k L) = 0, giving k L = n π for n = 1, 2, 3, …:

   X_n(x) = sin(n π x / L),   λ_n = 2 L / n,   f_n = n c / (2 L).

   Both closed-closed and open-open pipes produce the complete harmonic series (fundamental f₁ = c / (2 L) plus all integer multiples 2 f₁, 3 f₁, …).

3. Closed-open pipe (rigid wall at x = 0, open end at x = L): the conditions are X'(0) = 0 and X(L) = 0. From X'(0) = B k = 0 we get B = 0, leaving X(x) = A cos(k x). The open-end condition X(L) = A cos(k L) = 0 then requires k L = (2 m − 1) π / 2 for m = 1, 2, 3, …:

   X_m(x) = cos((2 m − 1) π x / (2 L)),   λ_m = 4 L / (2 m − 1),   f_m = (2 m − 1) c / (4 L).

   A pipe closed at one end sounds an octave lower than an open pipe of the same length (f₁ = c / (4 L)) and supports only odd harmonics (f₁, 3 f₁, 5 f₁, …), giving the clarinet its hollow woody timbre compared with the oboe or flute.
:::

In a real open cylindrical pipe of radius a, the oscillating air plug extends slightly beyond the physical lip before its pressure relaxes to ambient, so the effective acoustic length exceeds the geometric length by an end correction ΔL ≈ 0.61 a at each open end—a classic calculation by Helmholtz and Rayleigh that organ builders account for when voicing pipes.

## Moving sources, Doppler shift, and Mach cones {#sec:doppler}

When the emitter or receiver moves relative to the acoustic medium, the pitch heard by the receiver differs from the intrinsic oscillation frequency f₀ of the source. Christian Doppler predicted this frequency shift in 1842, and Christoph Buys Ballot verified it in 1845 by stationing trumpeters on an open railway flatcar drawn past musicians with absolute pitch along the Utrecht–Maarssen line.

We derive the exact formula geometrically by tracking two consecutive wavefront crests in the rest frame of the stationary fluid. Suppose a harmonic source emits crests separated by period T₀ = 1 / f₀ while moving in the +x direction at subsonic speed v_s < c toward a listener. At t = 0, the source is at x = 0 and emits crest 1. At any later time t > 0, crest 1 has expanded as a sphere of radius c t, so its forward edge along the +x axis sits at

x₁(t) = c t.

At time t = T₀, the source has advanced to x = v_s T₀ and emits crest 2. At any later time t > T₀, crest 2 has travelled for duration t − T₀ at speed c, so its forward edge sits at

x₂(t) = v_s T₀ + c (t − T₀).

The spatial wavelength λ' in front of the moving source is the distance between these two consecutive crests at the same instant t:

λ' = x₁(t) − x₂(t) = c t − [v_s T₀ + c t − c T₀] = (c − v_s) T₀ = (c − v_s) / f₀.

The source chases its own crests, compressing the wavelength ahead of it (and stretching the wavelength behind it to (c + v_s)/f₀). Now let the observer move at speed v_o along the line of sight (taking v_o > 0 when moving toward the source, in the −x direction). Suppose crest 1 reaches the observer at time t₁, and crest 2 arrives one observed period T_obs later, at time t₂ = t₁ + T_obs. During the interval T_obs, crest 2 travels distance c T_obs in the +x direction while the observer advances distance v_o T_obs in the −x direction to meet it. Together they close the inter-crest spacing λ':

c T_obs + v_o T_obs = λ'  ⇒  T_obs = λ' / (c + v_o).

Inverting T_obs to obtain the observed frequency f_obs = 1 / T_obs and substituting λ' = (c − v_s) / f₀ yields the acoustic Doppler shift:

f_obs = f₀ (c + v_o) / (c − v_s).  {#eq:doppler}

Reversing either velocity flips its sign in {{num:eq:doppler}}: a source receding at speed |v_s| replaces −v_s by +|v_s|, and a receding observer replaces +v_o by −|v_o|. Unlike light in vacuum (treated in {{ref:ch:24}}), sound possesses a preferred rest frame—the rest frame of the fluid—so source motion and observer motion are physically distinct. Expand {{num:eq:doppler}} in powers of v/c for small speeds:
- Moving observer (v_s = 0, v_o = v): f_obs / f₀ = 1 + v/c (exact).
- Moving source (v_o = 0, v_s = v): f_obs / f₀ = (1 − v/c)⁻¹ = 1 + v/c + (v/c)² + (v/c)³ + ….

The two formulas agree to first order in v/c, then diverge at second order because the source physically compresses the medium's wavelength while the observer alters the rate of crest interception.

When the source speed reaches and exceeds the sound speed (Mach number M = v_s / c > 1), the denominator c − v_s in {{num:eq:doppler}} vanishes and changes sign: the source outruns every wavefront it emits. Track the spherical wavefronts emitted at all earlier times t' < t from source positions x_s(t') = v_s t'. At time t, the sphere emitted at time t' is centred at P = (v_s t', 0, 0) and has radius R(t') = c (t − t'), while the source itself sits at S = (v_s t, 0, 0). The distance from the sphere's centre P to the source's current location S is

|P S| = v_s (t − t').

Since v_s > c, the point S lies outside every previously emitted sphere. Draw a ray from S tangent to the sphere emitted at t', meeting the sphere at a point of tangency Q. Because the radius P Q is perpendicular to the tangent ray S Q, triangle P Q S is a right triangle with hypotenuse |P S| = v_s (t − t') and opposite leg |P Q| = c (t − t'). The half-angle μ between the tangent ray and the flight path satisfies

sin μ = |P Q| / |P S| = c (t − t') / [v_s (t − t')] = c / v_s = 1 / M.  {#eq:mach}

The time factor (t − t') cancels identically: every sphere emitted along the supersonic trajectory touches the same right circular cone of half-angle μ = arcsin(1 / M), known as the *Mach cone*. Wavefronts pile up constructively along this conical envelope, steepening through nonlinear terms omitted from {{num:eq:ac-p}}–{{num:eq:ac-u}} into the sharp pressure jump heard on the ground as a sonic boom.

## Elastic waves in isotropic solids {#sec:elastic-waves}

An inviscid fluid resists changes in volume through its bulk modulus K_s, yet yields freely to any static shear deformation; accordingly, linearized acoustics in a fluid supports longitudinal pressure waves alone. A solid resists both volume change and shear distortion, and that second restoring force splits mechanical disturbances into two distinct wave families travelling at different speeds.

Describe the deformation of a homogeneous, isotropic solid of equilibrium density ρ by the displacement vector field u(x, t) giving the shift of the material point initially at x. Rigid translations (uniform u) and rigid infinitesimal rotations produce no elastic restoring force; internal stresses depend solely on relative deformations, captured by the symmetric infinitesimal *strain tensor*

ε_{ij} = ½ (∂u_i/∂x_j + ∂u_j/∂x_i),   i, j ∈ {1, 2, 3}.

The diagonal sum (trace) ε_{kk} = ∂u₁/∂x₁ + ∂u₂/∂x₂ + ∂u₃/∂x₃ = ∇ · u measures the fractional change in local volume ΔV / V (dilation), while off-diagonal components ε_{ij} (i ≠ j) measure half the change in angle between initially perpendicular material lines (shear).

For a linear, isotropic solid, symmetry restricts the relation between the symmetric Cauchy stress tensor σ_{ij} and the strain tensor ε_{ij} to two independent elastic constants—the *Lamé parameters* λ and μ (where μ is the shear modulus, also written G):

σ_{ij} = λ (∇ · u) δ_{ij} + 2 μ ε_{ij},  {#eq:hooke-iso}

where δ_{ij} is the Kronecker delta (1 for i = j, 0 for i ≠ j). Taking the trace σ_{kk} = (3 λ + 2 μ) (∇ · u) shows that hydrostatic pressure p = −⅓ σ_{kk} = −(λ + ⅔ μ) (∇ · u), identifying the bulk modulus K = λ + ⅔ μ. In terms of the engineering constants Young's modulus E and Poisson's ratio ν, the Lamé parameters are

μ = E / [2 (1 + ν)],   λ = E ν / [(1 + ν)(1 − 2 ν)].

Newton's second law for a small volume element of the solid gives Cauchy's equation of motion (in summation convention over the repeated index j = 1, 2, 3):

ρ ∂²u_i/∂t² = ∂σ_{ij}/∂x_j.

Substitute {{num:eq:hooke-iso}} into the right-hand side and differentiate term by term:

∂σ_{ij}/∂x_j = ∂/∂x_j [λ (∇ · u) δ_{ij} + μ (∂u_i/∂x_j + ∂u_j/∂x_i)].

Evaluate each of the three resulting pieces carefully.
1. Because δ_{ij} selects j = i, ∂[λ (∇ · u) δ_{ij}]/∂x_j = λ ∂(∇ · u)/∂x_i.
2. In the second piece, ∂(∂u_i/∂x_j)/∂x_j = ∂²u_i/∂x₁² + ∂²u_i/∂x₂² + ∂²u_i/∂x₃² = ∇²u_i.
3. In the third piece, swapping the order of partial derivatives gives ∂(∂u_j/∂x_i)/∂x_j = ∂(∂u_j/∂x_j)/∂x_i = ∂(∇ · u)/∂x_i.

Collecting the two gradient-of-divergence terms gives the Navier–Cauchy equation of linear elastodynamics:

ρ ∂²u/∂t² = (λ + μ) ∇(∇ · u) + μ ∇²u.  {#eq:navier-cauchy}

Use the standard vector calculus identity ∇²u = ∇(∇ · u) − ∇ × (∇ × u) to separate the compressional and rotational pieces cleanly:

ρ ∂²u/∂t² = (λ + 2 μ) ∇(∇ · u) − μ ∇ × (∇ × u).  {#eq:navier-split}

Two vector operations decouple {{num:eq:navier-split}} completely into two independent scalar and vector wave equations.

::: proof Longitudinal (P) and transverse (S) elastic wave speeds
First, take the divergence of {{num:eq:navier-split}}. Because the divergence of any curl vanishes identically (∇ · [∇ × (∇ × u)] = 0) and ∇ · ∇(∇ · u) = ∇²(∇ · u), the volume dilation θ = ∇ · u satisfies

ρ ∂²(∇ · u)/∂t² = (λ + 2 μ) ∇²(∇ · u),

which is a wave equation with longitudinal (compressional, or primary P-wave) speed

c_L = √((λ + 2 μ) / ρ) = √((K + (4/3) μ) / ρ).  {#eq:cl-solid}

Second, take the curl of {{num:eq:navier-split}}. Because the curl of any gradient vanishes identically (∇ × [∇(∇ · u)] = 0), and because ∇ × (∇ × ω_rot) = ∇(∇ · ω_rot) − ∇²ω_rot = −∇²ω_rot for the rotation field ω_rot = ∇ × u (whose own divergence vanishes), the minus signs cancel to give

ρ ∂²(∇ × u)/∂t² = μ ∇²(∇ × u),

a wave equation with transverse (shear, or secondary S-wave) speed

c_T = √(μ / ρ).  {#eq:ct-solid}

Equivalently, applying Helmholtz's decomposition u = ∇φ + ∇ × A (with ∇ · A = 0) separates any disturbance into an irrotational compressional wave φ propagating at c_L (particle displacement parallel to the wave vector k) and a divergence-free shear wave A propagating at c_T (particle displacement perpendicular to k, with two independent polarizations).
:::

Compare {{num:eq:cl-solid}} with {{num:eq:ct-solid}}. Because thermodynamic stability requires both bulk modulus K > 0 and shear modulus μ > 0, the speed ratio satisfies

c_L / c_T = √((λ + 2 μ) / μ) = √(K / μ + 4/3) = √(2 (1 − ν) / (1 − 2 ν)) > √(4/3) ≈ 1.155.

For ordinary metals and rocks with positive Poisson's ratio ν ≈ 0.25–0.33, c_L / c_T exceeds √2 ≈ 1.414 and typically sits near 1.7–1.9. In a fluid where μ → 0, the shear speed c_T vanishes and c_L reduces smoothly to the acoustic speed √(K / ρ). Notice also why a bulk solid's P-wave speed c_L = √((K + (4/3) μ)/ρ) exceeds the thin-rod extensional speed c_rod = √(E / ρ): in an extended solid, neighbouring material prevents sideways Poisson expansion during a planar compression, stiffening the effective longitudinal modulus from E to λ + 2 μ = E (1 − ν) / [(1 + ν)(1 − 2 ν)].

This speed separation underpins global seismology. An earthquake rupture launches both P-waves and S-waves simultaneously from the hypocentre. At a distant seismic station a distance d away, the P-wave arrives first at t_P = d / c_L and the S-wave arrives later at t_S = d / c_T. The lag Δt = t_S − t_P = d (1/c_T − 1/c_L) yields the distance directly:

d = Δt / (1/c_T − 1/c_L).

Furthermore, because S-waves cannot propagate through a liquid (μ = 0), the global shadow zone for S-waves beyond 103° angular distance from an earthquake gave Richard Dixon Oldham (1906) and Harold Jeffreys (1926) decisive proof that Earth's outer core is molten.

::: example ch30-ex1 Acoustic transmission from air into water and a 1 m organ pipe
Dry air at 0 °C has ρ₁ = 1.2929 kg/m³ and c₁ = 331.24 m/s, giving specific acoustic impedance Z₁ = 1.2929 × 331.24 = 428.3 rayl. Fresh water has ρ₂ = 1000 kg/m³ and c₂ = 1482 m/s, giving Z₂ = 1.482 × 10⁶ rayl—a ratio Z₂ / Z₁ = 3460. Substituting into {{num:eq:ac-rt}} yields

R_p = (1.482 × 10⁶ − 428.3) / (1.482 × 10⁶ + 428.3) = +0.99942,

T_p = 2 × 1.482 × 10⁶ / (1.482 × 10⁶ + 428.3) = 1.99942,

T_I = 4 × 428.3 × 1.482 × 10⁶ / (1.482 × 10⁶ + 428.3)² = 1.155 × 10⁻³.

Over 99.88 per cent of incident acoustic power reflects from the air–water interface, explaining why underwater swimmers hear almost nothing spoken in the air above them.

Inside a 1.00 m closed-closed pipe filled with 0 °C air, the fundamental frequency is f₁ = c₁ / (2 L) = 331.24 / 2 = 165.62 Hz; opening one end drops the fundamental by an octave to f₁ = c₁ / (4 L) = 82.81 Hz. For the closed-closed fundamental standing wave p'(x, t) = P₀ cos(π x / L) cos(ω₁ t) of amplitude P₀ = 10 Pa across cross-sectional area A, the total mechanical energy equals the peak potential energy at t = 0 (when u = 0 everywhere):

E = A ∫_0^L [P₀² cos²(π x / L) / (2 ρ₁ c₁²)] dx = P₀² A L / (4 ρ₁ c₁²).

Using ∫_0^L cos²(π x / L) dx = L / 2 and ρ₁ c₁² = 1.2929 × 331.24² = 1.4186 × 10⁵ Pa gives E / A = 100 × 1.00 / (4 × 1.4186 × 10⁵) = 1.762 × 10⁻⁴ J/m².
:::

::: example ch30-ex2 Elastic wave speeds in structural steel and seismic epicentre ranging
Structural steel has Young's modulus E = 200 GPa, Poisson's ratio ν = 0.30, and density ρ = 7850 kg/m³. First compute the Lamé parameters:

μ = E / [2 (1 + ν)] = 200 / (2 × 1.30) GPa = 76.92 GPa,

λ = E ν / [(1 + ν)(1 − 2 ν)] = (200 × 0.30) / (1.30 × 0.40) GPa = 115.38 GPa.

The longitudinal modulus is λ + 2 μ = 115.38 + 2 × 76.92 = 269.23 GPa. Substituting into {{num:eq:cl-solid}} and {{num:eq:ct-solid}} yields

c_L = √(269.23 × 10⁹ / 7850) m/s = 5856 m/s,   c_T = √(76.92 × 10⁹ / 7850) m/s = 3130 m/s.

Their ratio is c_L / c_T = 1.871, matching √(2 × 0.70 / 0.40) = √3.5 = 1.8708. By contrast, a thin steel rod free to bulge laterally propagates longitudinal pulses at c_rod = √(200 × 10⁹ / 7850) = 5048 m/s—14 per cent slower than bulk P-waves.

In granitic continental crust with c_L = 6.0 km/s and c_T = 3.5 km/s, if a seismograph records an S-wave arriving Δt = 12.0 s after the P-wave, the distance to the earthquake focus is

d = 12.0 / (1/3.5 − 1/6.0) km = 12.0 / (2.5 / 21.0) km = 100.8 km.

Triangulating distances from three stations fixes the epicentre on Earth's surface.
:::

::: figure seismic-ps-waves
{{svg:ch38.seismic_ps_separation}}
Midplane velocity profiles across a 2D granite slab (ρ = 2700 kg/m³, λ = 50 GPa, μ = 26 GPa) stepped by the first-order velocity–stress FDTD Navier–Cauchy solver, showing the faster longitudinal P-wave front (c_P = 6146 m/s) separating ahead of the transverse S-wave front (c_S = 3103 m/s).
:::

## From discrete atomic chains to continuum waves {#sec:discrete-continuum}

Every wave equation derived so far treats a fluid or solid as an infinitely divisible continuum, predicting a constant, frequency-independent speed c_s at arbitrarily short wavelengths. Real matter is built from discrete atoms spaced by a lattice constant a (a few ångströms in a crystal). When the wavelength λ approaches a, the continuum approximation breaks down in a clean, exactly solvable way that bridges Newtonian particle mechanics directly to partial differential equations.

Consider an infinite one-dimensional chain of identical masses m spaced at equilibrium by distance a, each linked to its two nearest neighbours by linear Hookean springs of stiffness κ. Writing u_n(t) for the longitudinal displacement of the n-th atom from its equilibrium position x_n = n a, Newton's second law gives the coupled discrete system

m d²u_n/dt² = κ (u_{n+1} − 2 u_n + u_{n−1}).  {#eq:lattice-eom}

::: proof Exact lattice dispersion relation and continuum-limit error bound
Seek a travelling-wave normal mode u_n(t) = A exp[i (k n a − ω t)]. Differentiating twice in time brings down −ω², while the discrete second difference brings down

e^{i k a} − 2 + e^{−i k a} = 2 cos(k a) − 2 = −4 sin²(k a / 2).

Substituting into {{num:eq:lattice-eom}} and cancelling A exp[i(k n a − ω t)] gives ω² = (4 κ / m) sin²(k a / 2), hence the exact monatomic dispersion relation

ω(k) = 2 √(κ / m) |sin(k a / 2)|.  {#eq:lattice-dispersion}

Because adding 2π / a to k shifts exp(i k n a) by exp(i 2π n) = 1 identically for every integer n, all physically distinct vibrational modes lie inside the *first Brillouin zone* k ∈ (−π/a, π/a]. At the zone edge k = π/a, neighbouring atoms oscillate strictly out of phase (u_{n+1} = −u_n) at the maximum cutoff frequency ω_max = 2 √(κ / m), and the group velocity

v_g(k) = dω/dk = a √(κ / m) cos(k a / 2) = c_s cos(k a / 2)

vanishes identically: shortest-wavelength lattice vibrations form standing waves that transport zero energy.

In the long-wavelength continuum limit k a ≪ 1 (λ ≫ a), expand sin(k a / 2) = (k a / 2) − (k a / 2)³/6 + O((k a)⁵). Defining linear mass density ρ_L = m / a, elastic modulus E_1D = κ a, and continuum sound speed c_s = √(E_1D / ρ_L) = a √(κ / m) gives

ω(k) = c_s k [1 − (k a)² / 24 + O((k a)⁴)].  {#eq:continuum-error}

Equivalently, Taylor-expanding u(x ± a, t) in {{num:eq:lattice-eom}} recovers the continuum wave PDE ∂²u/∂t² = c_s² ∂²u/∂x² + (c_s² a² / 12) ∂⁴u/∂x⁴ + …, proving that the continuum wave equation is strictly a long-wavelength asymptotic limit whose fractional frequency error is bounded by (k a)² / 24 = (π² / 6)(a / λ)². For an audible 1 kHz sound wave in copper (λ ≈ 4 m, a ≈ 0.36 nm), (a/λ)² ≈ 10⁻²⁰ and the continuum PDE is exact to twenty digits; for a 5 THz thermal phonon (λ ≈ 1 nm), lattice curvature slows the wave markedly—a dispersion that returns in Chapter 40 when phonons govern the heat capacity of crystals.
:::

::: figure discrete-continuum
{{svg:ch38.discrete_continuum_dispersion}}
Exact monatomic lattice dispersion ω(k) = 2 ω₀ sin(k a / 2) (blue) and group velocity v_g / c_s = cos(k a / 2) (red dashed) compared against the non-dispersive continuum wave PDE ω = c_s k (grey dashed) across the first Brillouin zone k a ∈ [0, π]. Near k a → 0 both curves coincide to O((k a)²/24); toward the zone edge k a = π, lattice discreteness bends ω(k) flat and brings energy transport v_g to zero.
:::

::: figure dispersion-applet
{{applet:ch31.dispersion}}
Interactive discrete-to-continuum dispersion explorer. Drag the dimensionless wavenumber k a / π across the first Brillouin zone [0, 1] and watch the monatomic lattice wave (blue atoms) fall behind the non-dispersive continuum wave (pink curve) as phase speed v_p and group velocity v_g = c_s cos(k a / 2) bend downward, stopping completely into a standing alternating mode at the zone boundary k a = π.
:::

## Coupled vibro-acoustics and curved acoustic reflectors {#sec:vibro-acoustics}

When a vibrating elastic solid meets a compressible acoustic medium (density ρ_a, sound speed c_a) along an interface Γ with unit normal 𝐧, two boundary conditions couple both continua in both directions:
1. Kinematic continuity: the normal particle velocity of the fluid matches the solid surface, 𝐯_a · 𝐧 = ∂𝐮/∂t · 𝐧.
2. Dynamic equilibrium: the normal traction exerted by the fluid pressure balances the solid's normal stress, σ_{ij} n_j = −p n_i (with zero tangential shear stress in an inviscid fluid).

Neglecting the fluid's back-reaction pressure on the solid defines the one-way radiation limit, whose relative model error scales with the fluid-loading ratio ρ_a c_a / (ρ_s c_s). For steel in air this ratio is roughly 10⁻⁵, so a one-way calculation suffices for a tuning fork; for a thin hull plate in water it approaches order unity, and only the full two-way coupled system preserves total mechanical energy across the interface.

In room acoustics and sonar engineering, rigid curved surfaces—parabolic reflectors, elliptical whispering galleries, and angled concert-hall baffles—enforce the hard-wall normal boundary condition 𝐯_a · 𝐧 = 0 along curved geometries. A parabolic dish of focal length f reflects incident wavefronts parallel to its axis so that every ray travels the identical path length to the focus, piling up acoustic energy into a high-amplitude focal *caustic* while off-axis positions receive only weak diffracted tails ({{ref:fig:parabolic-caustic}}). Recording the time-resolved pressure p(𝐱_m, t) at virtual microphone coordinates directly yields the impulse response and calibrated audio waveform of the acoustic chamber.

::: figure parabolic-caustic
{{svg:ch38.parabolic_acoustic_caustic}}
Two-dimensional staggered-grid FDTD acoustic pressure histories recorded inside a 1.0 m × 1.0 m chamber containing a curved parabolic SDF dish (focal length f = 0.26 m, sound speed c = 343 m/s). After the initial outgoing pulse passes both probes, the reflected wavefront converges coherently onto the focal microphone at (0.44, 0.50) m (blue), producing a sharp focused pressure return absent from the off-axis microphone at (0.44, 0.74) m (red dashed).
:::

::: example ch30-ex3 Granite P- and S-wave speeds and single-station ranging
Take continental granite with ρ = 2700 kg/m³, λ = 5.0 × 10¹⁰ Pa, and μ = 2.6 × 10¹⁰ Pa. Then λ + 2 μ = 1.02 × 10¹¹ Pa, yielding c_P = √(1.02 × 10¹¹ / 2700) = 6146.4 m/s and c_S = √(2.6 × 10¹⁰ / 2700) = 3103.2 m/s, with Poisson's ratio ν = λ / (2(λ + μ)) = 0.329. Each 100 km of epicentral distance opens an S−P arrival lag of Δt = 10⁵ (1/c_S − 1/c_P) = 15.96 s, fixing the source radius from a single three-component seismogram.
:::

::: sim
`worlds/fields/ACOUSTIC_PIPE_MODES.scene` evolves the 1D acoustic wave equation from its field Lagrangian density on a periodic grid, verifying c_air = 331.24 m/s against Wong's 1986 standard-air measurement `SOUND` (331.29 ± 0.07 m/s, within 0.02%). The general staggered leapfrog FDTD solver `simulation/solvers/acoustics.py` (`AcousticWave1D`, `AcousticWave2D`, `AcousticTerm`) supports curved CSG/SDF/STL obstacles (`simulation/solvers/geometry.py`), weakly nonlinear acoustic steepening, virtual microphone probes, PCM WAV sonification (`simulation/observables/audio.py`), and ISO C99 emission (`simulation/language/codegen/pde_c_emitter.py`). Flagship programs include `worlds/flagships/PARABOLIC_ACOUSTIC_BEAMFORMER.scene` (160 × 160 curved parabolic dish, twin baffles, and 44.1 kHz focal microphone), `worlds/flagships/CONCERT_HALL_ACOUSTIC_BAFFLES.scene`, `worlds/flagships/DISCRETE_CONTINUUM_DISPERSION_LAB.scene` (40-mass discrete atomic chain coupled live against the continuum wave PDE), `worlds/flagships/SEISMIC_GRANITE_PS_WAVES.scene`, and `worlds/frontier/FRONTIER_VIBRO_ACOUSTIC_TWO_WAY.scene`.
:::

Diffusion, sound, and elastic waves complete the classical portrait of matter treated as a continuous field. Every equation in Part VIII treats density, temperature, pressure, and displacement as smooth functions of position and time, leaving microscopic discreteness invisible. Yet one classical continuum problem refused every refinement: the spectrum of light trapped inside a heated box. Multiplying the standing electromagnetic modes of this chapter by the equipartition theorem of Chapter 22 gave an infinite energy at every finite temperature—the contradiction that opens Part IX.

## Problems

::: problem ch30-p1 estimate
Show that Moldover et al.'s (1988) spherical-resonator measurement c₀ = 307.82491 ± 0.00023 m/s in dilute monatomic argon (γ = 5/3, atomic mass m = 6.6334894 × 10⁻²⁶ kg) at T = 273.16 K agrees with the kinetic-theory prediction √(5 k_B T / (3 m)) within 1σ.
:::

::: problem ch30-p2 derivation
Starting from the staggered-grid finite-difference discretization of {{num:eq:ac-p}}–{{num:eq:ac-u}} with spatial spacing Δx and time step Δt, derive the discrete dispersion relation sin(ω Δt / 2) = (c Δt / Δx) sin(k Δx / 2) and prove the Courant–Friedrichs–Lewy stability condition c Δt / Δx ≤ 1 (in d dimensions, c Δt / Δx ≤ 1/√d).
:::

::: problem ch30-p3 derivation
Include thermal conduction κ and shear viscosity μ in the linearized compressible Navier–Stokes equations to derive the Stokes–Kirchhoff attenuation coefficient α(ω) = (ω² / (2 ρ₀ c³)) [(4/3) μ + κ (γ − 1)/c_p] and estimate the crossover frequency where adiabatic propagation transitions to Newton's isothermal regime in air.
:::

::: problem ch30-p4 derivation
A thin elastic rod of density ρ, Young's modulus E, and cross-sectional area A extends along the x axis with free lateral surfaces (σ_{yy} = σ_{zz} = 0). Starting from the isotropic Hooke's law {{num:eq:hooke-iso}}, eliminate the transverse strains ε_{yy} = ε_{zz} = −ν ε_{xx} to prove σ_{xx} = E ∂u_x/∂x and derive the thin-rod longitudinal wave speed c_rod = √(E / ρ). Explain why c_rod < c_L whenever ν ≠ 0.
:::

::: problem ch30-p5 derivation
Starting from the exact monatomic chain dispersion relation {{num:eq:lattice-dispersion}}, ω(k) = 2 √(κ / m) |sin(k a / 2)|, compute both the phase velocity v_p(k) = ω / k and group velocity v_g(k) = dω / dk across the first Brillouin zone k ∈ (0, π / a]. Find the exact shortest wavelength λ / a at which the continuum wave equation's frequency error 1 − v_p / c_s stays below 1%, and compare against the asymptotic bound (π² / 6)(a / λ)².
::: shows
Setting sin(x)/x = 0.99 gives x = k a / 2 = 0.2454 rad, so λ / a = π / x = 12.8 lattice spacings. The leading bound (π²/6)(a/λ)² = 0.01 yields λ / a = π / √0.06 = 12.83—matching to 0.2%. At the zone edge k = π/a (λ = 2 a), v_p = (2/π) c_s = 0.637 c_s while v_g = 0 identically.
:::

::: problem ch30-p6 derivation
To couple an ultrasound transducer (impedance Z₁) cleanly into biological tissue (impedance Z₂), engineers bond a quarter-wave matching layer of thickness d = λ_m / 4 and acoustic impedance Z_m between them. By enforcing continuity of pressure and particle velocity across both interfaces (x = 0 and x = d) for a harmonic wave of wavenumber k_m = π / (2 d), prove that total reflection vanishes identically (R_I = 0, T_I = 1) when Z_m = √(Z₁ Z₂).
::: shows
Because exp(±i k_m d) = ±i, the transfer matrix across the quarter-wave layer exchanges pressure and Z_m u: p(0) = −i Z_m u(d) and u(0) = −(i / Z_m) p(d). With outgoing wave u(d) = p(d)/Z₂ in medium 2, the input impedance seen at x = 0 is Z_in = p(0)/u(0) = Z_m² / Z₂; setting Z_in = Z₁ yields Z_m = √(Z₁ Z₂) with zero reflection.
:::

## Notes and references

- I. Newton, *Philosophiae Naturalis Principia Mathematica* (1687), Book II, Props. 47–50.
- J. le Rond d'Alembert, "Recherches sur la courbe que forme une corde tenduë mise en vibration", *Histoire de l'Académie Royale des Sciences et Belles-Lettres de Berlin* 3, 214–219 (1747).
- P.-S. Laplace, "Sur la vitesse du son dans l'air et dans l'eau", *Annales de Chimie et de Physique* 3, 238–241 (1816).
- J. W. Strutt (Lord Rayleigh), *The Theory of Sound* (Macmillan, 1877–1878), Vols. 1–2.
- G. S. K. Wong, "Speed of sound in standard air", *J. Acoust. Soc. Am.* 79(5), 1359–1366 (1986).
- M. R. Moldover et al., "Measurement of the universal gas constant R using a spherical acoustic resonator", *J. Res. Natl. Bur. Stand.* 93(2), 85–144 (1988).
- L. D. Landau and E. M. Lifshitz, *Theory of Elasticity*, 3rd ed. (Pergamon, 1986), Ch. III.
