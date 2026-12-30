# Spin, entanglement, and quantum statistics

In February 1922, Walther Gerlach and Otto Stern heated silver in a small oven near 1000 °C, let the vapour escape through two narrow platinum slits into an evacuated chamber, and passed the resulting collimated beam of neutral silver atoms between the poles of a 3.5 cm electromagnet. One pole piece was machined to a sharp knife edge and the other to a grooved face opposite it, creating a strongly inhomogeneous magnetic field 𝐁 whose vertical component B_z varied steeply along the transverse coordinate z. Behind the magnet stood a cold glass collector plate on which the silver condensed as a faint metallic film.

Classical electrodynamics makes a clear prediction for neutral atoms carrying a permanent magnetic dipole moment 𝛍. In a magnetic field 𝐁, a dipole has potential energy

U(𝐫) = −𝛍 · 𝐁(𝐫).

Taking the negative gradient gives the deflecting force 𝐅 = −∇U = ∇(𝛍 · 𝐁). Along the symmetry plane of the knife-edge magnet, the field points predominantly along z and varies most rapidly along z, so the vertical component of the force is

F_z = μ_z (∂B_z / ∂z).  {#eq:sg-force}

A silver atom leaving the oven has its magnetic dipole oriented isotropically in space. If the angle θ between 𝛍 and the z-axis takes every value in [0, π] continuously, then μ_z = μ cos θ fills the entire interval [−μ, +μ]. Every atom experiences a vertical acceleration a_z = F_z / m_Ag during the time t = L / v it spends inside the magnet of length L = 3.5 cm, acquiring a transverse displacement

Δz = ½ a_z t² = ½ (μ_z / m_Ag) (∂B_z / ∂z) (L / v)².

A continuous distribution of μ_z should therefore paint a single unbroken vertical streak on the glass plate, thickest near the undeflected centre z = 0 where the solid-angle weight sin θ is largest.

When Gerlach developed the glass plate under a microscope, the unbent centre was bare. The 0.11 mm ribbon had split cleanly into two distinct silver lips separated at their widest point by 2 |Δz| = 0.20 mm, with zero deposit between them. Every silver atom had landed with either μ_z = +μ_B or μ_z = −μ_B, where μ_B is the Bohr magneton,

μ_B = e ħ / (2 m_e) = (1.602 176 634 × 10⁻¹⁹ C)(1.054 571 817 × 10⁻³⁴ J s) / (2 × 9.109 383 70 × 10⁻³¹ kg) = 9.274 010 × 10⁻²⁴ J/T.

::: example ch34-ex1 Magnetic gradient and transverse acceleration in the Stern–Gerlach magnet
Consider silver atoms of atomic mass m_Ag = 107.8682 u = 1.791 19 × 10⁻²⁵ kg travelling at v = 620 m/s through the L = 0.035 m magnet pole, splitting into two peaks separated by 2 |Δz| = 0.20 mm = 2.0 × 10⁻⁴ m directly at the exit plane.

1. Transit time inside the magnet:
   t = L / v = 0.035 m / (620 m/s) = 5.645 × 10⁻⁵ s.
2. Required vertical acceleration for each deflected branch (|Δz| = 1.0 × 10⁻⁴ m):
   a_z = 2 |Δz| / t² = (2 × 1.0 × 10⁻⁴ m) / (5.645 × 10⁻⁵ s)² = 6.276 × 10⁴ m/s²,
   more than six thousand times terrestrial gravity.
3. Required magnetic force on each silver atom:
   F_z = m_Ag a_z = (1.791 19 × 10⁻²⁵ kg)(6.276 × 10⁴ m/s²) = 1.124 × 10⁻²⁰ N.
4. Required vertical field gradient for |μ_z| = μ_B = 9.274 × 10⁻²⁴ J/T:
   ∂B_z / ∂z = F_z / μ_B = (1.124 × 10⁻²⁰ N) / (9.274 × 10⁻²⁴ J/T) = 1212 T/m = 12.12 T/cm.

In Gerlach and Stern's apparatus the knife edge sat less than 1 mm from the grooved pole face, achieving gradients of order 10³ T/m across the beam path and matching this order of magnitude directly.
:::

At first the experiment appeared to confirm the Bohr–Sommerfeld rule of space quantization, which restricted the projection of orbital angular momentum 𝐋 along any axis to discrete values m_l ħ. Yet a severe structural contradiction immediately surfaced. In the Schrödinger theory of Chapter 34, orbital angular momentum with quantum number l = 0, 1, 2, … permits m_l ∈ {−l, −l + 1, …, +l}, yielding 2 l + 1 distinct projections—always an odd integer (1, 3, 5, …). No integer l satisfies 2 l + 1 = 2. Moreover, the 47th and outermost electron of a neutral silver atom sits in a spherically symmetric 5s orbital with l = 0, so its orbital magnetic moment vanishes identically.

In 1925, Samuel Goudsmit and George Uhlenbeck—following Wolfgang Pauli's proposal of a "classically indescribable two-valuedness"—attributed the two-state splitting to an intrinsic angular momentum of the electron, called *spin*, with quantum number s = ½. With s = ½, the multiplicity 2 s + 1 = 2 produces the two observed projections m_s = ±½, corresponding to spin component S_z = ±ħ/2. To yield a magnetic moment of full magnitude μ_B = e ħ / (2 m_e) from an angular momentum of only ħ/2, the electron's spin magnetic moment must carry a gyromagnetic ratio twice the orbital value:

𝛍_s = −g_s (e / (2 m_e)) 𝐒,   g_s = 2,

so that μ_{s,z} = ∓2 (e / (2 m_e)) (ħ / 2) = ∓μ_B. Why the factor g_s = 2 takes that exact value remained a postulate until Paul Dirac's relativistic wave equation of Chapter 37; within non-relativistic quantum mechanics, the two-state algebra of spin already reveals a geometry far richer than classical three-dimensional vectors.

### The gyromagnetic anomaly and Landé's g-factor

Independent macroscopic evidence for g_s = 2 predated Goudsmit and Uhlenbeck by a decade. For any classical charge q of mass m circulating in a closed loop of area A with period T = 2 π r / v, the magnetic moment is μ = I A = (q / T) (π r²) = ½ q v r, while the orbital angular momentum is L = m v r. Dividing the two yields the universal classical gyromagnetic ratio

μ / L = q / (2 m)   ⟹   g_orb = 1.

In 1915 Albert Einstein and Wander de Haas suspended an iron cylinder inside a solenoid to measure the tiny mechanical recoil torque predicted by Owen Richardson (1908) upon magnetization reversal (conservation of total angular momentum). They published g = 1.02 ± 0.10, confirming Ampère's orbital currents—only after discarding an experimental run yielding g = 1.45 as an apparent outlier. Subsequent precision measurements by Samuel Barnett (1914–1917, via the inverse magnetization-by-rotation effect), John Stewart (1918), Emil Beck (1919), and Gustaf Arvidsson (1920) converged cleanly on g ≈ 2.0 in iron and nickel, establishing macroscopically that ferromagnetism originates from electron spin rather than orbital loops.

The same factor of 2 cracked the anomalous Zeeman effect through Alfred Landé's 1921 g-factor formula.

::: proof Vector-projection derivation of Landé's g-factor
Couple orbital angular momentum 𝐋 and spin 𝐒 into total angular momentum 𝐉 = 𝐋 + 𝐒. Because spin contributes twice the magnetic moment per unit angular momentum (g_s = 2 vs g_l = 1), the total magnetic dipole moment operator is NOT parallel to 𝐉:

𝛍_J = −(μ_B / ħ) (𝐋 + 2 𝐒) = −(μ_B / ħ) (𝐉 + 𝐒).

In a weak external magnetic field 𝐁 = B₀ 𝐞̂_z (much weaker than the internal spin–orbit coupling 𝐋 · 𝐒), 𝐋 and 𝐒 precess rapidly about 𝐉, while 𝐉 precesses slowly about 𝐁. Components of 𝛍_J perpendicular to 𝐉 average to zero, leaving only the projection onto 𝐉̂ = 𝐉 / |𝐉|:

⟨𝛍_J⟩ = −(μ_B / ħ) [1 + ⟨𝐒 · 𝐉⟩ / J(J + 1) ħ²] 𝐉.

Compute 𝐒 · 𝐉 algebraically by squaring 𝐋 = 𝐉 − 𝐒:

𝐋² = 𝐉² + 𝐒² − 2 𝐒 · 𝐉   ⟹   𝐒 · 𝐉 = ½ (𝐉² + 𝐒² − 𝐋²).

Substituting the eigenvalues J(J + 1) ħ², S(S + 1) ħ², and L(L + 1) ħ² yields Landé's exact weak-field g-factor:

g_J = 1 + [J(J + 1) + S(S + 1) − L(L + 1)] / [2 J(J + 1)].  {#eq:lande-g}

The weak-field Zeeman shift is therefore ΔE = m_J g_J μ_B B₀. Evaluate {{num:eq:lande-g}} directly on sodium's yellow D doublet (S = ½):
- ²S_½ (L = 0, J = ½): g_J = 1 + (¾ + ¾ − 0) / (2 · ¾) = 2 (m_J g_J = ±1).
- ²P_½ (L = 1, J = ½): g_J = 1 + (¾ + ¾ − 2) / (2 · ¾) = ⅔ (m_J g_J = ±⅓).
- ²P_3/2 (L = 1, J = 3/2): g_J = 1 + (15/4 + ¾ − 2) / (2 · 15/4) = 4/3 (m_J g_J = ±⅔, ±2).

Electric dipole selection rules (Δm_J = 0, ±1) immediately produce 4 distinct lines for D₁ (²P_½ → ²S_½) and 6 distinct lines for D₂ (²P_3/2 → ²S_½)—matching Thomas Preston's anomalous Zeeman observations completely.
:::

### Spin–orbit coupling and Thomas precession's factor of ½ {#sec:spin-orbit-thomas}

Even in zero external magnetic field, atomic energy levels split into fine-structure doublets (such as sodium's 589.0 / 589.6 nm yellow D lines and hydrogen's 2P_{3/2}–2P_{1/2} splitting) because the electron orbits inside the nucleus's static radial electric field 𝐄(𝐫) = −(1/e)(dV/dr) 𝐫̂. Transforming to the electron's instantaneous rest frame turns a pure electric field into a motional magnetic field that couples directly to the electron's spin magnetic moment 𝛍_s.

::: proof Spin–orbit Hamiltonian and Thomas's relativistic factor of ½
1. *Motional magnetic field in the electron's instantaneous rest frame:* By the Lorentz transformation of electromagnetic fields (Chapter 20 and Chapter 24), an observer moving at velocity 𝐯 (v ≪ c) through a static electric field 𝐄 sees an effective magnetic field 𝐁' = −(𝐯 × 𝐄) / c². Substituting the central-field force −e 𝐄 = −(dV/dr) 𝐫̂ (so 𝐄 = +(1 / (e r)) (dV/dr) 𝐫) and orbital angular momentum 𝐋 = 𝐫 × (m_e 𝐯) gives

𝐁' = −[1 / (e m_e c² r)] (dV/dr) (m_e 𝐯 × 𝐫) = +[1 / (e m_e c² r)] (dV/dr) 𝐋.

2. *Naive rest-frame dipole energy (too large by a factor of 2):* Coupling 𝛍_s = −(e / m_e) 𝐒 (with g_s = 2) to 𝐁' gives the interaction energy

H_SO^{naive} = −𝛍_s · 𝐁' = +[1 / (m_e² c² r)] (dV/dr) (𝐋 · 𝐒).

In late 1925, Goudsmit and Uhlenbeck realized to their dismay that H_SO^{naive} predicted *twice* the measured fine-structure splitting of hydrogen and alkali doublets!

3. *Thomas precession (1926):* Llewellyn Thomas noticed the hidden relativistic trap: the electron's rest frame is *accelerating* (𝐚 ≠ 0), not inertial. As shown in special relativity, two consecutive non-collinear Lorentz boosts (from laboratory frame to velocity 𝐯, then to 𝐯 + 𝐚 dt) do *not* equal a single pure boost—their commutator produces a pure spatial Wigner rotation of the electron's rest axes relative to the laboratory frame at the *Thomas precession angular velocity*

𝛚_T = −(γ − 1) (𝐯 × 𝐚) / v² ≈ −½ (𝐯 × 𝐚) / c²   (v ≪ c).

This kinematic counter-rotation adds an inertial precession term 𝛚_T · 𝐒 to the laboratory Hamiltonian! Substituting Newton's law m_e 𝐚 = −(dV/dr) (𝐫 / r) gives

𝛚_T · 𝐒 = −[1 / (2 m_e c²)] [𝐯 × (−(1 / (m_e r)) (dV/dr) 𝐫)] · 𝐒 = −[1 / (2 m_e² c² r)] (dV/dr) (𝐋 · 𝐒),

cancelling *exactly half* of H_SO^{naive}! Adding both contributions yields the exact *spin–orbit Hamiltonian*:

H_SO = H_SO^{naive} + 𝛚_T · 𝐒 = [1 / (2 m_e² c² r)] (dV/dr) (𝐋 · 𝐒).  {#eq:spin-orbit}

Writing 𝐋 · 𝐒 = ½ (𝐉² − 𝐋² − 𝐒²) gives eigenvalue ½ ħ² [j(j + 1) − l(l + 1) − ¾] = +½ ħ² l for j = l + ½ and −½ ħ² (l + 1) for j = l − ½. For hydrogen's 2P doublet (V = −e²/(4π ε₀ r), radial expectation ⟨r⁻³⟩ = 1/(24 a₀³) in the 2p state), {{num:eq:spin-orbit}} yields ΔE(2P_{3/2} − 2P_{1/2}) = (α⁴ m_e c²) / 32 = 4.53 × 10⁻⁵ eV (10.95 GHz)—matching Sommerfeld's formula and precision spectroscopy exactly, and re-emerging automatically in Chapter 37 from the Foldy–Wouthuysen reduction of the Dirac equation!
:::

::: figure zeeman-lande-fig
{{svg:qm16.zeeman_splitting}}
Normal Lorentz triplet (g_J = 1) contrasted with anomalous ²P_3/2 Zeeman splitting (g_J = 4/3), driven by the electron's g_s = 2 spin magnetic moment.
:::

::: figure spin-decoherence-fig
{{svg:qm18.spin_decoherence}}
GKSL Lindblad open-system evolution of a spin-½ electron (g = 2) displaying coherent Larmor precession, T₁ population relaxation, and T₂ pure dephasing.
:::

## Pauli algebra and Bloch precession {#sec:pauli}

::: figure larmor-precession
{{svg:ch34.larmor_spin_precession}}
Exact unitary Larmor precession of the transverse spin expectations ⟨σₓ(t)⟩ and ⟨σᵧ(t)⟩ in a uniform field B_z, computed by the pure-Python Pauli spin integrator.
:::

Because a measurement of S_z on an electron yields only two outcomes, +ħ/2 and −ħ/2, its spin state lives in the two-dimensional complex Hilbert space ℂ². Choose an orthonormal basis of eigenstates of Ŝ_z:

|↑⟩ = (1, 0)ᵀ,   |↓⟩ = (0, 1)ᵀ,

so that any normalized spinor χ ∈ ℂ² has the form χ = α |↑⟩ + β |↓⟩ = (α, β)ᵀ with |α|² + |β|² = 1.

In this basis the three components of the spin angular momentum operator 𝐒̂ = (Ŝ_x, Ŝ_y, Ŝ_z) must be Hermitian 2 × 2 matrices obeying the universal angular-momentum commutation relations [Ŝ_j, Ŝ_k] = i ħ ε_{jkl} Ŝ_l, where ε_{jkl} is the totally antisymmetric Levi–Civita symbol (ε_{123} = +1, cyclic permutations +1, anticyclic −1, repeated indices 0). Factoring out ħ/2 defines the three dimensionless Pauli matrices 𝛔 = (σ_x, σ_y, σ_z) via 𝐒̂ = (ħ / 2) 𝛔. Since Ŝ_z has eigenvalues ±ħ/2 on |↑⟩ and |↓⟩, σ_z is diagonal with entries +1 and −1. The raising and lowering operators Ŝ_± = Ŝ_x ± i Ŝ_y satisfy Ŝ_+ |↓⟩ = ħ |↑⟩, Ŝ_+ |↑⟩ = 0, and Ŝ_- = Ŝ_+†, which immediately fixes σ_+ = ((0, 2), (0, 0)) and σ_- = ((0, 0), (2, 0)). Solving σ_x = (σ_+ + σ_-)/2 and σ_y = (σ_+ − σ_-)/(2 i) produces the Pauli matrices:

σ_x = ((0, 1), (1, 0)),   σ_y = ((0, −i), (i, 0)),   σ_z = ((1, 0), (0, −1)).  {#eq:pauli}

Every algebraic property of spin ½ follows directly from multiplying these three 2 × 2 matrices entry by entry. Let us carry out the matrix products explicitly. First, squaring each matrix gives the 2 × 2 identity I = ((1, 0), (0, 1)):

σ_x² = ((0, 1), (1, 0)) ((0, 1), (1, 0)) = ((0·0 + 1·1, 0·1 + 1·0), (1·0 + 0·1, 1·1 + 0·0)) = ((1, 0), (0, 1)) = I,

σ_y² = ((0, −i), (i, 0)) ((0, −i), (i, 0)) = ((0 − i², 0), (0, −i² + 0)) = ((1, 0), (0, 1)) = I,

σ_z² = ((1, 0), (0, −1)) ((1, 0), (0, −1)) = ((1, 0), (0, 1)) = I.

Next, multiply σ_x and σ_y in both orders:

σ_x σ_y = ((0, 1), (1, 0)) ((0, −i), (i, 0)) = ((0·0 + 1·i, 0·(−i) + 1·0), (1·0 + 0·i, 1·(−i) + 0·0)) = ((i, 0), (0, −i)) = i σ_z,

σ_y σ_x = ((0, −i), (i, 0)) ((0, 1), (1, 0)) = ((−i, 0), (0, i)) = −i σ_z.

Repeating the same row-by-column multiplication for the remaining pairs yields

σ_y σ_z = ((0, −i), (i, 0)) ((1, 0), (0, −1)) = ((0, i), (i, 0)) = i σ_x,   σ_z σ_y = −i σ_x,

σ_z σ_x = ((1, 0), (0, −1)) ((0, 1), (1, 0)) = ((0, 1), (−1, 0)) = i σ_y,   σ_x σ_z = −i σ_y.

Subtracting and adding the two orderings establishes the two fundamental Pauli algebra identities for all i, j ∈ {x, y, z}:

[σ_i, σ_j] = σ_i σ_j − σ_j σ_i = 2 i ε_{ijk} σ_k,  {#eq:pauli-comm}

{σ_i, σ_j} = σ_i σ_j + σ_j σ_i = 2 δ_{ij} I.  {#eq:pauli-anti}

Adding {{num:eq:pauli-comm}} and {{num:eq:pauli-anti}} and dividing by 2 condenses all nine products into a single formula:

σ_j σ_k = δ_{jk} I + i ε_{jkl} σ_l.  {#eq:pauli-prod}

Notice a crucial consequence of {{num:eq:pauli-prod}} for any real unit vector 𝐧̂ = (n_x, n_y, n_z) with n_x² + n_y² + n_z² = 1. Form the Hermitian projection matrix 𝐧̂ · 𝛔 = n_x σ_x + n_y σ_y + n_z σ_z and square it:

(𝐧̂ · 𝛔)² = ∑_{j,k} n_j n_k σ_j σ_k = ∑_{j,k} n_j n_k (δ_{jk} I + i ε_{jkl} σ_l) = (∑_j n_j²) I + i ∑_{j,k,l} ε_{jkl} n_j n_k σ_l.

In the second sum, n_j n_k is symmetric under exchanging j ↔ k while ε_{jkl} is antisymmetric, so every off-diagonal pair cancels identically (for instance, n_x n_y ε_{xyz} + n_y n_x ε_{yxz} = n_x n_y − n_x n_y = 0). Therefore

(𝐧̂ · 𝛔)² = |𝐧̂|² I = I.  {#eq:nsigma-sq}

This identity makes the exact exponentiation of any spin rotation elementary. Because 𝐒̂ generates spatial rotations of the spin state, rotating a spin-½ particle by an angle θ about the axis 𝐧̂ acts on its spinor by the unitary SU(2) operator

U(𝐧̂, θ) = exp(−i (θ / ħ) 𝐧̂ · 𝐒̂) = exp(−i (θ / 2) 𝐧̂ · 𝛔).

::: proof Exact SU(2) rotation matrix and the 4π periodicity of spinors
Expand the matrix exponential in its power series, writing A = 𝐧̂ · 𝛔 for brevity:

U(𝐧̂, θ) = ∑_{k=0}^∞ (1 / k!) (−i (θ / 2) A)^k.

Split the sum into even integers k = 2 m and odd integers k = 2 m + 1 (m = 0, 1, 2, …). Because A² = I by {{num:eq:nsigma-sq}}, every even power simplifies to A^{2m} = (A²)^m = I and every odd power simplifies to A^{2m+1} = A^{2m} A = A. Likewise (−i)^{2m} = ((−i)²)^m = (−1)^m and (−i)^{2m+1} = −i (−1)^m. Substituting these into the split series gives

U(𝐧̂, θ) = [∑_{m=0}^∞ (−1)^m (θ / 2)^{2m} / (2 m)!] I − i [∑_{m=0}^∞ (−1)^m (θ / 2)^{2m+1} / (2 m + 1)!] A.

The two bracketed series are the exact Maclaurin series of cos(θ/2) and sin(θ/2). Hence

U(𝐧̂, θ) = I cos(θ / 2) − i (𝐧̂ · 𝛔) sin(θ / 2).  {#eq:su2-rot}

Evaluating {{num:eq:su2-rot}} at a full spatial turn θ = 2π yields

U(𝐧̂, 2π) = I cos(π) − i (𝐧̂ · 𝛔) sin(π) = −I.

A full 360° rotation does not return a spinor χ to +χ; it multiplies χ by −1. Only after a double turn θ = 4π does cos(2π) = +1 restore χ identically. Although an overall sign −1 cancels out of single-particle expectation values ⟨χ| Ô |χ⟩, it becomes directly observable in neutron interferometry (Rauch et al. 1975; Werner et al. 1975): split a coherent neutron beam along two paths, apply a magnetic field along one arm to precess its spin by exactly 2π, and recombine the two paths to observe destructive interference where constructive interference stood at θ = 0. Mathematically, SU(2) is the double cover of the classical rotation group SO(3), with both +U and −U representing the same three-dimensional spatial rotation.
:::

Every pure normalized spinor χ ∈ ℂ² maps to a unit vector 𝐧 ∈ S² in three-dimensional Euclidean space, called the *Bloch vector*, whose three Cartesian components are the Pauli expectation values

n_j = ⟨χ| σ_j |χ⟩ = χ† σ_j χ   (j = x, y, z).

Writing χ = (cos(ϑ/2), e^{i φ} sin(ϑ/2))ᵀ (after removing an unobservable global phase) gives n_x = 2 Re(α* β) = sin ϑ cos φ, n_y = 2 Im(α* β) = sin ϑ sin φ, and n_z = |α|² − |β|² = cos ϑ, confirming |𝐧|² = sin² ϑ (cos² φ + sin² φ) + cos² ϑ = 1. When a spin-½ magnetic moment 𝛍̂ = γ 𝐒̂ (with gyromagnetic ratio γ = −g_s e / (2 m_e) for an electron) sits in an arbitrary time-dependent magnetic field 𝐁(t), its Pauli Hamiltonian is

Ĥ(t) = −𝛍̂ · 𝐁(t) = −γ 𝐁(t) · 𝐒̂ = −(ħ / 2) 𝛚(t) · 𝛔,

where 𝛚(t) = γ 𝐁(t) is the instantaneous Larmor angular-velocity vector.

::: proof Exact Bloch precession from SU(2) spinor evolution
Differentiate n_j(t) = χ†(t) σ_j χ(t) with respect to time using the Schrödinger equation i ħ dχ/dt = Ĥ(t) χ = −(ħ / 2) (𝛚 · 𝛔) χ and its Hermitian conjugate −i ħ dχ†/dt = −(ħ / 2) χ† (𝛚 · 𝛔):

dχ/dt = (i / 2) (𝛚 · 𝛔) χ,   dχ†/dt = −(i / 2) χ† (𝛚 · 𝛔).

Applying the product rule yields

dn_j/dt = (dχ†/dt) σ_j χ + χ† σ_j (dχ/dt) = −(i / 2) χ† [(𝛚 · 𝛔) σ_j − σ_j (𝛚 · 𝛔)] χ = −(i / 2) ∑_k ω_k χ† [σ_k, σ_j] χ.

Substitute the commutator {{num:eq:pauli-comm}}, [σ_k, σ_j] = 2 i ε_{kjl} σ_l, and use −(i / 2)(2 i) = +1:

dn_j/dt = ∑_{k,l} ε_{kjl} ω_k (χ† σ_l χ) = ∑_{k,l} ε_{kjl} ω_k n_l.

Because ε_{kjl} = −ε_{jkl} = +ε_{jlk}, this is identically the cross product

d𝐧/dt = 𝐧 × 𝛚 = −𝛚 × 𝐧.

Taking the dot product with 𝐧 gives ½ d|𝐧|²/dt = 𝐧 · (𝐧 × 𝛚) = 0, so |𝐧(t)|² = 1 is strictly conserved. The spin expectation vector precesses rigidly about the instantaneous field 𝐁(t) at angular rate |𝛚| = |γ 𝐁|, with zero approximation even when 𝐁(t) varies arbitrarily in time. For a constant field 𝐁 = B₀ 𝐞̂_z, Ĥ = −(ħ ω₀ / 2) σ_z integrates immediately to U(t) = exp(+i (ω₀ t / 2) σ_z) = U(𝐞̂_z, −ω₀ t), which rotates 𝐧 clockwise about 𝐞̂_z by angle ω₀ t while multiplying χ by −1 after one full precession period T = 2π / |ω₀|.
:::

## Entanglement and Bell's inequality {#sec:bell}

::: figure chsh-bell-violation
{{svg:ch34.chsh_bell_curve}}
The quantum singlet CHSH parameter |S(θ)| against the classical local hidden-variable bound |S| ≤ 2, reaching the Tsirelson peak 2√2 ≈ 2.828 at θ = 45°.
:::

The state space of two spin-½ particles is the four-dimensional tensor product space ℂ² ⊗ ℂ², spanned by the four computational basis states |↑↑⟩, |↑↓⟩, |↓↑⟩, and |↓↓⟩. A *product state* has the factorized form |χ_A⟩ ⊗ |χ_B⟩, in which each particle possesses its own definite Bloch vector independent of the other. Almost all states in ℂ² ⊗ ℂ², however, cannot be written as any single tensor product; they are *entangled*.

The prototype of two-particle entanglement is the rotationally invariant spin-singlet state (total spin S = 0),

|Ψ⁻⟩ = (1 / √2) (|↑↓⟩ − |↓↑⟩).  {#eq:singlet}

Suppose a source prepares pairs of spin-½ particles in the singlet state {{num:eq:singlet}} and dispatches particle 1 to Alice and particle 2 to Bob across a spacelike separation. Alice sets a Stern–Gerlach analyzer along a unit vector 𝐚 = (a_x, a_y, a_z) and records the dimensionless outcome A = ±1 of measuring 𝐚 · 𝛔; Bob sets his analyzer along a unit vector 𝐛 = (b_x, b_y, b_z) and records B = ±1 from 𝐛 · 𝛔. The joint correlation function is the expectation value of the tensor-product observable (𝐚 · 𝛔) ⊗ (𝐛 · 𝛔):

E_QM(𝐚, 𝐛) = ⟨Ψ⁻| (𝐚 · 𝛔) ⊗ (𝐛 · 𝛔) |Ψ⁻⟩.

Let us compute this expectation value explicitly, component by component, without invoking any shortcut. Write the 2 × 2 matrix 𝐚 · 𝛔 explicitly from {{num:eq:pauli}}:

𝐚 · 𝛔 = a_x ((0, 1), (1, 0)) + a_y ((0, −i), (i, 0)) + a_z ((1, 0), (0, −1)) = ((a_z, a_x − i a_y), (a_x + i a_y, −a_z)).

Its action on the basis vectors |↑⟩ = (1, 0)ᵀ and |↓⟩ = (0, 1)ᵀ is read off from its two columns:

(𝐚 · 𝛔) |↑⟩ = a_z |↑⟩ + (a_x + i a_y) |↓⟩,

(𝐚 · 𝛔) |↓⟩ = (a_x − i a_y) |↑⟩ − a_z |↓⟩.

The identical formulas hold for 𝐛 · 𝛔 acting on particle 2. Now apply (𝐚 · 𝛔) ⊗ (𝐛 · 𝛔) to each term of |Ψ⁻⟩:

[(𝐚 · 𝛔) ⊗ (𝐛 · 𝛔)] |↑↓⟩ = [a_z |↑⟩ + (a_x + i a_y) |↓⟩] ⊗ [(b_x − i b_y) |↑⟩ − b_z |↓⟩]

which expands into four basis components:

a_z (b_x − i b_y) |↑↑⟩ − a_z b_z |↑↓⟩ + (a_x + i a_y)(b_x − i b_y) |↓↑⟩ − (a_x + i a_y) b_z |↓↓⟩.

Similarly, applying the operator to |↓↑⟩ gives

[(𝐚 · 𝛔) ⊗ (𝐛 · 𝛔)] |↓↑⟩ = [(a_x − i a_y) |↑⟩ − a_z |↓⟩] ⊗ [b_z |↑⟩ + (b_x + i b_y) |↓⟩],

whose four basis components are

(a_x − i a_y) b_z |↑↑⟩ + (a_x − i a_y)(b_x + i b_y) |↑↓⟩ − a_z b_z |↓↑⟩ − a_z (b_x + i b_y) |↓↓⟩.

Because ⟨Ψ⁻| = (1 / √2) (⟨↑↓| − ⟨↓↑|) has zero overlap with |↑↑⟩ and |↓↓⟩, only the coefficients of |↑↓⟩ and |↓↑⟩ survive the inner product:

E_QM(𝐚, 𝐛) = ½ [ ⟨↑↓| (𝐚·𝛔 ⊗ 𝐛·𝛔) |↑↓⟩ − ⟨↑↓| (𝐚·𝛔 ⊗ 𝐛·𝛔) |↓↑⟩ − ⟨↓↑| (𝐚·𝛔 ⊗ 𝐛·𝛔) |↑↓⟩ + ⟨↓↑| (𝐚·𝛔 ⊗ 𝐛·𝛔) |↓↑⟩ ].

Reading off those four matrix elements from our expansions above gives

E_QM(𝐚, 𝐛) = ½ [ −a_z b_z − (a_x − i a_y)(b_x + i b_y) − (a_x + i a_y)(b_x − i b_y) − a_z b_z ].

Multiply out the two complex conjugate products explicitly:

(a_x − i a_y)(b_x + i b_y) = a_x b_x + a_y b_y + i (a_x b_y − a_y b_x),

(a_x + i a_y)(b_x − i b_y) = a_x b_x + a_y b_y − i (a_x b_y − a_y b_x).

Their imaginary parts cancel identically when added, leaving 2 (a_x b_x + a_y b_y). Combining with the two −a_z b_z terms yields

E_QM(𝐚, 𝐛) = ½ [ −2 a_z b_z − 2 (a_x b_x + a_y b_y) ] = −(a_x b_x + a_y b_y + a_z b_z) = −𝐚 · 𝐛.  {#eq:singlet-corr}

When Alice and Bob measure in a common plane with analyzer angles θ_a and θ_b, the correlation depends solely on the relative angle:

E_QM(θ_a, θ_b) = −cos(θ_a − θ_b).

Whenever 𝐚 = 𝐛 (θ_a = θ_b), E_QM = −1: Alice and Bob always obtain opposite outcomes, even though the individual outcomes on each side are completely random (⟨Ψ⁻| (𝐚·𝛔 ⊗ I) |Ψ⁻⟩ = 0).

In 1935, Einstein, Podolsky, and Rosen argued that such perfect distant anti-correlation implies that the outcome along every axis must be predetermined by local elements of reality—hidden variables λ carried by the pair from their common source. For nearly thirty years the debate seemed purely philosophical, until John Bell (1964) proved that any local hidden-variable model obeys a strict algebraic inequality that the cosine correlation {{num:eq:singlet-corr}} violates.

Assume that in each run the source emits a hidden state λ drawn from some probability distribution ρ(λ) ≥ 0 normalized by ∫ ρ(λ) dλ = 1. Locality demands that Alice's outcome A(𝐚, λ) ∈ {−1, +1} depends on her own analyzer setting 𝐚 and on λ, with zero dependence on Bob's distant setting 𝐛; likewise Bob's outcome B(𝐛, λ) ∈ {−1, +1} depends only on 𝐛 and λ. The classical local hidden-variable correlation is then the ensemble average

E_LHV(𝐚, 𝐛) = ∫ A(𝐚, λ) B(𝐛, λ) ρ(λ) dλ.

::: proof The CHSH–Bell inequality and Tsirelson's quantum violation
Let Alice choose between two measurement settings 𝐚 and 𝐚', and Bob choose between two settings 𝐛 and 𝐛'. For any fixed hidden variable λ, abbreviate the four numbers a = A(𝐚, λ), a' = A(𝐚', λ), b = B(𝐛, λ), and b' = B(𝐛', λ), each belonging to {−1, +1}. Consider the algebraic combination

C(λ) = a b + a b' + a' b − a' b' = a (b + b') + a' (b − b').

Check both possibilities for the signs of b and b':
- Case 1: b = b'. Then b + b' = 2 b = ±2 and b − b' = 0, so C(λ) = ±2 a = ±2.
- Case 2: b = −b'. Then b + b' = 0 and b − b' = 2 b = ±2, so C(λ) = ±2 a' = ±2.

In every possible realization λ, therefore, |C(λ)| = 2. Integrating C(λ) against the non-negative normalized density ρ(λ) and applying the triangle inequality |∫ f dλ| ≤ ∫ |f| dλ gives the Clauser–Horne–Shimony–Holt (1969) inequality:

S = |E(𝐚, 𝐛) + E(𝐚, 𝐛') + E(𝐚', 𝐛) − E(𝐚', 𝐛')| = |∫ C(λ) ρ(λ) dλ| ≤ ∫ |C(λ)| ρ(λ) dλ = 2 ∫ ρ(λ) dλ = 2.

Now test the quantum singlet correlation E_QM(θ_a, θ_b) = −cos(θ_a − θ_b) at the four coplanar Tsirelson angles spaced by 45°:

θ_a' = 0°,   θ_b = 45°,   θ_a = 90°,   θ_b' = 135°.

Compute each of the four pairwise correlations explicitly:

E_QM(𝐚, 𝐛) = −cos(90° − 45°) = −cos(45°) = −√2 / 2,

E_QM(𝐚, 𝐛') = −cos(90° − 135°) = −cos(−45°) = −√2 / 2,

E_QM(𝐚', 𝐛) = −cos(0° − 45°) = −cos(−45°) = −√2 / 2,

E_QM(𝐚', 𝐛') = −cos(0° − 135°) = −cos(−135°) = −(−√2 / 2) = +√2 / 2.

Substitute all four numbers into the CHSH combination S:

S_QM = |E_QM(𝐚, 𝐛) + E_QM(𝐚, 𝐛') + E_QM(𝐚', 𝐛) − E_QM(𝐚', 𝐛')|

S_QM = |−√2 / 2 − √2 / 2 − √2 / 2 − (+√2 / 2)| = |−2 √2| = 2 √2 ≈ 2.8284 > 2.

Quantum mechanics overshoots the local hidden-variable ceiling by more than 41 per cent. As Problem {{ref:prob:ch34-p2}} establishes, 2 √2 is the exact maximum attainable by any quantum state and any projective observables—Tsirelson's bound (1980).
:::

Experimental tests progressed from Freedman and Clauser (1972) and Aspect, Dalibard, and Roger (1982)—who switched polarizer angles faster than light could travel between detectors—to loophole-free realizations that closed both the locality loophole and the detection-efficiency loophole simultaneously. In 2015, Hensen, Bernien et al. entangled electron spins in diamond nitrogen-vacancy centres separated by 1.3 km across the Delft campus, measuring S = 2.42 ± 0.20 across 245 heralded trials and rejecting all local hidden-variable models at p = 0.039.

## Quantum Hall quantization and identical-particle condensation {#sec:qhe-bec}

When many quantum particles share a macroscopic vessel, two distinct collective phenomena emerge from the geometry of single-particle spectra and from quantum indistinguishability.

First consider electrons confined to a two-dimensional semiconductor interface of area A under a strong perpendicular magnetic field 𝐁 = B 𝐞̂_z. Choosing the Landau gauge 𝐀 = (0, B x, 0), the minimal-coupling Hamiltonian is

Ĥ = (1 / (2 m*)) [p̂_x² + (p̂_y + e B x̂)²],

where m* is the electron effective mass. Because Ĥ does not depend on y, p̂_y commutes with Ĥ and has plane-wave eigenstates e^{i k_y y} with eigenvalue ħ k_y. Replacing p̂_y by ħ k_y reduces the x-motion to a one-dimensional harmonic oscillator centred at x₀ = −ħ k_y / (e B) with cyclotron frequency ω_c = e B / m*:

Ĥ_x = p̂_x² / (2 m*) + ½ m* ω_c² (x̂ − x₀)².

The continuous two-dimensional kinetic spectrum collapses into discrete *Landau levels*

E_n = ħ ω_c (n + ½)   (n = 0, 1, 2, …).

How many distinct states k_y fit inside one Landau level for a rectangle of sides L_x and L_y (A = L_x L_y)? Periodic boundary conditions along y quantize k_y = 2π m / L_y (spacing Δk_y = 2π / L_y), while requiring the guiding centre x₀ = −ħ k_y / (e B) to lie within the sample width L_x bounds |Δk_y|_total = e B L_x / ħ. Dividing the total range by the spacing gives the exact orbital degeneracy of each Landau level:

N_L = (e B L_x / ħ) / (2π / L_y) = e B A / h = B A / Φ₀,   Φ₀ = h / e,

where Φ₀ = h / e is the magnetic flux quantum. Whenever the electron density n_2D fills exactly an integer number ν of spin-resolved Landau levels (n_2D = ν B / Φ₀), the bulk possesses a finite energy gap ħ ω_c while chiral edge modes carry current without backscattering. In a crossed electric field E_y, the drift velocity v_x = E_y / B yields sheet current density j_x = n_2D e v_x = (ν e² / h) E_y, fixing the transverse Hall resistance to universal plateaus

R_xy(ν) = E_y / j_x = h / (ν e²) = R_K / ν,   R_K = h / e² = 25 812.807 459 3045 Ω.  {#eq:qhe}

Discovered by Klaus von Klitzing, Gerhard Dorda, and Michael Pepper in 1980, the quantized Hall plateaus depend solely on h and e—independent of sample shape, carrier effective mass, or microscopic disorder—and since the 2019 SI redefinition fix the von Klitzing constant R_K exactly.

Now turn from single-particle spectra to identical particles. In quantum mechanics, two electrons (or two ⁸⁷Rb atoms) are strictly indistinguishable: no measurement can label particle 1 versus particle 2. Define the exchange operator P̂₁₂ acting on any two-particle state by swapping all spatial and spin coordinates: P̂₁₂ ψ(1, 2) = ψ(2, 1). Applying P̂₁₂ twice restores the original state, so P̂₁₂² = I and its eigenvalues are restricted to +1 and −1. Because every physical Hamiltonian is symmetric under exchanging identical particles ([Ĥ, P̂₁₂] = 0), a system starting in an eigenstate of P̂₁₂ remains in it forever. Relativistic quantum field theory establishes the spin-statistics theorem:
- particles with integer spin (s = 0, 1, 2, …), called *bosons*, occupy totally symmetric states (P̂₁₂ ψ = +ψ) and allow unlimited occupation n_k = 0, 1, 2, … of any single-particle state k;
- particles with half-integer spin (s = ½, 3/2, …), called *fermions*, occupy totally antisymmetric states (P̂₁₂ ψ = −ψ), forcing ψ(1, 1) = −ψ(1, 1) = 0: at most one fermion may occupy each single-particle quantum state (n_k ∈ {0, 1}), the Pauli exclusion principle.

This single sign difference completely transforms statistical mechanics. Work in the grand canonical ensemble at temperature T (with β = 1 / (k_B T)) and chemical potential μ. For a gas of non-interacting identical particles with single-particle energies ε_k, each mode k acts as an independent subsystem whose microstate is specified completely by its occupation number n_k. The grand partition function factorizes across modes, 𝒵 = ∏_k 𝒵_k, where the single-mode grand partition function is

𝒵_k = ∑_{n_k} exp(−β n_k (ε_k − μ)).

Let us evaluate 𝒵_k and the mean occupation n̄_k step by step for both statistics.

First take bosons, where n_k runs over all non-negative integers 0, 1, 2, …. Setting r = exp(−β (ε_k − μ)), the sum is an infinite geometric series:

𝒵_k^{BE} = ∑_{n=0}^∞ r^n = 1 + r + r² + … = 1 / (1 − r) = [1 − exp(−β (ε_k − μ))]⁻¹,

which converges provided r < 1, forcing μ < ε_0 (the ground-state energy) for every finite temperature. The mean occupation number follows from differentiating ln 𝒵_k with respect to μ:

n̄_k = (1 / 𝒵_k) ∑_{n_k} n_k exp(−β n_k (ε_k − μ)) = (1 / β) ∂(ln 𝒵_k) / ∂μ.

For bosons, ln 𝒵_k(BE) = −ln(1 − exp(−β (ε_k − μ))). Differentiating by the chain rule gives

n̄_k^{BE} = (1 / β) · [−1 / (1 − exp(−β (ε_k − μ)))] · [−β exp(−β (ε_k − μ))] = exp(−β (ε_k − μ)) / [1 − exp(−β (ε_k − μ))].

Multiplying numerator and denominator by exp(+β (ε_k − μ)) yields the Bose–Einstein distribution:

n̄_k^{BE} = 1 / [exp(β (ε_k − μ)) − 1].  {#eq:bose-einstein}

Next take fermions, where the Pauli exclusion principle truncates the sum to just two terms, n_k = 0 and n_k = 1:

𝒵_k^{FD} = 1 + exp(−β (ε_k − μ)).

Taking its logarithm ln 𝒵_k(FD) = ln(1 + exp(−β (ε_k − μ))) and differentiating with respect to μ gives

n̄_k^{FD} = (1 / β) · [β exp(−β (ε_k − μ))] / [1 + exp(−β (ε_k − μ))] = 1 / [exp(β (ε_k − μ)) + 1],  {#eq:fermi-dirac}

the Fermi–Dirac distribution. Notice that {{num:eq:fermi-dirac}} never exceeds 1 for any μ ∈ (−∞, +∞), and as T → 0 (β → ∞) it sharpens into a step function: n̄_k^{FD} = 1 for ε_k < μ and 0 for ε_k > μ. At high temperatures or low densities where exp(β (ε_k − μ)) ≫ 1, the ±1 in the denominators of {{num:eq:bose-einstein}} and {{num:eq:fermi-dirac}} becomes negligible, and both reduce to the classical Maxwell–Boltzmann factor exp(−β (ε_k − μ)).

At low temperature, however, the minus sign in {{num:eq:bose-einstein}} and the plus sign in {{num:eq:fermi-dirac}} drive matter into opposite extremes: macroscopic condensation into a single quantum state for bosons, and immense zero-point degeneracy pressure for fermions.

::: proof Bose–Einstein condensation in a three-dimensional harmonic trap
Consider N non-interacting bosons confined in a 3D harmonic trap with angular frequencies ω_x, ω_y, ω_z and geometric mean ω̄ = (ω_x ω_y ω_z)^{1/3}. Shifting the zero of energy to the ground state ε₀ = 0, the excited levels are ε(n_x, n_y, n_z) = ħ (n_x ω_x + n_y ω_y + n_z ω_z). In the semiclassical limit k_B T ≫ ħ ω̄, the number of quantum states with energy at most ε is the volume of the tetrahedron n_x ω_x + n_y ω_y + n_z ω_z ≤ ε / ħ in the first octant:

Φ(ε) = (1 / 6) (ε / (ħ ω_x)) (ε / (ħ ω_y)) (ε / (ħ ω_z)) = ε³ / (6 (ħ ω̄)³).

Differentiating with respect to ε yields the single-particle density of states

g(ε) = dΦ/dε = ε² / (2 (ħ ω̄)³).

Because μ ≤ 0 for all T, the maximum number of bosons that all excited states together can hold at temperature T occurs when μ → 0⁻:

N_exc(T) = ∫_0^∞ g(ε) [e^{β ε} − 1]⁻¹ dε = [1 / (2 (ħ ω̄)³)] ∫_0^∞ ε² / (e^{β ε} − 1) dε.

Change variables to x = β ε (ε = k_B T x, dε = k_B T dx):

N_exc(T) = ½ (k_B T / (ħ ω̄))³ ∫_0^∞ x² / (e^x − 1) dx.

Evaluate the dimensionless integral explicitly by expanding (e^x − 1)⁻¹ = e^{−x} / (1 − e^{−x}) = ∑_{m=1}^∞ e^{−m x} and integrating term by term using ∫_0^∞ x² e^{−m x} dx = 2 / m³ (two integrations by parts):

∫_0^∞ x² / (e^x − 1) dx = ∑_{m=1}^∞ (2 / m³) = 2 ζ(3),

where ζ(3) = ∑ m⁻³ (summed over m ≥ 1) = 1.202 0569… is Apéry's constant. The factor of 2 cancels the ½ cleanly, leaving

N_exc(T) = ζ(3) (k_B T / (ħ ω̄))³.

Setting N_exc(T_c) = N determines the critical condensation temperature T_c:

k_B T_c = ħ ω̄ (N / ζ(3))^{1/3}.  {#eq:bec-tc}

For any temperature T < T_c, the excited states can accommodate at most N_exc(T) = N (T / T_c)³ particles; the remaining N₀(T) = N − N_exc(T) bosons are forced into the single ground state ε₀ = 0, giving the condensate fraction

N₀(T) / N = 1 − (T / T_c)³   (T ≤ T_c).
:::

::: example ch34-ex2 Critical condensation temperature of trapped rubidium-87
In the 1995 JILA experiment of Anderson, Ensher, Matthews, Wieman, and Cornell, N = 20 000 bosonic ⁸⁷Rb atoms were evaporatively cooled in a magnetic trap with geometric mean frequency ν̄ = ω̄ / (2π) = 140 Hz. Compute T_c from {{num:eq:bec-tc}}:

1. Trap quantum in kelvin:
   ħ ω̄ / k_B = h ν̄ / k_B = (6.626 07 × 10⁻³⁴ J s)(140 s⁻¹) / (1.380 65 × 10⁻²³ J/K) = 6.719 × 10⁻⁹ K = 6.719 nK.
2. Dimensionless factor:
   (N / ζ(3))^{1/3} = (20 000 / 1.202 0569)^{1/3} = (16 638.15)^{1/3} = 25.529.
3. Critical temperature:
   T_c = (6.719 nK)(25.529) = 171.5 nK.

This agrees closely with the ~170 nK onset at which the JILA group observed a sharp zero-velocity spike emerging from the thermal cloud.
:::

In strongly interacting liquid ⁴He, Bose condensation is modified by interatomic repulsion into superfluidity below the lambda transition T_λ = 2.1768 K. Near T_λ, the specific heat diverges as a universal 3D O(2) critical cusp C_p ~ |T − T_λ|^{−α}; in microgravity aboard Space Shuttle Columbia, Lipa et al. (2003) eliminated gravity-induced hydrostatic pressure gradients across the helium cell and measured α = −0.0127 ± 0.0003.

Now reverse the sign in {{num:eq:fermi-dirac}} and evaluate the zero-temperature limit of a gas of N spin-½ fermions (electrons, spin degeneracy g_s = 2) confined to a box of volume V = L³. At T = 0, every momentum state up to a sharp *Fermi momentum* p_F is doubly occupied (one spin up, one spin down), while all states with p > p_F are empty. Periodic boundary conditions quantize each momentum component in steps Δp = 2π ħ / L, so each orbital state occupies a phase-space volume (2π ħ)³ / V in momentum space. Integrating over the Fermi sphere of radius p_F gives the total electron number:

N = 2 · [V / (2π ħ)³] ∫_0^{p_F} 4π p² dp = [V / (π² ħ³)] · (p_F³ / 3) = V p_F³ / (3 π² ħ³).

Solving for p_F in terms of the electron number density n_e = N / V gives

p_F = ħ (3 π² n_e)^{1/3},   E_F = p_F² / (2 m_e) = (ħ² / (2 m_e)) (3 π² n_e)^{2/3}.  {#eq:fermi-momentum}

Even at absolute zero, Pauli exclusion forces electrons into high-momentum states. Compute the total zero-point kinetic energy U by integrating ε(p) = p² / (2 m_e) over the occupied Fermi sphere:

U = 2 · [V / (2π ħ)³] ∫_0^{p_F} (p² / (2 m_e)) · 4π p² dp = [V / (2 π² m_e ħ³)] ∫_0^{p_F} p⁴ dp = V p_F⁵ / (10 π² m_e ħ³).

Comparing with N = V p_F³ / (3 π² ħ³) gives U = (3 / 5) N E_F. Expressing U explicitly as a function of V at fixed N (using p_F ∝ V^{−1/3}, hence U ∝ V · V^{−5/3} = V^{−2/3}):

U(V) = (3 / 10) (ħ² / m_e) (3 π²)^{2/3} N^{5/3} V^{−2/3}.

Differentiating with respect to V at fixed entropy (S = 0 at T = 0) yields the quantum *Fermi degeneracy pressure* P = −(∂U/∂V)_N:

P = −(−⅔) (U / V) = ⅔ (U / V) = (ħ² / (5 m_e)) (3 π²)^{2/3} n_e^{5/3}.  {#eq:fermi-pressure}

Notice that temperature does not appear anywhere in {{num:eq:fermi-pressure}}. A cold white dwarf star—whose nuclear fuel is exhausted—stays upright against gravitational collapse purely because electrons refuse to share the same quantum state.

::: example ch34-ex3 Electron degeneracy pressure inside a carbon–oxygen white dwarf
Consider the interior of a white dwarf composed of fully ionized ¹²C and ¹⁶O (two nucleons per electron, μ_e = 2) at mass density ρ = 1.0 × 10⁹ kg/m³ (one tonne per cubic centimetre).

1. Electron number density:
   n_e = ρ / (μ_e u) = (1.0 × 10⁹ kg/m³) / (2 × 1.660 54 × 10⁻²⁷ kg) = 3.011 × 10³⁵ m⁻³.
2. Fermi momentum from {{num:eq:fermi-momentum}}:
   p_F = (1.054 57 × 10⁻³⁴ J s) (3 π² × 3.011 × 10³⁵ m⁻³)^(1/3) = 2.187 × 10⁻²² kg m/s.
   Compare with m_e c = 2.731 × 10⁻²² kg m/s: the ratio p_F / (m_e c) = 0.801 shows that at 10⁹ kg/m³ the highest-energy electrons are already approaching relativistic speeds.
3. Non-relativistic Fermi energy and Fermi temperature:
   E_F = p_F² / (2 m_e) = (2.187 × 10⁻²²)² / (2 × 9.109 × 10⁻³¹) = 2.626 × 10⁻¹⁴ J = 0.164 MeV,
   corresponding to T_F = E_F / k_B = 1.90 × 10⁹ K. Because a white dwarf interior sits near 10⁷ K ≪ T_F, the electron gas is deeply degenerate and the T = 0 formula is accurate to parts in 10⁴.
4. Non-relativistic degeneracy pressure from {{num:eq:fermi-pressure}}:
   P = (2 / 5) n_e E_F = 0.4 × (3.011 × 10³⁵ m⁻³)(2.626 × 10⁻¹⁴ J) = 3.16 × 10²¹ Pa,
   roughly thirty million times the central pressure of the Sun. At higher central densities where p_F ≫ m_e c, the dispersion shifts from p²/(2 m_e) to c p, softening the exponent in {{num:eq:fermi-pressure}} from n_e^{5/3} to n_e^{4/3} and imposing the Chandrasekhar upper mass limit derived in Chapter 38.
:::

::: sim
Five verified `.scene` programs anchor this chapter: `worlds/equations/STERN_GERLACH_DEFLECTION.scene` (tested against `STERN_GERLACH_1922`), `worlds/equations/PAULI_LARMOR_PRECESSION.scene` (Bloch precession verified to 10⁻¹⁰ alongside `simulation/solvers/dirac.py:PauliSpinSolver`), `worlds/equations/QUANTUM_HALL_PLATEAUS.scene` (tested against `QUANTUM_HALL_1980`), `worlds/equations/BEC_CONDENSATE_FRACTION.scene` (`BEC_RUBIDIUM_1995`), and `worlds/equations/HE4_LAMBDA_SCALING.scene` (`SUPERFLUID_HE4_LAMBDA`). Bell correlation data lives in `BELL_TESTS`.
:::

Spin, Bell non-locality, Landau plateaus, Bose condensation, and Fermi degeneracy pressure complete our picture of the electron clouds surrounding atoms and holding up white-dwarf stars. Throughout all three chapters, the nucleus at r = 0 sat quietly as a point charge of fixed mass and charge Z e. Chapter 36 turns inward by five orders of magnitude, from ångströms to femtometres, to measure the nucleus's own size, binding energy, quantum alpha tunnelling, and radioactive decay chains.

## Problems

::: problem ch34-p1 estimate
Compute the magnetic field gradient ∂B_z/∂z required to split a 620 m/s beam of silver atoms (atomic mass 107.87 u, μ = ±μ_B) by 0.20 mm across a 3.5 cm magnet pole, and determine how the required gradient changes if the collector plate stands an additional 5.0 cm downstream in a field-free drift region.
:::

::: problem ch34-p2 derivation
Prove Tsirelson's bound: for any quantum state and any four observables Â, Â', B̂, B̂' with eigenvalues ±1 (Â² = Â'² = B̂² = B̂'² = I) satisfying [Â, B̂] = [Â, B̂'] = [Â', B̂] = [Â', B̂'] = 0, expand the square of the Bell operator Ĉ = Â(B̂ + B̂') + Â'(B̂ − B̂') explicitly to prove Ĉ² = 4 I − [Â, Â'][B̂, B̂'], and deduce ‖Ĉ‖ ≤ 2 √2.
:::

::: problem ch34-p3 derivation
Repeat the Bose–Einstein integral for a uniform 3D box of volume V (where g(ε) = (V / (4 π²)) (2 m / ħ²)^(3/2) √ε) and prove both that T_c = (2 π ħ² / (m k_B)) (n / ζ(3/2))^(2/3) and that in one and two spatial dimensions an ideal uniform Bose gas exhibits no finite-temperature condensation.
:::

## Notes and references

- W. Gerlach and O. Stern, "Der experimentelle Nachweis des magnetischen Moments des Silberatoms", *Zeitschrift für Physik* 8, 110–111 (1922); *Zeitschrift für Physik* 9, 349–352 and 353–355 (1922).
- J. S. Bell, "On the Einstein Podolsky Rosen Paradox", *Physics* 1, 195–200 (1964); J. F. Clauser, M. A. Horne, A. Shimony, and R. A. Holt, *Phys. Rev. Lett.* 23, 880–884 (1969).
- B. Hensen et al., "Loophole-free Bell inequality violation using electron spins separated by 1.3 kilometres", *Nature* 526, 682–686 (2015).
- K. v. Klitzing, G. Dorda, and M. Pepper, *Phys. Rev. Lett.* 45, 494–497 (1980).
- M. H. Anderson et al., *Science* 269, 198–201 (1995); J. A. Lipa et al., *Phys. Rev. B* 68, 174518 (2003).
