**The question.** Troy Shinbrot, Celso Grebogi, Jack Wisdom and James Yorke built two machined double pendulums, let them go again and again from about 140° and 170°, read the angles from strobe photographs at 25 frames a second, and fitted the separation of two releases to e^(λt). Their average over ten pairs of trials is λ = 7.5 ± 1.5 s⁻¹ (Am. J. Phys. 60, 491, 1992, section V, the uncertainty a standard error of a weighted average). Their own computation of an idealized model at the apparatus's moments of inertia gives 7.9 ± 0.4 s⁻¹. How fast do two releases of the engine's double pendulum part from the angles of their first trial?

**The calculator's answer.** No closed form follows a double pendulum from 141.7° and 169.8°. Theory gives the rate of parting: a separation δ₀ between two nearby states of a chaotic motion grows on average as δ₀ e^(λt), λ the largest Lyapunov exponent, and the separation reaches the size of the motion at ln(1/δ₀)/λ. The catalogue's double pendulum is two equal point bobs on two equal massless rods, in the Earth's real pull. Shinbrot's arms are aluminium bars of 11 in and 8.5 in with steel axles; the moments of inertia he calculated "after measuring the appropriate masses and lengths" are not printed (docs/sources/TO_READ.md, D10.8), so the scene takes the inner arm's 11 in = 0.2794 m for both rods and the point bobs for the bars. Its small-swing frequency is √(g/L) = √(9.8202/0.2794) = 5.929 rad/s.

**In the scene.** The **Pendulum** is the catalogue's double pendulum with rods of 0.2794 m, let go at rest at θ₁ = 141.7° = 2.47313 rad and θ₂ = 169.8° = 2.96357 rad, the angles of the paper's Appendix C, trial 1. The **Twin** is its copy with θ₁ larger by 10⁻⁹ rad (`add_twin`). Both are stepped by RK4 every 1 ms and the Pendulum also by a shadow run at 0.5 ms for Richardson's estimate (A10.10); at 2 ms the fitted λ reads 2.631 s⁻¹, at 1 ms 2.6213 s⁻¹ and at 0.5 ms 2.6210 s⁻¹, so the step does not touch it. The scene stops at 5 s. The Evidence panel fits ln(separation) in time by least squares over the stretch where the separation lies between 10⁻⁸ and 10⁻² (`growth_rate` in `simulation/presets/tier10_history.py`) and sets the rate beside the paper's two figures.

**Look.**

*t = 0.* Both at θ₁ = 2.47313 rad, θ₂ = 2.96357 rad, at rest. The separation of the two phase states is 10⁻⁹.

*t = 1.* θ₁ = −2.951183 rad, θ₂ = −4.791536 rad: both rods have swung through the bottom and over the top. The separation is 1.1355 × 10⁻⁸, eleven times its start.

*t = 2.* θ₁ = −9.274738 rad, θ₂ = −13.885473 rad. The separation is 1.9163 × 10⁻⁷. From 1 s to 2 s it grew by 16.9, e^2.83.

*t = 3.* θ₁ = −3.451169 rad for the Pendulum and −3.451168 rad for the Twin. The separation is 3.8024 × 10⁻⁶.

*t = 4.* θ₂ = −20.92467 rad and −20.92465 rad. The separation is 3.1807 × 10⁻⁵.

*t = 5.* The separation is 5.4331 × 10⁻⁴; θ₂ = −29.13231 rad for the Pendulum and −29.13273 rad for the Twin, 4.2 × 10⁻⁴ rad apart. From 1 s to 5 s the separation grew by 47 850, e^10.78, an average of 2.69 s⁻¹. The fit over 10⁻⁸ to 10⁻² reads λ = 2.62125 s⁻¹; the stretches 10⁻⁷ to 10⁻³ and 10⁻⁸ to 10⁻⁴ read 2.32 and 2.68 s⁻¹, since a chaotic motion stretches unevenly. Richardson's estimate of θ₂ is 9 × 10⁻⁵ rad at 5 s, below the separation 5.4 × 10⁻⁴.

The Evidence panel reads the engine's 2.62 s⁻¹ against Shinbrot's measured 7.5 ± 1.5 s⁻¹: 3.25 standard errors below it, in tension (between 3σ and 5σ). Against his simulation's 7.9 s⁻¹ it reads undecided, since the figure is a computation printed with no entry for an uncertainty.

**What it shows.** Determinism and predictability part company in this pendulum as in the 120° pair of [Twin double pendulums part](preset:DOUBLE_PENDULUM_TWINS): a start known to 10⁻⁹ rad is lost after ln(10⁹)/2.62 = 7.9 s. The measured exponent belongs to a different pendulum. Equal point bobs on equal rods of 0.2794 m part at 2.62 s⁻¹. The bars of the apparatus have another shape and another frequency scale, and the paper's moments of inertia would fix them. The comparison sets two different machines side by side, and the verdict "in tension" reports that the machines differ. Reading the engine's λ for the apparatus needs a pendulum of two physical bars, a catalogue entry the engine does not yet hold. The data are statistical: the paper's average has a standard error of 1.5 s⁻¹, and the labels in the panel say so.

**Try.** Change the rods to 0.2 m (`{"length": decimal("0.2", METRE)}`): λ scales as √(g/L) for a fixed shape, so it rises by √(0.2794/0.2) = 1.18 times, near 3.1 s⁻¹. Release both at 10°: the motion is regular and the separation stays near 10⁻⁹. Offset the twin by 10⁻⁶ rad: the parting comes 3 ln 10/2.62 = 2.6 s sooner.

**Build it yourself.**

```python
scene.set_step_size(decimal("0.001", SECOND))
start = ([Quantity(math.radians(141.7)), Quantity(math.radians(169.8))], [0.0 * (DIMENSIONLESS / SECOND)] * 2)
scene.add_lagrangian_system("Pendulum", "double pendulum", start, {"length": decimal("0.2794", METRE)})
scene.set_system_integrator("Pendulum", "rk4")
scene.add_twin("Twin", "Pendulum", "theta_1", 1e-9)
scene.stop_at_time(decimal("5", SECOND))
```

**Sources.** T. Shinbrot, C. Grebogi, J. Wisdom and J. A. Yorke, "Chaos in a double pendulum", American Journal of Physics 60, 491-499 (1992), doi 10.1119/1.16860, section V and Table I, Appendix A for the plans and Appendix C for the first trial (`datasets/chaos.py`); G. Benettin, L. Galgani, A. Giorgilli and J.-M. Strelcyn, Meccanica 15, 9 (1980); MIT 8.09 (Fall 2014), Chapter 7.
