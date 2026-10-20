# A wave packet in the scene spreads as the square root of 1 + (t/t_s)^2

### The question

A free electron packet of width sigma_0 = 1 nm, at rest, is put into the scene as a wave function on a grid of 512 points with spacing 0.1 nm. Its Crank–Nicolson steps run on the scene's clock. How wide is the packet at each time, and does the scene's wave agree with the closed form sigma(t) = sigma_0 sqrt(1 + (hbar t / 2 m sigma_0^2)^2)?

### The calculator's answer

The spreading time t_s = 2 m sigma_0^2 / hbar is 1.7276 × 10⁻¹⁴ s (about 17 fs). At t = t_s the closed form gives sqrt(2) sigma_0 = 1.414214 nm, and at t = 2 t_s it gives sqrt(5) sigma_0 = 2.236068 nm (A14a.2 for the evolution, A14a.1 for the norm).

### In the scene

The step is t_s / 100, so 200 steps reach 2 t_s; each step is a Crank–Nicolson step taken on the scene's clock, and each carries its l2 radius (A14a.13). The readings below are the scene's own, taken at the scene's time. The norm's probability at 2 t_s lies in [0.999999999999207, 1.000000000000758], a range of width 1.6 × 10⁻¹² that the reading holds with its radius of 3.75 × 10⁻⁸ (A14a.2).

### Look

At t = 0.5 t_s the scene's width is 1.117750 nm, against the closed form's 1.118034 nm: a relative difference of −2.5 × 10⁻⁴.

At t = t_s it is 1.413315 nm, against 1.414214 nm: −6.4 × 10⁻⁴.

At t = 1.5 t_s it is 1.801189 nm, against 1.802776 nm: −8.8 × 10⁻⁴.

At t = 2 t_s it is 2.233793 nm, against 2.236068 nm: −1.02 × 10⁻³.

The scene's width is low by 0.1 per cent at the last checkpoint, and the error grows with time. The grid spacing of 0.1 nm, a tenth of sigma_0, is the discretisation error the Richardson run of wave_runs measures at the same physics; this preset does not repeat that two-grid check, so the 0.1 per cent is a measured difference, and no error is declared for it.

### What it shows

A packet spreads at a rate set by hbar / (2 m sigma_0): the heavier the particle, or the wider the packet, the slower it spreads. The width is flat while t is well below t_s and grows linearly once t is well above it. The scene's wave agrees with the closed form to a tenth of a per cent over two spreading times, on the grid it runs on.

### Build it yourself

Add a wave function "electron" with the electron's mass, the origin at -25.55 nm, the spacing 0.1 nm, 512 points and the step t_s / 100. Start a packet at the origin with width 1 nm and zero momentum. Set the scene's step to the same t_s / 100, and stop at 2 t_s. Then step the scene and read the wave with wave_reading, comparing its spread_place with the closed form.
