# The expanding universe without Lambda: Einstein–de Sitter

## The question

What does the grid of galaxies do in a universe that holds matter only? Einstein and de Sitter's universe (Ω_m = 1,
Ω_Λ = 0, Ω_r = 0) is the reference against which Planck's universe is measured. The run uses the same H₀ = 67.36 km/s/Mpc,
the same grid of 16 galaxies, and the same clock from z = 3 to today.

## The model, derived

With Ω_m = 1 the Friedmann step is H = H₀ a^(−3/2). The scale factor is a = (3H₀t/2)^(2/3), and the age is 2/(3H₀) = 9.677 Gyr,
which the engine's age integral returns. The deceleration parameter is q = (Ω_m a⁻³/2)/(Ω_m a⁻³) = 1/2 at every a, so
the universe decelerates for ever: q never reaches zero, and the preset has no turn to acceleration, no event. The
calculator refuses the onset for this universe (acceleration_onset_redshift: q(0) is not negative), and the scene adds no event.

## The run, stage by stage

### Stage 1: z = 3, the start

The scene's clock starts at cosmic time 1.210 Gyr, which is (2/3H₀) / 8. The scale factor is 0.25 and H = 538.9 km/s/Mpc,
so the expansion starts faster than Planck's (H = 307.9 km/s/Mpc at the same redshift). The galaxy at (3, 3) is 265.2 Mpc
away, receding at about 142 900 km/s. That speed is H d, a rate of growth of the proper distance, and is not a speed through
space, so it may exceed the speed of light.

### Stage 2: z ≈ 2

At z = 1.996 (cosmic 1.866 Gyr) the scale factor is 0.33375 and H = 349.4 km/s/Mpc. The galaxy at (3, 3) is 354.0 Mpc
away, at 123 670 km/s. Its light, emitted now, takes 1.409 Gyr to arrive.

### Stage 3: z ≈ 1

At z = 0.996 (cosmic 3.432 Gyr) the scale factor is 0.50107 and H = 189.9 km/s/Mpc. The galaxy at (3, 3) is 531.5 Mpc
away, at 100 930 km/s; its light takes 2.042 Gyr.

### Stage 4: z ≈ 0.5

At z = 0.499 (cosmic 5.274 Gyr) the scale factor is 0.66721, H = 123.6 km/s/Mpc and the galaxy at (3, 3) is 707.7 Mpc away,
at 87 470 km/s. Its light takes 2.661 Gyr.

### Stage 5: z ≈ 0.2

At z = 0.199 (cosmic 7.370 Gyr) the scale factor is 0.83394 and H = 88.4 km/s/Mpc. The galaxy at (3, 3) is 884.5 Mpc away,
at 78 240 km/s, and its light takes 3.278 Gyr.

### Stage 6: today

At a = 1 the universe is 9.677 Gyr old, H = 67.36 km/s/Mpc, and q = 0.5. The galaxy at (3, 3) is 1 060.7 Mpc away, at
71 450 km/s, and the light it emits now takes 3.888 Gyr.

## Against Planck's universe

At the same redshift the matter-only universe expands faster, because its H is larger: at z = 1 it is 189.9 km/s/Mpc, and
Planck's is 120.2. Planck's universe is the older one, 13.80 Gyr against 9.68 Gyr. Both end at the same H₀, so today's speeds
agree at 71 450 km/s; the speeds differ at every earlier moment.

## Where the model fails

This universe is the reference, and it does not fit the data. The supernova distances need Ω_Λ (SUPERNOVAE_ACCELERATE,
the calculator's fit), and the ages with this H₀ are too young against the globular clusters (AGE_OF_THE_UNIVERSE).
