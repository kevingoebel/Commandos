shader_type spatial;
render_mode cull_disabled, alpha_to_coverage;
// Twigs of trees and bushes. The vertex colour is the shade inside the plant. Every plant gets a
// slightly different colour from its place in the world, so a forest does not look copied.

uniform sampler2D twigs : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
// The two ends of the variation.
uniform vec3 fresh : source_color = vec3(1.0);
uniform vec3 dry : source_color = vec3(1.0, 0.9, 0.7);
uniform float brightness = 1.25;
// Light that shines through the leaves.
uniform vec3 glow : source_color = vec3(0.25, 0.32, 0.08);

varying flat float plant;

void vertex() {
	plant = fract(sin(dot(floor(MODEL_MATRIX[3].xz * 10.0), vec2(12.98, 78.23))) * 437.5);
}

void fragment() {
	vec4 twig = texture(twigs, UV);
	ALPHA = twig.a;
	ALPHA_SCISSOR_THRESHOLD = 0.4;
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(twigs, 0));
	ALBEDO = twig.rgb * COLOR.rgb * mix(fresh, dry, plant) * brightness;
	// Both sides of a leaf are lit as the round shape of the plant.
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	BACKLIGHT = glow * COLOR.g;
	ROUGHNESS = 0.8;
	SPECULAR = 0.2;
}
