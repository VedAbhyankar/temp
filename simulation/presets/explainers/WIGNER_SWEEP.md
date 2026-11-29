# The Wigner rotation of two boosts, swept in β

### The question

Two boosts, one by β along x and then one by β along y, do not compose to a boost alone. What rotation is left over, and how does its angle grow with the speed?

### The calculator's answer

Every figure below is computed by `physics/quantum/thomas/wigner.py` as a quantity with its range. The angle is 2 arctan of the closed form tan(θ/2) = γβ·γβ/((γ+1)(γ+1)); the cosine is (tr R − 1)/2 from the 4 × 4 matrix product, whose range must contain the closed form's cosine.

| β | γ | θ (rad), range | θ (degrees) | cos θ from the matrix, range |
| --- | --- | --- | --- | --- |
| 0.1 | 1.005038 | 0.005025147 [0.005025147, 0.005025147] | 0.2879 | 0.999987374 [0.999987374, 0.999987374] |
| 0.3 | 1.048285 | 0.047137873 [0.047137873, 0.047137873] | 2.7008 | 0.998889216 [0.998889216, 0.998889216] |
| 0.5 | 1.154701 | 0.143347569 [0.143347569, 0.143347569] | 8.2132 | 0.989743319 [0.989743319, 0.989743319] |
| 0.6 | 1.250000 | 0.221314442 [0.221314442, 0.221314442] | 12.6804 | 0.975609756 [0.975609756, 0.975609756] |
| 0.8 | 1.666667 | 0.489957326 [0.489957326, 0.489957326] | 28.0725 | 0.882352941 [0.882352941, 0.882352941] |
| 0.9 | 2.294157 | 0.748679907 [0.748679907, 0.748679907] | 42.8962 | 0.732588058 [0.732588058, 0.732588058] |
| 0.99 | 7.088812 | 1.290511068 [1.290511068, 1.290511068] | 73.9408 | 0.276629787 [0.276629762, 0.276629812] |

At β = 0.6 (γ = 5/4) the rotation is θ = 2 arctan(1/9) = 0.221314 rad. The angle lies in [0, π/2): the tangent is below 1 because γβ = √(γ² − 1) < γ + 1.

### In the scene

The scene holds one body at rest, named for the sweep, so the sandbox has something to show. The rotation is a closed form, so the scene stops after one second. The code that builds it:

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Two boosts, the Wigner rotation swept in beta", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))

### What it shows

The angle is zero for collinear boosts and grows with β for perpendicular ones; it never reaches π/2, since the tangent stays below 1. The same rotation is the one that makes Thomas precession (Tier 16c's `thomas.py`): its rate is the angle per step divided by the step.

### Try

Compare the closed form and the matrix product at each β in the table: the matrix cosine's range contains the closed form's cosine.

### Build it yourself

Call `wigner.wigner_angle_perpendicular` with two perpendicular velocity vectors and read its range, or `wigner.wigner_rotation` to get the boost and the rotation separately.

### Sources

- Tier 13b's Lorentz transformation (`physics/relativity/special/lorentz.py`), against which `groups.boost` is checked in the tests.
- The closed form is derived in `docs/notes/tier_notes/tier16c.md`; no external source is cited for it.
