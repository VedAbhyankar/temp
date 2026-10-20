# A wave packet tunnels through a 3 eV barrier: the transmitted share

### The question

A 1 eV electron packet of width 1 nm moves right from 12 nm to the left of a barrier of height 3 eV and width 0.2 nm. What share of the packet passes the barrier, and does the scene's run agree with the plane wave's closed form?

### The calculator's answer

For a plane wave of energy E = 1 eV on the barrier, T = [1 + V_0^2 sinh^2(kappa a) / (4 E (V_0 - E))]^(-1), with kappa = sqrt(2 m (V_0 - E)) / hbar, gives T = 0.180025. The packet has a spread of energies, and its transmission averaged over its momentum distribution is 0.182170. The difference between the two, 0.002145, is the model error that the packet's spread carries (Griffiths, ch. 2; simulation/wave_runs.py).

### In the scene

The grid has 512 points with spacing 0.1 nm, from -25.65 nm, so the barrier's edges at ±0.1 nm fall midway between points (A14a.15). The step is t_s / 500, with 1320 steps to 2.64 t_s, when the packet has passed the barrier. The packet's probability to the right of the barrier, to the left, and inside it, are each a range over the carried radius (A14a.1). The probability of all three sums to 1.000000 (A14a.2).

### Look

The scene gives T = 0.195837 to the right of the barrier, R = 0.804163 to the left, and 0.000000 inside. The norm's probability at the end lies in [0.999999999996138, 1.000000000003542].

The step is not the cause: at t_s / 200 the run gives the same T = 0.195837 to six figures. The engine's own tunnelling run of wave_runs, on its grid of 0.1 nm and step t_s / 500, gives the same value.

Against the closed forms, the run is higher by 0.015812 than the plane wave's 0.180025, and higher by 0.013667 than the packet average's 0.182170. The packet's spread accounts for 0.002145 of the first gap, so the packet average does not agree with the run within its model error. The rest of the gap, about 0.0117, is not yet explained; the most likely cause is the lattice's discrete dispersion, which this preset has not computed, so it is an open disagreement and not a verdict.

### What it shows

Part of the packet passes a barrier it classically cannot cross, and the share depends on the barrier's height, width and the packet's energy through the exponent kappa a. The scene's run shows the share with its norm, so the reader sees that the probabilities add to one. It also shows where a closed form and a run part company: at a grid of 0.1 nm, the lattice's own dispersion is not negligible for a barrier of 0.2 nm.

### Build it yourself

Add a wave function "electron" with the electron's mass, the origin at -25.65 nm, the spacing 0.1 nm, 512 points, the step t_s / 500 and the shape "barrier", with low edge -0.1 nm, high edge 0.1 nm and height 3 eV. Start a packet at -12 nm with width 1 nm and momentum sqrt(2 m E) for E = 1 eV. Set the scene's step to t_s / 500 and stop at 2.64 t_s. Read the probabilities to the right, left and inside the barrier from the wave function's grid, with observables.weight_over.
