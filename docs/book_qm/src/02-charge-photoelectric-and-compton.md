# Quantized charge, the photoelectric threshold, and Compton recoil

Episodes 3, 4, and 5 complete the experimental proof that both electric charge and electromagnetic momentum come in discrete packets. We derive the terminal force balance of Millikan and Fletcher's oil drop, Einstein's photoelectric stopping potential verified by Millikan (1916), and Compton's exact relativistic wavelength shift Δλ(θ).

## Millikan–Fletcher oil-drop quantization {#sec:qm02-millikan}

A spherical oil droplet of radius a and density ρ_o suspended in air of density ρ_a and dynamic viscosity η reaches a downward terminal velocity v₁ under gravity alone when Stokes drag balances effective weight:
6π η a v₁ = (4π / 3) a³ (ρ_o − ρ_a) g.  (2.1)
Solving for the droplet radius gives a = √(9 η v₁ / (2 (ρ_o − ρ_a) g)). Turning on an upward uniform electric field E sufficient to lift a droplet carrying net charge q = n e at upward terminal speed v₂ yields

q E − (4π / 3) a³ (ρ_o − ρ_a) g = 6π η a v₂.

Adding the two equations eliminates buoyancy and weight directly:
q = (6π η a / E) (v₁ + v₂).  (2.2)
Millikan further applied the Cunningham slip correction η_eff = η / (1 + b / (p a)) for droplets whose size approaches the mean free path of air, obtaining the greatest common divisor e ≈ 1.602 × 10⁻¹⁹ C across hundreds of charge-capture jumps.

## Einstein's photoelectric equation and Millikan's test {#sec:qm02-photo}

Classical Maxwell theory predicts that the kinetic energy of an emitted photoelectron should scale with the incident light intensity I and exhibit no sharp frequency threshold. In 1905 Einstein proposed that monochromatic light of frequency ν transfers energy in discrete quanta hν. An electron bound by minimum work function Φ leaves the metal with maximum kinetic energy
K_max = hν − Φ = e V_s,  (2.3)
where V_s is the opposing stopping potential that extinguishes the photocurrent. Millikan's 1916 vacuum apparatus scraped fresh alkali-metal surfaces (sodium, lithium, potassium) to eliminate oxide films and measured V_s as a linear function of ν. The slope dV_s / dν = h / e returned Planck's constant h directly from an electrical measurement, matching blackbody radiation independently.

## Relativistic Compton scattering {#sec:qm02-compton}

When an X-ray photon of wavelength λ and four-momentum P_γ = (hν / c, (hν / c) 𝐧̂) collides elastically with a stationary free electron of rest mass m_e and four-momentum P_e = (m_e c, 𝟎), energy–momentum conservation requires P_γ + P_e = P_γ′ + P_e′.

::: proof Exact derivation of the Compton wavelength shift
Rearrange four-momentum conservation to isolate the recoiling electron:
P_e′ = P_e + P_γ − P_γ′.
Take the Minkowski inner product of both sides with themselves (signature +, −, −, −), using P_e² = P_e′² = m_e² c² and P_γ² = P_γ′² = 0:
m_e² c² = m_e² c² + 2 P_e · (P_γ − P_γ′) − 2 P_γ · P_γ′.
Cancel m_e² c² and evaluate the dot products in the laboratory rest frame of the initial electron:
- P_e · P_γ = m_e hν
- P_e · P_γ′ = m_e hν′
- P_γ · P_γ′ = (h² ν ν′ / c²) (1 − cos θ).

Substituting yields
m_e c² (ν − ν′) = h ν ν′ (1 − cos θ).
Divide both sides by m_e c ν ν′ and use λ = c / ν:
λ′ − λ = (h / (m_e c)) (1 − cos θ) = λ_C (1 − cos θ),  (2.4)
where λ_C = h / (m_e c) ≈ 2.42631 pm is the Compton wavelength of the electron.
:::

::: figure qm02-compton-fig
{{svg:qm02.compton_shift}}
Compton wavelength shift Δλ(θ) plotted against classical Thomson scattering (Δλ = 0).
:::

::: example Recoil wavelength shift for Mo Kα X-rays
At a scattering angle of θ = 90°, cos θ = 0 so Δλ = λ_C = 2.426 pm. For θ = 180° backscattering, Δλ = 2 λ_C = 4.853 pm, independent of the incident wavelength λ. For visible light (λ ≈ 550 nm), Δλ / λ ≈ 4 × 10⁻⁶ is unobservable; for 71 pm X-rays, Δλ / λ ≈ 3.4% stands cleanly resolved above instrument width.
:::

::: sim
Execute `worlds/qm_series/QM_03_MILLIKAN_OIL_DROP.scene`, `QM_02_EINSTEIN_PHOTOELECTRIC_PACKET.scene`, and `QM_05_COMPTON_RECOIL.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_05_COMPTON_RECOIL.scene --out artifacts/qm02 --no-video`
:::


Millikan fixed the unit of charge and the linear stopping potential; Compton measured the photon recoil directly. With energy and momentum quantized in light, Chapter 3 turns to the same discreteness inside the atom.

## Problems

1. *(★, derivation)* Show that the fractional photon energy loss in Compton scattering equals (λ_C / λ)(1 − cos θ) / (1 + (λ_C / λ)(1 − cos θ)).
2. *(★★, estimate)* Calculate the stopping potential V_s for sodium (Φ = 2.28 eV) illuminated by 400 nm ultraviolet light.
3. *(★★★, computational)* Run `QM_02_EINSTEIN_PHOTOELECTRIC_PACKET.scene` and `QM_04_MILLIKAN_STOPPING_POTENTIAL.scene`, comparing final wavepacket centroids for higher initial momentum.
