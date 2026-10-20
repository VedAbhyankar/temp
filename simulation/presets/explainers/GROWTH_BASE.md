### The question

Does a small overdensity of matter grow as the expansion carries on, and how fast does it grow once the expansion is
dominated by the cosmological constant? In an Einstein-de Sitter universe, which has matter alone, the growing mode is
D(a) = a exactly. In the flat LambdaCDM of Planck 2018 the growth is slower, and the growth rate is f = d ln D / d ln a.
Tier 18d solves the growth equation on Tier 18a's expansion, and the approximation f ~ Omega_m(a)^0.55 (Linder 2005, to
read) is the check.

### The calculator's answer

With D(1) = 1 and Omega_m = 0.3153, Omega_r = 9.1 × 10⁻⁵, flat (Planck 2018 Table 2):

- D(0.5) = 0.606706, its integrator error 3 × 10⁻¹³. Over Omega_m ± 3 sigma (sigma = 0.0073): [0.599805, 0.614172].
  The growth in matter alone would give 0.500000, and the expansion's slowing puts the value 21 % above that.
- D(a)/a: 1.2705 at a = 0.1, 1.2134 at a = 0.5, 1.0000 at a = 1. Under matter alone it is 1 at every a.
- f(1) = 0.527366, its integrator error 2 × 10⁻¹³. Over the box: [0.506375, 0.547688].
- Omega_m(1)^0.55 = 0.530027. Over the box: [0.509452, 0.549969]. Its residual against f is 2.661 × 10⁻³ (0.5 %), carried
  as the approximation's model error (A18.8).
- At a = 0.5: f = 0.876582, Omega_m(0.5) = 0.786170, Omega_m(0.5)^0.55 = 0.876061, residual 5.217 × 10⁻⁴.

The model error of the start (the growing mode taken at a = 10⁻³, where radiation is not yet negligible) is the difference
against a start at 5 × 10⁻⁴: 4.7 × 10⁻⁹ in D(0.5), and zero at a = 1, where D is normalised. It is carried as a labelled
estimate (A18.10).

### In the scene

The flow of two galaxies at 1 and 10 Mpc, run to the cosmic time of a = 0.5, which is z = 1: 1.8435 × 10¹⁷ s, 5.84 Gyr
after the big bang.

At t = 0 the galaxies sit at their places and move at their Hubble velocities, as in Tier 18c's flow. The flow carries the
kinematics of the expansion only: the scene does not compute the growth, whose factor is the engine's solution that the
numbers above come from.

### Look

The galaxies are free and the scene has no force. What changes between the matter-only case and this one is the growth of
an overdensity over the same interval: from a = 0.5 to 1 the overdensity grows by 1 / 0.606706 = 1.6483 times in LambdaCDM,
against 1 / 0.5 = 2 in matter alone.

### What it shows

The growth slows once the cosmological constant takes over. The growth rate f falls from 0.8766 at a = 0.5 to 0.5274
today, and the approximation Omega_m(a)^0.55 follows it within 5 × 10⁻⁴ at a = 0.5 and within 2.7 × 10⁻³ today. Both
residuals are carried beside the values: they are the approximation's model error; the integrator's is 10⁻¹³.

The box of the inputs moves D(0.5) by about 0.007 and f today by about 0.02. The approximation moves with the same box, so
the residual between them does not vanish inside the box: it is the approximation's own.

### Try

Set Omega_m to 1 (the matter-only case) in the engine and D(a) = a at every a to the integrator's error. Then set
Omega_m = 0.3153: D(0.5) moves from 0.5 to 0.606706, the slowing of Tier 18a's expansion by the cosmological constant.

### Build it yourself

```python
from engine.tier0_kinematics_scalar.quantity import METRE, METRE_PER_SECOND, SECOND, Quantity
from engine.tier1_vectors.vector import Vector2
from engine.tier2_dynamics.units import KILOGRAM
from engine.tier18a_cosmology.units import MEGAPARSEC_M
from simulation.datasets.cosmology import PLANCK_H0

H0 = PLANCK_H0.value.value
STOP = 1.8435314518556365e+17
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

- Planck Collaboration (Aghanim et al.), Planck 2018 results VI, A&A 641, A6 (2020), arXiv:1807.06209, Table 2 (Omega_m,
  H_0).
- Linder, E. V. (2005), "Cosmic growth history and expansion history", PRD 72, 043529, arXiv:astro-ph/0507263 (to read:
  the approximation's stated accuracy).
- Peebles, P. J. E. (1980), The Large-Scale Structure of the Universe (Princeton), the growing mode (to read).
