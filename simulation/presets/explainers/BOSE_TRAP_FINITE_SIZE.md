# A trap of 100000 atoms, and the shift its size makes

### The question

How cold must 100000 atoms in an isotropic trap of 100 Hz be before they condense? The leading order gives one number. How far
does the finite size move it, and does the level sum, solved exactly, lie within the leading order's model error?

### The calculator's answer

The leading critical temperature is k T_c = ħω̄ (N / ζ(3))^(1/3), with ζ(3) = 1.2020569032 from its enclosure: T_c =
209.5066 nK, with range 209.5066139 to 209.5066140 nK.

The model error of that leading order is its first correction, |ΔT_c| = ζ(2) / (2 ζ(3)^(2/3)) N^(-1/3) T_c, with the coefficient
0.727504 (range 0.727504 to 0.727504) and N^(-1/3) = 0.021544: the error is 3.2837 nK, with range
3.2837208 to 3.2837208 nK. The next order is estimated at N^(-2/3) ln N, its coefficient to read.

The level sum solved exactly, with the degeneracies (n+1)(n+2)/2, gives T_c = 206.1672 nK. Its shift from the leading order
is -3.3394 nK, and it differs from the carried shift by 0.0557 nK, which is
1.7 per cent of the error.

The bound of A14d.4 is ħω̄ / kT_c below 0.4872; here it is 0.0229.

### In the scene

The scene holds one body, a trapped cloud of 87Rb at rest, so the sandbox has something to show. The shift and the fractions are closed
forms, and the motion plays no part in them, so the scene stops after one second. The code that builds it:

```python
scene.set_step_size(decimal("1", SECOND))
scene.add_object("Rb-87 cloud in a trap, at rest", decimal("0", METRE), decimal("0", METRE_PER_SECOND),
                 decimal("0", METRE_PER_SECOND / SECOND))
scene.stop_at_time(decimal("1", SECOND))
```

### What it shows

The condensate fraction 1 − (T/T_c)³ in a trap, read at four temperatures, with the leading T_c's range:

| T / T_c | N_0 / N | range |
| --- | --- | --- |
| 0.25 | 0.984375 | 0.984375 to 0.984375 |
| 0.5 | 0.875000 | 0.875000 to 0.875000 |
| 0.75 | 0.578125 | 0.578125 to 0.578125 |
| 0.9 | 0.271000 | 0.271000 to 0.271000 |

The apparatus of Anderson et al. (1995), a trap, is not in this family: its atom number, trap frequencies and critical temperature are to
read from the paper, and no open source reached this session gave them.

### Try

At N = 10⁴ atoms the leading critical temperature is 97.24 nK and the level sum gives 93.89 nK; the expansion is
still inside its bound there, since ħω̄ / kT_c = 0.0494.

### Build it yourself

`critical_temperature_trap(N, omega_bar)`, `trap_model_error(N, omega_bar)` and `critical_temperature_trap_discrete(N, omega_bar)` are in
`physics/quantum/statistics/condensation.py`; the level sum is `excited_atoms_trap_discrete(t)` in the same module.

### Sources

- Grossmann and Holthaus (1995), the finite-size shift of the trap's critical temperature (to read).
- Dalfovo, Giorgini, Pitaevskii and Stringari (1999), Rev. Mod. Phys. 71, 463, eq. 21 (to read).
- Ketterle and van Druten (1996), Phys. Rev. A 54, 656 (to read).
- Pathria and Beale, Statistical Mechanics, 3rd ed., section 7.2.
