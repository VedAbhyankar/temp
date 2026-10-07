### The question

What if the magnetic force had a part along the velocity?

### In the scene

The proton of [A proton turned by one tesla](preset:CYCLOTRON_ORBIT), in a universe that bends A11.6 to a share of 0.01 along v (`scene.bend("A11.6", ...)`). The run stops after two turns, 1258 steps.

A force along v does work at the rate F_∥ v. With 1% of the magnetic force's size along v, F_∥ = 0.01 q v B, the speed grows as dv/dt = 0.01 q B v/m = 0.01 Ω v: exponentially, by e^(0.01 × 2π) = 1.0648 a turn. The radius m v/(q B) grows with it, and energy appears from nothing.

### In the scene

The proton of [A proton turned by one tesla](preset:CYCLOTRON_ORBIT), with `set_lorentz_what_if(0.01)`. The run stops after two turns, 1258 steps.

### Look

At t = 0 s, the flag reads "a magnetic force with 0.01 of its size along v". The Laws table reads energy not promised: the magnetic force has a part along v, and does work.

At t = 1.31331e-7 s, the proton moves at 1.13404 × 10⁶ m/s: the calculator's e^(0.01 Ω t) = e^0.125799 = 1.13405 times its start, and its energy has grown from 8.36311 × 10⁻¹⁶ J to 1.07554 × 10⁻¹⁵ J.

### What it shows

Our magnetic force is exactly at right angles to v: its power q (v × B) · v is zero for every v, and no arrangement of magnets speeds a charge. The energy a cyclotron gives comes from the electric field across its gap.

### Try

Set the fraction to −0.01: the proton slows and spirals in, a magnetic brake that does not exist.

### Build it yourself

```python
cyclotron_orbit(scene)
scene.bend("A11.6", decimal("0.01", DIMENSIONLESS))  # 1% of the force along v
scene.stop_at_time(decimal("1.3133e-7", SECOND))  # two turns
```

### Sources

MIT 8.02, Walter Lewin, Spring 2002: Lecture 1 (Coulomb's law), Lecture 13 (moving charges in magnetic fields). R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, Vol. II, ch. 29 (the motion of charges in electric and magnetic fields). J. P. Boris, Proc. 4th Conf. Numerical Simulation of Plasmas (1970); H. Qin et al., *Phys. Plasmas* 20, 084503 (2013).
