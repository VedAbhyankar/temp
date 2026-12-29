# Sound and elastic waves

Strike one end of a brass rod or clap inside a stone gallery and a disturbance crosses the medium far faster than any bulk wind carries the material itself. In Book II, Proposition 49 of the *Principia* (1687), Isaac Newton modelled sound in air as small longitudinal compressions of an isothermal elastic fluid obeying Boyle's law p / ρ = const, obtaining c_N = √(p₀/ρ₀) ≈ 279.9 m/s at 0 °C—almost 16 per cent below the 331.4 m/s measured by French academicians firing cannon across measured baselines. More than a century elapsed before Pierre-Simon Laplace (1816) identified the missing physics: at audible frequencies, compressions and rarefactions oscillate too rapidly for heat to diffuse between adjacent half-wavelengths, so the process is adiabatic (p ρ⁻γ = const) rather than isothermal, raising the wave speed by √γ = √(7/5) ≈ 1.1832 directly into agreement with experiment.

## Linearized acoustics and the wave equation {#sec:acoustic-wave}

Start from the compressible Euler equations of {{ref:ch:16}} in a quiescent homogeneous medium of equilibrium density ρ₀ and pressure p₀:

∂ρ/∂t + ∇ · (ρ u) = 0,  {#eq:ac-mass}

ρ (∂u/∂t + (u · ∇) u) = −∇p.  {#eq:ac-mom}

Introduce small perturbations ρ = ρ₀ + ρ', p = p₀ + p', and velocity u with |ρ'| ≪ ρ₀ and |u| ≪ c. Retaining first-order terms eliminates the quadratic convective acceleration (u · ∇) u and couples the fluctuations through the thermodynamic equation of state p' = c² ρ', where c² = (∂p/∂ρ)_s is the isentropic squared sound speed:

∂p'/∂t + ρ₀ c² ∇ · u = 0,  {#eq:ac-p}

ρ₀ ∂u/∂t + ∇p' = 0.  {#eq:ac-u}

::: proof Derivation of the three-dimensional acoustic wave equation and Laplace speed
Differentiate {{num:eq:ac-p}} with respect to time and subtract ρ₀ c² times the divergence of {{num:eq:ac-u}}:

∂²p'/∂t² − c² ∇²p' = 0.

For an ideal gas of molar mass M and heat-capacity ratio γ = c_p / c_v, an adiabatic reversible compression satisfies d(p ρ⁻γ) = 0, whence dp/dρ = γ p/ρ = γ R T / M. Consequently,

c = √(γ p₀ / ρ₀) = √(γ R T / M).

The isothermal bulk modulus K_T = p₀ is replaced by the isentropic bulk modulus K_s = γ p₀. For dry diatomic air (γ = 1.400, p₀ = 101 325 Pa, ρ₀ = 1.2929 kg/m³ at 273.15 K), c = √(1.400 × 101 325 / 1.2929) = 331.24 m/s, matching Wong's (1986) standard-air figure 331.29 ± 0.07 m/s within 0.02 per cent, whereas Newton's isothermal formula gives √(101 325 / 1.2929) = 279.95 m/s.
:::

The coupled first-order system {{num:eq:ac-p}}–{{num:eq:ac-u}} admits an exact local energy balance. Defining the acoustic energy density e_ac and acoustic intensity (energy flux) I by

e_ac = ½ ρ₀ |u|² + p'² / (2 ρ₀ c²),   I = p' u,  {#eq:ac-energy}

dotting {{num:eq:ac-u}} with u and adding (p' / (ρ₀ c²)) times {{num:eq:ac-p}} yields the continuity equation for acoustic energy:

∂e_ac/∂t + ∇ · I = 0.  {#eq:ac-balance}

## Specific acoustic impedance, reflection, and pipe modes {#sec:impedance}

For a plane travelling wave p'(x, t) = f(x − c t) moving in the +x direction, {{num:eq:ac-u}} integrates directly to u_x = p' / (ρ₀ c). The ratio Z = p'/u_x = ρ₀ c is the specific acoustic impedance of the medium (units kg m⁻² s⁻¹, or rayl). At a planar interface separating media of impedances Z₁ and Z₂, continuity of pressure and normal particle velocity forces partial reflection and transmission:

R_p = (Z₂ − Z₁) / (Z₂ + Z₁),   T_p = 2 Z₂ / (Z₂ + Z₁),   R_I = R_p²,   T_I = 4 Z₁ Z₂ / (Z₁ + Z₂)².  {#eq:ac-rt}

The energy coefficients satisfy R_I + T_I = 1 identically. Two limiting boundary conditions govern wind instruments and resonance tubes of length L:

- Rigid (closed) end (Z₂ → ∞): normal velocity vanishes (u = 0, ∂p'/∂n = 0), pressure reflects in phase (R_p = +1).
- Open pressure-release end (Z₂ → 0): acoustic pressure vanishes (p' = 0), pressure reflects with inverted phase (R_p = −1).

::: proof Eigenfrequencies of closed-closed, open-open, and closed-open acoustic pipes
Seek separable standing modes p'(x, t) = X(x) cos(ω t) solving X'' + k² X = 0 with k = ω/c.

1. Rigid walls at x = 0 and x = L require X'(0) = X'(L) = 0. Hence X_n(x) = cos(n π x / L) for n = 1, 2, 3, ..., with eigenfrequencies f_n = n c / (2 L).
2. Open ends at x = 0 and x = L require X(0) = X(L) = 0. Hence X_n(x) = sin(n π x / L) for n = 1, 2, 3, ..., yielding the same complete harmonic series f_n = n c / (2 L).
3. One rigid wall at x = 0 and one open end at x = L require X'(0) = 0 and X(L) = 0. Hence X_m(x) = cos((2m − 1) π x / (2 L)) for m = 1, 2, 3, ..., permitting only odd harmonics f_m = (2m − 1) c / (4 L).
:::

## Moving sources, Doppler shift, and Mach cones {#sec:doppler}

When a harmonic source of intrinsic frequency f₀ moves at speed v_s along the line of sight toward an observer moving at speed v_o (positive toward the source), successive wavefronts are compressed in the medium to wavelength λ' = (c − v_s)/f₀ and intercepted at relative speed c + v_o:

f_obs = f₀ (c + v_o) / (c − v_s).  {#eq:doppler}

When v_s exceeds c (Mach number M = v_s / c > 1), spherical wavefronts emitted along the trajectory coalesce along a conical shock envelope whose half-angle μ satisfies

sin μ = c / v_s = 1 / M.  {#eq:mach}

::: example ch30-ex1 Acoustic transmission from air into water and a 1 m organ pipe
Dry air at 0 °C has Z₁ = 1.2929 × 331.24 = 428.3 rayl; fresh water has ρ₂ ≈ 1000 kg/m³ and c₂ ≈ 1482 m/s, so Z₂ = 1.482 × 10⁶ rayl. Equation {{num:eq:ac-rt}} gives intensity transmission T_I = 4 Z₁ Z₂ / (Z₁ + Z₂)² = 1.155 × 10⁻³—over 99.88 per cent of incident acoustic power reflects from the water surface. Inside a 1.00 m closed-closed pipe filled with 0 °C air, the fundamental frequency is f₁ = 331.24 / 2 = 165.62 Hz and the acoustic energy of a standing pressure wave of amplitude P₀ = 10 Pa is E = P₀² A L / (4 ρ₀ c²) = 1.76 × 10⁻⁴ J per square metre of cross section.
:::

::: sim
`worlds/fields/ACOUSTIC_PIPE_MODES.scene` evolves the 1D acoustic wave equation from its field Lagrangian density on a periodic grid, verifying c_air = 331.24 m/s against Wong's 1986 standard-air measurement `SOUND` (331.29 ± 0.07 m/s, within 0.02%). The general staggered leapfrog FDTD solver `simulation/solvers/acoustics.py` (`AcousticWave1D`, `AcousticWave2D`, `AcousticTerm`) evolves arbitrary 1D/2D boundary conditions (rigid, open, Mur absorbing, supersonic moving sources) and connects directly to PCM WAV sonification (`simulation/observables/audio.py`) and film soundtrack muxing (`tools/world.py render --audio`).
:::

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

## Notes and references

- I. Newton, *Philosophiae Naturalis Principia Mathematica* (1687), Book II, Props. 47–50.
- P.-S. Laplace, "Sur la vitesse du son dans l'air et dans l'eau", *Annales de Chimie et de Physique* 3, 238–241 (1816).
- G. S. K. Wong, "Speed of sound in standard air", *J. Acoust. Soc. Am.* 79(5), 1359–1366 (1986).
- M. R. Moldover et al., "Measurement of the universal gas constant R using a spherical acoustic resonator", *J. Res. Natl. Bur. Stand.* 93(2), 85–144 (1988).
