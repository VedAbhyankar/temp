# A wave packet in the scene spreads as the square root of 1 + (t/t_s)^2

### The question

A free electron packet of width sigma_0 = 1 nm, at rest, is put into the scene as a wave function on a grid of 512 points with spacing 0.1 nm. Its Crank–Nicolson steps run on the scene's clock. How wide is the packet at each time, and does the scene's wave agree with the closed form sigma(t) = sigma_0 sqrt(1 + (hbar t / 2 m sigma_0^2)^2)?

### The calculator's answer

The spreading time t_s = 2 m sigma_0^2 / hbar is 1.7276 × 10⁻¹⁴ s (about 17 fs). At t = t_s the closed form gives sqrt(2) sigma_0 = 1.414214 nm, and at t = 2 t_s it gives sqrt(5) sigma_0 = 2.236068 nm (A14a.2 for the evolution, A14a.1 for the norm).

The grid is not the continuum. Its dispersion is E(k) = (hbar²/m h²)(1 − cos kh), and the packet's width follows from that energy. Computed from E(k) on the grid, the lattice's width at 2 t_s is 2.233834 nm, 1.0 × 10⁻³ below the closed form.

### In the scene

The step is t_s / 100, so 200 steps reach 2 t_s; each step is a Crank–Nicolson step taken on the scene's clock, and each carries its l2 radius (A14a.13). The norm's probability at 2 t_s lies in [0.999999999999207, 1.000000000000758] (A14a.2).

### Look

Against the closed form, the scene's width is low by these relative amounts: −2.5 × 10⁻⁴ at 0.5 t_s, −6.4 × 10⁻⁴ at t_s, −8.8 × 10⁻⁴ at 1.5 t_s, and −1.02 × 10⁻³ at 2 t_s. The lattice's own width, from E(k), is lower by the same amounts to within 3 × 10⁻⁵, so the grid's dispersion explains the gap.

At 2 t_s the run at t_s / 100 is 1.8 × 10⁻⁵ below the lattice width; at t_s / 200 it is 4.6 × 10⁻⁶ below. The ratio of the two gaps is 4.0, so the time error is second order in dt. Its Richardson extrapolation lies 3.6 × 10⁻⁹ relative from the lattice width. The gap of the t_s / 200 run to the lattice, 1.03 × 10⁻¹⁴ m, is one estimated standard uncertainty, that is the run's own time error.

### What it shows

A packet spreads at a rate set by hbar / (2 m sigma_0): the heavier the particle, or the wider the packet, the slower it spreads. The width is flat while t is well below t_s and grows linearly once t is well above it. The scene's wave agrees with the grid's own lattice width to its time error, and the closed form's 0.1 per cent is the grid's dispersion at a spacing of a tenth of sigma_0.

### Build it yourself

Add a wave function "electron" with the electron's mass, the origin at -25.55 nm, the spacing 0.1 nm, 512 points and the step t_s / 100. Start a packet at the origin with width 1 nm and zero momentum. Set the scene's step to the same t_s / 100, and stop at 2 t_s. Then step the scene and read the wave with wave_reading, comparing its spread_place with the closed form, or with lattice.lattice_packet_width at the same spacing.
