shader_type spatial;
// The ground of a whole level, painted by a picture of it seen from above. Its channels are:
// red: bare earth instead of grass; green: cobblestones instead of earth; blue: wetness, from
// damp wheel tracks (a third) to standing water (one); alpha: how much earth lies on the concrete
// slabs of a quay (one, as in a picture without alpha, means there are no slabs).

uniform sampler2D earth_map : hint_default_black, repeat_disable, filter_linear_mipmap;
// Metres covered by the picture, and its middle on the X and Z axes.
uniform float map_size = 60.0;
uniform vec2 map_centre = vec2(0.0);
uniform sampler2D grass_colour : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D grass_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D earth_colour : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D earth_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D cobble_colour : source_color, hint_default_black, filter_linear_mipmap_anisotropic;
uniform sampler2D cobble_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D slab_colour : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D noise : hint_default_black, filter_linear_mipmap;
uniform vec3 grass_tint : source_color = vec3(1.0);
uniform vec3 earth_tint : source_color = vec3(1.0);
uniform vec3 cobble_tint : source_color = vec3(1.0);
uniform vec3 slab_tint : source_color = vec3(1.0);
uniform vec3 sky_tint : source_color = vec3(0.29, 0.325, 0.34);
// The size of the pictures: repeats per metre.
uniform float grass_repeats = 0.4;
uniform float earth_repeats = 0.4;
uniform float cobble_repeats = 0.5;

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 spot = (world.xz - map_centre) / map_size + 0.5;
	vec4 map = texture(earth_map, spot);
	float broad = texture(noise, world.xz * 0.031).r;
	float fine = texture(noise, world.zx * 0.17).r;

	// The same texture at a second size hides the repetition.
	vec2 grass_uv = world.xz * grass_repeats;
	vec3 grass = texture(grass_colour, grass_uv).rgb * mix(0.65, 1.35, texture(grass_colour, grass_uv * 0.13).g * 1.6);
	vec2 earth_uv = world.xz * earth_repeats;
	vec3 earth = texture(earth_colour, earth_uv).rgb * (0.72 + 0.56 * broad) * mix(0.8, 1.2, fine);
	vec2 cobble_uv = world.xz * cobble_repeats;
	vec3 cobble = texture(cobble_colour, cobble_uv).rgb;
	// Dirt lies between the stones and in patches on top of them.
	float buried = smoothstep(0.35, 0.75, map.g + (cobble.g - 0.30) * 1.1 + (fine - 0.5) * 0.35);
	cobble *= cobble_tint * (0.75 + 0.5 * broad);
	// Concrete slabs of 3 by 2.25 metres, each a little different.
	vec2 slab_uv = world.xz / vec2(2.25, 3.0) + vec2(0.0, 0.5 * step(0.5, fract(world.x / 4.5)));
	vec2 joint = abs(fract(slab_uv) - 0.5) * vec2(2.25, 3.0);
	float gap = 1.0 - smoothstep(0.02, 0.07, min(1.125 - joint.x, 1.5 - joint.y));
	float each = fract(sin(dot(floor(slab_uv), vec2(12.98, 78.23))) * 437.5);
	vec3 slab = texture(slab_colour, world.xz * 0.33).rgb * slab_tint * (0.78 + 0.25 * each) * (0.72 + 0.56 * broad);
	slab *= 1.0 - gap * 0.6;
	float covered = smoothstep(0.30, 0.70, map.a + (fine - 0.5) * 0.5);

	// Uneven edges: earth shows first where the grass is dark.
	float bare = smoothstep(0.35, 0.65, map.r + (0.35 - grass.g) * 0.5 + (fine - 0.5) * 0.25);
	vec3 colour = mix(earth * earth_tint, cobble, buried);
	vec3 bumps = mix(texture(earth_normal, earth_uv).rgb, texture(cobble_normal, cobble_uv).rgb, buried);
	colour = mix(slab, colour, covered);
	bumps = mix(vec3(0.5, 0.5, 1.0), bumps, covered);
	colour = mix(grass * grass_tint, colour, bare);
	bumps = mix(texture(grass_normal, grass_uv).rgb, bumps, bare);

	// Wheel tracks are pressed into the earth: their sides catch the light.
	float step_size = 0.06 / map_size;
	float along_x = texture(earth_map, spot + vec2(step_size, 0.0)).b - texture(earth_map, spot - vec2(step_size, 0.0)).b;
	float along_z = texture(earth_map, spot + vec2(0.0, step_size)).b - texture(earth_map, spot - vec2(0.0, step_size)).b;
	bumps.xy += vec2(along_x, -along_z) * 0.55 * (1.0 - buried * 0.7);

	float damp = smoothstep(0.08, 0.45, map.b);
	// Water collects in the lowest places first, so it surrounds the stones. It is clear at its
	// edge. Further in it shows the clouds: painted, because real reflections cost too much.
	float level = map.b + (0.35 - cobble.g * buried) * 0.35 + (fine - 0.5) * 0.45 + (broad - 0.5) * 0.25;
	float water = smoothstep(0.60, 0.66, level);
	float deep = smoothstep(0.62, 0.95, level);
	vec3 clouds = sky_tint * (0.45 + 0.75 * texture(noise, world.xz * 0.06).r);
	colour *= mix(1.0, 0.58, damp);
	colour = mix(colour, mix(colour * 0.55, clouds, 0.30 + 0.60 * deep), water);
	ALBEDO = colour;
	NORMAL_MAP = mix(bumps, mix(bumps, vec3(0.5, 0.5, 1.0), 0.8 + 0.2 * deep), water);
	ROUGHNESS = mix(mix(0.95, 0.62, damp), 0.10, water);
	SPECULAR = mix(0.25, 0.42, water);
}
