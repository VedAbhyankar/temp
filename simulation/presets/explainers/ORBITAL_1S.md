# The 1s cloud: a sphere, with no node, its density the same in every direction

### The question

The radial run gives each level's radial function alone. What does the electron of the 1s state look like in space, and how far from the nucleus is it found on average?

### The calculator's answer

The 1s state is psi_100 = e^(-r) / sqrt(pi) in bohr units, with |psi|^2 = e^(-2r) / pi. Its density at the nucleus is 1/pi = 0.318310 bohr^-3, and its mean radius is 3/2 a0 (Bethe and Salpeter 1957, section 2).

### In the scene

The scene holds one body at rest, Hydrogen, 1s cloud, and stops after one second. The sandbox draws |psi|^2 on the xz-plane through the nucleus; the cloud is the same in every direction, so the picture is a disc that fades with the distance.

### Look

Every figure is read from the engine's run, the normalised radial function u of level (1, 0), with its Richardson estimate (A14b.11).

The level: -0.499999997 hartree, against -1/2 exactly, an error of 2.9e-9 hartree from the step h = 0.005 bohr.

The density at the nucleus: 0.3182938 bohr^-3, against 1/pi = 0.3183099; the difference 1.6e-5 is the origin's second-order passage (A14b.10).

The density at r = 1 a0 on any axis: 0.0430786 bohr^-3, against e^(-2)/pi = 0.0430785.

The mean radius: 1.5000000084 a0, against 3/2 a0. The difference 8.4e-9 a0 is the grid's error at h, and the Richardson estimate from h and h/2 is 8.4e-9 a0 (A14b.11), so the difference is the estimate itself.

Radial nodes: 0, since n - l - 1 = 0. Angular nodes: 0, since l = 0.

### What it shows

The 1s density has no node, no lobe and no direction, so the radial function is the whole of the state. The mean radius is the first Bohr radius in the average sense: the electron is found, on average, 1.5 a0 from the nucleus. The picture changes for 2p and 3d, where the angular part is not a constant.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, 1s cloud", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
