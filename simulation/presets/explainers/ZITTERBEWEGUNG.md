# A Dirac packet trembles at two mc squared over hbar

### The question

Dirac's equation for a free electron has packets of positive and negative energy in every state. Does a packet of mixed energies move smoothly with its mean velocity, or does it tremble, and at what frequency and amplitude?

### The calculator's answer

Dirac's velocity operator does not commute with his Hamiltonian, so the packet's position oscillates about its mean motion (Dirac 1928; Schrodinger 1930). The angular frequency is 2 m c² / hbar = 1.55269 × 10²¹ rad/s, a period of 4.0466 × 10⁻²¹ s. The amplitude is hbar / 2 m c = 1.93080 × 10⁻¹³ m, half the reduced Compton wavelength, 3.86159 × 10⁻¹³ m.

### In the scene

The scene holds one body at rest, Dirac packet, mixed spinor, so the sandbox has something to show. The run is in units hbar = c = m = 1 (dirac.py): a grid of 192 points on a periodic box of 96 hbar/mc, a Gaussian of width 6 hbar/mc, the mean position at 61 times from 0 to 30 hbar/mc² for the electron, 3.86 × 10⁻²⁰ s (0.0386 fs). The positive-energy projection of the same packet is run beside it.

### Look

Every figure is read from the run.

The mixed packet's dominant frequency is 2.00645 mc²/hbar, 0.3 per cent above 2. The window of 30 units resolves a frequency to about 0.2, so the peak sits inside the test's 1 per cent.

The amplitude at that frequency is 0.4789 hbar/mc, 4 per cent below the point value 0.5. The packet is 6 hbar/mc wide, and its own spread reduces the trembling.

The positive-energy packet's amplitude is 3.4 × 10⁻¹³ hbar/mc: zero to rounding. Its mean position moves in a straight line.

### What it shows

The trembling is the interference of the positive-energy and negative-energy parts of the packet, and it needs both. The amplitude is half the reduced Compton wavelength, 1.9 × 10⁻¹³ m, far below any position an electron's detector has ever measured; the trembling is the reason the electron's position has a floor on the scale of its Compton wavelength.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Dirac packet, mixed spinor", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
