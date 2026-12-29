"""Every edit the sandbox's controls make, each one of the Scene's own public calls.

The text typed is turned into quantities by simulation.inputs, the call is made through the
window's _attempt, and a refusal changes nothing and is reported. These are the calls a preset
makes and code can make directly: bodies and their motion, forces and torques, the environment's
fields and choices, watches, the stop and the step.
"""

from simulation.mechanics import frames as chosen_frames
from simulation.mechanics import path_families
from simulation.mixins import spin_beam
from simulation.epistemic import inputs
from simulation.epistemic import universe as universes
from simulation.datasets.ice_restitution import ice_law

SETTERS = {
    "position": "set_position",
    "velocity": "set_velocity",
    "acceleration": "set_acceleration",
}
READINGS = {"position": "x", "velocity": "v", "acceleration": "a"}  # a Reading's names
PLANETS = ("earth", "moon")  # the planets a scene may stand on (A5.27)



def _degrees(text):
    """An angle typed in degrees, as a number; text that is no number is refused (A14c.1)."""
    if isinstance(text, (int, float)):
        return float(text)
    try:
        return float(str(text).strip())
    except ValueError:
        raise ValueError(f"an angle is a number of degrees, not {text!r}") from None

class SceneCalls:
    """The window's edits of the scene; each returns the call's result, or False if refused.

    A drag in a plane or solid view drawn from a frame (Refresh.framed) is typed on the
    drawing and read back into the scene by simulation.frames.in_scene.
    """

    # --- bodies -----------------------------------------------------------------------

    def _added(self, body):
        """A body made by hand: select it, show it, and inspect it."""
        self.selected = body.id
        self._built_by_hand()
        return body.id

    @staticmethod
    def _place(x):
        """A place given as a text per component, or already a vector (see place_drawn)."""
        return inputs.entered_vector("position", x) if isinstance(x, (list, tuple)) else x

    def place_drawn(self, texts):
        """A place typed on a view as a text per component: the texts themselves, or while the
        view is drawn from a frame, the scene's place for what that frame reads there
        (simulation.frames.in_scene, A2.20, A6.13)."""
        if not self.framed():
            return texts
        place = inputs.entered_vector("position", texts)
        return chosen_frames.in_scene(self.scene, None, "position", place)

    def add_object(self, name=None, x=None):
        """Add a body without a mass, at rest with no acceleration, at the origin or at `x`
        (a text per component)."""
        name = name or f"Body {len(self.scene.objects()) + 1}"

        def add():
            if self.scene.axes == 1:
                at, v, a = (inputs.entered(role, "0") for role in READINGS)
                if x is not None:
                    at = inputs.entered("position", x[0])
            else:
                zero = ["0"] * self.scene.axes
                at, v, a = (inputs.entered_vector(role, zero) for role in READINGS)
                if x is not None:
                    at = self._place(x)
            return self._added(self.scene.add_object(name, x=at, v=v, a=a))

        return self._attempt("Adding a body", add)

    def add_path(self, family="circle", radius="2", rate="1"):
        """A body on a prescribed path of a family the sandbox offers (A1.20, A1.25): the radius in metres and
        the rate in radians per second, typed; Scene.add_path reads the body at the scene's clock."""
        name = f"{family} {len(self.scene.prescribed_paths()) + 1}"

        def add():
            if self.scene.axes == 1:  # A1.25: a path is taken in two axes, by the sandbox's 2D switch
                self.set_axes(2)
            return path_families.add_typed(self.scene, name, family, radius, rate)

        return self._attempt("Adding a path", add)

    def add_body(self, name=None, mass="1", x=None, v=None, gm=None):
        """Add a body with a mass (Tier 2): `mass` typed in kg, `x` and `v` a text per
        component (zero where not given). A line refuses one (A2.17). `gm`, typed in m^3/s^2,
        gives the body by its G M instead, its pull without G's range (A5.43)."""
        name = name or f"Body {len(self.scene.objects()) + 1}"

        def add():
            if self.scene.axes == 1:  # the scene says why it takes none
                position = inputs.entered("position", "0")
                velocity = inputs.entered("velocity", "0")
            else:
                zero = ["0"] * self.scene.axes
                position = self._place(zero if x is None else x)
                velocity = inputs.entered_vector("velocity", v or zero)
            if gm is not None and gm.strip():
                by_gm = inputs.entered("gm", gm)  # A5.43: the body's G M
                return self._added(self.scene.add_body(name, x=position, v=velocity, gm=by_gm))
            mass_typed = inputs.entered("mass", mass)
            return self._added(self.scene.add_body(name, x=position, v=velocity, mass=mass_typed))

        return self._attempt("Adding a body with a mass", add)

    def add_rigid_body(self, name, mass, x, v, kind, size, height=""):
        """Add a rigid body (Tier 6): a disc of radius `size`, a box `size` by `height`, a rod
        or a dumbbell of length `size`, in metres; only in a plane (A6.9)."""
        name = name or f"Body {len(self.scene.objects()) + 1}"

        def add():
            if self.scene.axes != 2:
                raise ValueError("a rigid body turns in a plane: choose a scene of two axes")
            length = inputs.entered("position", size)
            shape = {
                "disc": lambda: inputs.shape("disc", length),
                "box": lambda: inputs.shape("box", length, inputs.entered("position", height)),
                "rod": lambda: inputs.shape("rod", length),
                "dumbbell": lambda: inputs.shape("dumbbell", length),
            }[kind]()
            body = self.scene.add_rigid_body(
                name,
                x=inputs.entered_vector("position", x),
                v=inputs.entered_vector("velocity", v),
                mass=inputs.entered("mass", mass),
                shape=shape,
            )
            return self._added(body)

        return self._attempt("Adding a rigid body", add)

    def add_static_body(self, name, x, kind, size, height="", angle=""):
        """Add a static body (Tier 7), a floor or a wall: a box `size` by `height` or a disc
        of radius `size`, in metres, at `x`, turned by `angle` in radians (blank: none); only
        in a plane (A7.12)."""
        name = name or f"Static body {len(self.scene.objects()) + 1}"

        def add():
            length = inputs.entered("position", size)
            if kind == "disc":
                shape = inputs.shape("disc", length)
            else:
                shape = inputs.shape("box", length, inputs.entered("position", height))
            at = inputs.entered_vector("position", x)
            turned = inputs.entered("angle", angle) if angle.strip() else None
            body = self.scene.add_static_body(name, x=at, shape=shape, orientation=turned)
            return self._added(body)

        return self._attempt("Adding a static body", add)

    def remove_object(self, object_id):
        def remove():
            self.scene.remove_object(object_id)
            if self.selected == object_id:
                self.selected = None

        return self._attempt("Removing a body", remove)

    def remove_selected(self):
        """Delete: remove the selected body."""
        if self.selected is not None:
            return self.remove_object(self.selected)
        return False

    def rename(self, object_id, name):
        return self._attempt("Renaming", lambda: self.scene.set_name(object_id, name))

    def recolour(self, object_id, colour):
        return self._attempt("Recolouring", lambda: self.scene.set_color(object_id, colour))

    def apply_mass(self, object_id, text):
        """Type a body's mass, in kg: chosen before a run; mid-run the scene refuses it
        (A2.16)."""
        return self._attempt(
            "The mass", lambda: self.scene.set_mass(object_id, inputs.entered("mass", text))
        )

    def apply_radius(self, object_id, text):
        """Type a body's radius, in m, or clear it for a point; chosen before a run (A4.8)."""
        radius = None if not text.strip() else text
        return self._attempt(
            "The radius",
            lambda: self.scene.set_radius(
                object_id, None if radius is None else inputs.entered("position", radius)
            ),
        )

    # --- motion -----------------------------------------------------------------------

    def apply_field(self, object_id, role, text):
        """Type `text` into a body's position, velocity or acceleration on a line."""
        setter = getattr(self.scene, SETTERS[role])
        return self._attempt(f"The {role}", lambda: setter(object_id, inputs.entered(role, text)))

    def apply_component(self, object_id, role, axis, text):
        """Type one component, on `axis`, of a body's position, velocity or acceleration; its
        other components stay exactly as they are."""
        setter = getattr(self.scene, SETTERS[role])

        def edit():
            now = getattr(self.scene.reading(object_id), READINGS[role])
            setter(object_id, inputs.entered_component(role, now, axis, text))

        return self._attempt(f"The {role}", edit)

    def apply_vector(self, object_id, role, texts):
        """Type every component of a body's position, velocity or acceleration."""
        setter = getattr(self.scene, SETTERS[role])
        return self._attempt(
            f"The {role}", lambda: setter(object_id, inputs.entered_vector(role, texts))
        )

    def apply_by_angles(self, object_id, role, length, angles):
        """Type a body's velocity (or another vector) as its length and its direction in
        degrees: one angle in two axes, an elevation and an azimuth in three."""
        setter = getattr(self.scene, SETTERS[role])
        return self._attempt(
            f"The {role}",
            lambda: setter(object_id, inputs.entered_by_angles(role, length, angles)),
        )

    def set_at_rest(self, object_id):
        """A right click's "Set ... at rest": its velocity typed as zero, in the frame the
        view is drawn from while one is (A2.20), where the scene's velocity is read back
        from v' = 0 (simulation.frames.in_scene)."""
        if self.scene.axes == 1:
            return self.apply_field(object_id, "velocity", "0")
        if not self.framed():
            return self.apply_vector(object_id, "velocity", ["0"] * self.scene.axes)

        def rest():
            zero = inputs.entered_vector("velocity", ["0"] * self.scene.axes)
            at = chosen_frames.in_scene(self.scene, object_id, "velocity", zero)
            return self.scene.set_velocity(object_id, at)

        return self._attempt("Setting it at rest in the frame", rest)

    def _drawn(self, object_id, role, name):
        """The vector of a body as the view draws it: the frame's reading of its place,
        velocity or acceleration, or of a named force, while the view is drawn from one
        (A2.20, A6.13); the scene's own otherwise."""
        if role == "force":
            force = self.scene.forces(object_id)[name]
            return chosen_frames.along(self.scene, force) if self.framed() else force
        if not self.framed():
            return getattr(self.scene.reading(object_id), READINGS[role])
        return chosen_frames.drawn(self.scene)[object_id][READINGS[role]]

    def drag_edit(self, object_id, role, name, changes):
        """A drag in a view: the components it moved, {axis: text}, typed into the body's
        position, velocity, acceleration or named force, every other component kept exactly.
        A force one of an equal and opposite pair is set as the pair (A2.15)."""
        if self.scene.axes == 1:
            return self.apply_field(object_id, role, changes[0])

        def edit():
            if role == "force":
                partner = self._partner(object_id, name, self.scene.forces(object_id)[name])
            now = self._drawn(object_id, role, name)
            for axis, text in changes.items():
                now = inputs.entered_component(role, now, axis, text)
            if self.framed():  # A2.20, A6.13: typed on the drawing, read back into the scene
                now = chosen_frames.in_scene(self.scene, object_id, role, now)
            if role != "force":
                return getattr(self.scene, SETTERS[role])(object_id, now)
            if partner is None:
                return self.scene.set_force(object_id, name, now)
            return self.scene.set_force_pair(object_id, partner, name, now)

        return self._attempt(f"Dragging the {role}", edit)

    # --- optical tables (Tier 11d) ------------------------------------------------------

    def drag_optics(self, table, kind, name, x, y):
        """A drag on an optical table: a ray's source or an element moved to (x, y), in metres
        as drawn, by move_ray or move_element (A11.79 checked)."""

        def move():
            at = inputs.entered_vector("position", [f"{v:.9g}" for v in (x, y)])
            if kind == "ray":
                return self.scene.move_ray(table, name, at)
            if kind.startswith("fermat"):
                return self.scene.move_fermat_point(table, name, kind.split()[1], at)
            return self.scene.move_element(table, name, at)

        return self._attempt(f"Moving {name}", move)

    def probe_bench(self, bench, experiment, x):
        """A click on a wave bench's plot: the experiment's probe moved to `x` metres from the
        axis, by move_probe (A11.85)."""
        at = self.scene.probe_place(bench, experiment, f"{x:.9g}")
        return self._attempt(f"Probing {experiment}",
                             lambda: self.scene.move_probe(bench, experiment, at))  # fmt: skip

    def bench_what_if(self, bench, what, on):
        """Bend a law on a wave bench, or restore it (A11.84)."""
        return self._attempt(
            f"The what-if {what}", lambda: self.scene.set_bench_what_if(bench, what, on)
        )

    def optics_what_if(self, table, what, on):
        """Bend a law on an optical table, or restore it (A11.78)."""
        return self._attempt(
            f"The what-if {what}", lambda: self.scene.set_optics_what_if(table, what, on)
        )

    def _partner(self, object_id, name, force):
        """The other body whose force of the same name is this one's exact opposite, as
        set_force_pair leaves them; None if there is none."""
        opposite = [-part.value for part in force]
        for obj in self.scene.objects():
            if obj.id == object_id or obj.mass is None:
                continue
            other = self.scene.forces(obj.id).get(name)
            if other is not None and [part.value for part in other] == opposite:
                return obj.id
        return None

    def schedule(self, object_id, when, acceleration, until=""):
        """Add to a body's acceleration from the moment `when`, until the moment `until` if one
        is typed (A0.26): the acceleration typed on a line, or a text per component."""

        def change():
            moment = inputs.entered("time", when)
            ends = inputs.entered("time", until) if until.strip() else None
            if isinstance(acceleration, str):
                added = inputs.entered("acceleration", acceleration)
            else:
                added = inputs.entered_vector("acceleration", acceleration)
            return self.scene.schedule_acceleration(object_id, moment, added, until=ends)

        return self._attempt("Scheduling a change", change)

    def unschedule(self, change):
        return self._attempt("Removing a change", lambda: self.scene.unschedule(change))

    # --- forces and torques -----------------------------------------------------------

    def set_force(self, object_id, name, texts, partner=None, when=""):
        """Set a named force, typed component by component in N: on the body alone or with
        `partner` as an equal and opposite pair (A2.15); now, or at `when` (A2.12)."""
        made = lambda: inputs.entered_vector("force", texts)  # noqa: E731
        return self._force_change("Setting a force", object_id, name, made, partner, when)

    def set_force_by_angles(self, object_id, name, length, angles, partner=None, when=""):
        """Set a named force typed as its length in N and its direction in degrees."""
        made = lambda: inputs.entered_by_angles("force", length, angles)  # noqa: E731
        return self._force_change("Setting a force", object_id, name, made, partner, when)

    def end_force(self, object_id, name, partner=None, when=""):
        """End a named force (and its pair's): now, or at the moment typed as `when`."""
        return self._force_change("Ending a force", object_id, name, lambda: None, partner, when)

    def _force_change(self, what, object_id, name, made, partner, when):
        """One change of a named force, `made()` giving the force (None for its end): the
        Scene's set_force, set_force_pair, schedule_force or schedule_force_pair."""

        def change():
            label = name.strip()
            if not label:
                raise ValueError("a force needs a name: push, wind, thrust...")
            force = made()
            if when.strip():
                moment = inputs.entered("time", when)
                if partner is None:
                    return self.scene.schedule_force(object_id, moment, label, force)
                return self.scene.schedule_force_pair(object_id, partner, moment, label, force)
            if force is None and label not in self.scene.forces(object_id):
                body = self.scene.get_object(object_id).name
                raise ValueError(f"{body} has no force named {label!r} to end")
            if partner is None:
                return self.scene.set_force(object_id, label, force)
            return self.scene.set_force_pair(object_id, partner, label, force)

        return self._attempt(what, change)

    def apply_orientation(self, object_id, text):
        """Type a rigid body's angle, in radians (A6.11)."""
        return self._attempt(
            "The angle",
            lambda: self.scene.set_orientation(object_id, inputs.entered("angle", text)),
        )

    def apply_omega(self, object_id, text):
        """Type a rigid body's spin, in rad/s (A6.11)."""
        return self._attempt(
            "The spin", lambda: self.scene.set_omega(object_id, inputs.entered("spin", text))
        )

    def set_torque(self, object_id, name, text):
        """Set a rigid body's named torque, in N m, or end it with text None (A6.10)."""

        def change():
            label = (name or "").strip()
            if not label:
                raise ValueError("a torque needs a name: motor, brake...")
            torque = None if text is None else inputs.entered("torque", text)
            return self.scene.set_torque(object_id, label, torque)

        return self._attempt("Setting a torque", change)

    # --- the environment --------------------------------------------------------------

    def set_planet(self, planet):
        """Stand the scene on a planet, "earth" or "moon", or on none (A5.27)."""
        result = self._attempt("The planet", lambda: self.scene.set_planet(planet))
        self._retitle()
        return result

    def set_uniform_field(self, texts):
        """A uniform field g, an idealisation typed per component in m/s² (A2.14)."""
        result = self._attempt(
            "The uniform field",
            lambda: self.scene.set_gravity(inputs.entered_vector("acceleration", texts)),
        )
        self._retitle()
        return result

    def set_gravity(self, choice):
        """The scene's one pull, as code chooses it: "none"; "earth" or "moon", the planet's
        real pull (A5.27); or a uniform field typed per component (A2.14). Each choice takes
        the others away. A line refuses it."""

        def put():
            if self.scene.axes == 1 or choice in (None, "none"):
                self.scene.set_gravity(None)
                self.scene.set_planet(None)
            elif choice in PLANETS:
                self.scene.set_gravity(None)
                self.scene.set_planet(choice)
            else:
                field = inputs.entered_vector("acceleration", choice)
                self.scene.set_planet(None)
                self.scene.set_gravity(field)

        result = self._attempt("The field", put)
        self._retitle()
        return result

    def add_uniform_field(self):
        """Stand the scene on the Earth: its real pull (A5.27)."""
        return self.set_gravity("earth")

    def set_gravitation(self, on):
        """Whether the bodies with a mass pull one another, at any moment (A5.8, A5.15)."""
        result = self._attempt("Gravitation", lambda: self.scene.set_gravitation(bool(on)))
        self._retitle()
        return result

    def set_third_law(self, on):
        """Whether a push between two bodies acts on both, equal and opposite; chosen before a
        run (A2.19)."""
        return self._attempt("The third law", lambda: self.scene.set_third_law(bool(on)))

    def set_frame(self, rider_id, turning=False):
        """The frame the scene is read in: riding the body `rider_id`, turning with it if
        asked; None, the scene's own (A2.20, A6.13)."""
        chosen = (rider_id, True) if turning else (rider_id,)
        return self._attempt("The frame", lambda: self.scene.set_frame(*chosen))

    def set_fictitious_forces(self, on):
        """Whether the frame's own forces are counted on every body there (A2.20)."""
        return self._attempt(
            "The frame's forces", lambda: self.scene.set_fictitious_forces(bool(on))
        )

    def set_field_on(self, name, on):
        """Turn a field on or off, at any moment (A5.15)."""
        return self._attempt("The field", lambda: self.scene.set_field_on(name, on))

    def set_formulation(self, name, formulation):
        """A field formulated as a force or as a potential (A5.12, A5.15)."""
        return self._attempt(
            "The formulation", lambda: self.scene.set_formulation(name, formulation)
        )

    def set_member(self, name, object_id, member):
        """Register a body to a field, or take it out (A5.15)."""
        call = self.scene.register if member else self.scene.unregister
        return self._attempt("The field's members", lambda: call(name, object_id))

    def schedule_field(self, name, when, on):
        """Turn a field on or off at a moment typed in s (A5.15)."""
        return self._attempt(
            "The field's schedule",
            lambda: self.scene.schedule_field(name, inputs.entered("time", when), on),
        )

    def remove_field(self, name):
        """Take a field out of the environment (A5.15)."""
        result = self._attempt("Removing the field", lambda: self.scene.remove_field(name))
        self._retitle()
        return result

    def bend(self, assumption_id, text):
        """Bend an assumption to the value typed or chosen as `text`, the Scene's bend:
        within its allowed range, before a run unless its bend allows any moment (A0.43)."""
        found = universes.bend_of(assumption_id)
        return self._attempt(
            f"Bending {assumption_id}", lambda: self.scene.bend(assumption_id, found.parse(text))
        )

    def unbend(self, assumption_id):
        """Give an assumption our universe's rule again, the Scene's unbend (A0.43)."""
        return self._attempt(f"Unbending {assumption_id}", lambda: self.scene.unbend(assumption_id))

    def set_metric(self, name):
        """The metric of space, chosen before a run (A5.14)."""
        return self._attempt("The metric", lambda: self.scene.set_metric(name))

    def set_collisions(self, kind):
        """How bodies collide: None, "elastic" or "stick" (A4.8), or shapes meet at their
        contact points, "contact" (A7.13); chosen before a run."""
        result = self._attempt("Collisions", lambda: self.scene.set_collisions(kind))
        self._retitle()
        return result

    def set_restitution(self, text):
        """The scene's coefficient of restitution, typed: within 0 and 1, chosen before a
        run (A7.14); or "ice law", the law of Bridges, Hatzes and Lin (A7.23)."""

        def put():
            if text.strip() == "ice law":
                self.scene.set_restitution(ice_law())
            else:
                self.scene.set_restitution(inputs.restitution(text))

        return self._attempt("Restitution", put)

    def set_pair_restitution(self, first_id, second_id, text):
        """A pair's own coefficient of restitution, typed; blank gives the pair the scene's
        again. Chosen before a run (A7.14)."""

        def put():
            if first_id is None or second_id is None:
                raise ValueError("a restitution belongs to a pair of two bodies: choose both")
            e = inputs.restitution(text) if text.strip() else None
            self.scene.set_pair_restitution(first_id, second_id, e)

        return self._attempt("A pair's restitution", put)

    def set_beam_axis(self, name, degrees):
        """A beam's magnet, typed as its angle in degrees from z in the x-z plane; chosen before
        the beam draws an atom (A14c.1)."""
        return self._attempt(
            "The magnet's axis",
            lambda: self.scene.set_beam_axis(name, spin_beam.in_plane_direction(_degrees(degrees))),
        )

    def set_pair_angles(self, name, a, a_prime, b, b_prime):
        """A pair run's four analysers, each typed as its angle in degrees from x in the x-y plane;
        chosen before the run draws a pair (A14c.2)."""

        def put():
            angles = (a, a_prime, b, b_prime)
            directions = [spin_beam.analyser_direction(_degrees(t)) for t in angles]
            return self.scene.set_pair_angles(name, *directions)

        return self._attempt("The analysers' directions", put)

    def set_pair_model(self, name, model):
        """A pair run's model, "singlet" or "local"; chosen before the run draws a pair (A14c.2)."""
        return self._attempt("The model", lambda: self.scene.set_pair_model(name, model))

    def set_integrator(self, method):
        """The integrator bodies with a mass are stepped by; chosen before a run (A5.7)."""
        result = self._attempt("The integrator", lambda: self.scene.set_integrator(method))
        self._retitle()
        return result

    # --- constraints, friction and joints (Tier 8) --------------------------------------

    def set_solver(self, kind):
        """Whose solver the contacts and joints are solved by, "tier 7" or "tier 8"; chosen
        before a run (A8.20)."""
        return self._attempt("The solver", lambda: self.scene.set_solver(kind))

    def set_warm_starting(self, on):
        """Whether each persistent constraint starts from its impulse of the step before;
        chosen before a run (A8.6)."""
        return self._attempt("Warm starting", lambda: self.scene.set_warm_starting(on))

    def set_iterations(self, text):
        """The solver's passes a step, a whole number typed, at least one (A7.7)."""

        def put():
            count = text.strip()
            if not count.lstrip("+").isdigit():
                raise ValueError(f"the solver makes a whole number of passes, not {text!r} (A7.7)")
            self.scene.set_iterations(int(count))

        return self._attempt("The count of passes", put)

    def set_error_frame(self, kind):
        """How an island of bodies held at their centres by distance joints carries its error,
        "lohner" or "axes"; chosen before a run (A8.22)."""
        return self._attempt("The error frame", lambda: self.scene.set_error_frame(kind))

    def set_position_correction(self, kind, fraction="", slop=""):
        """How bodies are moved back onto their constraints: "none", "projection" or
        "baumgarte"; Baumgarte's fraction (a plain number) and a contact's slop (metres) typed,
        blank to leave as they are. Chosen before a run (A8.7)."""

        def put():
            beta = inputs.coefficient(fraction) if fraction.strip() else None
            kept = inputs.entered("position", slop) if slop.strip() else None
            self.scene.set_position_correction(kind, beta, kept)

        return self._attempt("The position correction", put)

    def set_surface(self, object_id, surface):
        """A body's surface, a name typed; blank takes it away. Chosen before a run (A8.16)."""

        def put():
            if object_id is None:
                raise ValueError("a surface belongs to a body: choose one")
            self.scene.set_surface(object_id, surface.strip() or None)

        return self._attempt("A surface", put)

    def set_friction(self, first, second, static, kinetic, static_from="", kinetic_from="",
                     rest_law=False):  # fmt: skip
        """A pair of surfaces' coefficients of static and kinetic friction, each typed (chosen)
        or the label of a dataset's row (measured, with its source); both blank take the pair's
        row away. rest_law: the static coefficient grows with the time at rest, Coulomb's oak
        fit (A8.24): the typed kinetic is mu_0, the typed static is mu_inf, tau is 0.943 s.
        Chosen before a run (A8.3, A8.16)."""

        def coefficient(text, label):
            if label:
                return inputs.friction_row(label)
            return inputs.coefficient(text) if text.strip() else None

        def put():
            if not first.strip() or not second.strip():
                raise ValueError("a row of friction belongs to a pair of surfaces: name both")
            mu_s, mu_k = coefficient(static, static_from), coefficient(kinetic, kinetic_from)
            if (mu_s is None) != (mu_k is None):
                raise ValueError("a row has both coefficients, static and kinetic, or neither")
            repose = None
            if rest_law:
                if mu_s is None:
                    raise ValueError("the rest law needs both coefficients typed (A8.24)")
                if static_from or kinetic_from:
                    raise ValueError("the rest law takes typed coefficients only")
                repose = inputs.coulomb_oak_rest_law(mu_k, mu_s)  # A8.24
            self.scene.set_friction(first.strip(), second.strip(), mu_s, mu_k, repose=repose)

        return self._attempt("Friction", put)

    def add_joint(self, kind, first_id, second_id=None, anchor=None, anchor_second=None,
                  length="", axle=None, radius="", wheel_mass=""):  # fmt: skip
        """A joint of `kind` ("distance", "rope", "revolute" or "pulley") between two bodies, or
        a body and a fixed place when `second_id` is None. The anchors are a text per component;
        blank, a body's own centre (a fixed place has none: it is typed). The length typed in
        metres, blank for the distance they are apart now (A8.15), or for a pulley the legs'
        length now. A pulley's axle is typed per component and its radius in metres; its wheel's
        mass in kilograms, blank for an ideal wheel (A8.26, A8.27)."""

        def blank(texts):
            return texts is None or not any(text.strip() for text in texts)

        def put():
            if first_id is None:
                raise ValueError("a joint holds a body: choose one")
            first = self.scene.reading(first_id).x if blank(anchor) else self._place(anchor)
            if kind == "revolute":
                record = self.scene.add_revolute_joint(self._joint_name(), first_id, first,
                                                       second_id=second_id)  # fmt: skip
                return record
            if blank(anchor_second):
                if second_id is None:
                    raise ValueError("a fixed place is typed: give its components")
                there = self.scene.reading(second_id).x
            else:
                there = self._place(anchor_second)
            held = inputs.entered("position", length) if length.strip() else None
            if kind == "pulley":
                if second_id is None:
                    raise ValueError("a pulley's string runs between two bodies: choose both")
                if blank(axle) or not radius.strip():
                    raise ValueError("a pulley's axle and radius are typed: give them")
                mass = inputs.entered("mass", wheel_mass) if wheel_mass.strip() else None
                return self.scene.add_pulley(
                    self._joint_name(), first_id, first, second_id, there, self._place(axle),
                    inputs.entered("position", radius), length=held, wheel_mass=mass,
                )  # fmt: skip
            add = self.scene.add_rope if kind == "rope" else self.scene.add_distance_joint
            return add(self._joint_name(), first_id, first, second_id=second_id,
                       anchor_second=there, length=held)  # fmt: skip

        return self._attempt("Adding a joint", put)

    def _joint_name(self):
        taken = self.scene.joints()
        return next(f"Joint {n}" for n in range(1, len(taken) + 2) if f"Joint {n}" not in taken)

    def remove_joint(self, name):
        """Take a joint away, at any moment (A8.15)."""
        return self._attempt("Removing a joint", lambda: self.scene.remove_joint(name))

    # --- watches, the stop and the step -----------------------------------------------

    def add_watch(self, kind, object_ids, text="", axis=None):
        """Ask when a body reaches a position or a velocity, or when two meet: on a line with
        no axis, in two or three axes along `axis`."""

        def add():
            if kind == "meeting":
                return self.scene.watch_meeting(*object_ids, axis=axis)
            ask = self.scene.watch_position if kind == "position" else self.scene.watch_velocity
            return ask(object_ids[0], inputs.entered(kind, text), axis=axis)

        return self._attempt("Adding a watch", add)

    def remove_watch(self, watch):
        return self._attempt("Removing a watch", lambda: self.scene.unwatch(watch))

    def set_stop_watch(self, watch):
        result = self._attempt("Choosing the stop", lambda: self.scene.stop_when(watch))
        self._preview()
        return result

    def set_stop_time(self, text):
        result = self._attempt(
            "Choosing the stop", lambda: self.scene.stop_at_time(inputs.entered("time", text))
        )
        self._preview()
        return result

    def clear_stop(self):
        return self._attempt("Clearing the stop", self.scene.clear_stop)

    def set_step_size(self, text):
        result = self._attempt(
            "The step size", lambda: self.scene.set_step_size(inputs.entered("time", text))
        )
        self._preview()
        return result

    # --- dye grids (Tier 13a) ---------------------------------------------------------

    def set_field_speed(self, name, text):
        """A dye grid's current, typed in m/s, from the scene's present moment (A13a.1.1). A
        speed past the Courant bound is refused and the grid stays as it was."""
        return self._attempt(
            "The current's speed",
            lambda: self.scene.set_field_speed(name, inputs.entered("velocity", text)),
        )
