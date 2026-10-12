### The question

The south span of London's Millennium Bridge is a mode at 0.80 Hz with a modal mass of 160 t and a damping of 0.6 to 0.8% of critical (Dallard et al. 2001, pp. 21 and 33). Walkers on it push sideways in step with the deck. How many must be on it before a sway that starts small grows, and what does a crowd below that number do to a sway already under way?

### The calculator's answer

Below the critical crowd the walkers' push cannot out-run the deck's own damping. The Scene's walkers are phase oscillators (A9.29): each walker's phase is pulled by the deck's acceleration, and the lateral push F cos θ adds up over the crowd. With the phases spread at random, the summed push is small and the deck's own damping wins. The closed form (Abdulrehem and Ott, arXiv:0809.0358, eqs. 20 to 23) puts the critical crowd at N_c = 63.5 for ζ = 0.6%. The dashpot model of Dallard et al. (p. 28), N_L = 8πfMζ/c_w, gives 64.34 with c_w = 300 N s/m; the two agree within 1.3%.

Below N_c the linear sway decays as e^(−ζΩt), with ζΩ = 0.00603 × 5.0265 = 0.0302 per second, an e-folding time of 33 s.

### In the scene

One deck, the south span's first lateral mode: a body of 160 t on a spring of 4.0426 × 10⁶ N/m (0.80 Hz) and a dashpot of 2 × 0.006 × M × ω = 9 651 kg/s, started 1 cm to the side at rest and stepped every 10 ms by velocity Verlet.

Forty walkers stand on it from the start. Their stepping frequencies are drawn from a Lorentzian centred on the deck's frequency with half-width 0.072 Ω (Abdulrehem and Ott's north-span value), from seed 1. Each pushes with a peak force of 25 N and couples to the deck's acceleration with β = 1.75 s/m (Eckhardt et al. 2007, as Abdulrehem and Ott write them). Those two constants are order-of-magnitude figures, not measured here.

### Look

At t = 0 the sway is 10 mm, the walkers' phases are scattered over the circle, and their order r is about 1/√40 = 0.16.

At t = 60 s the sway is 6.49 mm and the order is 0.155. The bare decay alone would have brought the deck to 10 mm × e^(−0.0302 × 60) = 1.6 mm. The sway sits above that envelope because the walkers' random pushes keep stirring the deck; it does not grow.

The order parameter stays at the level that random phases give. Nothing in the crowd falls into step with the deck, so no walker's push adds to another's.

### Evidence

No row of the evidence panel sets a number beside a measurement. The critical crowd of 63.5 is the closed form's value at ζ = 0.6%; the opening-day crowd of 562 to 648 is above it, which the growing preset shows.

### What it shows

Below the critical crowd, a walker crowd is a noise source for the deck, not a driver. Over the minute the run shows, the sway stays at a few millimetres. The run does not show how long it stays there, and the closed form gives no floor.

### Try

Set the crowd to 70 walkers, above N_c = 63.5: the sway grows, as the next preset shows. Set it to 60, just below: the sway still dies, but more slowly than with 40. Keep the 40 and set the damping ratio to 0.8%: N_c rises to 84.7, and the same crowd dies faster.

### Build it yourself

```python
scene.set_axes(2)
scene.set_step_size(decimal("0.01", SECOND))
scene.set_integrator("velocity verlet")
deck = _deck(scene, "South span", "0", mass, stiffness, 2 * damping_ratio * mass * omega, None, None,
             decimal("0.01", METRE))  # fmt: skip
scene.add_walkers("Walkers", deck.id, 40, decimal(str(omega), PER_SECOND),
                  decimal(str(0.072 * omega), PER_SECOND), decimal("25", NEWTON),
                  decimal("1.75", SECOND / METRE), seed=1)  # fmt: skip
scene.stop_at_time(decimal("60", SECOND))
```

`_deck` adds the body, its spring and its dashpot to a fixed point 1 m to its left. The frequency and mass are read from the OSCILLATORS dataset by their pages; the walkers' constants are the preset's own.

### Sources

P. Dallard et al., "The London Millennium Footbridge", The Structural Engineer 79(22), 17–33 (2001): pp. 21, 27–28, 33. J. Abdulrehem and E. Ott, arXiv:0809.0358 (2008), secs. II–III, eqs. 19–23. Eckhardt et al., Phys. Rev. E 75, 021110 (2007), as Abdulrehem and Ott write it. MIT 8.03 (Walter Lewin), Lecture 2, damped free oscillations.
