# A wave packet tunnels through a 3 eV barrier: the transmitted share

### The question

A 1 eV electron packet of width 1 nm moves right from 12 nm to the left of a barrier of height 3 eV and width 0.2 nm. What share of the packet passes the barrier? The continuum's closed form gives 0.182170, and the grid's run gave a higher share. Which is right, and what does the grid itself change?

### The calculator's answer

For a plane wave of energy 1 eV on the barrier, the continuum's transmission is 0.180025 (Griffiths, chapter 2). The packet has a spread of energies. Averaged over its momentum distribution, the continuum gives 0.1821697521. The grid is not the continuum: its Laplacian gives a plane wave the energy (ħ²/m h²)(1 − cos kh). At the packet's central wave number, kh = 0.512 for h = 0.1 nm, and the gap to the continuum is (kh)²/12, about 2.2 per cent of the energy. The discrete equation's own closed form, found exactly by the recursion of the barrier's sites, averaged over the same packet, gives 0.1958371269. This is the value a run on this grid must match, to its time step's error.

### In the scene

The grid has 512 points with spacing 0.1 nm, from -25.65 nm, so the barrier's edges at ±0.1 nm fall midway between points (A14a.15). The step is t_s / 500, with 1320 steps to 2.64 t_s, when the packet has passed the barrier. The run is saved, as the project keeps a run that takes minutes. Its probabilities to the right of the barrier, to the left, and inside it are each a range over the carried radius (A14a.1).

### Look

The run gives T = 0.1958371214 to the right of the barrier and R = 0.8041628746 to the left. The probability inside the barrier is 3.98 × 10⁻⁹, so the three sum to one. At t_s / 200 the run gives T = 0.1958371213: the two runs differ by 1 × 10⁻¹⁰, so the time step does not move the share.

Against the lattice's closed form, 0.1958371269, the run is lower by 5.5 × 10⁻⁹. Against the continuum's 0.1821697521, the run is higher by 0.0136673748, and the grid explains all of that gap. The packet's own spread is not what separates them.

The residue of −5.5 × 10⁻⁹ is of the order of the probability left inside the barrier, 4.0 × 10⁻⁹. That the two are linked is not yet verified: a longer run would show it.

### What it shows

Part of the packet passes a barrier it classically cannot cross, and the share depends on the barrier's height, width and the packet's energy. The grid changes the share by about 0.014 at this spacing, and the change is a property of the discrete equation: the same share, computed exactly for the discrete equation, agrees with the run to 3 × 10⁻⁸ relative. The continuum's share is the limit as the spacing goes to zero, and its passage is named by the criterion kh.

### Build it yourself

Add a wave function "electron" with the electron's mass, the origin at -25.65 nm, the spacing 0.1 nm, 512 points, the step t_s / 500 and the shape "barrier", with low edge -0.1 nm, high edge 0.1 nm and height 3 eV. Start a packet at -12 nm with width 1 nm and momentum sqrt(2 m E) for E = 1 eV. Set the scene's step to t_s / 500 and stop at 2.64 t_s. Read the probabilities to the right, left and inside the barrier from the wave function's grid, with observables.weight_over. The lattice's closed form is lattice.lattice_packet_transmission with the same spacing, mass and packet.
