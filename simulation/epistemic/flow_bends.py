"""The assumptions of Tier 13a a scene may bend, each registered with its rule (A0.43). A logged re-opening of 13a.

- A13a.0.2: a diffusivity above zero. Bent to either sign, a dye grid may run the backward heat equation
  dc/dt = -|D| d2c/dx2, by the explicit scheme alone: every mode grows as exp(|D| k^2 t), the highest fastest.
- A13a.2.1: the incompressible velocity, its divergence removed by the pressure projection. Bent off, the periodic
  vortex is carried by its own velocity and nothing removes the divergence the upwind step leaves.
- A13a.2.2: a viscosity above zero (Re above zero). Bent to either sign, the lid-driven cavity may run at a Reynolds
  number below zero: the viscous term then steepens the velocity in place of smoothing it.

Each check that enforces an assumption reads the scene's rule on its own line: the grid in simulation/grid_field.py,
the flows in simulation/flow_grid.py, the engine's own functions through their `signs` and `projected` arguments
(physics/continuum). None withdraws a conservation law the scene promises. The contract: docs/notes/UNIVERSES.md.
"""

from physics.continuum import cavity, diffusion
from simulation.epistemic import universe


def _switch(on):
    if not isinstance(on, bool):
        raise ValueError(f"on (True) or off (False), not {on!r}")
    return on


def _held(scene, cls):
    return [s for s in scene.systems() if isinstance(s, cls)]


# --- A13a.0.2: the sign of the diffusivity -------------------------------------------------


def _diffusivity_rule(signs):
    if signs == diffusion.POSITIVE:
        return "dye runs from high to low: dc/dt = D d2c/dx2 with D above zero"
    return "D may be below zero: dc/dt = -|D| d2c/dx2 draws dye together, the backward heat equation"


def _diffusivity_admits(scene, signs):
    """Our universe's rule refuses a dye grid already holding a diffusivity below zero (A13a.0.2)."""
    from simulation.mixins import grid_field

    held = [g.name for g in _held(scene, grid_field.GridField) if g.diffusivity.upper < 0.0]
    if signs == diffusion.POSITIVE and held:  # A13a.0.2: ours takes a diffusivity above zero alone
        raise ValueError(f"the scene holds dye grids of a diffusivity below zero: {', '.join(held)} (A13a.0.2)")


universe.register_bend(
    "A13a.0.2",
    "The sign of the diffusivity",
    tier="13a",
    ours="dye runs from high to low: dc/dt = D d2c/dx2 with D above zero",
    parameter="the signs a diffusivity may take",
    kind="choice",
    choices=diffusion.SIGNS,
    ours_value=diffusion.POSITIVE,
    allowed="positive, or either sign and surely nonzero",
    meaning="A diffusivity below zero runs the diffusion equation backward in time: dye draws together and every "
    "mode of wavenumber k grows as exp(|D| k^2 t), the grid's highest mode fastest, until the values leave every "
    "bound. Only the explicit scheme takes it: Crank-Nicolson keeps r above zero (A13a.0.4). The closed form has no "
    "meaning for D below zero and stays refused. The dye's total is kept to rounding until the blow-up.",
    checked=diffusion.checked_signs,
    rule=_diffusivity_rule,
    admits=_diffusivity_admits,
)


# --- A13a.2.1: the pressure projection -----------------------------------------------------


def _projection_rule(on):
    if on:
        return "the pressure projection removes the velocity's divergence: the fluid is incompressible"
    return "no pressure acts: the velocity is carried by itself and nothing removes its divergence"


def _projection_changed(scene):
    """Each periodic vortex rebuilt from its start with the projection on or off (A13a.2.1)."""
    from simulation.mixins import flow_grid

    for flow in _held(scene, flow_grid.FlowField):
        flow.projected = scene.rule("A13a.2.1")  # A13a.2.1, as the universe has it
        flow.reset()


def _projection_admits(scene, on):
    from simulation.mixins import flow_grid

    held = [f.name for f in _held(scene, flow_grid.FlowField) if f.flow != "taylor_green"]
    if not on and held:  # A13a.2.1: the bend reaches the periodic vortex alone
        raise ValueError(f"the scene holds walled flows, whose pressure is their wall's: {', '.join(held)} (A13a.2.1)")


universe.register_bend(
    "A13a.2.1",
    "The pressure projection",
    tier="13a",
    ours="the pressure projection removes the velocity's divergence: the fluid is incompressible",
    parameter="the projection",
    kind="switch",
    ours_value=True,
    allowed="on or off",
    meaning="Off, the periodic vortex is carried by its own velocity (the upwind step of A13a.1.1) and nothing "
    "removes the divergence the step leaves: the fluid compresses and rarefies, as a gas does, and its speeds pile "
    "up into the steep fronts of Burgers' equation. The walled flows keep the pressure their walls need and refuse "
    "the bend.",
    checked=_switch,
    rule=_projection_rule,
    admits=_projection_admits,
    changed=_projection_changed,
)


# --- A13a.2.2: the sign of the viscosity ---------------------------------------------------


def _viscosity_rule(signs):
    if signs == cavity.POSITIVE:
        return "the viscous term nu laplacian u smooths the velocity: nu above zero, so Re above zero"
    return "nu may be below zero: nu laplacian u steepens the velocity, a Reynolds number below zero"


def _viscosity_admits(scene, signs):
    from simulation.mixins import flow_grid

    held = [f.name for f in _held(scene, flow_grid.FlowField) if f.flow == "cavity" and f.reynolds < 0.0]
    if signs == cavity.POSITIVE and held:  # A13a.2.2: ours takes a Reynolds number above zero alone
        raise ValueError(f"the scene holds cavities of a Reynolds number below zero: {', '.join(held)} (A13a.2.2)")


universe.register_bend(
    "A13a.2.2",
    "The sign of the viscosity",
    tier="13a",
    ours="the viscous term nu laplacian u smooths the velocity: nu above zero, so Re above zero",
    parameter="the signs a viscosity may take",
    kind="choice",
    choices=cavity.SIGNS,
    ours_value=cavity.POSITIVE,
    allowed="positive, or either sign and surely nonzero",
    meaning="A viscosity below zero turns the viscous stress into a source: the lid's shear steepens in place of "
    "spreading, every mode of the velocity grows as exp(|nu| k^2 t) until the fluid outruns the lid and the step, its explicit "
    "bound read at the fastest face, is refused. Only the "
    "walled cavity takes it; the explicit step's bound reads |nu|.",
    checked=cavity.checked_signs,
    rule=_viscosity_rule,
    admits=_viscosity_admits,
)
