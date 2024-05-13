#version 330 core

out vec4 FragColor;
in vec2 TexCoord;
uniform sampler2D surface;

void main() {
	FragColor = texture2D(surface, TexCoord);
}