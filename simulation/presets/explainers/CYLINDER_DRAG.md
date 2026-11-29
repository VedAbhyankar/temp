### The question

A solid cylinder a quarter of the channel's height across sits in the channel of 13a.3, at Reynolds number 1. What drag per unit length does the fluid put on it, and how does that compare with Lamb's formula for a cylinder in an unbounded flow?

### The calculator's answer

Lamb's formula, C_D = 8 pi / (Re (1/2 - gamma - ln(Re / 8))), gives 12.55 at Re 1 (gamma from its series, to 1e-14). That is the drag of a cylinder in an infinite fluid. This channel is not infinite: the cylinder fills a quarter of its height, so the walls dominate. The run's C_D is 68.49, about 5.5 times Lamb's value. The formula does not judge this run, and the preset does not test it.

### In the scene

The channel is one metre high and eight diameters long, on 16 places across and 32 along, cells of 0.0625 m. The cylinder has diameter 0.25 m and centre a quarter of the way along. Its cells are masked solid where their centre lies inside the disc: 12 cells, a diameter 2.3 % below the true one (A13a.5.1). The body force is 1 m/s², the viscosity follows from Re = U D / nu with U = 1 / (12 nu) = 0.5774 m/s, so nu = 0.1443 m²/s.

The drag is the momentum balance on a box from one diameter upstream of the centre to 2.5 diameters downstream: the body force on the fluid in the box, less the momentum flux and normal stress through its planes and the shear through the walls. Two boxes give 68.49 and 69.06, a spread of 0.8 per cent. The pressure solve is conjugate gradient to a residual of 1e-6 per second, and the divergence after each step is at that residual (10^-6 s^-1).

### Look

The flow reaches the steady criterion of 1e-4 m/s² at t = 0.751 s, after 222 steps of 0.0034 s. Before that the drag is still changing, so the value is read after the criterion is met.

At t = 2.0 s, the last Scene reading, the rate of change of a face velocity is 4.3 × 10^-7 m/s², and C_D = 68.49.

### What it shows

Walls raise the drag. The same cylinder at a blockage of 1/8 (the preset CYLINDER_BLOCKAGE_EIGHTH) gives 36.27, about half, and the trend with blockage is the walls' effect. The value at zero blockage is not read from these runs: the sweep has three blockages, and a polynomial through them is an illustration only (A13a.5.7). The staircase at four places per diameter is a coarse body; the grid's limit is not measured here (A13a.5.6).

Lamb's formula is a truncation, and its model error is a part of the comparison. It is the first term of the expansion in 1 / ln(1 / Re) of the unbounded flow's drag (Lamb 1945, pp. 602 to 616; the matched expansions of Kaplun 1957 and Proudman and Pearson 1957 give the terms after it). At Re = 1 the first omitted term is not entered: the search of 2026-11-14 reached neither paper, so its size is to read (docs/project/sources/TO_READ.md), and the model error is stated as undecided and not as zero. What the text does fix is the formula's breakdown, C_D positive only below Re = 8 exp(1/2 − γ) = 7.4, so at Re = 5 the logarithm is 0.55 and the first term alone is large against the series' own spacing (labelled estimate). Until the next term is read, no comparison of this run with Lamb's value is decided in σ.

### Try

Change the diameter to 0.125 m (blockage 1/8) and compare. Change the Reynolds number to 0.5, 2 or 5 with the other presets in this family and read the drag each time.

### Build it yourself

Call scene.add_flow("name", kind="cylinder", n=16, Re=1.0, diameter=0.25), then scene.stop_at_time(...), and read the flow's drag_coefficient().
