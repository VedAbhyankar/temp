# The 3d_z2 cloud: two lobes along z and a ring about the middle, its nodes two cones, and no radial node

### The question

A d state has angular momentum two units. Its angular part has more nodes than a p state's, and its level has a radial node of its own. What does 3d_z2 look like, and where are its nodes?

### The calculator's answer

The real 3d_z2 state is psi = R_32(r) (3 cos^2(theta) - 1) / 2 times a normalisation, in bohr units. Its angular part vanishes where cos^2(theta) = 1/3, that is at theta = 54.7 degrees and 125.3 degrees: two cones about the z axis. Its radial function R_32 has n - l - 1 = 0 radial nodes. Its mean radius is (a0/2)(3 n^2 - l(l+1)) = (1/2)(27 - 6) a0 = 10.5 a0 (Bethe and Salpeter 1957, section 2).

### In the scene

The scene holds one body at rest, Hydrogen, 3d_z2 cloud, and stops after one second. The sandbox draws |psi|^2 on the xz-plane through the nucleus: two lobes along z and a belt of zero density at the two cones, which the plane cuts at four points.

### Look

The level: -0.055555556 hartree, the run's ratio to the ground state 0.111111111, against -1/18 exactly.

The mean radius: 10.4999999999 a0, against 10.5 a0. The difference is -1.2e-10 a0 and the Richardson estimate from h and h/2 is 1.3e-11 a0 (A14b.11). The difference is nine times the estimate, and it stays near -1.3e-10 a0 at h/2 and near -1.1e-10 a0 with the wall moved half as far again, so the grid's step and its wall are not its source. Its source is open; the figure is quoted as read.

Radial nodes: 0, since n - l - 1 = 0. Angular nodes: 2 cones. The circle of radius 1.5 a0 in the xz-plane crosses the cones at four points, so the count is 4 crossings.

### What it shows

Each angular node is a surface on which the state changes sign. The 3d state has two cones and no radial node, so its total count is n - 1 = 2, all of them angular, which is l = 2. The 3s state, with the same level, has two radial nodes instead and no angular ones. The count of nodes grows with the level, and its places in space are the wave's way of holding its angular momentum.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Hydrogen, 3d_z2 cloud", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
