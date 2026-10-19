### The question

Which overdensities of baryons can grow, before the baryons decouple from the photons and after? The Jeans length
lambda_J = c_s sqrt(pi / (G rho)) sets the answer: a mode longer than lambda_J grows under its own gravity, and a shorter
one is held up by the pressure of the fluid. The sound speed c_s is the photon-baryon fluid's before decoupling and the
adiabatic gas's after it. Decoupling is taken at Planck 2018's measured z_* = 1089.92 ± 0.25 (Table 2). Saha's redshift of tau = 1, 1291, is set aside, since Tier 18c shows it to be the model's breakdown.

### The calculator's answer

At z_* the baryon density is rho_b = 5.4626 × 10⁻¹⁹ kg/m³ (Omega_b h² = 0.0224, Planck 2018 Table 2). The figures below carry
their ranges over the 3 sigma box of z_*, Omega_b h² and T_0 (27 corners, the centre inside):

- Before decoupling, the photon-baryon fluid: c_s = 1.3587 × 10⁸ m/s. The Jeans length is 3.9885 × 10²² m, over the box
  [3.9464, 4.0314] × 10²² m. That is 1.29 Mpc. The Jeans mass is 1.8148 × 10⁴⁹ kg, over [1.7852, 1.8450] × 10⁴⁹ kg: about
  9.1 × 10¹⁸ solar masses.
- After decoupling, the adiabatic gas: c_s = 5788.6 m/s, over [5784.3, 5792.8] m/s. The Jeans length is 1.6992 × 10¹⁸ m,
  over [1.6862, 1.7124] × 10¹⁸ m. That is 55.1 pc. The Jeans mass is 1.4032 × 10³⁶ kg, over [1.3923, 1.4143] × 10³⁶ kg:
  about 7.1 × 10⁵ solar masses.

The Jeans length falls by a factor of 2.35 × 10⁴ at decoupling.

The model errors, carried beside those ranges:

- The mean molecular weight at z_* uses 18c's Saha free-electron fraction, x_e = 0.0038, and gives mu = 1.220760. Saha's
  model recombines the gas too early (its tau = 1 falls at 1291, above z_*), so its x_e at z_* is a lower bound on the
  gas's. With x_e anywhere from 0.0038 to 1, mu lies between 0.636365 and 1.220760, the sound speed between 5788.6 and
  8017.4 m/s, and the Jeans mass between 7.1 × 10⁵ and 1.9 × 10⁶ solar masses. That interval is the model error of the
  post-decoupling figures, one-sided and wider than the input ranges; the true x_e at z_* is to read.
- The adiabatic law T_b = T_0 (1 + z)² / (1 + z_*) is the model's law. Its first omitted term, the residual coupling of
  the gas to the photons after decoupling, is not computed here: it is to read, and it is not in the figures above.

### In the scene

The flow of two galaxies at 1 and 10 Mpc, run to the cosmic time of Planck's z_*: 1.1742 × 10¹³ s, 372 kyr after the big
bang. The scene shows the epoch; the Jeans scales are the engine's values quoted above. The run is 119 kyr longer than
Tier 18c's Saha-half base case, the time between Saha's half-ionisation (253 kyr) and Planck's decoupling (372 kyr).

### Look

The galaxies are free, so the scene shows the epoch and no overdensity. Which overdensities grow is decided by the Jeans
length, which the numbers above give.

### What it shows

Before decoupling a baryon overdensity must be longer than 4.0 × 10²² m, about 1.3 Mpc, to grow: any shorter mode is a
sound wave, held up by the photons' pressure. After decoupling, the adiabatic gas's Jeans length is 1.7 × 10¹⁸ m, about
55 pc, so a baryon overdensity of that size or more can grow in this model. The Jeans mass of the gas, 7 × 10⁵ solar
masses, is the mass inside one Jeans length of baryons at this density.

The comparison that shows the breakdown: with Saha's tau = 1 redshift (1291) as the decoupling, the adiabatic sound
speed at z_* would be 5318.9 m/s, 8.1 % below the value above. The z_* value is used because Saha's model breaks down
there (18c, A18.4 and A18.6); the 8.1 % is the size of that breakdown in the sound speed.

The model is baryons alone. Dark matter, which decouples from the photons long before, grows through the epoch with its
own Jeans scale; that scale is not in this engine, and the baryon scales above do not describe the dark matter's growth.

### Try

Move z_* over its 3 sigma box (1088.17 to 1091.67): the after-decoupling Jeans length moves over [1.686, 1.712] × 10¹⁸ m,
and the before-decoupling length over [3.946, 4.031] × 10²² m.

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier18a_cosmology.units import MEGAPARSEC_M
from simulation.datasets.cosmology import PLANCK_H0

H0 = PLANCK_H0.value.value
STOP = 11742296323539.787
STEPS = 400
scene.set_axes(2)
scene.set_step_size(Quantity(STOP / STEPS, SECOND))
scene.set_integrator("velocity verlet")
scene.set_gravitation(False)
for name, x_mpc in (("Near host", 1.0), ("Far host", 10.0)):
    x0 = x_mpc * MEGAPARSEC_M
    scene.add_body(name, x=Vector2(Quantity(x0, METRE), Quantity(0.0, METRE)),
                   v=Vector2(Quantity(H0 * x0, METRE_PER_SECOND), Quantity(0.0, METRE_PER_SECOND)),
                   mass=Quantity(1.0, KILOGRAM))
scene.stop_at_time(Quantity(STOP, SECOND))
```

### Sources

- Planck Collaboration (Aghanim et al.), Planck 2018 results VI, A&A 641, A6 (2020), arXiv:1807.06209, Table 2 (z_*,
  Omega_b h², H_0), the z_* value read in the arXiv text on 2026-10-19 (as Tier 18c's explainer records).
- Jeans, J. H. (1902), "The stability of a spherical nebula", Phil. Trans. R. Soc. A 199, 1 (to read).
- Peebles, P. J. E. (1980), The Large-Scale Structure of the Universe (Princeton): the photon-baryon sound speed and the
  adiabatic gas after decoupling (to read: section numbers not yet taken).
