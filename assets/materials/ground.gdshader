shader_type spatial;
// Grass and bare earth, mixed by a picture of the whole level: black is grass, white is earth.

uniform sampler2D earth_map : hint_default_black, repeat_disable, filter_linear_mipmap;
// Metres covered by the picture, which is centred on the level.
uniform float map_size = 60.0;
uniform sampler2D grass_colour : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D grass_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D earth_colour : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D earth_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform vec3 grass_tint : source_color = vec3(1.0);
uniform vec3 earth_tint : source_color = vec3(1.0);

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 uv = world.xz * 0.4;
	// The same texture at a second size hides the repetition.
	vec3 grass = texture(grass_colour, uv).rgb * mix(0.65, 1.35, texture(grass_colour, uv * 0.13).g * 1.6);
	vec3 earth = texture(earth_colour, uv).rgb;
	float edge = texture(earth_map, world.xz / map_size + 0.5).r;
	// Uneven edges: earth shows first where the grass is dark.
	float bare = smoothstep(0.35, 0.65, edge + (0.35 - grass.g) * 0.5);
	ALBEDO = mix(grass * grass_tint, earth * earth_tint, bare);
	NORMAL_MAP = mix(texture(grass_normal, uv).rgb, texture(earth_normal, uv).rgb, bare);
	ROUGHNESS = 0.95;
	SPECULAR = 0.2;
}
