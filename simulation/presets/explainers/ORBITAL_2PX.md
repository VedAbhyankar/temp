# The 2p_x cloud: the same two lobes, turned onto the x axis

### The question

The 2p_z state has its lobes along z. Turn the axis: is 2p_x the same cloud, and where is its node?

### The calculator's answer

The real 2p_x state is psi = R_21(r) sin(theta) cos(phi), so its angular part is x/r, with its node on the plane x = 0. Its lobes lie along the x axis, and its radial function and mean radius, 5 a0, are those of 2p_z (Condon and Shortley 1935, chapter 3). The three p states differ by a rotation, so they have one energy.

### In the scene

The scene holds one body at rest, Hydrogen, 2p_x cloud, and stops after one second. The sandbox draws |psi|^2 on the xz-plane through the nucleus. The plane cuts the node x = 0 along the z axis, so the picture shows the density falling to zero along the vertical line through the nucleus.

### Look

The level: -0.125000000 hartree, the same as 2p_z, since the rotation changes no energy.

The mean radius: 5.0000000000 a0, against 5 a0, with the same -7.8e-12 a0 difference and 2.9e-11 a0 Richardson estimate as 2p_z.

Radial nodes: 0. Angular nodes: 1, the plane x = 0. The circle of radius 1.5 a0 in the xz-plane crosses the plane x = 0 twice, at its top and its bottom, so the count is 2 crossings, as for 2p_z.

### What it shows

The three p states are one set, turned by the rotation of the axes: the 2p_z lobes lie on z, and the 2p_x lobes lie on x. Each is a real function, so each is drawn in one picture without a phase. The complex states of the same level, with m = plus or minus 1, are the two combinations of 2p_x and 2p_y with a phase e^(i phi).

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, 2p_x cloud", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
