### The question

On 10 June 2000 London's Millennium Bridge opened to a crowd, and as the crowd on the south span grew, the span began to sway sideways, enough that people held the rails. The span's sideways mode is at 0.80 Hz, damped to 0.6 to 0.8% of critical (Dallard et al. 2001, pp. 21 and 33). Nothing outside pushed it. How does a crowd that grows past a number make a small sway grow, and what does the run show as it happens?

### The calculator's answer

Each walker's push on the deck is F cos θ, and its phase is pulled by the deck's acceleration: θ' = ω − β y'' cos θ (A9.29; Abdulrehem and Ott, arXiv:0809.0358, eq. 2). While the walkers' phases are spread at random, their pushes cancel, and the deck's own damping wins. Once enough walkers fall into step, their pushes add, the order parameter r = |mean of e^(iθ)| rises, and the deck's sway grows at its own frequency.

The critical crowd is N_c = 63.5 walkers at 0.6% damping (eqs. 20 and 23). The dashpot model of Dallard et al. (p. 28), N_L = 8πfMζ/c_w with c_w = 300 N s/m, gives 64.34. The two agree within 1.3%: the dashpot is the phase model averaged over its walkers' frequencies.

At saturation the order parameter is r = 1 − N_c/N, which at the opening day's 648 walkers is 0.90 (eq. 26). That is a closed form, and the run tests it.

The reduction holds only while β |y''| stays below ω̄. That is a bound on the deck's amplitude: |y''| = Ω² A, so A < ω̄/(βΩ²) = 0.114 m. Past that the phase reduction is not a model of the walkers, and the Scene refuses the run (A9.29).

### In the scene

One deck, the south span's first lateral mode: 160 t on a spring of 4.0426 × 10⁶ N/m (0.80 Hz) and a dashpot of 2 × 0.006 × M × ω = 9 651 kg/s, started 1 cm to the side at rest and stepped every 10 ms by velocity Verlet.

Walkers step on at 5 a second from t = 0. Walker i steps on at i/5 s, so the crowd is 5t + 1 at time t, and 648 is the opening day's upper density (1.5 per m² on 108 m by 4 m, p. 20). Their frequencies are drawn from a Lorentzian of half-width 0.072 Ω (seed 1). Each pushes with 25 N and couples with β = 1.75 s/m; those constants are the Eckhardt et al. figures as Abdulrehem and Ott write them, order-of-magnitude values.

The run stops at 80 s, with 401 walkers on. The bound of section 2 is crossed between 90 s and 100 s, so the run is kept clear of it.

### Look

At t = 10 s, 51 walkers are on. The sway is 7.35 mm and the order is r = 0.12, the value for random phases. The critical crowd of 63.5 is not reached.

At t = 20 s, 101 walkers are on and the sway is 7.42 mm. The order is r = 0.16. Above 63.5 the coherent push should grow the sway, but the walkers' phases have not yet fallen into step, and the growth has not begun to show.

At t = 40 s, 201 walkers are on: the sway is 14.6 mm and r = 0.37. The sway has doubled from its level at 20 s.

At t = 60 s, 301 walkers are on: the sway is 40.4 mm and r = 0.66. The sway and the order have risen together.

At t = 80 s, 401 walkers are on: the sway is 87.1 mm and r = 0.85. The sway is now near the 0.114 m bound.

At t = 90 s, 451 walkers are on: the sway is 112.5 mm and r = 0.88. Just beyond this, between 90 and 100 s, the sway reaches the bound, and the run is refused as the reduction stops holding.

### Evidence

No row of the evidence panel sets a number beside a measurement, because Dallard et al. print no measured N_L. Dallard et al. report that the movement built up while the crowd was on the span and died down when people stopped walking (p. 21). The run reproduces that order of events: the sway grows with the crowd, and its growth follows the order.

### What it shows

Synchrony is the mechanism. A walker's step, on its own, is a small push. A crowd whose steps fall into step with the sway pushes it as one, and the sway's growth accelerates with the order. Two closed forms hold on the run: the threshold near 64 walkers, and the saturated order 1 − N_c/N, which the run has not yet reached and the reduction limits.

The model's breakdown is part of what it shows. At the bound the phase reduction stops holding. The Scene refuses to go past it, and the run says so. The run's sway stays below the bound until the last step it is shown at, and the mechanism beyond the bound is not in the model.

### Try

Set the rate to 10 a second and the crowd passes 64 at 6.4 s instead of 12.7 s, with the bound reached sooner. Set it to 2 a second and the crowd is still below 64 at 30 s, when the sway is still near its start.

Set the damping to 0.8%: N_c rises to 84.7, which the crowd of 5 a second passes at 16.9 s instead of 12.7 s.

Give the walkers a mean 25% above the deck's frequency (µ̃ = 0.25): the closed form's threshold rises to 716, an extrapolation of the paper's formula beyond its small-µ̃ range, and the 648 walkers of the opening day no longer pass it.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
deck = _deck(scene, "South span", "0", mass, stiffness, 2 * damping_ratio * mass * omega, None, None,
             decimal("0.01", METRE))  # fmt: skip
scene.add_walkers("Walkers", deck.id, 648, decimal(str(omega), PER_SECOND),
                  decimal(str(0.072 * omega), PER_SECOND), decimal("25", NEWTON),
                  decimal("1.75", SECOND / METRE), seed=1, arrival=decimal("5", PER_SECOND))  # fmt: skip
scene.stop_at_time(decimal("80", SECOND))
```

`_deck` adds the body, its spring and its dashpot to a fixed point 1 m to its left. The frequency, mass and damping are read from the OSCILLATORS dataset by their pages; the walkers' constants are the preset's own.

### Sources

P. Dallard et al., "The London Millennium Footbridge", The Structural Engineer 79(22), 17–33 (2001): pp. 20 (the opening day's density), 21 (the movement and the damping), 27–28 (the walkers' force and N_L), 33 (Table 3). J. Abdulrehem and E. Ott, arXiv:0809.0358 (2008), secs. II–III, eqs. 2, 19–26. Eckhardt et al., Phys. Rev. E 75, 021110 (2007), as Abdulrehem and Ott write it. S. H. Strogatz et al., Nature 438, 43 (2005), abstract only. MIT 8.03 (Walter Lewin), Lecture 2.
