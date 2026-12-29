# Waves of matter

In November 1924 Louis de Broglie submitted a doctoral thesis in Paris built on one bold symmetry: light, which had been treated as a wave since Young and Fresnel, carries energy E = h ν and momentum p = h / λ in discrete packets; therefore a massive particle of momentum p ought to carry a wave of wavelength λ = h / p and frequency ν = E / h. Three years later, in New York, Clinton Davisson and Lester Germer directed a beam of electrons accelerated through a modest 54 V potential onto the cleaved face of a single nickel crystal whose surface atomic rows lie d = 2.15 Å apart. Instead of scattering smoothly in all directions like tiny pellets, the reflected current rose to a sharp peak at colatitude θ = 50°. Plugging V = 54 V into de Broglie's wavelength gives λ = h / √(2 m_e e V) = 1.669 Å, and Bragg's first-order grating condition d sin θ = λ yields sin θ = 1.669 / 2.15 = 0.776, or θ = 50.9°. Within the experiment's 4° beam-alignment tolerance, electrons diffracted exactly like X-rays.

A wavelength formula, however, is not yet a law of motion. Newton's second law tells us how a particle's position changes under an arbitrary force; Maxwell's equations tell us how an electromagnetic wave propagates through arbitrary media. To do physics with matter waves, we must find the partial differential equation governing the complex wave amplitude ψ(x, t) in an arbitrary potential V(x, t), verify that its predictions preserve probability and recover Newtonian motion for macroscopic packets, prove the intrinsic limit on simultaneous position and momentum measurement, and solve its first bound-state spectrum from the ground up.

## Phase velocity, group velocity, and the wave equation {#sec:schrodinger}

Before writing down Schrödinger's equation, we must check a puzzle that puzzled de Broglie himself: how fast does a matter wave travel? Take a one-dimensional plane wave of angular frequency ω = 2 π ν and wavenumber k = 2 π / λ:

ψ(x, t) = A exp(i (k x − ω t)).

A crest of constant phase satisfies k x − ω t = const, so it moves at the phase velocity v_p = ω / k. For a non-relativistic free particle of mass m, kinetic energy and momentum obey E = p² / (2 m). Substituting de Broglie's relations E = ħ ω and p = ħ k (with reduced Planck constant ħ = h / (2 π)) gives the dispersion relation

ħ ω = ħ² k² / (2 m)   ⟹   ω(k) = ħ k² / (2 m).

Dividing by k gives the phase velocity v_p = ω / k = ħ k / (2 m) = p / (2 m) = v / 2 — only half the particle's classical speed v = p / m! Why does a single plane wave move at half the particle's speed? Because a pure plane wave fills all of space uniformly and carries no localized bump. A localized particle is a superposition — a wave packet — built from a narrow band of wavenumbers around k₀:

ψ(x, t) = ∫ g(k) exp(i (k x − ω(k) t)) dk.

Expand ω(k) in a first-order Taylor series around the central wavenumber k₀:

ω(k) ≈ ω(k₀) + (dω/dk)|_{k₀} (k − k₀).

Substitute this expansion into the phase k x − ω(k) t:

k x − ω(k) t ≈ (k₀ x − ω(k₀) t) + (k − k₀) (x − (dω/dk)|_{k₀} t).

The integral therefore becomes a carrier wave exp(i (k₀ x − ω(k₀) t)) multiplied by an envelope function whose argument is x − v_g t, where the group velocity is

v_g = dω/dk = d/dk (ħ k² / (2 m)) = ħ k / m = p / m = v.

The factor of 2 from differentiating k² cancels the 1/2 in the kinetic energy identically. A localized matter-wave packet moves at the exact classical velocity p / m.

Now notice how partial derivatives act on the plane wave ψ(x, t) = A exp(i (k x − ω t)):

∂ψ/∂t = (−i ω) ψ   ⟹   i ħ ∂ψ/∂t = (ħ ω) ψ = E ψ,

∂ψ/∂x = (i k) ψ   ⟹   −i ħ ∂ψ/∂x = (ħ k) ψ = p ψ,

∂²ψ/∂x² = (i k)² ψ = −k² ψ   ⟹   −(ħ² / (2 m)) ∂²ψ/∂x² = (p² / (2 m)) ψ.

Here we used i · (−i) = −i² = +1 and (−i)² = −1. In three dimensions, ∂²/∂x² generalizes directly to the Laplacian ∇² = ∂²/∂x² + ∂²/∂y² + ∂²/∂z², and adding a real potential energy V(x, t) turns the classical energy relation E = p² / (2 m) + V(x, t) into the time-dependent Schrödinger equation:

i ħ ∂ψ/∂t = Ĥ ψ = [−(ħ² / (2 m)) ∇² + V(x, t)] ψ.  {#eq:tdse}

Two structural features of {{num:eq:tdse}} merit immediate attention. First, the equation is linear in ψ: if ψ₁ and ψ₂ are solutions, any linear combination c₁ ψ₁ + c₂ ψ₂ is also a solution. That linearity is what permits electron interference fringes, observed one electron at a time by Akira Tonomura and colleagues (1989) using a magnetic biprism. Second, {{num:eq:tdse}} is first order in time and contains the explicit imaginary unit i. Unlike a classical vibrating string whose displacement is real and satisfies a second-order time equation ∂²u/∂t² = c² ∂²u/∂x², a matter wave must be complex-valued so that knowing ψ(x, 0) alone determines the entire future evolution uniquely.

## Probability conservation and Ehrenfest's theorem {#sec:continuity}

In June 1926 Max Born proposed the statistical bridge between the wave amplitude ψ and laboratory counts: the probability of detecting the particle inside an infinitesimal volume d³x around x at time t is

dP = ρ(x, t) d³x = |ψ(x, t)|² d³x = ψ*(x, t) ψ(x, t) d³x.

For this interpretation to hold at every instant, the total probability ∫ |ψ(x, t)|² d³x over all space must stay fixed at 1 once normalized at t = 0. Even stronger: probability cannot disappear in one region and reappear far away without flowing across the boundary between them. It must satisfy a local continuity equation ∂ρ/∂t + ∇ · J = 0, just like electric charge or fluid mass.

::: proof Probability continuity, unitarity, and Ehrenfest's theorem
We carry out every algebraic step in three dimensions, assuming ψ(x, t) and its gradient ∇ψ(x, t) vanish rapidly enough as |x| → ∞ that boundary integrals at infinity are zero.

Step 1: Local continuity equation. Write {{num:eq:tdse}} and its complex conjugate side by side (using the fact that V(x, t) is real, so V* = V):

(1)   i ħ ∂ψ/∂t = −(ħ² / (2 m)) ∇²ψ + V ψ,
(2)  −i ħ ∂ψ*/∂t = −(ħ² / (2 m)) ∇²ψ* + V ψ*.

Multiply equation (1) on the left by ψ* and equation (2) on the left by ψ:

(1')   i ħ ψ* (∂ψ/∂t) = −(ħ² / (2 m)) ψ* ∇²ψ + V ψ* ψ,
(2')  −i ħ ψ (∂ψ*/∂t) = −(ħ² / (2 m)) ψ ∇²ψ* + V ψ ψ*.

Subtract (2') from (1'). On the left-hand side, −(−i ħ) = +i ħ, so the two terms combine via the product rule:

i ħ [ψ* (∂ψ/∂t) + (∂ψ*/∂t) ψ] = i ħ ∂(ψ* ψ)/∂t = i ħ ∂ρ/∂t.

On the right-hand side, V ψ* ψ − V ψ ψ* = 0 identically, leaving

i ħ ∂ρ/∂t = −(ħ² / (2 m)) (ψ* ∇²ψ − ψ ∇²ψ*).

Now check the divergence of the vector field (ψ* ∇ψ − ψ ∇ψ*) using the product rule ∇ · (f G) = (∇f) · G + f (∇ · G):

∇ · (ψ* ∇ψ − ψ ∇ψ*) = (∇ψ*) · (∇ψ) + ψ* ∇²ψ − (∇ψ) · (∇ψ*) − ψ ∇²ψ* = ψ* ∇²ψ − ψ ∇²ψ*.

The two gradient dot products cancel identically. Substituting this identity back and dividing both sides by i ħ gives

∂ρ/∂t = −(ħ / (2 m i)) ∇ · (ψ* ∇ψ − ψ ∇ψ*).

Define the probability current vector

J(x, t) = (ħ / (2 m i)) (ψ* ∇ψ − ψ ∇ψ*).

Notice that (ψ* ∇ψ)* = ψ ∇ψ*, and for any complex number z we have z − z* = 2 i Im(z). Therefore (ψ* ∇ψ − ψ ∇ψ*) / (2 i) = Im(ψ* ∇ψ), which is manifestly real:

J(x, t) = (ħ / m) Im(ψ* ∇ψ),   and   ∂ρ/∂t + ∇ · J = 0.

Integrating over a sphere of radius R and applying the divergence theorem gives

(d/dt) ∫_{|x| ≤ R} |ψ|² d³x = −∮_{|x| = R} J · dS → 0   as R → ∞.

Thus total probability ∫ |ψ(x, t)|² d³x = 1 is conserved identically at all times. For a time-independent Hamiltonian Ĥ, the solution ψ(t) = exp(−i Ĥ t / ħ) ψ(0) preserves inner products: the evolution operator U(t) = exp(−i Ĥ t / ħ) is unitary.

Step 2: Time derivative of any expectation value. For a normalized state ψ, the average (expectation) value of an operator Â is ⟨Â⟩ = ∫ ψ* (Â ψ) d³x = ⟨ψ, Â ψ⟩. Suppose Â is self-adjoint (Hermitian), meaning ⟨f, Â g⟩ = ⟨Â f, g⟩ for all normalizable wavefunctions f and g, and does not depend explicitly on t. Differentiate ⟨Â⟩ using the product rule:

d⟨Â⟩/dt = ∫ (∂ψ*/∂t) (Â ψ) d³x + ∫ ψ* (Â ∂ψ/∂t) d³x.

Substitute ∂ψ/∂t = (1 / (i ħ)) Ĥ ψ and ∂ψ*/∂t = −(1 / (i ħ)) (Ĥ ψ)*:

d⟨Â⟩/dt = −(1 / (i ħ)) ∫ (Ĥ ψ)* (Â ψ) d³x + (1 / (i ħ)) ∫ ψ* (Â Ĥ ψ) d³x.

Because Ĥ is self-adjoint (kinetic term integrated twice by parts with vanishing boundary terms, and V real), ∫ (Ĥ ψ)* (Â ψ) d³x = ∫ ψ* (Ĥ Â ψ) d³x. Combining the two integrals gives

d⟨Â⟩/dt = (1 / (i ħ)) ∫ ψ* (Â Ĥ − Ĥ Â) ψ d³x = (1 / (i ħ)) ⟨[Â, Ĥ]⟩,

where [Â, B̂] = Â B̂ − B̂ Â is the commutator of Â and B̂.

Step 3: Ehrenfest's equations of motion. First compute the canonical commutator [x̂, p̂] acting on an arbitrary test function f(x), where x̂ f = x f and p̂ f = −i ħ f'(x):

[x̂, p̂] f = x (−i ħ f') − (−i ħ) d(x f)/dx = −i ħ x f' + i ħ (f + x f') = i ħ f.

Hence [x̂, p̂] = i ħ (and in 3D, [x̂_j, p̂_k] = i ħ δ_{jk}). Next use the elementary product identity for any three operators A, B, C:

[A, B C] = A B C − B C A = (A B C − B A C) + (B A C − B C A) = [A, B] C + B [A, C].

Apply this with A = x̂ and B = C = p̂:

[x̂, p̂²] = [x̂, p̂] p̂ + p̂ [x̂, p̂] = (i ħ) p̂ + p̂ (i ħ) = 2 i ħ p̂.

Since x̂ commutes with V(x̂), [x̂, Ĥ] = [x̂, p̂²/(2 m)] = (i ħ / m) p̂. Dividing by i ħ yields the first Ehrenfest equation:

d⟨x̂⟩/dt = ⟨p̂⟩ / m.

For the momentum rate, p̂ commutes with p̂²/(2 m), so only [p̂, V(x̂)] remains. Act on a test function f(x):

[p̂, V(x̂)] f = −i ħ ∇(V f) − V (−i ħ ∇f) = −i ħ ((∇V) f + V ∇f) + i ħ V ∇f = −i ħ (∇V) f.

Dividing by i ħ gives the second Ehrenfest equation:

d⟨p̂⟩/dt = −⟨∇V(x̂)⟩.

If V(x) is linear or quadratic in x (free fall, uniform electric field, or harmonic oscillator), then ∇V(x) is linear in x, so ⟨∇V(x̂)⟩ = ∇V(⟨x̂⟩) exactly: the centroid of any wavepacket moves along the exact Newtonian trajectory.
:::

## The uncertainty principle and Gaussian wavepacket spreading {#sec:heisenberg}

Every wave shares a reciprocal trade-off between duration and bandwidth: a short acoustic click requires a broad band of frequencies, whereas a pure musical pitch lasts many cycles. Because de Broglie ties momentum to spatial frequency (p = ħ k), a localized matter wave must be built from a wide range of momenta. We now prove this trade-off with complete algebraic rigor using nothing beyond completing the square on a quadratic polynomial.

::: proof The Robertson–Schrödinger and Heisenberg uncertainty inequalities
Let Â and B̂ be two self-adjoint operators, and define the centred (zero-mean) fluctuations

ΔÂ = Â − ⟨Â⟩,   ΔB̂ = B̂ − ⟨B̂⟩.

Their variances are σ_A² = ⟨(ΔÂ)²⟩ = ‖ΔÂ ψ‖² and σ_B² = ⟨(ΔB̂)²⟩ = ‖ΔB̂ ψ‖². Note that [ΔÂ, ΔB̂] = [Â, B̂] because the scalar expectations ⟨Â⟩ and ⟨B̂⟩ commute with everything.

For any real parameter λ ∈ ℝ, consider the vector χ(λ) = (ΔÂ + i λ ΔB̂) ψ. Its squared norm cannot be negative:

0 ≤ ‖χ(λ)‖² = ⟨(ΔÂ + i λ ΔB̂) ψ, (ΔÂ + i λ ΔB̂) ψ⟩.

Expand the inner product using linearity in the second slot and conjugate-linearity in the first slot (so (i λ)* = −i λ):

‖χ(λ)‖² = ⟨ΔÂ ψ, ΔÂ ψ⟩ + i λ ⟨ΔÂ ψ, ΔB̂ ψ⟩ − i λ ⟨ΔB̂ ψ, ΔÂ ψ⟩ + λ² ⟨ΔB̂ ψ, ΔB̂ ψ⟩.

Because ΔÂ and ΔB̂ are self-adjoint, ⟨ΔÂ ψ, ΔB̂ ψ⟩ = ⟨ψ, ΔÂ ΔB̂ ψ⟩ and ⟨ΔB̂ ψ, ΔÂ ψ⟩ = ⟨ψ, ΔB̂ ΔÂ ψ⟩. Collect powers of λ:

0 ≤ σ_B² λ² + i ⟨[ΔÂ, ΔB̂]⟩ λ + σ_A².

Is the middle coefficient real? Check its complex conjugate: since (Â B̂)† = B̂† Â† = B̂ Â, we have [Â, B̂]† = B̂ Â − Â B̂ = −[Â, B̂]. Thus ⟨[Â, B̂]⟩ is purely imaginary, which means C = i ⟨[Â, B̂]⟩ is strictly real. We now have an ordinary real quadratic polynomial a λ² + b λ + c ≥ 0 for all real λ, with a = σ_B², b = i ⟨[Â, B̂]⟩, and c = σ_A².

A real quadratic a λ² + b λ + c with a > 0 stays non-negative for every real λ if and only if its discriminant is non-positive:

b² − 4 a c ≤ 0   ⟹   (i ⟨[Â, B̂]⟩)² − 4 σ_A² σ_B² ≤ 0.

Wait carefully on the sign: write ⟨[Â, B̂]⟩ = i r with r ∈ ℝ. Then i ⟨[Â, B̂]⟩ = −r, so (i ⟨[Â, B̂]⟩)² = r² = |⟨[Â, B̂]⟩|². Therefore

4 σ_A² σ_B² ≥ |⟨[Â, B̂]⟩|²   ⟹   σ_A σ_B ≥ ½ |⟨[Â, B̂]⟩|.

(Allowing a complex parameter λ = μ + i ν adds the real anticommutator term ¼ |⟨{ΔÂ, ΔB̂}⟩|² to the right-hand side, giving the Robertson–Schrödinger refinement σ_A² σ_B² ≥ ¼ |⟨{ΔÂ, ΔB̂}⟩|² + ¼ |⟨[Â, B̂]⟩|².)

Now set Â = x̂ and B̂ = p̂. Since [x̂, p̂] = i ħ, we have |⟨[x̂, p̂]⟩| = ħ, yielding Heisenberg's inequality:

σ_x σ_p ≥ ħ / 2.  {#eq:heisenberg}

When does equality hold? The quadratic hits zero at its vertex λ* = −b / (2 a) = −i ⟨[x̂, p̂]⟩ / (2 σ_p²) = ħ / (2 σ_p²) if and only if the vector χ(λ*) itself vanishes:

(Δx̂ + i λ* Δp̂) ψ = 0.

Substitute Δx̂ = x − x₀, Δp̂ = −i ħ d/dx − p₀, and i · (−i ħ) = +ħ:

[(x − x₀) + λ* (ħ d/dx − i p₀)] ψ(x) = 0   ⟹   dψ/dx = [−(x − x₀) / (λ* ħ) + i p₀ / ħ] ψ(x).

Wait: check the sign of λ*! From 0 = ‖(Δx̂ + i λ Δp̂) ψ‖², b = i ⟨i ħ⟩ = −ħ, so λ* = −(−ħ) / (2 σ_p²) = +ħ / (2 σ_p²) > 0. And λ* ħ = ħ² / (2 σ_p²) = 2 σ_x² (since σ_x σ_p = ħ / 2 at equality!). Divide by ψ and integrate both sides with respect to x:

ln ψ(x) = −(x − x₀)² / (4 σ_x²) + i (p₀ / ħ) x + const.

Exponentiating and normalizing ∫ |ψ(x)|² dx = 1 (using the Gaussian integral ∫ exp(−u² / (2 σ²)) du = √(2 π) σ) yields the unique minimum-uncertainty wavepacket:

ψ(x) = (2 π σ_x²)^{−1/4} exp(−(x − x₀)² / (4 σ_x²) + i p₀ x / ħ).
:::

What happens to this minimum-uncertainty Gaussian packet once it is released in free space (V = 0)? We compute its exact time evolution in three transparent steps:

1. Fourier transform to momentum space at t = 0. With x₀ = 0 and p₀ = 0 for simplicity,
   φ(k, 0) = (1 / √(2 π)) ∫ ψ(x, 0) exp(−i k x) dx.
   Completing the square in the exponent −x² / (4 σ₀²) − i k x = −(x / (2 σ₀) + i σ₀ k)² − σ₀² k² gives
   φ(k, 0) = (2 σ₀² / π)^{1/4} exp(−σ₀² k²).
2. Evolve each plane wave under the free dispersion ω(k) = ħ k² / (2 m). Each Fourier amplitude simply acquires the phase exp(−i ħ k² t / (2 m)):
   φ(k, t) = (2 σ₀² / π)^{1/4} exp(−(σ₀² + i ħ t / (2 m)) k²).
   Notice the exponent has the exact same Gaussian form with a complex width parameter α(t) = σ₀² + i ħ t / (2 m)!
3. Inverse Fourier transform back to position space. Replacing σ₀² by α(t) in the standard Gaussian integral gives the complex amplitude divided by √(1 + i ħ t / (2 m σ₀²)) times exp(−x² / (4 α(t))). Taking the squared modulus |ψ(x, t)|² using Re(1 / α(t)) = Re(α*(t)) / |α(t)|² = σ₀² / (σ₀⁴ + (ħ t / (2 m))²) yields:

|ψ(x, t)|² = (2 π σ(t)²)^{−1/2} exp(−x² / (2 σ(t)²)),

where the spatial width grows strictly monotonically in time as

σ(t) = σ₀ √(1 + (ħ t / (2 m σ₀²))²).  {#eq:spread}

Look at the physical meaning of {{num:eq:spread}}: a free packet spreads at the asymptotic rate σ(t) ≈ (ħ / (2 m σ₀)) t = (σ_p / m) t = σ_v t. The faster momentum components inside the packet simply outrun the slower ones! Notice also why macroscopic objects never appear to smear out: the characteristic spreading time τ_s = 2 m σ₀² / ħ is proportional to m σ₀².

## Stationary states and the harmonic oscillator {#sec:oscillator}

When V(x) does not depend on time, we look for separable solutions ψ(x, t) = φ(x) T(t). Substituting into {{num:eq:tdse}} and dividing by φ(x) T(t) gives

i ħ (T'(t) / T(t)) = [−(ħ² / (2 m)) φ''(x) + V(x) φ(x)] / φ(x).

Because the left side depends only on t and the right side depends only on x, both sides must equal a constant E (with dimensions of energy). The time equation i ħ T' = E T integrates immediately to T(t) = exp(−i E t / ħ), so |ψ(x, t)|² = |φ(x)|² is independent of time — a stationary state. The spatial factor satisfies the time-independent Schrödinger equation:

−(ħ² / (2 m)) φ''(x) + V(x) φ(x) = E φ(x).  {#eq:tise}

For any confining potential V(x) → +∞ as |x| → ∞, equation {{num:eq:tise}} is a Sturm–Liouville eigenvalue problem. Sturm's oscillation theorem guarantees two clean structural properties in one dimension: every discrete eigenvalue E₀ < E₁ < E₂ < ... is strictly non-degenerate, and the n-th eigenfunction φ_n(x) has exactly n interior zeros (nodes). On a discrete finite-difference grid of spacing Δx, replacing φ''(x_j) by (φ_{j+1} − 2 φ_j + φ_{j−1}) / Δx² turns {{num:eq:tise}} into a symmetric tridiagonal matrix whose eigenvalues can be counted without missing a single root by counting sign changes in the Sturm sequence of leading principal minors.

The most important exactly soluble confining potential in all of physics is the harmonic oscillator V(x) = ½ m ω² x², because any smooth potential near a stable minimum looks quadratic to second order. Instead of guessing Hermite polynomials out of thin air, we solve it completely by factoring the Hamiltonian like a difference of squares — showing every single commutator and solving the ground-state differential equation explicitly.

::: proof Complete algebraic spectrum and ground state of the harmonic oscillator
Start from Ĥ = p̂² / (2 m) + ½ m ω² x̂². Factor out ħ ω so the operators become dimensionless:

Ĥ = ħ ω [ (m ω / (2 ħ)) x̂² + (1 / (2 m ω ħ)) p̂² ].

In ordinary arithmetic, u² + v² = (u − i v)(u + i v). Because x̂ and p̂ do not commute, let us define the dimensionless lowering and raising (ladder) operators

â = √(m ω / (2 ħ)) x̂ + i (1 / √(2 m ω ħ)) p̂ = √(m ω / (2 ħ)) (x̂ + i p̂ / (m ω)),
â† = √(m ω / (2 ħ)) x̂ − i (1 / √(2 m ω ħ)) p̂ = √(m ω / (2 ħ)) (x̂ − i p̂ / (m ω)).

Step 1: Expand â† â and â â† explicitly. Multiply out every term keeping operator order intact:

â† â = (m ω / (2 ħ)) [ x̂² + (i / (m ω)) x̂ p̂ − (i / (m ω)) p̂ x̂ + p̂² / (m² ω²) ]
     = (m ω / (2 ħ)) x̂² + p̂² / (2 m ħ ω) + (i / (2 ħ)) [x̂, p̂].

Substitute [x̂, p̂] = i ħ, remembering i · (i ħ) = −ħ:

â† â = Ĥ / (ħ ω) − ½   ⟹   Ĥ = ħ ω (â† â + ½).

Similarly, expanding â â† reverses the sign of the commutator term:

â â† = Ĥ / (ħ ω) + ½.

Subtracting the two identities gives the fundamental ladder commutator:

[â, â†] = â â† − â† â = (Ĥ / (ħ ω) + ½) − (Ĥ / (ħ ω) − ½) = 1.

Step 2: Lower bound on energy. Let N̂ = â† â be the number operator. For any normalized eigenstate |E⟩ with Ĥ |E⟩ = E |E⟩,

E = ⟨E, Ĥ E⟩ = ħ ω ⟨E, â† â E⟩ + ½ ħ ω = ħ ω ‖â |E⟩‖² + ½ ħ ω ≥ ½ ħ ω,

because the squared norm ‖â |E⟩‖² is non-negative. Every energy level sits at or above the zero-point floor ½ ħ ω.

Step 3: Ladder action on eigenstates. Compute [Ĥ, â] using [A B, C] = A [B, C] + [A, C] B:

[â† â, â] = â† [â, â] + [â†, â] â = 0 + (−1) â = −â   ⟹   [Ĥ, â] = −ħ ω â.

Apply Ĥ â to an eigenstate |E⟩:

Ĥ (â |E⟩) = (â Ĥ + [Ĥ, â]) |E⟩ = (â E − ħ ω â) |E⟩ = (E − ħ ω) (â |E⟩).

So whenever â |E⟩ ≠ 0, it is a new eigenstate with energy lowered by exactly ħ ω. Likewise [Ĥ, â†] = +ħ ω â† shows that â† |E⟩ has energy E + ħ ω.

Step 4: Quantization and exact ground-state wavefunction. If we apply â repeatedly to any eigenstate |E⟩, the energy drops by ħ ω at each step. To avoid violating the proven floor E ≥ ½ ħ ω, the descent must stop at some ground state |0⟩ satisfying â |0⟩ = 0. Then Ĥ |0⟩ = ħ ω (â† â + ½) |0⟩ = ½ ħ ω |0⟩, so E₀ = ½ ħ ω. Climbing back up with (â†)^n proves that every eigenvalue must lie on the equally spaced ladder

E_n = (n + ½) ħ ω,   n = 0, 1, 2, ...

Finally, solve â ψ₀(x) = 0 explicitly in position space (p̂ = −i ħ d/dx, so i p̂ = +ħ d/dx):

[x + (ħ / (m ω)) d/dx] ψ₀(x) = 0   ⟹   dψ₀/dx = −(m ω / ħ) x ψ₀(x).

Separate variables: dψ₀ / ψ₀ = −(m ω / ħ) x dx. Integrate both sides:

ln ψ₀(x) = −(m ω / (2 ħ)) x² + const   ⟹   ψ₀(x) = C exp(−m ω x² / (2 ħ)).

Normalize ∫ |ψ₀(x)|² dx = C² ∫ exp(−m ω x² / ħ) dx = C² √(π ħ / (m ω)) = 1 to obtain C = (m ω / (π ħ))^(1/4). Notice that ψ₀(x) is a minimum-uncertainty Gaussian with σ_x = √(ħ / (2 m ω)) and σ_p = √(m ħ ω / 2), saturating σ_x σ_p = ħ / 2 identically!
:::

::: example ch32-ex1 Davisson–Germer diffraction, Gaussian spreading, and harmonic levels
1. Davisson–Germer (1927): For an electron accelerated through V = 54 V, kinetic energy is K = e V = 54 × 1.602 18 × 10⁻¹⁹ J = 8.6518 × 10⁻¹⁸ J. With m_e = 9.109 38 × 10⁻³¹ kg, momentum is p = √(2 m_e K) = 3.9702 × 10⁻²⁴ kg m/s, giving de Broglie wavelength λ = h / p = 6.626 07 × 10⁻³⁴ / 3.9702 × 10⁻²⁴ = 1.669 × 10⁻¹⁰ m = 1.669 Å. Against nickel's surface row spacing d = 2.15 Å, Bragg's first maximum predicts sin θ = λ / d = 0.7763, so θ = 50.9° (measured 50° ± 4°). Repeating at V = 65 V gives λ = 1.521 Å and θ = 45.0° (measured 44° ± 4°).
2. Spreading timescales: From {{num:eq:spread}}, the variance doubles when t = τ_s = 2 m σ₀² / ħ. For an electron localized to an atomic radius σ₀ = 1 Å = 10⁻¹⁰ m, τ_s = 2 (9.11 × 10⁻³¹) (10⁻²⁰) / (1.055 × 10⁻³⁴) = 1.73 × 10⁻¹⁶ s (a tenth of a femtosecond). For a 1 g marble localized to σ₀ = 1 μm = 10⁻⁶ m, τ_s = 2 (10⁻³) (10⁻¹²) / (1.055 × 10⁻³⁴) = 1.9 × 10¹⁹ s — roughly forty times the current age of the universe!
3. Finite-difference harmonic oscillator: Discretizing {{num:eq:tise}} with m = ħ = ω = 1 on N = 400 grid points across [−8, 8] (Δx = 0.04) and bisecting with Sturm's sign-change count yields E₀ = 0.499 95, E₁ = 1.499 75, E₂ = 2.499 35, E₃ = 3.498 76, matching (n + ½) with O(Δx²) truncation error.
:::

::: sim
`worlds/fields/HARMONIC_WELL_LEVELS.scene` evolves the real and imaginary components of ψ from Schrödinger's field Lagrangian density and recovers the level spacings E_n / ħ = (n + ½) ω directly from the Fourier spectrum of the trajectory. General pure-Python unitary wavepacket evolution lives in `simulation/solvers/quantum.py` (`QuantumWave1D` Crank–Nicolson, `QuantumWave2D` Peaceman–Rachford ADI, norm drift < 10⁻¹³), and exact Sturm–Liouville eigenvalue extraction lives in `simulation/solvers/eigen_solver.py` (`EigenSolver1D`). Empirical benchmarks reside in `DAVISSON_GERMER_1927` and `TONOMURA_1989` (`simulation/datasets/electron_waves.py`).
:::

## Problems

::: problem ch32-p1 estimate
A thermal neutron (m_n = 1.674 93 × 10⁻²⁷ kg) has kinetic energy K = (3/2) k_B T at room temperature T = 300 K. Compute its de Broglie wavelength step by step in Ångströms and explain why thermal neutrons are well suited to crystal diffraction.
:::

::: problem ch32-p2 derivation
Apply the raising operator â† = √(m ω / (2 ħ)) (x − (ħ / (m ω)) d/dx) explicitly to the normalized ground state ψ₀(x) = (m ω / (π ħ))^(1/4) exp(−m ω x² / (2 ħ)) to obtain ψ₁(x) and ψ₂(x). Verify by direct integration that ψ₀, ψ₁, and ψ₂ are mutually orthogonal and count the interior zeros of each.
:::

::: problem ch32-p3 derivation
Prove that for any one-dimensional finite-difference tridiagonal Hamiltonian H with negative off-diagonal couplings −ħ² / (2 m Δx²), the number of sign changes in the Sturm sequence p_k(λ) = det(H_{1..k} − λ I) equals the exact count of eigenvalues strictly below λ.
:::

::: problem ch32-p4 derivation
Prove that the Crank–Nicolson time step (I + i Δt Ĥ / (2 ħ)) ψ^{n+1} = (I − i Δt Ĥ / (2 ħ)) ψ^n is unconditionally stable and preserves both ‖ψ^n‖₂ and the discrete energy expectation ⟨ψ^n, Ĥ ψ^n⟩ identically for any time-independent Hermitian matrix Ĥ. (Hint: expand in the orthonormal eigenvectors of Ĥ and check the modulus of the Cayley multiplier (1 − i α) / (1 + i α).)
:::

## Notes and references

- L. de Broglie, "Recherches sur la théorie des quanta", *Annales de Physique* 10, 22–128 (1925).
- C. Davisson and L. H. Germer, "Diffraction of Electrons by a Crystal of Nickel", *Phys. Rev.* 30, 705–740 (1927).
- E. Schrödinger, "Quantisierung als Eigenwertproblem", *Annalen der Physik* 384, 361–376 (1926).
- W. Heisenberg, "Über den anschaulichen Inhalt der quantentheoretischen Kinematik und Mechanik", *Z. Phys.* 43, 172–198 (1927).
- A. Tonomura et al., "Demonstration of single-electron buildup of an interference pattern", *Am. J. Phys.* 57, 117–120 (1989).
