# A Dirac particle of the muon's mass trembles 207 times faster and 207 times less

### The question

Take Dirac's equation and put a muon's mass in place of the electron's. Its zitterbewegung, frequency and amplitude, changes by the mass. By how much, and how big is the tremble against the nucleus?

### The calculator's answer

The frequency is 2 m c² / hbar and the amplitude hbar / 2 m c (A16a.2). With the CODATA 2018 masses in simulation/datasets/particles.py, the muon's mass is 1.883531627 × 10⁻²⁸ kg against the electron's 9.1093837015 × 10⁻³¹ kg, a ratio of 206.76828.

So the frequency is 3.21047 × 10²³ rad/s, a period of 1.957 × 10⁻²³ s, and the amplitude is 9.33797 × 10⁻¹⁶ m.

### In the scene

The scene holds one body at rest, Dirac particle of the muon's mass, and stops after one second. The numbers are the closed forms; the body's motion plays no part in them.

### Look

Against the electron's: the frequency is 206.77 times larger, 3.21 × 10²³ rad/s against 1.55 × 10²¹; the amplitude is 206.77 times smaller, 0.934 fm against 1.93 × 10⁻¹³ m.

The muon's tremble, 0.93 fm, is the size of the proton's radius, 0.84 fm. A muon in an atom trembles over a proton's width.

### What it shows

The zitterbewegung scales as m in its frequency and as 1 / m in its amplitude: a heavier particle trembles faster and over a smaller distance. The product of the two is fixed by hbar, so the tremble is the reduced Compton wavelength of the particle, the same law for every mass. The muon's Compton wavelength is the electron's divided by 206.77, which is why the muon's tremble reaches a nucleus's scale.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Dirac particle of the muon's mass", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
