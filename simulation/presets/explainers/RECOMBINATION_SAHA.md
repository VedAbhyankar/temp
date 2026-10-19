### The question

When did the hydrogen of the universe become neutral? Saha's equilibrium (S), applied to hydrogen at the photon temperature T = T0 (1 + z), gives the free-electron fraction x_e(z) = 2 / (1 + sqrt(1 + 4 / a)), with a = S(T) / n_H, and the redshift where x_e = 1/2. The inputs are Planck's baryon density Ω_b h² = 0.0224 ± 0.0001 (the abstract of Aghanim et al. 2020), FIRAS's T0 = 2.72548 ± 0.00057 K (Fixsen 2009), and the helium fraction Y_p = 0.2449 ± 0.0040 (Aver, Olive and Skillman 2015, a labelled estimate).

### The calculator's answer

Saha's equation (S) is Tier 14d's law, with the partition function cut at n = 10 (A19.3). The hydrogen nuclei at redshift z are n_H = X Ω_b h² ρ_c (1 + z)³ / m_p, with ρ_c = 3 H_0² / (8πG) per h², 1.8783 × 10⁻²⁶ kg/m³. At the central inputs x_e = 1/2 at z = 1369.06. Over the 3 σ box of the three inputs the range is z in [1367.14, 1370.96], the union of the eight corners (A18.5). At z = 1100 the free-electron fraction is 4.8 × 10⁻³; at z = 1200 it is 3.9 × 10⁻²; at z = 1400 it is 0.65.

### In the scene

Two galaxies of Planck's Hubble flow lie on one line, at 1 and 10 Mpc, each moving away at H₀ times its distance under no force. The run lasts 253 kyr, the cosmic time at z = 1369, in 400 steps.

At t = 0 s the near galaxy is 1 Mpc from the origin and the far one 10 Mpc, moving at their Hubble velocities. At t = 253 kyr the far galaxy has moved by H₀ t times its 10 Mpc, about 1.7 × 10⁻⁴ Mpc: the expansion has barely begun at this epoch, and the scene shows it at its true scale.

### Look

The far galaxy's displacement from its start is the expansion over 253 kyr. The flow is exact at any step, so every step of the run agrees with the calculator.

### What it shows

The x_e curve is the model's output: no measured free-electron fraction is in the record. The epoch is set against Planck's z_* in the next preset. The range 1367.14 to 1370.96 is the proven enclosure of the model's own root over the input box, with no model error added.

### Try

Each input moves the redshift of half-ionisation by its own amount: Ω_b h² up by its 1 σ (0.0001) moves z by +0.15; Y_p down by its 1 σ moves z by +0.18; T0 up by its 1 σ moves z by −0.31. The 3 σ box's range is the corner union stated above.

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier18a_cosmology.units import MEGAPARSEC_M
from simulation.datasets.cosmology import PLANCK_H0

H0 = PLANCK_H0.value.value
STOP = 7983249664155.691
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

- Aghanim et al., Planck 2018 results VI, A&A 641, A6 (2020), DOI 10.1051/0004-6361/201833910, arXiv:1807.06209 (abstract, Ω_b h²).
- Fixsen, ApJ 707, 916 (2009), DOI 10.1088/0004-637X/707/2/916 (T0).
- Aver, Olive and Skillman, JCAP 2015 (Y_p; a labelled estimate, A18.3).
- Saha, Phil. Mag. 40, 472 (1920); Saha, Proc. R. Soc. A 99, 135 (1921).
