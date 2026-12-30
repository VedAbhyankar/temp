# Classical and quantum optical dispersion

Episodes 20, 21, and 22 chart the crucial bridge from classical optics to Heisenberg's matrices: Lorentz's damped oscillator theory of refraction, Ladenburg's 1921 substitution of Einstein's A coefficients for classical electron counts, and Kramers' 1924 negative dispersion terms describing the "virtual orchestra" inside every atom.

## Classical Lorentz dispersion {#sec:qm10-lorentz}

An electron of mass m and charge −e bound harmonically at natural frequency ω₀ with radiative damping γ driven by a plane electric field E(t) = E₀ exp(−iωt) obeys

ẍ + γ ẋ + ω₀² x = −(e / m) E₀ exp(−iωt).

The steady-state dipole moment p = −e x defines the complex atomic polarizability α(ω) and macroscopic refractive index n(ω):
n²(ω) − 1 = (N e² / (ε₀ m)) Σ_k f_k / (ω_k² − ω² − i γ_k ω),  (10.1)
where f_k is the oscillator strength associated with each resonant frequency ω_k. Away from resonance, dn/dω > 0 (normal dispersion); inside the narrow absorption band |ω − ω_k| < γ_k, dn/dω < 0 (anomalous dispersion).

## Ladenburg and Kramers quantum dispersion {#sec:qm10-kramers}

In Bohr's atom, electrons do not orbit at the spectral absorption frequencies ω_{ik} = (E_k − E_i) / ħ. Rudolf Ladenburg replaced the classical electron density N_i f_{ik} with a quantum transition count proportional to Einstein's spontaneous emission coefficient A_{ki}.

::: proof Kramers' dispersion formula with positive and negative virtual oscillators
In 1924 Hendrik Kramers recognized that an atom in an excited state i can emit stimulated radiation to lower states j (E_j < E_i) as well as absorb upward to higher states k (E_k > E_i). Including both virtual upward ("positive") and downward ("negative") transitions gives:
α_i(ω) = (e² / m) [ Σ_{k > i} f_{ik}^a / (ω_{ik}² − ω²) − Σ_{j < i} f_{ij}^e / (ω_{ij}² − ω²) ],  (10.2)
where f_{ik}^a = (g_k / g_i) (m c³ / (2 e² ω_{ik}²)) · 4π ε₀ A_{ki} (SI normalized). The minus sign on downward transitions predicted negative dispersion for excited atoms—verified experimentally by Ladenburg and Kopfermann in glowing neon discharges—and forced physics to describe atoms as ensembles of transition amplitudes (no mechanical orbits).
:::

::: figure qm10-disp
{{svg:qm10.anomalous_dispersion}}
Real refractive shift Re χ(ω) and imaginary absorption Im χ(ω) across a Lorentz/Ladenburg resonance ω₀.
:::

::: sim
Run `worlds/qm_series/QM_20_CLASSICAL_DISPERSION_DRUDE.scene`, `QM_21_LADENBURG_QUANTUM_DISPERSION.scene`, and `QM_22_VIRTUAL_ORCHESTRA_OSCILLATORS.scene`:
`python3 tools/world.py exec worlds/qm_series/QM_22_VIRTUAL_ORCHESTRA_OSCILLATORS.scene --out artifacts/qm10 --no-video`
:::


Ladenburg and Kramers replaced classical bound electrons with a virtual orchestra tied to atomic transitions. Chapter 11 examines the conservation crisis that tested that picture before matrix mechanics broke through.

## Problems

1. *(★, derivation)* Show that for ω ≫ ω_k in (10.1), the refractive index reduces to the plasma relation n²(ω) ≈ 1 − ω_p² / ω² with ω_p² = N e² / (ε₀ m).
2. *(★★, estimate)* Using the Thomas–Reiche–Kuhn sum rule Σ_k f_{ik}^a − Σ_j f_{ij}^e = 1, show why high-frequency scattering always recovers the free-electron Thomson limit.
3. *(★★★, computational)* Compare field energy attenuation between `QM_20_CLASSICAL_DISPERSION_DRUDE.scene` and `QM_21_LADENBURG_QUANTUM_DISPERSION.scene`.
