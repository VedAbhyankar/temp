"""The 3D film renderer: an offscreen OpenGL 4.1 context (Qt's, PySide6 only) that draws lit spheres, glowing
ribbons, a glass tube and a ground grid into a floating-point frame, and finishes it as a game engine does: bloom
in five scales, a cheap depth of field, filmic tone mapping (ACES, Narkowicz's fit), a vignette and a fine grain.

A frame is built by the caller from plain lists: spheres (place, radius, colour, glow), ribbons (a polyline with a
width and a colour at each place, drawn facing the eye and added to the light), the tube's tint, and a Camera. The
renderer reads nothing of the scene and computes no physics; frame() returns a QImage the film's overlays are
painted on. Sizes are in scene units (the film chooses them; the wire film uses micrometres).

By default (`physical`) the frame is linear radiance shown by one stated curve, with no bloom, depth of field,
vignette or grain, and the sky is the caller's (black for space): no stars, haze or grid are added. The older path
(ACES, bloom, depth of field, vignette, grain) stays for films that ask for it.
"""

import math
import random
from array import array

from PySide6.QtGui import QImage, QMatrix4x4, QOffscreenSurface, QOpenGLContext, QSurfaceFormat, QVector3D
from PySide6.QtOpenGL import (QOpenGLBuffer, QOpenGLFramebufferObject, QOpenGLFramebufferObjectFormat,
                              QOpenGLShader, QOpenGLShaderProgram, QOpenGLVersionFunctionsFactory,
                              QOpenGLVersionProfile, QOpenGLVertexArrayObject)  # fmt: skip

GL_FLOAT, GL_TRIANGLES, GL_TEXTURE_2D, GL_TEXTURE0 = 0x1406, 0x0004, 0x0DE1, 0x84C0
GL_DEPTH_TEST, GL_BLEND, GL_CULL_FACE, GL_SCISSOR_TEST = 0x0B71, 0x0BE2, 0x0B44, 0x0C11
GL_ONE, GL_ZERO, GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA = 1, 0, 0x0302, 0x0303
GL_COLOR_BUFFER_BIT, GL_DEPTH_BUFFER_BIT = 0x4000, 0x0100
GL_LINEAR, GL_CLAMP_TO_EDGE = 0x2601, 0x812F
GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER, GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T = 0x2801, 0x2800, 0x2802, 0x2803
GL_RGBA16F, GL_RGBA8 = 0x881A, 0x8058
FILM_EXPOSURE = 3.0  # the exposure of a film drawn in albedo-like colours: Y = 0.3 shows at 0.47 (Reinhard)
FAR = 4000.0  # the depth written for the sky, scene units

HEADER = "#version 410 core\n"

SPHERE_VS = HEADER + """
layout(location=0) in vec3 pos; layout(location=1) in vec3 nrm;
layout(location=2) in vec4 inst; layout(location=3) in vec4 col;
uniform mat4 view; uniform mat4 proj;
out vec3 vN; out vec3 vW; out vec4 vC; out float vDepth;
void main() {
  vec3 w = inst.xyz + pos * inst.w; vW = w; vN = nrm; vC = col;
  vec4 v = view * vec4(w, 1.0); vDepth = -v.z; gl_Position = proj * v;
}"""
SPHERE_FS = HEADER + """
in vec3 vN; in vec3 vW; in vec4 vC; in float vDepth;
uniform vec3 eye; uniform vec3 key; uniform vec3 fill;
out vec4 o;
void main() {
  vec3 n = normalize(vN); vec3 V = normalize(eye - vW); vec3 L = normalize(key);
  float diff = max(dot(n, L), 0.0); vec3 H = normalize(L + V);
  float spec = pow(max(dot(n, H), 0.0), 80.0);
  float fres = pow(1.0 - max(dot(n, V), 0.0), 3.0);
  vec3 base = vC.rgb;
  vec3 c = base * (0.06 + 0.9 * diff) + vec3(1.0, 0.97, 0.92) * spec * 0.9;
  c += base * 0.25 * max(dot(n, normalize(fill)), 0.0) * vec3(0.55, 0.65, 1.0);
  c += mix(base, vec3(1.0), 0.3) * fres * 0.8;
  c += base * vC.a * (0.6 + 0.4 * max(dot(n, V), 0.0));
  o = vec4(c, vDepth);
}"""
RIBBON_VS = HEADER + """
layout(location=0) in vec3 pos; layout(location=1) in vec4 col;
uniform mat4 view; uniform mat4 proj; out vec4 vC;
void main() { vC = col; gl_Position = proj * view * vec4(pos, 1.0); }"""
RIBBON_FS = HEADER + """
in vec4 vC; out vec4 o; void main() { o = vec4(vC.rgb * vC.a, 0.0); }"""
TUBE_VS = HEADER + """
layout(location=0) in vec3 pos; layout(location=1) in vec3 nrm;
uniform mat4 view; uniform mat4 proj; out vec3 vN; out vec3 vW;
void main() { vN = nrm; vW = pos; gl_Position = proj * view * vec4(pos, 1.0); }"""
TUBE_FS = HEADER + """
in vec3 vN; in vec3 vW; uniform vec3 eye; uniform vec3 tint; uniform float glow; uniform float centre;
uniform float reach; out vec4 o;
void main() {
  vec3 n = normalize(vN); vec3 V = normalize(eye - vW);
  float fres = pow(1.0 - abs(dot(n, V)), 2.5);
  float fade = clamp(1.0 - abs(vW.x - centre) / reach, 0.0, 1.0);
  vec3 c = tint * (0.008 + 0.22 * fres) + tint * glow * (0.05 + 0.6 * fres);
  o = vec4(c * fade, 0.0);
}"""
GROUND_VS = HEADER + """
layout(location=0) in vec3 pos; uniform mat4 view; uniform mat4 proj; out vec3 vW;
void main() { vW = pos; gl_Position = proj * view * vec4(pos, 1.0); }"""
GROUND_FS = HEADER + """
in vec3 vW; uniform vec3 focus; uniform float cell; uniform vec3 colour; out vec4 o;
void main() {
  vec2 g = abs(fract(vW.xz / cell - 0.5) - 0.5) / fwidth(vW.xz / cell);
  float line = 1.0 - min(min(g.x, g.y), 1.0);
  vec2 G = abs(fract(vW.xz / (5.0 * cell) - 0.5) - 0.5) / fwidth(vW.xz / (5.0 * cell));
  float major = 1.0 - min(min(G.x, G.y), 1.0);
  float d = length(vW.xz - focus.xz);
  float fade = exp(-d * d / (2.0 * 70.0 * 70.0));
  o = vec4(colour * (0.35 * line + 0.8 * major) * fade, 0.0);
}"""
MESH_VS = HEADER + """
layout(location=0) in vec3 pos; layout(location=1) in vec3 nrm; layout(location=2) in vec4 col;
uniform mat4 view; uniform mat4 proj;
out vec3 vN; out vec3 vW; out vec4 vC; out float vDepth;
void main() { vW = pos; vN = nrm; vC = col; vec4 v = view * vec4(pos, 1.0); vDepth = -v.z; gl_Position = proj * v; }"""
MESH_FS = HEADER + """
in vec3 vN; in vec3 vW; in vec4 vC; in float vDepth;
uniform vec3 eye; uniform vec3 sun; uniform vec3 sunColour; uniform vec3 skyColour; uniform vec3 groundColour;
uniform vec3 fogColour; uniform float fogFar; uniform float rimShare; out vec4 o;
void main() {
  if (vC.a < 0.0) { o = vec4(vC.rgb, vDepth); return; }  // an emitter: its radiance as given, unlit
  vec3 n = normalize(vN); vec3 V = normalize(eye - vW);
  if (dot(n, V) < 0.0) n = -n;
  vec3 L = normalize(sun);
  vec3 L2 = normalize(vec3(-sun.x * 0.85, sun.y * 0.65 + 0.35, -sun.z * 0.85));
  float diff = max(dot(n, L), 0.0);
  float fill = max(dot(n, L2), 0.0) * 0.30;
  float ndotv = max(dot(n, V), 0.0);
  float fresnel = 0.04 + 0.96 * pow(1.0 - ndotv, 5.0);
  float specKey = pow(max(dot(n, normalize(L + V)), 0.0), 72.0) * 0.55;
  float specBroad = pow(max(dot(n, normalize(L + V)), 0.0), 18.0) * 0.14;
  float specFill = pow(max(dot(n, normalize(L2 + V)), 0.0), 36.0) * 0.16;
  vec3 ambient = mix(groundColour, skyColour, 0.5 + 0.5 * n.y);
  float rim = pow(1.0 - ndotv, 3.2) * (rimShare + 0.38 * fresnel);
  // Subtle anti-aliased topographic iso-contour bands on active wave/vortex surfaces
  float lvl = vW.y * 2.2;
  float fw = max(fwidth(lvl), 1e-4);
  float iso = 1.0 - smoothstep(0.0, fw * 1.45, abs(fract(lvl + 0.5) - 0.5));
  float isoMask = smoothstep(0.14, 0.36, vC.a) * (1.0 - step(0.985, n.y));
  vec3 base = vC.rgb * (ambient * 0.85 + sunColour * diff * 0.92 + skyColour * fill * 0.72);
  vec3 spec = sunColour * (specKey * 0.85 + specBroad * 0.55) + skyColour * (specFill * 0.65 + rim * 0.90);
  vec3 caustic = vC.rgb * (vC.a * 0.34);
  vec3 c = base + spec + caustic + vec3(0.75, 0.92, 1.0) * (0.20 * iso * isoMask);
  float f = 1.0 - exp(-vDepth / fogFar);
  c = mix(c, fogColour, clamp(f, 0.0, 0.80));
  o = vec4(c, vDepth);
}"""
QUAD_VS = HEADER + """
out vec2 uv;
void main() { vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); uv = p; gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }"""
SKY_FS = HEADER + """
in vec2 uv; uniform float far; uniform vec3 top; uniform vec3 bottom; out vec4 o;
void main() {
  vec3 c = mix(bottom, top, uv.y);  // the sky the caller states: no stars, no haze
  o = vec4(c, far);
}"""
DOWN_FS = HEADER + """
in vec2 uv; uniform sampler2D src; uniform vec2 texel; uniform float threshold; out vec4 o;
vec3 at(vec2 d) { return texture(src, uv + d * texel).rgb; }
void main() {
  vec3 a = at(vec2(-2,-2)), b = at(vec2(0,-2)), c = at(vec2(2,-2)), d = at(vec2(-1,-1)), e = at(vec2(1,-1));
  vec3 f = at(vec2(-2,0)), g = at(vec2(0,0)), h = at(vec2(2,0)), i = at(vec2(-1,1)), j = at(vec2(1,1));
  vec3 k = at(vec2(-2,2)), l = at(vec2(0,2)), m = at(vec2(2,2));
  vec3 s = (d + e + i + j) * 0.125 + (a + c + k + m) * 0.03125 + (b + f + h + l) * 0.0625 + g * 0.125;
  if (threshold > 0.0) { float br = max(s.r, max(s.g, s.b)); float soft = clamp(br - threshold * 0.5, 0.0, threshold);
    soft = soft * soft / (4.0 * threshold + 1e-4); s *= max(soft, br - threshold) / max(br, 1e-4); }
  o = vec4(s, 0.0);
}"""
DEPTH_DOWN_FS = HEADER + """
in vec2 uv; uniform sampler2D src; uniform vec2 texel; out vec4 o;
void main() { vec4 s = vec4(0.0);
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) s += texture(src, uv + vec2(x, y) * texel * 1.5);
  o = s / 9.0; }"""
UP_FS = HEADER + """
in vec2 uv; uniform sampler2D src; uniform vec2 texel; uniform float weight; out vec4 o;
void main() {
  vec3 s = texture(src, uv).rgb * 4.0;
  s += (texture(src, uv + vec2(-1,0) * texel).rgb + texture(src, uv + vec2(1,0) * texel).rgb
      + texture(src, uv + vec2(0,-1) * texel).rgb + texture(src, uv + vec2(0,1) * texel).rgb) * 2.0;
  s += texture(src, uv + vec2(-1,-1) * texel).rgb + texture(src, uv + vec2(1,-1) * texel).rgb
     + texture(src, uv + vec2(-1,1) * texel).rgb + texture(src, uv + vec2(1,1) * texel).rgb;
  o = vec4(s / 16.0 * weight, 0.0);
}"""
FINAL_FS = HEADER + """
in vec2 uv; uniform sampler2D scene; uniform sampler2D blur; uniform sampler2D bloom;
uniform float focus; uniform float range; uniform float bokeh; uniform float exposure; uniform float strength;
uniform float vignette; uniform float seed; uniform float fade; uniform float physical; out vec4 o;
vec3 aces(vec3 x) { return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0); }
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233)) + seed) * 43758.5453); }
vec3 srgb(vec3 v) { return mix(12.92 * v, 1.055 * pow(v, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, v)); }
void main() {
  vec4 s = texture(scene, uv); vec4 b = texture(blur, uv);
  if (physical > 0.5) {  // linear sRGB radiance times the exposure; Reinhard's curve on luminance; gamut clip; sRGB
    vec3 l = s.rgb * exposure; float y = max(dot(l, vec3(0.2126, 0.7152, 0.0722)), 1e-9);
    o = vec4(srgb(clamp(l * (1.0 / (1.0 + y)), 0.0, 1.0)) * fade, 1.0); return;
  }
  float depth = min(s.a, b.a + 0.0);
  float coc = clamp(abs(s.a - focus) / range, 0.0, 1.0) * bokeh;
  vec3 c = mix(s.rgb, b.rgb, coc);
  c += texture(bloom, uv).rgb * strength;
  c = aces(c * exposure);
  vec2 q = uv - 0.5; c *= 1.0 - vignette * dot(q, q) * 1.6;
  c = pow(c, vec3(1.0 / 2.2));
  c += (h(uv * 1000.0) - 0.5) / 255.0 * 1.5;
  o = vec4(c * fade, 1.0);
}"""


class Camera:
    """An eye, the place it looks at, its up, and its vertical field of view in degrees."""

    def __init__(self, eye, target, up=(0.0, 1.0, 0.0), fov=40.0, near=0.2):
        self.eye, self.target, self.up, self.fov, self.near = tuple(eye), tuple(target), tuple(up), fov, near

    def view(self):
        m = QMatrix4x4()
        m.lookAt(QVector3D(*self.eye), QVector3D(*self.target), QVector3D(*self.up))
        return m

    def projection(self, aspect):
        m = QMatrix4x4()
        m.perspective(self.fov, aspect, self.near, FAR * 1.2)
        return m

    def distance(self):
        return math.dist(self.eye, self.target)


def _sphere_mesh(rings=20, segments=32):
    """A unit sphere as triangles: (place, normal) interleaved."""
    data = array("f")
    for i in range(rings):
        t0, t1 = math.pi * i / rings, math.pi * (i + 1) / rings
        for j in range(segments):
            p0, p1 = 2.0 * math.pi * j / segments, 2.0 * math.pi * (j + 1) / segments
            quad = [(t0, p0), (t1, p0), (t1, p1), (t0, p1)]
            pts = [(math.sin(t) * math.cos(p), math.cos(t), math.sin(t) * math.sin(p)) for t, p in quad]
            for k in (0, 1, 2, 0, 2, 3):
                data.extend(pts[k] * 2)
    return data


class Renderer:
    """The offscreen context, its programs and its frames. One per process; make it after the Qt application."""

    def __init__(self, width, height, samples=8):
        self.width, self.height = width, height
        fmt = QSurfaceFormat()
        fmt.setVersion(4, 1)
        fmt.setProfile(QSurfaceFormat.OpenGLContextProfile.CoreProfile)
        self.context = QOpenGLContext()
        self.context.setFormat(fmt)
        if not self.context.create():
            raise RuntimeError("no OpenGL 4.1 context")
        self.surface = QOffscreenSurface()
        self.surface.setFormat(self.context.format())
        self.surface.create()
        self.context.makeCurrent(self.surface)
        profile = QOpenGLVersionProfile()
        profile.setVersion(4, 1)
        profile.setProfile(QSurfaceFormat.OpenGLContextProfile.CoreProfile)
        self.gl = QOpenGLVersionFunctionsFactory.get(profile, self.context)
        self.gl.initializeOpenGLFunctions()
        self.programs = {
            name: self._program(vs, fs) for name, (vs, fs) in {
                "sphere": (SPHERE_VS, SPHERE_FS), "ribbon": (RIBBON_VS, RIBBON_FS), "tube": (TUBE_VS, TUBE_FS),
                "ground": (GROUND_VS, GROUND_FS), "mesh": (MESH_VS, MESH_FS), "sky": (QUAD_VS, SKY_FS), "down": (QUAD_VS, DOWN_FS),
                "depth_down": (QUAD_VS, DEPTH_DOWN_FS), "up": (QUAD_VS, UP_FS), "final": (QUAD_VS, FINAL_FS),
            }.items()
        }  # fmt: skip
        self.quad = QOpenGLVertexArrayObject()
        self.quad.create()
        self._spheres_setup()
        self._ribbons_setup()
        self._mesh_setup()
        self.tube = None
        self.ground = self._static([(-2000.0, 0.0, -2000.0), (2000.0, 0.0, -2000.0), (2000.0, 0.0, 2000.0),
                                    (-2000.0, 0.0, -2000.0), (2000.0, 0.0, 2000.0), (-2000.0, 0.0, 2000.0)], [])  # fmt: skip
        self.msaa = self._fbo(width, height, GL_RGBA16F, samples=samples, depth=True)
        self.hdr = self._fbo(width, height, GL_RGBA16F)
        self.ldr = self._fbo(width, height, GL_RGBA8)
        self.blooms = [self._fbo(max(1, width >> k), max(1, height >> k), GL_RGBA16F) for k in range(1, 7)]
        self.blurs = [self._fbo(width >> 1, height >> 1, GL_RGBA16F), self._fbo(width >> 2, height >> 2, GL_RGBA16F)]
        self.frame_number = 0

    # --- setup ------------------------------------------------------------------------------------------------

    def _program(self, vs, fs):
        program = QOpenGLShaderProgram()
        program.addShaderFromSourceCode(QOpenGLShader.ShaderTypeBit.Vertex, vs)
        program.addShaderFromSourceCode(QOpenGLShader.ShaderTypeBit.Fragment, fs)
        if not program.link():
            raise RuntimeError("a shader did not link: " + program.log())
        return program

    def _fbo(self, width, height, internal, samples=0, depth=False):
        fmt = QOpenGLFramebufferObjectFormat()
        fmt.setInternalTextureFormat(internal)
        if samples:
            fmt.setSamples(samples)
        if depth:
            fmt.setAttachment(QOpenGLFramebufferObject.Attachment.Depth)
        fbo = QOpenGLFramebufferObject(width, height, fmt)
        if not samples:
            gl = self.gl
            gl.glBindTexture(GL_TEXTURE_2D, fbo.texture())
            for key, value in ((GL_TEXTURE_MIN_FILTER, GL_LINEAR), (GL_TEXTURE_MAG_FILTER, GL_LINEAR),
                               (GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE), (GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)):  # fmt: skip
                gl.glTexParameteri(GL_TEXTURE_2D, key, value)
        return fbo

    def _spheres_setup(self):
        program = self.programs["sphere"]
        self.sphere_vao = QOpenGLVertexArrayObject()
        self.sphere_vao.create()
        self.sphere_vao.bind()
        mesh = _sphere_mesh()
        self.sphere_count = len(mesh) // 6
        self.sphere_mesh = QOpenGLBuffer()
        self.sphere_mesh.create()
        self.sphere_mesh.bind()
        raw = mesh.tobytes()
        self.sphere_mesh.allocate(raw, len(raw))
        program.bind()
        program.enableAttributeArray(0)
        program.setAttributeBuffer(0, GL_FLOAT, 0, 3, 24)
        program.enableAttributeArray(1)
        program.setAttributeBuffer(1, GL_FLOAT, 12, 3, 24)
        self.instances = QOpenGLBuffer()
        self.instances.setUsagePattern(QOpenGLBuffer.UsagePattern.StreamDraw)
        self.instances.create()
        self.instances.bind()
        self.instances.allocate(4 * 8 * 16)
        program.enableAttributeArray(2)
        program.setAttributeBuffer(2, GL_FLOAT, 0, 4, 32)
        program.enableAttributeArray(3)
        program.setAttributeBuffer(3, GL_FLOAT, 16, 4, 32)
        self.gl.glVertexAttribDivisor(2, 1)
        self.gl.glVertexAttribDivisor(3, 1)
        self.sphere_vao.release()

    def _ribbons_setup(self):
        program = self.programs["ribbon"]
        self.ribbon_vao = QOpenGLVertexArrayObject()
        self.ribbon_vao.create()
        self.ribbon_vao.bind()
        self.ribbon_buffer = QOpenGLBuffer()
        self.ribbon_buffer.setUsagePattern(QOpenGLBuffer.UsagePattern.StreamDraw)
        self.ribbon_buffer.create()
        self.ribbon_buffer.bind()
        self.ribbon_buffer.allocate(4 * 7 * 6)
        program.bind()
        program.enableAttributeArray(0)
        program.setAttributeBuffer(0, GL_FLOAT, 0, 3, 28)
        program.enableAttributeArray(1)
        program.setAttributeBuffer(1, GL_FLOAT, 12, 4, 28)
        self.ribbon_vao.release()

    def _mesh_setup(self):
        program = self.programs["mesh"]
        self.mesh_vao = QOpenGLVertexArrayObject()
        self.mesh_vao.create()
        self.mesh_vao.bind()
        self.mesh_buffer = QOpenGLBuffer()
        self.mesh_buffer.setUsagePattern(QOpenGLBuffer.UsagePattern.StreamDraw)
        self.mesh_buffer.create()
        self.mesh_buffer.bind()
        self.mesh_buffer.allocate(4 * 10 * 3)
        program.bind()
        for location, start, size in ((0, 0, 3), (1, 12, 3), (2, 24, 4)):
            program.enableAttributeArray(location)
            program.setAttributeBuffer(location, GL_FLOAT, start, size, 40)
        self.mesh_vao.release()

    def _static(self, places, normals):
        """A VAO of triangles: places, and normals when given (attribute 1)."""
        vao = QOpenGLVertexArrayObject()
        vao.create()
        vao.bind()
        buffer = QOpenGLBuffer()
        buffer.create()
        buffer.bind()
        data = array("f")
        for k, p in enumerate(places):
            data.extend(p)
            if normals:
                data.extend(normals[k])
        raw = data.tobytes()
        buffer.allocate(raw, len(raw))
        stride = 24 if normals else 12
        program = self.programs["tube"]  # any program sets a location's pointer; the locations are the layouts'
        program.bind()
        program.enableAttributeArray(0)
        program.setAttributeBuffer(0, GL_FLOAT, 0, 3, stride)
        if normals:
            program.enableAttributeArray(1)
            program.setAttributeBuffer(1, GL_FLOAT, 12, 3, stride)
        vao.release()
        return vao, len(places), buffer

    def set_tube(self, x0, x1, radius, sides=48):
        """The glass tube along x from x0 to x1 at `radius`, around the axis y = z = 0."""
        places, normals = [], []
        for j in range(sides):
            a0, a1 = 2.0 * math.pi * j / sides, 2.0 * math.pi * (j + 1) / sides
            n0, n1 = (0.0, math.cos(a0), math.sin(a0)), (0.0, math.cos(a1), math.sin(a1))
            p = [(x0, radius * n0[1], radius * n0[2]), (x1, radius * n0[1], radius * n0[2]),
                 (x1, radius * n1[1], radius * n1[2]), (x0, radius * n1[1], radius * n1[2])]  # fmt: skip
            n = [n0, n0, n1, n1]
            for k in (0, 1, 2, 0, 2, 3):
                places.append(p[k])
                normals.append(n[k])
        self.tube = self._static(places, normals)

    # --- a frame ----------------------------------------------------------------------------------------------

    def _ribbon_data(self, ribbons, camera):
        """Ribbons as triangles facing the eye: each ribbon a list of (place, half-width, (r, g, b, a))."""
        data = array("f")
        ex, ey, ez = camera.eye
        for ribbon in ribbons:
            for (p0, w0, c0), (p1, w1, c1) in zip(ribbon, ribbon[1:]):
                tx, ty, tz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
                vx, vy, vz = 0.5 * (p0[0] + p1[0]) - ex, 0.5 * (p0[1] + p1[1]) - ey, 0.5 * (p0[2] + p1[2]) - ez
                sx, sy, sz = ty * vz - tz * vy, tz * vx - tx * vz, tx * vy - ty * vx
                n = math.sqrt(sx * sx + sy * sy + sz * sz)
                if n == 0.0:
                    continue
                sx, sy, sz = sx / n, sy / n, sz / n
                a = (p0[0] - sx * w0, p0[1] - sy * w0, p0[2] - sz * w0)
                b = (p0[0] + sx * w0, p0[1] + sy * w0, p0[2] + sz * w0)
                c = (p1[0] + sx * w1, p1[1] + sy * w1, p1[2] + sz * w1)
                d = (p1[0] - sx * w1, p1[1] - sy * w1, p1[2] - sz * w1)
                for place, colour in ((a, c0), (b, c0), (c, c1), (a, c0), (c, c1), (d, c1)):
                    data.extend(place)
                    data.extend(colour)
        return data

    def draw(self, camera, spheres, ribbons=(), tube=None, ground=None, viewport=None, sky=None, mesh=None,
             light=None):
        """Draw into the frame's multisampled buffer, within `viewport` (x, y, w, h in pixels from the bottom left;
        the whole frame when None). spheres: [(x, y, z, radius, r, g, b, glow)]; ribbons: see _ribbon_data;
        tube: (tint (r, g, b), glow, centre x, reach) or None; ground: (height, cell, colour, focus) or None;
        mesh: an array("f") of triangles, ten floats a corner (place, normal, r, g, b, glow), lit by `light`, a dict
        of sun (a direction), sunColour, skyColour, groundColour, fogColour and fogFar (scene units)."""
        gl = self.gl
        x, y, w, h = viewport or (0, 0, self.width, self.height)
        self.msaa.bind()
        gl.glViewport(x, y, w, h)
        gl.glEnable(GL_SCISSOR_TEST)
        gl.glScissor(x, y, w, h)
        gl.glClearColor(0.0, 0.0, 0.0, FAR)
        gl.glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        view, proj = camera.view(), camera.projection(w / h)
        top, bottom = sky or ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0))  # space: black, unless the caller states a sky
        gl.glDisable(GL_DEPTH_TEST)
        program = self.programs["sky"]
        program.bind()
        program.setUniformValue1f("far", FAR)
        program.setUniformValue("top", QVector3D(*top))
        program.setUniformValue("bottom", QVector3D(*bottom))
        self.quad.bind()
        gl.glDrawArrays(GL_TRIANGLES, 0, 3)
        self.quad.release()
        gl.glEnable(GL_DEPTH_TEST)
        gl.glDisable(GL_BLEND)
        if spheres:
            data = array("f")
            for s in spheres:
                data.extend(s)
            raw = data.tobytes()
            program = self.programs["sphere"]
            program.bind()
            program.setUniformValue("view", view)
            program.setUniformValue("proj", proj)
            program.setUniformValue("eye", QVector3D(*camera.eye))
            program.setUniformValue("key", QVector3D(0.45, 0.85, 0.55))
            program.setUniformValue("fill", QVector3D(-0.5, -0.6, -0.4))
            self.sphere_vao.bind()
            self.instances.bind()
            self.instances.allocate(raw, len(raw))
            gl.glDrawArraysInstanced(GL_TRIANGLES, 0, self.sphere_count, len(spheres))
            self.sphere_vao.release()
        if mesh:
            lit = {"sun": (0.4, 0.8, 0.45), "sunColour": (1.0, 0.9, 0.8), "skyColour": (0.25, 0.3, 0.45),
                   "groundColour": (0.08, 0.07, 0.07), "fogColour": (0.05, 0.06, 0.12), "fogFar": 400.0, "rimShare": 0.15}
            lit.update(light or {})
            raw = mesh.tobytes()
            program = self.programs["mesh"]
            program.bind()
            program.setUniformValue("view", view)
            program.setUniformValue("proj", proj)
            program.setUniformValue("eye", QVector3D(*camera.eye))
            for name, value in lit.items():
                if name in ("fogFar", "rimShare"):
                    program.setUniformValue1f(name, float(value))
                else:
                    program.setUniformValue(name, QVector3D(*value))
            self.mesh_vao.bind()
            self.mesh_buffer.bind()
            self.mesh_buffer.allocate(raw, len(raw))
            gl.glDrawArrays(GL_TRIANGLES, 0, len(mesh) // 10)
            self.mesh_vao.release()
        gl.glEnable(GL_BLEND)
        gl.glBlendFuncSeparate(GL_ONE, GL_ONE, GL_ZERO, GL_ONE)  # light adds; the depth in alpha is kept
        gl.glDepthMask(False)
        if ground is not None:
            height, cell, colour, focus = ground
            program = self.programs["ground"]
            program.bind()
            m = QMatrix4x4(view)
            m.translate(0.0, height, 0.0)
            program.setUniformValue("view", m)
            program.setUniformValue("proj", proj)
            program.setUniformValue("focus", QVector3D(focus[0], 0.0, focus[2]))
            program.setUniformValue1f("cell", cell)
            program.setUniformValue("colour", QVector3D(*colour))
            vao, count, _ = self.ground
            vao.bind()
            gl.glDrawArrays(GL_TRIANGLES, 0, count)
            vao.release()
        if tube is not None and self.tube is not None:
            tint, glow, centre, reach = tube
            program = self.programs["tube"]
            program.bind()
            program.setUniformValue("view", view)
            program.setUniformValue("proj", proj)
            program.setUniformValue("eye", QVector3D(*camera.eye))
            program.setUniformValue("tint", QVector3D(*tint))
            program.setUniformValue1f("glow", glow)
            program.setUniformValue1f("centre", centre)
            program.setUniformValue1f("reach", reach)
            vao, count, _ = self.tube
            vao.bind()
            gl.glDrawArrays(GL_TRIANGLES, 0, count)
            vao.release()
        data = self._ribbon_data(ribbons, camera)
        if data:
            raw = data.tobytes()
            program = self.programs["ribbon"]
            program.bind()
            program.setUniformValue("view", view)
            program.setUniformValue("proj", proj)
            self.ribbon_vao.bind()
            self.ribbon_buffer.bind()
            self.ribbon_buffer.allocate(raw, len(raw))
            gl.glDrawArrays(GL_TRIANGLES, 0, len(data) // 7)
            self.ribbon_vao.release()
        gl.glDepthMask(True)
        gl.glDisable(GL_BLEND)
        gl.glDisable(GL_SCISSOR_TEST)
        return view, proj

    def _pass(self, program, target, sources, **uniforms):
        gl = self.gl
        target.bind()
        gl.glViewport(0, 0, target.width(), target.height())
        program.bind()
        for k, (name, texture) in enumerate(sources):
            gl.glActiveTexture(GL_TEXTURE0 + k)
            gl.glBindTexture(GL_TEXTURE_2D, texture)
            program.setUniformValue1i(name, k)
        for name, value in uniforms.items():
            if isinstance(value, tuple):
                program.setUniformValue(name, *value)
            else:
                program.setUniformValue1f(name, float(value))
        self.quad.bind()
        gl.glDrawArrays(GL_TRIANGLES, 0, 3)
        self.quad.release()

    def finish(self, focus=60.0, range_=60.0, bokeh=0.0, exposure=1.0, bloom=0.9, vignette=0.6, fade=1.0, physical=True):
        """Resolve, bloom, depth of field and tone map; the frame as a QImage (RGB32). `focus` and `range_` are in
        scene units of depth from the eye; `bokeh` the blur's share at full defocus (0: none). `physical`: the buffer
        holds linear sRGB radiance; it is scaled by `exposure`, mapped by Reinhard's curve on luminance,
        L / (1 + Y) (Reinhard et al., ACM TOG 21, 267, 2002, eq. 3), clipped to the display's gamut and encoded by
        the sRGB transfer function, with no bloom, depth of field, vignette or grain."""
        gl = self.gl
        QOpenGLFramebufferObject.blitFramebuffer(self.hdr, self.msaa)
        gl.glDisable(GL_DEPTH_TEST)
        down = self.programs["down"]
        source = self.hdr
        for k, target in enumerate(self.blooms):
            self._pass(down, target, [("src", source.texture())],
                       texel=(1.0 / source.width(), 1.0 / source.height()), threshold=1.0 if k == 0 else 0.0)  # fmt: skip
            source = target
        up = self.programs["up"]
        gl.glEnable(GL_BLEND)
        gl.glBlendFunc(GL_ONE, GL_ONE)
        for small, big in zip(self.blooms[::-1], self.blooms[-2::-1]):
            self._pass(up, big, [("src", small.texture())], texel=(1.0 / small.width(), 1.0 / small.height()),
                       weight=1.0)  # fmt: skip
        gl.glDisable(GL_BLEND)
        depth_down = self.programs["depth_down"]
        source = self.hdr
        for target in self.blurs:
            self._pass(depth_down, target, [("src", source.texture())],
                       texel=(1.0 / source.width(), 1.0 / source.height()))  # fmt: skip
            source = target
        self.frame_number += 1
        self._pass(self.programs["final"], self.ldr,
                   [("scene", self.hdr.texture()), ("blur", self.blurs[-1].texture()), ("bloom", self.blooms[0].texture())],
                   focus=focus, range=range_, bokeh=bokeh, exposure=exposure, strength=bloom, vignette=vignette,
                   seed=random.random() * 100.0 if self.frame_number else 0.0, fade=fade,
                   physical=1.0 if physical else 0.0)  # fmt: skip
        gl.glFinish()
        return self.ldr.toImage().convertToFormat(QImage.Format.Format_RGB32)


def project(view, proj, place, width, height, viewport=None):
    """A place's pixel (x from the left, y from the top) and its depth in front of the eye, or None behind it."""
    x0, y0, w, h = viewport or (0, 0, width, height)
    v = view.map(QVector3D(*place))
    if v.z() >= -1e-6:
        return None
    clip = proj.map(v)
    return (x0 + (clip.x() * 0.5 + 0.5) * w, height - (y0 + (clip.y() * 0.5 + 0.5) * h), -v.z())


def _lerp3(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def colormap_stress(val01):
    """Map normalized stress/strain in [0, 1] to linear RGB (indigo -> teal -> gold -> crimson)."""
    t = 0.0 if val01 < 0.0 else (1.0 if val01 > 1.0 else float(val01))
    stops = (
        (0.0, (0.08, 0.14, 0.34)),
        (0.28, (0.07, 0.44, 0.62)),
        (0.55, (0.20, 0.72, 0.50)),
        (0.78, (0.94, 0.68, 0.14)),
        (1.0, (0.98, 0.22, 0.16)),
    )
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            return _lerp3(c0, c1, (t - t0) / max(1e-9, t1 - t0))
    return stops[-1][1]


def colormap_w4d(val_norm):
    """Map normalized 4th coordinate `w` in [-1, 1] to linear RGB (violet -> cyan -> warm gold)."""
    t = max(0.0, min(1.0, 0.5 * (float(val_norm) + 1.0)))
    stops = (
        (0.0, (0.42, 0.10, 0.88)),
        (0.32, (0.14, 0.34, 0.96)),
        (0.52, (0.10, 0.76, 0.88)),
        (0.76, (0.48, 0.94, 0.52)),
        (1.0, (1.00, 0.66, 0.16)),
    )
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            return _lerp3(c0, c1, (t - t0) / max(1e-9, t1 - t0))
    return stops[-1][1]


def orbit_camera(target, radius, azimuth_rad, elevation_rad, fov=38.0, near=0.2):
    """Build an orbiting `Camera` around `target` at `(azimuth_rad, elevation_rad)`."""
    ce = math.cos(elevation_rad)
    ex = target[0] + radius * ce * math.cos(azimuth_rad)
    ey = target[1] + radius * math.sin(elevation_rad)
    ez = target[2] + radius * ce * math.sin(azimuth_rad)
    return Camera((ex, ey, ez), target, fov=fov, near=near)


def compute_vertex_normals(vertices, triangles):
    """Area-weighted smooth vertex normals for a triangle mesh."""
    n = len(vertices)
    nx = [0.0] * n
    ny = [0.0] * n
    nz = [0.0] * n
    for i, j, k in triangles:
        p0, p1, p2 = vertices[i], vertices[j], vertices[k]
        e1x, e1y, e1z = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        e2x, e2y, e2z = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
        fx = e1y * e2z - e1z * e2y
        fy = e1z * e2x - e1x * e2z
        fz = e1x * e2y - e1y * e2x
        for v in (i, j, k):
            nx[v] += fx
            ny[v] += fy
            nz[v] += fz
    out = []
    for v in range(n):
        ln = math.sqrt(nx[v] * nx[v] + ny[v] * ny[v] + nz[v] * nz[v])
        if ln > 1e-18:
            out.append((nx[v] / ln, ny[v] / ln, nz[v] / ln))
        else:
            out.append((0.0, 1.0, 0.0))
    return out


def append_triangle_mesh(out, vertices, triangles, colors=None, glows=None, smooth=True, default_color=(0.3, 0.6, 0.9), default_glow=0.0):
    """Append a lit triangle mesh (10 floats/vertex) to `out` (`array('f')`)."""
    if not triangles or not vertices:
        return out
    normals = compute_vertex_normals(vertices, triangles) if smooth else None
    for i, j, k in triangles:
        p0, p1, p2 = vertices[i], vertices[j], vertices[k]
        if normals is None:
            e1x, e1y, e1z = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
            e2x, e2y, e2z = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
            fx = e1y * e2z - e1z * e2y
            fy = e1z * e2x - e1x * e2z
            fz = e1x * e2y - e1y * e2x
            ln = math.sqrt(fx * fx + fy * fy + fz * fz)
            fn = (fx / ln, fy / ln, fz / ln) if ln > 1e-18 else (0.0, 1.0, 0.0)
        for v in (i, j, k):
            out.extend(vertices[v])
            out.extend(normals[v] if normals is not None else fn)
            out.extend(colors[v] if colors is not None else default_color)
            out.append(glows[v] if glows is not None else default_glow)
    return out


def append_projected_shadow(out, vertices, triangles, light_dir, floor_y=0.0, shadow_rgb=(0.012, 0.018, 0.032)):
    """Append a planar directional-light ground shadow silhouette onto `y = floor_y + 0.008`."""
    lx, ly, lz = light_dir
    if abs(ly) < 1e-6 or not triangles:
        return out
    sy = floor_y + 0.008
    proj_pts = []
    for p in vertices:
        t = (p[1] - floor_y) / ly
        if t < 0.0:
            t = 0.0
        proj_pts.append((p[0] - lx * t, sy, p[2] - lz * t))
    for i, j, k in triangles:
        for v in (i, j, k):
            out.extend(proj_pts[v])
            out.extend((0.0, 1.0, 0.0))
            out.extend(shadow_rgb)
            out.append(-1.0)
    return out


def append_box_mesh(out, bmin, bmax, color=(0.35, 0.40, 0.50), glow=0.0):
    """Append a crisp flat-shaded axis-aligned box mesh into `out`."""
    x0, y0, z0 = bmin
    x1, y1, z1 = bmax
    faces = (
        (((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)), (0.0, 1.0, 0.0)),
        (((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), (0.0, -1.0, 0.0)),
        (((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), (0.0, 0.0, 1.0)),
        (((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)), (0.0, 0.0, -1.0)),
        (((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)), (1.0, 0.0, 0.0)),
        (((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)), (-1.0, 0.0, 0.0)),
    )
    for quad, nrm in faces:
        for idx in (0, 1, 2, 0, 2, 3):
            out.extend(quad[idx])
            out.extend(nrm)
            out.extend(color)
            out.append(glow)
    return out


def append_tube_segments(out, vertices, edges, radius=0.04, vertex_colors=None, default_color=(0.3, 0.85, 1.0), glow=0.35, sides=8):
    """Append shaded cylindrical struts for each `(u, v)` edge into `out`."""
    for u, v in edges:
        p0, p1 = vertices[u], vertices[v]
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            continue
        ax, ay, az = dx / ln, dy / ln, dz / ln
        up = (0.0, 1.0, 0.0) if abs(ay) < 0.9 else (1.0, 0.0, 0.0)
        bx = ay * up[2] - az * up[1]
        by = az * up[0] - ax * up[2]
        bz = ax * up[1] - ay * up[0]
        bl = math.sqrt(bx * bx + by * by + bz * bz)
        if bl < 1e-9:
            continue
        bx, by, bz = bx / bl, by / bl, bz / bl
        cx = ay * bz - az * by
        cy = az * bx - ax * bz
        cz = ax * by - ay * bx
        c0 = vertex_colors[u] if vertex_colors is not None else default_color
        c1 = vertex_colors[v] if vertex_colors is not None else default_color
        for s in range(sides):
            a0 = 2.0 * math.pi * s / sides
            a1 = 2.0 * math.pi * (s + 1) / sides
            n0 = (math.cos(a0) * bx + math.sin(a0) * cx, math.cos(a0) * by + math.sin(a0) * cy, math.cos(a0) * bz + math.sin(a0) * cz)
            n1 = (math.cos(a1) * bx + math.sin(a1) * cx, math.cos(a1) * by + math.sin(a1) * cy, math.cos(a1) * bz + math.sin(a1) * cz)
            q0 = (p0[0] + radius * n0[0], p0[1] + radius * n0[1], p0[2] + radius * n0[2])
            q1 = (p0[0] + radius * n1[0], p0[1] + radius * n1[1], p0[2] + radius * n1[2])
            q2 = (p1[0] + radius * n1[0], p1[1] + radius * n1[1], p1[2] + radius * n1[2])
            q3 = (p1[0] + radius * n0[0], p1[1] + radius * n0[1], p1[2] + radius * n0[2])
            for pt, nrm, col in ((q0, n0, c0), (q1, n1, c0), (q2, n1, c1), (q0, n0, c0), (q2, n1, c1), (q3, n0, c1)):
                out.extend(pt)
                out.extend(nrm)
                out.extend(col)
                out.append(glow)
    return out


def append_floor_slab(out, half_size=14.0, y=0.0, cell=1.0, base_rgb=(0.045, 0.056, 0.088)):
    """Append a subtle dark matte studio floor slab right under the OpenGL grid lines."""
    p0 = (-half_size, y - 0.004, -half_size)
    p1 = (half_size, y - 0.004, -half_size)
    p2 = (half_size, y - 0.004, half_size)
    p3 = (-half_size, y - 0.004, half_size)
    for pt in (p0, p2, p1, p0, p3, p2):
        out.extend(pt)
        out.extend((0.0, 1.0, 0.0))
        out.extend(base_rgb)
        out.append(0.0)
    return out
