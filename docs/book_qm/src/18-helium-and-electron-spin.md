# Helium's breakdown, gyromagnetic anomaly, and electron spin

Episodes 35, 36, 37, and 38 close the narrative arc of the old quantum theory: how the two-electron helium atom shattered Bohr–Sommerfeld mechanics, how Landé uncovered half-integer quantum numbers, how Einstein's sole laboratory experiment with de Haas revealed the macroscopic g = 2 anomaly, and how Heisenberg's core model paved the way for Uhlenbeck and Goudsmit's intrinsic electron spin-1/2.

## Why helium broke the old quantum theory {#sec:qm18-he}

Bohr's 1913 coplanar helium ring placed two electrons directly opposite each other around a +2e nucleus. Computing its ionization potential predicted 28.8 eV—disagreeing violently with the measured 24.6 eV by over 4 eV! Subsequent attempts by Bohr, Kramers, and Born–Heisenberg (including crossed non-coplanar orbits) yielded ~20.9 eV, even further from experiment.

Why? Because helium is a non-integrable quantum three-body system whose true ground state involves correlated 1s² wavefunctions obeying Pauli exclusion and exchange antisymmetry. In our engine, the pure-Python radial Hartree–Fock solver (`worlds/frontier/FRONTIER_HELIUM_HARTREE_FOCK.scene`) solves the coupled self-consistent integrodifferential equations directly, recovering E_HF ≈ −2.86 Hartree (−77.8 eV) within 1.5% of the exact −79.0 eV experimental total energy!

## Landé's half-integer numbers and Einstein–de Haas (g = 2) {#sec:qm18-edh}

In 1921 Alfred Landé noticed that anomalous Zeeman multiplet counts demanded half-integer magnetic quantum numbers m_j = ±½, ±3/2, …—something strictly forbidden for orbital angular momentum!

Meanwhile, in 1915 Albert Einstein and Wander Johannes de Haas measured the mechanical torque τ exerted on a suspended iron cylinder when its magnetization 𝐌 was reversed. Classical Ampèrian orbital currents predict the gyromagnetic ratio

M / L = −e / (2 m_e)   (g = 1).

Precision follow-ups by Barnett, Stewart, and Beck proved definitively that iron yields
M / L = −e / m_e   (g = 2)!  (18.1)
::: proof Why a classical spinning sphere violates special relativity for electron spin
Treat the electron as a uniform solid sphere of radius r_e = e² / (4π ε₀ m_e c²) ≈ 2.82 × 10⁻¹⁵ m (classical electron radius) carrying spin angular momentum S = ½ ħ = (2/5) m_e r_e² ω. Solving for the equatorial rim speed v_eq = ω r_e yields:
v_eq = (5 ħ) / (4 m_e r_e) = (5 / (4 α)) c ≈ 171 c!  (18.2)
Because the rim speed exceeds the speed of light by a factor of 171, electron spin cannot be visualized as physical rotation of a charged ball. It is an irreducible, purely relativistic, internal quantum degree of freedom belonging to the SU(2) double cover of SO(3), with intrinsic Landé factor g_s = 2 (refined to 2.00231930436 by QED Schwinger and higher-loop corrections).
:::

## Synthesis: from Planck's trick to relativistic spin {#sec:qm18-synth}

Across thirty-eight lectures and eighteen chapters, every apparent paradox—ultraviolet catastrophe, photoelectric threshold, Pickering lines, Stern–Gerlach doublets, anomalous Zeeman fractions, helium's missing 4 eV, Einstein–de Haas's factor of 2—resolved into one coherent mathematical structure: non-commuting operators on infinite-dimensional Hilbert space carrying intrinsic spin-1/2, evolved unitarily by Schrödinger/Dirac equations and dissipatively by GKSL Lindblad generators.

::: figure qm18-spin
{{svg:qm18.spin_decoherence}}
Electron spin-1/2 GKSL Lindblad evolution displaying coherent Larmor precession, T₁ longitudinal relaxation, and T₂ purity decay.
:::

::: sim
Run `worlds/qm_series/QM_35_HELIUM_THREE_BODY.scene`, `QM_36_LANDE_HALF_INTEGER_SPIN.scene`, `QM_37_EINSTEIN_DE_HAAS_GYRO.scene`, and `QM_38_ELECTRON_SPIN_DECOHERENCE.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_38_ELECTRON_SPIN_DECOHERENCE.scene --out artifacts/qm18 --no-video`
:::


From Planck’s entropy trick to electron spin, every crisis forced theory closer to the experimental record. Together these eighteen chapters trace the exact chain of anomalies and calculations that turned old quantum rules into modern quantum mechanics.

## Problems

1. *(★, derivation)* Verify (18.2) numerically using α ≈ 1 / 137.036.
2. *(★★, estimate)* Using the Landé formula (16.2), explain why pure spin (l = 0, j = s) gives g_J = 2 while pure orbit (s = 0, j = l) gives g_J = 1.
3. *(★★★, computational)* Run both `QM_38_ELECTRON_SPIN_DECOHERENCE.scene` and `worlds/frontier/FRONTIER_HELIUM_HARTREE_FOCK.scene`, recording the asymptotic purity and Hartree–Fock ground-state energy.
