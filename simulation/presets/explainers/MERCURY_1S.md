# Mercury's 1s electron: the Schrodinger binding is 9 per cent too small

### The question

Hydrogen's 1s level is -13.6 eV, from the Schrodinger equation with the Coulomb potential. For a heavy atom, does that level still give the binding of the 1s electron? Take mercury, Z = 80, as the model case.

### The calculator's answer

The binding of the 1s electron in the Schrodinger theory is (Z alpha)² m c² / 2, with Z alpha = 0.583788. For Z = 80 that is 87 076.4 eV, 87.08 keV.

Dirac's exact level for the same orbital (Tier 16b, Dirac 1928), with the factor gamma = sqrt(1 - (Z alpha)²) = 0.811906, binds the electron by 96 115.8 eV, 96.12 keV. The engine's energy_above_rest gives it with alpha replaced by Z alpha.

The ratio of Dirac's binding to Schrodinger's is 1.1038: the Schrodinger binding is 9.4 per cent too small.

### In the scene

The scene holds one body at rest, Mercury's 1s electron, Z = 80, and stops after one second. The energies are closed forms; the body's motion plays no part in them. The atom is a model: an infinite nucleus, and no measured figure of mercury is read here.

### Look

Dirac's binding exceeds Schrodinger's by 9 039 eV, 9.0 keV. That difference is the relativistic correction the Schrodinger binding leaves out. It is 10 per cent of the figure here, and it is the model error to set beside the Schrodinger value.

### What it shows

The non-relativistic levels hold where Z alpha is small. For hydrogen the ratio is 1.000013, a difference of one part in 10⁵; for Z = 10 it is 1.0013; for Z = 50 it is 1.036; at mercury, 1.104. The electron's orbit moves at a speed of Z alpha times c in the Bohr sense: 0.58 c at Z = 80. At Z = 137 the speed reaches c, and the Schrodinger level is not a model of the atom at all.

### Build it yourself

    scene.set_step_size(decimal("1", SECOND))
    scene.add_object("Mercury's 1s electron, Z = 80", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                     decimal("0", METRE_PER_SECOND / SECOND))
    scene.stop_at_time(decimal("1", SECOND))
