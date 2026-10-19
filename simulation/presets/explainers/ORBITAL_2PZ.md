# The 2p_z cloud: two lobes along the z axis, a node on the plane z = 0

### The question

The radial function of the 2p level is a single curve, the same for every p state. Where in space is the electron of 2p_z found, and why does a p state have two lobes along an axis?

### The calculator's answer

The real 2p_z state is psi = R_21(r) cos(theta), with R_21 = (1/(2 sqrt(6))) r e^(-r/2) in bohr units. Its angular part cos(theta) changes sign on the plane z = 0, so the density |psi|^2 is zero there and has two equal lobes, one on each side of the nucleus along the z axis (Condon and Shortley 1935, chapter 3). The mean radius is 5 a0.

### In the scene

The scene holds one body at rest, Hydrogen, 2p_z cloud, and stops after one second. The sandbox draws |psi|^2 on the xz-plane through the nucleus, with the lobes above and below the nucleus.

### Look

The level: -0.125000000 hartree, the run's ratio to the ground state 0.250000000, against -1/8 exactly.

The density on the axis: 0.0036594 bohr^-3 at z = 1 a0, 0.0053848 bohr^-3 at z = 2 a0, 0.0029150 bohr^-3 at z = 4 a0. The lobe's largest value of these three is at z = 2 a0.

The density on the plane z = 0: 6.7e-36 bohr^-3 at x = 1 a0, zero to the precision of the binary64 numbers (the angular harmonic is cos(pi/2) = 6e-17 on the plane).

The density at the origin's neighbour, z = 1e-4 a0: 9.9e-11 bohr^-3, which is the r^2 fall of a p state at the nucleus.

The mean radius: 5.0000000000 a0, against 5 a0. The difference is -7.8e-12 a0, and the Richardson estimate from h and h/2 is 2.9e-11 a0 (A14b.11).

Radial nodes: 0, since n - l - 1 = 0. Angular nodes: 1, the plane z = 0. The circle of radius 1.5 a0 in the xz-plane crosses the sign change of cos(theta) twice, at its top and its bottom.

### What it shows

A p state has angular momentum one unit, so its wave function is odd under reflection through the plane z = 0 and must vanish there. The two lobes are the two halves of that odd function. The density is the square, so the lobes are equal, and the state is found on the axis more often than on the plane, because the lobes lie where the radial factor is large.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, 2p_z cloud", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
