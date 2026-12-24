// The colour of a meadow at a place in the world. The ground and the blades of grass both use it,
// so grass grows out of the ground without a visible edge.

uniform sampler2D noise : hint_default_black, filter_linear_mipmap;
uniform vec3 meadow_fresh : source_color = vec3(0.34, 0.41, 0.20);
uniform vec3 meadow_dry : source_color = vec3(0.55, 0.50, 0.29);
uniform vec3 meadow_dark : source_color = vec3(0.25, 0.32, 0.16);

vec3 meadow_colour(vec2 place) {
	float broad = texture(noise, place * 0.013).r;
	float patches = texture(noise, place.yx * 0.041 + 0.37).r;
	float fine = texture(noise, place * 0.19).r;
	vec3 colour = mix(meadow_dark, meadow_fresh, smoothstep(0.28, 0.58, broad * 0.6 + patches * 0.4));
	colour = mix(colour, meadow_dry, smoothstep(0.46, 0.76, patches * 0.65 + fine * 0.35) * 0.70);
	return colour * mix(0.86, 1.14, fine);
}
