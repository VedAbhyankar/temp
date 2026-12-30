# Space quantization and the Stern–Gerlach experiment

Episodes 11 and 12 present the 1922 Frankfurt experiment in which Otto Stern and Walther Gerlach sent a thermal beam of neutral silver atoms through an inhomogeneous magnetic field—and saw a single beam split cleanly into two sharp lips, accidentally revealing the electron's intrinsic spin-1/2 three years before Uhlenbeck and Goudsmit named it.

## Dipole force in an inhomogeneous magnetic field {#sec:qm06-force}

A neutral atom carrying magnetic dipole moment 𝛍 in a magnetic field 𝐁(𝐫) experiences potential energy U = −𝛍 · 𝐁 and net force
𝐅 = −∇U = ∇(𝛍 · 𝐁).  (6.1)
For a magnet engineered with sharp knife-edge and grooved pole pieces, ∂B_z / ∂z dominates all other spatial gradients, giving vertical deflection force F_z ≈ μ_z (∂B_z / ∂z). An atom of mass m leaving an oven at speed v_x travels length L₁ inside the magnet and drifts distance L₂ to a glass detector plate.

::: proof Exact deflection formula for the Stern–Gerlach plate
Inside the magnet of length L₁ (time of flight t₁ = L₁ / v_x), the atom acquires vertical displacement and vertical velocity:
z₁ = ½ (F_z / m) t₁²,   v_z = (F_z / m) t₁.
Across the field-free drift region L₂ (time of flight t₂ = L₂ / v_x), the atom adds z₂ = v_z t₂, yielding total screen deflection:
z_total = (μ_z (∂B_z / ∂z) / (m v_x²)) (½ L₁² + L₁ L₂).  (6.2)
Because an oven emits a Maxwell–Boltzmann speed distribution f(v_x) ∝ v_x³ exp(−m v_x² / (2 k_B T)), each discrete value of μ_z spreads into a curved velocity-dependent streak; for a continuous classical range μ_z ∈ [−μ, +μ], the plate should display a single smeared vertical band peaking at z = 0.
:::

## Two spots where classical physics predicts one {#sec:qm06-two}

Stern and Gerlach observed zero intensity at the center z = 0 and two crisp separated arcs corresponding to μ_z = ±μ_B = ±eħ / (2 m_e). In the Bohr–Sommerfeld model, an orbital angular momentum L = kħ predicted 2k + 1 projections (always odd: 3 for k = 1, 5 for k = 2). Silver's ground state has zero orbital angular momentum (l = 0, 5s¹ valence electron), so the splitting came purely from the single valence electron's intrinsic spin s = ½ with g-factor g_s ≈ 2:

μ_z = −g_s μ_B m_s = ∓ μ_B,   m_s = ±½.

The accidental cancellation of g_s = 2 against s = ½ produced exactly one Bohr magneton μ_B—matching Bohr's n = 1 prediction numerically and delaying the recognition of spin until 1925!

::: figure qm06-sg
{{svg:qm06.stern_gerlach_split}}
Stern-Gerlach detector screen profile contrasting the two sharp spin-1/2 peaks (m_s = ±1/2) against a continuous classical magnetic dipole smear.
:::

::: sim
Run `worlds/qm_series/QM_11_STERN_GERLACH_UP.scene` and `worlds/qm_series/QM_12_STERN_GERLACH_SPLIT.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_12_STERN_GERLACH_SPLIT.scene --out artifacts/qm06 --no-video`
:::


Two clean silver spots proved space quantization while exposing a puzzling even multiplicity. Before unraveling intrinsic spin, Chapter 7 returns to radiation itself to examine wave–particle duality.

## Problems

1. *(★, derivation)* Show why a uniform magnetic field (∂B_z / ∂z = 0) produces torque and Larmor precession without translating a neutral silver atom.
2. *(★★, estimate)* Estimate ∂B_z / ∂z required to split a 1000 K silver beam (m ≈ 108 u) by 0.2 mm over L₁ = 3.5 cm.
3. *(★★★, computational)* Run `QM_12_STERN_GERLACH_SPLIT.scene` and vary the gradient force to confirm linear scaling of final deflection with ∂B_z / ∂z.
