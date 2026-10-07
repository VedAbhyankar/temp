### The question

Two double pendulums, each two 1 kg bobs on two massless 1 m rods, hang from one point in the Earth's real pull. Both are let go at rest with both rods at 120° from straight down; the twin's upper rod starts 10⁻⁹ rad further round, a billionth of a radian, about the width of an atom at the end of a metre. How long do they move as one?

### The calculator's answer

No closed form follows a double pendulum at 120°: its equations of motion, written once from L = T − U by Tier 10's engine, have no solution in known functions there. What theory gives is the rate of parting. A small separation δ between two nearby states of a chaotic motion grows on average as δ₀ e^(λt), λ the largest Lyapunov exponent. Benettin's method, run on this pendulum in the engine's test, reads λ = 1.27 s⁻¹ at 5 ms; the separation reaches the size of the motion, 1 rad, after ln(1/10⁻⁹)/λ = 20.723/λ ≈ 16 s. Released at 10° the same pendulum is regular and its λ is near zero.

### In the scene

The Pendulum is the catalogue's double pendulum, coordinates θ₁ and θ₂, each angle from straight down; the Twin is its copy, added by `add_twin` with θ₁ larger by 10⁻⁹ rad. Both are stepped by RK4 at 10 ms on the scene's clock, and the Pendulum also by a shadow run at 5 ms, whose difference from the main run gives Richardson's estimate of the truncation (A10.10). The scene stops at 18 s.

### Look

At t = 0 s, both at θ₁ = θ₂ = 2.0943951 rad (120°), at rest. H = 14.7303360 J for the Pendulum, 1.7 × 10⁻⁸ J more for the Twin, the energy of its upper bob lifted by the extra 10⁻⁹ rad: m g ℓ sin 120° × 2 × 10⁻⁹ = 1.7 × 10⁻⁸ J. The separation of the two phase states is 1 × 10⁻⁹.

At t = 2 s, both at θ₁ = −1.909093 rad, swung through the bottom and up the other side; the separation is 1.22 × 10⁻⁸, twelve times its start.

At t = 5 s, θ₁ = −2.082055 rad; the separation is 1.64 × 10⁻⁷. From 2 s to 5 s it grew by 13.4, a rate of ln(13.4)/3 = 0.87 s⁻¹ over that stretch.

At t = 10 s, θ₁ = 3.203613 rad for the Pendulum and 3.203562 rad for the Twin: the lower bob has gone over the top. The separation is 3.77 × 10⁻⁴. From 2 s to 10 s it grew by 30 784, an average rate of ln(30 784)/8 = 1.29 s⁻¹: the Lyapunov exponent, read from the run.

At t = 14 s, θ₂ = 23.94 rad and 24.04 rad: the lower rods have turned round almost four times, and the twins are 0.42 apart.

At t = 15 s, the separation is 1.04: the twins have parted by the size of the motion, the horizon. 20.723/1.29 s⁻¹ = 16.1 s predicted it within a second.

At t = 18 s, the separation is 14.2. θ₂ = 19.58 rad for one and 17.63 rad for the other, its rate +10.2 rad/s against −9.0 rad/s: two motions with nothing in common.

### What it shows

Determinism and predictability part company. Both pendulums obey the same L and equal starts give equal runs (A0.4); a twin with no offset never parts (the engine's test). A difference of 10⁻⁹ rad grows about e^1.29 = 3.6 times a second, so each factor of ten in the start's precision buys 1.8 s more of prediction: knowing the start to 10⁻¹⁸ rad, beyond any measurement, would give only 32 s. The run's own truncation estimate grows the same way: Richardson's estimate of θ₁ is 2.2 × 10⁻⁷ rad at 2 s, 0.0024 rad at 10 s and 0.55 rad at 12 s. Each run is an exact motion of the 10 ms map, and the twins' separation, a difference of two runs of one map, measures how that map spreads nearby states; its rate tends to the flow's λ as the step shrinks (the engine's test at 5 ms read 1.27 s⁻¹). H drifts by −0.0013 J in 14 s under RK4, which keeps no band (HAMILTONIAN_KEPT).

### Try

Change the twin's offset to 10⁻⁶ rad: the parting comes 3 × ln 10/1.29 = 5.4 s sooner, near 10 s. Release both at 10° (θ₁ = θ₂ = 0.1745 rad): the separation stays near 10⁻⁹, growing at most in proportion to the time, and the motion stays regular. Step at 5 ms: the twins part near the same moment, and the truncation estimate shrinks sixteen-fold.

### Build it yourself

```python
scene.set_step_size(decimal("0.01", SECOND))
start = ([Quantity(math.radians(120.0))] * 2, [0.0 * (DIMENSIONLESS / SECOND)] * 2)
scene.add_lagrangian_system("Pendulum", "double pendulum", start)
scene.set_system_integrator("Pendulum", "rk4")
scene.add_twin("Twin", "Pendulum", "theta_1", 1e-9)
scene.stop_at_time(decimal("18", SECOND))
```

### Sources

MIT 8.09 (Fall 2014), Chapter 7, chaos and nonlinear dynamics; G. Benettin, L. Galgani, A. Giorgilli and J.-M. Strelcyn, *Meccanica* 15, 9 (1980); T. Shinbrot, C. Grebogi, J. Wisdom and J. A. Yorke, "Chaos in a double pendulum", *Am. J. Phys.* 60, 491 (1992), whose measured exponent for their apparatus, 7.5 ± 1.5 s⁻¹, belongs to arms of other sizes (D10.8).
