#version 330 core

out vec4 FragColor;
in vec2 uvs;

uniform sampler2D surface;
uniform float transition;
uniform vec2 res;
uniform bool title;

const int pixel_size = 8;
const int trans_inc = 10;
const vec4 gray = vec4(107.0/255.0, 97.0/255.0, 94.0/255.0, 1.0);
const vec4 black = vec4(0.0, 0.0, 0.0, 1.0);

float rand(vec2 co){
    return fract(sin(dot(co, vec2(12.9898, 78.233))) * 43758.5453);
}

void main() {
	FragColor = texture2D(surface, uvs);

	if (title) {
		vec2 px = 32.0 / res;
		vec2 Coord = vec2(
			px.x * floor(uvs.x / px.x),
			px.y * floor(uvs.y / px.y)
		);
		FragColor.rgb *= min(1, .8 - distance(Coord, vec2(.5,.5)));
	}

	if (transition != 0) {
		float trans = floor(transition*trans_inc);
		float tf    = fract(transition*trans_inc);
		float random = rand(floor(uvs*res/pixel_size));

		if (random < tf) trans++;
		
		FragColor = mix(black, FragColor, trans/trans_inc);
	}
}