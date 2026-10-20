# The 2p_y cloud: the lobes lie along y, so the xz-plane shows nothing

### The question

Where are the lobes of 2p_y, and why does the xz-plane through the nucleus show no density at all?

### The calculator's answer

The real 2p_y state is psi = R_21(r) sin(theta) sin(phi), so its angular part is y/r. Its lobes lie along the y axis, and its node is the plane y = 0, which is the xz-plane. The xz-plane therefore holds no density, and the picture must be drawn on the yz-plane to show the lobes (Condon and Shortley 1935, chapter 3).

### In the scene

The scene holds one body at rest, Hydrogen, 2p_y cloud, and stops after one second. The sandbox draws the yz-plane through the nucleus, where the two lobes show above and below the nucleus along y.

### Look

The level: -0.125000000 hartree, as for 2p_z and 2p_x.

The mean radius: 5.0000000000 a0, against 5 a0, with the same difference and Richardson estimate as the other p states.

The density on the xz-plane: zero, since the plane is the node y = 0. A circle of radius 1.5 a0 in the xz-plane crosses no sign change of y, so the count there is 0.

Radial nodes: 0. Angular nodes: 1, the plane y = 0.

### What it shows

The angular node is a property of the state; the picture only shows it. Drawn on the wrong plane, the same cloud looks empty, which is why the sandbox asks for the plane with the lobes.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, 2p_y cloud", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
