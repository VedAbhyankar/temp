// A path's ribbon: its colour at its opacity, the two edges softened so the ribbon is round.
VARYING vec4 vColour;
VARYING float vSide;

void MAIN()
{
    float edge = 1.0 - smoothstep(0.45, 1.0, abs(vSide));
    float core = 1.0 - 0.18 * vSide * vSide;
    FRAGCOLOR = vec4(vColour.rgb * core, vColour.a * edge);
}
