# de Broglie's phase harmony and pilot-wave mechanics

Episodes 15, 16, and 17 derive Louis de Broglie's 1923–1924 thesis: extending Einstein's E = hν relation from massless photons to massive particles forces an internal Lorentz-covariant clock to accompany a superluminal phase wave, instantly explaining Bohr's angular momentum quantization and uniting Fermat's optical principle with Maupertuis's principle of least action.

## The theorem of phase harmony {#sec:qm08-harmony}

Assign a massive particle at rest an internal periodic oscillation of frequency ν₀ given by hν₀ = m₀ c². Viewed from a laboratory frame moving at speed −v (Lorentz factor γ = 1 / √(1 − β²), β = v / c), two effects occur simultaneously:
- The internal clock dilates to the lower frequency ν₁ = ν₀ / γ = (m₀ c² / h) √(1 − β²).
- The total relativistic energy increases to E = γ m₀ c², implying a higher quantum frequency ν = E / h = γ ν₀.

::: proof Proof of de Broglie's phase harmony, wavelength, and group velocity
Define a traveling phase wave ψ(x, t) = exp(i (k x − ω t)) with frequency ω = 2πν = γ ω₀ and phase velocity v_p = ω / k. For the traveling wave's phase evaluated at the moving particle x = v t to remain permanently locked in step with the dilated internal clock exp(−i ω₁ t):
k (v t) − ω t = −ω₁ t   ⇒   k v = ω − ω / γ² = ω (1 − 1 / γ²) = ω β².
Solving for the phase velocity gives
v_p = ω / k = v / β² = c² / v > c.  (8.1)
Solving for the wavenumber k gives de Broglie's universal matter-wave relation:
p = γ m₀ v = (E / c²) v = (hν / c²) v = hν / v_p = h / λ   ⇒   λ = h / p.  (8.2)
Finally, compute the wavepacket group velocity using the relativistic dispersion relation ω² = c² k² + ω₀²:
2 ω dω = 2 c² k dk   ⇒   v_g = dω / dk = c² k / ω = c² / v_p = v!
The packet carries energy and probability at the exact particle velocity v while its phase ripples travel faster than light without transmitting signals.
:::

## Bohr orbits and Maupertuis–Fermat unification {#sec:qm08-bohr-ring}

For an electron wave traveling around a closed circular Bohr orbit of circumference 2πr, constructive self-interference requires an integer number of de Broglie wavelengths:

2πr = n λ = n h / p   ⇒   L = r p = n ħ.

Moreover, stationary phase of a matter wave requires δ ∫ k · d𝐫 = 0 (Fermat's principle of least optical time). Substituting k = p / ħ yields δ ∫ p · d𝐫 = 0—identically Maupertuis's principle of least mechanical action!

::: figure qm08-packet
{{svg:qm08.debroglie_packet}}
Free 1D de Broglie wavepacket evolving and dispersing under our pure-Python TDSE solver.
:::

::: sim
Run `worlds/qm_series/QM_15_DE_BROGLIE_PHASE_WAVE.scene`, `QM_16_DE_BROGLIE_BOHR_RING.scene`, and `QM_17_MAUPERTUIS_FERMAT_BRIDGE.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_16_DE_BROGLIE_BOHR_RING.scene --out artifacts/qm08 --no-video`
:::


Phase harmony unified Fermat’s optical rays with Maupertuis’s mechanical paths and turned Bohr’s orbits into standing waves. Chapter 9 traces the radiation balance and relativistic wave equations that bridged de Broglie to modern quantum mechanics.

## Problems

1. *(★, derivation)* Verify v_p · v_g = c² for a massive relativistic particle directly from E² = p² c² + m₀² c⁴.
2. *(★★, estimate)* Compute the de Broglie wavelength of a 54 eV electron (Davisson–Germer 1927) and compare it to nickel crystal spacing (d ≈ 0.215 nm).
3. *(★★★, computational)* Run `QM_15_DE_BROGLIE_PHASE_WAVE.scene` with double `momentum` and verify twice the group displacement.
