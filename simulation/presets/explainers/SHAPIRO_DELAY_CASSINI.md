# Radar past the Sun

A radar signal sent from Earth to a spacecraft on the far side of the Sun, at superior conjunction, comes
back late. The Sun's gravity slows the light and bends its path, and the round trip takes longer than the
straight line in flat space would. The Cassini experiment of 2002 timed signals of this kind, passing the Sun
at about 1.6 solar radii, and measured the coefficient of the effect, γ.

The scene. The Sun sits at the origin, and a ray starts at Earth's distance, 1 AU, at a height of 1.6 solar
radii, moving at the speed of light toward the probe's side at 6 AU. The scene draws the ray as a particle
at c under Newton's law, which bends it by Soldner's half-deflection. Newton's law has no delay of light, so
the delay is not in the picture: it comes from the null geodesic of the Schwarzschild metric, integrated
along the ray, and it is read from the run.

The run's numbers, for the round trip, at b = 1.6 R_sun, r_E = 1 AU and r_P = 6 AU:

- the run against the isotropic chord between the endpoints: 255.735969 μs;
- the first-order closed form, (1 + γ)(2GM/c³) ln(4 r_E r_P/b²): 255.724037 μs, with γ = 1;
- the second-order term at b, the run less the closed form: 0.012043 μs, 1.8 m one way.

The round trip against the straight areal lines is larger by 2 r_s/c = 19.702 μs, the constant set by the
choice of baseline; the delay is a difference, and its constant depends on what it is measured from. The
run's chord baseline is the one the planetary ephemerides use, so it is the value to set beside the
measurements.

The test of γ. The metric's γ, read from the isotropic form of Schwarzschild's metric, is 1 in the limit of large radius; its ratio is 1 + (3/8) r_s/ρ + ..., which at the Sun's radius is 1.0000016. Cassini
measured γ − 1 = (2.1 ± 2.3) × 10⁻⁵, from the frequency shift of the radio carrier. The metric's γ − 1 = 0
lies 0.91 standard uncertainties below Cassini's value. The two agree within 3σ (A0.40).

Look at the ray. It leaves Earth's distance and reaches the probe's side on a path that bends toward the Sun
by the Newtonian half, and the delay is the difference between the light's path and the straight chord. The chord passes 680 km nearer the Sun than b. At that distance the first-order log is 0.024093 μs larger, and the enhanced term of Klioner and Zschocke, of the opposite sign, is −0.012058 μs; their sum is the run's 0.012043 μs above the closed form at b, to 8 ps.

The sandbox has no controls for this preset: the deflection preset of Tier 15c sets its geometry in code, and
this one follows it. The geometry is Cassini's, as the notes give it.
