"""The GPU view's camera: a target, two angles and a distance, each eased toward its goal.

An orbit camera as Qt Quick 3D's own controller has it (the eye on a sphere about the target, yaw
about the vertical, pitch below the horizon), kept here in plain Python so that the view can also
project a place to the screen and cast a ray from a pixel (the picking and the dragging of bodies),
with the same numbers the scene shows. Each of the target, the angles and the distance eases to
its goal by the same share a frame (an exponential approach, TAU seconds), so an orbit, a pan, a
zoom, a fit and a follow all glide. Nothing here knows of bodies or physics: places in, pixels out.
"""

import math

FOV = 38.0  # degrees, vertical: PerspectiveCamera.fieldOfView in scene.qml
TAU = 0.085  # s: the time in which a camera closes 63 % of the way to its goal
DEGREES_PER_PIXEL = 0.45  # how far a drag turns the view
LEAST_PITCH, MOST_PITCH = -89.0, 0.0  # straight down, to the horizon: the eye stays above the ground
SETTLED = 1e-3  # a camera this near its goal (in scene units, degrees) is there


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


class CameraRig:
    """The camera's present state and its goal; step(dt) closes the gap."""

    def __init__(self, target=(0.0, 0.0, 0.0), yaw=32.0, pitch=-24.0, distance=340.0):
        self.target, self.yaw, self.pitch, self.distance = list(target), yaw, pitch, distance
        self.goal_target, self.goal_yaw = list(target), yaw
        self.goal_pitch, self.goal_distance = pitch, distance
        self.least, self.most = 4.0, 6000.0  # the nearest and the farthest the eye goes

    # --- the goal ----------------------------------------------------------------------------

    def set_range(self, least, most):
        self.least, self.most = least, most
        self.goal_distance = min(max(self.goal_distance, least), most)

    def orbit(self, d_yaw_px, d_pitch_px):
        """Turn the goal by a drag of so many pixels."""
        self.goal_yaw -= DEGREES_PER_PIXEL * d_yaw_px
        self.goal_pitch = min(max(self.goal_pitch - DEGREES_PER_PIXEL * d_pitch_px, LEAST_PITCH),
                              MOST_PITCH)  # fmt: skip

    def pan(self, dx_px, dy_px, height):
        """Slide the goal target across the screen by a drag of so many pixels."""
        per_pixel = self.goal_distance * 2.0 * math.tan(math.radians(FOV) / 2.0) / max(height, 1)
        right, up, _ = self.basis(self.goal_yaw, self.goal_pitch)
        for i in range(3):
            self.goal_target[i] += per_pixel * (-dx_px * right[i] + dy_px * up[i])

    def zoom(self, steps):
        """Move the goal distance by wheel steps (one step 15 %), nearer for a positive one."""
        self.goal_distance = min(max(self.goal_distance * 0.85**steps, self.least), self.most)

    def turn_to(self, yaw, pitch):
        self.goal_yaw, self.goal_pitch = yaw, min(max(pitch, LEAST_PITCH), MOST_PITCH)

    def frame(self, target, distance):
        """Aim at `target` from `distance` (the angles kept)."""
        self.goal_target = list(target)
        self.goal_distance = min(max(distance, self.least), self.most)

    def jump(self):
        """The goal at once: the camera is there."""
        self.target, self.yaw = list(self.goal_target), self.goal_yaw
        self.pitch, self.distance = self.goal_pitch, self.goal_distance

    def shift(self, delta):
        """Move target and goal together by `delta`: a follow camera keeping its bearing while the
        followed place moves; the offset between eye and target is untouched."""
        for i in range(3):
            self.target[i] += delta[i]
            self.goal_target[i] += delta[i]

    # --- easing ---------------------------------------------------------------------------

    def settled(self):
        return (
            all(abs(a - b) < SETTLED for a, b in zip(self.target, self.goal_target))
            and abs(self.yaw - self.goal_yaw) < SETTLED
            and abs(self.pitch - self.goal_pitch) < SETTLED
            and abs(self.distance - self.goal_distance) < SETTLED * max(1.0, self.distance)
        )

    def step(self, dt):
        """Close the gap by the share of `dt`; returns whether the camera moved."""
        if self.settled():
            self.jump()
            return False
        share = 1.0 - math.exp(-max(dt, 0.0) / TAU)
        for i in range(3):
            self.target[i] += share * (self.goal_target[i] - self.target[i])
        self.yaw += share * (self.goal_yaw - self.yaw)
        self.pitch += share * (self.goal_pitch - self.pitch)
        self.distance *= math.exp(share * math.log(self.goal_distance / self.distance))
        return True

    # --- the geometry ---------------------------------------------------------------------

    @staticmethod
    def basis(yaw, pitch):
        """(right, up, back): the camera's axes in the scene; the eye lies along `back` from the
        target. Qt's eulerRotation (pitch, yaw, 0) turns the camera about x, then about y."""
        sy, cy = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        sp, cp = math.sin(math.radians(pitch)), math.cos(math.radians(pitch))
        return (cy, 0.0, -sy), (sp * sy, cp, sp * cy), (cp * sy, -sp, cp * cy)

    def eye(self):
        _, _, back = self.basis(self.yaw, self.pitch)
        return tuple(self.target[i] + self.distance * back[i] for i in range(3))

    def project(self, point, width, height):
        """The pixel (x, y) and the depth of a scene place; None where it lies behind the eye."""
        right, up, back = self.basis(self.yaw, self.pitch)
        v = _sub(point, self.eye())
        depth = -_dot(v, back)
        if depth <= 1e-6:
            return None
        reach = math.tan(math.radians(FOV) / 2.0)
        aspect = width / max(height, 1)
        x = _dot(v, right) / (depth * reach * aspect)
        y = _dot(v, up) / (depth * reach)
        return (0.5 * width * (1.0 + x), 0.5 * height * (1.0 - y), depth)

    def pixels_per_unit(self, depth, height):
        """How many pixels a scene unit spans at `depth` from the eye."""
        return height / (2.0 * depth * math.tan(math.radians(FOV) / 2.0))

    def ray(self, px, py, width, height):
        """(origin, direction) of the line of sight through a pixel."""
        right, up, back = self.basis(self.yaw, self.pitch)
        reach = math.tan(math.radians(FOV) / 2.0)
        x = (2.0 * px / width - 1.0) * reach * width / max(height, 1)
        y = (1.0 - 2.0 * py / height) * reach
        direction = tuple(x * right[i] + y * up[i] - back[i] for i in range(3))
        length = math.sqrt(_dot(direction, direction))
        return self.eye(), tuple(c / length for c in direction)

    @staticmethod
    def on_plane(origin, direction, axis, level):
        """Where the ray meets the plane  coordinate `axis` = `level`; None if it runs parallel
        to it or the plane lies behind."""
        if abs(direction[axis]) < 1e-4:
            return None
        along = (level - origin[axis]) / direction[axis]
        if along <= 0.0:
            return None
        return tuple(origin[i] + along * direction[i] for i in range(3))


def distance_to_frame(radius, width, height):
    """The distance at which a sphere of `radius` fills the view with a margin."""
    vertical = math.radians(FOV) / 2.0
    horizontal = math.atan(math.tan(vertical) * width / max(height, 1))
    return 1.12 * radius / math.sin(min(vertical, horizontal))
