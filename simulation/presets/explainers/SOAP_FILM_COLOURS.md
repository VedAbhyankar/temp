### The question

A soap film drains until its top is thin, and the top turns black while bands of colour lie below it. A film a few hundred nanometres thick reflects light, and a film a few tens of nanometres thick reflects none. Where does the colour come from, and why is the thinnest part black?

### The calculator's answer

A film of index n between two layers of air reflects twice. At the front face the wave goes from air to the denser film and reflects with Fresnel's amplitude −ρ, a half-wave flip, where ρ = (n − 1)/(n + 1) = 0.143 for water at 550 nm. At the back face the wave goes from the film to the air and reflects with +ρ, no flip. Airy's sum of the two, with δ = 2π n t/λ the phase across a thickness t, gives

  R = 4ρ² sin²δ / ((1 − ρ²)² + 4ρ² sin²δ).

R is zero at t = 0 for every wavelength: the two reflections have equal and opposite amplitudes and cancel. It is greatest, 4ρ²/(1 + ρ²)² = 0.0788, at a quarter wave, t = λ/(4n), and zero again at a half wave, λ/(2n). A film of water is the stand-in for the soap solution, whose index is unread; its index is IAPWS R9-97's (D11d.7). Thickness t picks a different wavelength to reflect most: 83.98 nm for 450 nm, 103.02 nm for 550 nm and 122.03 nm for 650 nm.

### In the scene

One wave bench, "Soap film", with one experiment, "Water film in air": a film of water in air, a plot of reflectance against thickness from 0 to 300 nm for 450, 550 and 650 nm, each line in its wavelength's colour. The pattern is steady (A11.82); the clock of 2 ms gives the scene its stop.

### Look

At t = 0 s, three curves rise from zero together, the blue first and the red last, each to a peak of about 0.08. The blue curve falls to zero at 168 nm, the green at 206 nm and the red at 244 nm.

At t = 0.002 s, the scene stops. The quarter-wave thicknesses are 83.97979 ± 0.0009, 103.0207 ± 0.001 and 122.0274 ± 0.001 nm. Reflectance at a quarter wave is 0.08069446 ± 6 × 10⁻⁵, 0.07878147 ± 6 × 10⁻⁵ and 0.07761643 ± 6 × 10⁻⁵; at a tenth of it, 0.002143467, 0.002088422 and 0.002055008; at zero thickness 1.8 × 10⁻¹⁴ ± 2 × 10⁻¹⁴, zero. No evidence row stands here: the figures are closed forms with no measurement beside them.

### What it shows

The colour of a film is the set of wavelengths its thickness makes it reflect most: at 103 nm it favours 550 nm, at 206 nm it removes 550 nm and leaves the blue and the red. A film thinner than a tenth of a quarter wave reflects under 3 percent of the most it can, and the top of a draining film, far thinner, reflects nothing: it is black. Without the flip the top would reflect as the bare surface does; the black top is the observation that shows the flip is real.

### Try

Click the plot to place the probe. At 20 nm it reads 0.0115856 for 450 nm, 0.00765019 for 550 nm and 0.0054256 for 650 nm. At 103.021 nm, 0.0715867, 0.0787815 and 0.0733965. At 206 nm, 0.0360777, 3.42315 × 10⁻⁸ and 0.0182874. Right-click the bench and switch on "What if a reflection had no half-wave flip": the top reflects 0.0807, 0.0788 and 0.0776, and the quarter wave reflects about 10⁻⁹, the black and the bright exchanged.

### Build it yourself

```python
from simulation.presets.tier11d_bench import m

scene.set_step_size(decimal("1e-3", SECOND))
scene.stop_at_time(decimal("2e-3", SECOND))
scene.add_wave_bench("Soap film")
scene.add_film_wedge("Soap film", "Water film in air", "water",
                     (m("450e-9"), m("550e-9"), m("650e-9")), m("300e-9"))
```

### Sources

IAPWS R9-97 (D11d.7). Stone and Zimmerman, NIST, the modified Edlén equation (D11d.9). I. Newton, *Opticks*, 4th ed. (1730), Book II. MIT 8.03 (Lewin), Fall 2004, Lecture 20.
