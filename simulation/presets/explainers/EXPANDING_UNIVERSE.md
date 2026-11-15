# The expanding universe

## The question

Two galaxies that are both at rest in the expanding universe move apart. How fast, and how does that rate change as
the universe ages? The rule is Hubble's law, v = H d, where d is the proper distance now and H the Hubble rate at that
moment. The scale factor a(t) carries the expansion: a galaxy at comoving position χ has proper distance d = a χ, so
its recession speed is v = ȧ χ = (ȧ / a) d = H d. The Friedmann equation gives H(a) = H₀ √(Ω_r a⁻⁴ + Ω_m a⁻³ + Ω_Λ).

## The model, derived

The universe is flat (assumption A18.1): Ω_m + Ω_Λ + Ω_r = 1. Planck 2018's values in the run are H₀ = 67.36 km/s/Mpc,
Ω_m = 0.3153, Ω_r = 9.1 × 10⁻⁵ and Ω_Λ = 0.68461. The cosmic time from the big bang to a scale factor a is
t(a) = (1/H₀) ∫₀^a da′ / (a′ E(a′)), with E = H/H₀. With a = u² the integral is the age's own integral (friedmann.age),
so t(1) = 13.795 Gyr. The scale factor is its inverse, a(t), found by bisection to 10⁻¹⁵. The deceleration parameter
q = −ä a / ȧ² is zero where 0.5 Ω_m (1 + z)³ + Ω_r (1 + z)⁴ = Ω_Λ; for these values that is z = 0.631, and the
universe accelerates at every redshift below it. Engine: physics/cosmology/expansion/expansion.py. The check of the step is
A18.1's: H² stays positive at every scale factor computed, and the scale factor at the age is 1 to 10⁻¹⁵.

The scene's clock starts at z = 3, cosmic time 2.139 Gyr, and stops today at 13.795 Gyr. The run is 11.657 Gyr in 400
steps of 0.029 Gyr. The grid is 4 by 4 galaxies, 250 Mpc apart in comoving units, with the observer at the corner.

## The run, stage by stage

### Stage 1: z = 3, the start

The scale factor is 0.25, H = 307.9 km/s/Mpc and q = +0.451: the universe decelerates.
The galaxy at (1, 0) is 62.5 Mpc away, receding at 19 240 km/s. The galaxy at (3, 3) is 265.2 Mpc away, at 81 630 km/s.
Every distance in the grid is a quarter of its comoving value.

### Stage 2: z ≈ 2

At a = 0.33372 (z = 1.997) the galaxy at (3, 3) is 354.0 Mpc away, receding at 72 220 km/s. The
light it emits now takes 1.301 Gyr to reach the observer, arriving when the universe is 4.576 Gyr old, at z = 1.378.

### Stage 3: z ≈ 1

At a = 0.50167 (z = 0.993) the galaxy at (3, 3) is 532.1 Mpc away, at 63 950 km/s. Its light
takes 1.932 Gyr, and the deceleration is still q = +0.178.

### Stage 4: the turn, z = 0.631

The deceleration turns to acceleration at scene time 5.561 Gyr, cosmic time 7.700 Gyr.
The run marks it as an event. The galaxy at (3, 3) is 650.7 Mpc away, at 62 770 km/s, its least recession speed of the
run. The speed of a comoving galaxy is ȧ χ, and ȧ has its minimum where ä = 0, which is q = 0. That is why the speed
turns here.

### Stage 5: z ≈ 0.2

At a = 0.83433 (z = 0.199) the galaxy at (3, 3) is 884.9 Mpc away, at 66 050 km/s, and q = −0.336.
Its light takes 3.241 Gyr.

### Stage 6: today

At a = 1, H = 67.36 km/s/Mpc and q = −0.527. The galaxy at (1, 0) is 250.0 Mpc away, at 16 840 km/s,
and the light it emits now arrives 0.839 Gyr later, when the universe is 14.634 Gyr old. The galaxy at (3, 3) is
1 060.7 Mpc away, at 71 450 km/s. Its light takes 3.931 Gyr, more than its comoving distance over c, 3.460 Gyr, because
the galaxy recedes while the light crosses. The light arrives at z = −0.227, after today.

## The variations

The run is the spine of this lesson. An Einstein–de Sitter universe (Ω_m = 1, no Λ) would decelerate from z = 3 to today
without turning: its recession speed of a comoving galaxy falls at every step, since ȧ falls. That universe and a sweep of
Ω_Λ are the next presets of this family; they are not built in this sprint.

## Where the model fails

The grid is flat and the densities are fixed for the whole run; a radiation-dominated start and a curved universe are the
next tier's. The galaxies are read from the readings: they have no force, the universe moves them, and the sandbox draws each one as a body on its path.
