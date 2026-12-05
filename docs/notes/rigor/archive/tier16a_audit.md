# Tier 16a's relativistic waves: the audit's starting list for the gate

Written 2026-10-17 for the gate (`docs/project/plans/rigor_sweep.md`, section 7, the row for Tier 16a; item 110, point 3). It
lists the rigour tool's rows for the code of Tier 16a, and what the gate reviewer asks about and the tool does not check.
It is a starting list: no verdict is given here, and nothing in it is fixed.

The code audited is `physics/quantum/relativistic/` (`dirac.py`, `klein.py`, `klein_gordon.py`, `relativity.py`,
`assumptions.py`) at the head of `prep/tier16a`, the tests `tests/test_tier16a_*.py`, and the lesson
`docs/notes/tier_notes/tier16a.md`. Tier 16a has no presets, explainers or readings in `simulation/` or `viz/` (a search of
both for `tier16a`, `klein`, `dirac` finds nothing), so the gate's first question has no object in them.

## 1. The method

The tool was run at the head of the prep branch:

    python tools/rigor_audit.py scan --ref HEAD --out <path>

It reads `engine/` and `simulation/` at that ref and writes every finding; the rows below are the findings whose file is
in `physics/quantum/relativistic/`. The tool's rules are those of `tools/rigor_audit.py`: R1 a bare float or `complex`
where a named type is required, R2 a tolerance with no derivation on its line, R4 an assumption id with no enforcing
citation, R5 an operation defined in more than one module. The rows are copied as the tool wrote them.

## 2. The findings

### The tool's findings

55 rows for `physics/quantum/relativistic/`: 43 R1, 1 R2, 8 R4, 3 R5.

| Rule | File | Line | Code | Reason |
|---|---|---:|---|---|
| R4 | `physics/assumptions/tier16a.py` | 25 | `Assumption(` | id A16a.2 has no enforcing citation: no other file in engine/ or simulation/ cites it on a line whose raise, assert or require, check or refuse call names it in its failure |
| R4 | `physics/quantum/relativistic/dirac.py` | 26 | `NYQUIST_TOLERANCE = 1e-8  # A16a.3: the packet's spectrum at the Nyquist wavenumber` | cites A16a.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/quantum/relativistic/dirac.py` | 27 | `SQRT_HALF = math.sqrt(0.5)` | math.sqrt returns a bare float |
| R1 | `physics/quantum/relativistic/dirac.py` | 33 | `if math.exp(-((math.pi * width / dx) ** 2)) > NYQUIST_TOLERANCE:  # A16a.3: unresolved packet` | math.exp returns a bare float |
| R1 | `physics/quantum/relativistic/dirac.py` | 47 | `return complex(math.cos(theta), math.sin(theta))` | math.cos returns a bare float |
| R1 | `physics/quantum/relativistic/dirac.py` | 47 | `return complex(math.cos(theta), math.sin(theta))` | math.sin returns a bare float |
| R1 | `physics/quantum/relativistic/dirac.py` | 47 | `return complex(math.cos(theta), math.sin(theta))` | the builtin complex: a complex number is a named type |
| R1 | `physics/quantum/relativistic/dirac.py` | 68 | `out = [0j] * n` | a complex literal: a complex number is a named type |
| R5 | `physics/quantum/relativistic/dirac.py` | 76 | `def _evolve_mode(u, v, k, t):` | _evolve_mode (complex_multiply): the operation is defined in 16 modules: mathematics/quantity.py, physics/analytical/central.py, physics/analytical/section.py, physics/electromagnetism/induction/flux.py, physics/electromagnetism/optics/rays.py, physics/quantum/relativistic/dirac.py, physics/quantum/relativistic/klein.py, physics/kinematics/curvilinear.py, physics/rotation/closed_form_space.py, physics/rotation/frames.py, physics/rotation/space.py, physics/oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R1 | `physics/quantum/relativistic/dirac.py` | 80 | `energy = math.sqrt(a * a + b * b)` | math.sqrt returns a bare float |
| R1 | `physics/quantum/relativistic/dirac.py` | 83 | `cs = math.cos(energy * t)` | math.cos returns a bare float |
| R1 | `physics/quantum/relativistic/dirac.py` | 84 | `sn = math.sin(energy * t) / energy` | math.sin returns a bare float |
| R1 | `physics/quantum/relativistic/dirac.py` | 85 | `return cs * u - 1j * sn * hu, cs * v - 1j * sn * hv` | a complex literal: a complex number is a named type |
| R1 | `physics/quantum/relativistic/dirac.py` | 85 | `return cs * u - 1j * sn * hu, cs * v - 1j * sn * hv` | a complex literal: a complex number is a named type |
| R1 | `physics/quantum/relativistic/dirac.py` | 85 | `return cs * u - 1j * sn * hu, cs * v - 1j * sn * hv` | returns arithmetic on a bare float |
| R5 | `physics/quantum/relativistic/dirac.py` | 88 | `def _project_positive(u, v, k):` | _project_positive (complex_multiply): the operation is defined in 16 modules: mathematics/quantity.py, physics/analytical/central.py, physics/analytical/section.py, physics/electromagnetism/induction/flux.py, physics/electromagnetism/optics/rays.py, physics/quantum/relativistic/dirac.py, physics/quantum/relativistic/klein.py, physics/kinematics/curvilinear.py, physics/rotation/closed_form_space.py, physics/rotation/frames.py, physics/rotation/space.py, physics/oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R1 | `physics/quantum/relativistic/dirac.py` | 92 | `energy = math.sqrt(a * a + b * b)` | math.sqrt returns a bare float |
| R1 | `physics/quantum/relativistic/dirac.py` | 95 | `return (u + hu / energy) / 2.0, (v + hv / energy) / 2.0` | returns arithmetic on a bare float |
| R1 | `physics/quantum/relativistic/dirac.py` | 104 | `g = [math.exp(-((j * dx - centre) ** 2) / (4.0 * width * width)) for j in range(n)]` | math.exp returns a bare float |
| R1 | `physics/quantum/relativistic/dirac.py` | 142 | `return 2.0 * abs(sum(v * _unit(-omega * t) for v, t in zip(y, times))) / len(times)` | returns arithmetic on a bare float |
| R1 | `physics/quantum/relativistic/klein.py` | 43 | `return math.sqrt(num / den)` | math.sqrt returns a bare float |
| R1 | `physics/quantum/relativistic/klein.py` | 49 | `return ((1.0 - k) / (1.0 + k)) ** 2` | returns arithmetic on a bare float |
| R5 | `physics/quantum/relativistic/klein.py` | 52 | `def matching(energy, height):` | matching (complex_multiply): the operation is defined in 16 modules: mathematics/quantity.py, physics/analytical/central.py, physics/analytical/section.py, physics/electromagnetism/induction/flux.py, physics/electromagnetism/optics/rays.py, physics/quantum/relativistic/dirac.py, physics/quantum/relativistic/klein.py, physics/kinematics/curvilinear.py, physics/rotation/closed_form_space.py, physics/rotation/frames.py, physics/rotation/space.py, physics/oscillation/closed_form.py, simulation/datasets/tycho.py, simulation/neptune.py, simulation/predictions.py, simulation/presets/tier5_newton_2.py |
| R1 | `physics/quantum/relativistic/klein.py` | 56 | `p = math.sqrt(energy * energy - 1.0)` | math.sqrt returns a bare float |
| R1 | `physics/quantum/relativistic/klein.py` | 58 | `q = math.sqrt(local * local - 1.0)` | math.sqrt returns a bare float |
| R1 | `physics/quantum/relativistic/klein.py` | 62 | `return r, t` | returns r, a name bound to a bare float |
| R1 | `physics/quantum/relativistic/klein.py` | 69 | `p = math.sqrt(energy * energy - 1.0)` | math.sqrt returns a bare float |
| R1 | `physics/quantum/relativistic/klein.py` | 71 | `q = math.sqrt(local * local - 1.0)` | math.sqrt returns a bare float |
| R1 | `physics/quantum/relativistic/klein.py` | 72 | `return t * t * q * (1.0 - local) / (p * (energy - 1.0))` | returns arithmetic on a bare float |
| R4 | `physics/quantum/relativistic/klein.py` | 80 | `d.check_resolution(width, dx)  # A16a.3` | cites A16a.3, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/quantum/relativistic/klein.py` | 82 | `math.exp(-((j * dx - centre) ** 2) / (4.0 * width * width)) * d._unit(momentum * j * dx)` | math.exp returns a bare float |
| R2 | `physics/quantum/relativistic/klein.py` | 104 | `if w < 1e-14 * peak:  # the Gaussian's spectral tails carry no weight; the others are checked` | the tolerance 1e-14 names no derivation on its line |
| R1 | `physics/quantum/relativistic/klein.py` | 106 | `energy = math.sqrt(1.0 + k * k)` | math.sqrt returns a bare float |
| R4 | `physics/quantum/relativistic/klein.py` | 108 | `weighted += w * reflection(energy, height)  # A16a.4: refuses a mode above the threshold` | cites A16a.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/quantum/relativistic/klein.py` | 109 | `return weighted / total` | returns arithmetic on a bare float |
| R4 | `physics/quantum/relativistic/klein.py` | 121 | `pot = [height if x > step_at else 0.0 for x in xs]  # A16a.4: a sharp step at a grid point` | cites A16a.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/quantum/relativistic/klein.py` | 122 | `phase = [complex(math.cos(v * dt / 2.0), -math.sin(v * dt / 2.0)) for v in pot]` | math.cos returns a bare float |
| R1 | `physics/quantum/relativistic/klein.py` | 122 | `phase = [complex(math.cos(v * dt / 2.0), -math.sin(v * dt / 2.0)) for v in pot]` | math.sin returns a bare float |
| R1 | `physics/quantum/relativistic/klein.py` | 122 | `phase = [complex(math.cos(v * dt / 2.0), -math.sin(v * dt / 2.0)) for v in pot]` | the builtin complex: a complex number is a named type |
| R4 | `physics/quantum/relativistic/klein_gordon.py` | 27 | `C = SPEED_OF_LIGHT.value  # m/s, exact (A11.2)` | cites A11.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R4 | `physics/quantum/relativistic/klein_gordon.py` | 29 | `HBAR_J = HBAR.value  # J s, exact (A14a.4)` | cites A14a.4, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 40 | `return math.sqrt((C * k) ** 2 + w * w)` | math.sqrt returns a bare float |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 67 | `arg = s * s * math.sin(k * dx / 2.0) ** 2 + half * half` | math.sin returns a bare float |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 68 | `return 2.0 * math.asin(math.sqrt(arg)) / dt` | math.asin returns a bare float |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 68 | `return 2.0 * math.asin(math.sqrt(arg)) / dt` | math.sqrt returns a bare float |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 68 | `return 2.0 * math.asin(math.sqrt(arg)) / dt` | returns arithmetic on a bare float |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 76 | `return C * C * (dt / dx) * math.sin(k * dx) / math.sin(w_h * dt)` | math.sin returns a bare float |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 76 | `return C * C * (dt / dx) * math.sin(k * dx) / math.sin(w_h * dt)` | math.sin returns a bare float |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 90 | `g = math.exp(-((x - x0) ** 2) / (4.0 * sigma * sigma))` | math.exp returns a bare float |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 92 | `carrier = complex(math.cos(k0 * x), math.sin(k0 * x))` | math.cos returns a bare float |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 92 | `carrier = complex(math.cos(k0 * x), math.sin(k0 * x))` | math.sin returns a bare float |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 92 | `carrier = complex(math.cos(k0 * x), math.sin(k0 * x))` | the builtin complex: a complex number is a named type |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 94 | `rate.append((-1j * w0 * g - v * dg) * carrier)  # A16a.2: the envelope moves at v` | a complex literal: a complex number is a named type |
| R4 | `physics/quantum/relativistic/klein_gordon.py` | 94 | `rate.append((-1j * w0 * g - v * dg) * carrier)  # A16a.2: the envelope moves at v` | cites A16a.2, but no raise, assert or require, check or refuse call on this line or the next names it in its failure |
| R1 | `physics/quantum/relativistic/klein_gordon.py` | 137 | `return (1.0 / (2.0 * sigma * k0)) ** 2` | returns arithmetic on a bare float |

## For the gate

Point 3 of item 110 asks three things of a tier whose code the gate reads. Each is answered here by a location, with
no fix.

### (a) Figures computed in floats and not labelled an estimate

Presets, explainers and readings: none exist for Tier 16a (see the top of this document).

In the lesson `docs/notes/tier_notes/tier16a.md`, figures that come from float arithmetic and are not labelled as estimates on
their line:

- line 170: `R̄ = Σ w_k R(E_k) / Σ w_k ... it equals 0.1474`, a weighted float sum over the packet's modes.
- line 184: `The prediction is R̄ = 0.147441`, the same sum at the convergence study's grid, float.
- lines 178 to 182: the table of measured R over (dx, dt), floats from the runs, with no uncertainty.
- line 188: the Richardson extrapolations `0.14294`, `0.14715`, `0.14742`, `0.147440`, floats; the order 2 is taken from
  the table, and the text says it is "not derived here".
- line 190: `R = 0.19018, 0.15777, 0.15000 and 0.14808` and the extrapolation `0.147440`, floats.
- line 192: `R(2) = (7 − 3√5)/2 = 0.145898`, exact in form, rounded in print.
- line 128: `2⟨E⟩ = 2 + ⟨p²⟩ = 2.00694`, float after the packet's exact variance.
- lines 123, 124, 136: the measured frequency `2.00645` and amplitude `0.47886`, labelled "measured" on line 121, and the
  relative differences `0.32%` and `4.2%` derived from them.
- line 77: the estimate `5.4 × 10⁻⁴` is `(1/(2 k0 σ))²` with the packet's `σ = 3 pm` and `k0 = 7.2 × 10¹² m⁻¹`; it is
  labelled an estimate on its line.
- line 194: the study that produced the convergence table "ran a copy of `klein.scatter` written with fast transforms,
  outside the repository". Its figures are not reproducible from the repository, and the gate cannot check them.

Engine code, float values where the theory's quantity is a range (the tool's R1 rows above already name these: `dirac.py`
lines 27 to 142, `klein.py` lines 43 to 122, `klein_gordon.py` lines 40 to 137).

### (b) Historical figures not in a dataset record

- `docs/notes/tier_notes/tier16a.md` line 99: `Schrödinger (1930, source unverified here) named the oscillation
  zitterbewegung.` A date and an attribution with no record and no source read.
- lines 202 to 206: the bibliography of Klein (1926, 1929), Gordon (1926) and Dirac (1928) with DOIs. The notes say the
  originals were not read; the references are not dataset records.
- line 13: `mc² = 0.511 MeV for the electron`. The electron mass is a record in `physics/electromagnetism/charge/units.py`
  (`ELECTRON_MASS`, CODATA 2022); the note's rounding to 0.511 MeV is not the record's value.

No historical experiment is described in the tier's code or notes.

### (c) Dimension mismatches

Checked, none found in the notes: line 11 (`v_S = √(2E/m) = c √(2E/mc²)`), line 15 (`pc = √(E² + 2Emc²) = 1.4220 MeV`),
line 17 (`v_R = c² p / (E + mc²) = 0.9411 c`), line 77 (`k0 σ` dimensionless), line 115 (`x(t)` with `ħmc³/2E³ Q`
gives metres), line 117 (`ħ/2mc` is 0.5 in units ħ = c = m = 1).

In code:

- `physics/quantum/relativistic/klein_gordon.py:28`: `M_E = ELECTRON_MASS.value  # kg, CODATA 2018`. The record that
  `ELECTRON_MASS` reads is CODATA 2022 (`physics/electromagnetism/charge/units.py:60`). The comment names the wrong edition; the
  value is the record's, so the calculation uses CODATA 2022.
- `physics/quantum/relativistic/dirac.py:23` to `25`: `HBAR`, `C` and `M` are bare floats set to 1.0 (natural units of the
  tests). The module's docstring states the units; the tool's R1 rows above already name the floats.

## The merge into `main` (2026-10-17, owner item 110)

`prep/tier16a` (95ac5a3a) merged by the branch gate, reviewed by the merge lane. Done at the merge: 16a's engine
assumptions joined `readings.assumptions_held` and `docs/notes/ASSUMPTIONS.md` (A16a.1 to A16a.4 were in no table); (c), the
edition named at `klein_gordon.py:28` (CODATA 2022, the record's), and the same correction in Tier 14a's
`constants.py`; (a), the lesson's float figures labelled estimates at the head of "The packet's numbers", and the
convergence study's table named not reproducible from the repository. No historical figure is shown as measured.

Open, as sprints on `main`: the R1 rows (the complex disc and the Fourier type of `mathematics_advanced.md` 2.1 and
2.3), the R4 and R5 rows, the convergence study's copy of `klein.scatter` added to the repository, Schrödinger's 1930
naming of zitterbewegung read, and an Opus audit of the tier.

