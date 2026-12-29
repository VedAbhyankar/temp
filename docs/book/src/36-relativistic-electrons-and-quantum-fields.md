# Relativistic electrons and quantum fields

Schrödinger's wave equation is manifestly non-relativistic: it is first order in time and second order in space. Promoting the relativistic dispersion relation E² = p² c² + m² c⁴ directly via E → i ħ ∂_t and p → −i ħ ∇ produces the Klein–Gordon equation,

(1/c²) ∂²φ/∂t² − ∇²φ + (m c / ħ)² φ = 0,  {#eq:kg}

which governs spin-0 mesons and guarantees a subluminal group velocity v_g = dω/dk = c² k / √(c² k² + μ² c²) < c for μ = m c / ħ. Yet {{num:eq:kg}} is second order in time, allowing negative probability densities for single-particle interpretations, and carries no spin. In 1928 Paul Dirac factored the relativistic energy operator into a first-order matrix differential equation—simultaneously deriving electron spin ½, g = 2, antimatter, and hydrogen's fine structure.

## The Dirac equation, Clifford algebra, and g = 2 {#sec:dirac}

Seek a first-order Hamiltonian linear in momentum: Ĥ_D = c α · p̂ + β m c², requiring Ĥ_D² = c² p̂² + m² c⁴ I. Expanding forces the four matrices α₁, α₂, α₃, β to satisfy the Clifford anticommutation relations

{α_j, α_k} = 2 δ_{jk} I,   {α_j, β} = 0,   β² = I.  {#eq:clifford}

In 1 + 1 dimensions, 2 × 2 Pauli matrices suffice (α_x = σ_x, β = σ_z); in 3 + 1 dimensions, tracelessness and unit square force minimal dimension 4 × 4, describing both spin states of the electron and its antiparticle (the positron, discovered by Anderson in 1932).

::: proof Derivation of the electron gyromagnetic ratio g = 2 from minimal coupling
Couple the 3 + 1 Dirac equation minimally to electromagnetic potentials (Φ, A) via p̂ → π̂ = p̂ − q A (q = −e) and write the four-spinor in block form ψ = (φ, χ)ᵀ for a stationary state of energy E = m c² + E' with |E'|, |q Φ| ≪ m c²:

(E' − q Φ) φ = c (σ · π̂) χ,   (2 m c² + E' − q Φ) χ = c (σ · π̂) φ.

Eliminating the small lower component χ ≈ (σ · π̂)/(2 m c) φ yields the Pauli equation for φ:

E' φ = [(σ · π̂)² / (2 m) + q Φ] φ.

Using σ_j σ_k = δ_{jk} + i ε_{jkl} σ_l and [π̂_j, π̂_k] = i ħ q ε_{jkl} B_l,

(σ · π̂)² = π̂² + ½ i ε_{jkl} σ_l [π̂_j, π̂_k] = π̂² − ħ q (σ · B).

Hence the magnetic interaction is −(q ħ / (2 m)) σ · B = −2 (q / (2 m)) Ŝ · B, establishing g = 2 exactly at tree level without a single fitted parameter.
:::

In a one-dimensional electrostatic step V₀ > E + m c², an incident positive-energy Dirac wavepacket matches onto propagating negative-energy states inside the barrier rather than decaying exponentially—Klein tunnelling, a precursor of electron–positron pair creation from strong electric fields.

## Vacuum fluctuations: Casimir energy and the Lamb shift {#sec:vacuum}

Quantizing a free electromagnetic or scalar field turns every normal mode k into a harmonic oscillator of zero-point energy ½ ħ ω_k. Between two perfectly conducting walls separated by distance L in one dimension, the discrete Dirichlet modes ω_n = n π c / L have a divergent bare sum E_bare = (ħ π c / (2 L)) ∑_{n=1}^∞ n. Subtracting the continuum vacuum energy via an ultraviolet exponential regulator exp(−ε n) isolates the finite, regulator-independent Casimir energy.

::: proof Abel-regulated one-dimensional Casimir vacuum energy
For ε > 0, differentiate the geometric series ∑_{n=1}^∞ e^{−ε n} = (e^ε − 1)⁻¹ with respect to −ε:

S(ε) = ∑_{n=1}^∞ n e^{−ε n} = e^ε / (e^ε − 1)² = 1/ε² − 1/12 + ε²/240 + O(ε⁴).

The 1/ε² divergence scales linearly with L (a bulk vacuum energy density independent of plate position). Subtracting the continuum integral ∫_0^∞ x e^{−ε x} dx = 1/ε² and taking ε → 0⁺ leaves the finite physical Casimir energy

E_Cas(L) = (ħ π c / (2 L)) · (−1/12) = −π ħ c / (24 L),

producing an attractive force F = −dE_Cas/dL = −π ħ c / (24 L²). In three dimensions between parallel conducting plates of area A, the same mode-difference method yields Casimir's (1948) formula E/A = −π² ħ c / (720 L³).
:::

Virtual electromagnetic fluctuations also split hydrogen's 2S_{1/2} and 2P_{1/2} levels—degenerate in the bare Dirac theory—by ~1057.8 MHz (Lamb and Retherford 1947; Bethe 1947; Bezginov et al. 2019 measured 1 057 829.8 ± 3.2 kHz and extracted the proton rms charge radius r_p = 0.833 ± 0.010 fm). Radiative vertex corrections shift the lepton magnetic anomaly a_ℓ = (g − 2)/2 from 0 to Schwinger's 1-loop value α/(2π) = 0.001 161 41; the Fermilab Muon g − 2 collaboration (Aguillard et al., 2023) measured a_μ = 0.001 165 920 55 ± 2.4 × 10⁻¹⁰ (0.20 ppm), separating Schwinger's leading order by 1.9 × 10⁴ σ and probing multi-loop QED, electroweak, and hadronic vacuum polarization.

## Renormalization-group running: QED screening, QCD asymptotic freedom, and the Higgs {#sec:rg}

Quantum vacuum polarization makes coupling constants run with momentum scale μ according to the Callan–Symanzik beta function μ dα/dμ = β(α).

- In QED, virtual e⁺e⁻ pairs screen bare electric charge at long distances: dα/d(ln μ) = (2 / (3 π)) α² > 0, driving α⁻¹ from 137.036 at low energy down toward 127.93 at μ = M_Z.
- In SU(N_c) quantum chromodynamics with n_f active quark flavours, gluon self-interactions anti-screen colour charge. To two loops in the MS-bar scheme,

μ dα_s/dμ = −(β₀ / (2 π)) α_s² − (β₁ / (8 π²)) α_s³,   β₀ = 11 − ⅔ n_f,   β₁ = 102 − (38/3) n_f.  {#eq:qcd-rg}

Since β₀ = 23/3 > 0 for n_f = 5, α_s(μ) shrinks logarithmically at high energies—asymptotic freedom (Gross, Wilczek, and Politzer 1973)—while growing strong at the ~200 MeV confinement scale probed non-perturbatively by Wilson's lattice gauge action S_W = β ∑_□ (1 − (1/N_c) Re Tr U_□). Starting from the FLAG 2024 lattice QCD world average α_s(M_Z) = 0.1183 ± 0.0007, integrating {{num:eq:qcd-rg}} up to μ = 1 TeV yields α_s(1 TeV) = 0.087 0041.

In the electroweak sector, spontaneous symmetry breaking by the Higgs doublet (vacuum expectation value v = 246.22 GeV) endows the W and Z bosons with mass while leaving a physical scalar of mass m_H = 125.20 ± 0.11 GeV (PDG 2024), fixing the tree-level quartic self-coupling λ_H = m_H² / (2 v²) = 0.129 28.

::: sim
Six verified `.scene` programs and three general pure-Python solvers back this chapter: `worlds/fields/RELATIVISTIC_KG_PACKET.scene`, `worlds/fields/CASIMIR_VACUUM_MODES.scene`, `worlds/fields/U1_PLAQUETTE.scene`, `worlds/equations/QED_ALPHA_RUNNING.scene`, `worlds/equations/LAMB_SHIFT_PROTON_RADIUS.scene`, `worlds/equations/QCD_ALPHA_S_RUNNING.scene`, and `worlds/equations/ELECTROWEAK_HIGGS_COUPLING.scene`, cross-checked against `simulation/solvers/dirac.py`, `simulation/solvers/qft_rg.py`, `simulation/solvers/gauge_ensemble.py` (`u1`, `su2`, `su3`, `GaugeHiggsEnsemble`), and datasets `CASIMIR`, `BETHE_1947`, `LAMB_SHIFT_2019`, `MUON_G2_2023`, `FLAG_QCD_2024`, and `HIGGS_LHC`.
:::

## Problems

::: problem ch36-p1 estimate
Verify from {{num:eq:qcd-rg}} at one loop that α_s(μ) = α_s(μ₀) / [1 + (β₀/(2π)) α_s(μ₀) ln(μ/μ₀)] and find the Landau pole scale Λ_QCD where the perturbative 1-loop coupling diverges for n_f = 5 and α_s(M_Z) = 0.1183.
:::

::: problem ch36-p2 derivation
Solve the 1 + 1D Dirac step-potential matching problem for an electron of energy E > m c² hitting a potential barrier V₀ > E + m c² and show that the transmitted current is non-zero with transmission coefficient T = 4 r / (1 + r)² where r = √([(V₀ − E + m c²)(E + m c²)] / [(V₀ − E − m c²)(E − m c²)]).
:::

::: problem ch36-p3 derivation
Compute the exact strong-coupling (small β) expectation value of the mean plaquette ⟨(1/3) Re Tr U_□⟩ in 2D SU(3) Wilson lattice gauge theory to O(β²) by integrating over the Haar measure of SU(3), obtaining β/18 + β²/216.
:::

## Notes and references

- P. A. M. Dirac, "The Quantum Theory of the Electron", *Proc. R. Soc. A* 117, 610–624 (1928).
- H. B. G. Casimir, *Proc. K. Ned. Akad. Wet.* 51, 793 (1948); S. K. Lamoreaux, *Phys. Rev. Lett.* 78, 5 (1997).
- N. Bezginov et al., *Science* 365, 1007–1012 (2019); D. P. Aguillard et al., *Phys. Rev. Lett.* 131, 161802 (2023).
- Y. Aoki et al. (FLAG Review 2024), arXiv:2411.04268; S. Navas et al. (PDG 2024), *Phys. Rev. D* 110, 030001 (2024).
