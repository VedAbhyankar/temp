# A baseball's de Broglie wavelength is far below anything a ball can show

### The question

A baseball of 145 g, thrown at 40 m/s, has a kinetic energy of 116 J. Does it have a wavelength that a wave picture could show?

### The calculator's answer

The de Broglie wavelength is h / p, with p = sqrt(2 m E) (A14a.5). For the ball, p = 5.8 kg m/s and the wavelength is 1.14243 × 10⁻³⁴ m, with an uncertainty of 4 × 10⁻³⁹ m from the mass and energy's least counts. The relativistic correction shortens it by at most E / (4 m c²) of itself, about 2 × 10⁻¹⁵, which does not change the figure to four places.

### In the scene

The scene holds one body at rest, Baseball at 40 m/s, so the sandbox has something to show. The wavelength is a closed form, and the ball's motion plays no part in it. The mass of 145 g is a model value, the middle of the rules' 5 to 5¼ ounces (141.7 to 148.8 g), and the speed is chosen: a fast pitch.

### Look

The ball's diameter is about 7.3 cm. Its wavelength is 1.6 × 10⁻³³ of that diameter. A wave picture needs the wavelength to be comparable with the object that scatters it, or with the gap it passes through, and the ball is some 33 orders of magnitude larger than its wave.

### What it shows

The wave description of matter is a description at the scale of atoms, where lambda is comparable to an interatomic spacing, and at the scale of a ball it has no observable consequence: the ball diffracts from no gap it could pass through, and its interference is smeared by any environment far sooner than a fringe could form. This is why the classical particle is the right picture for a ball. The breakdown lies in the scale, and the theory holds there: the same formula gives the electron's wave of 1.67 Å at 54 eV, on the Davisson apparatus.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Baseball at 40 m/s", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
