shader_type canvas_item;
// The picture of the level, turned by the camera and cut to a circle.

uniform sampler2D picture : source_color, filter_linear_mipmap, hint_default_black;
// Part of the picture that fits into the circle. More than 1 shows what is beyond its edge.
uniform vec2 extent = vec2(1.0);
uniform float yaw = 0.0;

const vec3 BEYOND = vec3(0.045, 0.055, 0.045);

void fragment() {
	vec2 place = UV - 0.5;
	vec2 turned = vec2(cos(yaw) * place.x + sin(yaw) * place.y, -sin(yaw) * place.x + cos(yaw) * place.y);
	vec2 where = turned * extent + 0.5;
	vec3 colour = texture(picture, where).rgb;
	vec2 edge = smoothstep(vec2(0.0), vec2(0.03), where) * smoothstep(vec2(0.0), vec2(0.03), 1.0 - where);
	// Lighter than the level, and faded, so the dots stand out.
	colour = pow(colour, vec3(0.72)) * 1.25;
	colour = mix(vec3(dot(colour, vec3(0.3, 0.6, 0.1))), colour, 0.75) * vec3(0.80, 0.84, 0.74);
	float r = length(place) * 2.0;
	colour = mix(BEYOND, colour, edge.x * edge.y) * (1.0 - 0.35 * r * r);
	COLOR = vec4(colour, 1.0 - smoothstep(0.985, 1.0, r));
}
