shader_type spatial;
render_mode cull_disabled;
// A slow river: two layers of ripples that drift past each other.

uniform sampler2D ripples : hint_normal, filter_linear_mipmap;
uniform vec3 colour : source_color = vec3(0.09, 0.19, 0.18);
uniform vec2 current = vec2(0.0, 0.25);

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 uv = world.xz * 0.22;
	vec2 drift = current * TIME * 0.22;
	vec3 a = texture(ripples, uv - drift).rgb;
	vec3 b = texture(ripples, uv * 1.7 + vec2(0.3, 0.6) - drift * 0.6).rgb;
	NORMAL_MAP = (a + b) * 0.5;
	NORMAL_MAP_DEPTH = 0.6;
	// Slopes facing north catch the light of the sky.
	float slope = (a.y + b.y) - 1.0;
	ALBEDO = colour + vec3(0.16, 0.20, 0.24) * smoothstep(-0.05, 0.5, slope);
	ROUGHNESS = 0.12;
	METALLIC = 0.0;
	SPECULAR = 0.6;
	ALPHA = 0.88;
}
