**The question.** Malus found in 1808 that light reflected from glass or water is polarized, and Brewster in 1815 measured the angle at which the polarization is complete for eighteen bodies. His law: "the index of refraction is the tangent of the angle of polarisation" (OPTICS, D11d.8). Why the tangent, and does water obey it?

**The calculator's answer.** Light whose electric field lies in the plane of incidence, p-light, reflects with Fresnel's amplitude

  r_p = (n₂ cos θ₁ − n₁ cos θ₂) / (n₂ cos θ₁ + n₁ cos θ₂),

which vanishes when n₂ cos θ₁ = n₁ cos θ₂. With Snell's law, n₁ sin θ₁ = n₂ sin θ₂, that happens when θ₁ + θ₂ = 90°: the reflected and refracted rays stand at right angles, and tan θ_B = n₂/n₁. The electrons in the water, driven along the refracted ray's field, would have to radiate along their own line of motion to send light in the reflected direction, and a dipole sends nothing along its axis. Water against air, n = 1.332986 at 589.3 nm (D11d.7, D11d.9), gives θ_B = **53.1229°**, or 3187.4 minutes of arc. s-light still reflects there: R_s = ((cos θ₁ − n cos θ₂)/(cos θ₁ + n cos θ₂))² = 0.0782, so unpolarized light reflects half of that, **0.0391**.

**In the scene.** A table of air over water, 40 cm across. Three rays fall on one point of the surface at 40°, 53.12° and 70°, each split by Fresnel's unpolarized weights at every surface.

**Look.**

*t = 0.3 ns.* Each ray has met the surface: a reflected part rises, a refracted part bends toward the normal.

*t = 0.6 ns.* The scene stops. At 53.12° the refracted ray heads −53.13° in the water, 36.87° from the downward normal, and the reflected ray rises at 36.88°: the two stand at 90° to each other, Brewster's condition. The reflected share is **0.03913**, the unpolarized half of R_s, which carries s-light alone. At 40° the reflected share is 0.0245 and at 70° it is 0.1335.

**What it shows.** The evidence row sets Brewster's law, with water's modern index, beside his measured angle for water, 52°45′. Its σ comes from the scatter of his seventeen observed angles about his own calculated ones, 0.51 percent, 16.2′ for water. The prediction, 3187.4′, lies **1.38σ** from his 3165′: it agrees. Brewster himself listed his errors, 259 minutes over seventeen bodies, an average of 15′, and noted that the observed angles fell below the calculated ones more often than above (174′ against 85′).

**Try.** Turn the 53.12° ray to 56.60° and fill the pool with N-BK7: the same right angle appears at glass's Brewster angle. Look at the 70° ray: past Brewster's angle the reflected share climbs toward one at grazing incidence, which is why a lake glares at sunset.

**Build it yourself.**

```python
from engine.tier1_vectors.vector import Vector2
from engine.tier11d_optics import functions

scene.set_step_size(decimal("1e-11", SECOND))
scene.stop_at_time(decimal("6e-10", SECOND))
scene.add_optical_table("Pool", size=decimal("0.2", METRE))
scene.add_slab("Pool", "Water", Vector2(decimal("0", METRE), decimal("-0.03", METRE)),
               decimal("0.16", METRE), decimal("0.06", METRE), "water")
for angle in ("40", "53.12", "70"):
    theta = decimal(angle, DIMENSIONLESS) * (functions.PI / 180.0)
    start = Vector2(-0.05 * functions.tan(theta) * METRE, decimal("0.05", METRE))
    scene.add_ray("Pool", f"Incidence {angle} degrees", start,
                  Vector2(functions.sin(theta), -functions.cos(theta)), split=True)
```

**Sources.** D. Brewster, *Phil. Trans. R. Soc.* 105, 125 (1815), the table of polarising angles (D11d.8). IAPWS R9-97 (D11d.7). MIT 8.02 (Lewin), Spring 2002, Lecture 30.
