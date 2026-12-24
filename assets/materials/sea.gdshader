shader_type spatial;
render_mode cull_disabled;
// A dark, windy sea with foam where it meets rocks, piers and walls.

uniform sampler2D ripples : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D noise : hint_default_black, filter_linear_mipmap;
uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec3 deep : source_color = vec3(0.050, 0.090, 0.092);
uniform vec3 crest : source_color = vec3(0.17, 0.25, 0.25);
uniform vec3 foam : source_color = vec3(0.62, 0.68, 0.68);
uniform vec2 wind = vec2(-0.55, 0.25);

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 uv = world.xz;
	vec3 a = texture(ripples, uv * 0.11 - wind * TIME * 0.10).rgb;
	vec3 b = texture(ripples, uv.yx * 0.19 + vec2(0.3, 0.6) + wind.yx * TIME * 0.13).rgb;
	vec3 c = texture(ripples, uv * 0.040 - wind * TIME * 0.035).rgb;
	vec3 waves = (a + b + c) / 3.0;
	NORMAL_MAP = waves;
	NORMAL_MAP_DEPTH = 1.3;

	// How much water lies between the surface and what is below it, along the line of sight.
	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 below = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	float thickness = max(VERTEX.z - below.z / below.w, 0.0);

	float slope = (waves.y - 0.5) * 2.0 + (waves.x - 0.5);
	vec3 colour = mix(deep, crest, smoothstep(0.02, 0.38, slope));
	float drift = texture(noise, uv * 0.11 - wind * TIME * 0.03).r;
	float speck = texture(noise, uv * 0.47 + wind * TIME * 0.05).r;
	float caps = smoothstep(0.66, 0.78, drift * 0.55 + speck * 0.35 + slope * 0.5);
	float surf = 1.0 - smoothstep(0.0, 0.75 + sin(TIME * 0.7 + drift * 9.0) * 0.3, thickness);
	surf *= smoothstep(0.30, 0.62, speck + surf * 0.45);
	float white = clamp(caps * 0.22 + surf * 0.5, 0.0, 1.0);
	ALBEDO = mix(colour, foam, white);
	ROUGHNESS = mix(0.24, 0.8, white);
	SPECULAR = 0.55;
	ALPHA = max(smoothstep(0.0, 2.2, thickness) * 0.35 + 0.62, white);
}
