# Faraday's last experiment and the Zeeman effect

Episodes 29, 30, 31, and 34 trace the magnetic splitting of spectral lines from Michael Faraday's unsuccessful 1862 flame-in-magnet search, through Pieter Zeeman's 1896 triumph, George Ellery Hale's 1908 discovery of kilogauss solar sunspot magnetism, and Thomas Preston's anomalous Zeeman patterns that defeated classical Lorentz theory.

## Classical Larmor precession and normal triplets {#sec:qm16-normal}

In 1862 Faraday lacked sufficient spectroscopic resolving power to detect the tiny frequency shift Δν = e B / (4π m_e) (only ~0.014 nm at B = 1 T for yellow sodium light). In 1896 Zeeman placed a sodium flame between strong electromagnet poles with a high-resolution Rowland grating and saw broadened—then cleanly split—lines.

Lorentz decomposed the vibrating electron into one linear oscillation parallel to 𝐁 (unshifted frequency ω₀) and two opposite circular motions in the plane perpendicular to 𝐁 shifted by ±ω_L, where the Larmor frequency is
ω_L = e B / (2 m_e).  (16.1)
Thus a classical Lorentz triplet yields shifts ΔE = m_l μ_B B with m_l = −1, 0, +1 (Landé factor g_J = 1) and predicts an exact charge-to-mass ratio e / m_e matching J. J. Thomson's cathode rays—while Hale (1908) used the identical splitting and circular polarization to prove sunspots harbor ~0.3 T magnetic fields!

## The anomalous Zeeman effect and Landé's g-factor {#sec:qm16-anom}

In 1897–1898 Thomas Preston observed that sodium D₁ splits into 4 lines and D₂ into 6 lines—not 3! Classical Lorentz theory could not explain any splitting outside ΔE = 0, ±ħω_L.

::: proof Quantum theory of the Landé g-factor
For an atom with orbital angular momentum 𝐋, intrinsic spin 𝐒 (g_s = 2), and total angular momentum 𝐉 = 𝐋 + 𝐒, the magnetic moment operator is
𝛍 = −(μ_B / ħ) (𝐋 + 2 𝐒) = −(μ_B / ħ) (𝐉 + 𝐒).
In a weak field 𝐁 = B 𝐳̂, rapid spin–orbit coupling causes 𝐋 and 𝐒 to precess rapidly about 𝐉. Only the projection of 𝐒 onto 𝐉 survives time averaging:
⟨𝐒⟩_J = ((𝐒 · 𝐉) / J²) 𝐉.
Using 𝐋 = 𝐉 − 𝐒, we have L² = J² + S² − 2 𝐒 · 𝐉, so 𝐒 · 𝐉 = ½ (J² + S² − L²). Replacing eigenvalues J² → j(j+1), S² → s(s+1), L² → l(l+1) gives the celebrated Landé g-factor:
g_J = 1 + (j(j + 1) + s(s + 1) − l(l + 1)) / (2 j(j + 1)).  (16.2)
For the sodium ²P₃/₂ level (j = 3/2, l = 1, s = 1/2), g_J = 4/3; for ²P₁/₂ (j = 1/2, l = 1, s = 1/2), g_J = 2/3; for ²S₁/₂ (j = 1/2, l = 0, s = 1/2), g_J = 2. These rational fractions reproduce every single line of Preston's 4-line D₁ and 6-line D₂ anomalous Zeeman patterns!
:::

::: figure qm16-zeeman
{{svg:qm16.zeeman_splitting}}
Energy level shifts comparing normal Zeeman triplets (g_J = 1) against the anomalous ²P₃/₂ doublet branch (g_J = 4/3).
:::

::: sim
Run `worlds/qm_series/QM_29_FARADAY_LAST_EXPERIMENT.scene`, `QM_30_SOLAR_ZEEMAN_MHD.scene`, `QM_31_ANOMALOUS_ZEEMAN.scene`, and `QM_34_ZEEMAN_QUANTUM_PRECESSION.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_31_ANOMALOUS_ZEEMAN.scene --out artifacts/qm16 --no-video`
:::


Magnetic splitting split spectral theory cleanly into normal triplets and baffling anomalous patterns. Chapter 17 turns from magnetic to electric fields and the Stark effect.

## Problems

1. *(★, derivation)* Evaluate (16.2) for all three levels ²S₁/₂, ²P₁/₂, and ²P₃/₂ and list every allowed π (Δm_j = 0) and σ (Δm_j = ±1) transition of the sodium D₁ line.
2. *(★★, estimate)* Estimate the magnetic field strength B of a sunspot showing a Zeeman wavelength splitting of Δλ = 0.025 nm at λ = 525.0 nm.
3. *(★★★, computational)* Compare the oscillation frequency of ⟨σ_z⟩ between `QM_29_FARADAY_LAST_EXPERIMENT.scene` and `QM_34_ZEEMAN_QUANTUM_PRECESSION.scene`.
