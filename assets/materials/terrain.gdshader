shader_type spatial;
// The ground of a level, painted by a picture of it seen from above. Its channels are the same as
// in ground.gdshader: red: bare earth instead of grass; green: cobblestones instead of earth;
// blue: wetness; alpha: how much earth lies on concrete slabs, one where there are none. Compared
// with ground.gdshader, the meadow has patches
// of different colours, moss and old leaves, and roads have a worn middle and rough edges.

#include "res://assets/materials/meadow.gdshaderinc"

uniform sampler2D earth_map : hint_default_black, repeat_disable, filter_linear_mipmap;
// Metres covered by the picture, and its middle on the X and Z axes.
uniform float map_size = 60.0;
uniform vec2 map_centre = vec2(0.0);
uniform sampler2D grass_colour : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D moss_colour : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D moss_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D road_colour : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D road_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D rough_colour : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D rough_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D cobble_colour : source_color, hint_default_black, filter_linear_mipmap_anisotropic;
uniform sampler2D cobble_normal : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D slab_colour : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 slab_tint : source_color = vec3(1.0);
uniform vec3 road_tint : source_color = vec3(1.0);
uniform vec3 rough_tint : source_color = vec3(1.0);
// How much of their own colour the pictures of earth keep.
uniform float earth_strength : hint_range(0.0, 1.0) = 0.62;
uniform vec3 cobble_tint : source_color = vec3(1.0);
uniform vec3 sky_tint : source_color = vec3(0.45, 0.50, 0.55);

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

float grey(vec3 colour) {
	return dot(colour, vec3(0.3, 0.6, 0.1));
}

void fragment() {
	vec2 place = world.xz;
	vec4 map = texture(earth_map, (place - map_centre) / map_size + 0.5);
	float broad = texture(noise, place * 0.031).r;
	float fine = texture(noise, place.yx * 0.17).r;

	// The pictures only give the grain of the meadow. Its colour is painted.
	vec3 grass = texture(grass_colour, place * 0.42).rgb;
	vec3 moss = texture(moss_colour, place.yx * 0.31).rgb;
	float mossy = smoothstep(0.42, 0.62, broad * 0.7 + fine * 0.3);
	vec3 grain = mix(mix(vec3(grey(grass)), grass, 0.45) / 0.17, mix(vec3(grey(moss)), moss, 0.6) / 0.17, mossy * 0.75);
	vec3 meadow = meadow_colour(place) * clamp(grain, 0.25, 2.4);
	vec3 meadow_bumps = texture(moss_normal, place.yx * 0.31).rgb;

	vec2 road_uv = place * 0.38;
	vec3 road = texture(road_colour, road_uv).rgb * road_tint * mix(0.80, 1.22, broad);
	vec2 rough_uv = place.yx * 0.33;
	vec3 rough = texture(rough_colour, rough_uv).rgb * rough_tint * mix(0.80, 1.2, fine);
	// Feet and wheels wear the middle of a road smooth. Stones and clods stay at its sides.
	float worn = smoothstep(0.62, 0.88, map.r + (fine - 0.5) * 0.45 + (broad - 0.5) * 0.35);
	vec3 earth = mix(rough, road, worn);
	earth = mix(vec3(grey(earth)), earth, earth_strength);
	vec3 bumps = mix(texture(rough_normal, rough_uv).rgb, texture(road_normal, road_uv).rgb, worn);

	vec2 cobble_uv = place * 0.42;
	vec3 cobble = texture(cobble_colour, cobble_uv).rgb;
	float buried = smoothstep(0.35, 0.75, map.g + (cobble.g - 0.30) * 1.1 + (fine - 0.5) * 0.35);
	earth = mix(earth, cobble * cobble_tint * mix(0.78, 1.25, broad), buried);
	bumps = mix(bumps, texture(cobble_normal, cobble_uv).rgb, buried);

	// Concrete slabs of 3 by 2.25 metres, each a little different.
	vec2 slab_uv = place / vec2(2.25, 3.0) + vec2(0.0, 0.5 * step(0.5, fract(place.x / 4.5)));
	vec2 joint = abs(fract(slab_uv) - 0.5) * vec2(2.25, 3.0);
	float gap = 1.0 - smoothstep(0.02, 0.07, min(1.125 - joint.x, 1.5 - joint.y));
	float each = fract(sin(dot(floor(slab_uv), vec2(12.98, 78.23))) * 437.5);
	vec3 slab = texture(slab_colour, place * 0.33).rgb * slab_tint * (0.82 + 0.25 * each) * mix(0.80, 1.2, broad);
	float covered = smoothstep(0.30, 0.70, map.a + (fine - 0.5) * 0.5);
	earth = mix(slab * (1.0 - gap * 0.6), earth, covered);
	bumps = mix(vec3(0.5, 0.5, 1.0), bumps, covered);

	// Earth shows first where the grass is thin, so the edge is ragged.
	float bare = smoothstep(0.40, 0.60, map.r + (0.5 - clamp(grain.g * 0.5, 0.0, 1.0)) * 0.42 + (fine - 0.5) * 0.30);
	vec3 colour = mix(meadow, earth, bare);
	bumps = mix(meadow_bumps, bumps, bare);

	float damp = smoothstep(0.08, 0.45, map.b);
	float level = map.b + (0.35 - cobble.g * buried) * 0.35 + (fine - 0.5) * 0.45 + (broad - 0.5) * 0.25;
	float water = smoothstep(0.60, 0.66, level);
	float deep = smoothstep(0.62, 0.95, level);
	vec3 clouds = sky_tint * (0.45 + 0.75 * texture(noise, place * 0.06).r);
	colour *= mix(1.0, 0.62, damp);
	colour = mix(colour, mix(colour * 0.55, clouds, 0.30 + 0.60 * deep), water);
	ALBEDO = colour;
	NORMAL_MAP = mix(bumps, mix(bumps, vec3(0.5, 0.5, 1.0), 0.8 + 0.2 * deep), water);
	ROUGHNESS = mix(mix(0.95, 0.70, damp), 0.12, water);
	SPECULAR = mix(0.2, 0.42, water);
}
