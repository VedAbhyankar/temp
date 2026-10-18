# Klein's step against its height: the reflection never goes to zero

### The question

Hold the packet's energy at 2 mc² and make the step higher. Does the reflection fall to zero, as Schrodinger's theory would have it for a step high enough, or does it stop somewhere?

### The calculator's answer

The formula R = ((1 - kappa) / (1 + kappa))² with kappa = sqrt((E + 1)(V0 - E + 1) / ((E - 1)(V0 - E - 1))) (A16a.4) gives R at each height. As V0 falls to the threshold E + mc² = 3 mc², kappa grows without bound and R tends to 1. As V0 grows, kappa tends to sqrt((E + 1) / (E - 1)) = sqrt 3, and R tends to ((sqrt 3 - 1) / (sqrt 3 + 1))² = 0.07180.

### In the scene

The scene holds one body at rest, Dirac packet, step height swept, so the sandbox has something to show. The numbers are the formula's, the same closed form the Klein step's run checks at V0 = 6 mc².

### Look

Each height, its reflection R and its transmitted share T = 1 - R:

V0 = 3.2 mc²: R = 0.49486, T = 0.50514.

V0 = 3.5 mc²: R = 0.34760, T = 0.65240.

V0 = 4 mc²: R = 0.25000, T = 0.75000.

V0 = 5 mc²: R = 0.17657, T = 0.82343.

V0 = 6 mc²: R = 0.14590, T = 0.85410.

V0 = 10 mc²: R = 0.10577, T = 0.89423.

V0 = 20 mc²: R = 0.08618, T = 0.91382.

V0 = 50 mc²: R = 0.07706, T = 0.92294.

### What it shows

The reflection falls with the height and stops at 0.0718. No step, however high, reflects the whole packet. The threshold at 3 mc² is where the reflection is total, and above it the transmitted share rises to 0.92 and stays there. This is the step in its paradoxical form: a barrier higher than the energy, passed by the electron through the Dirac sea's pair creation (Sauter 1931).

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Dirac packet, step height swept", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
