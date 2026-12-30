"""The Scene: bodies on one line, one clock, and the questions asked of them.

A Scene holds bodies (SceneObject), each moved by an engine Particle1D. step()
is the one place time advances: every body takes the same step at once, on the
scene's one clock (A0.22), each on its own particle with no effect on any other
(A0.23). After each step the scene checks every body against the calculator,
which follows the same history in closed form (A0.32), and raises
ValidationError if a body's range no longer overlaps the calculator's (A0.29).

A watch asks when something happens: a body reaching a position or a velocity,
or two bodies meeting. The scene notices an event at the end of the step that
crosses it (A0.27). It then proves a window around it: from the last moment the
watched difference was surely on one side to the first it was surely on the
other, running a copy of itself forward when the second moment lies ahead
(A0.28). The calculator's own moment for the event, and the bodies' states,
must lie inside the window for the event to be validated (A0.30).

A scene starts at t = 0 (A0.24). Edits at the start set the start; edits later
change the motion from that moment, and Reset discards them (A0.25). A
scheduled change adds to a body's acceleration from its moment, until its end if it has
one, and takes effect at the first step whose time reaches that moment (A0.26). Nothing
stops a body at a place or at another body
(A0.31). run() steps to the scene's stop, a finite one (A0.33).

A scene states its number of axes (A1.14): one, Tier 0's line, whose bodies are
Particle1Ds and whose values are quantities; or two or three, Tier 1's flat and
solid scenes, whose bodies are Particles and whose values are vectors. In a
scene of two or three axes a watch names its axis, and every crossing, window
and calculator's moment is worked out on that axis, by Tier 0's closed form on
its components (A1.15); every step checks every axis (A1.16), and every window
holds each axis's range (A1.17).

In two or three axes a body may have a mass (A2.17): Tier 2's particle, moved by
the forces on it; its acceleration comes from them (A2.11). Its named forces act
from when they are set until changed (A2.12), a push between two bodies is set
as an equal and opposite pair (A2.15), and the scene's one uniform field gives
each such body its weight, m g (A2.14). The calculator follows a = F / m, the
forces summed as the particle sums them, a new stretch at each change (A2.13).
A mass is chosen before a run (A2.16).

A body with a mass may have a radius, and a scene may collide its bodies,
"elastic" or "stick", both chosen before a run (A4.8). After each step every
pair touching while closing collides there and then, by Tier 4's closed form,
and the calculator starts a new stretch for each body from its new velocity
(A4.9). Every contact is logged and checked: momentum kept, and kinetic energy
kept if elastic, or the step fails (A4.10). A velocity a collision sets is no
motion for a watch, and starts the work account over (A4.11); a scene that does
not collide lets its bodies pass through each other (A4.12).

A scene chooses, before a run, the integrator its bodies with a mass are
stepped by: explicit Euler, Tier 0's and the default, symplectic Euler, or
velocity Verlet (A5.7); and whether they pull one another by gravitation
(A5.8). Under gravitation the motion has no closed form: those bodies are not
checked against a calculator and their events are undetermined (A5.9); the
whole system's momentum and mechanical energy are read instead (A5.10).
"""

import time
import bisect
import copy
import functools
import inspect
import logging
import math
from array import array

from physics.kinematics.line_particle import Particle1D
from mathematics.core import quantity as _quantity
from mathematics.core.quantity import outward_rounding
from physics.kinematics.rate_law import RateParticle1D
from physics.kinematics.vector_rate_law import RateParticle
from physics.kinematics import line_closed_form as closed_form
from mathematics.core.enforcement import decide, enforce, lifting
from simulation.epistemic.ledger import AssumptionLedger
from mathematics.core.quantity import (
    DIMENSIONLESS,
    METRE,
    METRE_PER_SECOND,
    METRE_PER_SECOND_SQUARED,
    SECOND,
    DimensionError,
    IndeterminateError,
    Quantity,
    between,
    decimal,
    require,
)
from mathematics.core.quantity import agrees as quantities_agree
from physics.kinematics import vector_closed_form as vector_calculator
from physics.kinematics.vector_particle import Particle
from mathematics.geometry.vector import AxisCountError, Vector, agrees
from physics.dynamics import closed_form as dynamics
from physics.dynamics import pairs
from physics.dynamics.particle import Particle as MassiveParticle
from mathematics.core.units_dynamics import KILOGRAM, NEWTON
from physics.energy import energy as energies
from physics.momentum import collisions as two_bodies
from physics.momentum import descartes
from physics.momentum import momentum as momenta
from physics.gravitation import gravity
from physics.relativity.general import clocks as weak_clocks  # A15a.5: a clock's excess rate
from physics.relativity.general import metric as weak_field  # A15a.1, A15a.3 (item 112)
from physics.gravitation import fields as environment
from physics.gravitation import laws as stepping
from physics.rotation import planet_frame
from physics.gravitation.units import GM, PLANETS, SIDEREAL_RATES, G
from mathematics.geometry import handedness as chirality
from mathematics.geometry.metric import EUCLIDEAN, METRICS
from physics.rotation import closed_form as turning
from physics.rotation.body import RigidBody
from mathematics.core.units_rotation import NEWTON_METRE, RADIAN_PER_SECOND
from physics.collision.static import StaticBody
from physics.constraints.friction import ReposeLaw, SaturatingRepose
from simulation.mechanics import action_watches
from simulation.mechanics import constraints as holding
from simulation.epistemic.data import ModelError
from physics.oscillation import air_drag, driving
from physics.oscillation import spring as elements
from physics.oscillation import stepping as spring_stepping
from physics.electromagnetism.charge import coulomb, electrostatics, magnetic
from physics.electromagnetism.charge import lorentz as lorentz_force
from physics.electromagnetism.charge.units import TESLA, VOLT_PER_METRE
from simulation.mechanics import charges as charging
from simulation.epistemic import bends  # noqa: F401  registers Tiers 0 to 6's bends (A0.43)
from simulation.observables import handedness as frame_sense  # A1.27: the frames' handedness, read
from simulation.epistemic import thermal_bends  # noqa: F401  registers Tier 12's bends (A0.43)
from simulation.epistemic import flow_bends  # noqa: F401  registers Tier 13a's bends (A0.43)
from physics.relativity.special import dynamics as dynamics_light
from physics.relativity.special import light_clock, lorentz
from simulation.mechanics import contacts as touching
from simulation.mechanics import frames, interactions, oscillation, rigidity
from simulation.spacetime import relativity
from simulation.mixins.brownian import BrownianMixin
from simulation.mixins.einstein import EinsteinMixin
from simulation.mechanics import lagrangian_systems as generalized
from simulation.mixins.counted import CountedMixin
from simulation.mixins.demon import DemonMixin
from simulation.mixins.flow_grid import FlowMixin
from simulation.mixins.grid_field import GridFieldMixin
from simulation.mixins.engines import EnginesMixin
from simulation.mixins.fluids import FluidsMixin
from simulation.mixins.induction import InductionMixin
from simulation.mixins.optics import OpticsMixin
from simulation.mixins.phase_patch import PhasePatchMixin
from simulation.mixins.prescribed import PrescribedMixin
from simulation.mixins.rockets import RocketsMixin
from simulation.mixins.wave_bench import WaveBenchMixin
from simulation.mixins.fields_that_move import MovingFieldsMixin
from simulation.mixins.gases import GasesMixin
from simulation.mixins.general_solvers import GeneralSolversMixin
from simulation.mixins.history import HistoryMixin, RatePhase
from simulation.mixins.spins import SpinsMixin
from simulation.mixins.spin_beam import SpinBeamMixin
from simulation.mixins.ghz_runs import GHZMixin
from simulation.mixins.expansion import ExpansionMixin  # Tier 18a: the expanding universe (A18.1)
from simulation.mixins.spacetime_world import SpacetimeMixin  # Tier 15b: the geometry of the sources (A15b.5)
from simulation.mixins.systems import SystemsMixin
from simulation.mixins.wave_function import WaveFunctionMixin  # Tier 14a: the wave function in the Scene (A14a.13)
from simulation.mixins.wave_plane import WavePlaneMixin  # Tier 14a: the plane wave function and the world's hbar (A14a.17)
from simulation.mixins.atom_world import AtomMixin  # Tier 16b: hydrogen-like atoms and the world's alpha (A16b.4)
from simulation.mixins.bodies_in_space import SpaceMixin
from simulation.epistemic import universe as universes
from simulation import world as world_module

logger = logging.getLogger(__name__)
from simulation.mixins.charges_and_springs import ChargesMixin, SpringsMixin
from simulation.mixins.constraints import ConstraintsMixin
from simulation.mixins.lagrangian import LagrangianMixin
from simulation.mixins.relativity import RelativityMixin
from simulation.scene_records import (
    AXES,
    COLLISIONS,
    DEFAULT_COLOR_PALETTE,
    DEFAULT_STEP_SIZE,
    DESCARTES_LEAST_COUNT,
    EXTREMUM_KINDS,
    LAWS,
    LOOKAHEAD_STEP_LIMIT,
    MOST_AXES,
    MOST_HALVINGS,
    QUARTER_TURN,
    ROUNDING,
    RUN_STEP_LIMIT,
    STATIC_COLOR,
    Collision,
    Occurrence,
    Phase,
    Reading,
    SceneObject,
    ScheduledAcceleration,
    ScheduledField,
    ScheduledForce,
    Spin,
    Trace,
    ValidationError,
    Watch,
    _ContactPlan,
    _Tracker,
    _closing_time,
    _covering,
    _descartes_after,
    _down,
    _embedded,
    _extremum_reading,
    _hull,
    _hull_velocity,
    _parts,
    _reverses,
    _shortest_time,
    _side,
    _sign,
    _turns_toward,
    _up,
    _whole,
    _widened,
    _with_axes,
)


class Scene(
    GeneralSolversMixin,
    ConstraintsMixin,
    ChargesMixin,
    SpringsMixin,
    LagrangianMixin,
    RelativityMixin,
    HistoryMixin,
    PrescribedMixin,
    RocketsMixin,
    SystemsMixin,
    WaveFunctionMixin,
    WavePlaneMixin,
    AtomMixin,
    SpaceMixin,
    SpinsMixin,
    SpinBeamMixin,
    GHZMixin,
    ExpansionMixin,
    SpacetimeMixin,
    EnginesMixin,
    CountedMixin,
    FluidsMixin,
    OpticsMixin,
    WaveBenchMixin,
    InductionMixin,
    MovingFieldsMixin,
    DemonMixin,
    BrownianMixin,
    GridFieldMixin, FlowMixin,
    EinsteinMixin,
    GasesMixin,
    PhasePatchMixin,
):
    """Bodies on a line, in a plane or in space, moved together on one clock."""

    figure_only = False  # True: a run drawn from its nominal values alone (the phase diagram), no error declared
    figure_seconds = None  # processor time a run made to be drawn may take; run() stops there, as at a limit

    def __init__(self, step_size=DEFAULT_STEP_SIZE, axes=1):
        self._axes = self._checked_axes(axes)
        self._objects = {}
        self._next_id = 1
        self._next_color = 0
        self._step_size = self._checked_step_size(step_size)
        self._epoch = 0.0 * SECOND
        self._steps_in_epoch = 0
        self._steps = 0
        self._time = 0.0 * SECOND
        self._schedule = []
        self._field_schedule = []  # A5.15: fields turned on or off at a moment
        self._applied = set()  # the scheduled changes made so far in this run
        self._ended = set()  # the scheduled contributions whose end has been made (A0.26)
        self._watches = []
        self._trackers = {}
        self._refusals = []  # (watch, IndeterminateError) the calculator met, for the window to show (A0.11)
        self._occurrences = {}
        self._action_watches = []  # A10.14: watches on the parts of an action world (simulation/mechanics/action_watches.py)
        self._general_watches = []  # threshold watches on general continuum solvers (`fluid_box`, `acoustic_box`, `microphone`, etc.)
        self._calculator_moments = {}
        self._stop = None
        self._rests = []  # (object id, watch): the body comes to rest where the watch fires (rest_when)
        self._rested = {}  # object id -> the fields a rest took it out of, put back by reset
        self._stopped = False
        self._lookahead = False
        self._traces = {}
        self._collisions = None
        self._log = []
        self._branches = {}  # A4.4: the branch each body carries on past a covered contact
        self._step_starts = {}  # A4.4: each body's state at the step's start, to re-step a pair
        self._joined = set()  # A4.9: the pairs a "stick" joined, each moving as one body
        self._held_pulls = {}  # A4.4: each body's acceleration held over a contact step, a range
        self._integrator = "explicit euler"
        self._action_bodies = {}  # A10.9: id -> [its action's system, its acceleration at the step's start]
        self._fields = {}  # name -> engine field (A5.15)
        self._members = {}  # name -> set of the ids of the bodies registered to it
        self._on = {}  # name -> whether the field acts
        self._laws_since = None  # A5.16: the system the laws are checked from; None, the start
        self._laws_start = None  # its totals: momentum, energy, angular momentum
        self._law_breaks = {}  # law -> the first moment in the stretch it was not kept
        self._law_checks = set()  # A5.22: the laws watched, each a warning when not kept
        self._world = None
        self._estimate_left_at = None  # A5.6: (the World, the moment its estimate stopped)
        self._contacts = touching.Contacts()  # Tier 7: restitution, pairs apart, the log
        self._charges = charging.Charges()  # Tier 11a: charges, sources, the Boris step
        self._constraints = holding.Constraints()  # Tier 8: friction, joints, the solver
        self._materials = {}  # Tier 9: a body's material, for its speed of sound (A9.20)
        self._oscillation = oscillation.Oscillation()  # Tier 9: springs, dashpots, drives
        self._lagrangian = generalized.Systems()  # Tier 10: systems in generalized coordinates
        self._field_worlds = {}  # annex C: worlds of fields and bodies from a density (simulation/field_world.py)
        self._equation_worlds = {}  # annex C: worlds of equations with no action (simulation/equation_world.py)
        self._general_solvers = {}  # general pure-Python solver adapters wired natively into .scene (fluid, acoustics, dirac, eigen, rg, bssn)
        self._planet_latitude = None  # A5.30: the planet does not turn unless the scene asks
        self._planet_spins = False  # A5.45: a centred planet turns only when the scene asks
        self._universe = universes.Universe()  # A0.43: the assumptions this scene bends
        self._bend_schedule = []  # [(t_s, assumption_id, value, applied)] for mid-run transitions
        self._assumption_events = []  # provenance log of bends applied at start or mid-run
        self._assumption_ledger = None  # AssumptionLedger when creative-mode lifting is active (A0.49)
        self._model_errors = {}  # A0.40: label -> ModelError, the scene's truncated theories
        self._relativity = relativity.Relativity()  # Tier 13b: Einstein's mechanics, clocks
        self._pairs = interactions.Pairs()  # A2.18: the pushes set as pairs
        self._frame = None  # A2.20: the frame the scene is read in; None, its own
        self._fictitious = True  # A2.20: whether the frame's forces are counted there
        self._em = None  # Tier 11c: the moving fields, made by the first call that needs them

    _edits = 0  # the calls so far that may have changed the state (state_key)

    def state_key(self):
        """Names the scene's state: the same key, the same state. It changes with every call that
        may change it (a step, an edit); a reading made at one key holds at it (readings.state_cached)."""
        return (id(self), self._edits)

    # --- the clock -------------------------------------------------------------------------

    @property
    def time(self):
        """The scene's one clock (A0.22)."""
        return self._time

    @property
    def step_size(self):
        return self._step_size

    def set_step_size(self, dt):
        """The time each step advances, surely positive (A0.35); a change
        mid-run takes effect from the next step."""
        self._step_size = self._checked_step_size(dt)
        self._epoch, self._steps_in_epoch = self._time, 0
        self._replan_rockets()  # A4.15: a first parcel is a flow times the step
        logger.info("set_step_size: %s", self._step_size)

    def _runs_backward(self):
        """Whether this scene's universe bends A0.17 to time that steps backward."""
        universe = getattr(self, "_universe", None)  # not yet made while __init__ checks its step
        return universe is not None and universe.value("A0.17") == "backward"

    def _checked_step_size(self, dt):
        require(dt, SECOND, "a step size")
        if self._runs_backward():  # A0.35, as the engine's A0.17 bent: surely negative
            if dt.upper >= 0.0:
                raise ValueError(f"a step size must be a surely negative time where time runs "
                                 f"backward (A0.17 bent), not {dt!r}")
        elif dt.lower <= 0.0:  # A0.35, as the engine's A0.17
            raise ValueError(f"a step size must be a surely positive time, not {dt!r}")
        return dt

    def _at_start(self):
        return self._steps == 0

    # --- the model errors the scene carries (A0.40) ---------------------------------------

    def carry_model_error(self, label, size, basis, source):
        """Declare a truncated theory's own error, a labelled standard uncertainty (A0.40).

        label: what is truncated, such as "conduction in a dilute gas"; one error per label, a
        second call under the same label replacing the first.
        size: a quantity at or above zero; basis: "first omitted term", "sourced estimate" or
        "fit residual"; source: where the size comes from, in words (docs/guides/data.md, "A model's
        own error"). The declaration belongs to the scene, so a reset keeps it. Returns the
        ModelError, which a comparison combines with the measured sigma in quadrature."""
        found = ModelError(size, basis, source)  # A0.40: refuses an unlabelled or negative one
        self._model_errors[label] = found
        return found

    def model_errors(self):
        """The model errors the scene carries, label to ModelError, in the order declared."""
        return dict(self._model_errors)

    # --- the universe: assumptions bent (A0.43) -------------------------------------------

    @property
    def universe(self):
        """The scene's universe: the assumptions it bends, and to what (A0.43)."""
        return self._universe

    def bend(self, assumption_id, value, *, mid_run=False):
        """A0.43: bend an assumption the code registers as bendable to `value`, within its
        allowed range, before a run or at any moment (when registered AT_ANY_MOMENT or when
        `mid_run=True` on non-structural bends). Logs every transition to `assumption_events()`."""
        bends.register_all()
        found = universes.bend_of(assumption_id)
        if not self._at_start() and found.when == universes.BEFORE_A_RUN:
            if not mid_run or assumption_id == "A1.14":  # A0.43: axis count cannot mutate mid-run
                raise ValueError(f"{assumption_id} ({found.title}) is bent before a run: reset first")
        old_shown = found.shown(self._universe.value(assumption_id))
        value = self._universe.checked(assumption_id, value)
        found.admits(self, value)  # A0.43: nothing the scene holds is left outside the rule
        self._universe.choose(assumption_id, value)
        found.changed(self)
        self._lagrangian.universe_changed(self._central_universe())  # A1.3, A5.3, as bent
        self._world = None
        self._edits += 1
        self._assumption_events.append(
            {
                "time_s": float(self._time.value),
                "step": int(self._steps),
                "assumption_id": assumption_id,
                "title": found.title,
                "old_value": old_shown,
                "new_value": found.shown(value),
                "mid_run": not self._at_start(),
                "withheld": sorted(self._universe.withheld(self).keys()),
            }
        )
        logger.info("bend: %s = %s (t=%.6g)", assumption_id, found.shown(value), float(self._time.value))

    def schedule_bend(self, at_time, assumption_id, value):
        """Schedule a mid-simulation assumption bend to take effect once clock reaches `at_time` (s)."""
        bends.register_all()
        found = universes.bend_of(assumption_id)
        if assumption_id == "A1.14":
            raise ValueError("A1.14 (number of axes) cannot be scheduled mid-run (A0.43)")
        t_val = float(at_time.value) if isinstance(at_time, Quantity) else float(at_time)
        if t_val < 0.0:
            raise ValueError(f"scheduled bend time must be non-negative, got {t_val}")
        checked_val = self._universe.checked(assumption_id, value)
        self._bend_schedule.append([t_val, assumption_id, checked_val, False])
        self._bend_schedule.sort(key=lambda item: item[0])

    def _apply_scheduled_bends(self):
        if not self._bend_schedule:
            return
        now = float(self._time.value)
        for item in self._bend_schedule:
            if not item[3] and now + 1e-15 >= item[0]:
                item[3] = True
                self.bend(item[1], item[2], mid_run=True)

    def assumption_events(self):
        """Chronological log of all initial and mid-run assumption bends applied on this scene."""
        return [dict(e) for e in self._assumption_events]

    @property
    def assumption_ledger(self):
        """Active creative-mode `AssumptionLedger`, or None in strict mode (A0.49)."""
        return self._assumption_ledger

    def lift(self, assumption_id, kinds=None):
        """Lift a non-HELD assumption on this scene, recording triggered checks in `assumption_ledger`."""
        if self._assumption_ledger is None:
            self._assumption_ledger = AssumptionLedger(clock=lambda: float(self._time.value))
        self._assumption_ledger.lift(assumption_id, kinds=kinds)
        return self._assumption_ledger

    def lift_tier(self, tier, kinds=None):
        """Lift all non-HELD assumptions of `tier` on this scene, recording checks in `assumption_ledger`."""
        if self._assumption_ledger is None:
            self._assumption_ledger = AssumptionLedger(clock=lambda: float(self._time.value))
        self._assumption_ledger.lift_tier(tier, kinds=kinds)
        return self._assumption_ledger

    def unlift(self, assumption_id):
        """Stop lifting `assumption_id` on this scene."""
        if self._assumption_ledger is not None:
            self._assumption_ledger.unlift(assumption_id)

    def unbend(self, assumption_id):
        """A0.43: give the assumption our universe's rule again."""
        self.bend(assumption_id, universes.bend_of(assumption_id).ours_value)

    def bends(self):
        """{assumption id: value} for every assumption this scene bends (A0.43)."""
        return dict(self._universe.bent)

    def rule(self, assumption_id):
        """The assumption's parameter in this scene's universe: its bend, or ours (A0.43)."""
        return self._universe.value(assumption_id)

    # --- the number of axes -----------------------------------------------------------------

    @property
    def axes(self):
        """How many axes the scene has: 1, 2 or 3 (A1.14)."""
        return self._axes

    def set_axes(self, axes):
        """The scene's number of axes (A1.14): chosen freely while it holds no body.
        With bodies, before a run, a plane becomes space and space a plane. From two
        axes to three, every vector the scene holds gains a z of exactly zero, so
        every body stays in the plane z = 0, moving in it. From three to two, every
        vector must have a z of exactly zero (every body in the plane z = 0, moving,
        pushed and accelerated in it, the field lying in it) and no watch may ask
        along z, or the change is refused, naming what lies out of the plane. A
        line's bodies move along x of a plane or of space, zero on the other axes (re-opened,
        Stop 1), and a plane's or space's bodies lying on x, with no mass, are a line's again; a
        body on a rate law (A0.47) stays a line's; a rigid body turns in a plane (A6.9) and
        keeps its two."""
        axes = self._checked_axes(axes)
        if max(axes, self._axes) > 3 and axes != self._axes and (self._objects or self._fields):
            raise ValueError("a space of four axes is chosen while the scene holds no body and "
                             "no field (A1.14)")  # fmt: skip
        paths = self._paths_in_axes(axes) if axes != self._axes else None  # A1.14: checked first
        if axes != self._axes and self._objects:
            self._change_dimension(axes)
        if paths is not None:
            self._prescribed_paths().clear()  # the paths made of the new axes, in their own registry
            self._prescribed_paths().update(paths)
        self._axes = axes
        self._planet_in_axes()
        logger.info("set_axes: %s", axes)

    def _planet_in_axes(self):
        """A5.27: the planet's centre straight below the origin, in the scene's axes;
        a line has no planet."""
        planet = self._fields.get("planet")
        if planet is None or planet.centre.axes == self._axes:
            return
        if self._axes == 1:
            for registry in (self._fields, self._members, self._on):
                registry.pop("planet")
            return
        self._fields["planet"] = environment.PlanetField(
            planet.planet, self._axes, planet.formulation, planet.centred, planet.degree
        )

    def _change_dimension(self, axes):
        """A1.14: the plane made space, or space a plane, with every body kept where
        it is; the scene then starts again from its start, in its new number of axes."""
        if axes == 1:  # A1.14, re-opened (Stop 1): a plane's or space's bodies lying on x are a line
            for obj in self._objects.values():
                if obj.mass is not None or obj.shape is not None or obj.static:
                    raise ValueError(f"{obj.name} has a mass or a shape: a line holds Tier 0's bodies alone")
        if not self._at_start():
            raise ValueError("the number of axes is chosen before a run: reset first")
        for obj in self._objects.values():
            if obj.shape is not None:  # A6.9
                raise ValueError(f"{obj.name} is a rigid body, which turns in a plane (A6.9)")
            if obj.static:  # A7.12
                raise ValueError(f"{obj.name} is a static body, which lies in a plane (A7.12)")
        held = self._held_vectors()
        if axes == 1:  # every y and z must be exactly zero: the motion lies along x, and is a line's
            for what, vector in held:
                if any(c.value != 0.0 or c.radius != 0.0 for c in vector.components[1:]):
                    raise ValueError(f"{what} has a part off the x axis: a line holds motion along x alone")
            if any(w.axis not in (None, 0) for w in self._watches):
                raise ValueError("a watch asks along y or z, which a line has not")
            for watch in self._watches:
                watch.axis = None
        elif self._axes == 1:  # A1.14, re-opened: a quantity along x becomes a vector with zeros elsewhere
            for watch in self._watches:
                watch.axis = 0
        if axes == 2 and self._axes != 1:
            for what, vector in held:
                z = vector.components[2]
                if z.value != 0.0 or z.radius != 0.0:
                    raise ValueError(
                        f"{what} has z = {z}: in a plane every body lies and moves in z = 0"
                    )
            for watch in self._watches:
                if watch.axis == 2:
                    raise ValueError(f"{watch} asks along z, which a plane has not")
        if self._axes == 1:  # a quantity along x: a vector of x and exact zeros (A1.14, re-opened)
            made = {id(q): _embedded(q, axes) for _, q in held}
        elif axes == 1:
            made = {id(vector): vector.components[0] for _, vector in held}
        else:
            made = {id(vector): _with_axes(vector, axes) for _, vector in held}
        for obj in self._objects.values():
            obj.start = tuple(None if v is None else made[id(v)] for v in obj.start)
            if obj.given_a is not None:
                obj.given_a = made[id(obj.given_a)]
            obj.start_forces = {k: made[id(f)] for k, f in obj.start_forces.items()}
            obj.forces = {k: made[id(f)] for k, f in obj.forces.items()}
            if self.on_rate_law(obj):  # A0.47: v = k x on each axis, the line's step along x
                made_rate = RateParticle1D if axes == 1 else RateParticle
                obj.particle = made_rate(obj.start[0], obj.particle.rate)
            elif obj.mass is None:  # every particle made anew before any is read again
                obj.particle = Particle1D(*obj.start) if axes == 1 else Particle(*obj.start)
            else:
                obj.particle = MassiveParticle(
                    x=obj.start[0], v=obj.start[1], mass=obj.mass, signs=self.rule("A2.2")
                )  # A2.2, as the universe has it
        for change in self._schedule:
            if isinstance(change, ScheduledForce):
                change.force = None if change.force is None else made[id(change.force)]
            else:
                change.acceleration = made[id(change.acceleration)]
        for found in self._fields.values():
            if isinstance(found, environment.UniformField):
                found.g = made[id(found.g)]
        self._axes = axes
        self._planet_in_axes()
        self.reset()

    def _held_vectors(self):
        """[(what, vector)]: every vector the scene holds, named: each body's start
        and forces, each scheduled change, the uniform field's g."""
        found = []
        for obj in self._objects.values():
            for role, value in zip(("position", "velocity", "acceleration"), obj.start):
                if value is not None:
                    found.append((f"{obj.name}'s {role}", value))
            if obj.given_a is not None:
                found.append((f"{obj.name}'s given acceleration", obj.given_a))
            for forces in (obj.start_forces, obj.forces):
                found += [(f"{obj.name}'s force {k!r}", f) for k, f in forces.items()]
        for change in self._schedule:
            value = getattr(change, "force", None) or getattr(change, "acceleration", None)
            if value is not None:
                found.append((f"the change {change}", value))
        for name, field in self._fields.items():
            if isinstance(field, environment.UniformField):
                found.append((f"the {name}'s g", field.g))
        return found

    def _checked_axes(self, axes):
        most = self._universe.value("A1.14") if hasattr(self, "_universe") else MOST_AXES
        if axes not in AXES and not (isinstance(axes, int) and 4 <= axes <= most):  # A1.14
            raise ValueError(f"a scene has 1, 2 or 3 axes, not {axes!r} (A1.14)")
        return axes

    def _checked(self, value, dimension, role):
        """A1.14: a value of the dimension its role needs, and on a line a
        quantity, else a vector of the scene's number of axes."""
        if self._axes == 1:
            return require(value, dimension, role)
        if not isinstance(value, Vector):
            raise TypeError(f"{role} in a scene of {self._axes} axes is a vector, not {value!r}")
        if value.dimension != dimension:
            raise DimensionError(f"{role} must be in {dimension}, not {value.dimension}: {value}")
        if value.axes != self._axes:
            raise AxisCountError(f"{role} needs {self._axes} axes in this scene, not {value.axes}")
        return value

    # --- bodies -----------------------------------------------------------------------------

    def add_object(self, name, x, v, a, color=None):
        """A new body at position x, moving at v, with acceleration a. Its start
        is these values: at t = 0, whenever it was added."""
        if self._axes == 1:  # A1.14: a line's bodies are Tier 0's, a plane's or a solid's Tier 1's
            bends.lattice_admits(self, name, x, v)  # A0.2: on a lattice a place and a velocity are whole cells
            particle = Particle1D(x=x, v=v, a=a)
        else:
            particle = Particle(x=x, v=v, a=a)
            self._checked(particle.x, METRE, "a position x")
        object_id = f"obj{self._next_id}"
        self._next_id += 1
        if color is None:
            color = DEFAULT_COLOR_PALETTE[self._next_color % len(DEFAULT_COLOR_PALETTE)]
            self._next_color += 1
        phases = [Phase(self._time, particle.x, particle.v, particle.a)]  # given, no forces
        if self.rule("A1.5").value != 0.0 and self._axes == 2:  # A1.5 bent: the axes talk
            phases[0].coupling = self.rule("A1.5")
        obj = SceneObject(object_id, name, color, particle, (x, v, a), phases)
        if self._relativity.on:  # A13.27: its given acceleration is its proper acceleration
            self._relativity.adopt(obj, self)
            obj.phases = [self._phase(obj, obj.particle.x, obj.particle.v, "start")]
        self._objects[object_id] = obj
        self._traces[object_id] = Trace(self._axes)
        self._record(obj)
        logger.info("add_object: %s %r x=%s v=%s a=%s", object_id, name, x, v, a)
        return obj

    def add_body(self, name, x, v, mass=None, color=None, radius=None, gm=None):
        """A new body with a mass (Tier 2): at position x, moving at v, moved by
        the forces set on it and by the scene's field. Only in two or three
        axes (A2.17). A radius, a length, lets it collide (Tier 4, A4.8).

        A body is given by its mass, or by its gravitational parameter gm, G M in m^3/s^2,
        where that is what is measured, as for the Sun, the planets and the Moon (A5.43). Its
        pull is then G M itself, carrying G M's range alone; its mass, for its inertia, is
        G M / G, with G's range."""
        if self._axes == 1:  # A2.17
            raise ValueError("a body with a mass needs a scene of two or three axes")
        if (mass is None) == (gm is None):  # A5.43: a mass or a G M, one of the two
            raise ValueError("a body is given by its mass or by its G M, one of the two (A5.43)")
        if gm is not None:
            require(gm, GM, "a body's G M")  # A5.43: G M in m^3/s^2
            mass = gm / G  # A5.43: the inertia's mass, G's range in it; the pull keeps G M
        particle = MassiveParticle(x=x, v=v, mass=mass, signs=self.rule("A2.2"))  # A2.2
        self._checked(particle.x, METRE, "a position x")
        object_id = f"obj{self._next_id}"
        self._next_id += 1
        if color is None:
            color = DEFAULT_COLOR_PALETTE[self._next_color % len(DEFAULT_COLOR_PALETTE)]
            self._next_color += 1
        obj = SceneObject(object_id, name, color, particle, (x, v, None), [], particle.mass)
        obj.gm = gm  # A5.43: the pull's G M, or None for G m
        obj.radius = None if radius is None else self._checked_radius(radius)
        for name in self._fields:  # A5.15: a new body is registered to every field
            self._members[name].add(object_id)
        if self._relativity.on:  # A13.6: a body at any speed below c
            self._relativity.adopt(obj, self)
        obj.phases = [self._phase(obj, obj.particle.x, obj.particle.v, "start")]
        self._objects[object_id] = obj
        self._traces[object_id] = Trace(self._axes)
        self._world = None
        self._record(obj)
        logger.info("add_body: %s %r x=%s v=%s mass=%s", object_id, name, x, v, mass)
        return obj

    # --- rigid bodies (Tier 6) -----------------------------------------------------------

    def add_rigid_body(self, name, x, v, mass, shape, orientation=None, omega=None, color=None):
        """A new rigid body (Tier 6): a body with a mass and a shape, at x moving at
        v, facing `orientation` (radians, counterclockwise from x; zero if None) and
        turning at `omega` (rad/s; zero if None). Only in a plane (A6.9)."""
        if self._axes != 2:
            raise ValueError("a rigid body turns in a plane: its scene has two axes (A6.9)")
        self._norm_refuses("a rigid body, its contacts' energies")  # A1.26
        self._hand_refuses("a rigid body, its torques and contacts")  # A1.27
        if self._relativity.on:  # A13.14: a rigid body is A7.21's limit of infinite sound
            raise relativity.RelativityError(relativity.RIGID_BODY)
        obj = self.add_body(name, x, v, mass, color=color)
        obj.particle = RigidBody(
            x, v, mass, shape, orientation, omega, self.rule("A2.2")
        )  # A2.2, as the universe has it
        obj.shape = shape
        obj.start_spin = (obj.particle.orientation, obj.particle.omega)
        obj.spins = [self._spin(obj, *obj.start_spin, "start")]
        self._world = None
        logger.info("add_rigid_body: %s %r shape=%s", obj.id, name, shape)
        return obj

    def _rigid(self, object_id):
        obj = self._objects[object_id]
        if obj.shape is None:
            raise ValueError(f"{obj.name} is no rigid body: it has no shape to turn")
        return obj

    def _spin(self, obj, theta0, omega0, cause):
        """A new stretch of turning from now, under the torques in force (A6.11)."""
        total = 0.0 * NEWTON_METRE
        for tau in obj.torques.values():
            total = total + tau
        held = self._constraints.torque_on(obj.id)
        if held is not None:  # A8.10: the constraints' torque acts through the next step
            total = total + held
        alpha = turning.angular_acceleration(total, obj.particle.inertia)
        return Spin(self._time, theta0, omega0, alpha, cause, dict(obj.torques))

    def torques(self, object_id):
        """The rigid body's named torques now (A6.10)."""
        return dict(self._rigid(object_id).torques)

    def set_torque(self, object_id, name, torque):
        """A6.10: the rigid body's torque `name`, in N m, counterclockwise positive,
        from now until changed; None ends it. At the start it is part of the start."""
        obj = self._rigid(object_id)
        if torque is not None:
            require(torque, NEWTON_METRE, "a torque")
            obj.torques[name] = torque
        else:
            obj.torques.pop(name, None)
        theta, omega = obj.particle.orientation, obj.particle.omega
        if self._at_start():
            obj.start_torques = dict(obj.torques)
            obj.spins = [self._spin(obj, theta, omega, "start")]
        else:
            last = obj.spins[-1].state(self._time)
            obj.spins.append(self._spin(obj, last[0], last[1], None))
        logger.info("set_torque: %s %s = %s at t=%s", object_id, name, torque, self._time)

    def set_orientation(self, object_id, orientation):
        """A6.11: the rigid body's angle, in radians, set by hand: at the start its
        start, later a jump from this moment."""
        self._set_spin(object_id, orientation, None, "orientation")

    def set_omega(self, object_id, omega):
        """A6.11: the rigid body's angular velocity, rad/s, set by hand."""
        self._set_spin(object_id, None, omega, "omega")

    def _set_spin(self, object_id, orientation, omega, cause):
        """An angle or a spin set by hand: at the start the start, later a new
        stretch of the turning calculator from this moment (A6.11)."""
        obj = self._rigid(object_id)
        body = obj.particle
        if orientation is not None:
            require(orientation, DIMENSIONLESS, "an orientation")
            body.orientation = orientation
        if omega is not None:
            require(omega, RADIAN_PER_SECOND, "an angular velocity")
            body.omega = omega
        self._contacts.forget(object_id)  # A7.16: turned by hand, no longer known apart
        if self._at_start():
            obj.start_spin = (body.orientation, body.omega)
            obj.spins = [self._spin(obj, body.orientation, body.omega, "start")]
        else:
            obj.spins.append(self._spin(obj, body.orientation, body.omega, cause))
            self._laws_restart(f"a body's {cause} was set by hand")
        logger.info("set_%s: %s at t=%s", cause, object_id, self._time)

    def turning_of(self, object_id):
        """The rigid body's turning now beside the calculator's: orientation,
        angular velocity, angular acceleration, moment of inertia, named torques,
        angular momentum about its centre and rotational kinetic energy (A6.12)."""
        obj = self._rigid(object_id)
        body = obj.particle
        theta, omega = obj.spins[-1].state(self._time)
        return {
            "shape": obj.shape,
            "orientation": body.orientation,
            "omega": body.omega,
            "alpha": obj.spins[-1].alpha,
            "inertia": body.inertia,
            "torques": dict(obj.torques),
            "angular_momentum": body.angular_momentum(),
            "rotational_energy": body.rotational_kinetic_energy(),
            "calculator_orientation": theta,
            "calculator_omega": omega,
        }

    # --- contacts (Tier 7) -------------------------------------------------------------

    def add_static_body(self, name, x, shape, orientation=None, color=None):
        """Add a floor or a wall of `shape` at x, turned by `orientation` (radians; zero if None).

        It never moves, has no mass, and stands outside the system. It lies in a plane, so the
        scene has two axes (A7.12).
        """
        if self._axes != 2:  # A7.12
            raise ValueError("a static body lies in a plane: its scene has two axes (A7.12)")
        self._norm_refuses("a static body, its contacts' energies")  # A1.26
        self._hand_refuses("a static body, its contacts")  # A1.27
        particle = StaticBody(x, shape, orientation)
        object_id = f"obj{self._next_id}"
        self._next_id += 1
        start = (particle.x, particle.v, particle.a)
        phases = [Phase(self._time, *start)]
        obj = SceneObject(object_id, name, color or STATIC_COLOR, particle, start, phases)
        obj.static = True
        self._objects[object_id] = obj
        self._traces[object_id] = Trace(self._axes)
        self._record(obj)
        logger.info("add_static_body: %s %r x=%s shape=%s", object_id, name, x, shape)
        return obj

    @property
    def restitution(self):
        """The coefficient of restitution of every pair without its own (A7.14)."""
        return self._contacts.restitution

    def set_restitution(self, e):
        """Set the scene's coefficient of restitution, chosen before a run (A7.14).

        e is a plain number within 0 (the points stay together) and 1 (elastic), or within the
        range a bend of A7.6 gives; or a law of the normal impact speed, a SpeedLaw such as
        simulation.datasets.ice_restitution.ice_law() (A7.23).
        """
        if not self._at_start():  # A7.14
            raise ValueError("restitution is chosen before a run (A7.14)")
        self._contacts.set_restitution(e, touching.restitution_rule(self))
        logger.info("set_restitution: %s", e)

    def set_pair_restitution(self, first_id, second_id, e):
        """Set the restitution of one pair of bodies, chosen before a run (A7.14).

        e of None gives the pair the scene's restitution again.
        """
        if not self._at_start():  # A7.14
            raise ValueError("restitution is chosen before a run (A7.14)")
        if first_id == second_id:
            raise ValueError("a restitution belongs to a pair of two bodies")
        self._objects[first_id], self._objects[second_id]  # bodies that are there
        self._contacts.set_pair(first_id, second_id, e, touching.restitution_rule(self))
        logger.info("set_pair_restitution: %s %s %s", first_id, second_id, e)

    def pair_restitution(self, first_id, second_id):
        """The restitution the pair meets with: its own, or the scene's (A7.14)."""
        return self._contacts.restitution_of(first_id, second_id)

    def pair_restitutions(self):
        """Each pair with its own restitution: [(first id, second id, e)]."""
        return [(*sorted(key), e) for key, e in self._contacts.pairs.items()]

    def contacts(self):
        """Every contact so far, island by island, in order (A7.17)."""
        return list(self._contacts.log)

    def contact_state(self):
        """The scene's contact state, for the contact step (simulation.contacts)."""
        return self._contacts

    def begin_after_contact(self, obj):
        """Begin a new stretch of a touched body's calculators (A7.15).

        Its calculator and its turning calculator start from the velocity and spin the contact
        set. Its watches start over (A4.11).
        """
        self._begin_phase(obj, edited="contact")
        theta, _ = obj.spins[-1].state(self._time)
        obj.spins.append(self._spin(obj, theta, obj.particle.omega, "contact"))
        self._refresh_watches(obj.id, teleported=True)

    def planet_variation(self, region, at):
        """How far the planet's pull anywhere in `region` can differ from its pull at `at`.

        A vector of bounds, axis by axis (A5.28). It is the bound on a contact's lag (A7.20),
        and zero with no planet.
        """
        planet = self._fields.get("planet")
        if planet is None:
            return Vector.zero(self._axes, METRE_PER_SECOND_SQUARED)
        return planet.variation(region, at, self.metric)

    def _massive(self, object_id):
        obj = self._objects[object_id]
        if obj.mass is None:
            raise ValueError(f"{obj.name} has no mass: its acceleration is given, not caused")
        return obj

    def set_material(self, object_id, material):
        """A9.20: the body's material, one of materials(), for its bar speed from the dataset
        and the rigid limit's band in its contacts' records (A9.14); None makes it rigid by
        assumption again (A7.21). A body with a shape alone has a length to cross."""
        obj = self._objects[object_id]
        if material is None:
            self._materials.pop(object_id, None)
            return
        if obj.shape is None:  # A9.20: a point has no length for sound to cross
            raise ValueError(f"{obj.name} is a point: a material's speed needs a body's length")
        if material not in rigidity.materials():  # A9.21: a material is a dataset's row
            raise ValueError(f"no material {material!r}; one of {', '.join(rigidity.materials())}")
        self._materials[object_id] = material
        logger.info("set_material: %s %s", object_id, material)

    def material(self, object_id):
        """The body's material, or None: rigid by assumption (A7.21)."""
        return self._materials.get(object_id)

    def materials(self):
        """The materials a body may be given, from the sound dataset (A9.21)."""
        return rigidity.materials()

    def set_mass(self, object_id, mass):
        """A2.16: a body's mass, chosen before a run; during one it changes only by what
        an engine sheds and the stages it drops (the spec's A2.1, re-opened at A4.15)."""
        obj = self._massive(object_id)
        if not self._at_start():  # A2.1, A4.15: during a run only an engine changes a mass
            raise ValueError("a mass is chosen before a run; during it only a rocket's engine "
                             "changes it (A2.1, A4.15)")  # fmt: skip
        if obj.shape is None:
            obj.particle = MassiveParticle(
                x=obj.particle.x, v=obj.particle.v, mass=mass, signs=self.rule("A2.2")
            )  # A2.2, as the universe has it
        else:  # A6.9: a rigid body keeps its shape, angle and spin; its inertia follows the mass
            old = obj.particle
            obj.particle = RigidBody(old.x, old.v, mass, obj.shape, old.orientation, old.omega)
            obj.spins = [self._spin(obj, *obj.start_spin, "start")]
        obj.mass = obj.particle.mass
        obj.gm = None  # A5.43: a mass set by hand is what is given; its pull is G m
        self._world = None
        self._restart(obj)
        self._refresh_watches(object_id, teleported=False)
        logger.info("set_mass: %s %s", object_id, mass)

    # --- integrators and gravitation (Tier 5) ----------------------------------------------

    @property
    def integrator(self):
        """The integrator bodies with a mass are stepped by (A5.7)."""
        return self._integrator

    def set_integrator(self, method):
        """Set the integrator of every body with a mass, chosen before a run (A5.7).

        method: "explicit euler" (Tier 0's, the default), "symplectic euler", "velocity verlet", or "stormer
        verlet" (Tier 9's split, A9.34: bodies on springs are stepped by Stormer-Verlet with their dashpots, friction
        and drag as exact dissipative flows; bodies of Tier 5's World by velocity Verlet, the same kicks and drifts).
        """
        if method not in stepping.METHODS and method != spring_stepping.SPLIT:
            known = sorted([*stepping.METHODS, spring_stepping.SPLIT])
            raise ValueError(f"an integrator is one of {known}, not {method!r}")
        if not self._at_start():
            raise ValueError("the integrator is chosen before a run")
        self._integrator, self._world = method, None
        logger.info("set_integrator: %s", method)

    def _free_integrator(self):
        """The integrator of the bodies Tier 5's World steps: the scene's, with Tier 9's split taken as velocity
        Verlet, whose kicks and drifts it is where no force depends on velocity (A9.34)."""
        return "velocity verlet" if self._integrator == spring_stepping.SPLIT else self._integrator

    # --- the environment: space and its fields (A5.15) ----------------------------------

    @property
    def metric(self):
        """The metric of the scene's space (A1.3): Euclidean unless the universe bends it."""
        return METRICS[self._universe.value("A1.3")]  # A1.3, as the universe has it (A0.43)

    def set_metric(self, name):
        """Set the scene's metric, chosen before a run (A1.3, A5.14).

        name: "euclidean", "manhattan" or "chebyshev". Every distance a field or a collision
        measures is the metric's, and everything else is as it was. A metric other than
        Euclid's bends A1.3 (A0.43): set_metric(name) is bend("A1.3", name).
        """
        if name not in METRICS:  # A5.14
            raise ValueError(f"a metric is one of {sorted(METRICS)}, not {name!r}")
        if not self._at_start():  # A5.14
            raise ValueError("the metric of space is chosen before a run")
        self.bend("A1.3", name)

    @property
    def norm(self):
        """The norm a vector's length is read by (A1.26): Euclid's unless the universe bends it.

        A1.3's metric measures how far apart two places are; the norm measures every other
        vector's length, a speed, a force's size, and the kinetic energy ½ m |v|².
        """
        return METRICS[self._universe.value("A1.26")]  # A1.26, as the universe has it (A0.43)

    def set_norm(self, name):
        """Set the norm of a vector's length, at any moment (A1.26): "euclidean", "manhattan"
        or "chebyshev" (the max norm). A norm other than Euclid's bends A1.26 (A0.43):
        set_norm(name) is bend("A1.26", name)."""
        self.bend("A1.26", name)

    def _norm_refuses(self, what):
        """A1.26: a part of the scene whose speeds and energies are read by Euclid's norm alone
        is refused while the universe bends the norm."""
        if self._universe.is_bent("A1.26"):  # A1.26: only Euclid's norm reads these parts
            raise ValueError(
                f"{what} reads its speeds by Euclid's norm alone, and is refused"
                f"{self._universe.named('A1.26')}"
            )

    # --- the handedness of frames (A1.27) ---------------------------------------------------

    def _hand_refuses(self, what):
        """A1.27: a part whose forces or fields take the engine's right-handed cross product is
        refused while the universe bends the frames to left-handed."""
        if self._universe.is_bent("A1.27"):  # A1.27: the engine's products stay right-handed
            raise ValueError(
                f"{what} takes the engine's right-handed cross product, which a left-handed "
                f"world does not reach, and is refused{self._universe.named('A1.27')}"
            )

    @property
    def handedness(self):
        """The sign of the scene's frames: +1 right-handed (our universe), -1 left-handed where
        the universe bends A1.27 (A1.27)."""
        return chirality.RIGHT if self._universe.value("A1.27") == "right" else chirality.LEFT

    def cross(self, a, b):
        """a × b in the scene's frames (A1.27): Vector.cross, its sign reversed where the universe
        bends A1.27 to a left-handed world. Every reading of a cross product goes through it."""
        return chirality.product(self.handedness, a, b)  # A1.27: the bend reverses the sign

    def frame_handedness(self):
        """The scene's own frame x, y, z, read by its cross product: right-handed or left, and
        the triple product whose sign gives it (A1.27)."""
        return frame_sense.frame(self)

    def fields(self):
        """The names of the scene's fields, in the order they were made (A5.15)."""
        return list(self._fields)

    def field(self, name):
        """A field as the scene holds it, as a dict.

        Its keys are "kind", "formulation", "on" and "members" (body ids). A uniform field adds
        "g", and a planet's pull adds "planet" and "g" at the ground (A5.27).
        """
        found = self._fields[name]
        info = {
            "kind": found.kind,
            "formulation": found.formulation,
            "on": self._on[name],
            "members": sorted(self._members[name] & set(self._objects)),
        }
        if isinstance(found, environment.UniformField):
            info["g"] = found.g
        if isinstance(found, environment.PlanetField):  # A5.27: its pull at the ground
            info["planet"] = found.planet
            ground = Vector.zero(self._axes, METRE)  # below the origin, or on the equator
            if found.centred:  # A5.27, centred: the ground along the first axis
                ground = Vector(found.radius, *([0.0 * METRE] * (self._axes - 1)))
            info["g"] = found.field_at(ground, metric=self.metric)
            info["centred"], info["degree"] = found.centred, found.degree  # A5.46
        return info

    def _add_field(self, name, made):
        """A field joins the scene with every body with a mass registered to it."""
        self._fields[name], self._on[name] = made, True
        self._members[name] = {o.id for o in self._massive_bodies()}

    def set_field_on(self, name, on):
        """Turn a field on or off at any moment (A5.15).

        Off, it gives its members nothing, and each member's calculator starts a new stretch.
        """
        if name not in self._fields:
            raise ValueError(f"the scene has no field {name!r}; its fields are {self.fields()}")
        self._on[name] = bool(on)
        self._fields_changed()
        logger.info("set_field_on: %s %s at t=%s", name, on, self._time)

    def set_formulation(self, name, formulation):
        """Set a field's formulation (A5.12, A5.15).

        "force": the force is the cause. "potential": the force is the negative gradient of the
        field's energy, -grad U.
        """
        if formulation not in environment.FORMULATIONS:
            raise ValueError(f"a formulation is one of {environment.FORMULATIONS}")
        self._fields[name].formulation = formulation
        self._fields_changed()
        logger.info("set_formulation: %s %s", name, formulation)

    def register(self, name, object_id):
        """Put a body with a mass in a field's set, so that the field acts on it (A5.15)."""
        self._massive(object_id)
        self._members[name].add(object_id)
        self._fields_changed()

    def unregister(self, name, object_id):
        """Take a body out of a field's set, so that the field gives it nothing (A5.15)."""
        self._members[name].discard(object_id)
        self._fields_changed()

    def remove_field(self, name):
        """Take a field out of the environment at any moment (A5.15)."""
        if name not in self._fields:
            raise ValueError(f"the scene has no field {name!r}")
        for registry in (self._fields, self._members, self._on):
            registry.pop(name)
        self._field_schedule = [c for c in self._field_schedule if c.name != name]
        self._fields_changed()
        logger.info("remove_field: %s at t=%s", name, self._time)

    def members(self, name):
        """The ids of the bodies a field acts on, if it is on."""
        return sorted(self._members[name] & set(self._objects))

    def _acts_on(self, name, obj):
        """Whether the field `name` is on and holds the body `obj`."""
        return name in self._fields and self._on[name] and obj.id in self._members[name]

    def _fields_changed(self, record=True):
        """Begin again after a change of the environment, which may have changed every force.

        At the start each calculator begins again. Later each starts a new stretch, recorded now
        unless a step records it. The World is made afresh (A5.15).
        """
        self._world = None
        for obj in self._massive_bodies():
            if self._at_start():
                self._restart(obj)
            else:
                self._begin_phase(obj)
                if record:
                    self._record(obj)
        for object_id in list(self._objects):
            self._refresh_watches(object_id, teleported=False)
        self._laws_restart("the environment changed")
        self._oscillation.forces_changed()  # A9.25: each closed form begins a new stretch
        self._charges.changed()  # A11.15

    def _laws_restart(self, reason):
        """Check the laws from now, over a new stretch (A5.16).

        A change of the environment, or a body moved by hand, begins a stretch over which each
        law the environment promises must hold. At the start, the start is that moment.
        """
        if self._at_start():
            return
        bodies = self._massive_bodies()
        self._laws_start, self._law_breaks = self._system_totals(), {}
        self._laws_since = {
            "time": self._time,
            "reason": reason,
            "x": {o.id: o.particle.x for o in bodies},
            "v": {o.id: o.particle.v for o in bodies},
            "omega": {o.id: o.particle.omega for o in bodies if o.shape is not None},
        }

    def _system_totals(self):
        """The bodies with a mass as one system now: {"momentum", "energy", "angular momentum"}.

        - momentum: the sum of m v;
        - energy: the kinetic energy (a rigid body adds I omega^2 / 2) and the potential energy
          of every acting field;
        - angular momentum, in a plane only: about the origin, each body's x cross m v and a
          rigid body's I omega.

        A total its ranges cannot decide is None (A0.11). Checked by the laws (A5.16).
        """
        if self._relativity.on:  # A13.9: the 4-momentum, rest energy and light included
            return self._relativity.totals(self)
        bodies = self._massive_bodies()
        if not bodies:
            return {}
        masses = [o.mass for o in bodies]
        xs, vs = [o.particle.x for o in bodies], [o.particle.v for o in bodies]
        found = {
            "momentum": momenta.total_momentum(list(zip(masses, vs)), self.rule("A2.2"))
        }  # A2.2, as the universe has it
        shed = self.shed_momentum()
        if shed is not None:  # A4.13, A4.14: the exhaust and the stages keep what they took
            found["momentum"] = found["momentum"] + shed
        try:
            total = None
            for obj, m, v in zip(bodies, masses, vs):
                # A2.2, A1.26: the sign of mass and the norm, as the universe has them
                k = energies.kinetic(m, v, self.rule("A2.2"), self.norm)
                if obj.shape is not None:
                    k = k + obj.particle.inertia * obj.particle.omega * obj.particle.omega * 0.5
                total = k if total is None else total + k
            if (
                self.acting_fields()
                or self._oscillation.springs
                or self._oscillation.contacts
                or self._charges.charges
            ):
                total = total + self.potential_energy(masses, xs)
            found["energy"] = total
        except IndeterminateError:  # a distance that may be zero within its range
            found["energy"] = None
        if self._axes == 2:
            spin = None
            for obj, x, v in zip(bodies, xs, vs):
                part = self.cross(x, v * obj.mass)  # A1.27: L flips in a left-handed world
                if obj.shape is not None:
                    part = part + obj.particle.inertia * obj.particle.omega
                spin = part if spin is None else spin + part
            found["angular momentum"] = spin
        return found

    def _check_laws(self):
        """Compare each law's total now with its total when the stretch began (A5.16).

        The first moment one disagrees is kept, so that a law broken and restored within a
        stretch is still known to have been broken.
        """
        if self._laws_start is None:
            return
        for law, now in self._system_totals().items():
            start = self._laws_start.get(law)
            if now is None or start is None or law in self._law_breaks:
                continue
            same = agrees(now, start) if isinstance(now, Vector) else quantities_agree(now, start)
            if not same:
                self._law_breaks[law] = self._time

    def law_breaks(self):
        """{law: the first moment in the present stretch its total disagreed with its start's}.

        It lists every law not kept at some step (A5.16).
        """
        return dict(self._law_breaks)

    def laws_since(self):
        """The system the laws are checked from, as it was when the present stretch began (A5.16).

        A dict of "time", "reason" and "x", "v", "omega" (each by body id). None when the
        stretch is the whole run, from the start.
        """
        return self._laws_since

    @property
    def gravitation(self):
        """Whether the scene has gravitation between bodies, on (A5.8)."""
        return "gravitation" in self._fields and self._on["gravitation"]

    def set_gravitation(self, on, reach=None):
        """Turn on or off the pull of the bodies with a mass on one another (A5.8).

        reach: where a bent power's pull equals Newton's, a length (A5.3); 1 m where not given. It changes
        nothing in our universe's inverse square.

        The pull is Newton's gravitation, beside the scene's field and the bodies' named forces.
        It is a field of the environment, every body with a mass registered to it (A5.15), and
        it can be turned on or off at any moment. Its members' motion has no closed form (A5.9).
        """
        if self._axes == 1:
            raise ValueError("gravitation between bodies needs a scene of two or three axes")
        if on and self._universe.is_bent("A2.3"):  # A2.3: Aristotle's step takes no pulls
            raise ValueError(f"this universe bends A2.3: {self._universe.rule('A2.3')}; its "
                             "step moves bodies by their own weight and pushes alone (A2.3)")  # fmt: skip
        if on:
            self._refuse_at_once(relativity.GRAVITY_AT_ONCE)  # A13.16: Newton's pull at once
        if on and "gravitation" not in self._fields:
            power = self.rule("A5.3")  # A5.3, the power of distance as the universe has it
            if self._axes > 3:  # A1.14, A5.3: Gauss's law in d axes, the pull as 1 / r^(d - 1)
                power = self._axes - 1
            rate = self.rule("A5.2")  # A5.2, G's rate of change as the universe has it
            inside = self.rule("A5.47")  # A5.47, a body inside a radius, as the universe has it
            self._add_field("gravitation", environment.Gravitation("force", power, rate, inside))
            if reach is not None:  # A5.3: the bent law matched to Newton's at the scene's reach
                if reach.dimension != environment.REACH.dimension or not reach.lower > 0.0:  # A5.3: a positive length
                    raise ValueError(f"gravitation's reach is a positive length, not {reach} (A5.3)")
                self._fields["gravitation"].reach = reach
            self._fields["gravitation"].at(self._time)  # A5.2: G as it is now
            self._fields_changed()
        elif "gravitation" in self._fields:
            self.set_field_on("gravitation", bool(on))
        logger.info("set_gravitation: %s", on)

    def _calculated(self, obj):
        """Whether a closed-form calculator follows the body (A5.9).

        Every body does, but those a field acts on whose force depends on where the bodies are.
        A planet's pull keeps a closed form, its error bounded (A5.28).
        """
        if obj.mass is None:
            return True
        if self.rule("A2.3").value != 0.0:  # A2.3: the calculator's closed form is F = m a
            return False
        if self._oscillation.holds(obj.id):  # A9.17: a held body has no constant acceleration
            return False
        if self._charges.holds(obj.id):  # A11.12: a charge is stepped by Boris
            return False
        return not any(
            self._acts_on(name, obj) and not made.uniform and not getattr(made, "approximable", 0)
            for name, made in self._fields.items()
        )  # A5.28: a planet's pull keeps a closed form, its error bounded

    def pulled(self, object_id):
        """Whether a field whose force depends on where the bodies are acts on the body.

        Then no closed form follows it (A5.9).
        """
        return not self._calculated(self._objects[object_id])

    def acting_fields(self):
        """The names of the fields that are on and act on some body (A5.15)."""
        return [n for n in self._fields if self._on[n] and self.members(n)]

    def _massive_bodies(self):
        """The bodies with a mass, in the order they were added."""
        return [o for o in self._objects.values() if o.mass is not None]

    def step_by_action(self, object_id):
        """A10.9: step a body with a mass by Stormer-Verlet, the variational step of its action
        L = 1/2 m |v|^2 - U (simulation/action_world.py, particle_system), U the planet's pull
        (A5.27); its accelerations are the Euler-Lagrange equations' by nested duals (A10.2), in
        the proven arithmetic. Each step's truncation, h^2/6 |a1 - a0| in place and h/6 |a1 - a0|
        in velocity, is added to its ranges, an estimate (A5.6). Chosen before a run."""
        from simulation.solvers import action_world
        obj = self._objects[object_id]
        if self._steps:
            raise ValueError("a body's step is chosen before a run (A10.9)")
        if obj.mass is None:
            raise ValueError(f"{obj.name} has no mass: its closed form steps it exactly (A10.9)")
        if self._on.get("gravitation"):
            raise ValueError(f"{obj.name} feels gravitation, which its action does not hold yet: the planet's pull "
                             "and a uniform field are in it (A10.9)")
        axes = self.axes
        params = {"m": obj.mass, "per_s2": _quantity.Quantity(1.0, _quantity.DIMENSIONLESS
                                                               / (_quantity.SECOND * _quantity.SECOND))}
        pulled = self._acts_on("planet", obj)
        if pulled:
            params["gm"], params["radius"] = PLANETS[self.planet]
        params["f"] = Vector.zero(axes, NEWTON) if axes > 1 else _quantity.Quantity(0.0, NEWTON)
        system = action_world.particle_system(obj.name, axes, params, False, 0, pulled, forced=True)
        self._action_bodies[object_id] = [system, None, None, params, pulled]
        self._world = None
        logger.info("step_by_action: %s", object_id)

    def stepped_by_action(self, object_id):
        """Whether the body steps by its action's Stormer-Verlet (A10.9)."""
        return object_id in self._action_bodies

    def _action_step(self, obj):
        """One Stormer-Verlet step of a body held by its action (A10.9), its truncation estimated (A5.6)."""
        held = self._action_bodies[obj.id]
        if self._constraints.force_on(obj.id):  # A10.9: the action holds the planet's pull and the given forces
            raise ValueError(f"{obj.name} has a constraint's force its action does not hold (A10.9)")
        given = [f for f in obj.forces.values() if f is not None]  # A2.12: the named forces, as set for this step
        total = held[3]["f"] * 0.0
        for f in given:
            total = total + f
        pulled = self._acts_on("planet", obj)
        field = self._fields["uniform field"].g if self._acts_on("uniform field", obj) else None  # A2.14: U = -m g . x
        key = (tuple((c.value, c.radius) for c in total) if hasattr(total, "components") else (total.value, total.radius),
               (obj.mass.value, obj.mass.radius), pulled and self.planet,
               None if field is None else tuple((c.value, c.radius) for c in field))
        if key != held[2]:  # A2.12, A0.26, A5.15: a force set or ended, the mass changed, a field switched: U and T anew
            from simulation.solvers import action_world
            held[3] = dict(held[3], f=total, m=obj.mass)
            held[3].pop("gm", None), held[3].pop("radius", None), held[3].pop("a", None)
            if pulled:
                held[3]["gm"], held[3]["radius"] = PLANETS[self.planet]
            if field is not None:
                held[3]["a"] = field
            held[0] = action_world.particle_system(obj.name, self.axes, held[3], field is not None, 0, pulled,
                                                   forced=True)
            held[1], held[2], held[4] = None, key, pulled
        system, h, t = held[0], self._step_size, self._time
        x, v = obj.particle.x, obj.particle.v
        line = not hasattr(x, "components")
        q, w = ([x], [v]) if line else (list(x.components), list(v.components))
        a0 = held[1] or system.accelerations(q, w, t)
        k = self.rule("A1.5") if not line and len(q) == 2 and self.rule("A1.5").value != 0.0 else None
        pull0 = a0 if k is None else [a0[0] - k * w[1], a0[1]]  # A1.5 bent: a_x - k v_y, an acceleration of the space
        q1 = [qi + h * wi + (0.5 * h * h) * ai for qi, wi, ai in zip(q, w, pull0)]
        a1 = system.accelerations(q1, w, t + h)  # U holds no velocity: q_ddot reads the place alone
        w1 = [wi + (0.5 * h) * (ai + bi) for wi, ai, bi in zip(w, a0, a1)]
        jump = [abs(bi.value - ai.value) + ai.radius + bi.radius for ai, bi in zip(a0, a1)]
        if k is not None:  # A1.5 bent: v_y is known at the step's end first (a_y holds no velocity), so the
            w1[0] = w1[0] - (0.5 * h) * k * (w[1] + w1[1])  # trapezoid on -k v_y is explicit and of second order
            jump[0] += abs(k.value) * (abs(w1[1].value - w[1].value) + w[1].radius + w1[1].radius)
        h_ = abs(float(h.value))
        q1 = [_widened(c, h_ * h_ / 6.0 * d) for c, d in zip(q1, jump)]  # A5.6: an estimate
        w1 = [_widened(c, h_ / 6.0 * d) for c, d in zip(w1, jump)]
        held[1] = a1
        obj.particle.x = q1[0] if line else Vector(*q1)
        obj.particle.v = w1[0] if line else Vector(*w1)
        if not line:  # A4.4, A10.9: the acceleration over the step, the hull of its two ends, read by a contact's plan
            obj.particle._a = _hull_velocity(Vector(*a1), Vector(*a0))

    def _world_bodies(self):
        """The bodies with a mass Tier 5's World steps: every one no spring holds (A9.17)."""
        return [
            o
            for o in self._massive_bodies()
            if not self._oscillation.holds(o.id) and not self._charges.holds(o.id)
            and o.id not in self._action_bodies  # A10.9: its action's Stormer-Verlet steps it
        ]  # A11.12: a charge is stepped by Boris

    def _pulling_environment(self, bodies):
        """The engine's environment of the fields whose force depends on where the bodies are.

        Each field holds its members as places in `bodies` (A5.15). The uniform field is left
        out: it acts through each member's weight, in the calculator and the World alike.
        """
        index = {obj.id: i for i, obj in enumerate(bodies)}
        made = environment.Environment(self.metric)
        for name, found in self._fields.items():
            if not found.uniform:
                members = {index[i] for i in self._members[name] if i in index}
                made.add(name, self._by_gm(found, bodies, members), members, self._on[name])
        return made

    def _by_gm(self, found, bodies, members):
        """Gravitation with each member's pull its G M where the body is given by it (A5.43).

        The environment hands a field its members' masses in the order of their places in
        `bodies`, and the G M's follow the same order."""
        if found.kind != "gravitation":
            return found
        found = found.by_gm([bodies[k].gm for k in sorted(members)])  # A5.43
        found = found.by_radius(  # A5.47: each member's name and radius, None for a point
            [(bodies[k].name, bodies[k].radius) for k in sorted(members)])
        place = {bodies[k].id: n for n, k in enumerate(sorted(members))}
        return found.by_stuck_pairs(  # A4.9: a joined pair's mutual pull is held by its contact
            [tuple(place[i] for i in pair) for pair in self._joined if all(i in place for i in pair)])

    def _law(self):
        """What moves the bodies with a mass, as the engine's Law for the World (A5.8, A5.15).

        Each body's acceleration is its net force over its mass: its named forces and its
        weight, and the force of every acting field that holds it. The forces are read as they
        are when the World asks, so a change of force takes effect for the World as for the
        calculator.

        The Law's parameters, for the World to seed, are every acting field's (G, the planet's
        G M), the uniform field's g and each named force. The World may hand any of them back
        as a stand-in (A5.26).
        """
        bodies = self._world_bodies()
        pulling = self._pulling_environment(bodies)

        def accelerations(masses, positions, given=None):
            found = []
            pulls = pulling.forces(masses, positions, given)
            gs = pulling.accelerations(masses, positions, given)  # A2.7: the fields' g, m not read
            for k, (obj, m, pull) in enumerate(zip(bodies, masses, pulls)):
                if pull is None:
                    a = self._body_acceleration(obj, planet=False, given=given)
                elif self._universe.is_bent("A2.21"):  # the tensor divides the force
                    own = self._net_force(obj, planet=False, given=given)  # the planet's is `pull`
                    a = dynamics.acceleration(own + pull, m, self.rule("A2.2"), self.rule("A2.21"))
                else:
                    a = self._body_acceleration(obj, planet=False, given=given) + gs[k]  # A2.7
                found.append(a)  # A2.2, A2.21, as the universe has them
            return self._joined_accelerations(bodies, masses, found)

        def potential_energy(masses, positions):
            return self._potential_energy(bodies, masses, positions, pulling)

        def parameters():
            found = list(pulling.parameters())
            for obj in bodies:
                g = self._g_on(obj, planet=False)
                if g is not None:
                    found.extend(g.components)
                for force in obj.forces.values():
                    found.extend(force.components)
            return found

        return stepping.Law(accelerations, potential_energy, uniform=pulling.uniform(),
                            parameters=parameters)  # fmt: skip

    def _potential_energy(self, bodies, masses, positions, pulling=None):
        """The potential energy of the bodies with a mass in every acting field (A5.15).

        Each field counts its members: the uniform field's -m g . x, zero at the origin, and
        every other field's own.
        """
        pulling = pulling or self._pulling_environment(bodies)
        total = pulling.potential_energy(masses, positions)
        for name, found in self._fields.items():
            if found.uniform and self._on[name]:
                chosen = [i for i, obj in enumerate(bodies) if obj.id in self._members[name]]
                if chosen:
                    u = found.potential_energy(
                        [masses[i] for i in chosen], [positions[i] for i in chosen], self.metric
                    )
                    total = u if total is None else total + u
        return total if total is not None else 0.0 * (NEWTON * METRE)

    def potential_energy(self, masses, positions, at=None):
        """The potential energy of the bodies with a mass, in their order, at the places given.

        It sums the acting fields' (A5.15) and the springs' stored energy (A9.2). `at`, a
        moment: the laws as they were then, G0 exp(rate at) where A5.2 is bent; now if None.
        """
        growing = self._fields.get("gravitation")
        if at is not None and growing is not None and growing.rate.value != 0.0:
            now = growing.scale
            growing.at(at)  # A5.2: G as it was at `at`, the start of the laws' stretch
            try:
                return self.potential_energy(masses, positions)
            finally:
                growing.scale = now
        bodies = self._massive_bodies()
        total = self._potential_energy(bodies, masses, positions)
        if self._oscillation.springs or self._oscillation.contacts:  # A9.18: springs' energy
            places = {o.id: x for o, x in zip(bodies, positions)}
            total = total + self._oscillation.energy(self, places)
        if self._charges.charges:  # A11.3: the charges' electric energy, beside the rest
            places = {o.id: x for o, x in zip(bodies, positions)}
            total = total + self._charges.energy(self, places)
        return total

    def _environment(self):
        """The engine's environment of every field, and the bodies with a mass beside it.

        A field's members are numbered by their place in that list of bodies.
        """
        bodies = self._massive_bodies()
        index = {obj.id: i for i, obj in enumerate(bodies)}
        made = environment.Environment(self.metric)
        for name, found in self._fields.items():
            members = {index[i] for i in self._members[name] if i in index}
            made.add(name, self._by_gm(found, bodies, members), members, self._on[name])
        return made, bodies

    def potential_at(self, x):
        """The potential at the place x, in J/kg (A5.12).

        It is the potential energy per kilogram a test body there would have in every acting
        field, itself registered to none. None where no field acts. A scalar field over the
        scene's space.
        """
        self._checked(x, METRE, "a place")
        made, bodies = self._environment()
        return made.potential_at(x, [o.mass for o in bodies], [o.particle.x for o in bodies])

    def field_at(self, x):
        """The field at the place x, in m/s^2 (N/kg) (A5.12).

        It is the acceleration a test body there would have from every acting field: -grad phi
        in the potential formulation, the law itself in the force formulation. A vector field
        over the scene's space.
        """
        self._checked(x, METRE, "a place")
        made, bodies = self._environment()
        return made.field_at(x, [o.mass for o in bodies], [o.particle.x for o in bodies])

    def laws(self):
        """The conservation laws the scene's environment promises: {law: (expected, reason)}.

        The promise comes from the fields and the metric (A5.13), and the readings check it
        (A5.16). What withdraws it:

        - a named force on one body, or a torque: nothing is promised;
        - a push set as a pair: momentum alone is promised (A2.18);
        - a force law with a curl where its members are, worked at their nominal places as the
          World's next step takes them (A5.19);
        - bodies that stick when they meet (A4.8): they lose kinetic energy, and their pair's
          impulse, along their relative velocity, need not lie along the line between them, so
          neither energy nor angular momentum is promised where they can meet.
        """
        made, bodies = self._environment()
        lone, paired = interactions.named_forces(self, bodies)
        found = made.laws(
            outside_forces=lone or any(o.torques for o in bodies),
            masses=[o.mass for o in bodies],
            positions=[o.particle.x.nominal() for o in bodies],
        )
        for law, promise in interactions.promises(
            lone, paired
        ).items():  # A2.18; A2.19's bend below
            if found[law][0]:
                found[law] = promise
        stick = self._collisions == "stick" and not self._relativity.on  # A13.8: heat weighs
        if stick and len(bodies) > 1:  # A4.8, A5.16
            if found["energy"][0]:
                found["energy"] = (False, "bodies that stick when they meet lose kinetic energy")
            if found["angular momentum"][0]:
                found["angular momentum"] = (
                    False,
                    "a sticking pair's impulse is along their relative velocity, off the line "
                    "between them",
                )
        for law, reason in touching.withheld(self).items():  # A7.18
            if found[law][0]:
                found[law] = (False, reason)
        for law, reason in holding.withheld(self).items():  # A8.17, A8.18
            if found[law][0]:
                found[law] = (False, reason)
        for law, reason in self._oscillation.withheld(self).items():  # A9.18
            if found[law][0]:
                found[law] = (False, reason)
        for law, reason in self.rockets_withheld().items():  # A4.15
            if found[law][0]:
                found[law] = (False, reason)
        for law, reason in self._charges.withheld(self).items():  # A11.17
            if law in found and found[law][0]:
                found[law] = (False, reason)
        if found["energy"][0] and self._charges.magnetic:  # A11.17, A5.13: B does no work
            found["energy"] = (True, found["energy"][1] + "; the magnetic force is at right "
                               "angles to each velocity and does no work")  # fmt: skip
        for law, bent in self._universe.withheld(self).items():  # A0.43: what each bend withdraws
            if found[law][0]:
                assumption_id, reason = bent[0]
                found[law] = (False, f"{reason} ({assumption_id} bent)")
        return found

    def law_bends(self):
        """{law: the ids of the bent assumptions that withdraw it} (A0.43).

        It lists each law a bend of this scene's universe no longer promises.
        """
        return {
            law: [assumption_id for assumption_id, _ in bent]
            for law, bent in self._universe.withheld(self).items()
        }

    def set_law_check(self, law, on):
        """Watch a conservation law, or stop watching it, at any moment (A5.22).

        While it is watched, a setting under which the environment does not promise it, and a
        step at which the run does not keep it, are each a warning (readings.law_warnings).
        """
        if law not in LAWS:
            raise ValueError(f"a conservation law is one of {LAWS}, not {law!r}")
        (self._law_checks.add if on else self._law_checks.discard)(law)
        logger.info("set_law_check: %s %s", law, on)

    def law_checks(self):
        """The conservation laws watched, in the order of LAWS (A5.22)."""
        return [law for law in LAWS if law in self._law_checks]

    def world(self):
        """The engine's World stepping the bodies with a mass by the scene's
        integrator (A5.7), made afresh whenever the bodies change."""
        if self._world is None:
            bodies = self._world_bodies()
            self._world = world_module.World(
                [o.particle for o in bodies], self._law(), self._free_integrator(),
                seed=(not self._joined) and self._at_start(),  # A4.9/A5.23: joined or mid-run rebuilt World holds ranges unseeded
            )  # (contact_in_step.md, item 7): each kick one curvature a law input, not m^2 / 2
            self._world.estimates = not self.figure_only
        return self._world

    def _restart_world(self):
        """A body moved or its velocity set outside the World: its estimate starts again."""
        if self._world is not None:
            self._world.restart()

    def estimate_trust(self):
        """A5.6: whether the World's estimated truncation can still be trusted, or None where
        no World estimates one (no World stepping, or a uniform field, whose is proven).

        {"share": the latest step's remainder over its margin, "worst": the largest since the
        estimate began, "limit": REMAINDER_SHARE; "turn", "worst_turn", "turn_limit": the
        step's turn h kappa read the same way against TURN_LIMIT (A5.32), "turn_passed" the
        latest step's own flag, "steps_past_turn" the steps so flagged and "unproven" why the
        latest step's orbit lies outside the turn's proof, or None; "left_at": the moment
        either first passed its limit, from which the ranges are no longer trustworthy, or
        None; "left_by": "turn" or "remainder"; "steps_since": the World's steps since its
        estimate began, and "left_step": the step it passed at}.
        """
        world = self._world
        if world is None or world.remainder_share is None:
            return None
        left_at = None
        if world.estimate_left is not None and self._estimate_left_at is not None:
            if self._estimate_left_at[0] is world:
                left_at = self._estimate_left_at[1]
        return {
            "share": world.remainder_share,
            "worst": world.worst_remainder_share,
            "limit": stepping.REMAINDER_SHARE,
            "turn": world.turn,
            "worst_turn": world.worst_turn,
            "turn_limit": stepping.TURN_LIMIT,
            "turn_passed": world.turn_passed,
            "steps_past_turn": world.steps_past_turn,
            "unproven": world.unproven,
            "left_by": world.left_by,
            "left_at": left_at,
            "steps_since": world.steps,
            "left_step": world.estimate_left,
        }

    def _springs_changed(self, reason):
        """The springs changed: the bodies they hold or let go begin new stretches from their
        state now, the World is made afresh, and the laws are checked from here (A9.17)."""
        self._world = None
        for obj in self._massive_bodies():
            if self._at_start():
                self._restart(obj)
            else:
                obj.phases.append(self._phase(obj, obj.particle.x, obj.particle.v, "springs"))
                self._record(obj)
        for object_id in list(self._objects):
            self._refresh_watches(object_id, teleported=False)
        self._laws_restart(reason)

    def _constant_force(self, obj):
        """A held body's forces that hold through a step: its weight in the uniform field and
        its named forces, added (A2.13)."""
        total = Vector.zero(self._axes, NEWTON)
        for force in self._forces_on(obj, planet=False):
            total = total + force
        return total

    def _planet_pull(self, obj):
        """The planet's pull on a body as a function of its place, m G M / r^2 toward the
        centre (A5.27); None where no planet pulls it."""
        if not self._acts_on("planet", obj):
            return None
        planet, metric, mass = self._fields["planet"], self.metric, obj.mass
        if metric.name != "euclidean" or planet.degree == 2:  # A5.46: J2's pull is -grad phi
            return lambda place: planet.field_at(place, metric=metric) * mass
        reach = planet.gm * mass

        def pull(place):  # Newton's law, which is -grad phi in Euclidean space (A5.27)
            toward = planet.centre - place
            r = toward.magnitude()
            return toward * (reach / (r * r * r))

        return pull

    def _pulled_by_field(self, obj):
        """Whether a field whose force depends on where the other bodies are acts on it (A5.9)."""
        return any(
            self._acts_on(name, obj) and not made.uniform and not getattr(made, "approximable", 0)
            for name, made in self._fields.items()
        )

    # --- collisions (Tier 4) ---------------------------------------------------------------

    @staticmethod
    def _checked_radius(radius):
        require(radius, METRE, "a radius")
        if radius.lower < 0.0:
            raise ValueError(f"a radius is not negative, not {radius!r}")
        return radius

    def set_radius(self, object_id, radius):
        """A4.8: a body's radius, a length, or None for a point that never
        collides; chosen before a run."""
        obj = self._massive(object_id)
        if not self._at_start():
            raise ValueError("a radius is chosen before a run")
        obj.radius = None if radius is None else self._checked_radius(radius)
        logger.info("set_radius: %s %s", object_id, radius)

    def radius(self, object_id):
        return self._objects[object_id].radius

    @property
    def collision_kind(self):
        """What touching bodies do: None (pass through), "elastic" or "stick" (A4.8)."""
        return self._collisions

    @property
    def descartes_least_count(self):
        """The least counts of Descartes's "equal" (A4.16, owner notes item 79): (speed, mass),
        two speeds or two sizes differing by at most these are equal. A speed in m/s, a mass in
        kg; the sandbox's default is DESCARTES_LEAST_COUNT."""
        return getattr(self, "_descartes_least", DESCARTES_LEAST_COUNT)

    def set_descartes_least_count(self, speed, mass):
        """Set the least counts of "equal" for Descartes's rules (A4.16, item 79), chosen before
        a run: `speed` in m/s and `mass` in kg, each surely above zero."""
        if not self._at_start():
            raise ValueError("the least count of 'equal' is chosen before a run")
        if speed.dimension != METRE_PER_SECOND or mass.dimension != KILOGRAM:
            raise DimensionError(f"a least count is a speed in m/s and a mass in kg, not {speed} and {mass}")
        if speed.lower <= 0.0 or mass.lower <= 0.0:  # A4.16: a count above zero
            raise ValueError(f"a least count is surely above zero, not {speed} and {mass} (A4.16)")
        self._descartes_least = (speed, mass)
        logger.info("set_descartes_least_count: %s, %s", speed, mass)

    def set_collisions(self, kind):
        """A4.8: whether and how the scene's bodies collide, chosen before a run:
        None, they pass through each other (A4.12); "elastic"; "stick"; or, for shapes,
        "contact" (A7.13): every static body and rigid body with an outline meets the
        others at its contact points, with the scene's restitution."""
        if kind not in COLLISIONS:  # A4.8, A7.13
            raise ValueError(f"bodies collide {COLLISIONS[1:]} or not at all (None), not {kind!r}")
        if not self._at_start():
            raise ValueError("how bodies collide is chosen before a run")
        self._collisions = kind
        logger.info("set_collisions: %s", kind)

    def collisions(self):
        """Every collision so far, in order (A4.10)."""
        return list(self._log)

    def total_momentum(self):
        """The total momentum of the bodies with a mass now, or None if none has one;
        under gravitation, read in place of each body's check (A5.10). A rocket's exhaust and
        dropped stages keep the momentum they took, and it is counted (A4.13, A4.14)."""
        bodies = [(o.mass, o.particle.v) for o in self._objects.values() if o.mass is not None]
        if not bodies:
            return None
        total = momenta.total_momentum(bodies, self.rule("A2.2"))  # A2.2
        shed = self.shed_momentum()
        return total if shed is None else total + shed  # A4.13, A4.14

    def _touching(self, x1, r1, x2, r2):
        """A4.4 with the scene's metric (A1.3, A5.14): the centres no farther apart
        than the radii's sum, the distance measured as the scene's space measures it:
        in taxicab space two discs touch at the corners of their diamonds."""
        if self.metric is EUCLIDEAN:
            return two_bodies.touching(x1, r1, x2, r2)
        # A4.4 on the ranges, as the Euclidean case: "surely", "surely not" or "undecided"
        return two_bodies.within(self.metric.distance(x1, x2), r1 + r2)

    def _halving_cap(self, first, second):
        """K, the halvings the re-stepping of a pair takes at most (A4.4, owner notes 108).

        Re-stepped at h = dt/2^k, each body's place gathers Euler's ½|a_i| h² per sub-step on
        each axis (A1.7), over 2^k sub-steps E/2^k with E = ½ (|a₁| + |a₂|) dt², the largest
        components; the inputs' own ranges at the step's start, ρ₀ (the two places' widest
        radii, and the velocities' times dt), do not narrow. The gap's range at the step's end
        has a radius of at least ρ₀ and at most ρ₀ + E/2^k. Past K = ⌈log₂(E/ρ₀)⌉ the step's own
        error is under the inputs' range, and a further halving narrows the gap's range by less
        than half: the inputs decide. K is 0 where E <= ρ₀ (no halving narrows the range by half),
        and at most MOST_HALVINGS. ρ₀ is at least the rounding the run has accumulated."""
        starts = self._step_starts
        if first.id not in starts or second.id not in starts:  # A2.5: no held pull to re-step by
            return 0
        dt = self._step_size.upper
        error = 0.0
        floor = 0.0
        for obj in (first, second):
            x0, v0 = starts[obj.id]
            error += 0.5 * max(c.upper for c in self._held_pull(obj).axis_sizes()) * dt * dt
            floor += max(c.radius for c in x0) + max(c.radius for c in v0) * dt
            floor += ROUNDING * max(self._steps, 1) * max(abs(c.value) for c in x0)
        if error <= floor:
            return 0
        return min(MOST_HALVINGS, math.ceil(math.log2(error / floor)) if floor > 0.0 else MOST_HALVINGS)

    def _restepped(self, first, second, halvings):
        """The pair re-stepped from the step's start at dt/2, dt/4 ... dt/2^K (A4.4, item 108),
        each sub-step Euler's under the pull held over the step (A1.7, A2.5), each place widened
        by what the scene's own step added beyond Euler's bound (the planet model's, A5.28).
        Returns ("surely", τ) at the first sub-step whose ranges decide a contact, τ the range
        from that sub-step's end back to the last one surely apart; ("surely not", None) where a
        level's last sub-step decides there is none; else (None, None)."""
        dt = self._step_size
        states = []
        for obj in (first, second):
            x0, v0 = self._step_starts[obj.id]
            p, held = obj.particle, self._held_pull(obj)
            whole = (x0 + v0 * dt).widened_by(0.5 * held.axis_sizes() * dt * dt)  # A1.7
            extra_x = type(x0)(*(Quantity(max(0.0, e.radius - w.radius), METRE) for e, w in zip(p.x, whole)))
            extra_v = type(v0)(
                *(Quantity(max(0.0, e.radius - w.radius), METRE_PER_SECOND) for e, w in zip(p.v, v0 + held * dt))
            )  # fmt: skip
            states.append((x0, v0, held, extra_x, extra_v))
        for k in range(1, halvings + 1):
            h = dt * (1.0 / 2**k)
            now = [(x0, v0) for x0, v0, _, _, _ in states]
            apart = 0.0  # the last sub-step's end, from the start, at which the pair is surely apart
            for j in range(1, 2**k + 1):
                now = [
                    ((x + v * h).widened_by(0.5 * a.axis_sizes() * h * h), v + a * h)
                    for (x, v), (_, _, a, _, _) in zip(now, states)
                ]  # A1.7, A2.5
                (x1, v1), (x2, v2) = [
                    (x.widened_by(ex), v.widened_by(ev)) for (x, v), (_, _, _, ex, ev) in zip(now, states)
                ]  # fmt: skip
                touch = self._touching(x1, first.radius, x2, second.radius)
                if touch == two_bodies.SURELY_NOT:
                    apart = j * h.upper
                    continue
                if touch == two_bodies.SURELY and two_bodies.closing(x1, v1, x2, v2) == two_bodies.SURELY:
                    late = dt.upper - j * h.lower  # the contact at or before this sub-step's end
                    early = dt.upper - apart  # and after the last sub-step surely apart
                    return two_bodies.SURELY, Quantity.from_ends(
                        0.5 * (late + early), max(0.0, _down(late)), _up(early), SECOND
                    )
            last = (
                self._touching(x1, first.radius, x2, second.radius),
                two_bodies.closing(x1, v1, x2, v2),
            )
            if two_bodies.SURELY_NOT in last:
                return two_bodies.SURELY_NOT, None
        return None, None

    def _contact_plan(self, first, second):
        """How the pair's contact in this step is taken, a _ContactPlan, or None where there is
        none (A4.4, A4.9; owner notes 76, 89 and 108). Decided on the ranges: surely apart or
        parting, none; surely touching while surely closing, decided. Where the ranges leave it
        open, the step is re-stepped at dt/2, dt/4 ... up to the cap (`_halving_cap`) and decided
        on each sub-step's ranges. Past the cap, the moment of contact is bracketed from the
        ranges at the step's end: it lies within [t - T, t + A], T = `_closing_time` of the
        depth the ranges allow, A that of the gap they allow; places that touch exactly, within
        the rounding the run has accumulated, are decided as touching (item 108)."""
        p, q = first.particle, second.particle
        touch = self._touching(p.x, first.radius, q.x, second.radius)
        nearing = two_bodies.closing(p.x, p.v, q.x, q.v)
        if two_bodies.SURELY_NOT in (touch, nearing):
            return None
        d = p.x - q.x
        reach = first.radius + second.radius
        distance = d.magnitude() if self.metric is EUCLIDEAN else self.metric.distance(p.x, q.x)
        if nearing == two_bodies.UNDECIDED:  # A0.27: the closing rate straddles zero; the nominal
            # values decide, a labelled estimate (item 76), the moment within the step (T = dt)
            if not self._nominal_contact(p, q, first, second):
                return None
            logger.info("contact estimate (A0.27): %s and %s closing undecided", first.name, second.name)
            return _ContactPlan("estimate", Quantity.from_ends(0.5 * self._step_size.upper, 0.0, self._step_size.upper, SECOND))
        speed = -(p.v - q.v).dot(two_bodies.unit_along(d))  # A4.5: surely above zero here
        motion = (speed.lower, (p.v - q.v).magnitude().upper,
                  (self._held_pull(first) - self._held_pull(second)).magnitude().upper)
        near = d.magnitude().lower
        if near <= 0.0:  # A4.4: the centres may coincide, so the line of centres, and with it
            # every outcome, may point anywhere: no covering range has meaning
            raise ValidationError(
                f"the contact of {first.name} and {second.name} is undecided while their centres "
                "may coincide: no range covers the outcomes (A4.4)"
            )
        depth = _closing_time((reach - distance).upper, *motion, near)  # T
        if touch == two_bodies.SURELY:
            back = self._step_size.upper if depth is None else depth
            least = _shortest_time((reach - distance).lower, speed.upper, *motion[1:], near, back)
            return _ContactPlan("decided", Quantity.from_ends(0.5 * (least + back), least, back, SECOND))
        halvings = self._halving_cap(first, second)
        if halvings:
            found, tau = self._restepped(first, second, halvings)
            if found == two_bodies.SURELY_NOT:
                return None
            if found == two_bodies.SURELY:  # the sub-step's bracket, within the depth's
                if depth is not None:
                    tau = Quantity.from_ends(0.5 * (tau.lower + min(tau.upper, depth)), tau.lower, min(tau.upper, depth), SECOND)
                return _ContactPlan("decided", tau, halvings)
        # A: closing the gap, the distance falls toward the reach, so the least distance over the
        # window is the reach's lower end where that is below the present distance's
        ahead = _closing_time((distance - reach).upper, *motion, min(near, reach.lower))  # A
        if depth is None or ahead is None:  # A4.4: the pull may halve the closing speed first
            raise ValidationError(
                f"the contact of {first.name} and {second.name} is undecided and the pull may "
                "stop their closing before it: no bracket of its moment (A4.4)"
            )
        tau = Quantity.from_ends(0.5 * (depth - ahead), -ahead, depth, SECOND)
        floor = ROUNDING * max(self._steps, 1) * max(abs(c.value) + c.radius for c in (*p.x, *q.x))
        gap = distance - reach  # item 108: within the rounding of zero, the places touch exactly
        if -floor <= gap.lower and gap.upper <= floor:  # A0.27: a labelled estimate. The ranges
            # cannot tell a touch from a gap this small, and the floor is the rounding's estimate,
            # 2^-52 per step of the places' size, unproven; decided as touching, the
            # reading at t may be early by up to A, the gap's closing time (tau's lower end)
            logger.info("contact estimate (A0.27): %s and %s touch within the rounding", first.name, second.name)
            return _ContactPlan("exact", tau, halvings)
        if ahead <= self._step_size.lower:  # A4.4: surely made within the next step
            return _ContactPlan("covering", tau, halvings)
        return _ContactPlan("open", Quantity.from_ends(0.5 * depth, 0.0, depth, SECOND), halvings)

    def _nominal_contact(self, p, q, first, second):
        """Whether a pair touches and closes on the nominal values (A4.4): a labelled estimate
        (A0.27, item 76), taken where the closing rate's range straddles zero, and by the
        relativistic contact, which has no covering range yet (audit D7)."""
        gap = p.x - q.x
        if self.metric is EUCLIDEAN:
            distance = gap.magnitude().value
        else:
            distance = self.metric.distance(p.x, q.x).value
        reach = (first.radius + second.radius).value
        return distance <= reach and (p.v - q.v).dot(gap).value < 0.0

    def _after_collision(self, found, first, second):
        """A13.9: the relativistic collision logged, each body's calculator begun again."""
        if not (found.momentum_kept and found.energy_kept):
            raise ValidationError(f"{found} broke the 4-momentum's conservation (A13.9)")
        self._log.append(found)
        for obj in (first, second):
            self._begin_phase(obj, edited="collision")
            self._refresh_watches(obj.id, teleported=True)
        logger.info("collision: %s", found)

    def _held_pull(self, obj):
        """The acceleration a body's contact is decided by (A4.4): the range held over a contact
        step where one was taken (`_contact_step`), else the particle's of its last step."""
        return self._held_pulls.get(obj.id, obj.particle.a)

    def _contact_places(self, first, second, tau):
        """Each body's place at the moment of contact, with its range (A4.9): from its state at
        the step's start (x0, v0) under its held acceleration a, x0 + v0 s + ½ a s² over
        s = dt - tau, exact while a(s) lies in a's range (the mean of a convex range's members
        lies in it). Where no start is held (the World's step keeps none) or the moment's range
        reaches outside the start's horizon, from the state at the step's end (x, v) back over
        tau, x - v tau + ½ a tau², exact by the same mean while a(s) lies in a's range over the
        moment's window: the acceleration the plan brackets the moment by (`_contact_plan`), so
        the place has the moment's own standing (docs/project/plans/archive/contact_in_step.md, item 6).
        None where the moment has no range."""
        if tau is None:
            return None
        if all(o.id in self._step_starts for o in (first, second)):
            s = self._step_size - tau  # the moment of contact after the step's start
            horizon = self._step_size.upper  # how far the held acceleration encloses the motion:
            if all(o.id in self._held_pulls for o in (first, second)):  # a contact step's, 2 dt
                horizon = 2.0 * horizon  # (A4.4: a covering contact lies within a step ahead)
            if s.lower >= 0.0 and s.upper <= horizon:  # A4.4: within it, the held
                return tuple(  # acceleration encloses the places from the start
                    x0 + v0 * s + self._held_pull(o) * (0.5 * s * s)
                    for o in (first, second)
                    for x0, v0 in (self._step_starts[o.id],)
                )  # fmt: skip
        return tuple(
            o.particle.x - o.particle.v * tau + self._held_pull(o) * (0.5 * tau * tau)
            for o in (first, second)
        )  # A4.9: back from the step's end over tau, which may lie below zero (a contact ahead)

    def _joined_accelerations(self, bodies, masses, found):
        """A4.9: the members of a joined pair move as one body, each with the pair's
        acceleration from every force but their own mutual pull, (m1 a1 + m2 a2) / (m1 + m2):
        the contact carries the difference."""
        if not self._joined:
            return found
        index = {o.id: n for n, o in enumerate(bodies)}
        for pair in self._joined:
            if not all(k in index for k in pair):
                continue
            i, j = sorted(index[k] for k in pair)
            total = masses[i] + masses[j]
            common = (found[i] * masses[i] + found[j] * masses[j]) * (1.0 / total)
            found[i] = found[j] = common
        return found

    def _contact_step(self, refusal):
        """A4.4, A4.9, A5.47: the World's step refused because an end place may lie inside a
        radius, taken again where the scene collides that pair (docs/project/plans/
        contact_in_step.md).

        Each World body moves from its start (x0, v0) under an acceleration held as the range
        [-B, B] on each axis, B_i = Σ_j k_j / s_ij², k_j = G m_j or the body's G M (A5.43). For
        a pair the scene collides, s_ij is the sum of the radii: before the contact the centres
        are no nearer. For every other pair s_ij = |d0| / 2, proven by continuity over two steps
        (a covering contact lies within one ahead), T = 2 dt, where
        |d0| - |v_i - v_j| T - ½ (B_i + B_j) T² >= |d0| / 2, and A5.47 is kept where that
        least separation reaches no radius. a(s) lying in the convex range at every s before the
        contact, x(t) = x0 + v0 t + ½ t² a and v(t) = v0 + t a hold exactly: no truncation term.
        The pull is not read inside a radius. Where the scene's law holds more than Newton's
        pull between bodies, or the step cannot be bounded, the refusal stands."""
        field = self._fields.get("gravitation")
        bodies = self._world_bodies()
        colliding = lambda a, b: (  # noqa: E731  A4.8: the pairs the scene collides
            self._collisions in ("elastic", "stick") and a.radius is not None and b.radius is not None
        )  # fmt: skip
        alone = (
            field is not None
            and set(self._fields) == {"gravitation"}
            and self._on.get("gravitation")
            and field.power == environment.INVERSE_SQUARE  # A5.3: ours
            and field.rate.value == 0.0  # A5.2: ours
            and self.metric is EUCLIDEAN  # A1.3: ours
            and not self._relativity.on
            and all(not o.forces and o.mass.lower > 0.0 for o in bodies)  # A2.2: masses above zero
        )  # fmt: skip
        if not alone or not any(colliding(a, b) for i, a in enumerate(bodies) for b in bodies[i + 1 :]):
            raise refusal  # A5.47: no contact the scene decides can stop the body
        dt = self._step_size.upper
        strength = {o.id: _up((o.gm if o.gm is not None else field.G * o.mass).upper) for o in bodies}
        least = {}
        for i, a in enumerate(bodies):
            for b in bodies[i + 1 :]:
                if frozenset((a.id, b.id)) in self._joined:
                    continue  # A4.9: their mutual pull is held by the contact
                if colliding(a, b):
                    least[(a.id, b.id)] = (a.radius + b.radius).lower  # before the contact
                else:
                    least[(a.id, b.id)] = _down(0.5 * (a.particle.x - b.particle.x).magnitude().lower)
        bound = {o.id: 0.0 for o in bodies}
        for (i, j), s in least.items():
            if s <= 0.0:
                raise refusal
            bound[i] = _up(bound[i] + _up(strength[j] / _down(s * s)))
            bound[j] = _up(bound[j] + _up(strength[i] / _down(s * s)))
        for pair in self._joined:  # A4.9: a joined pair moves by one acceleration
            members = [k for k in pair if k in bound]
            if len(members) == 2:
                bound[members[0]] = bound[members[1]] = max(bound[k] for k in members)
        by_id = {o.id: o for o in bodies}
        for (i, j), s in least.items():
            a, b = by_id[i], by_id[j]
            if colliding(a, b):
                continue
            d0 = (a.particle.x - b.particle.x).magnitude().lower
            span = 2.0 * dt  # proven over two steps: a covering contact lies within one ahead
            reach = _up(_up((a.particle.v - b.particle.v).magnitude().upper * span)
                        + _up(0.5 * (bound[i] + bound[j]) * span * span))  # fmt: skip
            nearest = _down(d0 - reach)
            radii = [r.upper for r in (a.radius, b.radius) if r is not None]
            if nearest < 0.5 * d0 or (radii and not field.inside_allowed and nearest < max(radii)):
                raise refusal  # A5.47 on its line: a point may reach a radius, or no bound holds
        self._held_pulls = {}
        for o in bodies:
            x0, v0 = o.particle.x, o.particle.v
            held = type(x0)(
                *(Quantity.from_ends(0.0, -bound[o.id], bound[o.id], METRE_PER_SECOND_SQUARED) for _ in x0)
            )  # fmt: skip
            self._step_starts[o.id] = (x0, v0)  # A4.4: to re-step and to place the contact
            self._held_pulls[o.id] = held
            o.particle.x = x0 + v0 * self._step_size + held * (0.5 * self._step_size * self._step_size)
            o.particle.v = v0 + held * self._step_size
        logger.info("contact step (A4.4, A5.47): %s", refusal)

    def _collide(self):
        """A4.9: after a step, every pair of bodies with a radius that touch while
        closing collides there and then, pair after pair, by Tier 4's closed form;
        each body's calculator starts a new stretch from its new velocity. A4.10:
        each contact is logged and checked, momentum kept, and kinetic energy too
        if elastic, or the step fails. A4.11: the velocity it sets is no motion for
        a watch. A4.12: a scene that does not collide passes this by; one whose shapes
        meet by contact resolves them in _resolve_contacts (A7.13)."""
        if self._collisions in (None, "contact"):
            return
        bodies = [o for o in self._objects.values() if o.mass is not None and o.radius is not None]
        reaction = self.rule("A4.3")  # A4.3, the reaction as the scene's universe has it (A0.43)
        signs = self.rule("A2.2")  # A2.2, the signs of mass as the scene's universe has them
        law = self.rule("A4.16")  # A4.16, Newton's pair or Descartes's rules, as the universe has it
        for i, first in enumerate(bodies):
            for second in bodies[i + 1 :]:
                if frozenset((first.id, second.id)) in self._joined:  # A4.9: one body now
                    continue
                p, q = first.particle, second.particle
                plan = self._contact_plan(first, second)  # A4.4, owner notes 89 and 108
                if plan is None:  # A4.4: surely apart, or parting, on the narrowest ranges
                    continue
                undecided = plan.kind in ("covering", "open")
                if self._relativity.on:  # A13.9: the 4-momentum kept
                    if plan.kind != "decided" and not self._nominal_contact(p, q, first, second):
                        continue  # A4.4: the relativistic outcome has no covering range yet (D7)
                    found = self._relativity.collide(self, first, second, self._collisions)
                    self._after_collision(found, first, second)
                    continue
                before = (p.v, q.v)  # the step's end velocities, as the Collision records them
                quantity_kept = None
                tau = energy_states = None
                if law == bends.DESCARTES_LAW:  # A4.16 bent: Descartes's rules on the line of centres
                    after, quantity_kept = _descartes_after(
                        first, second, *self.descartes_least_count
                    )  # A4.16: 'equal' within the scene's stated least counts (item 79)
                    if undecided:  # A4.4: both outcomes carried; each body's range covers them
                        after = tuple(_hull_velocity(new, old) for new, old in zip(after, before))
                else:
                    tau = plan.tau  # A4.9: one range for the moment, shared by both bodies
                    held = (self._held_pull(first), self._held_pull(second))
                    after = two_bodies.step_end_velocities(
                        self._collisions, first.mass, second.mass, reaction, p.x - q.x, p.v, q.v,
                        self._held_pull(first) - self._held_pull(second), tau, signs,
                    )  # audit section 4.4: the impulse at the contact, on the step's end velocities
                    energy_states = (
                        tuple(v - a * tau for v, a in zip(before, held)),
                        tuple(v - a * tau for v, a in zip(after, held)),
                    )  # A4.6, checked at the contact (audit section 4.4)
                if plan.kind == "open":  # A4.4: the contact may lie more than a step ahead; the
                    # reading covers both outcomes and the free motion is carried on, unlogged
                    for obj, velocity in ((first, after[0]), (second, after[1])):
                        free = (obj.particle.x, obj.particle.v)
                        moved = free[0] + (velocity - free[1]) * tau if tau is not None else free[0]
                        self._branches[obj.id] = free
                        obj.particle.x = _hull_velocity(moved, free[0])
                        obj.particle.v = _hull_velocity(velocity, free[1])
                    logger.info("contact open (A4.4): %s and %s, both outcomes read", first.name, second.name)
                    continue
                masses = (first.mass, second.mass)
                found = Collision(
                    self._time, (first.id, second.id), self._collisions, before, after, masses,
                    reaction, signs,  # A2.2, the signs of mass as the universe has them
                    self.norm,  # A1.26: the kinetic energies by the universe's norm
                    energy_states=energy_states,
                )  # fmt: skip
                found.plan = plan.kind  # how the contact was decided (A4.4, item 108)
                found.places = self._contact_places(first, second, tau)  # A4.9, with ranges
                found.moment = None if tau is None else (self._time - Quantity(tau.upper, SECOND),
                                                         self._time - Quantity(tau.lower, SECOND))  # fmt: skip
                if law == bends.DESCARTES_LAW:  # A4.16 bent: the quantity of motion is kept
                    broken = not quantity_kept
                elif self._universe.is_bent("A1.26") and not self._universe.is_bent("A4.3"):
                    # A1.26 bent: ½ m |v|² by another norm is no longer kept, so e = 1 is the
                    # normal relative velocity reversed, and momentum is still kept
                    broken = not found.momentum_kept or (
                        self._collisions == "elastic" and not _reverses(p.x - q.x, before, after)
                    )
                elif self._universe.is_bent("A4.3"):  # A4.3 bent: the impulses λ to 1, e = 1 kept
                    broken = not found.reaction_kept or (
                        self._collisions == "elastic" and not _reverses(p.x - q.x, before, after)
                    )
                else:
                    broken = not found.momentum_kept or (
                        self._collisions == "elastic" and not found.energy_kept
                    )
                if broken:
                    raise ValidationError(f"{found} broke a conservation law")
                self._log.append(found)
                for obj, velocity in ((first, after[0]), (second, after[1])):
                    free = (obj.particle.x, obj.particle.v)
                    moved = free[0]
                    if tau is not None:  # audit section 4.4: x⁺ = x + τ (v⁺ - v) at the step's end
                        moved = free[0] + (velocity - free[1]) * tau
                    if plan.kind == "covering":  # A4.4: the reading covers both outcomes; the
                        # collided branch, proven from t + A on, is carried into the next step
                        self._branches[obj.id] = (moved, velocity)
                        moved, velocity = _hull_velocity(moved, free[0]), _hull_velocity(velocity, free[1])
                    obj.particle.x = moved
                    obj.particle.v = velocity
                    self._begin_phase(obj, edited="collision")
                    self._refresh_watches(obj.id, teleported=True)
                if self._collisions == "stick" and not self._relativity.on:  # A4.9: the pair
                    # moves as one body from here, at one velocity: the total momentum at the
                    # step's end, which the contact's impulse leaves unchanged (A4.3), over the
                    # total mass (A2.2); the World is made afresh with the joint
                    self._joined.add(frozenset((first.id, second.id)))
                    common = (before[0] * first.mass + before[1] * second.mass) * (
                        1.0 / (first.mass + second.mass))  # fmt: skip
                    for obj in (first, second):
                        obj.particle.v = common
                        if obj.id in self._branches:  # A4.4: the collided branch, at that velocity
                            self._branches[obj.id] = (self._branches[obj.id][0], common)
                    self._world = None
                self._restart_world()
                logger.info("collision: %s (%s)", found, plan.kind)

    @property
    def gravity(self):
        """The scene's uniform field, g in m/s^2, while it is on; else None (A2.14)."""
        found = self._fields.get("uniform field")
        return found.g if found is not None and self._on["uniform field"] else None

    def set_gravity(self, field):
        """A2.14: the scene's one uniform field, a vector in m/s^2 (N/kg), or None:
        each body with a mass registered to it weighs m g in it. A field of the
        environment (A5.15), every body with a mass registered to it when it is made;
        set, changed or taken away at any moment."""
        if self._axes == 1:  # A2.17
            raise ValueError("a field needs a scene of two or three axes")
        if field is not None:
            self._refuse_at_once(relativity.GRAVITY_AT_ONCE)  # A13.16: a field set at once
        if field is None:
            for registry in (self._fields, self._members, self._on):
                registry.pop("uniform field", None)
        else:
            self._checked(field, METRE_PER_SECOND_SQUARED, "a field")
            if "uniform field" in self._fields:
                self._fields["uniform field"].g = field
                self._on["uniform field"] = True
            else:
                self._add_field("uniform field", environment.UniformField(field))
        self._fields_changed()
        logger.info("set_gravity: %s", field)

    @property
    def planet(self):
        """The planet the scene stands on, "earth" or "moon", while its pull is on;
        else None (A5.27)."""
        found = self._fields.get("planet")
        return found.planet if found is not None and self._on["planet"] else None

    @property
    def planet_turning(self):
        """A5.30: (the planet's sidereal rate, the latitude of the origin) while the scene's
        planet turns; else None."""
        if self.planet is None or self._planet_latitude is None:
            return None
        return SIDEREAL_RATES[self.planet], self._planet_latitude

    def set_planet(self, planet, turning=False, latitude=None, centred=False):
        """A5.27: the scene stands on a planet, "earth" or "moon", or on none (None):
        its real pull, G M / r^2 toward its centre, the planet the scene's fixed
        background, its centre straight below the origin, so that y is the height
        above its surface. A field of the environment (A5.15), every body with a mass
        registered to it; set or taken away at any moment. A closed form follows its
        members, its error bounded by the pull's variation (A5.28).

        A5.27, centred (`centred=True`): the planet's centre is the origin, for a scene of
        orbits about it; its potential is zero far away, and no closed form follows its
        members, whose pull turns through a whole turn round an orbit (A5.28). Its degree-2
        field is set_oblateness (A5.46).

        A5.30: `turning=True` turns the planet at its sidereal rate, the origin at `latitude`
        (an angle in radians, from -pi/2 to pi/2, the plumb line's latitude, as a place is
        stated; the sphere's origin stands where its plumb line points there, A10.12). The
        scene's frame stays inertial (A2.10): the turning reaches the systems named in its
        ground's turning coordinates (Tier 10's "foucault pendulum" and "eastward fall"),
        whose Coriolis and centrifugal terms come from L (A10.12); a body of the World under a
        turning planet's pull is refused at the step, since its step holds neither term.

        A5.45: a centred planet turning (`centred=True, turning=True`) turns about the scene's
        last axis at its sidereal rate, its rotation angle Omega t from t = 0; the scene's frame
        is inertial and centred on it, so its bodies need neither term and the World steps
        them. The ground and every place on it are carried round (ground_place), and the
        planet-fixed frame reads every body by the change of frame (planet_fixed)."""
        if planet is not None and planet not in SIDEREAL_RATES:  # A5.27: the bound beside every run needs the rate
            raise ValueError(
                f"a scene stands on a planet whose sidereal rate is in the record, not {planet!r}: the "
                "turning left out is named beside every run on a still planet (A5.27)"
            )
        if centred and latitude is not None:  # A5.27, centred: the origin is the centre
            raise ValueError(
                "a centred planet's origin is its centre: a place on it is given by "
                "ground_place; a latitude of the origin is refused (A5.27)"
            )
        if planet is not None and self._relativity.on:  # A13.16, re-opened by 15a (item 112)
            self._weak_field_of_planet(planet)  # A15a.1, A15a.3: the planet's weak field
        if turning and not centred:
            if planet is None or latitude is None:  # A5.30: a turning planet, at a latitude
                raise ValueError(
                    "a turning planet needs a planet and the origin's latitude (A5.30)"
                )
            require(latitude, DIMENSIONLESS, "a latitude")
            if abs(latitude.value) + latitude.radius > QUARTER_TURN:  # A5.30: pole to pole
                raise ValueError(f"a latitude lies from -pi/2 to pi/2, not {latitude!r} (A5.30)")
        if turning and centred and planet is None:  # A5.45: a turning planet
            raise ValueError("a turning planet needs a planet (A5.45)")
        self._planet_latitude = latitude if turning and not centred else None  # A5.30
        self._planet_spins = bool(turning and centred)  # A5.45: still unless asked
        if self._axes == 1:  # A2.17
            raise ValueError("a planet's pull needs a scene of two or three axes")
        if planet is not None and self._universe.is_bent("A5.2"):  # A5.2: a planet's G M is ours
            raise ValueError(
                f"a planet's G M is measured now and held fixed, and this universe bends A5.2: "
                f"{self._universe.rule('A5.2')}; unbend it first (A5.2)"
            )
        if planet is not None and self._universe.is_bent("A5.3"):  # A5.3: a planet pulls by 1/r^2
            raise ValueError(
                f"a planet pulls by the inverse square, and this universe bends A5.3: "
                f"{self._universe.rule('A5.3')}; unbend it first (A5.3)"
            )
        held = self._fields.get("planet")
        if planet is None:
            for registry in (self._fields, self._members, self._on):
                registry.pop("planet", None)
        elif held is not None and held.planet == planet and held.centred == bool(centred):
            self._on["planet"] = True
        else:
            self._remake_planet(planet, bool(centred), 0)
        self._fields_changed()
        logger.info("set_planet: %s", planet)

    def _remake_planet(self, planet, centred, degree):
        """The planet's field made anew, its formulation and members kept (A5.27, A5.46)."""
        held = self._fields.get("planet")
        formulation = held.formulation if held is not None else "potential"
        made = environment.PlanetField(planet, self._axes, formulation, centred, degree)
        members = self._members.get("planet")
        self._add_field("planet", made)
        if members is not None:
            self._members["planet"] = members

    def set_oblateness(self, degree):
        """A5.46: the centred planet's field to degree 0, a sphere, or 2, its J2: the Earth's
        J2 = 1.0826359e-3 (IERS 2010) referred to its equatorial radius, the pole along the
        scene's last axis, the pull -grad phi by the calculus's gradient (A5.18)."""
        held = self._fields.get("planet")
        if held is None or not held.centred:  # A5.46: J2 is read from the planet's centre
            raise ValueError("an oblate planet's field needs a centred planet: "
                             "set_planet(..., centred=True) first (A5.46)")  # fmt: skip
        self._remake_planet(held.planet, True, degree)
        self._fields_changed()
        logger.info("set_oblateness: %s", degree)

    @property
    def planet_spin(self):
        """A5.45: the centred planet's sidereal rate while it turns; else None."""
        if self.planet is None or not self._planet_spins:
            return None
        return SIDEREAL_RATES[self.planet]

    def planet_angle(self, t=None):
        """A5.45: the turning planet's rotation angle at moment t (now if None), Omega t from
        t = 0: its angle on a date waits for the Earth's rotation angle (docs/project/plans/mission.md,
        R6). None while it does not turn."""
        rate = self.planet_spin
        if rate is None:
            return None
        return rate * (self._time if t is None else t)

    def ground_place(self, latitude, longitude, height=None):
        """A5.45: a place on the centred planet's ground and its velocity now, carried round
        by the planet's turning: (x, v) in the scene's inertial frame, x on the sphere of the
        planet's mean radius plus `height`, at geocentric `latitude` and at `longitude` east
        of the planet's first axis at t = 0, v = Omega x x (turning.carried)."""
        held = self._fields.get("planet")
        if held is None or not held.centred or self._axes != 3:  # A5.45: in three axes
            raise ValueError("a place on the ground needs a centred planet in three axes (A5.45)")
        rate = self.planet_spin  # A5.45: a still planet carries its ground at no speed
        rate = 0.0 * SIDEREAL_RATES[held.planet] if rate is None else rate
        angle = self.planet_angle()
        angle = Quantity(0.0, DIMENSIONLESS) if angle is None else angle
        reach = held.radius if height is None else held.radius + height
        return planet_frame.ground_place(reach, latitude, longitude, angle, rate)

    def planet_fixed(self, object_id):
        """A5.45: the body as the turning planet's frame reads it: its place x', velocity v',
        and the centrifugal and Coriolis accelerations that frame adds, by the change of
        frame, every one a Vector operation (planet_frame.seen)."""
        rate = self.planet_spin
        if rate is None or self._axes != 3:  # A5.45: a centred planet turning, in three axes
            raise ValueError("the planet's own frame needs a centred planet turning, in three "
                             "axes (A5.45)")  # fmt: skip
        obj = self._objects[object_id]
        return planet_frame.seen(obj.particle.x, obj.particle.v, self.planet_angle(), rate)

    def turning_left_out(self, object_id):
        """A5.27: the planet does not turn unless A5.30 turns it. What its turning would add
        to the body's acceleration, which the scene leaves out, is at most Omega^2 r, the
        centrifugal pull at the body's distance r from the planet's centre, plus 2 Omega |v|, the
        Coriolis pull at its speed, Omega the planet's sidereal rate: the upper end of
        that sum, in m/s^2, named beside the run and kept out of its ranges, which are
        the model's (decisions, 9). None for a body the planet's pull does not act on."""
        obj = self._objects[object_id]
        if obj.mass is None or not self._acts_on("planet", obj):  # A5.27: off the planet
            return None
        planet = self._fields["planet"]
        if planet.centred:  # A5.45: a centred scene is inertial, its bodies need neither term
            return Quantity(0.0, METRE_PER_SECOND_SQUARED)
        rate = SIDEREAL_RATES[planet.planet]
        r = (obj.particle.x - planet.centre).magnitude()
        bound = (
            rate * rate * r + 2.0 * rate * obj.particle.v.magnitude()
        )  # A5.27: Omega^2 r + 2 Omega |v|; A1.26: |Omega x v| <= Omega |v| by Euclid's norm,
        # the cross product's, whatever norm the scene reads lengths by
        return Quantity(bound.upper, bound.dimension)

    def field_potential(self, object_id, x=None):
        """The body's potential energy in the fields that act on it alone, at the
        place x (its own if None): -m g . x in the uniform field, zero at the origin,
        and m phi(x) in the planet's pull, zero at the ground below the origin
        (A3.8, A5.27); None where neither acts on it. Gravitation's pairs belong to
        the system (A5.10)."""
        obj = self._massive(object_id)
        x = obj.particle.x if x is None else x
        total = None
        if self._acts_on("uniform field", obj):
            g = self._fields["uniform field"].g
            total = energies.potential(
                obj.mass, g, x, Vector.zero(self._axes, METRE), self.rule("A2.2")
            )  # A2.2, as the universe has it
        if self._acts_on("planet", obj):
            u = self._fields["planet"].potential_at(x, metric=self.metric) * obj.mass
            total = u if total is None else total + u
        return total

    def gravity_on(self, object_id):
        """The uniform field's g if it acts on this body, else None (A5.15)."""
        return self._g_on(self._objects[object_id])

    def _g_on(self, obj, planet=True):
        """The field's pull per kilogram on the body where it is now: the uniform
        field's g and, with `planet`, the planet's pull at its place (A5.27); None
        where neither acts on it."""
        g = self._fields["uniform field"].g if self._acts_on("uniform field", obj) else None
        if planet and self._acts_on("planet", obj):
            pull = self._planet_field_at(obj)
            g = pull if g is None else g + pull
        return g

    def _planet_field_at(self, obj):
        """The planet's pull per kilogram at the body's place, worked once for each place object: a
        step's last reading (the record) and the next step's first take the same place, and the pull
        is a function of the place, the field, its formulation, the metric and the rounding mode
        alone, so the kept pull is the one the call would work, bit for bit (performance only)."""
        field, place, metric = self._fields["planet"], obj.particle.x, self.metric
        mode = _quantity._OUTWARD[0]
        kept = self.__dict__.setdefault("_pulls_kept", {}).get(obj.id)
        if (kept is not None and kept[0] is place and kept[1] is field and kept[2] is metric
                and kept[3] == field.formulation and kept[4] == mode):  # fmt: skip
            return kept[5]
        pull = field.field_at(place, metric=metric)
        self._pulls_kept[obj.id] = (place, field, metric, field.formulation, mode, pull)
        return pull

    def weight(self, object_id):
        """The body's weight in the scene's field, m g (A2.14), if the field acts on
        it; else None."""
        obj = self._massive(object_id)
        g = self.gravity_on(object_id)
        return None if g is None else dynamics.weight(obj.mass, g, self.rule("A2.2"))  # A2.2

    def forces(self, object_id):
        """The body's named forces now, besides its weight."""
        return dict(self._massive(object_id).forces)

    def net_force(self, object_id):
        """Every force on the body now, weight first, added as the particle adds
        them; under gravitation, the other bodies' pulls with them (A5.8)."""
        obj = self._massive(object_id)
        total = self._net_force(obj)
        for pull in self.pulls(object_id).values():
            total = total + pull
        return total

    def pulls(self, object_id):
        """A5.8: under gravitation, the pull of each other body with a mass on this
        one, G m1 m2 / r^2 toward it, keyed by the other body's id; taken at the
        bodies' nominal places, as the World's next step takes them (A5.9). None
        is pulled in a scene without gravitation: {}."""
        obj = self._massive(object_id)
        if not self._acts_on("gravitation", obj):
            return {}
        field, here = self._fields["gravitation"], obj.particle.x.nominal()
        found = {}
        for other in self._massive_bodies():
            if other is not obj and self._acts_on("gravitation", other):
                try:
                    found[other.id] = field.pair_force(
                        obj.mass,
                        here,
                        other.mass,
                        other.particle.x.nominal(),
                        self.metric,
                        other.gm,
                    )  # A5.43: the other's G M where given
                except IndeterminateError:  # A5.17: no force where the law has no slope
                    continue
        return found

    def undefined_pulls(self, object_id):
        """A5.17: the other bodies whose pull on this one the environment's law
        leaves undefined here, with the reason: a potential's gradient where the
        metric has a kink, as the taxicab distance has wherever a component of the
        separation is zero. {other body's id: reason}."""
        obj = self._massive(object_id)
        if not self._acts_on("gravitation", obj):
            return {}
        field, here = self._fields["gravitation"], obj.particle.x.nominal()
        found = {}
        for other in self._massive_bodies():
            if other is not obj and self._acts_on("gravitation", other):
                try:
                    field.pair_force(
                        obj.mass,
                        here,
                        other.mass,
                        other.particle.x.nominal(),
                        self.metric,
                        other.gm,
                    )  # A5.43: the other's G M where given
                except IndeterminateError as reason:
                    found[other.id] = str(reason)
        return found

    def _forces_on(self, obj, planet=True, given=None, held=True, weight=True):
        """A2.13: the forces on a body with a mass, in the one order they are
        added: its weight in the scene's field (A2.14), then its named forces as
        they were set. `given` replaces the numbers it names by the World's stand-ins
        (A5.26)."""
        found = []
        if weight:
            g = stepping.stand_in(self._g_on(obj, planet), given)
            if g is not None:
                found.append(dynamics.weight(obj.mass, g, self.rule("A2.2")))  # A2.2
        found += [stepping.stand_in(f, given) for f in obj.forces.values()]
        if held:  # A8.10: a constraint's force, its impulse of the step before over dt
            found += [f for _, f in self._constraints.force_on(obj.id)]
        return found

    def _body_acceleration(self, obj, planet=True, given=None, held=True):
        """The acceleration the forces on a body give it, the field's g added as g itself.

        A2.7: the mass that feels a field is the mass that resists it, so the weight m g over
        m is g and m does not enter: a ranged mass does not widen a fall (the interval
        dependency of dividing m g by the same m). Where inertia is bent (A2.21) the field's
        pull goes through the force and the tensor, as before.
        """
        signs, inertia = self.rule("A2.2"), self.rule("A2.21")
        if self._universe.is_bent("A2.21"):  # A2.7 bent with it: divide by inertial mass M
            total = Vector.zero(self._axes, NEWTON)
            for force in self._forces_on(obj, planet, given, held):
                total = total + force
            return dynamics.acceleration(total, obj.mass, signs, inertia)
        g = stepping.stand_in(self._g_on(obj, planet), given)
        total = Vector.zero(self._axes, NEWTON)
        for force in self._forces_on(obj, planet, given, held, weight=False):
            total = total + force
        a = dynamics.acceleration(total, obj.mass, signs, inertia)  # A2.2, A2.21
        return a if g is None else a + g  # A2.7: m g / m = g

    def _net_force(self, obj, planet=True, given=None):
        """A2.13: the forces summed from zero in the particle's own order, so the
        calculator's a = F / m is the particle's to the last bit. Without `planet`,
        the planet's pull is left out: the World takes it where it places the body."""
        total = Vector.zero(self._axes, NEWTON)
        for force in self._forces_on(obj, planet, given):
            total = total + force
        return total

    def acceleration_now(self, object_id):
        """The body's acceleration in force now, from every force on it, springs and the
        others' pulls included (A2.13, A9.17)."""
        return self._acceleration(self._objects[object_id])

    def _acceleration(self, obj, shared=None):
        """The acceleration in force for the step ahead: given, for a body
        without a mass; F / m for one with (A2.13), and the others' pulls under
        gravitation (A5.8). `shared`: a recording loop's dict, which keeps the whole
        system's accelerations once read (_world_accelerations, charges.acceleration)."""
        if self._relativity.on:  # A13.7: dv/dt of F = dp/dt
            force = None if obj.mass is None else self._net_force(obj)
            return self._relativity.acceleration(obj, force)
        if obj.mass is None:
            return obj.particle.a
        medium = self.rule("A2.3")  # A2.3: F = m a, or Aristotle's v = F / R
        if medium.value != 0.0:
            return self._aristotle_acceleration(obj, medium)
        if not self._calculated(obj):  # the pull the World's next step applies (A5.9)
            try:
                if self._oscillation.holds(obj.id):  # A9.17: stepped with the springs
                    return self._oscillation.acceleration(self, obj, shared)
                if self._charges.holds(obj.id):  # A11.6: the Lorentz force and the rest
                    return self._charges.acceleration(self, obj, shared)
                return self._world_accelerations(shared)[self._world_bodies().index(obj)]
            except IndeterminateError:  # A5.17: the pulls the law defines here, alone
                signs = self.rule("A2.2")  # A2.2, as the universe has it
                inertia = self.rule("A2.21")  # A2.21, as the universe has it
                return dynamics.acceleration(self.net_force(obj.id), obj.mass, signs, inertia)
        return self._body_acceleration(obj)  # A2.2, A2.21, A2.7

    def _world_accelerations(self, shared):
        """The World's applied accelerations (A5.6). Within a recording loop (`shared`), they
        are read once: the loop holds the state fixed, so every body reads the same list."""
        if shared is not None and "world" in shared:
            return shared["world"]
        found = self.world().applied_accelerations()
        if shared is not None:
            shared["world"] = found  # not reached when the call raises: each body meets the error
        return found

    def set_force(self, object_id, name, force):
        """A2.12: the body's force `name` is `force`, a vector of newtons, from now
        until changed; None ends it. At the start it is part of the start. One end
        of a pair is refused: a pair is set as a pair (A2.18)."""
        interactions.refuse_one_end(self, object_id, name)
        self._set_force(object_id, name, force)

    def _set_force(self, object_id, name, force):
        obj = self._massive(object_id)
        if force is not None:
            self._checked(force, NEWTON, "a force")
        self._put_force(obj, name, force)
        self._oscillation.forces_changed()  # A9.25: a held body's closed form begins a new stretch
        if self._at_start():
            obj.start_forces = dict(obj.forces)
            self._restart(obj)
        else:
            self._begin_phase(obj)
            self._record(obj)
        self._refresh_watches(object_id, teleported=False)
        logger.info("set_force: %s %s = %s at t=%s", object_id, name, force, self._time)

    @staticmethod
    def _put_force(obj, name, force):
        if force is None:
            obj.forces.pop(name, None)
        else:
            obj.forces[name] = force

    def set_force_pair(self, first_id, second_id, name, force):
        """A2.15: a push between two bodies, the third law: `force` on the first,
        its opposite on the second, under one name; None ends both (A2.18). With the
        third law off, the first alone (A2.19)."""
        self._pairs.register(self._massive(first_id), self._massive(second_id), name)
        self._set_force(first_id, name, force)
        self._set_force(second_id, name, interactions.reaction_of(self, force))  # A2.18, A2.19

    @property
    def third_law(self):
        """Whether a push between two bodies acts on both, equal and opposite: A2.19 as the
        scene's universe has it (A0.43)."""
        return self.rule("A2.19")  # A2.19, as the universe has it

    def set_third_law(self, on):
        """A2.19: Newton's third law for pushes between two bodies, chosen before a run.
        Off, each push set as a pair acts on its first body alone; collisions, contacts
        and gravitation keep their pairs (A2.18). The same call as bend("A2.19", on)."""
        if not self._at_start():  # A2.19
            raise ValueError("the third law is chosen before a run (A2.19)")
        self.bend("A2.19", bool(on))
        logger.info("set_third_law: %s", on)

    def remake_reactions(self):
        """A2.19: each push set as a pair given its reaction, or none, as the universe has the
        third law; the bend of A2.19 calls it."""
        for first, second, name in self.force_pairs():
            action = self._objects[first].forces.get(name)
            self._set_force(second, name, interactions.reaction_of(self, action))

    def force_pairs(self):
        """A2.18: every push set as a pair: (first body's id, second body's id, name)."""
        return self._pairs.all()

    def pair_partner(self, object_id, name):
        """The other body of the pair `name` this body is one end of; None if none (A2.18)."""
        return self._pairs.partner(object_id, name)

    def interactions(self):
        """A2.18: every interaction between two bodies now, each a pair (simulation.interactions)."""
        return interactions.interactions(self)

    def _check_pairs(self):
        """After every step each interaction is checked (simulation.interactions.check); a
        failure fails the step, naming the assumption its check enforces."""
        try:
            interactions.check(self)
        except interactions.PairError as reason:
            raise ValidationError(f"at t = {self._time}: {reason}") from reason

    # --- the frame the scene is read in -----------------------------------------------------

    @property
    def frame(self):
        """The frame the scene is read in, {"rider": id}; None, the scene's own (A2.20)."""
        return None if self._frame is None else dict(self._frame)

    @property
    def fictitious_forces(self):
        """Whether the frame's own forces are counted on every body there (A2.20)."""
        return self._fictitious

    def set_frame(self, rider_id, turning=False):
        """A2.20: read the scene from a frame riding a body with a mass, its origin at
        the body's centre, its axes parallel to the scene's, or turning with a rigid
        body (A6.13); None reads it in the scene's own frame. The scene still steps in
        its own, inertial frame (A2.10). Chosen at any moment; the first law's verdict
        there is checked every step."""
        if rider_id is not None:
            rider = self._massive(rider_id)  # A2.20: a frame rides a body with a mass
            if turning and rider.shape is None:  # A6.13: axes turn with a rigid body
                raise ValueError(f"{rider.name} has no orientation: a frame turns with a rigid "
                                 "body (A6.13)")  # fmt: skip
        self._frame = None if rider_id is None else {"rider": rider_id, "turning": bool(turning)}
        self._check_frame()
        logger.info("set_frame: %s", rider_id)

    def set_fictitious_forces(self, on):
        """A2.20: whether the frame's own forces, -m A, are counted on every body there.
        Uncounted, the first two laws fail in a frame that accelerates, and the
        readings show them failing; counted, they hold, and every step checks it."""
        self._fictitious = bool(on)
        self._check_frame()
        logger.info("set_fictitious_forces: %s", on)

    def frame_view(self):
        """A2.20: every body with a mass as the frame reads it (simulation.frames)."""
        return [] if self._frame is None else frames.observe(self)

    def _check_frame(self):
        """After every step the first law's verdict in the frame is checked
        (simulation.frames.check); a failure fails the step, naming its assumption."""
        try:
            frames.check(self)
        except frames.FrameError as reason:
            raise ValidationError(f"at t = {self._time}: {reason}") from reason

    def remove_object(self, object_id):
        """Takes a body out, with every watch, scheduled change and stop that
        depends on it (A0.37)."""
        if self._frame is not None and self._frame["rider"] == object_id:  # A2.20
            self._frame = None
        self._rests = [(i, w) for i, w in self._rests if i != object_id]
        self._rested.pop(object_id, None)
        self._action_bodies.pop(object_id, None)  # A10.9: a removed body is stepped by nothing
        del self._objects[object_id]
        del self._traces[object_id]
        self._contacts.removed(object_id)
        self._constraints.removed(object_id)
        self._materials.pop(object_id, None)
        self._oscillation.removed(object_id)
        self._charges.removed(object_id)
        self._pairs.removed(object_id)
        self._world = None
        for watch in [w for w in self._watches if object_id in w.object_ids]:
            self.unwatch(watch)
        self._schedule = [c for c in self._schedule if c.object_id != object_id]
        logger.info("remove_object: %s", object_id)

    def get_object(self, object_id):
        return self._objects[object_id]

    def objects(self):
        return list(self._objects.values())

    def set_name(self, object_id, name):
        self._objects[object_id].name = name  # A0.34: an authoring fact
        logger.info("set_name: %s %r", object_id, name)

    def set_color(self, object_id, color):
        self._objects[object_id].color = color  # A0.34: an authoring fact
        logger.info("set_color: %s %s", object_id, color)

    def set_hue(self, object_id, hue):
        """The body's colour as a hue angle (A0.34, an authoring fact): the hue of an HSV colour of full
        saturation and 0.85 value, a quarter turn from red to green and so on round the wheel, so bodies named in order
        take colours in order."""
        require(hue, DIMENSIONLESS, "a hue")
        import colorsys

        red, green, blue = colorsys.hsv_to_rgb((float(hue.value) / (2.0 * math.pi)) % 1.0, 0.85, 0.85)
        self.set_color(object_id, "#{:02X}{:02X}{:02X}".format(round(255 * red), round(255 * green), round(255 * blue)))

    def set_position(self, object_id, x):
        self._edit(object_id, "x", self._checked(x, METRE, "a position x"))

    def set_velocity(self, object_id, v):
        self._refuse_rate_body([object_id], "given velocity")  # A0.47
        self._edit(object_id, "v", self._checked(v, METRE_PER_SECOND, "a velocity v"))

    def set_acceleration(self, object_id, a):
        self._refuse_rate_body([object_id], "given acceleration")  # A0.47
        if self._objects[object_id].mass is not None:  # A2.11
            raise ValueError("a body with a mass is accelerated by forces: set a force instead")
        self._edit(object_id, "a", self._checked(a, METRE_PER_SECOND_SQUARED, "an acceleration a"))

    def _edit(self, object_id, name, value):
        """A0.25: at the start an edit sets the start; later it changes the motion
        from now on, and the calculator follows it (A0.32)."""
        obj = self._objects[object_id]
        if name == "a":  # A0.26: the given acceleration; the changes in force stay on top of it
            obj.given_a = value
            value = self._total_acceleration(obj)
        setattr(obj.particle, name, value)
        self._contacts.forget(object_id)  # A7.16: moved by hand, no longer known apart
        self._constraints.forget(object_id)  # A8.8: its error is no longer the solve's
        self._oscillation.restart(self)  # A9.17: the springs' estimate begins again
        self._charges.changed()  # A11.15: Boris begins again from the edited state
        if self._at_start():
            given = obj.particle.a if obj.mass is not None else obj.given_a
            obj.start = (obj.particle.x, obj.particle.v, given)
            self._restart(obj)
        else:
            self._begin_phase(obj, edited=name)
            self._record(obj)
            if obj.mass is not None and name in ("x", "v"):
                self._laws_restart(f"a body's {name} was set by hand")
        self._refresh_watches(object_id, teleported=name in ("x", "v"))
        self._restart_world()
        logger.info("set_%s: %s %s at t=%s", name, object_id, value, self._time)

    def _gravity_state(self, obj):
        """The planet's potential at the body's place, its squared speed, its distance from the planet's centre
        and its squared acceleration now (A15a.2, A15a.5)."""
        planet = self._fields["planet"]
        gm, _ = PLANETS[planet.planet]
        r = (obj.particle.x - planet.centre).magnitude()
        accel = self._acceleration(obj)
        return (weak_field.newtonian_potential(gm, r), obj.particle.v.dot(obj.particle.v), r,
                accel.dot(accel))

    def _gravity_clock_start(self, obj):
        """A15a.5: a relativistic scene's clock under a planet's weak field, from the body's state now. A
        massive body in the planet's pull has its calculator begun again here, so the closed form holds the pull
        this step applies (A13.7, A5.28). Returns the start's state, or None with no planet."""
        if not self._relativity.on or "planet" not in self._fields:
            return None
        if obj.mass is not None and self._acts_on("planet", obj):
            obj.phases = [self._phase(obj, obj.particle.x, obj.particle.v, "start")]
        return self._gravity_state(obj)

    def _gravity_clock_end(self, obj, start):
        """A15a.5: the clock's excess over the step, from the state at its start and its end."""
        if start is None:
            return
        gm, _ = PLANETS[self._fields["planet"].planet]
        self._relativity.advance_gravity(obj.id, start, self._gravity_state(obj), self._step_size,
                                         self._relativity.c, gm)

    def _begin_phase(self, obj, edited=None):
        """A0.32: the calculator starts a new stretch now, from its own state, or
        from the body's edited position or velocity, or the velocity a collision
        set (A4.9), with the body's acceleration."""
        last, particle = obj.phases[-1], obj.particle
        # audit section 4.4: a collision sets the place too, x⁺ = x + τ (v⁺ - v), from the model
        x0 = particle.x if edited in ("x", "branch", "collision") else last.position(self._time)
        set_now = ("v", "collision", "contact", "branch")  # A4.9, A7.15: a velocity set in an instant
        v0 = particle.v if edited in set_now else last.velocity(self._time)
        obj.phases.append(self._phase(obj, x0, v0, edited))

    def _phase(self, obj, x0, v0, cause):
        """A new stretch from now, with the acceleration in force and, for a body
        with a mass, the forces giving it (A3.10). The pulls of gravitation have no
        closed form and stay out of it (A5.9)."""
        if self._relativity.on:  # A13.7: the force held, along its exact closed form
            force = None if obj.mass is None else self._net_force(obj)
            return self._relativity.phase(self, obj, x0, v0, cause, force)
        if self.on_rate_law(obj):  # A0.47: the calculator follows x0 e^(k t)
            return RatePhase(self._time, x0, obj.particle.rate, cause)
        if obj.mass is None:
            phase = Phase(self._time, x0, v0, obj.particle.a, cause)
            if self.rule("A1.5").value != 0.0 and self._axes == 2:  # A1.5 bent: the axes talk
                phase.coupling = self.rule("A1.5")
            return phase
        g = self._g_on(obj)
        weight = None if g is None else dynamics.weight(obj.mass, g, self.rule("A2.2"))  # A2.2
        a = self._body_acceleration(obj)  # A5.9: no pulls in a phase; A2.2, A2.7
        planet = self._fields["planet"] if self._acts_on("planet", obj) else None  # A5.28
        pulled_at = None if planet is None else obj.particle.x
        forces = {**obj.forces, **dict(self._constraints.force_on(obj.id))}  # A8.10
        phase = Phase(self._time, x0, v0, a, cause, forces, weight, pulled_at, planet)
        if self.rule("A1.5").value != 0.0 and self._axes == 2:  # A1.5 bent: the axes talk for a mass too
            phase.coupling = self.rule("A1.5")
        return phase

    def _take_branches(self):
        """A4.4 (owner notes 89 and 108): a body whose last reading covered both outcomes of a
        contact goes on from the branch proven past it, its calculator restarted there."""
        branches, self._branches = self._branches, {}
        for object_id, (x, v) in branches.items():
            obj = self._objects.get(object_id)
            if obj is None:
                continue
            obj.particle.x, obj.particle.v = x, v
            self._begin_phase(obj, edited="branch")
            self._refresh_watches(object_id, teleported=True)

    def _restart(self, obj):
        """At the start: the calculator's motion, and the body's one sample,
        begin again from its particle as it now is."""
        obj.phases = [self._phase(obj, obj.particle.x, obj.particle.v, "start")]
        self._traces[obj.id].drop_last()
        self._record(obj)

    def _record(self, obj, shared=None):
        """The body's sample now, on the calculator's phase in force. `shared`: the recording
        loop's dict of whole-system accelerations, read once for all its bodies (_acceleration)."""
        particle = obj.particle
        self._traces[obj.id].append(
            self._time, particle.x, particle.v, self._acceleration(obj, shared), len(obj.phases) - 1
        )
        if self._relativity.on:  # A13.20: each body's clock, beside the scene's
            self._relativity.record(obj, self._time)

    # --- scheduled changes ----------------------------------------------------------------

    def schedule_acceleration(self, object_id, time, a, until=None):
        """From `time` on, body `object_id` adds a to its acceleration, until `until` if
        one is given: the sum of its given acceleration and every change in force is its
        acceleration (A0.26). Each change takes effect at the first step whose time reaches
        its moment."""
        require(time, SECOND, "a moment")
        self._checked(a, METRE_PER_SECOND_SQUARED, "an acceleration")
        self._refuse_rate_body([object_id], "scheduled acceleration")  # A0.47
        if self._objects[object_id].mass is not None:  # A2.11
            raise ValueError("a body with a mass is accelerated by forces: schedule a force")
        if self._objects[object_id].static:  # A7.12
            raise ValueError("a static body never moves: it takes no acceleration (A7.12)")
        if time.upper < self._time.lower:
            raise ValueError(f"{time} has passed (t = {self._time}); edit the acceleration instead")
        if until is not None:
            require(until, SECOND, "a moment")
            if until.lower <= time.upper:  # A0.26: a change ends after it begins
                raise ValueError(f"the change ends at {until}, before it begins at {time}")
            if until.upper < self._time.lower:
                raise ValueError(f"{until} has passed (t = {self._time}); the change is over")
        change = ScheduledAcceleration(time, object_id, a, until)
        self._schedule.append(change)
        logger.info("schedule_acceleration: %s", change)
        self._apply_due_changes()
        return change

    def schedule_force(self, object_id, time, name, force):
        """From `time` on, the body's force `name` is `force` (None ends it): it
        takes effect at the first step whose time reaches `time` (A0.26, A2.12).
        One end of a pair is refused: a pair is scheduled as a pair (A2.18)."""
        interactions.refuse_one_end(self, object_id, name)
        return self._schedule_force(object_id, time, name, force)

    def _schedule_force(self, object_id, time, name, force, reaction=False):
        require(time, SECOND, "a moment")
        self._massive(object_id)
        if force is not None:
            self._checked(force, NEWTON, "a force")
        if time.upper < self._time.lower:
            raise ValueError(f"{time} has passed (t = {self._time}); set the force instead")
        change = ScheduledForce(time, object_id, name, force, reaction)
        self._schedule.append(change)
        logger.info("schedule_force: %s", change)
        self._apply_due_changes()
        return change

    def schedule_force_pair(self, first_id, second_id, time, name, force):
        """A2.15: a pair scheduled together, equal and opposite, one name (A2.18)."""
        self._pairs.register(self._massive(first_id), self._massive(second_id), name)
        opposite = None if force is None else pairs.reaction(force)  # A2.18: the other end
        return (
            self._schedule_force(first_id, time, name, force),
            self._schedule_force(second_id, time, name, opposite, reaction=True),
        )

    def schedule_field(self, name, time, on):
        """A5.15: from `time` on, the field `name` is on or off: it takes effect at
        the first step whose time reaches `time`, as a scheduled force does (A0.26).
        A reset turns it back as it was."""
        require(time, SECOND, "a moment")
        if name not in self._fields:
            raise ValueError(f"the scene has no field {name!r}; its fields are {self.fields()}")
        if time.upper < self._time.lower:
            raise ValueError(f"{time} has passed (t = {self._time}); turn the field on or off")
        change = ScheduledField(time, name, bool(on))
        self._field_schedule.append(change)
        logger.info("schedule_field: %s", change)
        self._apply_due_changes()
        return change

    def field_schedule(self, name=None):
        """Every field's scheduled turning on or off (or one field's), earliest first."""
        found = [c for c in self._field_schedule if name is None or c.name == name]
        return sorted(found, key=lambda c: c.time.value)

    def applied(self, change):
        """Whether a scheduled change has taken effect in this run."""
        return change in self._applied

    def unschedule(self, change):
        if isinstance(change, ScheduledField):
            self._field_schedule.remove(change)
        else:
            if isinstance(change, ScheduledAcceleration) and change in self._applied:  # A0.26
                raise ValueError(
                    f"{change} has taken effect in this run: reset the scene to remove it, or "
                    "schedule a change with its end (until) in advance"
                )
            self._schedule.remove(change)
        self._applied.discard(change)
        self._ended.discard(change)
        logger.info("unschedule: %s", change)

    def scheduled_changes(self, object_id=None):
        """Every scheduled change (or one body's), earliest first."""
        found = [c for c in self._schedule if object_id is None or c.object_id == object_id]
        return sorted(found, key=lambda c: c.time.value)

    def _apply_due_changes(self):
        """A0.26: each change whose moment the clock's range has reached, once a run."""
        for change in self.field_schedule():  # A5.15: a field turned on or off
            if change not in self._applied and self._time.upper >= change.time.lower:
                self._applied.add(change)
                change.before, self._on[change.name] = self._on[change.name], change.on
                self._fields_changed(record=False)
                logger.info("field %s turned %s at t=%s", change.name, change.on, self._time)
        for change in self.scheduled_changes():
            if isinstance(change, ScheduledAcceleration):
                self._apply_acceleration(change)
                continue
            if change not in self._applied and self._time.upper >= change.time.lower:
                self._applied.add(change)
                obj = self._objects[change.object_id]
                if change.reaction and not self.third_law:  # A2.19 as bent: no reaction is made
                    continue
                self._put_force(obj, change.name, change.force)  # A2.12
                if self._at_start():
                    self._restart(obj)  # the start's sample shows the acceleration in force
                else:
                    self._begin_phase(obj)
                self._refresh_watches(change.object_id, teleported=False)

    def _apply_acceleration(self, change):
        """A0.26: a contribution to a body's acceleration begins at its moment and ends at its
        `until`, each at the first step whose time reaches it. The body's acceleration is then
        its given one plus each contribution in force."""
        obj = self._objects[change.object_id]
        began = change not in self._applied and self._time.upper >= change.time.lower
        if began:
            self._applied.add(change)
        ended = (
            change in self._applied
            and change not in self._ended
            and change.until is not None
            and self._time.upper >= change.until.lower
        )
        if ended:
            self._ended.add(change)
        if not (began or ended):
            return
        obj.particle.a = self._total_acceleration(obj)  # A0.26: the sum in force, at this step
        if self._at_start():
            self._restart(obj)  # the start's sample shows the acceleration in force
        else:
            self._begin_phase(obj)
        self._refresh_watches(change.object_id, teleported=False)

    def _total_acceleration(self, obj):
        """A0.26: the given acceleration plus each scheduled contribution in force on the body
        now, added in the order of their moments."""
        total = obj.given_a
        for change in self.scheduled_changes(obj.id):
            if isinstance(change, ScheduledAcceleration) and change in self._applied:
                if change not in self._ended:  # A0.26: a contribution in force adds to it
                    total = total + change.acceleration
        return total

    def acceleration_from_change(self, change):
        """The body's acceleration from a scheduled contribution's moment on: its given
        acceleration and every contribution in force at that moment."""
        obj = self._objects[change.object_id]
        total = obj.given_a
        for other in self.scheduled_changes(obj.id):
            if not isinstance(other, ScheduledAcceleration):
                continue
            starts = other.time.lower <= change.time.lower
            ends = other.until is None or change.time.lower < other.until.lower
            if starts and ends:
                total = total + other.acceleration
        return total

    # --- watches ----------------------------------------------------------------------------

    def watch_position(self, object_id, x, axis=None):
        """When does the body reach position x (on `axis`, in two or three axes)?"""
        if isinstance(object_id, action_watches.ActionPart):  # a particle or coordinate of an action world
            return self._add_action_watch("position", object_id, x, axis)
        target = require(x, METRE, "a position")
        return self._add_watch(Watch("position", [object_id], target, self._watched_axis(axis)))

    def watch_velocity(self, object_id, v, axis=None):
        """When does the body reach velocity v (on `axis`, in two or three axes)?"""
        if isinstance(object_id, action_watches.ActionPart):
            return self._add_action_watch("velocity", object_id, v, axis)
        target = require(v, METRE_PER_SECOND, "a velocity")
        return self._add_watch(Watch("velocity", [object_id], target, self._watched_axis(axis)))

    def watch_meeting(self, first_id, second_id, axis=None):
        """When are the two bodies at the same place (on `axis`, in two or three axes)?"""
        if first_id == second_id:
            raise ValueError("a body is always where it is: a meeting needs two bodies")
        return self._add_watch(
            Watch("meeting", [first_id, second_id], None, self._watched_axis(axis))
        )

    def watch_extremum(self, object_id, reading, axis, kind):
        """When does a body's position ("position") or velocity ("velocity") reach its maximum
        ("max") or its minimum ("min") on `axis`? (Tier 0's re-opening of D26, B6.)

        A position's extremum lies where its velocity is zero: the step's quadratic puts the
        vertex at t = t0 - v0/a (A0.15), and the event's window is that vertex's range, from the
        ranges of v0 and a. Its value is the hull of the position over the window. A velocity's
        extremum lies at the step's end where the acceleration changes sign (A0.15), and its
        value is the hull of the velocity over the window the crossing proves.
        """
        if reading not in ("position", "velocity"):
            raise ValueError(f"an extremum's reading is \"position\" or \"velocity\", not {reading!r}")
        if kind not in ("max", "min"):
            raise ValueError(f"an extremum is \"max\" or \"min\", not {kind!r}")
        if self._relativity.on:
            raise ValueError("watch_extremum rests on Tier 0's closed form, and is refused under relativity")
        name = f"{reading} {'maximum' if kind == 'max' else 'minimum'}"
        return self._add_watch(Watch(name, [object_id], None, self._watched_axis(axis)))

    def _watched_axis(self, axis):
        """A1.15: on a line no axis is named; in two or three axes one must be."""
        if self._axes == 1:
            if axis not in (None, 0):
                raise ValueError(f"a line has one axis; there is no axis {axis}")
            return None
        if axis is None:
            raise ValueError(f"which axis? this scene has {self._axes}: 0 (x), 1 (y) or 2 (z)")
        if not isinstance(axis, int) or not 0 <= axis < self._axes:
            raise ValueError(f"this scene has {self._axes} axes; there is no axis {axis!r}")
        return axis

    def _add_action_watch(self, kind, part, target, axis):
        """A10.14: a watch on a particle's place or velocity, or a coordinate, of an action world; its events found
        on the step's interpolant, each window an estimate (simulation/mechanics/action_watches.py)."""
        self._lagrangian.get(part.system)  # a system that is there
        if part.coordinate is None:
            require(target, METRE if kind == "position" else METRE_PER_SECOND, f"a {kind}")
        value = target.value if hasattr(target, "value") else target
        axis = self._watched_axis(axis) if part.coordinate is None else None
        watch = action_watches.ActionWatch(kind, part, value, axis)
        self._action_watches.append(watch)
        self._occurrences[watch] = []
        logger.info("watch: %s", watch)
        return watch

    def _action_watch_step(self, starts):
        """A10.14: the events of the action worlds' watches crossed in the step just taken."""
        noticed = []
        for watch in self._action_watches:
            record = self._lagrangian.get(watch.part.system)
            start = starts.get(watch.part.system)
            if start is None:
                continue
            system = record.system
            runs = record.spans or [[start, record.phase]]
            found = action_watches.crossing(system, watch, [[system.to_state(x) for x in run] for run in runs],
                                            record.method)
            if found is None:
                continue
            window, came, reason = found
            number = len(self._occurrences[watch]) + 1
            occurrence = Occurrence(watch, number, self._time, {}, 1 if came > 0.0 else -1)
            occurrence.window = window
            occurrence.reason = reason
            self._occurrences[watch].append(occurrence)
            noticed.append(occurrence)
        return noticed

    def _add_watch(self, watch):
        for object_id in watch.object_ids:
            self._objects[object_id]  # bodies that are there
        self._refuse_rate_body(watch.object_ids, "watch: its calculator has no roots")  # A0.47
        if self.rule("A1.5").value != 0.0 and watch.axis != 1:  # A1.5 bent: only the second axis stays ours
            raise ValueError("where the axes talk, the calculator's moments are worked out on the second "
                             "axis alone: watch y (A1.5 bent)")
        if self._runs_backward():  # A0.17 bent: the bracket of an event is read forward in time
            raise ValueError("a watch brackets an event from the time before it to the time after: "
                             "where time runs backward the windows are not built (A0.17 bent)")
        self._watches.append(watch)
        self._occurrences[watch], self._calculator_moments[watch] = [], []
        self._trackers[watch] = _Tracker(self._difference(watch), self._time)
        logger.info("watch: %s", watch)
        return watch

    def rest_when(self, object_id, watch):
        """The body comes to rest where `watch` fires (A0.50): from the event's moment it keeps the place it had
        there, with no velocity and no acceleration, and the run goes on for the other bodies. The idealization of
        a landing is this one's, a body that stays where it came down; it is no contact force (a floor is Tier 7's,
        A7.1), so the body is not stopped by anything the scene holds and nothing it touches is pushed. A body with
        a mass is also taken out of every field's set (A5.15), so that no field moves it again. The place is the
        range the event's window proves (A0.28); an event with no proven window leaves the body where the step that
        noticed it found it."""
        self._objects[object_id]
        if watch not in self._watches:
            raise ValueError(f"{watch} is not one of this scene's watches")
        if (object_id, watch) not in self._rests:
            self._rests.append((object_id, watch))
        logger.info("rest_when: %s at %s", object_id, watch)

    def _come_to_rest(self, occurrence):
        """A0.50: each body registered to rest at this event stops where it was (rest_when)."""
        for object_id, watch in self._rests:
            if watch is not occurrence.watch or object_id not in self._objects or object_id in self._rested:
                continue
            obj = self._objects[object_id]
            if object_id in occurrence.state_windows:
                x = occurrence.state_windows[object_id][0]
            elif object_id in occurrence.states:
                x = occurrence.states[object_id][0]
            else:
                x = obj.particle.x
            line = self._axes == 1  # a line's bodies hold quantities, a plane's or space's vectors
            still = 0.0 * METRE_PER_SECOND if line else Vector.zero(self._axes, METRE_PER_SECOND)
            removed = []
            if obj.mass is None:
                self.set_acceleration(object_id, 0.0 * METRE_PER_SECOND_SQUARED if line
                                      else Vector.zero(self._axes, METRE_PER_SECOND_SQUARED))  # fmt: skip
            else:
                for name in self._fields:
                    if object_id in self._members[name]:
                        self._members[name].discard(object_id)
                        removed.append(name)
                if removed:
                    self._fields_changed()
            self.set_velocity(object_id, still)
            self.set_position(object_id, x)
            self._rested[object_id] = removed
            logger.info("rest: %s at t=%s, at %s", object_id, self._time, x)

    def unwatch(self, watch):
        self._rests = [(i, w) for i, w in self._rests if w is not watch]
        self._watches.remove(watch)
        for table in (self._trackers, self._occurrences, self._calculator_moments):
            del table[watch]
        if self._stop is watch:
            self._stop = None
        logger.info("unwatch: %s", watch)

    def watches(self):
        return list(self._watches)

    def occurrences(self, watch=None):
        """The events the simulation noticed, each with its window and its
        validation (all watches' in order of watch, or one watch's)."""
        if watch is not None:
            return list(self._occurrences[watch])
        return [o for w in self._watches + self._action_watches for o in self._occurrences[w]]

    def calculator_moments(self, watch):
        """The calculator's moments for a watch so far: (time, {id: (x, v)})."""
        return list(self._calculator_moments[watch])

    def _difference(self, watch):
        """The watched difference, zero at the event: on the watched axis (A1.15)."""
        axis = watch.axis or 0
        first = self._objects[watch.object_ids[0]].particle
        if watch.kind == "proper time":  # A13.20: a body's own clock
            return first.proper_time - watch.target
        if watch.kind == "position":
            return _parts(first.x)[axis] - watch.target
        if watch.kind == "velocity":
            return _parts(first.v)[axis] - watch.target
        if watch.kind in EXTREMUM_KINDS:  # B6: the derivative whose sign change is the extremum
            derivative = first.v if EXTREMUM_KINDS[watch.kind][0] == "position" else first.a
            return _parts(derivative)[axis]
        second = self._objects[watch.object_ids[1]].particle
        return _parts(first.x - second.x)[axis]  # the gap between them, on the watched axis

    def _refresh_watches(self, object_id, teleported):
        """After a change to a body: the calculator's moments for its watches
        must be worked out again; and after an edit of its position or velocity,
        a jump that is no motion, its watches start over from now, so the jump
        is no crossing and no window reaches back across it (A0.36)."""
        for watch in self._watches:
            if object_id in watch.object_ids:
                if teleported:
                    self._trackers[watch] = _Tracker(self._difference(watch), self._time)
                else:
                    self._trackers[watch].roots = None

    def take_refusals(self):
        """The refusals the calculator met since the last call, as (watch, error) pairs; emptied."""
        taken, self._refusals = self._refusals, []
        return taken

    def _calculator_roots(self, watch, before=None):
        """The calculator's moments for the watch, from the current phases; none
        when it cannot tell, or when a watched body has no closed form (A5.9)."""
        if not all(self._calculated(self._objects[i]) for i in watch.object_ids):
            return []
        try:
            if self._relativity.on:  # A13.7: the closed form's moments within the step
                return self._relativity.roots(self, watch, before, self._time)
            return self._roots_from_phases(watch)
        except IndeterminateError as reason:
            logger.warning("the calculator cannot answer %s: %s", watch, reason)
            if all(str(old) != str(reason) for _, old in self._refusals):
                self._refusals.append((watch, reason))  # A0.11: said in the window too, once
            return []

    def _roots_from_phases(self, watch):
        """The calculator's moments: Tier 0's closed form on the watched axis (A1.15)."""
        axis = watch.axis or 0
        first = self._objects[watch.object_ids[0]].phases[-1]
        x0, v0, a = (_parts(value)[axis] for value in (first.x0, first.v0, first.a))
        if watch.kind in EXTREMUM_KINDS:
            return self._extremum_moments(watch, first, v0, a)
        if watch.kind == "position":
            found = closed_form.times_at_position(x0, v0, a, watch.target)
            return [first.t0 + t for t in found]
        if watch.kind == "velocity":
            found = closed_form.time_at_velocity(v0, a, watch.target)
            return [] if found is None else [first.t0 + found]
        second = self._objects[watch.object_ids[1]].phases[-1]
        common = first.t0 if first.t0.value >= second.t0.value else second.t0
        (x1, v1), (x2, v2) = first.state(common), second.state(common)
        found = closed_form.meeting_times(
            _parts(x1)[axis], _parts(v1)[axis], _parts(first.a)[axis],
            _parts(x2)[axis], _parts(v2)[axis], _parts(second.a)[axis],
        )  # fmt: skip
        return [common + t for t in found]

    def _extremum_moments(self, watch, phase, v0, a):
        """The calculator's moment of an extremum (B6): the vertex of the stretch's quadratic,
        where the velocity is zero, t = t0 - v0/a (A0.15), if the vertex is the kind asked
        for: a maximum where a is surely below zero, a minimum where it is surely above. A
        velocity's extremum has no moment here: it lies where a changes sign, between steps
        (A0.15). IndeterminateError where a's range holds zero and cannot say which way the
        vertex opens (A0.11)."""
        reading, sign = EXTREMUM_KINDS[watch.kind]
        if reading == "velocity":
            return []
        if a.lower == 0.0 and a.upper == 0.0:  # A0.15: a constant velocity has no vertex
            return []
        if a.lower <= 0.0 <= a.upper:
            raise IndeterminateError("the vertex of a position's extremum: a's range holds zero")
        opens_down = a.upper < 0.0  # A0.15: the step's quadratic opens down where a < 0
        if opens_down != (sign == 1):
            return []  # the vertex is the other kind of extremum
        return [phase.t0 - v0 / a]  # A0.15: the vertex at t = t0 - v0/a

    def _root_widened(self, watch, root, states):
        """A5.28: a calculator's moment for a body whose stretch carries a model
        error, widened by how long the closed form takes to move by that error on
        the watched axis. Moving at a speed of at least |v| there, with an
        acceleration of at most |a|, it covers d in t = 2 d / |v| so long as |a| t
        stays under |v| / 2; a velocity watch's d in v is covered in 2 d / |a|.
        Where neither holds, at a turning point, the moment is undetermined."""
        axis = watch.axis or 0
        phases = [self._objects[i].phases[-1] for i in watch.object_ids]
        if all(phase.model is None for phase in phases):
            return root
        by_velocity = watch.kind == "velocity" or watch.kind in EXTREMUM_KINDS  # B6: a vertex
        role = 1 if by_velocity else 0  # moves with the velocity's error, dv / |a| (A5.28)
        error = None
        for phase in phases:
            if phase.model is not None:
                part = _parts(phase.model[role])[axis]
                error = part if error is None else error + part
        x1, v1 = states[watch.object_ids[0]]
        a = _parts(phases[0].a)[axis]
        if watch.kind == "meeting":
            x2, v2 = states[watch.object_ids[1]]
            speed = abs(_parts(v1)[axis] - _parts(v2)[axis])
            a = a - _parts(phases[1].a)[axis]
        else:
            speed = abs(_parts(v1)[axis])
        size = abs(a)
        if by_velocity:
            if size.lower <= 0.0:
                raise IndeterminateError("a velocity watch's moment where nothing accelerates")
            return root.widened_by(error * 2.0 / size)
        if speed.lower <= 0.0:
            raise IndeterminateError("the moment is a turning point: the model error moves it")
        wait = error * 2.0 / speed
        if (size * wait).upper >= 0.5 * speed.lower:
            raise IndeterminateError("the body slows too fast there for the model error's moment")
        return root.widened_by(wait)

    def _calculator_states(self, watch, time):
        return {i: self._objects[i].phases[-1].state(time) for i in watch.object_ids}

    # --- stopping and running ---------------------------------------------------------------

    @property
    def stop(self):
        """What run() stops at: a moment (a time quantity), a watch, or None."""
        return self._stop

    @property
    def stopped(self):
        """Whether the last step reached the stop."""
        return self._stopped

    def stop_at_time(self, time):
        self._stop = require(time, SECOND, "a stopping time")
        logger.info("stop_at_time: %s", time)

    def watch_general(self, solver_name, member, target):
        """Watch when a general solver's named reading (`solver.reading(name, member)`) crosses `target`."""
        t_val = float(target.value) if hasattr(target, "value") else float(target)
        gs = self._general_solvers.get(solver_name)
        prev = None
        if gs is not None and hasattr(gs, "reading"):
            q0 = gs.reading(solver_name, member)
            if q0 is not None:
                prev = float(q0.value) if hasattr(q0, "value") else float(q0)
        watch = Watch(f"general:{solver_name}.{member}", [solver_name], Quantity(t_val, DIMENSIONLESS), None)
        self._general_watches.append({"watch": watch, "solver": solver_name, "member": member, "target": t_val, "prev": prev})
        self._occurrences[watch] = []
        logger.info("watch_general: %s.%s reaches %g", solver_name, member, t_val)
        return watch

    def _general_watch_step(self, before_t):
        noticed = []
        t_now = float(self._time.value)
        t_bef = float(before_t.value)
        for entry in self._general_watches:
            gs = self._general_solvers.get(entry["solver"])
            if gs is None or not hasattr(gs, "reading"):
                continue
            q_now = gs.reading(entry["solver"], entry["member"])
            if q_now is None:
                continue
            val = float(q_now.value) if hasattr(q_now, "value") else float(q_now)
            prev = entry["prev"]
            target = entry["target"]
            entry["prev"] = val
            if prev is None:
                continue
            d0, d1 = prev - target, val - target
            if (d0 == 0.0) or (d0 < 0.0 <= d1) or (d0 > 0.0 >= d1):
                frac = 0.0 if (val == prev) else max(0.0, min(1.0, (target - prev) / (val - prev)))
                t_cross = t_bef + frac * (t_now - t_bef)
                half_w = max(0.5 * abs(t_now - t_bef), 1e-12)
                win = Quantity(t_cross, SECOND, radius=half_w)
                came_from = -1 if d0 < 0.0 else (1 if d0 > 0.0 else 0)
                num = len(self._occurrences[entry["watch"]]) + 1
                occ = Occurrence(
                    entry["watch"],
                    num,
                    self._time,
                    {entry["solver"]: val},
                    came_from,
                )
                occ.window_start = before_t
                occ.window = win
                occ.value = Quantity(target, DIMENSIONLESS)
                occ.validated = None
                occ.reason = "general solver threshold crossing"
                self._occurrences[entry["watch"]].append(occ)
                noticed.append(occ)
        return noticed

    def stop_when(self, watch):
        if watch not in self._watches and watch not in self._action_watches and not any(e["watch"] is watch for e in self._general_watches):
            raise ValueError(f"{watch} is not one of this scene's watches")
        self._stop = watch
        logger.info("stop_when: %s", watch)

    def clear_stop(self):
        self._stop = None

    def run(self, limit=None):
        """Steps until the stop is reached and returns True; or, at `limit` (a
        time) or after RUN_STEP_LIMIT steps, stops and returns False (A0.33). A stopping
        time not after now is never reached: run() takes no step and returns False."""
        if limit is not None:
            require(limit, SECOND, "a time limit")
        stop = self._stop
        backward = self._runs_backward()  # A0.17 bent: the clock counts down, and a stop lies below now
        if stop is not None and not isinstance(stop, (Watch, action_watches.ActionWatch)) and (
            stop.upper >= self._time.lower if backward else stop.lower <= self._time.upper
        ):
            logger.warning("run: the stop %s is not after now, %s: no step reaches it (A0.33)",
                           stop, self._time)  # fmt: skip
            return False  # A0.33: a stop at or before now is never reached, so no step is taken
        if isinstance(stop, Watch) and self._stop_unreachable(stop):
            logger.warning("run: the stop %s cannot be reached: the closed form has no moment after %s "
                           "(A0.33, A0.11)", stop, self._time)
            return False  # A0.33: a stop no moment of the closed form reaches is not waited for
        deadline = None if self.figure_seconds is None else time.process_time() + self.figure_seconds
        for _ in range(RUN_STEP_LIMIT):
            if deadline is not None and time.process_time() > deadline:
                logger.warning("run: drawn up to %s, the figure's %g s spent", self._time, self.figure_seconds)
                return False
            self.step()
            if self._stopped:
                return True
            if limit is not None and (
                self._time.lower <= limit.upper if backward else self._time.upper >= limit.lower
            ):
                logger.info("run: reached the limit %s before the stop %s", limit, self._stop)
                return False
        logger.warning("run: %d steps without reaching the stop %s", RUN_STEP_LIMIT, self._stop)
        return False

    def _stop_unreachable(self, watch):
        """Whether no step can reach a meeting watch as the stop: two bodies with no mass, each with a closed
        form, no change scheduled or pending, no contact or joint, and no moment of their closed form after
        now (A0.33). Then nothing can change their motion, so the run is not waited for. Any other scene is
        waited for, to the step limit."""
        if watch.kind != "meeting" or self._relativity.on or len(self._objects) != 2:
            return False
        if any(o.mass is not None or not self._calculated(o) for o in self._objects.values()):
            return False
        if not all(c in self._applied for c in self.field_schedule()) or self.scheduled_changes():
            return False
        if self._contacts.pairs or self._constraints.joints:
            return False
        try:
            roots = self._roots_from_phases(watch)
        except IndeterminateError:
            return False
        return all(root.upper <= self._time.lower for root in roots)

    def reset(self):
        """A0.24: back to t = 0, every body at its start, every record cleared."""
        self._epoch, self._steps_in_epoch, self._steps = 0.0 * SECOND, 0, 0
        self._time = 0.0 * SECOND
        for change in reversed(self.field_schedule()):  # A5.15: each field as it began
            if change in self._applied:
                self._on[change.name] = change.before
        for object_id, names in self._rested.items():  # A0.50: a body that came to rest is in its fields again
            if object_id in self._objects:
                for name in names:
                    self._members[name].add(object_id)
        self._rested = {}
        self._applied.clear()
        self._ended.clear()
        self._laws_since, self._laws_start, self._law_breaks = None, None, {}
        self._log = []
        self._branches = {}  # A4.4: the branch each body carries on past a covered contact
        self._step_starts = {}  # A4.4: each body's state at the step's start, to re-step a pair
        self._joined = set()  # A4.9: the pairs a "stick" joined, each moving as one body
        self._held_pulls = {}  # A4.4: each body's acceleration held over a contact step, a range
        self._contacts.reset()
        self._constraints.reset()
        self._oscillation.reset()
        self._lagrangian.reset()  # A10.17: each system at its start
        self._charges.reset()
        self._world = None
        self._reset_systems()  # A12.67: each statistical system back to its start
        if self._em is not None:  # A0.24: each grid as its calls made it
            self._em.rebuild()
        self._reset_gases()  # A12.23: each gas rebuilt from its seed
        self._reset_rockets()  # A4.15: each rocket full, its first stage lit
        for obj in self._objects.values():
            x, v, a = obj.start
            if obj.given_a is not None:  # A0.26: the start's given acceleration, edits undone
                obj.given_a = a
            if self._relativity.on:  # A13.20: each body at its start, its clock at zero
                self._relativity.adopt(obj, self)
            elif self.on_rate_law(obj):  # A0.47: back at its start, its velocity k x
                obj.particle.x = x
            elif obj.mass is None:
                obj.particle.x, obj.particle.v, obj.particle.a = x, v, a
            elif obj.shape is None:  # A2.12: a fresh particle, and the forces it started with
                obj.particle = MassiveParticle(
                    x=x, v=v, mass=obj.mass, signs=self.rule("A2.2")
                )  # A2.2, as the universe has it
                obj.forces = dict(obj.start_forces)
            else:  # A6.9: a fresh rigid body at its start angle and spin, its start torques
                obj.particle = RigidBody(x, v, obj.mass, obj.shape, *obj.start_spin)
                obj.forces, obj.torques = dict(obj.start_forces), dict(obj.start_torques)
                obj.spins = [self._spin(obj, *obj.start_spin, "start")]
            obj.phases = [self._phase(obj, x, v, "start")]
            self._traces[obj.id] = Trace(self._axes)
        self._world = None  # A0.24: the World is made from the fresh particles, every body at its start, before a
        for obj in self._objects.values():  # record reads an acceleration from it (one made inside the loop
            self._record(obj)  # above held the later bodies' particles of the run before, at their places at its end)
        self._apply_due_changes()
        for watch in self._watches:
            self._occurrences[watch], self._calculator_moments[watch] = [], []
            self._trackers[watch] = _Tracker(self._difference(watch), self._time)
        self._stopped = False
        logger.info("reset")

    def step(self):
        """One step, in the arithmetic of the scene's universe: every range's ends rounded outward, as in
        ours, or left as the arithmetic puts them where A0.8 is bent (`_step_once`). Applies scheduled
        mid-run bends and opens the scene's creative-mode `lifting()` ledger when active."""
        self._apply_scheduled_bends()
        with outward_rounding(self.rule("A0.8")):  # A0.8: ours rounds every end outward
            if self._assumption_ledger is not None:
                with lifting(self._assumption_ledger):
                    return self._step_once()
            return self._step_once()

    def _step_once(self):
        """Every body takes one step of the same size at once, on the one clock
        (A0.22), each on its own particle, reading no other body (A0.23); nothing
        stops a body at a place or at another body (A0.31). Returns the events
        noticed in this step.
        A law the environment leaves undefined refuses the step (A5.17)."""
        before = self._time
        if self._axes > 3:  # A1.14 bent: four axes hold bodies, their pushes and gravitation
            held = [o.name for o in self._objects.values() if o.mass is None or o.shape is not None]
            held += [o.name for o in self._objects.values() if o.mass is not None and (
                self._oscillation.holds(o.id) or self._charges.holds(o.id))]  # fmt: skip
            held += [name for name in self._fields if name != "gravitation"]
            if held:
                raise ValueError(f"a scene of {self._axes} axes steps bodies with a mass under "
                                 f"pushes and gravitation alone, not {', '.join(held)} (A1.14)")  # fmt: skip
        bends.negative_mass_reach(self)  # A2.2: where a negative mass is taken, and where refused
        if self._at_start() and not self._lookahead:  # A5.16: the laws are checked from here
            self._laws_start, self._law_breaks = self._system_totals(), {}
        held = [self._objects[i] for i in self._action_bodies]  # A10.9: their closed forms bounded too
        planet_bodies = [o for o in self._world_bodies() + held if self._acts_on("planet", o)]
        ground_turns = self.planet_turning is not None and not self._fields["planet"].centred
        if planet_bodies and ground_turns:  # A5.30, A5.45: a centred planet's scene is
            # inertial about its centre and its bodies need no term; the ground's refuses
            raise ValueError(
                f"{planet_bodies[0].id} feels a turning planet's pull, and the World's step holds "
                "no Coriolis or centrifugal term: on a turning planet, use a system in its "
                "ground's coordinates (A5.30, A10.12), or stop the planet turning"
            )
        was = {o.id: (o.particle.x, o.particle.v) for o in planet_bodies}
        self._take_branches()  # A4.4: past a covered contact, its proven branch goes on
        self._step_starts = {}
        self._held_pulls = {}  # A4.4: a contact step's held accelerations, this step's alone
        if self._constraints.engaged(self):  # A8.2: the velocities the step begins from
            holding.capture(self, self._at_start())
        try:
            medium = self.rule("A2.3")  # A2.3: F = m a, or Aristotle's v = F / R
            aristotle = medium.value != 0.0
            world = (
                not aristotle
                and not self._relativity.on
                and (
                    self._integrator != "explicit euler"
                    or self._universe.is_bent("A2.21")  # A2.21: the particle's own step is F / m
                    or not all(self._calculated(o) for o in self._world_bodies())
                )
            )
            growing = self._fields.get("gravitation")
            if growing is not None:  # A5.2: G at the step's middle, as the universe has it
                middle = self._time + self._step_size * 0.5
                growing.at(middle, self._step_size)
            if world and self._world_bodies():
                try:
                    self.world().step(self._step_size)  # A5.7: the World steps the bodies with a mass
                except ValueError as refusal:  # A5.47: an end place may lie inside a radius;
                    if getattr(refusal, "assumption_ids", None) != ("A5.47",):  # where the scene
                        raise  # collides the pair, the step is a contact, retaken (A4.4, A4.9)
                    self._contact_step(refusal)
                    self._restart_world()  # A5.6: the World's estimate begins at the new state
            if self._relativity.on and self._relativity.gravity_at_c:  # A13.30: news at c
                self._pull_at_light_speed()
            self._oscillation.step(self)  # A9.17: the springs step the bodies they hold
            self._charges.step(self)  # A11.12: Boris steps the charges
            for obj in self._objects.values():  # A0.22, A0.23, A0.31: one clock, each body on its own particle, no stop
                coupled = self._coupling_refused(obj, world, aristotle)  # A1.5 bent: acts, or refused
                if self._oscillation.holds(obj.id) or self._charges.holds(obj.id):
                    continue
                for tau in obj.torques.values():  # A6.10: a rigid body's torques, for this step
                    obj.particle.apply_torque(tau)
                held = self._constraints.torque_on(obj.id)
                if held is not None:  # A8.10: the constraints' torque acts through the step
                    obj.particle.apply_torque(held)
                clock_start = self._gravity_clock_start(obj)  # A15a.5: the clock and the pull, this step
                if obj.id in self._action_bodies and not aristotle:  # A10.9: its action's step
                    self._action_step(obj)
                    self._gravity_clock_end(obj, clock_start)
                    continue
                if obj.mass is not None:
                    if aristotle:  # A2.3 bent: the speed follows the force, v = F / R
                        self._aristotle_step(obj, medium)
                        continue
                    if world:
                        if obj.shape is not None:  # A6.11: it turns by the scene's integrator
                            obj.particle.turn(self._step_size, self._free_integrator())
                        continue
                    if self._universe.is_bent("A2.21"):  # inertia bent: the weight goes through M
                        for force in self._forces_on(obj):  # A2.11: applied for this step alone
                            obj.particle.apply_force(force)
                    else:
                        for force in self._forces_on(obj, weight=False):  # A2.11: this step alone
                            obj.particle.apply_force(force)
                        g = self._g_on(obj)
                        if g is not None:
                            obj.particle.apply_field(g)  # A2.7: m g / m = g, m not read
                    if obj.radius is not None:  # A4.4: kept to re-step a contact (item 108)
                        self._step_starts[obj.id] = (obj.particle.x, obj.particle.v)
                if self._runs_backward():  # A0.17 bent: the Euler step of a line's body runs backward
                    if not isinstance(obj.particle, Particle1D):
                        raise ValueError(f"{obj.name} moves by a step that runs forward only: time runs "
                                         "backward for the bodies of one axis and no mass (A0.17 bent)")
                    obj.particle.step(self._step_size, backward=True)
                elif self.rule("A0.2").value != 0.0:  # A0.2 bent: a lattice of cells
                    if not isinstance(obj.particle, Particle1D):
                        raise ValueError(f"{obj.name} moves by a step that knows no cells: a lattice holds "
                                         "the bodies of one axis and no mass (A0.2 bent)")
                    obj.particle.step(self._step_size, cell=self.rule("A0.2"))
                elif coupled:  # A1.5 bent: the axes talk, with a mass or without
                    obj.particle.step(self._step_size, coupling=self.rule("A1.5"))
                else:
                    obj.particle.step(self._step_size)
                self._gravity_clock_end(obj, clock_start)  # A15a.5
            self._steps += 1
            self._steps_in_epoch += 1
            self._time = self._epoch + self._steps_in_epoch * self._step_size
            stepped = self._world if world else None
            if stepped is not None and stepped.estimate_left == stepped.steps:
                self._estimate_left_at = (stepped, self._time)  # A5.6: the moment it rose
            if growing is not None:  # A5.2: G as it is at the step's end, for the readings
                growing.at(self._time)
            if self._em is not None:  # A11.49: the grids catch up with the scene's clock
                self._em.advance(self._time.value)
            acted = []
            if not self._lookahead:
                starts = {name: r.phase for name, r in self._lagrangian.records.items()}
                self._lagrangian.step(self)  # A10.17: each system on the scene's clock
                if self._field_worlds:  # A10.32: each world of fields to the scene's time
                    from simulation.solvers import field_world
                    for fw in self._field_worlds.values():
                        field_world.advance(fw, self._time.value)
                if self._equation_worlds:  # A10.41: each world of equations to the scene's time
                    from simulation.solvers import equation_world
                    for ew in self._equation_worlds.values():
                        equation_world.advance(ew, self._time.value)
                if self._general_solvers:
                    for gs in self._general_solvers.values():
                        gs.advance(self._time.value)
                acted = self._action_watch_step(starts) if self._action_watches else []
                if self._general_watches:
                    acted = acted + self._general_watch_step(before)
            if not aristotle:  # A2.3: Aristotle's step bounds its own weight's change
                self._bound_planet_model(planet_bodies, was, world)
            noticed = self._watch_step(before)
            self._validate()
            self._collide()
            self._resolve_contacts(was)  # A7.15: shapes that touch, after the step's check
            self._apply_due_changes()
            self._burn_rockets()  # A4.13: each rocket lighter by its parcel, the next planned
            if not self._lookahead:
                self._advance_systems()  # A12.66: each statistical system to the new time
                self._advance_gases()  # A12.26: each gas to the new time
            if not self._lookahead:
                self._check_pairs()  # A2.18: every interaction a pair
                self._check_frame()  # A2.20: the first law's verdict in the frame
                self._check_laws()
                shared = {}  # the whole system's accelerations, read once for every body's sample
                for obj in self._objects.values():
                    self._record(obj, shared)
                for occurrence in noticed:
                    self._finish(occurrence)
                for occurrence in noticed:
                    self._come_to_rest(occurrence)  # A0.50: after its window is proven
            self._stopped = self._stop_reached(before, noticed + acted)
            return noticed
        except generalized.SystemError as reason:  # A10.3, A10.8, A10.9: a system refuses
            raise ValidationError(str(reason)) from reason
        except oscillation.OscillationError as reason:  # A9.17, A9.25: the springs refuse
            raise ValidationError(str(reason)) from reason
        except charging.ChargeError as reason:  # A11.15: the charges refuse
            raise ValidationError(str(reason)) from reason
        except IndeterminateError as reason:  # A5.17: the law is undefined here
            raise ValidationError(
                f"at t = {self._time} the environment's law is undefined: {reason}. A force from "
                f"a potential in {self.metric.name} space has no slope where the metric has a "
                "kink; the step is refused"
            ) from reason

    def _coupling_refused(self, obj, world, aristotle):
        """Whether the coupling of A1.5 bent acts on this body's step: True where it does, False where A1.5 holds.

        The coupling a_x = -k v_y is an acceleration of the space, the same for every body. It acts on the forward
        Euler step of a body of two axes, with a mass or without. A body that another step moves (the World's
        integrator, a spring's or a charge's step, Aristotle's law, a relativistic step) would not feel it, so the
        bend is refused there on its line. Its action's step adds it (`_action_step`)."""
        k = self.rule("A1.5")
        if k.value == 0.0:
            return False
        if self._axes != 2:  # A1.5 bent: the coupling joins the first axis to the second
            raise ValueError(f"the axes talk in a plane of two axes, not {self._axes}: {obj.name} (A1.5 bent)")
        other = (
            "a spring's step" if self._oscillation.holds(obj.id)
            else "a charge's step" if self._charges.holds(obj.id)
            else "Aristotle's law" if aristotle and obj.mass is not None
            else "the World's integrator" if world and obj.mass is not None
            else None
        )
        if other is None and obj.id in self._action_bodies:  # A1.5 bent: its action's step adds a_x = -k v_y
            return True
        if other is None and "coupling" not in inspect.signature(obj.particle.step).parameters:
            other = f"the step of a {type(obj.particle).__name__}"
        if other is not None:  # A1.5 bent: refused where the step would not feel it
            raise ValueError(f"{obj.name} moves by {other}, which knows no coupling of the axes: the coupling "
                             "acts on the forward Euler step of each body and on its action's step "
                             "(A1.5 bent)")
        return True

    def _aristotle_step(self, obj, medium):
        """A2.3 bent: one step of x' = F(x) / R, Aristotle's law, by forward Euler.

            x1 = x0 + F(x0) dt / R,  v = F(x1) / R at the step's end

        Its error is the integral over the step of (F(x(s)) - F(x0)) / R. A body's own pushes
        are constant through a step; its weight varies by at most m dg over the places it
        crosses, dg the planet's variation there (A5.28), so x is widened by |m| dg dt / R."""
        if obj.shape is not None:  # A2.3: Aristotle's law moves points, it turns nothing
            raise ValueError(f"{obj.name} is a rigid body; this universe bends A2.3 (A2.3)")
        dt, x0 = self._step_size, obj.particle.x
        x1 = x0 + dynamics.aristotle_velocity(self._net_force(obj), medium) * dt  # A2.3
        if self._acts_on("planet", obj):  # A5.28: the weight's change across the step
            span = [between(p, q) for p, q in zip(_parts(x0), _parts(x1))]
            region = _whole(span, self._axes).widened_by((x1 - x0).axis_sizes())
            within = self._fields["planet"].variation(region, x0, self.metric)
            x1 = x1.widened_by(within * (abs(obj.mass) * dt / medium))
        obj.particle.x = x1
        obj.particle.v = dynamics.aristotle_velocity(self._net_force(obj), medium)  # A2.3

    def _aristotle_acceleration(self, obj, medium):
        """A2.3 bent: dv/dt of v = F / R over the step ahead. A body's pushes are constant, so
        only its weight changes: zero, widened by |m| dg / (R dt), dg the planet's variation
        over the places the step ahead crosses (A5.28)."""
        dt, x0 = self._step_size, obj.particle.x
        zero = Vector.zero(self._axes, METRE_PER_SECOND_SQUARED)
        if not self._acts_on("planet", obj):
            return zero
        x1 = x0 + obj.particle.v * dt
        span = [between(p, q) for p, q in zip(_parts(x0), _parts(x1))]
        region = _whole(span, self._axes).widened_by((x1 - x0).axis_sizes())
        within = self._fields["planet"].variation(region, x0, self.metric)
        return zero.widened_by(within * (abs(obj.mass) / (medium * dt)))

    def _bound_planet_model(self, bodies, was, world):
        """A5.28: for each body in the planet's pull, the step's places are covered
        by a region: the span of its places at the step's two ends, ranges and all,
        widened on each axis by |a_i| dt^2, more than the dt^2 / 8 a path with that
        acceleration strays from the chord between them. The pull's variation over
        the region, against the pull where the calculator's stretch began, grows the
        stretch's model error: dv by the variation times dt, dx by the dv before it
        times dt and half the variation times dt^2. A body stepped by forward Euler
        with its weight taken where the step began also has its own ranges widened
        by the pull's variation within the step, 1/2 dg dt^2 on x and dg dt on v,
        what a constant force over the step leaves out; the World's estimate covers
        its own."""
        planet, dt = self._fields.get("planet"), self._step_size
        for obj in bodies:
            x0, v0 = was[obj.id]
            x1 = obj.particle.x
            a = self._acceleration(obj)
            margin = a.axis_sizes() * (dt * dt)
            span = [between(p, q) for p, q in zip(_parts(x0), _parts(x1))]  # axis by axis (A1.17)
            region = _whole(span, self._axes).widened_by(margin)
            if not world and obj.id not in self._action_bodies:  # the step took the pull at x0: what
                # it left out, on the body's ranges; Stormer-Verlet reads the pull at both ends (A10.9)
                within = planet.variation(region, x0, self.metric)
                obj.particle.x = x1.widened_by(within * (0.5 * dt * dt))
                obj.particle.v = obj.particle.v.widened_by(within * dt)
            if not self._calculated(obj):
                continue
            phase = obj.phases[-1]
            if phase.planet is None:  # A8.19: held at rest, its closed form needs no pull
                continue
            spread = planet.variation(region, phase.pulled_at, self.metric) * phase.scale
            dx, dv = phase.model or (Vector.zero(self._axes, METRE),
                                     Vector.zero(self._axes, METRE_PER_SECOND))  # fmt: skip
            phase.model = (
                dx + dv * dt + spread * (0.5 * dt * dt),
                dv + spread * dt,
            )

    def _stop_reached(self, before, noticed):
        if self._stop is None:
            return False
        if isinstance(self._stop, (Watch, action_watches.ActionWatch)):
            return any(o.watch is self._stop for o in noticed)
        if self._runs_backward():  # A0.17 bent: time falls to the stop
            return self._time.lower <= self._stop.upper < before.lower
        return self._time.upper >= self._stop.lower > before.upper

    def _validate(self):
        """A0.29: every body's ranges overlap the calculator's, on every axis (A1.16),
        or the step fails; a body on springs alone on a line, the oscillator's (A9.25)."""
        self._oscillation.check(self)
        if self._relativity.on and (late := self._relativity.validate(self)):  # A13.10
            raise ValidationError(f"at t = {self._time}: {late}")
        for obj in self._objects.values():
            if not self._calculated(obj):  # A5.9: no closed form to check against
                continue
            particle, (x, v) = obj.particle, obj.phases[-1].state(self._time)
            if not (agrees(particle.x, x) and agrees(particle.v, v)):  # A0.29, A0.9: ranges overlap
                raise ValidationError(
                    f"{obj.name} at t = {self._time}: "
                    f"simulated x = {particle.x!r}, v = {particle.v!r}; "
                    f"calculator x = {x!r}, v = {v!r}: the declared error ranges do not overlap"
                )
            if obj.shape is not None:  # A6.11: its turning, against the turning calculator
                theta, omega = obj.spins[-1].state(self._time)
                if not (
                    quantities_agree(particle.orientation, theta)
                    and quantities_agree(particle.omega, omega)
                ):
                    raise ValidationError(
                        f"{obj.name} at t = {self._time}: simulated angle "
                        f"{particle.orientation}, spin {particle.omega}; calculator {theta}, "
                        f"{omega}: the declared error ranges do not overlap"
                    )

    def _watch_step(self, before):
        """A0.27: the events crossed in the step just taken, noticed at its end;
        and the calculator's moments in the same interval."""
        noticed = []
        for watch in self._watches:
            tracker = self._trackers[watch]
            if tracker.roots is None or self._relativity.on:  # A13.7: found step by step
                tracker.roots = self._calculator_roots(watch, before)
            for root in tracker.roots:
                if (self._time.value <= root.value < before.value) if self._runs_backward() \
                        else (before.value < root.value <= self._time.value):
                    states = self._calculator_states(watch, root)
                    vertex = root
                    try:
                        root = self._root_widened(watch, root, states)  # A5.28
                    except IndeterminateError as reason:  # A0.11: no moment where it cannot tell
                        logger.warning("the calculator's moment for %s: %s", watch, reason)
                        continue
                    self._calculator_moments[watch].append((root, states))
                    if _extremum_reading(watch) == "position":  # B6: the vertex, in this step
                        noticed.append(self._extremum_event(watch, vertex, root))
            difference = self._difference(watch)
            came_from = _sign(tracker.previous.value)
            located = _extremum_reading(watch) == "position"  # noticed at its vertex above
            crossed = came_from and _sign(difference.value) != came_from  # or reached zero
            if crossed and not located and _turns_toward(watch, came_from):
                states = {
                    i: (self._objects[i].particle.x, self._objects[i].particle.v)
                    for i in watch.object_ids
                }
                number = len(self._occurrences[watch]) + 1
                occurrence = Occurrence(watch, number, self._time, states, came_from)
                occurrence.window_start = tracker.last_sure.get(came_from, tracker.began)
                self._occurrences[watch].append(occurrence)
                noticed.append(occurrence)
            tracker.observe(difference, self._time)
        return noticed

    def _extremum_event(self, watch, vertex, window):
        """A position's extremum, noticed at the step's end (B6, A0.15). Its window is the
        vertex's range, widened for the model error (A5.28). Its states over the window: x is
        the hull of its two ends and the vertex's state, widened by the chord's bulge
        |a| w**2 / 8 (w the window's width), as for a crossing; v is linear, so the hull of its
        ends. Its value is x's range on the watched axis. The calculator's moment is the
        vertex itself; _finish validates the event as it does a crossing (A0.30)."""
        object_id = watch.object_ids[0]
        phase = self._objects[object_id].phases[-1]
        axis = watch.axis or 0
        ends = [phase.state(Quantity(end, SECOND)) for end in (window.lower, window.upper)]
        at_vertex = phase.state(vertex)
        chord = Quantity(window.upper, SECOND) - Quantity(window.lower, SECOND)  # the window's width
        x_parts, v_parts = [], []
        for k in range(self._axes):
            bulge = abs(_parts(phase.a)[k]) * chord * chord / 8.0
            x_ends = [_parts(x)[k] for x, _ in ends] + [_parts(at_vertex[0])[k]]
            x_parts.append(_hull(x_ends).widened_by(bulge))
            v_parts.append(_hull([_parts(v)[k] for _, v in ends]))
        states = {i: (self._objects[i].particle.x, self._objects[i].particle.v) for i in watch.object_ids}  # fmt: skip
        number = len(self._occurrences[watch]) + 1
        occurrence = Occurrence(watch, number, self._time, states, EXTREMUM_KINDS[watch.kind][1])
        occurrence.window = window
        occurrence.value = x_parts[axis]
        occurrence.state_windows = {object_id: (_whole(x_parts, self._axes), _whole(v_parts, self._axes))}  # fmt: skip
        occurrence.calculator, occurrence.calculator_states = vertex, {object_id: at_vertex}
        self._occurrences[watch].append(occurrence)
        logger.info("%s: %s #%d at the vertex %s, window %s, value %s", watch, watch.kind, number,
                    vertex, window, occurrence.value)  # fmt: skip
        return occurrence

    # --- proving and validating an event (A0.28, A0.30) ---------------------------------------

    def _finish(self, occurrence):
        """A0.28: prove the event's window, from the last boundary surely on the
        side it came from to the first surely on the other, running a copy ahead
        if that lies in the future; then A0.30: validate it against the
        calculator."""
        if occurrence.window is None:  # a crossing: the lookahead proves its window (A0.28)
            end_time, future, calculator = self._run_ahead(occurrence)
            if end_time is not None:
                occurrence.window = between(occurrence.window_start, end_time)
                occurrence.state_windows = self._state_windows(occurrence, future)
            if calculator is not None:
                occurrence.calculator, occurrence.calculator_states = calculator
        if _extremum_reading(occurrence.watch) == "velocity" and occurrence.window is not None:
            # B6: a velocity's value is its hull over the window; no calculator moment exists (A0.15)
            (object_id,) = occurrence.watch.object_ids
            occurrence.value = _parts(occurrence.state_windows[object_id][1])[occurrence.watch.axis or 0]  # fmt: skip
            occurrence.validated = None
            occurrence.reason = "a velocity's extremum has no calculator moment: a changes sign between steps (A0.15)"  # fmt: skip
        else:
            occurrence.validated, occurrence.reason = self._verdict(occurrence)
        if not all(self._calculated(self._objects[i]) for i in occurrence.watch.object_ids):
            occurrence.validated = None  # A5.9
            occurrence.reason = "no closed form: bodies pulling one another have none"
            if any(self._oscillation.holds(i) for i in occurrence.watch.object_ids):  # A9.25
                occurrence.reason = (
                    "no closed-form moment for a body on springs; a body alone on its line is "
                    "held to the oscillator's closed form at every step (A9.25)"
                )
            if any(i in self._oscillation.airs for i in occurrence.watch.object_ids):  # A9.28
                occurrence.reason = (
                    "no closed-form moment is checked here for a body under air drag; its fall "
                    "from rest is set beside v_t tanh(s) in air_drag_reading (A9.28)"
                )
        logger.info(
            "%s #%d noticed at t = %s; window %s; calculator %s; validated %s%s",
            occurrence.watch, occurrence.number, occurrence.noticed, occurrence.window,
            occurrence.calculator, occurrence.validated,
            f" ({occurrence.reason})" if occurrence.reason else "",
        )  # fmt: skip

    def _run_ahead(self, occurrence):
        """A copy of the scene, stepped on until the watched difference is surely
        on the other side from the one the event came from, and the calculator
        has its moment for the event. Returns (that boundary's time or None, the
        watched bodies' states on the way, the calculator's moment or None). The
        scene itself does not move (A0.28). The k-th event noticed is paired with
        the calculator's k-th moment (A0.38)."""
        watch, toward, number = occurrence.watch, -occurrence.came_from, occurrence.number
        ahead = self._lookahead_copy()
        twin = ahead._watches[self._watches.index(watch)]
        moments = ahead._calculator_moments[twin]
        future = {i: [] for i in watch.object_ids}
        end_time = self._time if _side(self._difference(watch)) == toward else None
        calculated = all(self._calculated(self._objects[i]) for i in watch.object_ids)
        if _extremum_reading(watch) == "velocity":  # B6: no calculator moment, as A5.9 has none
            calculated = False
        for _ in range(LOOKAHEAD_STEP_LIMIT):
            if end_time is not None and (len(moments) >= number or not calculated):
                break  # A5.9: a body with no closed form gives the calculator no moment
            ahead.step()
            if end_time is None:
                for i in watch.object_ids:
                    p = ahead._objects[i].particle
                    future[i].append((p.x, p.v, p.a))
                if _side(ahead._difference(twin)) == toward:
                    end_time = ahead._time
        calculator = moments[number - 1] if len(moments) >= number else None
        return end_time, future, calculator

    def _lookahead_copy(self):
        """A copy of the scene to run ahead in, without its records or its stop."""
        records = {id(self._traces): {}, id(self._contacts.log): []}  # the memo maps them empty
        records[id(self._lagrangian)] = generalized.Systems()  # A10.17: systems are not run ahead
        ahead = copy.deepcopy(self, records)
        ahead._lookahead, ahead._stop = True, None
        return self._own_world(ahead)

    def _state_windows(self, occurrence, future):
        """Each watched body's (x, v) ranges over the window, axis by axis (A1.17):
        over its states recorded since the window began, then those `future`
        holds. v is linear within a step, so its range is the hull of its
        boundary ranges; x may bulge between boundaries by up to |a|*dt**2/8,
        so its hull is widened by that."""
        windows = {}
        for object_id in occurrence.watch.object_ids:
            states = self._states_since(object_id, occurrence.window_start) + future[object_id]
            x_parts, v_parts = [], []
            for axis in range(self._axes):
                steepest = _hull([abs(_parts(a)[axis]) for _, _, a in states]).upper
                bulge = (
                    steepest * METRE_PER_SECOND_SQUARED * self._step_size * self._step_size / 8.0
                )
                x_parts.append(_hull([_parts(x)[axis] for x, _, _ in states]).widened_by(bulge))
                v_parts.append(_hull([_parts(v)[axis] for _, v, _ in states]))
            windows[object_id] = (_whole(x_parts, self._axes), _whole(v_parts, self._axes))
        return windows

    def _states_since(self, object_id, start_time):
        """A body's recorded (x, v, a), from its last sample at or before
        start_time (its first, if none is) to now. Samples are in time order."""
        trace = self._traces[object_id]
        first = max(bisect.bisect_right(trace.time, start_time.value) - 1, 0)

        def recorded(role, dimension, i):
            parts = [
                Quantity(trace.column(role, axis)[i], dimension, trace.radii(role, axis)[i])
                for axis in range(self._axes)
            ]
            return _whole(parts, self._axes)

        return [
            (
                recorded("x", METRE, i),
                recorded("v", METRE_PER_SECOND, i),
                recorded("a", METRE_PER_SECOND_SQUARED, i),
            )
            for i in range(first, len(trace.time))
        ]

    @staticmethod
    def _verdict(occurrence):
        """A0.30: validated when the window holds the calculator's moment and every
        body's ranges hold the calculator's states; undetermined without both."""
        if occurrence.window is None:
            return None, "the window did not close within the lookahead"
        if occurrence.calculator is None:
            return False, "the calculator has no such moment"
        if not agrees(occurrence.window, occurrence.calculator):
            return False, "the calculator's moment lies outside the proven window"
        for object_id, (x, v) in occurrence.calculator_states.items():
            x_window, v_window = occurrence.state_windows[object_id]
            if not agrees(x_window, x):
                return False, f"{object_id}'s position lies outside its range"
            if not agrees(v_window, v):
                return False, f"{object_id}'s velocity lies outside its range"
        return True, ""

    # --- reading the scene ------------------------------------------------------------------

    def reading(self, object_id, shared=None):
        """The body now: the simulation's state and the calculator's. `shared`: one dict for the
        readings of every body at one state, which keeps the system's accelerations once read."""
        obj = self._objects[object_id]
        particle = obj.particle
        calculated = obj.phases[-1].state(self._time) if self._calculated(obj) else (None, None)
        if self._oscillation.holds(object_id):  # A9.25: a body on springs, the oscillator's
            calculated = self.oscillator_state(object_id) or (None, None)
        return Reading(
            particle.x,
            particle.v,
            self._acceleration(obj, shared),
            *calculated,  # A5.9: none under gravitation
            mass=obj.mass,
            gm=obj.gm,
        )

    def trace(self, object_id):
        found = getattr(object_id, "field_trace", None)  # a body of a world of fields (A10.32)
        return found if found is not None else self._traces[object_id]

    def recorded(self, object_id, index):
        """The moment of a body's index-th sample, and the calculator phase then."""
        trace = self._traces[object_id]
        return Quantity(trace.time[index], SECOND, trace.time_radius[index]), trace.phase[index]

    def calculator_state(self, object_id, time, phase=None):
        """The calculator's (x, v) for a body at `time`: on the given phase, or on
        the last phase begun at or before `time` (A0.32). A body pulled by
        gravitation has none (A5.9). A body held by the oscillator has its closed form, on
        the stretch that holds `time` (A9.25)."""
        if self._oscillation.holds(object_id):  # A9.25: the oscillator's closed form
            return self._oscillator_form(object_id, time, phase)
        if not self._calculated(self._objects[object_id]):
            raise ValueError("a body pulled by gravitation has no closed-form motion")
        phases = self._objects[object_id].phases
        if phase is None:
            phase = max((i for i, p in enumerate(phases) if p.t0.value <= time.value), default=0)
        return phases[phase].state(time)

    def _oscillator_form(self, object_id, time, phase=None):
        """The held body's (x, v) at `time` from the stretch of the oscillator's closed form
        that held then (A9.25); `phase`, of a recorded sample, settles a moment of change."""
        phases = self._objects[object_id].phases
        began = None if phase is None else phases[phase].t0
        return self._oscillation.form_at(object_id, time, began).state(time)

    def agrees_with_calculator(self, object_id):
        """Whether the body's ranges overlap the calculator's now (A0.29); None for
        a body with no closed form (A5.9)."""
        reading = self.reading(object_id)
        if reading.calculator_x is None:
            return None
        return agrees(reading.x, reading.calculator_x) and agrees(reading.v, reading.calculator_v)

    def copy(self):
        """An independent copy of the scene, records and all."""
        return self._own_world(copy.deepcopy(self))

    def _own_world(self, twin):
        """A copy's World reads the copy's forces and bodies: its law is made again
        from the copy, the World's run and its shadow carried over (A5.7)."""
        if twin._world is not None:
            twin._world.law = twin._law()
        return twin


# --- the edit counter (performance.md, the readings cache) ----------------------------------
#
# A reading of the scene is an exact function of its state. The state changes only through the
# scene's public calls, so each call that may change it counts itself, before it runs and again
# after it (a reading made inside it, between the two, is never taken for the final state), and
# `Scene.state_key()` names the state: the scene and the number of such calls so far. A reading
# computed at one key is the same at that key (simulation.readings.state_cached).
#
# The calls that only read are listed, by name; every other public call counts itself, so a call
# added later is counted until it is listed as a reader (tests/test_state_key.py checks the list
# against the class).
READERS = frozenset(
    (
    "state_key", "shed_momentum",
    "acceleration_from_change", "acceleration_now", "acting_fields", "agrees_with_calculator",
    "air_drag_flags", "air_drag_reading", "air_drags", "applied", "bath_warming", "bends",
    "betas", "calculator_moments", "calculator_state", "chain_modes", "chains", "charge_forces",
    "charge_of", "charges", "clock", "clock_register", "collisions", "constraint_forces",
    "constraint_log", "constraint_state", "contact_springs", "contact_state", "contacts",
    "copy", "cross", "dashpots", "drags", "drive_work", "drives", "electric_field_at",
    "electric_potential_at", "error_frame", "estimate_trust", "events", "field", "field_at",
    "field_potential", "field_profile", "field_schedule", "fields", "flow_names",
    "flow_readings", "force_pairs", "forces", "frame_handedness", "frame_view",
    "free_acceleration", "friction_of", "friction_table", "galaxy_readings", "gas", "gases",
    "get_object", "gravity_on", "gravity_proper_time", "grid_fields", "ground_place",
    "heat_bath", "held", "induction", "inertial_frame", "interactions", "joint", "joints",
    "lagrangian_component", "lagrangian_systems", "law_bends", "law_breaks", "law_checks",
    "laws", "laws_since", "light_clock", "light_clocks", "magnetic_field_at", "material",
    "materials", "members", "model_errors", "net_force", "objects", "occurrences",
    "optical_table", "order", "oscillator_state", "pair_partner", "pair_restitution",
    "pair_restitutions", "path_horizon", "path_state", "phase_patch", "planet_angle",
    "planet_fixed", "planet_refusal", "planet_variation", "potential_at", "potential_energy",
    "prescribed_paths", "probe_place", "proper_time", "pulled", "pulls", "radius", "reading",
    "recorded", "register_lag", "register_ticks", "register_time", "relativistic_proper_time",
    "rocket", "rockets", "rockets_withheld", "rule", "scheduled_changes", "sources",
    "spring_heat", "spring_meetings", "springs", "start_mass", "strings", "surface", "survival",
    "system", "systems", "torques", "total_momentum", "trace", "turning_left_out", "turning_of",
    "undefined_pulls", "universe_reading", "vector_potential_at", "watches", "wave_bench",
    "wave_function", "wave_plane", "plane_reading", "atom_reading", "wave_reading", "weight", "what_ifs", "world",
    )
)


def _counted(call):
    """`call`, counting itself in the scene's edit counter before and after it runs."""

    @functools.wraps(call)
    def counting(self, *args, **kwargs):
        self._edits += 1
        try:
            return call(self, *args, **kwargs)
        finally:
            self._edits += 1

    return counting


def counted_calls(cls):
    """The names of the public calls of `cls` that count themselves: leaving out the readers and the properties."""
    names = []
    for name in dir(cls):
        if name.startswith("_") or name in READERS:
            continue
        attr = inspect.getattr_static(cls, name)
        if isinstance(attr, (property, staticmethod, classmethod)) or not callable(attr):
            continue
        names.append(name)
    return names


for _name in counted_calls(Scene):
    setattr(Scene, _name, _counted(inspect.getattr_static(Scene, _name)))
