### The question

After the sway of June 2000 the bridge was closed and retrofitted with dampers. Dallard et al. (2001, p. 21 and the synopsis) gave its design aim as damping "in excess of 20% of critical", against the 0.6 to 0.8% measured before. Does that damping stop the same crowd from swaying the span?

### The calculator's answer

A walker crowd feeds the sway through its phases (A9.29), and the damping the dampers add is an ordinary dashpot in parallel. The threshold is linear in the damping. The critical crowd of the phase model (Abdulrehem and Ott, arXiv:0809.0358, eq. 20) is N_c = 63.5 at 0.6%, so at 20%:

N_c = 63.5 × (20 / 0.6) = 2117 walkers.

The dashpot form of Dallard et al. (p. 28), N_L = 8πfMζ/c_w, gives 2144 at 20%. The two agree within 1.3%, as they do at 0.6%.

The opening-day crowd is 648 at most (1.5 per m² on 108 m by 4 m, p. 20). At 20% damping the opening-day crowd is about a third of the threshold, and the walkers' order should stay at the level random phases give.

### In the scene

The same south span as the crowd that grows: 160 t on a spring of 4.0426 × 10⁶ N/m (0.80 Hz), started 1 cm aside at rest, stepped every 10 ms by velocity Verlet. Its dashpot is 2 × 0.20 × M × ω = 321 696 kg/s, the total damping at 20% of critical. The dampers are the whole of it: no separate damper body is modelled.

The walkers are the same as the crowd that grows: they step on at 5 a second from t = 0, walker i at i/5 s, toward 648, with frequencies from a Lorentzian of half-width 0.072 Ω (seed 1), 25 N and β = 1.75 s/m. The run stops at 80 s, the same time as the crowd that grows, so the two can be compared at the same crowd.

### Look

At t = 80 s, 401 walkers are on. The sway is 0.378 mm, from a start of 10 mm: it has died away. The order is r = 0.059, which is about 1/√401 = 0.050, the value for random phases.

The same crowd on the span at 0.6% damping has a sway of 87.1 mm at 80 s and an order of 0.85 (the crowd that grows). The damping alone, not the crowd, separates the two runs.

### Evidence

Dallard et al. print no measured critical crowd for the retrofitted span, and the design aim of 20% is a figure from the synopsis, not a measurement. The check is the closed form itself: the threshold of 2117 walkers against an opening-day crowd of 648 (the factor is 3.3). The run shows that the crowd of 401 at 80 s, on a span with that damping, does not sway, and the order stays at the random level.

### What it shows

The dampers do not stop the walkers from stepping. They change the threshold: a crowd that synchronised the span at 0.6% damping cannot synchronise it at 20%. The threshold moved from 64 walkers to 2117, a factor of 33, for a factor of 33 in the damping. The retrofit, in the model, works because it raises N_c above the opening crowd, not because it moves the mode's frequency or changes the walkers.

The dashpot form and the phase form agree on the threshold, but only the phase form shows the order parameter: at 20% the order does not rise.

### Try

Set the damping to 0.6% and the same crowd is the crowd that grows. Set it to 2%: N_c = 211 walkers, and the crowd of 401 passes it, with the sway growing and the order rising. Set it to 8%: N_c = 847, and the 648 opening-day walkers no longer pass it.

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

Here `damping_ratio` is `decimal("0.20", DIMENSIONLESS)`, the design aim of Dallard et al.'s synopsis. The frequency and mass are read from the OSCILLATORS dataset by their pages.

### Sources

P. Dallard et al., "The London Millennium Footbridge", The Structural Engineer 79(22), 17–33 (2001): the synopsis (the retrofit's design damping), p. 20 (the opening day's density), p. 21 (the measured damping), p. 28 (N_L), p. 33 (Table 3). J. Abdulrehem and E. Ott, arXiv:0809.0358 (2008), eq. 20. Eckhardt et al., Phys. Rev. E 75, 021110 (2007), as Abdulrehem and Ott write it. MIT 8.03 (Walter Lewin), Lecture 2, damped free oscillations.
