// A path's ribbon: its colour at its opacity, the two edges softened so the ribbon is round. The
// colour is the material's emission (the ribbon is not lit); its base colour is black.
VARYING vec4 vColour;
VARYING float vSide;

void MAIN()
{
    float edge = 1.0 - smoothstep(0.55, 1.0, abs(vSide));
    float core = 1.0 - 0.18 * vSide * vSide;
    BASE_COLOR = vec4(0.0, 0.0, 0.0, vColour.a * edge);
    EMISSIVE_COLOR = vColour.rgb * core;
    METALNESS = 0.0;
    ROUGHNESS = 1.0;
    SPECULAR_AMOUNT = 0.0;
}
