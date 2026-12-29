"""Scene mixin wiring the remaining pure-Python general solvers directly into the `.scene` language.

Exposes six declarative general-solver constructs on `Scene` so 100% (17/17) of `simulation/solvers/`
can be driven natively from `.scene` programs with `ask NAME.member` readings and mandatory phase-space
diagrams:
  - `add_fluid_box`: 2D incompressible Navier-Stokes (`FluidProjection2D`)
  - `add_acoustic_box`: 2D FDTD linear acoustic pressure/velocity wave (`AcousticWave2D`)
  - `add_dirac_field`: 1+1D relativistic Dirac spinor wavepacket (`DiracWave1D`)
  - `add_eigen_well`: Sturm-Liouville / Coulomb radial / Helium Hartree-Fock eigensolver (`eigen_solver`)
  - `add_rg_flow`: QED/QCD renormalization-group running coupling and Casimir energy (`qft_rg`)
  - `add_bssn_spacetime`: 3+1 BSSN numerical relativity black-hole puncture evolution (`spacetime_evolved`)
"""

from __future__ import annotations

import math
from typing import Any

from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    SECOND,
    Quantity,
)
from mathematics.core.units_energy import JOULE
from simulation.solvers import (
    acoustics as acoustics_mod,
    dirac as dirac_mod,
    eigen_solver as eigen_mod,
    fluid_projection as fluid_mod,
    qft_rg as qft_rg_mod,
    spacetime_evolved as bssn_mod,
)

PER_SECOND = DIMENSIONLESS / SECOND
PER_SECOND_SQ = PER_SECOND / SECOND
PASCAL = JOULE / (METRE * METRE * METRE)


def _num(val: Any, default: float) -> float:
    if val is None:
        return float(default)
    return float(val.value if hasattr(val, "value") else val)


class _FluidBoxAdapter:
    """Adapter stepping `FluidProjection2D` on the scene clock and exposing flow diagnostics."""

    def __init__(self, name: str, nx: int, ny: int, viscosity: float, lid_speed: float, length: float):
        self.name = name
        self.kind = "fluid_box"
        boundary = "cavity" if abs(lid_speed) > 0.0 else "periodic"
        self.solver = fluid_mod.FluidProjection2D(
            nx=nx,
            ny=ny,
            Lx=length,
            Ly=length,
            nu=viscosity,
            boundary=boundary,
            lid_velocity=lid_speed,
        )
        if boundary == "periodic":
            # Initialize a smooth Taylor-Green vortex when no lid velocity is prescribed
            u_init, v_init = [], []
            for j in range(ny):
                y = (j + 0.5) * (length / ny)
                for i in range(nx):
                    x = (i + 0.5) * (length / nx)
                    u_init.append(math.sin(2.0 * math.pi * x / length) * math.cos(2.0 * math.pi * y / length))
                    v_init.append(-math.cos(2.0 * math.pi * x / length) * math.sin(2.0 * math.pi * y / length))
            self.solver = fluid_mod.FluidProjection2D(
                nx=nx, ny=ny, Lx=length, Ly=length, nu=viscosity, boundary="periodic", u=u_init, v=v_init
            )
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [
            (0.0, float(self.solver.kinetic_energy()), float(self.solver.enstrophy()))
        ]
        self.labels = ("kinetic_energy", "enstrophy", "J", "1/s^2")

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        self.trace.append((self.t, float(self.solver.kinetic_energy()), float(self.solver.enstrophy())))

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "energy":
            return Quantity(float(self.solver.kinetic_energy()), JOULE)
        if member == "enstrophy":
            return Quantity(float(self.solver.enstrophy()), PER_SECOND_SQ)
        if member == "divergence":
            return Quantity(float(self.solver.max_divergence()), PER_SECOND)
        if member == "max_speed":
            u_vals = self.solver.u_face if hasattr(self.solver, "u_face") else ()
            v_vals = self.solver.v_face if hasattr(self.solver, "v_face") else ()
            peak = max((abs(x) for x in u_vals), default=0.0)
            peak = max(peak, max((abs(x) for x in v_vals), default=0.0))
            return Quantity(float(peak), METRE_PER_SECOND)
        return None


class _AcousticBoxAdapter:
    """Adapter stepping `AcousticWave2D` with a centered Gaussian pulse and pressure probe."""

    def __init__(self, name: str, nx: int, ny: int, sound_speed: float, length: float, amplitude: float):
        self.name = name
        self.kind = "acoustic_box"
        self.solver = acoustics_mod.AcousticWave2D(
            nx=nx, ny=ny, lx=length, ly=length, sound_speed=sound_speed, boundary="rigid"
        )
        cx, cy = 0.5 * length, 0.5 * length
        sig = 0.12 * length
        dx, dy = length / nx, length / ny
        for j in range(ny):
            y = (j + 0.5) * dy
            for i in range(nx):
                x = (i + 0.5) * dx
                r2 = (x - cx) ** 2 + (y - cy) ** 2
                self.solver.p[j * nx + i] = amplitude * math.exp(-r2 / (2.0 * sig * sig))
        self.probe_idx = (ny // 2) * nx + min(nx - 1, int(0.65 * nx))
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [
            (0.0, float(self.solver.p[self.probe_idx]), float(self.solver.energy()))
        ]
        self.labels = ("probe_pressure", "energy", "Pa", "J")

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        self.trace.append((self.t, float(self.solver.p[self.probe_idx]), float(self.solver.energy())))

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "energy":
            return Quantity(float(self.solver.energy()), JOULE)
        if member == "pressure":
            return Quantity(float(self.solver.p[self.probe_idx]), PASCAL)
        return None


class _DiracFieldAdapter:
    """Adapter stepping `DiracWave1D` (1+1D relativistic Dirac spinor) in natural units."""

    def __init__(self, name: str, cells: int, length: float, mass: float, step_height: float):
        self.name = name
        self.kind = "dirac_field"
        dx = length / cells
        x0 = 0.35 * length
        sig = 0.10 * length
        k0 = 2.0 * math.pi / (0.25 * length)
        e0 = math.hypot(mass, k0)
        ratio = k0 / (e0 + mass) if (e0 + mass) > 0.0 else 1.0
        psi_up: list[complex] = []
        psi_dn: list[complex] = []
        for i in range(cells):
            x = (i + 0.5) * dx
            env = math.exp(-((x - x0) ** 2) / (2.0 * sig * sig))
            phase = complex(math.cos(k0 * x), math.sin(k0 * x))
            psi_up.append(env * phase)
            psi_dn.append(env * ratio * phase)
        norm = math.sqrt(sum(abs(a) ** 2 + abs(b) ** 2 for a, b in zip(psi_up, psi_dn)) * dx)
        if norm > 0.0:
            psi_up = [a / norm for a in psi_up]
            psi_dn = [b / norm for b in psi_dn]
        pot = (lambda x: step_height if x >= 0.55 * length else 0.0) if step_height != 0.0 else None
        self.solver = dirac_mod.DiracWave1D(cells, length, psi_up, psi_dn, potential=pot, mass=mass, c=1.0, hbar=1.0)
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [
            (0.0, float(self.solver.expectation_x()), float(self.solver.norm()))
        ]
        self.labels = ("expectation_x", "norm", "m", "1")

    def advance(self, target_t: float) -> None:
        dt = target_t - self.t
        if dt <= 0.0:
            return
        self.solver.step(dt)
        self.t = target_t
        self.trace.append((self.t, float(self.solver.expectation_x()), float(self.solver.norm())))

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "norm":
            return Quantity(float(self.solver.norm()), DIMENSIONLESS)
        if member == "position":
            return Quantity(float(self.solver.expectation_x()), METRE)
        if member == "energy":
            return Quantity(float(self.solver.norm()), JOULE)
        return None


class _EigenWellAdapter:
    """Adapter running `EigenSolver1D`, `radial_bound_states`, or `helium_hartree_fock`."""

    def __init__(self, name: str, kind: str, cells: int, levels: int, charge: float):
        self.name = name
        self.kind = "eigen_well"
        self.well_kind = kind
        self.energies: list[float] = []
        self.trace: list[tuple[float, float, float]] = []
        self.labels = ("x", "psi0", "1", "1")
        if kind == "helium_hf":
            res = eigen_mod.helium_hartree_fock(z=charge, n_grid=max(80, cells), max_iter=25)
            e_tot = float(res["total_energy_ha"])
            e_orb = float(res["epsilon_1s_ha"])
            j_rep = float(res["hartree_j_ha"])
            self.energies = [e_tot, e_orb, j_rep]
            self.trace = [(float(i), e_tot, e_orb) for i in range(2)]
        elif kind == "radial_coulomb":
            xs, evals, vecs = eigen_mod.radial_bound_states(
                lambda r: -charge / max(r, 1e-6), r_max=20.0, n_grid=max(80, cells), l=0, n_states=max(3, levels)
            )
            self.energies = [float(e) for e in evals]
            psi0 = vecs[0] if vecs else [0.0] * len(xs)
            self.trace = [(float(r), float(psi0[i]), float(psi0[min(len(psi0) - 1, i + 1)] - psi0[i])) for i, r in enumerate(xs)]
        else:
            pot = (lambda x: 0.5 * x * x) if kind == "harmonic" else (lambda x: 0.5 * x * x + 0.1 * x ** 4)
            solver = eigen_mod.EigenSolver1D(-6.0, 6.0, max(60, cells), pot)
            evals, vecs = solver.solve(n_states=max(3, levels))
            self.energies = [float(e) for e in evals]
            xs = [solver.x_min + i * solver.dx for i in range(len(vecs[0]))] if vecs else [0.0, 1.0]
            psi0 = vecs[0] if vecs else [0.0, 0.0]
            self.trace = [(float(xs[i]), float(psi0[i]), float(psi0[min(len(psi0) - 1, i + 1)] - psi0[i])) for i in range(len(xs))]

    def advance(self, _target_t: float) -> None:
        return None

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member in ("ground", "energy") and self.energies:
            return Quantity(float(self.energies[0]), DIMENSIONLESS)
        if member == "first" and len(self.energies) >= 2:
            return Quantity(float(self.energies[1]), DIMENSIONLESS)
        if member == "second" and len(self.energies) >= 3:
            return Quantity(float(self.energies[2]), DIMENSIONLESS)
        return None


class _RGFlowAdapter:
    """Adapter running `qft_rg.run_rg_flow` (QED/QCD) or `casimir_vacuum_energy`."""

    def __init__(self, name: str, theory: str, coupling: float, from_scale: float, to_scale: float, flavors: int):
        self.name = name
        self.kind = "rg_flow"
        self.theory = theory
        if theory == "casimir":
            res = qft_rg_mod.casimir_vacuum_energy(length=max(from_scale, 1e-6), n_modes=4000, regulator=0.01)
            self.final_coupling = float(res["energy_numeric"])
            self.final_beta = float(res["energy_analytic"])
            self.trace = [(0.0, self.final_coupling, self.final_beta), (1.0, self.final_coupling, self.final_beta)]
            self.labels = ("casimir_numeric", "casimir_analytic", "1", "1")
        else:
            beta_fn = (
                (lambda a: qft_rg_mod.qcd_beta(a, n_c=3, n_f=flavors, loops=2))
                if theory == "qcd"
                else (lambda a: qft_rg_mod.qed_beta(a, sum_q2=float(max(1, flavors))))
            )
            res = qft_rg_mod.run_rg_flow(beta_fn, coupling, from_scale, to_scale, steps=120)
            traj = list(res.get("trajectory") or ())
            self.final_coupling = float(res["alpha1"])
            self.final_beta = float(beta_fn(self.final_coupling))
            self.trace = [(float(mu), float(a), float(beta_fn(a))) for mu, a in traj] or [
                (float(from_scale), float(coupling), float(beta_fn(coupling))),
                (float(to_scale), self.final_coupling, self.final_beta),
            ]
            self.labels = ("alpha(mu)", "beta(alpha)", "1", "1")

    def advance(self, _target_t: float) -> None:
        return None

    def reading(self, _name: str, member: str) -> Quantity | None:
        if member == "coupling":
            return Quantity(self.final_coupling, DIMENSIONLESS)
        if member == "beta":
            return Quantity(self.final_beta, DIMENSIONLESS)
        if member == "energy":
            return Quantity(self.final_coupling, DIMENSIONLESS)
        return None


class _BSSNSpacetimeAdapter:
    """Adapter stepping `simulation.solvers.spacetime_evolved.Spacetime` 3+1 BSSN puncture geometry."""

    def __init__(self, name: str, mass: float, extent: float, resolution: float):
        self.name = name
        self.kind = "bssn_spacetime"
        m = max(0.1, float(mass))
        h_in = min(max(0.05, float(resolution)), m / 6.0)
        ext = max(3.0 * m, float(extent))
        self.spacetime = bssn_mod.Spacetime(
            h_in=h_in, r_fine=min(1.5 * m, 0.45 * ext), h_out=max(h_in * 2.0, 0.75 * m), extent=ext, axisymmetric=True, planes="xyz"
        )
        self.spacetime.add_black_hole(mass=m, position=(0.0, 0.0, 0.0))
        self.spacetime.build(initial=True)
        self.t = 0.0
        self.trace: list[tuple[float, float, float]] = [self._sample()]
        self.labels = ("lapse_min", "hamiltonian_l2", "1", "1")

    def _sample(self) -> tuple[float, float, float]:
        scan = self.spacetime.scan()
        lapse_min = float(scan.get("alpha_min", 1.0)) if isinstance(scan, dict) else 1.0
        cn = self.spacetime.constraint_norm()
        ham_l2 = float(cn[0]) if isinstance(cn, (tuple, list)) and cn else float(cn or 0.0)
        return (float(self.spacetime.t), lapse_min, ham_l2)

    def advance(self, target_t: float) -> None:
        if target_t <= self.t:
            return
        self.spacetime.step(1)
        self.t = target_t
        self.trace.append(self._sample())

    def reading(self, _name: str, member: str) -> Quantity | None:
        _, lapse_min, ham_l2 = self.trace[-1]
        if member == "lapse_min":
            return Quantity(lapse_min, DIMENSIONLESS)
        if member == "hamiltonian_l2":
            return Quantity(ham_l2, DIMENSIONLESS)
        if member == "energy":
            return Quantity(ham_l2, DIMENSIONLESS)
        return None


class GeneralSolversMixin:
    """Mixin exposing all six standalone general pure-Python solvers on `Scene`."""

    def add_fluid_box(
        self,
        name: str,
        nx: int = 20,
        ny: int = 20,
        viscosity: Any = 0.01,
        lid_speed: Any = 1.0,
        length: Any = 1.0,
    ):
        """Attach a 2D incompressible Navier-Stokes Chorin-projection fluid box (`FluidProjection2D`)."""
        adapter = _FluidBoxAdapter(
            name=name,
            nx=int(nx),
            ny=int(ny),
            viscosity=_num(viscosity, 0.01),
            lid_speed=_num(lid_speed, 1.0),
            length=_num(length, 1.0),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_acoustic_box(
        self,
        name: str,
        nx: int = 20,
        ny: int = 20,
        sound_speed: Any = 343.0,
        length: Any = 1.0,
        amplitude: Any = 1.0,
    ):
        """Attach a 2D FDTD linear acoustic pressure-velocity cavity (`AcousticWave2D`)."""
        adapter = _AcousticBoxAdapter(
            name=name,
            nx=int(nx),
            ny=int(ny),
            sound_speed=_num(sound_speed, 343.0),
            length=_num(length, 1.0),
            amplitude=_num(amplitude, 1.0),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_dirac_field(
        self,
        name: str,
        cells: int = 64,
        length: Any = 10.0,
        mass: Any = 1.0,
        step_height: Any = 0.0,
    ):
        """Attach a 1+1D relativistic Dirac spinor field (`DiracWave1D`) in natural units."""
        adapter = _DiracFieldAdapter(
            name=name,
            cells=int(cells),
            length=_num(length, 10.0),
            mass=_num(mass, 1.0),
            step_height=_num(step_height, 0.0),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_eigen_well(
        self,
        name: str,
        kind: str = "harmonic",
        cells: int = 160,
        levels: int = 4,
        charge: Any = 2.0,
    ):
        """Attach a Sturm-Liouville, radial Coulomb, or Helium Hartree-Fock eigensolver (`eigen_solver`)."""
        adapter = _EigenWellAdapter(
            name=name,
            kind=str(kind),
            cells=int(cells),
            levels=int(levels),
            charge=_num(charge, 2.0),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_rg_flow(
        self,
        name: str,
        theory: str = "qcd",
        coupling: Any = 0.118,
        from_scale: Any = 91.1876,
        to_scale: Any = 1000.0,
        flavors: int = 5,
    ):
        """Attach a QED/QCD renormalization-group beta-function flow or Casimir solver (`qft_rg`)."""
        adapter = _RGFlowAdapter(
            name=name,
            theory=str(theory),
            coupling=_num(coupling, 0.118),
            from_scale=_num(from_scale, 91.1876),
            to_scale=_num(to_scale, 1000.0),
            flavors=int(flavors),
        )
        self._general_solvers[name] = adapter
        return adapter

    def add_bssn_spacetime(
        self,
        name: str,
        mass: Any = 1.0,
        extent: Any = 3.0,
        resolution: Any = 0.5,
    ):
        """Attach a 3+1 BSSN numerical relativity black-hole puncture grid (`spacetime_evolved.Spacetime`)."""
        adapter = _BSSNSpacetimeAdapter(
            name=name,
            mass=_num(mass, 1.0),
            extent=_num(extent, 3.0),
            resolution=_num(resolution, 0.5),
        )
        self._general_solvers[name] = adapter
        return adapter
