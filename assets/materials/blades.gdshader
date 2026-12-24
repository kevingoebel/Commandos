shader_type spatial;
render_mode cull_disabled;
// Blades of grass, flowers and stalks. Their colour starts as that of the meadow they stand in.
// The vertex colour multiplies it, and its alpha says how much of the plant's own colour remains:
// one for grass, zero for a petal, which keeps the vertex colour.

#include "res://assets/materials/meadow.gdshaderinc"

uniform float brightness = 1.0;

varying vec3 tone;

void vertex() {
	vec3 root = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	tone = mix(COLOR.rgb, meadow_colour(root.xz) * COLOR.rgb * brightness, COLOR.a);
}

void fragment() {
	ALBEDO = tone;
	// Lit like the ground, so grass does not flicker.
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ROUGHNESS = 1.0;
	SPECULAR = 0.1;
	BACKLIGHT = tone * 0.35;
}
