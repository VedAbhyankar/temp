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

::: proof de Broglie's 1923 Lorentz phase-harmony theorem and Maupertuis–Fermat unification
Before Davisson and Germer, de Broglie reached λ = h / p by demanding consistency between Einstein's rest energy E₀ = m₀ c² and Planck's quantum relation E₀ = h ν₀ for a moving particle.

Step 1: Time dilation of the particle's internal clock. In its rest frame (x', t'), assign the particle an internal periodic oscillation of frequency ν₀ = m₀ c² / h, oscillating as cos(2 π ν₀ t'). Viewed from the laboratory frame (x, t) where the particle moves at velocity v along +x, Lorentz time dilation slows the moving clock rate to

ν_clock = ν₀ √(1 − v² / c²) = ν₀ / γ,   γ = (1 − v² / c²)^{−1/2}.

Step 2: Lorentz boost of the rest-frame phase. Substituting the inverse Lorentz time transformation t' = γ (t − v x / c²) into the rest-frame phase 2 π ν₀ t' yields a travelling *phase wave* in the laboratory frame:

cos(2 π ν₀ t') = cos(2 π (γ ν₀) (t − x / (c² / v))).

Read off the wave's laboratory frequency, superluminal phase velocity, and wavelength directly:

ν = γ ν₀ = γ m₀ c² / h = E / h,   v_p = c² / v > c,   λ = v_p / ν = (c² / v) / (γ m₀ c² / h) = h / (γ m₀ v) = h / p.

Step 3: Phase harmony. At the particle's moving position x = v t, the phase wave's argument equals 2 π γ ν₀ (t − v² t / c²) = 2 π γ ν₀ t (1 − v² / c²) = 2 π (ν₀ / γ) t = 2 π ν_clock t: the particle's slowed internal clock stays permanently locked in phase with the surrounding phase wave! Because v_p = c² / v depends on velocity, the relativistic dispersion relation is ω² = c² k² + (m₀ c² / ħ)², whose group velocity is

v_g = dω/dk = c² k / ω = c² / v_p = v.

The wave carries no superluminal signal; energy and information travel with the envelope at v_g = v < c.

Step 4: Unification of Maupertuis and Fermat. In a stationary field, Fermat's optical principle selects rays minimizing total phase shift δ ∫ k · dr = 0, while Maupertuis's mechanical principle selects particle trajectories satisfying δ ∫ p · dr = 0. Because p = ħ k everywhere along the path, the two variational principles become mathematically identical. On a closed circular Bohr orbit of radius r, single-valuedness of the phase wave demands an integer number of wavelengths around the circumference: 2 π r = n λ = n h / p, immediately recovering Bohr's quantization rule L = r p = n ħ.
:::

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

::: figure harmonic-eigenstates
{{svg:ch32.harmonic_eigenfunctions}}
The lowest three harmonic oscillator eigenfunctions computed by numerical Sturm–Liouville diagonalization, offset vertically by their eigenvalues Eₙ / ħω = n + ½.
:::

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

## Double-slit interference and quantum superposition {#sec:double-slit}

Davisson and Germer proved that a dense beam of electrons diffracts from a crystal lattice, yet a skeptic in 1927 might still have wondered whether diffraction was merely a collective fluid ripple among many electrons jostling together. In 1989 Akira Tonomura and colleagues settled that doubt conclusively by turning the beam current down until, on average, fewer than one electron occupied the entire apparatus at any moment. Each electron struck the fluorescent screen at a single localized dot, like a particle — yet after 70,000 individual impacts, those dots assembled into crisp bright and dark interference fringes.

Let us calculate that fringe pattern and explain precisely why learning which slit the electron traversed destroys it. Suppose a monochromatic electron beam of de Broglie wavelength λ = h / p (wavenumber k = 2 π / λ) illuminates two narrow slits separated by distance d, located a large distance L ≫ d from a detection screen along coordinate y. When only slit 1 is open, the wavefunction arriving at screen height y is a cylindrical wave ψ₁(y) = A₁ exp(i k r₁) / √r₁; when only slit 2 is open, it is ψ₂(y) = A₂ exp(i k r₂) / √r₂. Because Schrödinger's equation {{num:eq:tdse}} is linear, opening both slits simultaneously produces the coherent sum ψ(y) = ψ₁(y) + ψ₂(y).

Apply Born's rule to compute the probability density P(y) = |ψ₁(y) + ψ₂(y)|²:

P(y) = (ψ₁* + ψ₂*)(ψ₁ + ψ₂) = |ψ₁|² + |ψ₂|² + ψ₁* ψ₂ + ψ₂* ψ₁.

Write the two complex amplitudes in polar form, ψ₁ = |ψ₁| exp(i φ₁) and ψ₂ = |ψ₂| exp(i φ₂), with relative phase Δφ = φ₂ − φ₁ = k (r₂ − r₁). Then

ψ₁* ψ₂ + ψ₂* ψ₁ = |ψ₁| |ψ₂| [exp(i Δφ) + exp(−i Δφ)] = 2 |ψ₁| |ψ₂| cos(Δφ).

For equal slit amplitudes |ψ₁| = |ψ₂| = A, this simplifies by the half-angle identity 1 + cos(Δφ) = 2 cos²(Δφ / 2) to

P(y) = 2 A² (1 + cos(Δφ)) = 4 A² cos²(k (r₂ − r₁) / 2).  {#eq:double-slit}

In the Fraunhofer far-field limit L ≫ d and small angle sin θ ≈ y / L, the geometric path difference is r₂ − r₁ = d sin θ ≈ d y / L, so Δφ = 2 π d y / (λ L). Constructive maxima (P = 4 A²) appear whenever Δφ = 2 π m (m ∈ ℤ), spaced uniformly by

Δy = λ L / d,

while destructive zeros (P = 0) sit midway between them at y = (m + ½) λ L / d — locations where electrons *never* arrive when both slits are open, even though plenty of electrons hit those exact spots when either slit is open alone.

Now add a microscopic "which-way" detector near the slits whose internal quantum state starts in |χ₀⟩ and flips to |χ₁⟩ if the electron passes through slit 1, or to |χ₂⟩ if the electron passes through slit 2. Because the combined electron-plus-detector system evolves linearly, the joint state reaching the screen is the entangled superposition

|Ψ(y)⟩ = ψ₁(y) |χ₁⟩ + ψ₂(y) |χ₂⟩.

What is the probability density of detecting an electron at screen position y regardless of the detector's final state? We sum the squared amplitudes over all detector states — equivalently, we take the squared norm ⟨Ψ(y), Ψ(y)⟩ in the detector Hilbert space:

P_det(y) = ⟨ψ₁ χ₁ + ψ₂ χ₂, ψ₁ χ₁ + ψ₂ χ₂⟩
         = |ψ₁|² ⟨χ₁, χ₁⟩ + |ψ₂|² ⟨χ₂, χ₂⟩ + ψ₁* ψ₂ ⟨χ₁, χ₂⟩ + ψ₂* ψ₁ ⟨χ₂, χ₁⟩.

For normalized detector states (⟨χ₁, χ₁⟩ = ⟨χ₂, χ₂⟩ = 1) and equal slit amplitudes A, write the detector overlap as ⟨χ₁, χ₂⟩ = V exp(i α), where the fringe visibility V = |⟨χ₁, χ₂⟩| lies between 0 and 1. Then

P_det(y) = 2 A² [1 + V cos(Δφ + α)].

Look at the two extreme limits of this exact identity:
- If the detector cannot distinguish the two paths (|χ₁⟩ = |χ₂⟩), then V = |⟨χ₁, χ₁⟩| = 1, and full 100% interference fringes return.
- If the detector reliably records which slit the electron took, then |χ₁⟩ and |χ₂⟩ must be orthogonal (⟨χ₁, χ₂⟩ = 0), forcing V = 0! The cross term vanishes identically, leaving the classical incoherent sum P_det(y) = |ψ₁|² + |ψ₂|² = 2 A². Interference is not erased by a clumsy mechanical "kick" alone; it disappears whenever path information becomes correlated with orthogonal states of the environment, even if no human ever reads the record.

## Potential wells, rectangular-barrier tunneling, and WKB quantization {#sec:tunneling}

::: figure square-barrier-tunneling
{{svg:ch32.barrier_tunneling}}
A Gaussian matter wavepacket scattering from a finite square potential barrier under unitary Crank–Nicolson time evolution, dividing into reflected and transmitted components while preserving ∫|ψ|² dx = 1.
:::

In classical mechanics a particle of energy E is strictly forbidden from entering any region where V(x) > E, because kinetic energy ½ m v² = E − V(x) cannot be negative. In wave mechanics, the time-independent Schrödinger equation {{num:eq:tise}} simply flips the sign of φ''(x) / φ(x): where E > V(x), φ'' has the opposite sign to φ and the wavefunction oscillates sinusoidally; where E < V(x), φ'' has the same sign as φ and the wavefunction decays or grows exponentially. That single sign change governs every quantum dot, semiconductor heterostructure, scanning tunneling microscope, and radioactive α-decay in nature.

### The infinite and finite square wells

First confine a particle of mass m strictly to the interval 0 < x < L by infinite hard walls (V = 0 inside, V = ∞ outside, forcing φ(0) = φ(L) = 0). Inside the well, {{num:eq:tise}} reads φ''(x) = −k² φ(x) with k = √(2 m E) / ħ, whose general solution is φ(x) = A sin(k x) + B cos(k x). Imposing φ(0) = 0 sets B = 0; imposing φ(L) = A sin(k L) = 0 with A ≠ 0 forces k L = n π for positive integers n = 1, 2, 3, ... Normalizing A² ∫_0^L sin²(n π x / L) dx = A² (L / 2) = 1 gives A = √(2 / L) and the exact discrete spectrum

E_n = n² π² ħ² / (2 m L²),   φ_n(x) = √(2 / L) sin(n π x / L),   n = 1, 2, 3, ...

Notice that the lowest energy E₁ = π² ħ² / (2 m L²) is strictly positive — again forced by Heisenberg's inequality {{num:eq:heisenberg}}, since squeezing a particle inside width L requires momentum spread σ_p ~ ħ / L and minimum kinetic energy ~ ħ² / (m L²).

Now soften the walls to a finite symmetric square well of depth V₀ > 0: V(x) = −V₀ for |x| < a, and V(x) = 0 for |x| > a. We seek bound states with −V₀ < E < 0. Define the interior wavenumber k = √(2 m (E + V₀)) / ħ > 0 and the exterior decay constant κ = √(−2 m E) / ħ > 0. Notice immediately that

k² + κ² = 2 m V₀ / ħ²,   or in dimensionless variables u = k a, v = κ a:   u² + v² = u₀² ≡ 2 m V₀ a² / ħ².

Because V(−x) = V(x) is symmetric, every non-degenerate eigenstate is either strictly even (φ(−x) = +φ(x)) or strictly odd (φ(−x) = −φ(x)):
- Even states: φ(x) = A cos(k x) inside (|x| < a) and φ(x) = C exp(−κ |x|) outside (|x| > a). Matching both φ and φ' at x = a requires A cos(k a) = C exp(−κ a) and −A k sin(k a) = −C κ exp(−κ a). Dividing the second equation by the first eliminates A and C cleanly:
  k tan(k a) = κ   ⟹   u tan u = √(u₀² − u²),   u ∈ (0, u₀).
- Odd states: φ(x) = B sin(k x) inside and φ(x) = ±D exp(−κ |x|) outside. Dividing φ'(a) by φ(a) gives
  −k cot(k a) = κ   ⟹   −u cot u = √(u₀² − u²),   u ∈ (π/2, u₀).

Look at the graphical intersection of u tan u with the quarter-circle √(u₀² − u²) on (0, u₀): as u → 0⁺, u tan u starts at 0 while √(u₀² − u²) starts at u₀ > 0; as u approaches min(u₀, π/2), u tan u either diverges to +∞ or stays positive while the circle hits zero. By the intermediate value theorem, the two curves ALWAYS cross at least once in (0, π/2) for EVERY V₀ > 0! A one-dimensional attractive well ALWAYS supports at least one bound state, no matter how shallow. By contrast, an odd bound state exists only when u₀ > π/2, and the total number of bound states is N = ⌊2 u₀ / π⌋ + 1.

### Exact transmission across a rectangular barrier

Now invert the well into a rectangular barrier of height V₀ > 0 across 0 < x < a, with V(x) = 0 elsewhere, and fire a plane wave of energy 0 < E < V₀ from the left. Classically the reflection probability is 100%. Quantum mechanically, the evanescent exponential tail reaches x = a with nonzero amplitude and re-emerges as a propagating wave on the right. We now derive the exact transmission probability T(E) without skipping a single algebraic step.

::: proof Exact rectangular-barrier tunneling transmission T(E)
Define the free wavenumber k = √(2 m E) / ħ > 0 outside the barrier and the evanescent decay constant κ = √(2 m (V₀ − E)) / ħ > 0 inside the barrier. Write the general stationary solution in all three regions (taking unit incident amplitude from the left and purely outgoing transmitted wave on the right):

Region I (x < 0):       φ_I(x)   = exp(i k x) + r exp(−i k x),
Region II (0 < x < a):  φ_II(x)  = A exp(κ x) + B exp(−κ x),
Region III (x > a):     φ_III(x) = t exp(i k (x − a)),

where shifting the phase origin in Region III by a keeps the final algebra crisp without changing |t|².

Step 1: Continuity of φ and φ' at x = a. Matching Region II to Region III gives two linear equations for A and B in terms of t:

(1)  A exp(κ a) + B exp(−κ a) = t,
(2)  κ [A exp(κ a) − B exp(−κ a)] = i k t   ⟹   A exp(κ a) − B exp(−κ a) = (i k / κ) t.

Add (1) and (2) and divide by 2; then subtract (2) from (1) and divide by 2:

A = ½ (1 + i k / κ) exp(−κ a) t,
B = ½ (1 − i k / κ) exp(+κ a) t.

Step 2: Continuity of φ and φ' at x = 0. Matching Region I to Region II gives

(3)  1 + r = A + B,
(4)  i k (1 − r) = κ (A − B)   ⟹   1 − r = (κ / (i k)) (A − B) = −i (κ / k) (A − B).

Add (3) and (4) to eliminate the reflection amplitude r immediately:

2 = (A + B) − i (κ / k) (A − B) = (1 − i κ / k) A + (1 + i κ / k) B.

Step 3: Substitute A and B and simplify into hyperbolic functions. Plugging our expressions from Step 1 into the formula for 2 / t gives

2 / t = ½ (1 − i κ / k)(1 + i k / κ) exp(−κ a) + ½ (1 + i κ / k)(1 − i k / κ) exp(+κ a).

Multiply out the two complex factors carefully, keeping track of (−i)(+i) = +1:

(1 − i κ / k)(1 + i k / κ) = 1 + (κ / k)(k / κ) + i (k / κ − κ / k) = 2 + i (k / κ − κ / k),
(1 + i κ / k)(1 − i k / κ) = 2 − i (k / κ − κ / k).

Substitute both products back and group the real and imaginary parts using cosh(κ a) = ½ (exp(κ a) + exp(−κ a)) and sinh(κ a) = ½ (exp(κ a) − exp(−κ a)):

1 / t = cosh(κ a) + ½ i (κ / k − k / κ) sinh(κ a).

Step 4: Compute T = |t|² = 1 / |1 / t|². Since cosh(κ a) and (κ / k − k / κ) sinh(κ a) are both strictly real,

1 / T = |1 / t|² = cosh²(κ a) + ¼ (κ / k − k / κ)² sinh²(κ a).

Replace cosh²(κ a) by 1 + sinh²(κ a) and combine the two sinh²(κ a) coefficients:

1 + ¼ (κ / k − k / κ)² = 1 + ¼ (κ² / k² − 2 + k² / κ²) = ¼ (κ² / k² + 2 + k² / κ²) = ¼ (κ / k + k / κ)² = (k² + κ²)² / (4 k² κ²).

Finally substitute k² = 2 m E / ħ², κ² = 2 m (V₀ − E) / ħ², and k² + κ² = 2 m V₀ / ħ²:

(k² + κ²)² / (4 k² κ²) = V₀² / (4 E (V₀ − E)).

Inverting gives the exact rectangular-barrier transmission probability:

T(E) = [ 1 + V₀² sinh²(κ a) / (4 E (V₀ − E)) ]⁻¹.  {#eq:tunnel}

Three immediate checks confirm {{num:eq:tunnel}}:
1. Probability conservation: solving for r and computing R = |r|² gives R + T = 1 identically (matching the constant probability current J = (ħ k / m) (1 − |r|²) = (ħ k / m) |t|² across all three regions).
2. Thick-barrier limit (κ a ≫ 1): since sinh(κ a) ≈ ½ exp(κ a), the 1 becomes negligible and
   T(E) ≈ 16 (E / V₀)(1 − E / V₀) exp(−2 κ a).
   Transmission drops exponentially with both barrier thickness a and √(V₀ − E) — the exact principle behind the scanning tunneling microscope, where a 1 Å vertical shift of a tungsten tip changes the tunneling current by an order of magnitude!
3. Over-the-barrier resonances (E > V₀): analytically continuing κ → i k' with k' = √(2 m (E − V₀)) / ħ turns sinh(i k' a) = i sin(k' a), giving
   T(E) = [ 1 + V₀² sin²(k' a) / (4 E (E − V₀)) ]⁻¹.
   Even above the barrier (E > V₀), quantum reflection R = 1 − T is nonzero EXCEPT at the exact Fabry–Pérot half-wavelength resonances k' a = n π (n = 1, 2, ...), where sin(k' a) = 0 and T = 1 identically (the Ramsauer–Townsend transparency effect).
:::

::: figure barrier-resonances-fig
{{svg:ch32.barrier_transmission_resonances}}
Exact rectangular-barrier transmission probability T(E / V₀) from {{num:eq:tunnel}} for barrier strengths κ₀ a = 3.5 (blue) and κ₀ a = 6.0 (green dashed) contrasted with the WKB tunneling factor exp(−2 κ a) (red dotted). Below E = V₀, tunneling drops exponentially with √(1 − E/V₀); above E = V₀, quantum interference creates partial reflection interrupted by exact Ramsauer–Townsend transparency peaks (T = 1) whenever k' a = n π.
:::

### The WKB semiclassical approximation and Gamow α-decay

Real potential barriers — such as the Coulomb barrier confining an α-particle inside a uranium nucleus — are rarely rectangular. When V(x) varies slowly compared to the local de Broglie wavelength λ(x) = h / p(x), where p(x) = √(2 m (E − V(x))), we can solve {{num:eq:tise}} systematically in powers of ħ using the Wentzel–Kramers–Brillouin (WKB) method.

Write ψ(x) = A(x) exp(i S(x) / ħ) with real amplitude A(x) and real phase S(x). Differentiating twice gives

ψ' = (A' + (i / ħ) A S') exp(i S / ħ),
ψ'' = [A'' + (2 i / ħ) A' S' + (i / ħ) A S'' − (1 / ħ²) A (S')²] exp(i S / ħ).

Substitute into −(ħ² / (2 m)) ψ'' = (E − V(x)) ψ = (p(x)² / (2 m)) ψ and divide out exp(i S / ħ). Separate the real and imaginary parts cleanly:
- Real part: (S')² − ħ² A'' / A = p(x)².
- Imaginary part: 2 A' S' + A S'' = 0.

Notice that the imaginary equation is EXACT and integrates immediately! Multiply by A to see (A² S')' = 2 A A' S' + A² S'' = 0, so A² S' = const, meaning A(x) = C / √|S'(x)|. Now drop the O(ħ²) curvature term ħ² A'' / A in the real equation (valid whenever |dλ/dx| ≪ 2 π):

(S'(x))² ≈ p(x)²   ⟹   S(x) = ±∫ p(x) dx,   A(x) = C / √|p(x)|.

Thus in a classically allowed region (E > V), the WKB wavefunction oscillates as

ψ_WKB(x) = (C₊ / √p(x)) exp(+(i / ħ) ∫ p(x) dx) + (C₋ / √p(x)) exp(−(i / ħ) ∫ p(x) dx),

whose probability density |ψ|² ∝ 1 / p(x) ∝ 1 / v(x) matches the classical intuition that a particle spends more time where it moves more slowly! Inside a classically forbidden barrier (V(x) > E between turning points x₁ and x₂), p(x) becomes imaginary i κ(x) ħ with κ(x) = √(2 m (V(x) − E)) / ħ, and the exponential attenuation across the barrier gives the Gamow tunneling transmission formula

T_WKB ≈ exp(−2 γ),   γ = (1 / ħ) ∫_{x₁}^{x₂} √(2 m (V(x) − E)) dx.  {#eq:wkb-tunnel}

Inside a confining well between two smooth turning points x₁ and x₂, matching the oscillatory interior solution to the decaying exterior tails across each linear turning point via Airy functions introduces a phase shift of π / 4 at each wall (π / 2 total). Requiring single-valued constructive phase around one full closed loop gives the WKB (Bohr–Sommerfeld–Maslov) quantization rule

∮ p(x) dx = 2 ∫_{x₁}^{x₂} √(2 m (E − V(x))) dx = (n + ½) h,   n = 0, 1, 2, ...

Check this formula on the harmonic oscillator V(x) = ½ m ω² x²: the phase-space area enclosed by an ellipse of semi-axes x_max = √(2 E / (m ω²)) and p_max = √(2 m E) is ∮ p dx = π x_max p_max = 2 π E / ω = E h / (ħ ω). Setting this equal to (n + ½) h yields E_n = (n + ½) ħ ω — exact for every single n.

::: example ch32-ex1 Davisson–Germer diffraction, tunneling, α-decay, and harmonic levels
1. Davisson–Germer (1927): For an electron accelerated through V = 54 V, kinetic energy is K = e V = 54 × 1.602 18 × 10⁻¹⁹ J = 8.6518 × 10⁻¹⁸ J. With m_e = 9.109 38 × 10⁻³¹ kg, momentum is p = √(2 m_e K) = 3.9702 × 10⁻²⁴ kg m/s, giving de Broglie wavelength λ = h / p = 6.626 07 × 10⁻³⁴ / 3.9702 × 10⁻²⁴ = 1.669 × 10⁻¹⁰ m = 1.669 Å. Against nickel's surface row spacing d = 2.15 Å, Bragg's first maximum predicts sin θ = λ / d = 0.7763, so θ = 50.9° (measured 50° ± 4°). Repeating at V = 65 V gives λ = 1.521 Å and θ = 45.0° (measured 44° ± 4°).
2. Spreading timescales: From {{num:eq:spread}}, the variance doubles when t = τ_s = 2 m σ₀² / ħ. For an electron localized to an atomic radius σ₀ = 1 Å = 10⁻¹⁰ m, τ_s = 2 (9.11 × 10⁻³¹) (10⁻²⁰) / (1.055 × 10⁻³⁴) = 1.73 × 10⁻¹⁶ s (a tenth of a femtosecond). For a 1 g marble localized to σ₀ = 1 μm = 10⁻⁶ m, τ_s = 2 (10⁻³) (10⁻¹²) / (1.055 × 10⁻³⁴) = 1.9 × 10¹⁹ s — roughly forty times the current age of the universe.
3. Scanning tunneling microscope gap: An electron with energy E = 1 eV faces a vacuum work-function barrier V₀ = 5 eV (V₀ − E = 4 eV) of width a = 5 Å = 0.5 nm. Here κ = √(2 m_e (V₀ − E)) / ħ = √(2 × 9.109 × 10⁻³¹ × 4 × 1.602 × 10⁻¹⁹) / (1.055 × 10⁻³⁴) = 1.025 × 10¹⁰ m⁻¹ = 1.025 Å⁻¹. Thus κ a = 5.125, sinh(5.125) = 84.1, and {{num:eq:tunnel}} gives T = [1 + 25 × 84.1² / (4 × 1 × 4)]⁻¹ = 9.0 × 10⁻⁵. Widening the gap by just 1 Å (to a = 6 Å) increases 2 κ a by 2.05, dropping T by exp(−2.05) = 0.129 — almost an order of magnitude for a single atomic step.
4. Gamow WKB α-decay: An α-particle (Z₁ = 2) escaping a daughter thorium-234 nucleus (Z₂ = 90) with kinetic energy E = 4.27 MeV tunnels from nuclear radius R ≈ 9 fm out to the classical turning point b = Z₁ Z₂ e² / (4 π ε₀ E) = 60.7 fm. Evaluating the Coulomb integral {{num:eq:wkb-tunnel}} yields 2 γ ≈ 89.2, giving a per-collision tunneling probability exp(−89.2) ≈ 1.8 × 10⁻³⁹. Multiplied by an assault frequency v / (2 R) ≈ 10²¹ s⁻¹, this yields a lifetime of order 10¹⁷ s ≈ 4.5 billion years — explaining why uranium-238 still survives in Earth's crust while polonium-212 (E = 8.95 MeV, 2 γ ≈ 36) decays in 0.3 microseconds.
5. Finite-difference harmonic oscillator: Discretizing {{num:eq:tise}} with m = ħ = ω = 1 on N = 400 grid points across [−8, 8] (Δx = 0.04) and bisecting with Sturm's sign-change count yields E₀ = 0.499 95, E₁ = 1.499 75, E₂ = 2.499 35, E₃ = 3.498 76, matching (n + ½) with O(Δx²) truncation error.
:::

## Heisenberg's 1925 reinterpretation and matrix mechanics {#sec:umdeutung}

Six months before Schrödinger published his wave equation, Werner Heisenberg constructed a complete, self-consistent quantum mechanics by discarding unobservable electron orbits entirely. His guiding empirical clue was the Ritz combination principle (1908): spectral frequencies always combine by cancelling an intermediate index,

ω_{nm} = ω_{nk} + ω_{km}.

Classically, a periodic coordinate x(t) expands as a Fourier series x(t) = Σ_α a_α exp(i α ω t), whose product x(t) y(t) preserves the harmonic structure because α ω + β ω = (α + β) ω. When Heisenberg replaced the single-index harmonics α ω with observable two-index transition frequencies ω_{nk} and amplitudes X_{nk}, the naive component-by-component product failed to match Ritz's rule. Only by demanding that the second index of the first factor match the first index of the second factor did the frequencies add cleanly:

ω_{nk} + ω_{km} = ω_{nm}   ⟹   (X Y)_{nm} = Σ_k X_{nk} Y_{km}.  {#eq:matrix-mult}

As Max Born recognized within days, {{num:eq:matrix-mult}} is precisely matrix multiplication—and in general X Y ≠ Y X.

::: proof Zero-point energy from Heisenberg's quantum condition alone
To fix the overall scale of Planck's constant h in {{num:eq:matrix-mult}}, Heisenberg took the Bohr–Sommerfeld phase-space integral ∮ p dx = 2 π m ∫_0^T ẋ² dt = n h, expanded ẋ(t) = Σ_α i α ω a_α exp(i α ω t), and integrated over one period using orthogonality to get 2 π m Σ_α α ω |a_α|² = n ħ. Differentiating with respect to n and replacing the classical derivative ∂/∂n by the finite difference between adjacent stationary states (the Born–Kramers correspondence rule) yields the Thomas–Reiche–Kuhn / Heisenberg quantum condition:

(2 m / ħ) Σ_k ω_{kn} |x_{kn}|² = 1   (equivalently, [x̂, p̂]_{nn} = i ħ).  {#eq:trk-rule}

Apply this directly to the harmonic oscillator equation of motion ẍ + ω₀² x = 0, where −ω_{nk}² x_{nk} + ω₀² x_{nk} = 0 forces every nonzero transition amplitude to connect strictly adjacent levels (selection rule k = n ± 1) with constant spacing ω_{n+1, n} = ω₀ and ω_{n−1, n} = −ω₀. Plugging these two surviving terms into {{num:eq:trk-rule}} gives the exact recursion relation:

(2 m ω₀ / ħ) (|x_{n+1, n}|² − |x_{n, n−1}|²) = 1.

Assuming a lowest ground state n = 0 with no downward transition (x_{0, −1} = 0) gives |x_{1, 0}|² = ħ / (2 m ω₀), and by induction

|x_{n+1, n}|² = (n + 1) ħ / (2 m ω₀).

Now evaluate the diagonal energy matrix element E_n = (½ m (ẋ² + ω₀² x²))_nn using the matrix product rule {{num:eq:matrix-mult}} (where ẋ_nk = i ω_nk x_nk):

(x²)_{nn} = |x_{n+1, n}|² + |x_{n, n−1}|²,   (ẋ²)_{nn} = ω₀² (|x_{n+1, n}|² + |x_{n, n−1}|²).

Adding kinetic and potential terms and substituting the recursion solution yields

E_n = m ω₀² (|x_{n+1, n}|² + |x_{n, n−1}|²) = m ω₀² · [((n + 1) + n) ħ / (2 m ω₀)] = (n + ½) ħ ω₀.

Without a single wavefunction or differential operator, non-commuting transition amplitudes alone force the exact zero-point floor E₀ = ½ ħ ω₀ and reproduce the entire harmonic ladder. Adding a cubic or quartic term λ x⁴ turns the algebraic recursion into the full nonlinear matrix problem Heisenberg tackled in 1925.
:::

::: figure umdeutung-phase
{{svg:qm12.anharmonic_phase}}
Phase-space trajectory of the quartic anharmonic oscillator (λ = 6) compared with the harmonic limit (λ = 0), whose higher harmonics drove Heisenberg's 1925 reinterpretation of kinematics into matrix multiplication.
:::

::: sim
`worlds/general/HARMONIC_WELL_LEVELS.scene` evolves the real and imaginary components of ψ from Schrödinger's field Lagrangian density and recovers the level spacings E_n / ħ = (n + ½) ω directly from the Fourier spectrum of the trajectory. General pure-Python unitary wavepacket evolution lives in `simulation/solvers/quantum.py` (`QuantumWave1D` Crank–Nicolson, `QuantumWave2D` Peaceman–Rachford ADI, norm drift < 10⁻¹³), and exact Sturm–Liouville eigenvalue extraction lives in `simulation/solvers/eigen_solver.py` (`EigenSolver1D`). Empirical benchmarks reside in `DAVISSON_GERMER_1927` and `TONOMURA_1989` (`simulation/datasets/electron_waves.py`).
:::

Wave mechanics and matrix mechanics—built six months apart from opposite philosophies—proved mathematically equivalent in Schrödinger's 1926 paper: both turn observables into non-commuting operators obeying [x̂, p̂] = i ħ, conserve probability identically, and yield the exact zero-point ladder E_n = (n + ½) ħ ω. One-dimensional wells and free packets establish the grammar. The decisive empirical test sits in three dimensions: the spectrum of hydrogen, its fine structure, its splitting in electric and magnetic fields, and the puzzle of two-electron helium. Chapter 34 puts the new wave equation to work on the atom itself.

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
