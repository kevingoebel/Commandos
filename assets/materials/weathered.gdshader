shader_type spatial;
// A surface that has been out in the rain for years: dirt runs down walls, the foot of a wall is
// dark and mossy, paint rusts. The mesh has its UVs in metres, and the dirt follows the world.
// Vertex colours make single planks, tiles and stones lighter or darker.

uniform sampler2D colour_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
// Occlusion, roughness and metal.
uniform sampler2D orm_map : hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D noise : hint_default_black, filter_linear_mipmap;
// How often the texture repeats per metre.
uniform float repeats = 0.5;
// For pictures of wood with an upright grain. Models have the grain along the U of their UVs.
uniform bool turned = false;
// Lays the texture over the world instead of using the UVs, for simple boxes made in Godot.
uniform bool world_mapped = false;
// Takes the colour out of the texture before it is tinted.
uniform float fade : hint_range(0.0, 1.0) = 0.0;
uniform vec3 tint : source_color = vec3(1.0);
uniform float roughness : hint_range(0.0, 1.0) = 1.0;
uniform float metallic : hint_range(0.0, 1.0) = 0.0;
// Dark streaks below edges.
uniform float streaks : hint_range(0.0, 1.0) = 0.5;
// Blotches of light and dark.
uniform float stains : hint_range(0.0, 1.0) = 0.4;
// Darkness of the lowest metre above the ground.
uniform float damp : hint_range(0.0, 1.0) = 0.4;
uniform float moss : hint_range(0.0, 1.0) = 0.0;
uniform float rust : hint_range(0.0, 1.0) = 0.0;
// What shows on worn edges, where the vertex colour has no alpha, and how much of it.
uniform vec3 worn_colour : source_color = vec3(0.4, 0.38, 0.35);
uniform float worn_metallic : hint_range(0.0, 1.0) = 0.5;
uniform float wear : hint_range(0.0, 1.0) = 0.0;

varying vec3 world;
varying vec3 facing;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	facing = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	if (world_mapped) {
		vec3 along = vec3(1.0, 0.0, 0.0);
		vec3 down = vec3(0.0, 0.0, 1.0);
		if (abs(facing.y) < 0.6) {
			down = vec3(0.0, -1.0, 0.0);
			along = abs(facing.x) > abs(facing.z) ? vec3(0.0, 0.0, -sign(facing.x)) : vec3(sign(facing.z), 0.0, 0.0);
		}
		UV = vec2(dot(world, along), dot(world, down));
		mat3 to_model = inverse(mat3(MODEL_MATRIX));
		TANGENT = to_model * along;
		BINORMAL = to_model * -down;
	}
}

void fragment() {
	vec2 uv = (turned ? UV.yx : UV) * repeats;
	vec3 colour = texture(colour_map, uv).rgb;
	colour = mix(colour, vec3(dot(colour, vec3(0.3, 0.6, 0.1))), fade) * tint * COLOR.rgb;
	vec3 orm = texture(orm_map, uv).rgb;
	float upward = smoothstep(0.4, 0.8, facing.y);
	vec2 across = vec2(world.x + world.z, world.x - world.z + world.y);
	float broad = texture(noise, across * 0.043).r;
	float fine = texture(noise, across.yx * 0.21).r;
	float run = texture(noise, vec2((world.x + world.z) * 0.31, world.y * 0.022)).r;

	float blotch = smoothstep(0.28, 0.72, mix(broad, fine, 0.45));
	colour *= mix(1.0, 0.58 + 0.70 * blotch, stains);
	colour *= 1.0 - streaks * (1.0 - upward) * smoothstep(0.46, 0.72, run) * 0.6;
	float low = (1.0 - upward) * smoothstep(1.1 + broad, 0.0, world.y);
	colour *= 1.0 - damp * low * 0.7;
	float green = moss * smoothstep(0.52, 0.72, broad * 0.6 + fine * 0.25 + low * 0.45);
	colour = mix(colour, vec3(0.055, 0.075, 0.030) * (0.6 + fine), green * 0.8);
	// Rust starts in small spots and grows together, more so along the runs of water.
	float grit = texture(noise, across * 0.83).r;
	float rusty = rust * smoothstep(0.46, 0.70, fine * 0.38 + broad * 0.30 + grit * 0.26 + run * 0.10) * 0.85;
	colour = mix(colour, vec3(0.16, 0.065, 0.030) * (0.5 + fine), rusty);

	float worn = wear * (1.0 - COLOR.a) * smoothstep(0.30, 0.55, grit * 0.6 + fine * 0.4);
	colour = mix(colour, worn_colour * (0.7 + 0.6 * grit), worn);

	ALBEDO = colour;
	AO = orm.r;
	ROUGHNESS = clamp(mix(orm.g * roughness + rusty * 0.3, 0.45, worn * worn_metallic), 0.0, 1.0);
	METALLIC = mix(orm.b * metallic * (1.0 - rusty), worn_metallic, worn);
	SPECULAR = 0.35;
	vec3 bump = texture(normal_map, uv).rgb;
	NORMAL_MAP = turned ? bump.grb : bump;
}
