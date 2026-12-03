// A path's ribbon vertex: the ribbon runs along the path and widens across the line of sight, so
// it reads as a tube from any side. Its half-width is uHalf in scene units, and never less than
// uPixels times its distance from the eye (a constant number of pixels). The age mark (UV0.x, a
// sample's number) becomes the vertex's opacity: uTail and uHead are the numbers of the oldest and
// the newest sample drawn, the oldest at uLeast of the opacity and the newest at all of it, with
// the curve uCurve between; a mark below zero is a path that does not fade (a prescribed path).
VARYING vec4 vColour;
VARYING float vSide;

void MAIN()
{
    vec3 along = NORMAL;
    vec3 toEye = CAMERA_POSITION - VERTEX;
    float depth = length(toEye);
    vec3 across = cross(along, toEye);
    float reach = length(across);
    across = reach > 1e-6 ? across / reach : vec3(0.0, 1.0, 0.0);
    float width = max(uHalf, uPixels * depth);
    VERTEX += across * (UV0.y * width);
    float age = UV0.x;
    float share = age < 0.0 ? 1.0 : clamp((age - uTail) / max(uHead - uTail, 1.0), 0.0, 1.0);
    float fade = age < 0.0 ? 1.0 : uLeast + (1.0 - uLeast) * pow(share, uCurve);
    vColour = vec4(COLOR.rgb, COLOR.a * fade);
    vSide = UV0.y;
}
